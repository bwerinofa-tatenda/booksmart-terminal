# P4 bias ledger - adversarial phase review

```
STATUS: in progress
LAST UPDATED: all fourteen verified findings, all seven refutations and the verdict are written;
  M3's failure scenario was rebuilt after a first draft's arithmetic did not actually reach the
  clamp exit, and M4's was softened where it had idealised decay away
CHECKED: src/booksmart/episodes/ledger.py (whole file, 343 lines - matches the diff stat exactly),
  src/booksmart/episodes/runner.py (whole file), src/booksmart/config.py (load_episodes_config,
  _pick, Settings.episode_emission_enabled), src/booksmart/products/templates.py (EpisodesTemplate,
  _section, load_template), src/booksmart/main.py:2635-2670, tests/episodes/test_ledger.py (whole,
  468 lines - matches), tests/episodes/test_ledger_config.py (whole, 124 lines - matches),
  tests/episodes/test_episode_runner.py:2144-2361 (the P4 block), episodes/events.py,
  episodes/base.py side/type surface, all six detectors' episode_type and side maps,
  core/event_bus.py:60-99, plan "P4 PROGRESS" DECIDED 1-12, plan section 3 locked decisions 1-9,
  workspace plan Part five 5.1-5.6.
  CLEAN (looked at, nothing found): the decay form itself; the dt floor in `decayed`; the
  weight_for raise; the side vocabulary across all six detectors (LONG/SHORT everywhere, DECIDED 6
  holds); the `_pick` template>default tier; `_section` unknown-key rejection; the row-before-ledger
  ordering; the try/except containment (complete for everything reachable); the contract-roll
  ordering; the decision to ship no YAML block; the deferral of locked decision 7's multipliers;
  the emission flag's env binding and its two independent off-defaults.
CONFIRMED: 14 findings (0 blocker, 6 major, 8 minor), listed below with file:line.
OUTSTANDING: nothing further to investigate. The mechanical gate (pytest, ruff) COULD NOT BE RUN -
  see "What I could not run". STATUS is deliberately left at in progress because the suite was
  never executed by this review; whoever re-runs it can flip this line.
NOTE: a stray scratch file docs/signal-redesign-p4-phase-m3m4.tmp.md was created by mistake during
  this run and could not be removed (the Bash tool is dead). It is gitignored. Delete it.
```

- **Commit under review:** `911305c5`
- **Reviewer:** Opus 5 (1M context), effort xhigh, routine adversarial phase reviewer
- **Scope given:** the eight-file P4 diff (`git diff --stat 1586a979 911305c5 -- src tests`).
  Priority order: the decay, the emission predicate, the weight plumbing, the runner seam, the tests.
- **Design authority used:** `tasks/signal-redesign-implementation-plan-2026-08-22.md` section 3
  (locked decisions 1-9) and the "P4 PROGRESS" block at `:1726` (DECIDED 1-12);
  `tasks/signal-redesign-workspace-plan-2026-08-21.md` Part five 5.1-5.6 (`:1079-1150`).

## Verdict

**fix-first.** No blocker: nothing crashes, nothing reaches a trader, the seam is contained and the
row-first ordering holds. But the phase's one shipped product is a shadow record, and two of the six
major findings say that record is unreadable (M1) or arithmetically wrong (M2, M3), and a third says
the predicate it records has a saturation hole (M4). Those should be fixed before the phase closes,
because every hour the layer runs writes more of the artifact P5 is meant to fit against.

Not an escalation. This touches no irreversible operation, writes no `.env`, edits no live bind
mount, and reaches no emission path (`episode_emission_enabled` defaults False in two places and
nothing anywhere consumes `EmissionDecision.emit`). It is one phase of a plan, not a whole-plan
close.

## Cull

**21 raw findings -> 14 verified -> 7 refuted.** The seven refutations are written out in full at the
bottom, with the reason each died, because several are the obvious first guesses at this diff and a
later reader should not have to re-derive them. One of the fourteen (M3) had its failure scenario
rebuilt mid-review when the first version's arithmetic turned out not to reach the state it claimed;
the finding survived, the scenario did not, and the replacement is a two-episode reproduction.

## What I could not run, and it matters

The `Bash` tool returned empty output for **every** command in this session - `echo hello`,
`python -c "print(1)"`, `git rev-parse HEAD`, `ls`, `python --version` - across ten attempts with and
without `cd`, quoting and redirection. So:

- `python -m pytest tests/episodes -q` was **not run**.
- `python -m ruff check --no-cache src scripts tests` was **not run**.
- `git show 911305c5:<path>` was **not run**, so line numbers below are read off the working tree.

Two things make the working-tree citations trustworthy anyway, and they are worth stating rather than
assuming: `ledger.py` reads exactly **343** lines, `test_ledger.py` exactly **468** and
`test_ledger_config.py` exactly **124**, which are the three new-file line counts in the diff stat.
A shared tree that had moved under these files would not reproduce all three. `runner.py`,
`config.py`, `templates.py` and `main.py` are hunk-level citations and carry more risk; anchor on the
identifier (`_feed_ledger`, `load_episodes_config`, `EpisodesTemplate`) if a number misses.

**Every arithmetic claim below was worked by hand rather than executed**, and where a claim turns on
float behaviour I have given the intermediate values. The phase's own record claims `6803 passed, 27
skipped` and ruff clean at `911305c5`; this review neither confirms nor disputes that.

Every finding below is stated so it can be reproduced in a few lines of pytest. If only one thing is
re-run before acting, make it M3, which is two episodes and one `changelog` call.

---

## BLOCKER

**None.** Stated explicitly rather than by omission. The seam holds: the row is written before the
ledger is touched (`runner.py:570-571`), the ledger call is wrapped in `except Exception`
(`runner.py:589-614`), the ledger is optional and defaults to `None` (`runner.py:108`, `:587-588`),
the emission flag defaults off in two independent places (`config.py:591`, `runner.py:122`), and
nothing anywhere reads `EmissionDecision.emit`.

---

## MAJOR

### M1. The shadow record cannot answer the question it exists to answer

`src/booksmart/episodes/runner.py:599-607`, against `src/booksmart/episodes/ledger.py:124-152`.

`EmissionDecision`'s docstring (`ledger.py:127-131`) states the property:

> Both limbs are evaluated and reported even when `enabled` is False, so the log shows what would
> have fired while the breaker is pulled. A breaker that hides the numbers cannot be reasoned about
> at the one moment anyone needs them.

The dataclass does carry both limbs. The **only consumer** does not log them:

```python
logger.info(
    "episodes.emission_check",
    instrument=self.instrument,
    side=decision.side,
    emit=decision.emit,
    enabled=decision.enabled,
    conviction=round(decision.conviction, 4),
    reason=decision.reason,
)
```

`conviction_met` and `fresh_confirmation` are dropped, and `reason` short-circuits before either is
read (`ledger.py:146-147`):

```python
if not self.enabled:
    return "emission disabled"
```

**Failure scenario.** `episode_emission_enabled` is `False` - the shipped default, pinned by
`test_emission_breaker_defaults_off`. So for the entire shadow period **every** `episodes.emission_check`
line reads `emit=False enabled=False reason="emission disabled"` plus a conviction number. Five
things P5 needs are unrecoverable from it:

1. **The freshness limb.** Not logged in any form. This is the limb the whole phase is about -
   DECIDED 7 and the `emission_check` docstring both call the AND "the phase". The shadow record
   contains no trace of it.
2. **The threshold in force.** `decision.threshold` is on the dataclass and is not logged. Locked
   decision 5 puts the weights in a per-product template, so this becomes ambiguous the moment the
   YAML block lands, which is the explicitly scheduled next step.
3. **The weights, half-life, epsilon and invalidated fraction in force.** Logged nowhere, on no row.
   Locked decision 6 is "priors ship as stated constants **and are logged with every episode** so the
   later fits have something to move away from". The detectors honour that through
   `EpisodeEvent.priors`; the ledger's own priors reach neither a row nor a log line. When a template
   later moves `conviction_threshold` or a weight, the log before and after is indistinguishable and
   any fit pooled across the change is against a moving definition. This repo has already been bitten
   by exactly that shape (`sample_count changed meaning mid-column`).
4. **Whether the case was saturated.** `conviction` is logged post-clamp (`ledger.py:306`), so a raw
   sum of 0.99 and a raw sum of 3.0 both log `conviction=1.0`. See M4 - this is what makes M4
   undetectable from the artifact as well as unfixed in the code.
5. **The instant the decision was computed at.** `decision.at` is `event.resolved_at`, an exchange
   stamp, and is not logged. The line carries only whatever wall clock structlog's processor stamps
   on it, and no episode identifier, so a line cannot be joined back to the row that produced it
   except by (instrument, side, approximate time).

**Why it survived the tests.** `test_the_emission_decision_is_evaluated_and_logged_while_the_flag_is_off`
(`tests/episodes/test_episode_runner.py:2273-2285`) asserts only `emit is False` and
`enabled is False`, both of which are constants for the whole shadow period - so the arm passes on a
log line carrying no information at all. Its own docstring says the log exists so P5 has something to
fit; the arm does not check that anything fittable is in it.

**Suggested fix.** Add `conviction_met`, `fresh` (bool), `fresh_type`, `threshold`, `at=decision.at`
and the raw pre-clamp total to the `logger.info` call; or make `reason` report the limbs when
`enabled` is False rather than short-circuiting. Log the `LedgerConfig` once at construction, or put
its fingerprint on each line.

**Confidence: high.** Verified by grep: in `src/`, `conviction_met` and `fresh_confirmation` appear
only at `ledger.py:140-141`, `:148`, `:150`, `:152`, `:254-264` - the dataclass and `reason`. Nothing
else reads either.

### M2. The changelog line's arithmetic is wrong whenever decay has moved the case since the last report

`src/booksmart/episodes/ledger.py:225-236`, against workspace plan 5.3 (`:1113-1115`) and locked
decision 4 ("the ledger's changelog IS the narrative").

`_describe` prints `contribution.weight` - the **raw, undecayed, signed** weight (`ledger.py:293`).
The line therefore asserts `previous + sum(pending weights) == current`. That identity holds only
when no time passed between the last report and this one.

**Failure scenario, worked, on the shipped weights.**

1. At `T0`, four `STOP_RUN_RECLAIM` PROMOTED and one `FLOW_ABSORPTION` PROMOTED. `score = 0.48`.
   `changelog` fires, `_reported["LONG"] = 0.48`, pending cleared. This is 5.3's starting state, and
   it is exactly what `_reach_048` in the test file builds.
2. At `T0 + 1800 s` (one half-life) a `FLOW_ABSORPTION` PROMOTED resolves. `_prune` at that stamp:
   the head has decayed to `0.05`, above the `0.005` floor, so nothing is dropped. New score is
   `0.48 x 0.5 + 0.08 = 0.32`.
3. `changelog` returns:

   ```
   long case 0.32, down from 0.48: FLOW_ABSORPTION PROMOTED at 3400 (+0.08)
   ```

That line says the long case **fell** by 0.16 and gives, as its entire reason, a single **positive**
contribution. It is the artifact 5.3 promises is "generated by arithmetic", and its arithmetic reads
0.48 + 0.08 = 0.32.

Not an edge case. `changelog` is called once per episode resolution on that side (`runner.py:591`),
so the gap between reports is the gap between episodes on one side - minutes. At the 1800 s half-life
a case at 0.62 loses **0.014** in 60 s and **0.068** in 300 s; epsilon is 0.005, so the unstated decay
term is routinely 3x to 14x the threshold that decides whether a line prints at all.

**The code already knows and handles only half of it.** `ledger.py:228-230`:

```python
# A case moves with no new episode when its evidence simply ages. Say
# so, or the reader hunts for an episode that is not there.
reason = ", ".join(self._describe(c) for c in pending) if pending else "decay"
```

The `"decay"` label appears **only when the pending list is empty**. The mixed case - decay plus new
episodes, which is the normal case - silently drops the decay term.

**A second breach on the same line, from the top clamp.** With `_reported = 0.95` and a `+0.10`
arriving, `score` clamps to 1.0 and the line reads "up from 0.95: ... (+0.10)" for a move of 0.05.

**Why it survived the tests.** Every changelog assertion in `tests/episodes/test_ledger.py` puts all
events and the report at the same instant `T0` (`:217-232`, `:262-299`), so decay is structurally
absent. The two arms that do involve decay are `test_a_move_below_epsilon_is_suppressed` (`:245`,
returns `None`) and `test_decay_alone_is_a_reportable_move_and_names_itself` (`:253`, pending empty).
**The mixed case is covered by no arm**, and it is the only case production produces.

**Suggested fix.** Compute the residual explicitly and emit it as a term:

```python
residual = current - previous - sum(c.weight for c in pending)
```

append `f"decay ({residual:+.2f})"` when `abs(residual) >= epsilon`. The existing pending-empty
`"decay"` branch then becomes a special case of the same rule rather than a separate one, and the
line's terms sum to the move in every state, including the clamp.

**Confidence: high.** `0.48 x 0.5 + 0.08 = 0.32` needs no float subtlety.

### M3. A contribution filed while the case is clamped is never cleared, so it is credited in a line it did not move

`src/booksmart/episodes/ledger.py:183-185`, `:225-232`, against workspace plan 5.4 (`:1121-1123`,
"bounded deques cap a pessimistic day at ~10 MB per product") and against
`test_an_expired_episode_is_absent_from_the_changelog`'s own stated concern.

`_cases` are `deque(maxlen=MAX_CONTRIBUTIONS)` (`ledger.py:175-177`). `_unreported` are **plain
lists** with no cap (`ledger.py:183-185`), cleared only when `changelog` returns a line
(`ledger.py:232`). `changelog` returns `None` whenever `abs(current - previous) < epsilon`, and the
clamp in `score` (`ledger.py:306`) makes that permanently true for a case pinned at either end.

**Failure scenario. Two episodes, and every number is exact.**

1. Fresh ledger. At `T0`, one `STOP_RUN_RECLAIM` **INVALIDATED** LONG. Weight `-0.10 x 0.5 = -0.05`.
   `score` is `min(1, max(0, -0.05)) = 0.00`; `_reported["LONG"]` is `0.00`; `abs(0.00 - 0.00) = 0`,
   under epsilon, so `changelog` returns `None` and **does not clear pending**.
   `_unreported["LONG"] == [c1]`.
2. Nothing on the LONG side for two hours.
3. At `T0 + 7200 s` (four half-lives) one `STOP_RUN_RECLAIM` **PROMOTED** LONG. `_prune` runs first:
   `abs(-0.05 x 2^-4) = 0.003125 < 0.005`, so **c1 is popped out of the case in this very call**.
   Append `+0.10`. `score = 0.10`.
4. `changelog`: `abs(0.10 - 0.00) >= 0.005`, so it fires, and `pending` still holds c1:

   ```
   long case 0.10, up from 0.00: STOP_RUN_RECLAIM INVALIDATED at 3400 (-0.05),
   STOP_RUN_RECLAIM PROMOTED at 3400 (+0.10)
   ```

   The deltas sum to `+0.05`. The reported move is `+0.10`. And the INVALIDATED episode credited as
   half the reason was deleted from the case one line earlier and contributes nothing to the number
   being reported.

**This is the failure the phase already identified and closed only one door on.**
`test_an_expired_episode_is_absent_from_the_changelog` (`test_ledger.py:272-288`) exists because "a
zero contribution is still a contribution, so it joins the pending list and gets listed in whatever
line the next real episode produces. That is a log line crediting an episode that decided nothing, in
the one artifact P5 will fit priors against." The EXPIRED door was closed by returning `None` from
`_signed_weight`. The clamp door was not: any contribution filed while the case is pinned at 0.0 or
1.0 does exactly the same thing, and it does not need a zero weight to do it.

**The unbounded half.** Because pending is never cleared while clamped, a case that stays clamped
accumulates. A losing side taking a run of INVALIDATED episodes stays at 0.00 for the whole run and
files every one of them into a list nothing empties; a saturated side stays at 1.00 through the
busiest stretch of tape and does the same. The eventual line lists all of them. `_unreported` is the
one structure in this design that is not a bounded deque, which is what 5.4 costs the whole thing
against.

**Why it survived the tests.** No test observes a clamped case and then calls `changelog`.
`test_the_score_is_clamped_to_one` (`:104`) and `test_the_score_is_clamped_at_zero` (`:111`) both
assert `score` and stop. `_unreported` and `MAX_CONTRIBUTIONS` appear in **no test in the repo**
(verified by grep across `tests/`).

**Suggested fix.** Drop a contribution from `_unreported` when it leaves `_cases` (prune or maxlen
eviction), and bound `_unreported` at `MAX_CONTRIBUTIONS` so the one unbounded structure matches 5.4.
Combined with M2's residual term, the line then reconciles in every state.

**Confidence: high.** Every value in the scenario is exact: `0.10 x 0.5 = 0.05`, `0.05 x 2^-4 =
0.003125`, `0.003125 < 0.005`. Reproducible in about eight lines of pytest.

### M4. The clamp gives the emission predicate a saturation dead zone where contrary evidence is invisible

`src/booksmart/episodes/ledger.py:296-306` and `:252-254`, against DECIDED 1 ("the decayed additive
sum clamped to [0, 1], no squashing curve").

`conviction = min(1.0, max(0.0, raw))`. For as long as the raw sum stays above 1.0, `conviction` is a
constant and the ledger reports the same number regardless of what arrives.

**Failure scenario.** A trending morning leaves thirteen live PROMOTED LONG contributions around
0.10 - raw about 1.30, conviction 1.00. Six long setups then arm and fail, filing `-0.05` each.

- While decay and the six negatives together keep raw above 1.0, `conviction` reads **1.00 through
  all six**. The reported conviction moves by zero across six consecutive failures.
- `changelog` is silent for the same stretch, for the same reason (M3).
- A seventh episode resolves PROMOTED. The freshness limb is satisfied by that very episode at
  `dt = 0`, `conviction_met` is `1.00 >= 0.60`, and `emit` is `True`.

So the predicate fires at maximum conviction at the end of a run of failures, and neither the score
nor the narrative recorded any of them. That is a sharper version of the failure the phase exists to
fix: the AND was added because "a case can sit above the threshold on evidence that is minutes old,
and firing off that is firing off memory" (`ledger.py:241-244`); the clamp lets a case sit at the
**ceiling** on evidence that has since been contradicted.

**Argued against the authority, not against my preferences.** DECIDED 1 locks the clamp with a stated
reason: 5.3's worked arithmetic is exactly additive on 0..1, so no squashing curve. That reason is
about preserving additivity, and the clamp is the thing that breaks additivity at the boundary (M2's
second breach, M3's suppression). The behaviour **above** 1.0 is addressed by DECIDED 1 nowhere, and
5.3's example never goes above 0.62, so the decision was taken on a range that does not include this.
I am not asking for a squashing curve.

**Suggested fix, minimal and additivity-preserving.** Stop the raw total running away rather than
hiding it at read time: cap the raw sum on write, dropping the oldest same-sign contribution when the
total would exceed 1.0. That keeps `score` exactly additive inside the 0..1 range 5.3 specifies while
removing the dead zone. At minimum, log the raw pre-clamp total (M1 item 4) so the size of the dead
zone becomes measurable from the shadow record before anyone decides.

**Confidence: high on the mechanism, unmeasured on reachability.** I could not query the episode log
to establish how large the raw sum actually gets. Thirteen live contributions on one side across five
detectors inside the roughly 100-minute prune window is plausible and not measured - and note that
the current log cannot answer it either, which is the point of M1 item 4.

### M5. The "seventh detector" guard cannot see a seventh detector

`tests/episodes/test_ledger_config.py:36-43` and `:84-86`, against its own docstring at `:16-18`.

```python
EPISODE_TYPES = (
    "STOP_RUN_RECLAIM", "BREAK_ACCEPT", "FLOW_ABSORPTION",
    "LOADING_AGGRESSIVE", "LOADING_PASSIVE", "LEVEL_RESOLUTION",
)
```

The docstring says:

> 3. Every detector's `episode_type` resolves to a weight. This is the arm that fails when a seventh
>    detector lands without one, rather than the ledger silently scoring it at zero.

The tuple is **hand-copied**, not derived. A seventh detector class carrying `episode_type = "FOO"`
and no `_WEIGHT_FIELDS` entry never appears in the parametrize list, so the arm does not run and does
not fail. The guard fires only if whoever forgot the weight also remembers to add the type here.

**What it costs when it misses.** `weight_for` raises (`ledger.py:82-86`), correctly and by design -
but the raise lands inside `_feed_ledger`'s `except Exception` (`runner.py:608-614`). The production
symptom is a repeating `episodes.ledger_failed` line and a ledger that never moves for that pattern,
which is the outcome `weight_for`'s own docstring says the raise exists to prevent. The merge-time
guard was what made the raise loud, and it does not work.

**The right pattern is already in this diff, on the other axis.**
`test_every_detector_files_into_a_case_the_ledger_knows` (`tests/episodes/test_ledger.py:186-192`)
imports the **real** side maps out of the detector modules. Do the same here: walk
`booksmart.episodes.detectors` for classes with a non-empty `episode_type` and assert each resolves.
Watch the composite - `LoadingDetector` (`detectors/loading.py:363`) is not an `EpisodeDetector`
itself and holds `_AggressiveLoading` (`:171`) and `_PassiveLoading` (`:276`), so a walk over public
subclasses alone misses two of the six.

**Confidence: certain.** This is what the file says.

### M6. `_WEIGHT_FIELDS` is the whole weight plumbing and four of its six entries are pinned by nothing

`src/booksmart/episodes/ledger.py:34-41` and `:63-70`.

Which weight **values** are asserted anywhere:

| episode type | weight | pinned by |
|---|---|---|
| `STOP_RUN_RECLAIM` | 0.10 | `test_a_promoted_episode_adds_its_weight` and about fifteen others |
| `FLOW_ABSORPTION` | 0.08 | `test_contributions_accumulate_additively` (0.14 = 0.10 + 0.08 - 0.04) |
| `BREAK_ACCEPT` | 0.10 | **nothing.** Used at `test_ledger.py:266` and `:443`; neither asserts a number |
| `LOADING_AGGRESSIVE` | 0.08 | **nothing** beyond `weight_for(t) > 0.0` |
| `LOADING_PASSIVE` | 0.05 | **nothing** beyond `weight_for(t) > 0.0` |
| `LEVEL_RESOLUTION` | 0.08 | **nothing** beyond `weight_for(t) > 0.0` |

**Surviving mutants, by inspection.** Swap the two `LOADING_*` entries in `_WEIGHT_FIELDS`
(`ledger.py:38-39`), so `LOADING_AGGRESSIVE` maps to `weight_loading_passive` and vice versa. Nothing
fails. `test_every_detector_type_has_a_weight` asserts `> 0.0` and both are;
`test_defaults_are_the_shipped_priors` asserts `config == LedgerConfig()`, which compares a
default-constructed config against another default-constructed config and is a tautology with respect
to a module-level mapping. The result is that passive loading files 0.08 and aggressive files 0.05,
inverting the doctrine written three lines above at `ledger.py:67-69` ("Passive loading is the weaker
read of the two: resting size can be pulled, where lifted size is already spent") with no test and no
log line saying so - and per M1 the shadow record P5 fits against would carry the inversion silently.
Same for `weight_break_accept: 0.10 -> 0.99`, and for swapping `BREAK_ACCEPT` with
`LEVEL_RESOLUTION`.

`invalidated_fraction` is pinned exactly (the `-0.04` and `0.05` arms). `epsilon` is only **bounded**:
any mutation inside roughly (0.0032, 0.05) changes no test outcome, because
`test_a_contribution_below_epsilon_is_pruned_on_write` sits at 0.003125 and
`test_a_move_below_epsilon_is_suppressed` at 0.0023, both well clear of the boundary on the same side.
So `0.005 -> 0.004` survives.

**This is the shape the operator asked me to hunt for**, and it says something precise about the
25-mutant pass: 25 of 25 killed is a statement about the 25 chosen, and `_WEIGHT_FIELDS` and the four
unasserted defaults were outside the set.

**Suggested fix.** One arm asserting the six weights as a literal dict, and one asserting the ordering
the doctrine claims (`weight_loading_aggressive > weight_loading_passive`), which is the part a later
re-tune must not silently invert.

**Confidence: high.** Verified by reading every use of each type string across
`tests/episodes/test_ledger.py`, `test_ledger_config.py` and `test_episode_runner.py`.

---

## MINOR

### N1. `_fresh_confirmation`'s zero floor is a no-op, and its docstring claims otherwise

`src/booksmart/episodes/ledger.py:285`, docstring at `:276-279`.

```python
if max((at - contribution.at).total_seconds(), 0.0) <= window:
```

For any `window >= 0`, `max(dt, 0.0) <= window` and `dt <= window` are the same predicate: a negative
`dt` passes both. The floor changes nothing and cannot be killed by mutation - an equivalent mutant by
construction, which is the shape this project's own memory calls out
(`equivalent-mutant-is-a-prompt-not-a-pass`). The docstring justifies it by analogy to `decayed`'s
floor, which **is** load-bearing (`decayed` would amplify a future-stamped contribution above its own
weight; this one has nothing to amplify). Fix: drop the `max` and the paragraph, or keep both and say
it is defensive rather than that it does something.

### N2. The cross-detector side guard misses one of the five modules that produces a side

`tests/episodes/test_ledger.py:186-192`.

It imports `_SIDE_BY_EDGE` (break_accept), `_SIDE_BY_AGGRESSOR` (flow_absorption), `_SIDE_BY_TREND`
(level_resolution) and `_SIDE_BY_ROLE` (stop_run_reclaim). `detectors/loading.py:82` defines its
**own** `_SIDE_BY_AGGRESSOR`, used at `:194` and `:299` to set the side on both `LOADING_AGGRESSIVE`
and `LOADING_PASSIVE`, and it is not imported. Two of the six episode types are unguarded, while the
test's own docstring says "`EpisodeEvent.side` is LONG/SHORT for all six detectors" and DECIDED 6 says
the test pins it "across the four modules". The two maps are identical today, so nothing is wrong now;
the guard is weaker than it claims. The name collision is what hides it - importing
`_SIDE_BY_AGGRESSOR` reads as covering both modules that define it.

### N3. `LedgerConfig` takes any number a template gives it, and two of them are dangerous

`src/booksmart/config.py:828-833`, `src/booksmart/products/templates.py:243-253`, `:290-308`.

`_section` validates key names and nothing else; `_pick` accepts anything that is not `None`. So a
future `episodes:` block can set:

- `decay_half_life_s: 0` -> `ZeroDivisionError` inside `decayed` on the first episode, caught by
  `_feed_ledger`, logged as `episodes.ledger_failed` once per episode forever. The ledger is dead and
  the process is healthy.
- `decay_half_life_s: -1800` -> `0.5 ** (dt / -1800)` is `2 ** (dt / 1800)`, so evidence **grows**
  with age, `score` pins at 1.0 permanently, and `_prune` never prunes because magnitudes only
  increase, so the deque fills to 64 and starts evicting.
- `invalidated_fraction: -0.5` -> an INVALIDATED episode files **positive** evidence and satisfies the
  confirm limb, which is exactly what DECIDED 7 forbids, with
  `test_an_invalidated_episode_does_not_confirm` still green because it uses the default config.

Latent today: DECIDED 3 ships no YAML block and `test_no_shipped_template_carries_an_episodes_block`
guards that. It stops being latent in the commit that adds the block after the rebuild, which is the
scheduled next step. The rest of `templates.py` does not range-validate either, so this is a
consistency argument rather than a departure - but `decay_half_life_s` is the one field where zero is
a plausible typo and the failure is contained rather than loud.

### N4. `BiasLedger.instrument` is written and never read, and DECIDED 12 justifies it with a log line that does not exist

`src/booksmart/episodes/ledger.py:173`, `src/booksmart/episodes/runner.py:192-193`,
`tests/episodes/test_episode_runner.py:2325-2338`.

Grep across `src/`: the ledger's `self.instrument` is assigned at `ledger.py:173` and reassigned at
`runner.py:193`, and is read **nowhere in `src/`**. Both ledger log lines use the runner's own
`self.instrument` (`runner.py:594`, `:601`, `:611`). The only reader in the repo is the test asserting
the rebind.

DECIDED 12 and `runner.py:186-191` justify the rebind as "a label that goes stale on a roll is a log
line naming a contract that is no longer trading". There is no such log line. The rebind is harmless
and the ordering around it (`_record` first, rebind second) is genuinely load-bearing for the
detectors - but as written, the field, the rebind and the test guard a property with no consumer.
Either give it one (log `self.ledger.instrument` on the two ledger lines, which would also make the
ordering visible) or drop the field.

### N5. The runner's stated premise about `EventBus` is wrong: it does not swallow silently

`src/booksmart/episodes/runner.py:578-582` and `tests/episodes/test_episode_runner.py:2151-2156`,
against `src/booksmart/core/event_bus.py:74-79` and `:85-86`.

Both say the bus swallows handler exceptions with "no traceback anywhere". The bus catches and calls
`logger.exception(...)`, which emits a traceback. So the failure this containment guards against
would have been accompanied by repeated `Error in event handler ...` lines. The containment is still
correct and worth keeping - it stops the **remaining events in the same `_record` list** from losing
their rows, which is a real property the bus's own logging does not give - but the stated mechanism is
inaccurate, and accuracy matters here for the reason AGENTS.md gives about stale mechanisms: a reader
trusting "no traceback anywhere" during an incident will not go looking for one that is there.

### N6. Nothing pins that the changelog ever reaches a log

`src/booksmart/episodes/runner.py:592-595`.

Grep across `tests/`: the string `ledger_changed` appears in no test. Deleting the three-line
`logger.info("episodes.ledger_changed", ...)` block kills nothing, and the changelog - which locked
decision 4 calls "the narrative" and which 5.3 makes the phase's headline product - would silently
stop being emitted. Compare `episodes.emission_check`, which does have an arm
(`test_episode_runner.py:2273`). One arm asserting the `change=` payload against a known episode would
also close M2's coverage gap in the same place.

### N7. `_prune`'s "oldest first" assumes a stamp ordering the bus does not promise

`src/booksmart/episodes/ledger.py:333-343`.

The loop pops from the left while the head is spent, which is correct only if `_cases` is sorted
ascending by `at`. `observe` appends in **arrival** order. The runner's own docstring says the bus
promises no order (`runner.py:483-487`, which is why the trade stream carries an explicit
out-of-order guard) - and that guard is on the trade stream only, not on `SweepEvent`,
`LiquidityMarkerEvent`, `AbsorptionEvent` or the value-area events. A sweep arriving late with an
earlier `timestamp` puts an older contribution behind a newer one, the loop stops at the newer head,
and spent contributions survive.

Impact is bounded and small: each survivor contributes under epsilon, `MAX_CONTRIBUTIONS` caps the
count, and `score` remains a correct sum of what is held. Worth a docstring line rather than a
rewrite - "oldest first" is the intent and "leftmost first" is the code, and a later reader will
assume the deque is sorted.

### N8. The template-to-ledger path is verified up to the loader and not through to construction

`src/booksmart/main.py:2644-2646`.

`test_template_section_overrides_the_default` (`test_ledger_config.py:97-103`) pins
`load_episodes_config(load_template(p))`. Nothing pins that `main.py` passes `analysis_template`
rather than `None`. Mutating `main.py:2645` to `load_episodes_config(None)` kills no test.

Zero impact today, because no template carries an `episodes:` block, so both branches produce
identical defaults - which is also why the mutation is invisible. It becomes real in the commit that
adds the YAML block, at which point a per-product weight set would silently not reach the running
ledger and all three products would score on the GC defaults. Since that commit is the declared next
step, the arm is worth having before it rather than after.

---

## Refuted (7)

Written out because six of these are the obvious first guesses at this diff.

1. **`MAX_CONTRIBUTIONS` silently evicts live evidence.** `deque(maxlen=64)` drops the leftmost on a
   full append with no log. Refuted: `_prune` runs immediately before the append (`ledger.py:193`),
   and the deque is in arrival order which is near-stamp order, so the evicted head is the **most
   decayed** item in the case and the loss is bounded just above epsilon. Separately, 64 live
   contributions each above 0.005 implies a raw sum well past 1.0, so the case is already clamped and
   the eviction cannot move the reported score at all.
2. **`decayed` overflows or loses precision at realistic `dt`.** Refuted: `0.5 ** (dt / 1800)`
   underflows smoothly to 0.0 with no exception (a year of `dt` gives exponent 17500), and at any
   `dt` the epsilon prune has removed the contribution long before precision matters. The only route
   to an overflow is a negative half-life, which is N3, not this.
3. **The `_feed_ledger` containment is incomplete because it catches `Exception`, not
   `BaseException`.** Refuted: the ledger path is arithmetic plus structlog, so the only realistic
   `BaseException` is a `KeyboardInterrupt` landing mid-call during shutdown - which the row-first
   ordering already covers, and which `test_the_row_is_written_before_the_ledger_is_fed` pins for
   exactly that stated reason. The containment is complete for everything reachable.
4. **`emission_check` runs on EXPIRED episodes, which decided nothing, so the gate can answer yes on
   a non-event.** Refuted: `observe` files nothing for EXPIRED (`ledger.py:316-317`), but the confirm
   limb still requires a genuine positive contribution inside 900 s, so the yes is backed by a real
   episode. Evaluating the gate on every resolution is the intended event-driven shape, and the
   EXPIRED and INVALIDATED calls are in fact the **only** ones where the freshness limb can refuse,
   which makes them useful rather than spurious.
5. **`emission_check` uses `event.resolved_at` rather than a wall clock, so contributions stamped
   later count at full weight.** Refuted: the `dt` floor in `decayed` is a recorded decision with a
   stated reason (`ledger.py:114-118`), the runner scores on minute closes, and the stamps are the
   tape's. Working as designed.
6. **`changelog` is only ever called for the resolving episode's side, so the opposite case's decay
   is never narrated.** Refuted as a defect at this phase: nothing consumes the changelog yet, P7
   owns delivery, and 5.3 frames the changelog as the narrative produced for a brief rather than a
   continuous series. It does feed M2's scenario, and it is cited there rather than counted twice.
7. **The changelog's epsilon comparison (`ledger.py:225`) is asserted only away from the boundary, so
   `<` versus `<=` survives.** Refuted as not worth an arm: a move of **exactly** 0.005 is not
   reachable in float arithmetic from any weight set the config can produce, so an arm placed on that
   boundary would pin nothing - the same defect the phase already fixed once at the conviction
   threshold. The `>=` at `ledger.py:254` was reachable (0.25 and 0.5 are binary-exact) and is
   correctly pinned; this one is not.

---

## The four declared-deliberate items, checked

All four hold and none is a finding. Checked rather than accepted:

1. **No `config/templates/*.yaml` edited.** Confirmed correct and correctly guarded.
   `load_template` (`templates.py:375-381`) raises `TemplateError` on an unknown top-level section,
   `config/` is a live bind mount, and `test_no_shipped_template_carries_an_episodes_block`
   (`test_ledger_config.py:113-124`) reads the shipped files rather than a list of them. The one thing
   I would add is N8, which is the other end of the same path.
2. **Locked decision 7's ABS.2 / LIQ.1 / LGT.2 multipliers dropped rather than declared-and-neutral.**
   Agreed, and DECIDED 2's reasoning is right: a multiplier pinned at 1.0 is an equivalent mutant by
   construction, and this repo's own memory
   (`equivalent-mutant-is-a-prompt-not-a-pass`) says so. Confirmed that the inputs are genuinely
   absent from `EpisodeEvent` (`episodes/events.py:50-69` carries no magnitude or quality field).
3. **5.3's line reproduced by numbers, not byte-for-byte.** Agreed. The glosses are not derivable, and
   `EpisodeVerdict` plus `episode_type` is the closest an `EpisodeEvent` can get. Note that M2 and M3
   are about the numbers, which is the half the phase did claim to reproduce exactly.
4. **`episode_emission_enabled`'s home is DE-24.** Agreed and untouched. The callable indirection at
   `runner.py:109`, `:122` and `main.py:2656` is the right shape for it, and
   `test_the_emission_flag_is_read_at_each_evaluation` pins it properly, including the
   never-reconstructed-runner half.
