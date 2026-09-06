"""Structured per-attempt persistence for the AI signal pipeline.

Every call to :py:meth:`AIOrchestrator.generate_signal` produces exactly one
row in the ``signal_attempts`` table, regardless of whether the call resulted
in an EMITTED signal, a NO_SIGNAL outcome, a VETO, or a pipeline error.

This table is the foundation for Phase 2 measurement (see
``signal_lab/IMPLEMENTATION_PLAN.md``). Without it, the historical ``signals``
table is biased toward emissions only and cannot answer questions about
NO_SIGNAL / VETO rates or the gate-failure histogram.

The ``context_payload`` column persists the full input context dict (gzipped
JSON) so the offline replay harness can re-invoke the LLM stage against any
historical attempt — including the NO_SIGNAL ones — under a different skill
or orchestrator configuration.
"""

from __future__ import annotations

import gzip
import json
import logging
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import func, select

from ..core.booksmart_data import bd_degraded, bd_ready, get_bd_session
from ..core.booksmart_data_models import SignalAttemptModel, StagingSignalAttemptModel
from .product_scope import product_scope

logger = logging.getLogger(__name__)


# Outcome enum (string sentinels — kept simple for SQLite portability).
OUTCOME_EMITTED = "EMITTED"
OUTCOME_NO_SIGNAL = "NO_SIGNAL"
OUTCOME_VETOED = "VETOED"
OUTCOME_PIPELINE_ERROR = "PIPELINE_ERROR"
OUTCOME_GATED = "GATED"
# A slot the loop DECLINED to serve, with nothing thrown — distinct from
# PIPELINE_ERROR, which means generation was attempted and failed. Added
# 2026-08-04: the specialist live loop's "no current bias" skip was being
# written as PIPELINE_ERROR, so 881 consecutive deliberate skips reported as
# crashes and the error rate read 100% while nothing was actually throwing.
# Idling must not look like failing, or every error-rate measurement built on
# this column is wrong. See docs/mech-m5-error-baseline.md §2.
OUTCOME_SKIPPED = "SKIPPED"

# Cap on the persisted exception text. Truncation lives HERE, in the writer,
# rather than at each call site — there are two writers and more than one
# caller, and a slice that has to be remembered at every site is one that
# eventually is not. Larger than brief_failures' 500 on purpose: these rows
# capture raw provider exceptions, which can carry an entire HTML error body,
# and the useful detail is often past the first 500 characters.
_ERROR_MESSAGE_MAX = 2000

VALID_OUTCOMES: tuple[str, ...] = (
    OUTCOME_EMITTED,
    OUTCOME_NO_SIGNAL,
    OUTCOME_VETOED,
    OUTCOME_PIPELINE_ERROR,
    OUTCOME_GATED,
    OUTCOME_SKIPPED,
)


# Helpers


def _compress_context(ctx: dict | None) -> tuple[bytes | None, int | None]:
    """Serialize a context dict to gzipped JSON.

    Returns ``(compressed_bytes, raw_size_bytes)`` or ``(None, None)`` if the
    context is empty/None or cannot be serialized.
    """
    if not ctx:
        return None, None
    try:
        raw = json.dumps(ctx, default=str).encode("utf-8")
    except (TypeError, ValueError):
        logger.warning("attempts.context_serialise_failed", exc_info=True)
        return None, None
    return gzip.compress(raw), len(raw)


def decompress_context(payload: bytes | None) -> dict | None:
    """Decompress a gzipped JSON context payload back into a dict."""
    if payload is None:
        return None
    try:
        raw = gzip.decompress(payload)
        return json.loads(raw.decode("utf-8"))
    except (OSError, ValueError):
        logger.warning("attempts.context_deserialise_failed", exc_info=True)
        return None


def _validate_outcome(outcome: str) -> str:
    if outcome not in VALID_OUTCOMES:
        raise ValueError(
            f"Invalid signal-attempt outcome {outcome!r}; "
            f"expected one of {VALID_OUTCOMES}"
        )
    return outcome


# Public API


@dataclass(frozen=True)
class AttemptRecord:
    """Lightweight value type returned by reads."""

    id: int
    created_at: datetime
    instrument: str
    outcome: str
    signal_id: str | None
    signal_type: str | None
    confidence: str | None
    failed_gate: str | None
    bias_status: str | None
    bias_fired_trigger: str | None
    veto_reason: str | None
    error_class: str | None
    error_message: str | None
    macro_provider: str | None
    macro_model: str | None
    micro_provider: str | None
    micro_model: str | None
    latency_ms: int | None
    context_payload_size_bytes: int | None
    trigger: str | None
    macro_brief_failed: bool | None
    macro_brief_failure_reason: str | None
    suppressed_duplicate: bool | None
    atr_points: float | None = None
    atr_reason: str | None = None


async def record_attempt(
    *,
    instrument: str,
    outcome: str,
    context: dict | None = None,
    signal_id: str | None = None,
    signal_type: str | None = None,
    confidence: str | None = None,
    failed_gate: str | None = None,
    bias_status: str | None = None,
    bias_fired_trigger: str | None = None,
    veto_reason: str | None = None,
    error_class: str | None = None,
    error_message: str | None = None,
    macro_provider: str | None = None,
    macro_model: str | None = None,
    micro_provider: str | None = None,
    micro_model: str | None = None,
    latency_ms: int | None = None,
    trigger: str | None = None,
    macro_brief_failed: bool | None = None,
    macro_brief_failure_reason: str | None = None,
    suppressed_duplicate: bool | None = None,
    decision_json: str | None = None,
    atr_points: float | None = None,
    atr_reason: str | None = None,
    created_at: datetime | None = None,
) -> int:
    """Persist one signal-pipeline attempt and return its row id.

    Always writes a row, even on PIPELINE_ERROR. Failure to write the row is
    logged but never raised — instrumentation must never break the pipeline
    it instruments.

    ``atr_points`` is the volatility floor's availability at this attempt
    (D377). None means the ATR could not be computed, which is the finding
    rather than an omission, and ``atr_reason`` says which of the nine reasons
    in ``signals.geometry`` produced it (D520). The reason is stored as given:
    an unknown value must reach the column rather than raise on this path.
    """
    _validate_outcome(outcome)
    payload, size = _compress_context(context)
    ts = created_at or datetime.now(timezone.utc)

    if not bd_ready():
        bd_degraded("record_attempt")
        return -1
    try:
        async with get_bd_session() as db:
            row = SignalAttemptModel(
                created_at=ts,
                instrument=instrument,
                outcome=outcome,
                signal_id=signal_id,
                signal_type=signal_type,
                confidence=confidence,
                failed_gate=failed_gate,
                bias_status=bias_status,
                bias_fired_trigger=bias_fired_trigger,
                veto_reason=veto_reason,
                error_class=error_class,
                error_message=(
                    error_message[:_ERROR_MESSAGE_MAX] if error_message else None
                ),
                macro_provider=macro_provider,
                macro_model=macro_model,
                micro_provider=micro_provider,
                micro_model=micro_model,
                latency_ms=latency_ms,
                context_payload=payload,
                context_payload_size_bytes=size,
                trigger=trigger,
                macro_brief_failed=macro_brief_failed,
                macro_brief_failure_reason=macro_brief_failure_reason,
                suppressed_duplicate=suppressed_duplicate,
                decision_json=decision_json,
                atr_points=atr_points,
                atr_reason=atr_reason,
            )
            db.add(row)
            await db.flush()
            attempt_id = row.id
        logger.debug(
            "attempts.recorded",
            extra={
                "attempt_id": attempt_id,
                "outcome": outcome,
                "instrument": instrument,
                "failed_gate": failed_gate,
            },
        )
        return attempt_id
    except Exception:  # pragma: no cover — defensive
        logger.exception("attempts.record_failed outcome=%s", outcome)
        return -1


async def summarize(
    *,
    since: datetime | None = None,
    until: datetime | None = None,
    instrument: str | None = None,
) -> dict[str, Any]:
    """Aggregate THIS PRODUCT's per-outcome counts and gate histogram over a window.

    Product-scoped by default (``instrument=None`` means the active product, not
    every product). Both readers — the hourly ``signal_attempts_digest`` and the
    Telegram ``/signal_stats`` command — run inside one product process and post
    to that product's own topic, so an unscoped summary attributed all three
    products' vetoes and gate failures to whichever process happened to render
    it. That is a diagnosis surface, so the numbers being wrong is the whole cost.

    ``since``/``until`` default to the last 24 hours / now. Returns a dict of
    ``total``, ``since``, ``until``, ``outcomes`` (per-``SignalOutcome`` count),
    ``suppressed_duplicates``, ``failed_gates`` and ``veto_reasons`` (each a
    count-by-key dict).
    """
    now = datetime.now(timezone.utc)
    until_ts = until or now
    since_ts = since or (now - timedelta(hours=24))

    if not bd_ready():
        bd_degraded("summarize")
        return {
            "total": 0,
            "since": since_ts.isoformat(),
            "until": until_ts.isoformat(),
            "outcomes": dict.fromkeys(VALID_OUTCOMES, 0),
            "suppressed_duplicates": 0,
            "failed_gates": {},
            "veto_reasons": {},
        }

    conds = [
        SignalAttemptModel.created_at >= since_ts,
        SignalAttemptModel.created_at <= until_ts,
        *product_scope(SignalAttemptModel.instrument, instrument),
    ]

    async with get_bd_session() as db:
        total = (
            await db.execute(select(func.count()).select_from(SignalAttemptModel).where(*conds))
        ).scalar_one()
        suppressed_duplicates = (
            await db.execute(
                select(func.count())
                .select_from(SignalAttemptModel)
                .where(*conds, SignalAttemptModel.suppressed_duplicate.is_(True))
            )
        ).scalar_one()

        outcome_rows = (
            await db.execute(
                select(SignalAttemptModel.outcome, func.count(SignalAttemptModel.id))
                .where(*conds, SignalAttemptModel.suppressed_duplicate.isnot(True))
                .group_by(SignalAttemptModel.outcome)
            )
        ).all()
        outcomes: dict[str, int] = dict.fromkeys(VALID_OUTCOMES, 0)
        for outcome, count in outcome_rows:
            outcomes[outcome] = int(count)

        gate_rows = (
            await db.execute(
                select(SignalAttemptModel.failed_gate, func.count(SignalAttemptModel.id))
                .where(*conds, SignalAttemptModel.failed_gate.isnot(None))
                .group_by(SignalAttemptModel.failed_gate)
            )
        ).all()
        failed_gates: dict[str, int] = {
            gate: int(count) for gate, count in gate_rows if gate is not None
        }

        veto_rows = (
            await db.execute(
                select(SignalAttemptModel.veto_reason, func.count(SignalAttemptModel.id))
                .where(*conds, SignalAttemptModel.veto_reason.isnot(None))
                .group_by(SignalAttemptModel.veto_reason)
            )
        ).all()
        veto_reasons: dict[str, int] = {
            reason: int(count) for reason, count in veto_rows if reason is not None
        }

    return {
        "total": int(total),
        "since": since_ts.isoformat(),
        "until": until_ts.isoformat(),
        "outcomes": outcomes,
        "suppressed_duplicates": int(suppressed_duplicates),
        "failed_gates": failed_gates,
        "veto_reasons": veto_reasons,
    }


async def list_attempts(
    *,
    since: datetime | None = None,
    until: datetime | None = None,
    outcome: str | None = None,
    limit: int = 100,
    instrument: str | None = None,
) -> list[AttemptRecord]:
    """Read this product's raw attempt rows, ordered most-recent-first.

    Product-scoped by default, as in :func:`summarize`. The ``limit`` makes it
    worse than a cosmetic mix: unscoped, siblings' rows consume the page, so the
    newest N attempts could contain none of this product's at all.
    """
    now = datetime.now(timezone.utc)
    until_ts = until or now
    since_ts = since or (now - timedelta(hours=24))

    if outcome is not None:
        _validate_outcome(outcome)

    if not bd_ready():
        bd_degraded("list_attempts")
        return []
    async with get_bd_session() as db:
        stmt = select(SignalAttemptModel).where(
            SignalAttemptModel.created_at >= since_ts,
            SignalAttemptModel.created_at <= until_ts,
            *product_scope(SignalAttemptModel.instrument, instrument),
        )
        if outcome is not None:
            stmt = stmt.where(SignalAttemptModel.outcome == outcome)
        rows = (
            (
                await db.execute(
                    stmt.order_by(SignalAttemptModel.created_at.desc()).limit(
                        max(1, int(limit))
                    )
                )
            )
            .scalars()
            .all()
        )
        return [_row_to_record(r) for r in rows]


async def get_attempt_context(attempt_id: int) -> dict | None:
    """Decompress and return the context_payload for one attempt, if any."""
    if not bd_ready():
        bd_degraded("get_attempt_context")
        return None
    async with get_bd_session() as db:
        row: SignalAttemptModel | None = await db.get(SignalAttemptModel, attempt_id)
        if row is None:
            return None
        return decompress_context(row.context_payload)


def _row_to_record(row: SignalAttemptModel) -> AttemptRecord:
    return AttemptRecord(
        id=row.id,
        created_at=row.created_at,
        instrument=row.instrument,
        outcome=row.outcome,
        signal_id=row.signal_id,
        signal_type=row.signal_type,
        confidence=row.confidence,
        failed_gate=row.failed_gate,
        bias_status=row.bias_status,
        bias_fired_trigger=row.bias_fired_trigger,
        veto_reason=row.veto_reason,
        error_class=row.error_class,
        error_message=row.error_message,
        macro_provider=row.macro_provider,
        macro_model=row.macro_model,
        micro_provider=row.micro_provider,
        micro_model=row.micro_model,
        latency_ms=row.latency_ms,
        context_payload_size_bytes=row.context_payload_size_bytes,
        trigger=row.trigger,
        macro_brief_failed=row.macro_brief_failed,
        macro_brief_failure_reason=row.macro_brief_failure_reason,
        suppressed_duplicate=row.suppressed_duplicate,
        atr_points=row.atr_points,
        atr_reason=row.atr_reason,
    )


# Shadow "staging" attempts — a parallel copy of the prod attempts table on its
# own ``staging_signal_attempts`` table, plus a ``suppressed_duplicate`` flag the
# shadow loop sets when its dedup gate hides an already-paid-out repeat. Written
# only by the shadow orchestrator.


async def record_staging_attempt(
    *,
    instrument: str,
    outcome: str,
    context: dict | None = None,
    signal_id: str | None = None,
    signal_type: str | None = None,
    confidence: str | None = None,
    failed_gate: str | None = None,
    bias_status: str | None = None,
    bias_fired_trigger: str | None = None,
    veto_reason: str | None = None,
    error_class: str | None = None,
    error_message: str | None = None,
    macro_provider: str | None = None,
    macro_model: str | None = None,
    micro_provider: str | None = None,
    micro_model: str | None = None,
    latency_ms: int | None = None,
    trigger: str | None = None,
    macro_brief_failed: bool | None = None,
    macro_brief_failure_reason: str | None = None,
    suppressed_duplicate: bool | None = None,
    decision_json: str | None = None,
    cycle_id: str | None = None,
    panel_id: str | None = None,
    signal_stream: str | None = None,
    atr_points: float | None = None,
    atr_reason: str | None = None,
    created_at: datetime | None = None,
) -> int:
    """Persist one shadow-pipeline attempt to ``staging_signal_attempts``.

    Mirror of :func:`record_attempt` writing :class:`StagingSignalAttemptModel`,
    with an extra ``suppressed_duplicate`` flag. ``cycle_id`` / ``panel_id`` /
    ``signal_stream`` carry the specialist-runtime lineage (Phase 6d) when the
    attempt was produced inside a specialist shadow cycle; all default ``None``
    so the plain shadow path is unchanged. Never raises.

    ``atr_points`` and ``atr_reason`` mirror :func:`record_attempt` (D377,
    D520) and are not optional to accept: the shadow orchestrator reaches this
    function through the same ``_record_attempt_safely`` choke point, so both
    arrive here whether or not the shadow path wanted them.
    """
    _validate_outcome(outcome)
    payload, size = _compress_context(context)
    ts = created_at or datetime.now(timezone.utc)

    if not bd_ready():
        bd_degraded("record_staging_attempt")
        return -1
    try:
        async with get_bd_session() as db:
            row = StagingSignalAttemptModel(
                created_at=ts,
                instrument=instrument,
                outcome=outcome,
                signal_id=signal_id,
                signal_type=signal_type,
                confidence=confidence,
                failed_gate=failed_gate,
                bias_status=bias_status,
                bias_fired_trigger=bias_fired_trigger,
                veto_reason=veto_reason,
                error_class=error_class,
                error_message=(
                    error_message[:_ERROR_MESSAGE_MAX] if error_message else None
                ),
                macro_provider=macro_provider,
                macro_model=macro_model,
                micro_provider=micro_provider,
                micro_model=micro_model,
                latency_ms=latency_ms,
                context_payload=payload,
                context_payload_size_bytes=size,
                trigger=trigger,
                macro_brief_failed=macro_brief_failed,
                macro_brief_failure_reason=macro_brief_failure_reason,
                suppressed_duplicate=suppressed_duplicate,
                decision_json=decision_json,
                cycle_id=cycle_id,
                panel_id=panel_id,
                signal_stream=signal_stream,
                atr_points=atr_points,
                atr_reason=atr_reason,
            )
            db.add(row)
            await db.flush()
            attempt_id = row.id
        logger.debug(
            "staging_attempts.recorded",
            extra={
                "attempt_id": attempt_id,
                "outcome": outcome,
                "instrument": instrument,
                "failed_gate": failed_gate,
            },
        )
        return attempt_id
    except Exception:  # pragma: no cover — defensive
        logger.exception("staging_attempts.record_failed outcome=%s", outcome)
        return -1


async def mark_last_staging_attempt_suppressed(
    signal_id: str, instrument: str | None = None
) -> bool:
    """Flag this product's most-recent ``staging_signal_attempts`` row for ``signal_id``.

    Sets ``suppressed_duplicate=True`` on the latest staging attempt whose
    ``signal_id`` matches (the EMITTED attempt the shadow ``generate_signal``
    already wrote). Match-on-code / most-recent pattern, mirroring
    ``update_signal_payload`` — including its product scope, and for the same
    reason: ``signal_id`` here is the ``signal_code``, which is not unique across
    products, so unscoped this write could flag a SIBLING's attempt as a
    suppressed duplicate. That row is the measurement unit for the shadow soak,
    so the damage is silent and lands in the evidence rather than in the feed.
    Best-effort: returns ``True`` on a write, ``False`` if no row matched or on
    any error.
    """
    if not isinstance(signal_id, str) or not signal_id:
        return False
    if not bd_ready():
        bd_degraded("mark_last_staging_attempt_suppressed")
        return False
    try:
        async with get_bd_session() as db:
            row: StagingSignalAttemptModel | None = (
                (
                    await db.execute(
                        select(StagingSignalAttemptModel)
                        .where(
                            StagingSignalAttemptModel.signal_id == signal_id,
                            *product_scope(StagingSignalAttemptModel.instrument, instrument),
                        )
                        .order_by(StagingSignalAttemptModel.created_at.desc())
                    )
                )
                .scalars()
                .first()
            )
            if row is None:
                return False
            row.suppressed_duplicate = True
        return True
    except Exception:  # pragma: no cover — defensive, must never raise
        logger.warning(
            "mark_last_staging_attempt_suppressed failed for id=%s", signal_id, exc_info=True
        )
        return False
