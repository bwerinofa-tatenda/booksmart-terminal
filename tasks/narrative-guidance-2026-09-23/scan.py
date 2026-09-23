"""Count the heuristic error flags over every stored narrative (prose.json).

Prints a count per class and status, then every hit with its row id, so the
replay's garble rows can be picked and each hit checked by hand.
"""

import json
from collections import Counter
from pathlib import Path

from flags import flags

HERE = Path(__file__).parent


def main() -> None:
    rows = json.loads((HERE / "prose.json").read_text(encoding="utf-8"))
    counts = Counter()
    statuses = Counter(r["status"] for r in rows)
    hits = []
    for r in rows:
        found = flags(r["prose"], r["bound"] or {})
        for cls, details in found.items():
            if details:
                counts[(cls, r["status"])] += 1
                hits.extend((cls, r["id"], r["instrument"], r["status"], d) for d in details)
    print("rows with prose:", len(rows), dict(statuses))
    for (cls, status), n in sorted(counts.items()):
        print(f"{cls:7} {status:9} {n}")
    for cls, rid, inst, status, detail in sorted(hits):
        print(f"\n[{cls}] {rid} {inst} {status}: {detail}")


if __name__ == "__main__":
    main()
