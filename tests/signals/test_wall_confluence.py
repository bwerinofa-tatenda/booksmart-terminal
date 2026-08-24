"""A ranked level sitting AT a gamma wall scores differently (OPT.2, route 1).

Q-OPT.2's complaint in its own words: keeping the walls out of the grid means "a
defended level **at** the put wall and a defended level in open space score
identically, which is plainly wrong", because the biggest gamma strikes act like
gravity and a defence there has a mechanical reason to hold.

Route 1, ratified 2026-08-24, puts that annotation on the ``CanonicalMagnet``
inside ``_build_catalogue`` and NOWHERE else. It never writes to
``heatmap_targets_ranked``, which is the liquidity specialist's own payload and
whose ``("liquidity", "OPT")`` cell the cross-indicator matrix declares a GAP.

The scoring half is what makes it more than a label. ``confluence`` is the second
key in both magnet sorts (``_usable_magnets`` and ``_best_match``), so it decides
which magnet survives the dedupe and how the survivor ranks. A magnet's
``source_tags`` is read by nothing at all, so a tag on its own would have been
inert - which is the point of ``test_the_wall_annotation_reaches_the_sort``.
"""

from __future__ import annotations

from booksmart.signals import construction as C

_FRESH = {"options": {"freshness": "live", "coverage_complete": True}}


def _gc() -> C.ConstructionParams:
    """The same GC params the construction suite next door builds."""
    return C.construction_params_for_product(
        "GC", tick=0.10, level_grid_ticks=20, min_t1_ticks=30,
        front_run_ticks=2, strong_front_run_ticks=3, block_min_size=20,
    )


def _row(price, *, tier="C", width=20, confluence=False, placement=None):
    """One ranked grid row as ``rank_targets`` returns it."""
    return {
        "price_zone": price,
        "zone_width_ticks": width,
        "above_price": True,
        "role": "resistance",
        "tier": tier,
        "sources": ["resting"],
        "confluence": confluence,
        "qualifies_t1": True,
        "placement_price": placement,
    }


def _ctx(rows, *, call_wall=None, put_wall=None, fresh=True):
    ctx = {"heatmap_targets_ranked": rows}
    if call_wall is not None or put_wall is not None:
        ctx["options"] = {}
        if call_wall is not None:
            ctx["options"]["call_wall_strike"] = call_wall
        if put_wall is not None:
            ctx["options"]["put_wall_strike"] = put_wall
    if fresh:
        ctx["_freshness_meta"] = _FRESH
    return ctx


def _ranked(cat):
    return [m for m in cat if m.origin == "ranked"]


def test_a_level_in_open_space_is_unchanged():
    """P1 adds, never rewires. With no walls in the context at all, the ranked
    magnet is exactly what it was before OPT.2."""
    cat = C._build_catalogue(_ctx([_row(4000.0)]), _gc())
    assert len(cat) == 1
    assert cat[0].confluence is False
    assert cat[0].source_tags == ("resting",)


def test_a_level_at_the_call_wall_is_marked_confluent():
    cat = _ranked(C._build_catalogue(_ctx([_row(4000.0)], call_wall=4000.0), _gc()))
    assert len(cat) == 1
    assert cat[0].confluence is True
    assert "call_wall" in (cat[0].source_tags or ())


def test_a_level_at_the_put_wall_is_marked_confluent():
    cat = _ranked(C._build_catalogue(_ctx([_row(3900.0)], put_wall=3900.0), _gc()))
    assert len(cat) == 1
    assert cat[0].confluence is True
    assert "put_wall" in (cat[0].source_tags or ())


def test_a_level_away_from_the_wall_is_not_marked():
    """The wall has to be inside the level's own bin. A wall $20 away is a
    different place, and marking it would make the annotation meaningless by
    making it universal."""
    cat = _ranked(C._build_catalogue(_ctx([_row(4000.0)], call_wall=4020.0), _gc()))
    assert len(cat) == 1
    assert cat[0].confluence is False
    assert "call_wall" not in (cat[0].source_tags or ())


def test_the_match_is_the_levels_own_bin_not_one_tick():
    """The bin is 20 ticks wide at GC's 0.10, so half-width is 1.00 and a wall
    inside it is at this level. Matching on `target_match_ticks` instead would be
    a single tick, one twentieth of the bin, so a wall would land inside the
    tolerance about one time in twenty and the annotation would almost never
    fire - shipped, correct, and invisible."""
    inside = _ranked(C._build_catalogue(_ctx([_row(4000.0)], call_wall=4000.9), _gc()))
    assert inside[0].confluence is True

    outside = _ranked(C._build_catalogue(_ctx([_row(4000.0)], call_wall=4001.1), _gc()))
    assert outside[0].confluence is False


def test_a_wall_on_the_bin_edge_is_inside_it():
    """Where the edge IS, not merely which side of it each case falls on. The two
    arms above sit 0.9 and 1.1 from a 1.00 half-width, so they straddle the rule
    and a widened or narrowed one still answers both the same way. This one sits
    on it: the bin is closed at its edge, so a wall exactly 1.00 away is at the
    level."""
    cat = _ranked(C._build_catalogue(_ctx([_row(4000.0)], call_wall=4001.0), _gc()))
    assert cat[0].confluence is True


def test_a_tier_a_level_is_matched_on_its_ZONE_not_its_placement():
    """The strongest levels are exactly where standing at the gamma matters, and
    they are the one shape whose magnet price is not its zone: A and B carry a
    placement price front-run off the block. The bin belongs to the zone, so that
    is what the wall is measured against. Here the placement is 2 ticks under the
    zone, so a wall 0.9 above the zone is inside the bin and 1.1 above the
    placement - matching on the placement would answer the other way."""
    row = _row(4000.0, tier="A", placement=3999.8)
    cat = _ranked(C._build_catalogue(_ctx([row], call_wall=4000.9), _gc()))
    assert len(cat) == 1
    assert cat[0].price == 3999.8
    assert cat[0].confluence is True


def test_a_row_with_no_width_falls_back_to_the_products_grid_width():
    """Real rows reach this without a width: the golden prompt fixture's own
    ranked row has no `zone_width_ticks`. The fallback is the product's grid
    width, 20 ticks on GC, so the half-width is unchanged at 1.00."""
    bare = _row(4000.0)
    del bare["zone_width_ticks"]
    inside = _ranked(C._build_catalogue(_ctx([dict(bare)], call_wall=4000.9), _gc()))
    assert inside[0].confluence is True

    outside = _ranked(C._build_catalogue(_ctx([dict(bare)], call_wall=4001.1), _gc()))
    assert outside[0].confluence is False


def test_a_stale_chain_marks_nothing():
    """Section 3 of the catalogue only builds wall magnets when coverage is
    complete. The annotation reads the same gate, so a stale chain cannot mark a
    level through a side door that the wall magnets themselves are barred from."""
    ctx = _ctx([_row(4000.0)], call_wall=4000.0, fresh=False)
    ctx["_freshness_meta"] = {"options": {"coverage_complete": False}}
    cat = _ranked(C._build_catalogue(ctx, _gc()))
    assert cat[0].confluence is False


def test_a_zero_strike_is_not_a_wall_at_all():
    """A chain that computed no wall publishes the strike as 0.0 rather than
    omitting it, which is why block 3 has always required a positive one. Block 3
    now reads its walls from the same place the annotation does, so this guard is
    what keeps a magnet from appearing at 0.0 minus the front-run, below every
    price on the tape and ahead of every real target in the sort."""
    cat = C._build_catalogue(_ctx([_row(4000.0)], call_wall=0.0, put_wall=3999.5), _gc())
    walls = [m for m in cat if m.origin == "options"]
    assert [m.raw_price for m in walls] == [3999.5]
    assert _ranked(cat)[0].source_tags == ("resting", "put_wall")


def test_an_existing_confluence_is_never_cleared():
    """The grid's own confluence (more than one book source agreeing) and the
    wall confluence are the same field for the same reason, so the annotation
    ORs into it and a level that was already confluent stays confluent."""
    cat = _ranked(C._build_catalogue(_ctx([_row(4000.0, confluence=True)]), _gc()))
    assert cat[0].confluence is True


def test_the_wall_annotation_reaches_the_sort():
    """The reason this ships as `confluence` rather than as a tag alone. Nothing
    reads a magnet's `source_tags`, so a tag would be inert; `confluence` is the
    second key in `_usable_magnets`, after tier and before origin. Two tier-C
    levels equidistant from entry, one at a wall: the wall one must come first."""
    rows = [_row(4000.0), _row(3900.0)]
    cat = C._build_catalogue(_ctx(rows, put_wall=3900.0), _gc())
    usable = C._usable_magnets(cat, 3950.0, "SHORT", _gc())
    at_wall = [m for m in usable if m.origin == "ranked" and m.price == 3900.0]
    assert at_wall and at_wall[0].confluence is True


def test_the_vp_restatement_skip_is_not_disturbed():
    """The wall tag must be appended AFTER `_is_vp_restatement` runs, never
    before. That guard skips a tier-C row whose sources are ALL volume-profile
    tags, and it uses `all(...)`, so a wall tag mixed into the tags it reads
    would flip the row from skipped to kept and silently add a magnet."""
    row = _row(4000.0)
    row["sources"] = ["poc"]
    row["level_type"] = "structure"
    cat = _ranked(C._build_catalogue(_ctx([row], call_wall=4000.0), _gc()))
    assert cat == []
