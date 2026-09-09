"""S09 — the LLM fallback chain must not outlive its signal slot.

On 2026-07-20, 39 rows in ``signal_attempts`` landed at 720.0-720.3 s: exactly
six sequential 120 s provider timeouts on a 600 s slot. A cycle that outlives its
slot eats the following slot's turn, and the live loop's cursor wind-forward then
discards that boundary silently.

These tests pin the budget: derived from the CONFIGURED slot interval (never a
hardcoded 600), shared by every chain inside one ``generate_signal`` call, and
abandoned with a RECORDED reason rather than silently overrun.

No real API calls — stub providers registered into a real ProviderManager.
"""

from __future__ import annotations

import asyncio
import json
import time

import pytest

from booksmart.ai import orchestrator as orchestrator_mod
from booksmart.ai.orchestrator import AIOrchestrator, SignalRepoBinding
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.core.event_bus import EventBus
from booksmart.core.types import SignalGenerated
from booksmart.signals.bias_tracker import ParsedBrief

# ── Stubs ────────────────────────────────────────────────────────────────────


class _StubContextEngine:
    def __init__(self, ctx: dict | None = None) -> None:
        self._ctx = ctx or {}

    async def build_context(self, instrument: str) -> dict:
        return {
            "instrument": instrument,
            "killzone": {"name": "LON1", "slot": 1},
            # Mechanical geometry anchors the stop on structure; without a level
            # below the 3372.5 entry the LONG is declined for want of a stop and
            # these budget tests would never reach the emission path.
            # 3369.0 rather than the 3372.2 this carried until D548: 5 ticks of
            # risk sits under GC's 30-tick minimum-T1 floor, which H4 now rejects.
            "volume_profile": {"value_area_high": 3374.0, "value_area_low": 3369.0},
            **self._ctx,
        }


class _StubPromptBuilder:
    def build_signal_prompt(self, context: dict, **kwargs) -> tuple[str, str]:
        del context, kwargs
        return "system signal", "user signal"


class _SlowFailingProvider:
    """Provider that burns ``delay`` seconds and then fails — the 120 s-timeout
    shape that produced the 720 s chain, compressed to test timescales."""

    def __init__(self, name: str, *, delay: float) -> None:
        self.name = name
        self.delay = delay
        self.calls = 0

    def is_available(self) -> bool:
        return True

    async def generate(self, *args, **kwargs) -> AIResponse:
        del args, kwargs
        self.calls += 1
        await asyncio.sleep(self.delay)
        raise RuntimeError(f"{self.name} unavailable")


class _HangingProvider(_SlowFailingProvider):
    """Provider with no timeout of its own — never returns, never raises."""

    async def generate(self, *args, **kwargs) -> AIResponse:
        del args, kwargs
        self.calls += 1
        await asyncio.sleep(3600)
        raise AssertionError("unreachable")  # pragma: no cover


_LONG_SIGNAL = (
    "SIGNAL TYPE: LONG\n"
    "CONFIDENCE: MEDIUM\n"
    "Entry Zone: 3372.50\n"
    "STOP: 3370.00\n"
    "T1: 3375.00\n"
)


class _SlowThenFastProvider(_SlowFailingProvider):
    """Answers every call, spending ``first_delay`` on the FIRST one only."""

    def __init__(self, name: str, *, first_delay: float, text: str) -> None:
        super().__init__(name, delay=first_delay)
        self.text = text

    async def generate(self, *args, **kwargs) -> AIResponse:
        del args
        self.calls += 1
        if self.calls == 1 and self.delay:
            await asyncio.sleep(self.delay)
        return AIResponse(
            text=self.text,
            provider=self.name,
            model=kwargs.get("model") or f"{self.name}-default",
            total_tokens=42,
            latency_ms=5.0,
        )


def _build_orchestrator(
    provider: _SlowFailingProvider,
    *,
    signal_interval_seconds: int | None,
    recorded: list[dict] | None = None,
    signal_veto_enabled: bool = False,
    emission_decision_mode: str = "legacy",
    ctx: dict | None = None,
    veto_provider: object | None = None,
) -> AIOrchestrator:
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", provider)
    if veto_provider is not None:
        providers.register("vetoer", veto_provider)

    async def _record_attempt(**kwargs) -> int:
        if recorded is not None:
            recorded.append(kwargs)
        return 1

    async def _noop_int(*args, **kwargs) -> int:
        del args, kwargs
        return 0

    async def _noop_bool(*args, **kwargs) -> bool:
        del args, kwargs
        return True

    async def _noop_list(*args, **kwargs) -> list[dict]:
        del args, kwargs
        return []

    return AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContextEngine(ctx),
        prompt_builder=_StubPromptBuilder(),
        event_bus=EventBus(),
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
        veto_provider="vetoer" if veto_provider is not None else "deepseek",
        veto_model="veto-model" if veto_provider is not None else "deepseek-v4-pro",
        signal_veto_enabled=signal_veto_enabled,
        signal_interval_seconds=signal_interval_seconds,
        emission_decision_mode=emission_decision_mode,
        repo_binding=SignalRepoBinding(
            count_signals_for_session=_noop_int,
            record_attempt=_record_attempt,
            update_signal_payload=_noop_bool,
            load_active_signals=_noop_list,
        ),
    )


# ── Fixtures for the emission-decision path ─────────────────────────────────
# A plan that PARSES fully and, with the panel below, clears the emission floor
# comfortably. Same shape as tests/signals/test_emission_wiring.py.
_EMITTING_SIGNAL = (
    "SIGNAL TYPE: LONG\n"
    "CONFIDENCE: MEDIUM\n"
    "Entry Zone: 3372.0 - 3373.0\n"
    "Stop Loss: 3370.0 (below POC)\n"
    "Targets:\n"
    "T1: 3375.0 (tier:A, VP level)\n"
    "T2: 3378.0 (tier:B, wall)\n"
)
_LIVE_CTX = {"delta": {"last_price": 3373.0}}


class _StubPanel:
    def __init__(self, dims: dict[str, int]) -> None:
        self._dims = dims

    def dimensions_for_bias(self, bias: str) -> int:
        return self._dims.get(bias, 0)


class _AlwaysFailingProvider:
    """A veto provider whose every attempt raises — 'the veto could not run'."""

    def __init__(self) -> None:
        self.calls = 0

    def is_available(self) -> bool:
        return True

    async def generate(self, *args, **kwargs) -> AIResponse:
        del args, kwargs
        self.calls += 1
        raise RuntimeError("veto provider down")


class _PassingVetoProvider:
    def __init__(self) -> None:
        self.calls = 0

    def is_available(self) -> bool:
        return True

    async def generate(self, *args, **kwargs) -> AIResponse:
        del args
        self.calls += 1
        return AIResponse(
            text="PASS",
            provider="vetoer",
            model=kwargs.get("model") or "veto-model",
            total_tokens=7,
            latency_ms=1.0,
        )


async def _run_emitting_slot(orchestrator: AIOrchestrator):
    return await orchestrator.generate_signal(
        "GCQ6",
        macro_brief_override=("brief", _parsed_brief()),
        fusion_panel=_StubPanel({"LONG": 5, "SHORT": 0}),
    )


def _parsed_brief() -> ParsedBrief:
    return ParsedBrief(
        regime="CONTINUATION",
        bias="LONG",
        conviction="STRONG",
        primary_p=0.6,
        dimensions_aligned=3,
        invalidation=None,
        malformed=False,
        raw="directive",
    )


async def _run_slot(orchestrator: AIOrchestrator):
    """One live-loop-shaped call: the panel brief is supplied, so the only LLM
    work is the micro chain — the chain that produced the 720 s overruns."""
    return await orchestrator.generate_signal(
        "GCM6", macro_brief_override=("brief", _parsed_brief())
    )


# ── Budget derivation ────────────────────────────────────────────────────────


def test_budget_is_derived_from_the_configured_interval_not_a_constant():
    provider = _SlowFailingProvider("deepseek", delay=0)

    ten_minute = _build_orchestrator(provider, signal_interval_seconds=600)
    five_minute = _build_orchestrator(provider, signal_interval_seconds=300)

    assert ten_minute._llm_slot_budget_seconds == pytest.approx(
        600 * orchestrator_mod._LLM_SLOT_BUDGET_FRACTION
    )
    # A different configured cadence must move the budget — a hardcoded 600 would
    # leave these two equal.
    assert five_minute._llm_slot_budget_seconds == pytest.approx(
        300 * orchestrator_mod._LLM_SLOT_BUDGET_FRACTION
    )
    # And the budget must be strictly under the slot, or a full-budget cycle still
    # lands on top of the next slot.
    assert ten_minute._llm_slot_budget_seconds < 600


def test_no_configured_interval_leaves_the_chain_unbounded():
    # Every direct construction and existing test omits the interval: those must
    # keep the pre-S09 behaviour exactly.
    orchestrator = _build_orchestrator(
        _SlowFailingProvider("deepseek", delay=0), signal_interval_seconds=None
    )

    assert orchestrator._llm_slot_budget_seconds is None


async def test_unbudgeted_chain_still_exhausts_every_attempt():
    provider = _SlowFailingProvider("deepseek", delay=0)
    orchestrator = _build_orchestrator(provider, signal_interval_seconds=None)
    chain_length = len(
        orchestrator._build_attempt_chain("deepseek", "deepseek-v4-pro", ())
    )

    assert await _run_slot(orchestrator) is None
    assert provider.calls == chain_length


# ── Fail-fast ────────────────────────────────────────────────────────────────


async def test_chain_is_abandoned_when_the_slot_budget_cannot_fit_an_attempt():
    """The real floor + real fraction, no patching: a 10 s cadence yields an 8 s
    budget, under the 15 s floor, so the chain refuses to start rather than
    beginning an attempt it cannot finish."""
    provider = _SlowFailingProvider("deepseek", delay=0)
    recorded: list[dict] = []
    orchestrator = _build_orchestrator(
        provider, signal_interval_seconds=10, recorded=recorded
    )

    assert await _run_slot(orchestrator) is None
    assert provider.calls == 0
    # The reason is PERSISTED, not just logged — container logs die on recreate.
    assert len(recorded) == 1
    assert recorded[0]["outcome"] == "PIPELINE_ERROR"
    assert recorded[0]["error_class"] == "SlotBudgetExhausted"
    assert "slot LLM budget exhausted" in recorded[0]["error_message"]


async def test_chain_stops_early_once_the_budget_is_spent(monkeypatch):
    """A chain of slow failures is cut short instead of running to the end."""
    monkeypatch.setattr(orchestrator_mod, "_CHAIN_MIN_ATTEMPT_SECONDS", 0.05)
    provider = _SlowFailingProvider("deepseek", delay=0.5)
    recorded: list[dict] = []
    # 1 s cadence -> 0.8 s budget; each attempt burns 0.5 s, so the 5-entry chain
    # would need 2.5 s unbounded.
    orchestrator = _build_orchestrator(
        provider, signal_interval_seconds=1, recorded=recorded
    )
    chain_length = len(
        orchestrator._build_attempt_chain("deepseek", "deepseek-v4-pro", ())
    )

    started = time.monotonic()
    assert await _run_slot(orchestrator) is None
    elapsed = time.monotonic() - started

    assert chain_length == 5  # 3 primary retries + 2 legacy alt models
    assert 0 < provider.calls < chain_length
    # Well under the 2.5 s the unbounded chain needs — the bound is what is being
    # asserted, so the threshold is loose enough to survive a loaded CI box.
    assert elapsed < 2.0
    assert recorded[0]["error_class"] == "SlotBudgetExhausted"
    assert "slot LLM budget exhausted" in recorded[0]["error_message"]


async def test_single_hanging_attempt_cannot_outlive_the_budget(monkeypatch):
    """A provider whose own timeout is missing must still be cut at the budget —
    otherwise one hung call eats every following slot. The provider sleeps for an
    hour: without the per-attempt timeout this never returns, so the outer
    wait_for IS the assertion."""
    monkeypatch.setattr(orchestrator_mod, "_CHAIN_MIN_ATTEMPT_SECONDS", 0.05)
    provider = _HangingProvider("deepseek", delay=0)
    orchestrator = _build_orchestrator(provider, signal_interval_seconds=1)

    assert await asyncio.wait_for(_run_slot(orchestrator), timeout=10) is None

    assert provider.calls >= 1


async def test_one_hung_attempt_does_not_delete_the_rest_of_the_chain(monkeypatch):
    """S09 fix 7. Under a purely greedy split the first attempt is handed the WHOLE
    remaining budget, so one hung provider eats the slot and no fallback ever runs
    (the previous revision of this file pinned exactly that: ``calls == 1``).

    ClaudeProvider and GeminiProvider configure NO wall clock at all and are both
    reachable through PROVIDER_ALT_MODELS / CROSS_PROVIDER_FALLBACK, so 'the
    provider's own 120 s timeout will fire first' is not a property the chain can
    rely on. Every attempt but the last must therefore leave enough behind for the
    next one."""
    monkeypatch.setattr(orchestrator_mod, "_CHAIN_MIN_ATTEMPT_SECONDS", 0.1)
    monkeypatch.setattr(orchestrator_mod, "_CHAIN_ATTEMPT_CAP_SECONDS", 0.4)
    provider = _HangingProvider("deepseek", delay=0)
    # 4 s cadence -> 3.2 s budget; the reserve is irrelevant here (veto disabled).
    orchestrator = _build_orchestrator(provider, signal_interval_seconds=4)
    chain_length = len(
        orchestrator._build_attempt_chain("deepseek", "deepseek-v4-pro", ())
    )

    assert await asyncio.wait_for(_run_slot(orchestrator), timeout=30) is None

    # At least a second, distinct chain entry was reached — the fallback chain
    # survived a hung first attempt.
    assert provider.calls >= 2
    assert provider.calls <= chain_length


async def test_the_provider_call_runs_on_the_callers_own_task():
    """S09 fix 3. Production is Python 3.11.15, where ``asyncio.wait_for`` runs the
    awaitable in a CHILD task and then swallows a CancelledError whenever the
    inner future completed on the same loop turn::

        except exceptions.CancelledError:
            if fut.done():
                return fut.result()

    main.py cancels ``signal_task`` and never awaits it, so a swallowed cancel
    lets generate_signal walk on into parse -> veto -> emission -> EventBus ->
    broadcast_signal ahead of ``await bot.stop()``. ``asyncio.timeout`` has no such
    branch and runs the call inline.

    This asserts the STRUCTURAL property that difference rests on — the provider
    executes on the caller's own task, with no child-task shim between them.

    HONEST LIMIT: on 3.12 this test cannot fail, because 3.12's wait_for IS
    ``async with timeouts.timeout(t): return await fut`` — the same thing. It only
    discriminates on the 3.11 runtime that actually ships, where wait_for still
    does ``ensure_future`` + waiter. Measured directly in the running container
    (python 3.11.15), staging the response and the cancel on one loop turn:
    wait_for COMPLETED with the cancel swallowed and the downstream code ran;
    asyncio.timeout cancelled and the downstream code did not. On 3.12 both were
    clean. So treat the container result as the evidence and this as the guard."""
    seen: dict[str, object] = {}
    caller_task = asyncio.current_task()

    class _TaskRecordingProvider(_SlowFailingProvider):
        async def generate(self, *args, **kwargs) -> AIResponse:
            del args
            self.calls += 1
            seen["task"] = asyncio.current_task()
            return AIResponse(
                text=_LONG_SIGNAL,
                provider=self.name,
                model=kwargs.get("model") or "deepseek-v4-pro",
                total_tokens=42,
                latency_ms=5.0,
            )

    orchestrator = _build_orchestrator(
        _TaskRecordingProvider("deepseek", delay=0), signal_interval_seconds=600
    )

    assert await _run_slot(orchestrator) is not None
    assert seen["task"] is caller_task


# ── Veto reserve (fix 1a) ────────────────────────────────────────────────────


def test_the_veto_reserve_is_the_provider_wall_clock_at_production_cadence():
    """120 s is not a guess: it is the wall clock the timeout-configuring
    providers already allow themselves, and ~3.9x the veto's measured marginal
    cost (GCQ6 directional p50 61.1 s vs NO_SIGNAL p50 29.9 s)."""
    live = _build_orchestrator(
        _SlowFailingProvider("deepseek", delay=0),
        signal_interval_seconds=600,
        signal_veto_enabled=True,
    )

    assert live._llm_slot_budget_seconds == pytest.approx(480.0)
    assert live._veto_reserve_seconds() == pytest.approx(
        orchestrator_mod._VETO_RESERVE_SECONDS
    )
    assert live._veto_reserve_seconds() == pytest.approx(120.0)


def test_the_reserve_is_clamped_so_a_short_cadence_cannot_starve_the_micro_chain():
    short = _build_orchestrator(
        _SlowFailingProvider("deepseek", delay=0),
        signal_interval_seconds=60,
        signal_veto_enabled=True,
    )
    unbudgeted = _build_orchestrator(
        _SlowFailingProvider("deepseek", delay=0),
        signal_interval_seconds=None,
        signal_veto_enabled=True,
    )

    # 60 s cadence -> 48 s budget; the flat 120 s would leave the micro chain a
    # NEGATIVE deadline, so the fraction clamp binds instead.
    assert short._veto_reserve_seconds() == pytest.approx(
        48.0 * orchestrator_mod._VETO_RESERVE_MAX_FRACTION
    )
    assert short._veto_reserve_seconds() < short._llm_slot_budget_seconds
    # No budget -> nothing to reserve; the chains stay unbounded as before.
    assert unbudgeted._veto_reserve_seconds() == 0.0


def test_nothing_is_reserved_when_the_veto_is_switched_off():
    """Holding back a quarter of the slot for a chain that never runs would
    shorten the micro chain for nothing."""
    veto_off = _build_orchestrator(
        _SlowFailingProvider("deepseek", delay=0),
        signal_interval_seconds=600,
        signal_veto_enabled=False,
    )

    assert veto_off._llm_slot_budget_seconds == pytest.approx(480.0)
    assert veto_off._veto_reserve_seconds() == 0.0


async def test_the_micro_chain_stops_short_of_the_slot_deadline_by_the_reserve(
    monkeypatch,
):
    """The observable effect of the reserve: a micro chain that would happily burn
    the whole budget is cut with the veto's slice still unspent.

    10 s cadence -> 8.0 s budget, 4.0 s reserve, so the micro chain must abandon
    at ~4.0 s. Without the reserve it abandons at ~8.0 s. The 6.0 s threshold sits
    2 s from either outcome."""
    monkeypatch.setattr(orchestrator_mod, "_CHAIN_MIN_ATTEMPT_SECONDS", 0.2)
    monkeypatch.setattr(orchestrator_mod, "_CHAIN_ATTEMPT_CAP_SECONDS", 10.0)
    monkeypatch.setattr(orchestrator_mod, "_VETO_RESERVE_SECONDS", 4.0)
    monkeypatch.setattr(orchestrator_mod, "_VETO_RESERVE_MAX_FRACTION", 0.5)
    provider = _HangingProvider("deepseek", delay=0)
    recorded: list[dict] = []
    orchestrator = _build_orchestrator(
        provider,
        signal_interval_seconds=10,
        recorded=recorded,
        signal_veto_enabled=True,
    )

    started = time.monotonic()
    assert await asyncio.wait_for(_run_slot(orchestrator), timeout=30) is None
    elapsed = time.monotonic() - started

    assert elapsed < 6.0, f"micro chain consumed the veto's reserve ({elapsed:.2f}s)"
    assert elapsed > 2.0, "micro chain gave up far too early to have used its own slice"
    assert recorded[0]["error_class"] == "SlotBudgetExhausted"


async def test_a_budget_kill_on_the_last_chain_entry_is_still_classified(monkeypatch):
    """A chain that runs out of budget while its FINAL entry is in flight exits
    past the loop, not through the top-of-loop check, and used to be persisted as
    a generic RuntimeError — hiding among the ordinary chain exhaustions that
    ``SlotBudgetExhausted`` exists to be queryable apart from.

    Also pins the rendering: ``str(TimeoutError())`` is the empty string, so the
    old ``Last error: {last_error}`` printed nothing at all for the single most
    common cause on this path."""
    monkeypatch.setattr(orchestrator_mod, "_CHAIN_MIN_ATTEMPT_SECONDS", 0.15)
    monkeypatch.setattr(orchestrator_mod, "_CHAIN_ATTEMPT_CAP_SECONDS", 10.0)
    provider = _SlowFailingProvider("deepseek", delay=0.5)
    recorded: list[dict] = []
    orchestrator = _build_orchestrator(
        provider,
        signal_interval_seconds=4,
        recorded=recorded,
        signal_veto_enabled=True,
    )
    chain_length = len(
        orchestrator._build_attempt_chain("deepseek", "deepseek-v4-pro", ())
    )

    assert await asyncio.wait_for(_run_slot(orchestrator), timeout=30) is None

    # Every entry was tried, so this is the post-loop exit, not the early abandon.
    assert provider.calls == chain_length
    assert recorded[0]["error_class"] == "SlotBudgetExhausted"
    assert "Last error: TimeoutError()" in recorded[0]["error_message"]


# ── Deadline scoping ─────────────────────────────────────────────────────────


async def test_deadline_does_not_leak_out_of_the_call():
    """The hourly brief loop runs its own chains on this same orchestrator; the
    signal slot's deadline must not survive the call and bound them too."""
    orchestrator = _build_orchestrator(
        _SlowFailingProvider("deepseek", delay=0), signal_interval_seconds=600
    )

    assert orchestrator_mod._LLM_SLOT_DEADLINE.get() is None
    await _run_slot(orchestrator)
    assert orchestrator_mod._LLM_SLOT_DEADLINE.get() is None


def _starve_the_veto(monkeypatch) -> None:
    """Scale the constants so the veto chain is genuinely budget-starved.

    4 s cadence -> 3.2 s budget; a 0.2 s reserve leaves the micro chain 3.0 s
    (floor 2.0, so it starts), the micro call burns 2.4 s, and the veto is left
    0.8 s against a 2.0 s floor. Every margin is >= 0.6 s, so a loaded box cannot
    flip the outcome, and the exception raised is a REAL ``SlotBudgetExhausted``
    from the real chain — not a stubbed one.
    """
    monkeypatch.setattr(orchestrator_mod, "_CHAIN_MIN_ATTEMPT_SECONDS", 2.0)
    monkeypatch.setattr(orchestrator_mod, "_VETO_RESERVE_SECONDS", 0.2)
    monkeypatch.setattr(orchestrator_mod, "_VETO_RESERVE_MAX_FRACTION", 0.5)


async def test_the_veto_chain_draws_down_the_same_budget_as_the_micro_chain(
    monkeypatch,
):
    """One call runs several chains (micro, then veto). They must share ONE
    budget: a per-chain budget would hand the veto a fresh one and the slot could
    still overrun by a whole chain."""
    _starve_the_veto(monkeypatch)
    provider = _SlowThenFastProvider("deepseek", first_delay=2.4, text=_LONG_SIGNAL)
    orchestrator = _build_orchestrator(
        provider, signal_interval_seconds=4, signal_veto_enabled=True
    )

    signal = await orchestrator.generate_signal(
        "GCM6", macro_brief_override=("brief", _parsed_brief())
    )

    # Exactly one provider call: the veto never got a second budget.
    assert provider.calls == 1
    # This orchestrator is on LEGACY emission mode, which has no decide_emission
    # and therefore no gate to fail closed on, so the signal still emits — but it
    # no longer does so INDISTINGUISHABLY from a clean veto PASS.
    assert signal is not None and signal["signal_type"] == "LONG"


# ── Fix 1b / Fix 2: a veto that could not RUN must not read as a veto that
# ── ran and passed ───────────────────────────────────────────────────────────


async def test_a_budget_starved_veto_never_reaches_decide_emission_as_none(
    monkeypatch,
):
    """The blocker, at its narrowest. ``_veto_signal`` caught ``Exception``, and
    ``SlotBudgetExhausted`` subclasses RuntimeError, so it returned None; that None
    became ``EmissionInputs.veto_reason``, ``veto_fired = veto_reason is not None``
    evaluated False, the P1 penalty (-1.5..-3.0) vanished and B1 could not fire."""
    _starve_the_veto(monkeypatch)
    seen: list[object] = []
    orchestrator = _build_orchestrator(
        _SlowThenFastProvider("deepseek", first_delay=2.4, text=_EMITTING_SIGNAL),
        signal_interval_seconds=4,
        signal_veto_enabled=True,
        emission_decision_mode="shadow",
        ctx=_LIVE_CTX,
    )
    original = orchestrator._decide_emission_safely

    def _spy(**kwargs):
        seen.append(kwargs["veto_reason"])
        return original(**kwargs)

    monkeypatch.setattr(orchestrator, "_decide_emission_safely", _spy)

    await _run_emitting_slot(orchestrator)

    assert seen, "decide_emission was never reached"
    assert seen[0] is not None
    assert seen[0] == orchestrator_mod.VETO_UNAVAILABLE


async def test_enforce_blocks_the_signal_when_the_veto_could_not_run(monkeypatch):
    """The blocker, end to end, asserting the EMISSION DECISION rather than the
    exception. GC runs mode=live / emission_decision=enforce, and its veto fired on
    6 of the 7 directional signals since 2026-07-20, so a silently-skipped veto is
    a live GATED -> EMITTED flip.

    The P1 penalty alone is NOT enough — with this panel the signal still clears
    the floor even once P1 is charged — so the hard block is what has to hold."""
    _starve_the_veto(monkeypatch)
    recorded: list[dict] = []
    published = []
    orchestrator = _build_orchestrator(
        _SlowThenFastProvider("deepseek", first_delay=2.4, text=_EMITTING_SIGNAL),
        signal_interval_seconds=4,
        recorded=recorded,
        signal_veto_enabled=True,
        emission_decision_mode="enforce",
        ctx=_LIVE_CTX,
    )
    orchestrator.event_bus.subscribe(SignalGenerated, published.append)

    signal = await _run_emitting_slot(orchestrator)

    # (1) NOT emitted, nothing published, nothing tracked as active.
    assert signal is None
    assert published == []
    assert orchestrator._active_signals == {}

    # (2) recorded as GATED on a named gate, not as a silent success.
    gated = [r for r in recorded if r["outcome"] == "GATED"]
    assert len(gated) == 1
    assert gated[0]["failed_gate"] == "B0_VETO_UNAVAILABLE"

    # (3) FIX 2 — a DURABLE marker. veto_reason was NULL here before, byte-identical
    # to "the veto ran and PASSed"; error_message is NULL in all 6,688 live rows and
    # container logs die on recreate, so the column is the only real trace.
    assert gated[0]["veto_reason"] == orchestrator_mod.VETO_UNAVAILABLE

    # (4) the persisted decision agrees with the behaviour — no row claiming
    # emit=true for a cycle that was blocked.
    decision = json.loads(gated[0]["decision_json"])
    assert decision["emit"] is False
    assert decision["primary_reason"] == "B0_VETO_UNAVAILABLE"
    assert decision["gates"]["B0"] == "FAIL"
    # ...and P1 was charged, i.e. veto_fired was True inside decide_emission.
    assert decision["components"]["P1"] < 0.0


async def test_enforce_still_blocks_when_the_emission_adapter_itself_crashed(
    monkeypatch,
):
    """The B0 stamp rides on the decision object, so it cannot carry the block
    when the adapter returned None. ``_decide_emission_safely`` swallows every
    exception and returns None by design (shadow inertness), and on the enforce
    path that None means 'no gate ran' — which must NOT become 'no gate failed'
    for a signal that was never vetted."""
    recorded: list[dict] = []
    orchestrator = _build_orchestrator(
        _SlowThenFastProvider("deepseek", first_delay=0, text=_EMITTING_SIGNAL),
        signal_interval_seconds=600,
        recorded=recorded,
        signal_veto_enabled=True,
        emission_decision_mode="enforce",
        ctx=_LIVE_CTX,
        veto_provider=_AlwaysFailingProvider(),
    )
    monkeypatch.setattr(
        orchestrator, "_decide_emission_safely", lambda **kwargs: None
    )

    signal = await _run_emitting_slot(orchestrator)

    assert signal is None
    gated = [r for r in recorded if r["outcome"] == "GATED"]
    assert len(gated) == 1
    assert gated[0]["failed_gate"] == "B0_VETO_UNAVAILABLE"
    assert gated[0]["veto_reason"] == orchestrator_mod.VETO_UNAVAILABLE
    assert gated[0]["decision_json"] is None


async def test_a_clean_veto_pass_is_still_distinguishable_from_a_skipped_veto():
    """The control. Same fixture, but the veto genuinely RUNS and passes: the
    signal emits, veto_reason stays NULL and P1 is 0.0. Without this the block
    above could be satisfied by simply refusing every signal."""
    recorded: list[dict] = []
    vetoer = _PassingVetoProvider()
    orchestrator = _build_orchestrator(
        _SlowThenFastProvider("deepseek", first_delay=0, text=_EMITTING_SIGNAL),
        signal_interval_seconds=600,
        recorded=recorded,
        signal_veto_enabled=True,
        emission_decision_mode="enforce",
        ctx=_LIVE_CTX,
        veto_provider=vetoer,
    )

    signal = await _run_emitting_slot(orchestrator)

    assert vetoer.calls == 1
    assert signal is not None and signal["signal_type"] == "LONG"
    emitted = [r for r in recorded if r["outcome"] == "EMITTED"]
    assert len(emitted) == 1
    assert emitted[0]["veto_reason"] is None
    assert json.loads(emitted[0]["decision_json"])["components"]["P1"] == 0.0


async def test_a_dead_veto_provider_also_fails_closed():
    """Budget exhaustion is not the only way the veto fails to run — every
    provider being down produces the same blindness, and the same catch site."""
    recorded: list[dict] = []
    vetoer = _AlwaysFailingProvider()
    orchestrator = _build_orchestrator(
        _SlowThenFastProvider("deepseek", first_delay=0, text=_EMITTING_SIGNAL),
        signal_interval_seconds=600,
        recorded=recorded,
        signal_veto_enabled=True,
        emission_decision_mode="enforce",
        ctx=_LIVE_CTX,
        veto_provider=vetoer,
    )

    signal = await _run_emitting_slot(orchestrator)

    assert vetoer.calls > 0  # it really tried
    assert signal is None
    gated = [r for r in recorded if r["outcome"] == "GATED"]
    assert len(gated) == 1
    assert gated[0]["failed_gate"] == "B0_VETO_UNAVAILABLE"
    assert gated[0]["veto_reason"] == orchestrator_mod.VETO_UNAVAILABLE


async def test_shadow_records_the_block_without_changing_behaviour():
    """ES/NQ run emission_decision=shadow. Shadow must keep emitting exactly as
    before (inertness) while RECORDING what enforce would have done — otherwise the
    shadow comparison is corrupted by the very fix that protects enforce."""
    recorded: list[dict] = []
    orchestrator = _build_orchestrator(
        _SlowThenFastProvider("deepseek", first_delay=0, text=_EMITTING_SIGNAL),
        signal_interval_seconds=600,
        recorded=recorded,
        signal_veto_enabled=True,
        emission_decision_mode="shadow",
        ctx=_LIVE_CTX,
        veto_provider=_AlwaysFailingProvider(),
    )

    signal = await _run_emitting_slot(orchestrator)

    # behaviour unchanged: still emits, and the declared tier is NOT downgraded
    # (an un-run veto found nothing; inventing a downgrade would be fabrication).
    assert signal is not None
    assert signal["confidence"] == "MEDIUM"
    emitted = [r for r in recorded if r["outcome"] == "EMITTED"]
    assert len(emitted) == 1
    # ...but the record says plainly what enforce would have done.
    assert emitted[0]["veto_reason"] == orchestrator_mod.VETO_UNAVAILABLE
    decision = json.loads(emitted[0]["decision_json"])
    assert decision["emit"] is False
    assert decision["primary_reason"] == "B0_VETO_UNAVAILABLE"


async def test_each_call_gets_its_own_budget():
    """The deadline is per-call state, so a slot is never charged for the
    previous slot's spend."""
    provider = _SlowThenFastProvider("deepseek", first_delay=0, text=_LONG_SIGNAL)
    orchestrator = _build_orchestrator(provider, signal_interval_seconds=600)

    first = await _run_slot(orchestrator)
    orchestrator._last_directional_emission.clear()  # bypass the dedup cooldown
    second = await _run_slot(orchestrator)

    assert first is not None
    assert second is not None
