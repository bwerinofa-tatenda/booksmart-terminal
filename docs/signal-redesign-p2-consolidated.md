# P2 gate: consolidated findings and adjudication

- **Commit reviewed:** `09018a00`
- **Leg A:** `opus-phase-reviewer`, Opus 5 xhigh, `docs/signal-redesign-p2-phase.md`, committed `c50bca80`. Verdict REJECT.
- **Leg B:** Codex `gpt-5.6-sol` xhigh, `docs/signal-redesign-p2-codex.md`, committed `ca8b8799`. Verdict REJECT.
- **Blindness:** held. Both were launched in one message before either reported. The only match for leg A anywhere in leg B's file is the header line my own assembly script wrote. Leg B reproduced the shared blocker independently, with its own probe, and its own citations.

§2.1 says the two sets are consolidated after both land, that a finding only one leg raises is not outranked by the other's silence, and that disagreement is adjudicated on the code and recorded. This is that record.

## What corroborated

Two findings were raised independently by both legs. That is real corroboration rather than one reviewer's opinion, and both are reproduced.

| id | severity | claim |
|---|---|---|
| **B1** | blocker | A confirmation stamped behind the RECLAIMED transition destroys the row entirely. `_close` removes the candidate from `tracked` and only then calls `resolve`, which rejects the backwards stamp and raises; `EventBus.publish` swallows the exception, and no later expiry can produce the row because the candidate is already gone. Locked decision 3 says every verdict produces a row, and this is the one path that silently produces none. Leg A F1, leg B BLOCKER 2. Cited at `stop_run_reclaim.py:228-232` and `:202-214`. |
| **M1** | major | The runner mirrors a delta stream with no reset and no rebind. Leg A F2 and F3, leg B MAJOR 3. |

## What only one leg found

Each was confirmed against the code before it entered this table. Neither leg's silence counted against the other.

| id | severity | found by | claim |
|---|---|---|---|
| **M2** | major | leg A (F4) | The reclaim window is unbounded in wall-clock. See the adjudication below. |
| **M3** | major | leg B (MAJOR 1) | An out-of-order print *inside* the open minute overwrites `_close_price`. `on_trade` guards only a print from an earlier minute (`runner.py:173-176`); a `12:00:20` print arriving after a `12:00:58` print falls straight through to `self._close_price = event.price` at `:177`. The minute then closes on the wrong price and a reclaim becomes a non-reclaim. Confirmed by reading the branch. |
| **M4** | major | leg B (MAJOR 2) | There is no post-seed handoff, and the level half of it is worse than leg B could see from the runner alone. Confirmed at `heatmap.py:283` and `:290-309`: `NEW_LEVEL` fires only for `resting_prices - known_or_pending`, so the grid is a **delta** stream. A level published while `SEEDING_ACTIVE` is true is dropped by the runner and then **never republished**, because the heatmap believes it has already announced it. The regime half is the same shape: both regimes stay `""` until the next volume bucket closes, so the first live episodes are stamped with an empty regime pair that SVI.2 requires. |
| **M7** | major | leg A (F5) | The defending side is derived geometrically (`side = "SELL" if price > mid else "BUY"`), and the event carries no defending-side field. Fixture episode 1714 carries two `DEFENDED_LEVEL` markers at the same instant that disagree only on which side of the mid their bin fell. **Both PROMOTED fixture episodes promote through this route.** |
| **m3** | minor | leg A (F7) | The M16 equivalence argument I recorded is a property of the startup sequence rather than of the code, because `reseed_svi` opens a second seeding window on a warm detector. The conclusion survives; the reasoning does not, and the same reasoning would wrongly license removing the `on_marker` and `on_trade` guards, which are load-bearing. |
| **m1** | minor | leg B (MINOR 1) | The three-layer test compares column *names* only, so a `JSONB`-to-`TEXT` change or a dropped `NOT NULL` leaves it green. The three layers do agree today; what fails is the guard's claim to prove it. |
| **m2** | minor | leg B (MINOR 2) | Deleting `episode_runner.subscribe(event_bus)` from `main.py` leaves every episode test green, because the real-bus test constructs its own runner and calls `subscribe` itself. |

## The three disagreements, adjudicated on the code

### 1. Dead minutes. Leg A calls it a major defect; leg B calls it correct as written.

**Both are right, on different questions, and the fix is neither one's.**

Leg B is answering *is the boundary stamp correct?* It is, and leg B is right that empty minutes must **not** be synthesised: the stored `minute_bars` rows are sparse, the fixture replays them, and manufacturing bars the table does not hold would break the replay agreement step 3 was built on. Leg A's implied remedy would have done exactly that.

Leg A is answering *does the reclaim window mean what `priors` says it means?* It does not. `on_bar` is reachable only from `_close_minute`, which is reachable only from `on_trade`, so `RECLAIM_WINDOW_BARS = 3` counts **three minutes that printed**, not three minutes. A break at 20:59:30 into the CME halt still has `bars_left = 3` when the tape resumes, and its reclaim is stamped over an hour later while the row's own `priors.reclaim_window_bars` says 3. That biases the numerator, because more wall-clock is strictly more chance to reclaim, and it does so hardest at session edges.

**Ruling: M2 stands as a major. The fix is a wall-clock bound on the reclaim window, the same shape as `CONFIRMATION_DEADLINE_S` already has, and NOT synthesised bars.** Leg B's refutation is kept in the record because it correctly rules out the obvious wrong fix.

### 2. The import guard. Leg B calls it a blocker; leg A calls it a minor.

Both found the same defect and described it the same way: the guard matches only top-level lines starting `import`/`from` against five path substrings, so indented imports, multiline imported names, and dynamic imports all pass. Leg A adds the half that decides the severity, and it is the worse half: `EventBus` is **already** imported at `runner.py:44`, so `self._bus.publish(...)` needs no new import at all and the guard cannot see it. **The publish half of "log-only" has no arm whatsoever.**

**Ruling: MAJOR, id M6.** Not a blocker, because both legs verified that the code today *is* log-only and nothing reaches a delivery path; nothing is broken now. Not a minor either, because this guard is the entire enforcement of the layer's defining property, and a property enforced by theatre is not enforced.

### 3. Level identity. Leg B calls it a major; leg A calls it a minor.

Same root, and leg B's framing is stronger because it names the mechanism that produces the moved price. Leg A observed that `_already_tracked` compares `level_price` with `==` (`stop_run_reclaim.py:234-237`); leg B observed that the grid republishes a shelf at a moved bin, so the `==` is not a theoretical near-miss but the ordinary case. Two candidates then open for one logical interaction and one confirmation promotes both.

**Ruling: MAJOR, id M5.** Double-counting the numerator is precisely the failure the log exists to avoid.

## Carried to the operator, not fixed

**M7 is not mine to close.** The geometric side derivation is a doctrine question about what a `DEFENDED_LEVEL` marker's side *means*, and its product is doctrine a human reads rather than a coding call. It also cannot be settled by making the tests greener: both PROMOTED episodes in the fixture promote through this route, so changing the rule changes what the recorded tape says happened. Root cause, the exact change and the test that would pin it are in leg A's report; the decision is one word from the operator.

## Open questions both legs left

- Nothing drains `tracked` at shutdown or session end, so an in-flight candidate at process exit is opened and never logged. That is the same denominator hole as B1 by a different route, and neither leg ranked it.
- The confirmation band is the full `zone_width_ticks` (`_confirm`) while the matching band is half of it (`_match_level`), so a stack can confirm at **twice** the distance a break can match at. Documented in both comments, so possibly deliberate; it needs a ruling, not a fix.
  ⚠️ **This line first said "four times", copied from the body of leg A's F-list item 2, and it is wrong. Measured 2026-08-24: matching half-width is 10 ticks and confirmation half-width is 20, on `zone_width_ticks = 20` at a 0.1 tick, so the ratio is 2.0 on half-widths and 2.0 on total widths.** Leg A's own heading for that item says "twice" and only its body sentence says "four times"; the consolidation copied the wrong half of a self-contradicting paragraph. The body's number would need the matching test to be one-sided, and both tests are `abs(...)`. **The asymmetry itself is real and still needs the ruling** - only its size was overstated.

## Verdict

Both legs REJECT, and the consolidated set is one blocker, six majors, and three minors. P2 does not close here. The blocker and the majors that are coding calls are mine to fix under the autonomous-bug-fix ruling, red before green, each one pinned; M7 and the two open questions above go back to the operator.

## Disposition, 2026-08-24

Every coding finding is closed. Three batches, red committed before green wherever there was behaviour to pin, and 27 mutants across the three with all of them killed and the null control surviving each time.

| finding | rank | batch | disposition |
|---|---|---|---|
| B1 backwards-stamped confirmation destroys the row | blocker | 1 | fixed, `208a941e` (red `0139379b`) |
| M2 level identity band | major | 1 | fixed, same pair |
| M5 vacuum lookback | major | 1 | fixed, same pair |
| M3 out-of-order print moves the close | major | 2 | fixed, `5d303427` (red `e791c065`) |
| M4 seeding gates more than it protects | major | 2 | fixed, same pair |
| M1 no reset and no rebind on the mirrored grid | major | 2 | fixed, same pair |
| M6 the log-only guard proves neither half | major | 3 | fixed, `152abc04` |
| m1 three-layer check compares names only | minor | 3 | fixed, `152abc04` |
| m2 nothing covers the `main.py` wiring | minor | 3 | fixed, `152abc04` |
| m3 the M16 equivalence reasoning is wrong | minor | 3 | fixed, `152abc04` |
| M7 geometric side derivation | major | - | **operator**, unchanged |
| undrained `tracked` at shutdown | open question | - | **operator**, unchanged |
| confirmation band is 2x the matching band | open question | - | **operator**, unchanged |

Two of these did not resolve the way the report expected, and both corrections are worth reading before trusting a similar argument.

**m3 was understated.** The report recorded M16 as an equivalent mutant on the argument that `on_sweep`'s guard keeps `tracked` empty during seeding. That argument is about the STARTUP sequence, not about the code, and `reseed_svi` (`seeder.py:397`) sets `SEEDING_ACTIVE` on a warm system after the daily reset, where the detector can be holding a candidate opened from live tape. So the guard is load-bearing and was merely unpinned. `test_a_replayed_absorption_cannot_confirm_a_candidate_opened_live` now kills it.

**M4's fix is narrower than "add the missing guards" and wider than "remove one".** The guards were removed from `on_key_level` and `on_svi_update`, because neither reaches a detector call or a record, so gating them protected nothing and cost the reference state the first live break needs. The grid is a delta stream (`heatmap.py:283` publishes only prices not already known), so a level dropped during seeding is never announced again.

**The generalisation both corrections share:** an equivalence claim that mentions another function is a claim about the call graph, and a call-graph claim has to be tested rather than reasoned. The one genuinely equivalent mutant found in the same sweep, a redundant close-stamp clear on the minute roll, was argued from arithmetic instead - a print in a later minute always carries a later stamp, for every caller that could exist - and that line was deleted rather than pinned.
