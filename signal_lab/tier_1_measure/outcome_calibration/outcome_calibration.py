"""Host-only, read-only outcome calibration over ``signal_events``.

The signal-lifecycle stream records one row per transition (CONFIRMATION /
INVALIDATION / TARGET_HIT / STOP_HIT / REVERSED), written by
``main._persist_signal_event`` on every ``SignalUpdated``. This report joins that
stream to the ``signals`` table (on ``signal_id`` = ``signal_code``) and answers
the post-hoc calibration questions the Telegram ``/signal_stats`` summary cannot:

  * win-rate by confidence tier x trigger (first-target hits vs stop hits),
  * stop-before-target sequencing (did the stop fire before the first target?),
  * time-to-first-target histogram.

``--stream flow_absorption`` and ``--stream uoa_alerts`` retarget the same tool at
the two emitted-alert streams, summarising per-day counts (and, for UOA alerts,
severities + per-symbol rate-limit behaviour).

It is a sibling of ``reaction_calibration/reaction_calibration.py``: argparse,
stdout only, no file writes, reading ``booksmart_data`` over the read-only
``booksmart_ro`` Postgres role (see ``scripts/sql/booksmart_ro.sql``). A bare
filesystem ``--db`` is read as a local SQLite copy instead.

Run from the repo root (or anywhere on the host)::

    python signal_lab/tier_1_measure/outcome_calibration/outcome_calibration.py
    python signal_lab/tier_1_measure/outcome_calibration/outcome_calibration.py --since 2026-06-01
    python signal_lab/tier_1_measure/outcome_calibration/outcome_calibration.py --stream uoa_alerts
"""
from __future__ import annotations

import argparse
import os
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Connection, make_url

_DEFAULT_RO_URL = "postgresql+psycopg2://booksmart_ro@localhost:5432/booksmart"

_STREAMS = ("signal_events", "flow_absorption", "uoa_alerts")

# Time-to-first-target histogram bands: (upper_seconds_exclusive, label).
_TTFT_BANDS: tuple[tuple[float | None, str], ...] = (
    (300.0, "<5m"),
    (900.0, "5-15m"),
    (3600.0, "15-60m"),
    (14400.0, "1-4h"),
    (None, "4h+"),
)


def _resolve_url(target: str | None) -> str:
    """Resolve a SQLAlchemy URL for the read-only ``booksmart_data`` store."""
    if target:
        if "://" in target:
            return target
        return f"sqlite:///{target}"
    env = os.environ.get("BOOKSMART_RO_URL")
    if env:
        return env
    dsn = os.environ.get("DATABASE_URL", "")
    if dsn:
        return dsn.replace("+asyncpg", "+psycopg2")
    return _DEFAULT_RO_URL


def _connect_readonly(target: str | None = None) -> Connection:
    """Open a read-only SQLAlchemy Connection to the ``booksmart_data`` store."""
    return create_engine(_resolve_url(target)).connect()


def _bd(conn: Connection, table: str) -> str:
    """Schema-qualify a ``booksmart_data`` table (folded to default on SQLite)."""
    return table if conn.dialect.name == "sqlite" else f"booksmart_data.{table}"


def _display_url(target: str | None) -> str:
    """Human-readable connection label with any password masked."""
    try:
        return make_url(_resolve_url(target)).render_as_string(hide_password=True)
    except Exception:
        return str(target)


def _window(where: list[str], params: dict[str, object], *, column: str,
            since: str | None, until: str | None) -> None:
    """Append inclusive ISO ``since``/``until`` bounds on ``column``."""
    if since:
        params["since"] = since
        where.append(f"{column} >= :since")
    if until:
        params["until"] = until
        where.append(f"{column} <= :until")


def _as_dt(value: object) -> datetime | None:
    """Coerce a psycopg2 datetime or a SQLite ISO string into a datetime."""
    if value is None:
        return None
    if isinstance(value, datetime):
        return value
    try:
        return datetime.fromisoformat(str(value))
    except ValueError:
        return None


def _ttft_band(seconds: float) -> str:
    for upper, label in _TTFT_BANDS:
        if upper is None or seconds < upper:
            return label
    return _TTFT_BANDS[-1][1]


def _rate(num: int, denom: int) -> str:
    return f"{(100.0 * num / denom):5.1f}%" if denom else "  n/a"


def _build_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Outcome calibration over signal_events (win-rate by tier x trigger, "
            "stop-before-target sequencing, time-to-first-target histogram); "
            "--stream retargets flow_absorption / uoa_alerts."
        ),
    )
    parser.add_argument(
        "--db",
        default=None,
        help=(
            "booksmart_data connection URL (or a local SQLite copy). "
            "Defaults to $BOOKSMART_RO_URL."
        ),
    )
    parser.add_argument(
        "--since",
        default=None,
        help="Inclusive lower bound (ISO date/datetime) on the event ts.",
    )
    parser.add_argument(
        "--until",
        default=None,
        help="Inclusive upper bound (ISO date/datetime) on the event ts.",
    )
    parser.add_argument(
        "--stream",
        choices=_STREAMS,
        default="signal_events",
        help="Which stream to summarise (default: signal_events).",
    )
    return parser.parse_args()


def _fetch_signal_events(conn: Connection, *, since: str | None, until: str | None) -> list:
    where: list[str] = ["e.update_type IN ('TARGET_HIT', 'STOP_HIT')"]
    params: dict[str, object] = {}
    _window(where, params, column="e.ts", since=since, until=until)
    sql = (
        "SELECT s.confidence AS tier, s.trigger AS trigger, "
        "s.generated_at AS generated_at, e.signal_id AS signal_id, "
        "e.update_type AS update_type, e.target_index AS target_index, e.ts AS ts "
        f"FROM {_bd(conn, 'signal_events')} e "
        f"JOIN {_bd(conn, 'signals')} s ON e.signal_id = s.signal_code "
        "WHERE " + " AND ".join(where)
    )
    return conn.execute(text(sql), params).mappings().all()


def _report_signal_events(conn: Connection, *, since: str | None, until: str | None) -> list[str]:
    rows = _fetch_signal_events(conn, since=since, until=until)

    # Per-signal earliest first-target / stop timestamps for sequencing + histogram.
    per_signal: dict[str, dict[str, object]] = {}
    for row in rows:
        tier = row["tier"] or "?"
        trigger = row["trigger"] or "?"
        update_type = row["update_type"]
        target_index = row["target_index"]
        ts = _as_dt(row["ts"])
        sig = row["signal_id"]
        rec = per_signal.setdefault(
            sig, {"generated_at": _as_dt(row["generated_at"]),
                   "first_target_ts": None, "stop_ts": None,
                   "tier": tier, "trigger": trigger}
        )
        if update_type == "TARGET_HIT" and target_index == 0:
            if ts is not None and (
                rec["first_target_ts"] is None or ts < rec["first_target_ts"]
            ):
                rec["first_target_ts"] = ts
        elif update_type == "STOP_HIT":
            if ts is not None and (rec["stop_ts"] is None or ts < rec["stop_ts"]):
                rec["stop_ts"] = ts

    # Win-rate by tier x trigger: count each signal ONCE by its earliest outcome
    # (target-before-stop or target-only is a win; stop-first or stop-only a loss).
    wl: dict[tuple[str, str], dict[str, int]] = {}
    for rec in per_signal.values():
        ft = rec["first_target_ts"]
        st = rec["stop_ts"]
        if ft is None and st is None:
            continue
        cell = wl.setdefault((rec["tier"], rec["trigger"]), {"wins": 0, "stops": 0})
        if ft is not None and (st is None or ft <= st):
            cell["wins"] += 1
        else:
            cell["stops"] += 1

    lines: list[str] = ["## Win-rate by tier x trigger", ""]
    lines.append(
        f"  {'tier':<8} {'trigger':<20} {'wins':>5} {'stops':>6} {'win-rate':>9}"
    )
    if wl:
        for key in sorted(wl):
            tier, trigger = key
            cell = wl[key]
            decided = cell["wins"] + cell["stops"]
            lines.append(
                f"  {tier:<8} {trigger:<20} {cell['wins']:>5} {cell['stops']:>6} "
                f"{_rate(cell['wins'], decided):>9}"
            )
    else:
        lines.append("  (no decided signals)")

    # Stop-before-target sequencing.
    stop_first = target_first = target_only = stop_only = 0
    for rec in per_signal.values():
        ft = rec["first_target_ts"]
        st = rec["stop_ts"]
        if ft is not None and st is not None:
            if st < ft:
                stop_first += 1
            else:
                target_first += 1
        elif ft is not None:
            target_only += 1
        elif st is not None:
            stop_only += 1
    lines.append("")
    lines.append("## Stop-before-target sequencing")
    lines.append("")
    lines.append(f"  target reached, no stop:   {target_only}")
    lines.append(f"  stopped, no target:        {stop_only}")
    lines.append(f"  target before stop:        {target_first}")
    lines.append(f"  stop before target:        {stop_first}")

    # Time-to-first-target histogram.
    hist: dict[str, int] = {label: 0 for _upper, label in _TTFT_BANDS}
    measured = 0
    for rec in per_signal.values():
        ft = rec["first_target_ts"]
        gen = rec["generated_at"]
        if ft is None or gen is None:
            continue
        seconds = (ft - gen).total_seconds()
        if seconds < 0:
            continue
        hist[_ttft_band(seconds)] += 1
        measured += 1
    lines.append("")
    lines.append("## Time-to-first-target histogram")
    lines.append("")
    if measured:
        for _upper, label in _TTFT_BANDS:
            lines.append(f"  {label:<7} {hist[label]:>5}  {_rate(hist[label], measured)}")
    else:
        lines.append("  (no first-target hits)")
    return lines


def _fetch_stream(conn: Connection, table: str, columns: str,
                  *, since: str | None, until: str | None) -> list:
    where: list[str] = []
    params: dict[str, object] = {}
    _window(where, params, column="ts", since=since, until=until)
    sql = f"SELECT {columns} FROM {_bd(conn, table)}"
    if where:
        sql += " WHERE " + " AND ".join(where)
    return conn.execute(text(sql), params).mappings().all()


def _report_flow_absorption(conn: Connection, *, since: str | None, until: str | None) -> list[str]:
    rows = _fetch_stream(
        conn, "flow_absorption_events", "ts, detection_method, side",
        since=since, until=until,
    )
    per_day: dict[str, int] = {}
    by_method: dict[str, int] = {}
    by_side: dict[str, int] = {}
    for row in rows:
        ts = _as_dt(row["ts"])
        day = ts.date().isoformat() if ts is not None else "?"
        per_day[day] = per_day.get(day, 0) + 1
        by_method[row["detection_method"] or "?"] = (
            by_method.get(row["detection_method"] or "?", 0) + 1
        )
        by_side[row["side"] or "?"] = by_side.get(row["side"] or "?", 0) + 1

    lines: list[str] = ["## Flow-absorption events per day", ""]
    if per_day:
        for day in sorted(per_day):
            lines.append(f"  {day}  {per_day[day]:>5}")
    else:
        lines.append("  (no rows)")
    lines.append("")
    lines.append("## By detection method")
    lines.append("")
    for method in sorted(by_method) or []:
        lines.append(f"  {method:<14} {by_method[method]:>5}")
    if not by_method:
        lines.append("  (no rows)")
    lines.append("")
    lines.append("## By side")
    lines.append("")
    for side in sorted(by_side) or []:
        lines.append(f"  {side:<6} {by_side[side]:>5}")
    if not by_side:
        lines.append("  (no rows)")
    return lines


def _dedupe_uoa_alerts(rows: list) -> tuple[list, int]:
    """Drop re-persisted UOA alerts. Returns ``(unique_rows, dropped)`` (S10 / #79).

    ``uoa_alerts.ts`` is the POLL-CYCLE stamp, not a per-alert instant:
    ``UOASnapshotAdapter.process_snapshot`` captures one ``datetime.now()`` and
    stamps every event of that cycle with it, so same-``ts`` rows are the norm and
    ``ts`` alone identifies nothing.

    A collision on the full ``(ts, symbol, signal_type, severity)`` key is always
    the SAME alert persisted twice, never two real ones: ``UOASignalProvider``
    rate-limits on ``symbol:severity`` for 60-300s within one product process, the
    three products' option symbols never overlap, and a restart re-alerts under a
    fresh cycle stamp. Counting the copies inflates every number this report
    exists to produce — the per-day total, the severity buckets, the per-symbol
    rate-limit proxy and the conviction mean that feeds UOA signal weight.

    The dropped count is RETURNED, not swallowed. The write-side cause is still
    unisolated, so the duplicate rate is the evidence that will chase it; a silent
    dedup would launder a live-path defect out of the only report that can see it.
    """
    seen: set[tuple] = set()
    unique: list = []
    for row in rows:
        key = (row["ts"], row["symbol"], row["signal_type"], row["severity"])
        if key in seen:
            continue
        seen.add(key)
        unique.append(row)
    return unique, len(rows) - len(unique)


def _report_uoa_alerts(conn: Connection, *, since: str | None, until: str | None) -> list[str]:
    fetched = _fetch_stream(
        conn, "uoa_alerts", "ts, severity, symbol, signal_type, conviction_weight",
        since=since, until=until,
    )
    rows, duplicates = _dedupe_uoa_alerts(fetched)
    # Per-day total, severity buckets, per-symbol alert counts (rate-limit proxy),
    # and conviction (the premium-ADV bump feeds it), so a multi-day run shows
    # daily rate-limit + conviction behaviour rather than a window blur.
    per_day: dict[str, dict[str, object]] = {}
    for row in rows:
        ts = _as_dt(row["ts"])
        day = ts.date().isoformat() if ts is not None else "?"
        rec = per_day.setdefault(
            day, {"total": 0, "by_severity": {}, "by_symbol": {}, "conviction": []}
        )
        rec["total"] += 1
        severity = row["severity"] or "?"
        rec["by_severity"][severity] = rec["by_severity"].get(severity, 0) + 1
        symbol = row["symbol"] or "?"
        rec["by_symbol"][symbol] = rec["by_symbol"].get(symbol, 0) + 1
        conviction = row["conviction_weight"]
        if conviction is not None:
            rec["conviction"].append(float(conviction))

    lines: list[str] = ["## UOA alerts per day", ""]
    if duplicates:
        lines.append(
            f"  ({duplicates} duplicate row(s) dropped, "
            f"{_rate(duplicates, len(fetched)).strip()} of {len(fetched)} fetched — "
            "same (ts, symbol, signal_type, severity); write-side cause open, S10)"
        )
        lines.append("")
    if not per_day:
        lines.append("  (no rows)")
        return lines
    for day in sorted(per_day):
        rec = per_day[day]
        by_severity = rec["by_severity"]
        by_symbol = rec["by_symbol"]
        lines.append(f"  {day}  {rec['total']:>5} alerts")
        severities = " ".join(f"{name}={by_severity[name]}" for name in sorted(by_severity))
        lines.append(f"    By severity:  {severities}")
        conviction = rec["conviction"]
        if conviction:
            mean_c = sum(conviction) / len(conviction)
            lines.append(
                f"    Conviction (premium-ADV bump feeds it): "
                f"mean={mean_c:.2f} max={max(conviction):.2f}"
            )
        lines.append("    Alerts per symbol (rate-limit behaviour):")
        for symbol, count in sorted(by_symbol.items(), key=lambda kv: (-kv[1], kv[0]))[:15]:
            lines.append(f"      {symbol:<16} {count:>5}")
    return lines


def build_report(
    db_path: str | None,
    *,
    stream: str = "signal_events",
    since: str | None = None,
    until: str | None = None,
) -> str:
    """Build the outcome-calibration report as a string (read-only, no writes)."""
    conn = _connect_readonly(db_path)
    try:
        if stream == "flow_absorption":
            body = _report_flow_absorption(conn, since=since, until=until)
        elif stream == "uoa_alerts":
            body = _report_uoa_alerts(conn, since=since, until=until)
        else:
            body = _report_signal_events(conn, since=since, until=until)
    finally:
        conn.close()

    header = [
        "# Signal Outcome Calibration",
        "",
        f"db:     {_display_url(db_path)}",
        f"stream: {stream}",
        f"since:  {since or 'all'}",
        f"until:  {until or 'now'}",
        "",
    ]
    return "\n".join(header + body) + "\n"


def main() -> None:
    # Load .env at CLI time (NOT import time): importing this module for its
    # helpers in tests must not leak host/prod env into the test session.
    load_dotenv(Path(__file__).resolve().parents[3] / ".env")
    args = _build_args()
    print(
        build_report(
            args.db,
            stream=args.stream,
            since=args.since,
            until=args.until,
        )
    )


if __name__ == "__main__":
    main()
