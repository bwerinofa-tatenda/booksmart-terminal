"""Check that the file paths a document names still resolve on this tree.

Usage:
    python scripts/check_doc_paths.py AGENTS.md docs/style-guide.md
    python scripts/check_doc_paths.py --strict tasks/operator-rulings.md

Why this exists. tasks/operator-rulings.md is built so that an EMPTY destination
is the alarm: the ruling text is not the load-bearing part, the path to where the
ruling landed is. A destination that is filled in and wrong defeats that alarm
rather than raising it, because a path that does not resolve looks exactly like
one that does and so nobody re-reads it. Measured 2026-08-21: two of the 85 paths
that register names did not resolve, and neither was a lost artifact.

That is why `moved` is a separate verdict from `missing`. A file that exists under
a different prefix is recoverable in one edit; reporting it as an absence sends the
reader hunting an artifact that was never lost. Both real cases were of that kind.

`moved` is off unless you pass --strict, and the reason is that a gate nobody runs
catches nothing. These documents write `tracker.py` where the sentence around them
already names the directory, and reporting all of those buried the two real findings
under 44 lines of shorthand. Use --strict on the rulings register, where a vague
destination is itself the alarm that file is built to raise, and the plain form
everywhere else.

DO NOT RUN THIS ON A PLAN. Measured 2026-08-21 on tasks/book-persistence-plan.md:
25 missing and 244 moved, and every one of the 269 is correct prose. A plan names
files that do not exist yet, which is what a plan is for, and it cites names it has
deliberately REJECTED so an implementer does not use them. Both read as absences.
Precision is zero there, in both verdicts, and it is zero by construction rather
than by a bug worth fixing. On a plan, read the fields the document declares
authoritative instead; that is where both of that day's real findings were.

The same check works on any document that cites code, which is the other half of
its use: a line anchor that has drifted past the end of its file is caught here too.
An anchor that has drifted but still lands inside the file is NOT catchable this
way and needs a read, so a clean run is not a promise that every anchor is right.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[1]

# A backticked token that is either an explicit path (has a directory part) or a
# bare filename with an extension this repo actually uses. Requiring the backticks
# is deliberate: prose that merely mentions a filename is not a destination claim,
# and treating it as one makes the tool too loud to run.
EXTENSIONS = "md|py|ps1|psm1|yaml|yml|json|ini|toml|ts|tsx|js|mjs|cs|sql|sh|vbs|txt|cfg"
# The leading character may not be a hyphen. AGENTS.md writes `-default.yaml` for
# the {es,nq}-default.yaml pair, which is a fragment of two names rather than a path.
# A known extension is required on BOTH branches. Accepting any trailing dot-word
# after a slash made every qualified metric, table and NATS subject name look like
# a path: `system_metrics/hypertable_size.trades` was reported as an absence.
REF = re.compile(
    r"`(?P<path>(?:[\w.@-]+/)+[\w.@-]+\.(?:" + EXTENSIONS + r")"
    r"|[\w.@][\w.@-]*\.(?:" + EXTENSIONS + r"))"
    r"(?::(?P<start>\d+)(?:\s*-\s*(?P<end>\d+))?)?`"
)

# Not paths on this tree, and each one would otherwise be a permanent false alarm.
IGNORED_PREFIXES = (
    "http://",
    "https://",
    "/",  # container-side and POSIX absolute paths
    "path/to/",
    "some/path",
    "<",
)
# .env.prod and .env.staging have their own rule. Existence is not a read, but the
# tool stays away from them entirely so that no output ever names one.
IGNORED_EXACT = (".env.prod", ".env.staging")

# Directories holding copies of filenames used elsewhere, where an alternate is
# noise rather than a lead. Keep this to trees that are not this project's source:
# filtering a directory the documents legitimately cite turns a path that DOES
# resolve into a reported absence, which is the louder verdict and the wrong one.
# graphify-out was in this set for one revision and made `graph.json` read MISSING.
NOISY_DIRS = frozenset({".git", "node_modules", ".venv", "__pycache__"})


class Problem(NamedTuple):
    kind: str  # missing | moved | anchor
    path: str
    line: int  # the line of the DOCUMENT that cites it
    detail: str


def _ignored(path: str) -> bool:
    return path.startswith(IGNORED_PREFIXES) or path in IGNORED_EXACT


_INDEX_CACHE: dict[Path, dict[str, list[str]]] = {}


def _index(root: Path) -> dict[str, list[str]]:
    """Map every filename on the tree to the paths carrying it, walked once.

    Built lazily and cached per root. The first version called `rglob` once per
    unresolved reference, which is fine on a short document and quadratic on a
    long one: `docs/work-inventory.md` names hundreds of paths and the check did
    not finish inside two minutes. One walk answers all of them.
    """
    cached = _INDEX_CACHE.get(root)
    if cached is not None:
        return cached
    index: dict[str, list[str]] = {}
    for found in root.rglob("*"):
        relative = found.relative_to(root)
        if NOISY_DIRS.intersection(relative.parts) or not found.is_file():
            continue
        index.setdefault(found.name, []).append(relative.as_posix())
    _INDEX_CACHE[root] = index
    return index


def _alternates(root: Path, path: str) -> list[str]:
    """Paths on the tree carrying the same filename, for the moved verdict."""
    name = path.rsplit("/", 1)[-1]
    hits = [found for found in _index(root).get(name, ()) if found != path]
    return sorted(hits)[:4]


def check(root: Path, text: str, strict: bool = False) -> list[Problem]:
    """Return one Problem per unresolved reference, in document order.

    Without `strict`, a reference that resolves under a different prefix is passed
    over. These documents write `tracker.py` and `deploy.ps1` as shorthand where the
    surrounding sentence already names the directory, and reporting every one of
    those makes the tool too loud to run, which is how a gate stops being run at all.
    Measured 2026-08-21 on AGENTS.md: 45 unresolved under --strict, 6 without it,
    and all 6 are files that document itself correctly describes as deleted or as
    build artifacts that exist only during a deploy.

    `strict` is for a register whose whole job is exact destinations. There a
    shorthand IS a defect, because tasks/operator-rulings.md rules that a VAGUE
    destination is as much an alarm as an empty one.
    """
    problems: list[Problem] = []
    for match in REF.finditer(text):
        path = match.group("path")
        if _ignored(path):
            continue
        line = text[: match.start()].count("\n") + 1
        target = root / path
        if not target.is_file():
            alts = _alternates(root, path)
            if not alts:
                problems.append(Problem("missing", path, line, "nothing on the tree matches"))
            elif strict:
                problems.append(
                    Problem("moved", path, line, "resolves instead at " + ", ".join(alts))
                )
            continue
        if match.group("start") is None:
            continue
        high = int(match.group("end") or match.group("start"))
        total = len(target.read_text(encoding="utf-8", errors="replace").splitlines())
        if high > total:
            problems.append(Problem("anchor", path, line, f"the file has {total} lines"))
    return problems


def main(argv: list[str]) -> int:
    strict = "--strict" in argv
    names = [name for name in argv[1:] if name != "--strict"]
    if not names:
        print("check_doc_paths: name at least one Markdown file", file=sys.stderr)
        return 2
    total = 0
    for name in names:
        doc = Path(name)
        if not doc.is_file():
            print(f"check_doc_paths: no such file: {name}", file=sys.stderr)
            return 2
        problems = check(ROOT, doc.read_text(encoding="utf-8", errors="replace"), strict=strict)
        for problem in problems:
            print(
                f"{doc.as_posix()}:{problem.line}: {problem.kind.upper()} "
                f"`{problem.path}`: {problem.detail}"
            )
        total += len(problems)
        print(f"check_doc_paths: {len(problems)} unresolved in {doc.as_posix()}")
    return 1 if total else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
