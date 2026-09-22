"""Separate the numeral rejections the model caused from the ones the gate caused (D586).

Reads envelope_census.json beside this file, written by envelope_census.sql.
"""

import json
import re
from collections import Counter
from pathlib import Path

SP = Path(__file__).parent
PLACEHOLDER = re.compile(r"\[\[([^\[\]]*)\]\]")


def main() -> None:
    export = (SP / "envelope_census.json").read_text(encoding="utf-8-sig").splitlines()
    rows = [json.loads(line) for line in export if line.strip()]

    print("envelopes:", len(rows))
    print("status:", Counter(r["status"] for r in rows))
    print("reason:", Counter(r["reason"] for r in rows if r["reason"]))

    verdict = Counter()
    names = Counter()
    for r in rows:
        if r["reason"] != "numeral":
            continue
        # COPY TO STDOUT doubles the backslash of every JSON newline escape.
        raw = (r["prose"] or "").replace("\\n", "\n")
        if any(ch.isnumeric() for ch in PLACEHOLDER.sub("", raw)):
            verdict["the model typed a digit"] += 1
            continue
        for name in PLACEHOLDER.findall(raw):
            if any(ch.isnumeric() for ch in name):
                names[name] += 1
        unknown = [n for n in PLACEHOLDER.findall(raw) if n not in (r["bound"] or {})]
        if unknown:
            verdict[f"unknown_placeholder:{unknown[0]}"] += 1
        elif r["narr_regime"] != r["directive_regime"]:
            verdict["regime_mismatch"] += 1
        else:
            verdict["clears every check the envelope can replay"] += 1

    print("\nwhat the numeral rejections really were:")
    for reason, n in verdict.most_common():
        print(f"{n:5d}  {reason}")
    print("\nbound placeholder names carrying a digit:", names.most_common())


if __name__ == "__main__":
    main()
