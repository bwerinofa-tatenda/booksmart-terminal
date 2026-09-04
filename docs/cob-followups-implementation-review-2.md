# COB follow-ups (D499/D501/D502) - implementation phase review, leg 2

```
STATUS: complete
LAST UPDATED: the whole review. Nine findings, eleven refutations, the cull
              count, what I could not check, and the verdict are all on disk.
TOOLS: Bash WORKS (side-effect probe: Bash wrote scratchpad/bashprobe2.txt with
       `probe-r7k2m9-bashalive`, PowerShell Test-Path found it and read it back).
       PowerShell WORKS. Read/Grep/Glob work. `PYTHONPATH=src python` runs.
       Claims below are measured unless explicitly labelled "analytic".
CHECKED: docs/cob-followups-implementation-review.md (the dead leg's partial);
         ai/context_engine.py _compute_freshness_meta; ai/specialists/runtime.py
         _freshness_stamp/_freshness_digest/_render_evolution_block;
         websocket/serializers.py serialize_cob_snapshot; main.py cob_ws_loop;
         frontend useFlowLive.ts asOf/bumpAsOf; CobModule.tsx in full;
         all eight commit diffs; a2dabda7's two deleted ISO arms; the seven
         migrated assertions (git diff e6400b3a fb0c01ca) one by one; both
         deploy-window arms; tests/integration/test_replay.py's D490 F10
         docstring; regimeCoherence.test.ts; the plan's superseded S6 matrix.
         CLEAN: red-before-green is genuine on both pairs (e6400b3a's red is
         exactly the two new arms); the D497 classification of the seven
         edits as the SECOND cause is correct; the two deleted ISO arms were
         rightly deleted rather than adjusted; the chip's negative clamp IS
         pinned (mutant F3 dies); the serializer arm's docstring WAS
         corrected at fb0c01ca; 15/17 backend and 9/10 frontend mutants die.
         all eight commit messages + diffs; dynamics.py on_frame /
         _detect_regime / reset_session / get_summary at fb0c01ca;
         heatmap.py on_book_update / reset / reset_session / reset_daily;
         rithmic/order_book.py update_bbo; feeds/simulator/replay_feed.py loop;
         main.py FeedMode.REPLAY construction.
CONFIRMED: V1 (major) - negative regime_dwell_seconds is reachable and reaches
           the specialist prompt and the wire unclamped; the only clamp is
           fmtDwell in the chip, which renders it as "0s".
           V2 (major) - the frozen-dwell risk is recorded as mitigated by
           freshness metadata that can never say stale for this suite.
           V3 (major) - two of the seven migrated assertions measurably got
           WEAKER, refuting "each one gets stronger in the move".
           V4 (major) - the dwell's sign and unit are pinned by nothing;
           B10 (.seconds) and B11 (producer clamp) survive the whole suite.
           V5 (minor) - 18 of the 20 mutants in the batch's two matrices
           are named nowhere, so 11/11 and 9/9 are unfalsifiable.
           V6 (minor) - the mock fixture can emit an epoch under dwell_s and
           nothing catches it (F9 survives all 89 frontend arms).
           V7 (minor) - the D490 F10 docstring census names "the third"
           consumer when there are at least two more of the same shape.
           V8 (minor) - D501's refuted clause survives verbatim in
           serializers.py:839-841 and in the plan; 3632a1c1 fixed only the row.
           V9 (minor) - the guard deploy-window arm's comment names the
           direction the new guard cannot be running in.
OUTSTANDING: nothing in scope. Every item on leg 1's OUTSTANDING line was
             worked. Deliberately NOT run, and it bounds this review: the
             full pytest suite, ruff --no-cache, and tsc. The batch reports
             7,468 passed and ruff clean; I did not reproduce that figure.
             My measurements are scoped matrices in isolated git-archive
             workspaces. See "What I verified".
```

This is a RE-DISPATCH over the same scope as
`docs/cob-followups-implementation-review.md`, which died on a rate limit. That
file's F1 and F2 are adjudicated and fixed and are not re-opened here.

## Findings

### [major] V1 - the negative-dwell clamp is in the chip, and the two readers that are not the chip get the raw negative

`src/booksmart/indicators/liquidity/dynamics.py:838-843` (at `fb0c01ca`)
publishes the dwell with no lower bound:

```python
"regime_dwell_seconds": (
    round((self._last_frame_timestamp - self._regime_since).total_seconds(), 1)
    if self._regime_since is not None and self._last_frame_timestamp is not None
    else None
),
```

`_last_frame_timestamp` is written unconditionally at `dynamics.py:166`, with no
monotonic guard, from the caller's `timestamp`, which is `bbo.timestamp` at
`heatmap.py:211` and `:257`. `_regime_since` moves only at a label change
(`dynamics.py:744`). So any frame stamped earlier than the last transition
publishes a negative duration.

The batch already knows this. `6edf576b`'s commit body says so in as many
words: *"The clamp arm survives with a different justification, because a
negative is now reachable from an out-of-order frame rather than from clock
skew."* And `on_frame` carries an explicit looping-replay guard at
`dynamics.py:169-173` that clears `_regime_frames` on a backwards clock and
leaves `_regime_since` alone.

**Measured, two routes.** Script:
`scratchpad/dwell_probe.py`, run as
`PYTHONPATH=src python <script>` from the repo root:

```
A pre-loop  regime=RANGE dwell=50.0
A post-loop regime=RANGE dwell=-35.0   <- looping replay restarts the recording
B pre       regime=RANGE dwell=50.0
B post-ooo  regime=RANGE dwell=-25.0   <- one out-of-order frame, replay guard
                                          does NOT fire (ts > frames[0])
```

Route A is production-reachable in `FEED_MODE=replay` with `replay_loop=True`
(`main.py:2297-2304`; `replay_feed.py:34` "loop=True -> replay indefinitely
(restarts from beginning)", and `:159` replays the recorded stamp rather than
re-stamping). Route B needs only one BBO stamped behind its predecessor;
`rithmic/order_book.py:180-191` `update_bbo` has no monotonic guard, so nothing
between the bridge and the marker rejects one. The contract roll is NOT a route:
`heatmap.py:143-149` `reset()` builds a fresh `LiquidityMarker`, so both stamps
clear together, and `reset_session` (`dynamics.py:802`) nulls `_regime_since`,
which makes the whole expression `None`.

**Where it lands.** Script `scratchpad/dwell_layers.py`, same invocation:

```
PRODUCER get_summary()['regime_dwell_seconds'] = -35.0
MODEL PROMPT  -> 'regime_dwell_seconds': -35.0
WIRE regime block -> {'state': 'RANGE', 'confidence': 1.0, 'shift_ticks': 0.0,
                      'shift_basis': 'max', 'dwell_s': -35.0}
```

Four layers, one clamp, and it is the last one:

| layer | file | behaviour on -35.0 |
|---|---|---|
| producer | `dynamics.py:838` | emits `-35.0` |
| model prompt | `runtime.py` `_render_evolution_block` | renders `'regime_dwell_seconds': -35.0` |
| wire | `serializers.py:839` | passes `dwell_s: -35.0` through |
| guard | `guards.ts:372` `finiteNumber(v.dwell_s)` | passes it through (finite) |
| chip | `CobModule.tsx` `fmtDwell` | `Math.max(0, ...)` -> renders `0s` |

**Why the chip's clamp is the wrong layer, in this batch's own words.** The arm
at `tests/test_liquidity_indicator.py` for
`test_the_dwell_is_none_before_any_detection_and_after_reset` reads *"Absent must
not read as zero, which is a real dwell and reads brand new."* That is exactly
what `Math.max(0, ...)` does to a negative: the operator sees `· 0s`, meaning
the label just flipped, at the moment the label has been held longest. The
producer went to some trouble to distinguish absent from zero, and the chip
collapses a third state onto zero anyway.

Meanwhile the seam D499 item 1 was actually raised on - the specialist prompt -
gets the raw negative, with the clamp nowhere in front of it. So the batch fixed
the clock-mixing hazard at the model and introduced a sign hazard at the same
place.

*Suggested fix (analytic, not applied):* clamp at the producer by publishing
`None` when the subtraction is negative, which every downstream layer already
handles correctly (the chip omits the clause, the prompt shows `None`, the guard
already accepts null). One conditional in `get_summary`, and it makes the chip's
`Math.max(0, ...)` genuinely dead rather than load-bearing. The alternative -
clamping to 0 at the producer - reintroduces the "zero reads brand new" problem
the same file's docstring rejects.

### [major] V2 - the stated mitigation for the frozen dwell does not exist: the liquidity suite's freshness attribute is a hardcoded literal that can never read "stale"

The batch accepts, deliberately and in writing, that the dwell freezes when the
feed goes dark. `docs/cob-followups-council.md:53-55` and `c71a3cce`'s commit
body carry the same sentence:

> The one property worth naming: when the feed goes dark, `_last_frame_timestamp`
> freezes and so does the dwell. That is honest rather than a defect. The dwell is
> in market time, and **the freshness metadata beside it already says the suite is
> stale.**

The freeze is real and is not the finding. The **mitigation is false**, on both
readers.

**On the specialist prompt.** The liquidity key maps to the `heatmap` section of
`ctx["_freshness_meta"]` (`ai/specialists/runtime.py:97`), and that section is
built at `ai/context_engine.py:634-643` with `"freshness": "live"` as a
**literal**. It takes no timestamp, no age and no `now`; the only thing it varies
on is the regime label being `THIN`/`UNKNOWN`. `runtime.py:709-737`
`_freshness_stamp` then puts that literal on the same XML element as the frozen
dwell.

Measured. `scratchpad/stale_probe.py`, run as `PYTHONPATH=src python <script>`,
with a dynamics payload standing in for a six-hour-dark feed:

```
heatmap freshness meta = {'freshness': 'live', 'regime': 'RANGE', 'is_thin': False, 'coverage_complete': True}
liquidity evolution stamp = ' freshness="live" coverage_complete="true"'
block head = <evolution key="liquidity" ts="2026-09-04T12:00:00+00:00" freshness="live" coverage_complete="true"><field name="heatmap_dynamics">...
```

So the model is handed a frozen `regime_dwell_seconds` under a `freshness="live"`
attribute and a `ts` that is `datetime.now(timezone.utc)`. Nothing in the block
disagrees with the dwell, because both other instruments on it advance with the
server clock while the dwell does not.

Confirming the negative the other way, the string `"stale"` is produced in
exactly two places under `src/booksmart/ai/`: `context_engine.py:601` (SVI) and
`:528`/`:542` (`_freshness_label` / `_structural_freshness_label`, reached only by
`large_trades` and `options`). No path can put it on `heatmap`. One command:

```
grep -rn '"stale"' src/booksmart/ai/ src/booksmart/signals/ --include=*.py
```

**On the dashboard.** The one freshness annotation the flow page has is `asOf`
(`frontend/src/features/flow/useFlowLive.ts:89-92`, the "AS OF HH:MM"
annotation), advanced by `bumpAsOf` at `:191-193`. `COB_SNAPSHOT` bumps it from
`ev.ts` (`:226`), and `ev.ts` is `serialize_cob_snapshot`'s `timestamp` argument
(`serializers.py:807`), which `main.py:5614` passes as
`datetime.now(timezone.utc)`. The 10s loop keeps emitting while the feed is dark,
so the payload carrying the frozen dwell is itself what refreshes the staleness
annotation. It reads more live, not less.

**Why this is a finding rather than a nitpick.** The council document contains its
own refutation, seventeen lines earlier, at `docs/cob-followups-council.md:35-36`:

> This repo has recorded feed lag reaching 1,440 to 2,791 s (2026-08-24..28), with
> `last_tick_age` reading ~0 throughout.

That is the same instrument class being relied on two paragraphs later. The batch
is right that the dwell is in market time; what it got wrong is that anything
downstream tells a reader which clock has stopped. The frozen dwell is therefore
an unmitigated accepted risk, on the exact seam D499 item 1 was raised on,
recorded as mitigated.

*Suggested fix (analytic, not applied), smallest first:* give the heatmap arm of
`_compute_freshness_meta` an age the way SVI's arm has one, so `"freshness"` is
computed rather than asserted. Failing that, correct the council line and the
commit-body sentence in the record, so the risk reads as accepted-and-unmitigated
rather than as covered. Correcting the record is the operator's call, being text
a human reads; adding the age is an ordinary coding call.

### [major] V3 - the seven migrated assertions did NOT each get stronger; two of them measurably got weaker, and that claim was the batch's own check that the surviving seam was right

`fb0c01ca`'s body, the plan at `tasks/cob-regime-followups-2026-09-02.md:83-88` and
D502's evidence column all carry the same claim:

> The seven existing assertions move to `regime_dwell_seconds` and those edits are
> NOT change-detector evidence. This is a deliberate field removal rather than a
> prefactor, so they are the second of D497's two causes. **Each one gets STRONGER
> in the move, which is the check that the surviving seam was the right one.**

The D497 classification is correct and is not the finding: the arms are asserting
through the returned dict, the field removal is deliberate, and this is D497's
second cause rather than a prefactor's change-detector evidence. What fails is the
strength claim, and it fails in a way that removed real coverage.

Four of the seven are `is None` to `is None` (`git diff e6400b3a fb0c01ca --
tests/test_liquidity_indicator.py`), and `regime_dwell_seconds is None` is
satisfied when **either** operand is None while `regime_since is None` pinned one
specific operand. On a cold detector `_last_frame_timestamp` is also None, so the
new assertion passes for a second reason and no longer sees a seeded transition
instant at all.

**Measured, both trees, one mutant.** `scratchpad/mutate_isnone.py`. The mutant is
the realistic defect that arm exists for: `_regime_since` seeded at construction
instead of `None` (`dynamics.py:135`), which would make the first published dwell
run from process start rather than from the transition - the D490 family of error
this whole batch is about.

```
PRE  (e6400b3a, epoch arms) BASELINE RED   2 failed, 118 passed
PRE  (e6400b3a, epoch arms) MUTANT   KILLED  4 failed, 116 passed
PRE  (e6400b3a, epoch arms) RESTORE  RED   2 failed, 118 passed

POST (fb0c01ca, dwell arms) BASELINE GREEN  120 passed
POST (fb0c01ca, dwell arms) MUTANT   SURVIVED  120 passed
POST (fb0c01ca, dwell arms) RESTORE  GREEN  120 passed
```

The PRE baseline being red is correct and expected: `e6400b3a` is the red-alone
commit and its two pre-existing failures are exactly the two new arms
(`test_the_epoch_does_not_reach_the_specialist_block`,
`test_the_summary_does_not_carry_the_raw_transition_epoch`), which is the red
state red-before-green requires. The **new** failures under the mutant name the
two arms that lost their teeth:

```
FAILED TestRegimeShiftAndDwell::test_shift_and_dwell_are_none_before_any_detection
FAILED TestRegimeWindowIsMeasuredNotNominal::test_the_horizon_is_none_until_an_evaluation_has_run
```

**The other half of the claim is a mis-statement rather than a weakening.** D502
and the plan both say *"the restart arm reads 30.0 rather than 630.0, so carrying
the old instant forward is an order of magnitude out **instead of a tolerance
question**."* The old arm was never a tolerance question. Applying the
carry-forward mutant (`if self._regime_since is None:`) to `e6400b3a` and running
`TestRegimeShiftAndDwell::test_dwell_restarts_at_a_label_change`
(`scratchpad/tolerance_check2.py`):

```
BASELINE rc=0  1 passed in 0.91s
MUTANT   rc=1  1 failed in 1.18s
   >  assert summary["regime_since"] == pytest.approx(t1.timestamp(), abs=self.EPOCH_TOL)
   E  assert 1788503692.512643 == 1788504292.512643 +/- 1.0e-06
   MARGIN the epoch arm had: |1788503692.512643 - 1788504292.512643| = 600.0 s against abs=1e-6
RESTORE  rc=0  1 passed in 0.75s
```

600 seconds of margin against a 1e-6 tolerance is eight orders of magnitude of
headroom. The old arm killed that mutant as decisively as the new one does.

**Scored honestly, the seven are: one stronger, four unchanged, two weakened.**
`test_shift_and_dwell_cleared_on_reset`'s `is not None` becoming `== 45.0` is the
one genuine gain. The three epoch-to-duration equality arms are equal strength and
add a dependency on an arranged private operand. The two named above are weaker.

*Suggested fix (analytic, not applied):* restore the lost coverage rather than the
old field - `test_shift_and_dwell_are_none_before_any_detection` can assert the
cold detector's `regime_dwell_seconds is None` **and** drive one `on_frame` before
asserting it is still None, which pins the transition-instant operand
independently and kills the mutant above. Correcting the "each one gets stronger"
sentence in D502 and in the plan is text a human reads and is the operator's.

### [major] V4 - the dwell's SIGN and its UNIT are pinned by nothing at the producer; two realistic mutants survive the whole backend suite

This is the test-side counterpart of V1, and it is why V1 is shippable. My own
adversarial matrix, applied at the seam (`get_summary()`'s returned dict and the
wire payload) rather than at the line any test names, run in an isolated
`git archive fb0c01ca` workspace so the real tree is never touched
(`scratchpad/mutate_backend.py`, `scratchpad/mutate_backend2.py`):

```
BASELINE: GREEN  165 passed
[KILLED  ] B1  dwell measured against the SERVER WALL CLOCK (the defect the batch removes)
[KILLED  ] B2  operands swapped -> the dwell counts DOWN
[KILLED  ] B3  absent dwell falls back to 0.0 rather than None
[KILLED  ] B4  dwell sourced from the deque head, not the transition instant
[SURVIVED] B5  rounding widened from 1dp to whole seconds
[KILLED  ] B6  the transition stamp is re-written on EVERY evaluation (latch removed)
[KILLED  ] B7  the window key reverts to the colliding bare name
[KILLED  ] B8  reset_session stops clearing the transition stamp
[KILLED  ] B9  the dwell key is dropped from the summary entirely
[KILLED  ] M20 the retired epoch is re-added beside the dwell
[KILLED  ] S1  the wire reads the retired epoch key into dwell_s
[KILLED  ] S2  the wire key reverts to `since`
RESTORE: GREEN  165 passed

[SURVIVED] B10 .total_seconds() -> .seconds (drops days; a negative becomes a big positive)
[SURVIVED] B11 the dwell is clamped to 0 at the producer
[KILLED  ] B12 the dwell publishes MINUTES under the seconds name
[KILLED  ] B13 the None guard drops the _last_frame_timestamp half
[KILLED  ] B14 on_frame stops recording the frame stamp
RESTORE: GREEN  165 passed
```

15 of 17 killed, which is a genuinely strong suite. The two survivors are the
finding.

**B10 is a realistic defect with a severe consequence, and it is the classic
Python one.** `timedelta.seconds` is not `timedelta.total_seconds()`: it drops
whole days, and on a **negative** timedelta it returns a large positive.
`timedelta(seconds=-35).seconds` is `86365`, so V1's reachable negative would
publish as ~86,365 s and render on the chip as `23h` - a confident, plausible,
completely wrong reading, past the chip's `Math.max(0, ...)` because it is
positive. No arm sees it, because every dwell fixture in the suite is a whole
number of seconds between 0 and 86,400.

**B11 surviving is the direct measurement that the negative branch is untested.**
Clamping at the producer is exactly V1's suggested fix, and the entire backend
suite passes with it applied and with it absent. Nothing pins which of the two
behaviours is intended, so V1 could be fixed or re-broken with no test moving
either way.

*Suggested fix (analytic, not applied):* one arm driving `on_frame` with a
backwards stamp - the looping-replay shape from V1 - asserting whatever the
producer decides the contract is. That single arm kills B10, B11 and the negative
half of V1 at once.

### [minor] V5 - both mutation matrices are unauditable: 18 of the 20 mutants are named nowhere on disk

`pin-the-defect` requires every mutant to be applied, killed, reverted **and
reported**. What is on disk is two counts and two ranges.

- D502's evidence column: *"11/11 on the summary (M1 to M10 plus M20) and 9/9 on
  the wire, the guard and the chip (M11 to M19)."*
- D501's: *"10/10 on the summary (M1 to M10) and 9/9 on the wire, the guard and
  the chip (M11 to M19)."*
- The plan's STATUS block, `tasks/cob-regime-followups-2026-09-02.md:72-74` and
  `:93-97`: the same ranges.
- The plan's own §6 mutation table is F1 to F6 and is explicitly **superseded**
  (`:539-543`), and it forwards the reader to *"the pair of matrices recorded in
  D501 and in the STATUS block"* - which are the ranges above.

Only **M17** (`:68-71`, the truthiness gate that dropped a zero) and **M20**
(D502, the re-added epoch) are described anywhere. M1 to M16, M18 and M19 exist
only as endpoints of a range, so "11/11" and "9/9" cannot be checked, re-run, or
inspected for straw men or equivalents by anyone but their author - which is the
exact property `pin-the-defect`'s "and reported" clause exists to produce. One
command:

```
grep -rn "M1[0-9]\|M20" tasks/cob-regime-followups-2026-09-02.md docs/work-inventory.md
```

This is minor rather than major because I substituted my own matrix (V4 above,
plus the frontend matrix below) and the suite came out strong on both sides. The
defect is in the auditability of the record, not in the suite.

### [minor] V6 - the mock fixture's `dwell_s` semantics are pinned by nothing, and it is the third producer of the exact silent value the batch bought two arms for

`frontend/src/services/mock/fixtures/events.ts:658` emits
`dwell_s: regimeState === 'UNKNOWN' ? null : randInt(rng, 30, 5400)`. Reverting it
to an epoch survives the whole frontend suite. My frontend matrix, run in the same
isolated workspace with a junction for `node_modules`
(`scratchpad/mutate_frontend.py`):

```
BASELINE: GREEN  89 passed
[KILLED  ] F1  the guard reads the retired epoch key                       2 failed
[KILLED  ] F2  the guard is lenient and accepts either key                 1 failed
[KILLED  ] F3  the chip drops the negative clamp                           1 failed
[KILLED  ] F4  the chip gates the dwell on truthiness, dropping a zero     1 failed
[KILLED  ] F5  the chip subtracts the duration from Date.now() again      13 failed
[KILLED  ] F6  the minutes boundary moves from < 3600 to <= 3600           1 failed
[KILLED  ] F7  the seconds boundary moves from < 60 to <= 60               1 failed
[KILLED  ] F8  the help clause is gated on the label rather than the dwell 2 failed
[SURVIVED] F9  the mock fixture goes back to emitting an epoch under dwell_s
[KILLED  ] F10 the chip floors the days branch to hours
RESTORE: GREEN  89 passed
```

9 of 10 killed, and F3 killed is worth recording as a clean result: the chip's
negative clamp **is** pinned by an arm, so V1's clamp is load-bearing rather than
decorative.

F9 matters because of what it produces. The batch added two arms specifically
because *"1756000000 seconds formats as a plausible `20324d` rather than as
anything visibly wrong"* - one on the serializer, one on the guard. The mock data
source is a third way to reach that value, and nothing stops it.
`regimeCoherence.test.ts:113` declares `dwell_s: number | null` in its `Regime`
type, which makes the field look covered, and then asserts on `shift_ticks`,
`shift_basis` and `state` only.

Dev-only, hence minor.

### [minor] V7 - the twice-corrected D490 F10 docstring reads as a complete census of the surviving consumers and is not one

`tests/integration/test_replay.py:300-306`, current text:

> Two consumers it used to reach are now shift-immune: the chip stopped
> subtracting an absolute instant at D499 council F4, and the frame deque's
> `feed_ts` only appears inside a difference. **The third is
> `liquidity_regimes.timestamp`**, written from `LiquidityRegimeEvent` at the
> transition and not from `get_summary` (D501 F2).

The correction is a real improvement on what `5ec76aaf` wrote, and the claim it
makes about `liquidity_regimes` is true: `dynamics.py:757` builds
`LiquidityRegimeEvent` inline at the transition, `main.py:1530-1536` writes it, and
`core/models.py:926-928` carries `event.timestamp` straight into the row. It
correctly claims no size for the downstream error. Two things are wrong with it.

**"The third" is at least the fifth.** The same `on_frame` `timestamp` builds three
more events in the same file, and at least two of them are persisted with the same
shape:

| site | event | writer | column |
|---|---|---|---|
| `dynamics.py:517` | `LiquidityMarkerEvent` | `main.py:1506-1512` | `liquidity_dynamics.timestamp` (`core/models.py:750-752`) |
| `dynamics.py:436` | `LiquidityRefillEvent` (via `_refill.observe_window`) | `main.py:1514-1519` | its own table |
| `dynamics.py:557` | `LiquidityStateTransitionEvent` | - | - |

`liquidity_dynamics.timestamp` is the identical shape to the one the docstring
names, so a reader trusting the census concludes one research column is exposed
when at least two are. One command:

```
grep -n "timestamp=timestamp" src/booksmart/indicators/liquidity/dynamics.py
```

**"`feed_ts` only appears inside a difference" is not literally true.**
`dynamics.py:169` is `if self._regime_frames and feed_ts < self._regime_frames[0][5]`,
a comparison. The conclusion still holds, because both operands come off the same
parse and a uniform shift cancels in a comparison as it does in a difference, so
this is a wording defect and not a second exposure.

*Suggested fix (analytic, not applied):* the census is text a human reads, so the
wording is the operator's. The mechanical half is that "the third" should not be
an enumeration at all - naming the shape (*every event built from `on_frame`'s
`timestamp` and persisted to a `timestamptz`*) is both shorter and correct as the
file grows.

### [minor] V8 - the clause D501 corrected as false survives verbatim in shipped source and in the plan; only the inventory row was fixed

Leg 1's F1 established that *"`CobModule` has no ticker ... so the chip re-renders
only on the ten-second broadcast and the epoch never animated"* is false: the chip
re-renders at a 5s floor. `3632a1c1` is the correction, and its whole diff is
`docs/work-inventory.md | 3 ++-`. The refuted sentence still stands in two places:

- `src/booksmart/websocket/serializers.py:839-841`, a comment in shipped source:
  ```python
  # A duration, not an epoch: the chip re-renders only on the 10s
  # broadcast, so D490's epoch never animated, and subtracting an
  # exchange stamp from Date.now() overstated it (D499 council F4).
  ```
- `tasks/cob-regime-followups-2026-09-02.md:297-299`: *"`setInterval` appears once
  in the flow feature, at `RegimeModule.tsx:129`, and nowhere in `CobModule`, so
  the chip re-renders only on the ten-second broadcast and D490's epoch never
  animated at all."*

One command:

```
grep -rn "never animated\|re-renders only on the 10s" src/ tasks/
```

The source comment is the one that matters. This repo's own comment rule says a
comment carries the non-obvious *why* and cites the record; here it carries a why
that the record it cites has since retracted, in a file a rebuild ships, and it is
exactly the sentence someone will quote the next time this chip's resolution comes
up - which is what D501's own correction says. The disposition does not change:
the trade is still the right one on the numbers D501 gives.

*Suggested fix (analytic, not applied):* the source comment is a coding call -
drop the causal clause and keep the reason that survives ("both operands are on the
feed clock; the browser's clock never enters it (D499 council F4, D501)"). The plan
paragraph is a dated record and can take an appended correction the way §3.3
already does.

### [minor] V9 - the guard-side deploy-window arm is correct but its comment names the direction the new guard cannot be running in

Scope item 5. Both arms are load-bearing, measured: the serializer arm
(`tests/websocket/test_new_events.py:248-260`) is what mutant S1 dies on, and the
guard arm (`frontend/src/types/guards.test.ts`, *"the D490 epoch key is not read as
the dwell, because a deploy sends both"*) is what F1 and F2 die on. The serializer
arm's docstring was correctly re-written at `fb0c01ca` once `regime_since` left the
summary. The remaining defect is one comment:

```ts
// D499 council F4 renamed `since` to `dwell_s`, and the browser holds the
// older build for as long as its tab is open. Reading the epoch as a
// duration is silent: 1756000000 seconds formats as a plausible `20324d`.
```

An older build in the browser is running the **old** guard, which reads `v.since`
and hands it to `fmtAge` - the D490 path, which renders an ordinary age, not
`20324d`. The `20324d` hazard needs a build that treats the value as a duration
receiving a payload that carries the epoch, which is **new guard, old payload**,
and that is what the arm actually exercises. It is reachable: `scripts/deploy.ps1`
swaps `frontend/dist` at `:326-355` and runs `up -d` afterwards, so a page loaded
in that window gets new JS against old backend containers; the test's own name
("a deploy sends both") describes this correctly. Only the comment inverts it.

The charitable reading is that the comment states the general mechanism (long-lived
tabs make builds and payloads skew) and the arm pins one direction of it. Discount
accordingly - it is a comment-accuracy point, not a behaviour defect.

The other direction, old build against new payload, is what D501's deployment
column already accepts (*"a tab open across the deploy shows a chip with no dwell
until it reloads"*), it degrades benignly, and no test in this tree could reach it
anyway, since it needs the previous build.

## Cull

**20 raw candidates -> 9 verified -> 11 refuted.** The refuted set is below with
the reason each one died, because a dropped finding reads as never investigated.

## Refuted

1. **The contract roll is a negative-dwell route.** It is not.
   `heatmap.py:143-149` `reset()` builds a fresh `LiquidityMarker` at `:149`, so
   `_regime_since` and `_last_frame_timestamp` clear together and there is no
   surviving transition instant to subtract from.
2. **A session reset is a negative-dwell route.** It is not.
   `dynamics.py:802` nulls `_regime_since`, which makes the whole conditional
   `None`. `reset_daily()` (`heatmap.py:167-183`) routes through the same
   `_marker.reset_session()`, so the daily CME boundary is covered by the same
   answer.
3. **`_detect_regime` can be called with a different `timestamp` than the one
   `on_frame` recorded.** Not in production. `dynamics.py:204-206` passes the same
   object it assigned at `:166`, and `heatmap.py:256-259` is the only `on_frame`
   call site in `src/`. The mismatch exists only in tests, which arrange it
   deliberately.
4. **B5, the rounding survivor (1dp widened to whole seconds), is a real gap.**
   Effectively an equivalent mutant on this suite: every dwell fixture is a whole
   number of seconds, so `round(x, 0)` and `round(x, 1)` return the same float. No
   realistic defect hides behind it, and I could not construct one that B10 or B12
   does not already cover. Recorded rather than written up, per "an equivalent
   mutant is a prompt, not a pass" - the prompt it raised was B10, which is a real
   finding (V4).
5. **The serializer deploy-window arm carries a stale docstring** claiming the
   summary still exposes `regime_since` "for the research writer". It did at
   `5ec76aaf` and was correctly rewritten at `fb0c01ca` (`git diff e6400b3a
   fb0c01ca -- tests/websocket/test_new_events.py`). Nothing to fix.
6. **The seven migrated assertions are change detectors** (D497 axis 2). They are
   not. Every one asserts through the seam (`get_summary()`'s returned dict), the
   private writes are ARRANGE and are correctly marked `# hygiene: arrange only`,
   and they are sensitive: B1, B4 and B6 all die on them. The batch's D497
   classification of the edits as the second cause is correct. Only the *strength*
   claim fails, which is V3.
7. **The two ISO arms deleted at `a2dabda7` are change-detector evidence.** They
   are not. The field they pinned is deliberately removed, which is D497's second
   cause; deleting them rather than adjusting them is the right call, and the
   commit says so in its own body. Separately, the council's leg B had already
   found those four arms insensitive (they survived a wrong-source ISO mutant
   because their arrange left the last-frame stamp unset), and the replacement arms
   drive `on_frame` instead - which my B14 mutant confirms is now load-bearing.
8. **The chip's negative clamp is decorative.** It is not: mutant F3 (drop
   `Math.max(0, ...)`) is killed by an arm. V1 is about the clamp being in the
   wrong LAYER, not about it being unpinned.
9. **`feed_ts` appearing in a comparison rather than a difference
   (`dynamics.py:169`) is a second timezone exposure.** It is not. Both operands
   come off the same parse, so a uniform shift cancels in a comparison exactly as
   it does in a difference. Kept inside V7 as a wording defect only.
10. **Removing `regime_since` orphaned a reader.** It did not, checked across the
    whole repo rather than a scoped grep: `grep -rn "regime_since" src/ tests/
    frontend/src/ alembic/ scripts/` returns the private attribute at
    `dynamics.py:135/744/802/840/841` and nothing else in `src/`, plus the four
    test references that assert its absence or build it deliberately. D502's claim
    holds.
11. **The `regime_window_seconds` rename orphaned a reader.** It did not:
    `grep -rn "regime_window_seconds" src/` returns exactly one site, the emission
    at `dynamics.py:851`. D501's claim holds.

## Open questions

- **Route B's live likelihood (V1).** `feeds/rithmic/order_book.py:180-191`
  `update_bbo` has no monotonic guard, so nothing between the bridge and the marker
  rejects an out-of-order BBO. Whether the C# bridge can actually publish two BBOs
  out of order on one NATS subject was not measured here, and measuring it needs
  the tape. Route A (looping replay) does not depend on it and is enough to make V1
  reachable.
- **How often the feed goes dark while `market_data_allowed()` is true (V2).** The
  frozen-dwell exposure is bounded by that, and I did not size it. The recorded
  1,440-2,791 s lag episodes are the lower bound on the shape existing.
- **Whether `regimeCoherence.test.ts` was meant to cover `dwell_s` (V6).** Its
  `Regime` type declares the field, so either the assertion was intended and
  omitted, or the type is there only to destructure. Author's intent, not
  determinable from the tree.

## What I verified

**Ran, with output pasted above:**

| gate | command | result |
|---|---|---|
| toolset probe | Bash wrote `scratchpad/bashprobe2.txt`; PowerShell read it back | Bash ALIVE, PowerShell alive |
| V1 reachability | `PYTHONPATH=src python scratchpad/dwell_probe.py` | negative dwell on two routes |
| V1 layers | `PYTHONPATH=src python scratchpad/dwell_layers.py` | producer, prompt and wire all pass `-35.0` |
| V2 freshness | `PYTHONPATH=src python scratchpad/stale_probe.py` | `freshness="live"` on a six-hour-dark suite |
| V3 weakening | `python scratchpad/mutate_isnone.py` | KILLED pre-migration, SURVIVED post |
| V3 tolerance | `python scratchpad/tolerance_check2.py` | old arm's margin 600.0 s against 1e-6 |
| V4 backend matrix | `python scratchpad/mutate_backend.py` | 11/12 killed, B5 survived |
| V4 backend matrix 2 | `python scratchpad/mutate_backend2.py` | 3/5 killed, B10 and B11 survived |
| V6 frontend matrix | `python scratchpad/mutate_frontend.py` | 9/10 killed, F9 survived |
| orphan checks | `grep -rn "regime_since\|regime_window_seconds" src/ tests/ frontend/src/` | both rename/removal claims hold |

Every mutation pass ran in an isolated `git archive <sha> | tar -x` workspace under
the scratchpad, with a junction for `frontend/node_modules`, so the shared working
tree was never touched. Both matrices restored green and byte-identical. The real
tree carries no source or test modification from this review:
`git status --porcelain` shows only `.gitignore`, which is this report's `!docs/`
negation and was the dispatcher's instruction.

**NOT run, and this bounds the review:**

- **The full pytest suite and `ruff check --no-cache`.** The batch reports 7,468
  passed / 1 skipped / 26 deselected and ruff clean, and I did not reproduce that
  whole-suite figure. My measurements are scoped to
  `tests/test_liquidity_indicator.py`, `tests/websocket/test_new_events.py` and
  `tests/integration/test_replay.py` (165 passed as a baseline) plus the four
  frontend suites (89 passed). Nothing I found suggests the whole-suite figure is
  wrong; it is simply not something I checked.
- **`npx tsc -b` and `npm run build`.** Neither was run. The build is forbidden on
  this tree anyway (`frontend/dist` is the live caddy mount).
- **Anything against the running containers or the tape.** No deploy state was
  probed, no `.env` file was read by any means, and no `docker compose config` was
  run.
- **`frontend/src/features/heatmap/engine/engineBins.test.ts`** was left alone as
  instructed; it belongs to another session and is excluded from every suite list
  above.

## Verdict

**fix-first.**

V1 and V2 both land on the specialist prompt, which is the seam D499 item 1 was
raised on, and V4 shows the suite cannot tell the two behaviours apart. V3 removed
real coverage while the record says it added some. None of the nine is a reason to
revert anything: the batch's central change - replacing a cross-clock epoch with a
same-clock duration - is correct, well-tested on the paths it does cover, and
red-before-green is genuine on both pairs.

**Escalation note for the step after this one, not for this review.** This batch is
undeployed and is a rebuild item, so nothing here is irreversible today. The deploy
that ships it is a different matter: it changes what the model reads on the path
signals are built from, and the plan's item 2 pairs it with a `skills/` edit on a
live bind mount whose ordering can crash-loop all three products at their next
process start. **Send the pre-deploy close to `opus-reviewer` at max**, and do not
treat this leg as having covered it.
