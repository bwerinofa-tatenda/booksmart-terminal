"""Specialist runtime — the bounded per-specialist AI call + empty/degenerate guard
+ the bounded panel fan-out (Phase 3).

Phase 1 scope: ``SpecialistRuntime._invoke_one`` issues ONE specialist call through
the orchestrator's existing ``_generate_text_with_fallback`` (reusing its fallback
chain + cost telemetry), strips the ``<analysis>`` reasoning block, and parses the
output against the uniform contract.

The empty/degenerate guard is the engine-independent protection the free-model eval
demands: when the output is empty/whitespace, parses to ``None`` (degenerate /
out-of-enum STATE), trips the reasoning-loop heuristic, or the wall-clock timeout
fires, the call resolves to a typed **DEFER** ``Finding`` (NEUTRAL-equivalent /
STABLE / confidence 0.0 / ``degraded=True`` / ``failure_class``) — NOT another LLM
call (the provider layer already retried ``PRIMARY_RETRIES`` times). ``_invoke_one``
never raises; a timeout is caught and degraded.

Phase 3 scope: ``SpecialistRuntime.generate_panel(ctx) -> SpecialistPanel`` fans the
6 keys out through an ``asyncio.Semaphore`` (default 3), each wrapped in
``asyncio.wait_for`` and collected with ``gather(return_exceptions=True)`` so a
timeout/exception for one key degrades only that key (the panel never blocks). Each
key keeps an in-memory ring buffer (cap 6) of its rendered evolution blocks, and the
on-change cache short-circuits on a FULL-INPUT digest (own evolution block + ALL
resolved cross-inputs + model slug + prompt-version hash + instrument + session) so a
reward_check flip on a cross-input invalidates the cached finding (hashing own-fields
only was the bug).
"""

from __future__ import annotations

import asyncio
import hashlib
import logging
import time
import uuid
from collections import deque
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta, timezone

from booksmart.ai.orchestrator import AIOrchestrator, _strip_analysis_block
from booksmart.ai.specialists.adapters import assemble_cross_inputs
from booksmart.ai.specialists.contract import (
    DEFER_STATE,
    Finding,
    parse_finding,
)
from booksmart.ai.specialists.history import (
    WAVE1_SUITES,
    HistoryQueryContext,
    SpecialistHistoryProvider,
)
from booksmart.ai.specialists.registry import (
    OWN_INPUT,
    OWN_PAYLOAD_KEYS,
    SPECIALISTS,
    load_specialist_prompt,
)
from booksmart.core.market_hours import ET_TZ
from booksmart.signals.bias_tracker import current_price_from_context

logger = logging.getLogger(__name__)

# Ring-buffer cap for each key's rendered session-evolution blocks (matches the
# eval harness's 6-row scenarios — "session evolution" is real with zero new
# persistence).
_EVOLUTION_BUFFER_CAP = 6

# Per-specialist primary-attempt budget. Specialists now take the FULL fallback
# chain (1 + PRIMARY_RETRIES primary attempts, then the configured fallback
# models/providers) — the same resilience the brief and signal paths get —
# because the fused panel is the sole bias source for BOTH macro and micro.
# Only the startup probe stays single-attempt (best-effort reachability check).
# See orchestrator._build_attempt_chain (max_attempts=None preserves the full
# primary budget AND appends fallbacks unchanged).
_SPECIALIST_PROBE_MAX_ATTEMPTS = 1

# Sampling for a single specialist pass.
_TEMPERATURE = 0.2
# DeepSeek reasoning models count internal thinking against ``max_tokens``. The
# volume-profile specialist can exhaust a 2,048-token budget before emitting the
# required contract, so keep enough headroom for reasoning plus the report.
_MAX_TOKENS = 4096

# Reasoning-loop heuristic: a response that hit the COMPLETION-TOKEN cap (the
# truncation signal) AND never emitted the contract's ``=== READ ===`` marker is
# treated as a degenerate loop (the free-model failure mode the eval memory flags),
# not a usable finding. We key off completion_tokens vs the cap — NOT a raw char
# threshold a 2048-token response could never reach. ``_LOOP_TOKEN_FRACTION`` is the
# fraction of ``_MAX_TOKENS`` at/above which the response is "at the cap". A
# char-length fallback (for providers that don't report completion_tokens) uses a
# conservative chars-per-token estimate of the SAME cap, so it fires on a genuinely
# near-cap response rather than an unreachable multiple.
_READ_MARKER = "=== READ ==="
_LOOP_TOKEN_FRACTION = 0.98
_CHARS_PER_TOKEN = 4
# Char fallback: ~the cap × chars/token, scaled by the same fraction. Reachable by a
# real near-cap response (≈ _MAX_TOKENS × _CHARS_PER_TOKEN chars), unlike the old
# _MAX_TOKENS × 6 threshold which a 2048-token reply (~8k chars) could never hit.
_LOOP_CHAR_THRESHOLD = int(_MAX_TOKENS * _CHARS_PER_TOKEN * _LOOP_TOKEN_FRACTION)

# Phase 5 — per-specialist freshness/warmup doctrine. Each key's OWN evolution
# block is stamped with the suite's existing freshness/warmup meta (reuse
# context_engine._compute_freshness_meta, surfaced on ctx["_freshness_meta"]) so a
# warming/stale suite's shipped prompt DEFERs (the degrade doctrine lives in the
# specialist .md — no code branch). The map is specialist key → freshness-meta key.
_FRESHNESS_META_KEY: dict[str, str] = {
    "svi": "svi",
    "cumulative_delta": "delta",
    "liquidity": "heatmap",
    "volume_profile": "volume_profile",
    "large_trades": "large_trades",
    "options": "options",
}


def _defer_finding(
    key: str,
    failure_class: str,
    retry_count: int,
    raw: str,
    *,
    missing_cross_inputs: tuple[str, ...] = (),
) -> Finding:
    """Build the typed DEFER finding for a degraded specialist outcome.

    NEUTRAL bias, the key's NEUTRAL-equivalent STATE, STABLE trajectory,
    confidence 0.0, ``degraded=True`` and the supplied ``failure_class``. This is
    the guard's response — never another model call. ``missing_cross_inputs``
    carries the labels of any absent cross-reads (stamped for the no-call /
    degraded persistence audit).
    """
    return Finding(
        specialist_key=key,
        bias="NEUTRAL",
        state=DEFER_STATE[key],
        trajectory="STABLE",
        confidence=0.0,
        one_line=f"insufficient evidence ({failure_class})",
        report=None,
        primary_level=None,
        primary_level_role=None,
        degraded=True,
        missing_cross_inputs=missing_cross_inputs,
        retry_count=retry_count,
        failure_class=failure_class,
        raw=raw,
    )


@dataclass(frozen=True)
class SpecialistPanel:
    """The fused-input-ready bundle of one fan-out cycle's specialist findings.

    ``findings`` maps every specialist key → its ``Finding`` (a real finding or a
    typed DEFER); the panel ALWAYS carries all 6 keys (a timed-out / no-call key is
    a DEFER, never absent). ``panel_id`` is a fresh UUID per generation;
    ``cycle_id`` ties the panel to the generating loop's cycle; ``generated_at`` is
    the wall-clock epoch (seconds).

    Call accounting (for honest observability — see the Phase-7 gauges):
      * ``invoked_keys`` — keys that issued a real (paid) LLM invocation this cycle;
      * ``cache_hit_keys`` — keys served from the fresh full-input cache (0 calls);
      * ``no_call_keys`` — keys resolved without a call. For an LLM panel that is
        only ever a DEFER on a missing OWN input; a MECHANICAL panel resolves
        every key without a call, answered or not, and stamps all six (D14).
    The three partition the panel's keys by what each one COST, so they sum to
    the key count — this is call accounting, not an outcome tally, and reading
    ``no_call_keys`` as "the degraded ones" is what council F18 caught.
    A cache hit yields a NON-degraded finding but is NOT a call; a timed-out paid
    call yields a DEFER but IS a call — so ``len(invoked_keys)`` is the true call
    count, never ``count(non-degraded findings)``. ``latency_by_key`` carries each
    invoked key's wall-clock latency (ms) so persistence stops stamping one shared
    panel latency on every finding.
    """

    findings: dict[str, Finding]
    generated_at: float
    cycle_id: str
    panel_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    invoked_keys: tuple[str, ...] = ()
    cache_hit_keys: tuple[str, ...] = ()
    no_call_keys: tuple[str, ...] = ()
    latency_by_key: dict[str, float] = field(default_factory=dict)


class SpecialistRuntime:
    """Issues bounded per-specialist AI calls and guards their output.

    Reuses the orchestrator's ``_generate_text_with_fallback`` call-site (so the
    fallback chain + token/cost telemetry are shared) and the specialist
    provider/model/effort from ``ai_config``. Nothing here wires into the prod
    path; the runtime is only constructed behind ``AI_SPECIALIST_*`` flags.
    """

    def __init__(
        self,
        orchestrator: AIOrchestrator,
        ai_config,
        history_provider: SpecialistHistoryProvider | None = None,
        *,
        level_grid: float = 2.0,
    ) -> None:
        self._orchestrator = orchestrator
        self._history_provider = history_provider
        # Per-product co-location grid = heatmap.cluster_ticks × spec.tick_size
        # (council #11). Threaded into the cross-input adapters + the fusion panel
        # so ES/NQ confluence joins on their OWN grid, not GC's $2. Default 2.0
        # keeps GC + bare-constructed runtimes (tests) byte-identical.
        self._level_grid = level_grid
        self._provider = ai_config.specialist_provider
        self._model = ai_config.specialist_model
        self._fallback_models = self._parse_fallback_models(
            getattr(ai_config, "specialist_fallback_models", ())
        )
        self._reasoning_effort = ai_config.specialist_reasoning_effort
        self._timeout_seconds = float(ai_config.specialist_timeout_seconds)
        self._concurrency = max(1, int(getattr(ai_config, "specialist_concurrency", 3)))
        self._refresh_seconds = float(
            getattr(ai_config, "specialist_refresh_seconds", 300)
        )
        self._history_sessions = int(
            getattr(ai_config, "specialist_history_sessions", 5)
        )
        # Per-(instrument, session, key) in-memory ring buffer of rendered evolution
        # blocks (cap 6) — makes "session evolution" real with zero new persistence.
        # Keying by the FULL (instrument, session, key) tuple (not the bare key) is
        # the leak fix: the first ASIA prompt must not carry NEW_YORK history, and a
        # contract roll must not inject the prior instrument's narrative into a
        # different symbol's call. A fresh (instrument, session) starts an empty trail.
        self._evolution: dict[tuple[str, str, str], deque[str]] = {}
        # On-change cache: per key (cache_key, Finding, generated_at). Reused only
        # when the FULL-INPUT digest is unchanged AND the finding is fresher than
        # the refresh window.
        self._cache: dict[str, tuple[str, Finding, float]] = {}
        # Latest panel (cached for the shadow brief/signal prompts to read).
        self._latest_specialist_panel: SpecialistPanel | None = None

    async def probe_model(self) -> bool:
        """Bounded one-token startup probe of the specialist model/slug.

        Surfaces a bad OpenRouter slug (404) at startup rather than at the first
        panel. Issues a single short, low-token completion through the same
        fallback call-site (so the configured provider/model are exercised), with a
        short wall-clock bound. Returns True on a non-empty completion, False
        otherwise. Best-effort: never raises — a False is a warning, not a crash
        (the shadow path still runs and DEFERs if the model is genuinely dead).
        """
        try:
            result = await asyncio.wait_for(
                self._orchestrator._generate_text_with_fallback(
                    "Reply with the single token: OK.",
                    "OK?",
                    generation_type="Specialist:probe",
                    primary_provider=self._provider,
                    primary_model=self._model,
                    fallback_models=self._fallback_models,
                    temperature=0.0,
                    # Reasoning models (deepseek-v4-pro/flash) spend their
                    # internal thinking budget from max_tokens; 4 was enough for
                    # a single non-reasoning token but leaves NO room after
                    # reasoning, so the model emits empty content and the
                    # provider (correctly) treats it as a failure. 256 leaves
                    # reliable headroom for reasoning + the one-token answer
                    # across both reasoning and non-reasoning primaries.
                    max_tokens=256,
                    reasoning_effort=self._reasoning_effort,
                    top_p=None,
                    frequency_penalty=None,
                    max_attempts=_SPECIALIST_PROBE_MAX_ATTEMPTS,
                ),
                timeout=min(20.0, self._timeout_seconds),
            )
        except Exception as exc:
            logger.warning(
                "Specialist startup probe FAILED for model %s (%s) — the specialist "
                "shadow will DEFER until the slug/provider is reachable",
                self._model, exc,
            )
            return False
        ok = bool(result is not None and (result.content or "").strip())
        if ok:
            logger.info("Specialist startup probe OK (model=%s)", self._model)
        else:
            logger.warning(
                "Specialist startup probe returned EMPTY for model %s — verify the "
                "OpenRouter slug; the shadow will DEFER until it responds",
                self._model,
            )
        return ok

    async def _invoke_one(self, key: str, system: str, user: str) -> Finding:
        """Run ONE specialist call → ``Finding`` (typed DEFER on any degradation).

        Never raises. Takes the full fallback chain (``max_attempts=None`` →
        1 + PRIMARY_RETRIES primary attempts, then configured fallback models /
        cross-provider), matching the brief and signal paths. A typed DEFER is
        returned only after that whole chain is exhausted or the output is
        degenerate (empty / parse-fail / reasoning-loop).
        """
        if key not in DEFER_STATE:
            raise KeyError(f"unknown specialist key: {key!r}")

        try:
            result = await asyncio.wait_for(
                self._orchestrator._generate_text_with_fallback(
                    system,
                    user,
                    generation_type=f"Specialist:{key}",
                    primary_provider=self._provider,
                    primary_model=self._model,
                    fallback_models=self._fallback_models,
                    temperature=_TEMPERATURE,
                    max_tokens=_MAX_TOKENS,
                    reasoning_effort=self._reasoning_effort,
                    top_p=None,
                    frequency_penalty=None,
                ),
                timeout=self._timeout_seconds,
            )
        except asyncio.TimeoutError:
            logger.warning("Specialist %s timed out after %ss → DEFER", key, self._timeout_seconds)
            return _defer_finding(key, "timeout", retry_count=0, raw="")
        except Exception as exc:  # provider-chain exhaustion / unexpected error
            logger.warning("Specialist %s call failed (%s) → DEFER", key, exc)
            return _defer_finding(key, "error", retry_count=0, raw="")

        retry_count = self._retry_count(result)
        text = _strip_analysis_block(result.content or "")

        # Empty / whitespace-only output ⇒ DEFER(empty).
        if not text or not text.strip():
            return _defer_finding(key, "empty", retry_count=retry_count, raw=result.content or "")

        # Reasoning-loop heuristic: the response was TRUNCATED at the token cap (the
        # real loop signal) AND never emitted the contract marker ⇒ DEFER(loop).
        if self._hit_token_cap(result, text) and _READ_MARKER not in text:
            return _defer_finding(key, "loop", retry_count=retry_count, raw=result.content or "")

        finding = parse_finding(key, text)
        if finding is None:
            # Empty/degenerate (incomplete contract triple or out-of-enum STATE).
            return _defer_finding(key, "parse", retry_count=retry_count, raw=result.content or "")

        # Good output — stamp the provider-layer retry count onto the finding.
        if retry_count:
            finding = self._with_retry_count(finding, retry_count)
        return finding

    # ── Phase 3: bounded panel fan-out ───────────────────────────────────────
    async def generate_panel(self, ctx: dict, *, cycle_id: str | None = None) -> SpecialistPanel:
        """Fan the 6 specialists out into one ``SpecialistPanel``.

        For each key: append the rendered evolution block to its ring buffer,
        compute the FULL-INPUT cache key (own evolution block + ALL resolved
        cross-inputs + model slug + prompt-version hash + instrument + session),
        and either reuse a fresh cached finding (same digest, within the refresh
        window) or schedule a call. Scheduled calls run through an
        ``asyncio.Semaphore(self._concurrency)``, each ``asyncio.wait_for`` bounded,
        gathered with ``return_exceptions=True`` so one timeout/exception degrades
        ONLY that key (the panel never blocks). A missing OWN input ⇒ a no-call
        DEFER (no LLM call). The panel ALWAYS carries all 6 keys.
        """
        cycle = cycle_id or str(uuid.uuid4())
        instrument = ctx.get("instrument") or ""
        session = ctx.get("session") or ""
        now = time.time()

        # Prefetch the flag-gated wave-1 historical-context blocks once per cycle
        # (fail-open, each bounded). Empty dict when the lane is off ⇒ the composed
        # prompt is byte-identical to the flag-off path.
        history = await self._build_history(ctx)

        sem = asyncio.Semaphore(self._concurrency)
        plans: dict[str, dict] = {}
        scheduled: list[str] = []
        no_call_keys: list[str] = []
        cache_hit_keys: list[str] = []

        for key in SPECIALISTS:
            assembled = assemble_cross_inputs(
                key,
                ctx,
                instrument=instrument,
                level_grid=self._level_grid,
            )
            # Missing OWN input ⇒ deterministic no-call DEFER (cost + correctness).
            if assembled.no_call:
                no_call_keys.append(key)
                # EVICT any cached finding for this key. Absence of the own slice is
                # itself an owned-slice CHANGE: a live→missing→same-live sequence must
                # NOT reuse the pre-outage finding even when the recovered data hashes
                # byte-identically (the cache key would otherwise match and serve the
                # stale finding). Dropping the entry forces a fresh call on recovery.
                self._cache.pop(key, None)
                plans[key] = {
                    "finding": _defer_finding(
                        key, "no_call", retry_count=0, raw="",
                        missing_cross_inputs=assembled.missing,
                    ),
                }
                continue

            # Render + ring-buffer this cycle's evolution block (timestamp-stamped,
            # for the prompt's session-evolution trail). The cache key hashes the
            # WALL-CLOCK-FREE own-state digest (not the growing buffer, not the
            # timestamp) so a stable own state + stable cross-inputs reuses the
            # finding; a state change OR a cross-input flip invalidates it.
            own_block = self._render_evolution_block(key, ctx)
            buf = self._evolution.get((instrument, session, key))
            if buf is None:
                buf = deque(maxlen=_EVOLUTION_BUFFER_CAP)
                self._evolution[(instrument, session, key)] = buf
            buf.append(own_block)
            evolution = "\n---\n".join(buf)
            hist_block = history.get(key)
            cache_key = self._cache_key(
                key,
                self._state_digest(key, ctx),
                assembled.user,
                instrument,
                session,
                hist_block,
            )

            cached = self._cache.get(key)
            if (
                cached is not None
                and cached[0] == cache_key
                and (now - cached[2]) < self._refresh_seconds
            ):
                # Unchanged full key, fresh ⇒ reuse (0 calls). A cache hit is NOT a
                # call (it must not inflate the call gauge) even though it returns a
                # non-degraded finding.
                cache_hit_keys.append(key)
                plans[key] = {"finding": cached[1]}
                continue

            system = load_specialist_prompt(key)
            user = self._compose_user(
                evolution, assembled.user, assembled.missing, hist_block
            )
            plans[key] = {
                "schedule": True,
                "system": system,
                "user": user,
                "cache_key": cache_key,
                "missing": assembled.missing,
            }
            scheduled.append(key)

        latency_by_key: dict[str, float] = {}

        async def _run(key: str) -> Finding:
            async with sem:
                call_start = time.perf_counter()
                finding = await self._invoke_one(
                    key, plans[key]["system"], plans[key]["user"]
                )
            # Per-call wall-clock latency (ms) — a real, per-key measurement, not the
            # single shared panel latency stamped on every finding.
            latency_by_key[key] = (time.perf_counter() - call_start) * 1000.0
            missing = plans[key]["missing"]
            if missing:
                finding = replace(finding, missing_cross_inputs=missing)
            return finding

        results = await asyncio.gather(
            *(_run(key) for key in scheduled), return_exceptions=True
        )
        # gather returns one result per awaitable, in order — strict pins that
        # against a future refactor filtering one side and silently misaligning
        # every finding with the wrong specialist key.
        for key, result in zip(scheduled, results, strict=True):
            if isinstance(result, BaseException):
                # gather caught an unexpected error (never from _invoke_one, which
                # never raises) ⇒ DEFER, never blocks the panel.
                logger.warning("Specialist %s fan-out errored (%s) → DEFER", key, result)
                plans[key]["finding"] = _defer_finding(
                    key, "error", retry_count=0, raw="",
                    missing_cross_inputs=plans[key]["missing"],
                )
                continue
            finding = result
            plans[key]["finding"] = finding
            # Cache only NON-degraded findings so a transient DEFER never sticks.
            if not finding.degraded:
                self._cache[key] = (plans[key]["cache_key"], finding, now)

        findings = {key: plans[key]["finding"] for key in SPECIALISTS}
        # CODE-OWNED SVI warmup gate: when the freshness meta reports SVI warmup
        # incomplete (< 20 buckets) or a stalled volume clock, the SVI finding is
        # degraded to a WARMING DEFER REGARDLESS of what the model emitted. This
        # makes "flow only past WARMING_UP" a code invariant (fuse_flow_vote reads
        # svi.degraded) rather than relying on the model wording its own DEFER.
        svi_defer = self._svi_defer_class(ctx)
        if svi_defer:
            findings["svi"] = _defer_finding(
                "svi", svi_defer, retry_count=findings["svi"].retry_count or 0, raw=""
            )
        panel = SpecialistPanel(
            findings=findings,
            generated_at=now,
            cycle_id=cycle,
            invoked_keys=tuple(scheduled),
            cache_hit_keys=tuple(cache_hit_keys),
            no_call_keys=tuple(no_call_keys),
            latency_by_key=latency_by_key,
        )
        self._latest_specialist_panel = panel
        return panel

    async def _build_history(self, ctx: dict) -> dict[str, str | None]:
        """Prefetch the wave-1 ``<historical_context>`` blocks (fail-open, bounded).

        Returns ``{suite: block-or-None}`` for the wave-1 suites present in the
        roster. No provider wired ⇒ empty dict (byte-identical flag-off prompt).
        Each ``build_block`` is wrapped in ``asyncio.wait_for(..., 1.0)`` and any
        timeout/exception degrades that suite to ``None`` (the panel never blocks).
        """
        if self._history_provider is None:
            return {}
        suites = [k for k in SPECIALISTS if k in WAVE1_SUITES]
        hist_ctx = HistoryQueryContext(
            instrument=ctx.get("instrument") or "",
            spot=current_price_from_context(ctx),
            session_date=self._session_date(ctx),
            k_sessions=self._history_sessions,
        )

        async def _one(suite: str) -> str | None:
            try:
                return await asyncio.wait_for(
                    self._history_provider.build_block(suite, hist_ctx), timeout=1.0
                )
            except Exception:
                return None

        results = await asyncio.gather(*(_one(s) for s in suites))
        return dict(zip(suites, results, strict=True))  # gather preserves count+order

    @staticmethod
    def _session_date(ctx: dict):
        """CME trading date of the cycle (from ctx['timestamp'], else now).

        The GC session rolls at 18:00 ET, so an evening cycle belongs to the next
        calendar day's trading date (e.g. Sunday-evening data is Monday's session).
        """
        raw = ctx.get("timestamp")
        stamp = None
        if isinstance(raw, str):
            try:
                stamp = datetime.fromisoformat(raw)
            except ValueError:
                stamp = None
        if stamp is None:
            stamp = datetime.now(timezone.utc)
        if stamp.tzinfo is None:
            stamp = stamp.replace(tzinfo=timezone.utc)
        et = stamp.astimezone(ET_TZ)
        if et.hour >= 18:
            return et.date() + timedelta(days=1)
        return et.date()

    @staticmethod
    def _svi_defer_class(ctx: dict) -> str | None:
        """The ``failure_class`` SVI must defer with, or None when it can vote.

        Reads ``ctx['_freshness_meta']['svi']`` (built by
        ``context_engine._compute_freshness_meta``): warmup ``incomplete`` OR a
        non-``live`` (stalled volume clock) freshness ⇒ the SVI flow leg cannot
        carry a vote yet. Absent meta ⇒ not gated (degrade lives in the prompt).

        The two arms report SEPARATELY. They both used to emit ``warmup``,
        which made them indistinguishable in ``staging_specialist_findings`` —
        so the effect of changing either could never be evaluated after the
        fact. They also have completely different remedies: ``warmup`` means
        the tracker keeps resetting (a feed-stability problem), ``stale_clock``
        means the volume clock is not advancing (a threshold/tape problem).
        """
        meta = ctx.get("_freshness_meta")
        if not isinstance(meta, dict):
            return None
        svi = meta.get("svi")
        if not isinstance(svi, dict):
            return None
        if svi.get("warmup") == "incomplete":
            return "warmup"
        freshness = svi.get("freshness")
        if freshness is not None and freshness != "live":
            return "stale_clock"
        return None

    def _cache_key(
        self,
        key: str,
        own_state: str,
        cross_inputs: str,
        instrument: str,
        session: str,
        history: str | None = None,
    ) -> str:
        """FULL-INPUT digest: own state + ALL cross-inputs + model + prompt + slug.

        Including the resolved cross-inputs is the fix for the stale-cross-input
        bug — a reward_check flip (DIVERGENT→ALIGNED) changes ``cross_inputs`` and
        therefore the key, invalidating the cached finding. ``own_state`` is the
        WALL-CLOCK-FREE own-state digest so a stable state reuses across cycles.
        The history block is hashed too so changed historical evidence forces a
        fresh read (``None`` when the lane is off ⇒ no effect on the key).
        """
        prompt_version = self._prompt_version(key)
        parts = "\x1f".join(
            (
                key,
                own_state,
                cross_inputs,
                self._model,
                prompt_version,
                instrument,
                session,
                history or "",
            )
        )
        return hashlib.sha256(parts.encode("utf-8")).hexdigest()

    @staticmethod
    def _prompt_version(key: str) -> str:
        """A stable hash of the tracked prompt body (its version fingerprint)."""
        return hashlib.sha256(load_specialist_prompt(key).encode("utf-8")).hexdigest()[:16]

    @staticmethod
    def _own_payload(key: str, ctx: dict) -> dict[str, object]:
        """The key's FULL owned-suite payload (cache + render substrate).

        Returns an ordered dict for EVERY own-suite ctx key the specialist owns
        (``OWN_PAYLOAD_KEYS[key]``), leading with the ``OWN_INPUT`` gate field.
        This is the regression fix: several keys own MORE than one ctx field —
        liquidity owns the book + heatmap dynamics/targets/removed levels + COB +
        level-reaction + its absorption sub-stream; options owns hedging + the
        options snapshot + the 0DTE sub-view — and the single-field render/digest
        starved their prompts of contractually-required data and missed own-suite
        changes for the cache.
        """
        payload_keys = OWN_PAYLOAD_KEYS.get(key) or (OWN_INPUT.get(key, key),)
        return {field: ctx.get(field) for field in payload_keys}

    @staticmethod
    def _state_digest(key: str, ctx: dict) -> str:
        """Wall-clock-FREE projection of the key's FULL owned payload + freshness.

        Excludes the timestamp so a stable own state reuses across cycles; changes
        the moment ANY of the key's owned ctx fields OR its freshness/warmup metadata
        changes. The leading substrate is ``repr(ctx[OWN_INPUT[key]])`` (the gate
        field) followed by the remaining owned fields, so a change to ANY owned field
        — not just the single gate field — invalidates the on-change cache (the
        single-field digest missed e.g. a heatmap-regime flip with unchanged key
        levels). See ``_own_payload`` for the per-key substrate.

        Freshness is part of the digest because a live→stale transition (or a
        warmup→incomplete flip) with UNCHANGED indicator data must invalidate the
        cached finding: a stale suite's shipped prompt DEFERs, so reusing the prior
        healthy finding would let a stale suite stay votable. Hashing freshness here
        forces a cache miss on the transition (the SVI warmup gate is the additional
        code-owned backstop for the flow leg).
        """
        own = "\x1d".join(
            f"{field}={value!r}"
            for field, value in SpecialistRuntime._own_payload(key, ctx).items()
        )
        return own + "\x1e" + SpecialistRuntime._freshness_digest(key, ctx)

    @staticmethod
    def _freshness_digest(key: str, ctx: dict) -> str:
        """Normalised freshness/warmup projection for the key's suite (cache substrate).

        Reads ``ctx['_freshness_meta'][<suite>]`` (the same meta the evolution block
        is stamped with) and projects the load-bearing staleness fields
        (``freshness`` / ``warmup`` / ``coverage_complete``) into a stable string.
        Absent meta ⇒ empty string (no invalidation signal — degrade lives in the
        prompt).
        """
        meta_key = _FRESHNESS_META_KEY.get(key)
        if meta_key is None:
            return ""
        meta = ctx.get("_freshness_meta")
        if not isinstance(meta, dict):
            return ""
        suite = meta.get(meta_key)
        if not isinstance(suite, dict):
            return ""
        return "|".join(
            f"{field}={suite.get(field)}"
            for field in ("freshness", "warmup", "coverage_complete")
            if suite.get(field) is not None
        )

    @staticmethod
    def _render_evolution_block(key: str, ctx: dict) -> str:
        """Render the key's OWN evolution snapshot for this cycle (prompt trail).

        A compact, timestamp-stamped projection of the key's FULL owned-suite payload
        (every field in ``OWN_PAYLOAD_KEYS[key]``, leading with the gate field) —
        enough to make the ring buffer a real session-evolution trail AND to hand the
        specialist every own-suite field its shipped contract requires (liquidity's
        dynamics/targets/regime/level-reaction/COB + absorption sub-stream; options'
        snapshot + 0DTE). The full rich render is still the specialist's job inside
        the prompt; this is the digest substrate + the own-data transport.

        Phase 5: the block is stamped with the suite's freshness/warmup meta so a
        warming/stale suite's shipped prompt DEFERs (the doctrine lives in the .md).
        """
        ts = ctx.get("timestamp") or ""
        payload = SpecialistRuntime._own_payload(key, ctx)
        stamp = SpecialistRuntime._freshness_stamp(key, ctx)
        body = "".join(
            f'<field name="{field}">{value!r}</field>' for field, value in payload.items()
        )
        return f"<evolution key=\"{key}\" ts=\"{ts}\"{stamp}>{body}</evolution>"

    @staticmethod
    def _freshness_stamp(key: str, ctx: dict) -> str:
        """Build the freshness/warmup XML attribute string for a key's block.

        Reuses ``ctx['_freshness_meta']`` (built by
        ``context_engine._compute_freshness_meta``). Surfaces ``freshness`` always,
        and ``warmup`` / ``coverage_complete`` when the suite reports them. An empty
        string when the key has no freshness meta (e.g. a suite the meta omits this
        cycle) — the prompt then degrades on own-fields alone.
        """
        meta_key = _FRESHNESS_META_KEY.get(key)
        if meta_key is None:
            return ""
        meta = ctx.get("_freshness_meta")
        if not isinstance(meta, dict):
            return ""
        suite = meta.get(meta_key)
        if not isinstance(suite, dict):
            return ""
        attrs: list[str] = []
        freshness = suite.get("freshness")
        if freshness is not None:
            attrs.append(f' freshness="{freshness}"')
        warmup = suite.get("warmup")
        if warmup is not None:
            attrs.append(f' warmup="{warmup}"')
        coverage = suite.get("coverage_complete")
        if coverage is not None:
            attrs.append(f' coverage_complete="{str(coverage).lower()}"')
        return "".join(attrs)

    @staticmethod
    def _compose_user(
        evolution: str,
        cross_inputs: str,
        missing: tuple[str, ...],
        history: str | None = None,
    ) -> str:
        """Assemble the per-specialist user prompt: evolution buffer + cross-inputs.

        When a ``<historical_context>`` block is present it is spliced AFTER the
        session-evolution trail and BEFORE the cross-inputs. When absent (lane off
        or no data) the output is byte-identical to the flag-off path.
        """
        parts = [
            "<session_evolution cap=\"6\">",
            evolution,
            "</session_evolution>",
        ]
        if history:
            parts.append(history)
        parts.append(cross_inputs)
        return "\n".join(parts)

    @staticmethod
    def _hit_token_cap(result, text: str) -> bool:
        """True when the response was truncated at the completion-token cap.

        Primary signal: ``completion_tokens`` from the provider usage at/above
        ``_LOOP_TOKEN_FRACTION × _MAX_TOKENS`` (a finish_reason of ``length`` would
        be ideal, but the provider layer does not surface it on
        ``BriefGenerationResult``). Fallback (for providers that report 0
        completion_tokens): a char length at/above ``_LOOP_CHAR_THRESHOLD`` — a
        REACHABLE near-cap length, not the old unreachable _MAX_TOKENS×6 multiple.
        """
        completion = int(getattr(result, "completion_tokens", 0) or 0)
        if completion >= _LOOP_TOKEN_FRACTION * _MAX_TOKENS:
            return True
        if completion == 0 and len(text) >= _LOOP_CHAR_THRESHOLD:
            return True
        return False

    @staticmethod
    def _retry_count(result) -> int:
        """Best-effort primary-retry count from the provider-layer result.

        The fallback layer does not expose a per-attempt counter; a non-empty
        ``fallback_alert`` means the primary was exhausted (its full
        ``max_attempts`` budget was spent) before a fallback succeeded. We surface
        that as the retry signal; a clean primary success is 0.
        """
        return 1 if getattr(result, "fallback_alert", None) else 0

    @staticmethod
    def _with_retry_count(finding: Finding, retry_count: int) -> Finding:
        return replace(finding, retry_count=retry_count)

    @staticmethod
    def _parse_fallback_models(value) -> tuple[str, ...]:
        if isinstance(value, str):
            return tuple(part.strip() for part in value.split(",") if part.strip())
        if isinstance(value, (tuple, list)):
            return tuple(str(part).strip() for part in value if str(part).strip())
        return ()
