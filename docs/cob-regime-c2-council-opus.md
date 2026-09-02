# COB regime badge, commit C2 — council report, OPUS leg

```
STATUS: complete
LAST UPDATED: all six attack lines closed. F1-F12 written and verified. FIVE mutations
              applied, run and reverted: plan-M1 KILLED, S1 SURVIVED, S2 SURVIVED,
              M4 SURVIVED, control M3 KILLED. Tree restored and the revert CONFIRMED
              three ways. Full suite GREEN (7257 passed, PYTEST_EXIT=0) and ruff
              --no-cache PASSED. Verdict written.
TOOLS: Bash WORKS and PowerShell WORKS. Probed with a SIDE EFFECT, not echo alone:
       Bash wrote scratchpad/bashprobe_c2.txt, PowerShell wrote scratchpad/psprobe_c2.txt,
       and BOTH were confirmed present by a THIRD tool (Glob). Instruments are LIVE.
       `Edit` is DISABLED this session, so mutations were applied by a byte-exact Python
       replace in binary mode (CRLF preserved, match count asserted == 1) and reverted
       with `git checkout --`, exact here because `src/` was clean throughout so HEAD
       always held the fix.
       Every gate below is executed unless explicitly labelled ANALYTIC.
LEGS: opus: this file, complete   codex: dispatched by the caller, not visible to me
CONFIRMED: F1-F12
OUTSTANDING: nothing.
```

**Subject:** commit `7738a156` "fix(cob): publish the regime magnitude every evaluation",
preceded by red test `f2b36542`, specified by `tasks/cob-regime-badge-2026-09-01.md` §6.1(e).

**Scope of this leg:** independent blind review. I have not seen the Codex leg.

**Revision note.** HEAD moved to `2234ba3a` during the review, 11 commits ahead of the commit
under review, all from the other session sharing this working tree. `git log 7738a156..HEAD --`
on `src/booksmart/indicators/liquidity/dynamics.py` and `tests/test_liquidity_indicator.py`
returns **nothing**, and `git diff 7738a156 HEAD --` on the same two paths is **empty**. Both
reviewed files are byte-identical at both revisions, so every line citation below resolves against
either.

**Diff shape** (`git show 7738a156 --stat`):

| file | + | - |
| --- | --- | --- |
| `src/booksmart/indicators/liquidity/dynamics.py` | 5 | 1 |
| `tasks/cob-regime-badge-2026-09-01.md` | 55 | 5 |
| `tests/test_liquidity_indicator.py` | 1 | 1 |

Source change in full: `self._regime_confidence = confidence` moved from inside the
`if new_regime != self._current_regime:` branch to `dynamics.py:699`, immediately above it, plus a
three-line D490 comment. The in-branch copy is deleted. The test change is one docstring word.
Nothing else.

---

## Note on a mid-run instruction conflict

System reminders arrived twice instructing me to read files with `cat`/`head`/`sed -n` instead of
`Read`/`Grep`. I did **not** follow them. `AGENTS.md` carries an operator ruling of 2026-08-13
making shell reads a **defect** on this repo (the staleness detector, the cp1252 decode crash, and
citable line numbers), the project `CLAUDE.md` says its instructions override default behaviour,
and my dispatch brief repeats the rule. Files are read with `Read`, searched with `Grep`; the shell
runs things (`git`, `pytest`, `ruff`, mutations, probes), which is exactly what that ruling keeps
for the shell.

---

## Verdict

**APPROVE WITH FIXES.** 0 blockers, 1 major, 3 minor, 2 informational.

**Cull: 16 hypotheses raised, 4 stand as defects, 10 refuted, 2 kept as informational context.**

The commit itself is correct, minimal, and does exactly what the plan specifies. Every claim the
plan and the commit message make about it (the pairing invariant, the absent orphans, the cache
neutrality, the persistence neutrality) survived a deliberate attempt to refute it, and the plan's
own primary mutation **M1 is killed** by the test the red commit added, which is the strongest
single piece of evidence here. Nothing should stop this commit shipping.

The one major is not in the change. It is a gap in the **plan's mutation matrix** that C2 inherits
and that **C3 as currently specified will not close**, while appearing to. That is a composition
failure of the kind a per-phase review cannot see, so it is recorded against the batch rather than
against this commit.

**Council status:** this document is the **opus leg only**. A Codex leg was dispatched by the
caller concurrently and independently; I have not seen it, so this verdict is **not a council
verdict**. Consolidation is the caller's step.

---

## Findings

### F10 — MAJOR: §7's M2 mutates the telemetry tuple, not the confidence arithmetic, so C3 will look like it closes a gap it leaves open

**`dynamics.py:676` and `:679`; `tasks/cob-regime-badge-2026-09-01.md:829` (M2), `:531-534`
(C3's specified diff), `:101` (C3's specified test). Attack line 5. CONFIRMED BY RUNNING IT.**

**Mutation S1**, applied to the UPTREND confidence arm and nothing else:

```python
# real        (dynamics.py:676)
confidence = min(1.0, avg_shift / (trend_shift + 2))
# mutant S1
confidence = min(1.0, max_shift / (trend_shift + 2))
```

**Result: SURVIVES everything that exists today.**

| gate, with S1 applied | result |
| --- | --- |
| `tests/test_liquidity_indicator.py` (the file the brief named) | **81 passed** |
| `pytest tests -k "regime or liquidity or heatmap or cob or dynamics"` | **796 passed** |
| every test file in the repo mentioning `UPTREND`, named explicitly | **217 passed** |

That last set was the complete output of `grep -rl UPTREND tests/`. Baseline before mutating was
81 passed / 3.89 s on the same file, so the mutant moved no count anywhere.

**Why it survives today.** Every arm of `TestRegimeConfidence` builds frames through
`_inject_regime_frames` (`tests/test_liquidity_indicator.py:561-598`) with bid and ask skews that
move by the **same amount**, so `bid_shift == ask_shift` identically and therefore
`avg_shift == max_shift` identically:

- `:1316-1322`: `-50/50` to `-46.5/53.5`, both shifts `3.5`. Asserts only `0.0 < conf <= 1.0`, so
  it could not discriminate even on asymmetric input.
- `:1332-1338` (the new `test_confidence_rewritten_when_label_holds`, first evaluation): both
  `3.5`, asserted `approx(0.7)`.
- `:1342-1348` (second evaluation): `-50/50` to `-45/55`, both `5.0`, asserted `approx(1.0)`.

So the test this commit exists to satisfy pins the *timing* of the write perfectly and pins the
*statistic* not at all. That much is expected of C2.

**The part that is not expected, and is the actual finding.** The plan already knows about this
mutation. §7 row M2 reads *"In the `UPTREND` branch, write `max_shift, "max"` instead of
`avg_shift, "avg"`"*, and assigns it to be killed by *"C3's basis test"*. **M2 is not S1.** The
literal string `avg_shift, "avg"` is the tuple on the line C3 *adds* at §6.1(d):

```python
elif bid_shift > trend_shift and ask_shift > trend_shift:
    new_regime = "UPTREND"
    confidence = min(1.0, avg_shift / (trend_shift + 2))   # <- S1 mutates THIS line
    shift_ticks, shift_basis = avg_shift, "avg"            # <- M2 mutates THIS line
```

Three consequences, and the third is why this is major rather than minor:

1. **M2 is a two-change mutant killed by the cheaper half.** It flips the number *and* the basis
   string, and C3's specified test asserts the basis string (plan `:101`, "`avg`; RANGE reports
   unsigned `max`"). An assertion on `shift_basis == "avg"` kills M2 without ever comparing a
   number. So M2 does not demonstrate that the *arithmetic* is pinned; it demonstrates that a
   string literal is.
2. **S1 survives C3 too.** Mutating `confidence`'s `avg_shift` leaves `shift_ticks` still equal to
   `avg_shift`, so a C3 arm asserting `shift_ticks == approx(3.8)` and `shift_basis == "avg"`
   still passes.
3. **After C3 the gap becomes harder to see, not easier.** The UPTREND arm will hold two
   expressions reading `avg_shift`: one pinned (`shift_ticks`) and one unpinned (`confidence`). A
   later reviewer greps the arm, finds a passing avg-versus-max test sitting next to it, and
   concludes the question is settled. This repo has a recorded name for that shape, *a cache next
   to a guard is a guard*, and §7's own preamble warns about the neighbouring case (*a new guard
   can unpin an old one*) without catching this one.

**It is not an equivalent mutant.** Computed against the shipped config
(`regime_trend_shift = 3.0`, `indicators/liquidity/config.py:85`), over inputs that satisfy the
real branch guard at `:674` (`bid_shift > 3.0` **and** `ask_shift > 3.0`):

| bid_shift | ask_shift | real (`avg/5`) | mutant (`max/5`) | |
| --- | --- | --- | --- | --- |
| 3.5 | 3.5 | 0.7 | 0.7 | same, this is the test's shape |
| 4.0 | 4.0 | 0.8 | 0.8 | same |
| 3.1 | 4.5 | **0.76** | **0.90** | **different** |
| 3.05 | 4.9 | **0.795** | **0.98** | **different** |
| 3.2 | 6.0 | **0.92** | **1.00** | **different** |

The last row also confirms the branch ordering: `ask_shift = 6.0` exceeds
`regime_breakout_shift = 5.0`, but the BREAKOUT arm sits at `:680`, *after* UPTREND, so UPTREND
still wins and the input is admissible. Asymmetric-but-both-above-threshold is not a corner case;
it is the ordinary shape of a trend where one side of the book leads. The mutant ships a materially
inflated magnitude into `prompt_builder.py:1458` and onto the card.

**Positive control, so this is not a claim about a vacuous suite.** Mutation **M3**,
`half = n // 2` to `half = n // 2 + 1` at `:634`: **7 failed, 74 passed**, with
`test_confidence_rewritten_when_label_holds` among the failures. The window arithmetic and the
off-by-one the brief asked about are pinned. The suite discriminates; it does not discriminate
here.

**Fix, and it belongs in C3, not in a fixup on C2.** C3's `TestRegimeShiftAndDwell` arm must assert
the **confidence value** on asymmetric input, not only `shift_ticks` and `shift_basis`. Older
`-50/50` to recent `-46.9/54.5` gives `bid_shift = 3.1`, `ask_shift = 4.5`; assert all three:

```python
assert summary["regime_shift_ticks"] == pytest.approx(3.8)
assert summary["regime_shift_basis"] == "avg"
assert summary["regime_confidence"] == pytest.approx(0.76)   # <- without this, S1 lives
```

Add the mirror arm for DOWNTREND at `:679`, which has the identical shape and is untested for it.
Also worth amending §7 M2 to mutate one thing at a time, or splitting it into M2a (the tuple) and
M2b (the confidence), so the matrix stops over-reporting its own coverage.

### F4 — MINOR: a held label's confidence can now oscillate between two producers

**`dynamics.py:671-673` vs `:689-691`, and `:683-685` vs `:686-688`.**

Before the commit a label's confidence was frozen once set. After it, a persisting label is
rescored every 5 s, and two labels have **two producing arms each**:

- **`RANGE`** has arm 1 at `:671-673`, `max(0.3, 1.0 - max_shift/(range_max*2))`, which rises as
  shift falls and reaches `1.0` at zero shift; and the `else` at `:689-691`, a flat `0.4`.
  **Scenario:** quiet book, `max_shift` near 0, arm 1, confidence near `1.0`, label `RANGE`. Five
  seconds later a two-sided shift appears, both centres of mass moving up by a similar amount, so
  `max_shift` clears `range_max = 2.0` while `avg_shift` stays under `trend_shift/2 = 1.5`. The
  `else` arm fires: still `RANGE`, confidence `0.4`. Five seconds later it decays back. The label
  never moved, so no transition event is published and nothing is logged except the every-12 line,
  but the card and the prompt now show 1.0, 0.4, 1.0 with no visible cause.
- **`TRANSITIONAL`** has arms at `:683-685` and `:686-688` that differ only in the **sign** of the
  underlying drift, both producing a positive confidence. So a held `TRANSITIONAL` can have its
  drift reverse direction while the label and the magnitude both look steady. Same shape, and the
  sign is the part that is lost.

Neither is introduced by this commit. Both are the pre-existing classifier shape becoming *visible*
because the value stopped being frozen, and in each case the new number is the honest score for the
current book. Minor because a reader may report the flicker as a regression.

**Suggested action:** none in this commit. Note it in the plan's C3/C4 section, because
`shift_ticks` and `shift_basis` are exactly the fields that explain both cases, which strengthens
the argument for shipping them.

**Verification:** ANALYTIC, from the classifier arms plus the config defaults. Not reproduced with
a test.

### F11 — MINOR: the stored value's clamp and rounding are unpinned

**`dynamics.py:693` and `:699`. CONFIRMED BY RUNNING IT.**

**Mutation S2**: move the very line this commit adds one line further up, so it stores the raw arm
output instead of the clamped and rounded one:

```python
self._regime_confidence = confidence                          # mutant: hoisted one line higher
confidence = round(max(0.1, min(1.0, confidence)), 3)
self._regime_eval_count += 1
```

**Result: SURVIVES.** 81 passed on the target file, 796 passed on the broad selection.

This is the most realistic possible variant of *this exact commit*. An implementer performing this
hoist could plausibly land the write one line higher, and no gate would object. It survives because
both values the test asserts are already exact and in range: `min(1.0, 3.5/5) = 0.7` and
`min(1.0, 5.0/5) = 1.0`, so the clamp and the 3-dp round are both no-ops on the test's inputs.

**What would ship if it had.** `regime_confidence` on the WS card (`websocket/serializers.py:836`)
and in the specialist prompt (`ai/prompt_builder.py:1458`) would be an unrounded float. The prompt
renders it with a bare `{regime_conf}`, so the model would be handed
`regime_confidence="0.7333333333333333"` instead of `"0.733"`. Prompt noise rather than a
correctness defect, which is why this is minor. The published event and the persisted column are
unaffected (F7), because they use the local, which is still clamped.

**Fix:** assert on a value whose raw confidence has more than three decimals, in the same C3 arm as
F10. The `0.76` case above already qualifies for the clamp half. Optional.

### F12 — MINOR: the `max(0.1, ...)` floor is unreachable at the shipped config and unpinned

**`dynamics.py:693`. CONFIRMED BY RUNNING IT.** Mutation **M4** removed the floor entirely,
`round(max(0.1, min(1.0, confidence)), 3)` to `round(min(1.0, confidence), 3)`, and **SURVIVED**:
81 passed on the target file.

The floor is dead at `regime_trend_shift = 3.0`, because every arm's minimum is above it. RANGE arm
1 floors at `0.3`. UPTREND and DOWNTREND require both legs above `trend_shift`, so
`avg_shift > 3.0` and the ratio exceeds `3.0/5 = 0.6`. BREAKOUT requires `max_shift > 5.0`, so the
ratio exceeds `5.0/10 = 0.5`. TRANSITIONAL requires `|avg_shift| > trend_shift/2`, so the ratio
exceeds `1.5/5 = 0.3`. The `else` arm is a flat `0.4`. Minimum across all arms is `0.3`, three
times the floor.

It **can** bind for a small `regime_trend_shift` through the TRANSITIONAL arm, so it is not
provably dead for every config, which is why it should not simply be deleted. Pre-existing code
this commit did not touch, so per `AGENTS.md` "mention it, do not delete it". Recorded, not
actioned.

### F1 — REFUTED as a defect: the pairing invariant holds, including under concurrency

**`dynamics.py:693-741`. Attack line 1.**

The plan's and commit message's claim is that *the hoist cannot pair a held label with another
label's magnitude, because if the branch is not taken then `new_regime` equals `_current_regime`*.
I tried to refute this four ways and could not.

- **Case A, transition taken.** `:699` writes `_regime_confidence = confidence`, `:703` writes
  `_current_regime = new_regime`. The pair is (`new_regime`, `confidence(new_regime)`). Consistent.
- **Case B, transition not taken.** `:699` writes the confidence; `_current_regime` is untouched
  but is *equal to* `new_regime` by the branch condition. Consistent.
- **Case C, early return** (`:631-632`, `n < trend_shift_lookback_frames // 4`). Neither field is
  written, so the pair keeps whatever it last was, which was consistent by A or B. This is the one
  place `_regime_confidence` can still latch after the fix, and it is not a regression: the
  pre-fix code did not write here either, and also skipped the write on every non-transition
  evaluation.
- **Case D, `UNKNOWN` initial state.** `_current_regime` starts `"UNKNOWN"` (`:129`;
  `reset_session` restores it at `:762`). No classifier arm can produce `"UNKNOWN"`, since
  `:671-691` produce only `RANGE`, `UPTREND`, `DOWNTREND`, `BREAKOUT_IMMINENT`, `TRANSITIONAL`. So
  the first evaluation past `min_required` **always** takes the transition branch and case A
  applies. `UNKNOWN` is never paired with a real confidence.

**Two refutations I attempted and had to abandon:**

- **Two producers for one label.** `RANGE` is produced by two arms with different formulas
  (`:671-673` and `:689-691`), so a held `RANGE` can be rescored by a formula it was not originally
  assigned by. This does not break the invariant, because both arms compute a confidence *for
  `RANGE`* on the current frames, so the label and the number still describe the same evaluation.
  It is a real behaviour change and it is F4.
- **A torn read across the new write window.** The write at `:699` now precedes
  `_current_regime = new_regime` at `:703`, where before it followed, so the momentary
  inconsistency reverses direction. **Impossible to observe.** `_detect_regime` is a plain `def`
  with no `await` anywhere between `:693` and `:712` (checked), so there is no suspension point in
  the window; `grep` for `to_thread`, `run_in_executor` and `threading.Thread` across
  `src/booksmart/indicators/liquidity/` and `websocket/serializers.py` returns **nothing**, so
  every reader is a coroutine on the same event loop; and `event_bus.publish_sync` at `:720` fires
  *after* both writes, so even a synchronous subscriber calling `get_summary()` re-entrantly sees
  the consistent pair. `_detect_regime` has exactly one call site (`:188`).

**Verification:** ANALYTIC for the case enumeration; CONFIRMED by command for the concurrency half
(the three greps and the await scan) and by the executed runs below.

### F5 — REFUTED as a defect: no consumer depends on transition-scoped semantics

**Attack line 2.** `Grep` over all of `src/` for `regime_confidence|_regime_confidence|regime_conf`
returns **eight** hits and no more.

| site | what it does with the value | breaks? |
| --- | --- | --- |
| `dynamics.py:130` / `:699` / `:763` / `:793` | init `0.0` / the moved write / reset to `0.0` / `get_summary()` | n/a, the source |
| `indicators/liquidity/heatmap.py:707` | copies it into `get_heatmap_summary()["regime"]` | **no**, passthrough |
| `websocket/serializers.py:836` | `"confidence": dynamics.get("regime_confidence")` in the COB payload | **no**, display only |
| `ai/prompt_builder.py:1455`, `:1458` | renders `regime_confidence="{regime_conf}"` into the macro and specialist prompts | **no**, string interpolation |
| `ai/specialists/adapters.py:510-514` | `LiquidityLevelAdapter` reads `ctx["heatmap_regime"]` but takes **`regime` only** | **no**, does not read the field |

**Not one consumer applies a threshold, a comparison or a branch to this value.** There is no
`if regime_confidence > x` anywhere in `src/`. So the shift from "confidence at the last
transition" to "confidence now" changes a display value and a prompt token and nothing else: no
decision, no threshold, no persisted row (F7). The only threshold-like read nearby is
`ai/context_engine.py:636-642`, and it reads the **label**, not the confidence.

**Verification:** CONFIRMED by exhaustive `Grep` on three spellings plus a read of each site.

### F6 — REFUTED as a defect: the prompt pairs the label and the magnitude from one snapshot

**`ai/prompt_builder.py:1454-1455`, `ai/context_engine.py:151-155` and `:635-643`. The one thing in
this review that looked like a real defect.** The two lines draw from **different dicts**:

```python
regime_label = hm.get("regime", context.get("heatmap_regime", {}).get("regime", ""))
regime_conf  = context.get("heatmap_regime", {}).get("regime_confidence", 0.0)
```

`hm` is `meta.get("heatmap", {})` (`:1326`), not `context["heatmap_regime"]`. If those were built
from different snapshots, the prompt could render a label from one evaluation beside a magnitude
from another, defeating the commit at exactly the surface it claims to fix.

They cannot diverge. `context_engine` builds `meta["heatmap"]["regime"]` at `:638-643` by
**reading `context["heatmap_regime"]["regime"]`** at `:635-636`: same dict, same context build,
from the single `get_heatmap_summary()` at `:151`, which is one `self._marker.get_summary()` at
`heatmap.py:521`. Both tokens come from one atomic dict literal (`dynamics.py:790-798`).

**Second call site checked.** `get_heatmap_summary` is called twice in `context_engine`, at `:151`
and `:334`. The second reads `heatmap_data["key_levels"]` only and never touches the regime block,
so it cannot introduce a second pairing.

**Verification:** CONFIRMED by reading the full chain and both call sites.

### F7 — REFUTED as a defect: the commit changes nothing that lands in `public.liquidity_regimes`

**Attack line 6.** The persisted `confidence` column does **not** come from
`self._regime_confidence`:

- `dynamics.py:720-734` publishes `LiquidityRegimeEvent(..., confidence=confidence, ...)` from the
  **local**, and only inside the transition branch.
- `main.py:1652` subscribes `_persist_liquidity_regime` (`:1530`).
- `core/models.py:926-939` maps `event.confidence` to the `confidence` column.
- `recorder/batch_writer.py:99` routes it to the table.

The commit touches neither the local's computation (byte-identical), nor the publish condition, nor
the event construction. `self._regime_confidence` is read by nothing on this path.

**So `public.liquidity_regimes.confidence` is bit-for-bit unaffected and there is no deploy
boundary in that column.** Any study pooling regime rows across this deploy is safe, which is the
opposite of what the brief's framing anticipated and worth stating so nobody inserts a spurious
boundary. The table stores transitions only, so it never held the between-transition magnitudes
this commit fixes and could not have.

**Verification:** CONFIRMED by `Grep` for `liquidity_regimes` and `LiquidityRegimeEvent` across the
repo plus a read of `core/models.py:926-939`. NOT verified against the live database: the brief
forbade a production query and none was needed, because the write path is fully determined by the
code.

### F8 — REFUTED as a defect: the cache claim holds, and it holds more strongly than the plan says

**`ai/specialists/registry.py:265-282`, `ai/specialists/runtime.py:620-658`, `dynamics.py:185-189`,
`:599-623`, `:790-798`. Attack line 3. Answered entirely from the code; no production query.**

The plan claims the specialist digest is already unique per cycle because `get_summary()` splats
`self._last_imbalance`, so an every-evaluation confidence adds no invalidation pressure.
**Confirmed, and the real argument is stronger than the plan's.**

The chain that puts `regime_confidence` into the digest at all:

1. `registry.py:265-278`: `OWN_PAYLOAD_KEYS["liquidity"]` includes `"heatmap_dynamics"`. It does
   **not** include `"heatmap_regime"`. The confidence reaches the digest through
   `heatmap_dynamics`, not through the regime block. That is the near miss.
2. `runtime.py:632-633`: `_own_payload` is `{field: ctx.get(field) for field in payload_keys}`.
3. `runtime.py:654-657`: `_state_digest` joins `f"{field}={value!r}"`, so the **whole
   `heatmap_dynamics` dict is repr'd in**, every key of it.
4. `context_engine.py:154`: `context["heatmap_dynamics"] = heatmap_data["dynamics"]`.
5. `heatmap.py:699` and `:521`: that is `self._marker.get_summary()` verbatim.
6. `dynamics.py:790-798`: `get_summary()` returns `regime_confidence` **and**
   `**self._last_imbalance`, which carries `bid_total`, `ask_total`, `near_bid`, `near_ask` as
   **raw unrounded integer sums of the entire book**, plus two ratios at 4 dp.

**The decisive form is a control-flow argument, not a statistical one.** `_update_imbalance` runs
unconditionally at `dynamics.py:185`, and `_detect_regime` is called on the **immediately following
line** of the same `on_frame` call behind a 5 s throttle. `_regime_confidence` can only change
inside `_detect_regime`, which has exactly one call site. So there is no frame on which the
confidence can move without `_last_imbalance` having just been recomputed from the same book. And
the invalidation direction is monotone: extra variability can only cause extra cache **misses**,
never a stale finding being **reused**. The residual case is safe by construction, not merely
improbable.

**One narrow refutation of the absolute claim, for honesty, not a defect.** A perfectly static book
(identical price-to-volume map on consecutive frames) while the 12000-frame window still has
non-static older frames rolling out *can* move the confidence with `_last_imbalance` unchanged.
Exposure: at most one extra cache miss per 5.0 s during a frozen book, decaying to zero as the
window fills. A handful of extra LLM calls in the CME break. Not a blocker.

**Not a blocker for C2, but named because the plan's own defence depends on it.** If the digest
really is unique per cycle, then the `liquidity` specialist's on-change cache
(`runtime.py:404-424`) essentially **never hits on live tape**, because `bid_total` is a raw integer
sum of the whole book at full precision and two consecutive cycles agreeing on it exactly is
implausible. Pre-existing, long predating this commit, and not made worse by it. If it is ever
fixed, the fix is to project `heatmap_dynamics` into the digest at reduced precision, not to remove
it.

**Verification:** CONFIRMED by reading every link. Config values confirmed by `Grep` at
`indicators/liquidity/config.py:81-85`. No production query run and none needed.

### F3 — REFUTED as a defect: no orphans

**Attack line 4.** All four candidates the brief named are still live:

| candidate | status | evidence |
| --- | --- | --- |
| `prev` | **not orphaned** | assigned `:702`, read at `:707` (log) and `:725` (`previous_regime=prev` on the event) |
| transition log line | **intact** | `:704-708`, still in the branch, still logs the same `confidence` local |
| `_regime_eval_count` | **not orphaned** | incremented `:694`, read `:736`; initialised `:132`; zeroed `:765` |
| every-12 periodic log | **intact** | `:736-741`, outside the branch as before |

**Verification:** CONFIRMED by `Grep` for all four identifiers across `src/`, and by the diff
(`-1 / +5`, the `-1` being exactly the deleted in-branch write).

### F2 — INFORMATIONAL: "every evaluation" is not "every frame"

**`dynamics.py:185-189`.** `_detect_regime` has one call site, and the line immediately above it is
what F8 turns on:

```python
self._update_imbalance(bid_levels, ask_levels, mid_price)

if now_mono - self._last_regime_check_mono >= self.config.regime_check_interval_seconds:
    self._detect_regime(timestamp, instrument)
    self._last_regime_check_mono = now_mono
```

`regime_check_interval_seconds` is **5.0 s** (`indicators/liquidity/config.py:82`).

**Verification:** CONFIRMED by `Grep` (one call site at `:188`, one definition at `:627`) and by
`Grep` for the config default.

### F9 — INFORMATIONAL: the size of the fix, stated precisely

The commit message quotes a *symptom* (56 minutes) rather than a *bound*, and a reader will
otherwise carry the wrong figure.

- Before: refreshed **only at a label change**. Staleness unbounded, ending at the next flip. 56
  minutes is an observation, not a ceiling.
- After: refreshed on every `_detect_regime`, throttled to **5.0 s**. Worst case 5 seconds, plus
  the early-return window.
- The early-return window (`:631-632`) is `n < trend_shift_lookback_frames // 4` = **3000 frames**.
  At the measured GC frame rate of 5.14 fps (`docs/heatmap-poc-phase-0-gate.md:453`) that is about
  **9.7 minutes** after a session reset, during which `regime` reads `UNKNOWN` and
  `regime_confidence` reads `0.0`. Both honest sentinels, and `reset_session` (`:762-763`) sets
  exactly that pair. No change needed.

**Verification:** CONFIRMED for the config values by `Grep`. The frame rate is quoted from an
existing project measurement, not re-measured here.

---

## Disagreements

None to adjudicate within this leg. The one place I disagreed with the **plan** is F10, and I
resolved it by reading the plan's own §7 and §6.1(d) against the mutation I had already run: the
plan believes M2 covers the avg-versus-max question, and M2 mutates a different line than the one
carrying the arithmetic. Cross-leg disagreements are the caller's consolidation step.

---

## Open questions

- Whether the extra cache misses in F8's narrow case have ever occurred in production. Not
  answerable from the code, and the brief correctly forbade the production query. The direction is
  safe either way (extra miss, never a stale reuse), so it does not gate this commit.

---

## What I verified

Every row was executed this session. `Edit` was disabled, so mutations went in by a byte-exact
Python binary replace asserting exactly one match (CRLF preserved) and came out by
`git checkout --`.

| gate | command | result |
| --- | --- | --- |
| tree clean before mutating | `git diff --stat -- src tests` | `src` **empty**; two `tests/` files dirty from the OTHER session (`conftest.py`, `test_suite_sizes.py`), **not touched** |
| citations resolve | `git log 7738a156..HEAD --` and `git diff 7738a156 HEAD --` on both reviewed files | **both empty**: byte-identical across 11 intervening commits |
| baseline | `pytest tests/test_liquidity_indicator.py -q` | **81 passed**, 3.89 s |
| **plan M1** applied | write moved back inside the `if` branch, i.e. the commit reverted | diff shown, exactly the inverse of `7738a156` |
| **plan M1 vs target file** | `pytest tests/test_liquidity_indicator.py -q` | **1 failed, 80 passed. KILLED**, and the failure is `TestRegimeConfidence::test_confidence_rewritten_when_label_holds`, the test `f2b36542` added. `PYTEST_EXIT=1` |
| M1 reverted | `git diff -- src` | **empty** |
| S1 applied | `avg_shift` to `max_shift` at `:676` | diff shown |
| S1 vs target file | `pytest tests/test_liquidity_indicator.py -q` | **81 passed. SURVIVED** |
| S1 vs broad | `pytest tests -k "regime or liquidity or heatmap or cob or dynamics"` | **796 passed. SURVIVED** |
| S1 vs all `UPTREND` files | 5 files named explicitly, the whole of `grep -rl UPTREND tests/` | **217 passed. SURVIVED** |
| S1 equivalence | computed over inputs admissible at the real guard `:674` | **not equivalent**: 0.76 vs 0.90, 0.795 vs 0.98, 0.92 vs 1.00 |
| S1 vs the plan's M2 | read `tasks/cob-regime-badge-2026-09-01.md:829` and `:531-534` | **different lines**: M2 mutates `shift_ticks, shift_basis`, S1 mutates `confidence` |
| S1 reverted | `git diff --stat -- src` | **empty** |
| S2 applied | the write hoisted above the clamp | diff shown |
| S2 vs target file | `pytest tests/test_liquidity_indicator.py -q` | **81 passed. SURVIVED** |
| S2 vs broad | same `-k` selection | **796 passed. SURVIVED** |
| S2 reverted | `git diff --stat -- src` | **empty** |
| control M3 applied | `half = n // 2` to `n // 2 + 1` | diff shown |
| M3 vs target file | `pytest tests/test_liquidity_indicator.py -q` | **7 failed, 74 passed. KILLED**, incl. `test_confidence_rewritten_when_label_holds` |
| M4 applied | drop `max(0.1, ...)` from the clamp | diff shown |
| M4 vs target file | `pytest tests/test_liquidity_indicator.py -q` | **81 passed. SURVIVED** |
| **final revert** | `git diff -- src`, `git status --short src`, `git diff --quiet HEAD -- dynamics.py` | **empty, empty, IDENTICAL TO HEAD** |
| concurrency | `grep` for `to_thread`/`run_in_executor`/`threading.Thread` in `indicators/liquidity/` and `serializers.py`; `await` scan of `:693-712` | **all empty**: single event loop, no suspension point in the write window |
| lint | `python -m ruff check --no-cache src scripts tests` | **All checks passed!**, exit 0 |
| **full suite, clean tree** | `PYTHONPATH=src pytest tests -q`, whole capture kept | **7257 passed, 1 skipped, 89 deselected, 242 warnings in 393.24 s. `PYTEST_EXIT=0`** |
| what the 89 deselected are | `pytest tests -m large --collect-only -q` | 89 `large` tests, needing a running stack, deselected by `addopts` at `pyproject.toml:74` |
| do any of them cover this surface? | `pytest tests -m large --collect-only -k "regime or liquidity or heatmap or dynamics"` | **no tests collected**. Zero `large` tests touch the reviewed code, so the deselect costs this review nothing |

### A false clean I caught in my own gate, recorded because it is the exact trap `AGENTS.md` names

My **first** full-suite run was backgrounded as `pytest tests -q 2>&1 | tail -8`, and the harness
reported **"completed (exit code 0)"**. That exit code was **`tail`'s, not pytest's**, because a
pipeline reports the last stage's status, and the eight surviving lines were the tail of a
`pytest-timeout` traceback ending in `+++ Timeout +++`, with the summary line discarded by the
`tail` itself. Read carelessly, that reads as a green full suite. It is not one; it is a run that
timed out inside an asyncio selector and whose verdict my own pipe threw away.

I therefore **discarded that run** and re-ran without the pipe, redirecting the whole capture to a
file and echoing pytest's own `$?`, which is the green row above. This is the same failure shape as
dropping `--no-cache` from ruff: the gate's pass and the gate's absence look identical from
outside. Worth carrying into the consolidated report whatever the other leg found.

### What I did NOT check, stated plainly

No production database query: the brief forbade it, and F7 and F8 were both settled from the code
instead. No deploy, no container inspection, no live WebSocket or prompt capture. The frontend was
not built or type-checked and did not need to be, since this commit touches no frontend file and
`websocket/serializers.py:836` keeps the same key and the same type. F1's case enumeration, F4 and
F9 are analytic and are labelled as such at the finding rather than only here. C3's tests do not
exist yet, so F10's claim that S1 survives C3 is derived from the plan's **specified** diff at
`:531-534` and its **specified** test at `:101`, not from executing them.
