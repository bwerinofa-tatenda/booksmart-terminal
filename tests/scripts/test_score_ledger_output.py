"""The ledger-output scorer's own tests.

Loaded by path and registered in ``sys.modules`` before exec, following
``test_replay_ledger.py`` next door.
"""

from __future__ import annotations

import importlib.util
import sys
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from booksmart.episodes.events import EpisodeEvent, EpisodeVerdict
from booksmart.episodes.ledger import LedgerConfig

_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "score_ledger_output.py"
_spec = importlib.util.spec_from_file_location("score_ledger_output", _SCRIPT)
assert _spec and _spec.loader
S = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = S
_spec.loader.exec_module(S)

GC = "GCZ6"
T0 = datetime(2026, 9, 1, 12, 0, tzinfo=timezone.utc)


def _event(episode_type, side, verdict, at, instrument=GC):
    return EpisodeEvent(
        episode_type=episode_type,
        instrument=instrument,
        side=side,
        level_price=3400.0,
        verdict=verdict,
        opened_at=at - timedelta(minutes=5),
        resolved_at=at,
        session_bucket="RTH",
        instant_regime="BALANCED",
        confirmed_regime="BALANCED",
    )


def test_the_configs_come_from_the_profiles_templates(tmp_path, monkeypatch):
    template = tmp_path / "probe.yaml"
    template.write_text("episodes:\n  conviction_threshold: 0.77\n", encoding="utf-8")
    monkeypatch.setattr(S, "template_path_by_product", lambda: {"GC": template})
    configs = S.shipped_configs()
    assert list(configs) == ["GC"]
    assert configs["GC"].conviction_threshold == 0.77


def test_the_shipped_regime_files_a_promoted_break_accept_on_its_own_side():
    events = [_event("BREAK_ACCEPT", "LONG", EpisodeVerdict.PROMOTED, T0)]
    configs = S.shipped_configs()
    (anchor,) = S.replay_regime(events, lambda event: event, configs)
    assert anchor.side == "LONG"
    assert anchor.conviction == pytest.approx(configs["GC"].weight_for("BREAK_ACCEPT"))


def test_the_fade_flag_replays_what_the_flip_transform_scored():
    events = [
        _event("STOP_RUN_RECLAIM", "SHORT", EpisodeVerdict.PROMOTED, T0),
        _event("BREAK_ACCEPT", "LONG", EpisodeVerdict.PROMOTED, T0 + timedelta(seconds=60)),
        _event("BREAK_ACCEPT", "SHORT", EpisodeVerdict.INVALIDATED, T0 + timedelta(seconds=120)),
        _event("BREAK_ACCEPT", "LONG", EpisodeVerdict.EXPIRED, T0 + timedelta(seconds=180)),
    ]
    # Filing is forced on because the subject IS a filed BREAK_ACCEPT. On the
    # shipped default (D581) the type files nothing and both routes go empty.
    faded = {
        "GC": LedgerConfig(
            conviction_threshold=0.05, fade_promoted_break_accept=True, file_break_accept=True
        )
    }
    flipped = {
        "GC": LedgerConfig(
            conviction_threshold=0.05, fade_promoted_break_accept=False, file_break_accept=True
        )
    }
    got = S.replay_regime(events, lambda event: event, faded)
    flipped_got = S.replay_regime(events, S._flip_promoted_break_accept, flipped)
    assert [a.side for a in got] == ["SHORT", "SHORT", "SHORT", "LONG"]
    # Both routes agree on an empty fixture too, so equality alone cannot tell
    # that the subject was replayed at all. This is what makes it non-vacuous.
    assert got[1].conviction > got[0].conviction, (
        "the promoted BREAK_ACCEPT filed nothing, so the equality below is comparing "
        f"two BREAK_ACCEPT-free replays; convictions were {[a.conviction for a in got]}"
    )
    assert got == flipped_got


def _replay(name, events):
    transform, overrides = S.REGIMES[name]
    return S.replay_regime(events, transform, S.overridden(S.shipped_configs(), overrides))


def test_the_d581_arms_fade_a_promoted_break_accept_with_filing_on_and_off():
    events = [_event("BREAK_ACCEPT", "LONG", EpisodeVerdict.PROMOTED, T0)]
    weight = S.shipped_configs()["GC"].weight_for("BREAK_ACCEPT")
    (a,) = _replay("d581_a", events)
    (b,) = _replay("d581_b", events)
    assert (a.side, a.conviction) == ("SHORT", pytest.approx(weight)), "(a) files the fade"
    assert (b.side, b.conviction) == ("SHORT", 0.0), "(b) evaluates the fade, files nothing"


def test_the_fix_arm_files_absorption_and_a_held_level_against_their_side():
    minute = timedelta(seconds=60)
    held = replace(
        _event("LEVEL_RESOLUTION", "LONG", EpisodeVerdict.PROMOTED, T0 + minute),
        transitions=(("CONTESTED", T0), ("DEFENDED_ONCE", T0), ("RESOLVED_HOLD", T0 + minute)),
    )
    broken = replace(
        _event("LEVEL_RESOLUTION", "SHORT", EpisodeVerdict.PROMOTED, T0 + 2 * minute),
        transitions=(("CONTESTED", T0), ("RESOLVED_BREAK", T0 + 2 * minute)),
    )
    events = [
        _event("FLOW_ABSORPTION", "SHORT", EpisodeVerdict.PROMOTED, T0),
        held,
        broken,
        _event("FLOW_ABSORPTION", "LONG", EpisodeVerdict.INVALIDATED, T0 + 3 * minute),
    ]
    assert [a.side for a in _replay("d581_a", events)] == ["SHORT", "LONG", "SHORT", "LONG"]
    assert [a.side for a in _replay("d581_a_fix", events)] == ["LONG", "SHORT", "SHORT", "SHORT"]
