# Package B and PC find-text check, 2026-09-27

**Revision read:** `83572697` (main). Every file was read with `git show 83572697:<path>`. HEAD had moved to `4b233e9b` by the end of the run; the checks that ran on the working tree (the baseline test counts, the `ContextEngine()` run, the `skills/specialists` grep) are on paths with no diff from `83572697` (`git diff --stat 83572697 -- <path>` empty).

**Plan:** `tasks/candlestick-specialist-plan.md`, Package B (B1 to B7, plan lines 1372 to 2652) and Package PC (PC1 to PC6, lines 2653 to 2790). Written 2026-09-22 against `candles-specialist`, cut at `39aa4dbf`.

**Method for find texts:** each find text was taken from the plan by line range and matched as a whole-line block (or, for an inline backticked needle, as a substring) against the file at `83572697`. "1 match" means exactly one occurrence.

**Scope:** facts only; nothing here judges the design.

## Baseline test counts (plan table, lines 1355 to 1369, "now" column)

| plan line | file | plan assumes | holds? | current |
|---|---|---|---|---|
| 1356 | tests/ai/test_skill_dimension_ledger.py | 24 passed | yes | 24 passed |
| 1357 | tests/ai/test_specialist_registry.py | 8 passed | yes | 8 passed |
| 1358 | tests/ai/test_specialist_scenarios_coverage.py | 8 passed | yes | 8 passed |
| 1359 | tests/ai/test_specialist_contract.py | 34 passed | yes | 34 passed |
| 1360 | tests/ai/test_mech_bias_cycle.py | 8 passed | yes | 8 passed |
| 1361 | tests/ai/test_mech_directive_wiring.py | 48 passed | yes | 48 passed |
| 1362 | tests/test_specialist_scenarios.py | 138 passed | yes | 138 passed |
| 1363 | tests/ai/test_specialist_panel.py | 25 passed | yes | 25 passed |
| 1364 | tests/ai/test_specialist_prompts.py | 24 passed | yes | 24 passed |
| 1365 | tests/ai/test_specialist_assembler.py | 35 passed | yes | 35 passed |
| 1366 | tests/ai/test_mech_one_line.py | 8 passed | yes | 8 passed |
| 1367 | tests/ai/test_mech_evidence.py | 38 passed | yes | 38 passed |
| 1368 | tests/ai/test_mech_inputs.py | 45 passed | yes | 45 passed |
| 1369 | tests/ai/test_context_engine_cob.py | 8 passed | yes | 8 passed |

All 14 runs exited 0.

## B1

| plan line | file | plan assumes | holds? | current |
|---|---|---|---|---|
| 1375 | src/booksmart/ai/specialists/registry.py | "`candles` is not in" `SPECIALISTS` | yes | six keys, registry.py:29-36 |
| 1375 | src/booksmart/ai/specialists/registry.py | a prompt loads only for a roster key | yes | `load_specialist_prompt` at registry.py:69 |
| 1377 | skills/specialists/candles.md | file is created | yes (absent) | `git cat-file -e` 128 |
| 1383 | tests/ai/test_skill_dimension_ledger.py | 24 now, 26 after the new file | yes | two tests parametrized over `_SPECIALIST_FILES` (:130) |

## B2

Find texts:

| plan line | file | plan assumes (find text starts) | holds? | current |
|---|---|---|---|---|
| 1582 | tests/ai/test_specialist_registry.py | `the 6-key roster + label-collision guard.` | 1 match | :1 |
| 1585 | tests/ai/test_specialist_registry.py | `exactly 6 keys, every key emits` | 1 match | :4 |
| 1590-1597 | tests/ai/test_specialist_registry.py | block from `    "options",` | 1 match | :31 |
| 1613 | tests/ai/test_specialist_registry.py | `    assert len(set(emitted.values())) == 6` | 1 match | :59 |
| 1620-1621 | tests/ai/test_specialist_scenarios_coverage.py | `def test_roster_has_six_keys_with_enum_and_defer_state():` | 1 match | :33 |
| 1633-1634 | tests/ai/test_specialist_contract.py | `    "options": ("NEUTRAL", "REVERSAL", "FADING"),` | 1 match | :28 |
| 1645 | tests/ai/test_mech_bias_cycle.py | `def test_the_mech_panel_carries_all_six_keys_on_an_empty_ctx():` | 1 match | :90 |
| 1650-1653 | tests/ai/test_mech_bias_cycle.py | block from `        "large_trades",` | 1 match | :105 |
| 1664 | tests/ai/test_mech_bias_cycle.py | `    assert len(panel.no_call_keys) == 6` | 1 match | :124 |
| 1667 | tests/ai/test_mech_bias_cycle.py | `    assert len(panel.findings) == 6` | 1 match | :139 |
| 1670 | tests/ai/test_mech_bias_cycle.py | `    assert len(seen["panel"].findings) == 6` | 1 match | :196 |
| 1673 | tests/ai/test_mech_bias_cycle.py | `The test above passes on a ctx where all six DEFER, ...` | 1 match | :228 |
| 1676 | tests/ai/test_mech_bias_cycle.py | `tuples partition the panel's keys by cost and must sum to six.` | 1 match | :231 |
| 1681-1682 | tests/ai/test_mech_bias_cycle.py | block from `        == 6` | 1 match | :242 |
| 1690 | tests/ai/test_mech_bias_cycle.py | `assert set(findings) == set(mech_dimensions.CLASSIFIERS), "still all six"` | 1 match | :261 |
| 1695 | tests/ai/test_mech_directive_wiring.py | `    assert parity is not None and parity.total == 6` | 1 match | :911 |
| 1698 | tests/ai/test_mech_directive_wiring.py | `    assert parity.agree == 0 and parity.total == 6` | 1 match | :988 |
| 1701 | tests/ai/test_mech_directive_wiring.py | `"the panel contract is all six"` | 1 match | :670 |
| 1706 | tests/test_specialist_scenarios.py | `the 21 specialist eval scenarios` | 1 match | :1 |
| 1709 | tests/test_specialist_scenarios.py | `regression-covers all 21 scenarios` | 1 match | :5 |
| 1714-1715 | tests/test_specialist_scenarios.py | block from `    ANSWER_KEYS,` | 1 match | :18 |
| 1726-1727 | tests/test_specialist_scenarios.py | block from `    "options": OPTIONS_STATES,` | 1 match | :41 |
| 1736 | tests/test_specialist_scenarios.py | `"absorption", "volume_profile", "large_trades", "options",` | 1 match | :53 |
| 1741-1742 | tests/test_specialist_scenarios.py | block from `    if scenario.startswith("options"):` | 1 match | :75 |
| 1752 | tests/test_specialist_scenarios.py | `    assert len(SCENARIOS) == 21` | 1 match | :97 |
| 1759-1761 | tests/ai/test_specialist_panel.py | block from `"absorption_at_levels": [{"level_price_zone": 2351.0, ...` | 1 match | :137, inside `_full_ctx` (:119-140) |

Stated facts:

| plan line | file | plan assumes | holds? | current |
|---|---|---|---|---|
| 1395 | tests/ai/test_mech_candles.py | file is created | yes (absent) | |
| 1392 | seven test files | "edit seven" | yes | all seven exist |
| B2 imports | src/booksmart/ai/mech_dimensions.py | `classify_panel_findings`, `no_own_input` exist | yes | :1043; `no_own_input` at :69 and :1067 |
| B2 imports | src/booksmart/ai/specialists/contract.py | `DEFER_STATE`, `STATE_ENUMS`, `Finding` with its fields | yes | `Finding` fields at :132-145 |
| 1580 | tests/ai/test_specialist_registry.py | "Lines 1 and 4 of the docstring carry non-ASCII characters" | no | line 1 has an em dash; line 4 is ASCII; the non-ASCII arrow is on line 5 |
| B2 part 2 | tests/ai/test_specialist_registry.py | `test_each_prompt_emits_its_own_label_uniquely` | yes | :50 |
| B2 part 3 | tests/ai/test_specialist_scenarios_coverage.py | `test_every_roster_key_has_an_eval_scenario` | yes | :41 |
| B2 part 4 | tests/ai/test_specialist_contract.py | `test_sample_covers_every_key`, tests parametrized on `SPECIALISTS` | yes | :58; parametrized at :62, :80, :174 |
| B2 part 5 | tests/ai/test_mech_bias_cycle.py | the named tests, 8 tests total | yes | :90, :112, :127, :168, :225 |
| B2 part 6 | tests/ai/test_mech_directive_wiring.py | `test_the_swap_is_all_or_nothing` | yes | :656 (message :670) |
| B2 part 6 | tests/ai/test_mech_directive_wiring.py | `test_the_dark_modes_measure_without_swapping` over `["llm","shadow"]` | yes | :893-894 |
| B2 part 6 | tests/ai/test_mech_directive_wiring.py | `test_the_measurement_survives_a_quiet_log_level` | yes | :971 |
| B2 part 8 | tests/ai/test_specialist_panel.py | `_full_ctx`; fan-out asserts one call per roster key | yes | :119; `provider.calls == len(SPECIALISTS)` at :150 |
| B2 part 7 | tests/test_specialist_scenarios.py | import block, `_TAG_OF`, prefix tuple, `_readings_tag` | yes | :17-28, :34-42, :51-54, :63-77 |

## B3

Find texts:

| plan line | file | plan assumes (find text starts) | holds? | current |
|---|---|---|---|---|
| 1806 | src/booksmart/ai/specialists/registry.py | `the canonical 6-key roster` | 1 match | :1 |
| 1809 | src/booksmart/ai/specialists/registry.py | `so the roster is 6 keys and every key` | 1 match | :9 |
| 1814 | src/booksmart/ai/specialists/registry.py | `# The 6 specialist keys. absorption is merged into liquidity ...` | 1 match | :26 |
| 1823-1825 | src/booksmart/ai/specialists/registry.py | block from `    "large_trades",` | 1 match | :34 |
| 1835 | src/booksmart/ai/specialists/registry.py | `# equals the key for all 6, so no two keys collide.` | 1 match | :40 |
| 1840-1841 | src/booksmart/ai/specialists/registry.py | block from `    "options": "hedging_pressure",` | 1 match | :248 (`OWN_INPUT` :242-249) |
| 1852-1853 | src/booksmart/ai/specialists/registry.py | block from `    "options": ("hedging_pressure", "options", "options_0dte"),` | 1 match | :281 (`OWN_PAYLOAD_KEYS` :265-282) |
| 1867-1868 | src/booksmart/ai/specialists/contract.py | block from `    "options": frozenset({"CONTINUATION", "REVERSAL", "BALANCE"}),` | 1 match | :107 (`STATE_ENUMS` :96-108) |
| 1891-1892 | src/booksmart/ai/specialists/contract.py | block from `    "options": "BALANCE",` | 1 match | :119 (`DEFER_STATE` :113-120) |
| 1905-1906 | src/booksmart/ai/mech_dimensions.py | block from `__all__ = [` | 1 match | :35 |
| 1917 | src/booksmart/ai/mech_dimensions.py | `"classifier_error": "This dimension's classifier raised, ..."` | 1 match | :68 (in `_DEFER_LINE` :50-70) |
| 1931 | src/booksmart/ai/mech_dimensions.py | `    return _defer("volume_profile", "developing_va_unimplemented")` | 1 match | :985 |
| 2017-2018 | src/booksmart/ai/mech_dimensions.py | block from `    "options": classify_options,` | 1 match | :998 |
| 2029 | src/booksmart/ai/mech_dimensions.py | `"""``classify_all`` widened to the PANEL contract: always all six keys.` | 1 match | :1048 |
| 2040 | scripts/specialist_scenarios.py | `OPTIONS_STATES = "CONTINUATION \| REVERSAL \| BALANCE"` | 1 match | :99 |
| 2052-2053 | scripts/specialist_scenarios.py | block from `    "options_chop": _OPTIONS_CHOP,` | 1 match | :411 |
| 2064-2065 | scripts/specialist_scenarios.py | block from `    "options_chop": "options",` | 1 match | :430 (`INDICATOR_OF` from :415) |
| 2078 | scripts/specialist_scenarios.py | `SCENARIOS: dict[str, str] = {` | 1 match | :390 |
| 2103 | scripts/specialist_scenarios.py | anchor `Reading a marginal GEX sign in the last row as a real regime` | 1 match | :643, inside `options_chop`; :645 `    },`, :646 `}` |

Stated facts:

| plan line | file | plan assumes | holds? | current |
|---|---|---|---|---|
| B3 part 1 | src/booksmart/ai/specialists/registry.py | line 1 carries non-ASCII, line 9 is ASCII | yes | em dash on :1; :9 ASCII |
| B3 part 1 | src/booksmart/ai/specialists/registry.py | `CROSS_INPUT_SPEC`, `_MATRIX_ALLOWED_SOURCES` | yes | :139, :291 |
| B3 part 1 | src/booksmart/ai/specialists/runtime.py | `_FRESHNESS_META_KEY` | yes | :94 |
| B3 part 1 | scripts/eval_specialists.py | `CRUX` | yes | :93 |
| B3 part 1 (P40) | src/booksmart/ai/specialists/registry.py | `assert_matrix_consistency` iterates `CROSS_INPUT_SPEC` only, needs payload keys == roster and `OWN_INPUT[key]` in payload | yes | :317-362 |
| B3 part 3 | src/booksmart/ai/mech_dimensions.py | `_mech_finding(key, state, bias, *, one_line, primary_level=None, primary_level_role=None)` | yes | :73 |
| B3 part 3 | src/booksmart/ai/mech_dimensions.py | `_defer(key, failure_class)` | yes | :108 |
| B3 part 3 | src/booksmart/ai/mech_dimensions.py | `datetime`, `Any`, `Finding` imported | yes | :21, :22, :30 |
| B3 part 3 | src/booksmart/ai/mech_dimensions.py | `_DEFER_LINE` table | yes | :50 |
| 2010 | src/booksmart/ai/mech_dimensions.py | `classify_candles` calls `lean_of(...)` | no | `lean_of` is neither imported nor defined in mech_dimensions.py (imports :17-33); B3's five replacements add no import; `lean_of` is defined only in Package A's `indicators/candles/model.py` (plan :898), absent on main |
| B3 part 3 (P49) | tests/ai/test_mech_one_line.py | an AST scan resolves every `_defer` failure class against `_DEFER_LINE` | yes | `_defer_call_classes` :48-65, test :72 |
| B3 part 4 | scripts/specialist_scenarios.py | `_prompt(*, display_indicator, tag, states, symbol, session, readings)` | yes | :79 |
| B3 part 4 | scripts/specialist_scenarios.py | section headers; "# 9. Candles" follows "# 8. Options" | yes | headers 1, 2, 4 to 8 (no "# 3."); "# 8. Options" at :349 |
| B3 part 4 | scripts/specialist_scenarios.py | readings are one-line `(label, str)` tuples | yes | e.g. :380-385 |
| B3 part 6 | scripts/specialist_scenarios.py | answer-key entry shape | yes | `options_chop` entry :637-645 |
| B3 commit | src/booksmart/ai/specialists/fusion.py | "not in the fusion dimension map yet" | yes | `_DIM_OF_KEY` has liquidity, options, large_trades (:36-40) |

## B4

| plan line | file | plan assumes | holds? | current |
|---|---|---|---|---|
| 2149 | tests/ai/test_mech_candles_evidence.py | file is created | yes (absent) | |
| 2260 | tests/ai/test_mech_evidence.py | already imports `_build_digest` and the two tables | yes | imports :15-21 (`_EVIDENCE_LABEL`, `_EVIDENCE_ORDER`, `_build_digest`) |
| B4 | src/booksmart/ai/mech_directive.py | `_build_digest` keyword-only signature, `fired: list[tuple[str,str]]` | yes | :1031-1053 |
| B4 | src/booksmart/ai/mech_directive.py | evidence line `- [{_EVIDENCE_LABEL[key]}] {_evidence_sentence(key, f)}` | yes | :1088 |
| B4 | src/booksmart/ai/mech_directive.py | `- [CONFLICT {rid}] {note}`; header `## KEY EVIDENCE` | yes | :1092, :1093 |
| B4 | src/booksmart/ai/mech_directive.py | five-line cap | yes | `if len(evidence_lines) >= 5: break` at :1089 |
| B4 | src/booksmart/ai/mech_directive.py | `_evidence_sentence` falls back to the `DEFER_STATE` sentence | yes | :157-159 |
| B4 | src/booksmart/ai/mech_directive.py | `for key in _EVIDENCE_ORDER:`; `level_lines` loop | yes | :1082; :1095-1100 |
| B4 | src/booksmart/ai/mech_directive.py | `_EVIDENCE_ORDER` holds six keys | yes | :30-37 |

## B5

| plan line | file | plan assumes (find text starts) | holds? | current |
|---|---|---|---|---|
| 2276-2277 | src/booksmart/ai/mech_directive.py | block from `    "volume_profile": "VOLUME-PROFILE",` | 1 match | :47 |
| 2288-2291 | src/booksmart/ai/mech_directive.py | block from `    ("options", "BALANCE"): (` | 1 match | :139 |
| 2342 | src/booksmart/ai/mech_directive.py | `` ``key`` comes from ``_EVIDENCE_ORDER``, so it is always one of the six.`` | 1 match | :148 |
| 2351-2353 | src/booksmart/ai/mech_directive.py | block from `        if len(evidence_lines) >= 5:` | 1 match | :1089 |
| B5 | src/booksmart/ai/mech_directive.py | `_EVIDENCE_SENTENCE` ends with `("options","BALANCE")` | yes | :139-142 |
| B5 | src/booksmart/ai/mech_directive.py | templates use `{bias}` / `{traj}` fields | yes | comment :52; e.g. :64 |
| B5 | tests/ai/test_mech_evidence.py | `test_no_sentence_is_orphaned` | yes | :105 |

## B6

| plan line | file | plan assumes | holds? | current |
|---|---|---|---|---|
| 2382 | tests/ai/test_context_engine_candles.py | file is created | yes (absent) | |
| 2422 | tests/test_main_candles_refresh.py | file is created | yes (absent) | |
| 2466 | src/booksmart/ai/context_engine.py | no `candle_reader` keyword (red: `TypeError`) | yes | `__init__` :88-101, eleven keywords, all default `None` |
| 2466 | src/booksmart/ai/context_engine.py | `ContextEngine().build_context("GCZ6")` runs and has no `candles` key | yes | ran: keys `_freshness_meta, cob_blocks, derived, instrument, macro, timestamp` |
| 2466 | src/booksmart/main.py | `_refresh_candles` absent (red: `ImportError`) | yes | 0 lines |
| 2464 | pyproject.toml | `asyncio_mode` is `auto` | yes | :58 |

## B7

Find texts:

| plan line | file | plan assumes (find text starts) | holds? | current |
|---|---|---|---|---|
| 2481-2482 | src/booksmart/ai/context_engine.py | block from `        level_reaction_monitor=None,` | 1 match | :100 |
| 2493 | src/booksmart/ai/context_engine.py | `        self.level_reaction_monitor = level_reaction_monitor` | 1 match | :112 |
| 2503-2504 | src/booksmart/ai/context_engine.py | block from `        if self.volume_profile_tracker:` | 1 match | :143 |
| 2519 | src/booksmart/main.py | `    return (now - last).total_seconds() >= _HILO_FALLBACK_RECOMPUTE_SECONDS` | 1 match | :267 |
| 2539 | src/booksmart/main.py | `    from .indicators.absorption.flow_absorption import FlowAbsorptionDetector` | 1 match | :2545 |
| 2549 | src/booksmart/main.py | `    last_hilo_recompute: datetime \| None = None` | 1 match | :2673 |
| 2559 | src/booksmart/main.py | `    await _recompute_historical_levels()` (4-space indent) | 1 match | :2718; a 20-space copy at :5977 does not match exactly |
| 2569-2570 | src/booksmart/main.py | block from `                historical_level_provider.repoint(new_sym)` | 1 match | :2762 |
| 2583-2584 | src/booksmart/main.py | two-line block `volume_profile_tracker=volume_profile,` / `level_reaction_monitor=level_reaction_monitor,` | 1 match | :3260; line 2584 alone matches twice (:3261, :5275) |
| 2595 | src/booksmart/main.py | `            await asyncio.sleep(30)  # session boundaries are hour-aligned; 30s is ample` | 1 match | :5981 |

Stated facts:

| plan line | file | plan assumes | holds? | current |
|---|---|---|---|---|
| B7 (a) | src/booksmart/main.py | two blank lines, then `async def _unseed_then_roll(` | yes | :268-269, :270 |
| B7 (b) | src/booksmart/main.py | the local import sits inside `main()` | yes | `async def main()` :2213 |
| B7 (c) | src/booksmart/main.py | `bar_repo` (may be None) and `active_symbol` in scope; historical provider built | yes | :2586, :2508; `HistoricalLevelProvider` :2668-2672 |
| B7 (e) | src/booksmart/main.py | 16-space body inside `_on_instrument_change`; 12-space `if historical_level_provider is not None:` | yes | :2734; :2760 |
| B7 (f) | src/booksmart/main.py | the pair is inside `ContextEngine(` | yes | :3251-3262 |
| B7 (g), P48 | src/booksmart/main.py | inside `session_monitor`; `now = datetime.now(timezone.utc)` at loop top; blank line above the sleep | yes | :5939; :5951; :5980 blank |
| B7 | src/booksmart/main.py | `reset_delta_session` | yes | :4618 |
| B7 | src/booksmart/main.py | `asyncio`, `datetime`/`timezone`, `logger` at module level | yes | :5, :11, :20 |
| B7 | src/booksmart/main.py | over 6,000 lines | yes | 6773 |
| B7 | src/booksmart/main.py | no existing candle reader | yes | 0 lines with `candle_reader` or `CandleReader` |

## PC1

| plan line | file | plan assumes | holds? | current |
|---|---|---|---|---|
| 2654 | tests/ai/test_candles_vote.py | file is created | yes (absent) | |
| 2656 | tests/test_wp10_fix_c_esnq.py | `_f(...)` finding helper | yes | `_f(key, bias, state, *, primary_level=None, degraded=False)` :54 |
| 2656 | tests/test_wp10_fix_c_esnq.py | `SpecialistPanel(findings=..., generated_at=time.time(), cycle_id="c1")` | yes | :75 |
| 2656 | tests/test_wp10_fix_c_esnq.py | builds a panel for `fuse_panel` | yes | :29, :130 |
| 2658-2663 | src/booksmart/ai/specialists/fusion.py | `long_alignment_score`, `short_alignment_score`, `alignment_score`, `dimensions_aligned`, `dim_votes[...].present` | yes | `dim_votes: dict[str, DimVote]` :160; `.present` :174-178 |
| 2665 | src/booksmart/ai/specialists/fusion.py | three-key `_DIM_OF_KEY` | yes | :36-40 |
| 2662 | src/booksmart/ai/dimension_ledger.py | `DIMENSION_COUNT`, `DIMENSION_ROWS` exist | yes | :35 (= 4), :25 |

## PC2

| plan line | file | plan assumes | holds? | current |
|---|---|---|---|---|
| 2669 | src/booksmart/ai/dimension_ledger.py | add the row "as the last element of `DIMENSION_ROWS`" | no | `DIMENSION_ROWS` is one `str`, a parenthesised implicit concatenation of five literals (row 2 split over two), dimension_ledger.py:25-31; not a tuple |
| 2669 | src/booksmart/ai/dimension_ledger.py | `DIMENSION_COUNT = 4` | 1 match | :35 |
| 2670 | src/booksmart/ai/specialists/fusion.py | `_DIM_OF_KEY` dict | yes | :36-40 |
| 2670 | src/booksmart/ai/specialists/fusion.py | `whose maximum is 4` at `:11` | 1 match | :11 |
| 2670 | src/booksmart/ai/specialists/fusion.py | `len(_DIM_OF_KEY) + 1` sentence with `= 4` in `fuse_panel` docstring | yes | :357 |
| 2671 | src/booksmart/ai/prompt_builder.py | `:979` sits in an enumeration of the four dimensions | yes | :975-979 in `_PANEL_SYSTEM_ADDENDUM` (:971-988); :975 "There are FOUR votable dimensions", :980 "those four rows"; `_with_panel_system_addendum` docstring "four-dimension override" :992 |
| 2672 | tests/ai/test_skill_dimension_ledger.py | the test "names every prose file whose table disagrees" | no | dimension tables are compared only for skills/{es,gc,nq}/market_macro.md (:82-89) and trader_expert.md (:93-99), plus count and "six" wording checks in market_macro, trader_expert and options_flow (:103-119); for skills/specialists/*.md it checks only the retired flow leg and flow-leg counts (:152-180), so it names no specialist file |
| 2672 | skills/{es,gc,nq}/trader_expert.md, market_macro.md | carry a dimension table the test compares | yes | test :82-99 |
| 2672 | skills/specialists/ | "the five files under `skills/specialists/`" | no | six files: cumulative_delta, large_trades, liquidity, options, svi, volume_profile; a dimension count appears in four: cumulative_delta.md:11, :18; large_trades.md:29; options.md:12; volume_profile.md:11 |
| 2672 | skills/specialists/ | several say "never a fifth vote" | yes | three: cumulative_delta.md:13, large_trades.md:31, options.md:16 |
| 2667, 2675 | tests/ai/test_skill_dimension_ledger.py | "Touch no test file", and this file exits 0 after PC2 | no | `test_the_code_legend_is_the_four_dimensions_the_tally_counts` (:50-58) asserts `CODE_DIMENSIONS` equals exactly FLOW, BOOK-LIQUIDITY, OPTIONS/GAMMA, LARGE-PRINTS; `CODE_DIMENSIONS` is parsed from `fusion._COLLINEARITY_LEGEND` (:47), which embeds `DIMENSION_ROWS` (fusion.py:59) |
| 2675 | tests/ai/test_specialist_fusion.py | verify runs this file | no | does not exist at `83572697` or `39aa4dbf`, and never existed (`git log --all` empty); nearest: tests/ai/test_fusion_alignment.py, tests/ai/test_fusion_flow_collapse.py, tests/ai/test_fusion_emerging_logging.py, tests/test_key_levels_fusion.py |
| 2675 | tests/test_wp10_fix_c_esnq.py | verify runs this file | yes | exists |

## PC3

| plan line | file | plan assumes | holds? | current |
|---|---|---|---|---|
| 2688 | tests/signals/test_emission_candles_gate.py | file is created | yes (absent) | |
| 2690 | tests/signals/test_emission_decision.py | existing emission tests carry a helper to reuse | yes | `_inp(**over)` :64 returning `EmissionInputs(**base)` :88; `_d(inp)` :59 |
| 2700 | src/booksmart/signals/emission.py | no `candles_15m_state` field (red: `TypeError`) | yes | `@dataclass(frozen=True) EmissionInputs` :25-56 |
| 2692 | src/booksmart/signals/emission.py | `EmissionDecision.emit`, `.gates`, `.primary_reason` | yes | :126-131 |
| 2698 | src/booksmart/signals/emission.py | `snapshot_inputs` | yes | :82 |
| 2697 | src/booksmart/signals/emission.py | `params.floor`; `SCORE_BELOW_FLOOR` | yes | floor default 2.5 :115; :539-540 |

## PC4

| plan line | file | plan assumes | holds? | current |
|---|---|---|---|---|
| 2705 | src/booksmart/signals/emission.py | a new last field moves no positional caller | yes | current last field `construction` :56 |
| 2706 | src/booksmart/signals/emission.py | `_SNAPSHOT_FIELDS` | yes | :63-79 |
| 2707 | src/booksmart/signals/emission.py | `"H4"` then `"B1"` in `_GATE_ORDER` | yes | :174 |
| 2707 | src/booksmart/signals/emission.py | `"H11"` then `"B1"` in `_ENFORCE_GATE_ORDER` | yes | :175 |
| 2708-2720 | src/booksmart/signals/emission.py | `decide_emission` has `inputs`, `sig`, `gates`, `reasons` | yes | `decide_emission(inputs, params)` :336; `sig = inputs.sig_type` :338; :363-364 |
| 2708 | src/booksmart/signals/emission.py | H1-to-H4 block, then B1 block | yes | :366-409; :411-421 |
| 2713 | src/booksmart/signals/emission.py | B1 needs three opposed dimensions | yes | `b1_min_opposed = 3` :120 |
| 2724 | src/booksmart/ai/orchestrator.py | "next to the other small context readers" | no | no module-level function reads `ctx`; module-level defs at :113, :158, :226, :231, :256, :288, :297, :301, :306, :332 are text or provider parsers |
| 2741 | src/booksmart/ai/orchestrator.py | `_decide_emission_safely` already takes `ctx` | yes | :1937 |
| 2741 | src/booksmart/ai/orchestrator.py | one `EmissionInputs(...)` call in it | yes | :2025-2059 |
| 2741 (P87) | src/booksmart/ai/orchestrator.py | "all three call sites already pass it" | no | two call sites, :1549 and :1668, both `ctx=ctx` (two at `39aa4dbf` too, :1546, :1665); "no call site changes" still holds |
| 2743 | tests/ | "the existing emission test file" | 3 matches | tests/signals/test_emission_decision.py, tests/signals/test_emission_wiring.py, tests/scripts/test_replay_emission_decision.py |
| 2743 | tests/ai/test_mech_bias_cycle.py | verify runs this file | yes | exists |

## PC5

| plan line | file | plan assumes | holds? | current |
|---|---|---|---|---|
| 2757 | tests/test_candle_replay.py | file is created | yes (absent) | |
| 2759-2761 | src/booksmart/core/types.py | `TARGET_HIT`, `STOP_HIT` update types | yes | :56-57 (used at orchestrator.py:4191, :4220) |
| 2759 | src/booksmart/core/booksmart_data_models.py | `signal_events.target_index` | yes | :503-509 |
| 2767 | scripts/ | `scripts.candle_replay` absent (red: import error) | yes | absent; `scripts/` has no `__init__.py` and tests already import `scripts.<module>` (tests/ai/test_specialist_scenarios_coverage.py:13) |

## PC6

| plan line | file | plan assumes | holds? | current |
|---|---|---|---|---|
| 2769 | scripts/candle_replay.py | file is created | yes (absent) | |
| 2777-2782 | src/booksmart/core/booksmart_data_models.py | `booksmart_data.signals` has signal_code, instrument, signal_type, confidence, generated_at | yes | :60-74, `_SCHEMA` = booksmart_data (:44, :74) |
| 2777-2782 | src/booksmart/core/booksmart_data_models.py | `booksmart_data.signal_events` has signal_id, update_type, target_index, ts | yes | :503-518 |
| 2786 | src/booksmart/signals/emission.py | `_clamp_cap(aligned, EmissionParams())` | yes | `_clamp_cap(aligned: int, p: EmissionParams)` :195; every `EmissionParams` field has a default (:88-124) |
| 2773 | src/booksmart/indicators/candles/model.py | `lean_of(state)` | n/a | absent on main; Package A creates it (plan :898) |
| 2773 | src/booksmart/signals/emission.py | the H12 reason string | n/a | absent on main; PC4 adds it |

## Files the plan creates

None exists at `83572697` (`git cat-file -e` returned 128 for each): skills/specialists/candles.md, tests/ai/test_mech_candles.py, tests/ai/test_mech_candles_evidence.py, tests/ai/test_context_engine_candles.py, tests/test_main_candles_refresh.py, tests/ai/test_candles_vote.py, tests/signals/test_emission_candles_gate.py, tests/test_candle_replay.py, scripts/candle_replay.py. Package A's src/booksmart/indicators/candles/ is also absent on main.

## Commits since the base, per file

`git log --oneline 39aa4dbf..83572697 -- <file>`.

Files B or PC edits:

| file | commits |
|---|---|
| tests/ai/test_specialist_registry.py | 0 |
| tests/ai/test_specialist_scenarios_coverage.py | 0 |
| tests/ai/test_specialist_contract.py | 0 |
| tests/ai/test_mech_bias_cycle.py | 0 |
| tests/ai/test_mech_directive_wiring.py | 0 |
| tests/test_specialist_scenarios.py | 0 |
| tests/ai/test_specialist_panel.py | 0 |
| src/booksmart/ai/specialists/registry.py | 0 |
| src/booksmart/ai/specialists/contract.py | 0 |
| src/booksmart/ai/mech_dimensions.py | 1 (3bc0da0c) |
| scripts/specialist_scenarios.py | 0 |
| src/booksmart/ai/mech_directive.py | 1 (78142d29) |
| src/booksmart/ai/context_engine.py | 0 |
| src/booksmart/main.py | 3 (2d7b580a, 3ea5ad02, 3b4dba33) |
| src/booksmart/ai/dimension_ledger.py | 0 |
| src/booksmart/ai/specialists/fusion.py | 2 (78142d29, b1b940e5) |
| src/booksmart/ai/prompt_builder.py | 0 |
| skills/es/trader_expert.md, skills/gc/trader_expert.md, skills/nq/trader_expert.md | 1 each (d6ff1eb6) |
| skills/es/market_macro.md, skills/gc/market_macro.md, skills/nq/market_macro.md | 0 each |
| skills/specialists/*.md (all six) | 0 |
| src/booksmart/signals/emission.py | 0 |
| src/booksmart/ai/orchestrator.py | 1 (6d933cb8) |

Files read, not edited: test_skill_dimension_ledger.py, test_wp10_fix_c_esnq.py, test_mech_evidence.py, test_mech_one_line.py, test_context_engine_cob.py, test_specialist_prompts.py, test_specialist_assembler.py and test_mech_inputs.py all have 0.

## Every "no"

1. **B3, plan 2010**: `classify_candles` calls `lean_of(...)`, but mech_dimensions.py at `83572697` neither imports nor defines `lean_of` (imports :17-33), and B3's five replacements add no import. It exists only in Package A's `indicators/candles/model.py` (plan :898).
2. **PC2, plan 2675**: `tests/ai/test_specialist_fusion.py` does not exist and never existed. Nearest: tests/ai/test_fusion_alignment.py, test_fusion_flow_collapse.py, test_fusion_emerging_logging.py, tests/test_key_levels_fusion.py.
3. **PC2, plans 2667 and 2675**: "Touch no test file" plus "test_skill_dimension_ledger.py exits 0", but that file's :50-58 pins `CODE_DIMENSIONS` to exactly four names. The list is parsed from `_COLLINEARITY_LEGEND`, which embeds `DIMENSION_ROWS` (fusion.py:59).
4. **PC2, plan 2672**: test_skill_dimension_ledger does not name "every prose file whose table disagrees". It compares tables only in {es,gc,nq}/market_macro.md and trader_expert.md (:82-99), and for skills/specialists it checks only flow-leg content (:152-180).
5. **PC2, plan 2672**: "the five files under skills/specialists/". There are six files. Four carry a dimension count (cumulative_delta, large_trades, options, volume_profile), and three say "never a fifth vote".
6. **PC2, plan 2669**: "last element of `DIMENSION_ROWS`". It is a single `str` of concatenated literals (dimension_ledger.py:25-31), not a tuple.
7. **PC4, plan 2741 (P87)**: "all three call sites". There are two (orchestrator.py:1549, :1668), both passing `ctx=ctx`, and there were two at `39aa4dbf`.
8. **PC4, plan 2724**: "next to the other small context readers". orchestrator.py has no module-level ctx reader; its module-level defs are text or provider parsers.
9. **PC4, plan 2743**: "the existing emission test file" matches three files: tests/signals/test_emission_decision.py, tests/signals/test_emission_wiring.py, tests/scripts/test_replay_emission_decision.py.
10. **B2, plan 1580 (minor)**: "Lines 1 and 4 of the docstring carry non-ASCII". Line 4 is ASCII; the arrow is on line 5. The substring replacement is unaffected.

**Held: 172 checks** (14 baseline counts, 59 find texts at exactly one match, 99 stated facts and create paths). **Not held: 10.** **Not applicable on main: 2** (PC6 items that Package A or PC4 create).
