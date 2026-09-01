#!/usr/bin/env python
"""Read-only replay of archetype-construction placement paths (Plan 4 §3.3).

This is a MEASUREMENT report, never a trading tool. It reconstructs, from raw
``trades``, where each emitted/shadow signal's price actually went after an
observed entry-zone activation, using the SAME pure ``SignalPathSampler`` the
live observer uses, and compares that replay against the sampler telemetry
already persisted in each signal's payload. It emits a Markdown report.

Safety contract (§3.3, binding):
  * DB access uses ONLY the ``BOOKSMART_RO_URL`` environment variable — the
    operator supplies a read-only DSN there. The script REFUSES to start if that
    var is absent OR if any other connection env (e.g. ``DATABASE_URL``, the
    application's read-write DSN) is present. There is no fallback DSN.
  * The one DB transaction issues ``SET TRANSACTION READ ONLY`` and is ALWAYS
    rolled back; there is no DDL/DML code path anywhere in this file.
  * ``--fixture`` mode runs with ZERO DB access and writes only the requested
    report path (used by the test suite and the commit gate).

CLI (fixed):
    PYTHONPATH=src python scripts/replay_signal_construction.py \
        --since 2026-07-13T00:00:00Z --output tasks/archetype-construction-replay-report.md
    PYTHONPATH=src python scripts/replay_signal_construction.py \
        --fixture tests/fixtures/signal_construction_paths.json --output /tmp/plan4-replay.md
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

# Pure observer — the single source of truth for activation + MFE/MAE. Imported
# at module top because it has no DB/feed/EventBus dependency (§1.11).
from booksmart.signals.path_metrics import (
    STATE_TERMINAL,
    TERMINAL_ENTRY_NOT_TOUCHED,
    TERMINAL_HORIZON,
    TERMINAL_INVALIDATION,
    TERMINAL_REVERSED,
    TERMINAL_STOP_HIT,
    TERMINAL_TARGET_LADDER_COMPLETE,
    SignalPathSampler,
)
from booksmart.signals.signal_code import not_episode_code_sql  # noqa: E402

# Connection env names that are FORBIDDEN in this read-only tool's environment.
# The application's read-write DSN is ``DATABASE_URL`` (config.database_url); its
# presence means the shell has write access to the store, which this replay must
# never inherit or reuse.
FORBIDDEN_CONNECTION_ENVS: tuple[str, ...] = ("DATABASE_URL",)
RO_ENV = "BOOKSMART_RO_URL"

_SESSION_PREFIX_RE = re.compile(r"^\d{6}(ASIA|SYD|LON|NY|OFF)\d+$")

# The price prints this study samples an outcome from. Lifted out of the F1
# block so the provenance filter it carries is visible and testable, because
# that filter is the only thing between this harness and a fabricated fill.
TRADE_PRINTS_SQL = (
    "SELECT ts, price FROM trades "
    "WHERE instrument = :instr AND ts >= :start AND ts <= :end "
    "AND source = 'live' "
    "ORDER BY ts"
)

# Lifted out of `run_db` for the same reason. An episode emission shares this
# table and sets `signal_type` to its side, satisfying the only filter (D462).
SIGNALS_SQL = (
    "SELECT signal_code, instrument, payload, generated_at "
    "FROM booksmart_data.signals "
    "WHERE generated_at >= :since AND signal_type IN ('LONG','SHORT') "
    f"AND {not_episode_code_sql('signal_code')} "
    "ORDER BY generated_at"
)

# Lifted out for the same reason again. Scoped by instrument as well as code:
# signal_code has no product component, so a sibling's INVALIDATION would be
# read as evidence that THIS signal's observer terminalised.
LIFECYCLE_EVENTS_SQL = (
    "SELECT update_type, ts FROM booksmart_data.signal_events "
    "WHERE signal_id = :sid "
    "AND split_part(instrument, ':', 1) = split_part(:instr, ':', 1) "
    "AND update_type IN ('INVALIDATION','REVERSED') "
    "ORDER BY ts"
)

# And again, for the same reason: without the instrument predicate the latest
# attempt under a shared code wins whichever product raised it, which put a
# sibling's decision into 43 of 158 replayed signals in production (EI-5 A-V1).
DECISION_JSON_SQL = (
    "SELECT decision_json FROM booksmart_data.signal_attempts "
    "WHERE signal_id = :sid AND decision_json IS NOT NULL "
    "AND split_part(instrument, ':', 1) = split_part(:instr, ':', 1) "
    "ORDER BY created_at DESC LIMIT 1"
)

# The shadow sweep's population, and it spans products on purpose: the study is
# a desk-wide one. `instrument` rides along so the de-dup that consumes it can
# be keyed per product, which a bare signal code cannot be.
SHADOW_ATTEMPTS_SQL = (
    "SELECT signal_id, signal_type, instrument, decision_json "
    "FROM booksmart_data.signal_attempts "
    "WHERE created_at >= :since AND decision_json IS NOT NULL "
    "AND outcome <> 'EMITTED' "
    "ORDER BY created_at"
)


def _product_of(instrument: Any) -> str:
    """The contract, matching `split_part(instrument, ':', 1)` in the SQL.

    Not the root, whatever the name says: `GCZ6:COMEX` gives `GCZ6`, so two
    contracts of one product do not compare equal. Costs nothing on the tape as
    it stands, measured in D492, and the wrong word is what hid that.
    """
    return str(instrument or "").split(":")[0]


class ReplayConfigError(RuntimeError):
    """Raised when the read-only DB configuration contract is violated."""


# ── connection guard ─────────────────────────────────────────────────────────


def resolve_ro_dsn(env: Mapping[str, str]) -> str:
    """Return the read-only DSN, or raise if the RO contract is violated.

    Refuses when any forbidden connection env is present (no reuse of the app
    read-write DSN) or when ``BOOKSMART_RO_URL`` is absent (no fallback).
    """
    for name in FORBIDDEN_CONNECTION_ENVS:
        if env.get(name):
            raise ReplayConfigError(
                f"refusing to start: {name} is set. This read-only replay accepts "
                f"ONLY {RO_ENV} and never reuses the application read-write DSN."
            )
    dsn = env.get(RO_ENV)
    if not dsn:
        raise ReplayConfigError(
            f"{RO_ENV} is required (a read-only DSN). Refusing to start; there is "
            f"no {FORBIDDEN_CONNECTION_ENVS} fallback."
        )
    return dsn


# ── small helpers ────────────────────────────────────────────────────────────


def _num(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        f = float(value)
        if f != f:
            return None
        return f
    return None


def _parse_dt(value: Any) -> datetime | None:
    if isinstance(value, datetime):
        dt = value
    elif isinstance(value, str) and value:
        raw = value.replace("Z", "+00:00")
        try:
            dt = datetime.fromisoformat(raw)
        except ValueError:
            return None
    else:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def _session_of(signal_id: Any) -> str:
    if isinstance(signal_id, str):
        m = _SESSION_PREFIX_RE.match(signal_id)
        if m is not None:
            return m.group(1)
    return "UNKNOWN"


def _mean(values: Sequence[float]) -> float | None:
    vals = [v for v in values if v is not None]
    if not vals:
        return None
    return sum(vals) / len(vals)


def _fmt(value: float | None, digits: int = 2) -> str:
    if value is None:
        return "n/a"
    return f"{value:.{digits}f}"


def _extrema_differ(a: float | None, b: float | None, tick: float) -> bool:
    """True when replay and payload extrema disagree by more than one tick."""
    an, bn = _num(a), _num(b)
    if an is None and bn is None:
        return False
    if an is None or bn is None:
        return True
    return abs(an - bn) > tick


# ── pure replay ──────────────────────────────────────────────────────────────


def replay_one(record: Mapping[str, Any]) -> dict:
    """Replay one signal's path from its once-per-second trade samples.

    Returns a flat summary merging the record's identity with the reconstructed
    metrics and the replay-vs-payload extrema comparison. Pure; never raises on
    a malformed record (missing geometry yields an un-replayable summary).
    """
    tick = _num(record.get("tick")) or 0.0
    signal_type = record.get("signal_type")
    recipe = record.get("recipe")
    payload = record.get("payload_placement_path")
    covered = isinstance(payload, dict)
    # ``eligible`` marks a record that belongs in the §3.5 #3 coverage
    # denominator — an emitted LONG/SHORT signal that SHOULD carry a live
    # placement_path. It defaults True (every emitted signal / fixture record);
    # DB mode sets it False only for shadow-only attempts (no emitted signal, no
    # path), which contribute decision/recipe counts but are not a coverage gap.
    eligible = bool(record.get("eligible", True))

    summary: dict[str, Any] = {
        "signal_id": record.get("signal_id"),
        "session": record.get("session") or _session_of(record.get("signal_id")),
        "signal_type": signal_type,
        "recipe": recipe,
        "decision_kind": record.get("decision_kind"),
        "construction_primary_reason": record.get("construction_primary_reason"),
        "p2_r": _num(record.get("p2_r")),
        "covered": covered,
        "eligible": eligible,
        "replayable": False,
        "activated": False,
        "terminal_reason": None,
        "t1_crossed": False,
        "planned_risk_points": None,
        "planned_risk_ticks": None,
        "t1_reward_points": None,
        "t1_reward_ticks": None,
        "mfe_points": None,
        "mfe_ticks": None,
        "mae_points": None,
        "mae_ticks": None,
        "mfe_r": None,
        "mae_r": None,
        "r_multiple": None,
        "t1_capture_ratio": None,
        "extrema_discrepancy": False,
    }

    if tick <= 0 or signal_type not in ("LONG", "SHORT"):
        return summary

    sampler = SignalPathSampler(tick)
    emitted_at = _parse_dt(record.get("emitted_at")) or datetime.now(timezone.utc)
    path = sampler.initialize(
        signal_type=signal_type,
        entry_price=record.get("entry_price"),
        entry_zone_low=record.get("entry_zone_low"),
        entry_zone_high=record.get("entry_zone_high"),
        emission_price=record.get("emission_price"),
        emitted_at=emitted_at,
        stop=record.get("stop"),
        targets=record.get("targets") or [],
    )
    if path is None:
        return summary
    summary["replayable"] = True

    # Non-price-derived terminal the LIVE observer already recorded (§1.11 #3):
    # a REVERSED / INVALIDATION lifecycle transition terminalises the path at a
    # moment that no price print announces. The replay must stop sampling at that
    # same moment so its extrema window aligns with the payload's frozen window
    # (never sampling PAST the live terminal) and so the outcomes-by-recipe
    # matrix can populate the invalidated / reversed columns.
    lifecycle_reason, lifecycle_at = _lifecycle_terminal(record)

    stop = record.get("stop")
    for sample in record.get("trades") or []:
        ts, price = _unpack_sample(sample)
        if ts is None or price is None:
            continue
        if lifecycle_at is not None and ts > lifecycle_at:
            # This print is past the live lifecycle terminal — outside the
            # measurement window. Stop before folding it in; terminalise below.
            break
        sampler.observe(path, price, ts, signal_type=signal_type, stop=stop)
        if path.get("state") == STATE_TERMINAL:
            break

    # If no price terminal (STOP_HIT / ladder / horizon) preceded the lifecycle
    # moment, apply it now with the sheet's last-sampled-price rule (§1.11 #3).
    if path.get("state") != STATE_TERMINAL and lifecycle_reason is not None:
        sampler.observe_terminal(path, lifecycle_reason, lifecycle_at)

    summary["activated"] = path.get("activation_at") is not None
    summary["terminal_reason"] = path.get("terminal_reason")
    summary["planned_risk_points"] = _num(path.get("planned_risk_points"))
    summary["planned_risk_ticks"] = _num(path.get("planned_risk_ticks"))
    summary["t1_reward_points"] = _num(path.get("t1_reward_points"))
    summary["t1_reward_ticks"] = _num(path.get("t1_reward_ticks"))
    summary["mfe_points"] = _num(path.get("mfe_points"))
    summary["mfe_ticks"] = _num(path.get("mfe_ticks"))
    summary["mae_points"] = _num(path.get("mae_points"))
    summary["mae_ticks"] = _num(path.get("mae_ticks"))

    crosses = path.get("target_crosses") or []
    if crosses and isinstance(crosses[0], dict):
        summary["t1_crossed"] = crosses[0].get("first_cross_at") is not None

    risk = summary["planned_risk_points"]
    if risk and risk > 0:
        if summary["mfe_points"] is not None:
            summary["mfe_r"] = summary["mfe_points"] / risk
        if summary["mae_points"] is not None:
            summary["mae_r"] = summary["mae_points"] / risk
        # P2 R = the planned T1 reward:risk that P2_RISK_REWARD scores on.
        if summary["t1_reward_points"] is not None:
            summary["r_multiple"] = summary["t1_reward_points"] / risk

    # T1 capture ratio = T1 distance / max(MFE, tick) (§3.3).
    t1_dist = summary["t1_reward_points"]
    mfe = summary["mfe_points"]
    if t1_dist is not None and mfe is not None:
        summary["t1_capture_ratio"] = t1_dist / max(mfe, tick)

    if covered:
        summary["extrema_discrepancy"] = _extrema_differ(
            path.get("min_price"), payload.get("min_price"), tick
        ) or _extrema_differ(path.get("max_price"), payload.get("max_price"), tick)

    return summary


def _unpack_sample(sample: Any) -> tuple[datetime | None, float | None]:
    if isinstance(sample, (list, tuple)) and len(sample) >= 2:
        return _parse_dt(sample[0]), _num(sample[1])
    if isinstance(sample, dict):
        return _parse_dt(sample.get("ts")), _num(sample.get("price"))
    return None, None


_LIFECYCLE_REASONS = (TERMINAL_INVALIDATION, TERMINAL_REVERSED)


def _lifecycle_terminal(record: Mapping[str, Any]) -> tuple[str | None, datetime | None]:
    """Return the live non-price lifecycle terminal ``(reason, at)`` for a record.

    The AUTHORITATIVE source is the payload ``placement_path.terminal_reason`` /
    ``terminal_at`` — the frozen record of how the LIVE observer actually
    terminalised. (A ``signal_events`` INVALIDATION / REVERSED row proves an
    event fired, not that the observer path terminalised via it — the observer
    may have hit STOP_HIT first — so the payload, not the event stream, decides
    whether a lifecycle terminal applies.) DB mode additionally attaches the
    queried ``signal_events`` rows under ``lifecycle_events`` and they are used
    only to backfill ``at`` when the payload lacks ``terminal_at``.
    """
    payload = record.get("payload_placement_path")
    if not isinstance(payload, dict):
        return None, None
    reason = payload.get("terminal_reason")
    if reason not in _LIFECYCLE_REASONS:
        return None, None
    at = _parse_dt(payload.get("terminal_at"))
    if at is None:
        for ev in record.get("lifecycle_events") or []:
            if isinstance(ev, Mapping) and ev.get("update_type") == reason:
                at = _parse_dt(ev.get("ts"))
                if at is not None:
                    break
    return reason, at


def replay_records(records: Sequence[Mapping[str, Any]]) -> list[dict]:
    return [replay_one(r) for r in records]


# ── pure report ──────────────────────────────────────────────────────────────

_TERMINAL_LABELS = (
    ("t1", "T1 reached"),
    (TERMINAL_TARGET_LADDER_COMPLETE, "final target"),
    (TERMINAL_STOP_HIT, "stop"),
    (TERMINAL_INVALIDATION, "invalidated"),
    (TERMINAL_REVERSED, "reversed"),
    (TERMINAL_HORIZON, "horizon"),
    (TERMINAL_ENTRY_NOT_TOUCHED, "no-touch"),
)


def build_report(
    replayed: Sequence[Mapping[str, Any]],
    *,
    since: str | None,
    source: str,
    generated_at: datetime | None = None,
) -> str:
    """Render the Markdown replay report (§3.3). Pure — deterministic per input."""
    generated_at = generated_at or datetime.now(timezone.utc)
    total = len(replayed)

    sessions = sorted({r.get("session") or "UNKNOWN" for r in replayed})
    decision_counts = Counter(r.get("decision_kind") or "unknown" for r in replayed)
    recipe_counts = Counter(r.get("recipe") or "NONE" for r in replayed)
    reason_counts = Counter(
        r.get("construction_primary_reason") or "NONE" for r in replayed
    )

    activated = [r for r in replayed if r.get("activated")]
    no_touch = [
        r for r in replayed if r.get("terminal_reason") == TERMINAL_ENTRY_NOT_TOUCHED
    ]
    pre_entry_stop = [
        r
        for r in replayed
        if r.get("terminal_reason") == TERMINAL_STOP_HIT and not r.get("activated")
    ]

    # §3.5 #3 coverage: fraction of ELIGIBLE emitted LONG/SHORT signals that
    # carry a live placement_path. Pathless eligible signals stay in the
    # denominator (counted uncovered); shadow-only attempts (eligible False) are
    # excluded from the coverage measure entirely.
    eligible = [r for r in replayed if r.get("eligible")]
    covered = [r for r in eligible if r.get("covered")]
    eligible_total = len(eligible)
    discrepancies = [r for r in covered if r.get("extrema_discrepancy")]
    coverage_pct = (100.0 * len(covered) / eligible_total) if eligible_total else 0.0
    disc_pct = (100.0 * len(discrepancies) / len(covered)) if covered else 0.0

    # Per-recipe outcome matrix.
    by_recipe: dict[str, Counter] = defaultdict(Counter)
    for r in replayed:
        recipe = r.get("recipe") or "NONE"
        if r.get("t1_crossed"):
            by_recipe[recipe]["t1"] += 1
        term = r.get("terminal_reason")
        if term:
            by_recipe[recipe][term] += 1

    lines: list[str] = []
    lines.append("# Archetype construction — placement path replay")
    lines.append("")
    lines.append(f"- generated_at: {generated_at.isoformat()}")
    lines.append(f"- source: {source}")
    lines.append(f"- since: {since or 'n/a'}")
    lines.append(f"- signals replayed: {total}")
    lines.append(f"- sessions: {len(sessions)} ({', '.join(sessions) or 'none'})")
    lines.append("")

    lines.append("## Decisions")
    for kind, n in sorted(decision_counts.items()):
        lines.append(f"- {kind}: {n}")
    lines.append("")

    lines.append("## Recipe counts")
    for recipe, n in sorted(recipe_counts.items()):
        lines.append(f"- {recipe}: {n}")
    lines.append("")

    lines.append("## Construction primary reasons")
    for reason, n in sorted(reason_counts.items()):
        lines.append(f"- {reason}: {n}")
    lines.append("")

    lines.append("## Activation")
    lines.append(f"- activation (entry touched): {len(activated)}")
    lines.append(f"- no-touch (ENTRY_NOT_TOUCHED): {len(no_touch)}")
    lines.append(f"- pre_entry_stop (STOP_HIT while pending, no fill inferred): {len(pre_entry_stop)}")
    lines.append("")

    lines.append("## Planned vs realised excursion")
    lines.append(f"- mean planned risk (ticks): {_fmt(_mean([r['planned_risk_ticks'] for r in replayed]))}")
    lines.append(f"- mean T1 distance (ticks): {_fmt(_mean([r['t1_reward_ticks'] for r in replayed]))}")
    lines.append(f"- mean P2 R (T1 reward:risk): {_fmt(_mean([r['r_multiple'] for r in replayed if r['r_multiple'] is not None]))}")
    lines.append(f"- mean MFE (points / ticks / R): {_fmt(_mean([r['mfe_points'] for r in activated]))} / {_fmt(_mean([r['mfe_ticks'] for r in activated]))} / {_fmt(_mean([r['mfe_r'] for r in activated]))}")
    lines.append(f"- mean MAE (points / ticks / R): {_fmt(_mean([r['mae_points'] for r in activated]))} / {_fmt(_mean([r['mae_ticks'] for r in activated]))} / {_fmt(_mean([r['mae_r'] for r in activated]))}")
    lines.append(f"- mean T1 capture ratio (T1 distance / max(MFE, tick)): {_fmt(_mean([r['t1_capture_ratio'] for r in activated if r['t1_capture_ratio'] is not None]))}")
    lines.append("")

    lines.append("## Outcomes by recipe")
    lines.append("| recipe | " + " | ".join(label for _, label in _TERMINAL_LABELS) + " |")
    lines.append("|" + "---|" * (len(_TERMINAL_LABELS) + 1))
    for recipe in sorted(by_recipe):
        counts = by_recipe[recipe]
        row = [recipe] + [str(counts.get(key, 0)) for key, _ in _TERMINAL_LABELS]
        lines.append("| " + " | ".join(row) + " |")
    if not by_recipe:
        lines.append("| (none) | " + " | ".join("0" for _ in _TERMINAL_LABELS) + " |")
    lines.append("")

    lines.append("## Sampler coverage")
    lines.append(
        f"- payload-path coverage: {_fmt(coverage_pct)}% "
        f"({len(covered)}/{eligible_total} eligible emitted signals)"
    )
    lines.append(
        f"- replay-vs-payload extrema discrepancies >1 tick: {len(discrepancies)} "
        f"({_fmt(disc_pct)}% of covered)"
    )
    lines.append("")

    lines.append("## Limitations")
    lines.append(
        "These are sampled HYPOTHETICAL signals, not fills — no order was ever "
        "placed, so activation is an observed price touch and not an executed "
        "entry. One-second last-trade sampling can miss sub-second extrema between "
        "prints, so MFE/MAE are lower bounds. Nothing here is a causal "
        "profitability claim; the report measures placement geometry against "
        "realised price paths only."
    )
    lines.append("")

    return "\n".join(lines)


# ── fixture + DB drivers ─────────────────────────────────────────────────────


def load_fixture_records(path: str | Path) -> list[dict]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(data, dict):
        records = data.get("signals", [])
    else:
        records = data
    if not isinstance(records, list):
        raise ReplayConfigError(f"fixture {path} has no 'signals' list")
    return [r for r in records if isinstance(r, dict)]


def run_fixture(fixture_path: str | Path, output_path: str | Path) -> str:
    """Fixture mode: ZERO DB access; write the report to ``output_path``."""
    records = load_fixture_records(fixture_path)
    replayed = replay_records(records)
    report = build_report(replayed, since=None, source=f"fixture:{fixture_path}")
    Path(output_path).write_text(report, encoding="utf-8")
    return report


def _decode_payload(payload: Any) -> dict | None:
    if isinstance(payload, dict):
        return payload
    if isinstance(payload, str):
        try:
            decoded = json.loads(payload)
        except ValueError:
            return None
        return decoded if isinstance(decoded, dict) else None
    return None


def _decision_recipe_reason_p2(decision: dict | None) -> tuple[str | None, str | None, float | None]:
    """Extract (recipe, construction_primary_reason, P2 R) from a decision JSON."""
    recipe = reason = None
    p2_r = None
    if isinstance(decision, dict):
        construction = decision.get("construction")
        if isinstance(construction, dict):
            recipe = construction.get("selected_recipe_id")
        reason = decision.get("construction_primary_reason")
        components = decision.get("components")
        if isinstance(components, dict):
            p2_r = _num(components.get("P2"))
    return recipe, reason, p2_r


def _record_from_db_row(
    payload: dict,
    decision: dict | None,
    trades: list[tuple[datetime, float]],
    lifecycle_events: list[dict] | None = None,
) -> dict:
    """Build a replay record from a persisted signal payload + decision JSON.

    Every row here is an EMITTED LONG/SHORT signal (``booksmart_data.signals``),
    so ``decision_kind`` is ``emitted`` and ``eligible`` is True — a pathless one
    (no ``placement_path``) is a genuine coverage gap that stays in the §3.5 #3
    denominator, counted uncovered.
    """
    placement = payload.get("placement_path") if isinstance(payload, dict) else None
    entry_low = entry_high = None
    if isinstance(placement, dict):
        entry_low = placement.get("entry_zone_low")
        entry_high = placement.get("entry_zone_high")

    recipe, reason, p2_r = _decision_recipe_reason_p2(decision)

    targets = [t.get("price") for t in (payload.get("targets") or []) if isinstance(t, dict)]
    return {
        "signal_id": payload.get("id"),
        "signal_type": payload.get("signal_type"),
        "session": _session_of(payload.get("id")),
        "decision_kind": "emitted",
        "eligible": True,
        "recipe": recipe,
        "construction_primary_reason": reason,
        "p2_r": p2_r,
        "tick": None,  # set by run_db from --tick
        "emitted_at": payload.get("timestamp") or payload.get("generated_at"),
        "entry_price": payload.get("entry_price"),
        "stop": payload.get("stop_loss"),
        "targets": targets,
        "entry_zone_low": entry_low,
        "entry_zone_high": entry_high,
        "payload_placement_path": placement if isinstance(placement, dict) else None,
        "lifecycle_events": lifecycle_events or [],
        "trades": [[ts.isoformat(), price] for ts, price in trades],
    }


def _shadow_record_from_attempt(
    signal_id: Any, signal_type: Any, decision: dict | None, *, tick: float
) -> dict:
    """Build a pathless SHADOW-only record from a non-emitted attempt (§3.3, F5).

    A shadow-only attempt recorded a construction decision but produced no
    emitted signal, so it has no placement_path to replay. It contributes to the
    Decisions / recipe / primary-reason counts but is ``eligible`` False — it is
    not a coverage gap and never enters the extrema comparison.
    """
    recipe, reason, p2_r = _decision_recipe_reason_p2(decision)
    return {
        "signal_id": signal_id,
        "signal_type": signal_type,
        "session": _session_of(signal_id),
        "decision_kind": "shadow",
        "eligible": False,
        "recipe": recipe,
        "construction_primary_reason": reason,
        "p2_r": p2_r,
        "tick": tick,
        "emitted_at": None,
        "entry_price": None,
        "stop": None,
        "targets": [],
        "entry_zone_low": None,
        "entry_zone_high": None,
        "payload_placement_path": None,
        "lifecycle_events": [],
        "trades": [],
    }


def run_db(dsn: str, since: str, output_path: str | Path, *, tick: float) -> str:
    """DB mode: one READ ONLY transaction, always rolled back. No DDL/DML.

    Kept dependency-light and defensive; the report/replay math is the same pure
    code the fixture path exercises.
    """
    from sqlalchemy import create_engine, text  # local import: fixture mode needs no driver

    since_dt = _parse_dt(since)
    if since_dt is None:
        raise ReplayConfigError(f"--since {since!r} is not an ISO-8601 timestamp")

    engine = create_engine(dsn)
    records: list[dict] = []
    conn = engine.connect()
    trans = conn.begin()
    try:
        conn.execute(text("SET TRANSACTION READ ONLY"))
        signal_rows = conn.execute(
            text(SIGNALS_SQL),
            {"since": since_dt},
        ).fetchall()
        sampler = SignalPathSampler(tick)
        emitted_codes: set[tuple[str, str]] = set()
        for row in signal_rows:
            if row.signal_code:
                emitted_codes.add((_product_of(row.instrument), row.signal_code))
            payload = _decode_payload(row.payload)
            if payload is None:
                continue
            emitted = _parse_dt(payload.get("timestamp")) or _parse_dt(row.generated_at)
            if emitted is None:
                continue
            placement = payload.get("placement_path")
            decision_row = conn.execute(
                text(DECISION_JSON_SQL),
                {"sid": row.signal_code, "instr": row.instrument},
            ).fetchone()
            decision = None
            if decision_row is not None and decision_row.decision_json:
                try:
                    decision = json.loads(decision_row.decision_json)
                except ValueError:
                    decision = None

            trades: list[tuple[datetime, float]] = []
            lifecycle_events: list[dict] = []
            if isinstance(placement, dict):
                # F1 window: activation may occur up to the entry-activation
                # timeout (3600s) AFTER emission, and the measurement horizon
                # (3600s) runs from ACTIVATION — so live sampling can extend to
                # emission + activation_timeout + horizon; +660s (the §1.10 event-
                # freshness slot) is the existing slack for the terminal-triggering
                # print on a quiet tape.
                end = (
                    emitted.timestamp()
                    + sampler.activation_timeout_seconds
                    + sampler.horizon_seconds
                    + 660
                )
                trade_rows = conn.execute(
                    text(TRADE_PRINTS_SQL),
                    {
                        "instr": row.instrument,
                        "start": emitted,
                        "end": datetime.fromtimestamp(end, tz=timezone.utc),
                    },
                ).fetchall()
                trades = _downsample_per_second(trade_rows)
                # F2 terminal evidence: the lifecycle transitions the LIVE path
                # may have terminalised on (no price print announces them).
                event_rows = conn.execute(
                    text(LIFECYCLE_EVENTS_SQL),
                    {"sid": row.signal_code, "instr": row.instrument},
                ).fetchall()
                for ev in event_rows:
                    ev_ts = _parse_dt(ev.ts)
                    if ev_ts is not None:
                        lifecycle_events.append(
                            {"update_type": ev.update_type, "ts": ev_ts.isoformat()}
                        )
            # F3: a pathless emitted signal is NOT skipped — it stays an eligible,
            # uncovered record in the coverage denominator.
            record = _record_from_db_row(payload, decision, trades, lifecycle_events)
            record["tick"] = tick
            records.append(record)

        # F5: shadow-only attempts — a recorded construction decision that did NOT
        # emit a signal (no placement_path to replay). They populate the Decisions
        # / recipe / primary-reason counts but never the coverage/extrema measures.
        attempt_rows = conn.execute(
            text(SHADOW_ATTEMPTS_SQL),
            {"since": since_dt},
        ).fetchall()
        for arow in attempt_rows:
            key = (_product_of(arow.instrument), arow.signal_id)
            if arow.signal_id and key in emitted_codes:
                continue  # a retry of a signal that later emitted — not shadow-only
            decision = None
            if arow.decision_json:
                try:
                    decision = json.loads(arow.decision_json)
                except ValueError:
                    decision = None
            records.append(
                _shadow_record_from_attempt(
                    arow.signal_id, arow.signal_type, decision, tick=tick
                )
            )
    finally:
        trans.rollback()  # ALWAYS — read-only replay never commits
        conn.close()
        engine.dispose()

    replayed = replay_records(records)
    report = build_report(replayed, since=since, source=f"db:{_dsn_host(dsn)}")
    Path(output_path).write_text(report, encoding="utf-8")
    return report


def _downsample_per_second(trade_rows: Sequence[Any]) -> list[tuple[datetime, float]]:
    """First trade per exchange-second, mirroring the live once-per-second seam."""
    out: list[tuple[datetime, float]] = []
    last_second: int | None = None
    for row in trade_rows:
        ts = _parse_dt(row.ts)
        price = _num(row.price)
        if ts is None or price is None:
            continue
        second = int(ts.timestamp())
        if second != last_second:
            out.append((ts, price))
            last_second = second
    return out


def _dsn_host(dsn: str) -> str:
    return dsn.split("@")[-1] if "@" in dsn else "read-only"


# ── CLI ──────────────────────────────────────────────────────────────────────


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Read-only replay of archetype-construction placement paths."
    )
    parser.add_argument("--since", help="ISO-8601 window start (DB mode).")
    parser.add_argument("--output", required=True, help="Report output path.")
    parser.add_argument(
        "--fixture", help="Fixture JSON path; enables ZERO-DB fixture mode."
    )
    parser.add_argument(
        "--tick",
        type=float,
        default=0.10,
        help="Product tick for DB-mode replay (default GC 0.10).",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)

    if args.fixture:
        # Fixture mode: no environment / DB access at all.
        run_fixture(args.fixture, args.output)
        print(f"fixture replay report written: {args.output}")
        return 0

    if not args.since:
        print("error: --since is required in DB mode (or use --fixture)", file=sys.stderr)
        return 2
    try:
        dsn = resolve_ro_dsn(os.environ)
    except ReplayConfigError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    run_db(dsn, args.since, args.output, tick=args.tick)
    print(f"read-only replay report written: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
