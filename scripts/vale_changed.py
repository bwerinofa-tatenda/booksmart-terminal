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
        print(result.stderr.strip(), file=sys.stderr)
        return result.returncode

    alerts = [line for line in result.stdout.splitlines() if line.strip()]
    kept = filter_alerts(alerts, added)
    for alert in kept:
        print(alert)
    print(
        f"vale_changed: {len(kept)} on changed lines, "
        f"{len(alerts) - len(kept)} suppressed as pre-existing, "
        f"across {len(files)} file(s)"
    )
    return 1 if kept else 0


if __name__ == "__main__":
    sys.exit(main())
