"""C1 — ``python -m booksmart.monitoring`` resolves a .env-only BOOKSMART_PROFILE.

The watchdog resolves its product from BOOKSMART_PROFILE (monitoring/watchdog.py);
without ``load_dotenv()`` in ``monitoring/__main__.py`` a .env-only profile raises
in ``load_profile_from_env`` before the loop starts. Pinned mechanically: executing
the module as ``__main__`` (runpy — what ``-m`` does) must call
``dotenv.load_dotenv`` BEFORE ``run_watchdog``.
"""

from __future__ import annotations

import runpy
import sys


def test_monitoring_main_calls_load_dotenv_before_run_watchdog(monkeypatch):
    import dotenv

    import booksmart.monitoring.watchdog as watchdog_mod

    calls: list[str] = []
    monkeypatch.setattr(dotenv, "load_dotenv", lambda *a, **k: calls.append("dotenv"))

    async def _fake_run_watchdog():
        calls.append("watchdog")

    monkeypatch.setattr(watchdog_mod, "run_watchdog", _fake_run_watchdog)
    # A stale cached __main__ would skip re-execution — drop it first.
    sys.modules.pop("booksmart.monitoring.__main__", None)

    runpy.run_module("booksmart.monitoring", run_name="__main__")

    assert calls == ["dotenv", "watchdog"]
