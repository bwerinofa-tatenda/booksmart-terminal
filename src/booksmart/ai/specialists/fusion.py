"""Deterministic fusion — the single CODE-OWNED votable ledger (FORK 1).

``fuse_panel(panel) -> FusionPanel`` collapses the 6 specialist findings into one
votable ledger the shadow brain consumes:

  * ``fuse_flow_vote`` collapses the flow duo (svi + cumulative_delta)
    to ONE vote. The vote is non-zero ONLY if every PRESENT flow
    leg agrees on ``CURRENT_BIAS``; opposing non-zero legs ⇒
    ``vote=0, INTERNAL_DISAGREE``; flat/mixed-flat legs ⇒
    ``vote=0, INCONCLUSIVE`` (or, under the ``emerging_enabled`` flag, an ADVISORY
    ``vote=0, EMERGING`` lean when one leg leads, none oppose, and the lean is
    unexhausted; the LONE-leg counting demotion additionally requires
    ``emerging_counts_lone_leg`` — see ``fuse_flow_vote``). A
    warming SVI ⇒ ``agreement=WARMING, vote=0``
    (flow only past WARMING_UP). ``quality`` is a descriptor set from SVI
    (ABSORBING/divergence flag exhaustion) — it NEVER contributes a vote.
  * ``fuse_shared_level(vp, liq)`` returns the VP vote-weight ``1.0`` or ``1.5``:
    VP and book-liquidity resting on the same level (``PRIMARY_LEVEL`` within the
    $2.0 / 20-tick grid) ⇒ ``1.5`` (semi-independent), else ``1.0``.
  * ``FusionPanel`` carries ``flow_vote``, the non-flow ``dim_votes``, the float
    ``alignment_score`` (aligned dims summed with the shared-level weight), and the
    INTEGER ``dimensions_aligned = floor(alignment_score)`` (the bias_tracker
    contract is integer-safe — the fractional precision lives only in
    ``alignment_score``). DEFER / degraded findings contribute 0 and are excluded.

``render_panel_block(fusion, panel) -> str`` renders the ``<specialist_panel>`` the
shadow prompt injects; ``validate_directive`` enforces that the LLM's emitted
``dimensions_aligned`` matches the code-owned count (one repair, then fail).
"""

from __future__ import annotations

import math
from datetime import datetime, timezone
from dataclasses import dataclass

from booksmart.ai.specialists.contract import Finding

# The flow duo — two transforms of ONE signed-volume series; collapses to ONE
# vote.
_FLOW_LEGS = ("svi", "cumulative_delta")

# Non-flow votable dimensions: specialist key → the <dimensions> legend dimension.
# volume_profile is semi-independent of book-liquidity (shared traded-volume grid)
# and carries the shared-level vote_weight (1.0 / 1.5).
_DIM_OF_KEY = {
    "liquidity": "BOOK-LIQUIDITY",
    "options": "OPTIONS/GAMMA",
    "large_trades": "LARGE-PRINTS",
    "volume_profile": "VOLUME-PROFILE",
}

# Co-location grid DEFAULT — GC's $2.0 / 20-tick window (cluster_ticks 20 × tick
# 0.10). It is the fallback when no per-product grid is threaded in (bare callers /
# tests); the live path passes ``level_grid = heatmap.cluster_ticks × spec.tick_size``
# so ES/NQ join on their OWN grid (ES 16×0.25 = $4, NQ 60×0.25 = $15) rather than
# GC's $2 (council #11).
_SHARED_LEVEL_GRID = 2.0

# The collinearity legend, rendered VERBATIM into the panel so the brain reads the
# same suite-to-dimension map (and is told the flow duo is already collapsed). It
# is a FIVE-dimension ledger: absorption-at-levels is NOT an independent dimension —
# it is the liquidity specialist's decisive sub-stream and its HELD/BROKEN/REJECTED
# verdicts are ALREADY folded into the single BOOK-LIQUIDITY vote (matching
# _DIM_OF_KEY, which has no absorption key). Presenting it as a sixth votable row
# would invite the brain to double-count a dimension the code cannot represent.
_COLLINEARITY_LEGEND = (
    '<dimensions note="Confluence is counted over INDEPENDENT dimensions '
    "(CRB 0.1), never over section count. The flow duo is collinear: "
    "SVI and Cumulative Delta are two "
    "transforms of ONE signed-volume series — collapse them to ONE vote. "
    "Absorption-at-levels is NOT a separate dimension: it is the liquidity "
    "specialist's decisive sub-stream, already folded into the BOOK-LIQUIDITY "
    "vote below. Volume Profile is semi-independent of book-liquidity (shared "
    "traded-volume grid): count ~1.5 not 2 when they rest on the same "
    'level.">\n'
    "1. FLOW (collinear -> ONE vote): delta + svi\n"
    "2. BOOK-LIQUIDITY (incl. absorption-at-levels sub-stream): heatmap + "
    "liquidity_markers + liquidity_targets + absorption_at_levels\n"
    "3. OPTIONS/GAMMA: options + hedging_pressure\n"
    "4. LARGE-PRINTS: large_trades\n"
    "5. VOLUME-PROFILE VALUE: volume_profile (semi-independent of dim 2; "
    "~1.5 votes max when on a shared level)\n"
    "</dimensions>"
)


def _bias_sign(finding: Finding | None) -> int:
    """+1 for LONG, -1 for SHORT, 0 otherwise / for an absent / degraded finding."""
    if finding is None or finding.degraded:
        return 0
    if finding.bias == "LONG":
        return 1
    if finding.bias == "SHORT":
        return -1
    return 0


@dataclass(frozen=True)
class FlowVote:
    """The collapsed flow duo — ONE vote, plus a non-voting quality descriptor.

    ``direction`` is LONG / SHORT / NEUTRAL; ``vote`` ∈ {-1, 0, +1}; ``agreement``
    ∈ {COHERENT, INTERNAL_DISAGREE, INCONCLUSIVE, WARMING, EMERGING}. ``EMERGING``
    (Phase 5 / P3, flag-gated) is an ADVISORY, NON-COUNTING lean — EXACTLY ONE leading
    directional leg while at least one OTHER PRESENT leg is NEUTRAL (none opposing) and
    the lean is NOT exhausted; it carries a ``direction`` but ``vote=0`` so it never
    moves ``dimensions_aligned``. A LONE present directional leg whose siblings are
    ABSENT is COHERENT (all present legs agree), never EMERGING, so flipping the flag
    never changes what counts. ``quality`` is the SVI durability/exhaustion
    descriptor (never a vote).
    """

    direction: str
    vote: int
    agreement: str
    quality: str


@dataclass(frozen=True)
class DimVote:
    """One non-flow votable dimension's contribution.

    ``vote`` ∈ {-1, 0, +1} (0 = DEFER/degraded/neutral, excluded); ``weight`` is the
    confluence weight (1.0, or 1.5 for VP co-located with book-liquidity);
    ``present`` is False for a DEFER/degraded finding.
    """

    dimension: str
    key: str
    vote: int
    weight: float
    present: bool


@dataclass(frozen=True)
class FusionPanel:
    """The code-owned votable ledger derived from a ``SpecialistPanel``.

    ``alignment_score`` sums the aligned dimensions (flow vote counts 1 when
    non-zero; each non-flow aligned dim counts its weight, VP 1.5 when co-located);
    ``dimensions_aligned = floor(alignment_score)`` is the INTEGER the
    ``<brief_directive>`` carries (bias_tracker parses it with ``int(...)``).
    """

    flow_vote: FlowVote
    dim_votes: dict[str, DimVote]
    alignment_score: float
    dimensions_aligned: int
    long_alignment_score: float
    short_alignment_score: float
    panel_id: str
    shared_level_weight: float = 1.0

    @property
    def long_dimensions_aligned(self) -> int:
        return math.floor(self.long_alignment_score)

    @property
    def short_dimensions_aligned(self) -> int:
        return math.floor(self.short_alignment_score)

    @property
    def dominant_side(self) -> str:
        if self.long_alignment_score > self.short_alignment_score:
            return "LONG"
        if self.short_alignment_score > self.long_alignment_score:
            return "SHORT"
        return "TIE" if self.alignment_score > 0 else "NONE"

    def dimensions_for_bias(self, bias: str | None) -> int:
        if self.dominant_side == "TIE":
            return 0
        if bias == "LONG":
            return self.long_dimensions_aligned
        if bias == "SHORT":
            return self.short_dimensions_aligned
        return 0


def fuse_flow_vote(
    findings: dict[str, Finding],
    *,
    emerging_enabled: bool = False,
    emerging_counts_lone_leg: bool = False,
) -> FlowVote:
    """Collapse the flow duo to ONE vote (ANY disagreement ⇒ 0).

    The vote is non-zero ONLY when EVERY present (non-degraded) flow leg carries
    EXACTLY the same LONG or SHORT bias. The load-bearing invariant is "all present
    legs must agree": a NEUTRAL (or DEFER) finding from a non-degraded leg is NOT an
    abstention — it declines the directional stance the other legs took, so the vote
    is 0 with ``INCONCLUSIVE``. Opposing non-zero signs use ``INTERNAL_DISAGREE``.
    A degraded/warming SVI ⇒ WARMING, vote 0 (flow only past WARMING_UP).

    ``emerging_enabled`` (Phase 5 / P3) surfaces the EARLIEST flow lean as an ADVISORY
    ``EMERGING`` state (``direction`` = the leading leg's sign, ``vote=0``): EXACTLY ONE
    present directional leg, none opposing, the other legs NEUTRAL *or absent* — the
    model-facing contract in ``trader_expert.md`` — UNLESS the lean is already exhausted
    (``_flow_quality`` flags SVI ABSORBING), which falls through to INCONCLUSIVE.
    Pure-NEUTRAL present legs stay INCONCLUSIVE. EMERGING always carries ``vote=0``.

    ``emerging_counts_lone_leg`` gates the ONE counting change: a LONE present
    directional leg whose siblings are ABSENT is counted COHERENT (``vote=+/-1``) unless
    BOTH flags are on, in which case it is demoted to the ``vote=0`` EMERGING lean (the
    leading leg is early evidence, not a confirmed vote). With the count flag OFF the
    counted ledger is byte-identical to pre-P3 in every case — the render flag alone
    only reclassifies the (never-counting) present-NEUTRAL-sibling case from
    INCONCLUSIVE to the advisory EMERGING. NOTE: under the promoted specialist
    architecture ``fuse_panel`` feeds the SOLE production bias path — these flags are
    LIVE production behavior, not a shadow experiment. Both off ⇒ byte-identical
    pre-P3. The flags never touch INTERNAL_DISAGREE / WARMING nor genuine >=2-leg
    COHERENT agreement.
    """
    svi = findings.get("svi")
    quality = _flow_quality(findings)

    # Warming SVI (code-owned degraded state) ⇒ no flow vote, regardless of legs.
    if svi is None or svi.degraded:
        return FlowVote(direction="NEUTRAL", vote=0, agreement="WARMING", quality=quality)

    # The flow legs that have a finding in this panel (a leg with NO finding at all
    # is genuinely absent — absence ≠ NEUTRAL — and does not break coherence). A
    # leg that IS present must be HEALTHY: a degraded (DEFER) cumulative_delta
    # leg is a present-but-unhealthy leg, NOT an abstention. The
    # load-bearing invariant is "every runtime-present flow leg must be healthy AND
    # identically directional"; a single degraded present leg collapses the vote.
    present_legs = [findings[leg] for leg in _FLOW_LEGS if findings.get(leg) is not None]
    if not present_legs:
        return FlowVote(direction="NEUTRAL", vote=0, agreement="WARMING", quality=quality)

    # Any present-but-degraded NON-SVI leg ⇒ INCONCLUSIVE (the panel cannot
    # claim a coherent flow vote when one of its legs has no usable reading). SVI is
    # handled above as WARMING; here we cover a degraded CVD leg.
    if any(leg.degraded for leg in present_legs):
        return FlowVote(direction="NEUTRAL", vote=0, agreement="INCONCLUSIVE", quality=quality)

    # ALL present (healthy) legs must carry the SAME directional (non-zero) sign for a
    # counted COHERENT vote. A NEUTRAL present leg is a 0 here — it does not match a
    # +1/-1 sibling, so it collapses the vote (the "all present legs must agree"
    # doctrine, not 2-of-3).
    #
    # DECISION-7 (P3) + go-live DP3: a LONE present directional leg
    # (len(non_zero) == 1, siblings NEUTRAL or ABSENT) is the EARLIEST lean. It is
    # demoted from a counted COHERENT vote to the advisory vote-0 EMERGING ONLY when
    # BOTH flags are on — the ONE case where flags change counted
    # dimensions_aligned, and it is LIVE production behavior (fuse_panel feeds the
    # sole bias path). Count flag OFF ⇒ counted ledger byte-identical to pre-P3.
    present_signs = [_bias_sign(leg) for leg in present_legs]
    non_zero = [s for s in present_signs if s != 0]
    first = present_signs[0]
    lone_leading_leg = (
        emerging_enabled and emerging_counts_lone_leg and len(non_zero) == 1
    )
    if first != 0 and all(s == first for s in present_signs) and not lone_leading_leg:
        direction = "LONG" if first > 0 else "SHORT"
        return FlowVote(direction=direction, vote=first, agreement="COHERENT", quality=quality)

    if any(s > 0 for s in present_signs) and any(s < 0 for s in present_signs):
        return FlowVote(direction="NEUTRAL", vote=0, agreement="INTERNAL_DISAGREE", quality=quality)

    # ── EMERGING (advisory, NON-counting) — Phase 5 / P3, Decision 7. Reached for any
    # single-directional-leg shape the COHERENT / INTERNAL_DISAGREE checks did not claim:
    # a LONE directional leg (siblings ABSENT, rerouted here by ``lone_leading_leg``
    # above) OR a directional leg beside a PRESENT-NEUTRAL sibling. ``len(non_zero) == 1``
    # is the "EXACTLY ONE leg carries direction" contract — a SECOND same-direction
    # present leg (e.g. [+1, +1, 0]) is a partial 2-of-3 agreement, not the earliest
    # single-leg lean, and falls through to INCONCLUSIVE. The lean is surfaced ``vote=0``
    # UNLESS already EXHAUSTED (``_flow_quality`` flags SVI ABSORBING —
    # a late lean, not early), in which case it falls through to INCONCLUSIVE. Empty
    # ``non_zero`` (pure-NEUTRAL) also stays INCONCLUSIVE. ``non_zero[0]`` is the lean sign.
    if emerging_enabled:
        if len(non_zero) == 1 and "EXHAUSTION" not in quality:
            direction = "LONG" if non_zero[0] > 0 else "SHORT"
            return FlowVote(direction=direction, vote=0, agreement="EMERGING", quality=quality)

    return FlowVote(direction="NEUTRAL", vote=0, agreement="INCONCLUSIVE", quality=quality)


def _flow_quality(findings: dict[str, Finding]) -> str:
    """Durability / exhaustion descriptor from SVI.

    SVI ABSORBING flags exhaustion. This is a label only — it NEVER changes the
    vote.
    """
    bits: list[str] = []
    svi = findings.get("svi")
    if svi is not None and not svi.degraded and svi.state == "ABSORBING":
        bits.append("EXHAUSTION(svi_absorbing)")
    return " ".join(bits) if bits else "NONE"


def fuse_shared_level(
    vp_finding: Finding | None,
    liq_finding: Finding | None,
    *,
    grid: float = _SHARED_LEVEL_GRID,
) -> float:
    """VP vote-weight: 1.5 when VP and book-liquidity AGREE on the same level, else 1.0.

    Co-location is a ``PRIMARY_LEVEL`` match within the per-product ``grid`` AND the
    two findings sharing the same non-zero directional bias. The 1.5 is a confluence
    bonus for two semi-independent dimensions pointing the SAME way at one level; VP
    and book-liquidity resting on the same price but on OPPOSITE sides (e.g. VP
    SHORT into a level the book is defending LONG) is a conflict, not confluence, and
    earns no bonus. A DEFER/degraded VP or liquidity finding, a missing PRIMARY_LEVEL
    on either, or opposite/neutral directions all yield the default 1.0.
    """
    if vp_finding is None or vp_finding.degraded or vp_finding.primary_level is None:
        return 1.0
    if liq_finding is None or liq_finding.degraded or liq_finding.primary_level is None:
        return 1.0
    if abs(vp_finding.primary_level - liq_finding.primary_level) > grid:
        return 1.0
    # Same level — require the same non-zero direction (no bonus for a conflict).
    vp_sign = _bias_sign(vp_finding)
    if vp_sign != 0 and vp_sign == _bias_sign(liq_finding):
        return 1.5
    return 1.0


def fuse_panel(
    panel,
    *,
    emerging_enabled: bool = False,
    emerging_counts_lone_leg: bool = False,
    level_grid: float = _SHARED_LEVEL_GRID,
) -> FusionPanel:
    """Fuse a ``SpecialistPanel`` into the code-owned ``FusionPanel`` ledger.

    ``alignment_score`` is the DOMINANT-side confluence tally, NOT a sum over every
    non-zero vote. Each present directional dimension contributes its weight to its
    OWN side (LONG / SHORT); the flow vote contributes 1.0 to the flow direction's
    side; ``alignment_score = max(long_side, short_side)``. This is the fix for two
    miscounts: (1) a 2-LONG / 2-SHORT panel must report 2 aligned dims (the dominant
    side), never 4; (2) a same-direction CO-LOCATED VP+book pair contributes a
    COMBINED 1.5 to that side (VP's 1.5 weight SUPPRESSES liquidity's separate 1.0),
    never 2.5.
    """
    findings = panel.findings
    flow_vote = fuse_flow_vote(
        findings,
        emerging_enabled=emerging_enabled,
        emerging_counts_lone_leg=emerging_counts_lone_leg,
    )

    vp_finding = findings.get("volume_profile")
    liq_finding = findings.get("liquidity")
    shared_weight = fuse_shared_level(vp_finding, liq_finding, grid=level_grid)
    # A same-direction co-located VP+book pair is fused into ONE 1.5 contribution:
    # VP carries the 1.5 and liquidity's individual 1.0 is suppressed so the pair
    # totals 1.5 (semi-independent), not 2.5.
    colocated_pair = (
        shared_weight == 1.5
        and _bias_sign(vp_finding) != 0
        and _bias_sign(vp_finding) == _bias_sign(liq_finding)
    )

    dim_votes: dict[str, DimVote] = {}
    for key, dimension in _DIM_OF_KEY.items():
        finding = findings.get(key)
        present = finding is not None and not finding.degraded
        sign = _bias_sign(finding)
        if key == "volume_profile":
            weight = shared_weight
        elif key == "liquidity" and colocated_pair:
            # The co-located VP+book pair is ONE 1.5 contribution carried by VP;
            # liquidity's individual weight is FOLDED to 0.0 so the RENDERED ledger
            # advertises 1.5 total for the pair, never 1.0 (liquidity) + 1.5 (VP) =
            # 2.5. The score already suppresses liquidity (loop below); this makes
            # the rendered effective weight consistent with the score.
            weight = 0.0
        else:
            weight = 1.0
        dim_votes[dimension] = DimVote(
            dimension=dimension,
            key=key,
            vote=sign,
            weight=weight,
            present=present,
        )

    # Accumulate per-side confluence tallies. Each present directional dim adds its
    # weight to its OWN side; the flow vote adds 1.0 to the flow side. The
    # co-located VP+book pair is counted ONCE at 1.5 (liquidity's 1.0 suppressed).
    side_tally: dict[int, float] = {1: 0.0, -1: 0.0}
    if flow_vote.vote != 0:
        side_tally[flow_vote.vote] += 1.0
    for dimension, dv in dim_votes.items():
        if dv.vote == 0:
            continue
        if colocated_pair and dv.key == "liquidity":
            continue  # folded into VP's 1.5 below
        side_tally[dv.vote] += dv.weight

    long_score = side_tally[1]
    short_score = side_tally[-1]
    score = max(long_score, short_score)
    dimensions_aligned = math.floor(score)
    return FusionPanel(
        flow_vote=flow_vote,
        dim_votes=dim_votes,
        alignment_score=score,
        dimensions_aligned=dimensions_aligned,
        long_alignment_score=long_score,
        short_alignment_score=short_score,
        panel_id=getattr(panel, "panel_id", ""),
        shared_level_weight=shared_weight,
    )


def render_panel_block(fusion: FusionPanel, panel) -> str:
    """Render the ``<specialist_panel>`` block the shadow prompt injects.

    Emits a SINGLE ``<flow_vote>`` (the collapsed duo), a ``<flow_detail>`` with
    the 2 raw flow findings labelled "ONE vote — ALREADY collapsed; do not
    re-count", votable ``<dim/>`` rows for the non-flow dimensions (volume_profile
    carrying its ``vote_weight``), the CODE-derived ``dimensions_aligned`` /
    ``alignment_score``, plus the collinearity legend verbatim. The block opens with
    a ``generated_at`` attribute (UTC ISO) when the panel carries its generation epoch.
    """
    findings = panel.findings
    fv = fusion.flow_vote
    # Stamp the panel's generation time so downstream consumers (the 10-min micro
    # slots reuse one panel for up to ~75 min) can read its age. panel.generated_at
    # is the fan-out wall-clock epoch (seconds); absent on older fixtures ⇒ no attr.
    generated_at = getattr(panel, "generated_at", None)
    gen_attr = ""
    if isinstance(generated_at, (int, float)):
        gen_attr = ' generated_at="%s"' % datetime.fromtimestamp(
            generated_at, tz=timezone.utc
        ).isoformat(timespec="seconds")
    lines: list[str] = [
        '<specialist_panel id="%s"%s>' % (fusion.panel_id, gen_attr)
    ]

    # EMERGING carries advisory="true" so the brain reads the leading-leg lean as a
    # NON-counting early read (vote stays "+0"); every other agreement renders exactly
    # as before (byte-identical), so the coherent/inconclusive panels are unchanged.
    advisory_attr = ' advisory="true"' if fv.agreement == "EMERGING" else ""
    lines.append(
        '  <flow_vote direction="%s" vote="%+d" agreement="%s" quality="%s"%s/>'
        % (fv.direction, fv.vote, fv.agreement, fv.quality, advisory_attr)
    )
    lines.append(
        '  <flow_detail note="ONE vote — ALREADY collapsed; do not re-count">'
    )
    for leg in _FLOW_LEGS:
        f = findings.get(leg)
        if f is None:
            continue
        lines.append(
            '    <leg key="%s" bias="%s" state="%s" trajectory="%s" degraded="%s"/>'
            % (leg, f.bias, f.state, f.trajectory, str(f.degraded).lower())
        )
    lines.append("  </flow_detail>")

    # Render the EFFECTIVE vote_weight on EVERY votable dim row (not only VP) so the
    # rendered ledger never advertises an implicit 1.0 for a folded dimension. A
    # co-located VP+book pair shows VP=1.5 AND liquidity=0.0 (folded), totalling 1.5
    # — never liquidity 1.0 + VP 1.5 = 2.5 (the review's narrative double-count).
    liq_folded = (
        fusion.shared_level_weight == 1.5
        and "BOOK-LIQUIDITY" in fusion.dim_votes
        and fusion.dim_votes["BOOK-LIQUIDITY"].weight == 0.0
    )
    for dimension, dv in fusion.dim_votes.items():
        f = findings.get(dv.key)
        bias = f.bias if f is not None else "NEUTRAL"
        fold_attr = ""
        if dv.key == "liquidity" and liq_folded:
            fold_attr = ' folded_into="VOLUME-PROFILE" note="co-located: counted once at 1.5 via VP"'
        lines.append(
            '  <dim name="%s" key="%s" bias="%s" vote="%+d" vote_weight="%.1f"%s present="%s"/>'
            % (dimension, dv.key, bias, dv.vote, dv.weight, fold_attr, str(dv.present).lower())
        )

    lines.append(
        '  <fusion dominant_dimensions_aligned="%d" dominant_alignment_score="%.1f" '
        'long_dimensions_aligned="%d" short_dimensions_aligned="%d" '
        'long_alignment_score="%.1f" short_alignment_score="%.1f" '
        'dominant_side="%s"/>'
        % (
            fusion.dimensions_aligned,
            fusion.alignment_score,
            fusion.long_dimensions_aligned,
            fusion.short_dimensions_aligned,
            fusion.long_alignment_score,
            fusion.short_alignment_score,
            fusion.dominant_side,
        )
    )
    lines.append(_COLLINEARITY_LEGEND)
    lines.append("</specialist_panel>")
    return "\n".join(lines)


# ── Directive validation (FORK 1) ────────────────────────────────────────────


class DirectiveMismatch(Exception):
    """The brain's ``dimensions_aligned`` disagreed with the code-owned count."""

    def __init__(self, brain_count: int | None, code_count: int) -> None:
        self.brain_count = brain_count
        self.code_count = code_count
        super().__init__(
            f"brain dimensions_aligned={brain_count} != code count={code_count}"
        )


@dataclass(frozen=True)
class DirectiveValidation:
    """Outcome of validating a brain directive against the code-owned count.

    ``repaired_text`` carries the re-emitted brief from the repair re-prompt
    (``None`` when no repair fired). The caller MUST persist/cache this corrected
    text — not the pre-repair brief whose directive disagreed — so the shadow
    canonical brief and ``staging_market_briefs`` reflect the validated directive.
    """

    ok: bool
    brain_count: int | None
    code_count: int
    repaired: bool = False
    repaired_text: str | None = None


def repair_directive_hint(fusion: FusionPanel, bias: str | None) -> str:
    """The one-line repair instruction stating the bias-resolved code count."""
    bias_label = bias if bias in ("LONG", "SHORT") else "NEUTRAL"
    code_count = fusion.dimensions_for_bias(bias_label)
    if fusion.dominant_side == "TIE":
        return (
            "Your <brief_directive> dimensions_aligned disagrees with the code-owned "
            "specialist panel. The panel is tied "
            f"(LONG={fusion.long_dimensions_aligned}, "
            f"SHORT={fusion.short_dimensions_aligned}), so the CODE count is 0 "
            "regardless of emitted bias. Re-emit the directive with "
            "dimensions_aligned=0; do not re-count the raw sections."
        )
    return (
        "Your <brief_directive> dimensions_aligned disagrees with the code-owned "
        f"specialist panel. For bias={bias_label}, the CODE count is {code_count} "
        f"(LONG={fusion.long_dimensions_aligned}, SHORT={fusion.short_dimensions_aligned}; "
        "flow duo already collapsed to ONE vote). Re-emit the directive with "
        f"dimensions_aligned={code_count}; do not re-count the raw sections."
    )


async def validate_directive(
    fusion: FusionPanel,
    brief_text: str,
    reprompt,
):
    """Validate a brain directive's ``dimensions_aligned`` against the code count.

    Parses ``dimensions_aligned`` from the emitted ``<brief_directive>`` and
    compares it to ``fusion.dimensions_aligned``. On a match ⇒ ``ok=True``. On a
    mismatch ⇒ exactly ONE repair re-prompt (``reprompt(hint) -> brief_text``);
    if the repaired directive matches ⇒ ``ok=True, repaired=True``; otherwise the
    brief FAILS (``ok=False`` — the caller persists the failure, never silently
    accepts). ``reprompt`` is an async callable returning the re-emitted brief.
    """
    parsed = _parse_directive(brief_text)
    parsed_ok = parsed is not None and not parsed.malformed
    brain_bias = parsed.bias if parsed_ok else None
    brain_count = parsed.dimensions_aligned if parsed_ok else None
    code_count = fusion.dimensions_for_bias(brain_bias)
    if brain_count == code_count:
        return DirectiveValidation(ok=True, brain_count=brain_count, code_count=code_count)

    # Exactly ONE repair attempt, stating the code count. The repaired brief is
    # returned (repaired_text) so the caller persists/caches the CORRECTED text,
    # not the pre-repair brief whose directive disagreed.
    repair_hint = repair_directive_hint(fusion, brain_bias)
    if not parsed_ok:
        repair_hint = (
            "The <brief_directive> is missing or malformed; bias must be LONG, "
            f"SHORT, or NEUTRAL. {repair_hint}"
        )
    repaired_text = await reprompt(repair_hint)
    repaired = _parse_directive(repaired_text)
    repaired_ok = repaired is not None and not repaired.malformed
    repaired_bias = repaired.bias if repaired_ok else None
    repaired_count = repaired.dimensions_aligned if repaired_ok else None
    repaired_code_count = fusion.dimensions_for_bias(repaired_bias)
    if repaired_count == repaired_code_count:
        return DirectiveValidation(
            ok=True, brain_count=repaired_count, code_count=repaired_code_count,
            repaired=True, repaired_text=repaired_text,
        )
    return DirectiveValidation(
        ok=False, brain_count=repaired_count, code_count=repaired_code_count,
        repaired=True, repaired_text=repaired_text,
    )


def _parse_directive(brief_text: str | None):
    """Parse a ``<brief_directive>`` into the production ``ParsedBrief`` shape.

    Reuses the production directive parser so the validation reads exactly what
    bias_tracker will read downstream.
    """
    from booksmart.signals import bias_tracker

    return bias_tracker.parse_brief_directive(brief_text)
