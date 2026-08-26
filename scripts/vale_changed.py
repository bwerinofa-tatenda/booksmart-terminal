"""Run Vale over the lines a change actually touched.

Usage:
    python scripts/vale_changed.py                   # working tree against HEAD
    python scripts/vale_changed.py --base HEAD~3     # a range of commits
    python scripts/vale_changed.py -- docs tasks     # scoped to some paths

The prose standard is adopted FORWARD-ONLY, and `vale <changed files>` cannot express
that: Vale lints whole files, so the first person to touch a document written before
2026-08-18 gets the whole document's history back. Measured on the adoption commit's own
file set that day: 109 errors and 66 warnings across 11 files, of which 81 were spaced em
dashes and 24 en dashes in prose nobody in the session had written. A gate that loud is a
gate that gets skipped.

So this filters Vale's output down to the lines the diff added, which is what
forward-only means in practice.

It reports the suppressed count on purpose. A silent pass and a broken filter look
identical from the outside, and the filter is the part of this that can be quietly wrong.

Only Markdown is passed to Vale, because tier D of docs/style-guide.md deliberately leaves
Python docstrings on convention with no linter yet. Widen the extension list here when
that tier opens.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

# git always emits `--- a/<path>` immediately before `+++ b/<path>`. Requiring the pair is
# what keeps an ADDED LINE of body text that itself begins "++ " from being read as a file
# header; with --unified=0 such a line renders as "+++ ..." and matches on its own.
OLD_FILE = re.compile(r"^--- ")
NEW_FILE = re.compile(r"^\+\+\+ (?:b/)?(.+)$")
HUNK = re.compile(r"^@@ -\S+ \+(\d+)(?:,(\d+))? @@")
# Non-greedy path, because Vale writes `path:line:col:Rule:message` and the message is free
# to contain colons of its own.
ALERT = re.compile(r"^(.+?):(\d+):\d+:[\w.]+:")


def added_lines(diff_text):
    """Map each path to the set of line numbers the diff adds, from `git diff -U0`."""
    added = {}
    path = None
    saw_old = False
    for line in diff_text.splitlines():
        if OLD_FILE.match(line):
            saw_old = True
            continue
        match = NEW_FILE.match(line)
        if match and saw_old:
            name = match.group(1)
            path = None if name == "/dev/null" else name
            saw_old = False
            continue
        saw_old = False
        match = HUNK.match(line)
        if match and path:
            start = int(match.group(1))
            # A hunk with no count is one line. A count of 0 is a pure deletion, and its
            # start is the line BEFORE the gap, so it must contribute nothing at all.
            count = 1 if match.group(2) is None else int(match.group(2))
            if count:
                added.setdefault(path, set()).update(range(start, start + count))
    return added


def count_lines(name):
    """Line count of a file on disk, decoded the way Read decodes it.

    utf-8 with replacement, because this repo's Markdown carries emoji and the Windows
    shell's cp1252 default raises on them rather than mis-counting.
    """
    return len(Path(name).read_text(encoding="utf-8", errors="replace").splitlines())


def untracked_added_lines(names, line_count):
    """Map each untracked Markdown path to every one of its line numbers.

    A new file is entirely new prose, so all of it is "added". `git diff` cannot say
    so, because an untracked file is in no revision and no index, which is how a
    brand-new document came to be the one thing a forward-only gate never checked.

    Non-Markdown is dropped before `line_count` is called rather than after. Vale is
    given Markdown only, so counting anything else is a read with no consumer, and the
    untracked set is precisely where a binary turns up.

    A LEGACY document being un-ignored looks identical to one written today, and git
    holds no signal that separates them, so the whole file is reported once. Read the
    alerts against the lines you wrote and commit; the next run is scoped normally.
    """
    added = {}
    for name in names:
        if not name.endswith(".md"):
            continue
        count = line_count(name)
        if count:
            added[name] = set(range(1, count + 1))
    return added


def emit(text, stream=None):
    """Print external text to a stream whose encoding may not cover it.

    Vale quotes the source line, and this repo's Markdown carries emoji by ruling, so
    an alert can hold a character cp1252 cannot encode. Every input here is decoded
    with replacement and stdout was not, which made the gate raise only when it had a
    finding to report. D432.
    """
    stream = sys.stdout if stream is None else stream
    encoding = getattr(stream, "encoding", None) or "utf-8"
    print(text.encode(encoding, "replace").decode(encoding), file=stream)


def filter_alerts(alerts, added):
    """Keep the alerts that land on an added line, and anything that is not an alert."""
    kept = []
    for alert in alerts:
        match = ALERT.match(alert)
        if not match:
            # Almost always Vale reporting a config error. Turning that into silence is
            # the one failure this gate must not have.
            kept.append(alert)
            continue
        path = match.group(1).replace("\\", "/")
        if int(match.group(2)) in added.get(path, ()):
            kept.append(alert)
    return kept


def main():
    parser = argparse.ArgumentParser(description="Vale, scoped to the lines you changed.")
    parser.add_argument("--base", default="HEAD", help="revision to diff against")
    parser.add_argument("paths", nargs="*", help="limit the diff to these paths")
    args = parser.parse_args()

    diff = subprocess.run(
        ["git", "diff", "--unified=0", "--diff-filter=d", args.base, "--", *args.paths],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=True,
    ).stdout
    added = added_lines(diff)

    # Only when comparing the working tree against HEAD. With an explicit --base the
    # question is what a RANGE OF COMMITS changed, and an untracked file is in none of
    # them. `--exclude-standard` honours .gitignore, so a file under the ignored docs/
    # tree is skipped until its `!docs/...` exception exists, which is the same moment
    # it becomes something that will be committed.
    if args.base == "HEAD":
        names = subprocess.run(
            ["git", "ls-files", "--others", "--exclude-standard", "--", *args.paths],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
        ).stdout.splitlines()
        added.update(untracked_added_lines(names, count_lines))

    files = sorted(path for path in added if path.endswith(".md"))
    if not files:
        print("vale_changed: no changed Markdown lines")
        return 0

    try:
        result = subprocess.run(
            ["vale", "--output=line", *files],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except FileNotFoundError:
        print(
            "vale_changed: `vale` is not on PATH. Install with `npm i -g @vvago/vale`, "
            "then copy vale.exe up out of node_modules; see docs/style-guide.md. Run "
            "this from PowerShell, because Git Bash does not resolve it.",
            file=sys.stderr,
        )
        return 2
    if result.returncode > 1:
        emit(result.stderr.strip(), sys.stderr)
        return result.returncode

    alerts = [line for line in result.stdout.splitlines() if line.strip()]
    kept = filter_alerts(alerts, added)
    for alert in kept:
        emit(alert)
    print(
        f"vale_changed: {len(kept)} on changed lines, "
        f"{len(alerts) - len(kept)} suppressed as pre-existing, "
        f"across {len(files)} file(s)"
    )
    return 1 if kept else 0


if __name__ == "__main__":
    sys.exit(main())
