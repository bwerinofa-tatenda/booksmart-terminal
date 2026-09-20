"""Count every FIND block of the options package-B plan against the file it names.

Run from the repo root: python tasks/options-fixes-b-find-count.py

A FIND block is a fenced block whose preceding paragraph carries the token FIND;
its target is the last repo-relative code path at or before that paragraph. Both
sides are normalised to \n, so the count is blind to line endings; the eol column
reports what the working-tree file holds, because an implementer editing a CRLF
file has to match CRLF. Counts are taken at BASE, not at HEAD.

A paragraph carrying AFTER-A is scored against the package-A plan instead and
prints A:n, because that FIND text is package A's REPLACE text and does not
exist at BASE. A block scoring 0 otherwise must appear in an EARLIER fenced
block, because a REPLACE here re-states its own FIND. Exits 1 if unresolved.
"""
import re
import subprocess
import sys
from pathlib import Path

BASE = "412d7e88"
PATH = re.compile(
    r"(?:src|tests|frontend|scripts|config|skills|services)/[\w/.-]+"
    r"\.(?:py|tsx|ts|ps1|cs|yaml|json|mjs|css|proto|md)"
)
FIND = re.compile(r"(?<![\w-])FIND(?![\w-])")
AFTER_A = re.compile(r"(?<![\w-])AFTER-A(?![\w-])")
STEP = re.compile(r"^(?:#### (S\d+)[ .:-]|\*\*(S\d+[a-z]?)\.\*\*)")
PLAN = Path("tasks/options-fixes-b-2026-09-19.md")
PLAN_A = Path("tasks/options-fixes-a-2026-09-18.md")
L = PLAN.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n")
A_TEXT = PLAN_A.read_text(encoding="utf-8").replace("\r\n", "\n")

fences, i = [], 0
while i < len(L):
    if L[i].startswith("```"):
        j = i + 1
        while j < len(L) and not L[j].startswith("```"):
            j += 1
        k, para = i - 1, []
        while k >= 0 and not L[k].strip():
            k -= 1
        while k >= 0 and L[k].strip() and not L[k].startswith("```"):
            para.append(L[k])
            k -= 1
        fences.append((i + 1, "\n".join(para), "\n".join(L[i + 1 : j])))
        i = j + 1
    else:
        i += 1

steps = {}
for n, line in enumerate(L, 1):
    m = STEP.match(line)
    if m:
        steps[n] = m.group(1) or m.group(2)
cache, eol, bad, rows = {}, {}, 0, 0
print(f"{'step':<6} {'plan_line':>9} {'base':>6} {'eol':>4}  target")
for line_no, para, body in fences:
    if not FIND.search(para):
        continue
    target = next(
        (PATH.findall(L[m])[-1] for m in range(line_no - 1, -1, -1) if PATH.findall(L[m])),
        "",
    )
    label = [s for n, s in sorted(steps.items()) if n <= line_no][-1]
    rows += 1
    if AFTER_A.search(para):
        n = A_TEXT.count(body)
        bad += n != 1
        print(f"{label:<6} {line_no:>9} {'A:' + str(n):>6} {'-':>4}  {target}")
        continue
    if target not in cache:
        r = subprocess.run(["git", "show", f"{BASE}:{target}"], capture_output=True)
        cache[target] = (
            r.stdout.decode("utf-8").replace("\r\n", "\n") if r.returncode == 0 else None
        )
        p = Path(target)
        raw = p.read_bytes() if target and p.is_file() else b""
        eol[target] = "CRLF" if b"\r\n" in raw else "LF" if raw else "-"
    blob, e = cache[target], eol[target]
    if blob is None:
        print(f"{label:<6} {line_no:>9} {'NOFILE':>6} {e:>4}  {target}  <== not at base")
        bad += 1
        continue
    n = blob.count(body)
    note = ""
    if n != 1:
        earlier = [b for ln, _, b in fences if ln < line_no]
        inserted = sum(1 for b in earlier if body in b)
        note = f"  <== {inserted} earlier plan block(s) contain it"
        bad += not (n == 0 and inserted >= 1)
    print(f"{label:<6} {line_no:>9} {n:>6} {e:>4}  {target}{note}")
print(f"\nrows={rows}\nnot_resolved={bad}")
sys.exit(1 if bad else 0)
