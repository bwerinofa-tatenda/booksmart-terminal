"""Tests for the read-only emission-decision replay (Plan 1 §C).

Pins the population the replay reads. No database is touched here.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parents[2]
_SCRIPT = _REPO / "scripts" / "replay_emission_decision.py"


def _load_module():
    spec = importlib.util.spec_from_file_location("replay_emission_decision", _SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


replay = _load_module()


def test_fetch_query_excludes_episode_emissions():
    """The query had no `WHERE` clause at all, so it read every row of `signals`.

    An episode emission is in that table and is not an AI signal: it carries
    `confidence='LOW'`, no bias payload and no `signal_attempts` row to join,
    so it entered the emission-decision replay as a signal whose inputs all
    came from the panel-None fallback. The replay's whole product is a
    tier-versus-outcome comparison, so a population it cannot produce a
    decision for is not a null result, it is a wrong denominator.
    """
    from booksmart.signals.signal_code import not_episode_code_sql

    assert not_episode_code_sql("s.signal_code") in replay._FETCH_SQL


def test_both_laterals_join_within_one_product():
    """The outer query is cross-product on purpose and `signal_code` collides,
    so a lateral matching on the code alone reaches a sibling's row.

    Asserted on the SQL text because no seam sits below it: LATERAL, split_part
    and interval arithmetic mean no in-process database can run this, and the
    module touches none.
    """
    for alias in ("ev", "a"):
        assert (
            f"split_part({alias}.instrument, ':', 1) = split_part(s.instrument, ':', 1)"
            in replay._FETCH_SQL
        )


def test_replay_measures_the_floor_in_the_tick_the_ladder_was_built_with(monkeypatch):
    """H4 multiplies min_t1_ticks by a tick, so both have to come from one object.

    In the ladder's 0.25 tick the 30-tick floor is 7.50 points and this 4.00-point
    stop sits under it. Read in GC's 0.10 ProductSpec tick the floor is 3.00, and
    the replay counts a row the live gate would have rejected.
    """
    from dataclasses import replace

    from booksmart.signals.construction import locked_construction_params

    params = replace(locked_construction_params("GC"), tick=0.25, min_t1_ticks=30)
    monkeypatch.setattr(replay, "locked_construction_params", lambda product: params)
    row = {
        "payload": {
            "signal_type": "LONG",
            "entry_price": 3373.0,
            "stop_loss": 3369.0,
            "targets": [{"price": 3381.0}, {"price": 3385.0}],
        },
        "signal_type": "LONG",
        "proxy_close": 3373.0,
        "instrument": "GCZ6:COMEX",
        "attempt_bias_status": None,
        "attempt_veto_reason": None,
    }

    inputs, _ = replay._build_inputs(row)
    decision = replay.decide_emission(inputs, replay.EmissionParams())

    assert decision.primary_reason == "H4_RISK_UNDER_MIN_T1", (
        "a 4.00-point GC stop under a 7.50-point floor should fail H4, "
        f"got {decision.primary_reason} with gates {decision.gates}"
    )
