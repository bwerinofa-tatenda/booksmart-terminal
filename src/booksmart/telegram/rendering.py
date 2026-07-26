from __future__ import annotations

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


def split_text(text: str, *, max_chars: int = DEFAULT_MESSAGE_MAX_CHARS) -> list[str]:
    if max_chars <= 0:
        raise ValueError("max_chars must be positive")
    if len(text) <= max_chars:
        return [text]

    parts: list[str] = []
    remaining = text
    while len(remaining) > max_chars:
        split_at = remaining.rfind("\n\n", 0, max_chars + 1)
        if split_at <= 0:
            split_at = remaining.rfind("\n", 0, max_chars + 1)
        if split_at <= 0:
            split_at = remaining.rfind(" ", 0, max_chars + 1)
        if split_at <= 0:
            split_at = max_chars

        candidate = remaining[:split_at].rstrip()
        if candidate.rfind("<") > candidate.rfind(">"):
            safe_split = candidate.rfind("<")
            if safe_split > 0:
                candidate = candidate[:safe_split].rstrip()
                split_at = safe_split

        if not candidate:
            candidate = remaining[:max_chars]
            split_at = max_chars
        parts.append(candidate)
        remaining = remaining[split_at:].lstrip()

    if remaining:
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
        for part in split_text(rendered.text, max_chars=max_chars)
    ]
