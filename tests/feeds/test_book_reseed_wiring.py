"""Red tests for C3 step 11's main.py wiring, against `_start_book_reseed`.

Step 10 pinned the coroutine. This pins the decision to CALL it, which is a
separate behaviour and failed separately in this repo before: `_start_column_sampler`'s
own docstring records that a helper returning a bare task and leaving the
attach to `main()` let three call-site mutations survive the entire suite,
discarding the handle among them. So the helper owns `asyncio.create_task` and
the done-callback attach, and every argument it binds is driven rather than
read off the source.

The last test here IS a source test and that is deliberate. The drain event has
to be set as the first statement of `process_feed`, and `process_feed` is a
closure inside a 4,500-line `main()` that no test can construct. Nothing
functional can reach it. It reads the AST rather than the text, so a decoy
comment or a reflowed line cannot satisfy it, which is the m13 lesson applied
one level up.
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
        "book_reseed_wait_seconds": 5.0,
        "book_reseed_timeout_seconds": 30.0,
        "book_reseed_delay_ms": 500,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def _product_spec() -> SimpleNamespace:
    # 0.1 and COMEX, so a hardcoded 0.25 or CME fails rather than passing.
    return SimpleNamespace(tick_size=0.1, exchange="COMEX", root_symbol="GC")


def _feed(*, client: object | None = object()) -> SimpleNamespace:
    return SimpleNamespace(nats_client=client)


def test_no_task_when_the_feed_mode_is_not_nats() -> None:
    """The bridge is the only thing that can cycle a Rithmic subscription.

    Synthetic and replay never reach it, so a task started there would sit for
    its whole timeout and log a re-seed failure against a feed that has no
    bridge to fail.
    """
    from booksmart import main

    task = main._start_book_reseed(
        feed=_feed(),
        order_book=object(),
        settings=_settings(feed_mode=FeedMode.SYNTHETIC),
        product_spec=_product_spec(),
        symbol=SYMBOL,
        drain_live=asyncio.Event(),
    )

    assert task is None


def test_no_task_when_there_is_no_nats_client() -> None:
    """NATS mode is not the same fact as a connected client."""
    from booksmart import main

    task = main._start_book_reseed(
        feed=_feed(client=None),
        order_book=object(),
        settings=_settings(),
        product_spec=_product_spec(),
        symbol=SYMBOL,
        drain_live=asyncio.Event(),
    )

    assert task is None


async def test_started_reseed_carries_its_live_arguments(monkeypatch) -> None:
    """Every argument the helper binds, driven through a double.

    Three of these are silent rather than loud if bound wrong. The exchange is
    keyed on by the bridge together with the symbol, so a hardcoded CME asks it
    to cycle a subscription it does not hold and the reply is a no-op the
    caller cannot see. The tick size scales the near-mid band, so a hardcoded
    0.25 reports GC's geometry 2.5x wide and D7's harvest reads it as fact. The
    delay is D279's whole finding: at 0 the resubscribe takes effect and no
    image arrives, and the stream stays live and looks healthy.
    """
    import booksmart.feeds.book_reseed as book_reseed
    from booksmart import main

    seen: dict[str, object] = {}

    async def fake_ensure(nats_client, order_book, symbol, exchange, **kwargs):
        seen["nats_client"] = nats_client
        seen["order_book"] = order_book
        seen["symbol"] = symbol
        seen["exchange"] = exchange
        seen.update(kwargs)

    monkeypatch.setattr(book_reseed, "ensure_book_seeded", fake_ensure)

    client, book, drain = object(), object(), asyncio.Event()
    task = main._start_book_reseed(
        feed=_feed(client=client),
        order_book=book,
        settings=_settings(),
        product_spec=_product_spec(),
        symbol=SYMBOL,
        drain_live=drain,
    )
    assert task is not None
    await task

    assert seen["nats_client"] is client
    assert seen["order_book"] is book
    assert seen["symbol"] == SYMBOL
    assert seen["exchange"] == "COMEX"
    assert seen["drain_live"] is drain
    assert seen["wait_s"] == 5.0
    assert seen["timeout_s"] == 30.0
    assert seen["delay_ms"] == 500
    assert seen["enabled"] is True
    assert seen["tick_size"] == 0.1


async def test_the_enabled_flag_reaches_the_coroutine(monkeypatch) -> None:
    """The operator's off switch is passed through, not resolved here.

    The coroutine owns the early return, which step 10 pins. What this rules
    out is the helper reading the flag itself and starting a task regardless,
    which would leave the flag looking wired while doing nothing.
    """
    import booksmart.feeds.book_reseed as book_reseed
    from booksmart import main

    seen: dict[str, object] = {}

    async def fake_ensure(nats_client, order_book, symbol, exchange, **kwargs):
        seen.update(kwargs)

    monkeypatch.setattr(book_reseed, "ensure_book_seeded", fake_ensure)

    task = main._start_book_reseed(
        feed=_feed(),
        order_book=object(),
        settings=_settings(book_reseed_enabled=False),
        product_spec=_product_spec(),
        symbol=SYMBOL,
        drain_live=asyncio.Event(),
    )
    assert task is not None
    await task

    assert seen["enabled"] is False


async def test_started_reseed_attaches_the_callback_it_is_given(monkeypatch) -> None:
    """A discarded handle is invisible to a source assertion, so drive it."""
    import booksmart.feeds.book_reseed as book_reseed
    from booksmart import main

    async def dying(*args, **kwargs):
        raise RuntimeError("reseed died at 09:31")

    monkeypatch.setattr(book_reseed, "ensure_book_seeded", dying)

    seen: list[object] = []
    task = main._start_book_reseed(
        feed=_feed(),
        order_book=object(),
        settings=_settings(),
        product_spec=_product_spec(),
        symbol=SYMBOL,
        drain_live=asyncio.Event(),
        done_callback=seen.append,
    )
    with pytest.raises(RuntimeError):
        await task
    await asyncio.sleep(0)

    assert seen == [task]


async def test_drop_counts_reach_the_coroutine(monkeypatch) -> None:
    """C-D12's counters are read at fire time, so the helper passes a callable.

    Binding the dict instead of the callable freezes both counters at connect
    time, which is before any pressure the log exists to observe.
    """
    import booksmart.feeds.book_reseed as book_reseed
    from booksmart import main

    seen: dict[str, object] = {}

    async def fake_ensure(nats_client, order_book, symbol, exchange, **kwargs):
        seen.update(kwargs)

    monkeypatch.setattr(book_reseed, "ensure_book_seeded", fake_ensure)

    counts = {"queue_mbp": 7}
    task = main._start_book_reseed(
        feed=_feed(),
        order_book=object(),
        settings=_settings(),
        product_spec=_product_spec(),
        symbol=SYMBOL,
        drain_live=asyncio.Event(),
        drop_counts=lambda: counts,
    )
    assert task is not None
    await task

    assert callable(seen["drop_counts"])
    assert seen["drop_counts"]() == counts


def test_process_feed_sets_the_drain_first() -> None:
    """C-D9's ordering, at the only site no functional test can reach.

    `process_feed` is a closure inside a `main()` no test constructs, and if
    the set is late or missing the lever waits forever and B2 comes back
    silently. Read off the AST rather than the source text: a decoy comment, a
    reflowed line or a same-named string cannot satisfy this.
    """
    from booksmart import main

    tree = ast.parse(Path(main.__file__).read_text(encoding="utf-8"))
    fns = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.AsyncFunctionDef) and node.name == "process_feed"
    ]
    assert len(fns) == 1, f"expected one process_feed, found {len(fns)}"

    body = fns[0].body
    if (
        body
        and isinstance(body[0], ast.Expr)
        and isinstance(body[0].value, ast.Constant)
        and isinstance(body[0].value.value, str)
    ):
        body = body[1:]

    first = body[0]
    assert isinstance(first, ast.Expr), f"first statement is {type(first).__name__}"
    call = first.value
    assert isinstance(call, ast.Call)
    assert isinstance(call.func, ast.Attribute)
    assert call.func.attr == "set"
    assert isinstance(call.func.value, ast.Name)
    assert call.func.value.id == "book_drain_live"


def test_the_call_site_passes_the_bare_symbol() -> None:
    """The bridge command takes symbol and exchange apart, so the caller must too.

    `active_instrument` carries the "SYMBOL:EXCHANGE" form whenever
    RITHMIC_CONTRACT_OVERRIDE is set, which main.py already knows: it derives
    `active_symbol` from it with a split, and nats_feed splits the same string
    at all three of its own bridge-command sites. Passing the unsplit value
    here produced `{"symbol": "GCZ6:COMEX", "exchange": "COMEX"}` on the wire.

    This failed in production on 2026-08-20 and it failed silently, which is
    the reason it is worth a test at an awkward seam. The bridge logged
    `rithmic.reseed_market_data` for a symbol Rithmic does not have, cycled
    nothing, and returned no error; the only visible effect was a
    `book.reseed_timeout` 30 s later that reads like a slow image. It is also
    invisible on ES and NQ, which carry no override, so the one product the
    lever was enabled on is the one product that could show it.

    Read off the AST for the same reason as the drain test above: the call sits
    in `connect_market_feeds`, a closure inside a `main()` no test constructs,
    so nothing functional can reach the argument as it is actually bound.
    """
    from booksmart import main

    tree = ast.parse(Path(main.__file__).read_text(encoding="utf-8"))
    calls = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "_start_book_reseed"
    ]
    assert len(calls) == 1, f"expected one call site, found {len(calls)}"

    bound = {kw.arg: kw.value for kw in calls[0].keywords}
    symbol = bound.get("symbol")
    assert symbol is not None, "the call site binds no symbol"
    assert isinstance(symbol, ast.Name), (
        f"symbol is bound to {type(symbol).__name__}, expected a plain name"
    )
    assert symbol.id == "active_symbol", (
        f"symbol is bound to {symbol.id!r}; active_instrument carries the "
        "SYMBOL:EXCHANGE form and produces a command the bridge accepts and "
        "cannot act on"
    )
