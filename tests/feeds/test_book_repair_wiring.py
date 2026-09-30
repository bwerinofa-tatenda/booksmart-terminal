"""Wiring for the mid-session book repair: `_start_book_repair` and its call sites.

The helper owns `create_task` and the callback attach, so its arguments are
driven. The call site and the two cancels sit inside `main()`, which no test can
construct, so those are read off the AST, as `test_book_reseed_wiring.py` does.
"""

from __future__ import annotations

import ast
import asyncio
from pathlib import Path
from types import SimpleNamespace

import pytest

from booksmart.config import FeedMode

SYMBOL = "GCZ6"


def _settings(**overrides) -> SimpleNamespace:
    values = {
        "feed_mode": FeedMode.NATS,
        "book_reseed_enabled": True,
        "book_reseed_timeout_seconds": 45.0,
        "book_reseed_delay_ms": 250,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def _product_spec() -> SimpleNamespace:
    return SimpleNamespace(tick_size=0.1, exchange="COMEX", root_symbol="GC")


def _status() -> dict:
    return {"event_queue_depth": 7, "dropped_from_queue_by_type": {"mbp": 3, "bbo": 11}}


def _feed(*, client: object | None = object()) -> SimpleNamespace:
    return SimpleNamespace(nats_client=client, get_status=_status)


def _start(**overrides):
    from booksmart import main

    kwargs = {
        "feed": _feed(),
        "order_book": object(),
        "settings": _settings(),
        "product_spec": _product_spec(),
        "symbol": lambda: SYMBOL,
    }
    kwargs.update(overrides)
    return main._start_book_repair(**kwargs)


def _main_tree() -> ast.Module:
    from booksmart import main

    return ast.parse(Path(main.__file__).read_text(encoding="utf-8"))


def _is_cancel_of(node: ast.AST, name: str) -> bool:
    return (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "cancel"
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == name
    )


def test_no_repair_when_the_feed_mode_is_not_nats() -> None:
    assert _start(settings=_settings(feed_mode=FeedMode.SYNTHETIC)) is None


def test_no_repair_when_there_is_no_nats_client() -> None:
    assert _start(feed=_feed(client=None)) is None


async def test_no_repair_when_the_reseed_lever_is_disabled() -> None:
    task = _start(settings=_settings(book_reseed_enabled=False))
    if task is not None:
        task.cancel()
    assert task is None, "book_reseed_enabled=false must stop the repair loop too"


async def test_started_repair_carries_its_live_arguments(monkeypatch) -> None:
    import booksmart.feeds.book_reseed as book_reseed

    seen: dict[str, object] = {}

    async def fake_repair(nats_client, order_book, symbol, exchange, **kwargs):
        seen.update(nats_client=nats_client, order_book=order_book)
        seen.update(symbol=symbol, exchange=exchange, **kwargs)

    monkeypatch.setattr(book_reseed, "repair_book_seed", fake_repair)

    client, book = object(), object()
    task = _start(feed=_feed(client=client), order_book=book)
    assert task is not None
    await task

    assert seen["nats_client"] is client
    assert seen["order_book"] is book
    assert seen["symbol"]() == SYMBOL
    assert seen["exchange"] == "COMEX"
    assert seen["pressure"]() == (7, 3), "pressure must be (queue depth, MBP evictions)"
    assert seen["timeout_s"] == 45.0
    assert seen["delay_ms"] == 250
    assert seen["tick_size"] == 0.1


async def test_started_repair_attaches_the_callback_it_is_given(monkeypatch) -> None:
    import booksmart.feeds.book_reseed as book_reseed

    async def dying(*args, **kwargs):
        raise RuntimeError("repair died at 14:44")

    monkeypatch.setattr(book_reseed, "repair_book_seed", dying)

    seen: list[object] = []
    task = _start(done_callback=seen.append)
    with pytest.raises(RuntimeError):
        await task
    await asyncio.sleep(0)

    assert seen == [task]


def test_disconnect_cancels_the_repair_task() -> None:
    fns = [
        node
        for node in ast.walk(_main_tree())
        if isinstance(node, ast.AsyncFunctionDef) and node.name == "disconnect_market_feeds"
    ]
    assert len(fns) == 1, f"expected one disconnect_market_feeds, found {len(fns)}"
    cancels = [node for node in ast.walk(fns[0]) if _is_cancel_of(node, "book_repair_task")]
    assert len(cancels) == 1, "disconnect_market_feeds does not cancel book_repair_task"


def test_shutdown_cancels_the_repair_task() -> None:
    finals = [
        node.finalbody
        for node in ast.walk(_main_tree())
        if isinstance(node, ast.Try)
        and any(_is_cancel_of(n, "feed_task") for s in node.finalbody for n in ast.walk(s))
    ]
    assert len(finals) == 1, f"expected one shutdown finally, found {len(finals)}"
    cancels = [n for s in finals[0] for n in ast.walk(s) if _is_cancel_of(n, "book_repair_task")]
    assert len(cancels) == 1, "main()'s shutdown finally does not cancel book_repair_task"


def test_the_repair_call_site_holds_the_task_and_reads_the_symbol_late() -> None:
    tree = _main_tree()
    calls = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "_start_book_repair"
    ]
    assert len(calls) == 1, f"expected one call site, found {len(calls)}"

    held = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Assign) and node.value is calls[0]
    ]
    targets = [t.id for node in held for t in node.targets if isinstance(t, ast.Name)]
    assert targets == ["book_repair_task"], f"the task is held in {targets}, not book_repair_task"

    symbol = {kw.arg: kw.value for kw in calls[0].keywords}.get("symbol")
    assert isinstance(symbol, ast.Lambda), (
        "symbol must be a lambda read when the request fires; a roll rebinds active_symbol"
    )
    assert not symbol.args.args
    assert isinstance(symbol.body, ast.Name) and symbol.body.id == "active_symbol"
