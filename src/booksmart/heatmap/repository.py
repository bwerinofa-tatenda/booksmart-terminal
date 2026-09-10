"""A-D24's read path: one action, one tier, a bounded page of BKH2 frames.

This module is an addition to POC D3's file list rather than one of its names
(A-D29): D3 describes a live path and names no reader at all. The read
contract is A-D24 and it is written out in full in
``tasks/book-persistence-plan.md``; what follows implements it.

Two rules here are easy to weaken by accident and are the reason the phase has
its own tests. The window is ``(from_ms, to_ms]`` everywhere, closed at the top,
because A-D17 partitions this reader against the live ring on that exact
inequality. And the page is taken from the NEWEST end: a client that asks for
three days and receives the oldest 4,096 columns sees nothing near the live
edge, which is the one part of the window it certainly wanted.
"""

from __future__ import annotations

import base64
from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import select

from ..core.models import HeatmapColumnModel
from ..products.registry import get_product_for_symbol
from ..websocket.history_api import BadRequestError
from .sampler import TIER_SECONDS

#: A-D24. 2,600 is a 2,560-pixel plot with a little slack. The clamp is what
#: keeps a buggy or hostile client inside A-D15's budgets: 4,096 columns serves
#: the whole ruled 3-day span at tier 4 in one round trip, and 200 is a floor
#: low enough to page a dense window without being a denial of service.
DEFAULT_MAX_COLUMNS = 2600
MIN_MAX_COLUMNS = 200
MAX_MAX_COLUMNS = 4096
#: A-D15, and it mirrors ``Settings.heatmap_store_max_read_bytes``. Measured on
#: the stored bytes, never on the base64 string: an 8 MiB raw budget is a
#: bounded 10.67 MiB on the wire, while an 8 MiB post-expansion budget would
#: mean reading rows, encoding them and then discarding the work.
DEFAULT_MAX_READ_BYTES = 8 * 1024 * 1024


def clamp_max_columns(raw: Any) -> int:
    """Clamp the column budget, in ``get_bars``' shape (``server.py:1308``)."""
    return max(MIN_MAX_COLUMNS, min(_as_int(raw, "max_columns"), MAX_MAX_COLUMNS))


def _as_int(value: Any, field: str) -> int:
    """``int()`` on a client-supplied field, refused as a bad request.

    An uncaught ``int()`` here does not stop at this function: it reaches
    ``_handle_client_message``'s generic handler, which answers
    ``internal_error`` and calls ``logger.exception``, so a client sending
    ``"max_columns": null`` writes a stack trace into production logs for what
    is a malformed request. The unresolvable-instrument path below already
    raises ``BadRequestError``, so this is one function answering two ways.
    """
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise BadRequestError(f"invalid_{field}") from exc


def select_tier(span_ms: int, max_columns: int) -> int:
    """The smallest tier whose bucket count fits the budget, else the largest.

    The client never runs this: the tier is a function of the pixel budget and
    the span, and the server is the only side that knows ``TIER_SECONDS``.
    """
    span_s = max(span_ms, 0) / 1000.0
    for index, period in enumerate(TIER_SECONDS):
        if span_s / period <= max_columns:
            return index
    return len(TIER_SECONDS) - 1


def _to_datetime(epoch_ms: int) -> datetime:
    # The seconds and the milliseconds are kept apart rather than divided, so
    # the bound does not depend on double resolution at all. Measured: over
    # 700,000 epochs spanning 2017 to 2106, `fromtimestamp(ms / 1000)` agrees
    # with this exactly, and the two only diverge past about 2255, where the
    # mantissa no longer holds a microsecond. So this is not a bug fix and a
    # divide would not be one either; it is the construction that stays exact
    # without anyone having to know that.
    return datetime.fromtimestamp(epoch_ms // 1000, tz=timezone.utc) + timedelta(
        milliseconds=epoch_ms % 1000
    )


def _to_epoch_ms(value: datetime) -> int:
    return round(value.timestamp() * 1000)


class HeatmapColumnRepository:
    """The one statement A-D24 specifies, and the byte budget it is read under."""

    def __init__(
        self,
        session_factory: Any,
        *,
        max_read_bytes: int = DEFAULT_MAX_READ_BYTES,
    ) -> None:
        self._session_factory = session_factory
        self.max_read_bytes = max(1, int(max_read_bytes))

    async def load_columns(
        self,
        instrument: str,
        tier: int,
        from_ms: int,
        to_ms: int,
        limit: int,
    ) -> list[tuple[int, bytes]]:
        """Newest first, capped at ``limit``, over the half-open window."""
        statement = (
            select(HeatmapColumnModel.ts, HeatmapColumnModel.frame)
            .where(
                HeatmapColumnModel.instrument == instrument,
                HeatmapColumnModel.tier == tier,
                HeatmapColumnModel.ts > _to_datetime(from_ms),
                HeatmapColumnModel.ts <= _to_datetime(to_ms),
            )
            .order_by(HeatmapColumnModel.ts.desc())
            .limit(limit)
        )
        async with self._session_factory() as session:
            result = await session.execute(statement)
            return [(_to_epoch_ms(ts), bytes(frame)) for ts, frame in result.all()]


async def get_heatmap_columns(msg: dict[str, Any], repo: Any) -> dict[str, Any]:
    """Serve one page of the archive against A-D24's request contract."""
    instrument = str(msg.get("instrument", "")).strip()
    try:
        spec = get_product_for_symbol(instrument)
    except KeyError as exc:
        # A-D16: all three products write into one table, so a cross-product
        # request is expressible. Resolving from the SERVING side instead would
        # put GC's price axis out by 2.5x with nothing raising.
        raise BadRequestError(f"unresolvable_instrument:{instrument}") from exc

    from_ms = _as_int(msg.get("from_ms", 0), "from_ms")
    cursor = msg.get("next_before")
    if cursor is not None:
        to_ms = _as_int(cursor, "next_before")
    elif "to_ms" in msg:
        to_ms = _as_int(msg["to_ms"], "to_ms")
    else:
        raise BadRequestError("missing_to_ms")
    max_columns = clamp_max_columns(msg.get("max_columns", DEFAULT_MAX_COLUMNS))

    requested_tier = msg.get("tier")
    if requested_tier is None:
        tier = select_tier(to_ms - from_ms, max_columns)
    else:
        # A-D24, gate 3 blocker 4. Page 2 asks over a strictly narrower span, so
        # re-running the selection rule on it can return a finer tier; the
        # client would then join two resolutions under one `tier` field with
        # nothing saying so. The cursor is the whole of the "the server issued
        # this" test, which is enough because the clamps already bound what a
        # forged pair can ask for.
        if cursor is None:
            raise BadRequestError("tier_without_cursor")
        tier = _as_int(requested_tier, "tier")
        if not 0 <= tier < len(TIER_SECONDS):
            raise BadRequestError(f"unknown_tier:{requested_tier}")

    reply: dict[str, Any] = {
        "instrument": instrument,
        "tier": tier,
        "tier_seconds": TIER_SECONDS[tier],
        # Gate 2 M3: in the envelope, so the decoder never resolves the product
        # a second time on the client.
        "tick_size": spec.tick_size,
        # The product's CURRENT width. Stored frames older than a width change
        # carry their own in each header, which is what every client consumer
        # reads; this pair is metadata about the product, not about the page.
        "row_count": spec.heatmap_band_rows,
        "band_ticks": spec.heatmap_band_rows * spec.heatmap_price_per_row,
        "truncated": False,
        "next_before": None,
        "columns": [],
    }
    if repo is None:
        return reply

    rows = await repo.load_columns(instrument, tier, from_ms, to_ms, max_columns)
    budget = repo.max_read_bytes

    kept: list[tuple[int, bytes]] = []
    spent = 0
    byte_capped = False
    for epoch_ms, frame in rows:
        # `kept and` keeps the first column whatever it costs. A page that
        # returns nothing would leave the client asking for the same window
        # forever, and one frame over budget is bounded by its own band, at
        # 40 + 8*row_count bytes.
        if kept and spent + len(frame) > budget:
            byte_capped = True
            break
        spent += len(frame)
        kept.append((epoch_ms, frame))

    kept.reverse()
    reply["columns"] = [
        {"ts": epoch_ms, "b64": base64.b64encode(frame).decode("ascii")}
        for epoch_ms, frame in kept
    ]
    reply["truncated"] = byte_capped or len(rows) >= max_columns
    if kept:
        # A-D24: `oldest - 1`, so the next page's window is closed at the top
        # and no column belongs to both pages. Every `ts` is a whole
        # millisecond, so a 1 ms decrement cannot skip one either.
        reply["next_before"] = kept[0][0] - 1
    return reply
