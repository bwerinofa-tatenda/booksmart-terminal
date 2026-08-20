#!/usr/bin/env python3
"""Backfill ~3 months of one-minute OHLCV bars from Rithmic HISTORY_PLANT into PG.

Issues SEQUENTIAL template-202 minute-bar replays over a single persistent
HISTORY_PLANT connection (one login, reused across chunks; reconnect+relogin on
socket error, max 3 retries per chunk).  Each symbol's window is split oldest-
first into ``--chunk-days`` slices; collected closed minute bars are converted to
:class:`Bar` objects and UPSERTed via :class:`BarRepository` with source=history.

This is an OPERATOR script: it connects to live Rithmic and the live DB.  Do not
run it from CI.  ``--dry-run`` skips all DB work (no init_postgres, no writes).

Usage:
    python scripts/backfill_minute_bars.py --symbols GCQ6,GCM6,GCJ6 \
        --exchange COMEX --months 3 --chunk-days 7 [--db-url ...] [--dry-run]

Usage note:
    Use ``--kind minute`` for the normal write path. ``daily`` and
    ``volume_profile`` reuse the same replay plumbing for capability checks and
    fetch validation; keep them on ``--dry-run`` unless a write path is added.
"""

import argparse
import asyncio
import os
import ssl
import struct
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).parent.parent
# scripts/ are run from repo root; put src/ on the path so booksmart imports work
# (mirrors scripts/setup_db.py and scripts/audit_pipeline.py).
sys.path.insert(0, str(ROOT / "src"))


def _load_env() -> None:
    """Load operator env (.env, then .env.prod for Rithmic creds).

    Called from :func:`main` rather than at import time so that unit tests
    importing this module for its pure helpers (parse_args, build_replay_request,
    _decode_fields) do not pull the developer's .env into ``os.environ``. A leaked
    RITHMIC_INSTRUMENTS there silently steers ActiveInstrumentProvider onto its
    env-fallback tier and poisons the instrument-routing tests run later.
    """
    load_dotenv(ROOT / ".env")
    if not os.getenv("RITHMIC_USER"):
        # Root .env keeps Rithmic creds empty; fall back to .env.prod values.
        load_dotenv(ROOT / ".env.prod", override=True)

try:
    import websockets
except ImportError:
    websockets = None

# ---------------------------------------------------------------------------
# Protobuf helpers (hand-encoded, copied from scripts/probe_history_depth.py)
# ---------------------------------------------------------------------------


def _encode_varint(value: int) -> bytes:
    parts = []
    while value > 0x7F:
        parts.append((value & 0x7F) | 0x80)
        value >>= 7
    parts.append(value & 0x7F)
    return bytes(parts)


def _field_varint(field_number: int, value: int) -> bytes:
    return _encode_varint((field_number << 3) | 0) + _encode_varint(value)


def _field_string(field_number: int, value: str) -> bytes:
    encoded = value.encode("utf-8")
    return _encode_varint((field_number << 3) | 2) + _encode_varint(len(encoded)) + encoded


def _decode_varint(data: bytes, pos: int) -> tuple[int, int]:
    result = 0
    shift = 0
    while True:
        b = data[pos]
        result |= (b & 0x7F) << shift
        pos += 1
        if not (b & 0x80):
            break
        shift += 7
    return result, pos


def _decode_fields(data: bytes) -> dict:
    """Decode protobuf message into {field_number: [values]}."""
    fields: dict[int, list] = {}
    pos = 0
    while pos < len(data):
        tag, pos = _decode_varint(data, pos)
        field_number = tag >> 3
        wire_type = tag & 0x07
        if wire_type == 0:
            value, pos = _decode_varint(data, pos)
        elif wire_type == 1:
            value = struct.unpack_from("<d", data, pos)[0]
            pos += 8
        elif wire_type == 2:
            length, pos = _decode_varint(data, pos)
            value = data[pos : pos + length]
            pos += length
            try:
                value = value.decode("utf-8")
            except UnicodeDecodeError:
                pass
        elif wire_type == 5:
            value = struct.unpack_from("<f", data, pos)[0]
            pos += 4
        else:
            raise ValueError(f"Unknown wire type {wire_type} at pos {pos}")
        fields.setdefault(field_number, []).append(value)
    return fields


def frame(payload: bytes) -> bytes:
    return struct.pack(">I", len(payload)) + payload


def unframe_all(raw: bytes) -> list[bytes]:
    """A WS message holds one length-prefixed proto today; parse defensively for N."""
    payloads = []
    pos = 0
    while pos + 4 <= len(raw):
        (length,) = struct.unpack_from(">I", raw, pos)
        payloads.append(raw[pos + 4 : pos + 4 + length])
        pos += 4 + length
    return payloads


# ---------------------------------------------------------------------------
# Rithmic field registry + templates (subset used for minute-bar replay)
# ---------------------------------------------------------------------------
TEMPLATE_ID = 154467
TEMPLATE_VERSION = 153634
USER_MSG = 132760
RQ_HANDLER_RP_CODE = 132764
RP_CODE = 132766
SYSTEM_NAME = 153628
INFRA_TYPE = 153621
USER = 131003
PASSWORD = 130004
APP_NAME = 130002
APP_VERSION = 131803
HEARTBEAT_INTERVAL = 153633
SYMBOL = 110100
EXCHANGE = 110101
BAR_TYPE = 119200
BAR_TYPE_PERIOD = 119112
START_INDEX = 153002
FINISH_INDEX = 153003
USER_MAX_COUNT = 154020
DIRECTION = 149253  # FIRST=1, LAST=2
TIME_ORDER = 149307  # FORWARDS=1, BACKWARDS=2
MARKER = 119100
TB_NUM_TRADES = 119109
TB_VOLUME = 119110
TB_BID_VOL = 119117
TB_ASK_VOL = 119118
OPEN_PRICE = 100019
CLOSE_PRICE = 100021
HIGH_PRICE = 100012
LOW_PRICE = 100013
HB_SSBOE = 150100
HB_USECS = 150101

TMPL_LOGIN_REQ = 10
TMPL_LOGIN_RESP = 11
TMPL_HB_REQ = 18
TMPL_HB_RESP = 19
TMPL_REJECT = 75
TMPL_FORCED_LOGOUT = 77
TMPL_TIME_BAR_REPLAY = 202
TMPL_TIME_BAR_REPLAY_RESP = 203
TMPL_VOLUME_PROFILE_REPLAY = 208
TMPL_VOLUME_PROFILE_REPLAY_RESP = 209

BAR_TYPE_MINUTE = 2
BAR_TYPE_DAILY = 3
VP_BAR_TYPE_PERIOD = 119215
SECONDS_PER_DAY = 86400
DAYS_PER_MONTH = 30.44  # average calendar month
SUPPORTED_KINDS = ("minute", "volume_profile", "daily")


def fmt_ts(ssboe: int) -> str:
    return datetime.fromtimestamp(ssboe, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


# ---------------------------------------------------------------------------
# Connection / replay plumbing
# ---------------------------------------------------------------------------


class _Done(Exception):
    pass


class ChunkTimeoutError(RuntimeError):
    """A chunk replay exceeded its drain timeout; the socket may be stale.

    Raised (not swallowed) so the caller reconnects and retries the chunk.
    """


async def hp_login(cfg: dict, infra_type: int = 3):
    """Fresh WSS connection logged into HISTORY_PLANT (infra 3)."""
    if websockets is None:
        raise RuntimeError("pip install websockets")
    ws = await websockets.connect(cfg["uri"], ssl=cfg["ssl_ctx"], max_size=None)
    msg = (
        _field_varint(TEMPLATE_ID, TMPL_LOGIN_REQ)
        + _field_string(TEMPLATE_VERSION, "3.9")
        + _field_string(USER, cfg["user"])
        + _field_string(PASSWORD, cfg["password"])
        + _field_string(APP_NAME, "booksmart_backfill")
        + _field_string(APP_VERSION, "1.0.0")
        + _field_string(SYSTEM_NAME, cfg["system"])
        + _field_varint(INFRA_TYPE, infra_type)
    )
    await ws.send(frame(msg))
    async with asyncio.timeout(15):
        while True:
            for payload in unframe_all(await ws.recv()):
                f = _decode_fields(payload)
                if f.get(TEMPLATE_ID, [None])[0] != TMPL_LOGIN_RESP:
                    continue
                rp = [str(c) for c in f.get(RP_CODE, [])]
                if not rp or rp[0] != "0":
                    await ws.close()
                    raise RuntimeError(f"login failed: rp={rp} msg={f.get(USER_MSG)}")
                return ws, f.get(HEARTBEAT_INTERVAL, [None])[0]


def _bar_from_time(f: dict) -> dict | None:
    if CLOSE_PRICE not in f or MARKER not in f:
        return None
    return {
        "ssboe": f[MARKER][0],
        "open": f.get(OPEN_PRICE, [None])[0],
        "high": f.get(HIGH_PRICE, [None])[0],
        "low": f.get(LOW_PRICE, [None])[0],
        "close": f[CLOSE_PRICE][0],
        "volume": f.get(TB_VOLUME, [0])[0],
        "bid_volume": f.get(TB_BID_VOL, [0])[0],
        "ask_volume": f.get(TB_ASK_VOL, [0])[0],
        "num_trades": f.get(TB_NUM_TRADES, [0])[0],
    }


def time_bar_req(sym, exch, *, bar_type, period, start, finish):
    """Time-bar replay request (no user_max_count: drain the whole window)."""
    return (
        _field_varint(TEMPLATE_ID, TMPL_TIME_BAR_REPLAY)
        + _field_string(SYMBOL, sym)
        + _field_string(EXCHANGE, exch)
        + _field_varint(BAR_TYPE, bar_type)
        + _field_varint(BAR_TYPE_PERIOD, period)
        + _field_varint(START_INDEX, start)
        + _field_varint(FINISH_INDEX, finish)
    )


def volume_profile_req(sym, exch, period, start, finish):
    """Volume-profile minute-bar replay request."""
    return (
        _field_varint(TEMPLATE_ID, TMPL_VOLUME_PROFILE_REPLAY)
        + _field_string(SYMBOL, sym)
        + _field_string(EXCHANGE, exch)
        + _field_varint(VP_BAR_TYPE_PERIOD, period)
        + _field_varint(START_INDEX, start)
        + _field_varint(FINISH_INDEX, finish)
    )


def build_replay_request(sym, exch, kind, start, finish):
    if kind == "minute":
        return (
            time_bar_req(
                sym,
                exch,
                bar_type=BAR_TYPE_MINUTE,
                period=1,
                start=start,
                finish=finish,
            ),
            TMPL_TIME_BAR_REPLAY_RESP,
        )
    if kind == "daily":
        return (
            time_bar_req(
                sym,
                exch,
                bar_type=BAR_TYPE_DAILY,
                period=1,
                start=start,
                finish=finish,
            ),
            TMPL_TIME_BAR_REPLAY_RESP,
        )
    if kind == "volume_profile":
        return (
            volume_profile_req(sym, exch, 1, start, finish),
            TMPL_VOLUME_PROFILE_REPLAY_RESP,
        )
    raise ValueError(f"unsupported kind: {kind}")


def _is_unavailable(error: str | None) -> bool:
    """True when an error means the contract is gone from Rithmic (rp_code 7).

    The probe's terminator surfaces ``rp_code=['7'] ...`` /
    ``rq_handler_rp_code=['7'] ...`` with a 'reference data not available'
    user_msg when a contract has been deleted; match either shape.
    """
    if not error:
        return False
    low = error.lower()
    return "'7'" in error or "reference data not available" in low


async def replay_chunk(
    ws,
    request: bytes,
    *,
    response_template_id: int,
    cap: int = 25000,
    timeout_s: float = 120.0,
):
    """Drain one minute-bar replay over an EXISTING connection.

    Returns ``(bars, error)``.  Terminator semantics mirror the probe /
    HistoryPlantClient.cs: a response with NO rq_handler_rp_code but WITH rp_code
    ends the stream; non-"0" codes anywhere are errors (recorded in ``error`` and
    returned, NOT raised).  Raises on socket failure or drain timeout
    (:class:`ChunkTimeoutError`) so the caller reconnects and retries the SAME
    chunk — a possibly-stale socket is never reused.
    """
    bars: list[dict] = []
    error: str | None = None
    await ws.send(frame(request))
    try:
        async with asyncio.timeout(timeout_s):
            while True:
                for payload in unframe_all(await ws.recv()):
                    f = _decode_fields(payload)
                    tmpl = f.get(TEMPLATE_ID, [None])[0]
                    if tmpl == TMPL_HB_REQ:
                        hb = _field_varint(TEMPLATE_ID, TMPL_HB_RESP)
                        for fld in (HB_SSBOE, HB_USECS):
                            if fld in f:
                                hb += _field_varint(fld, f[fld][0])
                        await ws.send(frame(hb))
                        continue
                    if tmpl == TMPL_HB_RESP:
                        continue
                    if tmpl == TMPL_REJECT:
                        error = f"REJECT: user_msg={f.get(USER_MSG)} rp={f.get(RP_CODE)}"
                        raise _Done
                    if tmpl == TMPL_FORCED_LOGOUT:
                        error = "forced_logout"
                        raise _Done
                    if tmpl != response_template_id:
                        continue
                    rqh = [str(c) for c in f.get(RQ_HANDLER_RP_CODE, [])]
                    if (
                        response_template_id == TMPL_TIME_BAR_REPLAY_RESP
                        and rqh
                        and any(c not in ("", "0") for c in rqh)
                    ):
                        error = f"rq_handler_rp_code={rqh} user_msg={f.get(USER_MSG)}"
                        raise _Done
                    bar = _bar_from_time(f)
                    if bar:
                        bars.append(bar)
                    if not rqh and f.get(RP_CODE):
                        rp = [str(c) for c in f[RP_CODE]]
                        if any(c not in ("", "0") for c in rp):
                            error = f"rp_code={rp} user_msg={f.get(USER_MSG)}"
                        raise _Done
                    if len(bars) >= cap:
                        error = f"cap {cap} reached (aborted drain)"
                        raise _Done
    except _Done:
        pass
    except TimeoutError as e:
        raise ChunkTimeoutError(f"timeout after {timeout_s:.0f}s") from e
    return bars, error


# ---------------------------------------------------------------------------
# Backfill driver
# ---------------------------------------------------------------------------


def _chunk_windows(start: int, end: int, chunk_days: int) -> list[tuple[int, int]]:
    """Split [start, end] into oldest-first windows of at most ``chunk_days``."""
    step = chunk_days * SECONDS_PER_DAY
    windows = []
    cursor = start
    while cursor < end:
        windows.append((cursor, min(cursor + step, end)))
        cursor += step
    return windows


async def backfill_symbol(ws_holder, cfg, sym, exch, windows, cap, timeout_s, kind):
    """Replay every chunk for one symbol, reusing/reconnecting the shared socket.

    ``ws_holder`` is a single-element list carrying the live connection so a
    relogin can hand the fresh socket back to the caller for later symbols.
    Returns ``(bars_by_ssboe, unavailable)``.  On rp_code 7 the whole symbol is
    treated as deleted: remaining chunks are skipped.
    """
    bars_by_ssboe: dict[int, dict] = {}
    for w_start, w_end in windows:
        for attempt in range(3):
            ws = ws_holder[0]
            try:
                request, response_template_id = build_replay_request(
                    sym,
                    exch,
                    kind,
                    w_start,
                    w_end,
                )
                bars, error = await replay_chunk(
                    ws,
                    request,
                    response_template_id=response_template_id,
                    cap=cap,
                    timeout_s=timeout_s,
                )
            except Exception as e:  # socket-level failure: reconnect + retry
                print(
                    f"  {sym} chunk [{fmt_ts(w_start)} .. {fmt_ts(w_end)}] "
                    f"socket error ({type(e).__name__}: {e}); "
                    f"reconnecting (attempt {attempt + 1}/3)"
                )
                try:
                    await ws.close()
                except Exception:
                    pass
                try:
                    ws_holder[0], _ = await hp_login(cfg)
                except Exception as le:
                    print(f"  {sym} relogin failed: {type(le).__name__}: {le}")
                continue

            if _is_unavailable(error):
                print(f"  {sym} unavailable (deleted from Rithmic) [{error}]")
                return bars_by_ssboe, True

            for b in bars:
                bars_by_ssboe[b["ssboe"]] = b
            note = f" ({error})" if error else ""
            print(
                f"  {sym} chunk [{fmt_ts(w_start)} .. {fmt_ts(w_end)}]: "
                f"{len(bars)} bars{note}"
            )
            break
        else:
            print(
                f"  {sym} chunk [{fmt_ts(w_start)} .. {fmt_ts(w_end)}]: "
                f"FAILED after 3 attempts; skipping chunk"
            )
    return bars_by_ssboe, False


def _summarize(sym, bars_by_ssboe, written, now, elapsed, kind):
    """Print the per-symbol summary line block."""
    ssboes = sorted(bars_by_ssboe)
    print(f"\n  === {sym} summary ===")
    print(f"    rows fetched: {len(ssboes)}   rows written: {written}")
    if ssboes:
        if kind == "daily":
            gap_label = "gaps >1d"
            gap_count = sum(
                1
                for a, b in zip(ssboes, ssboes[1:], strict=False)
                if b - a > SECONDS_PER_DAY + 120
            )
        else:
            gap_label = "gaps >2min"
            gap_count = sum(
                1 for a, b in zip(ssboes, ssboes[1:], strict=False) if b - a > 120
            )
        print(f"    first bar: {fmt_ts(ssboes[0])} UTC   last bar: {fmt_ts(ssboes[-1])} UTC")
        print(f"    {gap_label}: {gap_count}")
    else:
        print("    (no bars)")
    print(f"    elapsed: {elapsed:.1f}s")


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--symbols", default="GCQ6,GCM6,GCJ6", help="comma-separated symbols")
    ap.add_argument("--exchange", default="COMEX")
    ap.add_argument("--months", type=float, default=3, help="lookback in 30.44-day months")
    ap.add_argument("--chunk-days", type=int, default=7, help="replay window size in days")
    ap.add_argument(
        "--kind",
        choices=SUPPORTED_KINDS,
        default="minute",
        help="replay kind: minute | volume_profile | daily",
    )
    ap.add_argument(
        "--db-url",
        default=os.environ.get("DATABASE_URL"),
        help="async PostgreSQL URL (default: DATABASE_URL env)",
    )
    ap.add_argument("--dry-run", action="store_true", help="fetch only; skip all DB writes")
    return ap.parse_args(argv)


async def main(argv=None):
    _load_env()
    args = parse_args(argv)

    symbols = [s.strip() for s in args.symbols.split(",") if s.strip()]
    if not symbols:
        print("ERROR: no symbols given")
        sys.exit(2)
    if args.kind != "minute" and not args.dry_run:
        print(
            "ERROR: --kind daily|volume_profile is currently fetch-only. "
            "Re-run with --dry-run."
        )
        sys.exit(2)

    gateway = os.getenv("RITHMIC_GATEWAY", "rprotocol-za.rithmic.com")
    if gateway.startswith("wss://"):
        gateway = gateway.removeprefix("wss://").split(":")[0]
    cfg = {
        "uri": f"wss://{gateway}:{os.getenv('RITHMIC_PORT', '443')}/",
        "user": os.getenv("RITHMIC_USER", ""),
        "password": os.getenv("RITHMIC_PASSWORD", ""),
        "system": os.getenv("RITHMIC_SYSTEM", "Rithmic Paper Trading"),
        "ssl_ctx": ssl.create_default_context(),
    }

    now = int(time.time())
    current_minute = now - (now % 60)  # drop the in-progress minute before writing
    start = now - int(args.months * DAYS_PER_MONTH * SECONDS_PER_DAY)
    windows = _chunk_windows(start, now, args.chunk_days)

    print("=" * 72)
    print(f"RITHMIC {args.kind.upper()} BACKFILL")
    print("=" * 72)
    print(f"  gateway: {cfg['uri']}   system: {cfg['system']}   user: {cfg['user']}")
    print(f"  symbols: {symbols}:{args.exchange}")
    print(f"  window:  {fmt_ts(start)} .. {fmt_ts(now)} UTC  ({args.months} months)")
    print(
        f"  chunks:  {len(windows)} x {args.chunk_days}d   "
        f"kind={args.kind}   dry_run={args.dry_run}"
    )

    # DB import + init (skipped entirely under --dry-run).
    repo = None
    Bar = None
    if not args.dry_run:
        if not args.db_url:
            print("ERROR: --db-url or DATABASE_URL required (or use --dry-run)")
            sys.exit(2)
        if not args.db_url.startswith("postgresql+asyncpg://"):
            print(
                "ERROR: --db-url must use the async driver scheme "
                "'postgresql+asyncpg://' (got a different/sync scheme)"
            )
            sys.exit(2)
        from booksmart.core.database import get_pg_session, init_postgres
        from booksmart.feeds.bars.repository import BarRepository
        from booksmart.feeds.bars.series import Bar as _Bar

        Bar = _Bar
        await init_postgres(args.db_url)
        repo = BarRepository(session_factory=get_pg_session)

    # One persistent connection, reused across symbols/chunks.
    ws_holder: list = [None]
    ws_holder[0], _ = await hp_login(cfg)
    succeeded = 0
    try:
        for sym in symbols:
            print(f"\n--- {sym} ---")
            t0 = time.monotonic()
            bars_by_ssboe, unavailable = await backfill_symbol(
                ws_holder, cfg, sym, args.exchange, windows, 25000, 120.0, args.kind
            )
            if unavailable:
                _summarize(sym, bars_by_ssboe, 0, now, time.monotonic() - t0, args.kind)
                continue

            written = 0
            if not args.dry_run and bars_by_ssboe:
                bars = [
                    Bar(
                        # Rithmic labels a bar at the instant it ENDS; minute_bars
                        # is keyed on the minute it OPENS, so the stored epoch is
                        # one interval back. Same shift as
                        # feeds.historical.to_open_edge, which the live and replay
                        # paths go through and this script does not.
                        epoch=ssboe - 60,
                        open=float(b["open"]),
                        high=float(b["high"]),
                        low=float(b["low"]),
                        close=float(b["close"]),
                        volume=int(b["volume"]),
                        bid_volume=int(b["bid_volume"]),
                        ask_volume=int(b["ask_volume"]),
                        num_trades=int(b["num_trades"]),
                        source="history",
                    )
                    for ssboe, b in sorted(bars_by_ssboe.items())
                    # The filter reads the VENDOR label, which is unshifted here:
                    # a closed bar has ssboe <= floor(now), the in-progress bar
                    # labels one minute ahead of it.
                    if ssboe <= current_minute
                ]
                written = await repo.upsert_many(
                    bars,
                    instrument=sym,
                    exchange=args.exchange,
                    source="history",
                    chunk_size=1000,
                )

            _summarize(
                sym,
                bars_by_ssboe,
                written,
                now,
                time.monotonic() - t0,
                args.kind,
            )
            if bars_by_ssboe:
                succeeded += 1
    finally:
        if ws_holder[0] is not None:
            try:
                await ws_holder[0].close()
            except Exception:
                pass

    print("\n" + "=" * 72)
    print(f"DONE: {succeeded}/{len(symbols)} symbols returned data")
    sys.exit(0 if succeeded else 1)


if __name__ == "__main__":
    asyncio.run(main())
