"""Row 9w, the weekend test: read the persisted heatmap archive over the wire.

`tasks/book-persistence-plan.md` A4 step 7 (success criterion 9) has two halves
and this probe serves both.

* Half one, the STABILITY comparison, and it is asserted. Issue the same
  FIXED-window request twice, several hours apart, and compare. A trailing
  window moves with the clock and would differ between the two issues for a
  legitimate reason, which is exactly how that check can be made to pass while
  proving nothing. `payload_sha256` below is the whole comparison: it covers
  every column's timestamp and every column's bytes, so one string settles
  "identical column count, identical newest ts, identical bytes".
* Half two, the SESSION-CLOSE profile, and it is reported rather than asserted.
  Ask for the trailing window over the closed period and read the returned
  `level_count` and `dropped` profile. Goal criterion 9 asks which of three
  outcomes occurred, so this prints the evidence and names no outcome.

WHY IT RUNS INSIDE THE PRODUCT CONTAINER, which is the part not to change. The
WebSocket port is unpublished and the auth gate is armed, so a host-side client
would need a session token in the terminal. Running here, the token is minted
in-process from the container's own WS_AUTH_SECRET, is valid for two minutes,
and never crosses into a shell, a log or a transcript. The same is true of the
Origin, which is read from the container's own allowlist.

Read-only. It issues one action, `get_heatmap_columns`, and subscribes to
nothing, so it cannot disturb a live client or the 20 Hz column stream.

    docker compose --env-file .env.prod -p booksmart exec -T booksmart-nq \
        python /app/scripts/probe_heatmap_weekend.py NQZ6 fixed \
        2026-08-28T18:00:00Z 2026-08-28T21:00:00Z

    docker compose --env-file .env.prod -p booksmart exec -T booksmart-nq \
        python /app/scripts/probe_heatmap_weekend.py NQZ6 trailing 72

Exit codes: 0 on a reply, 1 on a bad invocation, 2 on a transport or protocol
failure. A window that legitimately holds no columns is a RESULT, not an error,
and exits 0 with `columns: 0`.
"""

from __future__ import annotations

import asyncio
import base64
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone

import websockets

from booksmart.heatmap.column import HEADER_SIZE, decode_header
from booksmart.websocket.auth import issue_session_token

WS_URL = os.environ.get("PROBE_WS_URL", "ws://127.0.0.1:8765")
JSON_SUBPROTOCOL = "booksmart-json-v1"
AUTH_SUBPROTOCOL_PREFIX = "booksmart-auth."

# A page cap, not a column cap. The server bounds a page by max_columns and by
# max_read_bytes, so a wide window pages; without a cap a misread cursor would
# loop. 64 pages at the 2000-column default is far past any 72-hour window.
MAX_PAGES = 64
TOKEN_TTL_SECONDS = 120
MAX_FRAME_BYTES = 24 * 1024 * 1024


def _usage() -> None:
    print(
        "usage: probe_heatmap_weekend.py <instrument> fixed <from_iso> <to_iso>\n"
        "       probe_heatmap_weekend.py <instrument> trailing <hours>",
        file=sys.stderr,
    )


def _parse_iso_ms(text: str) -> int:
    stamp = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=timezone.utc)
    return int(stamp.timestamp() * 1000)


def _iso(epoch_ms: int | None) -> str | None:
    if epoch_ms is None:
        return None
    return datetime.fromtimestamp(epoch_ms / 1000.0, tz=timezone.utc).isoformat()


async def _await_reply(ws, req_id: str) -> dict:
    """Drain pushed events until the REPLY carrying this reqId arrives."""
    deadline = time.monotonic() + 60
    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError(f"no reply for {req_id} within 60s")
        raw = await asyncio.wait_for(ws.recv(), timeout=remaining)
        if isinstance(raw, bytes):
            # A heat column or another pre-encoded binary frame. Not ours.
            continue
        try:
            message = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if isinstance(message, dict) and message.get("reqId") == req_id:
            return message


async def _read_window(instrument: str, from_ms: int, to_ms: int) -> dict:
    secret = os.environ.get("WS_AUTH_SECRET", "")
    if not secret:
        raise RuntimeError("WS_AUTH_SECRET is not set in this container")
    origins = [o.strip() for o in os.environ.get("WS_AUTH_ALLOWED_ORIGINS", "").split(",") if o.strip()]

    token = issue_session_token(secret, ttl_seconds=TOKEN_TTL_SECONDS)
    connect_kwargs = {
        "subprotocols": [AUTH_SUBPROTOCOL_PREFIX + token, JSON_SUBPROTOCOL],
        "open_timeout": 20,
        "close_timeout": 5,
        # The library default is 1 MiB and one page is larger than that:
        # measured 2026-08-26, a 6-hour NQ window returned 2,082,482 bytes and
        # closed the socket with 1009 message-too-big. The server bounds a page
        # at HEATMAP_STORE_MAX_READ_BYTES of RAW frame bytes and base64 inflates
        # it by a third, so this is sized above the 8 MiB default plus that.
        "max_size": MAX_FRAME_BYTES,
    }
    if origins:
        connect_kwargs["origin"] = origins[0]

    pages: list[dict] = []
    columns: list[tuple[int, bytes]] = []
    cursor = None
    tier = None
    started = time.monotonic()

    async with websockets.connect(WS_URL, **connect_kwargs) as ws:
        for page_index in range(MAX_PAGES):
            request = {
                "action": "get_heatmap_columns",
                "reqId": f"weekend-{page_index}",
                "instrument": instrument,
                "from_ms": from_ms,
                "to_ms": to_ms,
            }
            if cursor is not None:
                request["next_before"] = cursor
                # A-D24 gate 3 blocker 4: page 2 spans a narrower window, so the
                # tier must be pinned or the server may hand back a finer one and
                # the pages would join two resolutions under one label.
                request["tier"] = tier
            await ws.send(json.dumps(request))

            # An authenticated socket also carries pushed events (the latest
            # brief on connect, and any broadcast that lands mid-read), so the
            # first frame back is not necessarily the reply. Match on reqId.
            reply = await _await_reply(ws, request["reqId"])
            if not reply.get("ok", False):
                raise RuntimeError(f"server rejected the request: {reply.get('error')}")
            data = reply.get("data") or {}
            tier = data.get("tier")
            page_columns = data.get("columns") or []
            for column in page_columns:
                columns.append((int(column["ts"]), base64.b64decode(column["b64"])))
            pages.append(
                {
                    "page": page_index,
                    "columns": len(page_columns),
                    "truncated": bool(data.get("truncated")),
                    "tier": tier,
                    "tier_seconds": data.get("tier_seconds"),
                }
            )
            cursor = data.get("next_before")
            if not data.get("truncated") or cursor is None:
                break

    columns.sort(key=lambda item: item[0])

    digest = hashlib.sha256()
    payload_bytes = 0
    level_counts: list[int] = []
    dropped_total = 0
    undecodable = 0
    # Goal criterion 9's three outcomes are not separable from level_count
    # alone: a book that FREEZES and a book that keeps updating both report a
    # steady non-zero count. What separates them is whether the levels change,
    # so the body of each frame is hashed with its header timestamp removed and
    # the repeats are counted. A long identical run over a closed session is
    # the "frozen wall" signature and is the only one that needs a decision.
    body_hashes: list[str] = []
    for epoch_ms, frame in columns:
        digest.update(str(epoch_ms).encode("ascii"))
        digest.update(frame)
        payload_bytes += len(frame)
        try:
            header = decode_header(frame)
        except ValueError:
            undecodable += 1
            continue
        level_counts.append(header.level_count)
        dropped_total += header.dropped
        body_hashes.append(hashlib.sha256(frame[HEADER_SIZE:]).hexdigest())

    longest_run = 0
    current_run = 0
    previous = None
    for body in body_hashes:
        current_run = current_run + 1 if body == previous else 1
        longest_run = max(longest_run, current_run)
        previous = body

    level_counts.sort()
    return {
        "instrument": instrument,
        "from_ms": from_ms,
        "to_ms": to_ms,
        "from_iso": _iso(from_ms),
        "to_iso": _iso(to_ms),
        "tier": tier,
        "pages": pages,
        "columns": len(columns),
        "oldest_ts": _iso(columns[0][0]) if columns else None,
        "newest_ts": _iso(columns[-1][0]) if columns else None,
        "payload_bytes": payload_bytes,
        "payload_sha256": digest.hexdigest(),
        "undecodable": undecodable,
        "level_count_min": level_counts[0] if level_counts else None,
        "level_count_median": level_counts[len(level_counts) // 2] if level_counts else None,
        "level_count_max": level_counts[-1] if level_counts else None,
        "level_count_zero_columns": sum(1 for value in level_counts if value == 0),
        "distinct_frame_bodies": len(set(body_hashes)),
        "longest_identical_run": longest_run,
        "dropped_total": dropped_total,
        "read_seconds": round(time.monotonic() - started, 3),
        "read_at": datetime.now(tz=timezone.utc).isoformat(),
    }


def main() -> int:
    if len(sys.argv) < 3:
        _usage()
        return 1
    instrument = sys.argv[1]
    mode = sys.argv[2]

    if mode == "fixed":
        if len(sys.argv) != 5:
            _usage()
            return 1
        from_ms = _parse_iso_ms(sys.argv[3])
        to_ms = _parse_iso_ms(sys.argv[4])
    elif mode == "trailing":
        if len(sys.argv) != 4:
            _usage()
            return 1
        to_ms = int(time.time() * 1000)
        from_ms = to_ms - int(float(sys.argv[3]) * 3600 * 1000)
    else:
        _usage()
        return 1

    if to_ms <= from_ms:
        print("to must be later than from", file=sys.stderr)
        return 1

    try:
        result = asyncio.run(_read_window(instrument, from_ms, to_ms))
    except Exception as exc:
        print(json.dumps({"error": f"{type(exc).__name__}: {exc}"}), file=sys.stderr)
        return 2

    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
