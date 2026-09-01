"""Tests for the read-only construction replay (Plan 4 §3.3).

Pins: the RO-refusal contract (BOOKSMART_RO_URL required, no DATABASE_URL /
other connection-env fallback), fixture-mode read-only behavior (ZERO DB access,
writes only the requested report), and report content (every §3.3 bullet plus
the limitations paragraph). No database is touched anywhere in this module.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

_REPO = Path(__file__).resolve().parents[2]
_SCRIPT = _REPO / "scripts" / "replay_signal_construction.py"
_FIXTURE = _REPO / "tests" / "fixtures" / "signal_construction_paths.json"


def _load_module():
    spec = importlib.util.spec_from_file_location("replay_signal_construction", _SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


replay = _load_module()


# ── outcome-sampling provenance ──────────────────────────────────────────────


def test_lifecycle_events_query_stays_within_one_product():
    """The trade-print query beside it binds `:instr` and this one did not, so a
    sibling's INVALIDATION was admitted as evidence that THIS observer
    terminalised.
    """
    assert "split_part(instrument, ':', 1) = split_part(:instr, ':', 1)" in (
        replay.LIFECYCLE_EVENTS_SQL
    )


def test_decision_json_query_stays_within_one_product():
    """The sibling of the lifecycle query above, and it was missed when that one
    was scoped. It picks the emission decision by ``signal_id = signal_code``
    alone, and a signal code carries no product component (D491), so the LATEST
    attempt under that code wins whichever product raised it. Measured against
    production 2026-09-01: 158 replayed signals resolve a decision and 43 of them
    (27%) take it from another product, which lands in the recipe counts, the
    construction primary reasons and every P2 R statistic.
    """
    assert "split_part(instrument, ':', 1) = split_part(:instr, ':', 1)" in (
        replay.DECISION_JSON_SQL
    )


def test_the_shadow_sweep_selects_the_column_its_de_dup_reads():
    """A surviving mutant, and the seam is what hid it.

    Dropping `instrument` from this SELECT leaves both behavioural arms green,
    because the stub row is a SimpleNamespace and carries the attribute whatever
    the query asked for. A database row does not: `arow.instrument` raises on
    the first shadow attempt, so the mutant is a crash in production and a pass
    in the suite.
    """
    assert "SELECT signal_id, signal_type, instrument, decision_json" in (
        replay.SHADOW_ATTEMPTS_SQL
    )


def test_trade_prints_query_reads_live_tape_only():
    """The F1 outcome sample must never be taken off a synthesised print.

    `public.trades` is not one population. The trade backfill writes repair rows
    derived from minute-bar OHLCV and stamps them `source='backfill_vp'`
    (D250), so a row can carry a price that never traded at that second: one
    print per minute, at a bar's open or close. This study reads prints to
    decide whether a signal reached its target or its stop, so an unfiltered
    read attributes an outcome to a price the tape never printed, and it does it
    silently because a synthetic row is a well-formed row.

    T24 Layer 1 makes that worse rather than better, which is why the filter
    lands with it: repairing the sub-ranges the old existence test discarded is
    exactly what puts synthetic rows into the ranges this study samples.
    """
    assert "source = 'live'" in replay.TRADE_PRINTS_SQL


def test_signals_query_excludes_episode_emissions():
    """`public.trades` is not one population, and neither is `signals`.

    The query's only filter is `signal_type IN ('LONG','SHORT')`, and
    `EpisodeEmission.to_signal` sets `signal_type` to the side, so every armed
    emission entered the run. `_record_from_db_row` then hardcodes
    `eligible: True` while the deliberately pathless payload makes `covered`
    False, which puts a row that can never carry a placement path into the
    §3.5 #3 coverage denominator and understates coverage. `_session_of`
    buckets it UNKNOWN, the same silent bucket F4 exists to remove.
    """
    from booksmart.signals.signal_code import not_episode_code_sql

    assert not_episode_code_sql("signal_code") in replay.SIGNALS_SQL


# ── RO connection guard ──────────────────────────────────────────────────────


def test_resolve_ro_dsn_requires_ro_url():
    with pytest.raises(replay.ReplayConfigError):
        replay.resolve_ro_dsn({})


def test_resolve_ro_dsn_refuses_database_url():
    with pytest.raises(replay.ReplayConfigError):
        replay.resolve_ro_dsn({"DATABASE_URL": "postgresql://rw@db/booksmart"})


def test_resolve_ro_dsn_refuses_database_url_even_with_ro_present():
    with pytest.raises(replay.ReplayConfigError):
        replay.resolve_ro_dsn(
            {
                "BOOKSMART_RO_URL": "postgresql://ro@db/booksmart",
                "DATABASE_URL": "postgresql://rw@db/booksmart",
            }
        )


def test_resolve_ro_dsn_accepts_only_ro_url():
    dsn = replay.resolve_ro_dsn({"BOOKSMART_RO_URL": "postgresql://ro@db/booksmart"})
    assert dsn == "postgresql://ro@db/booksmart"


def test_main_db_mode_refuses_without_ro_url(tmp_path, monkeypatch):
    monkeypatch.delenv("BOOKSMART_RO_URL", raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    out = tmp_path / "r.md"
    rc = replay.main(["--since", "2026-07-13T00:00:00Z", "--output", str(out)])
    assert rc == 2
    assert not out.exists()  # refused before any DB access / write


def test_main_db_mode_refuses_when_database_url_present(tmp_path, monkeypatch):
    monkeypatch.setenv("BOOKSMART_RO_URL", "postgresql://ro@db/booksmart")
    monkeypatch.setenv("DATABASE_URL", "postgresql://rw@db/booksmart")
    out = tmp_path / "r.md"
    rc = replay.main(["--since", "2026-07-13T00:00:00Z", "--output", str(out)])
    assert rc == 2
    assert not out.exists()


def test_main_db_mode_requires_since(tmp_path, monkeypatch):
    monkeypatch.setenv("BOOKSMART_RO_URL", "postgresql://ro@db/booksmart")
    out = tmp_path / "r.md"
    rc = replay.main(["--output", str(out)])
    assert rc == 2


# ── fixture mode (read-only, zero DB) ────────────────────────────────────────


def test_fixture_mode_writes_report_without_db(tmp_path, monkeypatch):
    # Even with a bogus DATABASE_URL in the environment, fixture mode never
    # inspects the environment or opens a connection — it just replays the file.
    monkeypatch.setenv("DATABASE_URL", "postgresql://should-never-be-read")
    monkeypatch.delenv("BOOKSMART_RO_URL", raising=False)
    out = tmp_path / "report.md"
    rc = replay.main(["--fixture", str(_FIXTURE), "--output", str(out)])
    assert rc == 0
    assert out.exists()
    text = out.read_text(encoding="utf-8")
    assert "placement path replay" in text


def test_fixture_report_contains_every_bullet(tmp_path):
    out = tmp_path / "report.md"
    report = replay.run_fixture(_FIXTURE, out)
    # sessions / decisions / recipe counts / construction reasons.
    assert "sessions: 2" in report
    assert "## Decisions" in report
    assert "## Recipe counts" in report
    assert "S3_TRAP_REVERSAL" in report
    assert "## Construction primary reasons" in report
    assert "H9_TARGET_UNSOURCED" in report
    assert "activation (entry touched): 4" in report
    assert "no-touch (ENTRY_NOT_TOUCHED): 1" in report
    assert "pre_entry_stop" in report
    # planned risk / T1 / P2 R / MFE / MAE / capture ratio.
    assert "planned risk" in report
    assert "P2 R" in report
    assert "MFE" in report and "MAE" in report
    assert "T1 capture ratio" in report
    # outcomes-by-recipe matrix + coverage + discrepancy. Coverage denominator
    # counts the pathless eligible signal (6/7) but excludes the shadow-only
    # attempt; the internally-consistent fixture has zero discrepancies.
    assert "## Outcomes by recipe" in report
    assert "## Sampler coverage" in report
    assert "coverage: 85.71%" in report
    assert "(6/7 eligible emitted signals)" in report
    assert "discrepancies >1 tick: 0" in report
    # limitations paragraph.
    assert "## Limitations" in report
    assert "not fills" in report
    assert "sub-second extrema" in report
    assert "causal profitability" in report


def test_fixture_report_matches_gate_grep(tmp_path):
    # Mirror the §3.4 gate: grep -c "MFE\|MAE\|activation\|STOP_HIT" >= 4.
    out = tmp_path / "report.md"
    report = replay.run_fixture(_FIXTURE, out)
    tokens = ("MFE", "MAE", "activation", "STOP_HIT")
    hits = sum(1 for line in report.splitlines() if any(tok in line for tok in tokens))
    assert hits >= 4


# ── pure replay correctness ──────────────────────────────────────────────────


def test_replay_one_activation_and_ladder_complete():
    record = {
        "signal_id": "010101NY1",
        "signal_type": "LONG",
        "tick": 0.5,
        "emitted_at": "2026-07-13T14:00:00+00:00",
        "entry_price": 100.5,
        "stop": 98.0,
        "targets": [102.0, 104.0],
        "entry_zone_low": 100.0,
        "entry_zone_high": 101.0,
        "recipe": "S1_DEFENDED_REVERSAL",
        "trades": [
            ["2026-07-13T14:00:00+00:00", 100.5],
            ["2026-07-13T14:00:01+00:00", 103.0],
            ["2026-07-13T14:00:02+00:00", 104.0],
        ],
        "payload_placement_path": None,
    }
    out = replay.replay_one(record)
    assert out["activated"] is True
    assert out["terminal_reason"] == replay.TERMINAL_TARGET_LADDER_COMPLETE
    assert out["t1_crossed"] is True
    assert out["mfe_points"] == 3.5  # 104 - 100.5
    assert out["covered"] is False  # no payload path present


def test_replay_one_flags_extrema_discrepancy():
    record = {
        "signal_id": "010101NY2",
        "signal_type": "LONG",
        "tick": 0.5,
        "emitted_at": "2026-07-13T14:00:00+00:00",
        "entry_price": 100.5,
        "stop": 90.0,
        "targets": [105.0],
        "entry_zone_low": 100.0,
        "entry_zone_high": 101.0,
        "trades": [
            ["2026-07-13T14:00:00+00:00", 100.5],
            ["2026-07-13T14:00:01+00:00", 99.0],  # replay min = 99.0
        ],
        # Payload claims a wildly different min ⇒ >1 tick discrepancy.
        "payload_placement_path": {"min_price": 80.0, "max_price": 100.5},
    }
    out = replay.replay_one(record)
    assert out["covered"] is True
    assert out["extrema_discrepancy"] is True


def test_replay_records_counts_pre_entry_stop():
    records = replay.load_fixture_records(_FIXTURE)
    replayed = replay.replay_records(records)
    pre = [
        r
        for r in replayed
        if r["terminal_reason"] == replay.TERMINAL_STOP_HIT and not r["activated"]
    ]
    assert len(pre) == 1
    # And zero replay-vs-payload discrepancies for the internally-consistent fixture.
    assert not any(r["extrema_discrepancy"] for r in replayed)


# ── F2: live lifecycle terminal alignment ────────────────────────────────────


def _fixture_summary(signal_id: str) -> dict:
    replayed = replay.replay_records(replay.load_fixture_records(_FIXTURE))
    return next(r for r in replayed if r["signal_id"] == signal_id)


def test_reversed_terminal_stops_replay_at_live_moment():
    # NY6 terminalised REVERSED at 14:05:03; a later 108.0 print (14:05:04) is
    # OUTSIDE the frozen window. The replay must stop AT the live terminal so its
    # extrema match the payload (no manufactured >1-tick discrepancy) and it
    # reports the REVERSED terminal (populating the reversed outcome column).
    ny6 = _fixture_summary("130726NY6")
    assert ny6["terminal_reason"] == replay.TERMINAL_REVERSED
    assert ny6["activated"] is True
    assert ny6["extrema_discrepancy"] is False
    assert ny6["mfe_points"] == 3.0  # 103 - 100, NOT 108 - 100 (post-terminal)

    report = replay.build_report(
        replay.replay_records(replay.load_fixture_records(_FIXTURE)),
        since=None,
        source="test",
    )
    # The reversed column of NY6's recipe row is populated.
    labels = [key for key, _ in replay._TERMINAL_LABELS]
    reversed_col = labels.index(replay.TERMINAL_REVERSED)
    row = next(
        line for line in report.splitlines() if line.startswith("| S1_DEFENDED_REVERSAL |")
    )
    cells = [c.strip() for c in row.strip("|").split("|")]
    assert int(cells[1 + reversed_col]) >= 1


# ── F3 / F5: coverage denominator + decision counts ──────────────────────────


def test_coverage_counts_pathless_eligible_but_excludes_shadow_only():
    # §3.5 #3 denominator = eligible emitted signals. A pathless eligible signal
    # stays in it (counted uncovered); a shadow-only attempt (eligible False) is
    # excluded from the coverage measure but still counted as a decision.
    records = [
        {
            "signal_id": "010101NY1", "signal_type": "LONG", "tick": 0.5,
            "decision_kind": "emitted", "emitted_at": "2026-07-13T14:00:00+00:00",
            "entry_price": 100.5, "stop": 98.0, "targets": [102.0],
            "entry_zone_low": 100.0, "entry_zone_high": 101.0,
            "trades": [["2026-07-13T14:00:00+00:00", 100.5]],
            "payload_placement_path": {"min_price": 100.5, "max_price": 100.5},
        },
        {
            "signal_id": "010101NY2", "signal_type": "LONG", "tick": 0.5,
            "decision_kind": "emitted", "payload_placement_path": None,
        },  # pathless eligible ⇒ coverage gap
        {
            "signal_id": "010101LON3", "signal_type": "SHORT", "tick": 0.5,
            "decision_kind": "shadow", "eligible": False,
            "recipe": "S3_TRAP_REVERSAL", "payload_placement_path": None,
        },  # shadow-only attempt ⇒ excluded from coverage
    ]
    replayed = replay.replay_records(records)
    report = replay.build_report(replayed, since=None, source="test")
    assert "coverage: 50.00%" in report          # 1 covered / 2 eligible
    assert "(1/2 eligible emitted signals)" in report
    assert "- shadow: 1" in report               # shadow-only still a decision
    assert "S3_TRAP_REVERSAL" in report          # ... and a recipe count


def test_fixture_shadow_only_attempt_in_decisions_and_recipes():
    replayed = replay.replay_records(replay.load_fixture_records(_FIXTURE))
    report = replay.build_report(replayed, since=None, source="test")
    # 5 emitted decisions; 3 shadow decisions incl. the shadow-only attempt LON8.
    assert "- emitted: 5" in report
    assert "- shadow: 3" in report
    # LON8's wrong-side-stop reason surfaces in the primary-reason counts.
    assert "H6_STOP_NOT_BEHIND_ANCHOR" in report
    # ... but LON8 is NOT a coverage gap (eligible False ⇒ denominator stays 7).
    assert "(6/7 eligible emitted signals)" in report


def test_session_of_reads_every_abbreviation_the_codes_can_carry():
    """A session this cannot parse is bucketed UNKNOWN, which is a silent bias.

    `_session_of` groups the study's per-session breakdown. Its regex is a hand
    copy of the one in `signals/repository.py` and carried the same omission:
    SYD, the 21:00-00:00 UTC killzone. The expected set is derived from
    `session_abbrev`, the only producer, so the copy cannot drift again quietly.
    """
    from booksmart.killzones.scheduler import _SESSION_START_HOUR_UTC
    from booksmart.signals.signal_code import session_abbrev

    for label in [*_SESSION_START_HOUR_UTC, "OFF_HOURS"]:
        abbrev = session_abbrev(label)
        assert replay._session_of(f"200626{abbrev}1") == abbrev
    assert replay._session_of("200626NOPE1") == "UNKNOWN"


# ── DB-mode bindings (recording stub, still zero database) ───────────────────


class _Result:
    def __init__(self, rows):
        self._rows = list(rows)

    def fetchall(self):
        return self._rows

    def fetchone(self):
        return self._rows[0] if self._rows else None


class _Conn:
    """Records every statement and its bound parameters; answers from a plan."""

    def __init__(self, plan):
        self._plan = plan
        self.calls: list[tuple[str, dict]] = []

    def execute(self, stmt, params=None):
        sql = " ".join(str(stmt).split())
        self.calls.append((sql, dict(params or {})))
        for needle, rows in self._plan:
            if needle in sql:
                return _Result(rows)
        return _Result([])

    def begin(self):
        return self

    def rollback(self):
        pass

    def close(self):
        pass


class _Engine:
    def __init__(self, conn):
        self._conn = conn

    def connect(self):
        return self._conn

    def dispose(self):
        pass


def test_every_per_signal_query_binds_the_row_s_own_instrument(tmp_path, monkeypatch):
    """The text assertions above cannot see a predicate bound to the wrong column.

    A scoped query bound to `signal_code` instead of `instrument` matches zero
    rows and reports every signal as pathless, which reads as a coverage collapse
    rather than as a wrong join. Two of the three per-signal queries carry this
    predicate and neither binding was reachable by a test, because DB mode opens
    a connection. This stub gives it one without a database.
    """
    import sqlalchemy

    instr = "GCZ6:COMEX"
    payload = {
        "timestamp": "2026-07-13T14:00:00+00:00",
        "entry_price": 100.5,
        "stop": 98.0,
        "targets": [{"price": 102.0}],
        "placement_path": {"entry_zone_low": 100.0, "entry_zone_high": 101.0},
    }
    conn = _Conn(
        [
            (
                "FROM booksmart_data.signals",
                [
                    SimpleNamespace(
                        signal_code="130726NY1",
                        instrument=instr,
                        payload=json.dumps(payload),
                        generated_at="2026-07-13T14:00:00+00:00",
                    )
                ],
            )
        ]
    )
    monkeypatch.setattr(sqlalchemy, "create_engine", lambda dsn: _Engine(conn))
    replay.run_db(
        "postgresql://ro@db/booksmart",
        "2026-07-13T00:00:00Z",
        tmp_path / "r.md",
        tick=0.10,
    )

    bound = {
        table: params
        for sql, params in conn.calls
        for table in ("signal_attempts", "signal_events", "FROM trades")
        if table in sql and "instr" in params
    }
    assert set(bound) == {"signal_attempts", "signal_events", "FROM trades"}
    for table, params in bound.items():
        assert params["instr"] == instr, table


def test_a_sibling_s_emission_does_not_swallow_this_product_s_shadow(
    tmp_path, monkeypatch
):
    """The de-dup at the shadow sweep, and it is the one scoping this file missed.

    The population query spanning products is correct and deliberate: the study
    is a desk-wide one. The set built from it is not, because it holds bare
    signal codes and a code carries no product component (D491). So a GC attempt
    that never emitted is dropped as `a retry that later emitted` on the strength
    of an ES emission that shares its code, and it leaves the recipe and
    primary-reason counts entirely.

    Latent rather than active: of 116 shadow attempts in production on
    2026-09-01, none share a code with any emitted signal. It is pinned here
    because the collision is invisible in the report when it does happen.
    """
    import sqlalchemy

    code = "130726NY1"
    captured: dict = {}
    real_replay = replay.replay_records

    def _spy(records):
        captured["records"] = records
        return real_replay(records)

    monkeypatch.setattr(replay, "replay_records", _spy)
    conn = _Conn(
        [
            (
                "FROM booksmart_data.signals",
                [
                    SimpleNamespace(
                        signal_code=code,
                        instrument="ESU6:CME",
                        payload=None,
                        generated_at="2026-07-13T14:00:00+00:00",
                    )
                ],
            ),
            (
                "SELECT signal_id, signal_type",
                [
                    SimpleNamespace(
                        signal_id=code,
                        signal_type="LONG",
                        instrument="GCZ6:COMEX",
                        decision_json=json.dumps({"recipe": "VP_RECLAIM"}),
                    )
                ],
            ),
        ]
    )
    monkeypatch.setattr(sqlalchemy, "create_engine", lambda dsn: _Engine(conn))
    replay.run_db(
        "postgresql://ro@db/booksmart",
        "2026-07-13T00:00:00Z",
        tmp_path / "r.md",
        tick=0.10,
    )

    shadows = [r for r in captured["records"] if r["decision_kind"] == "shadow"]
    assert [r["signal_id"] for r in shadows] == [code]


def test_this_product_s_own_emission_still_swallows_its_retry(tmp_path, monkeypatch):
    """The control, and without it the arm above passes on a de-dup that never
    fires at all: an attempt that later emitted would be counted twice, once as
    the emitted signal and once as a shadow that never happened.

    The two tables spell the instrument differently and that is why the product
    is compared rather than the label. Measured in production 2026-09-01 over 30
    days, `signals` carries both `GCZ6` (3 rows) and `GCZ6:COMEX` (53), while
    `signal_attempts` carries only the qualified form, so a comparison of the
    raw strings would swallow nothing on 11 signal rows of 143.
    """
    import sqlalchemy

    code = "130726NY1"
    captured: dict = {}
    real_replay = replay.replay_records

    def _spy(records):
        captured["records"] = records
        return real_replay(records)

    monkeypatch.setattr(replay, "replay_records", _spy)
    conn = _Conn(
        [
            (
                "FROM booksmart_data.signals",
                [
                    SimpleNamespace(
                        signal_code=code,
                        instrument="GCZ6",
                        payload=None,
                        generated_at="2026-07-13T14:00:00+00:00",
                    )
                ],
            ),
            (
                "SELECT signal_id, signal_type",
                [
                    SimpleNamespace(
                        signal_id=code,
                        signal_type="LONG",
                        instrument="GCZ6:COMEX",
                        decision_json=json.dumps({"recipe": "VP_RECLAIM"}),
                    )
                ],
            ),
        ]
    )
    monkeypatch.setattr(sqlalchemy, "create_engine", lambda dsn: _Engine(conn))
    replay.run_db(
        "postgresql://ro@db/booksmart",
        "2026-07-13T00:00:00Z",
        tmp_path / "r.md",
        tick=0.10,
    )

    assert [r for r in captured["records"] if r["decision_kind"] == "shadow"] == []
