# D490 COB regime chip: pre-deploy council, consolidated

**Council:** two legs launched in one message on 2026-09-04, so neither could read the other.

| Leg | Model | Report | Verdict |
|---|---|---|---|
| A | Opus 5, max | `docs/cob-predeploy-council-opus.md` | APPROVE-WITH-FIXES, 24 hypotheses, 18 verified, 6 refuted |
| B | Codex `gpt-5.6-sol`, xhigh | `docs/cob-predeploy-council-codex.md` | **REJECT**, 2 blockers, 3 majors, 2 minors |

**Reviewed:** base `54f6092e`, head `deef20db`, the COB batch's 18 files. The range is interleaved
with a second session's heatmap and zoom-bins work, and both legs were told to attribute a hunk by
its commit before calling it a defect of this batch. Neither misattributed one.

**Consolidated verdict: REJECT, with leg B.** Reasoning below, at "Where the two legs disagree".

---

## 1. Where the legs converged, which is the strongest evidence in the file

Five findings were reached **independently by both legs**, four of them with an executed probe on
each side. Independent convergence is the one thing a single reviewer cannot manufacture, so these
carry more weight than either leg's severity label.

| # | Finding | Leg A | Leg B | Both measured? |
|---|---|---|---|---|
| C1 | Depth frames are stamped with the **cached BBO clock**, so a moving book with a still top-of-book publishes a live regime on a frozen clock | F2, MAJOR | BLOCKER 1 | yes, separate probes |
| C2 | The two-move deploy has **no coherent activation**: the prompt cache holds old text for a process's life, and the frontend does not ship with the image | F1 BLOCKER + F5 MAJOR | BLOCKER 2 | cache probe on B; plan text on both |
| C3 | "Positive `avg` means **both sides** moved up" is false for TRANSITIONAL, in the draft prose **and in the shipped tooltip** | F8 + F12 | MAJOR 2 | yes, separate probes |
| C4 | The fall-through RANGE publishes a **constant `confidence = 0.4`** beside a varying `max_shift`, refuting the invariant the draft and a code comment both assert | F6 | MAJOR 3 | yes |
| C5 | The two `_regime_confidence` **private-state asserts** are refused by the project's own D497 hygiene gate | F7 | MINOR 2 | yes, gate run on both |

I re-ran the gate for C5 myself rather than taking either leg's word:

```
python scripts/test_hygiene.py --range 54f6092e..deef20db
test_hygiene: refusing the commit.
test_hygiene: tests/test_liquidity_indicator.py:1356: an assert reads private state `._regime_confidence`
test_hygiene: tests/test_liquidity_indicator.py:1366: an assert reads private state `._regime_confidence`
```

### 1.1 C1, verified again here, and the trigger is NARROWER than either leg stated

Both legs wrote that the cached timestamp advances only on a `BBOEvent`. That is not right, and the
correction matters because it decides how often this fires.

`heatmap.py:198` takes `on_book_update(self, order_book)` with **no event timestamp**, and `:211` is
`timestamp = bbo.timestamp`. It is called on MBO at `main.py:6493` and on MBP at `:6504`, both of
which discard their own `timestamp` field. So far both legs are right.

But `mbo_handler.py:208-239` also writes the cache, and it is gated:

```python
current_bbo = (best_bid.price, best_bid.total_size, best_ask.price, best_ask.total_size)
if current_bbo != self._last_bbo:
    ...
    self.order_book.update_bbo(bbo_event)
```

So the clock advances whenever the top-of-book **price or size** changes, not only on a feed BBO.

🔑 **The real failure condition is therefore: levels 2 and deeper migrate while level 1 holds its
price AND its size.** That is narrower than "a BBO stall", and it is worse than it sounds, because it
is exactly the book state a regime detector exists to read. A slow rotation behind an unmoved best
quote is the textbook shape of accumulation, and it is the case where the window and the dwell go to
zero.

Leg B's probe, 20 active depth frames with two distinct shapes and one frozen cached stamp:

```
regime=UPTREND  regime_shift_ticks=5.0
regime_window_seconds=0.0  signal_horizon=TACTICAL  regime_dwell_seconds=0.0
```

### 1.2 C1 is a LIVE defect, not one this batch introduces, and that decides the fix

`heatmap.py` is not among the batch's 18 files, so the clock substitution predates it. But the same
`timestamp` is already passed to `self._clusterer.add_frame(...)` and `self._marker.on_frame(...)`,
so it is corrupting frame time **today**, before any of this ships.

What the batch changes is visibility: `get_summary()` used to publish `regime` and
`regime_confidence`, neither of which is a duration. It now publishes `regime_window_seconds` and
`regime_dwell_seconds`, computed off that clock and rendered into the specialist prompt. **The batch
does not create the defect; it turns a latent bad clock into a wrong number shown to the model.**

That rules out the tempting cheap fix. Withholding the two duration keys for the first deploy, which
leg A offers as an alternative under its F1, hides the symptom while leaving the marker and the
clusterer on the same bad clock, and it is a stopgap meant to be replaced later, which the design
principles refuse as a default. **Fix the clock.**

---

## 2. Where the two legs disagree, and why I take leg B's verdict

Leg A: *"Nothing in the code justifies holding the deploy. The blocker is in the plan."* It filed the
clock as MAJOR. Leg B filed the same defect as BLOCKER 1 and rejected.

**Leg B is right, on this project's own stated severity rule.** The brief both legs were given ranks
"a stale value presented as fresh" at the highest severity here, because the failure is a bad trade
rather than a crash. A `regime_window_seconds` of `0.0` beside a confident `UPTREND` is not a
degraded reading, it is a **confident wrong one**: it tells the specialist that a book migration it
has been watching for twenty minutes is brand new tactical information. Nothing downstream can
recover the truth, because the field that would have disclosed the staleness is the field that is
wrong.

Leg A's own F2 text does not actually disagree with that; the two legs weighted the same measured
facts differently at the label. Where they genuinely differ is scope, and there leg A is right: the
clock is outside the batch's 18 files, which is what makes this a sprint rather than an edit.

---

## 3. Every finding, adjudicated

Owner is **mine** for a coding call, **operator** for text a human reads as the product.

### Blockers

| # | Source | Finding | Disposition | Owner |
|---|---|---|---|---|
| C1 | A-F2, B-BL1 | Depth frames carry the cached BBO stamp | **FIX.** Thread the event timestamp through `on_book_update` and use it for the frame and the marker; keep the BBO for bid, ask, mid only. Red first at the adapter seam, with a stationary BBO stamp and advancing depth stamps. | mine |
| C2 | A-F1, A-F5, B-BL2 | The deploy cannot activate coherently | **FIX THE PLAN.** Rewrite §7 as a coordinated activation, and correct two false statements in it: `@lru_cache` is process-local so a **restart is sufficient** (§293-296 says it is not), and the frontend does **not** ship with the image, so the deploy must go through `scripts/deploy.ps1` for its build, swap and caddy recreate. | mine |

### Majors

| # | Source | Finding | Disposition | Owner |
|---|---|---|---|---|
| C3 | A-F8, A-F12, B-MAJ2 | "Both sides moved up" is false for TRANSITIONAL | **FIX BOTH SITES.** The fact is corrected in the §2.2.1 draft below; the **wording stays the operator's**. `CobModule.tsx:33`'s `BASIS_SUBJECT` says "both sides" in shipped code and is mine. | split |
| C4 | A-F6, B-MAJ3 | Fall-through RANGE publishes a constant `0.4` confidence | **CORRECT THE CLAIM, NOT THE CODE.** The draft's invariant and the comment at `dynamics.py:691-692` are both wrong. Changing the confidence formula is a trading-behaviour decision and is not needed to make the text true. | mine (text fact), operator (wording) |
| C5 | B-MAJ1, A-F3, A-F10 | Replay loop: the rewind guard misses an exact-equality restart, and when it does fire it clears the deque without nulling the five derived fields | **FIX.** Null the derived fields on the clear, the way `reset_session` does, and add an explicit loop-boundary reset. Do **not** change `<` to `<=`: duplicate timestamps are legitimate. This merges leg A's F10, which it filed MINOR with reachability unknown; leg B demonstrates the path and measured `regime_window_seconds = -5.0`. | mine |
| C6 | A-F4 | `FeedReconnected` has one publisher and it is a **NATS** reconnect, so a Rithmic-side gap with NATS up fires no reset; measured straddle gives `window 2700.3 / STRUCTURAL` | **FIX.** Same class as C1: a duration that misrepresents coverage as a span. | mine |
| C7 | A-F7 | The plan's §7 gate list transcribes the pre-commit hook and drops two of its five checks, including the one that fails | **FIX.** Derive the gate list, do not transcribe it. Same defect shape as the Dockerfile path list in `AGENTS.md`. | mine |

### Minors and nits

| # | Source | Finding | Disposition |
|---|---|---|---|
| C8 | A-F7, B-MIN2 | `test_liquidity_indicator.py:1356,1366` assert private `_regime_confidence` | **FIX.** Assert through `get_summary()["regime_confidence"]`. `:1367` already does. No production change. |
| C9 | B-MIN1 | The draft says `regime_confidence` is "0.1 to 1.0"; cold and post-reset it is `0.0` | **CORRECT THE DRAFT.** Also enumerate nullability per field: `regime` and `regime_confidence` use value sentinels, the other five use absence. |
| C10 | A-F9 | `dynamics.py:648-650` says "no shipped or tested look-back gets near it"; `tests/test_liquidity_indicator.py:2292` sets `trend_shift_lookback_frames=4`, so the `max(2, ...)` is exactly what binds | **FIX THE COMMENT.** A maintainer trusting it deletes a tested guard. |
| C11 | A-F11 | §2.2 still lists `regime_since`, removed at `fb0c01ca` | **FIX THE PLAN.** |
| C12 | A-F13 | `docs/market-dynamics-ledger.md` dates the boundary at a deploy that has not happened | **FIX THE LEDGER.** |
| C13 | A-F14 | `replay_feed.py:159` still substitutes the host clock | **RECORD.** Out of this batch's scope; a row, not an edit. |
| C14 | A-F18 | §6.1's register carries no mutant at the shift/basis seam | **ADD.** Leg A ran four there and all four died, so the seam is pinned; the register just does not say so. |

### Refuted, and worth recording so they are not re-raised

Leg A ran the instruments for these and they hold:

- **The shift/basis pair is not unpinned.** Four mutants at that seam, all four killed.
- **The new tests are not change detectors.** Prefactor P3 renamed all five new private fields; all
  six resulting failures were **arranges** carrying `# hygiene:` pragmas, which D497 rules explicitly
  is not evidence. C8's two lines are asserts and are a separate matter.
- **No required-field break, no `timezone` NameError, no cache-digest regression.**
- **The WS contract does not break a mixed fleet.** Guards degrade to `null` in both directions, so
  an old browser against a new backend gets a label-only chip rather than a parse failure. Both legs
  reached this independently.

---

## 4. What this makes the deploy

**Held.** Not on the plan's ordering, which was the risk the council was called for, but on a live
clock defect that the batch would make visible to the model. The sprint is scoped in
`tasks/cob-regime-followups-2026-09-02.md` §9 and is paused for the operator, per the standing
instruction to plan and pause when a sprint is required.

Adjudicated as **D505** in `docs/work-inventory.md`.

Two things stay the operator's: the §2.2.1 wording, and the go-ahead on the sprint. Everything in
the tables above marked mine is a coding call and is taken.
