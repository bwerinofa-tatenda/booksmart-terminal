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
import sys
import tokenize
from collections import Counter, namedtuple

# The diff parser is check_encoding's rather than a third copy of it; both
# scripts run from the same pre-commit hook.
from check_encoding import (
    GitFailed,
    added_lines_by_file,
    blob,
    git_output,
    parse_range,
    removed_text_by_file,
)

PRAGMA = re.compile(r"#\s*hygiene:")
BOM = chr(0xFEFF)

# namedtuple's own API is underscore-prefixed so that it cannot collide with a
# field name. The underscore marks the namespace, not privacy.
PUBLIC_UNDERSCORE = frozenset({"_asdict", "_replace", "_fields", "_make", "_field_defaults"})

# The receivers whose sleep waits on the wall clock. An injected clock's sleep
# advances a counter, and it is the remedy this gate's own banner prints.
SLEEP_MODULES = frozenset({"time", "asyncio"})

# A def is deliberately absent: a whole-function exemption is a pragma that
# stops being read.
BLOCKS = (ast.For, ast.AsyncFor, ast.While, ast.If, ast.With, ast.AsyncWith, ast.Try)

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


def _block_spans(tree: ast.AST) -> list[tuple[int, int]]:
    return [(n.lineno, n.end_lineno) for n in ast.walk(tree) if isinstance(n, BLOCKS)]


def _guard(
    spans: list[tuple[int, int]], blocks: list[tuple[int, int]], lineno: int
) -> set[int]:
    """The lines a pragma may sit on to exempt the finding at `lineno`.

    The innermost enclosing statement plus the line above it, and the header of
    every enclosing block plus the line above that. Without the second half a
    pragma written above a loop exempted nothing and the output said nowhere
    else to put it, which is how a gate teaches a suite to reach for
    --no-verify.
    """
    inner = [span for span in spans if span[0] <= lineno <= span[1]]
    start, end = min(inner, key=lambda s: s[1] - s[0]) if inner else (lineno, lineno)
    allowed = set(range(start - 1, end + 1))
    for header, block_end in blocks:
        if header <= lineno <= block_end:
            allowed |= {header - 1, header}
    return allowed


def _duration(node: ast.Call) -> float | int | None:
    """The literal seconds a wall-clock `sleep()` waits, or None.

    The receiver has to be spelled `time` or `asyncio`. An aliased import is a
    recorded hole, taken so that a fake clock's `sleep` is not refused.
    """
    func = node.func
    if isinstance(func, ast.Attribute):
        receiver = func.value
        if func.attr != "sleep" or not isinstance(receiver, ast.Name):
            return None
        if receiver.id not in SLEEP_MODULES:
            return None
    elif not (isinstance(func, ast.Name) and func.id == "sleep"):
        return None
    # `delay` is asyncio.sleep's parameter name, and typing it was the shortest
    # way past a rule that read node.args alone. time.sleep is positional-only.
    keywords = [kw.value for kw in node.keywords if kw.arg == "delay"]
    first = next(iter(node.args or keywords), None)
    if not isinstance(first, ast.Constant):
        return None
    return first.value if isinstance(first.value, int | float) and first.value else None


def _is_private_name(attr: str) -> bool:
    """True for a name that denotes another object's private STATE.

    A SCREAMING_CASE name is a constant, and naming the calibration constant
    beats retyping its value in the assertion.
    """
    if not attr.startswith("_") or attr.startswith("__") or attr in PUBLIC_UNDERSCORE:
        return False
    return not attr[1:].isupper()


def _is_private(node: ast.Attribute) -> bool:
    """True when this attribute reaches into the SUBJECT's internals.

    `self._helper()` and `cls._fixture` are the test's own machinery, so they
    are not coupling to anything: the rule is about asserting through another
    object's private surface, not about underscores.
    """
    if isinstance(node.value, ast.Name) and node.value.id in ("self", "cls"):
        return False
    return _is_private_name(node.attr)


def _local_aliases(scope: ast.AST) -> dict[str, ast.Attribute]:
    """Names in `scope` bound directly to another object's private attribute.

    One hop, stopping at a nested def so a name is read in the scope that binds
    it. `got = obj._x` then `assert got == []` is the same change detector
    written over two lines, and it was the cheaper way past this gate than the
    pragma, which is the wrong thing for a gate to select for.
    """
    aliases: dict[str, ast.Attribute] = {}
    stack = list(ast.iter_child_nodes(scope))
    while stack:
        node = stack.pop()
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
            continue
        stack.extend(ast.iter_child_nodes(node))
        # An AnnAssign is the same hoist with a type on it, and it binds one
        # target rather than a list. Annotating a local is ordinary style, not
        # an evasion, so omitting it gave better-written code a clean run.
        if not isinstance(node, ast.Assign | ast.AnnAssign):
            continue
        if not isinstance(node.value, ast.Attribute) or not _is_private(node.value):
            continue
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        for target in targets:
            if isinstance(target, ast.Name):
                aliases[target.id] = node.value
    return aliases


def _getattr_name(node: ast.Call) -> str | None:
    """The private attribute a `getattr(obj, "_x")` reads, if it reads one."""
    func = node.func
    if not (isinstance(func, ast.Name) and func.id == "getattr") or len(node.args) < 2:
        return None
    name = node.args[1]
    if not (isinstance(name, ast.Constant) and isinstance(name.value, str)):
        return None
    return name.value if _is_private_name(name.value) else None


def _reflective_name(node: ast.Subscript) -> str | None:
    """The private attribute a `vars(obj)["_x"]` or `obj.__dict__["_x"]` reads.

    Both spell an attribute access through the instance dict, so they couple an
    assertion to the internals exactly as tightly as the dotted form. The
    receiver has to be one of those two: an underscore-prefixed key in an
    ordinary mapping is a key, not somebody's private state.
    """
    key = node.slice
    if not (isinstance(key, ast.Constant) and isinstance(key.value, str)):
        return None
    if not _is_private_name(key.value):
        return None
    holder = node.value
    through_vars = (
        isinstance(holder, ast.Call)
        and isinstance(holder.func, ast.Name)
        and holder.func.id == "vars"
    )
    through_dict = isinstance(holder, ast.Attribute) and holder.attr == "__dict__"
    return key.value if through_vars or through_dict else None


def _score_assert(path: str, node: ast.Assert, aliases: dict[str, ast.Attribute]) -> list[Finding]:
    """Every private read this assertion makes, direct or laundered.

    Only the test is walked. The failure message is diagnostics, not a claim
    about behaviour. A private METHOD call is skipped: calling a private
    function is a different argument, and not one this gate settles.
    """
    called = {id(sub.func) for sub in ast.walk(node.test) if isinstance(sub, ast.Call)}
    found: list[Finding] = []
    for sub in ast.walk(node.test):
        if isinstance(sub, ast.Attribute) and id(sub) not in called and _is_private(sub):
            detail = f"an assert reads private state `.{sub.attr}`"
        elif isinstance(sub, ast.Name) and sub.id in aliases:
            detail = f"an assert reads private state `.{aliases[sub.id].attr}` via `{sub.id}`"
        elif isinstance(sub, ast.Call) and (name := _getattr_name(sub)):
            detail = f"an assert reads private state `.{name}` via getattr"
        elif isinstance(sub, ast.Subscript) and (name := _reflective_name(sub)):
            detail = f"an assert reads private state `.{name}` via the instance dict"
        else:
            continue
        found.append(Finding(path, sub.lineno, "private-assert", detail))
    return found


def _private_asserts(path: str, node: ast.AST, aliases: dict[str, ast.Attribute]) -> list[Finding]:
    """Score every assertion under `node`, innermost binding of a name winning."""
    if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
        aliases = {**aliases, **_local_aliases(node)}
    if isinstance(node, ast.Assert):
        return _score_assert(path, node, aliases)
    found: list[Finding] = []
    for child in ast.iter_child_nodes(node):
        found.extend(_private_asserts(path, child, aliases))
    return found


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

    found: list[Finding] = [
        Finding(path, node.lineno, "sleep", f"a test sleeps for {seconds}s")
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and (seconds := _duration(node)) is not None
    ]
    found.extend(_private_asserts(path, tree, _local_aliases(tree)))

    spans = _statement_spans(tree)
    blocks = _block_spans(tree)
    kept = [
        finding
        for finding in found
        if finding.lineno in added and not pragmas & _guard(spans, blocks, finding.lineno)
    ]
    return sorted(kept, key=lambda finding: (finding.lineno, finding.rule))


def _new_lines(added: list[tuple[int, str]], removed: list[str]) -> set[int]:
    """The added line numbers whose text the same diff did not also delete.

    git reports a MOVED line as added, so forward-only over diff lines is not
    forward-only over new lines: wrapping module-level tests in a class changes
    no behaviour and re-presents every line in the file. Matched on stripped
    text and consumed from a multiset, so two copies of a line need two
    deletions to be forgiven.
    """
    moved = Counter(line.strip() for line in removed)
    fresh: set[int] = set()
    for lineno, text in added:
        key = text.strip()
        if moved[key]:
            moved[key] -= 1
            continue
        fresh.add(lineno)
    return fresh


def findings(rev_range: str | None = None) -> list[str]:
    """Every reason to refuse, as printable lines."""
    # R is in the filter because git reports `git mv` plus an edit as a rename,
    # and ACM alone dropped the whole file, added lines included.
    if rev_range:
        diff_args = ["diff", "-U0", "--diff-filter=ACMR", rev_range]
        _, rev = parse_range(rev_range)
    else:
        diff_args = ["diff", "--cached", "-U0", "--diff-filter=ACMR"]
        rev = ""

    diff = git_output([*diff_args, "--", "tests"]).decode("utf-8", errors="replace")
    removed = removed_text_by_file(diff)
    out: list[str] = []
    for path, lines in sorted(added_lines_by_file(diff).items()):
        if not scores(path) or not path.endswith(".py"):
            continue
        source_bytes = blob(rev, path)
        if source_bytes is None:
            continue
        source = source_bytes.decode("utf-8", errors="replace")
        added = _new_lines(lines, removed.get(path, []))
        for hit in findings_for_source(path, source, added):
            out.append(f"{path}:{hit.lineno}: {hit.detail}")
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Test hygiene, over added lines.")
    parser.add_argument("--range", dest="rev_range", help="score a commit range, base..head")
    args = parser.parse_args()

    try:
        problems = findings(args.rev_range)
    except (ValueError, GitFailed) as exc:
        parser.error(str(exc))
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
