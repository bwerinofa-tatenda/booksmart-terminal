# Golden config snapshot: scope and authorized moves

`tests/fixtures/golden_config_gc.json` is WRITE-ONCE, and
`tests/test_config_golden_snapshot.py` refuses any diff against it. A failure is
a stop-on-contradiction rather than a stale fixture: a GC config value moved and
nobody wrote down why. This page is the "documented" half of that rule, and the
whole of it is below, verbatim.

**A value may move, but the move is APPENDED here first**, with the measurement
behind it and the test that pins the new value. Never rewrite an entry. Some
retired numbers survive nowhere else, which authorized move 7 says in as many
words about the pre-move absorption bands.

⚠️ **Re-baselining is not an authorized move.** Moving the fixture to agree with
a value that already shipped, leaving the source alone, is the gate measuring
itself. The source of truth moves first and the fixture follows. D396 refused a
re-baseline for that reason and D399 closed it the right way round.

**Where this came from.** It was the module docstring of the test, 167 lines,
which is what the operator's ruling of 2026-08-26 names: a decision log
transcribed inline. Moved under D429 with no text changed. The test keeps the
invariant and a pointer.

⚠️ **Everything below sits between `vale off` and `vale on`.** It is a dated
record moved word for word, so correcting its punctuation would edit history to
please a forward-only linter. **A new entry goes below the `vale on` marker.**

---

<!-- vale off -->

WP0 — golden config snapshot (byte-stable regression guard for GC config).

This test serializes a normalized, sorted-key dict of every GC config *surface*
and compares it to a WRITE-ONCE fixture ``tests/fixtures/golden_config_gc.json``.
The fixture is generated on first run and MUST NEVER CHANGE thereafter: any later
diff is a stop-on-contradiction (a GC config value moved undocumented). See
``tasks/reconciled-plan.md`` §2.2 / §2.4 / §6 (WP0).

### AUTHORIZED MOVES (the "documented" half of that rule — append, never rewrite)

1. 2026-07-29, ``load_large_trade_config.followthrough_5m_threshold`` 500 → 250
   (#120 / D130, operator-approved). The old value was unreachable, not strict:
   0 of 1,046 real alert-anchored 300 s windows over 10 days cleared it on any
   product, because the bar was set at 5× the 1 m bar (linear in window length)
   while the NET quantity it gates grows only ~1.4× from 60 s to 300 s. 250 is
   the measured p99 (239) of that distribution. The dataclass default and
   ``gc-default.yaml`` moved with it — this fixture pins all three equal, so
   they can only move together. Reachability is pinned by
   ``test_large_trade_alerts.py::test_followthrough_5m_bar_is_measured_not_5x_the_1m_bar``.

2. 2026-08-05, ``VolumeProfileConfig.min_occupied_bins`` ADDED at 8
   (operator-approved, ``tasks/va-trigger-state-2026-08-05.md``). A new field,
   not a moved value: nothing already in the fixture changed. It is the
   participation floor under the settled value area. ``compute_value_area``
   expands from the POC across OCCUPIED bins, so with K of them the 70%
   boundary can take at most K distinct values, and below the floor
   ``get_state`` publishes ``None`` instead of a number no consumer can read as
   provisional. 8 is the GC value; ES is 5 and NQ is 6, in their own templates,
   because the bin grid is per product (ES 4.00, GC 2.00, NQ 15.00). The
   dataclass default and ``gc-default.yaml`` carry the same 8, and this
   fixture pins the two equal so they can only move together. The floor is
   pinned by
   ``test_volume_profile_tracker.py::test_get_state_gates_the_estimates_below_the_occupied_bin_floor``
   and the per-product values by
   ``test_volume_profile_tracker.py::test_each_product_template_resolves_its_own_floor``.

3. 2026-08-10, ``load_svi_config.ema_enabled`` false → true (T8, operator-queued,
   ``tasks/todo.md`` T8 / decision D-T8). A moved value, and the one field where
   the "they can only move together" clause did the deciding rather than merely
   describing. ``signed_pressure_ema`` was NULL on 1,503 of 1,503 buckets across
   all three products over seven days: the flag has been False since the field
   was introduced, so the panel value was never low, it had never once been
   computed. Three tests read this key on two different renders — the
   clean-defaults render below calls ``load_svi_config()`` with no template and
   gets the dataclass default, while ``test_analysis_template.py:213`` and
   ``test_session_profile.py:302`` call it with the resolved GC template — and
   one fixture key cannot hold two answers. Enabling on the GC template alone
   would therefore have made this fixture unsatisfiable, which is why the
   dataclass default moved instead and no config surface was added. ``ema_span``
   does not move: it is 12, which is what clears ``__post_init__``'s ``>= 2``
   requirement once the flag is on. The default and the guard are pinned by
   ``test_svi.py::TestSVIConfig::test_default_ema_is_on_with_a_legal_span`` and
   ``::test_ema_span_guard_binds_only_when_the_ema_is_on``, and the resolved
   per-product value by
   ``test_svi.py::TestSVITracker::test_each_product_template_resolves_a_live_pressure_ema``.

4. 2026-08-13, the OIC provider REMOVED (D217, operator-ruled). Six keys leave
   both ``options_config`` and ``options_engine_config`` (``region_id``,
   ``stock_id``, ``schedule_start_utc``, ``schedule_end_utc``, and via the
   exclusion lists ``oic_user_id``/``bearer_token``), and ``symbol`` moves
   ``"GLD"`` → ``""``. This is a deletion, not a moved value: OIC was the
   iVolatility provider using GLD as a gold proxy, and every one of those keys
   existed only to configure it. ``symbol`` survives because it is the
   options-analytics label; its default was the OIC proxy symbol, and blank now
   means "use the product default", which ``main.py`` resolves from the active
   arm. ``fetch_interval_min`` survives too (CBOE polls on it) and stays
   excluded. The two secret-shaped OIC fields were never IN the fixture, so
   dropping them from ``_OPTIONS_EXCLUDE``/``_ENGINE_EXCLUDE`` changes no key.
   Removal is pinned by
   ``test_options_provider_scheduling.py::TestArmCompatibilityGuard`` (boot
   guard), ``test_config_env_aliases.py::test_oic_credential_env_names_bind_nothing``
   and ``::test_options_provider_enum_rejects_oic`` (config), and
   ``test_wp10_review_fixes.py::test_gld_is_no_longer_a_default_sentinel``
   (the label default).

5. 2026-08-18, ``VolumeProfileConfig.cluster_ticks`` ADDED at ``None`` (D267,
   operator standing instruction, ``tasks/vp-bin-granularity.md``). A new field
   at its ABSENT value, so nothing already in the fixture changed and no GC
   config value moved: ``None`` means the profile borrows the liquidity
   heatmap's key-level clustering grid, which is how the bin width has been
   derived for the whole of this indicator's life. The field exists so the
   display grid can be refined without dragging the key-level bucket, the
   specialist co-location grid and the heatmap's own clustering with it, and so
   a bucket width typed into the Telegram key-levels thread stops clearing the
   profile mid-session. GC's template does not name a count in the same commit,
   which is why both the clean-defaults render and the resolved-GC render read
   ``null`` here; D268 moves it to 10, and that is a separate authorized move
   when it lands. Resolution is pinned by
   ``test_volume_profile_tracker.py::test_vp_cluster_ticks_wins_over_the_heatmap_grid``
   and ``::test_vp_falls_back_to_the_heatmap_grid_when_it_names_no_count``, and
   the runtime guard by
   ``test_liquidity_indicator.py::TestClusterTicksDoesNotRebinAnOwnedProfile``.

6. 2026-08-18, ``VolumeProfileConfig.cluster_ticks`` ``None`` → 10 AND
   ``min_occupied_bins`` 8 → 16 (D268, operator ask of 2026-08-17: "at least
   three times finer on NQ, ES to match, GC to be checked"). Two moved values
   in one entry because they are one decision: the first refines the grid and
   the second keeps the participation floor biting at the same RANGE, since it
   counts bins. In ticks the product is unchanged at 160, and the tracker suite
   pins that invariant on all three products rather than on GC alone.
   Measured from ``public.volume_profile_snapshots`` over 30 days, sessions
   above 1,000 contracts: GC drew 38.4 bars an average session, NQ 26.9 and ES
   16.8, so ES was the COARSEST product and the plan's premise that NQ was the
   worst is refuted by its own data. The three widths land near 80 bars each:
   GC 20 → 10 ticks ($1.00), ES 16 → 4 (1.00 pt), NQ 60 → 20 (5.00 pts). The
   heatmap's own ``cluster_ticks`` does NOT move, and that is the point of D267
   having split them: it is also the key-level bucket width, the specialist
   co-location grid and the construction ``level_grid_ticks``.
   ``min_occupied_bins`` is ES 20, GC 16, NQ 18 in their own templates. The
   dataclass default moves with ``gc-default.yaml`` for the reason authorized
   move 3 gives: this fixture renders the config twice, clean and
   template-resolved, and one key cannot hold two answers. Pinned by
   ``test_volume_profile_tracker.py::test_each_product_template_resolves_its_own_bin_width``,
   ``::test_the_floor_binds_at_the_range_it_bound_at_before_the_refinement``
   and ``::test_the_dataclass_defaults_are_still_gcs_own_values``.

7. 2026-08-25, ``AbsorptionConfig.break_band_ticks`` 5.0 → 40.0 AND
   ``hold_band_ticks`` 3.0 → 6.0 (D399, closing council finding O7). The values
   themselves are D392's and did not move here: ``gc-default.yaml`` has shipped
   40 and 6 since ``9d3315c4``, re-derived from tape as p90 of the anchor
   excursion and p25 of the final displacement, each scaled to the detector's
   45 s confirmation window. What moved is the DATACLASS, which D392 left
   behind, so the two renders below disagreed on one key. D396 absorbed that by
   excluding both bands from the byte-equivalence gates through a shared
   conftest fixture; this entry removes the exclusion by fixing its cause, and
   the fixture and its ``_GC_RETUNED_BANDS`` constant are deleted with it.
   ⚠️ This is NOT the re-baseline D396 refused. Re-baselining means moving the
   fixture to agree with a shipped value and leaving the source alone, which is
   the gate measuring itself; here the source of truth moves first and the
   fixture follows, which is what authorized moves 3 and 6 both describe. The
   pre-move WP0 values of 5.0 and 3.0 were an ATR fraction and are recorded
   here, since nothing else keeps them once the exclusion is gone.
    Pinned by
    ``test_absorption_detector.py::test_the_dataclass_bands_are_still_gcs_own_values``
    and ``::test_each_product_template_resolves_its_own_displacement_bands``.

8. 2026-09-09, ``AIConfig.suppress_first_loop_delivery`` ADDED at ``true``
    (D517, the O4 re-emission split). A new field, not a moved value: nothing
    already in the fixture changed. Default True ships the D517 rule in the
    safe direction, so a fresh deployment withholds the first-loop
    re-emission without anybody setting anything, and
    ``AI_SUPPRESS_FIRST_LOOP_DELIVERY=false`` turns it off, which is the line
    the rollback route depends on. Pinned by
    ``test_config_golden_snapshot.py::test_suppress_first_loop_delivery_defaults_on_and_binds_from_env``.

### Scope (grep-confirmed against current code, buysell/killzones removed)

- The 5 ``load_*_config()`` factory outputs (there is NO ``load_buysell_config``).
- ``load_bars_config`` / ``BarsSettings`` (env-only, ``BARS_`` prefix).
- Bare ``FlowAbsorptionConfig()`` (constructed at ``main.py`` FlowAbsorption wiring).
- The 2 ``ConcentrationConfig`` sites in ``large_trades/tracker.py`` (the
   ``detection_manager.py`` site was deleted with buysell — only 2 remain).
- GC indicator configs: ``HeatmapConfig``, ``TierConfig``, ``CobConfig``
   (+ its ``heatmap.py`` derivation site), ``VolumeProfileConfig`` (the GC
   values are now the dataclass field defaults — the ``for_gold`` presets were
   retired in WP2).
- ``CALIBRATED_UOA_CONFIG`` + the ADV seeds.
- ``OptionsConfig`` + ``RithmicOptionsConfig`` (see EXCLUSIONS below).
- Module tunables: ``PRICE_REGIME_THRESHOLDS``, ``REWARD_DELTA_FLOOR`` /
   ``REWARD_RETURNS_FLOOR_POINTS``, bias-tracker ``_TICK_SIZE`` / ``_PRICE_TOLERANCE``.
- ``TelegramConfig`` group id + the 15 thread ids (NOT the token; NO buysell thread).
- The two brief-title literals (source/signature asserted).

Additions from the ``rg "class \w+(Config|Settings)" src/booksmart`` sweep
(deliverable #2 — classes not in the explicit enumeration, all delta-free and
deterministic under clean env): ``WebSocketAuthConfig``, ``AIConfig``,
``OptionsEngineConfig``, ``RateLimitConfig``, ``NatsFeedConfig``.

### Deliberately EXCLUDED from the sweep (documented, NOT silently skipped)

- Root ``Settings`` (``config.py``): its ``retention_*`` fields are the WP5
   intentional delta (§5.5) and it carries machine-specific ``data_root`` + a DB
   credential default — including it would violate the write-once invariant.
- ``SyntheticConfig``: ``base_price=2350.0`` is the Δ2 target (WP6) and its
   ``instrument`` field is date-dependent (``default_factory=get_active_instrument``).
   Covered by the Δ2 spec unit test instead.
- The ``*Settings`` env-overlay classes (``LargeTradeSettings`` … ) are covered
   by their ``load_*_config`` factory outputs (clean env ⇒ all-None overlay).
- ``OptionsProviderError`` is an exception class, not a config.

### FIXTURE EXCLUSIONS (§2.4 — values covered by dedicated later-WP unit tests)

- secret-shaped fields (credentials, tokens, api keys, passphrases);
- ``fetch_interval_min`` (template pins 30; dataclass defaults 20 — WP2 test);
- ``options_underlying_contract`` (Δ1, WP1c frozen-clock + env-override tests).

<!-- vale on -->

9. 2026-09-27, `uoa.short_dated` gains `medium_premium_usd` 5000.0,
   `high_premium_usd` 25000.0 and `extreme_premium_usd` 75000.0 (B5 / D-B5a,
   `tasks/options-fixes-b-2026-09-19.md`, premises P32 to P34). Three new
   fields, not moved values: nothing already in the fixture changed.
   `SHORT_DATED_OTM` carried one severity on 19,786 of its 19,794 events in 30
   days, and the ladder replacing it is absolute USD against each product's own
   measured 30-day premium distribution. The rolling premium baseline is not the
   basis, because it is warm for under a third of short-dated symbol-days. The
   three GC values above are that distribution's cut points; ES and NQ trade far
   smaller option premiums and carry 200 / 1500 / 7500 and 150 / 1800 / 6000 in
   their own templates. The dataclass defaults and `gc-default.yaml` carry the
   GC values, and this fixture pins the two equal, so they can only move
   together. `calibration.py` reads all three with `.get()` against the dataclass
   default, so a template that predates this move still loads. Pinned by
   `tests/options/test_short_dated_severity.py::test_short_dated_severity_ladder`.

10. 2026-10-07, `load_large_trade_config` gains `study_min_prints` 3 and
    `study_lean_share` 0.33 (`tasks/large-trades-study-2026-10-07.md`, DECIDED
    5). Two new fields, not moved values: nothing already in the fixture
    changed. They are the two floors under the LARGE-PRINTS vote: the number of
    large prints a window must hold, and the share of the window's volume its
    net must reach, before a lean counts. One pair serves all three products,
    so no template carries either key and the loader falls back to the
    dataclass default. Both values are provisional. 3 and 0.33 are the pair
    that plan's rule M7 falls back to, and the measurement in its step S6 may
    move them, which would be its own entry here. That the tracker hands both
    to the study is pinned by
    `tests/test_large_trade_study.py::test_a_floor_update_keeps_the_prints_and_the_study_thresholds`,
    and the bounds by
    `tests/test_large_trade_alerts.py::test_invalid_config_values_fail_fast`.

