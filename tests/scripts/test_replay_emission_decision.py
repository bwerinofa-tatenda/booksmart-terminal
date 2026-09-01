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
