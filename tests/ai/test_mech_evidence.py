"""M3 — the KEY EVIDENCE dimension lines are templated, not specialist LLM prose.

Until M3 the five dimension one-liners were the one part of an otherwise
mechanical digest that came straight from a model: ``findings[key].one_line`` was
spliced verbatim. These tests pin the replacement — that the sentence table covers
the whole contract enum (not just the states production has happened to emit),
that a dimension's own direction and momentum survive templating, and that the
LLM text no longer reaches the digest at all.
"""

from __future__ import annotations

import pytest

from booksmart.ai.mech_directive import (
    _BIAS_WORD,
    _EVIDENCE_LABEL,
    _EVIDENCE_ORDER,
    _EVIDENCE_SENTENCE,
    _TRAJ_WORD,
    _build_digest,
    _evidence_sentence,
)
from booksmart.ai.specialists.contract import DEFER_STATE, STATE_ENUMS, Finding

ALL_STATES = [(k, s) for k in _EVIDENCE_ORDER for s in sorted(STATE_ENUMS[k])]


def mkf(key, *, state, bias="NEUTRAL", trajectory="STABLE", one_line="LLM_PROSE", degraded=False):
    return Finding(
        specialist_key=key,
        bias=bias,
        state=state,
        trajectory=trajectory,
        confidence=0.7,
        one_line=one_line,
        report=None,
        primary_level=None,
        primary_level_role=None,
        degraded=degraded,
        missing_cross_inputs=(),
        retry_count=0,
        failure_class=None,
        raw="",
    )


def digest(findings, fired=()):
    """Minimal real ``_build_digest`` call — only KEY EVIDENCE varies here."""
    return _build_digest(
        regime="BALANCE",
        conviction="MODERATE",
        primary_p=0.40,
        invalidation="none",
        price_trend=None,
        alt1_bias="LONG",
        alt1_p=0.30,
        alt1_activation="none",
        alt2_bias="SHORT",
        alt2_p=0.30,
        alt2_activation="none",
        findings=findings,
        fired=list(fired),
        vah=None,
        val=None,
        poc=None,
        call_wall=None,
        put_wall=None,
        calendar_next=None,
        calendar_facts=None,
    )


# ── coverage: the table must track the CONTRACT, not production history ────────

def test_every_contract_state_has_a_sentence():
    """Four members had never fired in production as of 2026-07-26.

    svi TRENDING_LONG / TRENDING_SHORT / ABSORBING and large_trades CLIMAX are
    reachable but unobserved, so a table derived from staging_specialist_findings
    would have looked complete right up to the first time one hit the enforce path.
    """
    missing = [pair for pair in ALL_STATES if pair not in _EVIDENCE_SENTENCE]
    assert missing == []


def test_every_sentence_is_pure_ascii():
    """Matches _PRIMARY_SENTENCE, and doubles as a leak detector.

    The existing emitted templates are ASCII-only (the 32 em-dashes in the module
    are all in comments). Specialist prose is not: sampling live `one_line` rows
    shows em-dashes and non-breaking hyphens throughout — that typography is what
    exposed the pre-M3 splice in the first place. Keeping the emitted constants
    ASCII means a non-ASCII character anywhere in a digest is positive evidence
    that model-written text got in.
    """
    offenders = {
        pair: [c for c in text if ord(c) > 127]
        for pair, text in _EVIDENCE_SENTENCE.items()
        if any(ord(c) > 127 for c in text)
    }
    assert offenders == {}


def test_no_sentence_is_orphaned():
    """Reverse guard: no entry names a (key, STATE) the contract cannot produce."""
    orphans = [
        pair
        for pair in _EVIDENCE_SENTENCE
        if pair[1] not in STATE_ENUMS.get(pair[0], frozenset())
    ]
    assert orphans == []


@pytest.mark.parametrize("key,state", ALL_STATES)
def test_every_state_renders_cleanly(key, state):
    """No leftover placeholder for any bias/trajectory the contract allows."""
    for bias in _BIAS_WORD:
        for traj in _TRAJ_WORD:
            out = _evidence_sentence(key, mkf(key, state=state, bias=bias, trajectory=traj))
            assert "{" not in out and "}" not in out, out
            assert out.endswith("."), out


# ── information preserved: STATE alone is not enough ───────────────────────────

def test_direction_survives_a_direction_agnostic_state():
    """The same liquidity BREAKOUT reads bullish one session and bearish the next.

    Live samples carry both. Keying the sentence on STATE alone would erase it.
    """
    long_line = _evidence_sentence("liquidity", mkf("liquidity", state="BREAKOUT", bias="LONG"))
    short_line = _evidence_sentence("liquidity", mkf("liquidity", state="BREAKOUT", bias="SHORT"))
    assert long_line != short_line
    assert "long" in long_line
    assert "short" in short_line


def test_trajectory_survives():
    strengthening = _evidence_sentence(
        "cumulative_delta", mkf("cumulative_delta", state="TRENDING", trajectory="STRENGTHENING")
    )
    fading = _evidence_sentence(
        "cumulative_delta", mkf("cumulative_delta", state="TRENDING", trajectory="FADING")
    )
    assert strengthening != fading
    assert "strengthening" in strengthening
    assert "fading" in fading


# ── totality: the enforce path must never lose a brief to a bad STATE ──────────

def test_unmapped_state_degrades_instead_of_raising():
    out = _evidence_sentence("svi", mkf("svi", state="NOT_A_REAL_STATE"))
    assert out == _EVIDENCE_SENTENCE[("svi", DEFER_STATE["svi"])].format(
        bias="neutral", traj="steady"
    )


def test_none_state_degrades_instead_of_raising():
    out = _evidence_sentence("options", mkf("options", state=None))
    assert "{" not in out and out.endswith(".")


# ── the digest itself ──────────────────────────────────────────────────────────

def test_specialist_prose_never_reaches_the_digest():
    """The whole point of M3: no model-written string survives into the brief."""
    findings = {k: mkf(k, state=DEFER_STATE[k], one_line="LLM_PROSE") for k in _EVIDENCE_ORDER}
    assert "LLM_PROSE" not in digest(findings)


def test_a_missing_one_line_no_longer_drops_the_dimension():
    """Pre-M3 the `and f.one_line` guard silently removed the whole dimension."""
    findings = {"svi": mkf("svi", state="NEUTRAL", one_line=None)}
    assert _EVIDENCE_LABEL["svi"] in digest(findings)


def test_degraded_findings_are_still_excluded():
    findings = {"svi": mkf("svi", state="NEUTRAL", degraded=True)}
    assert _EVIDENCE_LABEL["svi"] not in digest(findings)


def test_conflict_lines_still_follow_the_dimension_lines():
    """fusion.py owns cross-dimension synthesis; M3 must not disturb its output."""
    findings = {"svi": mkf("svi", state="NEUTRAL")}
    out = digest(findings, fired=[("R1", "prior trend vs flow")])
    assert "[CONFLICT R1] prior trend vs flow" in out
    assert out.index(_EVIDENCE_LABEL["svi"]) < out.index("[CONFLICT R1]")


def test_dimension_lines_stay_capped_at_five():
    """Six specialists, five slots — the cap predates M3 and must survive it."""
    findings = {k: mkf(k, state=DEFER_STATE[k]) for k in _EVIDENCE_ORDER}
    out = digest(findings)
    labels = [lbl for lbl in _EVIDENCE_LABEL.values() if f"[{lbl}]" in out]
    assert len(labels) == 5
