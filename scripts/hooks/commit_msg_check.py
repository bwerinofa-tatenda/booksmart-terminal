"""Check one commit message against the rules adopted on 2026-08-12.

Why this exists: the operator's read of the history on 2026-08-12 was that the
messages are terminal summary lines pasted into git unchanged, and the numbers
agreed. 91 of the last 100 subjects ran past 50 characters and 26 past 72, the
width GitHub truncates at, almost always because a comma-joined second clause
was doing the explaining the body should have done. The standard is now Chris
Beams' seven rules, https://cbea.ms/git-commit/, with one deviation recorded in
tasks/lessons.md: rule 3, capitalize the subject, is superseded by the
conventional-commit prefix every recent commit already carries.

What is NOT checked, deliberately: the imperative mood of rule 5, and whether
the body says what and why rather than how. Both need judgement, and a
heuristic that fires on the wrong message teaches the author to reach for
--no-verify, which costs more than it catches.

Install (once per clone, the hook directory is tracked so nothing is copied):

    git config core.hooksPath scripts/hooks
"""

from __future__ import annotations

import codecs
import re
import sys

SUBJECT_MAX = 72  # where GitHub truncates
SUMMARY_MAX = 50  # rule 2, measured after the conventional-commit prefix
BODY_MAX = 72  # rule 6

SCISSORS = "# ------------------------ >8 ------------------------"
PREFIX = re.compile(r"^(?P<type>[a-z][a-z0-9-]*)(?:\((?P<scope>[^)]+)\))?!?: (?P<summary>.+)$")
EXEMPT = ("Merge ", "Revert ", "Reapply ", "fixup!", "squash!", "amend!")
EM_DASHES = "\u2014\u2015"  # U+2014, U+2015
ATTRIBUTION = ("co-authored-by: claude", "generated with claude", "co-authored-by: anthropic")


def _strip(message: str) -> list[str]:
    """Drop git's own comment lines and the `commit -v` diff below the scissors."""
    lines = message.splitlines()
    if SCISSORS in lines:
        lines = lines[: lines.index(SCISSORS)]
    lines = [line for line in lines if not line.startswith("#")]
    while lines and not lines[-1].strip():
        lines.pop()
    return lines


def _uncoded(lines: list[str]) -> str:
    """The prose only: fenced blocks and inline code spans removed.

    The spans are stripped from the joined text rather than line by line,
    because a wrapped body routinely breaks one across a line end. c5dd409
    carries `git grep -n "for_gold" -- src/ ...` split exactly that way, and
    reading it a line at a time reports the flag as a prose double hyphen.
    """
    kept, fenced = [], False
    for line in lines:
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if not fenced:
            kept.append(line)
    return re.sub(r"`[^`]*`", "", "\n".join(kept))


def _is_ordinary_word(word: str) -> bool:
    """True for `Record`, false for `U5`, `SVI`, `GCZ6`, `AGENTS.md`.

    The lowercase rule is about an English word that got sentence-cased out of
    habit. Subjects here open on a task id or a symbol often enough that
    testing the first character alone refuses correct messages.
    """
    return bool(word) and word[0].isupper() and word[1:].islower()


def _too_wide(lines: list[str]) -> list[int]:
    """Body line numbers (1-based, within the body) that exceed the wrap width.

    A line carrying a URL longer than the wrap width cannot be wrapped at all,
    so it is allowed. Fenced blocks are transcripts and are left alone.
    """
    wide, fenced = [], False
    for number, line in enumerate(lines, start=1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if fenced or len(line) <= BODY_MAX:
            continue
        indent = len(line) - len(line.lstrip())
        if any("://" in token and indent + len(token) > BODY_MAX for token in line.split()):
            continue
        wide.append(number)
    return wide


def check(message: str) -> list[str]:
    """Return one string per rule the message breaks. Empty means it passes."""
    lines = _strip(message)
    if not lines or not lines[0].strip():
        return ["the message is empty"]

    subject, body = lines[0], lines[2:]
    if subject.startswith(EXEMPT):
        return []

    problems = []
    if len(lines) > 1 and lines[1].strip():
        problems.append("rule 1: put a blank line between the subject and the body")
    if len(subject) > SUBJECT_MAX:
        problems.append(f"rule 2: the subject is {len(subject)} characters, the ceiling is 72")

    match = PREFIX.match(subject)
    if not match:
        problems.append("rule 3 (local form): the subject needs a `type(scope): ` prefix")
    else:
        summary = match["summary"]
        if len(summary) > SUMMARY_MAX:
            problems.append(
                f"rule 2: the summary after the prefix is {len(summary)} characters, "
                "the budget is 50"
            )
        if _is_ordinary_word(summary.split()[0]):
            problems.append("rule 3 (local form): the summary after the prefix stays lowercase")
    if subject.rstrip().endswith("."):
        problems.append("rule 4: no period at the end of the subject")

    wide = _too_wide(body)
    if wide:
        problems.append(f"rule 6: wrap the body at 72; body line(s) {wide} run past it")

    prose = _uncoded(lines)
    if any(dash in prose for dash in EM_DASHES):
        problems.append("no em dash, ever: rewrite the sentence or use a semicolon")
    if re.search(r"\s--\s", prose):
        problems.append("no double hyphen standing in for an em dash")
    lowered = "\n".join(lines).lower()
    if any(marker in lowered for marker in ATTRIBUTION):
        problems.append("no AI attribution footer")

    return problems


def _strip_bom(path: str) -> None:
    """Remove a leading UTF-8 BOM from the message file, in place, on bytes."""
    with open(path, "rb") as handle:
        raw = handle.read()
    if not raw.startswith(codecs.BOM_UTF8):
        return
    with open(path, "wb") as handle:
        handle.write(raw[len(codecs.BOM_UTF8) :])


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("commit-msg: no message file given", file=sys.stderr)
        return 1
    # PowerShell 5.1's `Set-Content -Encoding utf8` and `Out-File -Encoding utf8`
    # both write a BOM, so a message composed the documented way on this host
    # arrives with EF BB BF in front of the prefix. Strip it from the file.
    #
    # Decoding it away is not enough, and that was D385's defect: the codec below
    # governs only what this hook READS, while git stores the file's raw bytes, so
    # a tolerated BOM still lands at the head of the subject in the object store
    # where it defeats any `^type\(scope\):` grep over the history. 70db73de
    # reached origin/main that way. A commit-msg hook may rewrite the message file
    # and git reads the rewritten version back, which is how `Signed-off-by` is
    # added, so the repair belongs here rather than in an error message: refusing
    # the commit would put friction on a line that is otherwise correct.
    #
    # On bytes, not by decoding and re-encoding, because a text-mode rewrite on
    # this host translates every line ending. utf-8-sig stays as well, since it
    # costs nothing and keeps the read correct if this strip is ever removed.
    _strip_bom(argv[1])
    with open(argv[1], encoding="utf-8-sig") as handle:
        problems = check(handle.read())
    if not problems:
        return 0
    print("commit-msg: this message does not meet the standard.", file=sys.stderr)
    for problem in problems:
        print(f"commit-msg:   {problem}", file=sys.stderr)
    print("commit-msg:", file=sys.stderr)
    print("commit-msg: https://cbea.ms/git-commit/ and tasks/lessons.md 2026-08-12.", file=sys.stderr)
    print("commit-msg: a comma or an `and` in the subject usually means two", file=sys.stderr)
    print("commit-msg: commits, so split it rather than compress the line.", file=sys.stderr)
    print("commit-msg: --no-verify is not the answer.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
