"""A5: the ``get_heatmap_columns`` read path, against A-D24's contract.

Every test drives the real dispatcher, ``WebSocketServer._dispatch_history_action``,
rather than the repository function underneath it. That is deliberate and it is
the A4 lesson applied one phase later: a helper tested on its own pins the
helper, and the call site stays unpinned unless something else pins it. Here the
call site IS the feature, so the tests go through it.

The fake repository models the real query faithfully, because the tests assert
things about that query's shape: ``ts > from_ms AND ts <= to_ms`` (A-D26),
``ORDER BY ts DESC LIMIT n`` (A-D24), and one tier per call.
"""

from __future__ import annotations

import base64
import json
from dataclasses import dataclass, field
from itertools import pairwise
from pathlib import Path

import pytest

from booksmart.config import WebSocketAuthConfig
from booksmart.core.event_bus import EventBus
from booksmart.heatmap.column import encode_column
from booksmart.heatmap.repository import (
    DEFAULT_MAX_COLUMNS,
    DEFAULT_MAX_READ_BYTES,
    MAX_MAX_COLUMNS,
    MIN_MAX_COLUMNS,
)
from booksmart.heatmap.sampler import TIER_SECONDS
from booksmart.products.gc import GC
from booksmart.products.nq import NQ
from booksmart.websocket import auth as ws_auth
from booksmart.websocket.history_api import BadRequestError
from booksmart.websocket.server import WebSocketServer

GOLDEN_PATH = (
    Path(__file__).resolve().parents[1] / "fixtures" / "heatmap" / "bkh2_golden.bin"
)
GOLDEN_BYTES = GOLDEN_PATH.read_bytes()


def _make_server(heatmap_repo=None) -> WebSocketServer:
    return WebSocketServer(
        EventBus(),
        port=0,
        auth_config=WebSocketAuthConfig(
            passphrase_hash=ws_auth.hash_passphrase("test-pass"),
            secret="test-secret-0123456789abcdef0123456789abcdef",
        ),
        heatmap_repo=heatmap_repo,
    )


@dataclass
class _FakeHeatmapRepo:
    """Rows as ``(ts_ms, tier, frame)``, in any order.

    ``load_columns`` reproduces the real statement: one instrument, one tier,
    the half-open window, newest first, capped at ``limit``. It records its
    calls so a test can assert which tier the server asked for, which is the
    only way to see a selection the reply's own ``tier`` field would also show
    but which paging could quietly change underneath.
    """

    rows: list[tuple[int, int, bytes]] = field(default_factory=list)
    max_read_bytes: int = DEFAULT_MAX_READ_BYTES
    calls: list[tuple[str, int, int, int, int]] = field(default_factory=list)

    async def load_columns(
        self,
        instrument: str,
        tier: int,
        from_ms: int,
        to_ms: int,
        limit: int,
    ) -> list[tuple[int, bytes]]:
        self.calls.append((instrument, tier, from_ms, to_ms, limit))
        selected = [
            (ts, frame)
            for ts, row_tier, frame in self.rows
            if row_tier == tier and from_ms < ts <= to_ms
        ]
        selected.sort(key=lambda row: row[0], reverse=True)
        return selected[:limit]


def _frame(epoch_ms: int, *, levels: int = 2, tier: int = 0) -> bytes:
    """A real BKH2 frame with ``levels`` in-band entries, so sizes are real."""
    return encode_column(
        epoch_ms=epoch_ms,
        mid_tick=24_000,
        levels=[(i % 2, 23_600 + i, 10 + i) for i in range(levels)],
        tier=tier,
    )


def _ladder(start_ms: int, count: int, *, step_ms: int, tier: int = 0, levels: int = 2):
    return [
        (start_ms + i * step_ms, tier, _frame(start_ms + i * step_ms, levels=levels))
        for i in range(count)
    ]


async def _ask(server: WebSocketServer, **msg):
    return await server._dispatch_history_action("get_heatmap_columns", dict(msg))


async def test_reply_is_json_serialisable() -> None:
    """B1: the reply travels through ``json.dumps`` in ``_send_reply``.

    Returning raw ``bytes`` raises ``TypeError: Object of type bytes is not JSON
    serializable``, which is the defect the council demonstrated and the reason
    A-D14 puts base64 in the envelope.
    """
    repo = _FakeHeatmapRepo(rows=_ladder(1_000, 5, step_ms=1_000))
    reply = await _ask(
        _make_server(repo), instrument="GCZ6", from_ms=0, to_ms=10_000
    )

    json.dumps(reply)


async def test_base64_frames_are_byte_identical_to_stored() -> None:
    """M7's read half: the stored bytes come back, not a re-encoding of them."""
    repo = _FakeHeatmapRepo(rows=[(5_000, 0, GOLDEN_BYTES)])
    reply = await _ask(
        _make_server(repo), instrument="GCZ6", from_ms=0, to_ms=10_000
    )

    assert len(reply["columns"]) == 1
    assert base64.b64decode(reply["columns"][0]["b64"]) == GOLDEN_BYTES


async def test_server_selects_the_tier() -> None:
    """A-D24: smallest qualifying tier, and the client never names one."""
    repo = _FakeHeatmapRepo()
    server = _make_server(repo)

    three_days_ms = 3 * 24 * 60 * 60 * 1000
    reply = await _ask(
        server, instrument="GCZ6", from_ms=0, to_ms=three_days_ms, max_columns=2600
    )
    # 259,200 s: tier 3 gives 4,050 columns and is refused; tier 4 gives 1,012.
    assert reply["tier"] == 4
    assert reply["tier_seconds"] == TIER_SECONDS[4]

    reply = await _ask(
        server, instrument="GCZ6", from_ms=0, to_ms=600_000, max_columns=2600
    )
    assert reply["tier"] == 0
    assert reply["tier_seconds"] == TIER_SECONDS[0]

    with pytest.raises(BadRequestError):
        await _ask(server, instrument="GCZ6", from_ms=0, to_ms=600_000, tier=3)

    # The boundary of the selection inequality, which is `<=` and is a ruled
    # value rather than an implementation detail: A-D24 states the rule as
    # arithmetic. Every other span in this file and in the plan sits far from
    # equality, so weakening it to `<` changed nothing anywhere. A window whose
    # finest tier fits the budget EXACTLY would then be served one tier coarser,
    # which from tier 1 up is a quarter of the resolution, with nothing in the
    # reply saying the client got less than it could have had.
    reply = await _ask(
        server, instrument="GCZ6", from_ms=0, to_ms=2_600_000, max_columns=2600
    )
    assert reply["tier"] == 0

    # An out-of-range tier reaches its guard only WITH a cursor, because the
    # cursor check runs first, and no case sent that pair. Unguarded, `tier=7`
    # raises IndexError on TIER_SECONDS[7], which the dispatcher turns into a
    # generic `internal_error` plus a logged traceback rather than the
    # BadRequestError the contract specifies; `tier=-1` does not raise at all,
    # because TIER_SECONDS[-1] is 256, so the reply would claim tier -1 at 256
    # seconds while the query for tier -1 returns an empty page.
    for bad_tier in (7, -1):
        with pytest.raises(BadRequestError):
            await _ask(
                server,
                instrument="GCZ6",
                from_ms=0,
                to_ms=600_000,
                next_before=500_000,
                tier=bad_tier,
            )


async def test_max_columns_is_clamped() -> None:
    """A-D24: the budget is clamped to [200, 4096] before anything reads it.

    The bounds are asserted as LITERALS. Against the module's own constants the
    assertion moves with the value it is checking, so it cannot fail: measured,
    `MIN_MAX_COLUMNS = 7` and `MAX_MAX_COLUMNS = 99999` both left the suite
    green. That ceiling is the one that bounds the DB read and the peak memory,
    because the byte cap is applied in Python after the full LIMIT fetch, so at
    99,999 a saturated request pulls about 413 MB out of Postgres into one list
    before trimming the reply to 8 MiB.
    """
    repo = _FakeHeatmapRepo()
    server = _make_server(repo)

    await _ask(server, instrument="GCZ6", from_ms=0, to_ms=600_000, max_columns=0)
    assert repo.calls[-1][4] == 200 == MIN_MAX_COLUMNS

    await _ask(server, instrument="GCZ6", from_ms=0, to_ms=600_000, max_columns=999_999)
    assert repo.calls[-1][4] == 4096 == MAX_MAX_COLUMNS

    # The default is only caught incidentally, and only at a value far from
    # 2,600, so it is stated here too.
    await _ask(server, instrument="GCZ6", from_ms=0, to_ms=600_000)
    assert repo.calls[-1][4] == 2600 == DEFAULT_MAX_COLUMNS


async def test_range_is_closed_at_the_top() -> None:
    """A-D17, A-D26, B8: every window is ``(from_ms, to_ms]``.

    A-D17 partitions history against the live ring on this exact inequality, so
    a column on the boundary must belong to one side and not to both. A6
    asserts the identical rule from the client.
    """
    repo = _FakeHeatmapRepo(
        rows=[(1_000, 0, _frame(1_000)), (10_000, 0, _frame(10_000))]
    )
    reply = await _ask(
        _make_server(repo), instrument="GCZ6", from_ms=1_000, to_ms=10_000
    )

    stamps = [column["ts"] for column in reply["columns"]]
    assert 10_000 in stamps
    assert 1_000 not in stamps


async def test_truncation_keeps_the_newest_columns() -> None:
    """A-D24: descending with a limit, reversed, so the live edge survives.

    The span here is wide enough that NO tier fits the budget, which is the
    ``else the largest tier`` half of the selection rule and the only shape in
    which a FIRST request can exceed the column cap: selection otherwise
    guarantees the window holds at most ``max_columns`` buckets.
    """
    step = TIER_SECONDS[4] * 1_000
    repo = _FakeHeatmapRepo(rows=_ladder(step, 300, step_ms=step, tier=4))
    reply = await _ask(
        _make_server(repo),
        instrument="GCZ6",
        from_ms=0,
        to_ms=300 * step,
        max_columns=MIN_MAX_COLUMNS,
    )

    assert reply["tier"] == 4
    stamps = [column["ts"] for column in reply["columns"]]
    assert len(stamps) == MIN_MAX_COLUMNS
    assert stamps == sorted(stamps)
    assert stamps[-1] == 300 * step
    assert stamps[0] > step
    assert reply["truncated"] is True


async def test_next_before_is_oldest_minus_one_and_pages_without_gap() -> None:
    """A-D24: the cursor is ``oldest - 1``, so no column is repeated or skipped."""
    step = TIER_SECONDS[4] * 1_000
    repo = _FakeHeatmapRepo(rows=_ladder(step, 300, step_ms=step, tier=4))
    server = _make_server(repo)

    page1 = await _ask(
        server,
        instrument="GCZ6",
        from_ms=0,
        to_ms=300 * step,
        max_columns=MIN_MAX_COLUMNS,
    )
    assert page1["next_before"] == page1["columns"][0]["ts"] - 1

    page2 = await _ask(
        server,
        instrument="GCZ6",
        from_ms=0,
        to_ms=300 * step,
        next_before=page1["next_before"],
        tier=page1["tier"],
        max_columns=MIN_MAX_COLUMNS,
    )

    stamps1 = [column["ts"] for column in page1["columns"]]
    stamps2 = [column["ts"] for column in page2["columns"]]
    assert stamps2
    assert not set(stamps1) & set(stamps2)
    joined = stamps2 + stamps1
    assert joined == sorted(joined)
    assert all(b - a == step for a, b in pairwise(joined))


async def test_paging_holds_one_tier_across_both_pages() -> None:
    """Gate 3 blocker 4: the cursor pins the tier, and the control proves it.

    Page 2 asks over a strictly narrower span, so re-running the selection rule
    on it returns a finer tier. A client that concatenated the two would paint
    one window at two time scales with nothing in the payload saying so.
    """
    span_ms = 3 * 24 * 60 * 60 * 1000
    repo = _FakeHeatmapRepo(
        rows=(
            _ladder(span_ms - 400 * 64_000, 400, step_ms=64_000, tier=3)
            + _ladder(span_ms - 400 * 256_000, 400, step_ms=256_000, tier=4)
        )
    )
    server = _make_server(repo)

    page1 = await _ask(
        server, instrument="GCZ6", from_ms=0, to_ms=span_ms, max_columns=2600
    )
    assert page1["tier"] == 4

    pinned = await _ask(
        server,
        instrument="GCZ6",
        from_ms=0,
        to_ms=span_ms,
        next_before=page1["next_before"],
        tier=page1["tier"],
        max_columns=2600,
    )
    assert pinned["tier"] == page1["tier"]

    unpinned = await _ask(
        server,
        instrument="GCZ6",
        from_ms=0,
        to_ms=span_ms,
        next_before=page1["next_before"],
        max_columns=2600,
    )
    assert unpinned["tier"] != page1["tier"]


async def test_a_server_without_a_repository_answers_an_empty_page() -> None:
    """The ``repo is None`` branch, which every other test injects past.

    Deleting it left the whole suite green. It is not reachable in production,
    because ``main.py`` constructs the repository unconditionally and is the
    only construction site of ``WebSocketServer`` in ``src/``, but the parameter
    is optional and a server built without one must not answer ``internal_error``
    from an AttributeError. An empty page with ``truncated: false`` and no
    cursor is what stops the client's paging loop rather than sending it round
    the same window again.
    """
    reply = await _ask(
        _make_server(), instrument="GCZ6", from_ms=0, to_ms=600_000
    )

    assert reply["columns"] == []
    assert reply["truncated"] is False
    assert reply["next_before"] is None
    # The envelope is still complete, because the client reads the price axis
    # off it and has no product lookup of its own.
    assert reply["tick_size"] == pytest.approx(0.10)
    assert reply["row_count"] == GC.heatmap_band_rows


async def test_rejects_unresolvable_instrument_root() -> None:
    """A-D16, M12: no silent product fallback on the price axis."""
    with pytest.raises(BadRequestError):
        await _ask(
            _make_server(_FakeHeatmapRepo()),
            instrument="ZZZ9",
            from_ms=0,
            to_ms=600_000,
        )


@pytest.mark.parametrize(
    "bad",
    [
        pytest.param({}, id="missing_to_ms"),
        pytest.param({"to_ms": 600_000, "from_ms": "abc"}, id="from_ms_not_a_number"),
        pytest.param({"to_ms": "abc"}, id="to_ms_not_a_number"),
        pytest.param({"to_ms": 600_000, "max_columns": None}, id="max_columns_null"),
        pytest.param({"next_before": "abc", "tier": 0}, id="cursor_not_a_number"),
        pytest.param({"to_ms": 600_000, "next_before": 1, "tier": "abc"}, id="tier_str"),
    ],
)
async def test_a_malformed_request_is_a_bad_request_not_an_internal_error(bad) -> None:
    """Client-controllable fields refused as bad requests, like the instrument.

    Measured through the real dispatcher before this: every one of these
    answered ``internal_error``, because a KeyError from ``msg["to_ms"]`` or a
    ValueError or TypeError from an ``int()`` propagates past this function into
    ``_handle_client_message``'s generic handler. That handler also calls
    ``logger.exception``, so a client sending ``"max_columns": null`` writes a
    stack trace into production logs for what is a bad request.

    The inconsistency was inside one function: the unresolvable-instrument path
    a few lines above already raises ``BadRequestError``. A-D24 names
    ``get_bars`` as the precedent it follows, and ``get_bars`` defaults every
    field with ``.get``.
    """
    with pytest.raises(BadRequestError):
        await _ask(_make_server(_FakeHeatmapRepo()), instrument="GCZ6", **bad)


async def test_tick_size_and_row_count_are_in_the_reply() -> None:
    """A-D16 and gate 2 M3: resolved from the REQUEST, carried in the envelope.

    All three products write into one ``heatmap_columns`` table, so a GC request
    reaching an NQ-bound server is expressible. Resolving from the serving side
    puts the price axis out by 2.5x with nothing raising.
    """
    repo = _FakeHeatmapRepo(rows=_ladder(1_000, 3, step_ms=1_000))
    reply = await _ask(
        _make_server(repo), instrument="GCZ6", from_ms=0, to_ms=10_000
    )

    assert reply["instrument"] == "GCZ6"
    assert reply["tick_size"] == pytest.approx(0.10)
    # The product's own width, not the codec default: since W5 they differ, and
    # `tests/heatmap/test_band_width.py` is where the number itself is pinned.
    assert reply["row_count"] == GC.heatmap_band_rows
    assert reply["band_ticks"] == GC.heatmap_band_rows

    nq_reply = await _ask(
        _make_server(repo), instrument="NQZ6", from_ms=0, to_ms=10_000
    )
    assert nq_reply["tick_size"] == pytest.approx(0.25)
    # DQ6, and NQ is the only product whose quantum is above 1, so this is the
    # one place the pair can disagree. The GC assertion above stays numerically
    # true whichever field feeds band_ticks, so it pins nothing on its own.
    assert nq_reply["row_count"] == NQ.heatmap_band_rows
    assert nq_reply["band_ticks"] == NQ.heatmap_band_rows * NQ.heatmap_price_per_row


def test_main_hands_the_server_the_heatmap_repository() -> None:
    """The wiring inside ``main()``, which no test can call.

    Every test above injects a fake, so all of them stay green with the real
    repository never constructed and never handed over: the action would answer
    an empty page in production and nothing would say so. This is the A4 M7
    shape exactly, and the instrument left is the source, read the way the
    frontend's ``check:no-legacy-client`` gate reads source.
    """
    import inspect

    from booksmart import main

    source = inspect.getsource(main.main)
    assert "HeatmapColumnRepository(" in source
    assert "heatmap_repo=heatmap_repo," in source
    # Constructed AT ALL and constructed FROM THE CONFIGURATION are different
    # claims, and only the first was pinned. That kwarg is the sole reader of
    # `Settings.heatmap_store_max_read_bytes`, so deleting it makes
    # HEATMAP_STORE_MAX_READ_BYTES a setting nothing reads and silently reverts
    # the budget to the module default. The two values are equal today, so
    # nothing observable distinguishes them unless an operator overrides the
    # env var, which is the only case the setting exists for.
    assert "max_read_bytes=settings.heatmap_store_max_read_bytes" in source


async def test_byte_cap_binds_before_column_cap_at_large_n() -> None:
    """A-D15: bounded in bytes as well as in columns, measured pre-base64.

    At a physically maximal one-sided book a 4,096-column reply is 16.16 MiB
    raw, which is the case the byte bound exists to stop. The cap is measured on
    the stored bytes as they come out of the query, never on the encoded string.
    """
    frame = _frame(1_000, levels=1_000)
    budget = 20 * len(frame)
    repo = _FakeHeatmapRepo(
        rows=[(1_000 + i * 1_000, 0, frame) for i in range(300)],
        max_read_bytes=budget,
    )
    reply = await _ask(
        _make_server(repo), instrument="GCZ6", from_ms=0, to_ms=300_000
    )

    # The column cap here is the 2,600 default and never binds; the byte cap
    # stops the page at twenty. Both are measured on the stored frame.
    assert reply["tier"] == 0
    assert len(reply["columns"]) == 20
    assert sum(len(frame) for _ in reply["columns"]) <= budget
    assert reply["truncated"] is True
    stamps = [column["ts"] for column in reply["columns"]]
    assert stamps[-1] == 300_000


async def test_the_first_column_is_kept_whatever_it_costs() -> None:
    """A page of zero columns would leave the client asking forever.

    ``repository.py:174``'s ``kept and`` is what makes ``truncated`` imply a
    cursor, and no other test sets ``max_read_bytes`` below one frame, so the
    branch its comment justifies was never entered. Without it, a budget under
    about 4 KiB returns zero columns with ``truncated: true`` and
    ``next_before: null`` - a combination nothing else in this code can produce,
    and one the client half walks straight past:
    ``fetchHeatmapHistory.ts`` loops ``while (page.truncated &&
    page.next_before !== null)``, so it would draw nothing and raise nothing.

    One frame over budget is bounded at ``40 + 4 * 1024`` bytes, which is what
    makes keeping it safe as well as necessary.
    """
    repo = _FakeHeatmapRepo(
        rows=_ladder(1_000, 5, step_ms=1_000, levels=1_000),
        max_read_bytes=1,
    )
    reply = await _ask(
        _make_server(repo), instrument="GCZ6", from_ms=0, to_ms=10_000
    )

    assert len(reply["columns"]) == 1
    assert reply["truncated"] is True
    assert reply["next_before"] is not None
    # The newest column is the one kept, not the oldest.
    assert reply["columns"][0]["ts"] == 5_000
    assert reply["next_before"] == 4_999
