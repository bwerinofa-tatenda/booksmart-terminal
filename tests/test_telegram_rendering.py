import re

from telegram.constants import ParseMode

from booksmart.telegram.rendering import (
    DEFAULT_MESSAGE_MAX_CHARS,
    TelegramMessage,
    bold,
    code,
    escape_html,
    field,
    italic,
    link,
    preformatted,
    render_table,
    split_message,
    split_text,
)


def _assert_balanced(part: str) -> None:
    """Fail if ``part`` opens a tag it does not close (or vice versa).

    This is the exact property Telegram enforces per message: an unbalanced
    entity fails the whole send with a 400 and the part is dropped (#96).
    """
    stack: list[str] = []
    for match in re.finditer(r"<(/?)([a-zA-Z][a-zA-Z0-9-]*)(?:\s[^<>]*)?>", part):
        if match.group(1):
            assert stack and stack[-1] == match.group(2), (
                f"unmatched </{match.group(2)}> in part: {part[:80]!r}..."
            )
            stack.pop()
        else:
            stack.append(match.group(2))
    assert not stack, f"unclosed {stack} at end of part: ...{part[-80:]!r}"


def test_escape_helpers_escape_dynamic_text():
    assert escape_html('<GC & "risk">') == "&lt;GC &amp; &quot;risk&quot;&gt;"
    assert bold("A&B") == "<b>A&amp;B</b>"
    assert italic("<soft>") == "<i>&lt;soft&gt;</i>"
    assert code("x<y") == "<code>x&lt;y</code>"
    assert field("Price", "<3400>") == "<b>Price</b>: &lt;3400&gt;"
    assert preformatted("A < B") == "<pre>A &lt; B</pre>"


def test_link_escapes_label_and_url_and_rejects_unsafe_scheme():
    text = link("Fed & CPI", "https://example.com/story?a=1&b=2")

    assert text == '<a href="https://example.com/story?a=1&amp;b=2">Fed &amp; CPI</a>'
    assert link("Bad <url>", "javascript:alert(1)") == "Bad &lt;url&gt;"


def test_render_table_aligns_numbers_and_is_stable():
    table = render_table(
        ["Name", "Contracts", "Delta"],
        [["A", "1", "+5"], ["Longer", "120", "-42"]],
        alignments=["left", "right", "right"],
    )

    assert table == (
        "Name   | Contracts | Delta\n"
        "-------+-----------+------\n"
        "A      |         1 |    +5\n"
        "Longer |       120 |   -42"
    )


def test_render_table_preserves_full_cell_content():
    long_name = "Very long event name that should not overflow"
    table = render_table(
        ["Event", "Value"],
        [[long_name, "12345"]],
    )

    assert long_name in table


def test_render_table_preserves_all_data():
    table = render_table(
        ["Rank", "Role", "Price", "Contracts"],
        [["1", "RESISTANCE", "$3,301.0", "130"], ["2", "CONTESTED", "$3,305.0", "120"]],
        alignments=["right", "left", "right", "right"],
    )

    assert "$3,301.0" in table
    assert "$3,305.0" in table
    assert "RESISTANCE" in table
    assert "CONTESTED" in table


def test_split_text_prefers_section_boundaries():
    parts = split_text("Alpha\n\nBeta\n\nGamma", max_chars=13)

    assert parts == ["Alpha\n\nBeta", "Gamma"]


def test_split_text_closes_and_reopens_a_pre_block_spanning_parts():
    # The #96 shape measured live: a signal's unbounded reasoning wrapped in
    # <pre> pushes the body past one message. The old splitter shipped part 1
    # with <pre> left open and part 2 with a bare </pre>; Telegram 400-dropped
    # BOTH — silently, and on exactly the long, high-value signals.
    prose = " ".join(f"word{index}" for index in range(900))
    text = f"{bold('SIGNAL 418 - LONG GC')}\n{preformatted(prose)}"

    parts = split_text(text)

    assert len(parts) >= 2
    for part in parts:
        _assert_balanced(part)
        assert len(part) <= DEFAULT_MESSAGE_MAX_CHARS
    # The boundary search cuts at the newline after the title first (that part
    # carries no open tag), then the <pre> block spans every remaining part —
    # each must close it at its end and the next must reopen it at its start.
    pre_parts = [part for part in parts if "word" in part]
    assert len(pre_parts) >= 2
    for part in pre_parts:
        assert part.startswith("<pre>")
        assert part.endswith("</pre>")
    # No content is lost to the balancing.
    joined = re.sub(r"</?pre>", "", "".join(parts))
    assert "word0" in joined
    assert "word899" in joined


def test_split_text_reopens_nested_tags_innermost_last():
    text = "<b><i>" + "alpha beta " * 6 + "</i></b>"

    parts = split_text(text, max_chars=40)

    assert len(parts) >= 2
    for part in parts:
        _assert_balanced(part)
        assert len(part) <= 40
    assert parts[0].endswith("</i></b>")
    assert parts[1].startswith("<b><i>")


def test_split_text_reopens_links_with_attributes_intact():
    label = "very long headline text " * 8
    text = f'<a href="https://example.com/x?a=1&amp;b=2">{label}</a>'

    parts = split_text(text, max_chars=90)

    assert len(parts) >= 2
    for part in parts:
        _assert_balanced(part)
    # The reopened tag must keep its href — a bare <a> loses the link.
    assert parts[1].startswith('<a href="https://example.com/x?a=1&amp;b=2">')


def test_split_text_without_balancing_never_invents_tags():
    parts = split_text("keep <this literally " + "x" * 30, max_chars=20, balance_html=False)

    assert all("</" not in part for part in parts)


def _visible(part: str) -> str:
    return re.sub(r"</?[a-zA-Z][^<>]*>", "", part).strip()


def test_split_text_terminates_when_the_only_boundary_is_inside_a_tag():
    # Retro-review repro of the #96 splitter hang: on a continuation part the
    # window's only space sits INSIDE the reopened <a href=...> tag (between
    # "a" and "href"), the mid-tag guard pulls the cut back to the tag start,
    # and everything before that is exactly the reopened stack — so the old
    # loop reproduced its input verbatim forever, synchronously inside the
    # send path, freezing the whole product process.
    url = "https://example.com/" + "q" * 223
    text = f'<b><s><a href="{url}">\n</a></s></b>' + "z" * 9000

    parts = split_text(text)  # pre-fix: never returns

    assert len(parts) >= 2
    for part in parts:
        _assert_balanced(part)
        assert len(part) <= DEFAULT_MESSAGE_MAX_CHARS
    assert "".join(parts).count("z") == 9000


def test_split_text_terminates_on_tight_windows_with_reopened_links():
    # Same mechanism at a tight window — the class where the retro review's
    # fuzz found the majority of inputs non-terminating pre-fix.
    url = "https://x.io/" + "q" * 30
    text = f'<b><a href="{url}">\n</a></b>' + "z" * 400

    parts = split_text(text, max_chars=100)

    assert parts
    for part in parts:
        _assert_balanced(part)
        assert len(part) <= 100
    assert "".join(parts).count("z") == 400


def test_split_text_never_emits_an_entity_only_part():
    # A cut landing immediately after an opening tag used to emit
    # "<pre></pre>" — Telegram 400s it ("message text is empty") and the send
    # loop stops at the first failed part, discarding the whole remainder of
    # the message. Such parts are skipped; their open tags carry over.
    parts = split_text("<pre>\n" + "z" * 9000 + "</pre>")

    assert len(parts) >= 3
    for part in parts:
        _assert_balanced(part)
        assert len(part) <= DEFAULT_MESSAGE_MAX_CHARS
        assert _visible(part), f"entity-only part emitted: {part[:60]!r}"
    assert "".join(parts).count("z") == 9000


def test_split_message_balances_html_mode_only():
    html = TelegramMessage(
        f"{bold('HEDGING')}\n{preformatted('n ' * 2600)}", parse_mode=ParseMode.HTML
    )
    for part in split_message(html):
        _assert_balanced(part.text)

    plain = TelegramMessage("z " * 2500 + "tail <b", parse_mode=None)
    assert all("</" not in part.text for part in split_message(plain))


def test_split_message_preserves_envelope_options():
    message = TelegramMessage(
        "A" * 10 + " " + "B" * 10,
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=False,
    )

    parts = split_message(message, max_chars=12)

    assert [part.text for part in parts] == ["A" * 10, "B" * 10]
    assert all(part.parse_mode == ParseMode.HTML for part in parts)
    assert all(part.disable_web_page_preview is False for part in parts)


def test_with_banner_preserves_the_envelope():
    message = TelegramMessage(
        f"{bold('DELTA')} body",
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=False,
    )

    banded = message.with_banner("STALE DATA: no market data for 10 min")

    assert banded.text.startswith("STALE DATA: no market data for 10 min\n\n")
    assert banded.text.endswith(f"{bold('DELTA')} body")
    assert banded.parse_mode == ParseMode.HTML
    assert banded.disable_web_page_preview is False


def test_with_banner_never_embeds_the_dataclass_repr():
    """The regression this method exists for.

    ``f"{banner}\n\n{message}"`` yielded the repr of the dataclass and
    downgraded the result to ``str``, so the operator saw
    ``TelegramMessage(text='<b>...')`` on precisely the stale-feed branch.
    """
    message = TelegramMessage("<b>hi</b>", parse_mode=ParseMode.HTML)

    banded = message.with_banner("STALE")

    assert "TelegramMessage(" not in banded.text
    assert "parse_mode=" not in banded.text
    assert isinstance(banded, TelegramMessage)


def test_with_banner_escapes_the_banner_in_html_mode():
    message = TelegramMessage("body", parse_mode=ParseMode.HTML)

    banded = message.with_banner("stale & <frozen>")

    # Unescaped, this would fail the whole send with a BadRequest.
    assert banded.text.startswith("stale &amp; &lt;frozen&gt;\n\n")


def test_with_banner_leaves_the_banner_verbatim_when_not_html():
    message = TelegramMessage("body", parse_mode=None)

    banded = message.with_banner("stale & <frozen>")

    assert banded.text.startswith("stale & <frozen>\n\n")
    assert banded.parse_mode is None


def test_with_banner_does_not_mutate_the_original():
    message = TelegramMessage("body", parse_mode=ParseMode.HTML)

    message.with_banner("STALE")

    assert message.text == "body"
