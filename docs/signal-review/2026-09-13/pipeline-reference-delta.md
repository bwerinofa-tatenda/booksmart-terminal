# Signal pipeline reference delta, 2026-09-13

REFERENCE DELTA leg of the 2026-09-13 weekly signal review. Delta against
`docs/signal-review/2026-09-05/pipeline-reference.md`, whose facts carry citations against
`2aa86bea`. This week's signals were produced by an image built from `a9698f44`. Facts with
citations only, no judgement. Every citation below was resolved with `git show <sha>:<path>`,
never by opening the working copy.

Old commit: `2aa86bea` (2026-09-05 reference basis).
New commit: `a9698f44` (2026-09-13 image build).

Filtered commit range, `git log --oneline 2aa86bea..a9698f44 -- src/booksmart/signals
src/booksmart/ai src/booksmart/main.py src/booksmart/research config/templates
config/profiles`:

```
133bf0a3 docs(atr): retire two claims the record already refuted
be696087 fix(orchestrator): close complete ladders on rehydrate
8adc7df4 feat(signals): persist the ATR reason beside the value
1c266c20 feat(geometry): record why the ATR is absent
4af71ce2 fix(signals): close a signal whose ladder has no unhit target
aed11688 refactor(signals): extract the unhit-target predicate
b24ebb45 test(heatmap): pin the stored band at two widths
bf116587 refactor(heatmap): wire the band width through the spec
563760be fix(monitoring): whitelist the critical topic in the three profiles
656a23ea feat(research): score the trades that follow a stop
b7568b32 refactor(research): publish the return-through-a-level guard
865e47c1 feat(capture): measure the rungs the pipeline clamped onto blocks
6a509bfd feat(research): measure capture past the last target
1b986ea5 refactor(research): publish the three guards a second scorer needs
065de57e feat(research): score a signal against the tape
```

15 commits. `563760be` (monitoring_critical thread whitelist) touches Telegram delivery
routing only, not emission/construction/scoring/tiers/targets/stops/lifecycle/re-emission/EP,
and is excluded from §2 as out of the scope the task defines. The other 14 are covered below:
8 on the live orchestrator/signal path, 6 on the offline research (tape-scoring) path.

File-level scope of the 14 commits: `src/booksmart/signals/geometry.py`,
`src/booksmart/ai/orchestrator.py`, `src/booksmart/main.py`, `src/booksmart/products/nq.py`,
`src/booksmart/core/booksmart_data_models.py`, `src/booksmart/research/signal_outcomes.py`
(new file), `src/booksmart/research/signal_capture.py` (new file),
`src/booksmart/research/signal_reversal.py` (new file), plus test files. **Not touched by any
commit in range**, and therefore unchanged at every cited line: `src/booksmart/signals/
emission.py`, `src/booksmart/signals/construction.py`, `src/booksmart/signals/trigger.py`,
`src/booksmart/signals/bias_tracker.py`, `src/booksmart/episodes/ledger.py`,
`src/booksmart/config.py`, `config/templates/*.yaml` (confirmed zero-diff by `git diff --stat
2aa86bea a9698f44 -- config/templates`, empty output).

## 1. Fact check table

One row per distinct fact cited in the 09-05 reference. `old` and `new` are `file:line` at
`2aa86bea` and `a9698f44` respectively. Status is unchanged / moved / changed / removed.

### From the 09-05 gates, §1.1 to §1.4

| section | fact (<=25 words) | old | status | new |
| --- | --- | --- | --- | --- |
| 1.1 | `decide_emission()` body; `_GATE_ORDER`/`_ENFORCE_GATE_ORDER` constants | `emission.py:321-403`; `:167-168` | unchanged | same |
| 1.1 | H1 PLAN_INCOMPLETE test/FAIL code | `emission.py:351`, `:354` | unchanged | same |
| 1.1 | H2 STOP_SANITY test/FAIL codes/SKIPPED | `emission.py:368-378`, `:370`, `:373`, `:376`, `:359` | unchanged | same |
| 1.1 | H3 ENTRY_SANITY test/FAIL code | `emission.py:381-385`, `:383` | unchanged | same |
| 1.1 | H4 GEOMETRY wraps `_geometry_fails()`/FAIL code | `emission.py:196-218`, `:389` | unchanged | same |
| 1.1 | B1 CORROBORATED_OPPOSITION test/FAIL code/always-evaluated | `emission.py:394-403`, `:401`, `:393` | unchanged | same |
| 1.1 | H2-H4 forced `SKIPPED_NO_PLAN` block when H1 fails; B1 params not per-product | `emission.py:358-361`, `:113-114` | unchanged | same |
| 1.1 | FAIL sets `primary_reason`/`emit` only when `_GATE_ORDER` in force | `emission.py:515-524` | unchanged | same |
| 1.2 | H5 ARCHETYPE_RECIPE via `_select_recipe()`, FAIL codes | `construction.py:1728-1789`; `emission.py:243-318`, `:257-258` | unchanged | same |
| 1.2 | H6 STOP_ANCHOR via stop-anchor check | `construction.py:1656-1670`; `emission.py:270-271` | unchanged | same |
| 1.2 | H7 STOP_VOID via `_assess_void()` | `construction.py:1234-1280`, `:1276`, `:1278`, `:1270`; `emission.py:278`, `:280-281` | unchanged | same |
| 1.2 | H8 STOP_HUNT via `_assess_stop_hunt()` | `construction.py:1286-1325`, `:1293-1294`, `:1324` | unchanged | same |
| 1.2 | H9 TARGET_SOURCED via `_assess_targets()` | `construction.py:1362-1441`, `:1434`, `:1436`, `:1438`, `:1440` | unchanged | same |
| 1.2 | H10 T1_QUALIFIED via `_assess_t1()` | `construction.py:1792-1806`, `:1795`, `:1798`, `:1800`, `:1805` | unchanged | same |
| 1.2 | H11 RECIPE_LADDER via `_h11_row()` | `emission.py:221-240`, `:233`, `:238`, `:236`; `construction.py:1833` | unchanged | same |
| 1.2 | H1 fail forces all 7 construction gates SKIPPED_NO_PLAN; construction-off forces SKIPPED_DISABLED | `emission.py:478-480`, `:490-491` | unchanged | same |
| 1.3 | `_geometry_fails()` ordering/stop-distance/monotone checks | `emission.py:196-218`, `:204-208`, `:210-211`, `:213-217` | unchanged | same |
| 1.4 | `emission_decision`/`archetype_construction` read from `config/profiles/*`, not templates | `gc.yaml:18-22`; `es-draft.yaml`; `nq-draft.yaml` | unchanged | same (profiles feature block position confirmed by `profiles_diff.txt`: only line 18's `monitoring_critical` insertion shifts, at a point after the `features:` block) |
| 1.4 | GC only product with `emission_decision: enforce` | `gc.yaml:18-22` | unchanged | same |
| 1.4 | ES/NQ `emission_decision: shadow`; shadow computes but never gates `emit`/`final_tier` | `emission.py:544-555`, `:464` | unchanged | same |
| 1.4 | `archetype_construction: enforce` unconditionally rejected at parse time for every product | `products/profiles.py:220-225`, `:226-232` | unchanged | same |
| 1.4 | H5-H11/P3/P4 never block/re-tier on any product/config today; recorded as counterfactual only | `emission.py:474-477`, `:537`, `:553` | unchanged | same |
| 1.4 | `FeaturesConfig` defaults `emission_decision="shadow"`, `archetype_construction="legacy"` | `profiles.py:124`, `:130` | unchanged | same |

### From the 09-05 components, §2

| section | fact | old | status | new |
| --- | --- | --- | --- | --- |
| 2 | `decide_emission()`/`components` dict location; `net` is sum of non-reserved non-None values | `emission.py:321-556`, `:493-507` | unchanged | same |
| 2 | E1 dimension-count evidence formula, with/without panel | `emission.py:327-331`, `:332-340`, `:342-343`; `w_dim=1.0` `:82` | unchanged | same |
| 2 | E3 BRIEF_SUPPORT cascade and values | `emission.py:408-420`, `:410`, `:87-89`, `:412`, `:90`, `:413-414`, `:91`, `:415-416`, `:92`, `:417-418`, `:93` | unchanged | same |
| 2 | E4 DECLARED_CONF, gated on `confidence_explicit` | `emission.py:422-426`, `:94-96` | unchanged | same |
| 2 | P1 VETO_OPPOSITION scaling by panel corroboration | `emission.py:428-436`, `:97-100` | unchanged | same |
| 2 | P2 RISK_REWARD formula and thresholds | `emission.py:438-448`, `:101-104` | unchanged | same |
| 2 | TRANSITION_ALIGN values and reserved-small comment | `emission.py:453-458`, `:450-452` | unchanged | same |
| 2 | FRESH_FLOW and UOA_CONFIRM always 0.0, reserved | `emission.py:501`, `:502`, `:13` | unchanged | same |
| 2 | P3 values (H6/H7 fail, NOT_ASSESSABLE, clears/doesn't) | `construction.py:1849-1889`, `:1857-1861`, `:1862-1866`, `:1887-1889`; `emission.py:472-473` | unchanged | same |
| 2 | P4 tier-based penalty formula | `construction.py:1892-1941`, `:1904`, `:1925-1930`, `:1932-1939`, `:1941` | unchanged | same |
| 2 | E2 absent from components dict/codebase | `emission.py:493-507` | unchanged | same |
| 2 | `base_net`/`counterfactual_net`/behavioral `net` formulas | `emission.py:460`, `:472-474`, `:510` | unchanged | same |

### From the 09-05 tier and floor, §3

| section | fact | old | status | new |
| --- | --- | --- | --- | --- |
| 3 | `_tier_for_net()` thresholds; `tier_high=6.5`, `tier_medium=4.0` | `emission.py:180-185`, `:109-110` | unchanged | same |
| 3 | `_clamp_cap()`/`_min_tier()`; `clamp_low_max_aligned=1`, `clamp_medium_max_aligned=3`; `final_tier`/`counterfactual_tier` formulas | `emission.py:188-193`, `:176-177`, `:111-112`, `:512`, `:475-477` | unchanged | same |
| 3 | `SCORE_BELOW_FLOOR` at `net < floor(2.5)`; behavioral net, not raw tier input; second check for `construction_primary_reason` | `emission.py:521-522`, `:108`, `:534-535` | unchanged | same |
| 3 | `confidence_explicit`/`declared_confidence` are plain `EmissionInputs` fields; gate E4 | `emission.py:31-32`, `:423-426` | unchanged | same |

### From the 09-05 construction, §4

| section | fact | old | status | new |
| --- | --- | --- | --- | --- |
| 4 | `ConstructionAssessment` dataclass and status vocabulary (menu/recipe/stop/void/stop_hunt/target/t1/story_magnet) | `construction.py:294-349`, `:283`, `:299`, `:306`, `:308`, `:309`, `:310`, `:311`, `:312` | unchanged | same |
| 4 | `selected_story`, `stop_boundary`, `target_matches` fields | `construction.py:304`, `:1809-1833`, `:1819-1822`, `:307`, `:1656-1670`, `:317`, `:1371`, `:1387-1431` | unchanged | same |
| 4 | `stop_source` constants `STOP_SOURCE_RECIPE`/`STRUCTURE`/`ATR` | `geometry.py:100`; `geometry.py:52-54` | moved (52-54) / moved (100) | `geometry.py:126` (stop_source field, +26 shift); `geometry.py:52-54` **unchanged**, confirmed identical text both revisions (grep-confirmed, before the ATRReading insertion point) |
| 4 | `_stop_candidates()` priority order: recipe, structure, ATR last resort | `geometry.py:321-372`, `:345-352`, `:354-364`, `:366-370`, `:41` (ATR_STOP_MULTIPLE) | moved / unchanged (`:41`) | `geometry.py:387-438`, `:411-418`, `:420-430`, `:432-436` (uniform +66 shift, grep-confirmed at 5 anchor points); `ATR_STOP_MULTIPLE` stays `geometry.py:41` |
| 4 | `plan_trade_geometry()` drops sub-tick/sub-floor risk, picks highest-priority fit | `geometry.py:396-479`, `:449-450`, `:451-452` (`ATR_STOP_FLOOR_MULTIPLE=0.5` at `:46`), `:458-465`, `:468` | moved / unchanged (`:46`) | `geometry.py:462-545`, `:515-516`, `:517-518`, `:524-531`, `:534` (+66 shift); `ATR_STOP_FLOOR_MULTIPLE` stays `geometry.py:46` |
| 4 | `risk_ticks` computed and recorded | `geometry.py:448`, `:474` | moved | `geometry.py:514`, `:540` (+66) |
| 4 | Target ladder: `TARGET_R_MULTIPLES=(1.0,2.0,3.0)`; `_target_prices()` floors T1, enforces monotone | `geometry.py:49` (unchanged); `:375-393`, `:383-388`, `:389-390` | unchanged (`:49`) / moved | `_target_prices()` at `geometry.py:441-459`, `:449-454`, `:455-456` (+66) |
| 4 | LOW-tier cap via `tier_cap_ticks()`; `low_risk_cap_ticks` field name matches `LOCKED_PRODUCT_PARAMS` | `geometry.py:298-306`; `construction.py:72`, `:86`, `:102`, `:139` | moved / unchanged | `geometry.py:364-372` (+66); `construction.py` citations unchanged (file untouched) |
| 4 | Field names are `floor_ticks`/`cap_ticks`, not `stop_floor_ticks`/`stop_cap_ticks`; ATR-derived, fails-open comment | `geometry.py:104-106`, `:432-434`, `:436-438`, `:476` | moved | `geometry.py:130-132` (+26), `:498-500`, `:502-504`, `:542` (+66) |
| 4 | Per-product `LOCKED_PRODUCT_PARAMS` table (tick, entry_anchor, stop_buffer, min_t1_ticks, etc, 12 fields x GC/ES/NQ) | `construction.py:67-112`; cross-check at `:170-216`, `:115-121` | unchanged | same |
| 4 | Common `ConstructionParams` fields (`event_freshness_s` etc, COB field bindings) | `construction.py:150-167`, `:161-167` | unchanged | same |

### From the 09-05 trigger grammar, §5

| section | fact | old | status | new |
| --- | --- | --- | --- | --- |
| 5.1 | `extract_trigger()` sequence of per-indicator checks and final-string assembly | `trigger.py:50-92`, `:1-11`, `:98-118`, `:121-159`, `:178-203`, `:206-219`, `:223-245`, `:248-283`, `:57-64`, `:85-86`, `:88-90`, `:92` | unchanged | same |
| 5.2 | `bias_tracker.py` module docstring: trigger token grammar `TYPE[:VALUE][@PRICE][#ROLE]`, conservative default | `bias_tracker.py:12-15`, `:191-194` | unchanged | same |
| 5.2 | `parse_trigger()`/`Trigger` dataclass/`evaluate_trigger()`/`parse_brief_directive()` | `bias_tracker.py:205`, `:93-98`, `:474-531`, `:474-477`, `:291-398`, `:365`, `:390` | unchanged | same |
| 5.2 | `bias_fired_trigger` is a persisted column, two table declarations | `core/booksmart_data_models.py:112`, `:160` | unchanged | `core/booksmart_data_models.py:112`, `:160` (grep-confirmed identical, even though this file gained a net +2 lines elsewhere for the new `atr_reason` columns at `:136`, `:187`) |
| 5.2 | `bias_fired_trigger` populated from `BiasStatus.fired_trigger` at attempt-record time | `orchestrator.py:2031-2033` | moved | `orchestrator.py:2040-2042` (+9; shift grows from +8 to +9 inside `_record_attempt_safely`'s body between its `def` line and the `record_attempt(` call, consistent with a new `atr_reason=` argument added to that call by `8adc7df4`) |
| 5.2 | `bias_fired_trigger` field threaded through `signals/attempts.py` at 6 sites | `attempts.py:125`, `:152`, `:197`, `:402`, `:436`, `:487` | moved | `attempts.py:125`, `:153`, `:201`, `:407`, `:442`, `:494` (grep-confirmed; shift grows from 0 to +1 to +4 to +5 to +6 to +7 across the file, each step at a new `atr_reason` field/parameter insertion added by `8adc7df4`) |
| 5.2 | `bias_status` values HOLDS/FLIPPED/INVALIDATED_AMBIGUOUS comment; `trigger` stored separately via `_record_attempt` argument | `emission.py:42` (unchanged); `orchestrator.py:1792` region | unchanged / moved | `emission.py:42` same; `orchestrator.py:1800` (`trigger=signal_trigger,`, +8, grep-confirmed) |

### From the 09-05 cadence, dedup, and cooldown, §6

| section | fact | old | status | new |
| --- | --- | --- | --- | --- |
| 6 | Signal loop interval `signal_interval_seconds=600` | `config.py:223` | unchanged | same (`config.py` untouched in range) |
| 6 | Wired to orchestrator at cited call site | `main.py:3178` | moved | `main.py:3182` (+4; `main.py`'s net diff in range is +4 lines from `bf116587`/`b24ebb45`, all inserted at lines 1919-1993, so every citation after that point shifts uniformly +4 and every citation before it is unchanged; grep-confirmed at 4 independent anchor points: `:1597` unchanged, `:3392`->`:3396`, `:6471`->`:6475`, `:6477`->`:6481`) |
| 6 | Dedup window default 10 min; orchestrator constructor default 0, converted to timedelta; per-instrument state dict | `config.py:230` (unchanged); `orchestrator.py:406`, `:454-455`, `:465` | unchanged / moved | `orchestrator.py:412`, `:460-461`, `:471` (+6, grep-confirmed) |
| 6 | `_should_suppress_directional_signal()` full predicate: zero-window/non-directional/no-prior/direction-or-elapsed/confidence-rank branches | `orchestrator.py:2078-2097`, `:2082-2083`, `:2084-2086`, `:2088-2090`, `:2092-2093`, `:2095-2097` | moved | `orchestrator.py:2088-2107`, `:2092-2093`, `:2094-2096`, `:2098-2100`, `:2102-2103`, `:2105-2107` (+10, grep-confirmed def line and body content match verbatim) |
| 6 | `_CONFIDENCE_RANK = {"LOW":0,"MEDIUM":1,"HIGH":2}` | `orchestrator.py:169` | moved | `orchestrator.py:175` (+6, grep-confirmed) |
| 6 | `_last_directional_emission` updated only on actual emission | `orchestrator.py:1801-1805` | moved | `orchestrator.py:1809-1813` (+8, grep-confirmed identical content) |
| 6 | Dedup window equals loop cadence (10 min = 10 min), so a boundary-tick repeat evades the time check | `config.py:223`, `:230` (unchanged); `orchestrator.py:2092-2093` | unchanged / moved | `orchestrator.py:2102-2103` (+10) |
| 6 | `_MECH_POSITION_OPEN_GATE = "MECH_POSITION_OPEN"` | `orchestrator.py:209` | moved | `orchestrator.py:215` (+6, grep-confirmed) |
| 6 | Mechanical-candidate open-position gate: declines a same-side repeat, allows a reversal through | `orchestrator.py:3545-3558`, `:3546-3549`, `:3550-3554`, `:3542-3544`, `:3559-3561` | moved | `orchestrator.py:3555-3568`, `:3556-3559`, `:3560-3564`, `:3552-3554`, `:3569-3571` (+10, grep-confirmed at both comment anchors: "One directive produces" old `:3542`->new `:3552`; "is already live" old `:3551`->new `:3561`) |

### From the 09-05 emission path, §7

| section | fact | old | status | new |
| --- | --- | --- | --- | --- |
| 7 | `BiasLedger` accumulates weighted contributions; `observe()`; decay default 1800.0 | `ledger.py:286-563`, `:193-224`, `:331-356`, `:60` | unchanged | same |
| 7 | `score()`/`_raw_score()`/`_signed_weight()`; EXPIRED=0, INVALIDATED=`-base*0.5` | `ledger.py:493-512`, `:514-527`, `:71`, `:68-70` | unchanged | same |
| 7 | `emission_check()`: conviction/threshold/fresh/is_new/emit formula; spending ignores `enabled` | `ledger.py:402-442`, `:403-405`, `:422`, `:423-424`, `:425`, `:444-484`, `:63`, `:481-483`, `:427`, `:433`, `:428-429`, `:418-419` | unchanged | same |
| 7 | `conviction_threshold` code default 0.60 on `LedgerConfig` | `ledger.py:64` | unchanged | same |
| 7 | GC `conviction_threshold=0.36`, `decay_half_life_s=3600.0`, `emission_enabled=true` | `gc-default.yaml:152` | unchanged | same (`config/templates` zero-diff confirmed; re-read in full this session, value and line both match) |
| 7 | ES `conviction_threshold=0.40`, `decay_half_life_s=3600.0`, `emission_enabled=true` | `es-draft.yaml:186` | unchanged | same (re-read in full this session, value and line match) |
| 7 | NQ `conviction_threshold=0.32`, `decay_half_life_s=3600.0`, `emission_enabled=true` | `nq-draft.yaml:194` | unchanged | same (re-read in full this session, value and line match) |
| 7 | `EpisodeRunner._flush_ledger()` logs gate decisions even when off; `_store_gate_decision()`/`record_gate_decision()`/`GATE_TABLE_KEY` | `episodes/runner.py:725-783`, `:735-737`, `:775`, `:785-810`; `episodes/store.py:20` | unchanged | same (`episodes/runner.py` and `episodes/store.py` outside the 14-commit file scope) |
| 7 | `_arm()` gated on `decision.emit`, publishes `EpisodeArmed` | `runner.py:812-828`, `:823` | unchanged | same |
| 7 | `EpisodeEmissionService.on_armed()`; session-prefix counting; `EpisodeEmitter.build()`; per-session budget default 3 | `episode_emission.py:269-330`, `:279`, `:280-289`, `:282-285`, `:290-292`, `:147-197`, `:168-169`; `ledger.py:85`, `:171-180` (unchanged) | unchanged | same |
| 7 | Persist-before-send: `save_signal(payload)` before delivery, skipped if save failed | `episode_emission.py:296`, `:297-305`, `:272-274` | unchanged | same |
| 7 | `EmissionEmission.to_signal()`: confidence hardcoded LOW, episode fields, no `status` key set deliberately | `episode_emission.py:87-111`, `:98`, `:101-102`, `:107-110`, `:90-92` | unchanged | same |

### From the 09-05 live outcome tracking, §8

| section | fact | old | status | new |
| --- | --- | --- | --- | --- |
| 8 | `main._persist_signal_event()` sole writer of `signal_events` rows | `main.py:1597-1611`, `:1600-1611`, `:1598-1599` | unchanged | same (before main.py's edit point) |
| 8 | `check_signal_levels()` docstring: sole producer of STOP_HIT/TARGET_HIT; cheap, never raises | `orchestrator.py:3915-4017`, `:3921-3934` | moved | `orchestrator.py:3936-4041`, `:3942-3955` (+21, grep-confirmed def line and docstring text identical) |
| 8 | Per-ACTIVE-signal loop entry; STOP_HIT checked first | `orchestrator.py:3944-3950`, `:3963-3981`, `:3965` | moved | `orchestrator.py:3965-3971`, `:3984-4002`, `:3986` (+21) |
| 8 | STOP_HIT sets `status=INVALIDATED`, publishes, `continue`s past targets | `orchestrator.py:3967`, `:3981` | moved | `orchestrator.py:3988`, `:4002` (+21, grep-confirmed and read verbatim) |
| 8 | Target evaluation flips `hit=True`/`hit_at`, publishes one TARGET_HIT per newly crossed target | `orchestrator.py:3983-4007` | moved / **changed** (see note) | `orchestrator.py:4004-4028` is the moved (+21) original loop; **new** code follows at `:4029-4031` (`if targets and not self._has_unhit_target(targets): signal["status"]="CLOSED"; mutated=True`) that has no old-file counterpart. See the §2 entry for `4af71ce2`. |
| 8 | `_persist_signal_mutation()`; docstring "TARGET_HIT/STOP_HIT lifecycle survives a container restart" | `orchestrator.py:4019-4034`, `:4022-4025` | moved | `orchestrator.py:4043-4058` (approx), docstring `:4046-4049` region (function def confirmed at `:4043`, shift +24 from this point on, growing from +21 because of the 3-line CLOSED insertion above) |
| 8 | Called from hot feed loop at cited line, throttled once per exchange-timestamp second | `main.py:6477`, `:6475-6482` | moved | `main.py:6481`, `:6479-6486` (+4) |
| 8 | Only `INVALIDATED` setter is the STOP_HIT branch; `ACTIVE` set at emission (not in this citation set) | `orchestrator.py:3967` | moved | `orchestrator.py:3988` (+21, same fact as above) |
| 8 | Price feed watched: trade-event branch, called after `heatmap.on_trade(event)` | `main.py:6477-6481`, `:6471` | moved | `main.py:6481-6485`, `:6475` (+4) |
| 8 | `_active_signals` is in-memory | `orchestrator.py:503`; referenced in docstring `:4132` | moved | `orchestrator.py:509` (+6, grep-confirmed); docstring reference now at `:4156` (+24) |
| 8 | Boot calls `rehydrate_active_signals()`, preceded by restart-resets-state comment | `main.py:3392`, `:3389-3391` | moved | `main.py:3396`, `:3393-3395` (+4) |
| 8 | `rehydrate_active_signals()`: loads persisted ACTIVE rows (24h), re-keys by string id, skips unkeyable, restores cooldown anchor | `orchestrator.py:4129-4170`, `:4146`, `:4135-4136`, `:4154-4160`, `:4167` | **changed** (behavior, not just moved) | `orchestrator.py:4153-4204`. Function grew from 42 to 52 lines. New behavior at `:4186-4193`: `complete = bool(targets) and not self._has_unhit_target(targets)`; if `complete`, sets `payload["status"]="CLOSED"` and calls `await self._persist_signal_mutation(payload)` **before** the payload is placed into `_active_signals`, and a closed payload is **not** counted toward `restored`. The old function (`orchestrator.py:4129-4170`) had no such branch: every loaded payload was placed into `_active_signals` unconditionally and always counted as restored. Docstring gains a new sentence at `:4167-4168`: "A payload arriving with every target already hit is closed here, not restored." (`load_active_signals` call now at `:4171`, +25; re-key/skip logic now at `:4179-4185`, +25; `_active_signals[signal_id] = payload` now at `:4194`, +33; cooldown restore now at `:4201`, +34) |
| 8 | Because mutations persist before rehydration reruns, a terminal signal rehydrates with true terminal state, not ACTIVE | `orchestrator.py` §8 reasoning, no separate citation | n/a (reasoning, not a citation) | Reasoning is now reinforced by the `be696087` change directly: a payload with a complete ladder is closed at the rehydration boundary itself, closing a gap the old code left (see the `be696087` entry in §2) |

### From the 09-05 persisted decision shape, §9

| section | fact | old | status | new |
| --- | --- | --- | --- | --- |
| 9 | `payload.emission_decision` set via `signal["emission_decision"] = emission_decision.to_json()`; choke-point block span | `orchestrator.py:1571`; `:1514-1671` | moved | `orchestrator.py:1579` (+8, confirmed prior session and re-derivable from the consistent +8 shift through this whole zone); choke-point block approx `:1522-1679` |
| 9 | `EmissionDecision.to_json()` always includes 7 base keys; "byte-identical 7-key payload" comment | `emission.py:139-160`, `:140-148`, `:150-151` | unchanged | same |
| 9 | When construction active, 4 more keys added | `emission.py:152-157` | unchanged | same |
| 9 | When `self.inputs is not None`, `inputs` key added | `emission.py:158-159` | unchanged | same |
| 9 | `EmissionDecision.inputs` defaults `None`; `decide_emission()` never sets `inputs=` | `emission.py:137`; `:543-555` | unchanged | same |
| 9 | Caller attaches snapshot via `replace(decision, mode=..., inputs=snapshot_inputs(inputs))` | `orchestrator.py` around `:1986-1990` | moved | `orchestrator.py:1997` (`inputs=snapshot_inputs(inputs),` line, grep-confirmed; consistent with the +8 shift zone) |
| 9 | `snapshot_inputs()` returns dict of `_SNAPSHOT_FIELDS`; field-selection comment | `emission.py:75-77`, `:59-72`, `:56-58` | unchanged | same |
| 9 | `signal_attempts.decision_json` populated from `json.dumps(emission_decision.to_json())`, passed to `_record_attempt`/`record_attempt` | `orchestrator.py:1795-1799` region | moved | `orchestrator.py:1803-1807` (+8, confirmed prior session and re-verified this session by direct read: content at old `:1795-1799` is exactly the `decision_json=(json.dumps(...)...)` block) |

**Fact count by status:** unchanged 67, moved 27, changed 2, removed 0. (One row, the one saying that a terminal signal
rehydrates with its true terminal state because mutations persist first, is prose
reasoning in the 09-05 document with no citation of its own and is not counted in either
total.)

## 2. New on the signal path

14 entries: 8 commits on the live orchestrator/signal path, 6 commits on the offline research
(tape-scoring) path, explicitly separated below.

### Live orchestrator/signal path (8 commits)

**1. `1c266c20` feat(geometry): record why the ATR is absent.**
Adds a frozen `ATRReading` dataclass (`points: float | None`, `reason: str | None`) and nine
named ATR-absence reason string constants plus an `ATR_REASONS` frozenset, all in
`geometry.py`, inserted directly after the existing `STOP_SOURCE_*` constants
(`geometry.py:56` onward at `a9698f44`, diff hunk `@@ -53,6 +53,32 @@`). Constants:
`ATR_NO_SERIES`, `ATR_NO_BARS`, `ATR_STALE`, `ATR_THIN`, `ATR_GAP`, `ATR_DEGENERATE`,
`ATR_ERROR`, `ATR_NO_PROVIDER`, `ATR_UNATTRIBUTED`. Invariant stated in the commit message:
"`points` is `None` exactly when `reason` is not." Both existing ATR entry points become
one-line delegates returning the points half, unchanged in behavior (commit message: "every
one of the 28 tests over these two functions passes untouched"). Decision number: "Green half
of D520" (commit message, verbatim).

**2. `8adc7df4` feat(signals): persist the ATR reason beside the value.**
`orchestrator.py` imports `ATR_ERROR`, `ATR_NO_PROVIDER`, `ATR_UNATTRIBUTED`, `ATRReading` from
`geometry` (replacing a bare `TARGET_R_MULTIPLES` import). Adds `reading = self._atr_reading()`
before the `record_attempt()` call inside `_record_attempt_safely` (`orchestrator.py:3823` for
the `_atr_reading()` method itself at `a9698f44`, per this session's grep). `atr_reason` is
threaded through `attempts.py` at 6 sites (`a9698f44` lines 125, 153, 201, 407, 442, 494; see
the §1 table). Migration 0045 adds a nullable `atr_reason` column to `signal_attempts` and its
staging mirror; commit message states the migration is "unapplied and the image unbuilt; the
deploy is a separate decision." Rule stated in the commit message: a provider with no
`atr_reading` records `UNATTRIBUTED`, an absent provider records `NO_PROVIDER`, a raise records
`ERROR`; rows written before the migration stay `NULL` and cannot be backfilled. Decision
number: "D520" (commit message, verbatim, no "Green"/"Red" qualifier on this one).

**3. `133bf0a3` docs(atr): retire two claims the record already refuted.**
Comment-only change in `orchestrator.py` (around the `atr_points=reading.points,
atr_reason=reading.reason,` call site, `a9698f44` near line 2071 per the diff hunk context)
correcting a stale comment that said "emission is conditional on the ATR" to state instead
that emission does not gate on the ATR and the volatility floor "fails open" when it is absent
(citing D520). Also describes (not diffed here) a test rename,
`test_every_atr_reason_is_a_distinct_string`, replacing a brittle `len(ATR_REASONS) == 9`
pin. Commit message cites D520 and D377(1) in prose; it does not self-assign a new decision
number.

**4. `aed11688` refactor(signals): extract the unhit-target predicate.**
Adds `_has_unhit_target(targets: object) -> bool` as a `@staticmethod` on `AIOrchestrator`
(new at `orchestrator.py:1130` at `a9698f44`, confirmed by grep): `return any(isinstance(t,
dict) and not t.get("hit") for t in (targets or []))`. Refactors two existing call sites,
`_select_active_position` and `_invalidate_opposing_active_signals`, to call the new helper in
place of the identical inline expression each already carried. Commit message states this is
behavior-preserving by construction and "touches no test file." Decision number: "Prefactor for
D519" (commit message, verbatim).

**5. `4af71ce2` fix(signals): close a signal whose ladder has no unhit target.**
Adds three lines inside `check_signal_levels()`, immediately after the target-evaluation loop
and before the existing comment about persisting the hit flags (new at `orchestrator.py:4029-4031`
at `a9698f44`): `if targets and not self._has_unhit_target(targets): signal["status"] =
"CLOSED"; mutated = True`. This is a new branch with no prior equivalent: previously a signal
whose every target had been hit stayed `status="ACTIVE"` indefinitely once `check_signal_
levels()` finished processing it. Commit message: "no `SignalUpdated` for the close: the last
`TARGET_HIT` of the same pass already told every consumer." Decision number: "Green half of
D519" (commit message, verbatim).

**6. `be696087` fix(orchestrator): close complete ladders on rehydrate.**
Changes `rehydrate_active_signals()` (`orchestrator.py:4153-4204` at `a9698f44`). New logic at
`:4186-4193`: for each loaded payload, `complete = bool(targets) and not
self._has_unhit_target(targets)`; when `complete`, sets `payload["status"] = "CLOSED"` and
awaits `self._persist_signal_mutation(payload)` before the payload is placed into
`self._active_signals`, and a closed payload is not counted toward the `restored` return value.
Commit message states the motivating population: rows persisted `ACTIVE` with every target
already hit exist from code that ran before the `4af71ce2` tick-loop close, and on rehydrate
the stop check (evaluated before this new close) would previously have published a stale
`STOP_HIT`/`INVALIDATED` on an already-complete ladder. Commit message states a measured
population: "7 dangling rows over 30 days, all older than the 24 hour bound, none inside it,
arriving at about 0.4 a day." No `Dnnn` decision number appears anywhere in this commit's
message, confirmed by direct reading of the full message text.

**7. `bf116587` refactor(heatmap): wire the band width through the spec.**
`main.py` changes: `_heatmap_emit()`'s `emit()` closure now reads `header.row_count` off the
decoded frame header instead of the module constant `ROW_COUNT` (`main.py:1929-1932`, diff
hunk against old `:1919-1932`); `_start_column_sampler()` now passes `row_count=product_spec.
heatmap_band_rows` into the `ColumnSampler` constructor (diff hunk against old `:1990-1993`).
Commit message states `ProductSpec` gains a `heatmap_band_rows` field and that "no product
overrides the default, so all four are identities at 1024 and nothing on the wire or in the
table moves" at this commit. Cites "the prefactor for W5 B6.4 step 2" and D497 (test
resilience methodology), not a `Dnnn` for the feature itself.

**8. `b24ebb45` test(heatmap): pin the stored band at two widths.**
`main.py` change is docstring-only: `_heatmap_emit()`'s docstring is corrected from "walking up
to 1024 payload entries" to "walking the frame's whole payload" (diff hunk against old
`:1915-1932`, unified with the `bf116587` insertion point). Companion test changes (not in the
`main.py` diff) add a fixture that emits one 1,024-row frame and one 2,048-row frame and
asserts each row against its own frame's header. `products/nq.py` gains `heatmap_band_rows=
2048` (per `nq_diff.txt`, a single-hunk addition), the only per-product override of the new
field in the 14-commit range. Commit message cites "M6 of B6.5", not a `Dnnn`.

### Offline research / review tape-scoring path (6 commits)

These implement scoring modules under `src/booksmart/research/` used to grade already-emitted
signals and hypothetical trades against recorded tape, for the weekly review itself. They are
not part of the live orchestrator emission/construction/lifecycle path; nothing here changes
what the orchestrator emits, constructs, scores, or persists.

**9. `065de57e` feat(research): score a signal against the tape.**
New file `src/booksmart/research/signal_outcomes.py` (240 lines). Reuses `Bar`, `RaceVerdict`,
`first_touch_race` from `episode_outcomes`. Races a constructed signal's three targets against
its stop, and an EP emission's level both ways at the T3 distance. States two conventions in
the module: MFE/MAE are signed rather than floored at zero; each target races independently so
one row can carry `HIT_BEFORE_STOP` on T1 and `AMBIGUOUS` on T2 in the same minute. R is
refused at zero rather than divided by.

**10. `1b986ea5` refactor(research): publish the three guards a second scorer needs.**
Renames three private helpers in `signal_outcomes.py` to public names, with no behavior change
(commit message: "Behaviour-preserving, and the whole diff says so", followed by the
statement that every changed line removes a leading underscore from a name): `_check_side` -> `check_side`, `_risk` ->
`risk_points`, `_stop_touched` -> `stop_touched`. Adds one docstring line to `stop_touched`. No
caller outside the module named any of the three before this commit.

**11. `b7568b32` refactor(research): publish the return-through-a-level guard.**
Renames `_target_touched` to `target_touched` in `signal_outcomes.py` and adds a docstring:
"Whether this bar reached a level ahead of the trade. Boundary included." Rename only, same
parameters/return type, all three call sites are inside the same file.

**12. `6a509bfd` feat(research): measure capture past the last target.**
New file `src/booksmart/research/signal_capture.py` (353 lines added; a companion test file's
import grouping changes by 2 lines, ruff-driven). Every candidate and ladder rung races through
`score_constructed` from `signal_outcomes`, so "the touch convention is identical to the
scorer's by construction rather than by resemblance" (commit message). States the shipped
ladder floors T1 at the product minimum, so "11 of the 45 signals in the window carry a T1 that
is not 1R away."

**13. `865e47c1` feat(capture): measure the rungs the pipeline clamped onto blocks.**
Docstring-only change in `signal_capture.py`, correcting the T1-floor explanation to name a
second, previously unnamed mechanism: `_clamp_targets_to_blocks` (live orchestrator method,
cited at `orchestrator.py:3822` at `2aa86bea`; confirmed by grep to now sit at
`orchestrator.py:3843` at `a9698f44`, a +21 shift consistent with the `check_signal_levels`
shift zone, since `_clamp_targets_to_blocks` sits just before it in the file).
`_clamp_targets_to_blocks` itself is pre-existing code, not touched by any commit in this
range; this research commit only documents it. Commit message states measured population: "11
of the 45 rows" and "a second mechanism," "nine rows carry one, eleven rungs in all," "worth
11.35R over the week."

**14. `656a23ea` feat(research): score the trades that follow a stop.**
New file `src/booksmart/research/signal_reversal.py` (136 lines). Scores the opposite trade and
the re-entry that follow a stop, as "pure arithmetic over `Bar`." The reversal trade is entered
at the price the original stop just paid; `StopRule` keeps two distinct rules. A trade never
entered returns `NOT ENTERED` rather than a ladder result. Imports `check_side`, `risk_points`,
`target_touched` from `signal_outcomes` (the names published by commits 10 and 11 above).

## 3. Template values

`config/templates/{gc-default,es-draft,nq-draft}.yaml` have **zero diff** between `2aa86bea`
and `a9698f44` (`git diff --stat 2aa86bea a9698f44 -- config/templates` returns empty output).
Every value below is cited from `git show a9698f44:config/templates/<file>`, read in full this
session, and is therefore identical to the `2aa86bea` value at the identical line.

**Note on `config/` as a live mount.** `config/` is bind-mounted live into the running
containers (`AGENTS.md`, "Architecture realities" section). The values below are the committed
values at the image commit `a9698f44`; they are not, on their own, proof of what a running
process actually read at any given moment, since a live-mounted file is read once and cached
per process and a config edit lands on disk ahead of any process restart that would pick it up.

| key | GC (`gc-default.yaml`) | ES (`es-draft.yaml`) | NQ (`nq-draft.yaml`) |
| --- | --- | --- | --- |
| floor (`emission.py:108`, code constant, not per-product) | 2.5 | 2.5 | 2.5 |
| tier_high / tier_medium (`emission.py:109-110`, code constants, not per-product) | 6.5 / 4.0 | 6.5 / 4.0 | 6.5 / 4.0 |
| `episodes.conviction_threshold` | 0.36 (`:152`) | 0.40 (`:186`) | 0.32 (`:194`) |
| `episodes.decay_half_life_s` | 3600.0 (`:153`) | 3600.0 (`:187`) | 3600.0 (`:195`) |
| `episodes.emission_enabled` | true (`:151`) | true (`:185`) | true (`:193`) |
| dedup/cooldown window (`AI_SIGNAL_DEDUP_WINDOW_MINUTES`, `config.py:230`) | not present in any template; code/env default only, `config.py:230` | same | same |
| min target ticks / `min_t1_ticks` | not present as a template key; `LOCKED_PRODUCT_PARAMS.min_t1_ticks=30` (`construction.py:67-112`, code constant per product) | same mechanism, code value 10 | same mechanism, code value 75 |
| `heatmap.tier_min_t1_distance_ticks` (template-level, distinct from the code-level field above) | key absent; GC's `heatmap:` block carries no `tier_min_t1_distance_ticks`/`tier:` section at all | 10 (`heatmap.tier_min_t1_distance_ticks:73`; also standalone `tier.min_t1_distance_ticks:179`) | 75 (`heatmap.tier_min_t1_distance_ticks:73`; also standalone `tier.min_t1_distance_ticks:187`) |
| `heatmap_band_rows` (new field wired by `bf116587`) | not set in `config/templates`; not a template field at all; it is a `ProductSpec` field, set per product in `src/booksmart/products/*.py` | not overridden (default 1024) | 2048 (`products/nq.py`, per `nq_diff.txt`) |

No `dedup`/`signal_dedup` key and no `floor`/`tier_high`/`tier_medium` key exists in any of the
three templates (confirmed by grep against the full text of each file, read in this session):
these stay pure code constants in `emission.py`/`config.py`, not per-product configuration.
`gc-default.yaml` carries no `tier:` section at all, unlike `es-draft.yaml`/`nq-draft.yaml`,
which both carry a standalone `tier:` block (distinct from `heatmap.tier_*`, per the 09-05
reference §4 "Standalone structure sections" note, itself unchanged and still accurate at
`a9698f44`).
