"""Expand contractions in manual prose, so a person only has to rule on which ones stay.

Usage:
    python scripts/decontract.py docs/risk-manual/chapters/06-*.md
    python scripts/decontract.py --apply --except 14,31,208 docs/risk-manual/chapters/06-*.md

The default run rewrites nothing. It prints one numbered line per hit, and those numbers are
stable, because the hits are found in file order by a fixed rule. Read the list, decide which
contractions should survive the v4 sweep, and pass their numbers to --except on the apply run.

What this script will not do:

Possessives are never touched. Only a closed list of pronouns and determiners is expanded before
an apostrophe-s, so "the trader's stop" is safe and "it's" is not.

Two forms are genuinely ambiguous and are reported rather than rewritten. An apostrophe-d is
either "would" or "had", and an apostrophe-s before a past participle is "has" rather than "is".
Nothing in the surface text decides either one, so a machine that guesses would be introducing a
claim, and this is the wrong place to introduce a claim. They are printed as AMBIGUOUS and left
exactly as they are.

Code fences and inline code spans are skipped, because a contraction inside one is data.
"""
import argparse
import re
import sys

# n't. Order matters only in that the irregulars must not be reached by the regular rule.
IRREGULAR = {
    "won't": "will not",
    "can't": "cannot",
    "shan't": "shall not",
    "let's": "let us",
    "ain't": None,  # not English the manual writes; report it instead of guessing
}
NT = re.compile(
    r"\b(do|does|did|is|are|was|were|has|have|had|could|should|would|must|might|need)n't\b",
    re.I,
)
# Apostrophe-s, on a closed list only. A bare noun before 's is a possessive and stays.
S_HOSTS = "it that there here what who this he she where how one thing"
S = re.compile(r"\b(" + "|".join(S_HOSTS.split()) + r")'s\b", re.I)
# An apostrophe-s before one of these is "has", not "is". Reported, never rewritten.
PARTICIPLE = re.compile(
    r"\b(?:been|got|had|become|come|gone|made|taken|left|done|given|shown|run|stopped)\b",
    re.I,
)
RE = re.compile(r"\b(you|we|they|who)'re\b", re.I)
VE = re.compile(r"\b(I|you|we|they|who|would|could|should|might|must)'ve\b", re.I)
LL = re.compile(r"\b(I|you|we|they|he|she|it|that|there|who)'ll\b", re.I)
M = re.compile(r"\bI'm\b")
D = re.compile(r"\b(I|you|we|they|he|she|it|that|there|who)'d\b", re.I)

CODE_FENCE = re.compile(r"^\s*```")
CODE_SPAN = re.compile(r"`[^`]*`")


def _match_case(sample, word):
    return word[0].upper() + word[1:] if sample[0].isupper() else word


def find_hits(text):
    """Every contraction in file order, as (line, col, kind, surface, replacement_or_None).

    The column is carried because a line can hold the same surface form twice with different
    verdicts, and a leftmost search would then rewrite the wrong one.
    """
    hits = []
    in_fence = False
    for lineno, line in enumerate(text.splitlines(), 1):
        if CODE_FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        # Blank out inline code so its contents are never matched, keeping offsets intact.
        scan = CODE_SPAN.sub(lambda m: " " * len(m.group(0)), line)

        for m in re.finditer(r"\b[A-Za-z]+n't\b|\blet's\b|\bain't\b", scan, re.I):
            surface = m.group(0)
            fixed = IRREGULAR.get(surface.lower())
            nt = NT.match(surface)
            if fixed is not None:
                hits.append((lineno, m.start(), "irregular", surface, _match_case(surface, fixed)))
            elif surface.lower() in IRREGULAR or not nt:
                hits.append((lineno, m.start(), "AMBIGUOUS", surface, None))
            else:
                hits.append((lineno, m.start(), "n't", surface, nt.group(1) + " not"))

        for m in S.finditer(scan):
            tail = scan[m.end():m.end() + 40].strip()
            kind = "AMBIGUOUS" if PARTICIPLE.match(tail) else "'s"
            fixed = None if kind == "AMBIGUOUS" else m.group(1) + " is"
            hits.append((lineno, m.start(), kind, m.group(0), fixed))

        for rx, tail in ((RE, " are"), (VE, " have"), (LL, " will")):
            for m in rx.finditer(scan):
                hits.append((lineno, m.start(), tail.strip(), m.group(0), m.group(1) + tail))
        for m in M.finditer(scan):
            hits.append((lineno, m.start(), "'m", m.group(0), "I am"))
        for m in D.finditer(scan):
            hits.append((lineno, m.start(), "AMBIGUOUS", m.group(0), None))

    hits.sort(key=lambda h: (h[0], h[1]))
    return hits


def apply_hits(text, hits, skip):
    """Rewrite by column, in reverse file order, so earlier offsets stay valid."""
    lines = text.splitlines(keepends=True)
    for idx, (lineno, col, kind, surface, fixed) in reversed(list(enumerate(hits, 1))):
        if fixed is None or kind == "AMBIGUOUS" or idx in skip:
            continue
        body = lines[lineno - 1]
        if body[col:col + len(surface)] != surface:
            raise SystemExit(f"decontract: L{lineno} col {col} is not {surface!r}")
        lines[lineno - 1] = body[:col] + fixed + body[col + len(surface):]
    return "".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--apply", action="store_true", help="write the file; default is a dry run")
    ap.add_argument("--except", dest="keep", default="", help="hit numbers to leave alone")
    args = ap.parse_args()
    skip = {int(n) for n in args.keep.replace(" ", "").split(",") if n}

    for raw in args.paths:
        path = raw.replace("\\", "/")
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        hits = find_hits(text)
        amb = sum(1 for h in hits if h[2] == "AMBIGUOUS")
        print(f"=== {path.rsplit('/', 1)[-1]}: {len(hits)} contractions, {amb} ambiguous")
        for idx, (lineno, _col, kind, surface, fixed) in enumerate(hits, 1):
            mark = "skip " if idx in skip else "     "
            arrow = f"-> {fixed}" if fixed else "(left as is)"
            print(f"  {idx:4} {mark} L{lineno:<5} {kind:<10} {surface:<12} {arrow}")
        if args.apply:
            out = apply_hits(text, hits, skip)
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(out)
            done = sum(1 for i, h in enumerate(hits, 1) if h[4] and i not in skip)
            print(f"  written: {done} expanded, {len(hits) - done} left")
    return 0


if __name__ == "__main__":
    sys.exit(main())
