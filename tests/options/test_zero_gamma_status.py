"""A blank zero-gamma says WHICH of four causes produced it.

Four causes collapse into one ``None`` and all four render an em dash. A reader
cannot tell "the book is one-sided across the grid", a fact about the market,
from "this view never computes it", a fact about the code.

The last test is load-bearing: the four causes must be four DISTINCT strings. A
change mapping two of them onto one passes every other test here and puts the
ambiguity straight back.

GC's blank is arithmetically correct, not a regression. Diagnosis, controls and
the recomputation: ``tasks/specialist-panel-fixes-2026-08-28.md``.
"""

from __future__ import annotations

from datetime import datetime, timezone

from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.types import OptionQuote, OptionsChainSnapshot, OptionType
from booksmart.websocket.serializers import serialize_options_ladder

NOW = datetime(2026, 6, 5, 12, 0, tzinfo=timezone.utc)
EXP_DTE20 = datetime(2026, 6, 25, 18, 0, tzinfo=timezone.utc)
SPOT = 2000.0


class _GreeksFeed:
    def provides_greeks(self) -> bool:
        return True


def _engine() -> OptionsEngine:
    return OptionsEngine(feed=_GreeksFeed(), config=OptionsEngineConfig(symbol="GC"))


def _quote(
    strike: float,
    option_type: OptionType,
    *,
    open_interest: int,
    iv: float | None = 0.20,
) -> OptionQuote:
    return OptionQuote(
        symbol=f"OG{'C' if option_type is OptionType.CALL else 'P'}{int(strike)}",
        underlying="GC",
        strike=strike,
        expiration=EXP_DTE20,
        option_type=option_type,
        bid=10.0,
        ask=11.0,
        volume=0,
        open_interest=open_interest,
        timestamp=NOW,
        gamma=0.01,
        iv=iv,
    )


def _chain(quotes: list[OptionQuote], spot: float = SPOT) -> OptionsChainSnapshot:
    return OptionsChainSnapshot(
        underlying="GC", spot_price=spot, quotes=quotes, timestamp=NOW, provider="test"
    )


def _two_sided() -> list[OptionQuote]:
    """Call below spot, put above: the net flips sign once inside the grid."""
    return [
        _quote(1950.0, OptionType.CALL, open_interest=400),
        _quote(2050.0, OptionType.PUT, open_interest=400),
    ]


def _one_sided() -> list[OptionQuote]:
    """All calls: the net is positive at every grid level, so it never crosses.

    This is GC's shape since 2026-08-24 in miniature.
    """
    return [
        _quote(1980.0, OptionType.CALL, open_interest=300),
        _quote(2020.0, OptionType.CALL, open_interest=300),
    ]


def _no_contribs() -> list[OptionQuote]:
    """Every quote carries no IV, so no contribution survives the filter."""
    return [
        _quote(1950.0, OptionType.CALL, open_interest=400, iv=None),
        _quote(2050.0, OptionType.PUT, open_interest=400, iv=None),
    ]


# --- the profile itself ------------------------------------------------------


def test_the_profile_returns_the_status_beside_the_value():
    """``_zero_gamma_profile`` is (value, status), so no caller can lose the why."""
    engine = _engine()
    snap = engine._calculate_from_chain(_chain(_two_sided()), now=NOW)

    assert isinstance(snap["zero_gamma"], float)
    assert snap["zero_gamma_status"] == "ok"


def test_a_one_sided_book_reports_one_sided():
    """The GC case. A fact about the market, and it must not read as a code gap."""
    snap = _engine()._calculate_from_chain(_chain(_one_sided()), now=NOW)

    assert snap["zero_gamma"] is None
    assert snap["zero_gamma_status"] == "one_sided"


def test_no_usable_contributions_reports_no_contribs():
    """Nothing to evaluate is not the same as evaluating and finding no crossing."""
    snap = _engine()._calculate_from_chain(_chain(_no_contribs()), now=NOW)

    assert snap["zero_gamma"] is None
    assert snap["zero_gamma_status"] == "no_contribs"


def test_a_gated_off_view_reports_not_computed():
    """``compute_zero_gamma=False`` never runs the profile, so it asserts nothing.

    This is the majority of buckets: ``_ZERO_GAMMA_BUCKETS`` is {all, 0dte}.
    """
    snap = _engine()._calculate_from_chain(
        _chain(_two_sided()), now=NOW, compute_zero_gamma=False
    )

    assert snap["zero_gamma"] is None
    assert snap["zero_gamma_status"] == "not_computed"


def test_a_non_positive_spot_reports_bad_spot():
    """The spot guard returns its own minimal dict and must carry a status too."""
    snap = _engine()._calculate_from_chain(_chain(_two_sided(), spot=0.0), now=NOW)

    assert snap["zero_gamma"] is None
    assert snap["zero_gamma_status"] == "bad_spot"


def test_the_four_blank_causes_are_distinguishable():
    """The whole point of the change: four causes, four strings, no collisions.

    Every other test here passes if two causes are mapped onto one value, which
    is exactly the ambiguity being removed, so this is the load-bearing guard.
    """
    engine = _engine()
    statuses = [
        engine._calculate_from_chain(_chain(_one_sided()), now=NOW)["zero_gamma_status"],
        engine._calculate_from_chain(_chain(_no_contribs()), now=NOW)["zero_gamma_status"],
        engine._calculate_from_chain(
            _chain(_two_sided()), now=NOW, compute_zero_gamma=False
        )["zero_gamma_status"],
        engine._calculate_from_chain(_chain(_two_sided(), spot=0.0), now=NOW)[
            "zero_gamma_status"
        ],
    ]

    assert len(set(statuses)) == 4, f"causes collapsed onto each other: {statuses}"
    assert "ok" not in statuses


# --- the wire ----------------------------------------------------------------


def test_the_ladder_surfaces_the_status_per_bucket():
    """The header reads OPTIONS_LADDER, so the status has to reach the bucket.

    The two buckets differ on purpose: an ``all`` view that measured and found no
    crossing next to a ``weekly`` view that never ran. Both render an em dash
    today and they are not the same thing.
    """
    ladder = {"basis": "oi", "above": [], "below": []}
    payload = serialize_options_ladder(
        hedging={
            "buckets": {
                "all": {
                    "snapshot": {
                        "total_gex": 1.0,
                        "gross_gex": 2.0,
                        "zero_gamma": None,
                        "zero_gamma_status": "one_sided",
                        "gex_ladder": ladder,
                    },
                    "hedging": {},
                },
                "weekly": {
                    "snapshot": {
                        "total_gex": 1.0,
                        "gross_gex": 2.0,
                        "zero_gamma": None,
                        "zero_gamma_status": "not_computed",
                        "gex_ladder": ladder,
                    },
                    "hedging": {},
                },
            }
        },
        snapshot={"spot_price": SPOT, "oi_coverage": 1.0, "gex_basis": "oi"},
        symbol="GC",
        timestamp=NOW,
    )

    assert payload["buckets"]["all"]["zero_gamma"] is None
    assert payload["buckets"]["all"]["zero_gamma_status"] == "one_sided"
    assert payload["buckets"]["weekly"]["zero_gamma_status"] == "not_computed"


def test_a_bucket_run_carries_the_status_through_compute_buckets():
    """Resolved through production: ``_compute_buckets`` is what the pipeline calls."""
    engine = _engine()
    buckets = engine._compute_buckets(_chain(_one_sided()), NOW)

    assert buckets["all"]["snapshot"]["zero_gamma"] is None
    assert buckets["all"]["snapshot"]["zero_gamma_status"] == "one_sided"
