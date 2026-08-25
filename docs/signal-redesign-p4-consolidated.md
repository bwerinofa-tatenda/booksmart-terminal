# P4 gate, consolidated

Both legs of the section 2.1 dual review are in. This document reconciles them,
settles the three places they disagree, and states the fix list. It is the
document the fixes are taken from; the two leg reports stay as written and are
not edited by this one.

- **Commit under review:** `911305c5` (`test(p4): close five mutation survivors`)
- **Leg A:** `opus-phase-reviewer`, Opus 5 xhigh. `docs/signal-redesign-p4-phase.md`,
  committed `9216953f`. **14 findings: 0 blocker, 6 major, 8 minor**, plus 7
  written-out refutations. Verdict **fix-first**, explicitly not an escalation.
- **Leg B:** Codex `gpt-5.6-sol` xhigh. `docs/signal-redesign-p4-codex.md`,
  committed `befa90c8`. **8 findings: 0 blocker, 4 major, 4 minor.**
- Launched in one turn, before either had reported. Neither saw the other's
  findings. Both agree there is no blocker, and they agree on that for the same
  reasons: the row is written before the ledger is touched, the seam is wrapped,
  the flag is off in two independent places, and nothing anywhere consumes
  `EmissionDecision.emit`.

Every finding below was checked against the source at `911305c5` before being
carried here. A finding from a reviewer is a hypothesis; the verdict column is
mine, and where it says CONFIRMED I read the lines.

## What the dual review actually bought

Worth stating plainly, because it is the argument for paying for two legs.
**Each leg found real majors the other missed entirely, in both directions.**
Leg A alone found the saturation dead zone and the unpinned weights; leg B alone
found the invalidation hole and the pruning defect. Neither is a subset of the
other, and the overlap is only half of each leg's majors.

More than that, **one finding exists in neither report and came out of the
reconciliation** (C5 below): leg A reached the pruning code and bounded its
impact as small, leg B reached the same code and showed the impact is large.
Leg A's bound was per-item and correct; the aggregate is what breaks. That is
the one finding a single reviewer of either kind would have shipped.

## The map

| # | finding | leg A | leg B | settled |
|---|---|---|---|---|
| C1 | the shadow record cannot answer its own question | M1 major | M4 major | **major**, agreed |
| C2 | an invalidation does not stop an older positive confirming | not found (see adjudication) | M1 major | **major**, leg B |
| C3 | changelog arithmetic is wrong once decay has moved the case | M2 major | m2 minor | **major**, leg A |
| C4 | a contribution filed while clamped is never cleared, and `_unreported` is unbounded | M3 major | M2 major | **major**, leg A is the superset |
| C5 | head-only pruning retains spent evidence, and the residue is not small | N7 minor | M3 major | **major**, and see adjudication |
| C6 | the clamp gives the predicate a saturation dead zone | M4 major | not found | **major**, observability half only |
| C7 | the "seventh detector" guard cannot see a seventh detector | M5 major | m4 minor | **major**, leg A |
| C8 | four of six weights are pinned by nothing | M6 major | not found | **major**, leg A |
| C9 | `LedgerConfig` takes any number a template gives it | N3 minor | m1 minor | minor, agreed |
| C10 | the template-to-ledger path is not pinned through `main.py` | N8 minor | m3 minor | minor, agreed |
| C11 | `_fresh_confirmation`'s zero floor is a no-op with a docstring claiming otherwise | N1 minor | — | minor |
| C12 | the cross-detector side guard misses `loading.py`'s own map | N2 minor | — | minor |
| C13 | `BiasLedger.instrument` is written and never read | N4 minor | — | minor |
| C14 | the runner's stated `EventBus` premise is wrong | N5 minor | — | minor |
| C15 | nothing pins that the changelog ever reaches a log | N6 minor | — | minor |

**8 major, 7 minor.** Leg A's N7 is promoted into C5 rather than kept separate,
which is why 6 + 8 and 4 + 4 reconcile to 15 rather than to a larger number.

## Adjudication

Three disagreements, settled against the code rather than by taking the more
alarming reading or by splitting the difference.

### C5, the pruning defect: leg B is right

Both legs reached `_prune` (`ledger.py:333-343`) by different routes. Leg A
(N7) noticed the loop assumes stamp ordering the event bus does not promise, and
bounded the damage: "each survivor contributes under epsilon,
`MAX_CONTRIBUTIONS` caps the count". Leg B (M3) noticed the loop breaks on
**varying weights alone**, with perfect ordering, because a later small
contribution can spend out while an earlier large one has not.

The bound is what fails. Each survivor is individually under epsilon; sixty-two
of them are not. Leg B's worked case gives sixty-two spent `-0.025` loadings
summing to `-0.239` behind an unspent `+0.10` head, taking the case from 0.115
to a clamped 0.0. `MAX_CONTRIBUTIONS` is 64, so the cap does not save it either;
it is what makes 62 the interesting number rather than an absurd one.

🔑 **The error is per-item reasoning about an aggregate, and it is worth naming
because leg A makes exactly this point against the phase itself.** Leg A's M6
says "25 of 25 killed is a statement about the 25 chosen". N7's bound is the
same shape: "each survivor is under epsilon" is a statement about each survivor.
A reviewer can hold the principle and still miss an instance of it, which is
the argument for the second leg rather than for a more careful first one.

Settled: **major**, on leg B's mechanism, with leg A's ordering observation kept
as a second independent route to the same defect. A fix must handle both, so it
cannot be a sort.

### C3, the changelog arithmetic: leg A is right

Same mechanism in both reports: `_describe` prints the raw undecayed weight
(`ledger.py:293`), so the line asserts `previous + sum(weights) == current`,
which holds only at zero elapsed time. The `"decay"` label at `:230` fires only
when `pending` is empty, so the mixed case is silent.

Leg B rated it minor by framing it narrowly as an omitted term. Leg A rated it
major and quantified the frequency: `changelog` is called once per resolution on
that side, so the gap between reports is minutes, and at the 1800 s half-life a
case at 0.62 loses 0.014 in 60 s against an epsilon of 0.005. The unstated term
is routinely three to fourteen times the threshold that decides whether the line
prints at all. Leg A's worked line reads `long case 0.32, down from 0.48:
FLOW_ABSORPTION PROMOTED (+0.08)`, which is the phase's headline product
(locked decision 4) stating that a case fell and giving a positive number as the
whole reason.

Settled: **major**. The frequency argument decides it: the mixed case is not an
edge, it is the only case production produces.

### C7, the weight guard: leg A, narrowly

`EPISODE_TYPES` in `test_ledger_config.py:36-43` is hand-copied, so a seventh
detector with no weight never enters the parametrize list and the arm that is
supposed to fail does not run. Leg B rated it minor as a test-quality item with
no production impact today, which is true. Leg A rated it major because the
guard's whole stated purpose is to make `weight_for`'s raise loud at merge time,
and the production symptom of a miss is a contained `episodes.ledger_failed`
loop, a dead ledger and a healthy process, which is the outcome the raise
exists to prevent.

Settled: **major**, on the narrow ground that a guard which cannot fire is worse
than no guard, because it reads as coverage in exactly the review that would
otherwise notice. The cost is deferred; the defect is present and the fix is
small.

### C2, the invalidation hole: leg B alone

Leg B's M1: `_fresh_confirmation` (`ledger.py:282-287`) skips the non-positive
contribution and **keeps scanning**, so an older positive still inside the 900 s
window confirms. Verified: seven `+0.10` LONG promotions at T0 and a LONG
INVALIDATED at T0+60s leave `0.70 * 0.5 ** (60/1800) - 0.05 = 0.634`, above the
0.60 threshold, and the scan returns a T0 promotion. `emit=True` at the moment a
long setup failed.

Leg A did not find this, and its refutation 4 passes within one step of it. That
refutation dismisses a neighbouring claim (that `emission_check` on EXPIRED can
answer yes on a non-event) with the reasoning that "the confirm limb still
requires a genuine positive contribution inside 900 s, so the yes is backed by a
real episode", and adds that EXPIRED and INVALIDATED "are in fact the only ones
where the freshness limb can refuse". Both sentences are literally true. The
second is the trap: the limb *can* refuse there and normally *will not*, because
an older positive is usually in the window.

Settled: **major**, leg B, and the refutation is not overturned: it answers a
different question correctly. What it shows is that "backed by a real positive
episode" is not sufficient when a contradicting episode is fresher, and
`_fresh_confirmation`'s own docstring at `:271-275` already rules that way:
letting an invalidation confirm "would fire a high long case at the moment a
long setup failed". The code implements half of that.

## The pattern under six of the eight majors

C1, C2, C3, C4 and C7 share one shape, and naming it is worth more than the
individual fixes: **in each case a docstring states the property and the code
implements less than the docstring claims.** `EmissionDecision` says both limbs
are reported while the breaker is pulled; the only consumer logs neither.
`_fresh_confirmation` says an invalidation must not confirm; an older positive
confirms in its place. The changelog says it names decay; it names decay only
when nothing else happened. `MAX_CONTRIBUTIONS` says a flapping detector cannot
grow memory without limit; `_unreported` grows without limit. The weight guard
says it fails when a seventh detector lands without a weight; it cannot see one.

🔑 **A mutation pass cannot catch this class, which is why the phase's 25-of-25
is not evidence against it.** A mutant asks whether a test defends the code as
written. It never asks whether the code delivers what it says it does. That is
`trace-to-request` at the scale of one module, and it is the axis this project
already requires be run separately from the defect review for exactly this
reason. Both legs arrived at it independently from opposite ends: leg A through
the docstrings, leg B through the emission decision.

## Fix list

Order is by dependency, not by severity: C1's log line carries C6's measurement,
and C4's clearing rule composes with C3's residual term.

| # | fix | shape |
|---|---|---|
| C1 | log `conviction_met`, `fresh_type`, `threshold`, `at`, and the raw pre-clamp total on `episodes.emission_check`; log the `LedgerConfig` once at construction | runner + a raw-total accessor |
| C6 | **observability half only.** The raw total from C1 makes the dead zone measurable | none beyond C1 |
| C2 | stop the scan at the newest contribution in the window regardless of sign; a negative newest means no confirmation | `_fresh_confirmation` |
| C3 | compute `residual = current - previous - sum(pending weights)` and emit it as a term when it clears epsilon | `changelog` |
| C4 | drop a contribution from `_unreported` when it leaves `_cases`; bound `_unreported` at `MAX_CONTRIBUTIONS` | `observe`, `_prune`, `changelog` |
| C5 | prune by scanning the whole case rather than the head, so ordering and varying weights both stop mattering | `_prune` |
| C7 | derive `EPISODE_TYPES` by walking the detector modules, including `_AggressiveLoading` and `_PassiveLoading` which are not top-level `EpisodeDetector` subclasses | test only |
| C8 | one arm asserting the six weights as a literal dict, one asserting `aggressive > passive` | test only |
| C9-C15 | as written in leg A's report | mixed |

### C6 is deliberately half-fixed, and this is a decision rather than an omission

Leg A's suggested fix caps the raw sum on write, dropping the oldest same-sign
contribution when the total would exceed 1.0. Its own confidence line reads
"high on the mechanism, **unmeasured on reachability**". It could not establish
how large the raw sum actually gets, and said so.

Changing the accumulator's arithmetic on an unmeasured reachability estimate is
a stopgap taken as a default, which the design principles forbid. The
observability half is free, composes with C1, and turns the question into one
P5 can answer from the shadow record it is already going to fit against. Leg A
offers this itself as its minimum: "log the raw pre-clamp total so the size of
the dead zone becomes measurable from the shadow record before anyone decides."

So the dead zone is left in place and made visible. **It goes to P5 as a
recorded item, not as a silent deferral**, and the close-out says so.

## What neither leg could run

Leg A's Bash tool returned empty output for every command in its session,
including `echo hello`, across roughly a dozen attempts. It ran no pytest, no
ruff, and no `git show`, established working-tree correspondence by line-count
identity against the diff stat instead (`ledger.py` 343, `test_ledger.py` 468,
`test_ledger_config.py` 124, all exact), and stated the limitation rather than
letting the citations pass as verified. Its hunk-level citations in `runner.py`,
`config.py`, `templates.py` and `main.py` carry drift risk; anchor on
`_feed_ledger`, `load_episodes_config` and `EpisodesTemplate`.

The suite and ruff figures at `911305c5` (`6803 passed, 27 skipped`, ruff clean)
come from the phase's own record and are neither confirmed nor disputed by
either leg. They are re-run here as part of the fix work, which settles it.

## Status

**No fix applied at the time of writing.** This section is the marker: the
order committed in the P4 progress block is both legs land, then consolidate,
then fix, and this document is the end of the second step.
