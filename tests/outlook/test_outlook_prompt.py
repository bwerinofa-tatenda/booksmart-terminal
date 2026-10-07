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


def test_the_session_frame_reads_a_whole_session_as_one_candle():
    text = bp.system_prompt("session")
    assert '"Bias session <PRODUCT>"' in text
    assert "last closed session candle is the main input" in text
    assert "A last closed 1h candle that is SELLERS_IN_CONTROL" in text
    assert '"Day and session relation"' in text
    assert "The book (B facts) is context only on this frame" in text
    assert "the last closed session candle and its delta both agree" in text


def test_the_day_frame_reads_the_day_through_its_sessions_and_no_book():
    text = bp.system_prompt("day")
    assert '"Bias day <PRODUCT>"' in text
    assert "completed sessions of this trading day, in order, are the main input" in text
    assert "A last closed 4h candle that is SELLERS_IN_CONTROL" in text
    assert "the share of it this day has already used" in text
    assert "(B facts)" not in text, "the day sheet has no book fact, so the prompt names none"
    assert "S1, C2, F3, P1, L2, E1" in text


def test_releases_are_timing_and_never_direction_on_the_new_frames():
    for frame in ("session", "day"):
        text = bp.system_prompt(frame)
        assert "Scheduled releases (E facts) are timing, never direction" in text, frame
        assert "Do not read a side from a release" in text, frame
        assert "no high-impact release is still ahead" in text, frame
        assert 'One "would_change" item cites an L fact' in text, frame
        assert "one \"would_change\" item cites that E fact" in text, frame


def test_the_candle_frames_are_not_told_about_releases():
    for frame in ("30m", "4h"):
        text = bp.system_prompt(frame)
        assert "E facts" not in text and "E fact" not in text, f"the {frame} sheet has no E fact"


def test_the_new_prompts_give_no_clock_time_and_no_trade_terms():
    """The validator refuses a clock time that isn't in the sheet, so the prompt shows none."""
    for frame in ("session", "day"):
        text = "\n".join(bp.HORIZON[frame].values())
        clock = [word for word in text.split() if len(word) >= 5 and word[2] == ":" and word[:2].isdigit()]
        assert clock == [], f"the {frame} guide names a clock time: {clock}"
        lowered = text.lower()
        for term in ("entry", "stop", "target", "position size"):
            assert term not in lowered, f"the {frame} guide names a trade term: {term}"


def test_user_message_asks_for_the_session_and_the_day():
    assert bp.user_message("ES", "FACTS", "session").startswith("Bias session ES\n")
    assert bp.user_message("ES", "FACTS", "day").startswith("Bias day ES\n")
