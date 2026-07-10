"""Lightweight quality guards for AI-generated brief text."""

from __future__ import annotations

import re
from collections import Counter

_TOKEN_RE = re.compile(r"[A-Za-z0-9_]+")
_SENTENCE_SPLIT_RE = re.compile(r"[.!?\n]+")
_EMPTY_MARKET_PLACEHOLDER_RE = re.compile(
    r"\b(?:poc|point of control|value area|vah|val|support|resistance|"
    r"range|level|levels|near|between|above|below)\b[^.\n]{0,80}\(\)",
    re.IGNORECASE,
)
_PLACEHOLDER_TOKENS = {"xnum"}
_MARKET_TOKENS = {
    "absorption",
    "acceptance",
    "ask",
    "auction",
    "balance",
    "bid",
    "breakdown",
    "breakout",
    "buyers",
    "buying",
    "continuation",
    "delta",
    "futures",
    "gamma",
    "gex",
    "hedging",
    "iceberg",
    "initiative",
    "inventory",
    "liquidity",
    "long",
    "lows",
    "macro",
    "market",
    "micro",
    "node",
    "nodes",
    "offer",
    "offers",
    "open",
    "options",
    "poc",
    "pressure",
    "price",
    "profile",
    "pullback",
    "range",
    "resistance",
    "rotation",
    "sellers",
    "selling",
    "session",
    "short",
    "spot",
    "squeeze",
    "strike",
    "support",
    "trend",
    "val",
    "value",
    "vah",
    "volatility",
    "volume",
    "vwap",
}


def register_market_vocab(vocab_tokens: tuple[str, ...]) -> None:
    """Union the active product's vocabulary into ``_MARKET_TOKENS`` (pack §2.3).

    The product-specific market words (``comex``/``gold`` for GC; ``cme``/``spx``/…
    for the index products) were removed from the static set and are folded back
    in at startup from ``spec.prose.vocab_tokens``. For GC this restores exactly
    ``{"comex", "gold"}`` → the final set is byte-equal to today's, so the
    degenerate-output guards behave identically.
    """
    _MARKET_TOKENS.update(vocab_tokens)


_GENERIC_FILLER_TOKENS = {
    "actual",
    "adaptable",
    "advancing",
    "agile",
    "alignment",
    "ambitions",
    "aspirations",
    "authentic",
    "awakened",
    "awareness",
    "beautiful",
    "beauty",
    "being",
    "belief",
    "blessed",
    "bravery",
    "brilliant",
    "capable",
    "centered",
    "cherished",
    "civilization",
    "complete",
    "consciousness",
    "courage",
    "creative",
    "cosmic",
    "dedicated",
    "devoted",
    "divine",
    "dreams",
    "empowered",
    "energy",
    "enlightened",
    "existence",
    "faith",
    "flawless",
    "genius",
    "gifted",
    "goodness",
    "happiness",
    "harmony",
    "heart",
    "honesty",
    "hope",
    "human",
    "innovative",
    "inspired",
    "integrated",
    "joy",
    "light",
    "love",
    "manifesting",
    "mind",
    "noble",
    "optimism",
    "peace",
    "perfection",
    "possibility",
    "presence",
    "promise",
    "reality",
    "receptive",
    "resilience",
    "sacred",
    "satisfaction",
    "soul",
    "spirit",
    "truth",
    "universe",
    "unlimited",
    "visions",
    "wisdom",
    "wholeness",
}
_DAILY_REQUIRED_FIELDS = (
    "SESSION_REGIME",
    "RANGE",
    "VALUE",
    "HVNS",
    "LVNS",
    "LEVELS_DEFENDED",
    "LEVELS_BROKEN",
    "FLOW_SUMMARY",
    "OPTIONS_GAMMA",
    "WHAT_CHANGED",
    "CARRY_FORWARD",
    "RISKS_NEXT_SESSION",
    "NARRATIVE",
)
_DAILY_REGIMES = {
    "TREND_UP",
    "TREND_DOWN",
    "BALANCE",
    "BREAKOUT",
    "REVERSAL",
    "TWO_SIDED",
}
_DAILY_FIELD_RE = re.compile(r"^([A-Z_]+):[ \t]*(.*)$", re.MULTILINE)
_DAILY_NUMBER_RE = re.compile(r"^\$?[+-]?\d+(?:,\d{3})*(?:\.\d+)?$")
_DAILY_VALUE_DEVELOPING_RE = re.compile(r"\bdeveloping\s*=\s*(yes|no)\b", re.IGNORECASE)


def _daily_fields(text: str) -> dict[str, str]:
    return {match.group(1): match.group(2).strip() for match in _DAILY_FIELD_RE.finditer(text)}


def _parse_daily_number(raw: str) -> float | None:
    token = raw.strip().rstrip(",;")
    if token.lower() == "n/a":
        return None
    if not _DAILY_NUMBER_RE.match(token):
        raise ValueError(token)
    return float(token.replace("$", "").replace(",", ""))


def _extract_labeled_number(line: str, label: str) -> float | None:
    match = re.search(
        rf"\b{re.escape(label)}\s+(\$?[+-]?(?:\d[\d,]*\.?\d*|\.\d+)|n/a)\b",
        line,
        flags=re.IGNORECASE,
    )
    if match is None:
        raise ValueError(label)
    return _parse_daily_number(match.group(1))


def daily_brief_schema_issue(text: str) -> str | None:
    """Return a rejection reason for malformed structured daily brief output."""
    raw_text = text or ""
    if _EMPTY_MARKET_PLACEHOLDER_RE.search(raw_text):
        return "empty_market_placeholder"
    if re.search(r"\bbetween\s+and\b", raw_text, re.IGNORECASE):
        return "empty_market_placeholder"

    fields = _daily_fields(raw_text)
    missing = [field for field in _DAILY_REQUIRED_FIELDS if field not in fields]
    if missing:
        return "daily_missing_field:" + ",".join(missing)
    empty = [field for field in _DAILY_REQUIRED_FIELDS if not fields[field]]
    if empty:
        return "daily_empty_field:" + ",".join(empty)

    regime = fields["SESSION_REGIME"].strip().upper()
    if regime not in _DAILY_REGIMES:
        return "daily_invalid_regime"

    try:
        high = _extract_labeled_number(fields["RANGE"], "high")
        low = _extract_labeled_number(fields["RANGE"], "low")
        close = _extract_labeled_number(fields["RANGE"], "close")
    except ValueError:
        return "daily_invalid_range"

    try:
        _extract_labeled_number(fields["VALUE"], "POC")
        _extract_labeled_number(fields["VALUE"], "VAH")
        _extract_labeled_number(fields["VALUE"], "VAL")
    except ValueError:
        return "daily_invalid_value"
    if _DAILY_VALUE_DEVELOPING_RE.search(fields["VALUE"]) is None:
        return "daily_invalid_value"

    if high is not None and low is not None and low > high:
        return "daily_invalid_range_order"
    if high is not None and low is not None and close is not None:
        if close < low or close > high:
            return "daily_close_outside_range"

    return None


def brief_output_quality_issue(text: str) -> str | None:
    """Return a rejection reason for obvious degenerate brief output.

    This is not a writing-quality judge. It only catches failure modes that are
    unsafe to persist/send as successful briefs: placeholder loops, long single
    token runs, and low-diversity repeated n-gram completions.
    """
    raw_text = text or ""
    if _EMPTY_MARKET_PLACEHOLDER_RE.search(raw_text):
        return "empty_market_placeholder"
    if re.search(r"\bbetween\s+and\b", raw_text, re.IGNORECASE):
        return "empty_market_placeholder"

    tokens = [m.group(0).lower() for m in _TOKEN_RE.finditer(raw_text)]
    if len(tokens) < 8:
        return None

    counts = Counter(tokens)
    for token in _PLACEHOLDER_TOKENS:
        if counts[token] >= 3:
            return f"placeholder_loop:{token}"

    previous = ""
    run = 0
    for token in tokens:
        if token == previous:
            run += 1
        else:
            previous = token
            run = 1
        if run >= 8 and len(token) > 2:
            return f"repeated_token:{token}"

    if len(tokens) >= 80 and len(counts) / len(tokens) < 0.16:
        return "low_token_diversity"

    for sentence in _SENTENCE_SPLIT_RE.split(raw_text):
        sentence_tokens = [m.group(0).lower() for m in _TOKEN_RE.finditer(sentence)]
        if len(sentence_tokens) < 180:
            continue
        market_hits = sum(token in _MARKET_TOKENS for token in sentence_tokens)
        filler_hits = sum(token in _GENERIC_FILLER_TOKENS for token in sentence_tokens)
        if market_hits / len(sentence_tokens) < 0.035 or filler_hits >= 20:
            return "runaway_sentence"

    if len(tokens) >= 500:
        window = 160
        for start in range(0, len(tokens) - window + 1, 40):
            chunk = tokens[start : start + window]
            market_hits = sum(token in _MARKET_TOKENS for token in chunk)
            filler_hits = sum(token in _GENERIC_FILLER_TOKENS for token in chunk)
            if filler_hits >= 28 and market_hits <= 4:
                return "generic_word_salad"

    for n in (2, 3, 4):
        if len(tokens) < n * 8:
            continue
        ngrams = Counter(tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1))
        phrase, phrase_count = ngrams.most_common(1)[0]
        if phrase_count >= 8 and (phrase_count * n) / len(tokens) >= 0.25:
            return "repeated_phrase:" + " ".join(phrase)

    return None
