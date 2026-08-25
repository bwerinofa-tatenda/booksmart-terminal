# Absorption / sweep one-sidedness gate + band recalibration - council review

```
STATUS: in progress
LAST UPDATED: opus leg written in full (verdict, 16 findings, cull, axis coverage,
              7 probes and 12 independent mutants, all recorded below)
LEGS: opus: blind review WRITTEN (this file, section "Opus leg")
      codex: dispatched concurrently by the caller; NOT captured in this file yet.
             This agent carries no Agent tool and did not dispatch it.
CONFIRMED: O1..O16 (opus leg), each with the probe or mutant that settles it
OUTSTANDING: the codex leg's raw output must be appended verbatim under its own
             heading BEFORE any consolidation; then merge, dedupe, adjudicate.
```

Reviewed at `9d3315c4` (`git diff 05992566~1..HEAD -- <the seven in-scope paths>`).
Cite findings against that revision (`git show 9d3315c4:<path>`), not the working copy.

---

# Opus leg (blind, written before any second-leg output was read)

## Verdict

**NEEDS-FIXES.** Two blockers, both compositional: neither is visible from inside a
single phase, both are live on the emission path the moment this deploys.

The premise of the change is right and I want to say so plainly before the findings.
Label truth is the correct justification, the P0.1 self-refutation is honest work, and
Corrections 1 and 2 in Phase 0 each caught a real methodological error before it
shipped. Three of the four code fixes are correct as written and well pinned. What
fails is the *composition*: Phase 2b's cooldown widened by Phase 3's bands now starves
live candidates, and Phase 2d's "keep RATIO unchanged" against Phase 3's bands hands the
sweep channel to a path gated on a deliberately-low percentile.

## Cull

24 raw candidates -> **16 verified, 8 refuted**. The eight refuted are listed at the end
with the evidence that killed them; three of them were my initial reading of the change
and were wrong.

## Blockers

### O1 [BLOCKER] `detector.py:178-186` + `:639-654` - the band cooldown starves live pending candidates, converting genuine one-sided flow into a "mixed" fizzle

`on_trade` gates accumulation behind `if not cooling`, and `_apply_cooldown` now writes
`2*int(hold_band_ticks)+1` levels. Those two facts did not interact before this change,
because the only cooled level was the emitted one and its candidate had just been popped
by `_emit_sweep`/`_emit_rejected`. They interact now: an emission at P cools P +/- band,
and any **pending candidate** inside that band stops accumulating.

Measured (probe 2, `scratchpad/probe_absorption.py`), GC-shaped config, `hold_band_ticks=3`:

```
candidates: [3350.0, 3350.2]           # A one-sided, B mixed 30/30, 2 ticks apart
A emitted: 1   cooled levels: 7   3350.2 cooled: True
B after 200 BUY lots at its own level: (30, 30)     <- all 200 lots discarded
-> starved: True
```

Failure scenario, live. NQ. A one-sided burst at 20 000.00 emits. `_apply_cooldown`
cools 27 levels, 20 000.00 +/- 3.25 points, for `cooldown_ms` = 30 s. A separate,
genuine, 100%-one-sided institutional burst begins at 20 001.50 two seconds later, at a
level that already holds a pending candidate. Every one of its prints is dropped on the
floor. The candidate finalises on its 45 s deadline carrying only the volume it held
before the cooldown landed, is scored `_is_one_sided` on that truncated sample, and
fizzles as `mixed` or `mixed-break`. A real sweep is silently converted into a fizzle by
an unrelated emission 6 ticks away.

Three compounding effects, each verified in code:

1. `_retry_anchor` is reached only from `_accumulate_candidate` (`detector.py:263`),
   which is behind the same `if not cooling`. So a cooled candidate never retries its
   anchor and its `refill_ratio` stays NULL - **fix 4 is disabled for exactly the levels
   fix 2 cools**.
2. The cooled region is not one band. Probe 1 shows one push emitting at five adjacent
   levels in a single `on_trade`; each emission writes its own band, so the union can be
   far wider than `2*band+1`.
3. Blast radius scales with the product, and it scales with the number Phase 3 *just
   raised*: ES 5 levels (1.00 pt), GC 13 levels ($1.20), **NQ 27 levels (6.50 pts)**,
   each for 30 s (probe 6). NQ's cooled band went from 17 levels to 27 as a side effect
   of a band that was re-derived for a completely different purpose.

Why it is a blocker rather than a major: it is a *new* false negative on the live
emission path, it defeats two of the change's own four fixes, and it has no test.

**Fix.** The cooldown's job is to stop a level *re-arming*, not to gag a candidate that
is already open. Skip the `cooling` check when `price in self._candidates`:

```python
if price in self._candidates:
    self._accumulate_candidate(self._candidates[price], trade, current_mid)
elif not cooling:
    self._promote_if_triggered(trade, price, ts, current_mid)
```

(and keep the existing `not cooling` guard on the RATIO call at `:190` or move it with
the same reasoning - state which, deliberately). Add a red test: two adjacent candidates,
one emits, the other must still accumulate.

### O2 [BLOCKER] `detector.py:363-368` vs `config/templates/*.yaml` - after the recalibration the RATIO path emits `outcome="BROKEN"` at `hold_band_ticks`, deep inside the new break band

`_check_ratio_exit` fires on `directional > self.config.hold_band_ticks`. Phase 3 raised
`break_band_ticks` by 4-8x and left `_check_ratio_exit` reading the *hold* band, which
Correction 1 deliberately redefined as a **low** percentile (p25 of final displacement).
The result is a sweep-emission threshold derived from the low tail of ambient
displacement.

Measured (probe 4), each product at its shipped constants:

| prod | hold | break | RATIO fires at | outcome | label |
|---|---|---|---|---|---|
| ES | 2 | 13 | 3.0 t | BROKEN | SWEEP/RATIO |
| GC | 6 | 40 | 7.0 t | BROKEN | SWEEP/RATIO |
| NQ | 13 | 95 | 14.0 t | BROKEN | SWEEP/RATIO |

Compare P0.2's own ambient table: GC p50 45s excursion is 23 ticks and NQ's is 52. A
GC event labelled BROKEN on a 7-tick move, in a tape whose median active minute
excurses 23 ticks, is the *exact* defect the audit condemned - "a 6t adverse wiggle
inside a 22t-per-minute tape is not evidence" - re-entering through the other door.
On ES it is worse than nominal: RATIO fires at 3 ticks, **below** the 3-tick break band
the audit called "inside the noise", while the band now nominally reads 13.

Three consequences that make this a blocker rather than a note:

- **Completion criterion 2 becomes unachievable by construction.** It reads "every
  post-fix SWEEP has `|displacement_ticks| > break_band`". Every RATIO sweep violates it.
  Phase 4 will measure this and cannot pass.
- **RATIO becomes the dominant sweep path, not the dead one.** The plan's 2d rationale
  ("Phase 3's wider bands open a real (hold, break] window") is correct and is the
  problem: the window went from 1-4 ticks wide to 11 / 34 / 82 ticks wide. IMPACT now
  needs 13/40/95 ticks. Nearly every sweep that still emits will be a RATIO sweep, so
  the channel's label truth is decided by the one threshold nobody re-derived.
- It is invisible per-phase. Phase 2 reviewed "RATIO unchanged" and Phase 3 reviewed
  "bands recalibrated". Both are individually defensible; the product is not.

**Fix.** Give RATIO its own threshold rather than borrowing `hold_band_ticks`. The
minimum honest change is `directional > self.config.break_band_ticks` (RATIO then means
"one-sided volume dominance *and* a real break", differing from IMPACT only in requiring
the volume evidence). If a genuine mid-window is wanted, add
`ratio_min_displacement_ticks` derived from tape the way the other two were, and say what
percentile it is. Either way it needs a decision row, because 2d's "keep, unchanged" is
now the wrong call for a reason that did not exist when it was taken.

## Major

### O3 [MAJOR] `detector.py:265-282` + `:437-441` - the `_retry_anchor` fix biases `refill_ratio` to PASS, and silently changes what the persisted column means

The premise of fix 4 is right: `OrderBook.get_level_volume`
(`feeds/rithmic/order_book.py:409-411`) returns `level.total_size if level else 0` and
never `None`, so the old `is None` test was unreachable with a book attached. But the
replacement retries **until the read is non-zero**, on every subsequent same-price trade.
The anchor therefore becomes *the first non-zero depth observed at any point during the
window*, which for a level the burst just consumed is a post-burst refill, typically
small. `refill_ratio = end_level_volume / anchor_vol` then divides by a small number.

Measured (probe `scratchpad/probe_refill.py`): ask 200 pre-burst -> 0 at promotion ->
20 mid-window -> 30 at finalise.

```
anchor at promotion: 0
anchor after first non-zero read: 20
emitted: outcome=HELD refill_ratio=1.5
```

The level ended at 30 against a pre-burst resting size of 200. The true refill is 0.15,
which fails the `>= 0.5` HELD gate. The shipped ratio is **1.5**, which passes it three
times over. The docstring's stated purpose is "the refill half of HELD went unverified";
the change replaces an auto-pass NULL with a number whose construction biases it to pass.
That is the opposite of the stated intent, and it is the harder failure to notice because
the field is now populated.

Second-order: `refill_ratio` is persisted (`core/models.py:433`) and shipped to
specialists. Its denominator changes meaning at this deploy with no marker on the column,
so post-fix rows are not comparable to the 10 days the audit measured. This project has
a memory entry (`sample_count changed meaning mid-column`) about precisely how expensive
that is, and the same mistake is being made again.

**Fix.** Anchor the refill on a pre-burst reading. The accumulator already opens before
the burst completes: capture `anchor_bid/ask_volume` at `_PriceLevelAccumulator` open
(`_promote_if_triggered`, first trade at the level) and carry it into `_Candidate`.
Failing that, keep the retry but record which read it came from (`anchor_source:
"promotion" | "retry"`) on the event, so a consumer can tell the two apart, and pin the
distinction in a test - the present test (`test_absorption_detector.py:1240`) asserts only
`refill_ratio is not None` and passes equally under either semantics.

### O4 [MAJOR] `detector.py:306-335` - the band cooldown does not stop the burst it was written to stop

`_scan_impact` iterates every pending candidate and never consults `_cooldowns`. The
cooldown gates only *promotion* in `on_trade`. So the measured problem - "34% of NQ
sweeps arrived within 5s of the prior one", quoted in `_apply_cooldown`'s own docstring
at `:643-645` - is only half addressed: re-arming is suppressed, simultaneous emission
across already-open adjacent candidates is not.

Measured (probe 1): five one-sided candidates armed one tick apart; one push past the
break band emits **five sweeps inside a single `on_trade` call**.

```
candidates armed: [3350.0, 3350.1, 3350.2, 3350.3, 3350.4]
SWEEPS EMITTED IN ONE on_trade: 5 [3350.0, 3350.1, 3350.2, 3350.3, 3350.4]
```

This reaches the live signal path. `ai/mech_dimensions.py:588-604` `_realized_break` takes
`max(candidates, key=_event_ts)` over the sweep list; five sweeps share a timestamp, so
`max` returns the first in list order - the oldest-armed candidate, which is arbitrary
with respect to the market. That event's `price_level` becomes the liquidity dimension's
`primary_level`, which R2 reads, invalidation selection reads, and the VP co-location
weight in fusion reads. A live signal's invalidation level is being chosen by deque
insertion order among a tie.

**Fix.** Check the cooldown inside `_scan_impact` before emitting, or collapse a
same-scan multi-level break to one event (the widest displacement, or the largest
volume). Note that the honest version of this fix will interact with O1, so decide the
two together.

### O5 [MAJOR] `detector.py:639-654` - the cooldown band width and the never-shorten guard are both unpinned; two independent mutants survive

I ran 12 mutants of my own against `tests/test_absorption_detector.py` and
`tests/test_bias_tracker.py` (`scratchpad/mutants.py`, applied as runtime rebinds; no repo
file touched). **10 killed, 2 survived, and both survivors are on `_apply_cooldown`** -
the single function in this change with the widest blast radius.

| mutant | result | killed by |
|---|---|---|
| M1 `_is_one_sided` always True | KILLED | 6 tests |
| M2 `>=` -> `>` (boundary) | KILLED | `test_break_at_the_one_sided_boundary_emits` |
| M3 cooldown reverts to one price | KILLED | `test_cooldown_covers_the_hold_band_not_one_price` |
| **M4 band -> `band - 1`** | **SURVIVED** | - |
| **M5 drop the "never shortens" max guard** | **SURVIVED** | - |
| M6 accumulator fraction -> 0.0 | KILLED | `test_tiny_accumulator_does_not_feed_the_adaptive_floor` |
| M7 `_retry_anchor` back to `is None` | KILLED | `test_zero_absorbing_anchor_is_recaptured_within_the_window` |
| M8 fizzle reason back to plain `mixed` | KILLED | `test_mixed_break_is_counted_as_a_fizzle_reason` |
| M9 `_level_fizzles` counts mixed breaks | KILLED | same test, second assertion |
| M10 bias filter removed | KILLED | 2 bias tests |
| M11 missing field passes | KILLED | `..._absent_one_sided_field_is_not_fired` |
| M12 short-circuit on first price match | KILLED | `..._mixed_does_not_mask_one_sided...` |

**M4.** `test_absorption_detector.py:1186` uses `hold_band_ticks=3.0` and probes 2 ticks
away (cooled) and 6 ticks away (not cooled). Any band in `{2, 3, 4, 5}` satisfies both,
so the test pins a 4-wide window rather than the width. The author applied the
project's own "arms that straddle a boundary pin which side each case falls on, only an
arm ON it pins where the boundary is" lesson correctly to the one-sidedness gate (M2 dies
on the boundary arm) and then did not apply it to the cooldown.

**M5.** "An existing later expiry is never shortened" is asserted in the docstring at
`:646-647` and tested nowhere. It is not decorative: `_emit_sweep` derives `until` from
the trade's `exchange_ts` while `_emit_absorption` derives it from `event.timestamp`, and
Rithmic timestamps can arrive out of order through the bridge, so a later call carrying an
earlier `until` is reachable. The guard is the whole protection and nothing holds it.

**Fix.** Two arms on the existing test at exactly `hold_band_ticks` (3350.3 cooled) and
`hold_band_ticks + 1` (3350.4 not cooled); one test that applies a long cooldown then a
short one at an overlapping level and asserts the longer expiry survives.

### O6 [MAJOR] `detector.py:337-342` + `config.py:39` - `min_one_sided_ratio` is the one number that decides whether a SWEEP label is true, and it is the only number in this change that was not derived from tape

Every other constant here was re-derived and its derivation written into the template
line: break = p90 excursion x0.87, hold = p25 final x0.87, the accumulator floor is an
explicitly flagged judgement knob. The threshold that now decides whether an event may
wear the SWEEP label was inherited unchanged from a different decision (the HELD /
REJECTED classification) and is not mentioned in Phase 0 at all.

0.60 admits a 60/40 split, i.e. `volume_delta_ratio` 0.20. The audit's own framing is
that ES's median sweep at ratio 0.10 (55/45) is "ambient churn wearing the SWEEP label".
0.20 is one notch above that. If the entire justification for the change is label truth,
then 60/40 flow called "one-sided flow overwhelming a level" is a weak claim to leave
un-derived, especially since P0.2 established that the tape data needed to derive it is
available.

It also produces an internal inconsistency: a SWEEP may now be 0.60-sided (IMPACT) or
0.85-sided (RATIO, via `sweep_ratio_threshold` 0.70 on `|buy-sell|/total`). Two different
one-sidedness bars for one label, and `_eval_sweep` fires the mech path on either.

**Fix.** Either derive it (the distribution of `volume_delta_ratio` per product is one
query against `public.sweep_events` and Phase 0 already ran harder queries than that), or
record it as a deliberately-inherited constant with a `Dnnn` row saying so and a removal
trigger. Do not leave it as the only silent number in a change whose thesis is that the
numbers were wrong.

### O7 [MAJOR] `config/templates/gc-default.yaml:12-13` vs `indicators/absorption/config.py:37-38` - GC's dataclass defaults now diverge from its shipped values, breaking the golden fixture's own stated invariant with no authorized-move entry

`tests/fixtures/golden_config_gc.json` is a write-once fixture whose docstring
(`tests/test_config_golden_snapshot.py:9-38`) records three authorized moves, and each one
says the same thing: *"The dataclass default and `gc-default.yaml` moved with it - this
fixture pins all three equal, so they can only move together."* This change moves the
template and not the dataclass, and adds no fourth entry.

Measured (probe `scratchpad/probe_gate.py`):

```
Resolved GC absorption config as shipped: break_band_ticks 40, hold_band_ticks 6
BARE (no template) load_absorption_config(): break_band_ticks 5.0, hold_band_ticks 3.0
```

So `AbsorptionDetector(bus)` with no config (`detector.py:112`, `config or
AbsorptionConfig()`) now yields the *superseded, measured-as-broken* bands. That fallback
is unreachable from `main.py:2538-2541` today, which is why this is major and not a
blocker - but this repo has already ruled that this exact shape is a defect:
`indicators/liquidity/heatmap.py:86-89` was changed to *raise* `ValueError` with the
comment "no silent gold preset", for the same reason.

Two sentences in the tree are now false and were both edited or read by this change:
`config/templates/gc-default.yaml:3-4` ("The golden snapshot test proves loading this
template is byte-equivalent to not loading it") and
`indicators/absorption/config.py:29` ("Defaults are for GC (gold futures)").

The plan itself instructed the other route - Phase 3 / `NEXT` says "Update
`tests/fixtures/golden_config_gc.json` in the SAME commit or the GC golden config test
fails" - and the deviation to a fixture exclusion is recorded in no `DECIDED` block.

**Fix.** Pick one and record it: (a) move the dataclass defaults to 40/6, update the
fixture, and append authorized move 4 to the snapshot docstring - restoring "all three
move together"; or (b) keep the exclusion, but then make `AbsorptionConfig`'s docstring
say the two bands are template-owned and no longer GC values, correct the gc-default.yaml
header, and consider making the bare `AbsorptionDetector` fallback raise the way the
heatmap's does. Either way a `Dnnn` row.

### O8 [MAJOR] `detector.py:443-449` - three forces move the HELD rate at once and only the sweep channel has a darkness watch

Widening `break_band_ticks` loosens `peak_displacement_ticks <= break_band_ticks`;
widening `hold_band_ticks` loosens `abs(final_disp) <= hold_band_ticks`; the O3 refill
change tightens `refill_ratio is None or refill_ratio >= 0.5` on the 63-74% of HELD
emissions that used to auto-pass on NULL. The plan predicts "materially more HELD" from
the first two and does not account for the third at all.

Completion criterion 3 watches only "no product's sweep channel goes fully dark", and the
rollback knob is band-only (p90 -> p80). Neither covers the HELD channel moving, and
neither covers the *other* tightening this change ships: with tiny accumulations removed
from `_volume_history` (fix 3), GC's adaptive floor - measured as never engaging,
`threshold_used` exactly 50 on every emission - can now engage and raise GC's promotion
trigger. GC is the healthy channel (91% one-sided). It is receiving a 8x band widening, a
one-sidedness gate, an adaptive-floor unblocking and a refill-gate tightening
simultaneously, with a rollback lever that reaches one of the four.

**Fix.** Add a criterion-3 twin for HELD and REJECTED (per product, per day, against the
audit's baseline of ES 105/21, GC 19/88, NQ 31/41), and state the rollback order for the
non-band knobs: `_ACCUMULATOR_HISTORY_MIN_FRACTION` back to 0.0 and the refill anchor
back to promotion-only are both one-line reversions and should be named as such in the
deploy note.

## Minor

### O9 [MINOR] `detector.py:402-403` vs `:553` / `:613` - a candidate resolving through the finalize safety net lands in `_volume_history` twice

`_finalize` appends the total unconditionally before the safety net runs; `_emit_sweep`
and `_emit_rejected` append again. Measured (probe 3):

```
history after finalize-safety-net IMPACT: [60.0, 60.0]
control (_scan_impact IMPACT) history:    [60.0]
control (HELD) history:                   [60.0]
```

Pre-existing, but Phase 2c is explicitly about the hygiene of this deque and the adaptive
floor it feeds, so it belongs to this change. It double-weights exactly the candidates
that resolved slowly. **Fix:** move the `:403` append below the safety-net block, or make
the emit paths not append when called from `_finalize`.

### O10 [MINOR] `detector.py:508-511` - the `refill-fail` fizzle bucket also absorbs peak-excursion failures

`held` has four conjuncts; `_record_fizzle` distinguishes three outcomes and lets
`peak_displacement_ticks > break_band_ticks` fall into `refill-fail`. With `break` now 4-8x
wider that case is rarer, so the cost is small - but the 2e mini-diagnosis in `OPEN` is
about reading these buckets, and a bucket that means two things cannot answer it.
**Fix:** a `peak-excursion` reason.

### O11 [MINOR] `detector.py:521-531` - `_emit_sweep`'s `one_sided` parameter is now dead

Every call site passes `one_sided=True` (`:328`, `:371`, `:430`). `SweepEvent.one_sided`
still defaults to `False` (`core/types.py:251`), which is now unreachable from the only
producer. Per "replace, don't accumulate", drop the parameter and set `one_sided=True` in
the constructor, or - better, given `_eval_sweep` now depends on the field being present
and true - keep the field and delete the parameter so it cannot be passed wrongly later.

### O12 [MINOR] `detector.py:649` - `int()` truncates a band that the derivation rounds

`band = int(self.config.hold_band_ticks)`. Measured (probe 7): 2.9 -> 5 levels (band 2),
3.0 -> 7 levels (band 3). All three templates carry integers today so nothing is wrong
now, but the field is typed `float`, `AbsorptionSettings.hold_band_ticks` is `float |
None` and env-overridable, and the P0.2 derivation is a rounded percentile - so the one
way a fractional value arrives is exactly the way it is meant to. `round()` matches the
derivation; `int()` silently narrows. **Fix:** `round()`, or assert the field is integral
at config load.

### O13 [MINOR] `test_absorption_detector.py:922`, `:1240` - two documented behaviours have no test

`test_adverse_break_mixed_flow_emits_nothing:952` asserts the candidate is still pending
with the comment "flow that later turns one-sided can still resolve it", and nothing
exercises that resolution. It does work - probe (`scratchpad/probe_semantics.py`) shows a
mixed-break candidate resurrected into an IMPACT sweep - but it is the load-bearing half
of the DECIDED rationale for emitting nothing, and O1 shows a cooldown can disable it.

`test_zero_absorbing_anchor_is_recaptured_within_the_window:1263` asserts only
`refill_ratio is not None`. Under the fixture used (0 -> 80, ends 80) the ratio is 1.0
whichever anchor semantics apply, so the test cannot tell the fix from O3's mis-anchoring.

**Fix:** a resurrection test (mixed break -> one-sided volume -> break -> IMPACT with the
whole-life `volume_delta_ratio`), and an anchor test whose mid-window and end depths
differ so the denominator is pinned.

### O14 [MINOR] `detector.py:337-342` - the one-sidedness statistic is life-cumulative, and the design consequence is asymmetric

Both directions are real and both are unstated. Measured
(`scratchpad/probe_semantics.py`):

- *Resurrection.* A 30/30 candidate that breaks, then takes 200 one-sided lots and breaks
  again, emits `vol=260 delta_ratio=0.7692 window_ms=2003`. The event describes the whole
  life, not the flow that broke the level - the ratio the consumer sees (0.77) is neither
  the churn that opened it (0.0) nor the flow that broke it (1.0).
- *Dilution.* A clean 100%-one-sided 60-lot burst that later takes 60 lots of opposite
  flow at the same level emits **nothing** when price breaks: `share=0.50`. Later opposite
  flow retroactively erases an earlier genuine sweep.

This is self-consistent with the audit, which measured the same life-cumulative
`volume_delta_ratio`, and so the label and the published statistic at least agree - which
is why this is minor and not a defect. But "was this break one-sided" is a question about
the break window, and the code answers a question about the candidate's life. **Fix (or
at least record):** state the choice in the `_is_one_sided` docstring, and consider a
windowed share (volume since the last band crossing) as the Phase 4 measurement item.

### O15 [MINOR] `ai/mech_dimensions.py:588-604` vs `signals/bias_tracker.py:600-604` - two sweep consumers now disagree on defensiveness

`_eval_sweep` refuses any row without `one_sided is True`; `_realized_break` filters
nothing and will turn any sweep row into a `CONTINUATION` finding with a directional bias.
Consistent today, because the detector is the only producer and it now emits only
one-sided sweeps. It stops being consistent the moment anything replays stored rows - and
`public.sweep_events` holds ten days of mixed-flow sweeps. Audit recommendation 5 also
asked for a **side** filter, and only the `one_sided` half was taken; the plan's reason
("trigger tokens carry no direction") is correct for `_eval_sweep` and does not apply
here. **Fix:** either mirror the `one_sided` guard in `_realized_break`, or write down
why the two differ.

### O16 [MINOR] `tasks/absorption-sweep-fix-plan.md:4-25` - the progress log contradicts itself

`STATUS` reads "Phases 0-3 COMPLETE - council dispatched" while `NEXT` still describes
Phase 3 as the thing to do next, including the golden-fixture instruction that was
deliberately not followed (O7). Under the project's own §11 rule `NEXT` is the
load-bearing field for a cold resume, and it currently sends a resumer to redo committed
work by a route the implementation rejected. The council dispatch itself is also not
recorded in `NEXT` with the four facts the rule requires (report path, commit under
review, scope, the `ls` that shows whether it left anything behind).

## Refuted (raw candidates that did not survive)

| # | candidate | what killed it |
|---|---|---|
| R1 | The gate leaves a candidate pending forever | Probe 5: `_scan_deadlines` runs at the top of every `on_trade` and `main.py:5637-5649` drives `finalize_overdue` every 10 s on the wall clock. Mixed break -> silence -> reaped with `{'mixed-break': 1}`. `_cleanup` never touches `_candidates` and its comment is accurate. |
| R2 | `_cleanup` can drop a candidate silently | `_cleanup` (`:674-692`) touches only `_accumulators` and `_cooldowns`. Read the whole function; there is no candidate path. |
| R3 | Excluding two keys lets unrelated drift through the WP0 gate | Probe `probe_gate.py`: 8 mutations of gc-default.yaml, **7 killed** (`trigger_volume` 50->51, `confirmation_window_ms`, `cooldown_ms`, both band values, both band deletions). Only `40 -> 40.0` survives, which is `40 == 40.0` in Python and immaterial. The shared conftest fixture is correct and both gates stay load-bearing. |
| R4 | The template edit is inert because an env var overrides it | `_pick` (`config.py:672-681`) does put env first and `AbsorptionSettings` does expose both bands - but a redacted grep of `.env.prod` and of `.env.example` returns **zero** `ABSORPTION_` lines. The template wins. |
| R5 | ES/NQ get GC's 0.10 tick and so size the bands wrong | `main.py:2538-2541` injects `tick_size=product_spec.tick_size`; `load_absorption_config`'s docstring and `:777-778` overwrite the dataclass default. Every arithmetic site (`:310`, `:357`, `:414`, `:532`, `:594`, `:651`, `:696`) reads `self.config.tick_size`. Units clean. |
| R6 | `_scan_impact`'s `continue` skips the peak-displacement update | The `continue` is *after* `peak_displacement_ticks` is updated (`:311-313`), so a mixed break still records its excursion and can still disqualify a later HELD. Correct as written. |
| R7 | The author's "7 mutants, all 7 killed" is overstated | Independently reproduced. Every guard the author claims to have pinned does die to a mutant (M1, M2, M3, M6, M7, M8, M10 map onto the seven). The claim is true; the mutant *set* was incomplete, which is O5, a different criticism. |
| R8 | The `one_sided` field is stripped before `_eval_sweep` sees it | `detector.get_recent_sweeps:746` emits it; `context_engine.py:140` assigns that list straight to `ctx["absorption_sweeps"]`; `registry.py:276` carries the key in the liquidity own-payload tuple and does not reshape rows; `mech_inputs.py:285` builds a *separate* namedtuple and does not mutate ctx. Field survives. |

## Axis coverage - what I checked and found clean

| axis | verdict | evidence |
|---|---|---|
| **a) leak / unbounded pending state** | **CLEAN** | R1, R2. Every exit traced: `_scan_impact` emit-and-pop, `_check_ratio_exit` emit-and-pop, `_scan_deadlines` pop-then-finalize on every trade, `finalize_overdue` every 10 s, `reset_session` clear. `_cooldowns` growth is bounded (`2*band+1` per emission, swept by `_cleanup` every 5 s of trade time). One residue: `reset_session` (`:753`) drops pending candidates with no fizzle count, so a session boundary is invisible in `_fizzle_counts` - observability only, not a leak. |
| **b) semantics of the statistic** | finding O14 | Both orderings probed. Self-consistent with the audit's own measure; the design choice is unstated and the dilution false negative is real. |
| **c) cooldown blast radius** | findings O1, O4, O5, O12 | Quantified per product (probe 6): ES 5 levels / 1.00 pt, GC 13 / $1.20, NQ 27 / 6.50 pts, all for 30 s. `int()` vs `round()` measured. |
| **d) downstream rate / ratio assumptions** | findings O8, O15; otherwise CLEAN | No consumer assumes a non-empty stream: `prompt_builder.py:1254` and `:2199` both guard with `if sweeps`; `context_engine.py:692` only annotates when non-empty; `mech_dimensions.py:735-737` returns `None` when the whole book payload is absent, which is the correct degraded path, not a crash. No monitoring alert keys off absorption emission rate. No episodes/replay consumer of `absorption_sweeps`. |
| **e) internal consistency with the untouched knobs** | findings O2, O6, O8 | `sweep_min_volume` (100/750/250) and `trigger_volume` (50/500/100) stay coherent - RATIO still needs `sweep_min_volume`, which is >= `trigger_volume` on every product. `cooldown_ms` 30 s < `confirmation_window_ms` 45 s is fine. The incoherence is band-to-band, not band-to-volume. |
| **f) gate strength after the fixture exclusion** | **CLEAN** | R3. Both gates load-bearing, one shared definition, key deletion and key value both caught, the no-template half (`test_config_golden_snapshot.py`) untouched and still pinning the dataclass defaults. |
| **g) units (ticks / price / points)** | **CLEAN** | R5. Every arithmetic site read; `_round_price` applied to the derived cooldown levels so no float drift accumulates (`price + offset*tick`, not repeated addition). |
| **h) test quality** | findings O5, O13; otherwise good | 12 independent mutants, 10 killed. The boundary arm at `>= 0.60` is genuinely load-bearing (M2). Nothing tautological found in the new detector tests. Full suite `6653 passed, 27 skipped`; `ruff check --no-cache src scripts tests` -> `All checks passed!`. |

## What I ran

| command | result |
|---|---|
| `PYTHONPATH=src python -m pytest tests -q` | 6653 passed, 27 skipped, 576 s |
| `PYTHONPATH=src python -m pytest tests/test_absorption_detector.py tests/test_bias_tracker.py tests/test_analysis_template.py tests/test_session_profile.py -q` | 120 passed |
| `python -m ruff check --no-cache src scripts tests` | All checks passed! |
| `scratchpad/probe_absorption.py` (7 probes) | all 7 reproduced; outputs quoted above |
| `scratchpad/probe_semantics.py` (2 orderings) | both reproduced |
| `scratchpad/probe_refill.py` | reproduced |
| `scratchpad/probe_gate.py` (8 gate mutants) | 7 killed, 1 immaterial survivor |
| `scratchpad/mutants.py` x 12, via `-p mutants` | 10 killed, 2 survived (M4, M5) |
| redacted `grep ABSORPTION .env.prod` / `.env.example` | zero matches, both files |

**Not checked.** Nothing was run against the live containers or the production database:
no image-date measurement, no `docker inspect` of the `config/` mount, no re-run of the
audit probes against post-fix tape. The band values themselves are taken as given from
P0.2 - I checked their internal coherence and their consequences, not the SQL that
produced them. The deploy-ordering question (Phase 3's new GC keys against the currently
deployed image's dataclass) is a premise this review did not measure and the plan's own
constraint says to measure from inside the container before the template edit; the edit is
already committed, so that check is now retrospective and still owed.

---

# Codex leg

NOT YET CAPTURED. Its raw output must be appended here verbatim, under its own heading
with its session id, **before** any finding from it is verified or merged.

---

# Consolidated verdict

PENDING the codex leg.
