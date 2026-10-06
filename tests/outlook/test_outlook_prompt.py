"""Unit tests for the bias prompt: one shared rule set, one reading order per frame."""

from booksmart.outlook import prompt as bp

TOKENS = ("{ask}", "{frame}", "{veto}", "{prints}", "{flow_tail}", "@@MAIN@@")


def test_both_frames_render_without_leftover_tokens():
    for frame in bp.TIMEFRAMES:
        text = bp.system_prompt(frame)
        assert not any(token in text for token in TOKENS)
        assert text.count("{") == text.count("}") >= 2  # the JSON shape survived


def test_the_30m_frame_still_reads_the_30m_candle_and_the_15m_veto():
    text = bp.system_prompt("30m")
    assert "The last closed 30m candle is the main input" in text
    assert "A last closed 15m candle that is SELLERS_IN_CONTROL" in text
    assert "the last 15 to 60 minutes matter more" in text
    assert "the big trades in the last hour" in text
    assert "the last closed 30m candle and the recent delta" in text


def test_the_4h_frame_reads_the_4h_candle_and_the_1h_veto():
    text = bp.system_prompt("4h")
    assert "The last closed 4h candle is the main input" in text
    assert "A last closed 1h candle that is SELLERS_IN_CONTROL" in text
    assert "the last one to four hours matter more" in text
    assert "the big trades in the last four hours" in text
    assert "the last closed 4h candle and the recent delta" in text
    assert '"Day and 4h relation"' in text
    assert "15m" not in text


def test_an_unknown_frame_falls_back_to_30m():
    assert bp.system_prompt("weekly") == bp.system_prompt("30m")
    assert bp.system_prompt(None) == bp.system_prompt("30m")


def test_the_shared_name_is_the_30m_prompt():
    assert bp.SYSTEM_PROMPT == bp.system_prompt("30m")


def test_user_message_names_the_frame_the_trader_asked_for():
    facts = "FACTS for ES (ESZ6) on the 4h frame as of x"
    assert bp.user_message("ES", facts, "30m").startswith("Bias ES\n")
    assert bp.user_message("ES", facts, "4h").startswith("Bias 4H ES\n")
    assert facts in bp.user_message("ES", facts, "4h")
