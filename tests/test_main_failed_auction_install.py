"""FAILED_AUCTION's install from ``main``: once per phase, never across a roll.

``_install_session_references`` is module level so these reach it without
building ``main()``; the AST arms pin the call site, the roll reset and the
provider's construction inside ``main()``
(tasks/book1-route-a-plan-2026-09-27.md, D14, D15 and D18).
"""

from __future__ import annotations

import ast
import logging
from datetime import date, datetime, timezone
from pathlib import Path

from booksmart import main
from booksmart.main import _install_session_references

_NOW = datetime(2026, 9, 25, 13, 31, 30, tzinfo=timezone.utc)
_PHASE = (date(2026, 9, 25), True)
_REFS = ["a reference"]


class _Provider:
    def __init__(self, refs, on_call=None) -> None:
        self._refs = refs
        self._on_call = on_call
        self.phases: list[tuple[date, bool]] = []

    async def session_references(self, phase, now):
        self.phases.append(phase)
        if self._on_call is not None:
            self._on_call()
        return self._refs


class _Runner:
    def __init__(self, accepts: bool = True) -> None:
        self.instrument = "GCZ6"
        self._accepts = accepts
        self.installed: list[list] = []

    def set_references(self, refs, *, at):
        self.installed.append(refs)
        return self._accepts


async def test_a_new_phase_is_installed_and_returned():
    provider, runner = _Provider(_REFS), _Runner()
    assert await _install_session_references(provider, runner, None, _NOW) == _PHASE
    assert (provider.phases, runner.installed) == ([_PHASE], [_REFS])


async def test_an_installed_phase_is_not_read_again():
    provider, runner = _Provider(_REFS), _Runner()
    assert await _install_session_references(provider, runner, _PHASE, _NOW) == _PHASE
    assert (provider.phases, runner.installed) == ([], [])


async def test_a_store_not_ready_leaves_the_phase_to_the_next_tick():
    provider, runner = _Provider(None), _Runner()
    assert await _install_session_references(provider, runner, None, _NOW) is None
    assert runner.installed == []


async def test_a_refused_install_leaves_the_phase_to_the_next_tick():
    provider, runner = _Provider(_REFS), _Runner(accepts=False)
    assert await _install_session_references(provider, runner, None, _NOW) is None
    assert runner.installed == [_REFS]


class _RaisingProvider:
    async def session_references(self, phase, now):
        raise RuntimeError("the store is down")


async def test_a_read_that_raises_leaves_the_phase_to_the_next_tick():
    runner = _Runner()
    assert await _install_session_references(_RaisingProvider(), runner, None, _NOW) is None
    assert runner.installed == []


async def test_an_install_logs_its_event_key(caplog):
    caplog.set_level(logging.INFO)
    await _install_session_references(_Provider(_REFS), _Runner(), None, _NOW)
    assert any(r.getMessage().startswith("failed_auction.installed") for r in caplog.records)


async def test_references_read_before_a_roll_are_not_installed_after_it():
    runner = _Runner()

    def roll() -> None:
        runner.instrument = "GCG7"

    provider = _Provider(_REFS, on_call=roll)
    assert await _install_session_references(provider, runner, None, _NOW) is None
    assert runner.installed == []


def _function(name: str) -> ast.AsyncFunctionDef:
    tree = ast.parse(Path(main.__file__).read_text(encoding="utf-8"))
    return next(
        node for node in ast.walk(tree)
        if isinstance(node, ast.AsyncFunctionDef) and node.name == name
    )


def _nonlocals(node: ast.AST) -> set[str]:
    return {name for n in ast.walk(node) if isinstance(n, ast.Nonlocal) for name in n.names}


def test_a_roll_forgets_the_installed_phase():
    roll = _function("_on_instrument_change")
    cleared = [
        n for n in ast.walk(roll)
        if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "failed_auction_phase" for t in n.targets)
        and isinstance(n.value, ast.Constant) and n.value.value is None
    ]
    assert cleared, "_on_instrument_change never sets failed_auction_phase = None"
    assert "failed_auction_phase" in _nonlocals(roll)


def test_the_session_monitor_installs_and_keeps_the_phase():
    monitor = _function("session_monitor")
    called = {
        n.func.id for n in ast.walk(monitor)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
    }
    assert "_install_session_references" in called
    assert "failed_auction_phase" in _nonlocals(monitor)


def test_the_provider_is_built_without_the_heatmap_flag():
    built = next(
        n for n in ast.walk(_function("main"))
        if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "historical_level_provider" for t in n.targets)
    )
    assert not any(
        isinstance(n, ast.Attribute) and n.attr == "hilo_enabled" for n in ast.walk(built.value)
    )
