STATUS: complete  
LAST UPDATED: After reading the reversal measurement, checking all earlier same-side positions, verifying the code premises, and completing the adversarial cull.  
TOOLS: **measured** UTF-8 PowerShell reads, Python with `-B`, and read-only Git commands worked. Dedicated Read and Grep tools were unavailable, and `rg` was not on PATH. Docker database access failed. No files were edited, and the other council report was not opened.  
CHECKED: **measured** The diagnosis, scores, capture, reversal, prior findings, emission index, relevant pipeline-reference sections, ledger entries 8.36 to 8.45, brief Brier headline, bounded per-signal blocks, saved JSON tables, and cited code. The common pipeline files had no differences from dispatch revision `b7568b32`. The reversal measurement arrived during this review. Final observed HEAD was `fe09d1a1`.  
CULL: **analytic** Seventeen candidate findings were examined: twelve are retained below, and five are refuted. The overlap finding was corrected by checking every earlier position, rather than only the immediate predecessor. One calculation using incorrect column indexes was discarded and repeated using named columns, with the published 45-row, 23-T1, and 14-T3 totals as controls.

**measured:** The database probe was:

```powershell
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "SELECT current_database(), current_timestamp;"
```

Its decisive output was:

```text
permission denied while trying to connect to the docker API at npipe:////./pipe/docker_engine
```

**analytic:** Actual deployed settings, live database coverage, and explanations of individual live gate decisions remain unverified here. Existing database results are labelled **cited**, not independently measured. No test suite or file mutation was run.

**cited:** Review filenames below refer to `docs/signal-review/2026-09-05/`. Code references use repository-relative paths.

**analytic:** All verdicts, proposed rules, reversal conditions, interactions, and ordering statements below are recommendations. They are not measured performance claims. **measured** identifies computations or probes run during this review, including computations over saved artifacts.

## Part A. Options

**analytic:** For changes intended to improve performance, use one common decision rule: freeze the policy before evaluation, replay decisions in time order, include costs and unfilled entries, hold initial risk constant, and evaluate on later periods. Measure incremental results per thesis or market episode, not just per emitted row. Require a positive lower confidence bound for the claimed improvement, and check whether removing the largest winner reverses the conclusion.

| Option | Verdict | Evidence (file:line, measured/cited/analytic) | Reverses if | Interacts with |
| --- | --- | --- | --- | --- |
| **O1. Fail closed on stale tape** | **TAKE NOW**, using an explicit freshness check. Do not use missing ATR alone as proof of stale tape. | **cited:** `tasks/signal-review-2026-09-05.md:350` to `:360` names delayed sends. `src/booksmart/signals/geometry.py:281` checks `now - (bars[-1].epoch + 60) > self._staleness_s`, but `:218` also returns `None` for insufficient history. The tracker assigns `sample_ts` at `src/booksmart/ai/orchestrator.py:3941` without checking its age before judging levels. | A replay using exchange timestamps shows that the proposed freshness rule rejects healthy observations or misses delayed ones. That reverses the implementation, not the need for freshness control. | Precedes reliable evaluation of every other option. Apply to constructed signals, EP delivery, and live outcome updates. Preserve delayed events for historical reconciliation instead of silently losing them. |
| **O2. Terminal completion and whole-second sampling** | **TAKE AFTER O1**, with ordered crossings and completion tied to the actual exit plan. | **cited:** `src/booksmart/ai/orchestrator.py:3967` sets `status="INVALIDATED"` on a stop. At `:3994`, target hits change `hit`, but do not complete the signal. `src/booksmart/main.py:6476` processes the first observed print of each new exchange second. **measured:** Five of the nine invalidated T3 winners have complete live target events; four have lag disagreements. | A documented exit allocation retains quantity after the last displayed target, or replay shows that the proposed aggregation changes crossing order. | O10 and partial exits require completion based on remaining quantity. O2 alone does not prevent another signal after T3: the position selector already excludes fully hit ladders. |
| **O3. Collapse the score** | **REJECT** O3(a) as a behavior-preserving prefactor. O3(b) needs a separate measurement. | **cited:** `src/booksmart/signals/emission.py:331`: `e1 = params.w_dim * (aligned - opposed)`. At `:453` to `:458`, a recent transition contributes separately. At `:512`, aligned count also limits the tier. **measured:** Holding E3 at 1.5 produced MEDIUM with net 4.0, but LOW with net 3.0 after adding one opposed dimension or an opposite transition. | A scoped replacement preserves every emission, tier, and geometry decision on supported paths, or a deliberate behavior change passes the common performance rule. | Affects O5 thresholds, O6 geometry through re-tiering, and O4 timing. Freshness should be a validity gate, not a score bonus that other evidence can offset. |
| **O4. Test delaying the first emission** | **MEASURE FIRST: a causal thesis replay.** Compare immediate entry, delayed first entry, and separately qualified re-entry. | **measured:** The saved scores reproduce 7/22 T1-first originals and 16/23 repeats. The immediate predecessors of those repeats had thirteen stop closures, nine T3 closures, and one still-open position. **cited:** `src/booksmart/ai/orchestrator.py:2092` releases time dedup at `>=` the window. The separate position gate is at `:3545` to `:3558`. | Later-period replay shows that skipping the first opportunity improves results per thesis after costs and does not merely select more favourable market periods. Reject the delay if it fails that comparison. | Needs O1, O2, and explicit thesis identity. Do not assume the old 157 live-record pairs share the current producer, scoring instrument, or entry policy. |
| **O5. Decide what ES/NQ shadow mode is for** | **TAKE NOW:** retain it as an explicitly bounded observation mode. Do not claim the floor improves quality yet. | **cited:** `config/profiles/es-draft.yaml:24` and `nq-draft.yaml:24` specify shadow. `src/booksmart/ai/orchestrator.py:1598` applies blocking only in enforce mode, and `:1626` applies the computed tier there. `diagnosis.md:126` reports 11/23 versus 12/22 T1-first outcomes. **analytic:** This comparison does not establish equivalence or a useful gate. | A replay within each product shows that enforcement improves net results and preserves the intended opportunity set. | Keep data-quality gates separate from an experimental score floor. Coordinate any later enforcement with O3 and O6. |
| **O6. Change stop and target horizon** | **MEASURE FIRST: correct ATR units, then replay geometry and sizing together.** | **cited:** `src/booksmart/signals/geometry.py:32` to `:33` sets a 14-period ATR on **15-minute** buckets. The constructor at `src/booksmart/main.py:2451` does not override the bucket duration. `_target_prices` at `geometry.py:388` floors T1 and at `:390` spaces later rungs. **measured:** Eleven printed T1 distances differ from 1R. | A fixed-risk, executable comparison supports a wider stop or different target distance across later periods. Retain current geometry if improvement disappears after costs, sizing, or removal of the largest winner. | Must follow the entry-policy decision in O4. Defines the baseline for O10, additions, and partial exits. |
| **O7. Unblock trend evaluation** | **MEASURE FIRST: deployed `inputs_json` coverage, then DE-55.** Do not add a duplicate trend field before checking the existing snapshot. | **cited:** `src/booksmart/ai/mech_inputs.py:346` populates `trend_1h`. At `:359`, `json.dumps(asdict(inputs), default=str)` serializes the inputs. `src/booksmart/signals/repository.py:986` stores `inputs_json`. The column exists at `src/booksmart/core/booksmart_data_models.py:323`. | The deployed schema or post-deploy rows lack usable snapshots. Then repair the demonstrated persistence or deployment gap. Change the directional rule only if its held-out result beats the relevant baseline. | Supplies stratification for O4 and O6, and inputs for lifecycle evaluation. It is not evidence for suppressing every short in an up week. |
| **O8. One EP emission per nearby level, side, and hour** | **MEASURE FIRST: replay duplicate suppression and side persistence as separate policies.** | **cited:** `per-emission.md:19` to `:21` and `:26` to `:30` show bursts and a side flip. `src/booksmart/episodes/ledger.py:429` spends a fresh confirmation. `src/booksmart/signals/episode_emission.py:171` applies the session budget. **analytic:** Holding a side for several minutes does not prevent several same-side emissions. | A replay of all gate evaluations reduces repeated messages while preserving the first qualifying opportunity and improving coverage of distinct opportunities. Reject a broad price band if it merges different structures. | O1 first. Use the ledger log, including evaluations that did not become one of the 31 emissions. Freed budget changes later emissions, so filtering the 31 existing rows is insufficient. |
| **O9. Delete construction gates or force reachability** | **REJECT** this binary choice on the present evidence. Retain the observation until its intended checkpoint is judged. | **cited:** `src/booksmart/products/profiles.py:218` to `:224` identifies a deliberate pre-checkpoint enforcement guard. `src/booksmart/signals/construction.py:1743` to `:1747` tests offered anchors within a distance; an empty eligible set returns `H5_NO_RECIPE`. That does not prove last-print entry can never match an anchor. | A catalogue and reachability audit shows the experiment has no useful intended path, or an approved anchor-entry design passes an executable comparison. | O6 and O10 can use catalogue information without forcing all seven gates into production. Deleting assessment logic would also remove information useful to that evaluation. |
| **O10. Add a fourth target** | **TAKE AFTER O6 AND a fixed-quantity runner measurement.** | **cited:** `src/booksmart/research/signal_capture.py:182` credits the furthest successful rung. **measured:** The extra rung never lowers that score on any of the 45 rows. Only nineteen rows actually gain a fourth rung. An illustrative equal-allocation policy gives 13.3464R versus 14.7370R, much less than the quoted 11.35R improvement. Without 443, that illustrative improvement becomes negative. | A predefined runner allocation, stop policy, and time exit improves net results on later data. Reject it if the result depends on 443 or on knowing the eventual furthest target. | Conflicts with unconditional terminal-at-T3 behavior in O2. Needs exact target sourcing, quantity allocation, and delivery support. It is not just one more list item. |

**analytic: Ordering and the reason for each adjacency**

- **O1 → O2:** establish fresh observations before making the live outcome record authoritative.
- **O2 → O5:** define what the outcome and the observation mode mean before judging the score floor.
- **O5 → O7:** preserve the comparison population, then check whether its explanatory inputs are stored.
- **O7 → O4:** use available trend and directive lineage when separating first entries from later opportunities.
- **O4 → O6:** freeze when entry occurs before comparing stop and target distances.
- **O6 → O10:** freeze the base geometry before defining a level beyond its last target.
- **O2 → O8, as a separate branch:** EP output needs trustworthy time and event state, but does not need the constructed-signal geometry experiment.
- **O3(a) and O9 are excluded from the implementation order.** Their proposed simplifications have not earned their premises.

**analytic:** This is a dependency order for investigation and implementation. I could not verify a production deployment order from inside the containers.

## Part B. Lifecycle

**analytic:** Separate three objects: the market thesis, each entry under that thesis, and the remaining position. A thesis can survive a stopped entry, and a completed trade can be followed by another opportunity. A sixty-minute same-side rule does not identify all three.

| Step | Verdict | Objective rule, if any | Data that exists | Must be measured first | Risk if wrong |
| --- | --- | --- | --- | --- | --- |
| **1. One signal first** | **Feasible now** as explicit lifecycle bookkeeping, subject to O1 and O2. | Give the thesis an identity and each entry an identity. While a position remains open, classify new evidence as an update, an addition candidate, or an opposing candidate. After closure, evaluate a new entry separately. | **cited:** Signals, attempts, and event records exist in `src/booksmart/core/booksmart_data_models.py:60`, `:101`, and `:494`. The position selector exists at `src/booksmart/ai/orchestrator.py:1123`. | Define thesis expiry, entry activation, closure, and restart recovery. Then test whether grouping changes any intended opportunity. | Keeping only the first message could remove the later entries that supplied most of this week's successful repeats. |
| **2. After a stop, evaluate re-entry or the opposite side** | **Feasible after a causal action-selection measurement.** | Stop the prior entry first. Then allow three outcomes: no trade, a newly qualified same-side entry, or a newly qualified opposite entry. A stop alone selects none of them. | **cited:** `reversal.md:17` to `:19` supplies both counterfactuals. Stop-run reclaim, break acceptance, loading, level resolution, and flow absorption detectors are instantiated at `src/booksmart/episodes/runner.py:148` to `:170`. | Compare all three actions using only evidence available at the decision time. Include total thesis loss, costs, delayed fills, and entries that never happen. | Automatic reversal turns a normal stop or sweep into a second loss. Automatic re-entry repeatedly trades a failed thesis. |
| **3. Add when the entry works, including after a retracement** | **Feasible after measuring incremental addition value.** | Add only after a new qualifying event, with valid structure and a predefined total risk limit. Treat the addition as a new entry with its own price and stop. Do not widen the original stop to make it fit. | **cited:** Typed structure is available through `src/booksmart/signals/construction.py:1529`. Regime transitions include confirmed duration and labels at `src/booksmart/core/booksmart_data_models.py:531` to `:548`. | Measure the addition's contribution against holding the original position, at equal risk. Separate continuation additions from retracement additions. | Adds near exhaustion, increases correlated exposure, and turns a successful original entry into a losing combined position. |
| **4. Re-evaluate a stalling signal** | **Feasible now as observation; feasible after measurement as an exit or risk rule.** | At fixed checkpoints, compare progress, adverse travel, structural validity, and new opposing evidence. Missing or delayed evidence means unknown strength. It does not mean weakness. | **cited:** `SignalPathSampler` records entry activation, excursions, target crossings, and a terminal reason under `placement_path`; `src/booksmart/signals/path_metrics.py:3` to `:14`. Its horizon is 3,600 seconds at `:29`. | Measure expected progress conditional on product, session, volatility, entry type, and elapsed time. Judge the intervention against holding. | A short stall clock repeatedly exits valid trends during normal pauses. A long one keeps failed positions alive. |
| **5. Partial exits after targets and emerging weakness** | **Feasible after an allocation and execution measurement.** | Establish fixed exits as the baseline. Test one adaptive rule on remaining quantity, using a confirmed structural failure or opposing acceptance event. Keep full thesis invalidation separate from partial profit taking. | **cited:** Target-hit flags and events exist at `src/booksmart/ai/orchestrator.py:3983` to `:4006`. Structure and episode records exist. **analytic:** These inputs do not establish actual fills or remaining contract quantity. | Specify quantities, fill assumptions, costs, the remaining stop, and the final time exit. Compare terminal profit and drawdown, not furthest target reached. | Exits the profitable tail too early, produces impossible fractional-contract instructions, or leaves an undefined remainder exposed. |

**cited: What the reversal measurement establishes**

For the 22 signals stopped before any target, `reversal.md:17` to `:19` reports:

- Opposite trades: three ended with T1 as the furthest target, two with T2, nine with T3, and eight with stop.
- Re-entries: four ended with T1, ten with T3, three with stop, and five were not entered.
- Both opposite stop variants have identical results because they define the same price. The report explicitly acknowledges this at `reversal.md:134`.

**analytic:** Thus the measurement supports testing both continuation after a stop and reversal after a stop. It does not tell the system which one to choose. Both can look favourable on the same oscillating path.

**cited:** The wider population contains forty stopped rows, including trades that reached targets before their stop; `reversal.md:50`. The hypothetical trades receive their own 1,440-minute windows and exact, free fills; `:136` and `:141`.

**analytic:** Those forty rows must not become forty automatic reversal opportunities. Some original trades were already completed. Also, entry opposite the trade **at its stop** does not test whether the opposite entry was good **when the original signal was sent**.

**cited:** The reversal driver calls the same furthest-rung scorer at `scripts/score_week_reversal.py:188` and `:217`. Re-entry scoring begins after the entry bar at `:216`.

**analytic:** The reported 26R and 32.98R are therefore not executable strategy returns. An entry-bar exclusion is understandable with minute bars, but it can hide both a rapid target and a rapid stop after entry. Later evaluation needs ordered observations or explicit bounds for that uncertainty.

**Direct answer 1: What objective rules could partial exits follow?**

**analytic:** Start with a fixed allocation and use it as the control. For example, allocate predefined integer quantities to T1, T2, and a final exit. With one contract, the rule must choose a full exit or continued holding.

**analytic:** One adaptive candidate is: after T1, reduce a predefined part of the remaining position only when price confirms acceptance beyond the protected structure against the trade and a separately recorded flow observation also opposes it. Fix the acceptance duration, quantity, and remaining stop before evaluation. Compare this with the fixed allocation and with exiting the entire remainder. More conditions are not evidence of better quality.

**analytic:** Account for every unit: each filled unit ends at an actual target, stop, or time exit, and incurs its costs. “Reached T2 eventually” cannot stand in for the return of a position already partly sold or stopped.

**Direct answer 2: How can retracement be distinguished from reversal using stored data?**

**analytic:** It cannot be known with certainty at the time. Define observable evidence for competing cases:

- A retracement case retains the protected structure, fails to establish acceptance beyond it, and gains fresh evidence for continuation.
- A reversal case establishes acceptance through the protected structure, fails a reclaim or retest, and gains evidence in the opposite direction.
- An unresolved case produces no addition or reversal trade.

**cited:** Useful inputs include `public.minute_bars`; `booksmart_data.signal_attempts`, including context and decision snapshots; specialist findings and fusion panels; `booksmart_data.regime_transitions`; and the episode and ledger logs. Relevant definitions are `src/booksmart/feeds/bars/repository.py:52`, `src/booksmart/core/booksmart_data_models.py:121`, `:198`, `:231`, and `:531`, and `src/booksmart/episodes/store.py:19` to `:20`.

**analytic:** The missing evidence is a validated conditional rule connecting those observations to the value of holding, adding, exiting, or reversing. The reviewed inputs also do not establish a complete history of execution costs, fills, remaining quantity, thesis identity, and decision-time availability. A detector label is an observation, not a proven trading decision.

**Direct answer 3: Is the whole realistic at a quality that performs well?**

**analytic:** The lifecycle is realistic to build. A claim that it will produce good trading performance is not supported yet. Better bookkeeping can prevent false updates and repeated exposure without creating directional skill.

**cited:** The requested Brier figure, **-0.021**, is the **overall** brief score over 2,309 rows, not the directional arm alone; `docs/brief-brier-2026-09-04.md:48` to `:53`. Directional held-out results are weak and based on small cells; `docs/market-dynamics-ledger.md:6536` to `:6548`.

**analytic:** Negative probability skill does not prove every management policy loses money. It does remove the basis for trusting the conviction word as a reliable estimate of strength. Councils can challenge designs and evidence. Their agreement does not substitute for a causal trading comparison.

**analytic: Build order**

1. Freshness, event ordering, entry activation, and recoverable lifecycle state.
2. Thesis grouping and observation-only stall evaluation.
3. One frozen base entry, stop, target, and quantity policy.
4. Same-side re-entry and opposite-entry comparisons, with no trade included.
5. Fixed partial exits, followed by one tested adaptive exit rule.
6. Position additions last, because they increase exposure and depend on the earlier decisions being correct.

## Part C. The diagnosis

### 1. [HIGH] The ATR horizon is wrong

**cited:** `diagnosis.md:186` calls the stored ATR hourly and builds O6 around that interpretation.

**measured:** An AST check found `ATR_PERIOD=14` and `ATR_BUCKET_MINUTES=15`. The only production `MinuteBarATR` constructor supplies `sources` and `staleness_s`, with no bucket override.

**cited:** The defining lines are `src/booksmart/signals/geometry.py:32` to `:33`, and the constructor is `src/booksmart/main.py:2451` to `:2455`.

**analytic:** The reported ratios describe the stored signal ATR, whose source default is a 15-minute-bar ATR. They cannot be described as fractions of an hourly ATR. The older hourly-ATR research population in ledger entry 8.38 is a different instrument.

### 2. [HIGH] The lag exclusion arithmetic is wrong, and the threshold population changes

**cited:** `diagnosis.md:111` to `:115` says the ten lagged signals contain five T1-first and three T3-first outcomes, leaving 18/35 T1-first after exclusion.

**measured:** Recounting the named ten against both saved score formats gives **eight T1-first and four T3-first**. Excluding them leaves **15/35**, or 42.9%.

**cited:** The relevant rows are `scores.md:36`, `:37`, and `:49` to `:56`. The named lag population is in `tasks/signal-review-2026-09-05.md:350` to `:359`.

**analytic:** “Lag removal leaves the rate unchanged” is false for that population. This corrected hypothetical rate still does not establish tradable performance.

**cited:** The same feed-age table includes 489 at 275 seconds, at task line `:360`. O1 uses eight constructed signals and six EP emissions in its tradeoff at `diagnosis.md:349`, despite introducing ten and seven.

**analytic:** Define one age measurement and threshold before quoting how many emissions a guard would reject. Missing ATR, the named lag episodes, and a 180-second age threshold select different sets.

### 3. [HIGH] Nineteen field disagreements became nineteen signals

**cited:** `diagnosis.md:168` describes nineteen disagreeing signals.

**measured:** `scores.json` contains nineteen field disagreements across **nine unique signal IDs**: 426, 478, 479, 480, 482, 485, 486, 487, and 488. The split is seven T1 fields, seven T2 fields, and five T3 fields.

**cited:** `scores.md:130` to `:148` shows the repeated IDs. `scripts/score_week_signals.py:820` prints `len(clashes)`, which counts disagreement records.

**analytic:** The correction is nineteen field disagreements across nine signals. The five clean T3-then-stop status cases are a separate issue and must not be merged into that denominator.

### 4. [HIGH] The repeat diagnosis mixes time proximity, thesis identity, and open exposure

**cited:** Section 2.2 records **89 position-open declines**, split ES 17, GC 31, and NQ 41; `tasks/signal-council-2026-09-05.md:106`. It also acknowledges that individual predecessor states were not measured there at `:116`.

**measured:** For the 23 repeats, the immediate predecessor had thirteen stop closures, nine T3 closures, and one still-open position under the scorer's assumed fills and terminal times.

**measured:** Checking **every** earlier same-side signal changes the overlap answer. Four repeats, 479, 480, 482, and 485, overlap still-open 478 on the tape. Signal 489 also overlaps 478, but does not meet the sixty-minute repeat definition.

**cited:** 478's tape stop is 18:02, and its T3 was not reached; `scores.md:49`. Its live stop was 14:18:52; `per-signal-gc.md:260` to `:263`. The later send times are in `scores.md:50` to `:53` and `:57`.

**analytic:** This supports a specific reconciliation problem around 478, not a finding that all 23 repeats bypassed a missing gate. It also shows why sixty-minute dedup is an inadequate position model.

**cited:** `_select_active_position` requires an unhit target at `src/booksmart/ai/orchestrator.py:1138` and selects the newest candidate at `:1145`.

**analytic:** Consequently, 89 declines do not logically prove that every successful attempt had no earlier same-side position anywhere in memory. They prove the gate fired. Its selected-position semantics and each attempt still matter.

### 5. [HIGH] O3 is a lossy behavior change, not a prefactor

**cited:** `diagnosis.md:375` to `:377` says deleting E1 and E4 changes nothing visible.

**measured:** Executing the current pure decision function with constant MODERATE conviction and E3=1.5 gave:

```text
control:                net 4.0, MEDIUM, emit True
one opposed dimension:  net 3.0, LOW,    emit True
opposite fresh onset:   net 3.0, LOW,    emit True
```

**cited:** E1 uses aligned minus opposed evidence at `src/booksmart/signals/emission.py:331`. Transition alignment is separate at `:453`. The tier uses both net and aligned count at `:512`. Re-tiering can reconstruct geometry at `src/booksmart/ai/orchestrator.py:1631`.

**analytic:** Correlation among components warrants examination. It does not establish that one component is a sufficient replacement for the others, or that renumbering thresholds preserves behavior.

### 6. [HIGH] “No trend input” is false, and the proposed persistence work is stale against the source

**cited:** `diagnosis.md:202` and `:430` to `:432` state that the directive lacks trend input and needs it persisted.

**cited:** `src/booksmart/ai/mech_directive.py:420` reads `inputs.trend_1h`, with a 30-minute fallback. Trend changes reversal selection at `:823` and continuation eligibility at `:837` and `:845`.

**cited:** The input builder populates the field at `src/booksmart/ai/mech_inputs.py:346`, serializes all inputs at `:359`, and the repository stores that snapshot at `src/booksmart/signals/repository.py:986`.

**measured:** Git attributes the persistence implementation to `2fc3f8ae`, dated September 4, before this council.

**analytic:** Check deployed snapshot coverage before adding another column. Whether those snapshots are present in the live review population remains unverified because the database probe was blocked.

### 7. [HIGH] The fourth-rung comparison cannot establish additional profit

**cited:** `src/booksmart/research/signal_capture.py:182` computes:

```python
captured = abs(ordered[last] - entry) / risk
```

**analytic:** This selects the furthest successful target after observing the path. It never charges the extra holding exposure when a fourth target fails after T3. Adding a target therefore cannot hurt this score.

**measured:** All 45 extended ladders score at least as highly as their base ladder. Only nineteen contain a fourth rung; twenty-six retain three. The zero fallback count follows from appending to an already nonempty ladder at `scripts/score_week_capture.py:251`.

**measured:** Under an explicitly illustrative policy allocating equal quantity to each listed target, retaining the original stop, and charging no costs:

| Population | Three-target total | Extended-ladder total | Difference |
| --- | ---: | ---: | ---: |
| All 45 rows | 13.3464R | 14.7370R | +1.3906R |
| Excluding 443 | 11.3464R | 10.4745R | -0.8719R |

**analytic:** This is a sensitivity calculation, not a proposed policy or backtest result. It demonstrates that allocation can change the verdict.

**cited:** Production also constructs target payloads with `zip(plan.targets, TARGET_R_MULTIPLES, strict=False)` at `src/booksmart/ai/orchestrator.py:3780`. The scorer reads printed brief levels through `src/booksmart/research/signal_capture.py:235`, while live structural levels come from the current catalogue at `src/booksmart/signals/construction.py:1541`.

**analytic:** Adding a fourth plan price alone can lose it at serialization. Further, printed brief levels and the live catalogue are not automatically the same candidate set. O10 needs source identity, decision time, valid prices, allocation, and lifecycle handling.

### 8. [MEDIUM] The “beyond last target” aggregate includes an artificial 1R on losing trades

**cited:** `scripts/score_week_capture.py:277` subtracts the mechanical ladder score from MFE. When no target precedes the stop, `src/booksmart/research/signal_capture.py:185` assigns that score -1R.

**measured:** Twenty measurable rows reached no target before their stop. Each therefore gains 1R in the subtraction. Signal 414 has only 0.33R favourable excursion but reports 1.33R “beyond”; `capture.md:13`.

**analytic:** The 149.3R total mixes travel beyond completed targets with improvement from a loss to a hypothetical favourable exit. It is not all travel beyond targets that were reached. The narrower 14-T3 population avoids this particular denominator problem.

**measured:** Eight signals also took more than sixty minutes to reach their first T1-or-stop event. The median was ten minutes.

**analytic:** The diagnosis can describe rapid median resolution. It cannot infer from daily excursions that every plan resolves inside its first hour, or that the selected stop distance causes coin-like outcomes.

### 9. [MEDIUM] Product, side, and EP comparisons exceed what their populations establish

**cited:** `diagnosis.md:43` treats the side difference as larger than sample resolution. At `:211`, it calls EP direction the best-performing component.

**measured:** Even an optimistic calculation treating rows as independent gives approximately 37.3% to 72.4% for 15/27 LONG outcomes and 24.6% to 66.3% for 8/18 SHORT outcomes using 95% Wilson intervals.

**analytic:** One-row percentage increments are not sampling uncertainty. Repeated signals and shared market moves further reduce independence.

**cited:** EP's 73% is 19/26 decided symmetric-distance races at sixty minutes, with five neither outcomes; `scores.md:119` to `:122`. Constructed signals use their individual stops and targets, assumed entry fills, and different observation horizons; `scores.md:158` to `:178`.

**analytic:** Those figures do not rank tradable strategies. Nor does an up week measure what eighteen shorts “cost.” That needs a defined alternative policy at the same decision times.

### 10. [MEDIUM] The score-floor comparison mixes products and modes, and emitted rows cannot identify all gates

**cited:** The accepted group includes all eighteen GC signals plus only four ES/NQ signals; `tasks/signal-review-2026-09-05.md:379` to `:383`. The rejected-but-sent group contains ES/NQ only.

**analytic:** The 11/23 versus 12/22 comparison mixes product and mode with the floor decision. It neither proves improvement nor proves equivalence.

**cited:** `diagnosis.md:77` says the floor was the only gate that said no. The required council measurement records 1,055 `MECH_WAIT`, 89 `MECH_POSITION_OPEN`, and 32 `MECH_BIAS_INVALID` declines; `tasks/signal-council-2026-09-05.md:103` to `:109`.

**analytic:** An emitted-only sample is selected to have passed enforced gates. It cannot measure their total effect. The wider query also has no matching upper bound, so its 48 emitted attempts must not be treated as the same population as the 45 constructed signals.

### 11. [MEDIUM] Construction is deliberately unenforced, but permanent unreachability is not established

**cited:** `diagnosis.md:450` to `:453` moves from 45 `H5_NO_RECIPE` observations to choosing deletion or anchor-entry replacement.

**cited:** `src/booksmart/products/profiles.py:218` describes the enforcement restriction as a pre-checkpoint guard. `_select_recipe` checks the offered catalogue and proximity at `src/booksmart/signals/construction.py:1741` to `:1747`.

**analytic:** An empty eligible set can result from absent candidates, candidate state, or distance. Last-print entry does not logically prevent proximity to an anchor. Successful signals also carry this failure, so it does not by itself explain their outcomes.

**analytic:** The correct next instrument is a candidate-availability and anchor-distance audit. Deleting the assessment before that audit removes evidence needed to judge its intended design.

### 12. [HIGH] O2 understates event-order and terminal-state consequences

**cited:** `src/booksmart/main.py:6476` uses `if second != last_signal_level_second`, so it samples the first observed print in a new second. It does not select that second's last print.

**analytic:** Replacing this with high and low catches extrema but loses ordering when both stop and target occur in one second. Ordered crossing detection or an explicit ambiguous result is needed.

**cited:** The tracker records wall-clock event time at `src/booksmart/ai/orchestrator.py:3972` and `:4001`, while exchange time is available separately at `:3941`. Its stop branch runs before target processing.

**analytic:** A freshness guard must also distinguish observations before entry from valid events after entry. Delayed observations should not be announced as current trade failures.

**measured:** Only five of the nine invalidated T3 winners have all three live target events without a lag disagreement.

**analytic:** A terminal-at-T3 change alone cannot repair the other four. It also needs revision if the lifecycle later leaves a runner after T3. “No tradeoff” and “one branch fixes nine” are therefore unsupported.

**Refuted claims and controls**

1. **“The position-open gate is absent or inert.”** **cited:** The required measurement records 89 declines at `tasks/signal-council-2026-09-05.md:106`. The branch exists at `src/booksmart/ai/orchestrator.py:3545`. This suspected defect was rejected.
2. **“A T1 hit alone reopens the position.”** **measured:** The extracted selector still selected a position with one hit and one unhit target. It excluded the fully hit ladder. The controlling predicate is at `src/booksmart/ai/orchestrator.py:1138`.
3. **“Every recreate necessarily forgets the position.”** **cited:** `src/booksmart/ai/orchestrator.py:4146` loads recent active signals, and `:4161` restores them. Recovery failure and the 24-hour limit remain possible concerns, but universal forgetting is false.
4. **“Mechanical opposite signals can never receive reversal bookkeeping.”** **cited:** The mechanical builder's warning at `src/booksmart/ai/orchestrator.py:3559` is not the whole path. The later branch at `:1739` can label and invalidate an opposing position when reversal surfacing supplies it. The actual deployed flag remains unverified.
5. **“There is no existing entry-aware path observer.”** **cited:** `src/booksmart/signals/path_metrics.py:3` to `:14` defines one. It is telemetry, and it shares the current sampled observation path. Its existence does not establish actual execution fills or complete historical coverage.
