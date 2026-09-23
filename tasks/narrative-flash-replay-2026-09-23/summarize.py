"""Print results.json per arm: outcomes, token use, and every sentence that names a level."""

import json
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).parent


def main() -> None:
    results = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    by_arm = defaultdict(list)
    for r in results:
        by_arm[r["arm"]].append(r)

    for arm, rows in by_arm.items():
        outcomes = Counter(r["outcome"] for r in rows)
        served = Counter(r.get("served_model") for r in rows)
        finish = Counter(r.get("finish_reason") for r in rows)
        tokens = [(r.get("usage") or {}).get("completion_tokens") or 0 for r in rows]
        seconds = [r.get("seconds") or 0 for r in rows]
        print(f"\n=== {arm}: {dict(outcomes)} served={dict(served)} finish={dict(finish)}")
        print(f"    completion tokens median {sorted(tokens)[len(tokens) // 2]}, max {max(tokens)};"
              f" seconds median {sorted(seconds)[len(seconds) // 2]}")

    for arm, rows in by_arm.items():
        print(f"\n\n##### {arm}")
        for r in rows:
            head = f"[{r['row']} s{r['sample']} {r['outcome']}]"
            if r.get("prose") is None:
                print(head, (r.get("detail") or r.get("error") or "")[:200], "|", (r.get("raw") or "")[:200])
                continue
            print(head, r["prose"])


if __name__ == "__main__":
    main()
