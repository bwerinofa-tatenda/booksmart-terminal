"""Mechanical checks for the risk and trader manuals.

Usage:
    python scripts/manual_check.py docs/risk-manual/chapters/*.md
    python scripts/manual_check.py --bold docs/risk-manual/chapters/06-*.md
    python scripts/manual_check.py --baseline v3-start docs/risk-manual/practice.md

Three things are checked, and none of them is a judgement.

Figure drift compares digit tokens AND spelled-out number words as multisets against the
committed baseline. Both halves are needed: a digit-only diff cannot see a sweep that invents
"twenty ticks" or "a quarter of a second", and the first v3 sweep invented both.

Prohibitions are the standing bans. Em dash and double hyphen are absolute. The others are
manual-specific: no third-party noun for the reader, no internal claim codes in reader-facing
prose, no phrase a ruling has already removed.

Voice metrics count what the v4 revision is trying to move: bold-led paragraphs, contractions,
first person singular, and whether the chapter opens on an epigraph. The counter reports. It
does not decide which bold spans should survive, because that is the one part of this job that
needs a reader rather than a regex.
"""
import argparse
import collections
import re
import subprocess
import sys

DIGIT = re.compile(r"\d+(?:[.,]\d+)*%?")
CARDINALS = (
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
    "fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy "
    "eighty ninety hundred thousand"
).split()
# Ordinals and fractions, matched in the singular and the plural alike, because the manual
# writes both: "about a seventh" and "two fifths of the daily limit". The plural half of that
# was invisible for the whole v3 revision, which hid 171 tokens including "fifths" 75 times.
FRACTIONS = (
    "third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth "
    "fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth twentieth thirtieth "
    "fortieth fiftieth hundredth thousandth quarter"
).split()
# First and second are left out deliberately. Both are overwhelmingly sequence markers here
# rather than counts, so including them would put noise in every chapter's diff, and a guard
# nobody reads is not a guard.
MULTIPLIERS = "twice double dozen half halves".split()
WORD = re.compile(
    r"\b(?:"
    + "|".join(CARDINALS + MULTIPLIERS)
    + "|"
    + "|".join(w + "s?" for w in FRACTIONS)
    + r")\b",
    re.I,
)
CONTRACTION = re.compile(r"[a-z]'(?:s|t|ll|re|ve|d|m)\b")
BOLD = re.compile(r"\*\*(.+?)\*\*", re.S)
FIRST_SINGULAR = re.compile(r"\b(?:I|I'm|I'd|I've|I'll|my|me)\b")
FIRST_PLURAL = re.compile(r"\b(?:we|we're|we'd|we've|we'll|our|us)\b", re.I)
MASCULINE = re.compile(r"\b(?:he|him|his|he's|he'd|he'll)\b", re.I)


def paragraphs(text):
    """Prose blocks only. Tables, blockquotes, headings and rules are not paragraphs."""
    return [
        p for p in re.split(r"\n\s*\n", text)
        if p.strip() and not p.lstrip().startswith(("|", ">", "#", "---"))
    ]


def prohibitions(text):
    hits = []
    if "—" in text:
        hits.append("EM DASH")
    if re.search(r"\w--\w|\s--\s", text):
        hits.append("DOUBLE HYPHEN")
    # Chapters 14 and B2 cite Reminiscences of a Stock Operator, so the word reaches the
    # attribution line as part of a title. A citation is not a reference to a third party.
    outside_titles = re.sub(r"Reminiscences of a Stock Operator", "", text, flags=re.I)
    n = len(re.findall(r"\boperator\b", outside_titles, re.I))
    if n:
        hits.append(f"THIRD PARTY (operator x{n})")
    if re.search(r"\b[A-Z]{1,2}-\d{3}\b", text):
        hits.append("CODE IN PROSE")
    # Flat, because the manual is hard-wrapped and a banned phrase can straddle a newline.
    flat = " ".join(text.split())
    if "plan Part B works in money" in flat:
        hits.append("ELIDED PHRASE")
    if re.search(r"very high probability of being profitable", flat, re.I):
        hits.append("BANNED PHRASE")
    return hits


def epigraph(text):
    """Return a one-word verdict on the chapter opening.

    A v4 opening is an H1, then a blockquote carrying the quotation and its attribution,
    before any prose. Anything else is reported so a person can look at it.
    """
    lines = text.splitlines()
    seen_h1 = False
    for line in lines[:12]:
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("# "):
            seen_h1 = True
            continue
        if stripped.startswith(">"):
            return "yes" if seen_h1 else "quote-before-title"
        return "MISSING"
    return "MISSING"


def bold_inventory(path, text):
    """Every bold span, with its line and whether it leads a paragraph."""
    leads = set()
    for para in paragraphs(text):
        if para.lstrip().startswith("**"):
            leads.add(para.lstrip()[:60])
    print(f"=== {path} bold inventory")
    for m in BOLD.finditer(text):
        line = text.count("\n", 0, m.start()) + 1
        span = " ".join(m.group(1).split())
        head = "**" + span
        lead = "LEADS" if any(k.startswith(head[:60]) for k in leads) else "  .  "
        print(f"  {line:5}  {lead}  {span[:88]}")


def check(path, baseline):
    old = subprocess.run(
        ["git", "show", f"{baseline}:{path}"],
        capture_output=True, text=True, encoding="utf-8", check=False,
    ).stdout
    with open(path, encoding="utf-8") as fh:
        new = fh.read()
    print(f"=== {path.rsplit('/', 1)[-1]}")

    if not old:
        print(f"  baseline: absent at {baseline}, figure drift not checked")
    else:
        drift = False
        for label, rx in (("digit", DIGIT), ("word ", WORD)):
            a = collections.Counter(x.lower() for x in rx.findall(old))
            b = collections.Counter(x.lower() for x in rx.findall(new))
            added, removed = b - a, a - b
            if added or removed:
                drift = True
                print(f"  {label} ADDED {dict(added) or '-'}  REMOVED {dict(removed) or '-'}")
        if not drift:
            print("  figures: clean")

    print(f"  prohibitions: {prohibitions(new) or 'none'}")

    ps = paragraphs(new)
    bold_led = sum(1 for p in ps if p.lstrip().startswith("**"))
    pct = 100 * bold_led // len(ps) if ps else 0
    print(
        f"  paras {len(ps):3}   bold-led {bold_led:3} ({pct:2}%)   "
        f"bold spans {len(BOLD.findall(new)):3}   words {len(new.split()):5}"
    )
    print(
        f"  contractions {len(CONTRACTION.findall(new)):3}   "
        f"I/my/me {len(FIRST_SINGULAR.findall(new)):3}   "
        f"we/our {len(FIRST_PLURAL.findall(new)):3}   "
        f"he/him/his {len(MASCULINE.findall(new)):3}   "
        f"epigraph {epigraph(new)}"
    )
    return not prohibitions(new)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--baseline", default="HEAD", help="git ref to diff figures against")
    ap.add_argument("--bold", action="store_true", help="list every bold span instead")
    args = ap.parse_args()

    ok = True
    for raw in args.paths:
        path = raw.replace("\\", "/")
        if args.bold:
            with open(path, encoding="utf-8") as fh:
                bold_inventory(path, fh.read())
        else:
            ok = check(path, args.baseline) and ok
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
