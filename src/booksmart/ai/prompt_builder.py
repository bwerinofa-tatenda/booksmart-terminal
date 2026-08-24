"""Prompt builder — formats context data into specific prompts for AI tasks.

Handles: signal generation, briefing, confirmation checks,
         market briefs.
"""

from __future__ import annotations

import json
import logging
import re
from datetime import datetime, timezone
from pathlib import Path

from .dimension_ledger import DIMENSION_ROWS
from .output_quality import (
    _daily_fields,
    _extract_labeled_number,
    brief_output_quality_issue,
    daily_brief_schema_issue,
)

logger = logging.getLogger(__name__)


def _age_label_from_iso(timestamp: str) -> str:
    """Return a ``"Ns ago"`` age segment from an ISO timestamp, or ``""``.

    Empty / unparseable timestamps yield ``""`` so the caller omits the
    segment. Future timestamps clamp to ``0s`` rather than going negative.
    """
    if not timestamp or not isinstance(timestamp, str):
        return ""
    try:
        ts = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    except (ValueError, TypeError):
        return ""
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)
    age = (datetime.now(timezone.utc) - ts).total_seconds()
    return f"{int(max(age, 0))}s ago"


def _compact_weekly_source_brief(content: str, *, max_chars: int = 900) -> str:
    compact = " ".join((content or "").split())
    if len(compact) <= max_chars:
        return compact
    return compact[:max_chars].rsplit(" ", 1)[0].rstrip() + "..."


def _heatmap_age_label(age_s: float | None) -> str | None:
    """Compact m/h age string for resting key levels, or ``None``.

    ``None`` input (no book data) yields ``None`` so the caller omits the
    segment. Sub-minute ages render as ``"now"``.
    """
    if age_s is None:
        return None
    if age_s < 60:
        return "now"
    if age_s < 3600:
        return f"{int(age_s // 60)}m"
    return f"{int(age_s // 3600)}h"


def _compact_age_suffix_from_iso(timestamp: str) -> str:
    age = _age_label_from_iso(timestamp)
    if not age.endswith("s ago"):
        return ""
    try:
        age_s = float(age[: -len("s ago")])
    except ValueError:
        return ""
    label = _heatmap_age_label(age_s)
    return f"({label})" if label else ""


# Historical hi/lo families render in their own capped sub-block (per side). The
# family prefix is decoded to a readable label; the dated detail is kept verbatim.
_HILO_BLOCK_MAX_PER_SIDE = 6
_HILO_FAMILY_LABELS = {
    "sghi": "sgHI",
    "sglo": "sgLO",
    "dhi": "dHI",
    "dlo": "dLO",
    "whi": "wHI",
    "wlo": "wLO",
    "mhi": "mHI",
    "mlo": "mLO",
}


def _hilo_level_label(level: dict) -> str | None:
    """Decode a level's hi/lo source tags into a compact ``fam(detail)`` label.

    Returns ``None`` when the level carries no hi/lo source tag.
    """
    from ..indicators.liquidity.historical_levels import parse_hilo_tag

    parts: list[str] = []
    for src in level.get("sources") or []:
        parsed = parse_hilo_tag(src)
        if parsed is None:
            continue
        fam, detail = parsed
        parts.append(f"{_HILO_FAMILY_LABELS.get(fam, fam)}({detail})")
    return "+".join(parts) if parts else None


SKILLS_DIR = Path(__file__).parent.parent.parent.parent / "skills"
_REPO_ROOT = SKILLS_DIR.parent

# ── Shared-specialist token substitution (prompt-pack §5) ─────────────────────
# The six shared files in ``skills/specialists/`` carry ``{{token}}`` placeholders;
# ``_load_skill`` substitutes them per product from a dict built once in
# ``PromptBuilder.__init__``. ``root`` / ``svi_bucket`` / ``aal_trigger`` derive
# from ``(spec, template)`` (§3-registry lockstep); the prose literals below are
# transcribed VERBATIM from the WP4 prompt artifacts (pack §5 +
# specialist-tokenization.md §1–§3), keyed by ``root_symbol``. For GC every value
# reproduces today's specialist bytes, so the GC-substituted render is
# byte-identical (WP4 byte-identity gate). ProductProse deliberately does NOT
# carry these (pack §1.3, "no other new fields"). An unresolved ``{{…}}`` after
# substitution raises loudly (pack §1.4).

_TOKEN_RE = re.compile(r"\{\{(\w+)\}\}")

# Map the top-level skill logical name → its ``AITemplate.skills`` field.
_SKILL_TEMPLATE_FIELD = {
    "market_macro": "macro",
    "trader_expert": "trader",
    "options_flow": "options",
}

# svi.md ``{{svi_session_note}}`` — six-line product-session block (pack §5.2).
_GC_SVI_SESSION_NOTE = """- GC-specific: liquidity peaks at the London–NY overlap; overnight Globex is thin and a single sweep
  can dominate a bucket. Off-overlap, down-weight confidence and treat a lone aggressive overnight
  push as a possible liquidity/stop run, not a trend. GC's tick-rule aggressor accuracy is also lower
  than ES (~67% vs ~86%) — a known data-quality risk. NOTE: no emitted field exposes the fraction of
  buckets classified by exchange-flag vs tick-rule, so I CANNOT condition on that ratio; I hold it as a
  standing GAP (G3, feature-request), not an operational instruction."""
_ES_SVI_SESSION_NOTE = """- ES-specific: liquidity concentrates in the US cash session (09:30–16:00 ET carries roughly
  two-thirds of volume); overnight Globex is far thinner and a single sweep can dominate a bucket.
  Off-RTH, down-weight confidence and treat a lone aggressive overnight push as a possible
  liquidity/stop run, not a trend. ES's tick-rule aggressor accuracy is the favourable case
  (~86%, vs ~67% on metals) — a lower data-quality risk than the metals deployments. NOTE: no
  emitted field exposes the fraction of buckets classified by exchange-flag vs tick-rule, so I
  CANNOT condition on that ratio; I hold it as a standing GAP (G3, feature-request), not an
  operational instruction."""
_NQ_SVI_SESSION_NOTE = """- NQ-specific: liquidity concentrates in the US cash session (09:30–16:00 ET carries roughly
  two-thirds of volume); overnight Globex is thin and fast — a single sweep can dominate a bucket,
  and buckets close quickly in RTH bursts. Off-RTH, down-weight confidence and treat a lone
  aggressive overnight push as a possible liquidity/stop run, not a trend. NQ's tick-rule aggressor
  accuracy is closer to the ES case (~86%, vs ~67% on metals) — a lower data-quality risk. NOTE: no
  emitted field exposes the fraction of buckets classified by exchange-flag vs tick-rule, so I
  CANNOT condition on that ratio; I hold it as a standing GAP (G3, feature-request), not an
  operational instruction."""

# liquidity.md ``{{liq_feed_note}}`` — three-line product-feed block (pack §5.2).
_GC_LIQ_FEED_NOTE = """- GC-specific: blocks are absent from the Rithmic GC feed, so block_flag corroboration comes from the
  large-trades tape proxy, not a true block channel. Liquidity peaks at the London–NY overlap; off-
  overlap a thin book produces FALSE absorption (low level_avg_volume) and phantom walls — down-weight."""
_ES_LIQ_FEED_NOTE = """- ES-specific: blocks are absent from the Rithmic ES feed, so block_flag corroboration comes from the
  large-trades tape proxy, not a true block channel. Liquidity concentrates in the US cash session;
  off-RTH a thinner book produces FALSE absorption (low level_avg_volume) and phantom walls — down-weight."""
_NQ_LIQ_FEED_NOTE = """- NQ-specific: blocks are absent from the Rithmic NQ feed, so block_flag corroboration comes from the
  large-trades tape proxy, not a true block channel. The NQ book is thin at ALL hours — false absorption
  (low level_avg_volume) and phantom walls are the default risk, worst off-RTH — down-weight accordingly."""

# vp_grid names BOTH grids, and that is the whole of its job since D268: the
# profile took its own finer width while the heatmap kept the key-level one, so
# a single figure here is necessarily one of them stated as the other. It was
# the heatmap's, on all three products. D272.
_SPECIALIST_PROSE_TOKENS: dict[str, dict[str, str]] = {
    "GC": {
        "cd_instrument": "CME gold, GC",
        "vp_product": "gold futures (GC)",
        "vp_grid": "your profile bars are $1.00 / 10 ticks wide, "
                   "the book's clusters $2.00 / 20 ticks",
        "liq_instrument": "GC\ngold futures, Rithmic feed",
        "svi_dmin_note": "= 5 on GC, the template value",
        "obi_note": "GC is a **large-tick** instrument,",
        "opt_surface": "gold (GC)",
        "opt_root_note": "GC SINGLE-ROOT (multiplier 100), materially less reliable than the SPX\n"
                         "   index literature these techniques come from",
        "opt_discount_note": "Carry a STANDING single-root discount;",
        "event_list": "CPI / FOMC / USD-for-gold",
        "svi_session_note": _GC_SVI_SESSION_NOTE,
        "liq_feed_note": _GC_LIQ_FEED_NOTE,
    },
    "ES": {
        "cd_instrument": "CME E-mini S&P 500, ES",
        "vp_product": "E-mini S&P 500 futures (ES)",
        "vp_grid": "your profile bars are 1.00 point / 4 ticks wide, "
                   "the book's clusters 4.0 points / 16 ticks",
        "liq_instrument": "ES E-mini S&P 500 futures, Rithmic feed",
        "svi_dmin_note": "= 5 on ES, the template value",
        "obi_note": "ES is a **thick-queue, large-tick** instrument,",
        "opt_surface": "E-mini S&P 500 (ES)",
        "opt_root_note": "SPX INDEX options (multiplier 100) — the home turf of this literature; "
                         "the SPY/ES-listed legs of the complex remain invisible here",
        "opt_discount_note": "No single-root discount applies — the map is the index complex itself, "
                             "but the dealer-net-short assumption is still unverifiable;",
        "event_list": "CPI / FOMC / NFP",
        "svi_session_note": _ES_SVI_SESSION_NOTE,
        "liq_feed_note": _ES_LIQ_FEED_NOTE,
    },
    "NQ": {
        "cd_instrument": "CME E-mini Nasdaq-100, NQ",
        "vp_product": "E-mini Nasdaq-100 futures (NQ)",
        "vp_grid": "your profile bars are 5.00 points / 20 ticks wide, "
                   "the book's clusters 15.0 points / 60 ticks",
        "liq_instrument": "NQ E-mini Nasdaq-100 futures, Rithmic feed",
        "svi_dmin_note": "= 5 on NQ, the template value",
        "obi_note": "NQ's book is thin and fine-ticked — the ratio is noisier here,",
        "opt_surface": "E-mini Nasdaq-100 (NQ)",
        "opt_root_note": "NDX INDEX options (multiplier 100) — thin OI, volume-fallback walls common; "
                         "the QQQ complex carries most Nasdaq gamma and is invisible here",
        "opt_discount_note": "Carry a STANDING thin-OI discount instead of the single-root discount;",
        "event_list": "CPI / FOMC / NFP / mega-cap earnings",
        "svi_session_note": _NQ_SVI_SESSION_NOTE,
        "liq_feed_note": _NQ_LIQ_FEED_NOTE,
    },
}

# Axis-R (reward) floors for the deterministic per-TF reward_check line. A
# timeframe contributes a verdict only when its absolute delta clears its delta
# floor AND returns are available; REWARDED additionally requires delta and
# returns_points to share sign with the returns magnitude at or above that TF's
# REWARD_RETURNS_FLOOR_POINTS entry.
# Re-anchored to the 2026-06-11 absorption spec (5m=200 delta / 5pt; 10m doubles);
# 15m+ preserve the prior table's ratios relative to the 10m entry for both floors.
REWARD_DELTA_FLOOR = {"5m": 200, "10m": 400, "15m": 500, "30m": 600, "1h": 800,
                      "4h": 1600, "8h": 1600}
REWARD_RETURNS_FLOOR_POINTS = {"5m": 5.0, "10m": 10.0, "15m": 12.5, "30m": 15.0,
                               "1h": 20.0, "4h": 40.0, "8h": 40.0}


def _strip_horizon_label(row):
    """Return a copy of an indicator row with the categorical ``signal_horizon``
    label removed.

    The signal model infers durability from the raw window/fill/recency fields,
    not from a pre-stamped time-scale category, so the label is withheld from the
    rendered signal prompt. Always copies — never mutates the input, since the
    same context dict is persisted to ``signal_attempts`` and read by other
    consumers (websocket serializers, frontend).
    """
    if isinstance(row, dict):
        return {k: v for k, v in row.items() if k != "signal_horizon"}
    return row


class PromptBuilder:
    """Builds AI prompts from context data and skills files.

    Each method corresponds to a specific AI task, formatting the
    context dict into a focused prompt with the appropriate system prompt.
    """

    def __init__(self, spec=None, template=None) -> None:
        """Build prompts for a single product (WP4).

        ``spec`` / ``template`` default to the active product (single-instance v1)
        so ``PromptBuilder()`` keeps working unchanged: the top-level personas
        parameterize from ``spec.prose`` and the shared specialists substitute
        ``{{token}}`` from ``(spec, template)``. For GC every render is
        byte-identical to today's (golden hashes + WP4 byte-identity gate).
        """
        self._skills_cache: dict[str, str] = {}
        if spec is None:
            from ..core.active_instrument import get_active_instrument_provider
            from ..products import get_product_by_root

            spec = get_product_by_root(get_active_instrument_provider().root_symbol)
        if template is None:
            from ..products.templates import load_product_template

            template = load_product_template(spec)
        self._spec = spec
        self._template = template
        self._skill_tokens = self._build_skill_tokens(spec, template)
        self._skills_paths = self._build_skills_paths(template)

    @staticmethod
    def _build_skill_tokens(spec, template) -> dict[str, str]:
        """Assemble the shared-specialist substitution dict from (spec, template).

        Prose literals ← ``_SPECIALIST_PROSE_TOKENS[root]``; the numeric tokens
        ``root`` / ``svi_bucket`` / ``svi_gate`` / ``aal_trigger`` derive from the
        spec + the loaded template (§3-registry lockstep — a soak-lock to the
        template value propagates here on the next init).

        ``svi_gate`` goes through ``load_svi_config`` rather than reading the
        template field, because that is how ``SVITracker`` resolves it: an
        ``SVI_REGIME_PRESSURE_THRESHOLD`` env var outranks the template, and a
        template with no value at all falls to the dataclass default. Reading the
        field would state the middle tier of a three-tier precedence as if it were
        the answer, which is the same defect this token exists to close.
        """
        from ..config import load_svi_config

        root = spec.root_symbol
        tokens = dict(_SPECIALIST_PROSE_TOKENS.get(root, {}))
        tokens["root"] = root
        svi = getattr(template, "svi", None)
        if svi is not None and svi.bucket_volume is not None:
            tokens["svi_bucket"] = str(svi.bucket_volume)
        tokens["svi_gate"] = f"{load_svi_config(template).regime_pressure_threshold:g}"
        absorption = getattr(template, "absorption", None)
        if absorption is not None and absorption.trigger_volume is not None:
            tokens["aal_trigger"] = f"{root} trigger_volume={absorption.trigger_volume}"
        return tokens

    @staticmethod
    def _build_skills_paths(template) -> dict[str, str]:
        """Map each top-level skill logical name → its repo-root-relative path from
        ``template.ai.skills`` (WP4 forks the top-level skills per product)."""
        ai_tmpl = getattr(template, "ai", None)
        skills_tmpl = getattr(ai_tmpl, "skills", None) if ai_tmpl else None
        paths: dict[str, str] = {}
        if skills_tmpl is not None:
            for name, field in _SKILL_TEMPLATE_FIELD.items():
                value = getattr(skills_tmpl, field, None)
                if value:
                    paths[name] = value
        return paths

    def _substitute_skill_tokens(self, content: str) -> str:
        """Substitute ``{{token}}`` placeholders; raise on any unresolved token."""
        if "{{" not in content:
            return content
        for key, value in self._skill_tokens.items():
            content = content.replace("{{" + key + "}}", value)
        leftover = _TOKEN_RE.findall(content)
        if leftover:
            raise ValueError(
                f"unresolved skill token(s) {sorted(set(leftover))} for product "
                f"{self._spec.root_symbol!r} — no substitution value in the token dict"
            )
        return content

    def _load_skill(self, name: str) -> str:
        """Load a skills markdown file: resolve the product's forked top-level path
        (``template.ai.skills``) and substitute shared-specialist tokens.

        Raises ``FileNotFoundError`` when the resolved path is missing or holds no
        text. This is the rule ``load_specialist_prompt`` already applied to the
        specialists ("an empty prompt must never ship"), enforced here so it covers
        all five call sites instead of one. It used to warn and return ``""``, and
        the persona sites turned that into a short built-in prompt: on GC a missing
        ``trader_expert.md`` cut the signal system prompt from 83,461 characters to
        628 and kept emitting, so the fault reached the live signal path as weaker
        output rather than as a failure.
        """
        if name in self._skills_cache:
            return self._skills_cache[name]

        rel = self._skills_paths.get(name)
        path = (_REPO_ROOT / rel) if rel else (SKILLS_DIR / f"{name}.md")
        if not path.exists():
            raise FileNotFoundError(
                f"skills file for {name!r} not found at {path} "
                f"(template ai.skills path: {rel!r})"
            )
        content = self._substitute_skill_tokens(path.read_text(encoding="utf-8"))
        if not content.strip():
            raise FileNotFoundError(f"skills file for {name!r} at {path} is empty")
        self._skills_cache[name] = content
        return content

    def build_signal_prompt(
        self,
        context: dict,
        macro_brief: str = "",
        uoa_context: str = "",
        bias_status=None,
        specialist_panel: str = "",
        *,
        hunt_directive: str = "",
        active_position: str = "",
    ) -> tuple[str, str]:
        """Build system + user prompt for signal generation (micro).

        Args:
            context: Full context dict from ContextEngine.
            macro_brief: Output from the macro model (DeepSeek). Injected as
                upstream context for the micro signal generator.
            uoa_context: Real-time UOA summary from UOASignalProvider.
                If provided, will be injected to inform directional conviction.
            bias_status: Optional ``bias_tracker.BiasStatus`` describing whether
                the standing structural bias still HOLDS / has FLIPPED / is
                INVALIDATED_AMBIGUOUS. Rendered as ``<bias_status>`` so GATE 1
                can read the handoff state. ``None`` omits the block (the skill
                falls back to the directive + brief).
            specialist_panel: Optional rendered ``<specialist_panel>`` (the
                code-owned votable ledger). When non-empty it is injected ahead of
                the raw data sections, and those sections are relabelled
                ``<evidence_only>`` (cite-only, not votable). EMPTY (the prod
                default) ⇒ the prompt is BYTE-IDENTICAL to today.
            hunt_directive: Optional rendered ``<hunt_directive>`` priming block
                (P2). When a ``DirectionalWatch`` is armed the orchestrator composes
                a directive telling the micro to score the armed-direction entry and
                permitting a LOW-tier armed-direction emission (gates intact); it is
                spliced between ``<bias_status>`` and ``<macro_brief>``. EMPTY (the
                prod default) ⇒ the prompt is BYTE-IDENTICAL to today. A populated
                block must end with a blank line so ``<macro_brief>`` stays separated.
            active_position: Optional rendered ``<active_position>`` FACT block
                (P5). When a directional position is LIVE (last target unhit) the
                orchestrator renders it via ``_format_active_position`` so the micro
                can weigh an OPPOSING setup as decision support under the reversal-bar
                discipline (in ``trader_expert.md``). Spliced after ``<hunt_directive>``
                and before ``<macro_brief>``. EMPTY (the prod default) ⇒ the prompt is
                BYTE-IDENTICAL to today. A populated block ends with a blank line so
                ``<macro_brief>`` stays separated.

        Returns: (system_prompt, user_prompt)
        """
        system = self._load_skill("trader_expert")
        # Restate the four-dimension ledger when (and only when) a panel is present
        # — empty panel ⇒ system unchanged (prod byte-identity).
        system = self._with_panel_system_addendum(system, specialist_panel)

        frame = self._format_frame(context)
        recap = self._format_previous_session(context.get("previous_session"))
        decision_rel = self._format_decision_relevance(
            context, root_symbol=self._spec.root_symbol
        )
        data_sections = self._format_context_sections(
            context,
            include_dimensions_legend=not specialist_panel,
        )
        if specialist_panel:
            data_sections = self._wrap_with_panel(data_sections, specialist_panel)
        confluence_task = (
            "Use the code-owned counts on `<fusion>` only: if you emit LONG, use "
            "`long_dimensions_aligned`; if you emit SHORT, use "
            "`short_dimensions_aligned`; if `<fusion dominant_side=\"TIE\">` or you "
            "emit bias NEUTRAL / conviction WAIT, treat the confluence count as 0. "
            "Do NOT vote from "
            "`<evidence_only>`."
            if specialist_panel else
            "Count confluence over the INDEPENDENT dimensions in the `<dimensions>` "
            "legend, never over how many sections agree: collapse the flow duo "
            "(delta + svi) to ONE vote, and never count volume_profile as a "
            "dimension of its own."
        )

        # Wrap macro brief in structured XML with parsed directive + bias status
        macro_section = ""
        if macro_brief:
            directive = self._format_macro_directive(macro_brief)
            bias_status_block = self._format_bias_status(bias_status)
            macro_section = f"""{directive}
{bias_status_block}{hunt_directive}{active_position}<macro_brief>
{macro_brief}
</macro_brief>

"""

        uoa_section = ""
        if uoa_context:
            # Load options flow skill for interpretation guidance
            flow_skill = self._load_skill("options_flow")
            interpretation = self._extract_uoa_interpretation(flow_skill)

            uoa_section = f"""## Real-Time Options Flow (UOA)
{uoa_context}

{interpretation}
---
"""

        user = f"""## Signal Analysis Request

{frame}
{recap}
{decision_rel}

{macro_section}{uoa_section}{data_sections}

## Task
First obey GATE 1 (MACRO ALIGNMENT): read `<macro_directive>` and `<bias_status>` before anything else. The signal must agree with the standing structural bias — a tactical trigger against a still-HOLDS bias is a WAIT. If `<bias_status>` is FLIPPED:X the dominant bias is now X and a signal in X is the sanctioned CRB handoff; if INVALIDATED_AMBIGUOUS, default WAIT (NO SIGNAL: BIAS_FLIP); if `<macro_directive>` has malformed="true", alignment is unproven (NO SIGNAL: GATE_1). Then, using the directive and brief as your regime/directional context, analyse the microstructure data and determine if there is a tradeable setup.
{confluence_task}
Judge the durability of each piece of evidence yourself from its raw fields — `window_seconds`, `window_fill_pct` (and `bucket_count` / `buckets_completed`), recency/freshness, agreement across the shorter and longer windows, and whether flow leads or lags price. A long or cumulative window is NOT automatically more important: if the fresher windows and price action contradict it, treat it as stale lagging context. Require durable, corroborated support for the proposed direction; if support is only sub-minute / warming-up / stale, downgrade confidence one tier; if nothing supports the direction, output NO SIGNAL.
Note any liquidity voids in the direction of the proposed trade — these are fast-transit zones and affect target placement.

**UOA Consideration:** If real-time UOA is provided above, factor it into your directional conviction:
- UOA aligned with signal direction → increase confidence
- UOA opposed to signal direction → reduce confidence or pass
- HIGH/EXTREME UOA events warrant explicit mention in your analysis

If yes, provide entry zone, stop loss, targets (T1..Tn from Liquidity Targets — prefer the highest tier available, A over B over C; a near-band row may claim T1 only when flagged t1ok; use each row's place: price for block-backed targets; do not cap the ladder at 3 when more qualified magnets exist), micro confirmation (which frameworks confirm), macro alignment, and specific invalidation conditions.
If no clear setup exists, state "NO SIGNAL" with reasoning about which frameworks are missing or conflicting.
"""
        return system, user

    def build_brief_prompt(
        self,
        context: dict,
        uoa_summary_text: str | None = None,
        squeeze_watch: str = "NONE",
        squeeze_watch_armed_minutes: int = 0,
        value_reject_detector_active: bool = False,
        specialist_panel: str = "",
        previous_daily: str | None = None,
        cross_context: str = "",
    ) -> tuple[str, str]:
        """Build prompt for the canonical market brief.

        This is the SOLE canonical-brief builder: the model emits the
        machine-readable ``<brief_directive>`` header (Contract 1) followed by
        the five markdown sections (the long canonical form). The signal
        pipeline parses the directive; downstream code compresses the long form
        into the human Telegram digest — the model writes no separate digest.

        Args:
            context: Full context dict from ContextEngine.
            uoa_summary_text: Optional formatted UOA summary from UOASummaryGenerator.
                If provided, will be injected into the prompt.
            squeeze_watch: Standing archetype-D watch direction (``LONG``/``SHORT``/
                ``NONE``) from the bias tracker. When armed it renders a
                ``<squeeze_watch .../>`` line so the brief re-states it (Phase E).
            squeeze_watch_armed_minutes: Minutes the watch has been armed.
            value_reject_detector_active: True renders a <detectors value_reject="ACTIVE"/>
                feature-fact line (the macro grammar conditions its VALUE_REJECT trigger
                on it); False (prod dark default) renders nothing — byte-identical.
            specialist_panel: Optional rendered ``<specialist_panel>`` (the
                code-owned votable ledger). When non-empty it is injected ahead of
                the raw data sections, and those sections are relabelled
                ``<evidence_only>`` (cite-only, not votable). EMPTY (the prod
                default) ⇒ the prompt is BYTE-IDENTICAL to today.
            cross_context: Optional rendered cross-market sibling block (WP7d),
                injected between the instrument frame and the indicator sections
                for ES/NQ (``features.cross_context``). EMPTY (GC / feature
                absent) ⇒ the prompt is BYTE-IDENTICAL to today.
        """
        system = self._load_skill("market_macro")
        # Restate the four-dimension ledger when (and only when) a panel is present
        # — empty panel ⇒ system unchanged (prod byte-identity).
        system = self._with_panel_system_addendum(system, specialist_panel)

        frame = self._format_frame(context)
        # Cross-market sibling block (WP7d) — rendered right after the frame when
        # the profile enables features.cross_context. EMPTY ⇒ zero output, so the
        # frame→recap bytes are unchanged (GC / feature absent stays golden-safe).
        cross_context_section = f"{cross_context}\n\n" if cross_context else ""
        recap = self._format_previous_session(context.get("previous_session"))
        prior_daily_block = self._format_previous_daily(previous_daily)
        decision_rel = self._format_decision_relevance(
            context, root_symbol=self._spec.root_symbol
        )
        data_sections = self._format_context_sections(
            context,
            include_dimensions_legend=not specialist_panel,
        )
        if specialist_panel:
            data_sections = self._wrap_with_panel(data_sections, specialist_panel)
        directive_task = (
            "The directive's `dimensions_aligned` must come from `<fusion>`: use "
            "`long_dimensions_aligned` for LONG, `short_dimensions_aligned` for "
            "SHORT, and `0` for bias NEUTRAL / conviction WAIT or "
            "`<fusion dominant_side=\"TIE\">`. Do NOT vote from `<evidence_only>`."
            if specialist_panel else
            "The directive must be consistent with PRIMARY HYPOTHESIS: `primary_p` "
            "equals the PRIMARY probability, alternatives mirror ALTERNATIVE "
            "HYPOTHESES, and `dimensions_aligned` counts INDEPENDENT dimensions "
            "(per the `<dimensions>` legend) AFTER collapsing the flow duo."
        )

        # Armed-watch line — omitted entirely when NONE.
        squeeze_section = ""
        if squeeze_watch in ("LONG", "SHORT"):
            squeeze_section = (
                f'<squeeze_watch armed="{squeeze_watch}" '
                f'minutes="{squeeze_watch_armed_minutes}"/>\n'
            )

        # VALUE_REJECT detector feature-fact (A3) — omitted entirely when inactive.
        detector_section = ""
        if value_reject_detector_active:
            detector_section = '<detectors value_reject="ACTIVE"/>\n'

        # UOA section
        uoa_section = ""
        if uoa_summary_text:
            uoa_section = f"""
{uoa_summary_text}

"""

        user = f"""## Market Brief Request

{frame}
{cross_context_section}{recap}
{prior_daily_block}{decision_rel}
{squeeze_section}{detector_section}
{uoa_section}{data_sections}

## Task
Produce the canonical brief. After your `</analysis>` block, emit FIRST the machine-readable `<brief_directive>` header (Contract 1 — regime, bias, conviction, primary_p, dimensions_aligned, invalidation, alternatives), THEN the EXACT five-section schema defined in your system prompt:
PRIMARY HYPOTHESIS · ALTERNATIVE HYPOTHESES · KEY EVIDENCE · KEY LEVELS & TRIGGERS · ACTION WINDOW.

Output ONLY the `<brief_directive>` block and those five sections. No preamble. No sign-off. No meta-commentary. No separate digest.
{directive_task}
Target length: 200–300 words (the five sections; the directive does not count). Every claim must cite a specific metric from the data above.
Probabilities across PRIMARY + ALTERNATIVES must sum to ≤ 1.00.
"""
        return system, user

    def build_daily_brief_prompt(
        self,
        context: dict,
        hourly_briefs: list[dict],
        prior_daily: dict | str | None = None,
    ) -> tuple[str, str]:
        """Build prompt for the end-of-session fact-anchored daily brief."""
        system = f"""You are the end-of-session daily recap analyst for {self._spec.prose.noun_exchange}. You are given STRUCTURED
end-of-session facts (the authoritative spine) plus the day's intraday desk notes for colour. Your job
is to compress the whole session into ONE accurate, fact-anchored daily brief that the next session and
the weekly recap will consume.

RULES:
- Fill EVERY schema field. Pull all numbers (high/low/close, POC/VAH/VAL, HVNs/LVNs, walls, zero-gamma)
  ONLY from the structured facts provided. If a fact is not in the data, write "n/a" — never guess or
  invent a level.
- Levels are numbers. "Point of Control ()" or "between and" are forbidden — if you cannot fill a value,
  write n/a.
- Be specific and terse. No filler, no motivational language, no hedging prose. Every line earns its place.
- CARRY_FORWARD and RISKS_NEXT_SESSION are the handoff to tomorrow — make them concrete and actionable
  (specific bias + specific levels + specific invalidation).
- Output EXACTLY the schema block below and nothing before it. End with a 2-4 sentence NARRATIVE that
  synthesises the block for a human reader and introduces no new facts.
"""
        instrument = context.get("instrument")
        if not instrument:
            from ..core.active_instrument import get_active_instrument_provider

            instrument = get_active_instrument_provider().get_symbol()
            logger.warning(
                "daily brief: context missing 'instrument'; using active "
                "product symbol %r",
                instrument,
            )
        date_label = self._daily_date_label(context)
        close_label = self._daily_close_label(context)
        # The dimensions legend is confluence-voting machinery for signal/macro
        # prompts; an end-of-session fact recap does no voting, so suppress it.
        data_sections = self._format_context_sections(
            context, include_dimensions_legend=False
        )
        close_facts = self._daily_close_facts(context, prior_daily)
        prior_daily_block = self._format_prior_daily_for_daily_prompt(prior_daily)
        hourly_section = self._format_hourly_briefs_for_daily_prompt(hourly_briefs)

        user = f"""## Daily Recap Request — {instrument} — {date_label}

### End-of-session facts (AUTHORITATIVE — fill the schema from these)
{close_facts}
{data_sections}

### Prior session daily brief (for WHAT_CHANGED continuity)
{prior_daily_block}

### Intraday desk notes (CONTEXT ONLY — do not treat as facts)
{hourly_section}

## Task
Produce the daily brief in EXACTLY this schema, then the NARRATIVE:

DAILY BRIEF — {instrument} — {date_label} (session close {close_label})
SESSION_REGIME: <TREND_UP | TREND_DOWN | BALANCE | BREAKOUT | REVERSAL | TWO_SIDED>
RANGE: high <H> / low <L> / close <C> / net <±pts> (<±pct>%)
VALUE: POC <poc> | VAH <vah> | VAL <val> | developing=<yes|no>
HVNS: <prices or n/a>
LVNS: <prices or n/a>
LEVELS_DEFENDED: <level — how it held, or none>
LEVELS_BROKEN: <level — with/without follow-through, or none>
FLOW_SUMMARY: <net flow lean + reward verdict + who controlled>
OPTIONS_GAMMA: <regime sign, walls, zero-gamma, notable UOA, or n/a>
WHAT_CHANGED: <decisive shift(s) vs the prior session>
CARRY_FORWARD: <bias + specific levels into the next session>
RISKS_NEXT_SESSION: <events / unfinished business / invalidation>

NARRATIVE: <2-4 sentences, no new facts>
"""
        return system, user

    def build_weekly_brief_prompt(self, context: dict, daily_briefs: list[dict]) -> tuple[str, str]:
        """Build prompt for weekly recap brief generation.

        Uses the macro skill (same model as macro assessment) to produce
        a weekly summary from the collection of daily briefs plus current
        indicator state.

        Args:
            context: Final snapshot context dict from ContextEngine.
            daily_briefs: List of daily brief dicts from SQLite for the week.
        """
        system = f"""You are the weekly {self._spec.prose.noun_hyphen} recap analyst. You are given this week's DAILY briefs (already
fact-anchored, one per trading day) plus the final end-of-week snapshot. Aggregate them into a weekly
recap. Do NOT re-derive intraday detail — the daily briefs are your authoritative inputs. Pull the
week's levels and regime arc from the daily CARRY_FORWARD / VALUE / LEVELS lines. Plain Markdown only;
no XML tags, no <brief_directive>, no <analysis>. If the daily inputs are sparse, say so plainly rather
than padding."""

        # Weekly recap does no confluence voting, so suppress the dimensions legend.
        data_sections = self._format_context_sections(
            context, include_dimensions_legend=False
        )

        # Format the week's DAILY rows as authoritative context. The repository
        # caller filters to brief_type='daily'; this builder does not consume
        # hourly market briefs.
        briefs_section = ""
        if daily_briefs:
            brief_parts = []
            skipped_degenerate = 0
            for b in daily_briefs:
                ts = b.get("generated_at", "")
                if hasattr(ts, "strftime"):
                    ts = ts.strftime("%Y-%m-%d")
                content = b.get("content", "")
                if (
                    daily_brief_schema_issue(content) is not None
                    or brief_output_quality_issue(content) is not None
                ):
                    skipped_degenerate += 1
                    continue
                brief_parts.append(f"### {ts}\n{content.strip()}")
            briefs_section = "\n\n".join(brief_parts)
            if skipped_degenerate:
                briefs_section += (
                    f"\n\n_Note: skipped {skipped_degenerate} degenerate source brief(s)._"
                )
        else:
            briefs_section = "_No daily briefs were generated this week._"

        user = f"""## Weekly Recap Request

**Week ending:** {context.get("timestamp", "N/A")}

## This week's DAILY briefs (authoritative — one per trading day)
{briefs_section}

## Final end-of-week snapshot
{data_sections}

## Task
Produce a weekly recap, grounded in the daily briefs above:
1. The week's price action and the key levels that held / broke (cite the daily VALUE and LEVELS lines)
2. Regime arc across the week and what drove the shifts (from the daily WHAT_CHANGED lines)
3. Options / gamma and hedging-pressure trend across the week
4. Net positioning and bias heading into next week (synthesise the daily CARRY_FORWARD lines)
5. Key levels and scenarios to watch next week (synthesise the daily RISKS_NEXT_SESSION lines)

Target: 400-600 words, plain Markdown, narrative but concrete. Cite specific levels and dates.
"""
        return system, user

    def build_confirmation_prompt(self, signal: dict, context: dict) -> tuple[str, str]:
        """Build prompt for signal confirmation check."""
        system = self._load_skill("trader_expert")

        data_sections = self._format_context_sections(context)

        user = f"""## Signal Confirmation Check

**Original Signal:** {signal.get("signal_type", "N/A")} @ {signal.get("entry_price", "N/A")}
**Signal Time:** {signal.get("timestamp", "N/A")}

### Current Market State
{data_sections}

## Task
Check if the original signal should be:
1. CONFIRMED — conditions still support the trade
2. INVALIDATED — conditions have changed against the trade

Reference the original invalidation conditions and check each one.
Be specific about what data supports your conclusion.
"""
        return system, user

    def _format_macro_section(self, context: dict) -> str:
        """Format macro-level context including holiday warnings."""
        lines = []
        macro = context.get("macro", {})

        if macro.get("holiday"):
            holiday = macro["holiday"]
            name = holiday.get("name", "Unknown Holiday")
            htype = holiday.get("type", "UNKNOWN")
            impact = holiday.get("impact", "")
            lines.append(f"**[WARNING] HOLIDAY: {name} ({htype})**")
            if impact:
                lines.append(f"   {impact}")
            lines.append("")

        return "\n".join(lines)

    @staticmethod
    def _format_previous_daily(previous_daily: str | None) -> str:
        if not previous_daily:
            return ""
        return (
            '<previous_session_daily note="fact-anchored recap of the prior completed '
            'session — carry-forward context, not today\'s live read">\n'
            f"{previous_daily.strip()}\n"
            "</previous_session_daily>\n"
        )

    @staticmethod
    def _daily_date_label(context: dict) -> str:
        timestamp = context.get("timestamp")
        if isinstance(timestamp, str) and len(timestamp) >= 10:
            return timestamp[:10]
        return datetime.now(timezone.utc).date().isoformat()

    @staticmethod
    def _daily_close_label(context: dict) -> str:
        timestamp = context.get("timestamp")
        if isinstance(timestamp, str):
            try:
                parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
                if parsed.tzinfo is None:
                    parsed = parsed.replace(tzinfo=timezone.utc)
                return parsed.astimezone(timezone.utc).strftime("%H:%M UTC")
            except ValueError:
                if timestamp:
                    return timestamp
        return "n/a"

    def _daily_close_facts(self, context: dict, prior_daily: dict | str | None) -> str:
        """Render the session close, prior close, and net as authoritative facts.

        The daily RANGE schema demands ``close`` and ``net``, but the context
        sections only surface the session high/low/POC/VA — the close (last trade)
        is consumed internally for role labels and never rendered as a number, and
        no prior settlement is rendered at all. Without these lines the model must
        emit ``close n/a / net n/a`` (or invent them) in a brief whose whole premise
        is fact-anchoring. Surface both closes explicitly so close/net are anchored.
        """
        close = self._current_price_from_context(context)
        prior_close = self._prior_daily_close(prior_daily)
        lines: list[str] = []
        lines.append(
            f"- Session close (last trade): {close:.2f}"
            if close is not None
            else "- Session close (last trade): n/a"
        )
        if prior_close is not None:
            lines.append(f"- Prior session close: {prior_close:.2f}")
            if close is not None:
                net = close - prior_close
                pct = (net / prior_close * 100.0) if prior_close else 0.0
                lines.append(f"- Net vs prior close: {net:+.2f} pts ({pct:+.2f}%)")
            else:
                lines.append("- Net vs prior close: n/a")
        else:
            lines.append("- Prior session close: n/a")
            lines.append("- Net vs prior close: n/a")
        return "\n".join(lines)

    @staticmethod
    def _prior_daily_close(prior_daily: dict | str | None) -> float | None:
        """Extract the close price from the prior daily brief's RANGE line, if any."""
        if prior_daily is None:
            return None
        content = (
            prior_daily.get("content", "")
            if isinstance(prior_daily, dict)
            else str(prior_daily)
        )
        range_line = _daily_fields(content).get("RANGE")
        if not range_line:
            return None
        try:
            return _extract_labeled_number(range_line, "close")
        except ValueError:
            return None

    @staticmethod
    def _format_prior_daily_for_daily_prompt(prior_daily: dict | str | None) -> str:
        if prior_daily is None:
            return "_No prior daily brief available._"
        if isinstance(prior_daily, dict):
            content = prior_daily.get("content", "")
        else:
            content = str(prior_daily)
        content = content.strip()
        return content or "_No prior daily brief available._"

    @staticmethod
    def _format_hourly_briefs_for_daily_prompt(hourly_briefs: list[dict]) -> str:
        if not hourly_briefs:
            return "_No intraday desk notes available._"
        parts: list[str] = []
        skipped = 0
        for brief in hourly_briefs:
            content = brief.get("content", "")
            if brief_output_quality_issue(content) is not None:
                skipped += 1
                continue
            ts = brief.get("generated_at", "")
            if hasattr(ts, "strftime"):
                ts = ts.strftime("%Y-%m-%d %H:%M UTC")
            label = brief.get("session") or "market"
            parts.append(
                f"### {ts} - {label}\n{_compact_weekly_source_brief(content)}"
            )
        if skipped:
            parts.append(f"_Skipped {skipped} degenerate intraday note(s)._")
        return "\n\n".join(parts) if parts else "_No usable intraday desk notes available._"

    def _format_previous_session(self, prev: dict | None) -> str:
        """Format previous session recap for prompt injection.

        Returns an empty string when no prior session data exists
        (e.g. first session of the day).
        """
        if not prev:
            return ""

        session_name = prev.get("session_name", "Prior")
        session_label = {
            "ASIA": "Asia",
            "SYDNEY": "Sydney",
            "LONDON": "London",
            "NEW_YORK": "New York",
            "OFF_HOURS": "Off-Hours",
        }.get(session_name, session_name)

        lines = ["## Previous Session Recap", f"**During the prior {session_label} session:**"]

        cvd = prev.get("session_cvd")
        if cvd is not None:
            lines.append(f"- Session CVD: {cvd:+d}")

        svi_pressure_short = prev.get("svi_signed_pressure_short")
        svi_pressure = prev.get("svi_signed_pressure_long")
        svi_persistence = prev.get("svi_persistence_lag1")
        svi_regime = prev.get("svi_flow_regime")
        svi_depth = prev.get("svi_buckets_completed")
        if svi_pressure is not None and svi_pressure_short is not None:
            # Field names kept, because the skills reference them by name. The
            # window is named beside each one because short and long here are
            # LOOKBACKS, not sides, and this line sits near a flow_regime whose
            # own values (DRIFT_LONG, TRENDING_SHORT) use the same two words for
            # sides. The prompt cannot ask which was meant.
            lines.append(
                f"- SVI: {svi_regime or 'N/A'} over {svi_depth} buckets "
                f"(signed_pressure_short [fast window] {svi_pressure_short:+.3f}, "
                f"signed_pressure_long [slow window] {svi_pressure:+.3f}, "
                f"lag1 {svi_persistence or 0:+.3f})"
            )

        # Hedging pressure
        h_dir = prev.get("hedging_direction")
        h_score = prev.get("hedging_score")
        if h_dir:
            score_str = f" ({h_score:+.4f})" if h_score is not None else ""
            lines.append(f"- Hedging: {h_dir}{score_str}")

        # Absorption
        abs_count = prev.get("absorption_count")
        abs_side = prev.get("absorption_dominant_side")
        if abs_count is not None:
            lines.append(f"- Absorption: {abs_count} events, dominant side {abs_side or 'N/A'}")

        # Key levels
        key_levels = prev.get("key_levels", [])
        if key_levels:
            level_strs = [f"${lv['price']:.2f} ({lv['role']})" for lv in key_levels]
            lines.append(f"- Key Levels: {', '.join(level_strs)}")

        lines.append("")  # trailing newline for spacing
        return "\n".join(lines) + "\n"

    @staticmethod
    def _dimensions_legend() -> str:
        """Render the ``<dimensions>`` confluence legend (CRB 0.1 / Contract 3).

        Counted over INDEPENDENT dimensions, never over section count. The flow
        duo (SVI / Cumulative Delta) is collinear — one vote. Volume Profile is
        not a votable dimension at all. Both the
        macro and signal prompts share this single block; the consuming skills
        (``market_macro``, ``trader_expert``) read it as the suite-to-dimension
        map. The rows come from ``ai.dimension_ledger`` so this legend and the
        panel's ``_COLLINEARITY_LEGEND`` cannot state different ledgers; only the
        surrounding note and the role trailer differ.
        """
        return (
            '<dimensions note="Confluence is counted over INDEPENDENT dimensions '
            "(CRB 0.1), never over section count. The flow duo is collinear: "
            "SVI and Cumulative Delta are two "
            "transforms of ONE signed-volume series — collapse them to ONE vote. "
            "Absorption-at-levels is NOT a separate dimension: it is the "
            "liquidity specialist's decisive sub-stream, already folded into the "
            "BOOK-LIQUIDITY vote below. Volume Profile is NOT a votable "
            "dimension: read its value area as context for the rows below, never "
            'as a vote of its own.">\n'
            f"{DIMENSION_ROWS}"
            "Rows play roles — Trigger / Validator (axis R: were the "
            "aggressors rewarded?) / Confirmer (opposing = one-tier haircut, never "
            "standalone WAIT) / Map / Tiebreaker — per the skill's Role "
            "Classes section. Inside archetype D (SQUEEZE) the flow-alignment "
            "reading inverts and rules WAIT_FLOW_DISAGREE / WAIT_BOOK_DEFENSE are "
            "suspended.\n"
            "</dimensions>"
        )

    # One-line directive prefixed to the raw sections when a specialist panel is
    # present: the raw render is for citation / trigger construction ONLY (never
    # dimension voting); the panel is the sole votable ledger.
    _EVIDENCE_ONLY_DIRECTIVE = (
        "These raw sections are for citation and trigger construction ONLY — "
        "NOT for dimension voting. The <specialist_panel> is the sole votable "
        "ledger; the flow duo is ALREADY collapsed to <flow_vote>."
    )

    # System-prompt addendum appended ONLY when a specialist panel is present. It is
    # the belt to the legend's braces: the rendered <dimensions> block states the
    # ledger in the USER message, and the system prompt outranks the user message, so
    # a skills file whose static prose has drifted could otherwise win. This restates
    # the same ledger where it cannot be outranked. Its count MUST equal
    # ``DIMENSION_COUNT``; the rows themselves are not repeated here because a second
    # verbatim copy is a second thing to keep in step. Appended to the system prompt;
    # NEVER added when the panel is empty (prod byte-identity).
    _PANEL_SYSTEM_ADDENDUM = (
        "\n\n## SPECIALIST PANEL OVERRIDE (authoritative when present)\n"
        "A <specialist_panel> is present in the data below. It is the SOLE votable "
        "ledger and it SUPERSEDES any dimension table in this system prompt. "
        "There are FOUR votable dimensions: FLOW (already collapsed to ONE "
        "<flow_vote>), BOOK-LIQUIDITY (which OWNS the absorption-at-level sub-stream "
        "— absorption is NOT a separate dimension; its HELD/BROKEN/REJECTED verdict "
        "is ALREADY folded into the BOOK-LIQUIDITY vote), OPTIONS/GAMMA, and "
        "LARGE-PRINTS. Volume Profile is NOT votable: read its value area as "
        "context for those four rows, never as a vote of its own, and never let a "
        "shared level inflate the count. Do NOT count absorption-at-level as an "
        "independent dimension, and do NOT re-count the flow duo — read "
        "`long_dimensions_aligned` / `short_dimensions_aligned` from `<fusion>` and "
        "match them to YOUR emitted bias; `<fusion dominant_dimensions_aligned>` / "
        "`dominant_alignment_score` are dominant-side telemetry only, not a "
        "direction-tied directive field. If `<fusion dominant_side=\"TIE\">`, the "
        "directional confluence count is 0. Never vote from `<evidence_only>`."
    )

    @classmethod
    def _with_panel_system_addendum(cls, system: str, specialist_panel: str) -> str:
        """Append the four-dimension override to ``system`` when a panel is present.

        Empty panel ⇒ ``system`` is returned UNCHANGED (prod byte-identity). The
        addendum outranks any dimension table the skills file carries, so neither
        absorption nor volume profile can be counted as a peer of the four rows the
        panel actually tallies.
        """
        if not specialist_panel:
            return system
        return f"{system}{cls._PANEL_SYSTEM_ADDENDUM}"

    @classmethod
    def _wrap_with_panel(cls, data_sections: str, specialist_panel: str) -> str:
        """Inject the specialist panel + relabel the raw sections ``<evidence_only>``.

        When ``specialist_panel`` is empty this is NEVER called (the prod path is
        byte-identical). When present, the panel leads and the unchanged raw render
        is wrapped in ``<evidence_only>`` with the votable-ledger directive.
        """
        return (
            f"{specialist_panel}\n\n"
            f'<evidence_only note="{cls._EVIDENCE_ONLY_DIRECTIVE}">\n'
            f"{data_sections}\n"
            "</evidence_only>"
        )

    def _format_context_sections(
        self,
        context: dict,
        *,
        include_dimensions_legend: bool = True,
    ) -> str:
        """Format context data into XML-tagged sections with freshness attributes.

        Each section wraps in ``<tag freshness="..." source="..." dimension="...">``
        so the model can reason about data quality per-section and map each
        section onto its CRB dimension (see ``<dimensions>`` legend at the top).
        """
        meta = context.get("_freshness_meta", {})
        sections: list[str] = []

        # Dimensions legend (CRB 0.1) — confluence is counted over INDEPENDENT
        # dimensions, never over section count. Emitted ONCE at the top so both
        # macro and signal prompts share it; each section below carries a
        # dimension="..." attribute mapping it onto one of these dimensions.
        if include_dimensions_legend:
            sections.append(self._dimensions_legend())

        # Macro section (holiday warnings) — kept as plain text alert
        macro_section = self._format_macro_section(context)
        if macro_section.strip():
            sections.append(macro_section)

        # Delta
        delta = context.get("delta")
        if delta:
            dm = meta.get("delta", {})
            tfs = delta.get("timeframes", {})
            # Surface raw substrate (window_seconds / fill / values) but not the
            # categorical signal_horizon label — durability is the model's
            # judgment, not a pre-stamped tag. The price_regime label is stripped
            # here (surfaced on its own stack line below) and the returns-only
            # displacement rows (12h/24h — no ``delta`` key) are excluded from the
            # per-window JSON so its shape stays byte-identical to the pre-regime
            # render.
            tfs_rendered = {
                name: {k: v for k, v in _strip_horizon_label(tf).items()
                       if k not in ("price_regime", "vol_regime")}
                for name, tf in tfs.items()
                if "delta" in tf
            }
            returns_parts = []
            for name, tf in tfs.items():
                rp = tf.get("returns_points")
                if rp is None:
                    # Returns unavailable for this window (no bar coverage) — render
                    # n/a rather than a misleading +0.00 flat reading.
                    returns_parts.append(f"{name}: n/a")
                else:
                    returns_parts.append(
                        f"{name}: {rp:+.2f} pts / {tf.get('returns_pct', 0):+.4f}%"
                    )
            returns_line = " | ".join(returns_parts) if returns_parts else "N/A"
            # Price-regime stack line (PRICE / DISPLACEMENT axis, Decision 10) —
            # rendered ONLY when >=1 window carries a non-None price_regime (the
            # classifier is live). Orthogonal to and named distinctly from the SVI
            # flow_regime; when absent the line is omitted ⇒ byte-identical.
            regime_parts = [
                f"{name}={tf['price_regime']}"
                for name, tf in tfs.items()
                if tf.get("price_regime") is not None
            ]
            regime_line = (
                "- Price regime (displacement axis; distinct from SVI flow_regime): "
                + " | ".join(regime_parts) + "\n"
                if regime_parts
                else ""
            )
            # Vol-regime stack line (RANGE axis) — rendered ONLY when >=1 window
            # carries a non-None vol_regime (the classifier is live). Unsigned
            # magnitude axis, orthogonal to price_regime (UP/DOWN) and the SVI
            # flow_regime (LONG/SHORT); when absent the line is omitted ⇒
            # byte-identical.
            vol_parts = [
                f"{name}={tf['vol_regime']}"
                for name, tf in tfs.items()
                if tf.get("vol_regime") is not None
            ]
            vol_line = (
                "- Vol regime (range axis: high-low travel, unsigned; range >= |displacement|. "
                "EXPANDED + BALANCED price = churn/coiling; EXPANDED + TRENDING = climax risk): "
                + " | ".join(vol_parts) + "\n"
                if vol_parts
                else ""
            )
            # The day-anchored CVD (DLT.2), rendered BESIDE the killzone one
            # rather than replacing it. The line above is scoped to the current
            # killzone and resets four times a day, which is not what its label
            # says and is not something to leave a reader to infer once a second
            # CVD sits next to it; this line names both anchors. Omitted when the
            # key is absent, so a context built before this field existed renders
            # byte-identically.
            day_cvd = delta.get("full_session_cvd")
            day_cvd_line = (
                f"- Day CVD (day-anchored, resets once at the Sydney open; the "
                f"Session CVD line above resets at each killzone boundary): "
                f"{day_cvd:+d}\n"
                if isinstance(day_cvd, int)
                else ""
            )
            body = (
                f"- Session CVD: {delta.get('session_cvd', 0):+d}\n"
                f"{day_cvd_line}"
                f"- Returns: {returns_line}\n"
                f"{regime_line}"
                f"{vol_line}"
                f"- Timeframes: {json.dumps(tfs_rendered, indent=2, default=str)}"
            )
            reward_line = self._format_reward_check(tfs)
            if reward_line:
                body = f"{body}\n{reward_line}"
            sections.append(
                f'<delta freshness="{dm.get("freshness", "live")}" '
                f'source="delta_tracker" dimension="flow">\n'
                f"{body}\n</delta>"
            )

        # SVI
        svi = context.get("svi")
        if svi and svi.get("buckets_completed", 0) >= 5:
            sm = meta.get("svi", {})
            ema = svi.get("signed_pressure_ema")
            ema_segment = f" | ema={ema:+.3f}" if ema is not None else ""
            lag_k = svi.get("persistence_lag_k") or []
            lag_k_str = (
                "[" + ", ".join(f"{v:+.2f}" for v in lag_k) + "]" if lag_k else "[]"
            )
            body = (
                f"- Regime: **{svi.get('flow_regime', 'N/A')}** ({svi.get('buckets_completed', 0)} buckets)\n"
                f"- Instant regime (unconfirmed, leads confirmed regime): "
                f"{svi.get('instant_regime', 'N/A')} | "
                f"SNR (directional consistency; large |SNR| can reveal coherent low-pressure flow): "
                f"{svi.get('snr', 0):+.3f} | "
                f"confirmed regime age: {svi.get('regime_age_seconds', 0):.0f}s\n"
                f"- Signed pressure (short and long are LOOKBACKS, not sides): "
                f"short={svi.get('signed_pressure_short', 0):+.3f} | "
                f"long={svi.get('signed_pressure_long', 0):+.3f}{ema_segment}\n"
                f"- Persistence (lag-1 autocorr): {svi.get('persistence_lag1', 0):+.3f}   | "
                f"run length: {svi.get('run_length', 0)}   | sign flips: {svi.get('sign_flip_rate', 0):.0%}\n"
                f"- Persistence lag-k: {lag_k_str} | "
                f"imbalance dispersion: {svi.get('imbalance_dispersion', 0):.3f}\n"
                f"- Lead-lag corr (next 3 buckets): {svi.get('lead_corr_k', 0):+.3f}\n"
                f"- Cum signed volume (session): {svi.get('cum_signed_volume', 0):+d}\n"
                f"- Divergence: {svi.get('pressure_price_divergence', False)}\n"
                f"- Joint signal rule: ABSORBING SVI at the same price/key level as a HELD "
                f"AbsorptionDetector event is the strongest informed-accumulation evidence.\n"
                f"- Last bucket: signed_imbalance={svi.get('signed_imbalance', 0):+.3f}, "
                f"duration={svi.get('bucket_duration_seconds', 0):.0f}s, "
                f"fill={svi.get('current_bucket_fill_pct', 0):.0%}\n"
                f"- window_fill_pct: {svi.get('window_fill_pct', 0)} | "
                f"window_seconds: {svi.get('window_seconds', 0)}"
            )
            warmup = sm.get("warmup", "complete")
            bucket_dur = sm.get("bucket_duration_s", 0)
            sections.append(
                f'<svi freshness="{sm.get("freshness", "live")}" '
                f'warmup="{warmup}" bucket_duration_s="{bucket_dur}" dimension="flow">\n'
                f"{body}\n</svi>"
            )

        # Absorption
        absorption = context.get("absorption")
        if absorption:
            am = meta.get("absorption", {})
            body = (
                "These are window-confirmed HELD bursts (aggressive flow that did not displace "
                "price out of the hold band); displacement_ticks and refill_ratio quantify the "
                "conviction. This is the burst outcome (event, window-confirmed) — distinct from "
                "the level outcome in absorption_at_levels, which is the book state of the level "
                "since the burst. Cross-check against SVI ABSORBING at the same price/key level; "
                "that confluence is the joint strongest informed-accumulation signal.\n"
                f"{json.dumps([_strip_horizon_label(a) for a in absorption[-5:]], indent=2, default=str)}"
            )
            sections.append(
                f'<absorption freshness="{am.get("freshness", "live")}" '
                f'source="absorption_detector" dimension="absorption">\n'
                f"{body}\n</absorption>"
            )

        # Absorption sweeps (aggressive one-sided flow through/at a level)
        sweeps = context.get("absorption_sweeps")
        if sweeps:
            sm = meta.get("absorption_sweeps", {})
            body = (
                "IMPACT = price broke through the level; RATIO = one-sided aggressive volume dominance; "
                "displacement_ticks quantifies the size of the break. "
                "Cross-reference with key levels and large trades for confluence.\n"
                f"{json.dumps([_strip_horizon_label(s) for s in sweeps[-5:]], indent=2, default=str)}"
            )
            sections.append(
                f'<absorption_sweeps freshness="{sm.get("freshness", "live")}" '
                f'source="absorption_detector" dimension="absorption">\n'
                f"{body}\n</absorption_sweeps>"
            )

        # Large trade alerts (single-print contracts >= threshold)
        large_trades = context.get("large_trades")
        if large_trades and large_trades.get("recent_alerts"):
            lm = meta.get("large_trades", {})
            threshold = large_trades.get("threshold_contracts", 0)
            recent = large_trades.get("recent_alerts", [])
            active_windows = large_trades.get("active_followthrough_windows", [])
            recent_followthroughs = large_trades.get("recent_followthroughs", [])
            age = large_trades.get("last_alert_age_seconds")
            age_label = f"{age:.0f}s ago" if age is not None else "n/a"
            last_seen_volume = large_trades.get("last_seen_trade_volume")
            last_seen_side = large_trades.get("last_seen_trade_side")
            preview = recent[-5:]
            lines = [
                f"- Threshold: single trade >= {threshold} contracts (single-print execution evidence)",
                f"- Recent alerts: {len(recent)} (last {age_label})",
                "- Treat as confirmation, not a standalone signal: require confluence with "
                "SVI flow, absorption, or key-level structure before acting.",
                "- Cross-reference each alert price against heatmap_key_levels / "
                "heatmap_targets and absorption events before assigning direction. "
                "Aggressor BUY absorbed by HELD = bearish for the aggressor; "
                "aggressor BUY through BROKEN = continuation; same-side print on "
                "the trending side with GATE 4b degradation signals firing = climax.",
            ]
            if last_seen_volume is not None:
                relative_size_hint = ""
                if last_seen_volume > 0 and recent:
                    last_alert_volume = recent[-1].get("trade_volume", 0)
                    if last_alert_volume and last_seen_volume:
                        ratio = last_alert_volume / last_seen_volume
                        if ratio >= 5:
                            relative_size_hint = " (alert volume >= 5x typical print — material footprint)"
                        elif ratio >= 2:
                            relative_size_hint = " (alert volume >= 2x typical print)"
                        else:
                            relative_size_hint = " (alert volume close to typical print — may be background noise)"
                side_label = last_seen_side or "?"
                lines.append(
                    f"- Last-seen print: {side_label} {last_seen_volume}x"
                    f"{relative_size_hint}"
                )
            if active_windows:
                lines.append(f"- Active follow-through windows: {len(active_windows)}")
                for window in active_windows[-4:]:
                    volume_total = window.get("volume_total", 0)
                    opposite_total = window.get("opposite_volume_total", 0)
                    net_volume = window.get("net_volume", volume_total - opposite_total)
                    contributing = window.get("contributing_trades", 0)
                    avg_size_label = ""
                    if contributing:
                        avg = volume_total / contributing
                        avg_size_label = f", avg {avg:.1f}/print across {contributing} trades"
                    lines.append(
                        f"  - active {window.get('stage', '?')} {window.get('side', '?')} "
                        f"net {net_volume}x/{window.get('threshold', 0)}x "
                        f"(vs {opposite_total}x opp) "
                        f"until {window.get('window_end', '')}{avg_size_label}"
                    )
            if recent_followthroughs:
                lines.append(f"- Recent follow-through alerts: {len(recent_followthroughs)}")
                for followthrough in recent_followthroughs[-4:]:
                    volume_total = followthrough.get("volume_total", 0)
                    opposite_total = followthrough.get("opposite_volume_total", 0)
                    net_volume = followthrough.get(
                        "net_volume", volume_total - opposite_total
                    )
                    contributing = followthrough.get("contributing_trades", 0)
                    composition_label = ""
                    if contributing:
                        avg = volume_total / contributing
                        if avg >= 8:
                            composition_label = (
                                f", avg {avg:.1f}/print across {contributing} trades "
                                "(institutional pace)"
                            )
                        elif avg <= 3:
                            composition_label = (
                                f", avg {avg:.1f}/print across {contributing} trades "
                                "(retail / pile-on pace)"
                            )
                        else:
                            composition_label = (
                                f", avg {avg:.1f}/print across {contributing} trades"
                            )
                    lines.append(
                        f"  - follow-through {followthrough.get('stage', '?')} "
                        f"{followthrough.get('side', '?')} "
                        f"net {net_volume}x > "
                        f"{followthrough.get('threshold', 0)}x "
                        f"(vs {opposite_total}x opp) "
                        f"({followthrough.get('triggered_at', '')}){composition_label}"
                    )
            for alert in preview:
                meta_label = ""
                meta_prints = alert.get("meta_order_prints", 0)
                if meta_prints >= 2:
                    concentration = alert.get("meta_order_concentration", 0.0)
                    hhi_label = (
                        "HHI n/a" if concentration == 0.0 else f"HHI {concentration:.2f}"
                    )
                    meta_label = (
                        f" | meta-order {alert.get('meta_order_volume', 0)}x/"
                        f"{meta_prints} prints over "
                        f"{alert.get('meta_order_duration_seconds', 0.0):.0f}s "
                        f"{hhi_label}"
                    )
                lines.append(
                    f"  - {alert.get('side', '?')} {alert.get('trade_volume', 0)}x @ "
                    f"{alert.get('price', 0):.2f} ({alert.get('alert_timestamp', '')})"
                    f"{meta_label}"
                )
            sections.append(
                f'<large_trades freshness="{lm.get("freshness", "live")}" '
                f'source="large_trade_tracker" threshold="{threshold}" '
                f'dimension="large-prints">\n'
                + "\n".join(lines)
                + "\n</large_trades>"
            )

        # Heatmap key levels (resting-first fused list: resting/confluence +
        # volume-profile structure levels), grouped resistances then supports.
        heatmap_levels = context.get("heatmap_key_levels") or []
        heatmap_removed = context.get("heatmap_removed_levels") or []
        if heatmap_levels or heatmap_removed:
            hm = meta.get("heatmap", {})

            def _render_level(lv: dict) -> str:
                tag = "R" if lv.get("above_price") else "S"
                pz = lv.get("price_zone", 0.0)
                sources = lv.get("sources") or []
                src_label = "+".join(sources) if sources else lv.get("level_type", "resting")
                dist = f"{lv.get('distance_ticks', '?')}t {lv.get('distance_category', '')}".strip()
                trend = lv.get("trend", "stable")
                if lv.get("level_type") == "structure":
                    # Structure-only: no resting/age/persistence — omit zero tokens.
                    return (
                        f"  [{tag}] {pz:.2f} src:{src_label} "
                        f"traded:{lv.get('traded_volume', 0)} {dist} ({trend})"
                    )
                rest = lv.get("resting_volume", 0)
                newest = _heatmap_age_label(lv.get("newest_age_s"))
                age_token = ""
                if newest is not None:
                    oldest_s = lv.get("oldest_age_s")
                    newest_s = lv.get("newest_age_s") or 0.0
                    old_suffix = ""
                    if oldest_s is not None and (
                        oldest_s >= 2 * max(newest_s, 1.0) or oldest_s - newest_s > 3600
                    ):
                        old_suffix = f"(old {_heatmap_age_label(oldest_s)})"
                    age_token = f" age:{newest}{old_suffix}"
                blk_token = ""
                if lv.get("block_flag"):
                    blk_age = _heatmap_age_label(lv.get("largest_resting_age_s"))
                    blk_token = f" blk:{lv.get('largest_resting_level', 0)}@{blk_age}"
                p8h = lv.get("persistence_8h", 0.0)
                p8h_label = f" 8h:{p8h:.0%}" if p8h else ""
                return (
                    f"  [{tag}] {pz:.2f} src:{src_label} rest:{rest}"
                    f"{age_token}{blk_token} "
                    f"avg:{lv.get('avg_volume', 0)} max:{lv.get('max_volume', 0)} "
                    f"traded:{lv.get('traded_volume', 0)} "
                    f"persist:{lv.get('persistence_pct', 0):.0%}{p8h_label} "
                    f"{dist} ({trend})"
                )

            current_price = None
            current_price_loaded = False

            def _distance_key(lv: dict) -> float:
                nonlocal current_price, current_price_loaded
                dist = lv.get("distance_ticks")
                if isinstance(dist, (int, float)):
                    return float(dist)
                price = lv.get("price_zone")
                if not current_price_loaded:
                    current_price = self._current_price_from_context(context)
                    current_price_loaded = True
                if current_price is not None and isinstance(price, (int, float)):
                    return abs(float(price) - current_price)
                return float("inf")

            def _nearest_for_display(levels) -> list[dict]:
                nearest = sorted(levels, key=_distance_key)[:12]
                return sorted(
                    nearest,
                    key=lambda lv: lv.get("price_zone", 0.0),
                    reverse=True,
                )

            resistances = _nearest_for_display(
                lv for lv in heatmap_levels if lv.get("above_price")
            )
            supports = _nearest_for_display(
                lv for lv in heatmap_levels if not lv.get("above_price")
            )

            lines = []
            if resistances:
                lines.append("Resistances (price desc):")
                lines.extend(_render_level(lv) for lv in resistances)
            if supports:
                lines.append("Supports (price desc):")
                lines.extend(_render_level(lv) for lv in supports)

            # Dedicated Historical Hi/Lo sub-block: every level carrying a hi/lo
            # family tag, deduped against the nearest-12 already rendered above
            # (a confluence hi/lo shows there too and need not repeat), capped
            # nearest-first per side and rendered with family-decoded labels.
            already_rendered = {id(lv) for lv in resistances} | {id(lv) for lv in supports}
            hilo_above: list[tuple[dict, str]] = []
            hilo_below: list[tuple[dict, str]] = []
            for lv in heatmap_levels:
                if id(lv) in already_rendered:
                    continue
                label = _hilo_level_label(lv)
                if label is None:
                    continue
                (hilo_above if lv.get("above_price") else hilo_below).append((lv, label))
            hilo_above = sorted(hilo_above, key=lambda pair: _distance_key(pair[0]))[
                :_HILO_BLOCK_MAX_PER_SIDE
            ]
            hilo_below = sorted(hilo_below, key=lambda pair: _distance_key(pair[0]))[
                :_HILO_BLOCK_MAX_PER_SIDE
            ]
            if hilo_above or hilo_below:
                lines.append("Historical Hi/Lo:")
                for lv, label in hilo_above + hilo_below:
                    tag = "R" if lv.get("above_price") else "S"
                    dist = (
                        f"{lv.get('distance_ticks', '?')}t "
                        f"{lv.get('distance_category', '')}"
                    ).strip()
                    lines.append(
                        f"  [{tag}] {lv.get('price_zone', 0.0):.2f} {label} {dist}"
                    )

            if heatmap_removed:
                removed = []
                for lv in heatmap_removed:
                    role = str(lv.get("role", "?"))
                    role_tag = role
                    if role.lower().startswith("resist"):
                        role_tag = "R"
                    elif role.lower().startswith("support"):
                        role_tag = "S"
                    status = "swept" if lv.get("swept") else "pulled"
                    age = _heatmap_age_label(lv.get("age_s"))
                    removed.append(
                        f"{lv.get('price', 0.0):.1f} {role_tag} {status} {age or '?'}"
                    )
                lines.append("removed: " + ", ".join(removed))

            regime_label = hm.get("regime", context.get("heatmap_regime", {}).get("regime", ""))
            regime_conf = context.get("heatmap_regime", {}).get("regime_confidence", 0.0)
            sections.append(
                f'<heatmap freshness="{hm.get("freshness", "live")}" '
                f'regime="{regime_label}" regime_confidence="{regime_conf}" '
                f'is_thin="{hm.get("is_thin", False)}" '
                f'dimension="book-liquidity">\n'
                + "\n".join(lines)
                + "\n</heatmap>"
            )

        # Liquidity targets (tier-ranked when available, else plain nearest-first)
        heatmap_targets = context.get("heatmap_targets_ranked") or context.get(
            "heatmap_targets"
        )
        if heatmap_targets:
            t_lines = []
            for i, t in enumerate(heatmap_targets[:8], 1):
                direction = "above" if t.get("above_price") else "below"
                pz = t.get("price_zone", 0.0)
                tag = "R" if t.get("above_price") else "S"
                line = (
                    f"  T{i} [{tag}] {pz:.2f} "
                    f"({direction}, {t.get('distance_ticks', '?')}t, "
                    f"{t.get('trend', 'stable')})"
                )
                # Which kind of level this is. The grid now admits more than one
                # source, so an unlabelled row reads as a book level whatever it
                # actually is. Same src: form the key-levels section renders.
                sources = t.get("sources") or []
                if sources:
                    line += " src:" + "+".join(str(s) for s in sources)
                tier = t.get("tier")
                if tier:
                    line += f" tier:{tier}"
                if t.get("tier_strong"):
                    line += "+strong"
                if t.get("confluence"):
                    line += " conf"
                block_age = t.get("block_age_s")
                largest = t.get("largest_resting_level")
                if tier in ("A", "B") and largest and block_age is not None:
                    far_suffix = "?" if t.get("block_far_unverified") else ""
                    line += f" blk:{largest}@{int(block_age)}s{far_suffix}"
                placement = t.get("placement_price")
                if placement is not None:
                    line += f" place:{placement:.2f}"
                if t.get("qualifies_t1"):
                    line += " t1ok"
                t_lines.append(line)
            sections.append(
                '<liquidity_targets freshness="live" dimension="book-liquidity">\n'
                + "\n".join(t_lines)
                + "\n</liquidity_targets>"
            )

        # COB blocks — live exact-price resting orders (top resting walls)
        cob_blocks = context.get("cob_blocks")
        if cob_blocks:
            has_far_unverified = any(b.get("far_unverified") for b in cob_blocks)
            cob_lines = [
                f"  {b.get('price', 0.0):.2f} {b.get('side', '?')} "
                f"{b.get('size', 0)} lots age:{b.get('age_s', 0.0):.0f}s"
                f"{' unverified' if b.get('far_unverified') else ''}"
                for b in cob_blocks
            ]
            note_attr = (
                ' note="blocks beyond $50 of mid: resting size cannot be '
                'delete-verified (may be stale)"'
                if has_far_unverified
                else ""
            )
            sections.append(
                f'<cob_blocks freshness="live" dimension="book-liquidity"{note_attr}>\n'
                + "\n".join(cob_lines)
                + "\n</cob_blocks>"
            )

        # Level-reaction monitor — live S1-S6 touch classification at tracked
        # Tier-A/B levels (what the book does when price hits a wall). Compact:
        # one line per tracked level, plus the most recent terminal confirmation.
        level_reaction = context.get("level_reaction")
        lr_section = self._format_level_reaction(level_reaction)
        if lr_section:
            sections.append(lr_section)

        # Dynamics
        dynamics = context.get("heatmap_dynamics")
        if dynamics:
            stacking = dynamics.get("active_stacking", [])
            pulling = dynamics.get("active_pulling", [])
            bid_ratio = dynamics.get("resting_depth_ratio", 0.0)
            near_ratio = dynamics.get("near_resting_depth_ratio", 0.0)

            dyn_lines = [
                f"- Resting Depth Ratio (bid/ask): {bid_ratio:.2f} | Near-BBO: {near_ratio:.2f}",
            ]

            def _window_token(entry: dict) -> str:
                window_seconds = entry.get("window_seconds")
                if window_seconds is None:
                    return ""
                try:
                    return f" {float(window_seconds):.0f}s"
                except (TypeError, ValueError):
                    return ""

            def _state_token(entry: dict) -> str:
                """F16's five-state reading, when the producer emitted one.

                Printed because ``implication`` alone became ambiguous with the
                five states: two of them publish NEUTRAL and they are opposite
                kinds of event, a far stack naming a target against a far pull
                carrying nothing. Without the state the model would see a column
                of NEUTRAL and no reason for any of it.

                ABSORPTION carries the traded size with it, and only that state
                does. Absorption is a size question — a level that went away
                against four lots absorbed nothing — and the doctrine tells the
                reader to grade it, so the number has to be in the payload. The
                other four states are decided without it: two ignore trades
                entirely and PULL_UNFILLED means the size is zero by definition.

                Absent for a marker written by the four-way sign flip, which
                renders exactly as it did before.
                """
                state = entry.get("marker_state")
                if not isinstance(state, str) or not state:
                    return ""
                if state != "ABSORPTION":
                    return f" {state}"
                try:
                    traded = int(entry.get("traded_volume") or 0)
                except (TypeError, ValueError):
                    traded = 0
                return f" {state} {traded}trd" if traded > 0 else f" {state}"

            if stacking:
                at_key = [s for s in stacking if s.get("at_key_level")]
                stack_str = ", ".join(
                    f"{s.get('price', 0):.2f} {s.get('side', '?')} +{s.get('delta', 0)} "
                    f"[{s.get('implication', '?')}{_state_token(s)} "
                    f"{s.get('size_bucket', '?')} "
                    f"{s.get('order_count', 0)}ord "
                    f"{s.get('volume_before', 0)}->{s.get('volume_after', 0)}"
                    f"{_window_token(s)}]"
                    for s in stacking[-4:]
                )
                dyn_lines.append(
                    f"- Stacking ({len(stacking)} events, {len(at_key)} at key levels): {stack_str}"
                )
            if pulling:
                at_key = [p for p in pulling if p.get("at_key_level")]
                pull_str = ", ".join(
                    f"{p.get('price', 0):.2f} {p.get('side', '?')} {p.get('delta', 0)} "
                    f"[{p.get('implication', '?')}{_state_token(p)} "
                    f"{p.get('size_bucket', '?')} "
                    f"{p.get('order_count', 0)}ord "
                    f"{p.get('volume_before', 0)}->{p.get('volume_after', 0)}"
                    f"{_window_token(p)}]"
                    for p in pulling[-4:]
                )
                dyn_lines.append(
                    f"- Pulling ({len(pulling)} events, {len(at_key)} at key levels): {pull_str}"
                )
            sections.append(
                '<liquidity_markers freshness="live" dimension="book-liquidity">\n'
                + "\n".join(dyn_lines)
                + "\n</liquidity_markers>"
            )

        # Volume profile (POC / Value Area / HVN)
        volume_profile = context.get("volume_profile")
        if volume_profile and volume_profile.get("poc") is not None:
            vpm = meta.get("volume_profile", {})
            current_price = self._current_price_from_context(context)

            def _vp_role(price: float) -> str:
                # Role from position vs current price (support below, resistance
                # above). Never inferred from bid/ask. Omitted when no current
                # price is available — never invented.
                if current_price is None:
                    return ""
                if price < current_price:
                    return " (support)"
                if price > current_price:
                    return " (resistance)"
                return " (at price)"

            poc_price = volume_profile.get("poc")
            vp_lines = [
                f"- POC: {poc_price:.2f}{_vp_role(poc_price)} "
                f"(vol:{volume_profile.get('poc_volume', 0)}, "
                f"delta:{volume_profile.get('poc_delta', 0):+d})",
            ]
            coverage_start = volume_profile.get("coverage_start")
            coverage_end = volume_profile.get("coverage_end")
            if coverage_start and coverage_end:
                try:
                    start_dt = datetime.fromisoformat(
                        str(coverage_start).replace("Z", "+00:00")
                    )
                    end_dt = datetime.fromisoformat(
                        str(coverage_end).replace("Z", "+00:00")
                    )
                    start_dt = (
                        start_dt.replace(tzinfo=timezone.utc)
                        if start_dt.tzinfo is None
                        else start_dt.astimezone(timezone.utc)
                    )
                    end_dt = (
                        end_dt.replace(tzinfo=timezone.utc)
                        if end_dt.tzinfo is None
                        else end_dt.astimezone(timezone.utc)
                    )
                    vp_lines.append(
                        "- Profile basis: "
                        f"{volume_profile.get('total_volume', 0)} contracts, "
                        f"{start_dt:%H:%M}–{end_dt:%H:%M} UTC"
                    )
                except ValueError:
                    pass
            val = volume_profile.get("value_area_low")
            vah = volume_profile.get("value_area_high")
            if val is not None and vah is not None:
                va_pct = volume_profile.get("value_area_pct", 0.70)
                vp_lines.append(
                    f"- Value Area ({va_pct:.0%}): {val:.2f} (VAL) — {vah:.2f} (VAH)"
                )
            d_val = volume_profile.get("developing_value_area_low")
            d_vah = volume_profile.get("developing_value_area_high")
            if d_val is not None and d_vah is not None:
                d_poc = volume_profile.get("developing_poc")
                d_cov = volume_profile.get("developing_coverage_minutes") or 0
                vp_lines.append(
                    f"- Developing Value Area (~{d_cov:.0f}min trailing): "
                    f"{d_val:.2f} (dVAL) — {d_vah:.2f} (dVAH), "
                    f"developing POC {d_poc:.2f}"
                )
            s_low = volume_profile.get("session_low")
            s_high = volume_profile.get("session_high")
            if s_low is not None and s_high is not None:
                vp_lines.append(f"- Session range: {s_low:.2f} — {s_high:.2f}")
            hvns = volume_profile.get("high_volume_nodes", [])
            if hvns:
                vp_lines.append("- High Volume Nodes (high-acceptance prices):")
                for hvn in hvns:
                    hp = hvn.get("price", 0.0)
                    vp_lines.append(
                        f"  {hp:.2f}{_vp_role(hp)} "
                        f"(vol:{hvn.get('volume', 0)}, delta:{hvn.get('delta', 0):+d}, "
                        f"buy:{hvn.get('buy_volume', 0)}/sell:{hvn.get('sell_volume', 0)})"
                    )
            lvns = volume_profile.get("low_volume_nodes", [])
            if lvns:
                lvn_str = " | ".join(
                    f"{lvn.get('price', 0.0):.2f} (vol:{lvn.get('volume', 0)})"
                    for lvn in lvns
                )
                vp_lines.append(
                    f"- Low Volume Nodes (thin / fast-traverse prices): {lvn_str}"
                )
            prior_day = volume_profile.get("prior_day")
            if prior_day:
                pd_poc = prior_day.get("poc")
                pd_vah = prior_day.get("value_area_high")
                pd_val = prior_day.get("value_area_low")
                vp_lines.append(
                    "- Prior day (reference levels): "
                    f"POC={pd_poc if pd_poc is None else f'{pd_poc:.2f}'} "
                    f"VAH={pd_vah if pd_vah is None else f'{pd_vah:.2f}'} "
                    f"VAL={pd_val if pd_val is None else f'{pd_val:.2f}'}"
                )
            naked_pocs = volume_profile.get("naked_prior_pocs", [])
            if naked_pocs:
                naked_str = " | ".join(
                    f"{poc.get('price', 0.0):.2f} "
                    f"({poc.get('date', '?')}, {poc.get('age_days', '?')}d)"
                    for poc in naked_pocs
                )
                vp_lines.append(f"- Naked prior POCs (untested): {naked_str}")
            sections.append(
                f'<volume_profile freshness="{vpm.get("freshness", "live")}" '
                f'source="volume_profile_tracker" dimension="volume-profile-value">\n'
                + "\n".join(vp_lines)
                + "\n</volume_profile>"
            )

        # Absorption at key levels
        abs_at_levels = context.get("absorption_at_levels")
        if abs_at_levels:
            ab_lines = []
            for a in abs_at_levels[-6:]:
                # The level's label is the BOOK verdict (level_outcome) — the
                # baseline HELD/BROKEN state of the level since the burst. The
                # event-level outcome lives in the <absorption> section.
                level_outcome = a.get("level_outcome") or "?"
                outcome_label = str(level_outcome)
                if outcome_label == "BROKEN" and a.get("level_swept"):
                    outcome_label = "BROKEN(swept)"
                defender = a.get("defender_type", "")
                defender_label = f" [{defender}]" if defender else ""
                method = a.get("detection_method", "")
                method_label = f" {method}" if method else ""
                disp = a.get("displacement_ticks")
                disp_label = f", disp:{disp:+.1f}t" if disp is not None else ""
                age = _age_label_from_iso(a.get("timestamp", ""))
                age_label = f", {age}" if age else ""
                ab_lines.append(
                    f"  {outcome_label}{defender_label}{method_label} | "
                    f"abs @ {a.get('price_level', 0):.2f} "
                    f"{a.get('side', '')} "
                    f"(vol:{a.get('absorption_volume', 0)}, "
                    f"vdr:{a.get('volume_delta_ratio', 0.0):.2f}{disp_label}{age_label}) "
                    f"at {a.get('level_role', '?')} zone "
                    f"{a.get('level_price_zone', 0):.2f} (liq:{a.get('level_avg_volume', 0)}, "
                    f"baseline:{a.get('resting_volume_at_start', 0)}, "
                    f"now:{a.get('current_volume_at_level', 0)}, "
                    f"level_persist:{a.get('level_persistence_pct', 0):.0%}, "
                    f"orders:{a.get('order_count_at_level', '?')})"
                )
            sections.append(
                '<absorption_at_levels freshness="live" dimension="absorption">\n'
                + "\n".join(ab_lines)
                + "\n</absorption_at_levels>"
            )

        # Options
        options = context.get("options")
        if options:
            om = meta.get("options", {})
            age_s = om.get("data_age_seconds", 0)
            zero_gamma = options.get("zero_gamma")
            zero_gamma_str = f"${zero_gamma:.2f}" if zero_gamma is not None else "n/a"
            body = (
                f"- Total GEX: {options.get('total_gex', 0):,.0f} "
                f"(gross {options.get('gross_gex', 0):,.0f})\n"
                f"- Call Wall: ${options.get('call_wall_strike', 0):.2f} "
                f"(GEX {options.get('call_wall_gex', 0):,.0f})\n"
                f"- Put Wall: ${options.get('put_wall_strike', 0):.2f} "
                f"(GEX {options.get('put_wall_gex', 0):,.0f})\n"
                f"- Zero Gamma: {zero_gamma_str}\n"
                f"- P/C Ratio: {options.get('pc_ratio', 0):.2f} "
                f"(call vol {options.get('total_call_volume', 0)} / "
                f"put vol {options.get('total_put_volume', 0)})\n"
                f"- Spot: ${options.get('spot_price', 0):.2f}\n"
                f"- OI Coverage: {options.get('oi_coverage', 0):.0%}\n"
                f"- GEX Basis: {options.get('gex_basis', 'oi')}"
            )
            # 0DTE sub-block (D12) — same-day dealer positioning, leaned ~60/40 over
            # broader-DTE structure. Rendered only when the 0dte view is present and
            # fresh within the standard block's staleness horizon (not "stale"); the
            # standard block above is byte-identical when 0DTE is absent.
            options_0dte = context.get("options_0dte")
            if options_0dte and om.get("freshness", "live") != "stale":
                body = f"{body}\n{self._format_options_0dte_subblock(options_0dte)}"
            sections.append(
                f'<options freshness="{om.get("freshness", "live")}" '
                f'data_age_seconds="{age_s}" source="options_engine" '
                f'dimension="options">\n'
                f"{body}\n</options>"
            )

        # Hedging pressure
        hp = context.get("hedging_pressure")
        if hp:
            hpm = meta.get("hedging_pressure", {})
            body = (
                f"- Score: {hp.get('score', 0):+.4f}\n"
                f"- Direction: **{hp.get('direction', 'N/A')}**\n"
                f"- Regime: {hp.get('regime', 'N/A')} "
                f"(intensity {hp.get('regime_intensity', 0):.2f})\n"
                f"- Components: gex_regime={hp.get('gex_regime_score', 0):+.4f}, "
                f"wall_gravity={hp.get('wall_gravity', 0):+.4f}, "
                f"zero_gamma={hp.get('zero_gamma_score', 0):+.4f}, "
                f"pc_trend={hp.get('pc_trend_score', 0):+.4f}\n"
                f"- Narrative: {hp.get('narrative', 'N/A')}"
            )
            # WP7c dealer-flow line (CBOE analytics path only): rendered ONLY when
            # net_vanna is present, so GC's hedging block is byte-identical. Format
            # follows the existing hedging-line style; zero_delta uses the same
            # n/a sentinel as zero-gamma.
            if "net_vanna" in hp:
                zero_delta = hp.get("zero_delta")
                zd_str = f"${zero_delta:.2f}" if zero_delta is not None else "n/a"
                body = (
                    f"{body}\n"
                    f"- Dealer flows: zero_delta={zd_str}, "
                    f"net_vanna={hp.get('net_vanna', 0):+,.0f}, "
                    f"net_charm={hp.get('net_charm', 0):+,.0f}"
                )
            # T20: source comes from the meta, not a constant. A payload restored
            # across a restart is attributed to persistence so the model discounts
            # it; a live pipeline value still reads "options_engine".
            sections.append(
                f'<hedging_pressure freshness="{hpm.get("freshness", "live")}" '
                f'source="{hpm.get("source", "options_engine")}" '
                f'dimension="options">\n{body}\n</hedging_pressure>'
            )

            # Expiry-filter buckets (overlapping views; the top-level block above
            # is the "all" master view — never sum these).
            buckets = hp.get("buckets")
            if buckets:
                bucket_lines = []
                for name, b in buckets.items():
                    bh = b.get("hedging", {})
                    bs = b.get("snapshot", {})
                    bucket_lines.append(
                        f"- {name}: score {bh.get('score', 0):+.4f} "
                        f"({bh.get('direction', 'N/A')}), "
                        f"total GEX {bs.get('total_gex', 0):,.0f}, "
                        f"call wall ${bh.get('call_wall_strike', 0):.2f} / "
                        f"put wall ${bh.get('put_wall_strike', 0):.2f}, "
                        f"quotes {b.get('quote_count', 0)}"
                    )
                sections.append(
                    '<hedging_pressure_buckets note="overlapping views, not a '
                    "partition; 'all' is the master view\" source=\"options_engine\" "
                    'dimension="options">\n' + "\n".join(bucket_lines)
                    + "\n</hedging_pressure_buckets>"
                )

        # Calendar
        calendar = context.get("calendar")
        if calendar:
            cm = meta.get("calendar", {})
            cal_lines = []
            for c in calendar[:5]:
                impact = c.get("impact")
                impact_label = f" impact:{impact}" if impact is not None else ""
                detail_parts = []
                forecast = c.get("forecast")
                if forecast is not None:
                    detail_parts.append(f"forecast {forecast}")
                previous = c.get("previous")
                if previous is not None:
                    detail_parts.append(f"prev {previous}")
                actual = c.get("actual")
                if actual is not None:
                    detail_parts.append(f"actual {actual}")
                detail_label = f" ({', '.join(detail_parts)})" if detail_parts else ""
                cal_lines.append(
                    f"- {c.get('event_name', '')} ({c.get('country', '')}) "
                    f"in {c.get('minutes_until', 0)} min{impact_label}{detail_label}"
                )
            cal_text = "\n".join(cal_lines)
            sections.append(
                f'<calendar freshness="{cm.get("freshness", "live")}" '
                f'window_hours="{cm.get("window_hours", 4)}">\n{cal_text}\n</calendar>'
            )

        return "\n\n".join(sections)

    @staticmethod
    def _format_level_reaction(level_reaction: dict | None) -> str:
        """Render the compact ``<level_reaction>`` section, or ``""`` to omit it.

        Omitted when the key is missing/empty or carries neither a tracked level
        nor a last confirmation. Each tracked level renders one line (price, role,
        tier, state, scenario when terminal, confidence, test_count); a trailing
        line carries the most recent terminal confirmation when present.
        """
        if not isinstance(level_reaction, dict):
            return ""
        tracked = level_reaction.get("tracked") or []
        last_conf = level_reaction.get("last_confirmation")
        if not tracked and not last_conf:
            return ""

        lines: list[str] = []
        for lv in tracked:
            tag = "R" if str(lv.get("role", "")).startswith("resist") else "S"
            line = (
                f"  [{tag}] {lv.get('price', 0.0):.2f} "
                f"{lv.get('role', '?')} tier:{lv.get('tier', '?')} "
                f"state:{lv.get('state', '?')}"
            )
            scenario = lv.get("scenario")
            if scenario:
                scenario_age = _compact_age_suffix_from_iso(
                    lv.get("last_scenario_ts", "")
                )
                line += f" scenario:{scenario}{scenario_age}"
            line += (
                f" conf:{float(lv.get('confidence', 0.0)):.2f} "
                f"tests:{lv.get('test_count', 0)}"
            )
            lines.append(line)

        if isinstance(last_conf, dict) and last_conf.get("scenario"):
            confirmation_age = _compact_age_suffix_from_iso(
                last_conf.get("timestamp", "")
            )
            # SVI flow regime at rejection time — decision-support context the
            # trader-expert weighs (reversal vs continuation). Only value-reject
            # terminals carry it; other confirmations render byte-identically.
            flow_regime = last_conf.get("flow_regime")
            regime_str = f", regime:{flow_regime}" if flow_regime else ""
            lines.append(
                f"  last_confirmation: {last_conf.get('scenario')}"
                f"{confirmation_age} @ "
                f"{float(last_conf.get('price', 0.0)):.2f} "
                f"({last_conf.get('role', '?')} tier:{last_conf.get('tier', '?')}, "
                f"conf:{float(last_conf.get('confidence', 0.0)):.2f}{regime_str})"
            )

        return (
            '<level_reaction freshness="live" dimension="book-liquidity">\n'
            + "\n".join(lines)
            + "\n</level_reaction>"
        )

    @staticmethod
    def _current_price_from_context(context: dict) -> float | None:
        """Best available current price for the live context.

        Thin delegate to the canonical ``bias_tracker.current_price_from_context``
        (preference chain: ``delta.last_price`` → ``large_trades.last_seen_trade_price``
        → nearest key-level reconstruction). Returns None when no source is
        available, in which case the volume-profile block renders without role
        labels. Imported lazily — same pattern as ``_format_macro_directive``.
        """
        from ..signals import bias_tracker

        return bias_tracker.current_price_from_context(context)

    @staticmethod
    def _format_frame(context: dict) -> str:
        """Build a ``<frame>`` header with instrument, session, and audience metadata.

        Gives the model immediate structural awareness before it reads data.
        """
        from ..products import get_product_for_symbol

        instrument = context.get("instrument")
        if not instrument:
            from ..core.active_instrument import get_active_instrument_provider

            instrument = get_active_instrument_provider().get_symbol()
            logger.warning(
                "prompt frame: context missing 'instrument'; using active "
                "product symbol %r",
                instrument,
            )
        spec = get_product_for_symbol(instrument)
        session = context.get("session", "Unknown")
        timestamp = context.get("timestamp", "N/A")
        derived = context.get("derived", {})
        day = derived.get("day_of_week", "N/A")

        prev = context.get("previous_session")
        prev_line = ""
        if prev:
            prev_name = prev.get("session_name", "Prior")
            prev_line = f"\n- previous_session: {prev_name} (recap included below)"

        return (
            "<frame>\n"
            f"- instrument: {instrument} ({spec.prose.frame_descriptor})\n"
            f"- {spec.prose.frame_tick_line}\n"
            f"- session_now: {session}, {timestamp} UTC, day={day}"
            f"{prev_line}\n"
            f"- audience: trader reading on Telegram, must act in next 30-60 min\n"
            "</frame>"
        )

    @staticmethod
    def _format_reward_check(timeframes: dict) -> str:
        """Render the deterministic per-TF axis-R verdict line, or ``""``.

        For each timeframe (in the delta section's existing display order):
        skip when ``window_fill_pct`` < 0.5 (the tracker reports fill as a 0.0–1.0
        fraction, i.e. the spec's "50% fill"), ``returns_points`` is missing/None,
        ``abs(delta)`` is below that TF's :data:`REWARD_DELTA_FLOOR` entry, or the
        TF key is absent from either floor dict. Verdict is REWARDED when
        ``sign(delta)`` matches ``sign(returns_points)`` and ``abs(returns_points)``
        is at or above that TF's :data:`REWARD_RETURNS_FLOOR_POINTS` entry;
        UNREWARDED(side) when the signs match but ``abs(returns_points)`` is below
        the floor, or the window is exactly flat (``returns_points == 0.0``)
        (aggressors right or pinned, price hasn't paid yet); DIVERGENT(side) when
        the signs are opposite (price moved against the heavy one-sided delta — the
        absorption/exhaustion read). ``side`` is the aggressor side (BUY when
        delta>0, SELL when delta<0). Returns ``""`` when no timeframe yields a
        verdict (caller omits the line).
        """
        verdicts: list[str] = []
        for name, tf in timeframes.items():
            if not isinstance(tf, dict):
                continue
            floor = REWARD_DELTA_FLOOR.get(name)
            returns_floor = REWARD_RETURNS_FLOOR_POINTS.get(name)
            if floor is None or returns_floor is None:
                continue
            fill = tf.get("window_fill_pct")
            if fill is None or fill < 0.5:
                continue
            returns_points = tf.get("returns_points")
            if returns_points is None:
                continue
            delta = tf.get("delta")
            if delta is None or abs(delta) < floor:
                continue
            same_sign = (delta > 0 and returns_points > 0) or (
                delta < 0 and returns_points < 0
            )
            opposite_sign = (delta > 0 and returns_points < 0) or (
                delta < 0 and returns_points > 0
            )
            side = "BUY" if delta > 0 else "SELL"
            if same_sign and abs(returns_points) >= returns_floor:
                verdicts.append(f"{name}=REWARDED")
            elif opposite_sign:
                verdicts.append(f"{name}=DIVERGENT({side})")
            else:
                # Same sign below floor OR exactly flat (returns_points == 0.0):
                # aggressors right (or pinned) but price hasn't paid yet.
                verdicts.append(f"{name}=UNREWARDED({side})")
        if not verdicts:
            return ""
        return "- reward_check: " + " ".join(verdicts)

    @staticmethod
    def _format_options_0dte_subblock(o: dict) -> str:
        """Render the compact 0DTE sub-block (D12) for the ``<options>`` section.

        Three lines labelled ``0DTE`` (spot/walls/zero-gamma, GEX + hedging,
        weighting) reusing the 0dte expiry bucket's computed fields verbatim,
        ending with the fixed weighting line.
        """
        spot = o.get("spot_price")
        spot_str = f"${spot:.2f}" if spot is not None else "n/a"
        call_wall = o.get("call_wall_strike")
        call_str = f"${call_wall:.2f}" if call_wall is not None else "n/a"
        put_wall = o.get("put_wall_strike")
        put_str = f"${put_wall:.2f}" if put_wall is not None else "n/a"
        zero_gamma = o.get("zero_gamma")
        zg_str = f"${zero_gamma:.2f}" if zero_gamma is not None else "n/a"
        total_gex = o.get("total_gex")
        gex_str = f"{total_gex:,.0f}" if total_gex is not None else "n/a"
        score = o.get("hedging_score")
        score_str = f"{score:+.4f}" if score is not None else "n/a"
        return (
            f"- 0DTE: spot {spot_str} | call wall {call_str} / put wall {put_str} "
            f"| zero gamma {zg_str}\n"
            f"- 0DTE: total GEX {gex_str} | hedging {score_str} "
            f"({o.get('hedging_direction') or 'N/A'}) | regime {o.get('regime') or 'N/A'}\n"
            "- 0DTE weighting: lean 0DTE ~60/40 over broader-DTE structure"
        )

    @staticmethod
    def _format_decision_relevance(context: dict, *, root_symbol: str | None = None) -> str:
        """Build a ``<decision_relevance>`` block highlighting the top-1 actionable item.

        Picks the single most decision-relevant piece of data across:
        key levels, regime shifts, alerts, calendar events, and data gaps.

        ``root_symbol`` parameterizes the product-specific macro-sensitivity note
        (council #13). The instance callers pass ``self._spec.root_symbol`` (GC ⇒
        "high GC sensitivity", byte-identical); it stays a keyword with a ``None``
        default so the direct/unbound callers (tests) still work — those contexts
        carry no calendar event, so the note is never reached.
        """
        items: list[tuple[int, str]] = []  # (priority, text)

        # 0. Armed SQUEEZE watch (priority 1; added FIRST so a stable sort keeps it
        # ahead of the SVI regime-shift tie). archetype-D standing setup state.
        bias = context.get("bias", {})
        squeeze_watch = bias.get("squeeze_watch", "NONE")
        if squeeze_watch in ("LONG", "SHORT"):
            minutes = bias.get("squeeze_watch_armed_minutes", 0)
            items.append((
                1,
                f"SQUEEZE_WATCH armed {squeeze_watch} ({minutes} min) "
                "— evaluate archetype D explicitly"
            ))

        # 1. SVI regime shift (highest priority if TRENDING_*)
        svi = context.get("svi", {})
        flow_regime = svi.get("flow_regime", "")
        if flow_regime.startswith("TRENDING_"):
            pressure = svi.get("signed_pressure_short", 0)
            items.append((
                1,
                f"SVI flow_regime = {flow_regime} "
                f"(signed_pressure_short={pressure:+.3f})"
            ))

        # 2. BROKEN absorption at key level (book verdict, not event outcome)
        abs_at = context.get("absorption_at_levels", [])
        for a in abs_at[:3]:
            if a.get("level_outcome") == "BROKEN":
                items.append((
                    2,
                    f"BROKEN absorption at {a.get('level_price_zone', 0):.2f} "
                    f"({a.get('level_role', '?')}) — regime-shift signal"
                ))
                break

        # 2b. Recent sweep (aggressive directional flow)
        sweeps = context.get("absorption_sweeps", [])
        if sweeps:
            latest = sweeps[-1]
            items.append((
                2,
                f"Sweep ({latest.get('detection_method', '?')}) at "
                f"{latest.get('price_level', 0):.2f} "
                f"({latest.get('side', '?')} {latest.get('volume', 0)}x) "
                "— aggressive directional flow; cross-ref with key levels"
            ))

        # 3. Calendar event within 60 min
        calendar = context.get("calendar", [])
        if calendar:
            nearest = calendar[0]
            mins = nearest.get("minutes_until", 999)
            if mins <= 60:
                items.append((
                    3,
                    f"{nearest.get('event_name', '?')} in {mins} min — "
                    f"high {root_symbol or 'market'} sensitivity"
                ))

        # 4. Key heatmap level at tightest proximity
        heatmap_levels = context.get("heatmap_key_levels", [])
        if heatmap_levels:
            nearest_lv = min(heatmap_levels, key=lambda lv: lv.get("distance_ticks", 9999))
            dist = nearest_lv.get("distance_ticks", "?")
            if isinstance(dist, (int, float)) and dist <= 20:
                items.append((
                    4,
                    f"Price {dist}t from {nearest_lv.get('role', '?')} "
                    f"at {nearest_lv.get('price_zone', 0):.2f} "
                    f"(persist:{nearest_lv.get('persistence_pct', 0):.0%})"
                ))

        # 4b. Fresh large-trade alert (single print >= threshold)
        large_trades = context.get("large_trades", {})
        recent_alerts = large_trades.get("recent_alerts", [])
        last_age = large_trades.get("last_alert_age_seconds")
        if recent_alerts and isinstance(last_age, (int, float)) and last_age <= 1800:
            last_alert = recent_alerts[-1]
            items.append((
                4,
                f"Large trade alert {int(last_age)}s ago: "
                f"{last_alert.get('side', '?')} {last_alert.get('trade_volume', 0)}x @ "
                f"{last_alert.get('price', 0):.2f} "
                f"(threshold {large_trades.get('threshold_contracts', 0)}) "
                "— single-print execution evidence; require confluence"
            ))
        recent_followthroughs = large_trades.get("recent_followthroughs", [])
        if recent_followthroughs:
            followthrough = recent_followthroughs[-1]
            items.append((
                3,
                f"Large trade follow-through: {followthrough.get('stage', '?')} "
                f"{followthrough.get('side', '?')} "
                f"{followthrough.get('volume_total', 0)}x > "
                f"{followthrough.get('threshold', 0)}x "
                "— sustained same-side execution (cumulative volume threshold crossed)"
            ))

        # 5. Data gap / staleness
        meta = context.get("_freshness_meta", {})
        svi_meta = meta.get("svi", {})
        opts_meta = meta.get("options", {})
        if svi_meta.get("warmup") == "incomplete":
            items.append((
                5,
                f"SVI warming up ({svi_meta.get('buckets_completed', 0)}/20 buckets) "
                f"— persistence metrics unreliable"
            ))
        elif opts_meta.get("freshness") == "stale":
            items.append((
                5,
                f"Options chain stale ({opts_meta.get('data_age_seconds', 0)}s) "
                f"— GEX/walls may have shifted"
            ))

        if not items:
            return "<decision_relevance>No standout item — assess holistically</decision_relevance>"

        items.sort(key=lambda x: x[0])
        return f"<decision_relevance>{items[0][1]}</decision_relevance>"

    @staticmethod
    def _format_macro_directive(macro_brief: str) -> str:
        """Render the structured ``<macro_directive>`` the micro model gates on.

        The brief carries a machine-readable ``<brief_directive>`` block
        (Contract 1). This delegates to ``bias_tracker.parse_brief_directive``
        — it does NOT keyword-guess. When the brief has no directive block or
        the block is malformed, the directive is rendered with
        ``bias=NEUTRAL conviction=WAIT malformed="true"`` so GATE 1 reads
        alignment as unproven.
        """
        from ..signals import bias_tracker

        parsed = bias_tracker.parse_brief_directive(macro_brief)

        if parsed is None or parsed.malformed:
            return (
                '<macro_directive malformed="true">\n'
                "  bias: NEUTRAL\n"
                "  conviction: WAIT\n"
                "  primary_p: 0.00\n"
                "  regime: unknown\n"
                "  dimensions_aligned: 0\n"
                "</macro_directive>"
            )

        bias = parsed.bias or "NEUTRAL"
        conviction = parsed.conviction or "WAIT"
        regime = parsed.regime or "unknown"
        primary_p = f"{parsed.primary_p:.2f}" if parsed.primary_p is not None else "0.00"
        dims = parsed.dimensions_aligned if parsed.dimensions_aligned is not None else 0

        return (
            "<macro_directive>\n"
            f"  bias: {bias}\n"
            f"  conviction: {conviction}\n"
            f"  primary_p: {primary_p}\n"
            f"  regime: {regime}\n"
            f"  dimensions_aligned: {dims}\n"
            "</macro_directive>"
        )

    @staticmethod
    def _format_bias_status(bias_status) -> str:
        """Render a ``bias_tracker.BiasStatus`` as the ``<bias_status>`` block.

        Shape: ``<bias_status squeeze_watch="..." armed_minutes="N">STATUS[:NEW_BIAS]
        — fired_trigger: <token-or-none></bias_status>``. The squeeze attributes
        surface the standing archetype-D watch (Phase D/E). Returns an empty string
        when ``bias_status`` is None so the prompt falls back to the directive +
        brief (the skill handles the absent case).
        """
        if bias_status is None:
            return ""
        status = getattr(bias_status, "status", None) or "INVALIDATED_AMBIGUOUS"
        new_bias = getattr(bias_status, "new_bias", None)
        fired = getattr(bias_status, "fired_trigger", None) or "none"
        squeeze_watch = getattr(bias_status, "squeeze_watch", None) or "NONE"
        armed_minutes = getattr(bias_status, "squeeze_watch_armed_minutes", 0) or 0
        status_token = f"{status}:{new_bias}" if new_bias else status
        return (
            f'<bias_status squeeze_watch="{squeeze_watch}" '
            f'armed_minutes="{armed_minutes}">{status_token} '
            f"— fired_trigger: {fired}</bias_status>\n\n"
        )

    @staticmethod
    def _format_active_position(active_signal: dict | None) -> str:
        """Render the ``<active_position>`` FACT block for reversal surfacing (P5).

        FACTS ONLY — ``side`` / ``entry`` / ``stop`` / ``targets_hit="k/n"`` /
        ``next_target`` describe the LIVE position (its last target not yet hit).
        The reversal-bar JUDGMENT lives permanently in ``trader_expert.md``
        (``## Reversal Against an Active Position``, the Decision-7 promotion), so
        this block states the fact and points the skill at that discipline rather
        than duplicating it (CODE owns facts, PROMPT owns judgment). Returns ``""``
        when there is no active position so the prompt is BYTE-IDENTICAL to today.
        A populated block ends with a blank line so ``<macro_brief>`` stays
        separated. Never raises — malformed price fields render ``n/a``.
        """
        if not active_signal:
            return ""

        def _fmt(value) -> str:
            return f"{value:g}" if isinstance(value, (int, float)) else "n/a"

        side = str(active_signal.get("signal_type") or "UNKNOWN")
        targets = active_signal.get("targets") or []
        total = len(targets)
        hit = sum(1 for t in targets if isinstance(t, dict) and t.get("hit"))
        next_tp = next(
            (t for t in targets if isinstance(t, dict) and not t.get("hit")), None
        )
        if next_tp is not None:
            next_desc = f"{next_tp.get('label') or 'T?'}@{_fmt(next_tp.get('price'))}"
        else:
            next_desc = "none"
        return (
            f'<active_position side="{side}" '
            f'entry="{_fmt(active_signal.get("entry_price"))}" '
            f'stop="{_fmt(active_signal.get("stop_loss"))}" '
            f'targets_hit="{hit}/{total}" next_target="{next_desc}">\n'
            f"A {side} position is LIVE (last target not yet hit). An OPPOSING setup here is\n"
            f"DECISION SUPPORT, not an auto-exit: surface it ONLY if it clears the REVERSAL\n"
            f'BAR per your "## Reversal Against an Active Position" discipline — a confirmed\n'
            f"structural rejection / flow reversal AGAINST the {side} plus a named tight-\n"
            f"invalidation anchor; a soft single confirmer opposing a live position is a WAIT.\n"
            f"The reversal stop is that REVERSAL BAR, not this position's stop. Never auto-\n"
            f"close, never hard-block — the trader decides.\n"
            f"</active_position>\n\n"
        )

    def _extract_uoa_interpretation(self, skill_content: str) -> str:
        """Extract key UOA interpretation guidance from options_flow skill.

        Pulls the most actionable sections for inline prompt use.
        """
        lines = []

        # Extract signal classification tables and integration rules
        in_relevant_section = False
        section_count = 0

        for line in skill_content.split("\n"):
            # Start capturing at key sections
            if "### BULLISH Flow Patterns" in line:
                in_relevant_section = True
                lines.append("**UOA Signal Classification:**")
            elif "### When UOA Aligns" in line:
                in_relevant_section = True
                section_count += 1
                if section_count > 1:
                    lines.append("")
                lines.append("**Integration with Microstructure:**")
            elif "## Principles" in line:
                in_relevant_section = True
                lines.append("")
                lines.append("**Flow Reading Principles:**")
            # Stop at next major section
            elif line.startswith("## ") and in_relevant_section:
                in_relevant_section = False
            # Capture content
            elif in_relevant_section:
                # Skip empty lines at start, include tables and key points
                if line.strip() or lines:
                    lines.append(line)

        # Fallback to concise summary if extraction fails
        if len(lines) < 5:
            return """**UOA Interpretation:**
- Call buying / put selling = BULLISH flow
- Put buying / call selling = BEARISH flow  
- Fills at ask = aggressive buying (urgency)
- HIGH/EXTREME severity = institutional-sized activity ($100K+ premium)
- OTM accumulation = speculative positioning, not hedging
- Premium talks: $500K+ blocks are high-conviction signals
- Flow can be early — informed positioning often precedes moves by 1-5 days
"""

        return "\n".join(lines)

    def _default_macro_system(self) -> str:
        return f"""You are a senior macro-level {self._spec.prose.noun} market analyst.
You assess market regime, context, positioning, and directional bias by
interpreting order flow, options structure, and liquidity dynamics as
emergent properties of a complex adaptive system. Your output feeds a
downstream signal generation model. Be structured and precise."""

    def _default_trader_system(self) -> str:
        return f"""You are a precision {self._spec.prose.noun} signal generator.
You receive a macro brief from an upstream model and real-time microstructure
data. You evaluate directional frameworks (OFI, absorption, SVI, liquidity
structure, dynamics, institutional flow, iceberg detection) to determine
whether a tradeable setup exists. Judge the durability of each piece of
evidence yourself from its raw window_seconds, window_fill_pct, recency, and
agreement across shorter and longer windows — a long or cumulative window the
fresher windows contradict is stale, not durable. You never force
trades — if the setup isn't there, you say NO SIGNAL."""
