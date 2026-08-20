#!/usr/bin/env python3
"""Which branches of a function has no test ever taken.

Read-only. Runs the tests you name under branch coverage, then reports the
*partial* branches — lines where one arm was exercised and the other never was
— grouped by the function that owns them, with the source rendered inline.

WHY THIS AND NOT A COVERAGE PERCENTAGE
--------------------------------------
Line coverage on this repo is high enough to be useless as a signal: a 394-line
function can sit at 90% and still have a dozen decision arms that no test has
ever entered. Those arms are where behaviour ships unobserved. The percentage
hides them; this prints them by name.

It also survives a red suite, which matters here — the full suite is not green,
so any gate that keys off a global number is dead on arrival. This scopes to one
module and its own test file, and those pass.

WORKED EXAMPLE (2026-07-26, the run this script came out of)
------------------------------------------------------------
    python scripts/report_dark_branches.py \
        src/booksmart/ai/mech_directive.py tests/ai/test_mech_directive.py \
        --function synthesize_directive

reported 18 dark branches in `synthesize_directive`. Six tests written against
`tasks/mech-directive-build-sheet.md` closed 12 of them and lifted the module
from 90% to 95%. Two things made that work, and skipping either wastes the run:

  1. Assertions came from the BUILD SHEET, never from the implementation. One
     test failed on first run and the sheet said the *test* was wrong (R4's
     INTERNAL_DISAGREE precondition permanently closes cascade step 2, so the
     suspension is invisible on that path) — a test written from the code would
     have asserted the bug.
  2. Every test was then checked by mutation: flip the branch it claims to
     cover, confirm the test fails. One of the six passed a mutant and had to be
     strengthened. A dark branch that is now "covered" by a test that cannot
     fail is worse than leaving it dark, because it reads as done.

NEXT TARGETS, ranked by own CC as measured 2026-07-26. None of these has been
audited for dark branches — `synthesize_directive` (own CC 130) is the only one
that has, and it is the one this docstring describes.

     CC  function                                        module
    157  PromptBuilder._format_context_sections          ai/prompt_builder.py
     63  decide_emission                                 signals/emission.py
     61  AIOrchestrator.generate_signal                  ai/orchestrator.py
     61  LevelReactionMonitor._update_tracked_levels     indicators/liquidity/level_reaction.py
     44  NatsFeed._deserialize_tick                      feeds/nats_feed.py
     41  LiquidityClusterer._fuse_volume_profile         indicators/liquidity/clustering.py

`main.main()` also scores 130 but is NOT on this list: 86 of its branches live
in closures it defines, so it is wiring, not a decision tree. That distinction
is the reason analyze_complexity.py exists — see its docstring.

Re-derive this table with `analyze_complexity.py` rather than trusting it;
functions move. `decide_emission` sits on the live emission path, which this
repo routes as xhigh-effort work, not a quick pass.

USAGE
-----
    python scripts/report_dark_branches.py <module.py> <test path> [...]
        --function NAME     restrict to one function (repeatable)
        --min-dark N        only show functions with >= N dark branches
        --context           print the destination line too, not just the branch
        --reuse JSON        skip the pytest run, read an existing coverage json
        --keep JSON         write the coverage json here instead of a temp file

Sets PYTHONPATH=src itself, per this repo's testing convention.
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def dotted_name(module: Path) -> str:
    """src/booksmart/ai/mech_directive.py -> booksmart.ai.mech_directive"""
    rel = module.resolve().relative_to(REPO / "src")
    return ".".join(rel.with_suffix("").parts)


def run_coverage(module: Path, tests: list[str], out: Path) -> None:
    cmd = [
        sys.executable, "-m", "pytest", *tests,
        f"--cov={dotted_name(module)}",
        "--cov-branch",
        f"--cov-report=json:{out}",
        "--cov-report=term-missing:skip-covered",
        "-q", "--no-header", "-p", "no:cacheprovider",
    ]
    env = {**os.environ, "PYTHONPATH": "src"}
    print(f"  $ {' '.join(cmd[1:])}\n")
    proc = subprocess.run(cmd, cwd=REPO, env=env)
    if not out.exists():
        raise SystemExit("coverage produced no json report — see pytest output above")
    if proc.returncode != 0:
        print("\n  ! tests did not all pass; the branch data below still reflects "
              "what ran, but read it knowing the suite was red.\n")


def load_file_data(report: Path, module: Path) -> dict:
    data = json.loads(report.read_text(encoding="utf-8"))
    want = module.resolve()
    for key, val in data.get("files", {}).items():
        if (REPO / key).resolve() == want or Path(key).resolve() == want:
            return val
    raise SystemExit(
        f"{module} is not in the coverage report — did the tests import it?\n"
        f"  files present: {', '.join(sorted(data.get('files', {})))}"
    )


def function_spans(module: Path) -> list[tuple[str, int, int]]:
    """(qualname, first_line, last_line) for every def, innermost first.

    Innermost-first ordering makes the owner lookup a simple linear scan: a line
    inside a closure resolves to the closure, not to the function wrapping it.
    """
    tree = ast.parse(module.read_text(encoding="utf-8-sig"), filename=str(module))
    spans: list[tuple[str, int, int]] = []

    def visit(node: ast.AST, prefix: str) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                qual = prefix + child.name
                visit(child, qual + ".")  # descend first => innermost appended first
                spans.append((qual, child.lineno,
                              getattr(child, "end_lineno", child.lineno)))
            elif isinstance(child, ast.ClassDef):
                visit(child, prefix + child.name + ".")
            else:
                visit(child, prefix)

    visit(tree, "")
    return spans


def owner_of(line: int, spans) -> str:
    for name, lo, hi in spans:
        if lo <= line <= hi:
            return name
    return "<module>"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("module", type=Path, help="the .py file under src/ to report on")
    ap.add_argument("tests", nargs="*", help="test paths to run (omit with --reuse)")
    ap.add_argument("--function", action="append", default=[],
                    help="restrict to this function (repeatable, substring match)")
    ap.add_argument("--min-dark", type=int, default=1)
    ap.add_argument("--context", action="store_true",
                    help="also print the destination line of each dark branch")
    ap.add_argument("--reuse", type=Path, help="read an existing coverage json")
    ap.add_argument("--keep", type=Path, help="keep the coverage json here")
    args = ap.parse_args()

    if not args.module.exists():
        print(f"no such module: {args.module}", file=sys.stderr)
        return 2
    if not args.tests and not args.reuse:
        print("give test paths to run, or --reuse a coverage json", file=sys.stderr)
        return 2

    if args.reuse:
        report = args.reuse
    else:
        report = args.keep or Path(tempfile.gettempdir()) / "dark_branches_cov.json"
        run_coverage(args.module, args.tests, report)

    fdata = load_file_data(report, args.module)
    missing = [tuple(b) for b in fdata.get("missing_branches", [])]
    executed = [tuple(b) for b in fdata.get("executed_branches", [])]
    if not missing and not executed:
        print("no branch data in the report — was --cov-branch on?")
        return 1

    src = args.module.read_text(encoding="utf-8-sig").splitlines()
    spans = function_spans(args.module)

    dark = defaultdict(list)
    for origin, dest in missing:
        dark[owner_of(origin, spans)].append((origin, dest))
    taken = defaultdict(int)
    for origin, _dest in executed:
        taken[owner_of(origin, spans)] += 1

    summary = fdata.get("summary", {})
    print(f"{args.module.as_posix()}")
    print(f"  {summary.get('percent_covered', 0):.1f}% covered   "
          f"{summary.get('num_branches', 0)} branches   "
          f"{len(missing)} dark\n")

    wanted = [n for n in sorted(dark) if len(dark[n]) >= args.min_dark]
    if args.function:
        wanted = [n for n in wanted if any(f in n for f in args.function)]
    if not wanted:
        print("  no function matched — nothing dark, or the filter is too narrow.")
        return 0

    wanted.sort(key=lambda n: -len(dark[n]))
    for name in wanted:
        arms = sorted(dark[name])
        total = taken[name] + len(arms)
        # ASCII only below this point: the default Windows console is cp1252 and
        # raises UnicodeEncodeError on box-drawing glyphs.
        print(f"-- {name}  ({len(arms)} dark of {total} arms)")
        for origin, dest in arms:
            where = "exit" if dest < 0 else f"line {dest}"
            text = src[origin - 1].strip() if origin <= len(src) else "?"
            print(f"   {origin:>5} -X-> {where:<10} {text[:88]}")
            if args.context and 0 < dest <= len(src):
                print(f"   {' ' * 5}    never reached: {src[dest - 1].strip()[:80]}")
        print()

    print("  Each line above is behaviour no test has observed. Write the test "
          "from the\n  spec, not from the code, then mutate the branch and "
          "confirm the test fails.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
