"""Regenerate the 30m bias on past marks (tasks/bias-replay-brief-2026-10-19.md).

Runs the live path of ``outlook/service.py:_once`` with ``as_of`` set to each mark and appends one
JSON line per run to a file. It never writes the database and never publishes on the event bus.
Run it inside the ``booksmart`` container (the API key and database settings live there) with the
tree's ``src/`` first on ``PYTHONPATH``.
"""

from __future__ import annotations

import argparse
import asyncio
import contextvars
import http.client
import json
import re
import sys
import urllib.error
import urllib.request
from collections import Counter
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from booksmart.outlook import models
from booksmart.outlook.facts import OutlookUnavailable, build
from booksmart.outlook.loader import load_inputs
from booksmart.outlook.schedule import is_scheduled_mark
from booksmart.outlook.service import _model_id, _stored_facts
from booksmart.products.registry import get_product

UTC = timezone.utc
NY = ZoneInfo("America/New_York")
PRODUCTS = ("GC", "ES", "NQ")
NEWEST = date(2026, 10, 19)
OLDEST = date(2026, 7, 20)
SKIP_ALL = frozenset({date(2026, 9, 7), date(2026, 9, 8)})
SKIP_ES_NQ = frozenset({date(2026, 9, 17), date(2026, 9, 18)})
DEFAULT_OUTPUT = "/app/data/research/bias_replay_2026-10-19.jsonl"
GENERATED_AFTER_S = 120  # the operator's "known at 08:32" model
START_RESERVE_USD = 0.02  # worst-case cost held back per run that may be in flight
PROGRESS_EVERY = 25

# USD per 1M tokens (input, output, cached input), Go plan, off-peak, fetched 2026-10-19.
RATES = {
    "deepseek-v4.1-flash": (0.15, 0.60, 0.003),
    "qwen3.7-plus": (0.40, 1.60, 0.04),
    "glm-5.3-flash": (0.15, 0.50, 0.03),
    "mimo-v2.6-flash": (0.14, 0.28, 0.0028),
}
_NAMES = (
    "Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|Mon|Tue|Wed|Thu|Fri|Sat|Sun|"
    "January|February|March|April|June|July|August|September|October|November|December|"
    "Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec"
)
_ISO_DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b ?")
# "May" is left alone: it is also a word. A parenthesis around a name goes with it.
_DATE_NAME = re.compile(rf"\s*\(?\b(?:{_NAMES})\b\.?\)?")

_usage_log: contextvars.ContextVar[list | None] = contextvars.ContextVar("usage_log", default=None)


def cost_usd(usage: dict) -> float:
    """The cost of one call record: uncached prompt, cached prompt and completion tokens."""
    rate_in, rate_out, rate_cached = RATES.get(usage["model"], RATES["qwen3.7-plus"])
    cached = usage["cached_tokens"]
    uncached = usage["prompt_tokens"] - cached
    return (
        uncached * rate_in + cached * rate_cached + usage["completion_tokens"] * rate_out
    ) / 1_000_000


def is_peak(now: datetime) -> bool:
    """True on a UTC weekday in 01:00-04:00 or 06:00-10:00, when Go charges peak rates."""
    now = now.astimezone(UTC)
    return now.weekday() < 5 and (1 <= now.hour < 4 or 6 <= now.hour < 10)


def may_start(spent: float, budget: float, concurrency: int) -> bool:
    return spent + START_RESERVE_USD * concurrency <= budget


def strip_dates(text: str) -> str:
    """Remove ISO dates, weekday names and month names, so no calendar date reaches the model."""
    return _DATE_NAME.sub("", _ISO_DATE.sub("", text))


def session_date(mark: datetime) -> date:
    return (mark + timedelta(hours=6)).astimezone(NY).date()


def iso(moment: datetime) -> str:
    return moment.astimezone(UTC).isoformat()


def build_marks(
    start: datetime, newest: date, oldest: date, products: tuple[str, ...] = PRODUCTS
) -> list[tuple[str, datetime]]:
    """(product, mark) pairs, newest session first, oldest mark first, products interleaved."""
    hours = {root: get_product(root).market_hours for root in products}
    cursor = datetime.combine(oldest - timedelta(days=1), time(0), tzinfo=UTC)
    rows = []
    while cursor <= start:
        day = session_date(cursor)
        if oldest <= day <= newest and day not in SKIP_ALL:
            for index, root in enumerate(products):
                if root != "GC" and day in SKIP_ES_NQ:
                    continue
                if is_scheduled_mark("30m", cursor, hours[root]):
                    rows.append((-day.toordinal(), cursor, index, root))
        cursor += timedelta(minutes=30)
    rows.sort(key=lambda row: row[:3])
    return [(root, mark) for _, mark, _, root in rows]


def read_output(path: Path) -> tuple[set[tuple[str, str]], float]:
    """The (product, mark) keys already in the file and the USD they cost."""
    done: set[tuple[str, str]] = set()
    spent = 0.0
    if not path.exists():
        return done, spent
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue  # a run killed mid-write leaves a torn last line
        done.add((row["instrument"], row["close_at"]))
        spent += row.get("cost_usd") or 0.0
    return done, spent


def _chat_recording(model: dict, messages: list[dict], key: str, session: str) -> str:
    """``models._chat`` with the same request and errors, plus the call's usage kept."""
    body = {"model": model["id"], "messages": messages, "max_tokens": models.MAX_TOKENS}
    body.update(model["extra"])
    req = urllib.request.Request(
        models.OPENCODE_URL,
        data=json.dumps(body).encode("utf-8"),
        method="POST",
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": models.USER_AGENT,
            "x-opencode-session": session,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=models.CALL_TIMEOUT_S) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:300]
        raise models.ModelError(f"HTTP {exc.code}: {detail}") from exc
    except (OSError, http.client.HTTPException) as exc:
        raise models.ModelError(f"no response: {exc}") from exc
    log = _usage_log.get()
    if log is not None and isinstance(data.get("usage"), dict):
        usage = data["usage"]
        details = usage.get("prompt_tokens_details") or {}
        log.append(
            {
                "model": model["id"],
                "prompt_tokens": usage.get("prompt_tokens") or 0,
                "cached_tokens": details.get("cached_tokens") or 0,
                "completion_tokens": usage.get("completion_tokens") or 0,
            }
        )
    if "error" in data:
        raise models.ModelError(str(data["error"])[:300])
    try:
        choice = data["choices"][0]
        content = choice["message"]["content"] or ""
    except (KeyError, IndexError, TypeError) as exc:
        raise models.ModelError("response has no message content") from exc
    if not content.strip():
        reason = choice.get("finish_reason")
        why = " (it ran out of tokens while thinking)" if reason == "length" else ""
        raise models.EmptyAnswer(f"empty answer, finish_reason {reason}{why}")
    return content


async def _prepare(root: str, mark: datetime, bar_repo, pg_session_factory):
    """The stripped fact text and the sheet for one mark; raises OutlookUnavailable."""
    inputs = await load_inputs(
        root=root,
        as_of=mark,
        frame="30m",
        bar_repo=bar_repo,
        pg_session_factory=pg_session_factory,
        market_hours=get_product(root).market_hours,
    )
    sheet = await asyncio.to_thread(build, root, inputs, "30m")
    text = strip_dates(await asyncio.to_thread(sheet.render))
    return sheet, text


async def run_one(root: str, mark: datetime, bar_repo, pg_session_factory) -> dict:
    """One replayed run as an output line."""
    usages: list[dict] = []
    _usage_log.set(usages)
    line = {
        "instrument": root,
        "contract": None,
        "close_at": iso(mark),
        "as_of": iso(mark),
        "generated_at": iso(mark + timedelta(seconds=GENERATED_AFTER_S)),
        "trigger": "replay",
        "status": "failed",
        "permission": None,
        "confidence": None,
        "model": None,
        "attempts": None,
        "usage": usages,
        "cost_usd": 0.0,
        "facts": None,
        "answer": None,
        "error": None,
    }
    try:
        sheet, text = await _prepare(root, mark, bar_repo, pg_session_factory)
        line["contract"] = sheet.contract
        line["facts"] = _stored_facts(sheet, text)
        result = await asyncio.to_thread(
            models.ask, sheet.product, text, sheet.ids(), "30m", **sheet.checks
        )
        answer = result["answer"]
        line["status"] = "answered" if answer is not None else "no_answer"
        line["answer"] = answer
        line["model"] = _model_id(result.get("model"))
        line["attempts"] = result.get("attempts")
        if answer is not None:
            line["permission"] = answer.get("permission")
            line["confidence"] = answer.get("confidence")
    except OutlookUnavailable as exc:
        line["status"], line["error"] = "unavailable", str(exc)
    except Exception as exc:
        line["error"] = f"{type(exc).__name__}: {exc}"
    line["cost_usd"] = sum(cost_usd(usage) for usage in usages)
    return line


def _log(message: str) -> None:
    print(f"{datetime.now(UTC).isoformat(timespec='seconds')} {message}", flush=True)


async def _connect():
    from booksmart.config import load_config
    from booksmart.core.booksmart_data import bd_ready, init_booksmart_data
    from booksmart.core.database import get_pg_session, init_postgres, wait_for_postgres
    from booksmart.feeds.bars.repository import BarRepository

    settings = load_config()
    await init_postgres(settings.database_url)
    await init_booksmart_data(settings.database_url)
    if not await wait_for_postgres() or not bd_ready():
        raise SystemExit("postgres or the booksmart_data store is not ready")
    return BarRepository(session_factory=get_pg_session), get_pg_session


async def _dry_run(marks: list[tuple[str, datetime]], products: tuple[str, ...]) -> None:
    bar_repo, pg_session_factory = await _connect()
    for root in products:
        mark = max(mark for inst, mark in marks if inst == root)
        try:
            sheet, text = await _prepare(root, mark, bar_repo, pg_session_factory)
        except OutlookUnavailable as exc:
            print(f"--- {root} {iso(mark)}: unavailable: {exc}")
            continue
        print(f"--- {root} {sheet.contract} {iso(mark)}\n{text}")


async def _replay(args: argparse.Namespace, marks: list[tuple[str, datetime]]) -> None:
    path = Path(args.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    done, spent = read_output(path)
    pending = [(root, mark) for root, mark in marks if (root, iso(mark)) not in done]
    _log(
        f"{len(marks)} marks, {len(done)} already done, {len(pending)} to run, "
        f"spent {spent:.4f} of {args.budget_usd} USD"
    )
    bar_repo, pg_session_factory = await _connect()
    state = {"spent": spent, "runs": 0, "began": datetime.now(UTC)}
    statuses: Counter = Counter()
    semaphore = asyncio.Semaphore(args.concurrency)
    tasks: set[asyncio.Task] = set()

    async def worker(root: str, mark: datetime) -> None:
        try:
            line = await run_one(root, mark, bar_repo, pg_session_factory)
            with path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(line) + "\n")
            state["spent"] += line["cost_usd"]
            state["runs"] += 1
            statuses[line["status"]] += 1
            if state["runs"] % PROGRESS_EVERY == 0:
                hours = (datetime.now(UTC) - state["began"]).total_seconds() / 3600
                _log(
                    f"{state['runs']} runs {dict(statuses)} spent {state['spent']:.4f} USD "
                    f"{state['runs'] / hours:.0f} runs/h session {session_date(mark)}"
                )
        finally:
            semaphore.release()

    stop = None
    for root, mark in pending:
        await semaphore.acquire()
        if is_peak(datetime.now(UTC)):
            stop = "peak hours"
        elif not may_start(state["spent"], args.budget_usd, args.concurrency):
            stop = "the budget"
        if stop:
            semaphore.release()
            break
        task = asyncio.create_task(worker(root, mark))
        tasks.add(task)
        task.add_done_callback(tasks.discard)
    await asyncio.gather(*tasks)
    _log(
        f"stopped for {stop or 'no marks left'}: {state['runs']} runs {dict(statuses)} "
        f"spent {state['spent']:.4f} USD"
    )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output", default=DEFAULT_OUTPUT)
    parser.add_argument("--budget-usd", type=float, default=17.0)
    parser.add_argument("--concurrency", type=int, default=4)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--newest", type=date.fromisoformat, default=NEWEST)
    parser.add_argument("--oldest", type=date.fromisoformat, default=OLDEST)
    parser.add_argument("--products", nargs="+", choices=PRODUCTS, default=list(PRODUCTS))
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    models._chat = _chat_recording
    products = tuple(args.products)
    marks = build_marks(datetime.now(UTC), args.newest, args.oldest, products)
    asyncio.run(_dry_run(marks, products) if args.dry_run else _replay(args, marks))
    return 0


if __name__ == "__main__":
    sys.exit(main())
