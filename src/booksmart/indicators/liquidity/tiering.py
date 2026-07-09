"""Tier preference for resting-liquidity target selection.

Pure ranking layer over already-built key-level / target dicts (from
:class:`LiquidityClusterer`) and live COB blocks (from ``build_cob_snapshot``).
It tags each candidate target with a tier (A block-backed, B resting, C
structure-only), a front-run placement price, and qualification flags so the
prompt receives candidates pre-ranked rather than re-deriving the preference
from model intuition.

The module operates on plain dicts only: no clusterer/heatmap/cob imports, so
it stays a leaf with no risk of an import cycle. ``tier_config_from_heatmap``
duck-types its argument (any object carrying the named attributes) for the same
reason.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TierConfig:
    block_min_size: int = 20
    strong_block_multiple: float = 2.0
    min_block_age_s: float = 60.0
    min_t1_distance_ticks: int = 30
    front_run_ticks: int = 2
    strong_front_run_ticks: int = 3
    tick_size: float = 0.10
    verified_band_dollars: float = 50.0


def tier_config_from_heatmap(config) -> TierConfig:
    """Build a :class:`TierConfig` from a heatmap config object.

    ``config`` is duck-typed (a ``HeatmapConfig``) to avoid an import cycle.
    """
    return TierConfig(
        block_min_size=config.block_min_size,
        strong_block_multiple=config.tier_strong_block_multiple,
        min_block_age_s=config.tier_min_block_age_s,
        min_t1_distance_ticks=config.tier_min_t1_distance_ticks,
        front_run_ticks=config.tier_front_run_ticks,
        strong_front_run_ticks=config.tier_strong_front_run_ticks,
        tick_size=config.tick_size,
        verified_band_dollars=config.verified_band_dollars,
    )


def _matching_cob_block(
    level: dict, cob_blocks: list[dict] | None, cfg: TierConfig
) -> dict | None:
    """Return the live COB block matching this level's role side and bin, if any.

    Role side: an above-price (resistance) level matches an ``ASK`` block; a
    below-price (support) level matches a ``BID`` block. Price match: within
    half the level's bin width of the level's ``price_zone``.
    """
    if not cob_blocks:
        return None
    want_side = "ASK" if level.get("above_price") else "BID"
    price_zone = level.get("price_zone")
    if price_zone is None:
        return None
    zone_width_ticks = level.get("zone_width_ticks", 20)
    half_bin = zone_width_ticks * cfg.tick_size / 2
    for block in cob_blocks:
        if block.get("side") != want_side:
            continue
        if abs(block["price"] - price_zone) <= half_bin:
            return block
    return None


def _block_far_unverified(
    level: dict,
    matched_block: dict | None,
    mid: float | None,
    cfg: TierConfig,
) -> bool:
    if matched_block is not None:
        return bool(matched_block.get("far_unverified"))
    if mid is None:
        return False
    price_zone = level.get("price_zone")
    return price_zone is not None and abs(price_zone - mid) > cfg.verified_band_dollars


def classify_target_tier(
    level: dict,
    cob_blocks: list[dict] | None,
    cfg: TierConfig,
    phantom_prices: set[float] | None = None,
    *,
    mid: float | None = None,
) -> str:
    """Classify a candidate target into tier A, B, or C.

    A: block-backed resting/confluence level. B: resting/confluence level on
    aggregate resting interest, no block. C: structure-only (everything else).
    A demotes to B on a known-young block or a phantom price.
    """
    level_type = level.get("level_type")
    resting_like = level_type in ("resting", "confluence")

    matched_block = _matching_cob_block(level, cob_blocks, cfg)
    has_block = bool(level.get("block_flag")) or matched_block is not None

    if resting_like and has_block:
        # Demote A -> B when the block's age is KNOWN and below the floor.
        age = matched_block["age_s"] if matched_block is not None else level.get(
            "largest_resting_age_s"
        )
        if age is not None and age < cfg.min_block_age_s:
            return "B"
        if phantom_prices and level.get("price_zone") in phantom_prices:
            return "B"
        if _block_far_unverified(level, matched_block, mid, cfg):
            return "B"
        return "A"

    if resting_like and level.get("resting_volume", 0) > 0:
        return "B"

    return "C"


def place_in_front(
    block_price: float,
    side_is_resistance: bool,
    *,
    strong: bool,
    cfg: TierConfig,
) -> float:
    """Front-run a wall: never sit on it.

    Resistance (a LONG profit target) is placed below the block; support (a
    SHORT target) above it. The offset widens for strong blocks. The result is
    snapped to the tick grid.
    """
    n = cfg.strong_front_run_ticks if strong else cfg.front_run_ticks
    offset = n * cfg.tick_size
    raw = block_price - offset if side_is_resistance else block_price + offset
    return round(round(raw / cfg.tick_size) * cfg.tick_size, 2)


def rank_targets(
    targets: list[dict],
    *,
    cob_blocks: list[dict] | None,
    mid_price: float | None,
    cfg: TierConfig,
    phantom_prices: set[float] | None = None,
) -> list[dict]:
    """Tag every target with tier preference metadata; never drop any level.

    Returns new dict copies in the original nearest-first order. Each copy gains
    ``tier``, ``tier_strong``, ``confluence``, ``block_age_s``,
    ``placement_price`` (tier A/B only), and ``qualifies_t1``.
    """
    strong_threshold = cfg.block_min_size * cfg.strong_block_multiple
    ranked: list[dict] = []
    for level in targets:
        out = dict(level)
        matched_block = _matching_cob_block(level, cob_blocks, cfg)
        tier = classify_target_tier(
            level, cob_blocks, cfg, phantom_prices, mid=mid_price,
        )

        matched_size = matched_block["size"] if matched_block is not None else 0
        tier_strong = (
            matched_size >= strong_threshold
            or level.get("largest_resting_level", 0) >= strong_threshold
        )

        block_age_s = (
            matched_block["age_s"]
            if matched_block is not None
            else level.get("largest_resting_age_s")
        )
        resting_like = level.get("level_type") in ("resting", "confluence")
        has_block = bool(level.get("block_flag")) or matched_block is not None
        block_far_unverified = (
            resting_like
            and has_block
            and _block_far_unverified(level, matched_block, mid_price, cfg)
        )

        placement_price: float | None = None
        if tier in ("A", "B"):
            reference = (
                matched_block["price"]
                if matched_block is not None
                else level.get("price_zone")
            )
            if reference is not None:
                placement_price = place_in_front(
                    reference,
                    bool(level.get("above_price")),
                    strong=tier_strong,
                    cfg=cfg,
                )

        out["tier"] = tier
        out["tier_strong"] = bool(tier_strong)
        out["confluence"] = len(level.get("sources", [])) > 1 and tier in ("A", "B")
        out["block_age_s"] = block_age_s
        out["block_far_unverified"] = bool(block_far_unverified)
        out["placement_price"] = placement_price
        out["qualifies_t1"] = level.get("distance_ticks", 0) >= cfg.min_t1_distance_ticks
        ranked.append(out)

    return ranked
