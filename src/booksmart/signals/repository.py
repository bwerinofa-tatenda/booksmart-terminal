"""Async repository for AI-generated signals stored in ``booksmart_data``."""

from __future__ import annotations

import json
import logging
import re
from datetime import datetime, timedelta, timezone
from typing import TYPE_CHECKING

from sqlalchemy import and_, func, or_, select

from ..core.booksmart_data import bd_degraded, bd_ready, get_bd_session
from ..core.booksmart_data_models import (
    BdSignalModel as SignalModel,
)
from ..core.booksmart_data_models import (
    StagingFusionPanelModel,
    StagingMarketBriefModel,
    StagingMechDirectiveModel,
    StagingSignalAttemptModel,
    StagingSignalModel,
    StagingSpecialistFindingModel,
)
from ..products.registry import get_active_product
from .product_scope import product_scope

if TYPE_CHECKING:  # `save_staging_mech_directive`'s annotation only — importing
    # booksmart.ai at runtime from a signals-layer repository would invert the
    # dependency direction (ai imports signals, not the other way round).
    from ..ai.mech_directive import MechDirective

logger = logging.getLogger(__name__)

# Keyset-page size for the streaming staging readers — bounds each query so a
# growing table is never loaded whole (options-sqlite-unbounded-no-purge).
_STREAM_BATCH = 1000


async def save_signal(signal: dict) -> int:
    """Persist a signal dict and return its row id.

    A missing ``instrument`` falls back to the active product's root rather than
    to ``""``: an empty instrument is a row that no product-scoped read can ever
    match (see :mod:`.product_scope`), i.e. a signal that is persisted and
    simultaneously invisible. The root is the weakest honest answer — we know
    which process wrote the row even when the payload lost its contract.
    """
    if not bd_ready():
        bd_degraded("save_signal")
        return 0
    async with get_bd_session() as db:
        model = SignalModel(
            instrument=signal.get("instrument") or get_active_product().root_symbol,
            signal_type=signal.get("signal_type", "NO_SIGNAL"),
            confidence=signal.get("confidence"),
            trigger=signal.get("trigger"),
            signal_code=signal.get("id"),
            payload=signal,
            generated_at=datetime.now(timezone.utc),
        )
        db.add(model)
        await db.flush()
        signal_id = model.id
    logger.debug("Saved signal id=%d type=%s", signal_id, signal.get("signal_type"))
    return signal_id


async def update_signal_payload(signal: dict) -> bool:
    """Re-persist the payload of an already-saved signal, keyed on its in-memory id.

    ``save_signal`` stores an opaque JSON snapshot once, at emission, when every
    target is ``hit=False`` and ``status=ACTIVE``. The runtime lifecycle
    (``check_signal_levels``) then mutates ``targets[*].hit`` / ``status`` on the
    in-memory dict only. Without writing those mutations back, a container
    restart rehydrates the stale emit-time snapshot and a stopped-out signal
    re-activates / hit targets re-fire. This updates the persisted row's
    ``payload`` (and ``signal_type`` so an INVALIDATED row stays loadable/visible)
    to the current dict.

    The match is on the ``signal_code`` column — the human-readable id the
    publisher used — not the autoincrement DB row id (which is unrelated).
    ``signal_code`` is indexed but NOT unique-constrained, and it carries no
    product component (``060726NY3`` and nothing else), so with the sequence
    counter now per-product the SAME code is expected to exist for GC, ES and NQ
    in one session. Matching on the code alone would therefore let one product's
    lifecycle update overwrite another product's payload — the scope predicate is
    what keeps this write on its own product's rows. It is taken from the
    signal's own ``instrument`` so the update follows the row it came from, and
    falls back to the active product when the payload has none.

    Within one product a single in-memory id maps to exactly one persisted row;
    the most recent is updated if duplicates ever exist. Best-effort: returns
    ``True`` on a write, ``False`` if no row matched or on any error (the caller
    must not break the feed loop).
    """
    signal_id = signal.get("id")
    if not isinstance(signal_id, str) or not signal_id:
        return False
    if not bd_ready():
        bd_degraded("update_signal_payload")
        return False
    try:
        async with get_bd_session() as db:
            row: SignalModel | None = (
                (
                    await db.execute(
                        select(SignalModel)
                        .where(
                            SignalModel.signal_code == signal_id,
                            *product_scope(SignalModel.instrument, signal.get("instrument")),
                        )
                        .order_by(SignalModel.generated_at.desc())
                    )
                )
                .scalars()
                .first()
            )
            if row is None:
                return False
            row.payload = signal
            row.signal_type = signal.get("signal_type", row.signal_type)
        return True
    except Exception:  # pragma: no cover — defensive, must never raise
        logger.warning("update_signal_payload failed for id=%s", signal_id, exc_info=True)
        return False


async def get_latest_signal(instrument: str | None = None) -> dict | None:
    """Return this product's most recent signal as a dict, or None.

    Scoped because the caller that matters is the orchestrator's directional
    cooldown restore (``_rehydrate_directional_cooldown``), which keys the
    cooldown anchor on the LOADED row's instrument: unscoped, GC's process could
    boot and anchor its cooldown on an ES emission.
    """
    if not bd_ready():
        bd_degraded("get_latest_signal")
        return None
    async with get_bd_session() as db:
        row: SignalModel | None = (
            (
                await db.execute(
                    select(SignalModel)
                    .where(*product_scope(SignalModel.instrument, instrument))
                    .order_by(SignalModel.generated_at.desc())
                )
            )
            .scalars()
            .first()
        )
        if row is None:
            return None
        return _row_to_dict(row)


async def load_active_signals(max_age_hours: int = 24, instrument: str | None = None) -> list[dict]:
    """Return decoded payloads of this product's recently-emitted ACTIVE signals.

    Filters the ``signals`` table to rows whose ``payload`` status is ACTIVE
    and that were generated within ``max_age_hours`` of now. Used by
    ``AIOrchestrator.rehydrate_active_signals`` on boot so the TARGET_HIT /
    STOP_HIT lifecycle survives a container restart (deploys always restart
    containers and ``_active_signals`` is in-memory only).

    Each returned dict is the full signal payload as it was persisted (entry /
    stop / targets included). The ``signals`` table itself only filters on
    emission — ``signal_type`` LONG / SHORT — so NO_SIGNAL rows are excluded
    here too.

    Product-scoped: ``rehydrate_active_signals`` keys ``_active_signals`` by
    ``signal_code``, which has no product component, so an unscoped load lets a
    sibling product's entry occupy this product's slot for the same code and the
    real one is silently dropped from the lifecycle.

    Best-effort and defensive: a missing table, unreadable payload, or any
    query error yields ``[]`` rather than raising (rehydration must never break
    boot).
    """
    cutoff = datetime.now(timezone.utc) - timedelta(hours=max_age_hours)
    if not bd_ready():
        bd_degraded("load_active_signals")
        return []
    try:
        async with get_bd_session() as db:
            rows: list[SignalModel] = (
                (
                    await db.execute(
                        select(SignalModel)
                        .where(
                            SignalModel.generated_at >= cutoff,
                            SignalModel.signal_type.in_(("LONG", "SHORT")),
                            *product_scope(SignalModel.instrument, instrument),
                        )
                        .order_by(SignalModel.generated_at.asc())
                    )
                )
                .scalars()
                .all()
            )
    except Exception:  # pragma: no cover — defensive (missing table etc.)
        logger.warning("load_active_signals query failed", exc_info=True)
        return []

    payloads: list[dict] = []
    for row in rows:
        payload = row.payload
        if not isinstance(payload, dict):
            continue
        if payload.get("status") != "ACTIVE":
            continue
        payloads.append(payload)
    return payloads


async def count_signals_for_session(prefix: str, instrument: str | None = None) -> int:
    """Count THIS PRODUCT's signals whose ``signal_code`` starts with ``prefix``.

    ``prefix`` is the ``DDMMYY``+session string (e.g. ``050626NY``); the running
    per-session sequence is this count + 1. Counts on the ``signal_code`` column
    so a restart never resets the sequence (the persisted rows ARE the counter).

    The product scope makes the counter PER-PRODUCT. Unscoped, the three
    processes shared one sequence over a table they all write, so GC's second
    signal of a session could be numbered ``5`` because ES and NQ had emitted
    three between them — the gaps read as lost signals, and the number no longer
    means "the Nth signal of this session on this product". Signal codes carry no
    product component and do not need one: each product has its own Telegram
    group, its own WS endpoint and its own bot, so the code is only ever read
    inside a context that already fixes the product. Row identity stays the
    ``signals.id`` autoincrement PK, which is globally unique regardless.

    Best-effort and defensive: a missing table or any query error logs a warning
    and returns 0 (sequence then restarts at 1 rather than breaking the loop).
    """
    if not bd_ready():
        bd_degraded("count_signals_for_session")
        return 0
    try:
        async with get_bd_session() as db:
            return int(
                (
                    await db.execute(
                        select(func.count())
                        .select_from(SignalModel)
                        .where(
                            SignalModel.signal_code.like(f"{prefix}%"),
                            *product_scope(SignalModel.instrument, instrument),
                        )
                    )
                ).scalar_one()
            )
    except Exception:  # pragma: no cover — defensive (missing table etc.)
        logger.warning("count_signals_for_session query failed prefix=%s", prefix, exc_info=True)
        return 0


_SESSION_PREFIX_RE = re.compile(r"^(\d{6}(?:ASIA|LON|NY|OFF))\d+$")


async def list_signal_sessions(limit: int = 50, instrument: str | None = None) -> list[dict]:
    """Distinct signal sessions (``DDMMYY``+abbrev groups) for this product, newest first.

    ``signals`` has no session/date columns, so the grouping is derived by
    parsing ``signal_code`` (``DDMMYY`` + ASIA/LON/NY/OFF + sequence). Each
    entry is ``{session, count, latest}`` where ``latest`` is the
    most recent ``generated_at`` (ISO-8601). Powers the Signal Lab selector.
    Raises on real DB errors (not swallowed to ``[]``).

    Product-scoped: each product process serves its own WS endpoint
    (``/ws/gc``, ``/ws/es``, ``/ws/nq``), so an unscoped listing put all three
    products' sessions — and their summed counts — behind every product's tab.
    """
    if not bd_ready():
        bd_degraded("list_signal_sessions")
        return []
    async with get_bd_session() as db:
        rows: list[SignalModel] = (
            (
                await db.execute(
                    select(SignalModel)
                    .where(
                        SignalModel.signal_code.isnot(None),
                        *product_scope(SignalModel.instrument, instrument),
                    )
                    .order_by(SignalModel.generated_at.desc())
                )
            )
            .scalars()
            .all()
        )
    sessions: dict[str, dict] = {}
    for row in rows:  # newest-first → the first occurrence is the latest
        match = _SESSION_PREFIX_RE.match(row.signal_code or "")
        if match is None:
            continue
        key = match.group(1)
        entry = sessions.get(key)
        if entry is None:
            sessions[key] = {
                "session": key,
                "count": 1,
                "latest": row.generated_at.isoformat() if row.generated_at else None,
            }
        else:
            entry["count"] += 1
    return list(sessions.values())[:limit]


async def list_signals(session: str, limit: int = 100, instrument: str | None = None) -> list[dict]:
    """This product's recent signals for a session group (``signal_code`` prefix),
    newest first, as row dicts. The caller normalizes to the wire summary shape
    (status read from the payload, not the row ``signal_type``).

    Product-scoped for the same reason as :func:`list_signal_sessions`, and more
    sharply: with a per-product sequence the same ``signal_code`` exists on more
    than one product, so an unscoped list showed duplicate ids in one view.
    """
    if not bd_ready():
        bd_degraded("list_signals")
        return []
    async with get_bd_session() as db:
        rows: list[SignalModel] = (
            (
                await db.execute(
                    select(SignalModel)
                    .where(
                        SignalModel.signal_code.like(f"{session}%"),
                        *product_scope(SignalModel.instrument, instrument),
                    )
                    .order_by(SignalModel.generated_at.desc())
                    .limit(limit)
                )
            )
            .scalars()
            .all()
        )
        return [_row_to_dict(r) for r in rows]


async def get_signal_by_code(code: str, instrument: str | None = None) -> dict | None:
    """Return this product's full signal row dict for a ``signal_code``, or None.

    Scoped because ``signal_code`` is not unique across products: the Signal Lab
    detail view asking for ``060726NY3`` on the ES tab must not be served GC's
    row because GC happened to write it later.
    """
    if not bd_ready():
        bd_degraded("get_signal_by_code")
        return None
    async with get_bd_session() as db:
        row: SignalModel | None = (
            (
                await db.execute(
                    select(SignalModel)
                    .where(
                        SignalModel.signal_code == code,
                        *product_scope(SignalModel.instrument, instrument),
                    )
                    .order_by(SignalModel.generated_at.desc())
                )
            )
            .scalars()
            .first()
        )
        return _row_to_dict(row) if row is not None else None


def _row_to_dict(row: SignalModel) -> dict:
    return {
        "id": row.id,
        "instrument": row.instrument,
        "signal_type": row.signal_type,
        "confidence": row.confidence,
        "trigger": row.trigger,
        "payload": row.payload if row.payload is not None else {},
        "generated_at": row.generated_at,
    }


# ---------------------------------------------------------------------------
# Shadow "staging" signals — a parallel copy of the prod signals table on its
# own ``staging_signals`` table. Written only by the shadow orchestrator; the
# prod signal path never touches these. Every row carries panel_id / cycle_id so
# the specialist-runtime lineage join (panel → findings → brief → attempts →
# signals) is connected. ``signal_stream`` distinguishes the paired control
# (prod raw-data directive) from the specialist (fused brief).


async def save_staging_signal(
    signal: dict,
    *,
    cycle_id: str | None = None,
    panel_id: str | None = None,
    signal_stream: str | None = None,
) -> int:
    """Persist a shadow signal dict to ``staging_signals`` and return its row id.

    ``cycle_id`` / ``panel_id`` / ``signal_stream`` carry the specialist-runtime
    lineage (Phase 6d) when the signal was generated inside a specialist shadow
    cycle; all default ``None`` so the plain shadow path is unchanged.

    The ``instrument`` fallback matches :func:`save_signal`: the active product's
    root, never ``""``, so the row stays visible to product-scoped reads.
    """
    if not bd_ready():
        bd_degraded("save_staging_signal")
        return 0
    async with get_bd_session() as db:
        model = StagingSignalModel(
            instrument=signal.get("instrument") or get_active_product().root_symbol,
            signal_type=signal.get("signal_type", "NO_SIGNAL"),
            confidence=signal.get("confidence"),
            trigger=signal.get("trigger"),
            signal_code=signal.get("id"),
            payload=signal,
            generated_at=datetime.now(timezone.utc),
            cycle_id=cycle_id,
            panel_id=panel_id,
            signal_stream=signal_stream,
        )
        db.add(model)
        await db.flush()
        signal_id = model.id
    logger.debug("Saved staging signal id=%d type=%s", signal_id, signal.get("signal_type"))
    return signal_id


async def update_staging_signal_payload(signal: dict) -> bool:
    """Re-persist a shadow signal's payload, keyed on its ``signal_code``.

    Mirror of :func:`update_signal_payload` operating on
    :class:`StagingSignalModel`, product scope included — and it matters more
    here, not less: ES and NQ run their emission in SHADOW, so this table is
    where two of the three products actually live, and staging codes repeat by
    design (a suppressed LONG/SHORT writes an attempt row but no signal row, so
    the next signal reuses its sequence). Best-effort: returns ``True`` on a
    write, ``False`` if no row matched or on any error.
    """
    signal_id = signal.get("id")
    if not isinstance(signal_id, str) or not signal_id:
        return False
    if not bd_ready():
        bd_degraded("update_staging_signal_payload")
        return False
    try:
        async with get_bd_session() as db:
            row: StagingSignalModel | None = (
                (
                    await db.execute(
                        select(StagingSignalModel)
                        .where(
                            StagingSignalModel.signal_code == signal_id,
                            *product_scope(StagingSignalModel.instrument, signal.get("instrument")),
                        )
                        .order_by(StagingSignalModel.generated_at.desc())
                    )
                )
                .scalars()
                .first()
            )
            if row is None:
                return False
            row.payload = signal
            row.signal_type = signal.get("signal_type", row.signal_type)
        return True
    except Exception:  # pragma: no cover — defensive, must never raise
        logger.warning("update_staging_signal_payload failed for id=%s", signal_id, exc_info=True)
        return False


async def load_active_staging_signals(
    max_age_hours: int = 24, instrument: str | None = None
) -> list[dict]:
    """Return this product's ACTIVE shadow-signal payloads from ``staging_signals``.

    Mirror of :func:`load_active_signals` operating on
    :class:`StagingSignalModel`, product scope included. Best-effort: any
    query/parse error yields ``[]``.
    """
    cutoff = datetime.now(timezone.utc) - timedelta(hours=max_age_hours)
    if not bd_ready():
        bd_degraded("load_active_staging_signals")
        return []
    try:
        async with get_bd_session() as db:
            rows: list[StagingSignalModel] = (
                (
                    await db.execute(
                        select(StagingSignalModel)
                        .where(
                            StagingSignalModel.generated_at >= cutoff,
                            StagingSignalModel.signal_type.in_(("LONG", "SHORT")),
                            *product_scope(StagingSignalModel.instrument, instrument),
                        )
                        .order_by(StagingSignalModel.generated_at.asc())
                    )
                )
                .scalars()
                .all()
            )
    except Exception:  # pragma: no cover — defensive (missing table etc.)
        logger.warning("load_active_staging_signals query failed", exc_info=True)
        return []

    payloads: list[dict] = []
    for row in rows:
        payload = row.payload
        if not isinstance(payload, dict):
            continue
        if payload.get("status") != "ACTIVE":
            continue
        payloads.append(payload)
    return payloads


async def count_staging_signals_for_session(prefix: str, instrument: str | None = None) -> int:
    """Count THIS PRODUCT's ``staging_signals`` whose ``signal_code`` starts with ``prefix``.

    Mirror of :func:`count_signals_for_session` operating on
    :class:`StagingSignalModel`, so the shadow sequence is per-product too. Both
    counters have to move together: ES and NQ emit through the shadow path, so
    scoping only the live one would leave the collision in place for exactly the
    two products that have it. Best-effort: any query error returns 0.
    """
    if not bd_ready():
        bd_degraded("count_staging_signals_for_session")
        return 0
    try:
        async with get_bd_session() as db:
            return int(
                (
                    await db.execute(
                        select(func.count())
                        .select_from(StagingSignalModel)
                        .where(
                            StagingSignalModel.signal_code.like(f"{prefix}%"),
                            *product_scope(StagingSignalModel.instrument, instrument),
                        )
                    )
                ).scalar_one()
            )
    except Exception:  # pragma: no cover — defensive (missing table etc.)
        logger.warning(
            "count_staging_signals_for_session query failed prefix=%s", prefix, exc_info=True
        )
        return 0


# ---------------------------------------------------------------------------
# Specialist-runtime lineage (Phase 6a/6b/6c). These tables keep their historic
# ``staging_*`` names, but production live-bias cycles write here too
# (cycle_mode="live_bias"). Every row carries panel_id / cycle_id so the lineage
# join (panel → findings → brief → attempts → signals) is connected.


async def save_staging_specialist_findings(
    panel,
    *,
    latency_ms: int | None = None,
    provider: str | None = None,
    model: str | None = None,
    instrument: str | None = None,
) -> int:
    """Persist every Finding in a ``SpecialistPanel`` to ``staging_specialist_findings``.

    Returns the number of rows written. Best-effort: any error is logged and 0
    returned (the live/shadow path never raises into the loop).
    """
    if not bd_ready():
        bd_degraded("save_staging_specialist_findings")
        return 0
    try:
        now = datetime.now(timezone.utc)
        written = 0
        # Per-call latency from the runtime (invoked keys only); cache-hit / no-call
        # keys made no call, so they carry no per-call latency. Fall back to the
        # whole-panel latency only when no per-key map is present (older panels).
        latency_by_key = getattr(panel, "latency_by_key", None) or {}
        async with get_bd_session() as db:
            for key, finding in panel.findings.items():
                row_latency = latency_by_key.get(key)
                if row_latency is not None:
                    row_latency = int(row_latency)
                elif not latency_by_key:
                    row_latency = latency_ms
                db.add(
                    StagingSpecialistFindingModel(
                        panel_id=panel.panel_id,
                        cycle_id=panel.cycle_id,
                        instrument=instrument,
                        specialist_key=key,
                        bias=finding.bias,
                        state=finding.state,
                        trajectory=finding.trajectory,
                        confidence=finding.confidence,
                        one_line=finding.one_line,
                        report=finding.report,
                        primary_level=finding.primary_level,
                        primary_level_role=finding.primary_level_role,
                        degraded=finding.degraded,
                        failure_class=finding.failure_class,
                        retry_count=finding.retry_count,
                        missing_cross_inputs=",".join(finding.missing_cross_inputs) or None,
                        latency_ms=row_latency,
                        provider=provider,
                        model=model,
                        generated_at=now,
                        raw=finding.raw or None,
                    )
                )
                written += 1
        logger.debug("Saved %d staging specialist findings panel_id=%s", written, panel.panel_id)
        return written
    except Exception:  # pragma: no cover — defensive, must never raise
        logger.warning("save_staging_specialist_findings failed", exc_info=True)
        return 0


# Which flow-vote doctrine produced a persisted ``flow_vote`` blob. Bump this
# whenever a change alters what an ``agreement`` value MEANS, so rows stay
# comparable across the change.
#   absent  pre-F1. A present healthy NEUTRAL leg VETOED the sibling's vote.
#   2       F1 + B1 (2026-08-17). A present healthy leg reading NEUTRAL abstains,
#           unless its state is a counter-state (cumulative_delta DIVERGENT, svi
#           ABSORBING), which collapses the panel and cannot carry a lone vote.
_FLOW_DOCTRINE = 2


async def save_staging_fusion_panel(
    fusion,
    *,
    cycle_id: str | None = None,
    cycle_mode: str | None = None,
    instrument: str | None = None,
    findings_parity=None,
    findings_in_force: bool | None = None,
) -> int:
    """Persist a ``FusionPanel`` to ``staging_fusion_panels``; return the row id (-1 on error).

    Decision-8 (P3) A/B logging rides the existing ``flow_vote`` JSON blob (Text — no
    migration): an ``advisory`` flag marks the NON-counting EMERGING lean so the A/B
    query can isolate EMERGING events by their persisted ``direction`` + ``generated_at``
    (timestamp) + ``cycle_id`` (joined via the COHERENT follow-through cycle by the
    reconstructor). Subsequent-
    COHERENT follow-through + the resulting-signal link are resolved by
    :func:`reconstruct_emerging_ab_outcomes` — the concrete decision-8 A/B artifact —
    which walks later rows (each persists agreement/direction/timestamp/cycle_id) and
    joins ``cycle_id`` to ``staging_signals``, so no synchronous back-reference or extra
    column is needed. Every EMERGING write also emits a greppable
    breadcrumb (carrying the persisted ``row_id`` + ``generated_at``) for real-time
    observation — AFTER the commit succeeds, so it can never claim a save that rolled back.

    ``findings_parity`` is the cycle's ``mech_inputs.FindingsParity`` (council F9),
    None whenever there was nothing to compare — no LLM panel, or the classifiers
    switched off. It lands HERE, rather than on ``staging_mech_directives`` where
    it semantically belongs, because this row is written on every cycle in every
    brief mode and that one is not written in ``llm`` mode — precisely the dark
    mode the measurement exists to serve. ``findings_in_force`` is ignored unless
    a parity is supplied, so a stray True cannot claim a comparison never made.
    """
    if not bd_ready():
        bd_degraded("save_staging_fusion_panel")
        return -1
    try:
        fv = fusion.flow_vote
        is_advisory = fv.agreement == "EMERGING"
        # The ``advisory`` marker is MERGED IN only for the EMERGING lean (never
        # persisted as ``false``), so a non-EMERGING write does not carry it.
        #
        # ``doctrine`` closes council m6, 2026-08-17. Without it a stored
        # ``agreement`` of COHERENT means two different things either side of the F1
        # deploy and the row says which nowhere, so rows are not comparable on the
        # one column the replay tooling and ``reconstruct_emerging_ab_outcomes``
        # both read. The key is UNCONDITIONAL: its ABSENCE is the marker for the
        # pre-F1 doctrine, which is the only way to label rows already written.
        # This deliberately gives up the pre-P3 byte-identity of the blob, because
        # that identity is what made the ambiguity invisible.
        flow_vote_payload = {
            "direction": fv.direction,
            "vote": fv.vote,
            "agreement": fv.agreement,
            "quality": fv.quality,
            "doctrine": _FLOW_DOCTRINE,
        }
        if is_advisory:
            flow_vote_payload["advisory"] = True
        flow_vote_json = json.dumps(flow_vote_payload)
        generated_at = datetime.now(timezone.utc)
        async with get_bd_session() as db:
            row = StagingFusionPanelModel(
                panel_id=fusion.panel_id,
                cycle_id=cycle_id,
                instrument=instrument,
                alignment_score=fusion.alignment_score,
                dimensions_aligned=fusion.dimensions_aligned,
                long_alignment_score=fusion.long_alignment_score,
                short_alignment_score=fusion.short_alignment_score,
                dominant_side=fusion.dominant_side,
                shared_level_weight=fusion.shared_level_weight,
                flow_vote=flow_vote_json,
                cycle_mode=cycle_mode,
                cycle_complete=False,  # flipped True only on a fully-persisted cycle
                findings_agree=(
                    findings_parity.agree if findings_parity is not None else None
                ),
                findings_parity=(
                    findings_parity.text if findings_parity is not None else None
                ),
                findings_in_force=(
                    findings_in_force if findings_parity is not None else None
                ),
                generated_at=generated_at,
            )
            db.add(row)
            await db.flush()
            row_id = row.id
        # The EMERGING (decision-8) breadcrumb fires ONLY after the session context has
        # exited cleanly — i.e. the commit succeeded — so the log can never claim a save
        # that rolled back. It carries row_id + generated_at so the greppable breadcrumb
        # joins to the persisted row (the direction/timestamp/cycle_id the A/B query uses).
        if is_advisory:
            logger.info(
                "EMERGING flow advisory (P3): direction=%s vote=%d quality=%s "
                "cycle_id=%s cycle_mode=%s panel_id=%s row_id=%d generated_at=%s",
                fv.direction, fv.vote, fv.quality, cycle_id, cycle_mode,
                fusion.panel_id, row_id, generated_at.isoformat(),
            )
        logger.debug("Saved staging fusion panel id=%d panel_id=%s", row_id, fusion.panel_id)
        return row_id
    except Exception:  # pragma: no cover — defensive, must never raise
        logger.warning("save_staging_fusion_panel failed", exc_info=True)
        return -1


async def reconstruct_emerging_ab_outcomes(*, instrument: str | None = None) -> list[dict]:
    """Decision-8 (P3) A/B reconstruction: resolve each persisted EMERGING lean's
    outcome from the ``staging_fusion_panels`` ledger — NO migration, NO synchronous
    back-reference.

    For every row whose ``flow_vote`` blob is an EMERGING advisory lean this walks
    FORWARD in time (``generated_at`` then ``id``) to the earliest COHERENT row and
    reports whether the lean ``FOLLOWED_THROUGH`` (a later COHERENT vote in the SAME
    direction), ``REVERSED`` (later COHERENT vote OPPOSITE), or is still ``PENDING`` (no
    COHERENT yet). The resulting-signal link joins the COHERENT follow-through row's
    ``cycle_id`` to ``staging_signals`` (``resulting_signal_code``); the EMERGING row's
    own cycle is also joined (``emerging_cycle_signal_code``) for completeness. This is
    the concrete artifact behind the decision-8 claim that
    the follow-through + resulting-signal outcome is derivable from the persisted rows.

    ``instrument`` scopes the walk to ONE product (S12), same semantics as
    :func:`summarize_staging_specialist_findings`: a product ROOT (``"GC"``) matched as
    a PREFIX against the exchange-qualified stamp the writers store (``"GCQ6:COMEX"``),
    so an equality match would return zero rows. This is the FOURTH read path over the
    S12 tables and the only one whose unscoped mode is not merely blended: the ledger is
    now written by GC, ES and NQ into one shared DB, so a time-ordered forward walk
    interleaves them and resolves a lean against whichever product's COHERENT row came
    next — a WRONG follow-through label, not just extra rows. ``None`` keeps the
    historical all-products walk for ad-hoc callers, and is only sound on a
    single-product ledger.

    The ledger is read via keyset-paged ``LIMIT`` batches (ordered by
    ``generated_at``, ``id``) so a growing table is never loaded whole.
    Best-effort: returns ``[]`` on any storage error.
    """
    if not bd_ready():
        bd_degraded("reconstruct_emerging_ab_outcomes")
        return []
    try:
        async with get_bd_session() as db:
            # Single forward pass over the keyset-paged stream with bounded state: the
            # only rows held are the EMERGING leans not yet resolved by a later COHERENT
            # (``pending``); the earliest COHERENT after a lean resolves EVERY pending
            # lean at once (each is its earliest later COHERENT), so memory is O(open
            # leans), never O(full table).
            outcomes: list[dict] = []
            pending: list[dict] = []
            async for r in _iter_fusion_panels_ordered(db, instrument=instrument):
                try:
                    fv = json.loads(r.flow_vote) if r.flow_vote else {}
                except (ValueError, TypeError):
                    fv = {}
                agreement = fv.get("agreement")
                if agreement == "EMERGING":
                    entry = {
                        "panel_id": r.panel_id,
                        "cycle_id": r.cycle_id,
                        "direction": fv.get("direction"),
                        "generated_at": r.generated_at,
                        "follow_through": "PENDING",
                        "coherent_panel_id": None,
                        "coherent_cycle_id": None,
                    }
                    outcomes.append(entry)
                    pending.append(entry)
                elif agreement == "COHERENT" and pending:
                    for entry in pending:
                        entry["coherent_panel_id"] = r.panel_id
                        entry["coherent_cycle_id"] = r.cycle_id
                        entry["follow_through"] = (
                            "FOLLOWED_THROUGH"
                            if fv.get("direction") == entry["direction"]
                            else "REVERSED"
                        )
                    pending.clear()

            # Signal-code links are resolved after the stream — one bounded pass over
            # the leans found (not the ledger).
            for entry in outcomes:
                # The signal the lean PRODUCED: an EMERGING cycle is vote=0
                # (non-counting) so its own cycle rarely emits — the follow-through
                # COHERENT cycle is the producing one.
                entry["resulting_signal_code"] = await _resulting_signal_code(
                    db, entry["coherent_cycle_id"]
                )
                # Any signal on the EMERGING cycle itself (non-flow-driven).
                entry["emerging_cycle_signal_code"] = await _resulting_signal_code(
                    db, entry["cycle_id"]
                )
            return outcomes
    except Exception:  # pragma: no cover — defensive, must never raise
        logger.warning("reconstruct_emerging_ab_outcomes failed", exc_info=True)
        return []


async def _iter_fusion_panels_ordered(
    db, *, instrument: str | None = None, batch: int = _STREAM_BATCH
):
    """Yield ``staging_fusion_panels`` rows ordered by ``(generated_at, id)`` in
    keyset-paged ``LIMIT`` batches (never a single full-table load).

    ``instrument`` is a product ROOT matched as a PREFIX against the exchange-qualified
    stamp (``"GC"`` → ``"GCQ6:COMEX"``); ``None`` yields every product's rows."""
    last_gen = None
    last_id = None
    while True:
        stmt = select(StagingFusionPanelModel)
        if instrument is not None:
            stmt = stmt.where(StagingFusionPanelModel.instrument.like(f"{instrument}%"))
        if last_gen is not None:
            stmt = stmt.where(
                or_(
                    StagingFusionPanelModel.generated_at > last_gen,
                    and_(
                        StagingFusionPanelModel.generated_at == last_gen,
                        StagingFusionPanelModel.id > last_id,
                    ),
                )
            )
        stmt = stmt.order_by(
            StagingFusionPanelModel.generated_at.asc(),
            StagingFusionPanelModel.id.asc(),
        ).limit(batch)
        rows = (await db.execute(stmt)).scalars().all()
        if not rows:
            return
        for r in rows:
            yield r
        if len(rows) < batch:
            return
        last_gen = rows[-1].generated_at
        last_id = rows[-1].id


async def _iter_by_id(db, model, conds, batch: int = _STREAM_BATCH):
    """Yield ``model`` rows matching ``conds`` in keyset-paged ``LIMIT`` batches
    ordered by ``id`` (never a single full-table load)."""
    last_id = None
    while True:
        stmt = select(model).where(*conds)
        if last_id is not None:
            stmt = stmt.where(model.id > last_id)
        stmt = stmt.order_by(model.id.asc()).limit(batch)
        rows = (await db.execute(stmt)).scalars().all()
        if not rows:
            return
        for r in rows:
            yield r
        if len(rows) < batch:
            return
        last_id = rows[-1].id


async def _resulting_signal_code(db, cycle_id: str | None) -> str | None:
    """``signal_code`` of any ``staging_signals`` row sharing ``cycle_id`` (None if the
    cycle produced no persisted signal)."""
    if not cycle_id:
        return None
    row = (
        (
            await db.execute(
                select(StagingSignalModel)
                .where(StagingSignalModel.cycle_id == cycle_id)
                .order_by(StagingSignalModel.id.asc())
            )
        )
        .scalars()
        .first()
    )
    return row.signal_code if row is not None else None


async def mark_specialist_cycle_complete(cycle_id: str) -> bool:
    """Flip ``cycle_complete=True`` on a cycle's fusion panel(s) (Phase 6 integrity).

    Called by the shadow orchestrator ONLY after every persistence step for the
    cycle succeeded (findings + fusion + brief + paired signals). Returns True when a
    row was updated. Best-effort: never raises (a failure leaves the cycle marked
    incomplete, which is the safe default — G2/G4 simply skip it).
    """
    if not bd_ready():
        bd_degraded("mark_specialist_cycle_complete")
        return False
    try:
        async with get_bd_session() as db:
            result = await db.execute(
                select(StagingFusionPanelModel).where(
                    StagingFusionPanelModel.cycle_id == cycle_id
                )
            )
            updated = 0
            for row in result.scalars().all():
                row.cycle_complete = True
                updated += 1
        return bool(updated)
    except Exception:  # pragma: no cover — defensive
        logger.warning("mark_specialist_cycle_complete failed cycle_id=%s", cycle_id, exc_info=True)
        return False


async def save_staging_market_brief(
    content: str,
    *,
    panel_id: str | None = None,
    cycle_id: str | None = None,
    session: str | None = None,
    dimensions_aligned: int | None = None,
    code_dimensions_aligned: int | None = None,
    directive_ok: bool | None = None,
    directive_repaired: bool | None = None,
    instrument: str | None = None,
) -> int:
    """Persist a fused specialist canonical brief; return the row id (-1 on error)."""
    if not bd_ready():
        bd_degraded("save_staging_market_brief")
        return -1
    try:
        async with get_bd_session() as db:
            row = StagingMarketBriefModel(
                panel_id=panel_id,
                cycle_id=cycle_id,
                instrument=instrument,
                content=content,
                session=session,
                dimensions_aligned=dimensions_aligned,
                code_dimensions_aligned=code_dimensions_aligned,
                directive_ok=directive_ok,
                directive_repaired=directive_repaired,
                generated_at=datetime.now(timezone.utc),
            )
            db.add(row)
            await db.flush()
            row_id = row.id
        logger.debug("Saved staging market brief id=%d panel_id=%s", row_id, panel_id)
        return row_id
    except Exception:  # pragma: no cover — defensive, must never raise
        logger.warning("save_staging_market_brief failed", exc_info=True)
        return -1


async def save_staging_mech_directive(
    directive: "MechDirective",
    *,
    brief_mode: str,
    cycle_id: str | None = None,
    panel_id: str | None = None,
    instrument: str | None = None,
    brain_regime: str | None = None,
    brain_bias: str | None = None,
    brain_conviction: str | None = None,
    brain_primary_p: float | None = None,
    brain_malformed: bool | None = None,
    brain_text: str | None = None,
) -> int:
    """Persist one mech-vs-brain directive diff row; return the row id (-1 on error).

    ``directive`` is the ``booksmart.ai.mech_directive.MechDirective``. The
    ``brain_*`` fields are the reference/canonical brain directive this row is
    diffed against (all None in ``mech`` mode, and on a mech_shadow reference
    failure). Match flags are computed here (None whenever the paired brain field
    is absent). Best-effort — never raises.
    """
    if not bd_ready():
        bd_degraded("save_staging_mech_directive")
        return -1
    try:
        match_bias = (
            (directive.bias == brain_bias) if brain_bias is not None else None
        )
        match_regime = (
            (directive.regime == brain_regime) if brain_regime is not None else None
        )
        match_conviction = (
            (directive.conviction == brain_conviction)
            if brain_conviction is not None
            else None
        )
        now = datetime.now(timezone.utc)
        async with get_bd_session() as db:
            row = StagingMechDirectiveModel(
                created_at=now,
                cycle_id=cycle_id,
                panel_id=panel_id,
                instrument=instrument,
                brief_mode=brief_mode,
                regime=directive.regime,
                bias=directive.bias,
                conviction=directive.conviction,
                primary_p=directive.primary_p,
                dimensions_aligned=directive.dimensions_aligned,
                invalidation=directive.invalidation,
                squeeze_watch=directive.squeeze_watch,
                alt1_bias=directive.alt1_bias,
                alt1_p=directive.alt1_p,
                alt1_activation=directive.alt1_activation,
                alt2_bias=directive.alt2_bias,
                alt2_p=directive.alt2_p,
                alt2_activation=directive.alt2_activation,
                rules_fired=json.dumps(directive.rules_fired),
                digest_text=directive.digest_text,
                brain_regime=brain_regime,
                brain_bias=brain_bias,
                brain_conviction=brain_conviction,
                brain_primary_p=brain_primary_p,
                brain_malformed=brain_malformed,
                brain_text=brain_text,
                match_bias=match_bias,
                match_regime=match_regime,
                match_conviction=match_conviction,
                generated_at=now,
            )
            db.add(row)
            await db.flush()
            row_id = row.id
        logger.debug(
            "Saved staging mech directive id=%d mode=%s cycle_id=%s",
            row_id,
            brief_mode,
            cycle_id,
        )
        return row_id
    except Exception:  # pragma: no cover — defensive, must never raise
        logger.warning("save_staging_mech_directive failed", exc_info=True)
        return -1


async def summarize_staging_specialist_findings(
    since: datetime, *, instrument: str | None = None
) -> dict:
    """Aggregate the specialist GO/NO-GO measures since ``since`` (Phase 7 digest).

    Reads ``staging_specialist_findings`` + ``staging_fusion_panels`` +
    ``staging_market_briefs`` for the digest panel. Returns counts/rates: total
    findings, degraded count, well-formed rate (G1), per-key degraded counts,
    panel count, and the directive-match rate (G2 — every shadow brief's
    dimensions_aligned == the code-owned count). The findings and briefs are read
    via keyset-paged ``LIMIT`` batches (never full-table loads). Best-effort: any
    error yields a zeroed summary.

    ``instrument`` scopes every read to ONE product (S12). GC, ES and NQ write these
    three tables into the same ``booksmart_data`` DB, so an unscoped summary averages
    three products whose real degradation spread is enormous (SVI usability 2.2% on ES
    vs 57.9% on GC) — the blended G1 rate names the wrong specialists, which is the
    whole reason the column exists. It is a product ROOT (``"GC"``) or a contract,
    matched as a PREFIX against the exchange-qualified stamp the writers store
    (``"GCQ6:COMEX"``), so a 24h window spans a contract roll (GCM6 → GCQ6) without the
    caller naming a contract. ``None`` keeps the historical all-products view for the
    ad-hoc/lineage callers that have no product to name.

    Rows whose ``instrument`` is NULL fall out of a scoped read (SQL NULL never matches
    LIKE) and that is deliberate: the 0025/0026 backfills left ~9% unattributable, all
    of them inside the post-relaunch window where the three products ran together.
    Counting an unresolvable row toward whichever product asks would put it in all three
    denominators at once — a wrong label, which 0025 ruled is worse than an absent one.
    They are COUNTED, though (``excluded_findings`` / ``excluded_panels`` /
    ``excluded_briefs``), so the digest can say how short its denominators are: excluded
    rows otherwise just stop appearing, which makes the hole visible to a code reviewer
    and to nobody else. Zero on the unscoped view, which excludes nothing.

    Findings are scoped to the live ``SPECIALISTS`` roster. The table retains rows
    for RETIRED keys (flow_analyst, buysell_program) as a historical record of what
    actually ran, so an unfiltered ``GROUP BY specialist_key`` reports specialists
    that no longer exist — the roster filter keeps the counts and ``degraded_by_key``
    describing only the current fleet.
    """
    # Imported HERE, not at module scope: `ai.specialists.registry` cannot be
    # reached without executing `ai/specialists/__init__.py`, which imports
    # runtime -> orchestrator -> back into this module. A module-level import
    # therefore builds a genuine cycle (it broke `tests/ai/test_armed_setup.py`
    # collection with "partially initialized module"). Deferring to call time
    # breaks it, and still keeps ONE source of truth for the roster.
    from ..ai.specialists.registry import SPECIALISTS

    out = {
        "findings_total": 0,
        "findings_degraded": 0,
        "well_formed_rate": 0.0,
        "degraded_by_key": {},
        "panels": 0,
        "complete_cycles": 0,
        "briefs": 0,
        "directive_match_rate": 0.0,
        "excluded_findings": 0,
        "excluded_panels": 0,
        "excluded_briefs": 0,
    }
    if not bd_ready():
        bd_degraded("summarize_staging_specialist_findings")
        return out

    def _product_scope(model) -> list:
        """Product predicate for one staging table; empty = the unscoped view."""
        if instrument is None:
            return []
        return [model.instrument.like(f"{instrument}%")]

    try:
        async with get_bd_session() as db:
            total = 0
            degraded = 0
            by_key: dict[str, int] = {}
            async for f in _iter_by_id(
                db,
                StagingSpecialistFindingModel,
                [
                    StagingSpecialistFindingModel.generated_at >= since,
                    StagingSpecialistFindingModel.specialist_key.in_(SPECIALISTS),
                    *_product_scope(StagingSpecialistFindingModel),
                ],
            ):
                total += 1
                if f.degraded:
                    degraded += 1
                    by_key[f.specialist_key] = by_key.get(f.specialist_key, 0) + 1
            out["findings_total"] = total
            out["findings_degraded"] = degraded
            out["well_formed_rate"] = (1.0 - degraded / total) if total else 0.0
            out["degraded_by_key"] = by_key

            out["panels"] = int(
                (
                    await db.execute(
                        select(func.count())
                        .select_from(StagingFusionPanelModel)
                        .where(
                            StagingFusionPanelModel.generated_at >= since,
                            *_product_scope(StagingFusionPanelModel),
                        )
                    )
                ).scalar_one()
            )
            # Cycle-integrity (Phase 6): only cycles that fully persisted feed G2/G4.
            out["complete_cycles"] = int(
                (
                    await db.execute(
                        select(func.count())
                        .select_from(StagingFusionPanelModel)
                        .where(
                            StagingFusionPanelModel.generated_at >= since,
                            StagingFusionPanelModel.cycle_complete.is_(True),
                            *_product_scope(StagingFusionPanelModel),
                        )
                    )
                ).scalar_one()
            )
            briefs_total = 0
            matched = 0
            async for b in _iter_by_id(
                db,
                StagingMarketBriefModel,
                [
                    StagingMarketBriefModel.generated_at >= since,
                    *_product_scope(StagingMarketBriefModel),
                ],
            ):
                briefs_total += 1
                if b.directive_ok:
                    matched += 1
            out["briefs"] = briefs_total
            if briefs_total:
                out["directive_match_rate"] = matched / briefs_total

            # The NULL-instrument shortfall behind each denominator above, on the same
            # window and (for findings) the same roster filter — so the count is what
            # the scoped query dropped, not a whole-table tally. Only the scoped view
            # drops anything.
            if instrument is not None:
                for key, model, extra in (
                    (
                        "excluded_findings",
                        StagingSpecialistFindingModel,
                        [StagingSpecialistFindingModel.specialist_key.in_(SPECIALISTS)],
                    ),
                    ("excluded_panels", StagingFusionPanelModel, []),
                    ("excluded_briefs", StagingMarketBriefModel, []),
                ):
                    out[key] = int(
                        (
                            await db.execute(
                                select(func.count())
                                .select_from(model)
                                .where(
                                    model.generated_at >= since,
                                    model.instrument.is_(None),
                                    *extra,
                                )
                            )
                        ).scalar_one()
                    )
    except Exception:  # pragma: no cover — defensive
        logger.warning("summarize_staging_specialist_findings failed", exc_info=True)
    return out


# Conviction tier order (STRONG=0 … WAIT=3) for the ±1-tier distance in the
# mech-vs-brain diff. Matches the market_macro.md:112-121 tier table ordering.
_CONVICTION_TIER = {"STRONG": 0, "MODERATE": 1, "WEAK": 2, "WAIT": 3}


async def summarize_mech_directive_diff(since: datetime) -> dict:
    """Aggregate the mech-vs-brain directive diff over ``staging_mech_directives`` (Plan 3 C.1).

    Two independent cell families + a histogram, scoped by the STORED ``brief_mode``
    column (mode is NEVER inferred from NULL brain fields):

    * **Match cells** (bias/regime match rate, conviction exact + ±1-tier rate,
      mean ``|Δprimary_p|``, WAIT-agreement counts) compute over EVERY row whose
      paired ``brain_*`` field is populated, regardless of ``brief_mode`` — the
      mech-vs-brain comparison is the same cell whether the brain was canonical
      (``shadow`` rows) or the reference (``mech_shadow`` rows). ``mech``-mode rows
      (``brain_*`` NULL by design) and ``mech_shadow`` reference-failure rows
      (``brain_*`` NULL) both fall out of these cells naturally via the
      per-field-populated gate.
    * **Rule-fire histogram** counts every fired/suspended rule id over ALL rows,
      including ``mech``-mode rows (the synthesizer keeps logging after retirement).
    * **Reference-health** (``mech_shadow`` rows ONLY): a NULL ``brain_regime`` is a
      reference-call failure; ``brain_malformed`` true is an ungrammatical brain
      directive — both are brain-retirement evidence, counted (never hidden).

    The ±1-tier rate is the CUMULATIVE within-one-tier rate (tier distance ≤ 1, so
    it includes the exact matches). Best-effort: any error yields the zeroed
    summary; reads are keyset-paged (never a full-table load).
    """
    out = {
        "rows": 0,
        # match cells — per-field-populated denominators (any brief_mode).
        "bias_compared": 0,
        "bias_match_rate": 0.0,
        # C.3 checkpoint cell — bias match restricted to NON-WAIT-brain rows. The
        # unscoped bias_match_rate pads with brain-WAIT cycles where mech NEUTRAL
        # trivially matches; C.3's "bias match ≥ 85% where the brain is non-WAIT"
        # aid is only operable from this scoped rate.
        "bias_match_brain_nonwait_compared": 0,
        "bias_match_rate_brain_nonwait": 0.0,
        "regime_compared": 0,
        "regime_match_rate": 0.0,
        "conviction_compared": 0,
        "conviction_exact_rate": 0.0,
        "conviction_within_one_rate": 0.0,
        "dp_compared": 0,
        "mean_abs_dp": 0.0,
        # WAIT-agreement (over conviction-comparable rows) — the safety cell.
        "wait_both": 0,
        "wait_brain_only": 0,
        "wait_mech_only": 0,
        # rule-fire histogram — EVERY row.
        "rule_fire_histogram": {},
        # reference-health — mech_shadow rows ONLY. C.1 wants RATES (counts kept
        # for the digest's absolute read); denominator = mech_shadow_rows.
        "mech_shadow_rows": 0,
        "reference_failures": 0,
        "brain_malformed": 0,
        "reference_failure_rate": 0.0,
        "brain_malformed_rate": 0.0,
    }
    if not bd_ready():
        bd_degraded("summarize_mech_directive_diff")
        return out
    try:
        # Accumulate EVERY counter in locals; assign into ``out`` only AFTER the
        # loop completes (house pattern, see summarize_staging_specialist_findings).
        # A mid-iteration DB failure then returns the fully-zeroed summary the
        # docstring claims, never partial denominators with rates stuck at 0.0%.
        rows = 0
        bias_compared = 0
        bias_hits = 0
        bias_nonwait_compared = 0
        bias_nonwait_hits = 0
        regime_compared = 0
        regime_hits = 0
        conviction_compared = 0
        conv_exact = 0
        conv_within_one = 0
        dp_compared = 0
        dp_sum = 0.0
        wait_both = 0
        wait_brain_only = 0
        wait_mech_only = 0
        mech_shadow_rows = 0
        reference_failures = 0
        brain_malformed = 0
        hist: dict[str, int] = {}
        async with get_bd_session() as db:
            async for r in _iter_by_id(
                db,
                StagingMechDirectiveModel,
                [StagingMechDirectiveModel.generated_at >= since],
            ):
                rows += 1

                # Rule-fire histogram — EVERY row (incl. mech-mode). Each entry is
                # ``"<id> <note>"``; the id is the leading token ("R1", "R3/R8", …).
                try:
                    fired = json.loads(r.rules_fired) if r.rules_fired else []
                except (ValueError, TypeError):
                    fired = []
                if isinstance(fired, list):
                    for entry in fired:
                        rid = str(entry).split(" ", 1)[0]
                        if rid:
                            hist[rid] = hist.get(rid, 0) + 1

                # Match cells — gate per paired brain field. A populated field means
                # a brain read happened this cycle (canonical or reference); NULL
                # (mech mode, or a failed mech_shadow reference) drops out here and is
                # accounted for in reference-health below.
                if r.brain_bias is not None:
                    bias_compared += 1
                    if r.match_bias:
                        bias_hits += 1
                    # C.3 non-WAIT-scoped bias match: same population as the bias cell
                    # minus brain-WAIT cycles (where mech NEUTRAL trivially matches).
                    if r.brain_conviction is not None and r.brain_conviction != "WAIT":
                        bias_nonwait_compared += 1
                        if r.match_bias:
                            bias_nonwait_hits += 1
                if r.brain_regime is not None:
                    regime_compared += 1
                    if r.match_regime:
                        regime_hits += 1
                if r.brain_conviction is not None:
                    conviction_compared += 1
                    if r.match_conviction:
                        conv_exact += 1
                    m_tier = _CONVICTION_TIER.get(r.conviction)
                    b_tier = _CONVICTION_TIER.get(r.brain_conviction)
                    if (
                        m_tier is not None
                        and b_tier is not None
                        and abs(m_tier - b_tier) <= 1
                    ):
                        conv_within_one += 1
                    # WAIT-agreement (safety-relevant): mech-only-WAIT is the cell
                    # that flags the synthesizer standing aside where the brain acted.
                    mech_wait = r.conviction == "WAIT"
                    brain_wait = r.brain_conviction == "WAIT"
                    if mech_wait and brain_wait:
                        wait_both += 1
                    elif brain_wait:
                        wait_brain_only += 1
                    elif mech_wait:
                        wait_mech_only += 1
                if r.brain_primary_p is not None and r.primary_p is not None:
                    dp_compared += 1
                    dp_sum += abs(r.primary_p - r.brain_primary_p)

                # Reference-health — mech_shadow rows ONLY (stored brief_mode, never
                # inferred from NULL brain fields).
                if r.brief_mode == "mech_shadow":
                    mech_shadow_rows += 1
                    if r.brain_regime is None:
                        reference_failures += 1
                    if r.brain_malformed:
                        brain_malformed += 1

        # ── Loop completed — publish the aggregates atomically. ──
        out["rows"] = rows
        out["bias_compared"] = bias_compared
        out["bias_match_brain_nonwait_compared"] = bias_nonwait_compared
        out["regime_compared"] = regime_compared
        out["conviction_compared"] = conviction_compared
        out["dp_compared"] = dp_compared
        out["wait_both"] = wait_both
        out["wait_brain_only"] = wait_brain_only
        out["wait_mech_only"] = wait_mech_only
        out["mech_shadow_rows"] = mech_shadow_rows
        out["reference_failures"] = reference_failures
        out["brain_malformed"] = brain_malformed
        out["rule_fire_histogram"] = dict(sorted(hist.items()))
        if bias_compared:
            out["bias_match_rate"] = bias_hits / bias_compared
        if bias_nonwait_compared:
            out["bias_match_rate_brain_nonwait"] = bias_nonwait_hits / bias_nonwait_compared
        if regime_compared:
            out["regime_match_rate"] = regime_hits / regime_compared
        if conviction_compared:
            out["conviction_exact_rate"] = conv_exact / conviction_compared
            out["conviction_within_one_rate"] = conv_within_one / conviction_compared
        if dp_compared:
            out["mean_abs_dp"] = dp_sum / dp_compared
        if mech_shadow_rows:
            out["reference_failure_rate"] = reference_failures / mech_shadow_rows
            out["brain_malformed_rate"] = brain_malformed / mech_shadow_rows
    except Exception:  # pragma: no cover — defensive
        logger.warning("summarize_mech_directive_diff failed", exc_info=True)
    return out


async def load_specialist_lineage(cycle_id: str) -> dict:
    """Return the connected lineage row set for one ``cycle_id`` (Phase 6/7).

    The panel → findings → brief → attempts → signals join used by the lineage
    test + the paired control-vs-specialist comparison. Each key maps to the rows
    sharing ``cycle_id`` (and, where present, ``panel_id``). Best-effort: any error
    yields empty lists.
    """
    out = {"findings": [], "fusion": [], "briefs": [], "signals": [], "attempts": []}
    if not bd_ready():
        bd_degraded("load_specialist_lineage")
        return out
    try:
        async with get_bd_session() as db:
            findings = (
                (
                    await db.execute(
                        select(StagingSpecialistFindingModel).where(
                            StagingSpecialistFindingModel.cycle_id == cycle_id
                        )
                    )
                )
                .scalars()
                .all()
            )
            out["findings"] = [
                {"specialist_key": f.specialist_key, "panel_id": f.panel_id,
                 "degraded": f.degraded, "bias": f.bias, "state": f.state}
                for f in findings
            ]
            fusion = (
                (
                    await db.execute(
                        select(StagingFusionPanelModel).where(
                            StagingFusionPanelModel.cycle_id == cycle_id
                        )
                    )
                )
                .scalars()
                .all()
            )
            out["fusion"] = [
                {"panel_id": p.panel_id, "alignment_score": p.alignment_score,
                 "dimensions_aligned": p.dimensions_aligned,
                 "long_alignment_score": p.long_alignment_score,
                 "short_alignment_score": p.short_alignment_score,
                 "dominant_side": p.dominant_side,
                 "shared_level_weight": p.shared_level_weight,
                 "cycle_mode": p.cycle_mode or "shadow_compare",
                 "cycle_complete": p.cycle_complete}
                for p in fusion
            ]
            briefs = (
                (
                    await db.execute(
                        select(StagingMarketBriefModel).where(
                            StagingMarketBriefModel.cycle_id == cycle_id
                        )
                    )
                )
                .scalars()
                .all()
            )
            out["briefs"] = [
                {"panel_id": b.panel_id, "directive_ok": b.directive_ok,
                 "dimensions_aligned": b.dimensions_aligned,
                 "code_dimensions_aligned": b.code_dimensions_aligned}
                for b in briefs
            ]
            signals = (
                (
                    await db.execute(
                        select(StagingSignalModel).where(
                            StagingSignalModel.cycle_id == cycle_id
                        )
                    )
                )
                .scalars()
                .all()
            )
            out["signals"] = [
                {"panel_id": s.panel_id, "signal_stream": s.signal_stream,
                 "signal_type": s.signal_type, "signal_code": s.signal_code}
                for s in signals
            ]
            attempts = (
                (
                    await db.execute(
                        select(StagingSignalAttemptModel).where(
                            StagingSignalAttemptModel.cycle_id == cycle_id
                        )
                    )
                )
                .scalars()
                .all()
            )
            out["attempts"] = [
                {"panel_id": a.panel_id, "signal_stream": a.signal_stream,
                 "outcome": a.outcome, "failed_gate": a.failed_gate}
                for a in attempts
            ]
    except Exception:  # pragma: no cover — defensive
        logger.warning("load_specialist_lineage failed cycle_id=%s", cycle_id, exc_info=True)
    return out
