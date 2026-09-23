"""Replay the invented-target narratives on V4.1 Flash, with V4-Pro as the control.

Runs inside booksmart-booksmart-1 so the DeepSeek key never leaves the container.
Reads rows.json and nv_fixed.py (the D586 validator, which the image predates)
from its own directory, writes results.json there, and calls only the DeepSeek API.
"""

import asyncio
import hashlib
import json
import re
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import httpx

from booksmart.ai import narrative
from booksmart.ai.orchestrator import _brief_generation_quality_issue
from booksmart.config import load_ai_config

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from nv_fixed import NarrativeResult, validate  # noqa: E402

URL = "https://api.deepseek.com/chat/completions"
SAMPLES = 5
# Draft wording for this experiment only; the shipped wording is the operator's.
GUIDANCE = (
    "Levels carry only the roles the directive gives them. The call wall, put wall, "
    "VAH, VAL and POC are reference levels: never present one as a target, a "
    "destination, an entry, a stop, or the place where a side took control."
)
ARMS = (
    ("pro", "deepseek-v4-pro", False),
    ("flash", "deepseek-flash", False),
    ("pro+guidance", "deepseek-v4-pro", True),
    ("flash+guidance", "deepseek-flash", True),
)
LEVELS = ("call_wall", "put_wall", "vah", "val", "poc")
SENTENCE = re.compile(r"(?<=[.!?])\s+")


def directive_of(row: dict) -> SimpleNamespace:
    return SimpleNamespace(**{k: v for k, v in row.items() if k != "narrative_envelope"})


def level_sentences(prose: str) -> list[str]:
    return [s for s in SENTENCE.split(prose) if any(f"[[{name}]]" in s for name in LEVELS)]


async def call(client: httpx.AsyncClient, key: str, model: str, system: str, user: str) -> dict:
    # Production's narrative call: orchestrator._narrate through the brief fallback chain.
    payload = {
        "model": model,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        "temperature": 0.35,
        "max_tokens": 1024,
        "top_p": 0.9,
        "frequency_penalty": 0.3,
        "reasoning_effort": "high",
    }
    start = time.monotonic()
    resp = await client.post(URL, headers={"Authorization": f"Bearer {key}"}, json=payload)
    seconds = round(time.monotonic() - start, 1)
    if resp.status_code >= 400:
        return {"error": f"{resp.status_code}: {resp.text[:300]}", "seconds": seconds}
    data = resp.json()
    choice = data["choices"][0]
    message = choice.get("message") or {}
    return {
        "served_model": data.get("model"),
        "finish_reason": choice.get("finish_reason"),
        "content": message.get("content") or "",
        "reasoning_chars": len(message.get("reasoning_content") or ""),
        "usage": data.get("usage"),
        "seconds": seconds,
    }


def judge(reply: dict, directive: SimpleNamespace, bound: dict) -> dict:
    if "error" in reply:
        return {"outcome": "provider_error"}
    content = reply["content"]
    if not content.strip():
        return {"outcome": "empty"}
    issue = _brief_generation_quality_issue(content)
    if issue:
        return {"outcome": f"quality:{issue}"}
    try:
        result = narrative.parse_reply(content)
    except ValueError as exc:
        return {"outcome": "unparseable", "detail": str(exc)}
    verdict = validate(NarrativeResult(result.regime, result.lean, result.prose), directive, bound)
    return {
        "outcome": "accepted" if verdict.accepted else verdict.reason,
        "regime": result.regime,
        "lean": result.lean,
        "prose": result.prose,
        "level_sentences": level_sentences(result.prose),
    }


async def main() -> None:
    probe = "--probe" in sys.argv
    print("narrative.py sha256:", hashlib.sha256(Path(narrative.__file__).read_bytes()).hexdigest())
    rows = json.loads((HERE / "rows.json").read_text(encoding="utf-8"))
    key = load_ai_config().deepseek_api_key
    cases = []
    for row in rows:
        directive = directive_of(row)
        bound = narrative.bound_values(directive, row["inputs_json"])
        if bound != row["narrative_envelope"]["bound_values"]:
            raise SystemExit(f"row {row['id']}: rebuilt bound values differ from the envelope")
        system, user = narrative.build_prompt(directive, bound)
        cases.append((row, directive, bound, system, user))

    arms = ARMS[1:2] if probe else ARMS
    samples = 1 if probe else SAMPLES
    gate = asyncio.Semaphore(6)
    results = []

    async def one(client, arm, model, guided, row, directive, bound, system, user, n):
        async with gate:
            system_used = system + "\n" + GUIDANCE if guided else system
            try:
                reply = await call(client, key, model, system_used, user)
            except httpx.HTTPError as exc:
                reply = {"error": f"{type(exc).__name__}: {exc}"}
        results.append({
            "row": row["id"], "instrument": row["instrument"], "arm": arm, "sample": n,
            **{k: v for k, v in reply.items() if k != "content"},
            "raw": reply.get("content"),
            **judge(reply, directive, bound),
        })

    async with httpx.AsyncClient(timeout=180.0) as client:
        await asyncio.gather(*(
            one(client, arm, model, guided, *case, n)
            for arm, model, guided in arms
            for case in (cases[:1] if probe else cases)
            for n in range(samples)
        ))

    results.sort(key=lambda r: (r["arm"], r["row"], r["sample"]))
    name = "probe.json" if probe else "results.json"
    (HERE / name).write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
    for r in results:
        print(r["arm"], r["row"], r["sample"], r.get("served_model"), r.get("finish_reason"),
              r["outcome"], r.get("seconds"), (r.get("usage") or {}).get("completion_tokens"))


if __name__ == "__main__":
    asyncio.run(main())
