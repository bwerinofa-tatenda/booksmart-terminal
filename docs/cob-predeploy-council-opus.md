# COB regime chip batch (D490) - pre-deploy council, leg A (Opus 5, max)

```
STATUS: complete
LAST UPDATED: all findings written, verdict recorded, cull stated. Nothing outstanding.
TOOLS: Bash LIVE (side-effect probe: wrote scratchpad/bashprobe_legA.txt, confirmed
       present and readable via PowerShell). PowerShell LIVE. Read/Grep/Glob LIVE.
       No dead-tool caveat applies to this run; every gate below was actually run.
LEGS: opus (this file): blind review COMPLETE.
      codex: dispatched separately by the caller; NOT visible to this leg and not
      captured here. This file is ONE leg, not the consolidation.
CONFIRMED: F1 F2 F3 F4 F5 F6 F7 F8 F9 F10 F11 F12 F13 F14 F15 F16 F17 F18
REFUTED:   R1 R2 R3 R4 R5 R6
OUTSTANDING: nothing. Open questions are listed in their own section and are
             labelled as neither confirmed nor refuted.
```

Subject: the COB regime chip batch, base `54f6092e` .. head `deef20db`, committed and
NOT deployed. Scope and rules are the council brief at
`<scratchpad>/council_prompt.md`.

---

## Raw probe output (instrument, not reasoning)

Harness: `<scratchpad>/probe_regime.py`, run as
`PYTHONPATH=src python <scratchpad>/probe_regime.py` from the repo root at
`deef20db` (working tree identical to `deef20db` for all 18 batch files;
`git diff --stat deef20db..HEAD -- <the 18>` is empty).

```
PROBE 1: BBO timestamp frozen (book updates keep firing, BBO stream stalls)
    regime = 'RANGE'
    regime_confidence = 1.0
    regime_shift_ticks = 0.0
    regime_shift_basis = 'max'
    regime_dwell_seconds = 0.0
    signal_horizon = 'TACTICAL'
    regime_window_seconds = 0.0

PROBE 2: healthy 100ms cadence, lookback 8
    regime_dwell_seconds = 3.8
    signal_horizon = 'TACTICAL'
    regime_window_seconds = 0.7

PROBE 3: forward jump inside the retained deque (no reset fired)
    regime_dwell_seconds = 2700.2
    signal_horizon = 'STRUCTURAL'
    regime_window_seconds = 2700.3

PROBE 4: sign of shift_ticks under avg vs max
  bids down 20t, asks up 20t (book widening)
    regime = 'BREAKOUT_IMMINENT'  shift_ticks = 20.0   basis = 'max'
  bids UP toward mid, asks UP away (uptrend shape)
    regime = 'UPTREND'            shift_ticks = 24.0   basis = 'avg'

PROBE 5: dwell after the backwards-clear (looping replay)
  epoch 1 : regime_dwell_seconds = 18.0  window = 7.0
  epoch 2 : regime_dwell_seconds = 18.0  window = 7.0   (NOT None)
```

Second harness: `<scratchpad>/probe_regime2.py`, same invocation.

```
PROBE 6: backwards clear leaves the derived fields describing a dead deque
--- epoch 1, 30 frames, deque n=30
    regime = 'BREAKOUT_IMMINENT'
    regime_confidence = 0.8
    regime_shift_ticks = 8.0
    regime_shift_basis = 'max'
    regime_dwell_seconds = 8.0
    signal_horizon = 'TACTICAL'
    regime_window_seconds = 29.0
    len(_regime_frames) = 30
--- epoch 2, first frame after the clear, deque n=1
    regime = 'BREAKOUT_IMMINENT'
    regime_confidence = 0.8
    regime_shift_ticks = 8.0
    regime_shift_basis = 'max'
    regime_dwell_seconds = None
    signal_horizon = 'TACTICAL'
    regime_window_seconds = 29.0
    len(_regime_frames) = 1
--- epoch 2, deque n=9, still under the floor
    (identical to the line above; only the dwell moved)
    len(_regime_frames) = 9

PROBE 7: TRANSITIONAL with the two sides moving in OPPOSITE directions
--- bid_shift +4.9, ask_shift -1.5 (opposite directions)
    regime = 'TRANSITIONAL'
    regime_confidence = 0.34
    regime_shift_ticks = 1.7
    regime_shift_basis = 'avg'
    -> the ASK side moved DOWN while the published avg is POSITIVE

PROBE 8: negative window from an out-of-order frame on a FULL deque
--- ordered, deque full (4)
    regime_dwell_seconds = 200.0   signal_horizon = 'SESSION'   window = 300.0
--- after an out-of-order frame at t=50
    regime_dwell_seconds = None    signal_horizon = 'TACTICAL'  window = -50.0
    frame ts now = [100.0, 200.0, 300.0, 50.0]
```

## Gate runs

Every one of these was executed in this session; none is quoted from a plan.

```
$ PYTHONPATH=src python -m pytest tests/test_liquidity_indicator.py \
    tests/websocket/test_new_events.py tests/integration/test_replay.py \
    tests/test_indicator_persistence.py -q
176 passed in 20.53s

$ PYTHONPATH=src python -m pytest tests -q            (full suite, background)
7470 passed, 1 skipped, 26 deselected, 242 warnings in 196.79s

$ python -m ruff check --no-cache src scripts tests
All checks passed!                                    (exit 0)

$ cd frontend && npx tsc -b
                                                      (exit 0, no output)

$ cd frontend && npx vitest run
Test Files  193 passed (193)
     Tests  2595 passed (2595)

$ python scripts/check_encoding.py --range 54f6092e..deef20db
                                                      (exit 0)

$ python scripts/test_hygiene.py --range 54f6092e..deef20db
test_hygiene: refusing the commit.
test_hygiene: tests/test_liquidity_indicator.py:1356: an assert reads private state `._regime_confidence`
test_hygiene: tests/test_liquidity_indicator.py:1366: an assert reads private state `._regime_confidence`
                                                      (exit 1)
```

## Mutation and prefactor runs (mine, out of tree)

The repo was never edited. `src/booksmart/indicators/liquidity/dynamics.py` was
copied to `<scratchpad>/mut/base.py`, mutated there, and re-executed into the
already-imported module by a `-p` plugin at `pytest_configure`. Each mutant
generator asserts its anchor matched exactly once, so a mutant that did not
apply raises rather than passing silently. Control first, which is what proves
the harness itself is not the thing under test:

```
CONTROL (unmutated base through the plugin): 122 passed in 4.86s
```

| # | Site | Edit | Verdict |
|---|---|---|---|
| MUT-A | `on_frame` | delete the backwards-feed-clock clear this batch added | killed by `test_a_backwards_feed_clock_clears_the_window_rather_than_straddling_it` |
| MUT-B | `_detect_regime` | swap `frames[0]`/`frames[-1]` so the span negates | killed, 7 arms |
| MUT-C | `_detect_regime` | UPTREND publishes `max_shift, "max"` (a basis lie) | killed, 2 arms |
| MUT-D | `reset_session` | stop clearing `_regime_shift_ticks` / `_regime_shift_basis` | killed by `test_shift_and_dwell_cleared_on_reset` |
| MUT-E | `_detect_regime` | drop the `max(2, ...)` floor | killed by `test_a_single_frame_publishes_no_window_at_a_short_look_back` |
| MUT-F | `_detect_regime` | DOWNTREND publishes `abs(avg_shift)` (sign deletion) | killed by `test_downtrend_keeps_the_sign` |
| MUT-G | `_detect_regime` | drop `round(shift_ticks, 2)` | killed, 8 arms |

**7 raw, 7 killed.** This is the run that refuted my own strongest test-quality
hypothesis (R5 below).

Resilience, D497 axis 2, run as prefactors rather than reasoned about:

```
P1  rename the PRIVATE attribute self._regime_confidence -> self._confidence_now
    (4 sites; the public dict key "regime_confidence" untouched)
    -> 4 failed, 249 passed
    -> the 249 include tests/ai/test_specialist_panel.py and
       tests/test_prompt_builder_render_fields.py, both of which read
       regime_confidence through the public seam. That is the proof the
       prefactor was behaviour-preserving, which D497 requires BEFORE a test
       edit may be read as evidence.
    FAILED TestRegimeConfidence::test_confidence_zero_before_any_detection
    FAILED TestRegimeConfidence::test_confidence_set_after_regime_change
    FAILED TestRegimeConfidence::test_confidence_rewritten_when_label_holds
    FAILED TestRegimeConfidence::test_confidence_zeroed_on_reset

P3  rename the FIVE private fields this batch added
    (_last_window_seconds, _regime_shift_ticks, _regime_shift_basis,
     _regime_since, _last_frame_timestamp)
    -> 6 failed, 174 passed
    -> every one of the six failed on a broken ARRANGE, each carrying its own
       `# hygiene: arrange only` pragma, and every assertion in all six is
       through get_summary(). D497 rules an ARRANGE edit is NOT evidence.
       This one REFUTES its own hypothesis; see R6.
```

---

## Findings

Severity, then the claim, the evidence, the failure, the smallest fix. Every
finding is labelled **[measured]** (an instrument was run) or **[read]**
(reasoned from pasted source).

### BLOCKER

#### F1 [read] - the deploy's own two-step order opens an unbounded window in which the model is handed a direction-free magnitude with nothing telling it so

The plan is: (1) rebuild and recreate so the image emits the four keys, (2)
*then* edit `skills/specialists/liquidity.md`. The prose for step 2 does not
exist yet - `tasks/cob-regime-followups-2026-09-02.md:326-332` says it is a
draft the operator will edit, and `:296-297` says "the prose comes back to the
operator". So the window between the two steps is not measured in minutes; it
is measured in however long the operator takes to edit a draft.

Inside that window the liquidity specialist's own-state payload carries:

```
src/booksmart/ai/context_engine.py:154
    context["heatmap_dynamics"] = heatmap_data.get("dynamics", {})
```

and `heatmap_dynamics` is rendered into the prompt whole. The deployed image
emits three regime keys (`regime`, `regime_confidence`, `signal_horizon`), so
`regime_shift_ticks`, `regime_shift_basis`, `regime_dwell_seconds` and
`regime_window_seconds` are all new to the prompt at step 1. `regime_shift_basis`
is meaningless without the gloss, and the batch's own §2.2.1 note 1 names it as
"the only one where a plausible misreading changes a direction".

**Failure:** the model reads `{'regime': 'BREAKOUT_IMMINENT', 'regime_shift_ticks':
3.1, 'regime_shift_basis': 'max'}`. Under `max` that 3.1 says one side moved 3.1
ticks and says neither which side nor which way (`dynamics.py:684`,
`max_shift = max(abs(bid_shift), abs(ask_shift))`). A break *downward* presents
as a bare positive number beside a bullish-sounding label. That is a false
trading signal, not a crash, and it is on the live path for all three products.

**Amplifier, and it extends the window past step 2:**
`ai/specialists/registry.py:68` is `@lru_cache(maxsize=None)` on
`load_specialist_prompt`, so a live process holds the old prompt for its whole
life. The skill edit does not take effect until every product process restarts.
§2.2 ordering fact 3 already records this; what it does not do is fold it into
the window length.

**Smallest fix, and it changes no line of code:** do not run step 1 until the
step-2 prose is drafted, approved and staged, then run image -> skill edit ->
container recreate as one window measured in minutes, with the recreate at the
end so no process is left holding the old prompt. If the prose cannot be ready,
the cheaper alternative is to hold `regime_shift_basis` and `regime_shift_ticks`
out of `get_summary()` for the first deploy and add them with the prose - the
wire and the chip do not need the model to see them.

This is a blocker on the *plan as sequenced*, not on the code.

### MAJOR

#### F2 [measured] - a stalled BBO subject freezes the window clock, and `regime_window_seconds: 0.0` with `signal_horizon: 'TACTICAL'` is then published to the model as a measurement

PROBE 1. Forty frames with a constant timestamp produce
`regime_window_seconds = 0.0`, `signal_horizon = 'TACTICAL'`,
`regime_dwell_seconds = 0.0`. There is no floor, clamp or sanity guard anywhere
between the subtraction and the dict.

The reachability is in the wiring, and it is asymmetric on purpose:

```
src/booksmart/indicators/liquidity/heatmap.py:211      timestamp = bbo.timestamp
src/booksmart/indicators/liquidity/heatmap.py:256-259  self._marker.on_frame(..., timestamp, ...)
src/booksmart/main.py:6488-6493   OrderBookEvent  -> process_mbo_event  -> heatmap.on_book_update
src/booksmart/main.py:6499-6504   OrderBookSnapshot -> replace_mbp_levels -> heatmap.on_book_update
src/booksmart/main.py:6485        BBOEvent        -> order_book.update_bbo
src/booksmart/feeds/rithmic/order_book.py:180-198   update_bbo sets self._bbo
src/booksmart/feeds/rithmic/order_book.py:394-395   get_bbo returns self._bbo
```

Capture is driven by the MBO and MBP subjects; the timestamp comes off the BBO
subject alone, and neither `process_mbo_event` nor `replace_mbp_levels` touches
`_bbo`. So `rithmic.bbo.*` going quiet while `rithmic.mbo.*` or `rithmic.mbp.*`
keeps flowing freezes `feed_ts` on every subsequent frame while the detector
carries on evaluating. Capture throttling is on `time.monotonic()`
(`heatmap.py:201-204`), so nothing else notices.

**Failure:** the model is told the regime read is built on **0.0 seconds** of
market history, and `signal_horizon` reads TACTICAL. The draft prose at
§2.2.1:376 teaches exactly this reading - "STRUCTURAL says HOW MUCH HISTORY THIS
READ IS BUILT ON" - so TACTICAL instructs the model to discount a read that is
in fact built on 12,000 frames. The same 0.0 is written to
`public.liquidity_regimes.window_seconds` on any transition, beside a
`window_fill_pct` of 1.0, which is a self-contradictory row.

**Not a reason to hold the deploy on its own**: today's image hardcodes
STRUCTURAL, which is wrong on every row, so this is a net improvement. It is a
MAJOR because the new key makes a *new* false claim in a *new* direction.

**Smallest fix:** in `_detect_regime`, treat a degenerate span as unmeasured -
`if window_seconds <= 0: self._last_window_seconds = None` and skip the event's
horizon derivation - so absent means "we cannot say" rather than "under a
minute". `get_summary()` already publishes `None` for the cold case and the
draft prose already teaches absence, so this costs no new vocabulary.

#### F3 [measured] - the backwards-clock clear this batch added leaves five derived fields describing a deque that no longer exists

PROBE 6. `on_frame` clears `_regime_frames` when the feed clock jumps behind the
oldest retained frame:

```
src/booksmart/indicators/liquidity/dynamics.py:169-173
        if self._regime_frames and feed_ts < self._regime_frames[0][5]:
            # A looping replay restarts the recorded clock, so the deque would
            # otherwise straddle two epochs and report their whole separation
            # as one window. Reordering inside the retained span is not this.
            self._regime_frames.clear()
```

It clears the deque and nothing else. `_detect_regime` then returns at the floor
(`:651`), so `_current_regime`, `_regime_confidence`, `_regime_shift_ticks`,
`_regime_shift_basis` and `_last_window_seconds` all keep their pre-clear values.
Measured: after the clear the summary still reads `BREAKOUT_IMMINENT`,
confidence `0.8`, shift `8.0` basis `max`, window `29.0`, with **one** frame in
the deque.

This is an asymmetry the batch introduced. There are now two sites that clear
`_regime_frames`; `reset_session` (`:797-805`) nulls all five derived fields and
this one nulls none.

**Failure:** in production the floor is `12000 // 4 = 3000` frames. At the
3.39 fps this plan measured in §1 that is about **15 minutes** during which the
model and the chip are shown a regime, a magnitude, a basis and a window
computed from frames that were discarded, with no staleness marker of any kind.
Worse in the tail: `_current_regime` survives, so if the new epoch settles on the
same label there is no transition, `_regime_since` is never rewritten, and
`regime_dwell_seconds` stays absent or is measured from an instant in the
previous epoch.

**Smallest fix:** make the clear site call the same reset the session boundary
does, or factor the five nulls into a `_forget_regime()` used by both.

#### F4 [measured] - a feed gap with NATS healthy is straddled, and the batch publishes the straddle as a measurement

PROBE 3. A 45-minute forward jump inside the retained deque yields
`regime_window_seconds = 2700.3`, `signal_horizon = 'STRUCTURAL'`,
`regime_dwell_seconds = 2700.2`. The batch guards the backwards jump explicitly
(F3 above) and leaves the forwards one unguarded.

Reachability, read from the reset wiring:

```
src/booksmart/feeds/nats_feed.py:1012     the ONLY FeedReconnected publisher
src/booksmart/main.py:5149-5164           on_feed_reconnected -> reset_market_runtime_state(feed_gap=True)
src/booksmart/main.py:5915                heatmap.reset_session()
src/booksmart/indicators/liquidity/heatmap.py:164-165   -> self._marker.reset_session()
```

`grep -rn "FeedReconnected(" src/` returns exactly one construction site, in
`nats_feed.py`. So the reset fires on a **NATS** reconnect. A Rithmic gateway
outage, a bridge stall, or a subscription that quietly stops while NATS stays up
fires no reset at all, and `main.py` carries only a staleness banner
(`_feed_staleness_banner`) and a specialist-slot decline
(`_record_stale_feed_skip`) for that case - neither resets an indicator.

**Failure:** `regime_window_seconds` is a **span**, not a **coverage**, and
nothing in the value or beside it distinguishes 3,535 seconds of continuous book
from 60 seconds of book either side of a 58-minute hole. The shift statistic
itself then compares a pre-gap half against a post-gap half. The ledger's
counter-argument at `docs/market-dynamics-ledger.md:262-266` is about uniform
*lateness*, which is a different thing from a capture gap and does not cover
this.

**Smallest fix:** the deque already carries per-frame timestamps, so the largest
inter-frame gap is one pass over data you already hold. Publish it, or null the
window when the largest gap exceeds some multiple of the median. If that is too
much for this batch, the honest minimum is to say so in the step-2 prose the way
the frozen dwell is already disclosed at §2.2.1:369-371.

#### F5 [read] - `tasks/cob-regime-followups-2026-09-02.md` §3 says the wire is unaffected, and §7 disarms the frontend gate on that basis

```
tasks/cob-regime-followups-2026-09-02.md:519-521
**The wire is unaffected.** `serializers.py:834-841` reads five named keys off the dynamics summary
and neither new field is one of them, so no frontend change is implied and no deploy-direction
mismatch is possible.
```

Refuted by the diff. `src/booksmart/websocket/serializers.py:837-841` adds
`shift_ticks`, `shift_basis` and `dwell_s` to the `COB_SNAPSHOT` regime block,
and the batch changes six frontend files (`Badge.tsx`, `CobModule.tsx`,
`events.ts`, `guards.ts`, plus fixtures and tests). The §3 table's row for item 1
lists only `dynamics.py` and `tests/test_liquidity_indicator.py`. Unlike §4.1 and
§2.2, §3 carries **no** superseded banner - `grep -n "SUPERSEDED\|stale"` over
the file returns nothing pointing at it.

The consequence is not confined to the document:

```
tasks/cob-regime-followups-2026-09-02.md:756-758
`--no-cache` is load-bearing: ... No frontend gate is needed, because the wire contract does not
move (§3), and `npm run build` must never be run here in any case.
```

**Failure:** a deployer following the plan runs a backend-only rebuild and
recreate, runs no `npx tsc -b` and no `npx vitest run`, and ships nothing to
`frontend/dist`. The chip never appears, the deploy reads as successful, and the
next person looks for the bug in the serializer. `scripts/deploy.ps1:334` does
build the frontend, so a full `deploy.ps1` covers it - but the plan does not say
to use one, and its own gate list says the opposite.

**Smallest fix:** banner §3 the way §4.1 is bannered, list the 18 files, and add
`npx tsc -b` and `npx vitest run` to §7. I ran both and both are green, so this
costs nothing today; what it costs is the next revision.

#### F6 [read] + [measured] - `dynamics.py:691-692` and the draft prose both claim the published number and the confidence can never disagree, and the fall-through RANGE branch is a counterexample

```
src/booksmart/indicators/liquidity/dynamics.py:691-692
        # The shift published beside each label is the statistic that label's
        # own confidence formula consumes, so the two never disagree (D490).
```

and §2.2.1:359-360:

> Each label's confidence is computed from the same statistic published beside it,
> so the number and the confidence can never disagree.

True for five of the six branches. Not true for the sixth:

```
src/booksmart/indicators/liquidity/dynamics.py:717-720
        else:
            new_regime = "RANGE"
            confidence = 0.4
            shift_ticks, shift_basis = max_shift, "max"
```

There is no formula there. `0.4` is a constant, and it is published beside a
`max_shift` that can be anything from `range_max` up to `breakout_shift`
(2.0 to 5.0 ticks at the shipped config, `indicators/liquidity/config.py:83-85`).
This branch is not exotic: it is the opposed-shift case the batch's own
`test_opposed_shifts_fall_through_to_range_and_report_the_max` covers, and
`docs/market-dynamics-ledger.md:226` records it as measured on production rows
("the fallthrough is a hardcoded 0.40").

**Failure:** the step-2 prose teaches the model a relation that does not hold, on
the branch where the label is `RANGE` - the label that says stand aside. A model
told the confidence is derived from the magnitude will read `RANGE 0.4` beside a
4.8-tick max as a weak reading of a big move, when 0.4 would have been printed
for a 2.1-tick max too.

**Smallest fix:** one clause in the prose ("except where RANGE is reached by
fall-through, whose confidence is a constant 0.4") and the same clause on the
code comment. No code change.

#### F7 [read] + [measured] - the batch's own D497 hygiene gate refuses HEAD, and the plan's gate list omits the gate that fails

Measured above: `python scripts/test_hygiene.py --range 54f6092e..deef20db`
exits **1** and names `tests/test_liquidity_indicator.py:1356` and `:1366`.
Both are added lines asserting on private state:

```
1356:        assert dyn._regime_confidence == pytest.approx(0.7)
1366:        assert dyn._regime_confidence == pytest.approx(1.0)
```

The same test asserts through the public seam five lines later
(`assert dyn.get_summary()["regime_confidence"] == pytest.approx(1.0)`), so the
correct assertion is already present and the private one is redundant.

**Adversarial check, and it changed the finding.** I first read this as a
bypassed hook. It is not. `git config core.hooksPath` is `scripts/hooks`, the
gate is wired at `scripts/hooks/pre-commit:83`, and per-commit scoring
attributes both lines to `f2b36542` at `2026-09-02T00:57:05+02:00`, while the
gate landed in `38cf2aac` at `2026-09-02T13:18:02+02:00` - **twelve hours
later**. Nothing was bypassed. What survives is that HEAD is in a state its own
gate refuses, and because the gate is forward-only over added lines nothing will
flag it again unless those two lines are touched.

The half that is live: §7's gate list is

```
PYTHONPATH=src python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
python scripts/vale_changed.py
python scripts/comment_budget.py
```

and `scripts/hooks/pre-commit` runs **five** things: `check_encoding`, `ruff`,
`comment_budget`, `test_hygiene`, plus the ruff working-tree caveat. The plan
transcribed the list and dropped two of them, one of which is the one that
fails. This is the transcription failure `AGENTS.md` records for the
Dockerfile path list, one gate over.

**Smallest fix:** move the two asserts onto `get_summary()`, and replace §7's
hand-typed list with `sh scripts/hooks/pre-commit` plus the two frontend
commands.

#### F8 [measured] - §2.2.1's "positive is both sides shifted up against the mid" is false for TRANSITIONAL, which the same draft lists as publishing `avg`

```
§2.2.1:352-354
  ... Under "avg" it is the two sides averaged and
  THE SIGN IS THE DIRECTION: positive is both sides shifted up against the mid, which is the
  configuration UPTREND is defined on.
§2.2.1:358
  UPTREND, DOWNTREND and TRANSITIONAL publish signed "avg";
```

PROBE 7, at the shipped thresholds (`range_max` 2.0, `trend` 3.0, `breakout` 5.0):
bid COM up 4.9 ticks, ask COM **down** 1.5 ticks gives `TRANSITIONAL` with
`regime_shift_ticks = 1.7`, `regime_shift_basis = 'avg'`. The two sides moved in
opposite directions and the published number is positive. The branch conditions
at `dynamics.py:709-716` reach TRANSITIONAL precisely when the both-sides
conditions have already failed, so this is not an edge case of the branch - it is
the branch.

**Failure:** the model is taught that a positive `avg` means both sides shifted
up. Under TRANSITIONAL it can mean one side moved a lot one way and the other
moved the other way, which is a materially different book.

**Smallest fix:** scope the sentence to UPTREND and DOWNTREND, and say for
TRANSITIONAL that the average can be positive with the two sides opposed.

### MINOR

#### F9 [read] - `dynamics.py:648-650` denies the existence of the test that pins the line it annotates

```
src/booksmart/indicators/liquidity/dynamics.py:648-651
        # The floor of 2 is what the span needs, and it replaces an `else 0.0`
        # fallback that contradicted the cold state three lines from where it
        # was written. No shipped or tested look-back gets near it (D490).
        if n < max(2, self.config.trend_shift_lookback_frames // 4):
```

`tests/test_liquidity_indicator.py:2292` sets `trend_shift_lookback_frames=4`,
so `4 // 4 = 1` and the `max(2, ...)` is exactly what binds. MUT-E confirms it:
dropping the `max(2, ...)` is killed by
`test_a_single_frame_publishes_no_window_at_a_short_look_back`, which is the test
at that line. A maintainer who trusts the comment deletes a guard that is
load-bearing and tested.

**Fix:** delete the last sentence, or point it at `:2292`.

#### F10 [measured] - a negative `regime_window_seconds` is constructible and nothing rejects it

PROBE 8. On a **full** deque, a frame stamped between `frames[0]` and `frames[1]`
does not trip the guard at `:169` (which compares against `frames[0]` only), the
append evicts `frames[0]`, and the span becomes `last_ts - first_ts = -50.0`.
Published as `regime_window_seconds = -50.0`, classified `TACTICAL`, and on a
transition it would be written to `public.liquidity_regimes.window_seconds`,
whose column is `NUMERIC(8,2)` with no check constraint
(`alembic/versions/0013_data_repository.py:35`).

Honest about reachability: at the production look-back of 12,000 this needs an
out-of-order frame landing in a sub-second slot about 59 minutes back, which I
cannot show happens. The mechanism is measured; the frequency is not. It is here
because the fix is the same one-line clamp F2 needs.

#### F11 [read] - §2.2 lists `regime_since` as a key HEAD emits, and HEAD does not

```
tasks/cob-regime-followups-2026-09-02.md:301-303
The deployed image emits exactly `regime`, `regime_confidence` and `signal_horizon`; HEAD emits
those plus `regime_shift_ticks`, `regime_shift_basis`, `regime_since`, `regime_dwell_seconds` and
`regime_window_seconds`.
```

`fb0c01ca` ("fix(cob): drop the transition epoch from the summary") removed it,
and `get_summary()` at `dynamics.py:842-860` has no `regime_since`. The batch's
own `test_the_summary_does_not_carry_the_raw_transition_epoch` asserts its
absence. So the re-scope is four new keys, not five. The paragraph is the one
that says "Measured from inside the running container on 2026-09-04, not
inferred from the plan", which is exactly the register a stale figure does the
most damage in. The draft prose two pages later has the right list.

#### F12 [read] - `CobModule.tsx`'s tooltip makes F8's false claim on the dashboard, in shipped code rather than in a draft

```
frontend/src/features/flow/modules/CobModule.tsx  (regimeHelp)
    const subject = BASIS_SUBJECT[regime.shiftBasis ?? ''] ?? 'the resting book';
    ...
      `${subject}${of} moved its volume-weighted centre of mass by this many ` +
        `ticks relative to the mid, ...`
```

with `BASIS_SUBJECT = { avg: 'both sides', max: 'the larger side' }`. Under
`avg` the sentence renders "both sides of the resting book moved its
volume-weighted centre of mass by this many ticks", which asserts each side moved
by the published number. It is the average of the two shifts and, per PROBE 7,
neither side need have moved by it. `max`'s copy is accurate.

**Fix:** for `avg`, say the number is the two sides averaged.

#### F13 [read] - `docs/market-dynamics-ledger.md:232-233` dates the column boundary at a deploy that has not happened

```
docs/market-dynamics-ledger.md:231-237
⚠️ **And the window the label is computed over is not a duration at all; ...
`liquidity_regimes.window_seconds` changes meaning at the C8 deploy of 2026-09-02.**
... Date: 2026-09-02. D490.
```

The batch is not deployed; the running image is `2026-09-01T21:14:34Z` per the
prior council report. The same ledger entry gets it right 30 lines down -
`:268`, "The boundary is the deploy timestamp, not a commit sha" - so the file
contradicts itself, and the wrong half is the one carrying a queryable date. A
later query splitting `liquidity_regimes` on 2026-09-02 files every row since
then as post-change when they are all pre-change. This is the `sample_count`
trap the entry itself cites, reproduced in the entry written to warn about it.

**Fix:** replace the date with a placeholder until the deploy, and fill it from
`docker inspect` afterwards.

#### F14 [read] - §2.2.1's absence rule tells the model to read a `None` as cold-start when it can also mean the clock went backwards

```
§2.2.1:378-379
- Any of these absent for a cycle means NOT YET COMPUTED, per the absence rule above: no evaluation
  has run, or no transition has been detected. It is not a fact about the book.
```

F3, F10 and `_dwell_seconds`'s own negative branch (`dynamics.py:840`) all
produce absence *after* a detection. The instruction is right that absence is not
a fact about the book; it is wrong that the only causes are cold-start and
no-transition. Minor because the actionable half ("not a fact about the book")
survives intact.

#### F15 [read] - §2.2.1's "a few minutes in fast trade" is out by roughly 4x at the fast end

```
§2.2.1:372-374
  ... so the same buffer spans a few
  minutes in fast trade and the better part of an hour in a quiet session.
```

`trend_shift_lookback_frames` is 12,000 and capture is throttled to one frame per
`frame_interval_ms` = 100 ms (`config.py:19,81`; `heatmap.py:201-204`), so 10 fps
is a **ceiling**. A saturated deque therefore cannot span less than 1,199.9 s,
just under 20 minutes; §1 of this plan measured 3.39 fps giving 3,535 s. The
range is 20 to 59 minutes. "A few minutes" is only reachable during fill, and
the floor at `:651` means no window is published at all below 3,000 frames.

#### F16 [read] - `skills/specialists/liquidity.md:385` glosses `heatmap_dynamics` as "active stacking vs pulling", which is now most of the way to wrong

The dict `get_summary()` returns carries seven regime keys and six imbalance keys
in addition to `active_stacking` and `active_pulling`. The draft's first edit
(§2.2.1:338) fixes this with a pointer, which is correct - it is listed here so
the two edits are not separated, because applying only the block and not the
`:385` pointer leaves the field list and the explanation drifting apart, which is
the reason the draft gives for the pointer in the first place.

#### F17 [read] - `replay_feed.py:159` substitutes the host wall clock for an unparseable stamp, and this batch is what makes that expensive

The batch correctly fixed the naive-timestamp half:

```
src/booksmart/feeds/simulator/replay_feed.py:198-201
                ts = datetime.fromisoformat(ts_str)
            except (ValueError, TypeError):
                return None
            # A recording written without an offset parses naive, and a naive
            # .timestamp() resolves against the LOCAL zone (D490 F10).
```

Three lines above the function it fixed, the caller is unchanged:

```
src/booksmart/feeds/simulator/replay_feed.py:159
            ts = self._get_timestamp(data) or datetime.now(timezone.utc)
```

Before this batch the regime deque held no timestamps, so a substituted stamp
cost nothing. Now one malformed record in a 2026-03 recording injects a frame
stamped *now*, which makes `window_seconds` the months between them
(`STRUCTURAL`, and a value in the tens of millions), and the next good frame is
a backwards jump that trips F3. Replay is not the live signal path, which is why
this is MINOR, but `tests/integration/test_replay.py` is in the batch so the
path is in scope.

**Fix:** skip the record rather than dating it now, which is what
`_parse_event`'s own `return None` already does for every other malformed field.

### NIT

#### F18 [read] - §6.1's mutation register carries no mutant on `regime_shift_ticks` or `regime_shift_basis`

Every mutant M1-M20 and B10-F11 targets the dwell, the window key, the horizon,
the reset, the wire or the chip. The pair the batch itself calls the leading
hazard (§2.2.1 note 1) has none. **This is a register-completeness point and not
a coverage gap** - see R5: I mutated the pair four ways and all four died. The
register says "Sites are named so the matrix can be rebuilt from this table
alone", and rebuilt from this table alone the shift and the basis are unmutated.

---

## Refuted (investigated, and they did not survive)

- **R1 [read]** - `LiquidityRegimeEvent.signal_horizon` and `.window_seconds`
  losing their defaults breaks a construction site. `grep -rn
  "LiquidityRegimeEvent(" src/ tests/` finds both sites and both pass the two
  fields; the full suite is green.
- **R2 [read]** - `timezone` is undefined in `replay_feed.py` after the change.
  It is imported at `:12`.
- **R3 [read]** - the WS contract change breaks a skewed deploy. It does not, in
  either direction. New backend + old frontend: the old `parseCobRegime` reads
  two keys and ignores three. Old backend + new frontend:
  `frontend/src/lib/guard.ts:17-23` returns `null` for absent or wrong-typed
  values, `headerBadge` drops each part on `null`, and `regimeHelp` gates every
  clause on the field it describes. Both directions degrade to today's chip.
- **R4 [read]** - the four new keys newly defeat the liquidity specialist's
  on-change cache digest. They do not: `_last_imbalance` is recomputed every
  frame and spread into the same dict, so the digest already changed every cycle.
- **R5 [measured]** - the shift and basis are unmutated, so they are unpinned.
  Four mutants at that seam (MUT-C basis lie, MUT-F sign deletion, MUT-D reset
  clearing, MUT-G rounding) were applied and **all four died**, MUT-G taking
  eight arms with it. The tests cover far more than the register records.
- **R6 [measured]** - the new tests are change detectors on private state. P3
  renamed all five private fields the batch added and broke six tests, and every
  one of the six broke on an **arrange** carrying its own `# hygiene: arrange
  only` pragma, with every assertion made through `get_summary()`. D497 rules an
  arrange edit is not evidence, and the exception it names (an arrange that
  cannot be rewritten because the state is gone) does not apply - each is a
  one-word rename. The only real private assert is F7's two lines, which the
  project's own gate names. On D497's two axes this batch's tests are good: 7 of
  7 of my mutants died, and the resilience break is confined to those two lines.

## Open questions

Neither confirmed nor refuted; listed separately on purpose.

1. **How often does the BBO subject stall while MBO or MBP keeps flowing?** F2's
   mechanism is measured and its wiring is pasted, but I have no production
   measurement of the event. The cheap probe is a counter of consecutive frames
   sharing a `bbo.timestamp`, read from inside the container.
2. **How often is there a capture gap with NATS up?** Same shape for F4. The
   deque already holds the timestamps, so the largest inter-frame gap is one
   pass over data in memory.
3. **What else does a `deploy.ps1` run ship?** Two sessions share this tree and
   `54f6092e..deef20db` interleaves an unrelated heatmap/zoom-bins workstream.
   The frontend build takes the whole working tree, so the COB deploy carries
   that session's frontend changes too. Outside this batch's scope, but it is a
   fact about *this* deploy and the plan does not mention it.
4. **Does anything read `public.liquidity_regimes.window_seconds` today?** If a
   research query or a manual figure does, F2's `0.0` and F10's negative are not
   only prompt problems.

## What I verified, and what I could not

**Run:** full pytest suite (7,470 passed), `ruff --no-cache` (clean),
`npx tsc -b` (clean), `npx vitest run` (2,595 passed), `check_encoding` over the
range (clean), `test_hygiene` over the range (**exit 1, two findings**), eight
behavioural probes against `LiquidityMarker`, seven mutants each applied and
killed with a green control first, and two prefactors with the
behaviour-preserving half demonstrated rather than asserted.

**Not run, and no finding depends on one:** nothing was executed against the
production stack, so every production frequency claim above is labelled as an
open question rather than a finding; and no `.env.prod` was read, rendered or
diffed.

**Read-only:** the repository was not edited. The only files this leg wrote are
this report and the `!docs/cob-predeploy-council-opus.md` line in `.gitignore`.
All mutation work was done on a copy in the session scratchpad and re-executed
into the imported module by a pytest plugin; `git status` shows no source file
modified.

## Cull

18 findings raised from 24 investigated hypotheses: **24 raw -> 18 verified,
6 refuted**. One of the six (R5) was refuted by a mutation run I had already
written up as a finding, and one (R6) by a prefactor whose result contradicted
the reading that motivated it.

## Verdict

**APPROVE-WITH-FIXES**, single leg. This file is leg A only; the Codex leg was
dispatched by the caller and is not visible here, so this is not a consolidated
council verdict.

Nothing in the code is a reason to hold the deploy - the batch is a clear
improvement on an image that hardcodes `STRUCTURAL` on every row, its tests are
strong on both D497 axes, and every gate is green. The blocker is the **plan**,
in two places. Shipped as sequenced, the deploy puts an unexplained direction-free
magnitude in front of the model for an open-ended window that the `@lru_cache` on
the prompt loader extends past the skill edit (F1), and it does so following a
blast-radius section that says the wire does not move and a gate list that says
no frontend check is needed (F5), so the chip the batch exists to ship never
reaches `frontend/dist` and nobody finds out.

What the deploy risks unchanged: a liquidity specialist reading `BREAKOUT_IMMINENT`
beside a bare positive number that is a magnitude on a break that may be
downward, on all three products, for as long as the prose takes to write.
