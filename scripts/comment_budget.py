"""Refuse a commit whose added comments and docstrings run past their budget.

Caps: 3 lines per comment block, 15 per docstring, and 50% of a diff once it
adds more than 10 comment lines NET of what it deletes. The first two are the
instruments; the share is a backstop for many individually legal regions
adding up to mostly prose.

Scored over ADDED lines, from the staged index rather than the working tree,
which is the forward-only shape of scripts/vale_changed.py. Touching one line
of a legacy block passes, so the other session on this tree is never blocked
by prose it did not write. The removed side is read only by the share floor.

Over any cap, write `# budget: <reason>` in the region so the exception is
visible in review. Where the content is a record rather than a comment, it
belongs in docs/work-inventory.md instead. Ruling and thresholds: D429.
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

BLOCK_CAP = 3
DOCSTRING_CAP = 15
SHARE_CAP = 0.50
SHARE_FLOOR = 10
CAPS = {"block": BLOCK_CAP, "docstring": DOCSTRING_CAP}

PRAGMA = re.compile(r"#\s*budget:")
NOT_PROSE = re.compile(r"^#\s*(?:!|noqa|type:|pragma|pylint:|mypy:|ruff:|fmt:|isort:|coding[:=])")

Region = namedtuple("Region", "kind lines exempt")
Violation = namedtuple("Violation", "path lineno kind added cap")


def _blocks(prose: list[int], lines: list[str]) -> list[list[int]]:
    """Group comment lines into blocks. Only a line of code ends one.

    Blank lines do not, and that is the whole of why the block cap cannot be
    evaded by pressing Enter every three lines. Two comment paragraphs with no
    code between them describe the same next statement, so they are one block.
    """
    blocks: list[list[int]] = []
    run: list[int] = []
    for lineno in prose:
        if run and any(lines[n - 1].strip() for n in range(run[-1] + 1, lineno)):
            blocks.append(run)
            run = []
        run.append(lineno)
    if run:
        blocks.append(run)
    return blocks


def _comments(source: str) -> tuple[dict[int, str], dict[int, str]]:
    """Return (prose comment lines, every comment line), each lineno to text.

    A comment is prose only when it is alone on its line and is not a pragma.
    A trailing comment annotates one statement and can never form a block.
    """
    prose: dict[int, str] = {}
    every: dict[int, str] = {}
    reader = io.StringIO(source).readline
    for token in tokenize.generate_tokens(reader):
        if token.type != tokenize.COMMENT:
            continue
        lineno = token.start[0]
        every[lineno] = token.string
        own_line = token.line[: token.start[1]].strip() == ""
        if own_line and not NOT_PROSE.match(token.string):
            prose[lineno] = token.string
    return prose, every


def _docstrings(tree: ast.AST) -> list[tuple[int, int, int]]:
    """Return (guard start, first line, last line) for every docstring.

    The guard start is one line above the definition, or above its topmost
    decorator, so a `# budget:` pragma written where anyone would naturally put
    it is honoured.
    """
    found: list[tuple[int, int, int]] = []
    holders = (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
    for node in ast.walk(tree):
        if not isinstance(node, holders) or not node.body:
            continue
        first = node.body[0]
        if not isinstance(first, ast.Expr) or not isinstance(first.value, ast.Constant):
            continue
        if not isinstance(first.value.value, str):
            continue
        starts = [getattr(node, "lineno", 1)]
        starts += [decorator.lineno for decorator in getattr(node, "decorator_list", [])]
        found.append((min(starts) - 1, first.lineno, first.end_lineno))
    return found


def regions(source: str) -> list[Region]:
    """Every comment block and docstring in the source, with its exemptions."""
    # A BOM is an encoding mark, not source. It breaks ast.parse outright and
    # makes the first comment line read as trailing, so it is stripped here
    # rather than at the decode sites, which would only fix the first (D437).
    source = source.removeprefix("\ufeff")
    tree = ast.parse(source)
    prose, every = _comments(source)
    found = []
    for run in _blocks(sorted(prose), source.splitlines()):
        found.append(Region("block", tuple(run), any(PRAGMA.search(prose[n]) for n in run)))
    for guard, first, last in _docstrings(tree):
        exempt = any(
            PRAGMA.search(text) for lineno, text in every.items() if guard <= lineno <= last
        )
        found.append(Region("docstring", tuple(range(first, last + 1)), exempt))
    return found


def violations(path: str, source: str, added: set[int]) -> list[Violation]:
    """Every region the change pushes past its cap, added lines only."""
    try:
        found = regions(source)
    except (SyntaxError, tokenize.TokenError):
        # Refusing beats skipping. A silent pass on a file that does not parse
        # is the false-clean failure the ruff --no-cache note in AGENTS.md is
        # about, and here it would hide the whole file rather than one alert.
        return [Violation(path, 1, "unparsed", 0, 0)]
    over = []
    for region in found:
        if region.exempt:
            continue
        count = sum(1 for lineno in region.lines if lineno in added)
        cap = CAPS[region.kind]
        if count > cap:
            over.append(Violation(path, region.lines[0], region.kind, count, cap))
    return sorted(over, key=lambda violation: violation.lineno)


def commentary(source: str, added: set[int]) -> int:
    """Count the added lines that are comment or docstring, exemptions aside."""
    try:
        found = regions(source)
    except (SyntaxError, tokenize.TokenError):
        return 0
    lines: set[int] = set()
    for region in found:
        if not region.exempt:
            lines.update(region.lines)
    return len(lines & added)


def over_share(commentary_total: int, added_total: int, removed: int = 0) -> bool:
    """True when a diff is mostly commentary and is big enough to mean it.

    Set at the widest gap in the measured distribution of the last 23 commits
    with Python changes, 59.0% to 45.8%. The floor is what keeps a two-line
    docstring on a one-line helper from reading as a 100% comment diff.

    The floor is applied to the NET, so shrinking a comment is never refused
    for being all comment. The ratio still uses the added side, so a removal
    subtracts rather than buying licence for a larger addition.
    """
    if commentary_total - removed <= SHARE_FLOOR or not added_total:
        return False
    return commentary_total / added_total > SHARE_CAP


def removed_lines_by_file(diff_text: str) -> dict[str, set[int]]:
    """Map path to the PRE-IMAGE linenos the diff deletes.

    The mirror of check_encoding's added_lines_by_file, kept here because only
    the share cap needs it. It numbers against the old blob, not the new one.
    """
    result: dict[str, set[int]] = {}
    path: str | None = None
    lineno = 0
    previous_was_minus_header = False

    for raw in diff_text.split("\n"):
        if previous_was_minus_header and raw.startswith("+++ "):
            target = raw[4:].strip()
            path = None if target == "/dev/null" else target.removeprefix("b/")
            previous_was_minus_header = False
            continue
        previous_was_minus_header = raw.startswith("--- ")

        if raw.startswith(("diff --git", "--- ", "index ", "new file mode", "deleted file mode")):
            continue
        if raw.startswith("@@"):
            before = raw.split("-", 1)
            if len(before) > 1:
                lineno = int(before[1].split(" ", 1)[0].split(",")[0])
            continue
        if path is None:
            continue
        if raw.startswith("-"):
            result.setdefault(path, set()).add(lineno)
            lineno += 1
        elif not raw.startswith("+"):
            lineno += 1
    return result


def _git(args: list[str]) -> bytes:
    return subprocess.run(["git", *args], capture_output=True, check=False).stdout


def _blob(rev: str, path: str) -> bytes | None:
    proc = subprocess.run(["git", "show", f"{rev}:{path}"], capture_output=True, check=False)
    return proc.stdout if proc.returncode == 0 else None


def findings(rev_range: str | None = None) -> list[str]:
    """Every reason to refuse, as printable lines."""
    if rev_range:
        diff_args = ["diff", "-U0", "--diff-filter=ACMR", rev_range]
        rev = rev_range.rsplit("..", 1)[-1] or "HEAD"
        base = rev_range.split("..", 1)[0] or "HEAD"
    else:
        diff_args = ["diff", "--cached", "-U0", "--diff-filter=ACMR"]
        rev = ""
        base = "HEAD"

    diff = _git([*diff_args, "--", "*.py"]).decode("utf-8", errors="replace")
    out: list[str] = []
    commentary_total = 0
    commentary_removed = 0
    added_total = 0
    deleted = removed_lines_by_file(diff)

    for path, lines in sorted(added_lines_by_file(diff).items()):
        blob = _blob(rev, path)
        if blob is None:
            continue
        source = blob.decode("utf-8", errors="replace")
        added = {lineno for lineno, _ in lines}
        added_total += len(added)
        old = _blob(base, path)
        if old is not None and deleted.get(path):
            commentary_removed += commentary(
                old.decode("utf-8", errors="replace"), deleted[path]
            )
        for hit in violations(path, source, added):
            if hit.kind == "unparsed":
                out.append(f"{path}:1: does not parse, so its budget cannot be scored")
            else:
                out.append(
                    f"{path}:{hit.lineno}: this change adds {hit.added} lines to a "
                    f"{hit.kind}, cap {hit.cap}"
                )
        commentary_total += commentary(source, added)

    if over_share(commentary_total, added_total, commentary_removed):
        share = commentary_total / added_total
        out.append(
            f"this change is {share:.0%} comment and docstring "
            f"({commentary_total} of {added_total} added lines), cap {SHARE_CAP:.0%}"
        )
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Comment budget, over added lines.")
    parser.add_argument("--range", dest="rev_range", help="score a commit range, base..head")
    args = parser.parse_args()

    problems = findings(args.rev_range)
    if not problems:
        return 0
    print("comment_budget: refusing the commit.", file=sys.stderr)
    for line in problems:
        print(f"comment_budget: {line}", file=sys.stderr)
    print(file=sys.stderr)
    print("comment_budget: a comment says what the code cannot say about itself.", file=sys.stderr)
    print("comment_budget: if this is a record, it belongs in docs/work-inventory.md", file=sys.stderr)
    print("comment_budget: and the comment keeps one line and the Dnnn. If it is a", file=sys.stderr)
    print("comment_budget: docstring, cut it to a summary plus Args and Returns.", file=sys.stderr)
    print("comment_budget: if it genuinely has to be this long, write the reason as", file=sys.stderr)
    print("comment_budget: `# budget: <reason>` in the region. See D429.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
