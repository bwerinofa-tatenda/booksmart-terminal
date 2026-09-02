"""Refuse a commit whose added test lines sleep, or assert on private state.

A small test has no wall-clock dependency, so a nonzero literal duration is
refused and a zero-argument scheduler yield passes. Private state may ARRANGE
a test and never ASSERT one: reaching in to set up breaks loudly at the point
of the change, while reaching in to assert breaks on a refactor that changed
no behaviour.

Scored over ADDED lines from the staged index, the forward-only shape of
scripts/comment_budget.py, so what the suite already carries is not a work
list. Where the exception is real, write `# hygiene: <reason>` on the line or
above the statement. Ruling: D497.
"""

from __future__ import annotations

import argparse
import ast
import io
import re
import subprocess
import sys
import tokenize
from collections import namedtuple

# The diff parser is check_encoding's rather than a third copy of it; both
# scripts run from the same pre-commit hook.
from check_encoding import added_lines_by_file

PRAGMA = re.compile(r"#\s*hygiene:")
BOM = chr(0xFEFF)

# namedtuple's own API is underscore-prefixed so that it cannot collide with a
# field name. The underscore marks the namespace, not privacy.
PUBLIC_UNDERSCORE = frozenset({"_asdict", "_replace", "_fields", "_make", "_field_defaults"})

Finding = namedtuple("Finding", "path lineno rule detail")


def scores(path: str) -> bool:
    """True for a Python file under tests/, which is the whole scope."""
    return path.replace("\\", "/").startswith("tests/")


def _pragma_lines(source: str) -> set[int]:
    lines = set()
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.type == tokenize.COMMENT and PRAGMA.search(token.string):
            lines.add(token.start[0])
    return lines


def _statement_spans(tree: ast.AST) -> list[tuple[int, int]]:
    return [(n.lineno, n.end_lineno) for n in ast.walk(tree) if isinstance(n, ast.stmt)]


def _guard(spans: list[tuple[int, int]], lineno: int) -> range:
    """The lines a pragma may sit on to exempt the finding at `lineno`.

    The innermost enclosing statement, plus the line above it, so a pragma
    written where anyone would naturally put it is honoured even when the
    statement runs over several lines.
    """
    inner = [span for span in spans if span[0] <= lineno <= span[1]]
    start, end = min(inner, key=lambda s: s[1] - s[0]) if inner else (lineno, lineno)
    return range(start - 1, end + 1)


def _duration(node: ast.Call) -> float | int | None:
    """The literal seconds a `sleep()` call waits, or None if it cannot tell."""
    func = node.func
    name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", None)
    if name != "sleep" or not node.args:
        return None
    first = node.args[0]
    if not isinstance(first, ast.Constant):
        return None
    return first.value if isinstance(first.value, int | float) and first.value else None


def _is_private(node: ast.Attribute) -> bool:
    """True when this attribute reaches into the SUBJECT's internals.

    `self._helper()` and `cls._fixture` are the test's own machinery, so they
    are not coupling to anything: the rule is about asserting through another
    object's private surface, not about underscores.
    """
    if isinstance(node.value, ast.Name) and node.value.id in ("self", "cls"):
        return False
    attr = node.attr
    return attr.startswith("_") and not attr.startswith("__") and attr not in PUBLIC_UNDERSCORE


def findings_for_source(path: str, source: str, added: set[int]) -> list[Finding]:
    """Every reason to refuse this file, over the added lines only."""
    # Constructed rather than written literally: a BOM in this source would be
    # invisible in review, and it breaks ast.parse outright (D437).
    source = source.removeprefix(BOM)
    try:
        tree = ast.parse(source)
        pragmas = _pragma_lines(source)
    except (SyntaxError, tokenize.TokenError):
        # Refusing beats skipping: a silent pass on a file that does not parse
        # is the false-clean failure the ruff --no-cache note in AGENTS.md is
        # about, and here it would hide a whole file rather than one alert.
        return [Finding(path, 1, "unparsed", "does not parse, so it cannot be scored")]

    found: list[Finding] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and (seconds := _duration(node)) is not None:
            found.append(Finding(path, node.lineno, "sleep", f"a test sleeps for {seconds}s"))
        elif isinstance(node, ast.Assert):
            for sub in ast.walk(node.test):
                if isinstance(sub, ast.Attribute) and _is_private(sub):
                    detail = f"an assert reads private state `.{sub.attr}`"
                    found.append(Finding(path, sub.lineno, "private-assert", detail))

    spans = _statement_spans(tree)
    kept = [
        finding
        for finding in found
        if finding.lineno in added and not pragmas & set(_guard(spans, finding.lineno))
    ]
    return sorted(kept, key=lambda finding: (finding.lineno, finding.rule))


def _git(args: list[str]) -> bytes:
    return subprocess.run(["git", *args], capture_output=True, check=False).stdout


def _blob(rev: str, path: str) -> bytes | None:
    proc = subprocess.run(["git", "show", f"{rev}:{path}"], capture_output=True, check=False)
    return proc.stdout if proc.returncode == 0 else None


def findings(rev_range: str | None = None) -> list[str]:
    """Every reason to refuse, as printable lines."""
    if rev_range:
        diff_args = ["diff", "-U0", "--diff-filter=ACM", rev_range]
        rev = rev_range.rsplit("..", 1)[-1] or "HEAD"
    else:
        diff_args = ["diff", "--cached", "-U0", "--diff-filter=ACM"]
        rev = ""

    diff = _git([*diff_args, "--", "tests"]).decode("utf-8", errors="replace")
    out: list[str] = []
    for path, lines in sorted(added_lines_by_file(diff).items()):
        if not scores(path) or not path.endswith(".py"):
            continue
        blob = _blob(rev, path)
        if blob is None:
            continue
        source = blob.decode("utf-8", errors="replace")
        added = {lineno for lineno, _ in lines}
        for hit in findings_for_source(path, source, added):
            out.append(f"{path}:{hit.lineno}: {hit.detail}")
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Test hygiene, over added lines.")
    parser.add_argument("--range", dest="rev_range", help="score a commit range, base..head")
    args = parser.parse_args()

    problems = findings(args.rev_range)
    if not problems:
        return 0
    print("test_hygiene: refusing the commit.", file=sys.stderr)
    for line in problems:
        print(f"test_hygiene: {line}", file=sys.stderr)
    print(file=sys.stderr)
    print("test_hygiene: wait on the event with a timeout, never on a duration,", file=sys.stderr)
    print("test_hygiene: and inject the clock rather than reading it. Assert", file=sys.stderr)
    print("test_hygiene: through the seam: a return value, an emitted event, a", file=sys.stderr)
    print("test_hygiene: persisted row. Private state may arrange, never assert.", file=sys.stderr)
    print("test_hygiene: where the exception is real, write the reason as", file=sys.stderr)
    print("test_hygiene: `# hygiene: <reason>` on the line. See D497.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
