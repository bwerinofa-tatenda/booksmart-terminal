from __future__ import annotations

import re
from dataclasses import dataclass, replace
from html import escape as _escape
from typing import Iterable, Literal, Sequence
from urllib.parse import urlparse

from telegram.constants import ParseMode

DEFAULT_MESSAGE_MAX_CHARS = 3900

Alignment = Literal["left", "right"]


@dataclass(frozen=True)
class TelegramMessage:
    text: str
    parse_mode: str | None = ParseMode.HTML
    disable_web_page_preview: bool = True

    def with_banner(self, banner: str) -> TelegramMessage:
        """Return a copy with a PLAIN-TEXT ``banner`` prepended, parse mode intact.

        Exists because ``f"{banner}\\n\\n{message}"`` does the wrong thing here and
        does it silently: this is a dataclass with no ``__str__``, so the f-string
        interpolates its *repr* — the operator receives
        ``TelegramMessage(text='<b>…', parse_mode='HTML', …)`` instead of the
        message — and the result is a plain ``str``, so ``parse_mode`` is dropped
        as well. Both failures land only on the banner branch, i.e. only when the
        feed is already degraded and the message matters most.

        The banner is escaped rather than trusted: it is plain text by contract,
        and in HTML mode a bare ``&`` or ``<`` in it would fail the whole send.
        """
        prefix = escape_html(banner) if self.parse_mode == ParseMode.HTML else banner
        return replace(self, text=f"{prefix}\n\n{self.text}")


def escape_html(value: object) -> str:
    return _escape("" if value is None else str(value), quote=True)


def bold(value: object) -> str:
    return f"<b>{escape_html(value)}</b>"


def italic(value: object) -> str:
    return f"<i>{escape_html(value)}</i>"


def code(value: object) -> str:
    return f"<code>{escape_html(value)}</code>"


def link(label: object, url: object) -> str:
    escaped_label = escape_html(label)
    raw_url = "" if url is None else str(url).strip()
    parsed = urlparse(raw_url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return escaped_label
    return f'<a href="{escape_html(raw_url)}">{escaped_label}</a>'


def preformatted(value: object) -> str:
    return f"<pre>{escape_html(value)}</pre>"


def field(label: object, value: object) -> str:
    return f"{bold(label)}: {escape_html(value)}"


def section(title: object, lines: Iterable[object]) -> str:
    body = [str(line) for line in lines if line is not None and str(line) != ""]
    if not body:
        return bold(title)
    return "\n".join([bold(title), *body])


def message(text: object, *, disable_web_page_preview: bool = True) -> TelegramMessage:
    return TelegramMessage(str(text), disable_web_page_preview=disable_web_page_preview)


def plain_message(text: object, *, disable_web_page_preview: bool = True) -> TelegramMessage:
    return TelegramMessage(
        escape_html(text),
        disable_web_page_preview=disable_web_page_preview,
    )


def as_telegram_message(value: str | TelegramMessage) -> TelegramMessage:
    if isinstance(value, TelegramMessage):
        return value
    return plain_message(value)


def render_table(
    headers: Sequence[object],
    rows: Sequence[Sequence[object]],
    *,
    alignments: Sequence[Alignment] | None = None,
) -> str:
    if not headers:
        return ""

    column_count = len(headers)
    normalized_rows = [list(row[:column_count]) for row in rows]
    for row in normalized_rows:
        while len(row) < column_count:
            row.append("")

    text_headers = [str(value) for value in headers]
    text_rows = [[str(value) for value in row] for row in normalized_rows]
    widths = []
    for index, header in enumerate(text_headers):
        values = [header, *(row[index] for row in text_rows)]
        widths.append(max(len(value) for value in values))

    aligns = list(alignments or [])[:column_count]
    while len(aligns) < column_count:
        aligns.append("left")

    def format_row(values: Sequence[str]) -> str:
        cells: list[str] = []
        for index, value in enumerate(values):
            if aligns[index] == "right":
                cells.append(value.rjust(widths[index]))
            else:
                cells.append(value.ljust(widths[index]))
        return " | ".join(cells).rstrip()

    separator = "-+-".join("-" * width for width in widths)
    lines = [format_row(text_headers), separator]
    lines.extend(format_row(row) for row in text_rows)
    return "\n".join(lines)


_HTML_TAG_RE = re.compile(r"<(/?)([a-zA-Z][a-zA-Z0-9-]*)(\s[^<>]*)?>")


def _open_tags(text: str) -> list[tuple[str, str]]:
    """Stack of tags still open at the end of ``text``.

    Entries are ``(name, full_opening_tag)`` so a reopen keeps attributes
    (``<a href="...">``). The input is our own generated HTML — every helper
    escapes dynamic text, so a literal ``<`` in content arrives as ``&lt;`` and
    only real tags match. A stray close that does not match the innermost open
    tag is ignored rather than trusted.
    """
    stack: list[tuple[str, str]] = []
    for match in _HTML_TAG_RE.finditer(text):
        name = match.group(2).lower()
        if match.group(1):
            if stack and stack[-1][0] == name:
                stack.pop()
        else:
            stack.append((name, match.group(0)))
    return stack


def split_text(
    text: str,
    *,
    max_chars: int = DEFAULT_MESSAGE_MAX_CHARS,
    balance_html: bool = True,
) -> list[str]:
    """Split ``text`` into parts of at most ``max_chars``, tag-safe.

    Telegram parses each message independently, so a tag left open at a split
    boundary makes the API 400 — and DROP — both halves (#96: a long signal's
    ``<pre>``-wrapped reasoning was exactly this shape). With ``balance_html``
    every part therefore closes the tags still open at its end and the next
    part reopens them; the reopened tags are plain text in the remainder, so
    the following iteration accounts for them naturally. Tag-free text splits
    exactly as before. Pass ``balance_html=False`` for non-HTML messages, where
    an angle bracket is literal content and must not be "repaired".
    """
    if max_chars <= 0:
        raise ValueError("max_chars must be positive")
    if len(text) <= max_chars:
        return [text]

    def cut(limit: int) -> tuple[str, int]:
        split_at = remaining.rfind("\n\n", 0, limit + 1)
        if split_at <= 0:
            split_at = remaining.rfind("\n", 0, limit + 1)
        if split_at <= 0:
            split_at = remaining.rfind(" ", 0, limit + 1)
        if split_at <= 0:
            split_at = limit

        candidate = remaining[:split_at].rstrip()
        if candidate.rfind("<") > candidate.rfind(">"):
            safe_split = candidate.rfind("<")
            if safe_split > 0:
                candidate = candidate[:safe_split].rstrip()
                split_at = safe_split
            elif balance_html:
                # The unclosed tag starts the window, so cutting back would
                # empty the candidate. Advance past the tag end instead — a
                # bare "<a" part leaks its attributes as text AND fails the
                # Telegram parse, dropping the rest of the message. May exceed
                # ``limit`` for a tag longer than the window: the degenerate
                # acceptance, mirroring the no-progress recovery below.
                tag_end = remaining.find(">", split_at)
                if tag_end != -1:
                    split_at = tag_end + 1
                    candidate = remaining[:split_at]

        if not candidate:
            candidate = remaining[:limit]
            split_at = limit
        return candidate, split_at

    parts: list[str] = []
    remaining = text
    while len(remaining) > max_chars:
        candidate, split_at = cut(max_chars)

        closers = ""
        stack: list[tuple[str, str]] = []
        if balance_html:
            stack = _open_tags(candidate)
            closers = "".join(f"</{name}>" for name, _ in reversed(stack))
            # The appended closers must not push the part past max_chars. Walk
            # the budget down and re-derive the cut — shrinking the candidate
            # moves content into the next part, never drops it. The budget
            # strictly decreases, so this terminates; in practice one pass
            # suffices (closers are a few tags at most).
            budget = max_chars
            while stack and len(candidate) + len(closers) > max_chars and budget > 1:
                budget = min(budget - 1, max_chars - len(closers))
                if budget < 1:
                    budget = 1
                candidate, split_at = cut(budget)
                stack = _open_tags(candidate)
                closers = "".join(f"</{name}>" for name, _ in reversed(stack))

        rest = remaining[split_at:].lstrip()
        if stack:
            rest = "".join(tag for _, tag in stack) + rest
        if len(rest) >= len(remaining):
            # No progress (#96 review): the boundary search settled on a space
            # INSIDE a long tag, the mid-tag guard pulled the cut back to the
            # tag start, and on a continuation part everything before that is
            # exactly the reopened stack — so the reopen reproduces the input
            # verbatim and the loop would spin forever, synchronously inside
            # the send path. Re-cut hard at the window edge instead (pulling
            # forward past a tag if the edge lands inside one), re-balance
            # within budget, and as a last resort drop the reopen: progress
            # beats balance.
            budget = max_chars
            while True:
                split_at = budget
                if remaining.rfind("<", 0, split_at) > remaining.rfind(">", 0, split_at):
                    tag_end = remaining.find(">", split_at)
                    split_at = tag_end + 1 if tag_end != -1 else len(remaining)
                candidate = remaining[:split_at].rstrip()
                stack = _open_tags(candidate) if balance_html else []
                closers = "".join(f"</{name}>" for name, _ in reversed(stack))
                if len(candidate) + len(closers) <= max_chars or budget <= 1:
                    break
                budget = max(1, min(budget - 1, max_chars - len(closers)))
            rest = remaining[split_at:].lstrip()
            if stack:
                rest = "".join(tag for _, tag in stack) + rest
            if len(rest) >= len(remaining):
                rest = remaining[split_at:].lstrip()

        # An entity-only part ("<pre></pre>") makes Telegram 400 with
        # "message text is empty", and the send loop stops at the first
        # failed part — one degenerate part would discard the whole rest of
        # the message. Skip emitting it; its open tags carry over via `rest`.
        if not balance_html or _HTML_TAG_RE.sub("", candidate).strip():
            parts.append(candidate + closers)
        remaining = rest

    if remaining and (not balance_html or _HTML_TAG_RE.sub("", remaining).strip()):
        parts.append(remaining)
    return parts


def split_message(
    value: str | TelegramMessage,
    *,
    max_chars: int = DEFAULT_MESSAGE_MAX_CHARS,
) -> list[TelegramMessage]:
    rendered = as_telegram_message(value)
    return [
        TelegramMessage(
            part,
            parse_mode=rendered.parse_mode,
            disable_web_page_preview=rendered.disable_web_page_preview,
        )
        for part in split_text(
            rendered.text,
            max_chars=max_chars,
            # Only HTML mode has tags to balance; in plain mode an angle
            # bracket is literal operator-visible text.
            balance_html=rendered.parse_mode == ParseMode.HTML,
        )
    ]
