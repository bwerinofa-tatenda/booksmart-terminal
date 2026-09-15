"""Check data.json and the built page against the rules in section 6.3 of the plan."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
INVENTORY = REPO / "docs" / "work-inventory.md"

TOP_KEYS = ("meta", "deploys", "entries", "decisions", "out_of_scope", "slots", "risk")
AREAS = ("signals", "briefs", "episodes")
KINDS = ("new", "changed", "fixed", "decision", "finding")
STATUSES = ("live", "flag_off", "not_deployed", "host_tool", "deferred", "open", "ruled", "recorded")
CODE_KINDS = ("new", "changed", "fixed")
STATUS_FOR_KIND = {
    "new": ("live", "flag_off", "not_deployed", "host_tool"),
    "changed": ("live", "flag_off", "not_deployed", "host_tool"),
    "fixed": ("live", "flag_off", "not_deployed", "host_tool"),
    "decision": ("deferred", "open", "ruled"),
    "finding": ("recorded", "open"),
}
WORDS_MAX = {"summary": 40, "before": 70, "after": 70, "decision": 50, "why": 90}
TITLE_MAX = 90
GIST_MAX = 30
REASON_MAX = 40
ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
D_RE = re.compile(r"^D\d{3}$")
STAMP_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SLOT_RE = re.compile(r"^\d{2}:(?:00|30)$")
CLOCK_RE = re.compile(r"^\d{2}:\d{2}$")
THEME_SELECTORS = (
    "@media (prefers-color-scheme: dark)",
    ':root:not([data-theme="light"])',
    ':root[data-theme="dark"]',
)
PAGE_IDS = (
    "masthead", "changes", "strip", "filters", "areas", "empty", "decisions", "left-out",
    "slots", "products", "risk", "steps", "calc-product", "calc-slot", "calc-stop",
    "calc-equity", "calc-headroom", "calc-out", "colophon", "week-data",
)
BANNED_TAGS = ("<!doctype", "<html", "<head", "<body")
BANNED_CALLS = (
    "fetch(", "XMLHttpRequest", "innerHTML", "outerHTML", "insertAdjacentHTML",
    "document.write", "localStorage", "sessionStorage",
)
FONT_HOSTS = ("https://fonts.googleapis.com", "https://fonts.gstatic.com")
NUMBER = (int, float)
SLOT_MAIN_LINE = 'h("span", { class: "slot-main" }, `${r.local} local`)'


def git_commits(shas: set[str]) -> dict[str, tuple[str, str]]:
    """Map each sha that names a commit to (date %cs, subject %s)."""
    if not shas:
        return {}
    ordered = sorted(shas)
    batch = subprocess.run(
        ["git", "cat-file", "--batch-check"], cwd=REPO, capture_output=True, text=True,
        input="".join(f"{sha}^{{commit}}\n" for sha in ordered), encoding="utf-8", check=True,
    )
    full = {}
    for sha, line in zip(ordered, batch.stdout.splitlines(), strict=True):
        parts = line.split()
        if len(parts) == 3 and parts[1] == "commit":
            full[sha] = parts[0]
    if not full:
        return {}
    log = subprocess.run(
        ["git", "log", "--no-walk=unsorted", "--format=%H%x09%cs%x09%s", *full.values()],
        cwd=REPO, capture_output=True, text=True, encoding="utf-8", check=True,
    )
    by_full = {}
    for line in log.stdout.splitlines():
        long_sha, date, subject = line.split("\t", 2)
        by_full[long_sha] = (date, subject)
    return {sha: by_full[long_sha] for sha, long_sha in full.items()}


def inventory_ids() -> set[str]:
    text = INVENTORY.read_text(encoding="utf-8")
    return set(re.findall(r"^\| \*\*(D\d{3,})\*\* \|", text, flags=re.MULTILINE))


def words(text: str) -> int:
    return len(text.split())


def _strings_at(node, path=""):
    """Yield (path, text) for every string in the data, so the dash rules see all of them."""
    if isinstance(node, str):
        yield path, node
    elif isinstance(node, dict):
        for key, value in node.items():
            yield from _strings_at(value, f"{path}.{key}" if path else str(key))
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from _strings_at(value, f"{path}[{index}]")


def _missing(where: str, field: str) -> str:
    return f"{where}: missing or wrong type: {field}"


def _filled(value) -> bool:
    return isinstance(value, str) and value != ""


def _number(value) -> bool:
    return isinstance(value, NUMBER) and not isinstance(value, bool)


def check_meta(meta, commits: dict, problems: list[str]) -> None:
    if not isinstance(meta, dict):
        problems.append(_missing("meta", "meta"))
        return
    for field in (
        "title", "dateline", "window_start_utc", "window_end_utc",
        "built_at_commit", "generated_utc", "scope_note", "changes_lede",
    ):
        if not _filled(meta.get(field)):
            problems.append(_missing("meta", field))
    for field in ("window_start_utc", "window_end_utc", "generated_utc"):
        value = meta.get(field)
        if _filled(value) and not STAMP_RE.match(value):
            problems.append(f"meta {field}: must be YYYY-MM-DDTHH:MM:SSZ")
    start, end = meta.get("window_start_utc"), meta.get("window_end_utc")
    if _filled(start) and _filled(end) and STAMP_RE.match(start) and STAMP_RE.match(end):
        if start >= end:
            problems.append("meta window_start_utc: must be before window_end_utc")
    commit = meta.get("built_at_commit")
    if _filled(commit) and commit not in commits:
        problems.append(f"meta built_at_commit: {commit} is not a commit")


def check_deploys(deploys, meta: dict, commits: dict, problems: list[str]) -> None:
    if not isinstance(deploys, list) or not deploys:
        problems.append(_missing("deploys", "deploys"))
        return
    start = str(meta.get("window_start_utc") or "")
    end = str(meta.get("window_end_utc") or "")
    for index, deploy in enumerate(deploys):
        where = f"deploys[{index}]"
        if not isinstance(deploy, dict):
            problems.append(_missing(where, "deploy"))
            continue
        utc = deploy.get("utc")
        if not _filled(utc) or not STAMP_RE.match(utc):
            problems.append(_missing(where, "utc"))
        elif start and end and not start <= utc <= end:
            problems.append(f"{where}: utc {utc} is outside the window")
        commit = deploy.get("commit")
        if not _filled(commit):
            problems.append(_missing(where, "commit"))
        elif commit not in commits:
            problems.append(f"{where}: {commit} is not a commit")
        if not _filled(deploy.get("label")):
            problems.append(_missing(where, "label"))


def check_entry(index, entry, commits: dict, ids: set[str], problems: list[str]) -> dict | None:
    """Check one entry. Returns it when its id is usable, else None."""
    where = f"entries[{index}]"
    if not isinstance(entry, dict):
        problems.append(_missing(where, "entry"))
        return None
    entry_id = entry.get("id")
    if not _filled(entry_id):
        problems.append(_missing(where, "id"))
        return None
    where = f"{where} {entry_id}"
    if not ID_RE.match(entry_id) or len(entry_id) > 60:
        problems.append(f"{where}: id must be hyphenated lowercase, at most 60 characters")

    area = entry.get("area")
    if area not in AREAS:
        problems.append(_missing(where, "area"))
    touches = entry.get("touches")
    if not isinstance(touches, list) or not touches:
        problems.append(_missing(where, "touches"))
    elif any(item not in AREAS for item in touches):
        problems.append(_missing(where, "touches"))
    elif len(set(touches)) != len(touches) or area not in touches:
        problems.append(f"{where}: touches must list each area once and include area")

    kind = entry.get("kind")
    if kind not in KINDS:
        problems.append(_missing(where, "kind"))
        kind = None
    status = entry.get("status")
    if status not in STATUSES:
        problems.append(_missing(where, "status"))
    elif kind is not None and status not in STATUS_FOR_KIND[kind]:
        problems.append(f"{where}: status {status} is not allowed for kind {kind}")

    title = entry.get("title")
    if not _filled(title):
        problems.append(_missing(where, "title"))
    elif len(title) > TITLE_MAX:
        problems.append(f"{where} title: title has {len(title)} characters, limit {TITLE_MAX}")

    for field in ("summary", "why"):
        value = entry.get(field)
        if not _filled(value):
            problems.append(_missing(where, field))
        elif words(value) > WORDS_MAX[field]:
            problems.append(
                f"{where} {field}: {field} has {words(value)} words, limit {WORDS_MAX[field]}"
            )

    before, after = entry.get("before"), entry.get("after")
    for field, value in (("before", before), ("after", after), ("decision", entry.get("decision"))):
        if value is None:
            continue
        if not isinstance(value, str):
            problems.append(_missing(where, field))
        elif words(value) > WORDS_MAX[field]:
            problems.append(
                f"{where} {field}: {field} has {words(value)} words, limit {WORDS_MAX[field]}"
            )

    if kind == "new" and (before is not None or after is None):
        problems.append(f"{where}: kind new needs before null and after set")
    elif kind in ("changed", "fixed") and (before is None or after is None):
        problems.append(f"{where}: kind {kind} needs before and after set")
    elif kind in ("decision", "finding") and (before is None) != (after is None):
        problems.append(f"{where}: kind {kind} needs before and after both null or both set")

    listed = entry.get("commits")
    if not isinstance(listed, list):
        problems.append(_missing(where, "commits"))
        listed = []
    for position, commit in enumerate(listed):
        cwhere = f"{where} commits[{position}]"
        sha = commit.get("sha") if isinstance(commit, dict) else None
        if not _filled(sha):
            problems.append(_missing(cwhere, "sha"))
            continue
        if sha not in commits:
            problems.append(f"{cwhere}: {sha} is not a commit")
            continue
        date, subject = commits[sha]
        if commit.get("date") != date:
            problems.append(f"{cwhere}: date {commit.get('date')} but git says {date}")
        if commit.get("subject") != subject:
            problems.append(f"{cwhere}: subject differs from git: {subject}")
    if kind in CODE_KINDS and not listed:
        problems.append(f"{where}: kind {kind} needs at least one commit")

    d_numbers = entry.get("d_numbers")
    if not isinstance(d_numbers, list):
        problems.append(_missing(where, "d_numbers"))
        d_numbers = []
    for d_number in d_numbers:
        if not _filled(d_number) or not D_RE.match(d_number):
            problems.append(_missing(where, "d_numbers"))
        elif d_number not in ids:
            problems.append(f"{where}: {d_number} is not in docs/work-inventory.md")
    if kind == "decision" and not d_numbers:
        problems.append(f"{where}: kind decision needs at least one D number")

    evidence = entry.get("evidence")
    if not isinstance(evidence, list):
        problems.append(_missing(where, "evidence"))
    elif any(not _filled(item) for item in evidence):
        problems.append(_missing(where, "evidence"))

    first_date = entry.get("first_date")
    if not _filled(first_date) or not DATE_RE.match(first_date):
        problems.append(_missing(where, "first_date"))
    return entry


def check_decision(index, decision, entries_by_id: dict, ids: set[str], end_date: str,
                   problems: list[str]) -> tuple[str, list] | None:
    """Check one decision. Returns (d, entry_ids) when both are usable, else None."""
    where = f"decisions[{index}]"
    if not isinstance(decision, dict):
        problems.append(_missing(where, "decision"))
        return None
    d_number = decision.get("d")
    if not _filled(d_number) or not D_RE.match(d_number):
        problems.append(_missing(where, "d"))
        return None
    where = f"{where} {d_number}"
    if d_number not in ids:
        problems.append(f"{where}: {d_number} is not in docs/work-inventory.md")
    date = decision.get("date")
    if not _filled(date) or not DATE_RE.match(date):
        problems.append(_missing(where, "date"))
    elif end_date and date > end_date:
        problems.append(f"{where}: date {date} is after the window end")
    gist = decision.get("gist")
    if not _filled(gist):
        problems.append(_missing(where, "gist"))
    elif words(gist) > GIST_MAX:
        problems.append(f"{where} gist: gist has {words(gist)} words, limit {GIST_MAX}")
    entry_ids = decision.get("entry_ids")
    if not isinstance(entry_ids, list) or not entry_ids:
        problems.append(_missing(where, "entry_ids"))
        return d_number, []
    for entry_id in entry_ids:
        entry = entries_by_id.get(entry_id) if isinstance(entry_id, str) else None
        if entry is None:
            problems.append(_missing(where, "entry_ids"))
        elif d_number not in (entry.get("d_numbers") or []):
            problems.append(f"{where}: entry {entry_id} does not cite {d_number}")
    return d_number, entry_ids


def check_out_of_scope(items, ids: set[str], used: set[str], problems: list[str]) -> None:
    if not isinstance(items, list) or not items:
        problems.append(_missing("out_of_scope", "out_of_scope"))
        return
    for index, item in enumerate(items):
        where = f"out_of_scope[{index}]"
        if not isinstance(item, dict):
            problems.append(_missing(where, "item"))
            continue
        if not _filled(item.get("topic")):
            problems.append(_missing(where, "topic"))
        reason = item.get("reason")
        if not _filled(reason):
            problems.append(_missing(where, "reason"))
        elif words(reason) > REASON_MAX:
            problems.append(f"{where} reason: reason has {words(reason)} words, limit {REASON_MAX}")
        d_numbers = item.get("d_numbers")
        if not isinstance(d_numbers, list):
            problems.append(_missing(where, "d_numbers"))
            continue
        for d_number in d_numbers:
            if not _filled(d_number) or not D_RE.match(d_number):
                problems.append(_missing(where, "d_numbers"))
            elif d_number not in ids:
                problems.append(f"{where}: {d_number} is not in docs/work-inventory.md")
            elif d_number in used:
                problems.append(f"{where}: {d_number} also appears in an entry or decision")


def check_slots(slots, problems: list[str]) -> None:
    if not isinstance(slots, dict):
        problems.append(_missing("slots", "slots"))
        return
    for field in ("lede", "method", "window"):
        if not _filled(slots.get(field)):
            problems.append(_missing("slots", field))
    source = slots.get("source")
    if not isinstance(source, dict) or not _filled(source.get("text")):
        problems.append(_missing("slots", "source"))
    else:
        url = source.get("url")
        if not _filled(url) or not url.startswith("https://"):
            problems.append("slots source: url must start with https://")
    caveats = slots.get("caveats")
    if not isinstance(caveats, list) or not caveats:
        problems.append(_missing("slots", "caveats"))
    elif any(not _filled(caveat) for caveat in caveats):
        problems.append(_missing("slots", "caveats"))
    products = slots.get("products")
    order = [item.get("product") if isinstance(item, dict) else None
             for item in products] if isinstance(products, list) else []
    if order != ["GC", "ES", "NQ"]:
        problems.append("slots products: must be exactly GC, ES, NQ in that order")
        return
    for position, product in enumerate(products):
        if not _filled(product.get("name")):
            problems.append(_missing(f"slots.products[{position}]", "name"))
        rows = product.get("rows")
        if not isinstance(rows, list) or len(rows) != 15:
            problems.append(f"slots.products[{position}]: rows must be exactly fifteen")
            continue
        previous = None
        for offset, row in enumerate(rows):
            where = f"slots.products[{position}] rows[{offset}]"
            if not isinstance(row, dict):
                problems.append(_missing(where, "row"))
                continue
            if row.get("rank") != offset + 1:
                problems.append(f"{where}: rank must be {offset + 1}")
            utc = row.get("utc")
            if not _filled(utc) or not SLOT_RE.match(utc):
                problems.append(_missing(where, "utc"))
            elif utc == "20:30":
                problems.append(f"{where}: 20:30 is excluded (CME break)")
            if _filled(utc) and CLOCK_RE.match(utc):
                hour, minute = (int(part) for part in utc.split(":"))
                if row.get("local") != f"{(hour + 2) % 24:02d}:{minute:02d}":
                    problems.append(f"{where}: local must be utc+2 and platform utc+3")
                elif row.get("platform") != f"{(hour + 3) % 24:02d}:{minute:02d}":
                    problems.append(f"{where}: local must be utc+2 and platform utc+3")
            move = row.get("median_move_pts")
            if not _number(move) or move <= 0:
                problems.append(_missing(where, "median_move_pts"))
            elif previous is not None and move > previous:
                problems.append(f"{where}: median_move_pts rises from the previous row")
            if _number(move):
                previous = move
            if not _number(row.get("multiple")) or row.get("multiple") <= 0:
                problems.append(_missing(where, "multiple"))
            hit = row.get("hit_25bp_pct")
            if not isinstance(hit, int) or isinstance(hit, bool) or not 0 <= hit <= 100:
                problems.append(_missing(where, "hit_25bp_pct"))


def check_risk(risk, slots, problems: list[str]) -> None:
    if not isinstance(risk, dict):
        problems.append(_missing("risk", "risk"))
        return
    if not _filled(risk.get("intro")):
        problems.append(_missing("risk", "intro"))
    steps = risk.get("steps")
    if not isinstance(steps, list) or len(steps) != 3:
        problems.append("risk steps: must be exactly three")
    else:
        for position, step in enumerate(steps, start=1):
            where = f"risk.steps[{position - 1}]"
            if not isinstance(step, dict):
                problems.append(_missing(where, "step"))
                continue
            if step.get("n") != position:
                problems.append(f"{where}: n must be {position}")
            for field in ("name", "rule", "why"):
                if not _filled(step.get(field)):
                    problems.append(_missing(where, field))
            for field in ("formula", "example"):
                value = step.get(field)
                if value is not None and not isinstance(value, str):
                    problems.append(_missing(where, field))
    limits = risk.get("limits")
    if not isinstance(limits, list) or not limits:
        problems.append(_missing("risk", "limits"))
    elif any(not _filled(limit) for limit in limits):
        problems.append(_missing("risk", "limits"))
    sources = risk.get("sources")
    if not isinstance(sources, list) or not sources:
        problems.append(_missing("risk", "sources"))
    else:
        for source in sources:
            if not isinstance(source, dict) or not _filled(source.get("text")):
                problems.append(_missing("risk", "sources"))
                continue
            url = source.get("url")
            if url is not None and (not _filled(url) or not url.startswith("https://")):
                problems.append("risk sources: url must be null or start with https://")
    defaults = risk.get("calculator_defaults")
    if not isinstance(defaults, dict):
        problems.append(_missing("risk", "calculator_defaults"))
        return
    product = defaults.get("product")
    rows = []
    if isinstance(slots, dict) and isinstance(slots.get("products"), list):
        for item in slots["products"]:
            if isinstance(item, dict) and item.get("product") == product:
                if isinstance(item.get("rows"), list):
                    rows = item["rows"]
    if product not in ("GC", "ES", "NQ"):
        problems.append(_missing("risk calculator_defaults", "product"))
    elif defaults.get("slot_utc") not in [row.get("utc") for row in rows if isinstance(row, dict)]:
        problems.append(f"risk calculator_defaults: slot_utc must be a row of {product}")
    for field in ("stop_pts", "equity", "headroom"):
        value = defaults.get(field)
        if not _number(value) or value <= 0:
            problems.append(_missing("risk calculator_defaults", field))


def _shas(data: dict) -> set[str]:
    """Every sha the data names, so one git call resolves all of them."""
    found = set()
    meta = data.get("meta")
    if isinstance(meta, dict) and isinstance(meta.get("built_at_commit"), str):
        found.add(meta["built_at_commit"])
    for deploy in data.get("deploys") or []:
        if isinstance(deploy, dict) and isinstance(deploy.get("commit"), str):
            found.add(deploy["commit"])
    for entry in data.get("entries") or []:
        if not isinstance(entry, dict):
            continue
        for commit in entry.get("commits") or []:
            if isinstance(commit, dict) and isinstance(commit.get("sha"), str):
                found.add(commit["sha"])
    return found


def _end_date(meta: dict) -> str:
    end = meta.get("window_end_utc")
    return end[:10] if isinstance(end, str) else ""


def check_data(data: dict) -> list[str]:
    problems: list[str] = []
    if not isinstance(data, dict) or set(data) != set(TOP_KEYS):
        problems.append(
            "data: top-level keys must be exactly "
            "meta, deploys, entries, decisions, out_of_scope, slots, risk"
        )
        return problems
    ids = inventory_ids()
    commits = git_commits(_shas(data))
    meta = data.get("meta") if isinstance(data.get("meta"), dict) else {}
    check_meta(data.get("meta"), commits, problems)
    check_deploys(data.get("deploys"), meta, commits, problems)

    entries = data.get("entries")
    if not isinstance(entries, list) or not entries:
        problems.append(_missing("entries", "entries"))
        entries = []
    entries_by_id: dict[str, dict] = {}
    entry_index: dict[str, int] = {}
    for index, entry in enumerate(entries):
        checked = check_entry(index, entry, commits, ids, problems)
        if checked is None:
            continue
        entry_id = checked["id"]
        if entry_id in entries_by_id:
            problems.append(f"entries[{index}] {entry_id}: duplicate id")
            continue
        entries_by_id[entry_id] = checked
        entry_index[entry_id] = index

    decisions = data.get("decisions")
    if not isinstance(decisions, list) or not decisions:
        problems.append(_missing("decisions", "decisions"))
        decisions = []
    seen: set[str] = set()
    for index, decision in enumerate(decisions):
        checked = check_decision(index, decision, entries_by_id, ids, _end_date(meta), problems)
        if checked is None:
            continue
        if checked[0] in seen:
            problems.append(f"decisions[{index}] {checked[0]}: duplicate d")
        else:
            seen.add(checked[0])

    for entry_id, entry in entries_by_id.items():
        for d_number in entry.get("d_numbers") or []:
            if not isinstance(d_number, str):
                continue
            listed = any(
                isinstance(decision, dict)
                and decision.get("d") == d_number
                and entry_id in (decision.get("entry_ids") or [])
                for decision in decisions
            )
            if not listed:
                problems.append(
                    f"entries[{entry_index[entry_id]}] {entry_id}: "
                    f"{d_number} has no decision row listing this entry"
                )

    check_out_of_scope(data.get("out_of_scope"), ids, set(seen), problems)
    check_slots(data.get("slots"), problems)
    check_risk(data.get("risk"), data.get("slots"), problems)

    for path, text in _strings_at(data):
        if "\u2013" in text:
            problems.append(f"{path}: en dash (U+2013)")
        if " -- " in text:
            problems.append(f"{path}: double hyphen")
    return problems


def check_page(page: str, data_path: str) -> list[str]:
    """Check the built page, and its embedded data against the data file."""
    problems: list[str] = []
    title = page.find("<title>")
    if title == -1 or title > 8192:
        problems.append("page: <title> must be in the first 8KB")
    lowered = page.lower()
    for tag in BANNED_TAGS:
        # The boundary keeps <header> and <thead> from reading as a document skeleton.
        if re.search(re.escape(tag) + r"[\s/>]", lowered):
            problems.append(f"page: must not contain {tag}")
    found = list(re.finditer(r'<script type="application/json" id="week-data">', page))
    if len(found) != 1:
        problems.append(f"page: expected one week-data script, found {len(found)}")
        rest = page
    else:
        element = found[0]
        closes = page.find("</script>", element.end())
        embedded = page[element.end():closes if closes != -1 else len(page)]
        try:
            if json.loads(embedded) != json.loads(Path(data_path).read_text(encoding="utf-8")):
                problems.append(f"page: embedded data differs from {data_path}")
        except json.JSONDecodeError:
            problems.append("page: embedded data is not JSON")
        rest = page[:element.start()] + (page[closes + 9:] if closes != -1 else "")
    for name in BANNED_CALLS:
        if name in rest:
            problems.append(f"page: must not use {name}")
    if re.search(r"<script[^>]*\bsrc=", rest, re.IGNORECASE):
        problems.append("page: no external scripts")
    for url in re.findall(r"https?://[^\s\"'<>)]+", rest):
        if not url.startswith(FONT_HOSTS):
            problems.append(f"page: URL not allowed: {url}")
    for selector in THEME_SELECTORS:
        if selector not in page:
            problems.append(f"page: missing theme selector {selector}")
    for name in PAGE_IDS:
        if f'id="{name}"' not in page:
            problems.append(f"page: missing id {name}")
    for token in ("__PAGE_TITLE__", "__WEEK_DATA__"):
        if token in page:
            problems.append(f"page: placeholder left: {token}")
    if "\u2013" in page:
        problems.append("page: en dash (U+2013)")
    if SLOT_MAIN_LINE not in page:
        problems.append("page: slot table must lead with local time")
    problems.extend(_check_renderer(page))
    return problems


def _check_renderer(page: str) -> list[str]:
    """Run node --check over the last script element whose opening tag is bare."""
    opening = None
    for match in re.finditer(r"<script>", page):
        opening = match
    if opening is None:
        return ["page: missing renderer script"]
    if shutil.which("node") is None:
        print("check: node not found, renderer syntax not checked")
        return []
    closes = page.find("</script>", opening.end())
    code = page[opening.end():closes if closes != -1 else len(page)]
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "renderer.js"
        path.write_text(code, encoding="utf-8", newline="\n")
        try:
            run = subprocess.run(
                ["node", "--check", str(path)], capture_output=True, text=True,
                encoding="utf-8", timeout=20, check=False,
            )
        except subprocess.TimeoutExpired:
            return ["page: renderer fails node --check: timed out"]
    if run.returncode == 0:
        return []
    first = ((run.stderr or "").strip().splitlines() or ["no output"])[0]
    return [f"page: renderer fails node --check: {first}"]


def main(argv: list[str]) -> int:
    if len(argv) not in (2, 3):
        print("usage: python check.py DATA_JSON [PAGE_HTML]")
        return 2
    data = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    problems = check_data(data)
    if len(argv) == 3:
        problems.extend(check_page(Path(argv[2]).read_text(encoding="utf-8"), argv[1]))
    if problems:
        for problem in problems:
            print(f"check: {problem}")
        print(f"check: {len(problems)} problem(s)")
        return 1
    page_state = "page ok" if len(argv) == 3 else "page not checked"
    entries = len(data.get("entries") or [])
    decisions = len(data.get("decisions") or [])
    print(f"check: ok, {entries} entries, {decisions} decisions, {page_state}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
