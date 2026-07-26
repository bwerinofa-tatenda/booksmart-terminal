from telegram.constants import ParseMode

from booksmart.telegram.rendering import (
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
