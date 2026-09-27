"""Summarise results.json per arm and print every level sentence for hand grading.

Prints outcomes, token use and the flags.py counts per arm, then, per row, the
price and each level's true side followed by every sentence naming a level.
"""

import json
from collections import Counter, defaultdict
from pathlib import Path

from flags import LEVELS, PLACEHOLDER, SENTENCE, flags, true_side

HERE = Path(__file__).parent


def median(values):
    ordered = sorted(values)
    return ordered[len(ordered) // 2] if ordered else None


def main() -> None:
    results = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    rows = {r["id"]: r for r in json.loads((HERE / "rows.json").read_text(encoding="utf-8"))}
    bound = {rid: r["narrative_envelope"]["bound_values"] for rid, r in rows.items()}
    by_arm = defaultdict(list)
    for r in results:
        by_arm[r["arm"]].append(r)

    for arm, samples in by_arm.items():
        usage = [s.get("usage") or {} for s in samples]
        tokens = [u.get("completion_tokens") or 0 for u in usage]
        reasoning = [(u.get("completion_tokens_details") or {}).get("reasoning_tokens") or 0
                     for u in usage]
        flagged = Counter()
        for s in samples:
            if s.get("prose"):
                for cls, hits in flags(s["prose"], bound[s["row"]]).items():
                    flagged[cls] += bool(hits)
        print(f"=== {arm}: {dict(Counter(s['outcome'] for s in samples))}")
        print(f"    served {dict(Counter(s.get('served_model') for s in samples))}"
              f" finish {dict(Counter(s.get('finish_reason') for s in samples))}")
        print(f"    completion tokens median {median(tokens)} max {max(tokens)};"
              f" reasoning median {median(reasoning)} max {max(reasoning)};"
              f" seconds median {median([s.get('seconds') or 0 for s in samples])}"
              f" max {max(s.get('seconds') or 0 for s in samples)}")
        print(f"    samples flagged per class: {dict(flagged)}")
        print(f"    mean prose chars {sum(len(s.get('prose') or '') for s in samples) // len(samples)}")

    for rid in sorted(rows):
        b = bound[rid]
        sides = ", ".join(f"{lv} {b[lv]} {true_side(b, lv)}" for lv in LEVELS if lv in b)
        print(f"\n\n##### {rid} {rows[rid]['instrument']} price {b.get('price')}: {sides}")
        for arm in by_arm:
            for s in (x for x in by_arm[arm] if x["row"] == rid):
                head = f"[{arm} s{s['sample']} {s['outcome']}]"
                if not s.get("prose"):
                    print(head, (s.get("detail") or s.get("error") or "")[:160])
                    continue
                named = [t for t in SENTENCE.split(s["prose"])
                         if any(n in LEVELS for n in PLACEHOLDER.findall(t))]
                print(head, " | ".join(named) if named else "(no level named)")
                hits = {c: h for c, h in flags(s["prose"], b).items() if h}
                if hits:
                    print("    flags:", {c: len(h) for c, h in hits.items()})


if __name__ == "__main__":
    main()
