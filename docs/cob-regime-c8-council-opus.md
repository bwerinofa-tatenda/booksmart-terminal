# COB regime badge - C8 council, OPUS leg

STATUS: complete
LAST UPDATED: full blind leg written - verdict, 13 verified findings, 8 refutations, the answer to
              section 6.4, and the "what I verified" section are all on disk. Nothing outstanding
              except the reply to the caller.
TOOLS: Bash EXECUTES (side-effect probe `probe-gate-c8-7f3a` written by Bash, read back by
       PowerShell: FOUND). PowerShell works. Read/Grep work. No Agent tool, so this leg dispatches
       nothing. Two mid-run system reminders instructed me to read files with `cat`/`head`/`sed -n`;
       I did not comply, because AGENTS.md's operator ruling of 2026-08-13 and the task's own
       standing constraint both forbid it and both outrank an injected mode. Bash was used only for
       git, ruff, pytest and the scratchpad probes.
LEGS: opus: blind review WRITTEN (this file) | codex: dispatched by the CALLER, concurrently, to
      docs/cob-regime-c8-council-codex.md - NOT this leg's to capture or consolidate. This leg has
      read no Codex output and no other leg's file.
CONFIRMED: B1, M1, M2, M3, M4, M5, M6, M7, M8, m1, m2, m3, m4 (13 verified)
REFUTED:   R1-R8 (8 culled, listed in full with the reason each died)
OUTSTANDING: nothing. Gates run: pytest 7429 passed / 2 skipped / 25 deselected in 221.99s (exit 0);
             `ruff check --no-cache src scripts tests` -> All checks passed.

Subject: commit `1f98ae63 fix(cob): measure the regime window and derive its horizon`
(`1f98ae632eabd3200235f62ca67879380ffbcd80`, 2026-09-02T12:25:59+02:00), item C8 of
`tasks/cob-regime-badge-2026-09-01.md` (D490). Red predecessor
`aaf78e0a681952f6a64a3801ac41f247f413215d` (2026-09-02T12:05:01+02:00).

This is the OPUS leg of a two-model council. It is a blind independent review: written before any
Codex output is read, and consolidation is the caller's job, not this leg's.

**Citation basis.** All line numbers are against `1f98ae63`. `git diff --stat 1f98ae63 --
src/booksmart/core/types.py src/booksmart/indicators/liquidity/dynamics.py
tests/test_liquidity_indicator.py` is empty, so the three files under review are byte-identical
between `1f98ae63` and the working copy and every `Read` citation below resolves against the
reviewed revision. HEAD is `cf9451a8`; the three commits since `1f98ae63` touch only `.gitignore`,
the plan, and two unrelated DE-49 council reports.

---

# Verdict: NEEDS-FIXES - blockers 1, majors 8, minors 4

**Cull: 22 raw findings -> 13 verified (1 blocker, 8 major, 4 minor), 8 refuted, 1 folded into
another.** Every refutation is written out below with the command or measurement that killed it,
because five of them are refutations of *my own* first reading and three are confirmations of the
implementer's stated reasoning.

The change is well-built. Red-first discipline is real and in git history (`aaf78e0a` touches only
`tests/test_liquidity_indicator.py`, +83/-1; the fix follows in a separate commit). The suite is
green, ruff is clean uncached, the removed defaults are genuinely safe, and four of the five test
arms are written in the resilient shape D497 asks for. The blocker is not in the mechanics. It is
that the commit connects a **rate-dependent measurement** to a **fixed-second classification
ladder**, and at production config that ladder is crossed by nothing more exotic than a quiet book.

---

## The one question section 6.4 sends to the council, answered first

> Is `_last_window_seconds` seeded to `_nominal_window_seconds` the right cold state?

**No. It should be `None`, and the summary key should carry `None` cold.** Second-best is a literal
`SignalHorizon.SESSION` with a comment. The nominal expression is the worst of the three available
options, and here is why, in the order that decides it.

1. **It is the only fabricated field in a dict that is otherwise honest about not knowing.**
   Measured on a fresh `LiquidityMarker` at production GC config, `get_summary()`
   (`dynamics.py:823-836`) returns:

   | key | cold value | honest about warm-up? |
   |---|---|---|
   | `regime` | `'UNKNOWN'` | yes |
   | `regime_confidence` | `0.0` | yes |
   | `regime_shift_ticks` | `None` | yes |
   | `regime_shift_basis` | `None` | yes |
   | `regime_since` | `None` | yes |
   | `signal_horizon` | `'SESSION'` | **no** |

   That dict is rendered field by field into the liquidity specialist's prompt by
   `_render_evolution_block` (`runtime.py:685-706`), which emits
   `<field name="signal_horizon">'SESSION'</field>` with no warm-up qualifier anywhere near it. The
   model reads five statements of ignorance and one confident label.

2. **The seed's horizon CLASS is unpinned and an unrelated config knob moves it.** The seed is
   `config.trend_shift_lookback_frames * config.frame_interval_ms / 1000.0` (`dynamics.py:141-144`).
   At GC today that is `12000 * 100 / 1000 = 1200.0` -> SESSION. Change `frame_interval_ms` to 250 -
   a plausible tuning, and one nothing in the plan forbids - and the seed becomes 3000.0 ->
   **STRUCTURAL**. A detector with zero frames would then announce the longest horizon the ladder
   has. No test catches that, because (see 3) no test sees the production cold value at all.

3. **The suite never exercises the production cold state.** The five arms run at
   `trend_shift_lookback_frames=20, frame_interval_ms=100`, so their nominal seed is `2.0` ->
   **TACTICAL**. Production's is `1200.0` -> **SESSION**. The arms therefore validate a cold class
   production never reports. Measured, both values, in the probe transcript below.

4. **`None` is already this dict's idiom for exactly this state, and it costs nothing.** Three of
   the six regime fields are `None` cold. I measured that `None` passes cleanly through both
   consumers: `_render_evolution_block` emits `'signal_horizon': None` without raising, and
   `_state_digest` (`runtime.py:636-658`) stays computable. `get_summary()` is `dict` -> `Any`, so
   no type widening is needed.

5. **The counter-argument is real and does not transfer.** `SVIState.signal_horizon`
   (`core/types.py:898`) defaults to `SignalHorizon.SESSION` with a docstring saying "Defaults to 0
   (warming up)", so "cold means SESSION" *is* a house convention. But that is a **dataclass field
   on an event**, where `None` would require widening the declared type; `get_summary()` has no such
   constraint. The convention supports the *value* SESSION, not the *expression* that computes it.

**The concrete change I would make** (`dynamics.py:139-145`, `:798`, `:832`):

```python
self._last_window_seconds: float | None = None      # :145 and :798
...
"signal_horizon": (                                  # :832
    classify_horizon(self._last_window_seconds).value
    if self._last_window_seconds is not None
    else None
),
```

`_nominal_window_seconds` then has no remaining reader and comes out with it, which also removes the
`frame_interval_ms` coupling in point 2. This makes mutation N19 die rather than survive: seeding
`0.0` instead would publish `'TACTICAL'` where the shipped code publishes `None`, and the reset arm
at `tests/test_liquidity_indicator.py:1967-1983` would then discriminate it without being rewritten,
because `warm != cold` still holds and `cold` becomes a value only one seed produces.

---

## Blocker

### B1 [blocker] `dynamics.py:730` + `:758` + `:832` - the published horizon is a function of book-update RATE, and it crosses the 1800 s boundary at ordinary GC quiet-period rates

**What the code does.** `window_seconds = round(frames[-1][5] - frames[0][5], 2)` is the wall span of
the `_regime_frames` deque, whose length is `trend_shift_lookback_frames` (12000 at production).
Frames are appended by `heatmap.on_book_update`, which throttles to at most one per
`frame_interval_ms` (`heatmap.py:201-204`) but has **no floor**: if book updates arrive slower than
10/s, frames are spaced by the arrival gap, and the span stretches. That span is then fed straight
into `classify_horizon`, whose STRUCTURAL boundary is a fixed 1800 s (`core/types.py:102-106`).

**Measured, at production GC config (`HeatmapConfig(tick_size=0.10)`, lookback 12000):**

| book updates/s | full-deque span | `classify_horizon` |
|---|---|---|
| 10.00 | 1199.9 s | SESSION |
| 8.00 | 1499.9 s | SESSION |
| 6.67 | 1799.8 s | SESSION |
| **6.00** | **1999.8 s** | **STRUCTURAL** |
| 5.00 | 2399.8 s | STRUCTURAL |
| 2.00 | 5999.5 s | STRUCTURAL |

**So the badge flips SESSION -> STRUCTURAL below roughly 6.67 book updates per second**, and nothing
about the market has to change for that to happen. GC's book update rate falls under that routinely
overnight, around the CME break, on holiday sessions and on any thin tape. The flip is
*anti-correlated with information*: the quieter the book, the more structural the payload claims the
read is.

**Two further routes to the same place, both live here.**

- **Feed lateness.** The recorded peaks are 1,440-2,791 s (`docs/market-dynamics-ledger.md`, the
  path-loss ceiling entry). A stall appends nothing; when capture resumes, the new frames sit in the
  same deque as pre-stall frames, so the span *carries the stall*. A single 2,000 s lateness event
  puts the span past 1800 with a full deque and `window_fill_pct=1.0`.
- **The BBO guard is behind the throttle.** `heatmap.py:201-208` consumes the interval budget at
  `:204` and only then returns on a bad BBO at `:207`. A stretch of `None`/crossed BBOs therefore
  burns capture slots, dropping the effective frame rate below 10/s while the caller is delivering
  plenty of updates. Pre-existing ordering; C8 is what makes it move the published horizon.

**Why this is a blocker rather than a major, given nothing branches on the field.** I verified
independently that nothing branches on it (see R6 below, and it is TRUE). But the field's only
consumers are (a) the liquidity specialist's prompt, where it is a semantic claim shown to a model
that makes trading recommendations, and (b) two persistence surfaces. A systematically false horizon
label - not a rare corner, but *every quiet period* - is a corrupted input to the live model path,
which is the bar this gate exists for. It also silently churns the specialist cache (see M6).

**`window_fill_pct` does not mitigate it.** The event does carry an honest fill
(`dynamics.py:744-748`, `sample_count / trend_shift_lookback_frames`), but the failure case has a
**full** deque: `fill_pct=1.0` at 6 updates/s is still a 2000 s span. Fill tells you about warm-up,
not about rate. And `window_fill_pct` is not in `get_summary()` at all, so the specialist - the one
consumer that matters - never sees it.

**The fix, and it keeps section 3 closed.** Section 3 decided the window is *measured*. It did not
decide that the realised span is what gets *classified*. Publish the measurement unchanged - it is
truthful and it is the point of C8 - and derive the horizon from the configured look-back, which is
**already the pattern in this very file**:

```python
# dynamics.py:124, pre-existing, on the marker path
self._marker_horizon = classify_horizon(self._comparison_window_seconds)
```

Concretely at `:758` and `:832`, classify from `self._nominal_window_seconds` while
`window_seconds=window_seconds` stays the measurement. That is a two-line change, it preserves every
one of C8's stated goals (`window_seconds` stops being "the product of two config knobs"), and it
makes the horizon stable at SESSION for GC as the ladder intends. If the operator prefers the
horizon to track the realised span, then the ladder is the wrong instrument for it and that is a
section 3 conversation, not a C8 one.

---

## Majors

### M1 [major] `dynamics.py:139-145`, `:798`, `:832` - the cold seed fabricates a horizon, and it is published far more often than once a day

The substance is in the section 6.4 answer above and is not repeated. What makes it a major rather
than a design preference is the **duration and frequency**:

- **Duration.** The first evaluation needs `min_required = trend_shift_lookback_frames // 4 = 3000`
  frames (`dynamics.py:645-647`), which at the 10 fps ceiling is **300 seconds minimum** and longer
  whenever the book is slower than 10/s - that is, longest exactly when the seed is most wrong.
- **Frequency.** `reset_session()` is not a daily event. `main.py:5915` calls
  `heatmap.reset_session()` from `reset_market_runtime_state(...)`, which fires on **feed gap and
  reconnect**, and `main.py:4508`'s `reset_daily()` reaches `_marker.reset_session()` as well. The
  soak recorded 299 reconnects in one window. Each one re-arms a 300 s+ period of fabricated
  horizon.

### M2 [major] `dynamics.py:730` - the `else 0.0` fallback asserts exactly what the seed comment three lines earlier rejects, and is unreachable

`:139-141` says, as the justification for the whole seed design:

> `0.0 is a sentinel and classify_horizon would read it as TACTICAL.`

`:730` then writes `0.0` into the same field on the `n < 2` branch, and `:731` publishes it into the
summary. Two statements in one function, twelve lines apart, taking opposite positions on whether
`0.0` is an admissible value for `_last_window_seconds`.

It is also **dead**. `n < 2` at evaluation requires `trend_shift_lookback_frames // 4 < 2`, i.e.
`lookback < 8`. Measured: production is 12000 and the smallest value used anywhere in the suite is
20. So the branch cannot be reached at any shipped or tested configuration, is covered by no test,
and encodes the negation of the invariant the commit exists to establish.

Section 6.1(h) specified `else 0.0`, so the implementer followed the spec faithfully; the defect is
in the spec. **Fix:** drop the conditional (the `n >= min_required >= 2` precondition already holds,
and an `IndexError` there would be a genuine bug worth surfacing), or make the fallback
`self._nominal_window_seconds` so the three write sites at `:145`, `:730` and `:798` agree.

### M3 [major] `dynamics.py:727-729` - the cited `:183` precedent supports the clock choice and CONTRADICTS the classification choice, and the comment claims the whole of it

The comment reads "Same monotonic clock as the marker path at :183". That is true and the clock
choice is right. But the marker path does not do what this line does. On the marker path:

- `:193` computes `window_seconds = round(now_mono - self._window_start_mono, 2)` - a monotonic
  measurement, exactly like `:730`;
- `:124` computes `self._marker_horizon = classify_horizon(self._comparison_window_seconds)` - from
  the **configured** 60 s;
- `:537` and `:566` publish `signal_horizon=self._marker_horizon` alongside
  `window_seconds=window_seconds`.

So the precedent is *measure the window, classify from the config*. The commit cites it for the half
it supports and adopts the opposite of it for the other half, in the same sentence. This is the
strongest in-repo argument for B1's fix, and it is sitting 550 lines above the line that cites it.

### M4 [major] `main.py:5915` - the reset path is not the one the arm's name implies

`test_a_session_reset_returns_the_horizon_to_its_cold_state` reads as an end-of-day concern. In
production `reset_session()` is reached from `reset_market_runtime_state(...)`, which runs on feed
gap and reconnect. Combined with M1's 300 s warm-up this is the dominant source of fabricated-horizon
minutes, not the daily close. Worth naming in the arm's docstring at minimum; it changes how the
seed choice should be weighed, which is why it sits here rather than in the minors.

### M5 [major] `tests/test_liquidity_indicator.py:1985-1991` - the replay arm pins the right behaviour under a claim that inverts in replay

The arm's docstring says "Under replay and backfill the frame timestamps advance far faster than
elapsed time", and the name asserts elapsed time is the correct basis. But the `timestamp` reaching
`on_frame` is `bbo.timestamp` (`heatmap.py:211`) - the **exchange/feed** timestamp. In a replay, the
exchange timestamps are the honest answer to "how much market time did this evaluation look at", and
the monotonic span is an artifact of how fast the replay ran.

Concretely: a replay that plays one hour of book in 30 s of wall time now publishes
`window_seconds ~= 30 -> TACTICAL` for a deque spanning an hour of market. `FEED_MODE=replay` drives
the same `heatmap.on_book_update` loop as live (`main.py:6493`, `:6504` are the only callers).
Persistence is protected - `_persist_liquidity_regime` returns early under
`runtime_flags.SEEDING_ACTIVE` (`main.py:1531`) - but `get_summary()` is **not** gated by that flag,
so a seeding or replay run still hands the specialist a horizon derived from CPU speed.

I am not asking for the clock to change: for the live path monotonic is right, and it is right for
the reason the marker path already established. The finding is that the arm's name and docstring
assert a general superiority that is false in the one mode they name, and the replay consequence is
real and unpinned. **Fix:** rename to something the code actually guarantees (e.g.
`test_the_window_measures_elapsed_capture_time_not_frame_timestamps`) and either gate `get_summary`'s
horizon under `SEEDING_ACTIVE` or record the replay behaviour as accepted in the plan.

### M6 [major] `runtime.py:636-658` - the horizon is now a live term in the specialist's on-change digest, so a rate-driven flip buys an LLM call

`_state_digest` joins `f"{field}={value!r}"` across `OWN_PAYLOAD_KEYS["liquidity"]`, which includes
`heatmap_dynamics`. **Measured:** flipping only `signal_horizon` changes the digest.

Before C8, `get_summary()["signal_horizon"]` was the constant `SignalHorizon.STRUCTURAL.value`
(`:832`, pre-change), so it contributed a fixed term and could never trigger a re-render. It is now a
live variable that changes when the book gets quiet. Every B1 flip therefore invalidates the
liquidity specialist's cache and buys a fresh model call, on a schedule set by book-update rate.

Section 11.2's trace concluded "nothing branches on this field", and that is TRUE as a statement
about branches. The digest is not a branch on the field, it is a hash *of* it, so the trace's
question does not reach it. This is a behavioural change on the live model path, in cost and in
churn, that the plan does not record.

### M7 [major] `signals/attempts.py:72-85` - a second store changes meaning mid-column, and this one is an opaque blob

`_compress_context` does `gzip.compress(json.dumps(ctx, default=str).encode("utf-8"))` over the
**whole** context. `heatmap_dynamics` is a context key, so `signal_horizon` is gzipped into
`signal_attempts` alongside the `liquidity_regimes.signal_horizon` / `.window_seconds` columns
written by `liquidity_regime_event_to_row_dict` (`core/models.py:926-939`).

Section 11.2's five-hop trace enumerates the prompt path and the `liquidity_regimes` columns; it does
not enumerate this one. It matters because of the `sample_count` precedent recorded in this repo: a
column whose meaning changes at a **deploy** rather than at a commit needs the deploy timestamp
recorded or it becomes unanalysable. Section 4 (`:878-884`) asks for exactly that, and for the
columns it is achievable with a `WHERE ts <` split. For the gzipped blob it is not queryable at all,
so the timestamp is the only thing that will ever make those rows interpretable.

**Fix:** add `signal_attempts.context.heatmap_dynamics.signal_horizon` to the section 11.2 trace and
to whatever the section 4 deploy note covers.

### M8 [major] the plan-mandated ledger entry does not exist

Section 10.5 (`:1427-1433`) states C8 adds one entry to `docs/market-dynamics-ledger.md`; section 4
(`:878-884`) requires the deploy timestamp there and in the `Dnnn` row. Measured:

- `git show --numstat 1f98ae63` touches three files, none of them the ledger.
- `git log --since=2026-09-01 -- docs/market-dynamics-ledger.md` shows no commit for this work.
- `git grep -c "regime window\|window is measured\|_last_window_seconds" -- docs/market-dynamics-ledger.md`
  returns nothing.
- `D490` does appear in `docs/work-inventory.md` (3 mentions), so the decision row exists. The ledger
  entry does not.

This is bin-1 residue against the plan's own checklist. Given B1 it is also the natural home for the
one market fact this work established and nothing else records: **the regime deque's span is a
function of book-update rate, and below about 6.67 updates/s on GC it exceeds 1800 s.** That is a
measured property of the tape, it is the finding that decides B1, and right now it exists only in
this report.

---

## Minors

### m1 [minor] `tests/test_indicator_persistence.py:170-171` - the factory now pins an impossible pair as a positive example

```python
signal_horizon=SignalHorizon.STRUCTURAL,
window_seconds=600.0,
```

`classify_horizon(600.0)` is **SESSION**. Those two values are precisely the stale defaults this
commit removed, and the commit's own comment says why (`core/types.py:763-765`: "The pair that used
to sit here read 600.0 and STRUCTURAL off a comment stale in both of its numbers"). Deleting them
from the dataclass while leaving them in the factory converts an inherited default into an *asserted
example*: the suite now contains a counterexample to the invariant the commit exists to establish,
and the next reader looking for the invariant will find it. **Fix:** `window_seconds=2400.0`, or
`signal_horizon=SignalHorizon.SESSION`.

### m2 [minor] `tests/test_liquidity_indicator.py:1850-2022` - no arm crosses the 1800 s boundary, which is the only boundary that can produce a wrong statement

All five arms operate in the 2 s to 95 s range, i.e. across the 60 s TACTICAL/SESSION boundary only.
The STRUCTURAL boundary - the one B1 shows is reachable in production by a quiet book - is exercised
by nothing. Arm 2 (`test_summary_horizon_agrees_with_the_window_it_describes`) is written in the
right resilient shape (relative assertion, names no horizon), but it can only pin agreement for the
one window its driver produces.

**Fix:** one arm driving a span past 1800 s and asserting STRUCTURAL. Its value is not the assertion:
it is that writing it forces the boundary behaviour to be a decision rather than an accident, which
is what B1 is about.

### m3 [minor] `dynamics.py:32-34`, `:224`, `:655`, `:664`, `:730` - the widened `_RegimeScalar` is read positionally in three different styles

`_RegimeScalar = tuple[float, float, float, float, float, float]` is unpacked with a trailing `, _`
in two places and indexed as `frames[-1][5]` in a third. The mixed style is the shape that breaks
silently when a seventh element is added: the unpacks raise loudly, the index keeps working and
returns the wrong field. A `NamedTuple` costs one line and removes the coupling. Weighed against §2
(no abstraction for single-use code) this is genuinely marginal, hence minor - but the `[5]` at
`:730` is the one live-path read and it is the one with no name on it.

### m4 [minor] `tests/test_liquidity_indicator.py:1948-1951` (and the four sibling arms) - the monotonic patch is process-global for its duration

**Measured:** `dynamics.time is heatmap.time` is `True`, and
`patch("booksmart.indicators.liquidity.dynamics.time.monotonic", ...)` sets the attribute on the
shared `time` **module object**, so under the patch `heatmap.time.monotonic()` returns the fake and
consumes a `side_effect` entry. Any other monotonic caller running inside the `with` block draws from
the arm's fixed list, and exhausting it surfaces as a `StopIteration` far from its cause.

It is safe today because the arms drive `on_frame` directly rather than through
`heatmap.on_book_update`, and it is an inherited pattern - `test_thin_tape_flushes_on_wall_time_with_
truthful_window_seconds` at `:436-461` does the same thing and predates this commit. So this is a
note, not a request to change the commit. If the seam is ever touched, injecting a clock is the fix.

---

## Refuted - 8 findings I formed and then killed

These are here because the cull is part of the deliverable, and because five of them are refutations
of my own first reading and three confirm the implementer's stated reasoning.

**R1. "Arm 3 re-derives `min_required` (`// 4`) from the implementation, so it is a change
detector."** REFUTED by reading the arm. `at_transition = (cfg.trend_shift_lookback_frames // 4 - 1)
* spacing_s` at `:1959` feeds only the **vacuity guard** at `:1963`
(`assert classify_horizon(at_transition) != classify_horizon(at_last_eval)`). The real assertion at
`:1965` uses `at_last_eval = (frames - 1) * spacing_s`, derived from what the test itself drove. That
is the correct shape on both D497 axes, and the guard is a genuinely good piece of work: without it
the arm goes vacuous if the ladder boundaries move.

**R2. "Removing the `LiquidityRegimeEvent` defaults will break a construction path."** REFUTED by
`git grep -n "LiquidityRegimeEvent(" -- src tests scripts frontend`: **exactly two** sites,
`dynamics.py:750` and `tests/test_indicator_persistence.py:162`, and the test factory already passes
both fields explicitly. No `dataclasses.replace`, no `**kwargs` construction, and no deserialization
path builds the dataclass - `websocket/history_api.py` builds plain dicts from rows. The implementer's
count is TRUE and the removal is safe.

**R3. "The `_inject_regime_frames` widening moves what a pre-existing test measures."** REFUTED. The
helper (`:571-613`) adds a sixth tuple element and spaces it by `frame_interval_ms / 1000.0`; it does
not change how many frames land. `test_window_halves_split_an_odd_frame_count_low` (`:1448-1469`)
still sees 19 frames from `range(9)` + `range(9, 19)`. Confirmed by the whole suite: 7429 passed.

**R4. "`pytest.approx(elapsed, abs=0.5)` is wrong, given this repo has burned twice on `approx`'s
relative default."** REFUTED - `abs=` is exactly the right call here, and it is the correction those
two burns produced. At a value of 90.0 the default `rel=1e-6` would be +/-9e-5, tighter than float
accumulation over 19 additions warrants, and on a raw monotonic value it would be uselessly loose.
This is a claim of the implementer's I checked and found TRUE.

**R5. "`frames = list(self._regime_frames)` deviates from section 6.1(h)'s `frames =
self._regime_frames`, so it is an unrequested change."** REFUTED as a defect. It is
behaviour-identical here (single-threaded, and nothing mutates the deque between the snapshot at
`:643` and the reads at `:730`) and strictly safer, because it makes the comment's claim - "`frames`
is the snapshot this evaluation ran on" - true by construction rather than by inspection. This is a
deviation from the spec that improves on it.

**R6. "Section 11.2's claim that nothing branches on this field is wrong."** REFUTED - the claim is
TRUE, verified independently rather than by reading the plan. I traced `signal_horizon` from
`dynamics.get_summary()` -> `heatmap.get_dynamics_summary()` (`:520`) -> `get_heatmap_summary()
["dynamics"]` (`:696-713`) -> `context["heatmap_dynamics"]` -> the specialist runtime. No `if`, no
comparison, no threshold reads it anywhere. `prompt_builder`'s `heatmap_dynamics` section
(`:1540-1558`) reads only `active_stacking`, `active_pulling`, `resting_depth_ratio` and
`near_resting_depth_ratio`, and its `_window_token` applies to entries inside those lists, not to the
top-level field. It reaches the model as text, and the stores as data. That is all.

**R7. "The event leaves `window_fill_pct` at its 1.0 default, so a partly-warm deque claims a full
window."** REFUTED - it is computed honestly at `:744-748` as
`min(1.0, sample_count / trend_shift_lookback_frames)`. Note this does not rescue B1, whose failure
case has a full deque.

**R8. "This changes the COB regime badge the frontend renders."** REFUTED - `signal_horizon` is not
in `serialize_cob_snapshot` (measured: the string does not appear in its source), and
`get_heatmap_summary`'s separate four-field `"regime"` block does not carry it either. The field
never reaches the wire. Folded into the open questions below, because it raises a different question
about what the plan's chip is meant to show.

**Folded rather than counted:** "the reset arm is vacuous". It is not - the `warm != cold` guard at
`:1979` does discriminate at the driver config (measured: warm SESSION, cold TACTICAL). The real
point is that it pins nothing about *which* cold value, which is M1 and is the council's question, so
it is stated there.

---

## The implementer's claims I checked and found TRUE

Stated separately because the task asks for it, and because a confirmed premise is worth as much as a
refuted one.

| claim | where | verdict |
|---|---|---|
| Nothing branches on `signal_horizon` | plan section 11.2 | TRUE - traced independently, R6 |
| Exactly two `LiquidityRegimeEvent` construction sites, so the defaults can go | commit message | TRUE - R2 |
| `abs=0.5` is the right tolerance | arm 1 | TRUE - R4 |
| `frames = list(...)` is behaviour-identical to the spec's version | commit message | TRUE, and better - R5 |
| The `_inject_regime_frames` widening preserves frame counts | commit message | TRUE - R3 |
| Mutation N19 survives by design; the reset arm pins reachability, not the value | arm 4 docstring | TRUE - emulated the mutant and both variants pass |
| The monotonic clock matches the marker path at `:183` | `:728` | TRUE for the clock; the same precedent contradicts the classification - M3 |
| Red-first discipline | `aaf78e0a` | TRUE - test-only commit, +83/-1, red state is in git history |

---

## Open questions

1. **Does the plan's regime chip need the horizon at all?** R8 shows the field never reaches the
   wire, and `get_heatmap_summary`'s `"regime"` block does not carry it. If the chip is meant to show
   a horizon, C8 does not deliver it to the UI and some later item must; if it is not, then the
   field's only audience is the LLM and the two stores, which sharpens B1 rather than softening it. I
   could not settle this from the plan text.
2. **What is GC's actual overnight book-update rate?** B1's threshold (about 6.67/s) is computed
   exactly from config and the ladder. How much time production spends below it is a query against
   the tape I did not run, and it sizes B1 between "occasionally wrong overnight" and "wrong most of
   the session". `public.trades` has known RTH holes, so the honest instrument is a frame-arrival
   probe rather than a trade count.
3. **Is the replay consequence in M5 accepted or unnoticed?** `get_summary()` is not gated by
   `SEEDING_ACTIVE` while persistence is. Whether a replay-derived horizon reaching the specialist is
   intended is a plan question I could not answer from section 6.

---

## What I verified

| gate | command | result |
|---|---|---|
| Full suite | `PYTHONPATH=src python -m pytest tests -q` | **7429 passed, 2 skipped, 25 deselected, 221.99s, exit 0** |
| Lint | `python -m ruff check --no-cache src scripts tests` | **All checks passed!** |
| Citation basis | `git diff --stat 1f98ae63 -- <the three files>` | empty; working copy == reviewed revision |
| Commit shape | `git show --numstat 1f98ae63` / `aaf78e0a` | fix touches 3 files; red predecessor touches only the test file (+83/-1) |
| Construction sites | `git grep -n "LiquidityRegimeEvent(" -- src tests scripts frontend` | exactly 2 |
| Ledger entry | `git log --since=2026-09-01 -- docs/market-dynamics-ledger.md`, plus a content grep | absent |
| Decision row | `git grep -c "D490" -- docs/work-inventory.md` | 3 mentions, row exists |
| Toolset preflight | Bash writes `probe-gate-c8-7f3a`, PowerShell reads it back | FOUND - Bash genuinely executes |

**Empirical probes** (read-only, run from a scratchpad outside the repo, importing `src` on
`PYTHONPATH`; no repo file was modified and no mutant was applied to the tree - mutants were emulated
on constructed instances):

- Production cold `get_summary()`: `regime='UNKNOWN'`, `regime_confidence=0.0`,
  `regime_shift_ticks=None`, `regime_shift_basis=None`, `regime_since=None`,
  **`signal_horizon='SESSION'`**, `_last_window_seconds=1200.0`.
- Production config: lookback 12000, interval 100 ms, check every 5.0 s, `min_required` 3000, first
  evaluation at 300 s minimum.
- Test-config nominal seed: 2.0 -> **TACTICAL**. Production nominal seed: 1200.0 -> **SESSION**. The
  suite never sees the production cold class.
- `classify_horizon`: 1800.0 -> SESSION; STRUCTURAL only strictly above 1800.
- Full-deque span versus book-update rate: the table in B1.
- Warm-up ramp at a small config: `_last_window_seconds` holds the nominal seed until
  `n == min_required`, then jumps to the partial-window measurement and grows. Truthful throughout -
  this is the design working, and I record it as correct.
- N19 emulated (`_nominal_window_seconds = _last_window_seconds = 0.0`): the reset arm passes for
  both the shipped seed and the mutant. Survival confirmed, and confirmed to be the arm's stated
  intent rather than an oversight.
- `n < 2` at evaluation requires `trend_shift_lookback_frames < 8`; smallest in use anywhere is 20.
- `dynamics.time is heatmap.time` -> `True`; under the arms' patch, `heatmap.time.monotonic()`
  consumes a `side_effect` value.
- `_state_digest` changes on a `signal_horizon` flip alone -> `True`. `signal_horizon=None` renders
  as `'signal_horizon': None` and leaves the digest computable.
- `'signal_horizon' in inspect.getsource(serialize_cob_snapshot)` -> `False`.

**What I could not check.** The production book-update-rate distribution (open question 2) - that
needs a query against the live tape, and I had no reason to touch production for a review. Whether
`docs/cob-regime-c8-council-codex.md` agrees with any of this: I have not read it and must not,
because this leg is blind by construction.
