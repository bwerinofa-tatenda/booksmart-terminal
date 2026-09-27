"""Keep the reasoning text of new-prompt calls, to see what the extra tokens go on.

Runs inside booksmart-booksmart-1 beside replay.py, narrative_new.py and rows.json.
Usage: python diag.py <row id> [<row id> ...]; two samples per row, 4096 cap.
Writes reasoning.json beside the script.
"""

import asyncio
import json
import sys

import httpx
from replay import HERE, directive_of, load_new

from booksmart.config import load_ai_config

URL = "https://api.deepseek.com/chat/completions"


async def main() -> None:
    wanted = {int(a) for a in sys.argv[1:]}
    new = load_new()
    key = load_ai_config().deepseek_api_key
    rows = [r for r in json.loads((HERE / "rows.json").read_text(encoding="utf-8"))
            if r["id"] in wanted]
    out = []

    async def one(client, row, n):
        directive = directive_of(row)
        system, user = new.build_prompt(directive, new.bound_values(directive, row["inputs_json"]))
        payload = {
            "model": "deepseek-flash",
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "temperature": 0.35, "max_tokens": 4096, "top_p": 0.9,
            "frequency_penalty": 0.3, "reasoning_effort": "high",
        }
        resp = await client.post(URL, headers={"Authorization": f"Bearer {key}"}, json=payload)
        choice = resp.json()["choices"][0]
        out.append({
            "row": row["id"], "sample": n, "finish_reason": choice.get("finish_reason"),
            "completion_tokens": resp.json()["usage"]["completion_tokens"],
            "reasoning": choice["message"].get("reasoning_content") or "",
            "content": choice["message"].get("content") or "",
        })

    async with httpx.AsyncClient(timeout=180.0) as client:
        await asyncio.gather(*(one(client, row, n) for row in rows for n in range(2)))
    out.sort(key=lambda r: (r["row"], r["sample"]))
    (HERE / "reasoning.json").write_text(json.dumps(out, indent=1, ensure_ascii=False),
                                         encoding="utf-8")
    for r in out:
        print(r["row"], r["sample"], r["finish_reason"], r["completion_tokens"], len(r["reasoning"]))


if __name__ == "__main__":
    asyncio.run(main())
