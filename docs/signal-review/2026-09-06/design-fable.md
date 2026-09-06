# Design council, Fable leg: O1 O2 O7, 2026-09-06

STATUS: complete
LAST UPDATED: final write; corrected the GC and ES pre/post-break ratio ranges against the measured table and the 09-04 feed-age lower bound (2,468 s), then closed the run.
TOOLS: Bash executes (side-effect probe `probe-bash-7f3a` written to scratchpad and found by PowerShell `Test-Path`). PowerShell executes (side-effect probe `probe-ps-9c2d` written and read back). Database reachable through `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql` from PowerShell; every query cited ran on 2026-09-06 against the live `booksmart` database. `Edit` is disabled in this session; the file was written whole with `Write` each time.
DECIDED: Q1 (repair the ATR's availability in three legs, never gate emission on it), Q2 (terminal status `HIT` at the last target flip, record-only plus one behaviour, worth doing), Q3 (`trend_1h` does not enter the score; record it and a longer horizon on the emission snapshot; activation rule stated).
OPEN: why live-source bar persistence stopped on 2026-08-19 (side finding, outside the brief); whether the boot heal ever fails in production (decides whether Q1 leg 1 alone clears the restart population); the cause of the restarts themselves (not needed for the design, needed for ops).

Reviewed against HEAD `38b34f53`. Line citations resolve with `git show 38b34f53:<path>`; the working tree has a second session's uncommitted edits and I did not check whether any of them touch the files cited. Nothing outside this file was written.

---

## 1. Answers

### Q1. What should the system do when the ATR is unavailable?

**Decision: repair (C), in three legs, and never gate emission on the ATR. What is left after the repair keeps today's behaviour (D): the floor fails open and the null `atr_points` / `stop_floor_ticks` on the payload is the marker. The overnight population emits, floored.**

#### Why the frame changes

The 1,203 null attempts partition by cause, and staleness is at most the last row (**observed**, held on the 3,659 measured; the partition is by coincidence in time with the mechanism named, and the row counts are approximate):

| population | what forces it | rows | share |
| --- | --- | --- | --- |
| Night, 22:00 to about 01:50 UTC | the 21:00 to 22:00 break leaves a hole; `_trailing_contiguous` needs 15 contiguous closed buckets, so the first value arrives 3 h 45 min after reopening (`geometry.py:29-33`, `:137-171`) **mechanism** | ~604 | 50% |
| Process restart, daytime | the warm series is seeded from the DB with **both** tapes and healed (`feed.py:257-266`, `:294-324`), but the ATR reads `SOURCE_LIVE` only (`main.py:2451-2455`), so it is blind until 15 live buckets exist. Restarts on 6 of the 9 trading days (**measured**, N2) | ~458 | 38% |
| Bar-stream hole, daytime | `db.bars_age_seconds` over 240 s at 08-25 15:00 and 19:00, 09-01 13:00 and 14:00 (**measured**); a bucket with under 12 bars is dropped and the run restarts | ~111 | 9% |
| ES and NQ daily halt 20:15 to 20:30 UTC | 20:30 attempt: newest bar 20:14, staleness (`geometry.py:281`); 20:50 attempt: the 20:30 bucket closes and the window spans the hole **mechanism** | ~30 | 2.5% |

The two clean days in the brief (09-02, 09-03) are the two trading days with no restart in the `process.memory_mb` series (**measured**). The class C attribution of the eight 09-04 null rows to feed lag is refuted: they sit inside the 12:00 restart's rebuild window and the ATR came back at 15:50 while `bridge.feed_age_seconds` read 2,468 to 2,896 s (**measured**). Bridge lag of up to 7,215 s on 08-26, 5,068 s on 08-27 and 2,985 s on 08-28 produced no null run at all (**measured**). The bar stream does not see the trade-stream lag, which is settled item 1 with a number on it.

So "fail closed on a stale tape" answers a condition that explains about 3% of the nulls and would remove 42% of the signals.

#### What the null costs today, which is why repair rather than tolerate

Emitted signals since 08-25 with geometry, by whether an ATR was present (**measured**, `booksmart_data.signals.payload`):

| product | ATR present: n, min / p10 / p50 risk ticks | ATR absent: n, min / p10 / p50 risk ticks | floor p50 when present |
| --- | --- | --- | --- |
| ES | 19: 13 / 15 / 23 | 13: 2 / 2.2 / 5 | 13.4 |
| GC | 33: 33 / 43 / 71 | 20: 7 / 12.7 / 19 | 48 |
| NQ | 31: 42 / 68 / 101 | 18: 5 / 15 / 55 | 67 |

51 of 134 signals (38%) shipped with a median stop between a fifth and a half of the floored width. The floor is not a nicety that fails open on a few rows; on the null population it is absent by construction, and the class C DOA rows (482, 485 at 18 ticks) are the visible edge of this table. `plan_trade_geometry` guarantees that when an ATR exists the floor changes **which** stop is chosen and never **whether** one is (`geometry.py:409-413`, `:455-456`) **mechanism**, so restoring the ATR changes stop widths and changes no emission count.

#### The three legs

**Leg 1. The ATR is defined over exchange minute bars whichever tape delivered them; only the freshness test stays on the newest bar.** The series already holds 16 h of both tapes after every boot (`feed.py:251-271`, `config.py:16`) and `public.minute_bars` is complete day by day (GC 1,379 to 1,381 bars per day, ES 1,365 to 1,366, through 09-04 20:59, **measured**). The ATR is the only bar consumer that filters by source: `returns.py` and `range_provider.py` carry no source filter (**measured**, grep over `feeds/bars` and `signals`). This leg removes the restart population. The docstring's reason for the filter (a pooled NQ ATR of 41.77 where live gave none, 2026-08-10) is a provenance argument, not a wrongness argument: history bars are the exchange's bars. The residual risk is a mislabelled or synthetic history bar reaching a live floor; `atr_points` stays on every attempt and signal so it is auditable, and the history tape carries exactly one bucket inside the break hour over ten days (GC, 09-03, **measured**), which is a closing-edge label, not a fabricated bar.

**Leg 2. A scheduled market closure is a permitted gap.** The window may span any gap during which the product's hours spec says the market is closed: `daily_break`, `extra_breaks` (ES and NQ declare the 16:15 to 16:30 ET halt), weekend and holiday (`products/base.py:33`, `:41`, `:50-76`; `es.py:76-77`; `nq.py:74-75`; `gc.py:59-60`) **mechanism**. The true range of the first bucket after a permitted gap is its own high minus low, with no previous-close term, so the jump across the closure never enters the average. That is the one thing contiguity was protecting (the `_trailing_contiguous` docstring names the overnight jump), and it is protected by the exclusion instead. This leg removes the night population and the ES/NQ halt population. An unscheduled hole is **not** a permitted gap; that is leg 3.

Cost, measured on the history tape over 08-25 to 09-04 (mean 15-minute true range, last 15 buckets before 21:00 versus first 15 after 22:00):

| product | pre-break / post-break, range over 9 days | direction of the error for the first hours after reopening |
| --- | --- | --- |
| GC | 0.59 to 1.01 (post-break is 1.0x to 1.7x pre-break; 8 of 9 days above 1.1x) | floor understated by up to about 40%, converging to zero by 01:45 |
| ES | 1.1 to 2.3 | floor overstated, stops wider than the night's own range would give |
| NQ | 0.9 to 1.7 | as ES, smaller |

Both errors beat the alternative in the stop-width table above, and both vanish within one window, which is exactly when today's code produces its first value. The Sunday-night ATR is Friday afternoon's for the same first window; same shape, same argument.

**Leg 3. The warm series is healed whenever it has a hole longer than `heal_gap_seconds`, not only at boot and after a reconnect.** Today the heal runs at boot (`main.py:6276`) and on reconnect (`main.py:5144-5146`, `feed.py:338-346`) **mechanism**; a mid-session hole with no reconnect stays a hole until the next restart. Healing on the hole fixes every bar consumer at once (returns, range, ATR) and, with leg 1, the ATR resumes when the heal lands rather than 3 h 45 min later. This is the right layer: the defect is a hole in the shared store, not an ATR rule.

**Residual after the three legs:** live staleness (newest bar on either tape older than 180 s) and the minutes before a heal lands. Keep D: floor fails open, marker on the payload. No gate, no carried value.

#### The overnight population specifically

Emit, with the floor from the carried-through window. 36 of the 151 signals were overnight and 35 had no floor. After leg 2 all have one, the count is unchanged, and the stops move from the 5 / 19 / 55 medians toward the floored regime. The floor's own worth (D447) is not re-argued here; if it is wrong it is wrong in daytime too.

#### Rejected

- **A, gate emission on a null ATR.** Removes 42% of signals for a condition that is 97% cold-series. Catches nothing about class A lag, because the bar stream does not see it (N3). Gates on the wrong stream.
- **B, gate only when attributable to staleness.** The discriminator exists: the staleness branch (`geometry.py:281`) is distinct from the contiguity branch (`:171`) and `db.bars_age_seconds` is published. But bar-stream staleness is a bar-feed fault while emission prices come from the trade stream, so this too gates on the wrong stream; and after legs 1 to 3 it would gate about 3% of attempts whose fix is the heal.
- **E, gate the geometry consumers.** This is today's fail-open behaviour restated, and the stop-width table is what it produces. The withheld quantity is the one that matters.
- **D as the primary answer with a static fallback floor.** A per-product constant needs a calibration nobody has run and would be wrong by session in opposite directions (GC's night range about 1.5x its late afternoon, ES's the reverse). D survives only as the residual.
- **A carried ATR (last good value, at most one window old).** Covers the same holes as leg 3 for one consumer only, adds provider state and a `carried` marker every reader must learn. Heal the store instead.
- **Widening the lookback.** The constraint is contiguity plus the source filter, not the span; a wider lookback over a cold series is still cold.
- **Skipping thin buckets in general.** Across an unscheduled hole the range is real and unknown; the answer is to fetch it (leg 3), not to drop it.

#### The one real cost

The stop-width distribution of about 38% of signals moves, targets move with it (they are R multiples), and nobody has measured the T1-first rate of floored versus unfloored stops. The next weekly review must read that shift as designed, not as a regression, and it is the natural moment to measure D447's premise.

**Should O1 be done?** Yes, reframed as an availability repair. Not as a gate.

---

### Q2. What is "terminal at T3", as a predicate?

**Predicate.** A signal becomes terminal-success on the evaluation of `check_signal_levels` in which the last unhit target's `hit` flips to True and no unhit target remains. The data is the same throttled trade print the tracker already consumes, the first print of each exchange second (`main.py:6473-6482`) **mechanism**, and the same stop-first ordering on that print stands: the stop still wins a same-print tie and targets are tested only when it was not touched (`orchestrator.py:3961-3981`) **mechanism**. The transition is atomic with the flip and its persistence. The status becomes `HIT`, the signal leaves the live set, and the stop is never evaluated against it again. Rehydration reloads `ACTIVE` rows only (`orchestrator.py:4023`, `:4133`; `signals/repository.py:162`) **mechanism**, so a `HIT` row does not come back after a restart. No new event type: T3's `TARGET_HIT` is the terminal event, and `signal_events` readers (`signals/outcomes.py`, `research/signal_outcomes.py`) are untouched.

**Why `HIT`.** The frontend already carries it (`frontend/src/store/signals.ts:18`), derives it when every target is hit (`:97`, `:118`) and lets `INVALIDATED` win over it (`:117`) **mechanism**. `SignalStatus.CLOSED` exists in `core/types.py:50` and nothing references `SignalStatus.` anywhere in `src` (**measured**, grep). One state, one name, and the frontend needs no change because it will never receive a `STOP_HIT` for a `HIT` card.

**What changes.**

- *The record, and by more than the brief says.* Since 08-25, **22 of 126 `INVALIDATED` signals carry all three targets hit in the live record, in the order `TARGET_HIT#0 > #1 > #2 > STOP_HIT`**, and **7 of 8 `ACTIVE` signals are complete ladders** waiting to be relabelled `INVALIDATED` the next time price returns to the stop (**measured**, payload joined to `signal_events` on `(signal_id, instrument)`, 29 rows listed in N4). Under the predicate all 29 read `HIT`. That is 22% of the status column in eleven days, in the direction that makes the system look worse than it is. Class F's "9" is the tape-verdict set and is the wrong denominator for this: only 1 of those 9 (485) has T3 in the live record (**measured**); the other 8 never saw a target live and belong to O1's trade-stream half.
- *One behaviour.* No `STOP_HIT` event and no Telegram stop ping after a completed ladder; and a complete ladder stops being rehydrated and stop-checked after every restart.
- *Not changed.* Position selection and reversal invalidation already skip a full ladder (`orchestrator.py:1132-1145`, `:1195-1202`) **mechanism**. `get_active_signals` (`:3912`) has no caller in `src` (**measured**, grep), so nothing reads `ACTIVE` as "still has targets".

**Worth doing?** Yes. The status column is the instrument every weekly review reads, 22% of it is wrong, and the fix is a status transition with no new event and no schema. What the plan must not claim is that it touches class F's lag rows.

#### Rejected

- **Terminal at T1 or at "any target".** The ladder is the product; partial progress is already `targets_hit k/n` on the card and in the prompt (`prompt_builder.py:2313-2327`).
- **A `COMPLETED` event type.** Redundant with T3's `TARGET_HIT`, and it touches `UPDATE_TYPES`, the frontend reducer's unknown-type branch and every event reader.
- **Changing the same-print tie.** No measured case; a single print is one price and cannot touch a target and the stop unless they coincide.
- **The sampling half (last print of the second).** Settled, not re-argued.

---

### Q3. Where does `trend_1h` enter the emission score?

**Decision: nowhere in the score, not as a gate and not as a tiebreak, now. The emission decision records the 1-hour regime and a longer-horizon regime (4 h) as inert snapshot fields with a reserved 0.0 component row, the way the score already reserves rows for later plans, so the counterfactual is measurable at the next review. It enters the net only on the activation rule below.**

**Reasons.**

1. **Double counting.** The synthesizer already conditions the directive on `trend_1h` at four points: the reversal gate (`mech_directive.py:420-429`), the R6 value clause (`:602`), the R3/R8 suspension (`:823-845`) and the exhaustion read (`:968-970`) **mechanism**. A SHORT directive emitted while the 1 h regime reads up is already the synthesizer's considered reversal call. The score's E3 is a function of that directive, and the review's class D found the score largely restates the directive. Weighting trend again re-weights one input twice.
2. **No derivation exists.** The out-of-sample record is 12 rows of `inputs_json` (of 2,439 directives), all from 09-04 17:49 to 20:00, carrying two labels, BALANCED and DRIFT_DOWN (**measured**). Held-out directional skill is negative on all three contracts (DE-52, `docs/work-inventory.md:730`, **observed**, carried as the record's claim and not re-run). Any weight chosen now is TRANSITION_ALIGN's plus or minus 1.0 by analogy, a guess with a decimal point.
3. **Wrong horizon for the class that motivates it.** Class H is "shorts underperformed in an up week", a multi-day condition. `trend_1h` is a 60-minute displacement classified against a per-product ladder (`price_regime.py:34-61`, `tracker.py:392-421`, `mech_inputs.py:101`, `:346`) **mechanism**; it flips many times a day and does not measure a week. If the score is ever to see trend, the horizon must be chosen by measurement, which is why the snapshot should carry more than one.
4. **A gate deletes the reversal class.** The R-rules exist to permit counter-trend calls on absorption and divergence. "No SHORT against TRENDING_UP" removes them in exactly the hours they are written for, on zero evidence.
5. **A tiebreak is inert by construction.** It acts only at threshold equality, so it can never be measured either way.

**When it is absent.** The snapshot field is null, the component is 0.0, and nothing gates. `trend_1h` is null when the newest bar on either tape is older than 180 s, when the 1 h window's coverage is under 25%, or when the anchor-to-latest span is under 75% of the window (`returns.py:36-67`) **mechanism**. So it is null for roughly the first 45 minutes after the 22:00 reopen and during bar-stream staleness, and, unlike the ATR, it survives a restart because the returns provider pools both tapes and has no contiguity rule. Its null population is a different and smaller shape than Q1's; Q1's legs 1 and 3 shrink it further because they heal the same series. A score input that is null for 45 minutes a day needs a null policy, which is one more reason to record it before weighting it.

**Activation rule.** Tape-scored (not live-status) T1-first rates over at least 100 mech-window signals that carry the snapshot, split aligned / opposed / neutral per recorded horizon, differing by more than the binomial resolution at that N (about 10 points per arm at 100). Then it enters as a signed component whose magnitude is set from the measured lift, at the horizon that showed it.

**Should O7 be done?** Not as framed. Threading `trend_1h` into the score is the part to refuse; recording it (and the 4 h regime) on the emission decision is the read-half work that should be done.

---

## 2. Premises

| # | claim | label | evidence |
| --- | --- | --- | --- |
| 1 | 3,659 attempts since 08-25, 2,456 with `atr_points`, 1,203 null; first 08-25 00:00Z, last 09-04 20:50Z | measured | `select count(*), count(atr_points) from booksmart_data.signal_attempts where created_at >= '2026-08-25'` |
| 2 | Every daytime null run of 17 or more attempts starts within 10 min of a process restart; restarts on 08-25 18:15, 08-26 05:33 and 06:26, 08-27 07:35, 08-28 12:44, 08-31 07:22 and 08:37 (ES), 09-04 12:00 and 17:49 | measured | contiguous-run query over `signal_attempts` (hours 02 to 20) against `system_metrics` `process.memory_mb` with `value < 0.6 * lag(value)`; table in N2 |
| 3 | No restart on 09-02 or 09-03 | measured | same memory-drop query returns no row for those dates |
| 4 | Bridge lag up to 7,215 s (08-26), 5,068 s (08-27), 2,985 s (08-28) produced no null run; on 09-04 the ATR returned at 15:50 at feed age 2,468 to 2,896 s | measured | `bridge.feed_age_seconds` hourly maxima and the 15:40 to 16:00 series; `signal_attempts.atr_points` on 09-04 15:40 to 16:40 |
| 5 | `db.bars_age_seconds` exceeded 240 s in daytime only at 08-25 15:00 and 19:00, 09-01 13:00 and 14:00, 09-04 08:00 (289 s) | measured | `component || '.' || metric_name = 'db.bars_age_seconds'` query; weekend 08-29 excluded as market closed |
| 6 | The ATR reads live bars only, staleness 180 s | mechanism | `main.py:2451-2455` `MinuteBarATR(bar_series, sources=(SOURCE_LIVE,), staleness_s=bars_cfg.staleness_seconds)`; `config.py:13` |
| 7 | The ATR is the only bar consumer filtering by source | measured | grep `SOURCE_LIVE|SOURCE_HISTORY` under `feeds/bars`: hits only in `feed.py`, `series.py`, `repository.py`, `__init__.py`; `returns.py` and `range_provider.py` have none |
| 8 | At boot the series is seeded with 16 h of both tapes and the tail healed from the history plant; heal also on reconnect | mechanism | `feed.py:251-336` (`sources=(SOURCE_LIVE, SOURCE_HISTORY)` at `:265`); `config.py:16-18`; `main.py:6276`, `:5144-5146` |
| 9 | `public.minute_bars` is complete per day and is all `history` since 2026-08-19 20:30Z | measured | per-day counts GC 1,379 to 1,381, ES 1,365 to 1,366 for 08-31 to 09-04; source/instrument query earlier in the run |
| 10 | Contiguity: 15 closed 15-minute buckets, buckets under 12 bars dropped, staleness branch separate | mechanism | `geometry.py:29-33`, `:137`, `:144`, `:171`, `:281` |
| 11 | The floor fails open on a null ATR and an ATR never declines a signal | mechanism | `geometry.py:409-413`, `:432-438`, `:455-456`; `orchestrator.py:3764-3767`, `:3790-3794` |
| 12 | Product hours know the daily break, ES/NQ extra halt, weekend, holidays | mechanism | `products/base.py:33`, `:41`, `:50-76`; `es.py:76-77`; `nq.py:74-75`; `gc.py:59-60` |
| 13 | Pre-break versus post-break mean true range per product per day (table in Q1) | measured | 15-minute bucket aggregation over `public.minute_bars` `source='history'`, 08-25 to 09-04 |
| 14 | Null-ATR signals ship median stops of 5 / 19 / 55 ticks against 23 / 71 / 101 with an ATR | measured | `booksmart_data.signals.payload` `risk_ticks`, `atr_points`, `stop_floor_ticks` since 08-25 |
| 15 | `check_signal_levels`: only `ACTIVE` processed, stop first, `INVALIDATED` on stop, targets flagged, no terminal on a full ladder | mechanism | `orchestrator.py:3942-4011` |
| 16 | Selector and reversal skip a ladder with no unhit target | mechanism | `orchestrator.py:1132-1145`, `:1195-1202` |
| 17 | 22 `INVALIDATED` and 7 `ACTIVE` signals since 08-25 carry every target hit, events `#0 > #1 > #2 (> STOP_HIT)` | measured | payload targets joined to `signal_events` on `(signal_id, instrument)`, `ts >= generated_at`; 29 rows |
| 18 | Of the nine class F ids only 485 has T3 in the live record | measured | same join restricted to the nine ids |
| 19 | Frontend has `HIT`, derives it, lets `INVALIDATED` win | mechanism | `frontend/src/store/signals.ts:18`, `:85-119` |
| 20 | `SignalStatus.CLOSED` is referenced nowhere | measured | grep `SignalStatus\.` over `src`: no hits |
| 21 | Level check runs on the first print of each exchange second | mechanism | `main.py:6473-6482` |
| 22 | Rehydration reloads `ACTIVE` rows only | mechanism | `orchestrator.py:4023`, `:4133`; `signals/repository.py:162` |
| 23 | `trend_1h` derivation and its four synthesizer consumers | mechanism | `mech_inputs.py:101`, `:346`; `price_regime.py:34-61`; `tracker.py:392-421`; `mech_directive.py:420-429`, `:602`, `:823-845`, `:968-970` |
| 24 | Returns provider null conditions | mechanism | `returns.py:36-67` |
| 25 | `inputs_json` on 12 of 2,439 directives, labels BALANCED and DRIFT_DOWN | measured | `staging_mech_directives` query |
| 26 | Held-out directional skill negative on ES, GC, NQ | observed | `docs/work-inventory.md:730` (DE-52), read, not re-run |
| 27 | `EmissionInputs` has no ATR or trend field; the snapshot is 12 fields; the score reserves 0.0 rows | mechanism | `emission.py:25-53`, `:59-72`, `:321-555` (read this run; reserved rows named FRESH_FLOW and UOA_CONFIRM) |
| 28 | Signal codes are per product per session, so event joins need `instrument` | mechanism | `orchestrator.py:1678-1684`; `signals/outcomes.py:63-66` |
| 29 | `get_active_signals` has no caller | measured | grep `get_active_signals` over `src`: definition only at `orchestrator.py:3912` |

## 3. Disagreements with the brief

1. **"Only 5 of the 9 invalidated T3 winners have clean events."** Joined on `(signal_id, instrument)`, 1 of 9 (485) has T3 in the live record; 3 have T1 only; 5 have `STOP_HIT` only. Whatever "clean" meant, the number that matters for the status half is not inside the 9 at all: it is 22 `INVALIDATED` plus 7 `ACTIVE` complete ladders across the window.
2. **"The cause of the daytime population is OPEN."** Closed here: restarts on 6 of 9 trading days, each costing 3 h 45 min on every product restarted, plus two bar-stream holes. The two clean days are the two no-restart days. Class C's "8 rows read as feed lag" is refuted by the ATR returning at 15:50 at peak lag.
3. **The O1 frame, "fail closed on a stale tape".** Staleness is the 180 s branch and accounts for at most the ~3% residual; 97% of the nulls are a cold series. Settled item 1 is confirmed and now measured (7,215 s of bridge lag never nulled the ATR).
4. **Settled item 3, "what cannot see it is the emission score".** True as a mechanism. I disagree with the implied action: the score should not see it yet.
5. **Side finding, outside the brief.** `minute_bars` has no `source='live'` row after 2026-08-19 20:30Z; every bar since is written by heals. Not load-bearing for the design (the DB is complete either way), but leg 1 makes the ATR depend on that store, so whoever owns bar persistence should know.

## 4. What would change my answer

- **Q1 leg 1:** evidence that the boot heal fails often (`bars.reconnect_reheal_failed` frequency, or a thin series after a restart) would make a carried ATR worth its state; a synthetic or mislabelled bar found in the history tape would reverse pooling.
- **Q1 leg 2:** a tape-scored comparison showing floored night stops underperform unfloored ones would put D447's floor in question, not this design; I would then argue the floor, not the availability.
- **Q1 no-gate:** a measured case where a null ATR coincided with a wrong emission *price* would move me toward B; none exists, because the price is on the other stream.
- **Q2:** a consumer that reads `status == 'ACTIVE'` as "ladder still open" would need the `HIT` state added to it; none found. A request for a Telegram "ladder complete" message is a formatter decision, not a change to the predicate.
- **Q3:** the activation rule in the answer; or evidence that the synthesizer's use of `trend_1h` is bypassed in production (R-rules suspended), which would weaken the double-counting argument and leave only the evidence argument.

---

## Working notes (measured, in the order run)

### N1. The brief's headline numbers reproduce
`booksmart_data.signal_attempts` since 2026-08-25: **3,659 rows, 2,456 with `atr_points`, 1,203 null**, first row 08-25 00:00:00Z, last 09-04 20:50:00Z. **measured.**

### N2. The daytime null population is process restarts, not staleness
Contiguous runs of null `atr_points` in hours 02 to 20 UTC, per instrument. Every run of 17 or more attempts starts within ten minutes of a **process restart**, where a restart is a `process.memory_mb` sample under 60% of the previous sample for that instrument (the fresh-process baseline is 225 to 280 MB against 660 to 975 MB before the drop):

| restart (memory drop) | null run start | run end | n per product |
| --- | --- | --- | --- |
| 08-26 05:33 ES NQ; 06:26 GC ES | 05:40 ES NQ; 06:30 GC | 10:10 all three | 28, 28, 23 |
| 08-27 07:35 all three | 07:40 | 11:20 | 23, 23, 23 |
| 08-28 12:43-12:44 all three | 12:50 | 16:20 | 22, 22, 22 |
| 08-31 07:22 all three; 08:37 ES | 07:30 | 11:10 (ES 12:20) | 23, 23, 30 |
| 09-04 11:59-12:00 all three | 12:00 | 15:40 | 23, 23, 23 |
| 09-04 17:49-17:50 all three (the deploy) | 17:50 | 20:50 (close) | 19, 18, 17 |

3 h 45 min after a restart is 22.5 attempts at the 10-minute cadence, which is what every run measures. **The two clean days, 09-02 and 09-03, are the two days with no restart in the memory series.** **measured** (first restart per day: 08-25 18:15, 08-26 05:33/06:26, 08-27 07:35, 08-28 12:43, 08-30 08:36 Sunday, 08-31 07:22, 09-01 21:16 inside the break, 09-04 12:00; none on 09-02 or 09-03).

Two daytime runs are not explained by a memory drop and are explained by a bar-stream hole: 08-25 15:30 (one attempt) then 15:50 to 20:50 on all three (`db.bars_age_seconds` 317 to 354 s in the 15:00 hour, 822 to 835 s in the 19:00 hour, and a restart at 18:15 inside the run), and 09-01 14:00 (one attempt) then 14:20 to 17:40 on all three (`db.bars_age_seconds` 563 to 569 s at 13:00, 760 to 767 s at 14:00). A hole of 5 or more minutes empties a bucket below 12 bars, the bucket is dropped, and the 15-bucket run restarts.

The ES and NQ single-attempt nulls at 20:30 and 20:50 every day, absent on GC, are the equity-index daily halt 20:15 to 20:30 UTC: at 20:30 the newest bar is 20:14 so the 180 s staleness test fails, at 20:40 the empty 20:15 bucket is closed and dropped so the newest 15 buckets are still contiguous, at 20:50 the 20:30 bucket closes and the run now spans the hole. **mechanism** (`geometry.py:137`, `:144`, `:171`, `:281`) and **measured** (hour 20: ES 24 of 45 null, NQ 24 of 45, GC 12 of 54).

### N3. Bridge feed lag does NOT null the ATR
`bridge.feed_age_seconds` exceeded 180 s in these daytime hours with **no** null run: 08-26 13:00 to 19:00 (peak 7,215 s), 08-27 13:00 to 20:00 (peak 5,068 s), 08-28 14:00 to 20:00 (peak 2,985 s). On 09-04 the ATR **returned at 15:50** while feed age read 2,468 to 2,896 s between 15:40 and 15:59. So the ATR staleness test does not see trade-stream lag, which is the settled item 1 restated with a number. **measured.**

Consequence for the diagnosis: class C attributed the eight null rows on 09-04 (478 to 488, 14:10 to 15:40) to the lag. They sit inside the 12:00 restart's rebuild window (12:00 to 15:40) and the ATR came back at 15:50 at peak lag. The attribution is refuted; the rows are the restart population.

### N4. Q2 groundwork
- `check_signal_levels` (`orchestrator.py:3942-4011`) evaluates the stop first on every print for every `ACTIVE` signal and never marks a fully-hit ladder terminal, so a stop touched after T3 writes `STOP_HIT` and `INVALIDATED`. **mechanism.**
- `_select_active_position` (`:1132-1145`) and `_invalidate_opposing_active_signals` (`:1195-1202`) already skip a ladder with no unhit target, so a terminal status frees no position. **mechanism**, confirming settled item 2.
- Of the nine class F ids, joined to `signal_events` on `(signal_id, instrument)`: 426, 478, 480, 486, 487 carry only `STOP_HIT`; 479, 482, 488 carry `TARGET_HIT 0` then `STOP_HIT`; **only 485 carries T1, T2, T3 and then `STOP_HIT`** (15:00:55, 15:02:10, 15:02:10, 15:10:03). **measured.**
- Complete ladders since 08-25 (**measured**): `INVALIDATED` with `#0 > #1 > #2 > STOP_HIT`: GC 250826ASIA2, 250826ASIA5, 260826ASIA2, 260826NY1, 270826NY1, 280826ASIA1, 280826LON1, 020926ASIA3, 020926LON1, 040926NY5; ES 250826LON3, 260826NY2, 270826ASIA3, 010926LON2; NQ 260826ASIA1, 260826ASIA3, 270826SYD1, 270826LON2, 310826LON1, 030926ASIA3, 040926LON1, 040926LON2 (22). `ACTIVE` with `#0 > #1 > #2` and no stop: GC 270826ASIA2, 020926ASIA5, 030926ASIA1; ES 030926NY1; NQ 260826NY3, 030926ASIA2, 030926NY1 (7).
- Signal codes are per product per session (`count_signals_for_session`, `orchestrator.py:1678-1684`; `outcomes.py:63-66` says so), so `signal_events.signal_id` alone is ambiguous across products and every join needs `instrument` as well. **mechanism.**
- Live status distribution over all signals: INVALIDATED 306, ACTIVE 140, null 43 (43 = the episode emissions and the bare-instrument rows, which carry no status). **measured.**

### N5. Q3 groundwork
- `trend_1h` is `ladder['1h']['price_regime']` (`mech_inputs.py:101`, `:346`), the 1-hour net displacement classified against per-product thresholds into BALANCED / DRIFT_UP / DRIFT_DOWN / TRENDING_UP / TRENDING_DOWN, or None when returns are unavailable (`price_regime.py:34-61`, `tracker.py:392-421`). **mechanism.**
- The synthesizer consumes it in the reversal gate (`mech_directive.py:420-429`), the R6 value clause (`:602`), the R3/R8 suspension (`:823-845`) and the exhaustion read (`:968-970`). **mechanism.**
- `staging_mech_directives.inputs_json` is populated on **12 of 2,439** rows, all between 09-04 17:49 and 20:00. Labels seen: BALANCED 6, DRIFT_DOWN 6. **measured.**
- `BarReturnsProvider` pools both tapes (no source filter) and returns None on staleness over 180 s, coverage under 25%, or span under 75% of the window (`returns.py:36-67`). **mechanism.**
- Held-out directional skill is negative on every contract (DE-52 amendment, `docs/work-inventory.md:730`), carried as the reader's claim, not re-run here. **observed.**
