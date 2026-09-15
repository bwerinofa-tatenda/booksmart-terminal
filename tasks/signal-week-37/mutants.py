"""Prove each check.py rule fails for its own reason, one mutation at a time."""

from __future__ import annotations

import copy
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SAMPLE = HERE / "sample-data.json"


def entry(data: dict, entry_id: str) -> dict:
    """The entry with this id, so a mutant never depends on a position."""
    for item in data["entries"]:
        if item["id"] == entry_id:
            return item
    raise SystemExit(f"mutants: {SAMPLE.name} has no entry {entry_id}")


def bad_sha(data, page):
    entry(data, "sample-floor")["commits"][0]["sha"] = "deadbeef"
    return data


def new_with_before(data, page):
    entry(data, "sample-narration")["before"] = "Something existed."
    return data


def unknown_d(data, page):
    entry(data, "sample-cash-calendar")["d_numbers"] = ["D999"]
    for decision in data["decisions"]:
        if decision["d"] == "D562":
            decision["d"] = "D999"
    return data


def decision_live(data, page):
    entry(data, "sample-cash-calendar")["status"] = "live"
    return data


def en_dash(data, page):
    item = entry(data, "sample-floor")
    item["title"] = item["title"] + " \u2013 x"
    return data


def slot_2030(data, page):
    for product in data["slots"]["products"]:
        if product["product"] != "GC":
            continue
        for row in product["rows"]:
            if row["rank"] == 10:
                row["utc"] = "20:30"
                row["local"] = "22:30"
                row["platform"] = "23:30"
    return data


def page_fetch(data, page):
    return page.replace("</style>", '</style>\n<script>fetch("x")</script>', 1)


def page_no_dark(data, page):
    return page.replace("@media (prefers-color-scheme: dark)", "")


def slot_utc_primary(data, page):
    page = page.replace(
        'h("span", { class: "slot-main" }, `${r.local} local`)',
        'h("span", { class: "slot-utc" }, `${r.utc} UTC`)', 1,
    )
    return page.replace(
        'h("span", { class: "slot-alt" }, `${r.utc} UTC \u00b7 ${r.platform} MT5`)',
        'h("span", { class: "slot-alt" }, `${r.local} local \u00b7 ${r.platform} MT5`)', 1,
    )


MUTANTS = (
    ("bad-sha", "data", bad_sha, "deadbeef is not a commit"),
    ("new-with-before", "data", new_with_before, "kind new needs before null and after set"),
    ("unknown-d", "data", unknown_d, "D999 is not in docs/work-inventory.md"),
    ("decision-live", "data", decision_live, "status live is not allowed for kind decision"),
    ("en-dash", "data", en_dash, "en dash (U+2013)"),
    ("slot-2030", "data", slot_2030, "20:30 is excluded (CME break)"),
    ("page-fetch", "page", page_fetch, "page: must not use fetch("),
    ("page-no-dark", "page", page_no_dark,
     "page: missing theme selector @media (prefers-color-scheme: dark)"),
    ("slot-utc-primary", "page", slot_utc_primary,
     "page: slot table must lead with local time"),
)


def run(command: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(
        command, capture_output=True, text=True, encoding="utf-8", timeout=25, check=False,
    )


def main() -> int:
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        built = work / "sample.html"
        build = run([sys.executable, str(HERE / "build.py"), str(SAMPLE), str(built)])
        baseline = run([sys.executable, str(HERE / "check.py"), str(SAMPLE), str(built)])
        if build.returncode != 0 or baseline.returncode != 0 or "check: ok," not in baseline.stdout:
            print("mutants: baseline failed")
            print(build.stdout + build.stderr + baseline.stdout + baseline.stderr)
            return 1
        page = built.read_text(encoding="utf-8")
        killed = 0
        for name, kind, mutate, expected in MUTANTS:
            if kind == "data":
                path = work / "m.json"
                text = json.dumps(mutate(copy.deepcopy(sample), page), ensure_ascii=False, indent=2)
                path.write_text(text + "\n", encoding="utf-8", newline="\n")
                check = run([sys.executable, str(HERE / "check.py"), str(path)])
            else:
                path = work / "m.html"
                path.write_text(mutate(copy.deepcopy(sample), page), encoding="utf-8", newline="\n")
                check = run([sys.executable, str(HERE / "check.py"), str(SAMPLE), str(path)])
            if check.returncode == 1 and expected in check.stdout:
                killed += 1
                print(f"mutants: {name}: killed")
            else:
                print(f"mutants: {name}: SURVIVED (exit {check.returncode})")
                print(check.stdout + check.stderr)
        print(f"mutants: {killed} of {len(MUTANTS)} killed")
        return 0 if killed == len(MUTANTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())