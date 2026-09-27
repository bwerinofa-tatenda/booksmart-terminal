"""Heuristic flags for the narrative error classes the guidance targets.

Each flag is a candidate for a hand check, not a verdict. Shared by scan.py
(stored prose) and grade.py (replay prose).
"""

import re

PLACEHOLDER = re.compile(r"\[\[([^\[\]]*)\]\]")
SENTENCE = re.compile(r"(?<=[.!?])\s+")
LEVELS = ("vah", "val", "poc", "call_wall", "put_wall")
TIMING = re.compile(r"next (brief|read|update|scheduled|check|cycle)", re.I)
LEAK = re.compile(
    r"reference (level|point|only)|never (a |as a )?(destination|target|entry|stop)"
    r"|not (a |as a )?(target|destination|entry)|none of (them|which) (is )?a",
    re.I,
)
EMPTY_VALUES = {"NONE", "UNKNOWN", "N/A", "NA"}
# A level placeholder followed within three words by a side word claims that side,
# unless another placeholder intervenes or the side word governs the next one
# ("above [[vah]] or below [[val]]").
SIDE_AFTER = re.compile(
    r"\[\[(" + "|".join(LEVELS) + r")\]\]((?:[^\w\[\]]+[A-Za-z]+){0,3}?)[^\w\[\]]+"
    r"(above|overhead|below|beneath|underneath)\b(?!\W+(?:the\s+)?\[\[)",
    re.I,
)
# "under the [[call_wall]]" / "beneath [[vah]]" puts the level above price.
UNDER_BEFORE = re.compile(
    r"\b(under|beneath|underneath)\s+(?:the\s+)?\[\[(" + "|".join(LEVELS) + r")\]\]", re.I
)


def _num(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def true_side(bound, level):
    price, value = _num(bound.get("price")), _num(bound.get(level))
    if price is None or value is None:
        return None
    return "above" if value > price else "below" if value < price else "at"


def flags(prose, bound):
    """Return {class: [detail, ...]} for one prose sample."""
    out = {"echo": [], "pair": [], "empty": [], "timing": [], "side": [], "leak": []}
    for sentence in SENTENCE.split(prose):
        names = PLACEHOLDER.findall(sentence)
        for name in names:
            value = str(bound.get(name, ""))
            if value.upper() in EMPTY_VALUES:
                out["empty"].append(f"{name}={value}: {sentence}")
            words = [w for w in re.findall(r"[A-Za-z]+", value) if len(w) > 2]
            if not words or any(ch.isdigit() for ch in value):
                continue
            pattern = re.compile(
                r"(?:\b(?:" + "|".join(words) + r")\b\W+(?:\w+\W+){0,2}\[\[" + re.escape(name)
                + r"\]\])|(?:\[\[" + re.escape(name) + r"\]\]\W+(?:\w+\W+){0,2}\b(?:"
                + "|".join(words) + r")\b)",
                re.I,
            )
            if pattern.search(sentence):
                out["echo"].append(f"{name}={value}: {sentence}")
        levels = [n for n in dict.fromkeys(names) if n in LEVELS]
        for i, a in enumerate(levels):
            for b in levels[i + 1 :]:
                if bound.get(a) is not None and bound.get(a) == bound.get(b):
                    out["pair"].append(f"{a}={b}={bound.get(a)}: {sentence}")
        if TIMING.search(sentence):
            out["timing"].append(sentence)
        if LEAK.search(sentence):
            out["leak"].append(sentence)
        for match in SIDE_AFTER.finditer(sentence):
            level, word = match.group(1), match.group(3).lower()
            claimed = "above" if word in ("above", "overhead") else "below"
            truth = true_side(bound, level)
            if truth is not None and truth != claimed:
                out["side"].append(f"{level} claimed {claimed}, is {truth}: {sentence}")
        for match in UNDER_BEFORE.finditer(sentence):
            level = match.group(2)
            truth = true_side(bound, level)
            if truth is not None and truth != "above":
                out["side"].append(f"{level} claimed above, is {truth}: {sentence}")
    return out
