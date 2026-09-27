"""Deterministic fusion — the single CODE-OWNED votable ledger (FORK 1).

``fuse_panel(panel) -> FusionPanel`` collapses the 7 specialist findings into one
votable ledger the shadow brain consumes:

  * ``fuse_flow_vote`` collapses the flow duo (svi + cumulative_delta) to ONE vote.
    Abstention (F1), counter-states (B1) and the EMERGING lean (D435) are on it.
  * ``fuse_shared_level(vp, liq)`` returns 1.5 for a co-located, agreeing VP and
    book-liquidity pair, else 1.0. An OBSERVABLE since A4, never a weight.
  * ``FusionPanel`` carries ``flow_vote``, the non-flow ``dim_votes``, the
    ``alignment_score`` and the integer ``dimensions_aligned``, whose maximum is 5.

``render_panel_block`` renders the ``<specialist_panel>``; ``validate_directive``
enforces that the LLM's ``dimensions_aligned`` matches the code-owned count.
"""

from __future__ import annotations

import logging
import math
from dataclasses import dataclass
from datetime import datetime, timezone

from booksmart.ai.dimension_ledger import DIMENSION_ROWS
from booksmart.ai.specialists.contract import Finding

_logger = logging.getLogger(__name__)

# The flow duo — two transforms of ONE signed-volume series; collapses to ONE
# vote.
_FLOW_LEGS = ("svi", "cumulative_delta")

# Non-flow votable dimensions: specialist key → the <dimensions> legend dimension.
# volume_profile is deliberately NOT here (A4): its classifier has no non-degraded
# return path, so it could never contribute a vote.
_DIM_OF_KEY = {
    "liquidity": "BOOK-LIQUIDITY",
    "options": "OPTIONS/GAMMA",
    "large_trades": "LARGE-PRINTS",
    "candles": "CANDLES",
}

# Co-location grid DEFAULT — GC's $2.0 (cluster_ticks 20 × tick 0.10), used only by
# bare callers and tests. The live path threads ``heatmap.cluster_ticks ×
# spec.tick_size``, so ES/NQ join on their own grid ($4, $15) rather than GC's.
_SHARED_LEVEL_GRID = 2.0

# The collinearity legend, rendered VERBATIM into the panel. FIVE dimensions: the
# two absent keys are absorption-at-levels (already folded into the BOOK-LIQUIDITY
# vote) and volume_profile (not votable, A4). Rows live in ``ai.dimension_ledger``.
_COLLINEARITY_LEGEND = (
    '<dimensions note="Confluence is counted over INDEPENDENT dimensions '
    "(CRB 0.1), never over section count. The flow duo is collinear: "
    "SVI and Cumulative Delta are two "
    "transforms of ONE signed-volume series — collapse them to ONE vote. "
    "Absorption-at-levels is NOT a separate dimension: it is the liquidity "
    "specialist's decisive sub-stream, already folded into the BOOK-LIQUIDITY "
    "vote below. Volume Profile is NOT a votable dimension: read its value area "
    'as context for the rows below, never as a vote of its own.">\n'
    f"{DIMENSION_ROWS}"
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


# Per-leg STATES that publish ``bias="NEUTRAL"`` while making a STATEMENT rather than
# being silent, keyed by leg so a state name cannot leak. The criterion, its two
# cautions and the excluded states (B1): docs/standaside-f1-gate2-opus.md.
_COUNTER_STATES: dict[str, frozenset[str]] = {
    "svi": frozenset({"ABSORBING"}),
    "cumulative_delta": frozenset({"DIVERGENT"}),
}


def _is_counter_state(leg: str, finding: Finding | None) -> bool:
    """True when this leg's STATE is a statement rather than silence.

    A degraded leg is excluded: it is already collapsed by its own guard, and a
    DEFER carries no usable state to read.
    """
    if finding is None or finding.degraded:
        return False
    return finding.state in _COUNTER_STATES.get(leg, frozenset())


def _counter_state_blocks(findings: dict[str, Finding]) -> bool:
    """True when a counter-state leg forbids the COHERENT arm (B1).

    Two clauses, and this is deliberately no wider than they are:

    * a counter-state leg does NOT ABSTAIN. If its ``bias`` is NEUTRAL the COHERENT
      arm would skip it as silent, and it is not silent.
    * a counter-state leg does NOT CARRY a lone vote. Reachable only on the LLM
      path; the mech classifier forces ABSORBING to bias NEUTRAL.

    NOT touched: a counter-state leg that is DIRECTIONAL and AGREES with a
    directional sibling, which counted before F1 as well as after.
    ``test_svi_absorbing_flags_exhaustion_quality_without_changing_vote`` is that
    boundary.
    """
    counter_legs = [leg for leg in _FLOW_LEGS if _is_counter_state(leg, findings.get(leg))]
    if not counter_legs:
        return False
    if any(_bias_sign(findings[leg]) == 0 for leg in counter_legs):
        return True
    directional = [
        leg
        for leg in _FLOW_LEGS
        if findings.get(leg) is not None and _bias_sign(findings[leg]) != 0
    ]
    return len(directional) == 1 and directional[0] in counter_legs


@dataclass(frozen=True)
class FlowVote:
    """The collapsed flow duo — ONE vote, plus a non-voting quality descriptor.

    ``direction`` is LONG / SHORT / NEUTRAL; ``vote`` ∈ {-1, 0, +1}; ``agreement``
    ∈ {COHERENT, INTERNAL_DISAGREE, INCONCLUSIVE, WARMING, STALE_CLOCK, EMERGING}.

    ``COHERENT`` means at least one PRESENT leg carries a direction and no present
    leg contradicts it. Since F1 a healthy NEUTRAL leg abstains rather than vetoing;
    since B1 a counter-state leg (``_COUNTER_STATES``) contradicts instead, so it
    collapses the panel to INCONCLUSIVE and cannot carry a lone vote.

    ``EMERGING`` is an ADVISORY, NON-COUNTING lean, reachable only with both
    ``emerging`` flags on, which is the rollback hatch and off in production (D435).

    ``quality`` is the SVI durability/exhaustion descriptor (never a vote).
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

    Non-zero when a present (non-degraded) leg carries a LONG or SHORT bias and no
    present leg carries the opposite. A NEUTRAL finding from a HEALTHY leg ABSTAINS
    (F1) and reads as absence; a present-but-DEGRADED leg does not. Opposing signs
    give INTERNAL_DISAGREE, an all-abstaining panel INCONCLUSIVE, a warming SVI
    WARMING.

    Args:
        findings: specialist key to Finding, as published on the panel.
        emerging_enabled: surface the earliest lean as the advisory EMERGING state.
        emerging_counts_lone_leg: with the above, demote a LONE directional leg to
            that vote-0 lean instead of counting it COHERENT. Both flags on is the
            rollback hatch and off in production, and it is a LIVE change: D435.
    """
    svi = findings.get("svi")
    quality = _flow_quality(findings)

    # Degraded SVI (code-owned) voids the flow vote regardless of legs. The CAUSE is
    # reported: a stale clock is a feed fault, a warm-up clears itself (runtime.py:561).
    if svi is None or svi.degraded:
        stale = svi is not None and svi.failure_class == "stale_clock"
        if stale:
            _logger.info("panel.flow_blind_stale_clock quality=%s", quality)
        return FlowVote(
            direction="NEUTRAL",
            vote=0,
            agreement="STALE_CLOCK" if stale else "WARMING",
            quality=quality,
        )

    # A leg with NO finding is genuinely absent (absence ≠ NEUTRAL) and does not
    # break coherence. A present leg must be HEALTHY: a degraded (DEFER) leg is
    # present-but-unhealthy, not an abstention, so it collapses the vote.
    present_legs = [findings[leg] for leg in _FLOW_LEGS if findings.get(leg) is not None]
    if not present_legs:
        return FlowVote(direction="NEUTRAL", vote=0, agreement="WARMING", quality=quality)

    # Any present-but-degraded NON-SVI leg ⇒ INCONCLUSIVE (the panel cannot
    # claim a coherent flow vote when one of its legs has no usable reading). SVI is
    # handled above as WARMING; here we cover a degraded CVD leg.
    if any(leg.degraded for leg in present_legs):
        return FlowVote(direction="NEUTRAL", vote=0, agreement="INCONCLUSIVE", quality=quality)

    # F1: a healthy NEUTRAL leg ABSTAINS, so ``non_zero`` is the electorate. B1 and
    # the lone-leg demotion are GUARDS on this arm, not early returns, so
    # INTERNAL_DISAGREE keeps priority. docs/standaside-f1-gate2-opus.md, D435.
    present_signs = [_bias_sign(leg) for leg in present_legs]
    non_zero = [s for s in present_signs if s != 0]
    lead = non_zero[0] if non_zero else 0
    counter_state = _counter_state_blocks(findings)
    lone_leading_leg = (
        emerging_enabled and emerging_counts_lone_leg and len(non_zero) == 1
    )
    if (
        lead != 0
        and all(s == lead for s in non_zero)
        and not lone_leading_leg
        and not counter_state
    ):
        direction = "LONG" if lead > 0 else "SHORT"
        return FlowVote(direction=direction, vote=lead, agreement="COHERENT", quality=quality)

    if any(s > 0 for s in present_signs) and any(s < 0 for s in present_signs):
        return FlowVote(direction="NEUTRAL", vote=0, agreement="INTERNAL_DISAGREE", quality=quality)

    # EMERGING: advisory and NON-counting, reached only via ``lone_leading_leg``, so
    # only with BOTH flags on; an already EXHAUSTED lean falls through. Gated on the
    # pair, not on ``emerging_enabled`` alone, because M1 retired that arm: D435.
    if lone_leading_leg and "EXHAUSTION" not in quality:
        direction = "LONG" if non_zero[0] > 0 else "SHORT"
        return FlowVote(direction=direction, vote=0, agreement="EMERGING", quality=quality)

    return FlowVote(direction="NEUTRAL", vote=0, agreement="INCONCLUSIVE", quality=quality)


def _flow_quality(findings: dict[str, Finding]) -> str:
    """Durability / exhaustion descriptor from SVI.

    SVI ABSORBING flags exhaustion. This STRING is a label only and never changes
    a vote by itself; ``quality`` is read as a descriptor, not as an input.

    Do not read that as "ABSORBING never changes a vote", which is what this
    docstring said before B1 and is no longer true. The STATE reaches the vote by
    two other routes: ``_COUNTER_STATES`` collapses a panel where an ABSORBING leg
    is flat or is the lone carrier, and the both-flags EMERGING branch suppresses a
    lean when this label is present. What is unchanged is that neither route reads
    this string to decide anything except the EMERGING suppression.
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
    """1.5 when VP and book-liquidity AGREE on the same level, else 1.0.

    Co-location is a ``PRIMARY_LEVEL`` match within the per-product ``grid`` AND the
    two findings sharing the same non-zero directional bias. Opposite sides on one
    price is a conflict, not confluence, and reads 1.0; so do a DEFER/degraded
    finding, a missing PRIMARY_LEVEL and a neutral direction.

    SINCE A4 THIS IS AN OBSERVABLE, NOT A WEIGHT. It used to be volume_profile's
    vote_weight, and volume_profile is no longer a votable dimension. It survives
    because it is persisted to ``specialist_fusion_panels`` and rendered as the
    FusionStrip badge.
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
    side; ``alignment_score = max(long_side, short_side)``. This is the fix for the
    miscount where a 2-LONG / 2-SHORT panel reported 4 aligned dims rather than 2.

    Every votable dimension now carries weight 1.0, so the score is an integer and
    the maximum is ``len(_DIM_OF_KEY) + 1`` = 5. The fractional 1.5 that used to
    reach here came from the co-located VP+book pair, and volume_profile stopped
    being a votable dimension in A4.
    """
    findings = panel.findings
    flow_vote = fuse_flow_vote(
        findings,
        emerging_enabled=emerging_enabled,
        emerging_counts_lone_leg=emerging_counts_lone_leg,
    )

    # Observable only. It is persisted to ``specialist_fusion_panels`` and rendered
    # in the UI, so it is still computed, but since A4 removed volume_profile from
    # _DIM_OF_KEY it no longer weights any dimension and never folds liquidity.
    shared_weight = fuse_shared_level(
        findings.get("volume_profile"), findings.get("liquidity"), grid=level_grid
    )

    dim_votes: dict[str, DimVote] = {}
    for key, dimension in _DIM_OF_KEY.items():
        finding = findings.get(key)
        present = finding is not None and not finding.degraded
        sign = _bias_sign(finding)
        weight = 1.0
        dim_votes[dimension] = DimVote(
            dimension=dimension,
            key=key,
            vote=sign,
            weight=weight,
            present=present,
        )

    # Accumulate per-side confluence tallies. Each present directional dim adds its
    # weight to its OWN side; the flow vote adds 1.0 to the flow side.
    side_tally: dict[int, float] = {1: 0.0, -1: 0.0}
    if flow_vote.vote != 0:
        side_tally[flow_vote.vote] += 1.0
    for dv in dim_votes.values():
        if dv.vote == 0:
            continue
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

    # Render the EFFECTIVE vote_weight on every votable dim row. Since A4 that is
    # always 1.0: the folded-liquidity row kept a co-located VP+book pair honest at
    # 1.5, and there is no longer a VP dimension to fold into.
    for dimension, dv in fusion.dim_votes.items():
        f = findings.get(dv.key)
        bias = f.bias if f is not None else "NEUTRAL"
        lines.append(
            '  <dim name="%s" key="%s" bias="%s" vote="%+d" vote_weight="%.1f" present="%s"/>'
            % (dimension, dv.key, bias, dv.vote, dv.weight, str(dv.present).lower())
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
