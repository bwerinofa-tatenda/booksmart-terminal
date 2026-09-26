"""Specialist-findings digest — GO/NO-GO summary for the shadow specialist run.

Reads the ``staging_specialist_findings`` / ``staging_fusion_panels`` /
``staging_market_briefs`` tables (written dark by the specialist shadow cycle)
and renders a compact GO/NO-GO panel: well-formedness (G1), flow non-double-count
(G2, the directive-match rate), and the per-key degraded breakdown. Mirrors
``signal_attempts_digest``. Best-effort: errors are logged, never raised.

The optional staging-thread post is guarded by a thread-id-0 check (a thread id of
0 = not configured ⇒ no post), mirroring the existing flow-analyst post guard.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone

from ..core.active_instrument import get_active_instrument_provider
from ..signals import repository as signal_repository

logger = logging.getLogger(__name__)


async def build_digest_text(now: datetime | None = None) -> str:
    """Build the specialist GO/NO-GO digest text for the prior 24h."""
    now = now or datetime.now(timezone.utc)
    since = now - timedelta(hours=24)
    # Product scope (S12): GC, ES and NQ each run this job against the ONE shared
    # booksmart_data DB, so an unscoped summary reports all three products' specialists
    # blended and every container prints the same numbers. Scope to THIS process's own
    # product root — the same server-side default the paired history read path applies
    # (websocket/history_api ``_active_root``), and the same root the digest header names
    # so the reader can tell which product the counts describe.
    root = get_active_instrument_provider().root_symbol
    summary = await signal_repository.summarize_staging_specialist_findings(
        since, instrument=root
    )

    well_formed_pct = summary["well_formed_rate"] * 100.0
    directive_pct = summary["directive_match_rate"] * 100.0
    g1 = "GO" if summary["well_formed_rate"] >= 0.95 else (
        "NO-GO" if summary["well_formed_rate"] < 0.90 else "WATCH"
    )
    g2 = "GO" if summary["directive_match_rate"] >= 1.0 else "NO-GO"

    lines = [
        f"Specialist runtime digest — {root} (last 24h)",
        f"  findings: {summary['findings_total']} "
        f"(degraded {summary['findings_degraded']})",
        f"  G1 well-formed: {well_formed_pct:.1f}% [{g1}]",
        f"  panels: {summary['panels']}  briefs: {summary['briefs']}",
        f"  G2 directive-match: {directive_pct:.1f}% [{g2}]",
    ]
    # The rows the S12 backfills could not label (~9% historically) are excluded from
    # every product, so the three counts above are short by this much. Rendered only
    # when non-zero: the excluded set is frozen — the deployed write path stamps every
    # new row — so within a 24h window this line appearing at all means the stamp
    # regressed, and a "0 excluded" line every day is noise that would hide that.
    excluded = (
        summary["excluded_findings"]
        + summary["excluded_panels"]
        + summary["excluded_briefs"]
    )
    if excluded:
        lines.append(
            f"  excluded (no instrument): findings {summary['excluded_findings']}, "
            f"panels {summary['excluded_panels']}, briefs {summary['excluded_briefs']}"
        )

    by_key = summary.get("degraded_by_key") or {}
    if by_key:
        worst = ", ".join(f"{k}:{v}" for k, v in sorted(by_key.items()))
        lines.append(f"  degraded by key: {worst}")

    by_class = summary.get("degraded_by_failure_class") or {}
    if by_class:
        classes = ", ".join(f"{k}:{v}" for k, v in sorted(by_class.items()))
        lines.append(f"  degraded by cause: {classes}")

    # MECH DIRECTIVE diff (Plan 3 C.1) — same 24h window/thread.
    mech = await signal_repository.summarize_mech_directive_diff(since)
    lines.extend(_mech_directive_lines(mech))
    return "\n".join(lines)


def _mech_directive_lines(mech: dict) -> list[str]:
    """Render the MECH DIRECTIVE diff section (Plan 3 C.1) for the digest panel.

    ``summarize_mech_directive_diff`` is still unscoped by product, so this section
    blends GC/ES/NQ while the specialist section above it is scoped to one product.
    The section header says so rather than inheriting the digest header's product —
    ``staging_mech_directives`` is outside the S12 three-table scope, so scoping it is
    a separate change, and an unlabelled blend under a product-labelled digest is the
    misreading that fix exists to prevent.
    """
    lines = [
        "MECH DIRECTIVE diff (last 24h, ALL products)",
        f"  rows: {mech['rows']}  (brain-compared: bias {mech['bias_compared']})",
    ]
    if mech["bias_compared"]:
        lines.append(f"  bias match: {mech['bias_match_rate'] * 100:.1f}%")
    # C.3 checkpoint cell — bias match on cycles where the BRAIN is non-WAIT (the
    # unscoped rate above is padded by brain-WAIT cycles where mech NEUTRAL trivially
    # matches). This is the cell the OPERATOR-TODO C.3 "bias match ≥ 85%" aid reads.
    if mech["bias_match_brain_nonwait_compared"]:
        lines.append(
            f"  bias match (brain non-WAIT, C.3): "
            f"{mech['bias_match_rate_brain_nonwait'] * 100:.1f}% "
            f"(n={mech['bias_match_brain_nonwait_compared']})"
        )
    if mech["regime_compared"]:
        lines.append(f"  regime match: {mech['regime_match_rate'] * 100:.1f}%")
    if mech["conviction_compared"]:
        lines.append(
            f"  conviction exact: {mech['conviction_exact_rate'] * 100:.1f}%"
            f"  ±1-tier: {mech['conviction_within_one_rate'] * 100:.1f}%"
        )
    if mech["dp_compared"]:
        lines.append(
            f"  mean |Δp|: {mech['mean_abs_dp']:.3f} (n={mech['dp_compared']})"
        )
    lines.append(
        f"  WAIT agreement: both {mech['wait_both']} / brain-only "
        f"{mech['wait_brain_only']} / mech-only {mech['wait_mech_only']}"
    )
    lines.append(
        f"  reference-health (mech_shadow {mech['mech_shadow_rows']}): "
        f"failures {mech['reference_failures']} "
        f"({mech['reference_failure_rate'] * 100:.1f}%), "
        f"brain-malformed {mech['brain_malformed']} "
        f"({mech['brain_malformed_rate'] * 100:.1f}%)"
    )
    hist = mech.get("rule_fire_histogram") or {}
    if hist:
        rendered = ", ".join(f"{k}:{v}" for k, v in sorted(hist.items()))
        lines.append(f"  rules fired: {rendered}")
    return lines


async def publish_specialist_digest(
    bot,
    *,
    staging_thread_id: int = 0,
    now: datetime | None = None,
) -> bool:
    """Post the specialist digest to the staging thread, if configured.

    Guarded by a thread-id-0 check: a ``staging_thread_id`` of 0 means the
    staging thread is not configured, so nothing is posted (returns False). On a
    configured thread, the digest is posted via ``broadcast_signal_staging_text``
    when available, else logged. Best-effort: never raises.
    """
    try:
        text = await build_digest_text(now)
        if not staging_thread_id:
            logger.info("specialist_findings_digest.skipped (no staging thread)\n%s", text)
            return False
        poster = getattr(bot, "broadcast_signal_staging_text", None)
        if poster is None:
            logger.info("specialist_findings_digest.no_poster\n%s", text)
            return False
        await poster(text)
        logger.info("specialist_findings_digest.published")
        return True
    except Exception:  # pragma: no cover — defensive
        logger.exception("specialist_findings_digest.publish_failed")
        return False
