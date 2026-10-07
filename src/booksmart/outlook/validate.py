"""Checks a model answer against the fact sheet. Returns the parsed answer or a list of errors."""

from __future__ import annotations

import json
import re
from decimal import Decimal, InvalidOperation

PERMISSIONS = {"LONG", "SHORT", "NONE"}
CONFIDENCES = {"LOW", "MEDIUM", "HIGH"}
STANCES = {"FOR", "AGAINST"}
DIRECTION = {"LONG": "UP", "SHORT": "DOWN"}
OPPOSITE = {"UP": "DOWN", "DOWN": "UP"}

_TIME = re.compile(r"(?<!\d)(?<!\d:)\d{1,2}:\d{2}(?!\d)(?!:\d)")
# A number not glued to a letter or digit on its left, so fact IDs (C2) and T3 are skipped.
_NUMBER = re.compile(r"(?<![A-Za-z0-9.])[-+]?\d[\d,]*(?:\.\d+)?")
_FORBIDDEN = re.compile(
    r"\b(stop[- ]?loss|take[- ]?profit|targets?|price target|enter (?:long|short)|"
    r"buy at|sell at|position size)\b",
    re.IGNORECASE,
)


def _numbers(text: str) -> tuple[set[str], set[Decimal]]:
    times = set(_TIME.findall(text))
    rest = _TIME.sub(" ", text)
    nums = set()
    for raw in _NUMBER.findall(rest):
        try:
            nums.add(abs(Decimal(raw.replace(",", "").lstrip("+"))).normalize())
        except InvalidOperation:
            continue
    return times, nums


def _extract_json(raw: str) -> str:
    start, end = raw.find("{"), raw.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("no JSON object in the answer")
    return raw[start : end + 1]


def validate(
    raw: str,
    facts_text: str,
    leans: dict[str, str],
    *,
    change_family: str | None = None,
    ahead: tuple[str, ...] = (),
) -> tuple[dict | None, list[str]]:
    """leans maps fact ID to UP, DOWN or NONE.

    ``change_family`` is a fact-ID prefix that "would_change" must cite once when the sheet has
    such facts. ``ahead`` holds the IDs of releases still to come: with any, confidence can't be
    HIGH and "would_change" must cite one of them.
    """
    try:
        answer = json.loads(_extract_json(raw))
    except (ValueError, json.JSONDecodeError) as exc:
        return None, [f"The answer is not one valid JSON object ({exc})."]
    if not isinstance(answer, dict):
        return None, ["The answer must be a JSON object."]

    errors: list[str] = []
    perm, conf = answer.get("permission"), answer.get("confidence")
    if perm not in PERMISSIONS:
        errors.append(f"permission must be one of {sorted(PERMISSIONS)}, got {perm!r}.")
    if conf not in CONFIDENCES:
        errors.append(f"confidence must be one of {sorted(CONFIDENCES)}, got {conf!r}.")
    summary = answer.get("summary")
    if not isinstance(summary, str) or not summary.strip():
        errors.append("summary must be a non-empty string.")
        summary = ""

    def items(key: str, lo: int, hi: int, stance: bool) -> list[dict]:
        val = answer.get(key)
        if not isinstance(val, list) or not lo <= len(val) <= hi:
            errors.append(f"{key} must be a list of {lo} to {hi} items.")
            return []
        good = []
        for n, it in enumerate(val, 1):
            where = f"{key} item {n}"
            if (
                not isinstance(it, dict)
                or not isinstance(it.get("text"), str)
                or not it["text"].strip()
            ):
                errors.append(f"{where} needs a non-empty text.")
                continue
            ids = it.get("facts")
            if not isinstance(ids, list) or not ids:
                errors.append(f"{where} must cite at least one fact ID.")
                continue
            unknown = [i for i in ids if i not in leans]
            if unknown:
                errors.append(f"{where} cites fact IDs that do not exist: {unknown}.")
                continue
            if stance and it.get("stance") not in STANCES:
                errors.append(f"{where} stance must be FOR or AGAINST.")
                continue
            good.append(it)
        return good

    reasons = items("reasons", 2, 6, stance=True)
    changes = items("would_change", 1, 3, stance=False)

    # Every number and clock time must already be in the facts.
    fact_times, fact_nums = _numbers(facts_text)
    texts = (
        [("summary", summary)]
        + [(f"reason '{r['text'][:40]}'", r["text"]) for r in reasons]
        + [(f"would_change '{c['text'][:40]}'", c["text"]) for c in changes]
    )
    for where, text in texts:
        times, nums = _numbers(text)
        bad = sorted(times - fact_times) + sorted(str(x) for x in nums - fact_nums)
        if bad:
            errors.append(
                f"{where} uses numbers that are not in the facts: {bad}. Copy numbers exactly "
                "or describe the difference in words."
            )
        if _FORBIDDEN.search(text):
            errors.append(
                f"{where} gives trade instructions (entry, stop, target or size); give only the "
                "permission and its reasons."
            )

    # Stance must match the cited facts' leans.
    if perm in DIRECTION:
        want = DIRECTION[perm]
        for r in reasons:
            cited = [leans[i] for i in r["facts"]]
            if r["stance"] == "FOR" and want not in cited:
                errors.append(f"FOR reason '{r['text'][:40]}' cites no fact leaning {want}.")
            if r["stance"] == "AGAINST" and all(c == want for c in cited):
                errors.append(f"AGAINST reason '{r['text'][:40]}' cites only facts leaning {want}.")
        if any(v == OPPOSITE[want] for v in leans.values()) and not any(
            r["stance"] == "AGAINST" for r in reasons
        ):
            errors.append(f"Facts lean {OPPOSITE[want]} but there is no AGAINST reason.")

    cited = {i for c in changes for i in c["facts"]}
    if (
        change_family
        and any(i.startswith(change_family) for i in leans)
        and not any(i.startswith(change_family) for i in cited)
    ):
        errors.append(
            f"would_change must cite at least one {change_family} fact, so one item names a "
            "level whose loss would change the permission."
        )
    if ahead:
        named = ", ".join(ahead)
        if conf == "HIGH":
            errors.append(
                f"confidence can't be HIGH while a high-impact release is still ahead ({named})."
            )
        if not cited & set(ahead):
            errors.append(
                f"would_change must cite a release that is still ahead ({named}) and say that "
                "it can undo this reading."
            )

    return (answer if not errors else None), errors
