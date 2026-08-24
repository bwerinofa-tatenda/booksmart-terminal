"""Far liquidity stacks join the ranked target grid (LIQ.3).

``MAGNET_TARGET`` is the one marker state whose entire content is "this price is
a target": ``dynamics._classify_marker_state`` returns it for a stacking level
that is not near, and its docstring says so outright, that a far stack "names a
target at its own price". The state is computed on every window flush, published
on the marker event, and then reaches no target list at all, because targets come
off the clustering path instead. This module is the wire that was missing.

Half these arms pin what the admission must NOT disturb, because the grid already
feeds construction: ``_build_catalogue`` turns every ranked row into a magnet and
``_recipe_stops`` reads ``required_stop`` off every offered candidate with no
construction gate. So an admitted row is tier C with no placement price and can
never present itself as a block-backed level, and a stack that lands on a level
the grid already holds annotates that level rather than doubling it.
"""

from __future__ import annotations

from booksmart.indicators.liquidity.dynamics import DEFENDED_LEVEL, MAGNET_TARGET
from booksmart.indicators.liquidity.grid import GridConfig, admit_far_stacks

# Bin half-width is 20 * 0.10 / 2 = 1.00, so a stack within $1.00 of a row's
# price zone is the same level and anything past it is open space.
_CFG = GridConfig(
    tick_size=0.10,
    zone_width_ticks=20,
    medium_max_ticks=300,
    min_t1_distance_ticks=30,
)
_MID = 3350.0


def _row(price, *, tier="C", sources=None, distance=100):
    """One already-ranked grid row, in the shape ``rank_targets`` returns."""
    above = price > _MID
    return {
        "price_zone": price,
        "zone_width_ticks": 20,
        "above_price": above,
        "role": "resistance" if above else "support",
        "level_type": "resting" if tier in ("A", "B") else "structure",
        "sources": list(sources if sources is not None else ["resting"]),
        "distance_ticks": distance,
        "distance_category": "medium",
        "trend": "stable",
        "tier": tier,
        "tier_strong": False,
        "confluence": False,
        "block_age_s": None,
        "block_far_unverified": False,
        "placement_price": 3359.8 if tier in ("A", "B") else None,
        "qualifies_t1": True,
    }


def _stack(price, *, state=MAGNET_TARGET, distance=150):
    """One ``active_stacking`` entry as ``dynamics.get_summary`` publishes it."""
    return {
        "price": price,
        "marker_state": state,
        "distance_ticks": distance,
        "dominant": "STACKING",
        "implication": "NEUTRAL",
    }


def test_an_empty_stack_list_leaves_the_grid_untouched():
    """P1 adds, never rewires: with no far stacks the grid is the same objects in
    the same order, not a rebuilt copy that merely compares equal."""
    rows = [_row(3360.0), _row(3340.0, distance=120)]
    for stacking in ([], None):
        out = admit_far_stacks(rows, stacking=stacking, mid_price=_MID, cfg=_CFG)
        assert out == rows
        assert [id(r) for r in out] == [id(r) for r in rows]


def test_a_far_stack_in_open_space_is_admitted():
    rows = [_row(3360.0)]
    stack = _stack(3390.0)
    out = admit_far_stacks(rows, stacking=[stack], mid_price=_MID, cfg=_CFG)

    assert len(out) == 2
    admitted = [r for r in out if r["price_zone"] == 3390.0]
    assert len(admitted) == 1
    assert admitted[0]["sources"] == ["far_stack"]
    assert admitted[0]["level_type"] == "structure"
    assert admitted[0]["above_price"] is True
    assert admitted[0]["role"] == "resistance"


def test_an_admitted_row_can_never_masquerade_as_a_block():
    """Tier C with no placement price, so `_build_catalogue` prices it off
    `price_zone` and `_clamp_targets_to_blocks` skips it. A far stack is far by
    construction and doctrine 6 says far depth is not actionable until price
    approaches, so it must not arrive carrying a block's authority."""
    out = admit_far_stacks(
        [], stacking=[_stack(3390.0)], mid_price=_MID, cfg=_CFG
    )
    assert out[0]["tier"] == "C"
    assert out[0]["placement_price"] is None
    assert out[0]["tier_strong"] is False
    assert out[0]["block_flag"] is False
    assert out[0]["confluence"] is False


def test_the_admitted_row_lands_in_nearest_first_order():
    """The grid's documented contract is nearest-first (T1, T2, T3), which the
    prompt renders as those labels and construction reads as target ordering."""
    rows = [_row(3360.0, distance=100), _row(3400.0, distance=500)]
    out = admit_far_stacks(
        rows, stacking=[_stack(3380.0, distance=300)], mid_price=_MID, cfg=_CFG
    )
    assert [r["price_zone"] for r in out] == [3360.0, 3380.0, 3400.0]


def test_a_far_stack_on_an_existing_level_annotates_it():
    """Independent evidence about the same price is a second source on one row,
    not a second row. Two rows at one price would become two magnets."""
    rows = [_row(3360.0)]
    out = admit_far_stacks(
        rows, stacking=[_stack(3360.4)], mid_price=_MID, cfg=_CFG
    )
    assert len(out) == 1
    assert out[0]["sources"] == ["resting", "far_stack"]
    assert out[0]["price_zone"] == 3360.0


def test_the_bin_edge_decides_annotate_versus_admit():
    """The match rule is HALF the row's own bin width, which is the rule
    ``_matching_cob_block`` uses for a block against a level, so a stack and a block
    at one price agree about which level they belong to. Asserted from BOTH sides of
    the edge: the arms either side of this one sit at 0.4 and at 30.0, and a rule
    widened to the full bin width passes both of them while folding a stack into a
    level it does not belong to and handing that level a confluence it has not got.
    Half-width here is 20 * 0.10 / 2 = 1.00."""
    on_edge = admit_far_stacks(
        [_row(3360.0)], stacking=[_stack(3361.0)], mid_price=_MID, cfg=_CFG
    )
    assert len(on_edge) == 1
    assert on_edge[0]["sources"] == ["resting", "far_stack"]

    past_edge = admit_far_stacks(
        [_row(3360.0)], stacking=[_stack(3361.1)], mid_price=_MID, cfg=_CFG
    )
    assert len(past_edge) == 2
    assert past_edge[0]["sources"] == ["resting"]
    assert 3361.1 in [r["price_zone"] for r in past_edge]


def test_a_row_without_a_bin_width_falls_back_to_the_config_width():
    """A ranked row is not guaranteed to carry ``zone_width_ticks``. The context
    falls back to the plain ``heatmap_targets`` list whenever no ranked grid was
    built, and those rows are thinner - the golden prompt fixture's own ranked row
    carries neither. The fallback has to be the config's width, or the match rule
    silently widens on exactly the rows carrying the least information."""
    bare = _row(3360.0)
    del bare["zone_width_ticks"]

    on_edge = admit_far_stacks(
        [dict(bare)], stacking=[_stack(3361.0)], mid_price=_MID, cfg=_CFG
    )
    assert len(on_edge) == 1

    past_edge = admit_far_stacks(
        [dict(bare)], stacking=[_stack(3361.1)], mid_price=_MID, cfg=_CFG
    )
    assert len(past_edge) == 2


def test_annotation_copies_the_row_and_leaves_the_caller_list_alone():
    rows = [_row(3360.0)]
    original_sources = list(rows[0]["sources"])
    out = admit_far_stacks(
        rows, stacking=[_stack(3360.4)], mid_price=_MID, cfg=_CFG
    )
    assert out[0] is not rows[0]
    assert rows[0]["sources"] == original_sources


def test_annotation_recomputes_confluence():
    """`confluence` is defined as more than one source agreeing on a price, so a
    row that gains a source and keeps `confluence` False would contradict its own
    `sources` list. Tier-gated exactly as `rank_targets` gates it."""
    rows = [_row(3360.0, tier="A", sources=["resting"])]
    out = admit_far_stacks(
        rows, stacking=[_stack(3360.4)], mid_price=_MID, cfg=_CFG
    )
    assert out[0]["confluence"] is True

    tier_c = [_row(3360.0, tier="C", sources=["hvn"])]
    out_c = admit_far_stacks(
        tier_c, stacking=[_stack(3360.4)], mid_price=_MID, cfg=_CFG
    )
    assert out_c[0]["confluence"] is False


def test_only_magnet_target_stacks_are_admitted():
    """A near stack is DEFENDED_LEVEL, which is a level being defended where price
    is, not a target somewhere else. Admitting it would put a target on top of the
    mid."""
    out = admit_far_stacks(
        [],
        stacking=[_stack(3352.0, state=DEFENDED_LEVEL, distance=20)],
        mid_price=_MID,
        cfg=_CFG,
    )
    assert out == []


def test_two_far_stacks_in_one_bin_admit_one_row():
    """The marker path publishes a stack per window flush, so one shelf that keeps
    growing produces several entries at nearly one price."""
    out = admit_far_stacks(
        [],
        stacking=[_stack(3390.0), _stack(3390.6), _stack(3389.5)],
        mid_price=_MID,
        cfg=_CFG,
    )
    assert len(out) == 1


def test_a_stack_without_a_mid_is_not_admitted():
    """`above_price` and the distance band are both measured from the mid, so with
    no mid the row cannot be placed on a side and is dropped rather than guessed."""
    rows = [_row(3360.0)]
    out = admit_far_stacks(
        rows, stacking=[_stack(3390.0)], mid_price=None, cfg=_CFG
    )
    assert out == rows


def test_the_distance_band_is_measured_not_assumed():
    """`medium` and `far` are the clusterer's own bands off `medium_max_ticks`. A
    MAGNET_TARGET is only "not near", which reaches well into the medium band, so
    labelling every admitted row `far` would misreport most of them."""
    out = admit_far_stacks(
        [],
        stacking=[_stack(3370.0, distance=200), _stack(3400.0, distance=500)],
        mid_price=_MID,
        cfg=_CFG,
    )
    by_price = {r["price_zone"]: r for r in out}
    assert by_price[3370.0]["distance_category"] == "medium"
    assert by_price[3400.0]["distance_category"] == "far"


def test_a_stack_with_no_price_is_skipped():
    out = admit_far_stacks(
        [], stacking=[{"marker_state": MAGNET_TARGET}], mid_price=_MID, cfg=_CFG
    )
    assert out == []
