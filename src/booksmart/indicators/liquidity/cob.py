"""Consolidated order book (COB) snapshot built from resting OrderBook state.

The COB view is a price-binned ladder around the mid plus the largest resting
blocks. It reads directly from :class:`OrderBook` aggregated levels (no scoring,
no persistence) so the Telegram liquidity post reflects the live book.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from math import floor

from ...feeds.rithmic.order_book import OrderBook


@dataclass
class CobConfig:
    ladder_window_dollars: float = 25.0
    bin_dollars: float = 2.0
    block_min_size: int = 20
    block_window_dollars: float = 100.0
    verified_band_dollars: float = 50.0
    max_blocks: int = 5


# The five COB fields carried by an ``AnalysisTemplate.cob`` section.
_COB_TEMPLATE_FIELDS = (
    "ladder_window_dollars",
    "bin_dollars",
    "block_min_size",
    "block_window_dollars",
    "verified_band_dollars",
)


def cob_config_from_template(cob) -> "CobConfig | None":
    """Build a :class:`CobConfig` from an ``AnalysisTemplate.cob`` section.

    Council #12: the heatmap only fed 2 of the 5 COB fields (``block_min_size`` /
    ``verified_band_dollars`` from the heatmap config), so ES/NQ silently kept
    GC's ``ladder_window``/``bin``/``block_window`` defaults (25/2/100). Returns
    ``None`` when the template omits the section (GC), so the heatmap keeps its
    existing heatmap-derived construction — byte-identical. Fields the section
    omits fall to the dataclass defaults.
    """
    if cob is None:
        return None
    kwargs = {
        name: getattr(cob, name)
        for name in _COB_TEMPLATE_FIELDS
        if getattr(cob, name, None) is not None
    }
    return CobConfig(**kwargs)


_DISPLAY_MAX_BLOCKS = 6000
_DISPLAY_BLOCK_WINDOW = 1_000_000.0


def display_cob_config(config: CobConfig) -> CobConfig:
    """Return ``config`` with the block floor, cap and window opened for display.

    The chart's resting column shows the whole book and filters it client-side,
    so none of the three gates here may decide what is drawn: the floor is the
    product's signal floor, and the cap and window were both selectors rather
    than guards (D612). The window sentinel is finite because a formatter
    calls ``int()`` on it.
    """
    return replace(
        config,
        block_min_size=1,
        max_blocks=_DISPLAY_MAX_BLOCKS,
        block_window_dollars=_DISPLAY_BLOCK_WINDOW,
    )


@dataclass
class CobRow:
    bin_price: float
    bid: int
    ask: int
    newest_age_s: float


@dataclass
class CobBlock:
    price: float
    side: str
    size: int
    age_s: float
    far_unverified: bool = False


@dataclass
class CobSnapshot:
    mid: float
    rows: list[CobRow] = field(default_factory=list)
    blocks: list[CobBlock] = field(default_factory=list)
    block_min_size: int = 20
    block_window_dollars: float = 100.0
    signal_block_min_size: int | None = None


def build_cob_snapshot(
    order_book: OrderBook, config: CobConfig | None = None
) -> CobSnapshot | None:
    if config is None:
        config = CobConfig()
    bbo = order_book.get_bbo()
    if bbo is None or bbo.bid <= 0 or bbo.ask <= 0:
        return None
    mid = (bbo.bid + bbo.ask) / 2.0

    levels = order_book.get_resting_levels()
    if not levels:
        return None

    bins: dict[float, dict[str, float]] = {}
    blocks: list[CobBlock] = []
    for price, side, size, age in levels:
        distance = abs(price - mid)
        if distance <= config.ladder_window_dollars:
            bin_price = round(floor(price / config.bin_dollars) * config.bin_dollars, 2)
            bucket = bins.setdefault(bin_price, {"bid": 0, "ask": 0, "newest_age_s": age})
            if side == "BUY":
                bucket["bid"] += size
            elif side == "SELL":
                bucket["ask"] += size
            bucket["newest_age_s"] = min(bucket["newest_age_s"], age)
        if size >= config.block_min_size and distance <= config.block_window_dollars:
            blocks.append(
                CobBlock(
                    price=price,
                    side="BID" if side == "BUY" else "ASK",
                    size=size,
                    age_s=age,
                    far_unverified=distance > config.verified_band_dollars,
                )
            )

    rows = [
        CobRow(
            bin_price=bin_price,
            bid=int(bucket["bid"]),
            ask=int(bucket["ask"]),
            newest_age_s=bucket["newest_age_s"],
        )
        for bin_price, bucket in bins.items()
        if bucket["bid"] + bucket["ask"] > 0
    ]
    rows.sort(key=lambda row: row.bin_price, reverse=True)

    blocks.sort(key=lambda block: block.size, reverse=True)
    blocks = blocks[: config.max_blocks]

    if not rows and not blocks:
        return None

    return CobSnapshot(
        mid=mid,
        rows=rows,
        blocks=blocks,
        block_min_size=config.block_min_size,
        block_window_dollars=config.block_window_dollars,
    )


def cob_blocks_as_dicts(snapshot: CobSnapshot | None) -> list[dict]:
    """Flatten a snapshot's resting blocks to plain dicts for the AI context.

    Returns ``[]`` when ``snapshot`` is None so callers can splice the result
    into the context unconditionally.
    """
    if snapshot is None:
        return []
    return [
        {
            "price": b.price,
            "side": b.side,
            "size": b.size,
            "age_s": b.age_s,
            "far_unverified": b.far_unverified,
        }
        for b in snapshot.blocks
    ]
