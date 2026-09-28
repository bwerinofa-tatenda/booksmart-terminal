"""Phase 3 — SpecialistRuntime.generate_panel bounded fan-out + full-input cache.

  * 7 fan-out via a fake provider yields 7 findings (the panel always carries all
    keys; a no-call key is a DEFER, never absent);
  * a CROSS-INPUT change with unchanged own-fields RE-ISSUES the call (the cache
    key includes resolved cross-inputs — the stale-cross-input bug fix);
  * an unchanged FULL key issues 0 calls (reuse within the refresh window);
  * concurrency never exceeds the semaphore bound;
  * one timing-out specialist ⇒ a DEFER finding and the other 6 still succeed.
"""

from __future__ import annotations

import asyncio
import re
from types import SimpleNamespace

import pytest

from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.ai.specialists.registry import OWN_INPUT, SPECIALISTS
from booksmart.ai.specialists.runtime import SpecialistRuntime
from booksmart.core.event_bus import EventBus


def _good(key: str) -> str:
    """A well-formed contract output for ``key`` (LONG / first STATE of its enum)."""
    from booksmart.ai.specialists.contract import STATE_ENUMS

    state = sorted(STATE_ENUMS[key])[0]
    return (
        f"SPECIALIST: {key}\n=== READ ===\n"
        "CURRENT_BIAS: LONG\n"
        f"STATE: {state}\n"
        "TRAJECTORY: STRENGTHENING\n"
        "CONFIDENCE: 0.7\n"
        "ONE_LINE: ok\n"
        "=== REPORT ===\nbody\n"
    )


class _FanProvider:
    """Fake provider: returns a good output per key; tracks call count + peak concurrency."""

    name = "openrouter"

    def __init__(self, *, hang_keys=()):
        self.calls = 0
        self.calls_by_key: dict[str, int] = {}
        self._inflight = 0
        self.peak_inflight = 0
        self._hang_keys = set(hang_keys)
        self._lock = asyncio.Lock()

    def is_available(self) -> bool:
        return True

    async def generate(self, system_prompt, user_prompt, *, model="", **kwargs) -> AIResponse:
        del system_prompt, kwargs
        # The runtime's _render_evolution_block embeds <evolution key="<key>" ...>
        # into the user prompt — the reliable key signal for the fake.
        key = _key_from_user(user_prompt)
        async with self._lock:
            self.calls += 1
            self.calls_by_key[key] = self.calls_by_key.get(key, 0) + 1
            self._inflight += 1
            self.peak_inflight = max(self.peak_inflight, self._inflight)
        try:
            if key in self._hang_keys:
                await asyncio.sleep(3600)
            await asyncio.sleep(0.01)  # let other coroutines interleave
            return AIResponse(text=_good(key), provider=self.name, model=model or "x")
        finally:
            async with self._lock:
                self._inflight -= 1


_EVOLUTION_KEY_RE = re.compile(r'<evolution key="([^"]+)"')


def _key_from_user(user_prompt: str) -> str:
    m = _EVOLUTION_KEY_RE.search(user_prompt)
    if m and m.group(1) in SPECIALISTS:
        return m.group(1)
    raise AssertionError("could not identify specialist key from user prompt")


class _StubContext:
    async def build_context(self, instrument: str) -> dict:
        return {"instrument": instrument}


def _ai_config(concurrency=3, refresh=300):
    return SimpleNamespace(
        specialist_provider="openrouter",
        specialist_model="deepseek/deepseek-v4-flash:free",
        specialist_reasoning_effort="high",
        specialist_timeout_seconds=110,
        specialist_concurrency=concurrency,
        specialist_refresh_seconds=refresh,
    )


def _runtime(*, hang_keys=(), concurrency=3, refresh=300):
    provider = _FanProvider(hang_keys=hang_keys)
    pm = ProviderManager(default="openrouter")
    pm.register("openrouter", provider)
    orch = AIOrchestrator(
        provider_manager=pm,
        context_engine=_StubContext(),
        prompt_builder=SimpleNamespace(),
        event_bus=EventBus(),
    )
    rt = SpecialistRuntime(orch, _ai_config(concurrency=concurrency, refresh=refresh))
    return rt, provider


def _full_ctx(**overrides):
    """A ctx populated so all 7 OWN inputs are present (every key makes a call)."""
    ctx = {
        "instrument": "GCM6",
        "session": "NEW_YORK",
        "timestamp": "2026-06-19T14:00:00+00:00",
        "svi": {"flow_regime": "TRENDING_LONG", "lead_corr_k": 0.4},
        "delta": {
            "session_cvd": 1200, "last_price": 2350.5,
            "timeframes": {"5m": {"delta": 5000, "returns_points": 3.0, "window_fill_pct": 0.9}},
        },
        "program": {"regime": "BUY_PROGRAM"},
        "heatmap_key_levels": [{"price_zone": 2351.0, "role": "resistance"}],
        "volume_profile": {"developing_poc": 2350.0, "developing_value_area_low": 2348.0,
                           "developing_value_area_high": 2352.0},
        "large_trades": {"recent_alerts": [
            {"price": 2350.0, "trade_volume": 120, "side": "BUY"}]},
        "hedging_pressure": {"regime": "positive_gamma", "call_wall_strike": 2360.0},
        "absorption_at_levels": [{"level_price_zone": 2351.0, "level_outcome": "HELD"}],
        "candles": {
            "as_of_epoch": 1781877600,
            "relation": "NO_CONTROL",
            "timeframes": {},
            "sessions": {},
        },
    }
    ctx.update(overrides)
    return ctx


def test_seven_fan_out_yields_seven_findings():
    rt, provider = _runtime()
    panel = asyncio.run(rt.generate_panel(_full_ctx(), cycle_id="cyc1"))
    assert set(panel.findings) == set(SPECIALISTS)
    assert panel.cycle_id == "cyc1"
    assert panel.panel_id  # UUID assigned
    # All 7 keys made exactly one call (own inputs all present, no cache yet).
    assert provider.calls == len(SPECIALISTS)
    # None degraded — every key returned a well-formed contract.
    assert all(not f.degraded for f in panel.findings.values())


def test_unchanged_full_key_issues_zero_calls_on_reuse():
    rt, provider = _runtime()
    ctx = _full_ctx()
    asyncio.run(rt.generate_panel(ctx, cycle_id="c1"))
    first = provider.calls
    assert first == len(SPECIALISTS)
    # Same ctx within the refresh window ⇒ all findings reused ⇒ 0 new calls.
    asyncio.run(rt.generate_panel(ctx, cycle_id="c2"))
    assert provider.calls == first  # zero additional calls


def test_missing_own_input_transition_evicts_cache_and_recalls_on_recovery():
    """live → missing → same-live must RE-CALL (absence invalidates the cache).

    A specialist whose OWN input vanishes for a cycle (no-call DEFER) and then returns
    BYTE-IDENTICAL within the refresh window must NOT reuse the pre-outage finding —
    the absence is itself an owned-slice change. Without eviction the recovered cycle
    would cache-hit on the unchanged digest and serve the stale finding.
    """
    rt, provider = _runtime(refresh=300)

    live = _full_ctx()  # options OWN input (hedging_pressure) present
    asyncio.run(rt.generate_panel(live, cycle_id="c1"))
    calls_after_live = provider.calls_by_key.get("options", 0)
    assert calls_after_live == 1  # options called once

    # Cycle 2: drop options' OWN input ⇒ no-call DEFER (no options call).
    missing = _full_ctx()
    missing.pop("hedging_pressure")
    panel2 = asyncio.run(rt.generate_panel(missing, cycle_id="c2"))
    assert panel2.findings["options"].degraded
    assert panel2.findings["options"].failure_class == "no_call"
    assert provider.calls_by_key.get("options", 0) == 1  # still 1 — no new call

    # Cycle 3: options OWN input returns BYTE-IDENTICAL to cycle 1, within refresh.
    recovered = _full_ctx()
    panel3 = asyncio.run(rt.generate_panel(recovered, cycle_id="c3"))
    # The cache was evicted by the no-call transition ⇒ a FRESH call (not a reuse of
    # the pre-outage finding).
    assert provider.calls_by_key.get("options", 0) == 2
    assert not panel3.findings["options"].degraded


def test_cross_input_change_reissues_with_unchanged_own_fields():
    rt, provider = _runtime()
    ctx1 = _full_ctx()
    asyncio.run(rt.generate_panel(ctx1, cycle_id="c1"))
    base = provider.calls

    # Flip ONLY a cross-input feeding cumulative_delta (the reward lane: delta
    # returns sign) while leaving cumulative_delta's OWN slice unchanged in shape.
    # The svi OWN slice is untouched; but svi consumes the delta reward lane as a
    # cross-input, so svi must re-issue.
    ctx2 = _full_ctx()
    ctx2["delta"] = {
        "session_cvd": 1200, "last_price": 2350.5,
        "timeframes": {"5m": {"delta": -5000, "returns_points": -3.0, "window_fill_pct": 0.9}},
    }
    asyncio.run(rt.generate_panel(ctx2, cycle_id="c2"))
    # svi's reward-lane cross-input changed ⇒ its cache key changed ⇒ it re-issued.
    assert provider.calls_by_key.get("svi", 0) >= 2
    assert provider.calls > base


def test_concurrency_never_exceeds_semaphore_bound():
    rt, provider = _runtime(concurrency=3)
    asyncio.run(rt.generate_panel(_full_ctx(), cycle_id="c1"))
    assert provider.peak_inflight <= 3
    assert provider.peak_inflight >= 1


def test_one_timeout_defers_and_other_six_succeed():
    # Make the svi specialist hang; with a tiny timeout it DEFERs(timeout) while the
    # other 6 succeed. The panel never blocks.
    rt, provider = _runtime(hang_keys={"svi"})
    rt._timeout_seconds = 0.05
    panel = asyncio.run(rt.generate_panel(_full_ctx(), cycle_id="c1"))
    assert panel.findings["svi"].degraded
    assert panel.findings["svi"].failure_class == "timeout"
    non_svi = [k for k in SPECIALISTS if k != "svi"]
    assert all(not panel.findings[k].degraded for k in non_svi)


def test_missing_own_input_yields_no_call_defer_in_panel():
    # Drop the options OWN input (hedging_pressure) ⇒ options DEFERs with 0 calls.
    rt, provider = _runtime()
    ctx = _full_ctx()
    ctx.pop("hedging_pressure")
    panel = asyncio.run(rt.generate_panel(ctx, cycle_id="c1"))
    assert panel.findings["options"].degraded
    assert panel.findings["options"].failure_class == "no_call"
    assert provider.calls_by_key.get("options", 0) == 0


# ── _state_digest uses the OWN_INPUT ctx key, not the specialist key ──────────
# Regression for the cache-correctness bug: cumulative_delta/liquidity/options
# OWN slice lives under a DIFFERENT ctx key (delta/heatmap_key_levels/
# hedging_pressure). Digesting ctx.get(<specialist key>) always yielded None, so
# an own-state flip never invalidated the on-change cache.


@pytest.mark.parametrize("key", SPECIALISTS)
def test_state_digest_uses_own_input_ctx_key(key):
    ctx = _full_ctx()  # no _freshness_meta ⇒ the freshness facet is empty
    own_key = OWN_INPUT[key]
    # (a) the digest is BUILT FROM repr(ctx[OWN_INPUT[key]]) (the own slice is its
    # leading substrate), NOT repr(ctx[key]). With no freshness meta in ctx the
    # freshness facet is empty, so the own slice fully determines the digest, but the
    # digest is no longer the bare repr — it also folds in the (empty) freshness facet.
    assert repr(ctx.get(own_key)) in SpecialistRuntime._state_digest(key, ctx)
    # For the keys whose OWN ctx key differs from the specialist key, the buggy
    # substrate (repr(ctx[key])) would be repr(None) — assert we did NOT use it.
    if own_key != key:
        assert SpecialistRuntime._state_digest(key, ctx) != repr(ctx.get(key))

    # (b) mutating the OWN-state value changes the digest.
    before = SpecialistRuntime._state_digest(key, ctx)
    mutated = _full_ctx()
    mutated[own_key] = {"_mutated_marker": object()}
    assert SpecialistRuntime._state_digest(key, mutated) != before

    # (c) mutating an UNRELATED ctx key does NOT change the digest.
    unrelated_key = next(
        OWN_INPUT[other]
        for other in SPECIALISTS
        if OWN_INPUT[other] != own_key
    )
    unrelated = _full_ctx()
    unrelated[unrelated_key] = {"_unrelated_marker": object()}
    assert SpecialistRuntime._state_digest(key, unrelated) == before


# ── FULL owned-payload regression (GPT-5.5 #1): specialists with a multi-field
# own-suite must render AND hash EVERY owned field, not just the OWN_INPUT gate. ──


def test_full_owned_payload_in_evolution_block_for_liquidity_and_options():
    """liquidity/options evolution blocks carry their FULL owned suite, not 1 field.

    The regression: ``_own_slice`` returned only ``ctx[OWN_INPUT[key]]`` — liquidity
    saw only ``heatmap_key_levels`` (missing dynamics/targets/regime/removed/COB/
    level-reaction + its absorption sub-stream), options only ``hedging_pressure``
    (missing the options snapshot + 0DTE), while the shipped prompts REQUIRE those.
    """
    from booksmart.ai.specialists.registry import OWN_PAYLOAD_KEYS

    # Independent LITERAL expected mappings — asserted against the constant directly
    # (NOT by iterating it), so an omission fails rather than passing silently when
    # the constant and the loop move together.
    assert OWN_PAYLOAD_KEYS["options"] == (
        "hedging_pressure", "options", "options_0dte",
    )
    assert OWN_PAYLOAD_KEYS["liquidity"] == (
        "heatmap_key_levels", "heatmap_targets", "heatmap_targets_ranked",
        "heatmap_dynamics", "heatmap_removed_levels", "cob_blocks",
        "level_reaction", "absorption_sweeps", "absorption_at_levels",
    )

    ctx = _full_ctx(
        heatmap_targets=[{"price_zone": 2355.0}],
        heatmap_targets_ranked=[{"price_zone": 2355.0, "tier": "A"}],
        heatmap_dynamics={"active_stacking": True},
        heatmap_removed_levels=[{"price_zone": 2349.0, "pulled": True}],
        cob_blocks=[{"price": 2350.5, "size": 400}],
        level_reaction={"recent": [{"state": "S1_REJECTION"}]},
        absorption_sweeps=[{"detection_method": "IMPACT"}],
        options={"snapshot_time": "2026-06-19T13:30:00+00:00", "total_gex": -5.0e7},
        options_0dte={"call_wall_strike": 2360.0, "regime": "MOMENTUM"},
    )

    liq_block = SpecialistRuntime._render_evolution_block("liquidity", ctx)
    for field in OWN_PAYLOAD_KEYS["liquidity"]:
        assert f'name="{field}"' in liq_block, f"liquidity block missing {field}"
    # The decisive extras the single-field render dropped are now present.
    assert "tier" in liq_block
    assert "active_stacking" in liq_block
    assert "S1_REJECTION" in liq_block

    opt_block = SpecialistRuntime._render_evolution_block("options", ctx)
    for field in OWN_PAYLOAD_KEYS["options"]:
        assert f'name="{field}"' in opt_block, f"options block missing {field}"
    assert "total_gex" in opt_block  # the options snapshot, not just hedging
    assert "MOMENTUM" in opt_block  # the 0DTE sub-view


@pytest.mark.parametrize("key", ["liquidity", "options"])
def test_owned_field_change_invalidates_digest_for_multi_field_keys(key):
    """A change to a NON-gate owned field invalidates the cache digest.

    Before the fix the digest hashed only ``ctx[OWN_INPUT[key]]``, so a heatmap-
    regime flip (liquidity) or an options-snapshot change with unchanged
    hedging_pressure (options) reused the stale finding. Now any owned field counts.
    """
    from booksmart.ai.specialists.registry import OWN_INPUT, OWN_PAYLOAD_KEYS

    non_gate = [f for f in OWN_PAYLOAD_KEYS[key] if f != OWN_INPUT[key]]
    assert non_gate, f"{key} should own more than the gate field"
    for field in non_gate:
        base = _full_ctx()
        before = SpecialistRuntime._state_digest(key, base)
        mutated = _full_ctx()
        mutated[field] = {"_owned_change_marker": object()}
        assert SpecialistRuntime._state_digest(key, mutated) != before, (
            f"{key}: a change to owned field {field!r} must invalidate the digest"
        )


def test_regime_confidence_alone_invalidates_the_liquidity_digest():
    """D490 accepted a new cache invalidator, so it is pinned rather than latent.

    Publishing the regime magnitude on every evaluation instead of latching it
    at a transition means the magnitude can be the SOLE changed owned value, in
    the narrow case where every book total repeats while the window's centres of
    mass move. The digest must then miss: reusing a finding computed from the
    old magnitude is the defect D490 exists to fix. The first arm is the control
    that stops the second from passing vacuously.
    """
    def _dynamics(confidence: float) -> dict:
        return {
            "regime": "UPTREND",
            "regime_confidence": confidence,
            "bid_total": 100, "ask_total": 100,
            "near_bid": 50, "near_ask": 50,
        }

    base = _full_ctx(heatmap_dynamics=_dynamics(0.7))
    before = SpecialistRuntime._state_digest("liquidity", base)

    later_cycle = _full_ctx(heatmap_dynamics=_dynamics(0.7))
    later_cycle["timestamp"] = "2026-06-19T14:05:00+00:00"
    assert SpecialistRuntime._state_digest("liquidity", later_cycle) == before

    moved = _full_ctx(heatmap_dynamics=_dynamics(0.8))
    assert SpecialistRuntime._state_digest("liquidity", moved) != before


def test_delta_state_change_invalidates_cumulative_delta_cache_key():
    """A delta-regime flip changes cumulative_delta's cache key (was stuck on None)."""
    rt, _ = _runtime()
    ctx1 = _full_ctx()
    key1 = rt._cache_key(
        "cumulative_delta",
        rt._state_digest("cumulative_delta", ctx1),
        "",  # hold cross-inputs constant — isolate the own-state contribution
        ctx1["instrument"],
        ctx1["session"],
    )
    ctx2 = _full_ctx()
    ctx2["delta"] = {"session_cvd": -9999, "last_price": 1.0, "timeframes": {}}
    key2 = rt._cache_key(
        "cumulative_delta",
        rt._state_digest("cumulative_delta", ctx2),
        "",
        ctx2["instrument"],
        ctx2["session"],
    )
    assert key1 != key2


def test_live_to_stale_freshness_flip_invalidates_cache_key():
    """A live→stale freshness transition with UNCHANGED own-input misses the cache.

    The bug GPT-5.5 flagged: the cache key hashed the own slice only, so a suite that
    went stale while its indicator data was unchanged reused the prior HEALTHY finding
    and stayed votable. The digest now folds in the suite's normalized freshness, so
    flipping freshness live→stale (own slice identical) changes the key ⇒ cache miss.
    volume_profile is the canonical case: it has a freshness meta but NO separate
    code gate (unlike SVI's warmup gate), so without this it would silently persist.
    """
    rt, _ = _runtime()
    own = {"developing_poc": 2350.0, "developing_value_area_low": 2348.0,
           "developing_value_area_high": 2352.0}

    ctx_live = _full_ctx(volume_profile=own)
    ctx_live["_freshness_meta"] = {"volume_profile": {"freshness": "live", "coverage_complete": True}}
    ctx_stale = _full_ctx(volume_profile=own)  # SAME own slice
    ctx_stale["_freshness_meta"] = {"volume_profile": {"freshness": "stale", "coverage_complete": True}}

    key_live = rt._cache_key(
        "volume_profile", rt._state_digest("volume_profile", ctx_live),
        "", ctx_live["instrument"], ctx_live["session"],
    )
    key_stale = rt._cache_key(
        "volume_profile", rt._state_digest("volume_profile", ctx_stale),
        "", ctx_stale["instrument"], ctx_stale["session"],
    )
    assert key_live != key_stale


def test_live_to_stale_freshness_flip_reissues_the_call():
    """A live→stale transition (unchanged own data) re-issues the specialist call.

    End-to-end through generate_panel: the first cycle caches a healthy VP finding;
    the next cycle flips freshness to stale with the SAME own slice — the cache must
    MISS so the (stale) prompt re-runs (and its shipped prompt DEFERs) rather than
    reusing the cached healthy finding.
    """
    rt, provider = _runtime()
    own = {"developing_poc": 2350.0, "developing_value_area_low": 2348.0,
           "developing_value_area_high": 2352.0}

    ctx1 = _full_ctx(volume_profile=own)
    ctx1["_freshness_meta"] = {"volume_profile": {"freshness": "live", "coverage_complete": True}}
    asyncio.run(rt.generate_panel(ctx1, cycle_id="c1"))
    first = provider.calls_by_key.get("volume_profile", 0)
    assert first >= 1

    # Same own slice, freshness flipped stale ⇒ cache miss ⇒ re-issue.
    ctx2 = _full_ctx(volume_profile=own)
    ctx2["_freshness_meta"] = {"volume_profile": {"freshness": "stale", "coverage_complete": True}}
    asyncio.run(rt.generate_panel(ctx2, cycle_id="c2"))
    assert provider.calls_by_key.get("volume_profile", 0) >= first + 1


# ── Evolution buffers are keyed by (instrument, session, key) — no cross-leak ──


class _CapturingProvider:
    """Records the most recent user prompt per key (for evolution-trail inspection)."""

    name = "openrouter"

    def __init__(self) -> None:
        self.user_by_key: dict[str, str] = {}

    def is_available(self) -> bool:
        return True

    async def generate(self, system_prompt, user_prompt, *, model="", **kwargs) -> AIResponse:
        del system_prompt, kwargs
        key = _key_from_user(user_prompt)
        self.user_by_key[key] = user_prompt
        return AIResponse(text=_good(key), provider=self.name, model=model or "x")


def _capturing_runtime():
    provider = _CapturingProvider()
    pm = ProviderManager(default="openrouter")
    pm.register("openrouter", provider)
    orch = AIOrchestrator(
        provider_manager=pm, context_engine=_StubContext(),
        prompt_builder=SimpleNamespace(), event_bus=EventBus(),
    )
    rt = SpecialistRuntime(orch, _ai_config())
    return rt, provider


def test_evolution_buffer_does_not_leak_across_sessions():
    """A session change starts a FRESH evolution trail — no prior-session blocks.

    The buffers are keyed by (instrument, session, key); the first NEW_YORK prompt
    must not carry the ASIA history that ran on the same key earlier in the day.
    """
    rt, provider = _capturing_runtime()
    own_marker = {"developing_poc": 1111.0, "developing_value_area_low": 1.0,
                  "developing_value_area_high": 2.0}

    asia = _full_ctx(session="ASIA", volume_profile=own_marker)
    asyncio.run(rt.generate_panel(asia, cycle_id="a1"))
    asia_user = provider.user_by_key["volume_profile"]
    assert "1111.0" in asia_user  # the ASIA own-state marker is in the ASIA prompt

    ny = _full_ctx(session="NEW_YORK", volume_profile={"developing_poc": 2222.0,
                   "developing_value_area_low": 3.0, "developing_value_area_high": 4.0})
    asyncio.run(rt.generate_panel(ny, cycle_id="n1"))
    ny_user = provider.user_by_key["volume_profile"]
    # The NEW_YORK prompt carries its own marker but NOT the ASIA session's history.
    assert "2222.0" in ny_user
    assert "1111.0" not in ny_user


def test_evolution_buffer_does_not_leak_across_instruments():
    """A contract roll starts a FRESH evolution trail — no prior-instrument blocks."""
    rt, provider = _capturing_runtime()

    gc = _full_ctx(instrument="GCM6", volume_profile={"developing_poc": 3333.0,
                   "developing_value_area_low": 1.0, "developing_value_area_high": 2.0})
    asyncio.run(rt.generate_panel(gc, cycle_id="g1"))
    assert "3333.0" in provider.user_by_key["volume_profile"]

    gq = _full_ctx(instrument="GCQ6", volume_profile={"developing_poc": 4444.0,
                   "developing_value_area_low": 3.0, "developing_value_area_high": 4.0})
    asyncio.run(rt.generate_panel(gq, cycle_id="q1"))
    gq_user = provider.user_by_key["volume_profile"]
    assert "4444.0" in gq_user
    assert "3333.0" not in gq_user  # the prior instrument's narrative is gone


# ── The code-owned SVI gate must be wired, not merely present ────────────────
# Council review 2026-07-25: deleting the gate block in runtime.generate_panel
# left the whole suite green, because the only coverage asserted on the HELPER
# (_svi_defer_class) rather than the CALL SITE. These pin the mechanism: a
# stalled freshness meta must actually degrade the panel's svi finding and zero
# the flow vote, whatever the model emitted.


def _stalled_meta(**svi):
    meta = {"freshness": "stale", "warmup": "complete", "coverage_complete": False}
    meta.update(svi)
    return {"_freshness_meta": {"svi": meta}}


def test_stalled_svi_is_degraded_in_the_panel_even_when_the_model_answers_well():
    """The provider returns a perfectly well-formed LONG finding for svi; the
    gate must override it to a degraded defer anyway."""
    rt, provider = _runtime()
    ctx = _full_ctx(**_stalled_meta())

    panel = asyncio.run(rt.generate_panel(ctx, cycle_id="stall"))

    assert panel.findings["svi"].degraded is True
    # And distinguishably so — warmup vs stale_clock have different remedies.
    assert panel.findings["svi"].failure_class == "stale_clock"


def test_warming_svi_reports_the_warmup_class_not_stale_clock():
    rt, _ = _runtime()
    ctx = _full_ctx(**_stalled_meta(freshness="live", warmup="incomplete"))

    panel = asyncio.run(rt.generate_panel(ctx, cycle_id="warm"))

    assert panel.findings["svi"].degraded is True
    assert panel.findings["svi"].failure_class == "warmup"


def test_stalled_svi_zeroes_the_flow_vote():
    """The consequence that actually matters: a degraded svi collapses the flow
    duo's vote to 0, which is what removes the dimension from the panel."""
    from booksmart.ai.specialists.fusion import fuse_flow_vote

    rt, _ = _runtime()
    healthy = asyncio.run(rt.generate_panel(_full_ctx(), cycle_id="ok"))
    stalled = asyncio.run(rt.generate_panel(_full_ctx(**_stalled_meta()), cycle_id="no"))

    assert fuse_flow_vote(healthy.findings).vote != 0
    assert fuse_flow_vote(stalled.findings).vote == 0
