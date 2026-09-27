"""Replay ten narratives on V4.1 Flash: the running prompt against the new one.

Runs inside booksmart-booksmart-1 so the DeepSeek key never leaves the container.
The running image's narrative.py is the current arm; narrative_new.py beside this
script (src/booksmart/ai/narrative.py at a9bb5251 or later) is the new arm. Both
arms use a 4096 cap so the new cap can be sized from what the model spends.
Writes results.json beside the script and calls only the DeepSeek API.
"""

import asyncio
import hashlib
import importlib.util
import inspect
import json
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import httpx

from booksmart.ai import narrative, narrative_validator
from booksmart.ai.orchestrator import _brief_generation_quality_issue
from booksmart.config import load_ai_config

HERE = Path(__file__).parent
URL = "https://api.deepseek.com/chat/completions"
MODEL = "deepseek-flash"
SAMPLES = 5
CAP = 4096


def load_new():
    # Loaded as a booksmart.ai submodule so its relative imports resolve in the image.
    spec = importlib.util.spec_from_file_location(
        "booksmart.ai.narrative_new", HERE / "narrative_new.py"
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def directive_of(row: dict) -> SimpleNamespace:
    return SimpleNamespace(**{k: v for k, v in row.items() if k != "narrative_envelope"})


async def call(client: httpx.AsyncClient, key: str, system: str, user: str) -> dict:
    # Production's narrative parameters (orchestrator._narrate), except the cap.
    payload = {
        "model": MODEL,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        "temperature": 0.35,
        "max_tokens": CAP,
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
    verdict = narrative_validator.validate(result, directive, bound)
    return {
        "outcome": "accepted" if verdict.accepted else verdict.reason,
        "regime": result.regime,
        "lean": result.lean,
        "prose": result.prose,
    }


async def main() -> None:
    # The D586 validator must be the running one, or numeral rejections swamp the result.
    if 'PLACEHOLDER.sub("", prose)' not in inspect.getsource(narrative_validator.validate):
        raise SystemExit("the running validator predates D586")
    new = load_new()
    for label, module in (("current", narrative), ("new", new)):
        digest = hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest()
        print(label, module.__file__, digest)

    rows = json.loads((HERE / "rows.json").read_text(encoding="utf-8"))
    key = load_ai_config().deepseek_api_key
    cases = []
    for row in rows:
        directive = directive_of(row)
        bound = narrative.bound_values(directive, row["inputs_json"])
        if bound != row["narrative_envelope"]["bound_values"]:
            raise SystemExit(f"row {row['id']}: rebuilt bound values differ from the envelope")
        if new.bound_values(directive, row["inputs_json"]) != bound:
            raise SystemExit(f"row {row['id']}: the new module binds different values")
        prompts = {"current": narrative.build_prompt(directive, bound),
                   "new": new.build_prompt(directive, bound)}
        cases.append((row, directive, bound, prompts))

    gate = asyncio.Semaphore(6)
    results = []

    async def one(client, arm, row, directive, bound, prompts, n):
        async with gate:
            try:
                reply = await call(client, key, *prompts[arm])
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
            one(client, arm, *case, n)
            for arm in ("current", "new")
            for case in cases
            for n in range(SAMPLES)
        ))

    results.sort(key=lambda r: (r["arm"], r["row"], r["sample"]))
    (HERE / "results.json").write_text(
        json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8"
    )
    for r in results:
        print(r["arm"], r["row"], r["sample"], r.get("served_model"), r.get("finish_reason"),
              r["outcome"], r.get("seconds"), (r.get("usage") or {}).get("completion_tokens"))


if __name__ == "__main__":
    asyncio.run(main())
