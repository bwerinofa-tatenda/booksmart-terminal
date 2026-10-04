"""Apply the news fix plan's own blocks to a worktree, one planned commit at a time.

The plan (tasks/news-marks-fix-plan-2026-10-04.md) gives every change as exact text, and its
planner ran all of it in a scratch copy. This script is how that run becomes the implementation
without a second one: it writes each step's Edit and New file blocks into the worktree, runs the
step's file-scoped tests against the counts the plan states, and commits the step under the plan's
own message. It adapts nothing. A find text that matches a different number of times, or a count
that differs from the plan's, stops the run before the commit.

    python tasks/news-marks-fix-apply.py <worktree> dry
    python tasks/news-marks-fix-apply.py <worktree> run 2.1 2.2 G 3.1 ...

A token is a step (2.1) or a mutant family (G, MM, S, M, B, F, L). A family is run after its
phase's green commit: each mutant is applied, its tests must fail, and the file is restored.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

PLAN = Path(__file__).resolve().parent / "news-marks-fix-plan-2026-10-04.md"
HEAD = re.compile(r"^\*\*(Edit|Mutant|New file|Replace all) ([A-Za-z0-9.\-]+)\*\*[^`]*`([^`]+)`")

ORDER = ["2.1", "2.2", "G", "3.1", "3.2", "MM", "3.4", "3.5", "S", "3.7", "1.1", "1.2", "M",
         "4.1", "4.2", "F", "5.1", "5.2", "B", "5.4", "5.5", "L"]
RED = {"2.1", "3.1", "3.4", "1.1", "4.1", "5.1", "5.4"}

CAL = "tests/test_economic_calendar.py"
STORE = "tests/test_news_store.py"
READERS = "tests/test_news_store_readers.py"
WP10 = "tests/test_wp10_fix_c_esnq.py"
WS = "tests/websocket/test_news_state.py"
SCHED = "tests/test_scheduler.py"
MIG = "tests/test_migration_0049.py"
STATE = "tests/test_calendar_posted_state.py"
CAPTURE = "tests/test_calendar_actual_capture.py"
MEDIUM = "tests/test_calendar_chart_medium.py"

FE_STORE = "src/store/overlaySettings.test.ts"
FE_POPOVER = "src/features/chart/OverlayPopover.test.tsx"
FE_DRAW = "src/features/chart/overlays/draw.test.ts"
FE_HYDRATE = "src/features/chart/useOverlayData.hydrate.test.tsx"
FE_ENGINE = "src/features/chart/engine/ChartEngine.test.ts"
FE_SYNC = "src/services/settingsSync.test.ts"
FE_DATA = "src/features/chart/useOverlayData.test.ts"
FE_CARD = "src/features/chart/markerCardContent.test.ts"
FE_INFO = "src/features/chart/useMarkerInfo.test.tsx"

# The counts each step states in the plan, in the plan's own words.
PY_CHECKS = {
    "2.1": [(CAL, "13 failed, 66 passed")],
    "2.2": [(CAL, "79 passed"), (STORE, "24 passed"), (READERS, "16 passed"), (WP10, "17 passed"),
            (WS, "16 passed"), (SCHED, "15 passed"), ("tests/test_telegram_formatters.py", "88 passed")],
    "3.1": [(MIG, "9 failed")],
    "3.2": [(MIG, "9 passed")],
    "3.4": [(STATE, "5 failed, 1 passed")],
    "3.5": [(STATE, "6 passed"), (CAL, "79 passed"), (WP10, "17 passed"), (SCHED, "15 passed")],
    "1.1": [(CAPTURE, "5 failed, 2 passed")],
    "1.2": [(CAPTURE, "7 passed"), (CAL, "79 passed"), (STATE, "6 passed"), (WP10, "17 passed"),
            (SCHED, "15 passed")],
    "5.1": [(MEDIUM, "5 failed, 2 passed"), (READERS, "1 failed, 15 passed"), (STORE, "24 passed")],
    "5.2": [(MEDIUM, "7 passed"), (READERS, "16 passed"), (STORE, "24 passed"), (CAL, "79 passed"),
            (WP10, "17 passed"), (WS, "16 passed"), (STATE, "6 passed"), (CAPTURE, "7 passed")],
}
FE_CHECKS = {
    "4.1": [(FE_STORE, "5 failed | 36 passed (41)"), (FE_POPOVER, "3 failed | 21 passed (24)"),
            (FE_DRAW, "3 failed | 145 passed (148)"), (FE_HYDRATE, "1 failed | 54 passed (55)")],
    "4.2": [(FE_STORE, "41 passed (41)"), (FE_POPOVER, "24 passed (24)"), (FE_DRAW, "148 passed (148)"),
            (FE_HYDRATE, "55 passed (55)"), (FE_ENGINE, "153 passed (153)"), (FE_SYNC, "29 passed (29)")],
    "5.4": [(FE_DATA, "1 failed | 23 passed (24)"), (FE_CARD, "2 failed | 90 passed (92)"),
            (FE_DRAW, "6 failed | 150 passed (156)")],
    "5.5": [(FE_DATA, "24 passed (24)"), (FE_CARD, "92 passed (92)"), (FE_DRAW, "156 passed (156)"),
            (FE_INFO, "23 passed (23)"), (FE_ENGINE, "153 passed (153)"), (FE_HYDRATE, "55 passed (55)")],
}
# Mutant family -> how many the plan lists, and the test files that must catch them.
FAMILIES = {
    "G": (6, "py", [CAL]),
    "MM": (7, "py", [MIG]),
    "S": (6, "py", [STATE]),
    "M": (8, "py", [CAPTURE]),
    "B": (9, "py", [MEDIUM, READERS]),
    "F": (11, "fe", [FE_STORE, FE_POPOVER, FE_DRAW, FE_HYDRATE]),
    "L": (15, "fe", [FE_DATA, FE_CARD, FE_DRAW]),
}


def lf(raw: bytes) -> str:
    return raw.decode("utf-8").replace("\r\n", "\n")


def parse_plan() -> list[dict]:
    lines = lf(PLAN.read_bytes()).split("\n")
    blocks: list[dict] = []
    i = 0
    while i < len(lines):
        m = HEAD.match(lines[i])
        if not m:
            i += 1
            continue
        kind, ident, path = m.groups()
        count = 1
        if kind == "Replace all":
            count = int(re.search(r"(\d+) occurrences", lines[i]).group(1))
            kind = "Edit"
        want = 1 if kind == "New file" else 2
        bodies: list[str] = []
        i += 1
        while len(bodies) < want and i < len(lines):
            if HEAD.match(lines[i]):
                raise SystemExit(f"{kind} {ident}: next block began before {want} fences closed")
            if lines[i].startswith("```"):
                j = i + 1
                while not lines[j].startswith("```"):
                    j += 1
                bodies.append("\n".join(lines[i + 1 : j]))
                i = j + 1
            else:
                i += 1
        blocks.append({"kind": kind, "id": ident, "path": path, "bodies": bodies, "count": count})
    return blocks


def commit_messages() -> dict[str, str]:
    lines = lf(PLAN.read_bytes()).split("\n")
    found: dict[str, str] = {}
    step = ""
    i = 0
    while i < len(lines):
        m = re.match(r"^#### (\d+\.\d+) ", lines[i])
        if m:
            step = m.group(1)
        if re.match(r"^Commit .*with this message:$", lines[i]):
            j = i + 1
            while not lines[j].startswith("```text"):
                j += 1
            k = j + 1
            while not lines[k].startswith("```"):
                k += 1
            if step in found:
                raise SystemExit(f"two commit messages under step {step}")
            found[step] = "\n".join(lines[j + 1 : k]) + "\n"
            i = k
        i += 1
    return found


WT = Path(sys.argv[1]).resolve()
MODE = sys.argv[2]
BLOCKS = parse_plan()
MESSAGES = commit_messages()
OVERLAY: dict[str, tuple[str, bool]] = {}


def sh(cmd, cwd: Path, env: dict | None = None, shell: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd), env=env, shell=shell, capture_output=True,
                          encoding="utf-8", errors="replace", timeout=600)


def git(*args: str) -> str:
    run = sh(["git", *args], WT)
    if run.returncode:
        raise SystemExit(f"git {' '.join(args)} exited {run.returncode}:\n{run.stdout}\n{run.stderr}")
    return run.stdout


def load(rel: str) -> tuple[str, bool]:
    """The file's text with LF endings, and whether the working copy uses CRLF."""
    if MODE == "dry" and rel in OVERLAY:
        return OVERLAY[rel]
    raw = (WT / rel).read_bytes()
    return lf(raw), b"\r\n" in raw


def store(rel: str, text: str, crlf: bool) -> None:
    if MODE == "dry":
        OVERLAY[rel] = (text, crlf)
        return
    path = WT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((text.replace("\n", "\r\n") if crlf else text).encode("utf-8"))


def replace(text: str, block: dict) -> str:
    old, new = block["bodies"]
    n = text.count(old)
    if n != block["count"]:
        raise SystemExit(f"{block['kind']} {block['id']}: find text matches {n} times in "
                         f"{block['path']}, the plan says {block['count']}")
    return text.replace(old, new)


def write_step(step: str) -> list[str]:
    edits = [b for b in BLOCKS if b["kind"] == "Edit" and b["id"].startswith(step + "-")]
    news = [b for b in BLOCKS if b["kind"] == "New file"
            and (b["id"] == step or b["id"].startswith(step + "-"))]
    if not edits and not news:
        raise SystemExit(f"step {step}: the plan holds no block for it")
    paths: list[str] = []
    for b in news:
        if MODE != "dry" and (WT / b["path"]).exists():
            raise SystemExit(f"New file {b['id']}: {b['path']} already exists")
        store(b["path"], b["bodies"][0] + "\n", False)
        paths.append(b["path"])
    for rel in dict.fromkeys(b["path"] for b in edits):
        text, crlf = load(rel)
        for b in edits:
            if b["path"] == rel:
                text = replace(text, b)
        store(rel, text, crlf)
        paths.append(rel)
    print(f"{step}: {len(edits)} edits, {len(news)} new files, in {len(paths)} files")
    for rel in paths:
        print(f"    {rel}")
    return paths


def pytest(rel: str) -> tuple[str, list[str], Counter]:
    env = dict(os.environ)
    env["PYTHONPATH"] = str(WT / "src")
    run = sh([sys.executable, "-m", "pytest", rel, "-q", "-rf", "-p", "no:cacheprovider"], WT, env)
    out = run.stdout
    tails = re.findall(r"^.*\b\d+ (?:passed|failed|errors?)\b.*$", out, flags=re.M)
    tail = tails[-1].strip() if tails else (out[-600:] + run.stderr[-600:])
    names = re.findall(r"^FAILED \S*?::(\S+)", out, flags=re.M)
    reasons = Counter(re.findall(r"^FAILED \S+ - (\w+)", out, flags=re.M))
    return tail, names, reasons


def vitest(rel: str) -> tuple[str, list[str], Counter]:
    env = dict(os.environ)
    env["NO_COLOR"] = "1"
    env["FORCE_COLOR"] = "0"
    run = sh(f"npx vitest run {rel}", WT / "frontend", env, shell=True)
    out = run.stdout + "\n" + run.stderr
    tails = re.findall(r"^\s*Tests\s+(.*)$", out, flags=re.M)
    tail = tails[-1].strip() if tails else out[-1200:]
    names = list(dict.fromkeys(m.strip() for m in re.findall(r"^\s*(?:FAIL|×)\s+(.*)$", out, flags=re.M)))
    return tail, names, Counter()


def py_ok(tail: str, want: str) -> bool:
    return re.match(re.escape(want) + r"(, \d+ warnings?)? in ", tail) is not None


def check_step(step: str) -> None:
    for rel, want in PY_CHECKS.get(step, []):
        tail, names, reasons = pytest(rel)
        ok = py_ok(tail, want)
        print(f"    {'ok ' if ok else 'BAD'} {rel}: {tail}" + (f"  {dict(reasons)}" if reasons else ""))
        for name in names:
            print(f"        {name}")
        if not ok:
            raise SystemExit(f"step {step}: {rel} should end `{want}`")
    for rel, want in FE_CHECKS.get(step, []):
        tail, names, _ = vitest(rel)
        ok = tail == want
        print(f"    {'ok ' if ok else 'BAD'} {rel}: {tail}")
        for name in names:
            print(f"        {name}")
        if not ok:
            raise SystemExit(f"step {step}: {rel} should end `{want}`")


def is_test(rel: str) -> bool:
    return rel.startswith("tests/") or ".test." in rel


def commit(step: str, paths: list[str]) -> None:
    if step in RED and not all(is_test(p) for p in paths):
        raise SystemExit(f"step {step} is red and names a file that is not a test: {paths}")
    message = MESSAGES.get(step)
    if message is None:
        raise SystemExit(f"step {step}: the plan gives no commit message")
    with tempfile.NamedTemporaryFile("wb", suffix=".txt", delete=False) as handle:
        handle.write(message.encode("utf-8"))
    git("add", "--", *paths)
    git("commit", "--only", "-F", handle.name, "--", *paths)
    os.unlink(handle.name)
    left = git("status", "--porcelain").strip()
    if left:
        raise SystemExit(f"step {step}: the worktree is not clean after the commit:\n{left}")
    print(f"    committed {git('log', '-1', '--format=%h %s').strip()}")


def family(name: str) -> None:
    total, kind, tests = FAMILIES[name]
    mine = [b for b in BLOCKS if b["kind"] == "Mutant" and re.fullmatch(name + r"\d+", b["id"])]
    if len(mine) != total:
        raise SystemExit(f"family {name}: the plan holds {len(mine)} mutants, expected {total}")
    for b in mine:
        rel = b["path"]
        text, crlf = load(rel)
        mutated = replace(text, b)
        if MODE == "dry":
            continue
        store(rel, mutated, crlf)
        try:
            killed: list[str] = []
            summary: list[str] = []
            for test in tests:
                tail, names, _ = pytest(test) if kind == "py" else vitest(test)
                killed += names
                summary.append(tail)
        finally:
            git("checkout", "--", rel)
        if git("status", "--porcelain").strip():
            raise SystemExit(f"mutant {b['id']}: {rel} was not restored")
        print(f"    {b['id']} {'killed' if killed else 'SURVIVED'}: {' ; '.join(summary)}")
        for test_name in killed:
            print(f"        {test_name}")
        if not killed:
            raise SystemExit(f"mutant {b['id']} survived")
    if MODE == "dry":
        print(f"{name}: {total} mutants, each find text matches once")


def main() -> None:
    kinds = Counter(b["kind"] for b in BLOCKS)
    print(f"plan blocks: {len(BLOCKS)} {dict(kinds)}; commit messages: {len(MESSAGES)}")
    branch = git("rev-parse", "--abbrev-ref", "HEAD").strip()
    if branch == "main" or WT == PLAN.parent.parent:
        raise SystemExit("refusing to write into the main tree or the main branch")
    tokens = ORDER if MODE == "dry" else sys.argv[3:]
    if MODE not in ("dry", "run"):
        raise SystemExit(f"unknown mode {MODE}")
    if MODE == "run" and git("status", "--porcelain").strip():
        raise SystemExit("the worktree has uncommitted changes")
    print(f"worktree {WT} on {branch} at {git('rev-parse', '--short', 'HEAD').strip()}")
    for token in tokens:
        if token in FAMILIES:
            family(token)
            continue
        paths = write_step(token)
        if MODE == "dry":
            if token in RED and not all(is_test(p) for p in paths):
                raise SystemExit(f"step {token} is red and names a file that is not a test")
            continue
        check_step(token)
        commit(token, paths)


main()
