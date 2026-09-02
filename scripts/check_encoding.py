"""Refuse a commit that introduces cp1252-to-UTF-8 mojibake or a new BOM.

Why this exists: twice a tracked source file has been read as cp1252 and written
back as UTF-8, replacing every non-ASCII character with a multi-character run.
63370a2 did it to mech_dimensions.py through a PowerShell mutation harness that
used ReadAllText/WriteAllText. 1ab935cc did it to monitoring/service.py, taking
25 em dashes, 439 box-drawing rules and 3 arrows across 37 lines, three of which
are Telegram alert templates that render to a human during an incident.

Every gate in place was blind to both, which is the whole argument for a gate
rather than another rule. The damage falls in comments, docstrings and strings
that nothing asserts on, so the suite stays green, ruff stays clean, and the
existing pre-commit hook passes. This is the same reasoning that put ruff in
that hook ("the rule was not missing, it was unenforced") and that made the
prose standard a linter rather than a skill.

WHY THIS IS NOT A SIGNATURE GREP. The lesson written after the first incident
says to grep for one two-character signature. That signature occurs zero times
in the second incident, because it is the artifact of a DOUBLE round trip while
1ab935cc was a single one. A signature matches one incident's output; this
matches the transformation, so it catches every form at once.

THE TEST. A line is mojibake when all three hold: it is valid UTF-8, it
re-encodes cleanly to cp1252, and that result is also valid UTF-8 and differs.
Real text almost never satisfies all three, because a lone cp1252 byte is not a
valid UTF-8 sequence. Measured across 1,864 tracked files: 6 flagged, every one
genuine, no false positives. AGENTS.md, with 94 emoji and warning glyphs, is
clean.

PER LINE, NOT PER FILE. A single character outside cp1252, such as an emoji,
makes a whole-file re-encode raise, which would return CLEAN for a file that is
half corrupt. Both this repo's documents and its source mix the two freely.

FORWARD-ONLY, over added lines, the same principle as scripts/vale_changed.py.
Six tracked files already carry mojibake. They are not this gate's to fix, and a
whole-file check would make them uncommittable by anyone.
"""

from __future__ import annotations

import subprocess
import sys
from collections.abc import Iterator

BOM = b"\xef\xbb\xbf"


class GitFailed(RuntimeError):
    """git itself failed, so nothing downstream may read as a clean result."""


def mojibake_lines(text: str) -> list[tuple[int, str]]:
    """Return (lineno, line) for every line carrying a cp1252 round trip."""
    hits: list[tuple[int, str]] = []
    for lineno, line in enumerate(text.split("\n"), 1):
        if line.isascii():
            continue
        try:
            recovered = line.encode("cp1252").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            # Not representable in cp1252, or not valid UTF-8 once it is. Either
            # way this line cannot be the product of the round trip.
            continue
        if recovered != line:
            hits.append((lineno, line))
    return hits


def gained_bom(staged: bytes, head: bytes | None) -> bool:
    """True when the staged blob starts with a BOM and the old one did not.

    The signature is the transition. Two files under src/ and one PowerShell
    script carry a BOM legitimately, and flagging their presence would be a gate
    on files nobody touched.
    """
    return staged.startswith(BOM) and not (head or b"").startswith(BOM)


def diff_rows(diff_text: str) -> Iterator[tuple[str, str]]:
    """Yield (post-image path, raw row) for the body rows of a unified diff.

    Headers are consumed here so a caller only sees rows it can classify by
    their leading character. The path is the post-image one, so a rename is
    reported under its new name.
    """
    path: str | None = None
    previous_was_minus_header = False

    for raw in diff_text.split("\n"):
        # A "+++ " header only ever follows a "--- " header. Without that guard
        # an added line whose own content starts with "++ " parses as a header.
        if previous_was_minus_header and raw.startswith("+++ "):
            target = raw[4:].strip()
            path = None if target == "/dev/null" else target.removeprefix("b/")
            previous_was_minus_header = False
            continue
        previous_was_minus_header = raw.startswith("--- ")

        if raw.startswith(("diff --git", "--- ", "index ", "new file mode", "deleted file mode")):
            continue
        if path is None:
            continue
        yield path, raw


def added_lines_by_file(diff_text: str) -> dict[str, list[tuple[int, str]]]:
    """Map path to the (lineno, content) of each line the diff ADDS."""
    result: dict[str, list[tuple[int, str]]] = {}
    lineno = 0

    for path, raw in diff_rows(diff_text):
        if raw.startswith("@@"):
            after = raw.split("+", 1)
            if len(after) > 1:
                lineno = int(after[1].split(" ", 1)[0].split(",")[0])
            continue
        if raw.startswith("+"):
            result.setdefault(path, []).append((lineno, raw[1:]))
            lineno += 1
        elif not raw.startswith("-"):
            lineno += 1
    return result


def removed_text_by_file(diff_text: str) -> dict[str, list[str]]:
    """Map path to the TEXT of each line the diff deletes.

    It carries text rather than line numbers because the only caller is asking
    whether a line MOVED, and that is a question about content. The path is the
    post-image one, so a rename's two sides meet under the same key.
    """
    result: dict[str, list[str]] = {}
    for path, raw in diff_rows(diff_text):
        if raw.startswith("-"):
            result.setdefault(path, []).append(raw[1:])
    return result


def git_output(args: list[str]) -> bytes:
    """Stdout of a git command, or raise. Never an empty string on failure.

    Failing closed is the whole point: git prints nothing to stdout when it
    exits 128, and an empty diff parses to no findings, so a swallowed return
    code turns a hard failure into a clean gate run (D497 C1).
    """
    # quotePath would render a non-ASCII filename as an escaped, quoted string,
    # which no caller unquotes, so the path would miss every file it names.
    proc = subprocess.run(
        ["git", "-c", "core.quotePath=false", *args], capture_output=True, check=False
    )
    if proc.returncode != 0:
        detail = proc.stderr.decode("utf-8", errors="replace").strip()
        raise GitFailed(f"git {' '.join(args)} exited {proc.returncode}: {detail}")
    return proc.stdout


def blob(rev: str, path: str) -> bytes | None:
    proc = subprocess.run(
        ["git", "show", f"{rev}:{path}"], capture_output=True, check=False
    )
    return proc.stdout if proc.returncode == 0 else None


def parse_range(rev_range: str) -> tuple[str, str]:
    """Split `base..head` into its two ends, or raise.

    Raises:
        ValueError: either end is missing. A single rev diffs against the
            WORKING TREE, so the line numbers would come from the tree and the
            source they index from the rev; an empty end is read by git as
            HEAD, so `..HEAD` diffs HEAD against itself and reports clean
            whatever the tree holds (D497 C2, C3).
    """
    base, _, head = rev_range.partition("..")
    if not base or not head.strip("."):
        raise ValueError(f"--range takes base..head, not {rev_range!r}")
    return base, head.lstrip(".")


def findings() -> list[str]:
    """Every reason this commit should be refused, as printable lines."""
    out: list[str] = []

    # R is in the filter because git reports `git mv` plus an edit as a rename,
    # and ACM alone dropped the whole file, added lines included.
    diff = git_output(["diff", "--cached", "-U0", "--diff-filter=ACMR"]).decode(
        "utf-8", errors="replace"
    )
    for path, lines in sorted(added_lines_by_file(diff).items()):
        for lineno, line in lines:
            if mojibake_lines(line):
                out.append(f"{path}:{lineno}: mojibake on an added line: {line.strip()[:70]}")

    staged = git_output(["diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z"])
    for path in (p for p in staged.decode("utf-8", errors="replace").split("\0") if p):
        staged_bytes = blob("", path)
        if staged_bytes is None:
            continue
        if gained_bom(staged_bytes, blob("HEAD", path)):
            out.append(f"{path}:1: this commit adds a UTF-8 BOM the file did not have")
    return out


def main() -> int:
    try:
        problems = findings()
    except GitFailed as exc:
        print(f"check_encoding: {exc}", file=sys.stderr)
        return 2
    if not problems:
        return 0
    print("check_encoding: refusing the commit.", file=sys.stderr)
    for line in problems:
        print(f"check_encoding: {line}", file=sys.stderr)
    print(file=sys.stderr)
    print(
        "check_encoding: a file was read as cp1252 and written back as UTF-8.",
        file=sys.stderr,
    )
    print(
        "check_encoding: recover it, do not retype it. The round trip is exact:",
        file=sys.stderr,
    )
    print(
        "check_encoding:   raw = path.read_bytes()",
        file=sys.stderr,
    )
    print(
        "check_encoding:   body = raw.removeprefix(b'\\xef\\xbb\\xbf')",
        file=sys.stderr,
    )
    print(
        "check_encoding:   path.write_bytes(body.decode('utf-8').encode('cp1252'))",
        file=sys.stderr,
    )
    print(
        "check_encoding: write_bytes, never write_text, which flips line endings.",
        file=sys.stderr,
    )
    print(
        "check_encoding: then re-stage. --no-verify is not the answer.",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
