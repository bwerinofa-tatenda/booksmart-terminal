"""Prod-byte-identical guard for the shadow-pipeline seams.

Constructing ``AIOrchestrator`` with NO new kwargs (the prod call) must leave
the new seams in their inert state: the repo binding is the prod module
functions, the external brief cache is off, and there is no brief source. If
any of these regress, the prod signal path would no longer be byte-identical
when ``AI_SIGNAL_SHADOW_ENABLED`` is off.
"""

from __future__ import annotations

from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.core.event_bus import EventBus
from booksmart.signals import attempts as signal_attempts
from booksmart.signals import repository as signal_repository


class _StubContextEngine:
    async def build_context(self, instrument: str) -> dict:
        return {"instrument": instrument}


class _StubPromptBuilder:
    def build_signal_prompt(self, context, macro_brief="", uoa_context="", bias_status=None):
        return "s", "u"

    def build_brief_prompt(self, context, uoa_summary_text=None, **kwargs):
        return "s", "u"


class _ScriptedProvider:
    name = "deepseek"

    def is_available(self) -> bool:
        return True

    async def generate(self, system_prompt, user_prompt, *, model="", **kwargs) -> AIResponse:
        return AIResponse(text="", provider="deepseek", model=model, total_tokens=0, latency_ms=0.0)


def _prod_orchestrator() -> AIOrchestrator:
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _ScriptedProvider())
    # The exact prod-shape construction: positional core args + the keyword args
    # main.py passes, with NONE of the new shadow kwargs.
    return AIOrchestrator(
        providers,
        _StubContextEngine(),
        _StubPromptBuilder(),
        EventBus(),
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
    )


def test_default_repo_binding_is_prod_modules():
    o = _prod_orchestrator()
    assert o._repo.count_signals_for_session is signal_repository.count_signals_for_session
    assert o._repo.record_attempt is signal_attempts.record_attempt
    assert o._repo.update_signal_payload is signal_repository.update_signal_payload
    assert o._repo.load_active_signals is signal_repository.load_active_signals
    assert o._repo.load_latest_signal is signal_repository.get_latest_signal


def test_external_brief_cache_off_by_default():
    o = _prod_orchestrator()
    assert o._external_brief_cache is False
    assert o._brief_source is None


def test_specialist_seams_inert_on_prod_construction():
    """The prod ctor (no specialist_runtime) leaves every specialist seam inert.

    THE KEY SAFETY INVARIANT: with no specialist_runtime, no shadow brief cache,
    and no pending lineage, the specialist shadow path is never entered and the
    prod signal/brief calls never pass a panel ⇒ byte-identical.
    """
    o = _prod_orchestrator()
    assert o._specialist_runtime is None
    assert o._latest_shadow_canonical_brief is None
    assert o._pending_signal_lineage is None


def test_generate_specialist_shadow_cycle_is_noop_without_runtime():
    """With no specialist_runtime, the shadow-cycle entry point returns None and
    never touches prod's canonical cache."""
    import asyncio

    o = _prod_orchestrator()
    result = asyncio.run(o.generate_specialist_shadow_cycle("GCM6"))
    assert result is None
    assert o._latest_canonical_brief is None
    assert o._latest_shadow_canonical_brief is None


def test_prompt_builders_byte_identical_without_specialist_panel():
    """The prod prompt-build call (no specialist_panel) is byte-identical.

    The orchestrator never passes ``specialist_panel`` on the prod path, so the
    real PromptBuilder's default-arg render must equal the explicit-empty render
    AND must contain no panel / evidence-only relabel. This is the FORK-3
    prod-byte-identical invariant at the prompt seam.
    """
    from booksmart.ai.prompt_builder import PromptBuilder

    pb = PromptBuilder()
    ctx = {
        "_freshness_meta": {},
        "instrument": "GCM6",
        "delta": {"session_cvd": 0, "timeframes": {
            "5m": {"delta": 200, "returns_points": 6.0, "window_fill_pct": 0.9}}},
    }

    # build_brief_prompt: default (prod) == explicit empty, and no panel artefacts.
    s_def, u_def = pb.build_brief_prompt(ctx)
    s_empty, u_empty = pb.build_brief_prompt(ctx, specialist_panel="")
    assert (s_def, u_def) == (s_empty, u_empty)
    assert "<specialist_panel" not in u_def
    assert "<evidence_only" not in u_def

    # build_signal_prompt: default (prod) == explicit empty, and no panel artefacts.
    ss_def, su_def = pb.build_signal_prompt(ctx, macro_brief="Macro.")
    ss_empty, su_empty = pb.build_signal_prompt(ctx, macro_brief="Macro.", specialist_panel="")
    assert (ss_def, su_def) == (ss_empty, su_empty)
    assert "<specialist_panel" not in su_def
    assert "<evidence_only" not in su_def


# ── Golden byte-identity (#6): pinned SHA-256 of representative full-context prompts
# Captured from the empty-panel (prod) render. Unlike the same-run default-vs-empty
# comparison above (which only proves the two paths agree WITH EACH OTHER), these
# pinned hashes anchor the ACTUAL prompt bytes: any future change that perturbs the
# empty-panel brief/signal prompt body trips the golden assertion. The hashes are of
# a production-SHAPED context (every votable section populated, deterministic). If a
# DELIBERATE prompt change lands, regenerate these from the empty-panel render.


def _golden_ctx() -> dict:
    """A deterministic, production-shaped context with EVERY conditional section
    populated — the votable dimensions AND the branches the original golden ctx
    omitted (absorption / absorption_sweeps, the options snapshot + 0DTE sub-view,
    the calendar, and the liquidity branches: targets, dynamics, regime, removed
    levels, COB blocks, level-reaction, absorption-at-levels). This exercises the
    FULL empty-panel prompt body, not a sparse subset, so the pinned hashes anchor
    the whole prod render surface. The delta section also carries the PRICE-REGIME
    render surface (a 30m full row tagged with ``price_regime`` plus a 12h
    returns-only window) so the displacement-axis stack line + returns-only JSON
    filtering are anchored too.
    """
    return {
        "_freshness_meta": {
            "delta": {"freshness": "live", "coverage_complete": True},
            "svi": {"freshness": "live", "warmup": "complete", "coverage_complete": True},
            "absorption": {"freshness": "live"},
            "absorption_sweeps": {"freshness": "live"},
            "large_trades": {"freshness": "live"},
            "options": {"freshness": "live", "data_age_seconds": 12},
            "hedging_pressure": {"freshness": "live"},
        },
        "instrument": "GCM6",
        "session": "NEW_YORK",
        "timestamp": "2026-06-19T14:00:00+00:00",
        "svi": {"flow_regime": "TRENDING_LONG", "lead_corr_k": 0.4,
                "buckets_completed": 30, "bucket_duration_seconds": 45,
                "signed_pressure_ema": 0.31, "persistence_lag_k": [0.4, 0.3, 0.2]},
        "delta": {"session_cvd": 1200, "last_price": 2350.5, "timeframes": {
            "5m": {"delta": 5000, "returns_points": 3.0, "window_fill_pct": 0.9},
            "30m": {"delta": 9000, "returns_points": 24.0, "returns_pct": 1.02,
                    "window_fill_pct": 1.0, "window_seconds": 1800,
                    "price_regime": "DRIFT_UP"},
            "12h": {"returns_points": 95.0, "returns_pct": 4.1,
                    "window_seconds": 43200, "price_regime": "TRENDING_UP"}}},
        "heatmap_key_levels": [{"price_zone": 2351.0, "role": "resistance"}],
        "heatmap_targets": [{"price_zone": 2355.0, "role": "resistance"}],
        "heatmap_targets_ranked": [{"price_zone": 2355.0, "role": "resistance", "tier": "A",
                                    "sources": ["resting"]}],
        "heatmap_dynamics": {
            "active_stacking": [{"price": 2351.0, "side": "ASK", "delta": 200,
                                 "at_key_level": True, "implication": "DEFEND",
                                 "size_bucket": "LARGE", "order_count": 4,
                                 "volume_before": 100, "volume_after": 300}],
            "active_pulling": [],
            "resting_depth_ratio": 1.1,
            "near_resting_depth_ratio": 0.95,
        },
        "heatmap_regime": {"regime": "UPTREND", "regime_confidence": 0.7},
        "heatmap_removed_levels": [{"price_zone": 2349.0, "pulled": True}],
        "cob_blocks": [{"price": 2350.5, "size": 400, "side": "BUY", "age_s": 12.0}],
        "level_reaction": {"tracked": [
            {"price": 2351.0, "role": "resistance", "tier": "A", "state": "S1_REJECTION",
             "confidence": 0.6, "test_count": 2}],
            "last_confirmation": {"scenario": "VALUE_REJECT_CONFIRMED", "price": 2352.0,
                                  "role": "resistance", "tier": "C", "confidence": 0.6,
                                  "flow_regime": "TRENDING_LONG"}},
        "volume_profile": {"developing_poc": 2350.0, "poc": 2350.0,
                           "developing_value_area_low": 2348.0,
                           "developing_value_area_high": 2352.0},
        "large_trades": {"recent_alerts": [
            {"price": 2350.0, "trade_volume": 120, "side": "BUY"}],
            "threshold_contracts": 50, "last_alert_age_seconds": 30.0},
        "absorption": [{"side": "BUY", "price_zone": 2350.0, "displacement_ticks": 1,
                        "refill_ratio": 0.8}],
        "absorption_sweeps": [{"detection_method": "IMPACT", "price_zone": 2351.0,
                               "displacement_ticks": 3, "side": "SELL"}],
        "absorption_at_levels": [{"level_price_zone": 2351.0, "level_outcome": "HELD",
                                  "defender_type": "SELLER"}],
        "options": {"total_gex": -5.0e7, "gross_gex": 8.0e7, "call_wall_strike": 2360.0,
                    "call_wall_gex": 3.0e7, "put_wall_strike": 2340.0,
                    "put_wall_gex": -2.0e7, "zero_gamma": 2352.0, "pc_ratio": 0.9,
                    "total_call_volume": 1200, "total_put_volume": 1080,
                    "spot_price": 2350.5, "oi_coverage": 0.85, "gex_basis": "oi"},
        "options_0dte": {"call_wall_strike": 2360.0, "put_wall_strike": 2345.0,
                         "regime": "MOMENTUM", "total_gex": -2.0e7},
        "hedging_pressure": {"score": 0.12, "direction": "LONG", "regime": "positive_gamma",
                             "regime_intensity": 0.6, "gex_regime_score": 0.1,
                             "wall_gravity": 0.02, "zero_gamma_score": 0.0,
                             "pc_trend_score": 0.0, "narrative": "dealers long gamma",
                             "call_wall_strike": 2360.0},
        "calendar": [{"event": "CPI", "impact": "high", "minutes_until": 25,
                      "forecast": "3.2%"}],
    }


# Regenerated 2026-07-02 (go-live prompt batch): BRIEF_SYS moved — market_macro.md
# gained squeeze_watch lines in all exemplars + a squeeze_watch_armed exemplar +
# self-audit (h) (C1), the corrected 21:00/22:00 UTC session-reset doctrine (C2),
# the VALUE_REJECT detector-fact availability clause (A3), and the 1b price-regime
# displacement doctrine (DP1). SIGNAL_SYS moved — trader_expert.md's EMERGING text
# now cites SVI-ABSORBING only (flow-analyst removed), gained the panel-age
# tempering bullet (F3), and carries the corrected session-reset line (C2).
# BRIEF_USR / SIGNAL_USR unchanged by the 07-02 pass: every new user-prompt surface
# in that pass (<detectors …>, <panel_age …>, generated_at) is flag-gated or
# panel-path-only and never renders in the empty-panel dark prompts. Prior
# provenance: P3/P4/P5/Phase-A regen 2026-07-01 (EMERGING skill text, reversal
# section, price-regime 1b, VALUE_REJECT grammar + flow_regime renders).
# Regenerated 2026-07-09 (killzone removal): the delta state's session accumulator
# is now keyed/rendered as ``session_cvd`` — the unconditional "- Session CVD: N"
# line (formerly "- Killzone CVD: N") changed BRIEF_USR/SIGNAL_USR bytes; SYS
# hashes are untouched.
# Re-pinned 2026-07-10 (WP0, symbol-agnostic branch — OD-4 / §2.5 stage 1): the
# buysell removal dropped the program-detections surface from the empty-panel
# user prompts (BRIEF_USR + SIGNAL_USR moved), and the on-branch trader_expert.md
# scrub — embedded verbatim into the micro system prompt — moved SIGNAL_SYS.
# BRIEF_SYS is UNCHANGED (market_macro.md is not scrubbed until WP4). These four
# constants now pin the CURRENT post-buysell + already-scrubbed-trader_expert
# output; the 3 corresponding node-ids were stripped from tasks/baseline-tests.txt
# in the SAME commit (they are must-pass from here). Any further BRIEF_SYS/
# SIGNAL_SYS movement before WP4 = stop-on-contradiction.
# Re-pinned 2026-07-10 (WP4, OD-3 scrub commit — §2.5 stage 2): the market_macro.md
# Buy/Sell-Program scrub (flow trio→duo, PROGRAM grammar/doctrine removed, flow
# weighting re-normalised) is embedded verbatim into the brief SYSTEM prompt, so
# BRIEF_SYS moved. SIGNAL_SYS is UNCHANGED (trader_expert.md was already scrubbed
# on-branch and is untouched by WP4's scrub); BRIEF_USR / SIGNAL_USR are UNCHANGED
# (the scrub only touched the macro skill body, not any user-prompt surface). Only
# BRIEF_SYS is re-pinned here. Any BRIEF_USR / SIGNAL_SYS / SIGNAL_USR movement in
# this commit = stop-on-contradiction.
# Re-pinned 2026-07-25 (SVI volume-clock recalibration, bug register M1/S32): the
# code-owned staleness ceiling moved 600s -> 1800s and gained an update-age arm,
# so the doctrine embedded verbatim in the skill bodies had to move with it or
# the LLM leg would fight the mech leg. market_macro.md (conviction tier + BLIND
# SPOT list) moved BRIEF_SYS; trader_expert.md (recency bullet + the freshness/
# staleness rule, which is the micro SIGNAL system prompt) moved SIGNAL_SYS.
# BOTH USR hashes are UNCHANGED and deliberately NOT re-pinned — only skill
# BODIES were edited, no user-prompt surface — and that asymmetry is the check
# that this commit did what it claims. Any BRIEF_USR / SIGNAL_USR movement here
# = stop-on-contradiction.
# Re-pinned 2026-08-13 (A4 follow-through — the prose half). ALL FOUR move, and
# each for its own reason, which is the check that this commit did what it claims:
#   * BOTH SYS hashes — market_macro.md and trader_expert.md are embedded verbatim
#     into the brief / signal system prompts, and both taught a SIX-dimension
#     ledger with a standalone ABSORPTION-AT-LEVEL the code has never had plus a
#     VOLUME-PROFILE row A4 removed. They now teach the four the tally counts.
#   * BOTH USR hashes — the no-panel `<dimensions>` legend renders into the
#     empty-panel user prompt, and it is now generated from the same
#     `ai.dimension_ledger.DIMENSION_ROWS` as the panel's legend rather than from
#     its own drifted copy.
# A SYS-only or USR-only move here would mean half the change did not land.
# Re-pinned 2026-08-13 (F16 task C — the stack/pull doctrine). ONLY the two SYS
# hashes move, and that asymmetry is this commit's check:
#   * BOTH SYS hashes — market_macro.md and trader_expert.md are embedded verbatim
#     into the brief / signal system prompts, and both taught the four-way
#     side x dominant sign flip that F16 replaced. They now teach the five
#     marker_state readings, including the two that abstain (MAGNET_TARGET and
#     INTEREST_FADING carry NEUTRAL and score 0) and the inversion (ABSORPTION is
#     the opposite sign to PULL_UNFILLED at the same price).
#   * BOTH USR hashes UNCHANGED and deliberately NOT re-pinned. Only skill BODIES
#     were edited. `prompt_builder._state_token` does add a state token to the
#     marker lines, but it renders only where a marker carries a `marker_state`,
#     and the empty-panel dark prompt carries no markers at all. A USR move here
#     would mean the state token leaked into a surface it has no business in.
# Re-pinned again 2026-08-13, later the same day (T10 fallout). ONLY the two SYS
# hashes move, and that asymmetry is again this commit's check:
#   * BOTH SYS hashes. Two numeric gates on `signed_pressure_long` were measured
#     unreachable and replaced. `market_macro.md` gated its exhaustion archetype on
#     `|signed_pressure_long| > 0.35`, met by 0 of 27 TRENDING_* rows, where the
#     largest value ever seen on such a row is 0.073; it now keys "large in
#     magnitude" off the product's own `regime_pressure_threshold`.
#     `trader_expert.md` gated stale-vs-fresh divergence on `> 0.20`, met by 0 of
#     2,919 warm buckets; it now keys off live `|signed_pressure_short|` past
#     `neutral_threshold`, since sign disagreement alone runs 33% to 37%. The
#     ABSORBING worked example also quoted `signed_pressure_long +0.31`, roughly
#     6x the warm maximum, and now quotes a reachable `signed_pressure_short`
#     value on the field that gate actually reads. Both files additionally state
#     that short and long differ in LOOKBACK, not in side, which neither said.
#   * BOTH USR hashes UNCHANGED and deliberately NOT re-pinned. Only skill BODIES
#     were edited, and no builder code moved. A USR move here would mean an edit
#     meant for the system prompt reached the user prompt.
# Re-pinned a third time 2026-08-13, and this one is the MIRROR of the pin above
# it, which is the whole check. Only the two USR hashes move now:
#   * BOTH USR hashes. `prompt_builder` renders the SVI pressure line, and it now
#     reads "Signed pressure (short and long are LOOKBACKS, not sides)". The
#     operator read `signed_pressure_short` as sell-side pressure, which is the
#     natural reading of the name, and nothing in the rendered panel said
#     otherwise. This line renders even on the empty panel, because the fields
#     default to 0 rather than being omitted, so the dark prompt moves too.
#   * BOTH SYS hashes UNCHANGED and deliberately NOT re-pinned. No skill body was
#     touched by this edit. A SYS move here would mean a builder change leaked
#     into the embedded skills.
# Re-pinned 2026-08-13 (f16 five-state doctrine withdrawn from the live prompt):
#   * skills/ is a bind mount and _load_skill runs per prompt build, so d98be62
#     reached the live model with no deploy, while src/ still runs the four-way
#     sign flip it needs an image rebuild to replace. Measured in all three
#     containers that day: zero files under /app/src/booksmart/indicators/
#     liquidity/ mention marker_state, against seven under /app/skills/ naming
#     MAGNET_TARGET. The six product skill bodies are reverted to the deployed
#     doctrine until the rebuild ships; market_macro.md moved BRIEF_SYS and
#     trader_expert.md moved SIGNAL_SYS.
#   * The three later commits on these files are PRESERVED, not reverted. d98be62
#     was excised by a three-way reverse apply and the one conflict, the ABSORBING
#     worked example, was resolved to keep d7e6215's signed_pressure_short +0.11
#     while dropping d98be62's DEFENDED_LEVEL. Verified by hash: the working tree
#     against d98be62^ is byte-identical to the three later commits combined.
#   * BOTH USR hashes UNCHANGED and deliberately NOT re-pinned. Only skill BODIES
#     were reverted and no builder code moved, so `_state_token` still renders
#     wherever a marker carries a `marker_state`; it simply never does on the
#     deployed emitter. A USR move here would mean the revert reached a
#     user-prompt surface.
# Re-pinned 2026-08-17 (F1: the flow-abstention doctrine reaches the model):
#   * SIGNAL_SYS only. The trader_expert collapse section taught the pre-F1 rule,
#     that a present NEUTRAL leg vetoes, against the exact panels 694dda7 flips,
#     and its "exhaustion is already filtered out for you" bullet told the model
#     not to perform a check nothing else performs. Replaced by the ruled prose in
#     docs/standaside-f1-skill-prose-draft.md, byte-identical across gc/es/nq.
#     The EMERGING section survives but now opens by saying the label is not
#     normally rendered, because under production flags a lone directional leg is
#     COHERENT before that branch can see it.
#   * BOTH USR hashes UNCHANGED and deliberately NOT re-pinned, and BRIEF_SYS too.
#     Only trader_expert.md moved, and it loads into the signal SYSTEM prompt. A
#     USR move here would mean a skill edit reached a user-prompt surface; a
#     BRIEF_SYS move would mean it reached market_macro.md.
#   * This edit ships WITH the image rebuild, not ahead of it. skills/ is a bind
#     mount and _load_skill runs per prompt build, so the text is live the instant
#     it is written; the 08-13 note above this one is the record of what happens
#     when those two get out of order.
# Re-pinned 2026-08-18 (D272, council major 4: the profile's own grid reaches the
# model). BOTH SYS hashes move and BOTH USR hashes must not, which is this
# commit's check:
#   * BOTH SYS hashes. market_macro.md:40 and trader_expert.md:49 each told the
#     model that the volume profile and book-liquidity bin the same traded volume
#     on ONE shared grid, and each printed the heatmap's cluster width as the
#     profile's. D268 gave the profile its own finer width (GC 20 -> 10 ticks, ES
#     16 -> 4, NQ 60 -> 20) and moved no prose with it. Both clauses now name both
#     widths and say that the overlap is read off PROXIMITY, since an exact price
#     match is no longer what happens when a value level meets a book level. The
#     doctrine underneath is unchanged and deliberately so: the profile does not
#     vote, and a coinciding level is one piece of evidence wearing two hats.
#   * BOTH USR hashes UNCHANGED and deliberately NOT re-pinned. The only builder
#     change is the three `vp_grid` values in `_SPECIALIST_PROSE_TOKENS`, which
#     substitute into skills/specialists/volume_profile.md and reach the
#     SPECIALIST prompts alone. A USR move here would mean a specialist token
#     leaked into the brief or signal user prompt, which is what
#     tests/ai/test_skill_vp_grid_prose.py exists to pin from the other side.
#   * This edit ships WITH the image rebuild, not ahead of it. `vp_grid` was
#     redefined to carry both widths rather than a second token being added, so
#     nothing new reaches the skills mount that the deployed image cannot fill;
#     the 08-13 note above is the record of what the other ordering costs.
# Re-pinned 2026-08-20 (F14, D312: the MBO bullet becomes CONDITIONAL rather than
# being deleted). SIGNAL_SYS alone moves:
#   * SIGNAL_SYS only. trader_expert.md told the model that "MBO action counts on
#     stack/pull events describe raw order-book activity in the comparison
#     window". F14 removes the render that fed it, and b9cba68 had already made
#     the description wrong by counting level changes rather than MBO events. The
#     bullet now opens "If any MBO action or event count appears", and the
#     parenthetical caveat is preserved word for word. Byte-identical across
#     gc/es/nq.
#   * BOTH USR hashes UNCHANGED and BRIEF_SYS too, and this time they were hashed
#     BY HAND rather than inferred from a green run. The failing SYS assert
#     short-circuits the USR assert on the line below it, so a moved USR would
#     have been invisible in the same failure. A USR move here would mean a skill
#     edit reached a user-prompt surface; a BRIEF_SYS move would mean it reached
#     market_macro.md.
#   * This edit does NOT ship with the image rebuild, which departs from the three
#     notes above it, and the departure is the point rather than an oversight.
#     The deploy is a cron one-shot at 07:11Z with nobody standing in the window,
#     so an edit held for that window is an edit nobody makes. Deleting the bullet
#     outright was the first attempt and it failed in the direction the 08-13 note
#     names: the DEPLOYED builder renders "- MBO events (last interval)" at
#     prompt_builder.py:1671-1675 under `if mbo_counts:`, and the dict that guard
#     reads always carries three keys, so it is truthy at zero and the line
#     renders unconditionally. Deleting the bullet would have stripped the caveat
#     off a line the model still sees. A CONDITIONAL bullet is true under both
#     images, so it needs no ordering at all.
# Re-pinned 2026-08-21 (the phase-0 gate's one OUT-OF-SCOPE finding, which both
# council legs flagged and neither fixed: trader_expert.md:292 on defender_type).
# SIGNAL_SYS alone moves:
#   * SIGNAL_SYS only. The bullet told the model that defender_type is "live only
#     while the MBO event stream feeds the book, unreliable on the MBP-snapshot
#     fallback". ca993d8 (2026-08-12) made MBP the SOLE writer of the level view,
#     so there is no MBO event stream feeding the book and the "live" branch names
#     a state that cannot occur. heatmap.py:567-570 says so in the source, and
#     :643-652 shows the arithmetic: defender_type is thresholded on vol_per_order
#     over book.{bid,ask}_order_counts, which are synthetic at one order per
#     populated price level. The bullet now states the permanent fact instead of a
#     condition, and the tape-proxy fallback it points at is preserved word for
#     word. Byte-identical across gc/es/nq.
#   * THE OTHER THREE HASHES WERE COMPUTED BY HAND, not inferred from a green run,
#     for the reason the 08-20 note above records: the failing SYS assert
#     short-circuits the USR assert on the next line, so a moved USR hides inside
#     the same failure. Measured: BRIEF_SYS, BRIEF_USR and SIGNAL_USR all same.
#   * This edit needs NO deploy window, which is what separates it from the two
#     notes above. Both of those turned on a fact that flips at the rebuild, so
#     they had to be sequenced against it. This one is false on the DEPLOYED image
#     too: ca993d8 predates the running build (2026-08-20T12:25:12Z) by eight
#     days, so the bullet is wrong on both sides of 0.13 and correct on both sides
#     after. _load_skill re-reads the file per prompt build with no cache
#     (prompt_builder.py:342, called at :418 and :762), so it goes live on the
#     next build either way.
# Re-pinned 2026-08-22 (the F16 five-state doctrine RE-APPLIED to the product
# prompts, reverting 1ecdc01f). BOTH SYS hashes move, neither USR:
#   * This is the re-apply the withdrawal commits were written to trigger. On
#     2026-08-13 d98be626 taught the prompts the five marker states, and the same
#     day 1ecdc01f took them back out because the DEPLOYED image still ran the
#     four-way producer, so the prompts would have described a vocabulary the
#     model never saw in its input. Both withdrawal commits recorded the trigger
#     as "re-apply at deploy". The producer has since deployed: measured
#     2026-08-22, public.liquidity_dynamics carries all five states in the last
#     three days (MAGNET_TARGET 685, DEFENDED_LEVEL 660, INTEREST_FADING 517,
#     PULL_UNFILLED 335, ABSORPTION 329) with no NULLs in that window. So the
#     condition the withdrawal named is met and the text is true of the running
#     system.
#   * BRIEF_SYS moves because the doctrine lands in market_macro.md; SIGNAL_SYS
#     because it lands in trader_expert.md. Byte-identical across gc/es/nq.
#   * BOTH USR HASHES WERE COMPUTED BY HAND and are unchanged, for the reason the
#     08-20 and 08-21 notes above record: the failing SYS assert short-circuits
#     the USR assert on the next line, so a moved USR would hide inside the same
#     failure. Measured directly through the builder: BRIEF_USR and SIGNAL_USR
#     both hold. That is the expected result - doctrine belongs to the system
#     prompt, and a USR move would have meant the revert reached a render.
#   * This edit needs NO deploy window and is not sequenced against the rebuild.
#     skills/ is a live bind mount and _load_skill re-reads the file per prompt
#     build with no cache, so the text is live for every new prompt the moment
#     the write lands. It is safe in both directions BECAUSE the producer already
#     deployed: the running image emits the five states, so the doctrine is true
#     of the current build and of every build after it. That is exactly the fact
#     that was false on 08-13 and is what the withdrawal was waiting on.
# Re-pinned 2026-08-24 (LIQ.3: the target grid says what KIND of level each row
# is). BOTH USR hashes move, NEITHER SYS:
#   * BOTH USR. <liquidity_targets> printed a tier, a block and a placement but
#     never the row's source, while <key_levels> three sections up has always
#     rendered its own `src:` token. LIQ.3 admits far liquidity stacks into the
#     same grid as a second source, so an unlabelled row reads as a book level
#     whatever it actually is. The targets render now carries the same `src:`
#     form the key-levels section uses.
#   * THE FIXTURE MOVED WITH IT, and that half is the point rather than a
#     convenience. `_golden_ctx`'s ranked row carried no `sources` key, so the new
#     conditional rendered empty, all four hashes held on a green run, and the
#     gate could not see the change it exists to catch. This function's docstring
#     claims EVERY conditional section is populated, so the row now carries
#     `sources: ["resting"]` - what every production row carries, since
#     clustering.py:552 sets it on each resting level it builds. The row's OTHER
#     unpopulated conditionals (`tier_strong`, `confluence`, `place`) were thin
#     before this commit and are deliberately left alone.
#   * ALL FOUR HASHES WERE COMPUTED BY HAND, not inferred from a run, for the
#     reason the 08-20, 08-21 and 08-22 notes above record: a failing assert
#     short-circuits the one on the next line, so a moved hash hides inside its
#     neighbour's failure. Measured: BRIEF_SYS and SIGNAL_SYS both hold. That is
#     the expected result - this is builder code and reaches no skill, so a SYS
#     move would have meant the render leaked into market_macro.md or
#     trader_expert.md.
#   * This edit needs NO deploy window of its own. The render is builder code
#     rather than a skills/ payload, so it is inert until the rebuild in both
#     directions, and the token is emitted only for rows that already carry
#     `sources`, which every clustering-built row does on the DEPLOYED image. The
#     prompt therefore gains a label for something the running producer already
#     emits, never a vocabulary it cannot fill - which is the failure mode the
#     08-13 note above this one records.
_GOLDEN_BRIEF_SYS = "d316f7046063ebb3837a6f286a76e989d1a929ca15fbab6dabcbcda27fdd03c2"
_GOLDEN_BRIEF_USR = "0b127c42873350f613e8cfb265b4b155960f23439ea246068bb977c29c09f053"
_GOLDEN_SIGNAL_SYS = "e5b75f93aaf2dc40ddcba89cab2793354e779e2a789d3ceb66deaec874272707"
_GOLDEN_SIGNAL_USR = "a9a8a21a4be89fca2e53c46a036f5244cfdd1a55ddab98b8dc3c77af46cc54b2"


def _sha(text: str) -> str:
    import hashlib

    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def test_empty_panel_brief_prompt_matches_golden_hash():
    """The empty-panel (prod) brief prompt reproduces the pinned golden bytes.

    NOT literally pre-sprint: BRIEF_SYS/BRIEF_USR were DELIBERATELY regenerated for the
    P4/Decision-6 macro grammar (the VALUE_REJECT trigger in market_macro.md + the
    <level_reaction> flow_regime render). See the _GOLDEN_* header note for the full
    per-phase provenance; the flag-dark seams stay byte-stable against THAT pinned baseline.
    """
    from booksmart.ai.prompt_builder import PromptBuilder

    pb = PromptBuilder()
    ctx = _golden_ctx()
    # Both the default-arg and the explicit-empty render must hash to the golden.
    for s, u in (pb.build_brief_prompt(ctx), pb.build_brief_prompt(ctx, specialist_panel="")):
        assert _sha(s) == _GOLDEN_BRIEF_SYS
        assert _sha(u) == _GOLDEN_BRIEF_USR


def test_empty_panel_signal_prompt_matches_golden_hash():
    """The empty-panel (prod) signal prompt reproduces the pinned golden bytes.

    NOT literally pre-sprint: SIGNAL_SYS was DELIBERATELY regenerated as Phase A /
    P4 / P5 / P3 JUDGMENT was PROMOTED into skills/trader_expert.md (loaded
    unconditionally into the micro system prompt — Decision 7, prod DOWN this sprint),
    and SIGNAL_USR carries the P4 flow_regime + Phase-A price-regime <delta> renders.
    See the _GOLDEN_* header note for the full per-phase provenance; the flag-dark seams
    stay byte-stable against THAT pinned baseline, not against pre-sprint bytes.
    """
    from booksmart.ai.prompt_builder import PromptBuilder

    pb = PromptBuilder()
    ctx = _golden_ctx()
    for s, u in (
        pb.build_signal_prompt(ctx, macro_brief="Macro brief text."),
        pb.build_signal_prompt(ctx, macro_brief="Macro brief text.", specialist_panel=""),
    ):
        assert _sha(s) == _GOLDEN_SIGNAL_SYS
        assert _sha(u) == _GOLDEN_SIGNAL_USR


class _RecordingPromptBuilder:
    """Captures the kwargs the orchestrator actually passes to the prompt builders.

    ``build_signal_prompt`` mirrors the FULL production signature (explicit
    ``specialist_panel=""`` keyword-only, no catch-all ``**kwargs``) so an unexpected
    kwarg leaked onto the prod signal path raises a ``TypeError`` at the call seam —
    a hard contract, not a silently-captured extra. The brief recorder keeps
    ``**kwargs`` so the existing "no specialist_panel kwarg" assertion can inspect the
    full captured set.
    """

    def __init__(self) -> None:
        self.brief_kwargs: dict | None = None
        self.signal_specialist_panel: str | None = None

    def build_brief_prompt(self, context, uoa_summary_text=None, **kwargs):
        self.brief_kwargs = kwargs
        return "s", "u"

    def build_signal_prompt(self, context, macro_brief="", uoa_context="",
                            bias_status=None, *, specialist_panel=""):
        self.signal_specialist_panel = specialist_panel
        return "s", "u"


class _RecordingProvider:
    """Captures the EXACT system + user prompt the orchestrator sends downstream."""

    name = "deepseek"

    def __init__(self) -> None:
        self.system: str | None = None
        self.user: str | None = None

    def is_available(self) -> bool:
        return True

    async def generate(self, system_prompt, user_prompt, *, model="", **kwargs) -> AIResponse:
        self.system = system_prompt
        self.user = user_prompt
        return AIResponse(text="brief body", provider="deepseek", model=model or "deepseek-v4-pro")


class _GoldenContextEngine:
    async def build_context(self, instrument: str) -> dict:
        return _golden_ctx()


def test_prod_brief_orchestration_sends_byte_identical_prompt_through_real_builder():
    """Exact-prompt proof through REAL prod orchestration (not just kwargs).

    A recording PROVIDER captures the exact system + user prompt the prod
    ``generate_brief_result`` sends when wired with the REAL PromptBuilder over a
    full production-shaped context. That captured prompt must byte-for-byte equal the
    direct empty-panel ``build_brief_prompt(ctx)`` render AND the pinned golden bytes
    — proving prod orchestration injects no specialist panel and perturbs nothing.
    """
    import asyncio

    from booksmart.ai.prompt_builder import PromptBuilder

    pb = PromptBuilder()
    provider = _RecordingProvider()
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", provider)
    o = AIOrchestrator(
        providers,
        _GoldenContextEngine(),
        pb,
        EventBus(),
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
    )
    asyncio.run(o.generate_brief_result("GCM6"))

    # The orchestrator-sent prompt equals the direct empty-panel render exactly.
    direct_s, direct_u = pb.build_brief_prompt(_golden_ctx(), specialist_panel="")
    assert provider.system == direct_s
    assert provider.user == direct_u
    # And it carries no panel artefacts + reproduces the pinned golden bytes.
    assert "<specialist_panel" not in provider.user
    assert "<evidence_only" not in provider.user
    assert _sha(provider.system) == _GOLDEN_BRIEF_SYS
    assert _sha(provider.user) == _GOLDEN_BRIEF_USR


def test_prod_brief_call_passes_no_specialist_panel_kwarg():
    """The prod ``generate_brief_result`` must pass NO ``specialist_panel`` kwarg.

    The byte-identity invariant lives at the call seam: on the prod path the
    orchestrator only forwards ``specialist_panel`` when it is non-empty, so the
    prompt builder is invoked exactly as it was pre-sprint (no panel kwarg present).
    A recording prompt builder proves the real ``generate_brief_result`` call
    never injects the panel.
    """
    import asyncio

    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _ScriptedProvider())
    rec = _RecordingPromptBuilder()
    o = AIOrchestrator(
        providers,
        _StubContextEngine(),
        rec,
        EventBus(),
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
    )
    asyncio.run(o.generate_brief_result("GCM6"))
    assert rec.brief_kwargs is not None
    assert "specialist_panel" not in rec.brief_kwargs


def test_prod_signal_call_passes_empty_specialist_panel():
    """The prod ``generate_signal`` must pass NO non-empty ``specialist_panel``.

    On the prod path the orchestrator forwards ``specialist_panel`` only when it is
    non-empty (``signal_panel_kwargs`` guard), so the real signal call reaches the
    builder with the default empty panel. The recording builder uses the FULL prod
    signature (explicit ``specialist_panel``, no ``**kwargs``), so a leaked panel —
    or any other unexpected kwarg — would TypeError here rather than slip through.
    """
    import asyncio

    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _ScriptedProvider())
    rec = _RecordingPromptBuilder()
    o = AIOrchestrator(
        providers,
        _StubContextEngine(),
        rec,
        EventBus(),
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
    )
    asyncio.run(o.generate_signal("GCM6"))
    # The signal builder was reached with the default empty panel (prod byte-identity).
    assert rec.signal_specialist_panel == ""
