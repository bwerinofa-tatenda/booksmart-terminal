"""Count every FIND block of the package-A plan against the file it names, at HEAD.

Run from the repo root: PYTHONPATH=src python tasks/options-fixes-a-find-count.py

A FIND block is a fenced block whose preceding PARAGRAPH carries the token FIND.
Its target is the last repo-relative source path mentioned at or before that
paragraph. Both sides are normalised to \n, so CRLF cannot fake an absence. A
block scoring 0 at HEAD must appear in exactly one earlier fenced block: that is
a step editing text an earlier step inserted. Exits 1 if any block is unresolved.
"""
import re
import subprocess
import sys
from pathlib import Path

PATH = re.compile(r"(?:src|tests|frontend)/[\w/.-]+\.(?:py|tsx|ts)")
FIND = re.compile(r"(?<![\w-])FIND(?![\w-])")
STEP = re.compile(r"\*\*(S\d+[a-z]?)\.\*\*|^### (S\d+) ")
PLAN = Path("tasks/options-fixes-a-2026-09-18.md")
L = PLAN.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n")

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

steps = {n: (m.group(1) or m.group(2)) for n, line in enumerate(L, 1) if (m := STEP.search(line))}
bodies = [b for _, _, b in fences]
cache, bad, rows = {}, 0, 0
print(f"{'step':<5} {'plan_line':>9} {'HEAD':>5}  target")
for line_no, para, body in fences:
    if not FIND.search(para):
        continue
    target = next((PATH.findall(L[m])[-1] for m in range(line_no - 1, -1, -1) if PATH.findall(L[m])), "")
    label = [s for n, s in sorted(steps.items()) if n <= line_no][-1]
    if target not in cache:
        cache[target] = subprocess.run(["git", "show", f"HEAD:{target}"], capture_output=True, check=True).stdout.decode("utf-8").replace("\r\n", "\n")
    n = cache[target].count(body)
    note = ""
    if n != 1:
        inserted = sum(1 for b in bodies if b is not body and body in b)
        note = f"  <== {inserted} earlier plan block(s) contain it"
        bad += not (n == 0 and inserted == 1)
    rows += 1
    print(f"{label:<5} {line_no:>9} {n:>5}  {target}{note}")
print(f"\nrows={rows}\nnot_resolved={bad}")
sys.exit(1 if bad else 0)
