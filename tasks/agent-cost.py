"""Token use of every subagent run in this project, by agent type, model and effort.

Read-only over the Claude Code transcripts under ~/.claude/projects. Prices are the
API list prices of the two 5.5 models in USD per million tokens, used as a proxy
for plan usage; other models are counted and not priced.

Usage: python tasks/agent-cost.py [groups|rows] [YYYY-MM-DD]
"""
import collections
import datetime as dt
import glob
import json
import os
import re
import statistics
import sys

ROOT = os.path.expanduser(
    r"~/.claude/projects/C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal"
)
# input, output, cache read, cache write 5m, cache write 1h
PRICE = {
    "claude-opus-5-5": (4.0, 20.0, 0.20, 5.0, 8.0),
    "claude-sonnet-5-5": (2.0, 10.0, 0.20, 2.5, 4.0),
}
KINDS = ("in", "out", "cr", "cw5", "cw1h")
EFFORT = re.compile(r'"effort":"(\w+)"')


def cost(model, u):
    p = PRICE.get(model)
    if p is None:
        return None
    return sum(u[k] * rate for k, rate in zip(KINDS, p, strict=True)) / 1e6


def read_run(meta_path, since):
    transcript = meta_path[: -len(".meta.json")] + ".jsonl"
    if not os.path.exists(transcript) or os.path.getmtime(transcript) < since:
        return None
    try:
        with open(meta_path, encoding="utf-8") as f:
            meta = json.load(f)
    except (OSError, ValueError):
        meta = {}
    # A streamed message repeats its usage on every line, so key on the message id.
    per_message = {}
    models = collections.Counter()
    efforts = collections.Counter()
    with open(transcript, encoding="utf-8", errors="replace") as f:
        for line in f:
            found = EFFORT.search(line)
            if found:
                efforts[found.group(1)] += 1
            try:
                record = json.loads(line)
            except ValueError:
                continue
            msg = record.get("message")
            if record.get("type") != "assistant" or not isinstance(msg, dict):
                continue
            if msg.get("model"):
                models[msg["model"]] += 1
            if msg.get("usage") and msg.get("id"):
                per_message[msg["id"]] = msg["usage"]
    u = dict.fromkeys(KINDS, 0)
    for usage in per_message.values():
        u["in"] += usage.get("input_tokens") or 0
        u["out"] += usage.get("output_tokens") or 0
        u["cr"] += usage.get("cache_read_input_tokens") or 0
        split = usage.get("cache_creation") or {}
        one_hour = split.get("ephemeral_1h_input_tokens") or 0
        five_min = split.get("ephemeral_5m_input_tokens") or 0
        if not (one_hour or five_min):
            five_min = usage.get("cache_creation_input_tokens") or 0
        u["cw5"] += five_min
        u["cw1h"] += one_hour
    model = models.most_common(1)[0][0] if models else "?"
    stamp = dt.datetime.fromtimestamp(os.path.getmtime(transcript), dt.timezone.utc)
    return {
        "day": stamp.strftime("%m-%d"),
        "type": meta.get("agentType", "?"),
        "desc": (meta.get("description") or "")[:40],
        "model": model,
        "effort": efforts.most_common(1)[0][0] if efforts else "?",
        "turns": len(per_message),
        "u": u,
        "usd": cost(model, u),
    }


def print_rows(rows):
    print("day   type                      model              effort turns  out_k  cw_k   cr_k    usd  desc")
    for r in rows:
        u = r["u"]
        usd = f"{r['usd']:6.2f}" if r["usd"] is not None else "     -"
        print(
            f"{r['day']} {r['type'][:25]:25} {r['model'][:18]:18} {r['effort']:6} {r['turns']:5} "
            f"{u['out'] / 1e3:6.0f} {(u['cw5'] + u['cw1h']) / 1e3:5.0f} {u['cr'] / 1e3:6.0f} {usd}  {r['desc']}"
        )


def print_groups(rows):
    groups = collections.defaultdict(list)
    for r in rows:
        groups[(r["type"], r["model"], r["effort"])].append(r)
    print("type                      model              effort   n  med_turns  med_usd  sum_usd  as_sonnet  cache_read%")
    total = as_sonnet_total = 0.0
    for key in sorted(groups):
        runs = groups[key]
        priced = [r["usd"] for r in runs if r["usd"] is not None]
        med_turns = statistics.median(r["turns"] for r in runs)
        if not priced:
            print(f"{key[0][:25]:25} {key[1][:18]:18} {key[2]:6} {len(runs):3} {med_turns:10.0f}        -        -")
            continue
        as_sonnet = sum(cost("claude-sonnet-5-5", r["u"]) for r in runs)
        cache_read = sum(r["u"]["cr"] for r in runs) * PRICE[key[1]][2] / 1e6
        total += sum(priced)
        as_sonnet_total += as_sonnet
        print(
            f"{key[0][:25]:25} {key[1][:18]:18} {key[2]:6} {len(runs):3} {med_turns:10.0f} "
            f"{statistics.median(priced):8.2f} {sum(priced):8.2f} {as_sonnet:10.2f} {cache_read / sum(priced) * 100:11.0f}"
        )
    print(f"runs: {len(rows)}  priced total: {total:.2f}  same tokens at Sonnet 5.5 prices: {as_sonnet_total:.2f}")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "groups"
    since_day = sys.argv[2] if len(sys.argv) > 2 else "2026-09-23"
    since = dt.datetime.fromisoformat(since_day).replace(tzinfo=dt.timezone.utc).timestamp()
    metas = glob.glob(os.path.join(ROOT, "*", "subagents", "agent-*.meta.json"))
    rows = [r for r in (read_run(m, since) for m in metas) if r]
    rows.sort(key=lambda r: (r["day"], r["type"]))
    if mode == "rows":
        print_rows(rows)
    else:
        print_groups(rows)


if __name__ == "__main__":
    main()
