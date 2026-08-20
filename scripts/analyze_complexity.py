#!/usr/bin/env python3
"""Cyclomatic complexity per function, with nested defs charged to themselves.

Read-only, offline, stdlib only. Nothing here imports booksmart — it parses.

WHY THIS EXISTS INSTEAD OF `radon cc`
-------------------------------------
radon reports a function's TOTAL complexity, which silently includes every
closure defined inside it. On this codebase that inverts the ranking:

    main.main()                 total 515   own 130  (+ 86 nested defs)
    ai/context._format_...()    total 177   own 157  (+  1 nested def)

Under the total count `main` looks like the single worst function in the tree
and the obvious place to start. Under the own count it is a long wiring routine
whose branching is mostly *in the closures it defines*, each of which is small
and separately testable — and the real dense decision tree is somewhere else.
Acting on the total number sends you to refactor the wrong function.

The difference is one line of traversal: `ast.walk` does not prune subtrees, so
a branch inside a closure is counted once for the closure and again for every
enclosing def. This walker uses an explicit stack and stops at nested
`def`/`async def`, which get their own ranked entry.

Lambdas are deliberately NOT pruned — they get no entry of their own, so
pruning them would lose their branching entirely rather than move it.

COUNTING CONVENTION (radon-compatible, base 1)
----------------------------------------------
    +1  `if` / `elif`                    +1  `for` / `async for` / `while`
    +1  `except` handler                 +1  ternary `x if c else y`
    +1  per comprehension `for`, +1 per comprehension `if`
    +1  per extra operand in `and`/`or`  +1  per `match` case

NOT counted: `with`, `assert`, `else`, `finally`. None of them forks control
flow into an independent path. (An earlier revision of this counted `with` and
`assert` and had to be redone; the numbers barely moved, but they were wrong.)

USAGE
-----
    python scripts/analyze_complexity.py src/booksmart
    python scripts/analyze_complexity.py src/booksmart -n 50
    python scripts/analyze_complexity.py src/booksmart/ai/mech_directive.py
    python scripts/analyze_complexity.py src/booksmart --min 40 --csv

WHAT TO DO WITH THE OUTPUT
--------------------------
This ranks *risk surface*, not defects. A high-CC function is only a problem if
its branches are untested — feed the names at the top of this table into
`scripts/report_dark_branches.py`, which tells you which of those branches no
test has ever taken. That pairing is the whole workflow; this script alone
proves nothing.
"""

from __future__ import annotations

import argparse
import ast
import sys
from pathlib import Path

# Nested defs get their own ranked entry, so their branching is pruned from the
# enclosing function. Lambda is absent on purpose — see the module docstring.
_OWN_ENTRY = (ast.FunctionDef, ast.AsyncFunctionDef)

_PLUS_ONE = (
    ast.If,
    ast.For,
    ast.AsyncFor,
    ast.While,
    ast.ExceptHandler,
    ast.IfExp,
    ast.match_case,
)


def own_complexity(node: ast.AST) -> int:
    """CC of `node`'s own body, with nested def/async-def bodies pruned out."""
    score = 1
    stack = list(ast.iter_child_nodes(node))
    while stack:
        child = stack.pop()
        if isinstance(child, _OWN_ENTRY):
            continue  # charged to that def's own entry instead
        if isinstance(child, _PLUS_ONE):
            score += 1
        elif isinstance(child, ast.BoolOp):
            score += len(child.values) - 1
        elif isinstance(child, ast.comprehension):
            score += 1 + len(child.ifs)
        stack.extend(ast.iter_child_nodes(child))
    return score


def count_nested_defs(node: ast.AST) -> int:
    """Every def/async-def lexically inside `node`, at any depth."""
    return sum(
        1 for n in ast.walk(node) if isinstance(n, _OWN_ENTRY) and n is not node
    )


def iter_functions(tree: ast.AST):
    """Yield (qualname, node) for every def in the tree, outermost first."""
    found = []

    def visit(node: ast.AST, prefix: str) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, _OWN_ENTRY):
                qual = prefix + child.name
                found.append((qual, child))
                visit(child, qual + ".")
            elif isinstance(child, ast.ClassDef):
                visit(child, prefix + child.name + ".")
            else:
                visit(child, prefix)

    visit(tree, "")
    return found


def scan(paths: list[Path]) -> list[dict]:
    rows = []
    for path in paths:
        try:
            tree = ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
        except (SyntaxError, UnicodeDecodeError) as exc:
            print(f"  skipped {path}: {exc}", file=sys.stderr)
            continue
        for qual, node in iter_functions(tree):
            end = getattr(node, "end_lineno", node.lineno)
            rows.append(
                {
                    "path": path.as_posix(),
                    "line": node.lineno,
                    "name": qual,
                    "cc": own_complexity(node),
                    "nested": count_nested_defs(node),
                    "lines": end - node.lineno + 1,
                }
            )
    return rows


BUCKETS = [(1, 5), (6, 10), (11, 20), (21, 40), (41, 80), (81, 10**9)]


def print_distribution(rows: list[dict]) -> None:
    print(f"\n{len(rows)} functions across "
          f"{len({r['path'] for r in rows})} files\n")
    print("  own CC      functions")
    for lo, hi in BUCKETS:
        n = sum(1 for r in rows if lo <= r["cc"] <= hi)
        label = f"{lo}-{hi}" if hi < 10**9 else f"{lo}+"
        bar = "#" * min(40, n // max(1, len(rows) // 300 or 1))
        print(f"  {label:>8}   {n:>6}  {bar}")


def print_table(rows: list[dict], limit: int) -> None:
    print("\n  own CC  nested  lines  location")
    print(f"  {'-' * 74}")
    for r in rows[:limit]:
        print(f"  {r['cc']:>6}  {r['nested']:>6}  {r['lines']:>5}  "
              f"{r['path']}:{r['line']}  {r['name']}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("target", nargs="?", default="src/booksmart",
                    help="file or directory to scan (default: src/booksmart)")
    ap.add_argument("-n", "--top", type=int, default=25,
                    help="how many rows to rank (default 25)")
    ap.add_argument("--min", type=int, default=0,
                    help="only report functions at or above this own CC")
    ap.add_argument("--csv", action="store_true",
                    help="emit csv instead of the human table")
    args = ap.parse_args()

    target = Path(args.target)
    if not target.exists():
        print(f"no such path: {target}", file=sys.stderr)
        return 2
    paths = [target] if target.is_file() else sorted(target.rglob("*.py"))

    rows = scan(paths)
    rows.sort(key=lambda r: (-r["cc"], r["path"], r["line"]))

    if args.csv:
        print("cc,nested,lines,path,line,name")
        for r in rows:
            if r["cc"] >= args.min:
                print(f"{r['cc']},{r['nested']},{r['lines']},"
                      f"{r['path']},{r['line']},{r['name']}")
        return 0

    print_distribution(rows)
    ranked = [r for r in rows if r["cc"] >= args.min]
    print_table(ranked, args.top if args.min == 0 else len(ranked))
    print("\n  next: scripts/report_dark_branches.py <module> <tests> "
          "--function <name>")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
