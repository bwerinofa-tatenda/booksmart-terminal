"""Admit far liquidity stacks into the ranked target grid (LIQ.3).

MAGNET_TARGET is the one marker state whose entire content is that its own price
is a target. dynamics._classify_marker_state returns it for a stacking level that
is not near, and says so in its own docstring: a far stack "names a target at its
own price". The state is classified on every window flush and published on the
marker event, and then reaches no target list, because targets are computed on
the clustering path instead. This module is the wire between the two.

A pure dict layer, like tiering.py beside it, and for the same reason: it imports
one constant from dynamics and nothing else from the package, so it cannot close
an import cycle. It runs AFTER rank_targets rather than inside it, because a far
stack is a target source rather than a tier input, and because a failure here
must degrade to the ranked grid rather than back to the unranked one.

Two rules decide what happens to a stack, and both exist because the grid feeds
construction, where _build_catalogue turns every row into a magnet and
_recipe_stops reads required_stop off every offered candidate with no gate:

  * A stack that lands inside a level the grid already holds ANNOTATES it. It is
    independent evidence about one price, so it is a second source on one row.
    Two rows at one price would become two magnets a few ticks apart.
  * A stack in open space is admitted as tier C with no placement price. It can
    then never present itself as a block-backed level, which matters because a
    MAGNET_TARGET is by construction not near, and doctrine 6 holds that far
    depth is noisy, frequently spoofed, and not actionable until price
    approaches.
"""

from __future__ import annotations

from dataclasses import dataclass

from .dynamics import MAGNET_TARGET

# The source tag an admitted or annotated row carries. It is deliberately absent
# from construction's _VP_STRUCTURE_TAGS, so a far-stack row is never mistaken
# for a volume-profile restatement and silently dropped from the catalogue.
FAR_STACK_SOURCE = "far_stack"


@dataclass(frozen=True)
class GridConfig:
    """The four heatmap values this layer needs, decoupled from HeatmapConfig.

    Mirrors TierConfig next door rather than taking the heatmap object, so the
    module stays testable on plain values and free of package imports.
    """

    tick_size: float = 0.10
    zone_width_ticks: int = 20
    medium_max_ticks: int = 300
    min_t1_distance_ticks: int = 30


def grid_config_from_heatmap(config) -> GridConfig:
    """Build a GridConfig from a heatmap config object (duck-typed)."""
    return GridConfig(
        tick_size=config.tick_size,
        zone_width_ticks=config.cluster_ticks,
        medium_max_ticks=config.medium_max_ticks,
        min_t1_distance_ticks=config.tier_min_t1_distance_ticks,
    )


def _row_holds(row: dict, price: float, cfg: GridConfig) -> bool:
    """Whether ``price`` falls inside this row's bin.

    Half the row's own bin width, the same match rule _matching_cob_block uses
    for a block against a level, so a stack and a block at one price agree about
    which level they belong to.
    """
    zone = row.get("price_zone")
    if not isinstance(zone, (int, float)):
        return False
    width = row.get("zone_width_ticks")
    if not isinstance(width, (int, float)):
        width = cfg.zone_width_ticks
    return abs(price - zone) <= width * cfg.tick_size / 2


def _far_stack_prices(stacking) -> list[float]:
    """The prices of the MAGNET_TARGET entries in a dynamics stacking list.

    Every other state is excluded, and DEFENDED_LEVEL is the one worth naming: it
    is the near counterpart of this state, a level being defended where price
    already is rather than a target somewhere else, so admitting it would put a
    target on top of the mid.
    """
    prices: list[float] = []
    for entry in stacking or []:
        if not isinstance(entry, dict):
            continue
        if entry.get("marker_state") != MAGNET_TARGET:
            continue
        price = entry.get("price")
        if not isinstance(price, (int, float)):
            continue
        prices.append(float(price))
    return prices


def _annotated(row: dict) -> dict:
    """A copy of ``row`` carrying the far-stack tag."""
    out = dict(row)
    sources = list(out.get("sources") or [])
    if FAR_STACK_SOURCE not in sources:
        sources.append(FAR_STACK_SOURCE)
    out["sources"] = sources
    # The same formula rank_targets applies, re-applied to the now-complete
    # source list. confluence means more than one source agrees on this price, so
    # a row that gains a source and keeps the old boolean would contradict its
    # own sources list.
    out["confluence"] = len(sources) > 1 and out.get("tier") in ("A", "B")
    return out


def _admitted(price: float, *, mid_price: float, cfg: GridConfig) -> dict:
    """A new tier-C structure row for a stack the grid does not already hold.

    Distance is re-measured against the mid this grid was built on, not carried
    over from the marker entry, which measured against the dynamics tracker's own
    last mid. The two are usually the same value and the grid has to be internally
    consistent when they are not.
    """
    above = price > mid_price
    tick = cfg.tick_size or 0.01
    distance_ticks = round(abs(price - mid_price) / tick)
    half = cfg.zone_width_ticks * tick / 2
    return {
        "price_zone": round(price, 4),
        "bucket_start": round(price - half, 4),
        "bucket_end": round(price + half, 4),
        "zone_width_ticks": cfg.zone_width_ticks,
        "above_price": above,
        "role": "resistance" if above else "support",
        "level_type": "structure",
        "sources": [FAR_STACK_SOURCE],
        "distance_ticks": distance_ticks,
        "distance_category": (
            "medium" if distance_ticks <= cfg.medium_max_ticks else "far"
        ),
        "trend": "stable",
        "score": 0.0,
        "traded_volume": 0,
        "resting_volume": 0,
        "largest_resting_level": 0,
        "largest_resting_age_s": None,
        "block_flag": False,
        "tier": "C",
        "tier_strong": False,
        "confluence": False,
        "block_age_s": None,
        "block_far_unverified": False,
        "placement_price": None,
        "qualifies_t1": distance_ticks >= cfg.min_t1_distance_ticks,
    }


def admit_far_stacks(
    ranked: list[dict],
    *,
    stacking: list[dict] | None,
    mid_price: float | None,
    cfg: GridConfig,
) -> list[dict]:
    """Fold the far stacks in a dynamics summary into the ranked target grid.

    Returns the grid nearest-first. Rows that neither gained a source nor moved
    are the SAME objects, not copies that compare equal, so a caller can tell
    what the admission touched.

    With no far stacks, or with no mid to measure a side and a distance from, the
    input list is returned untouched.
    """
    prices = _far_stack_prices(stacking)
    if not prices or mid_price is None:
        return ranked

    out: list[dict] = []
    unmatched = list(prices)
    for row in ranked:
        hits = [p for p in unmatched if _row_holds(row, p, cfg)]
        if not hits:
            out.append(row)
            continue
        unmatched = [p for p in unmatched if p not in hits]
        out.append(_annotated(row))

    admitted: list[dict] = []
    for price in unmatched:
        # Checked against what has already been admitted as well, so one shelf
        # that keeps growing across several window flushes lands once.
        if any(_row_holds(row, price, cfg) for row in admitted):
            continue
        admitted.append(_admitted(price, mid_price=mid_price, cfg=cfg))

    if not admitted:
        return out

    out.extend(admitted)
    # Stable, and the existing rows already arrive in this order, so they keep
    # their relative places and only the new rows are interleaved.
    out.sort(key=lambda row: row.get("distance_ticks", 0))
    return out
