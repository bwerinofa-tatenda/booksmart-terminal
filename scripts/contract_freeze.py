"""Refuse a commit that edits a frozen ## CONTRACT block in a Markdown file.

A plan opens with a ## CONTRACT block: the deliverables, the checks that decide
done and the anti-goals. Once the block carries a FROZEN line with a real
date, what done means is fixed. A commit that changes the block's words, or
removes the block, is refused unless the same commit adds a new AMENDED line
naming the Dnnn that ruled the change and leaves every earlier AMENDED line as
it was. Edits anywhere else in the file pass.

Scores staged modifications and renames of Markdown paths, or a commit range
with --range base..head. A file deleted, or deleted and re-created, is not
scored, and an AMENDED line's Dnnn is never looked up. Ruling: D564.
"""

from __future__ import annotations

import argparse
import re
import sys

# The git plumbing is check_encoding's; both scripts run from the same hook.
from check_encoding import GitFailed, blob, git_output, parse_range

HEADING = re.compile(r"## CONTRACT\s*")
END = re.compile(r"#{1,2} ")
FENCE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")
# A bullet may lead either marker: plans write their lines as lists, and a
# marker the gate cannot see would freeze nothing and say nothing.
FROZEN = re.compile(r"\s*(?:[-*+]\s+)?\*{0,2}FROZEN:\*{0,2} \d{4}-\d{2}-\d{2}")
AMENDED = re.compile(r"\s*(?:[-*+]\s+)?\*{0,2}AMENDED:\*{0,2} D\d+ +\S")
DIFF = ("--name-status", "-M", "--diff-filter=MR", "-z")

CHANGED = "changes the frozen ## CONTRACT block and adds no AMENDED line"
REMOVED = "removes the frozen ## CONTRACT block"


def contract_block(text: str) -> list[str] | None:
    """The lines of the first ## CONTRACT block outside a code fence, or None.

    The block runs to the next level-one or level-two heading, so a ###
    subsection stays inside it and a # comment in a fenced command ends nothing.
    A fence closes as CommonMark closes one: the same character, at least as
    many of it, and nothing after them.
    """
    lines = text.splitlines()
    fence = None
    start = None
    for index, line in enumerate(lines):
        marker = FENCE.match(line)
        if fence is not None:
            if marker and marker.group(1).startswith(fence) and not marker.group(2).strip():
                fence = None
        elif marker:
            fence = marker.group(1)
        elif start is None:
            if HEADING.fullmatch(line):
                start = index
        elif END.match(line):
            return lines[start:index]
    return None if start is None else lines[start:]


def frozen(block: list[str] | None) -> bool:
    return block is not None and any(FROZEN.match(line) for line in block)


def amendments(block: list[str]) -> set[str]:
    return {line.strip() for line in block if AMENDED.match(line)}


def words(block: list[str]) -> list[str]:
    """The block's words, so a rewrap or a line-ending change is not an edit."""
    return " ".join(block).split()


def verdict(head_text: str, new_text: str) -> str | None:
    """Why the new text breaks the head text's freeze, or None when it does not."""
    old = contract_block(head_text)
    if not frozen(old):
        return None
    new = contract_block(new_text)
    if new is None:
        return REMOVED
    if words(new) == words(old):
        return None
    # Amendments are appended, never edited: an edited old line is not a ruling.
    if amendments(old) <= amendments(new) and amendments(new) - amendments(old):
        return None
    return CHANGED


def changed_pairs(raw: bytes) -> list[tuple[str, str]]:
    """(old path, new path) for each row of `git diff --name-status -z`."""
    fields = raw.decode("utf-8", errors="replace").split("\0")
    pairs: list[tuple[str, str]] = []
    index = 0
    while index < len(fields) and fields[index]:
        if fields[index][0] in "RC":
            pairs.append((fields[index + 1], fields[index + 2]))
            index += 3
        else:
            pairs.append((fields[index + 1], fields[index + 1]))
            index += 2
    return pairs


def findings(rev_range: str | None = None) -> list[str]:
    """Every reason to refuse, as printable lines."""
    if rev_range:
        base, head = parse_range(rev_range)
        args = ["diff", *DIFF, base, head]
    else:
        base, head = "HEAD", ""
        args = ["diff", "--cached", *DIFF]

    out: list[str] = []
    for old_path, new_path in changed_pairs(git_output(args)):
        # The freeze lives in the old blob, and a rename's old path is the only
        # one the base revision holds.
        if not old_path.lower().endswith(".md"):
            continue
        before = blob(base, old_path)
        if before is None:
            continue
        after = blob(head, new_path) or b""
        reason = verdict(
            before.decode("utf-8", errors="replace"), after.decode("utf-8", errors="replace")
        )
        if reason:
            out.append(f"{new_path}: {reason}")
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Refuse an edit to a frozen plan contract.")
    parser.add_argument("--range", dest="rev_range", help="score a commit range, base..head")
    args = parser.parse_args()

    try:
        problems = findings(args.rev_range)
    except (ValueError, GitFailed) as exc:
        parser.error(str(exc))
    if not problems:
        return 0
    print("contract_freeze: refusing the commit.", file=sys.stderr)
    for line in problems:
        print(f"contract_freeze: {line}", file=sys.stderr)
    print(file=sys.stderr)
    print("contract_freeze: what done means was fixed when the block froze. Put", file=sys.stderr)
    print("contract_freeze: new material outside the block, or rule the change", file=sys.stderr)
    print("contract_freeze: and add `**AMENDED:** Dnnn <reason>` inside it, with", file=sys.stderr)
    print("contract_freeze: the Dnnn row in docs/work-inventory.md. See D564.", file=sys.stderr)
    print("contract_freeze: --no-verify is not the answer.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
