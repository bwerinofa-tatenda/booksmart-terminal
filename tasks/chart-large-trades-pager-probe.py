"""Read-only probe: page large_trades through the real HistoryApi the way the
chart's fetchOverlayPages does (D623), and print the result beside the table's
own count for the same window. Writes nothing.

Usage: python pager_probe_lt_1004.py <ROOT> <since_epoch> [before_epoch]
"""

import asyncio
import json
import math
import sys
import time
from datetime import datetime, timezone

from sqlalchemy import text

from booksmart.config import load_config
from booksmart.core.database import close_postgres, get_pg_session, init_postgres
from booksmart.feeds.bars.repository import BarRepository
from booksmart.websocket.history_api import HistoryApi

PAGE = 500  # LARGE_TRADE_PAGE
MAX_ROWS = 8000  # RING_CAPS.largeTrade
OLD_CAP = 250  # RING_CAPS.ring, what the chart held before D623


def next_cursor(row: dict) -> int:
    return math.floor(datetime.fromisoformat(row["ts"]).timestamp()) + 1


async def page_all(api: HistoryApi, root: str, since: int, before: int):
    seen: set[str] = set()
    held: list[dict] = []
    cursor = before
    requests = []
    instrument = ""
    while len(held) < MAX_ROWS:
        reply = await api.get_history(
            {"domain": "large_trades", "root": root, "since": since, "before": cursor, "limit": PAGE}
        )
        instrument = reply.get("instrument") or instrument
        page = reply.get("rows") or []
        fresh = []
        for row in page:
            key = json.dumps(row)
            if key in seen:
                continue
            seen.add(key)
            fresh.append(row)
        held = fresh + held
        requests.append((cursor, len(page), len(fresh)))
        if len(page) < PAGE or not fresh:
            break
        cursor = next_cursor(page[0])
    return instrument, held, requests


async def main() -> None:
    root = sys.argv[1]
    since = int(sys.argv[2])
    before = int(sys.argv[3]) if len(sys.argv) > 3 else int(time.time()) + 1
    await init_postgres(load_config().database_url)
    try:
        api = HistoryApi(
            pg_session_factory=get_pg_session,
            bd_session_factory=None,
            bar_repo=BarRepository(session_factory=get_pg_session),
        )
        instrument, held, requests = await page_all(api, root, since, before)
        async with get_pg_session() as session:
            stored = (
                await session.execute(
                    text(
                        "select count(*), min(ts), max(ts) from public.large_trade_alerts "
                        "where instrument = :i and ts >= :s and ts < :b"
                    ),
                    {
                        "i": instrument,
                        "s": datetime.fromtimestamp(since, tz=timezone.utc),
                        "b": datetime.fromtimestamp(before, tz=timezone.utc),
                    },
                )
            ).one()
    finally:
        await close_postgres()

    ids = [row["trade_id"] for row in held]
    ordered = all(held[n]["ts"] <= held[n + 1]["ts"] for n in range(len(held) - 1))
    print(f"root={root} instrument={instrument!r}")
    print(f"window since={datetime.fromtimestamp(since, tz=timezone.utc).isoformat()} "
          f"before={datetime.fromtimestamp(before, tz=timezone.utc).isoformat()}")
    print(f"requests={len(requests)}")
    for n, (cursor, got, fresh) in enumerate(requests, 1):
        print(f"  request {n}: before={datetime.fromtimestamp(cursor, tz=timezone.utc).isoformat()} "
              f"rows={got} new={fresh}")
    print(f"paged_rows={len(held)} distinct_trade_ids={len(set(ids))} ascending={ordered}")
    print(f"stored_in_window={stored[0]} stored_oldest={stored[1]} stored_newest={stored[2]}")
    if held:
        print(f"paged_oldest={held[0]['ts']} paged_newest={held[-1]['ts']}")
        old = held[-OLD_CAP:]
        print(f"old_ring_would_hold={len(old)} old_ring_oldest={old[0]['ts']}")
        print(f"rows_the_old_ring_dropped={len(held) - len(old)}")
    print(f"VERDICT paged==stored: {len(held) == stored[0]}")


asyncio.run(main())
