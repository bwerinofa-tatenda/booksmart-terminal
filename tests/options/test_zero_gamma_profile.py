"""Zero-gamma flip via the re-evaluated gamma profile (replaces the cumulative scan).

WHAT this pins (per the WP shared contracts):
- contribs = quotes with q.iv > 0, final GEX weight > 0, and T > 0 where
    T = max(time_to_expiry(q.expiration, q.timestamp), MIN_TIME_TO_EXPIRY_YEARS).
- The profile is 201 levels over spot*(1-0.05)..spot*(1+0.05); per level
    net = sum strike_gex(b76_gamma(level, q.strike, T, iv), weight, level, is_call).
    b76_gamma is always positive, so calls push the net up and puts push it down.
- zero_gamma = the zero crossing NEAREST current spot (linear interpolation between
    bracketing levels), or None when the profile never crosses. None is preserved
    end-to-end (the prompt renders "n/a"), so the contract is float-or-None, never 0.0.

WHY ranges not exact values: the per-level gamma comes from scipy norm.pdf and the
crossing is interpolated across a 201-point grid, so these assert sign behavior,
brackets, and None/float-ness rather than over-pinning interpolated decimals. Quotes
carry explicit iv so the profile can re-evaluate gamma at each grid level; the feed
stub declares provides_greeks()=True so the explicit per-quote gamma/iv is used as-is.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.types import OptionsChainSnapshot, OptionQuote, OptionType

NOW = datetime(2026, 6, 5, 12, 0, tzinfo=timezone.utc)
# DTE20 expiry: well beyond the DTE>=2 OI-strict boundary, so OI-backed quotes weight
# by open_interest and the profile has a non-degenerate (positive T) gamma surface.
EXP_DTE20 = datetime(2026, 6, 25, 18, 0, tzinfo=timezone.utc)

SPOT = 2000.0  # grid spans spot*0.95..spot*1.05 == 1900.0..2100.0
GRID_LO = SPOT * 0.95
GRID_HI = SPOT * 1.05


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
    volume: int = 0,
    gamma: float = 0.01,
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
        volume=volume,
        open_interest=open_interest,
        timestamp=NOW,
        gamma=gamma,
        iv=iv,
    )


def _chain(quotes: list[OptionQuote]) -> OptionsChainSnapshot:
    return OptionsChainSnapshot(
        underlying="GC", spot_price=SPOT, quotes=quotes, timestamp=NOW, provider="test"
    )


def _two_sided_book() -> list[OptionQuote]:
    """Call-heavy strike below spot + put-heavy strike above spot, both OI-backed.

    Near the low strike the call's gamma dominates -> net GEX positive; near the high
    strike the put's gamma dominates -> net negative. The net therefore flips sign
    once, strictly inside the grid and bracketed between the two strikes (~1997 for
    this construction).
    """
    return [
        _quote(1950.0, OptionType.CALL, open_interest=400),
        _quote(2050.0, OptionType.PUT, open_interest=400),
    ]


def test_two_sided_book_flip_inside_grid():
    """A two-sided book flips the profile sign -> zero_gamma is a float strictly
    inside the grid and bracketed between the call (1950) and put (2050) strikes."""
    snap = _engine()._calculate_from_chain(_chain(_two_sided_book()), now=NOW)
    zg = snap["zero_gamma"]
    assert isinstance(zg, float)
    assert GRID_LO < zg < GRID_HI
    # Construction implies the crossing sits between the two strikes.
    assert 1950.0 < zg < 2050.0


def test_two_crossings_returns_nearest_spot_not_first():
    """With two sign flips inside the grid, the crossing NEAREST spot wins (not first).

    A call hump at spot flanked by two put strikes makes the net negative at both grid
    edges and positive in the middle -> two crossings. Construction (verified against
    the profile): put 1960 OI800, call 2000 OI1500, put 2050 OI800 cross near 1918 and
    2048, both bracketing spot 2000. The nearer is ~2048 (|2048-2000|=48) vs the first
    at ~1918 (|1918-2000|=82). A first-crossing bug would return ~1918, so asserting
    the value sits above spot and inside (spot, upper-put-strike) pins nearest-selection.

    NOTE: the sprint repro strikes (1920/1990/2080) yield only ONE in-grid crossing and
    cannot discriminate; these strikes are tuned so BOTH flips land strictly inside the
    1900..2100 grid while keeping the same call-flanked-by-puts shape.
    """
    snap = _engine()._calculate_from_chain(
        _chain(
            [
                _quote(1960.0, OptionType.PUT, open_interest=800),
                _quote(2000.0, OptionType.CALL, open_interest=1500),
                _quote(2050.0, OptionType.PUT, open_interest=800),
            ]
        ),
        now=NOW,
    )
    zg = snap["zero_gamma"]
    assert isinstance(zg, float)
    # Nearest crossing is the upper one: above spot and below the upper put strike.
    assert SPOT < zg < 2050.0
    # The lower crossing (~1918) is the FIRST; selecting it would land below spot.
    assert zg > SPOT


def test_monotonic_book_returns_none():
    """An all-call OI-backed chain is positive at every grid level (calls only push
    the net up), so the profile never crosses -> zero_gamma is None, not 0.0."""
    snap = _engine()._calculate_from_chain(
        _chain(
            [
                _quote(1980.0, OptionType.CALL, open_interest=300),
                _quote(2020.0, OptionType.CALL, open_interest=300),
            ]
        ),
        now=NOW,
    )
    assert snap["zero_gamma"] is None


def test_quotes_missing_iv_or_weight_skipped():
    """Non-contributing quotes are excluded so no crossing survives.

    Case A (iv=None): the would-be-crossing put carries iv=None, so it is dropped
    from contribs; only the OI-backed call remains -> monotone -> None.

    Case B (weight 0): the would-be-crossing put is DTE20 with OI=0. The OI-backed
    call (OI=400) makes the structural OI-availability share 400/450 == 0.889 >= 0.20,
    so the valve does NOT fire and OI-strict zeroes the put -> only the call
    contributes -> monotone -> None.
    """
    case_a = _engine()._calculate_from_chain(
        _chain(
            [
                _quote(1950.0, OptionType.CALL, open_interest=400),
                _quote(2050.0, OptionType.PUT, open_interest=400, iv=None),
            ]
        ),
        now=NOW,
    )
    assert case_a["zero_gamma"] is None

    case_b = _engine()._calculate_from_chain(
        _chain(
            [
                _quote(1980.0, OptionType.CALL, open_interest=400),
                _quote(2050.0, OptionType.PUT, open_interest=0, volume=50),
            ]
        ),
        now=NOW,
    )
    assert case_b["zero_gamma"] is None


def test_profile_uses_post_valve_weight_not_volume():
    """The profile must consume the FINAL (post-valve) weight, not pre-valve volume.

    A DTE2 book where the OI=0 put's volume RIVALS the call's OI: call OI=1500/vol=0,
    put OI=0/vol=1500. The DTE>=2 structural OI share is 1500/(1500+1500) == 0.50 >=
    0.20, so the valve does NOT fire and the OI-strict rule zeroes the put's weight.
    With the put at weight 0 only the call contributes -> monotone -> zero_gamma None.

    If the profile were instead fed the pre-valve volume (1500) for the put, the two
    sides would balance and the net WOULD cross (~2004), yielding a non-None level.
    Asserting None therefore fails the pre-valve-weight mutation. Unlike case_b above,
    the put volume here equals the call OI, so the discriminator cannot be carried by
    the call simply dwarfing the put.
    """
    exp_dte2 = datetime(2026, 6, 7, 18, 0, tzinfo=timezone.utc)

    def _q2(strike: float, option_type: OptionType, *, open_interest: int, volume: int) -> OptionQuote:
        return OptionQuote(
            symbol=f"OG{'C' if option_type is OptionType.CALL else 'P'}{int(strike)}",
            underlying="GC",
            strike=strike,
            expiration=exp_dte2,
            option_type=option_type,
            bid=10.0,
            ask=11.0,
            volume=volume,
            open_interest=open_interest,
            timestamp=NOW,
            gamma=0.01,
            iv=0.20,
        )

    snap = _engine()._calculate_from_chain(
        _chain(
            [
                _q2(1960.0, OptionType.CALL, open_interest=1500, volume=0),
                _q2(2050.0, OptionType.PUT, open_interest=0, volume=1500),
            ]
        ),
        now=NOW,
    )
    assert snap["gex_basis"] == "oi"
    assert snap["zero_gamma"] is None


def test_bucket_inherits_profile():
    """The "all" bucket re-runs _calculate_from_chain over every quote, so its
    snapshot's zero_gamma equals the standalone top-level crossing (float, inside)."""
    engine = _engine()
    chain = _chain(_two_sided_book())

    standalone = engine._calculate_from_chain(chain, now=NOW)
    assert isinstance(standalone["zero_gamma"], float)

    buckets = engine._compute_buckets(chain, NOW)
    assert buckets["all"]["snapshot"]["zero_gamma"] == standalone["zero_gamma"]


def test_no_crossing_returns_none_not_zero():
    """The n/a contract: when there is no crossing the value is the None sentinel,
    never a 0.0 float that the prompt would mis-render as a real $0.00 flip level."""
    snap = _engine()._calculate_from_chain(
        _chain([_quote(1980.0, OptionType.CALL, open_interest=500)]),
        now=NOW,
    )
    zg = snap["zero_gamma"]
    assert zg is None
    # Guard against the failure mode the sentinel exists to prevent: a 0.0 float
    # would be "is None"-false but render as a real $0.00 flip level downstream.
    assert not isinstance(zg, float)


def test_profile_applies_sub_hour_time_floor():
    """The profile floors per-contrib T at MIN_TIME_TO_EXPIRY_YEARS (one hour).

    The same two-sided book valued at 2 minutes and at 1 hour to expiry must yield the
    IDENTICAL zero_gamma, because both raw T values floor to one hour before the gamma
    surface is built. Both books expire same-day (DTE0) so the weight rule is identical
    (volume preferred); volume is supplied so the only variable across the two is T.

    If the floor were dropped in the profile, the 2-minute book's spiked near-expiry
    gamma collapses the crossing (returns None here) while the 1-hour book still
    crosses, so the two would differ. Asserting equality fails that floor-drop mutation.
    The enrich_quote floor tests do not cover this path (the feed provides greeks, so no
    enrichment runs and the profile is the only place the floor is exercised).
    """

    def _book(expiration: datetime) -> list[OptionQuote]:
        # DTE0 -> volume preferred; equal volumes keep weight identical across books.
        return [
            OptionQuote(
                symbol="OGC1950",
                underlying="GC",
                strike=1950.0,
                expiration=expiration,
                option_type=OptionType.CALL,
                bid=10.0,
                ask=11.0,
                volume=400,
                open_interest=0,
                timestamp=NOW,
                gamma=0.01,
                iv=0.20,
            ),
            OptionQuote(
                symbol="OGP2050",
                underlying="GC",
                strike=2050.0,
                expiration=expiration,
                option_type=OptionType.PUT,
                bid=10.0,
                ask=11.0,
                volume=400,
                open_interest=0,
                timestamp=NOW,
                gamma=0.01,
                iv=0.20,
            ),
        ]

    two_min = _engine()._calculate_from_chain(_chain(_book(NOW + timedelta(minutes=2))), now=NOW)
    one_hour = _engine()._calculate_from_chain(_chain(_book(NOW + timedelta(hours=1))), now=NOW)
    assert isinstance(one_hour["zero_gamma"], float)
    assert two_min["zero_gamma"] == one_hour["zero_gamma"]
