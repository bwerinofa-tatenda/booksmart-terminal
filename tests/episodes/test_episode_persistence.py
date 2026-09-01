"""The episode log reaches the table it claims (P2 step 2, locked decision 3).

Modelled on `tests/test_refill_persistence.py`, which is what "follows the
`refill_episodes` precedent exactly" points at. The shape matters more than the
subject here, because the failure it closes is invisible rather than loud: a row
key with no column, or a column with no DDL, does not fail the suite and does not
fail at startup. It fails at the first flush in production, as
`recorder.batch_write_failed`, and it takes the whole batch with it.

**The round-trip named in the plan's verify clause cannot be written, and
that is measured rather than assumed.** `tests/conftest.py`'s `bd_session`
filters to `t.schema == "booksmart_data"`, and locked decision 3 puts this table
in `public`, so the fixture would never create it. `JSONB` does not compile on
SQLite either, and `transitions` and `priors` both need it. The three-layer
agreement below is the stronger check in any case: it reads the DDL that actually
ships rather than a dialect-translated copy of it.

The load-bearing arm is the last one. Locked decision 3 requires every fit named
in a DE row to be computable **from this log alone**, so a field that never
reaches the row is a fit that cannot be run without replaying tape.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from sqlalchemy.dialects import postgresql

import booksmart.core.runtime_flags as runtime_flags
from booksmart.core.models import EpisodeLogModel, episode_event_to_row_dict
from booksmart.episodes.base import EpisodeDetector, EpisodeVerdict
from booksmart.episodes.store import record_episode
from booksmart.recorder.batch_writer import _TABLES

_OPENED = datetime(2026, 4, 14, 2, 30, 0, tzinfo=timezone.utc)
_TABLE = "pattern_episodes"


class _Reclaim(EpisodeDetector):
    episode_type = "STOP_RUN_RECLAIM"


class _FakeBatchWriter:
    def __init__(self) -> None:
        self.rows: list[tuple[str, dict]] = []

    def add(self, table_key: str, row: dict) -> None:
        self.rows.append((table_key, row))


@pytest.fixture(autouse=True)
def _reset_seeding_flag():
    runtime_flags.set_seeding_active(False)
    yield
    runtime_flags.set_seeding_active(False)


def _event(verdict: EpisodeVerdict = EpisodeVerdict.PROMOTED):
    detector = _Reclaim()
    candidate = detector.open_candidate(
        instrument="GCM6",
        side="LONG",
        level_price=3408.0,
        at=_OPENED,
        phase="ARMED",
        instant_regime="LONG",
        confirmed_regime="NEUTRAL",
        priors={"reclaim_window_s": 120, "min_sweep_depth": 150},
        observed={"penetration_ticks": 7.5},
    )
    detector.advance(candidate, "BROKEN", at=_OPENED + timedelta(seconds=10))
    detector.advance(candidate, "RECLAIMED", at=_OPENED + timedelta(seconds=45))
    return detector.resolve(candidate, verdict, at=_OPENED + timedelta(seconds=90))


# -- the three layers have to agree ------------------------------------------


def test_the_row_dict_writes_only_columns_the_model_has():
    """Invisible until the first flush in production."""
    row = episode_event_to_row_dict(_event())
    columns = {c.name for c in EpisodeLogModel.__table__.columns}
    unknown = set(row) - columns
    assert not unknown, f"row keys with no column on {_TABLE}: {sorted(unknown)}"


def test_the_table_key_resolves_to_the_model():
    """`batch_writer.add` takes a key, not a model, so an unmapped key drops
    rows silently."""
    assert _TABLES[_TABLE] is EpisodeLogModel
    assert EpisodeLogModel.__tablename__ == _TABLE


def _ddl_columns(body: str) -> dict[str, tuple[str, bool]]:
    """`name -> (type as written, NOT NULL)`, from the migration's own text.

    Two normalisations, and both are spellings rather than differences.
    `BIGSERIAL` is how postgres writes an autoincrementing `BIGINT`, which is
    what `BigInteger(primary_key=True, autoincrement=True)` compiles to, and a
    `PRIMARY KEY` is `NOT NULL` by definition.
    """
    columns: dict[str, tuple[str, bool]] = {}
    for line in body.splitlines():
        match = re.match(r"\s*([a-z_]+)\s+([A-Z].*?),?\s*$", line)
        if match is None:
            continue
        name, rest = match.group(1), match.group(2)
        not_null = "NOT NULL" in rest or "PRIMARY KEY" in rest
        written = rest.replace("NOT NULL", "").replace("PRIMARY KEY", "").strip()
        columns[name] = (written.replace("BIGSERIAL", "BIGINT"), not_null)
    return columns


def _model_columns() -> dict[str, tuple[str, bool]]:
    dialect = postgresql.dialect()
    return {
        column.name: (str(column.type.compile(dialect)), not column.nullable)
        for column in EpisodeLogModel.__table__.columns
    }


_VERSIONS = Path(__file__).resolve().parents[2] / "alembic" / "versions"


def _added_columns(table: str) -> dict[str, tuple[str, bool]]:
    """Columns any later migration bolts onto `table`, from the files' own text.

    Reading only the CREATE was correct while one migration owned the table and
    silently wrong the moment a second one widened it: a model column added by
    0042 would then look like a column no migration ships, which is the exact
    failure the three-layer check exists to catch.
    """
    added: dict[str, tuple[str, bool]] = {}
    pattern = re.compile(
        rf"ALTER TABLE {table}\s+ADD COLUMN IF NOT EXISTS\s+([a-z_]+)\s+([^;]+?)\s*;",
        re.DOTALL,
    )
    for path in sorted(_VERSIONS.glob("0*.py")):
        for match in pattern.finditer(path.read_text(encoding="utf-8")):
            written = " ".join(match.group(2).split())
            added[match.group(1)] = (
                written.replace("NOT NULL", "").strip(),
                "NOT NULL" in written,
            )
    return added


def _shipped_columns() -> dict[str, tuple[str, bool]]:
    source = (_VERSIONS / "0040_pattern_episodes.py").read_text(encoding="utf-8")
    body = re.search(
        rf"CREATE TABLE IF NOT EXISTS {_TABLE} \((.*?)\);", source, re.DOTALL
    )
    assert body is not None, f"0040 no longer creates {_TABLE}"
    columns = _ddl_columns(body.group(1))
    columns.update(_added_columns(_TABLE))
    return columns


def test_the_migration_declares_every_column_the_model_does_with_the_same_type():
    """The other half of the same failure, one layer down. The check above
    cannot see the DDL, so a column on the model and absent from the migration
    passes it and still fails against a real database. Read the file text rather
    than executing `upgrade`, because that text is what ships.

    Types and nullability are compared too, which is the P2 gate's m1. Names
    alone left the guard green through a `JSONB`-to-`TEXT` change or a dropped
    `NOT NULL`, and neither of those is visible until production: the first
    stores `transitions` as a string nothing can query, and the second lets a
    row land with no verdict, which is the one column locked decision 3 is
    about. The three layers do agree today; what was missing was the guard's
    claim to prove it.
    """
    assert _shipped_columns() == _model_columns()


def test_the_observed_column_ships_in_a_migration():
    """EI-5a's column, and the one arm that fails if 0042 is never written.

    Kept separate from the agreement check above because the two fail for
    opposite reasons: that one says the model and the DDL disagree, this one
    says the column the detectors now fill has nowhere to land.
    """
    assert "observed" in _shipped_columns()


def test_the_migration_sits_on_the_chain_head_it_claims():
    path = (
        Path(__file__).resolve().parents[2]
        / "alembic"
        / "versions"
        / "0040_pattern_episodes.py"
    )
    source = path.read_text(encoding="utf-8")
    assert re.search(r'^revision(?::\s*str)?\s*=\s*"0040"', source, re.M)
    assert re.search(r'^down_revision.*=\s*"0039"', source, re.M)


# -- what the batch writer actually receives ---------------------------------


def test_every_verdict_reaches_the_writer():
    """The denominator only exists if the two failing verdicts are written too.
    Locked decision 3 again: a log of successes cannot produce a base rate."""
    writer = _FakeBatchWriter()
    for verdict in EpisodeVerdict:
        record_episode(_event(verdict), batch_writer=writer)
    assert [key for key, _ in writer.rows] == [_TABLE] * 3
    assert [row["verdict"] for _, row in writer.rows] == [
        "PROMOTED",
        "INVALIDATED",
        "EXPIRED",
    ]


def test_recording_is_suppressed_while_the_seeder_runs():
    """The seeder replays a bounded recent window on every restart, so an
    episode logged during seeding is logged again next restart. That double
    counts the exact base rate this table exists to measure, which is worse than
    losing the row. Every other persister here holds the same contract."""
    writer = _FakeBatchWriter()
    runtime_flags.set_seeding_active(True)
    record_episode(_event(), batch_writer=writer)
    assert writer.rows == []


def test_no_writer_is_not_an_error():
    """`batch_writer` is None wherever persistence is off, and the detector must
    not have to know that."""
    record_episode(_event(), batch_writer=None)


# -- the row has to carry its own fits ---------------------------------------


def test_the_transitions_reach_the_row_as_json_safe_data():
    """`transitions` holds datetimes, which JSONB cannot take. Unconverted they
    raise inside the flush, which is caught and logged, so the batch disappears
    with no traceback anywhere near the cause."""
    row = episode_event_to_row_dict(_event())
    json.dumps(row["transitions"])
    assert [phase for phase, _ in row["transitions"]] == [
        "ARMED",
        "BROKEN",
        "RECLAIMED",
    ]
    assert row["transitions"][0][1] == _OPENED.isoformat()


def test_the_priors_reach_the_row_as_json_safe_data():
    row = episode_event_to_row_dict(_event())
    json.dumps(row["priors"])
    assert row["priors"] == {"reclaim_window_s": 120, "min_sweep_depth": 150}


def test_the_observed_values_reach_the_row_as_json_safe_data():
    """`priors` says what the gate demanded and `observed` says what the tape
    supplied. A prior with no observation beside it makes DE-2 and DE-7 studies
    rather than queries: the log can say the bar was 5 ticks and not that the
    sweep ran 7.5, so no fit can move the bar."""
    row = episode_event_to_row_dict(_event())
    json.dumps(row["observed"])
    assert row["observed"] == {"penetration_ticks": 7.5}


def test_the_row_carries_every_field_a_base_rate_needs():
    """The arm the whole table exists for. Locked decision 3 requires DE-2, DE-5,
    DE-7 and DE-8 to be computable from this log ALONE, so anything missing here
    is a fit that cannot run without replaying tape that may no longer exist."""
    row = episode_event_to_row_dict(_event())
    assert row["episode_type"] == "STOP_RUN_RECLAIM"
    assert row["verdict"] == "PROMOTED"
    assert row["instrument"] == "GCM6"
    assert row["side"] == "LONG"
    assert row["level_price"] == 3408.0
    assert row["opened_at"] == _OPENED
    assert row["resolved_at"] == _OPENED + timedelta(seconds=90)
    assert row["duration_seconds"] == 90.0
    assert row["session_bucket"] == "ASIA"
    assert row["instant_regime"] == "LONG"
    assert row["confirmed_regime"] == "NEUTRAL"


def test_the_verdict_is_stored_as_text_not_as_the_enum_repr():
    """A str-Enum stringifies to `EpisodeVerdict.PROMOTED` in some paths and to
    `PROMOTED` in others. The column is TEXT, so pin which one lands."""
    row = episode_event_to_row_dict(_event(EpisodeVerdict.INVALIDATED))
    assert row["verdict"] == "INVALIDATED"
    assert isinstance(row["verdict"], str)
    assert type(row["verdict"]) is str
