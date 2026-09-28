"""WP8 — ES / NQ ProductSpec, symbology, draft template + profile, and Δ3.

Covers:
  * the ES/NQ instrument facts + prose transcribed from the calibration plans /
    prompt-pack §2.1;
  * the CBOE analytics options arm carrying the CME Rithmic UOA source (§5.7);
  * the EquityIndexOptionSymbology grammar (real probed roots; micros excluded);
  * the CME equity market-hours halt (16:15–16:30 ET) via extra_breaks;
  * Δ3 — GC.reference_price refreshed 3400.0 → 4185.0 → 4585.0 (spec field, not
    in the golden config fixture; the second refresh is the soak-start one, D317);
  * the draft template / profile files load + validate.
"""

from __future__ import annotations

import os
from datetime import datetime, time, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from booksmart.config import load_heatmap_config
from booksmart.core.contract_calendar import EquityIndexContractCalendar
from booksmart.products import (
    ES,
    GC,
    NQ,
    CboeIndexOptionsSpec,
    EquityIndexOptionSymbology,
    RithmicOptionsSpec,
    get_product,
    get_product_by_root,
)
from booksmart.products.profiles import load_profile
from booksmart.products.templates import load_product_template, load_template

_ET = ZoneInfo("America/New_York")



def test_delta3_gc_reference_price_refreshed():
    """GC reference price is the soak-start 4585.0 refresh (D317).

    Both retired values are pinned as NOT the answer. This field is the spot
    the options snapshot ships whenever no fresh BBO exists, so a stale value
    is a wrong spot fed to every options analytic for as long as the chain is
    dark: 4185.0 was 8.7% under the measured GCZ6 4584.40 on 2026-08-20.
    """
    assert GC.reference_price == 4585.0
    assert GC.reference_price != 4185.0
    assert GC.reference_price != 3400.0


def test_delta3_flows_to_options_spot_fallback_and_synthetic_base():
    """Both consumers read GC.reference_price, so the Δ3 refresh propagates."""
    from booksmart.feeds.simulator.synthetic_feed import SyntheticConfig
    from booksmart.options.feeds.nats_options_feed import NatsOptionsFeed

    assert SyntheticConfig().base_price == 4585.0
    assert NatsOptionsFeed._SPOT_FALLBACK["GC"] == 4585.0



def test_es_instrument_facts():
    assert (ES.product_id, ES.root_symbol, ES.exchange) == ("ES", "ES", "CME")
    assert ES.tick_size == 0.25
    assert ES.tick_value == 12.50
    assert ES.contract_multiplier == 50
    assert ES.price_decimals == 2
    assert ES.unit_label == "index points"
    assert ES.reference_price == 7675.0
    assert isinstance(ES.calendar, EquityIndexContractCalendar)
    assert ES.calendar.root == "ES" and ES.calendar.exchange == "CME"
    # Plan 1 H3 gate: 5m drift rung from the da10c4f CDF seed ladder.
    assert ES.emission_entry_distance_pts == 10.0


def test_nq_instrument_facts():
    assert (NQ.product_id, NQ.root_symbol, NQ.exchange) == ("NQ", "NQ", "CME")
    assert NQ.tick_size == 0.25
    assert NQ.tick_value == 5.00
    assert NQ.contract_multiplier == 20
    assert NQ.price_decimals == 2
    assert NQ.unit_label == "index points"
    assert NQ.reference_price == 29300.0
    assert isinstance(NQ.calendar, EquityIndexContractCalendar)
    assert NQ.calendar.root == "NQ" and NQ.calendar.exchange == "CME"
    # Plan 1 H3 gate: 5m drift rung from the da10c4f CDF seed ladder.
    assert NQ.emission_entry_distance_pts == 70.0


def test_es_nq_registered():
    assert get_product("ES") is ES
    assert get_product("NQ") is NQ
    assert get_product_by_root("ES") is ES
    assert get_product_by_root("NQ") is NQ


def test_prose_transcribed_from_pack():
    assert ES.prose.noun == "E-mini S&P 500 futures (ES)"
    assert ES.prose.noun_exchange == "E-mini S&P 500 futures (ES, CME)"
    assert ES.prose.noun_hyphen == "E-mini S&P 500 (ES)"
    assert ES.prose.frame_descriptor == "CME E-mini S&P 500 futures"
    assert (
        ES.prose.frame_tick_line
        == "tick_size: 0.25 index points, 12.50 USD per tick per contract"
    )
    assert ES.prose.vocab_tokens == ("cme", "equities", "index", "spx")

    assert NQ.prose.noun == "E-mini Nasdaq-100 futures (NQ)"
    assert NQ.prose.noun_exchange == "E-mini Nasdaq-100 futures (NQ, CME)"
    assert NQ.prose.noun_hyphen == "E-mini Nasdaq-100 (NQ)"
    assert NQ.prose.frame_descriptor == "CME E-mini Nasdaq-100 futures"
    assert (
        NQ.prose.frame_tick_line
        == "tick_size: 0.25 index points, 5.00 USD per tick per contract"
    )
    assert NQ.prose.vocab_tokens == ("cme", "nasdaq", "index", "ndx")


# ── Market hours: the 16:15–16:30 ET equity-futures halt ─────────────────────


def test_equity_halt_closes_market():
    """The market is closed during the 16:15–16:30 ET halt, open just outside it."""
    for spec in (ES, NQ):
        mh = spec.market_hours
        assert mh.extra_breaks == ((time(16, 15), time(16, 30)),)
        # Wednesday 16:20 ET — inside the halt.
        halt = datetime(2026, 3, 18, 16, 20, tzinfo=_ET)
        assert mh.is_open(halt) is False
        # A halt is a routine break, NOT a broadcast-worthy closure.
        assert mh.get_closure_reason(halt) is None
        # 16:10 and 16:35 ET (Wed) — open, halt not in effect.
        assert mh.is_open(datetime(2026, 3, 18, 16, 10, tzinfo=_ET)) is True
        assert mh.is_open(datetime(2026, 3, 18, 16, 35, tzinfo=_ET)) is True


def test_daily_break_still_applies():
    """The 17:00–18:00 ET maintenance break still closes the market."""
    assert ES.market_hours.is_open(datetime(2026, 3, 18, 17, 30, tzinfo=_ET)) is False


def test_market_phase_separates_a_scheduled_break_from_a_closure():
    """#112 — the wire tristate: a routine halt is ``break``, never ``closed``.

    The whole point of the state is that a trader can tell "the exchange is on a
    15-minute timer" from "this page has stopped working", so every window that is
    NOT open is asserted here, not just the halt.
    """
    for spec in (ES, NQ):
        mh = spec.market_hours
        # Wed 16:10 ET — trading.
        assert mh.market_phase(datetime(2026, 3, 18, 16, 10, tzinfo=_ET)) == "open"
        # Wed 16:20 ET — inside the equity-futures halt.
        assert mh.market_phase(datetime(2026, 3, 18, 16, 20, tzinfo=_ET)) == "break"
        # Wed 17:30 ET — the daily maintenance break is ALSO a break, not a closure.
        assert mh.market_phase(datetime(2026, 3, 18, 17, 30, tzinfo=_ET)) == "break"
        # Sat 21 Mar / Mon 25 May (Memorial Day) — extended closures.
        assert mh.market_phase(datetime(2026, 3, 21, 12, 0, tzinfo=_ET)) == "closed"
        assert mh.market_phase(datetime(2026, 5, 25, 12, 0, tzinfo=_ET)) == "closed"
        # Fri 17:30 ET — the weekend outranks the maintenance window it overlaps.
        assert mh.market_phase(datetime(2026, 3, 20, 17, 30, tzinfo=_ET)) == "closed"


def test_market_phase_reads_the_product_spec_not_a_hardcoded_halt():
    """CONTROL: GC has no ``extra_breaks``, so 16:20 ET is an ordinary open minute.

    Pins that ``market_phase`` is derived from THIS product's calendar. A hardcoded
    16:15–16:30 window — the failure mode #112 exists to rule out — would break GC's
    gold session here while every ES/NQ assertion above still passed.
    """
    assert GC.market_hours.extra_breaks == ()
    assert GC.market_hours.market_phase(datetime(2026, 3, 18, 16, 20, tzinfo=_ET)) == "open"
    # GC still keeps the maintenance break and the weekend.
    assert GC.market_hours.market_phase(datetime(2026, 3, 18, 17, 30, tzinfo=_ET)) == "break"
    assert GC.market_hours.market_phase(datetime(2026, 3, 21, 12, 0, tzinfo=_ET)) == "closed"


def test_break_resumes_at_is_the_end_of_the_break_in_progress():
    """#112 — the resume instant the client renders, in UTC, only during a break."""
    mh = ES.market_hours
    # The halt ends at 16:30 ET = 20:30 UTC (EDT on 18 Mar 2026).
    assert mh.break_resumes_at(datetime(2026, 3, 18, 16, 20, tzinfo=_ET)) == datetime(
        2026, 3, 18, 20, 30, tzinfo=timezone.utc
    )
    # The maintenance break ends at 18:00 ET = 22:00 UTC.
    assert mh.break_resumes_at(datetime(2026, 3, 18, 17, 30, tzinfo=_ET)) == datetime(
        2026, 3, 18, 22, 0, tzinfo=timezone.utc
    )
    # Open, weekend and holiday all have no break in progress → no resume time.
    assert mh.break_resumes_at(datetime(2026, 3, 18, 16, 10, tzinfo=_ET)) is None
    assert mh.break_resumes_at(datetime(2026, 3, 21, 12, 0, tzinfo=_ET)) is None
    assert mh.break_resumes_at(datetime(2026, 5, 25, 12, 0, tzinfo=_ET)) is None
    # Friday 17:30 ET is the weekend, not a break — a resume time there would tell the
    # trader the market comes back at 18:00 on a night it does not.
    assert mh.break_resumes_at(datetime(2026, 3, 20, 17, 30, tzinfo=_ET)) is None


def test_open_since_is_the_instant_the_current_open_run_began():
    """#150 R2: how long the market has been open, which the stale-feed gate needs.

    The gate is a single instantaneous sample of tick age taken at a slot
    boundary, and a scheduled break leaves the tape legitimately silent for the
    whole break. Measured at the 22:00 UTC reopen: a full-break age of 3535 to
    3653 s was present on 14 of 20 product-days. Without this, the first slot
    after every break is declined, roughly 25 times a week across three products.
    """
    mh = ES.market_hours
    # Wed 16:35 ET, five minutes after the equity halt lifts at 16:30.
    assert mh.open_since(datetime(2026, 3, 18, 16, 35, tzinfo=_ET)) == datetime(
        2026, 3, 18, 20, 30, tzinfo=timezone.utc
    )
    # Wed 18:05 ET, five minutes after the maintenance break lifts at 18:00.
    assert mh.open_since(datetime(2026, 3, 18, 18, 5, tzinfo=_ET)) == datetime(
        2026, 3, 18, 22, 0, tzinfo=timezone.utc
    )
    # Wed 16:10 ET is BEFORE the halt, so the run reaches back past it to the
    # previous evening's reopen, not to anything earlier today.
    assert mh.open_since(datetime(2026, 3, 18, 16, 10, tzinfo=_ET)) == datetime(
        2026, 3, 17, 22, 0, tzinfo=timezone.utc
    )
    # The Sunday reopen, which is the case the None arm of the gate turns on.
    assert mh.open_since(datetime(2026, 3, 22, 18, 5, tzinfo=_ET)) == datetime(
        2026, 3, 22, 22, 0, tzinfo=timezone.utc
    )
    # Not open, so there is no run to measure: halt, maintenance break, weekend,
    # holiday.
    assert mh.open_since(datetime(2026, 3, 18, 16, 20, tzinfo=_ET)) is None
    assert mh.open_since(datetime(2026, 3, 18, 17, 30, tzinfo=_ET)) is None
    assert mh.open_since(datetime(2026, 3, 21, 12, 0, tzinfo=_ET)) is None
    assert mh.open_since(datetime(2026, 5, 25, 12, 0, tzinfo=_ET)) is None


def test_open_since_reads_this_product_calendar_not_a_hardcoded_halt():
    """CONTROL: GC has no equity halt, so 16:35 ET is mid-run, not a fresh reopen.

    Same shape as the ``market_phase`` control above, and it earns its place for
    the same reason: a hardcoded 16:15-16:30 window would report a 16:30 reopen
    for gold, and every ES assertion in the test above would still pass.
    """
    assert GC.market_hours.extra_breaks == ()
    assert GC.market_hours.open_since(
        datetime(2026, 3, 18, 16, 35, tzinfo=_ET)
    ) == datetime(2026, 3, 17, 22, 0, tzinfo=timezone.utc)


# ── Options arm (CBOE analytics) + CME UOA source (§5.7) ─────────────────────


def test_es_options_is_cboe_spx_analytics():
    opt = ES.options
    assert isinstance(opt, CboeIndexOptionsSpec)
    assert opt.underlying_symbol == "ES"
    assert opt.endpoint_path == "delayed_quotes/options/_SPX.json"
    assert opt.rth_only is False  # near-24×5 GTH
    assert opt.strike_band_pct == 0.04
    assert opt.max_days_to_expiry == 45
    assert opt.poll_minutes == 10


def test_nq_options_is_cboe_ndx_analytics_rth_only():
    opt = NQ.options
    assert isinstance(opt, CboeIndexOptionsSpec)
    assert opt.underlying_symbol == "NQ"
    assert opt.endpoint_path == "delayed_quotes/options/_NDX.json"
    assert opt.rth_only is True  # NDX options RTH only


def test_uoa_source_carries_cme_rithmic_tap():
    for spec, root in ((ES, "ES"), (NQ, "NQ")):
        src = spec.options.uoa_source
        assert isinstance(src, RithmicOptionsSpec)
        assert src.underlying == root
        assert src.exchange == "CME"
        assert isinstance(src.symbology, EquityIndexOptionSymbology)


def test_es_uoa_roots_are_full_size_probed_set():
    src = ES.options.uoa_source
    assert src.monthly_roots == ("ES",)
    # EW + EW1..EW4 + E{1..5}{A..D} dailies = 25 weekly/daily roots (micros excluded).
    assert len(src.weekly_roots) == 25
    assert set(src.weekly_roots) >= {"EW", "EW1", "EW4", "E1A", "E5D"}
    assert "MES" not in src.monthly_roots and "MES" not in src.weekly_roots


def test_nq_uoa_roots_are_full_size_probed_set():
    src = NQ.options.uoa_source
    assert src.monthly_roots == ("NQ",)
    assert src.weekly_roots == ("QN1", "QN2", "QN3", "QN4")
    assert "MNQ" not in src.monthly_roots and "MNQ" not in src.weekly_roots


# ── EquityIndexOptionSymbology grammar (probe 2026-07-10) ─────────────────────


def test_symbology_parses_probed_forms():
    sym = ES.options.uoa_source.symbology
    # Monthly.
    p = sym.parse("ESH7 C1100")
    assert p == {
        "month": 3, "year_digit": 7, "option_type": "CALL",
        "strike": 1100.0, "is_weekly": False, "week": None,
    }
    # Friday weekly.
    assert sym.parse("EW3F7 C3000")["is_weekly"] is True
    assert sym.parse("EW3F7 C3000")["week"] == 3
    # Daily (E{week}{day}); put.
    d = sym.parse("E1AN6 P4400")
    assert d["option_type"] == "PUT" and d["is_weekly"] is True and d["week"] == 1
    # NQ weekly.
    nsym = NQ.options.uoa_source.symbology
    assert nsym.parse("QN2N6 C20500")["strike"] == 20500.0


def test_symbology_excludes_micros_and_foreign_roots():
    sym = ES.options.uoa_source.symbology
    assert sym.parse("MESU6 C10000") is None  # micro ES — excluded
    assert sym.parse("OGQ6 C2650") is None     # GC root — foreign
    assert sym.parse("NQH7 C10000") is None     # NQ root under the ES grammar
    assert sym.parse("garbage") is None
    assert sym.parse("ESH7C1100") is None       # no space — rejected
    nsym = NQ.options.uoa_source.symbology
    assert nsym.parse("MNQU6 C10000") is None    # micro NQ — excluded
    assert nsym.parse("ESH7 C1100") is None       # ES root under the NQ grammar


def test_symbology_standalone_construction():
    """The grammar object is constructable independently of a spec."""
    sym = EquityIndexOptionSymbology(monthly_roots=("ES",), weekly_roots=("EW1",))
    assert sym.parse("EW1M6 C5000")["week"] == 1
    assert sym.parse("EWM6 C5000") is None  # EW not in this weekly set


# ── Draft template + profile load ────────────────────────────────────────────


def test_draft_templates_load():
    for path, brief in (
        ("config/templates/es-draft.yaml", "S&P 500 MARKET BRIEF"),
        ("config/templates/nq-draft.yaml", "NASDAQ 100 MARKET BRIEF"),
    ):
        t = load_template(path)
        assert t.meta["status"] == "draft"
        assert t.ai.brief_title == brief
        # Extended sections wired in (cob/tier + heatmap extensions).
        assert t.cob is not None and t.tier is not None
        assert t.heatmap.block_min_size is not None
        # killzones dropped (OD-1) → no such section on the schema at all.
        assert not hasattr(t, "killzones")


def test_es_template_key_values():
    t = load_template("config/templates/es-draft.yaml")
    assert t.absorption.trigger_volume == 500
    assert t.svi.bucket_volume == 4000
    assert t.large_trades.threshold_contracts == 25  # was 100 — #143/D162
    assert t.heatmap.cluster_ticks == 16
    assert t.uoa.block_premium_usd == {"min": 100000, "extreme": 2000000}
    assert t.uoa.options_adv_seed_per_strike == 500
    assert t.options_engine.fetch_interval_min == 10
    assert t.bias_tracker.price_tolerance_ticks == 2


def test_nq_template_key_values():
    t = load_template("config/templates/nq-draft.yaml")
    assert t.absorption.trigger_volume == 100
    assert t.svi.bucket_volume == 1500
    assert t.large_trades.threshold_contracts == 15
    assert t.heatmap.cluster_ticks == 60
    assert t.uoa.block_premium_usd == {"min": 150000, "extreme": 3000000}
    assert t.uoa.options_adv_seed_per_strike == 50
    assert t.bias_tracker.price_tolerance_ticks == 12


def test_options_poll_phase_offset_separates_es_and_nq():
    """ES and NQ are the two polling (CBOE) products and boot together, so they must
    not share a poll phase — see ``options_fetch`` in main.py.

    Resolved THROUGH THE PROFILE, deliberately. An earlier version of this test read
    ``{product}-default.yaml`` directly and passed while the live NQ process still
    polled on phase 0: ``main.py`` builds its template from ``profile.instance.template``,
    which for ES/NQ is the ``-draft.yaml`` file, whereas ``-default.yaml`` is a generated
    copy that only ``load_product_template`` (prompt_builder) reads. Asserting on the
    file the runtime does NOT read is how a config fix ships inert, so the test starts
    from the same place the process does.
    """
    es = load_template(load_profile("config/profiles/es-draft.yaml").instance.template)
    nq = load_template(load_profile("config/profiles/nq-draft.yaml").instance.template)

    assert es.options_engine.fetch_phase_offset_min is None  # ES holds phase 0
    assert nq.options_engine.fetch_phase_offset_min == 10


def test_load_product_template_returns_what_the_runtime_runs_on():
    """One template per product, and it is the one the profile selects.

    ``load_product_template`` is the default the prompt builder falls back to when
    nobody hands it a template, which is every specialist prompt. It resolved
    ``{product}-default.yaml`` while ``main.py`` resolved ``profile.instance.template``,
    so for ES and NQ the renderer and the runtime read two different files and any
    template-derived number in a prompt could state a value the code does not use.

    This replaces a test that pinned the two sections somebody remembered to
    hand-sync between the copy and the draft. A per-section list goes stale one key
    at a time, which is exactly what happened; the whole template is the only
    version that cannot.
    """
    for product, profile in (
        ("GC", "config/profiles/gc.yaml"),
        ("ES", "config/profiles/es-draft.yaml"),
        ("NQ", "config/profiles/nq-draft.yaml"),
    ):
        runtime = load_template(load_profile(profile).instance.template)
        assert load_product_template(get_product(product)) == runtime, product


def test_the_active_profile_wins_over_the_shipped_default(tmp_path, monkeypatch):
    """A process that names a profile gets THAT profile's template, not a guess.

    The named profile has to point somewhere the shipped one does not, or the two
    resolution paths agree and the test passes whichever one runs. So this writes a
    profile for ES naming GC's template — a combination nobody would ship, chosen
    because it is the only way the assertion can tell the branches apart.
    """
    text = Path("config/profiles/es-draft.yaml").read_text(encoding="utf-8")
    profile = tmp_path / "es-odd.yaml"
    profile.write_text(
        text.replace(
            "template: config/templates/es-draft.yaml",
            "template: config/templates/gc-default.yaml",
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("BOOKSMART_PROFILE", str(profile))

    resolved = load_product_template(get_product("ES"))
    assert resolved == load_template("config/templates/gc-default.yaml")
    assert resolved != load_template("config/templates/es-draft.yaml")


def _live_marker_threshold(profile: str, monkeypatch) -> int:
    """Resolve ``marker_threshold`` the way the running process does.

    Two hops, both of which have hidden a config change before: ``main.py``
    builds the live object with ``load_heatmap_config(analysis_template, ...)``
    and ``_pick`` resolves env > template > dataclass default, so a template
    read on its own is one layer short; and the ES process reads the template
    its profile names, not one guessed from the product id.

    ``HEATMAP_`` is scrubbed, which is not determinism: ``HeatmapSettings``
    declares ``env_file=".env"`` and ``.env.example`` ships a ``HEATMAP_``
    block, so a developer's copy would win. An override in the deployed
    ``.env.prod`` would win too and no unit test can see it; the deploy-time
    redacted grep is what covers that (D151).
    """
    for key in list(os.environ):
        if key.startswith("HEATMAP_"):
            monkeypatch.delenv(key, raising=False)
    template = load_template(load_profile(profile).instance.template)
    return load_heatmap_config(template).marker_threshold


def test_es_marker_threshold_is_not_arithmetically_unfireable(monkeypatch):
    """#121/D149: ES emitted no depth markers at all, and the census found 406
    of 406 accumulators suppressed with ``markers_emitted: 0``.

    ``gross_impact`` sums ``|net_impact|`` over the same dict a marker fires off
    a single level of, and every term is non-negative, so a threshold above a
    window's gross impact cannot fire that window. The census measured
    568 / 291 / 951 / 239 against a threshold of 500, which is where 239 is from.

    NECESSARY ONLY, as the name says: 238 would satisfy it and leave ES almost
    as dark. A sample minimum over n=4, so more data only tightens it; a later
    72-window sample gives min gross 9. Sufficiency is checked live (D149).

    ``<=`` rather than ``<`` because ``dynamics.py`` suppresses on
    ``abs(...) < threshold``, so 239 is fireable in a 239-gross window.
    """
    assert _live_marker_threshold("config/profiles/es-draft.yaml", monkeypatch) <= 239


def test_es_marker_threshold_shares_nqs_scaling_family(monkeypatch):
    """The cause under D149 was a scaling-family mis-assignment, still legible
    in the config comments: ES carried ``[depth family; L band 250-1000]`` where
    NQ carried ``[depth-ratio; L band 20-60]``. One indicator, two ladders.

    The 3.01x anchor is the MEDIAN per-window per-level impact, measured on two
    independent samples (D149). Not the pooled mean, which reads 4.85x off one
    11,383-gross window, and never the emitted-marker sample, which is truncated
    at each product's own threshold and cannot produce a ratio at all.

    Pin the ratio rather than the number: a re-derivation that puts ES back on
    the depth family fails here and names it, where ``== 90`` would only say it
    moved. GC is the trap, on a more permissive rung than either (D149). The
    band is not independent of the guard above: at NQ 30 it admits ES in
    [60, 135], inside the 239 bound, so that bound backstops NQ moving.
    """
    es = _live_marker_threshold("config/profiles/es-draft.yaml", monkeypatch)
    nq = _live_marker_threshold("config/profiles/nq-draft.yaml", monkeypatch)
    ratio = es / nq

    assert 2.0 <= ratio <= 4.5, (
        f"ES {es} / NQ {nq} = {ratio:.1f}x against a measured median per-level 3.01x: "
        "one of the "
        "two has moved off the shared depth-ratio ladder. NQ is itself [L->soak] with a "
        "documented 20-60 band, so check which value changed before assuming it was ES"
    )


def _live_min_cluster_volume(profile: str, monkeypatch) -> int:
    """Resolve ``min_cluster_volume`` the way the running process does — same two hops,
    and the same reason, as ``_live_marker_threshold`` above."""
    for key in list(os.environ):
        if key.startswith("HEATMAP_"):
            monkeypatch.delenv(key, raising=False)
    template = load_template(load_profile(profile).instance.template)
    return load_heatmap_config(template).min_cluster_volume


def test_es_min_cluster_volume_shares_nqs_depth_ladder(monkeypatch):
    """ES shipped ``min_cluster_volume: 500`` under the same "depth family"
    mis-assignment D149 unpicked one field over. ``clustering.py`` gates a zone
    on ``avg_total_volume >= min_cluster_volume``, so at 500 an ES level had to
    carry 100x GC's volume to be a persistent zone at all.

    The obvious anchor is the wrong one: D149 measured GC on a more permissive
    depth rung than either ES or NQ, so GC cannot anchor this field and the
    guard is a ratio against NQ, which can.

    This pins the ES/NQ leg specifically, which is now load-bearing rather than
    stylistic. D168 shipped 45 on two methods agreeing to 1%; D315 measured that
    pair coming apart, the ES/NQ leg holding at 3.06 where the ES/GC L1-touch
    leg nearly doubled. Anchoring on the leg that moved would imply 86 and
    redden this guard, so 45 stands as a decision rather than an omission.
    """
    es = _live_min_cluster_volume("config/profiles/es-draft.yaml", monkeypatch)
    nq = _live_min_cluster_volume("config/profiles/nq-draft.yaml", monkeypatch)
    ratio = es / nq

    assert 2.0 <= ratio <= 4.5, (
        f"ES {es} / NQ {nq} = {ratio:.1f}x against a measured median per-level 3.01x: one "
        "of the two has left the shared depth ladder. Anchoring ES on GC instead is the "
        "known wrong move — D149 measured GC on a more permissive rung than either "
        "product — so a re-derivation that reaches for GC lands here"
    )


def test_es_print_threshold_shares_nqs_notional_parity_family(monkeypatch):
    """#143/D162: ES shipped ``threshold_contracts: 100`` under a comment
    claiming the p99.75-of-prints rule. That rule actually gives ES 10, so the
    shipped 100/20/15 were notional-parity values wearing a percentile label,
    and only ES was derived wrong.

    Parity is a contract-notional ratio, so it inverts the count: one NQ
    contract is worth 1.49x one ES contract (D162), so parity wants ES to
    require about 1.49x as MANY contracts as NQ. The shipped 25 sits at 1.67.

    Pin the RATIO, not the number: the snapshot in ``test_es_template_key_values``
    is the test a future pass WILL update to whatever it re-derived, so it
    cannot be the guard, and reverting ES to 100 with that snapshot updated
    leaves this the only failure. The lower bound is structural: below 1.0 ES
    would demand fewer contracts than NQ while each is worth less.
    """
    es = load_template(load_profile("config/profiles/es-draft.yaml").instance.template)
    nq = load_template(load_profile("config/profiles/nq-draft.yaml").instance.template)
    es_n = es.large_trades.threshold_contracts
    nq_n = nq.large_trades.threshold_contracts
    ratio = es_n / nq_n

    assert 1.0 <= ratio <= 2.25, (
        f"ES {es_n} / NQ {nq_n} = {ratio:.2f}x against a measured notional-parity ratio "
        "of 1.49x: one of the two has left the notional-parity family. A percentile-of-"
        "prints reading gives ES 10 and NQ 6 — if this ratio has blown out, check "
        "whether the derivation reverted to the percentile label the comments used to "
        "carry (D162)"
    )


def test_draft_profiles_load_live_uoa_on():
    """Both drafts are live, and route exactly the five categories GC routes.

    ``news`` stays ``fetch`` on purpose: topic 6 is shared by all three products
    and GC already broadcasts there, so flipping these would triplicate news.
    ``monitoring_critical`` is shared the same way, and carries CRITICALs only.
    """
    es = load_profile("config/profiles/es-draft.yaml").instance
    assert es.product == "ES" and es.mode == "live"
    assert es.delivery.chat_id == "-1004419477368"
    assert es.delivery.tag_messages is True
    assert es.delivery.threads == {
        "briefs": 2,
        "signals": 4,
        "news": 6,
        "monitoring": 1,
        "monitoring_critical": 24088,
    }
    assert es.features.options is True
    assert es.features.news == "fetch"
    assert es.features.uoa is True
    assert es.features.cross_context == ("NQ",)
    assert es.features.emission_decision == "enforce"
    assert es.features.archetype_construction == "shadow"

    nq = load_profile("config/profiles/nq-draft.yaml").instance
    assert nq.product == "NQ" and nq.mode == "live"
    assert nq.delivery.chat_id == "-1004419477368"
    assert nq.delivery.tag_messages is True
    assert nq.delivery.threads == {
        "briefs": 8,
        "signals": 10,
        "news": 6,
        "monitoring": 1,
        "monitoring_critical": 24088,
    }
    assert nq.features.options is True
    assert nq.features.news == "fetch"
    assert nq.features.uoa is True
    assert nq.features.cross_context == ("ES",)
    assert nq.features.emission_decision == "enforce"
    assert nq.features.archetype_construction == "shadow"
