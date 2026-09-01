"""The gate decision reaches a table, not only a log line (EI-5b).

The only record of what the gate decided is an ``episodes.emission_check`` line
in a rotating docker log, which hands back a stale file once a request runs past
the current one. Every threshold fit is computed from that record, so a record
that cannot be re-read is a fit that cannot be re-run.

The three-layer agreement is the episode log's, for its reason: a row key with
no column fails at the first flush as ``recorder.batch_write_failed`` and takes
the batch with it. The load-bearing arms are the ones on the priors, because a
row carrying only the verdict cannot be pooled across a change to the half-life
or the freshness window, and the work order already plans to move one.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

import booksmart.core.runtime_flags as runtime_flags
from booksmart.core.models import GateDecisionLogModel, gate_decision_to_row_dict
from booksmart.episodes.events import EpisodeVerdict
from booksmart.episodes.ledger import EmissionDecision, EvidenceContribution
from booksmart.episodes.store import record_gate_decision
from booksmart.recorder.batch_writer import _TABLES

from .ddl_reader import chain_link, model_columns, reverses, shipped_columns

_AT = datetime(2026, 4, 14, 14, 30, 0, tzinfo=timezone.utc)
_TABLE = "ledger_gate_decisions"

# The shipped ledger settings. Named rather than inlined so an arm asserting a
# prior reached the row cannot be read as asserting the prior's value.
_HALF_LIFE_S = 1800.0
_WINDOW_S = 900.0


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


def _confirmation(*, age_s: float = 240.0) -> EvidenceContribution:
    return EvidenceContribution(
        at=_AT - timedelta(seconds=age_s),
        weight=0.10,
        episode_type="STOP_RUN_RECLAIM",
        side="LONG",
        verdict=EpisodeVerdict.PROMOTED,
        level_price=3408.0,
    )


def _decision(
    *,
    emit: bool = True,
    enabled: bool = True,
    conviction: float = 0.42,
    raw_conviction: float | None = None,
    threshold: float = 0.36,
    conviction_met: bool = True,
    fresh: EvidenceContribution | None = None,
    confirmation_is_new: bool = True,
) -> EmissionDecision:
    return EmissionDecision(
        side="LONG",
        at=_AT,
        emit=emit,
        enabled=enabled,
        conviction=conviction,
        # `conviction = min(1.0, max(0.0, raw))`, so an unsaturated decision has
        # the two equal and a caller that moves one alone would state a pair the
        # ledger cannot produce.
        raw_conviction=conviction if raw_conviction is None else raw_conviction,
        threshold=threshold,
        conviction_met=conviction_met,
        fresh_confirmation=_confirmation() if fresh is None else fresh,
        freshness_window_s=_WINDOW_S,
        confirmation_is_new=confirmation_is_new,
    )


def _row(decision: EmissionDecision | None = None) -> dict:
    return gate_decision_to_row_dict(
        decision if decision is not None else _decision(),
        instrument="GCZ6:COMEX",
        decay_half_life_s=_HALF_LIFE_S,
    )


# -- the three layers have to agree ------------------------------------------


def test_the_row_dict_writes_only_columns_the_model_has():
    columns = {c.name for c in GateDecisionLogModel.__table__.columns}
    unknown = set(_row()) - columns
    assert not unknown, f"row keys with no column on {_TABLE}: {sorted(unknown)}"


def test_every_column_the_model_has_is_filled_except_the_two_the_database_fills():
    """The other direction, and it is the one that catches a DROPPED key.

    The assertion above sees a key with no column and cannot see a column with no
    key, so deleting a field from the row dict passes it: the column ships, the
    table has it, and every row is NULL. The allowlist is the point rather than
    an exemption, because a third name added to it is a justification somebody
    has to write down.
    """
    columns = {c.name for c in GateDecisionLogModel.__table__.columns}
    assert columns - set(_row()) == {"id", "created_at"}


def test_the_table_key_resolves_to_the_model():
    assert _TABLES[_TABLE] is GateDecisionLogModel
    assert GateDecisionLogModel.__tablename__ == _TABLE


def test_the_migration_declares_every_column_the_model_does_with_the_same_type():
    assert shipped_columns(_TABLE) == model_columns(GateDecisionLogModel)


def test_the_migration_sits_on_the_chain_head_it_claims():
    assert chain_link("0043_ledger_gate_decisions.py") == ("0043", "0042")


def test_the_migration_undoes_everything_it_creates():
    """Every other check in this file reads `upgrade` alone, so a downgrade body
    replaced by `pass` leaves the whole suite green (council V8). A downgrade is
    a manual operation here, which is exactly why it gets no rehearsal: the one
    time it runs, whatever it forgot is still on the table."""
    assert reverses("0043_ledger_gate_decisions.py") == {
        _TABLE,
        "ix_ledger_gate_decisions_at",
        "ix_ledger_gate_decisions_lookup",
    }


# -- what the batch writer actually receives ---------------------------------


def test_a_decision_that_did_not_arm_is_written_too():
    """The denominator, the same argument the episode log's three verdicts make.

    A table holding only the decisions that armed cannot say how often the gate
    was reached and refused, which is the whole question a threshold fit asks.
    """
    writer = _FakeBatchWriter()
    record_gate_decision(
        _decision(emit=False, conviction=0.10, conviction_met=False),
        instrument="GCZ6:COMEX",
        decay_half_life_s=_HALF_LIFE_S,
        batch_writer=writer,
    )
    ((table_key, row),) = writer.rows
    assert table_key == _TABLE
    assert row["emit"] is False


def test_recording_is_suppressed_while_the_seeder_runs():
    """The seeder replays a bounded recent window on every restart, so a
    decision logged during seeding is logged again next restart and double
    counts in exactly the fit this table exists to serve."""
    writer = _FakeBatchWriter()
    runtime_flags.set_seeding_active(True)
    record_gate_decision(
        _decision(),
        instrument="GCZ6:COMEX",
        decay_half_life_s=_HALF_LIFE_S,
        batch_writer=writer,
    )
    assert writer.rows == []


def test_no_writer_is_not_an_error():
    record_gate_decision(
        _decision(),
        instrument="GCZ6:COMEX",
        decay_half_life_s=_HALF_LIFE_S,
        batch_writer=None,
    )


# -- the row has to carry its own fits ---------------------------------------


def test_the_three_limbs_of_the_gate_are_separately_queryable():
    """`emit` is an AND over three independent conditions, and a row carrying
    only the result cannot say which one refused. The prose in `reason` says it
    and is not queryable; these three are."""
    row = _row(_decision(emit=False, confirmation_is_new=False))
    assert row["conviction_met"] is True
    assert row["confirmation_is_new"] is False
    assert row["fresh_type"] == "STOP_RUN_RECLAIM"
    assert row["emit"] is False
    assert row["enabled"] is True


def test_the_row_carries_the_priors_that_produced_it():
    """The post-deploy work order already plans to move the half-life. Without
    these two on the row, decisions either side of that change pool silently
    and the re-fit is computed over two different generating processes."""
    row = _row()
    assert row["decay_half_life_s"] == _HALF_LIFE_S
    assert row["freshness_window_s"] == _WINDOW_S
    assert row["threshold"] == 0.36


def test_the_row_keeps_the_uncapped_score_beside_the_capped_one():
    """The two columns are equal everywhere except at the cap, which is the only
    regime in which the second one earns its place: a threshold fit needs to know
    how far past 1.0 the evidence actually reached, and `conviction` has already
    thrown that away. Every other arm here uses an unsaturated decision, where the
    pair is equal and a writer that swapped them would look identical.
    """
    row = _row(_decision(conviction=1.0, raw_conviction=1.30))
    assert row["conviction"] == pytest.approx(1.0)
    assert row["raw_conviction"] == pytest.approx(1.30)


def test_the_confirmation_age_is_what_the_tape_gave_not_the_window_it_cleared():
    """`observed` beside `priors` again, one table over. The window says a
    confirmation had 900s to be inside; the age says it arrived at 240s. Only
    the second can say whether the window is anywhere near where it should be.
    """
    row = _row(_decision(fresh=_confirmation(age_s=240.0)))
    assert row["fresh_age_s"] == pytest.approx(240.0)


def test_a_decision_with_no_confirmation_carries_no_age():
    """NULL is the measurement: nothing confirmed, so nothing has an age. A
    zero here would read as a confirmation landing on the same tick."""
    row = _row(_decision(emit=False, fresh=_confirmation(age_s=0.0)))
    assert row["fresh_age_s"] == pytest.approx(0.0)

    bare = EmissionDecision(
        side="SHORT",
        at=_AT,
        emit=False,
        enabled=True,
        conviction=0.50,
        raw_conviction=0.50,
        threshold=0.36,
        conviction_met=True,
        fresh_confirmation=None,
        freshness_window_s=_WINDOW_S,
    )
    row = _row(bare)
    assert row["fresh_age_s"] is None
    assert row["fresh_type"] is None


def test_the_stamp_is_the_exchange_stamp_the_decision_was_computed_at():
    """Not the wall clock the row is written at. `created_at` is that, and the
    two disagree by the whole of the batch flush interval, which is what a join
    back to the episode row turns on."""
    row = _row()
    assert row["at"] == _AT
    assert "created_at" not in row


def test_the_reason_rides_along_as_written():
    """The prose is the one field that survives a limb being added later, so it
    is worth storing even though the booleans above supersede it today."""
    row = _row(_decision(emit=False, conviction=0.10, conviction_met=False))
    assert row["reason"] == "conviction 0.10 below 0.36"


def test_the_instrument_is_the_one_passed_not_one_derived_here():
    """The ledger's instrument, not the runner's. A line naming a retired
    contract is how a failed rebind becomes visible, and deriving the label
    here would erase exactly that."""
    row = _row()
    assert row["instrument"] == "GCZ6:COMEX"
    assert row["side"] == "LONG"
