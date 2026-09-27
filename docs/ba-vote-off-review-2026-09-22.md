# Close review: BREAK_ACCEPT stops voting in the bias ledger

```
STATUS: complete
LAST UPDATED: both legs consolidated adversarially; cull stated; C1-C7 attributed; disagreements
              adjudicated; revision drift re-checked. This was the last edit of the run.
TOOLS: Bash ALIVE, re-probed at the consolidation write (unique side-effect file
       bashprobe-4m8x.txt content read back correct, plus `git rev-parse HEAD`, an
       impossible-empty check). PowerShell ALIVE and agrees on HEAD. Both halves of the
       D484 three-part probe passed at both probes. Every measurement below was executed,
       not reasoned; the two that were NOT executed are labelled at the claim, not in a
       footer. NOTE: `Edit` is disabled for this session, so every update to this file is a
       whole-file or scripted rewrite; that is why the status block is swapped by script.
LEGS: opus: blind review WRITTEN in full (this file, below) BEFORE the codex leg was
            dispatched, so nothing in it was reframed by what codex said.
      codex: RAW OUTPUT CAPTURED VERBATIM in this file, under its own heading, BEFORE the
             first finding was verified. One run only; no run was discarded.
             Leg session id 01a0c916-fce3-7b80-9273-d2239a21d3ee, read back out of the
             transcript rather than asserted. Its own header records the settings the leg
             actually ran on: model `gpt-5.6-terra`, reasoning effort `xhigh`, sandbox
             read-only, approval never.
             Verified before dispatch: codex-cli 0.153.4, and a throwaway `codex exec` echoed
             the fixed token CODEXPROBE-9f4c2e exactly
             (session 01a0c916-03f2-7482-b252-98eee5c10c03).
             DEVIATION FROM THE WRITTEN ROUTING, recorded because it reverses an instruction:
             `gpt-5.6-sol` is 400-blocked on this ChatGPT tier TODAY -- "The 'gpt-5.6-sol'
             model is not supported when using Codex with a ChatGPT account"
             (session 01a0c915-9922-7e42-a4b1-cef32c5b89fe). The host's configured model
             `gpt-5.6-terra` dispatches, so the leg ran on that. The effort flag and the
             model were separate ARGV tokens ahead of the positional prompt, never embedded
             in the prompt string, and the header above is what confirms they took effect.
             SCRATCH PATHS, named because a scratch file does NOT discharge the capture step:
               prompt      <scratchpad>/codex-leg-prompt.txt
               raw output  <scratchpad>/codex-leg-raw.txt
               runner log  <scratchpad>/../tasks/bgjly3dy3.output
             A durable copy of the full 14,475-line transcript also sits beside this report at
             docs/ba-vote-off-review-2026-09-22-codex-leg-transcript.txt.
             Scope given: the same six attack surfaces, and none of the opus findings.
CONFIRMED: C1 (blocker, both legs), C2, C3, C4 (major), C5, C6, C7 (minor). Cull: opus 12 raw
           -> 6 verified, 6 refuted; codex 6 raw -> 4 verified, 2 refuted; merged 18 raw, 12
           after dedup -> 6 verified, 6 refuted. The per-leg findings O1-O6 and the refutations
           R1-R6 stand below as written, unedited, and C1-C7 are the merged set.
OUTSTANDING: nothing this leg can settle. Q1 is the one open question and it is the operator's
             to answer: whether D581 is meant to reverse the 2026-09-12 gate result. C7 needs
             two `!docs/` lines in `.gitignore`, handed over rather than applied because this
             review was told to change no config file.
```

**Subject.** Package `ba-vote-off`, base `c6b91cb8`, merge `d138f098`, current main `ce11bef1`.
Plan and frozen contract: `tasks/ba-vote-off-2026-09-22.md`. Decisions D581, D582, D585.

**One-line verdict from this leg alone: fix-first, and the blocker is not in the code.** The code
does exactly what the plan says. The plan's operator-facing claim about what the deploy does is
measured against a regime production does not run, and against the regime it does run the change
**adds** thirty emits and moves the emitted population from no measurable 60-minute follow-through
to a significant fade.

---

## How this leg measured

Every number below came from a read-only driver in the session scratchpad that imports
`scripts/score_ledger_output.py` and adds two regimes the script does not have. Nothing in the repo
was edited. Window `--since 2026-08-25`, 5,023 episodes, the same window and loader the package used.

| regime | what it is | anchors | conviction met | emits | 60 min with-side |
|---|---|---|---|---|---|
| `shipped` | scorer's baseline: fade OFF, filing ON | 5011 | 848 | 560 | -0.42 (z -5.8, 506) |
| `ba_off` | scorer's arm: event dropped upstream | 5011 | 544 | 324 | -0.30 (z -3.0, 288) |
| `ba_flip_promoted` | scorer's arm: PROMOTED flipped, fade OFF | 5011 | 885 | 595 | (identical set to `prod_now`) |
| **`prod_now`** | **production TODAY: fade ON, filing ON** | 5011 | 885 | 595 | **-0.01 (z -0.1, 530)** |
| **`prod_after`** | **production AFTER the rebuild: fade ON, filing OFF** | 5011 | 519 | 324 | **-0.30 (z -3.0, 288)** |

Emit-set comparisons, as sets of `(instrument, side, at)` and not as counts:

| pair | only-left | only-right | shared |
|---|---|---|---|
| `ba_off` vs `prod_after` | 0 | 0 | 324 |
| `ba_flip_promoted` vs `prod_now` | 0 | 0 | 595 |
| `shipped` vs `prod_now` | 241 | 276 | 319 |
| `shipped` vs `ba_off` | 239 | 3 | 321 |
| **`prod_now` vs `prod_after`** | **301** | **30** | **294** |

Anchor keys, `ba_off` vs `prod_after`: 873 only-`ba_off`, 873 only-`prod_after`, 4138 shared.

**Every count above is GATE-level, not what a trader receives**, because `replay_regime` calls
`emission_check(side, at, enabled=True)` directly and never applies the emission budget. So I
measured the delivered level too, and it changes the conclusion rather than softening it.

### What actually reaches a trader

`EpisodeEmitter` allows `max_emissions_per_session` (default 3, `ledger.py:85`) per product per
killzone session, counted from persisted rows
(`src/booksmart/signals/episode_emission.py:159-192`, wired at `main.py:3553`). The budget key is
the product ROOT symbol plus a `DDMMYY`+session prefix (`episode_emission.py:286-292` passing
`get_product_for_symbol(...).root_symbol` into `count_signals_for_session`, whose docstring at
`repository.py:276-286` states the per-product scope). I replayed both production arms and applied
exactly that key, in time order. **Measured:**

| arm | gate-level emits | delivered after the budget | 60 min with-side, delivered |
|---|---|---|---|
| `prod_now` (production today) | 595 | **146** | **+0.21 T3 (z +1.4) on 138** |
| `prod_after` (after the rebuild) | 324 | **60** | **-0.58 T3 (z -1.7) on 50** |
| the signals the deploy ADDS | +30 | **+31** | **-1.18 T3 (z -2.5) on 25** |

Three things follow, and the third is the one no gate in the package could have produced.

- **The delivered population's follow-through changes sign.** Today's delivered signals run
  **+0.21** with the side over 60 minutes; after the rebuild they run **-0.58**. The whole decision
  was taken on the gate-level statistic, where both arms are negative and `ba_off` merely looks less
  bad than a baseline that is not production.
- **The signals the deploy adds are the worst in the set**, at **-1.18 T3 (z -2.5) on 25**: a
  statistically significant adverse excursion, not noise around zero.
- **The budget makes the change NON-MONOTONE, so "fewer emits" does not mean "a subset".** At the
  gate the 30 additions were all ES. At the delivered level there are 31 and they span **ES 25, NQ 4
  and GC 2**, because removing 301 gate-level emits frees budget slots that other signals then
  occupy. The deploy therefore puts new signals in front of traders on **all three products**, not
  one. Any reasoning of the form "this can only reduce what we send" is unsound here.

*Labels:* the table is **measured**, on the same loader, window and scoring functions the package
used. The two small-n rows are real: 50 and 25 scored anchors, z -1.7 and z -2.5. The budget model
is **mechanism**, matching the emitter's key exactly; it approximates a persisted-row count with a
replayed one, which is the standard the package's own instrument already uses.

---

## Findings

### O1 [blocker] The deploy's before-state was measured on a regime production does not run, and against the real before-state this change ADDS emits and ADDS fade

`tasks/ba-vote-off-2026-09-22.md:187-188` states the deploy's expected effect:

> The expected effect is the `ba_off` column above, which is FEWER emits (324 against 560), so it
> does not trip the standing flag on anything that makes the system more active.

560 is the `shipped` regime. `shipped` is **not** production. Every regime in the scorer runs with
`fade_promoted_break_accept=False` — that is `shipped_configs()` at
`git show ce11bef1:scripts/score_ledger_output.py:92-103`, and the package's own D585 comment at
`:93-95` says so in terms: *"Fade off and filing on"*. Production runs with the fade **on**.

I did not take that from the plan. **Measured on all three running containers, 2026-09-22**, since
this one premise is what the whole finding rests on:

```
=== booksmart-booksmart-1 / -es-1 / -nq-1 (identical on all three) ===
ES fade=True file_ba=FIELD_ABSENT thr=0.4
GC fade=True file_ba=FIELD_ABSENT thr=0.36
NQ fade=True file_ba=FIELD_ABSENT thr=0.32
```

Three things that settle at once. The fade is on, so `shipped` is not production. `file_break_accept`
is **absent from the deployed image**, which independently confirms the change is not live and that
production today files the type unconditionally, i.e. it is exactly my `prod_now`. And the
thresholds are the ones my replay used, so the arms are calibrated to the live system rather than to
a template that might have drifted.

A second live read closes the "is any of this actually sent?" objection:
`ES/GC/NQ emission_enabled=True max_per_session=3` on all three. Emissions are **on**, and the
budget is the 3 I modelled, so the 31 added delivered signals are signals a trader receives.

So the true comparison is not 324 against 560. It is:

- **before: 595 emits**, follow-through **-0.01 T3 (z -0.1) on 530** — no measurable fade;
- **after: 324 emits**, follow-through **-0.30 T3 (z -3.0) on 288** — a significant fade;
- **delta: -301 emits and +30 emits**, not a uniform reduction.

Three consequences, each independently load-bearing.

**(a) The answer to attack question 1 is yes, measured.** Losing the veto makes the system emit
MORE in 30 places. They are all ES, 22 SHORT and 8 LONG, every one of them confirmed by a
LOADING_AGGRESSIVE episode, and their own 60-minute follow-through is **-0.12 T3 (z -0.4) on 28** —
no edge, slightly negative -- and at the DELIVERED level, after the per-session budget, the
additions number 31, span all three products, and run **-1.18 T3 (z -2.5) on 25**, which is
significantly the wrong way. The mechanism is the one
`tests/episodes/test_ledger.py:1067` pins by name: an INVALIDATED BREAK_ACCEPT files on its own
side with a negative weight, which both lowers conviction and blocks the fresh confirmation via
`_fresh_confirmation`'s `against` clause (`ledger.py:507-509`). Silence the type and the veto goes
with the vote, so an emit that was blocked goes through. The package **knows** this — the test name
is `test_an_invalidated_break_accept_no_longer_vetoes_by_default` — and the plan reports the
aggregate as "FEWER emits" without ever counting the added ones.

**(b) The change reverses the result of the gate the operator delegated, without re-running that
gate's decision rule.** `tasks/operator-rulings.md:6033-6041` records the 2026-09-12 delegation and
the rule it was taken under: *"The regime whose emits carry the most with-side excursion decides; a
tie keeps shipped."* Over the regimes that keep every product emitting, that rule picked
BREAK_ACCEPT flipped on PROMOTED, which is D565, which is what production runs. Under the same rule
applied to this window, `ba_flip_promoted` at -0.00 beats `ba_off` at -0.30. D581 picks the loser of
the ruled comparison. That may still be the right call for reasons outside the statistic — a
contrarian vote on a detector with no measured direction is doctrinally uncomfortable, and 8.62's
own heading says the flip *"removes the fade without adding an edge"*, i.e. it is a wash rather than
a win — but the plan does not make that argument, and no premise in the table compares the two.

**(c) Premise 1 supports D565, not D581.** Premise 1 says the detector's BREAK_ACCEPT rows are a
uniform fade. A type whose episodes reliably fade is evidence **for** filing it on the opposite side
(the flip) and **against** filing it on its own side. It is not evidence for discarding it. Premise
3 then says *"this change does not fix the ledger's fade; it removes one contributor to it"* — and
the measurement says removing it makes the fade of the surviving population worse, from -0.01 to
-0.30. Premise 3's mechanism claim is not wrong, it is just not the claim that matters; the one that
matters is untested.

**Why the earlier reviews could not catch this.** The vacuity audit, the mutation matrix and contract
check 5 all run **inside** the scorer's regime set. Contract check 5 verifies that `shipped` and
`ba_off` reproduce to the digit — which they do, and which is exactly the property that makes the
instrument trustworthy and the conclusion wrong, because both arms share a fade setting production
does not. This is the composition failure a per-phase review is structurally unable to see: each
phase is correct against its own reference, and the reference is not production.

**Suggested fix (reporting, not code).** Add two rows to the Premises table with the `prod_now` /
`prod_after` figures and the -301/+30 split, label them **measured** with the driver that produced
them, and state in OPEN that the deploy moves the emitted population from -0.01 to -0.30 on the
60-minute statistic and adds 30 ES emits. Then either (i) record explicitly that the operator's
ruling to stop the type voting outranks the with-side rule of 2026-09-12, as a decision with its
reason, or (ii) put the `ba_flip_promoted` versus `ba_off` comparison back in front of the operator
before the rebuild. The code needs no change for either.

---

### O2 [major] DECIDED-6's "same semantics" is an emit-set coincidence in one window, recorded as a mechanism

`tasks/ba-vote-off-2026-09-22.md:278-279` justifies extending the guard from "does not vote" to
"does not reach the ledger at all":

> The replay's `ba_off` regime drops the event before the ledger sees it, which is the same
> semantics, and ledger 8.62 and 8.67's `ba_off` numbers are the entire evidence base for the
> ruling.

It is not the same semantics, and the difference is visible in the instrument itself.
`scripts/score_ledger_output.py:131` is:

```python
side = event.side if seen is None else ledger.filing_side(seen)
```

For `ba_off` the event is dropped, so `seen is None`, so the regime evaluates the event's **own**
side. For production after the rebuild the event is not dropped — it is silenced inside
`_signed_weight` — so `filing_side` runs, and with the fade on a PROMOTED BREAK_ACCEPT returns the
**opposite** side. The two regimes evaluate different sides for the same event.

Measured: 873 anchors of 5011 (17.4%) exist in one and not the other, in both directions. The emit
sets are nevertheless identical at 324. So the claim is **true as an observation about emits in this
window** and **false as a mechanism**, which is precisely the one-row-one-claim-one-label failure
the repo's own Premises rule was written for. A reader who carries "same semantics" forward will
reason about a future window, a different product, or a config with the fade off, and be wrong.

Probe, reproducing `runner.py:712-713` verbatim under the shipped default
(`file_break_accept=False`, `fade_promoted_break_accept=True`):

```
LONG BREAK_ACCEPT PROMOTED    -> filed LONG=0.00 SHORT=0.00 | runner marks side=SHORT
LONG BREAK_ACCEPT INVALIDATED -> filed LONG=0.00 SHORT=0.00 | runner marks side=LONG
LONG BREAK_ACCEPT EXPIRED     -> filed LONG=0.00 SHORT=0.00 | runner marks side=LONG
```

**Suggested fix.** Reword DECIDED-6 to the claim the evidence supports: the two arms produce an
identical emit set over this window despite evaluating different sides on 17% of anchors, and label
it **observed**. Note that the identity is a property of the window, not of the design.

---

### O3 [major] A scorer test went vacuous under the new default, and no gate in the package could see it

`tests/scripts/test_score_ledger_output.py:62-74`,
`test_the_fade_flag_replays_what_the_flip_transform_scored`. It builds its two `LedgerConfig`s by
hand, setting `conviction_threshold` and `fade_promoted_break_accept` only. Before `76bbc7f6` there
was no `file_break_accept` field, so BREAK_ACCEPT was always filed and the test compared real
contributions. After `76bbc7f6` both arms default to `file_break_accept=False`, so **neither arm
files a BREAK_ACCEPT at all** — and BREAK_ACCEPT is the only thing the test exists to compare.

Measured with the test's own fixture stream (one STOP_RUN_RECLAIM plus three BREAK_ACCEPT events):

```
file_break_accept in that test's configs: False
sides   : ['SHORT', 'SHORT', 'SHORT', 'LONG'] == ['SHORT', 'SHORT', 'SHORT', 'LONG']
convict : [0.1, 0.0977, 0.0955, 0.0]
with filing ON it would be: [0.1, 0.1977, 0.1432, 0.0]
```

`[0.1, 0.0977, 0.0955, 0.0]` is the pure decay of the single STOP_RUN_RECLAIM. The two arms agree
because both are empty. The test is green, it asserts something true, and it pins nothing.

**Why every gate missed it.** The vacuity audit flips `file_break_accept` (mutant M2) and reports
tests whose verdict depends on the flag. This test's verdict does **not** depend on the flag: with
filing on, the faded config and the flip transform still agree, so it passes either way. The audit
measures dependence on the flag; the defect is that the test's *content* collapsed while its
*verdict* stayed invariant. That is outside the instrument by construction, and it is the direct
answer to attack surface 6.

`74bc6e3f` repaired three fixtures of exactly this shape and missed this one. Premise 10a points at
a **different** test (`test_score_ledger_output.py:54-59`, which asserts on `weight_for` under the
`shipped` regime and does fail loudly), and D585's repair to `shipped_configs()` does not reach this
test because it builds its configs itself.

**Suggested fix.** Add `file_break_accept=True` to both configs at
`tests/scripts/test_score_ledger_output.py:62-74`, the same one-line arrange the package applied in
three other places. Assertions unchanged.

**I ran the repair rather than proposing it**, because a suggested fix that reds the suite is worse
than the defect:

```
AS SHIPPED (file_break_accept defaults False)
  sides       : ['SHORT','SHORT','SHORT','LONG']   (assertion PASS)
  convictions : [0.1, 0.0977, 0.0955, 0.0]
  got == flip : True                               (assertion PASS)
  -> the test PASSES, and it is VACUOUS (no BREAK_ACCEPT weight in either arm)

WITH THE SUGGESTED REPAIR (file_break_accept=True)
  sides       : ['SHORT','SHORT','SHORT','LONG']   (assertion PASS)
  convictions : [0.1, 0.1977, 0.1432, 0.0]
  got == flip : True                               (assertion PASS)
  -> the test PASSES, and it is EXERCISING BREAK_ACCEPT
```

Both assertions still hold and the comparison is restored. Note the tell for anyone re-checking
this later: the vacuous convictions `[0.1, 0.0977, 0.0955, 0.0]` are the pure decay curve of a
single contribution, so a replay test whose convictions only ever decay is filing nothing.

---

### O4 [major] The composition of the three fixture repairs leaves the shipped default untested at the runner seam, and that seam is where the cross-side path lives

Taken one at a time the three repairs in `74bc6e3f` are legitimate. Each is an ARRANGE edit, which
D497 explicitly rules is not change-detector evidence, and I checked that every assertion is
unchanged in all three:

| file | what moved | assertions |
|---|---|---|
| `tests/episodes/test_episode_runner.py:2876-2879` | `_arming_runner` helper gains `file_break_accept=True` | unchanged |
| `tests/scripts/test_replay_ledger.py` `test_replay_conviction_matches_hand_computed_decay` | `LedgerConfig(file_break_accept=True)` | unchanged |
| `tests/signals/test_episode_emission.py:1010-1019` | `_faded_emission` builds `LedgerConfig(file_break_accept=True)` | unchanged |

The defect is in the composition. `_arming_runner` is the shared helper, and it backs the only two
tests that cover the runner's BREAK_ACCEPT path:

- `test_a_promoted_break_accept_is_evaluated_on_the_case_it_fades` (`test_episode_runner.py:3210`),
  asserting `[c["side"] for c in checks] == ["SHORT"]` and `armed.decision.side == "SHORT"`;
- `test_an_expired_break_accept_is_evaluated_on_its_own_side` (`:3229`).

Both now run with `file_break_accept=True`. `tests/episodes/test_episode_runner.py` contains exactly
one occurrence of `file_break_accept` in the whole file, so there is **no** runner test on the
shipped default. The new D581 block (`tests/episodes/test_ledger.py:1012-1127`) is ledger-level and
never touches the runner.

What is therefore untested is precisely the behaviour production will run after the rebuild.
`src/booksmart/episodes/runner.py:709-724` calls `filing_side` **outside** `observe`:

```python
try:
    self.ledger.observe(event)
    side = self.ledger.filing_side(event)
except Exception:
    ...
    return
seen = self._ledger_pending.get(side)
```

`filing_side` (`ledger.py:346-354`) consults only `fade_promoted_break_accept` and never
`file_break_accept`, so a silenced PROMOTED BREAK_ACCEPT still marks the opposite side pending, and
`_flush_ledger` (`:726-784`) then runs `changelog`, `emission_check`, `_store_gate_decision` and
`_arm` on a side the event contributed nothing to. `emission_check` **spends** a confirmation, and
the docstring at `ledger.py:442-445` says spending ignores `enabled`. So the silenced episode has a
side effect on emission state.

This is not a latent bug — the replay models it faithfully (see the Refuted section, R4) and the
measured +30 in O1 already includes it. It is a **coverage hole created by this package**: the
package changed the default, moved every test of the affected seam off the default, and added no
test on it.

**Suggested fix.** One test on the runner at the shipped default: feed a PROMOTED BREAK_ACCEPT to a
runner built with the default `LedgerConfig`, and assert the `episodes.emission_check` log still
names `SHORT` while no `EpisodeArmed` is published and no contribution reaches either case. It pins
that the cross-side evaluation is deliberate and harmless rather than accidental, and it is the arm
that would fail if someone later "simplified" `runner.py:713` to `event.side` or moved the
`filing_side` call inside `observe`.

---

### O5 [minor] `shipped` in the scorer no longer names what ships, and the plan reads it as production

D585's line is correct on its own terms and I tried to break it and could not: pinning
`file_break_accept=True` in `shipped_configs()` is what keeps the eight regimes meaning what they
meant when 8.62 and 8.67 were written, and without it five of the eight would stop varying the type
they exist to vary (premise 10). Keeping the instrument still while the subject moves is the right
call.

The residue is naming. After this package, the regime called `shipped` describes neither the shipped
code (which no longer files the type) nor production (which has the fade on). It describes a
configuration that will never run anywhere again. The comment at `:93-95` says "each regime keeps
the definition it was scored under", which is accurate but reads as an implementation note; nothing
at the point of use warns a future reader that `shipped` is a historical reference frame. O1 is what
happens when someone reads it as production.

**Suggested fix.** Either rename the regime to `scored_baseline` / `pre_d565`, or extend the comment
to one sentence that says plainly: this regime is the 2026-09-12 reference frame, it is not what
production runs, and production today is reproduced by `ba_flip_promoted`. The second is cheaper and
does not break the reproducibility of the recorded tables.

---

### O6 [minor] Ledger 8.67's mechanism sentence is true only with the fade off

`docs/market-dynamics-ledger.md` section 8.67 carries, as a *mechanism* paragraph, that "a dropped
event still evaluates the side it would have filed on". With `fade_promoted_break_accept=False` —
the scorer's setting — that is right. With the fade on, which is production, a dropped PROMOTED
BREAK_ACCEPT is evaluated on its **own** side by the scorer while the live runner evaluates the
**opposite** one. Same defect as O2, one document further on, and the ledger is the durable record,
so the wrong generalisation outlives the plan.

**Suggested fix.** Qualify the sentence with the config it holds under. One clause.

---

## Refuted (attacks I made that did not survive)

**R1. M4 is genuinely equivalent.** I tried to falsify the claim that moving the BREAK_ACCEPT guard
above the EXPIRED check is unobservable. Case analysis over
`git show ce11bef1:src/booksmart/episodes/ledger.py:549-557`: the only inputs that reach both guards
are BREAK_ACCEPT events with verdict EXPIRED, and both orderings return `None` for them; every other
input is decided by exactly one guard, whose behaviour is order-independent. `_signed_weight` has no
side effects, so there is no ordering-visible state. There is no observable difference, on any
verdict, with the flag either way. **The claim stands.**

**R2. The new changelog test is not a change detector and cannot pass vacuously.** I attacked
`test_a_silenced_break_accept_never_reaches_the_changelog`
(`tests/episodes/test_ledger.py:1103-1127`) on both of D497's axes and it survives both.

- *Sensitivity.* It kills M3 (the zero-weight mutant) through the right seam: a zero-weight
  contribution still appends to the pending list and `changelog` renders the pending list via
  `_describe` (`ledger.py:512-520`), so the episode type would appear in the line while every
  conviction assertion in the file stayed green. The test asserts on the emitted line, which is what
  a human reads — the seam the user observes, not the line the code sits on.
- *Vacuity.* `assert "BREAK_ACCEPT" not in line` would pass vacuously if the changelog stopped
  naming types at all. It cannot: `test_the_changelog_reproduces_the_worked_examples_arithmetic`
  (`:237-252`) asserts the exact string
  `"STOP_RUN_RECLAIM PROMOTED at 3400 (+0.10), ..."`, so a refactor that dropped type names fails
  there first and loudly. That is the positive control this assertion needs, and it exists.
  `assert line is not None` with a message closes the other vacuity route.
- *Resilience.* `assert "decay" in line` is the only wording coupling, and it is not new: the word
  is already pinned by a whole-string equality at `:280-283`
  (`"long case 0.05, down from 0.10: decay (-0.05)"`). A wording change breaks that test first, so
  the new test adds no coupling the file did not already have.

I note, and do not raise as a finding of this package, that `:247-252`'s whole-string changelog
assertion is itself the shape D497 warns about. It is pre-existing and out of scope under the
surgical-changes rule: mentioned, not a work item.

**R3. `74bc6e3f`'s commit message is accurate.** I suspected the claim "`filing_side` runs in both,
so the fade's side logic stays compared there" was false, on the reasoning that `observe` returns
early at `ledger.py:356-361` and never reaches `filing_side`. It is true: both `_drive_by_hand`
(`tests/scripts/test_replay_ledger.py:94`) and `replay_ledger.replay` (`:186`) call `filing_side`
outside `observe`, exactly as the runner does. My objection was wrong.

**R4. The replay's safety claim holds, and an existing validator is why.** `replay_regime`'s
docstring (`scripts/score_ledger_output.py:115-117`) claims "an evaluation with nothing newly filed
cannot emit, so the emit set is not inflated by it". I attacked it with this path: an INVALIDATED
contribution blocks a fresh confirmation via `_fresh_confirmation`'s `against` clause; if the
negative is pruned below epsilon while the older positive is still inside the freshness window, the
block lifts and a later evaluation with nothing newly filed emits. The attack fails —
`LedgerConfig.__post_init__` at `ledger.py:171-185` computes `smallest` as the minimum base weight
**multiplied by `invalidated_fraction`** and raises if it would be pruned inside
`freshness_window_s`, naming this exact failure mode and citing D457. The path is closed by
construction and was closed before this package. Defaults: half-life 1800 s, freshness window 900 s,
epsilon 0.005.

**R5. The anchor-cadence divergence does not move the emit set.** I predicted the 873-anchor
difference between `ba_off` and `prod_after` would change which emits fire. Measured: the emit sets
are byte-identical, 324 shared, zero in either alone. My prediction was wrong; the divergence is
real and O2 records it as what it is, an anchor-level difference with no emit-level consequence in
this window.

**R6. The near-zero follow-through of the production arm is not a new result.** I initially framed
`prod_now` at -0.01 as a new measurement. It is on record:
`docs/market-dynamics-ledger.md` section 8.62 already carries
`| ba_flip_promoted | 514 (779) | ... | -0.00 (z -0.0, 464) | ... |` from 2026-09-12, and that
section's own heading says filing an accepted break for the other side "removes the fade without
adding an edge". What survives as new is narrower and is what O1 rests on: that `ba_flip_promoted`
reproduces production's emit set **exactly**, that the plan used `shipped` as the operator-facing
baseline instead, and the +30 / -301 split.

---

## Open questions (neither confirmed nor refuted)

**Q1. Whether D581 is intended to reverse the 2026-09-12 gate result.** That ruling
(`tasks/operator-rulings.md:6033-6059`) delegated the BREAK_ACCEPT call and fixed the decision rule
as most with-side excursion, under which `ba_flip_promoted` wins and `ba_off` loses. D581 chooses
`ba_off`. Nothing in `tasks/ba-vote-off-2026-09-22.md`, `docs/work-inventory.md`'s D581/D582/D585
rows, or the rulings register says whether the operator was shown that comparison. I cannot settle
from the files whether this is a deliberate override on doctrinal grounds or an artefact of
comparing against `shipped`. It is the question O1(b) turns on and it is the operator's to answer.

**Q2 is CLOSED, measured, and it did not go the way I expected.** I asked whether the
per-session budget absorbs the added emits. It does not: it amplifies them. See "What actually
reaches a trader" above. Delivered signals fall 146 to 60, the delivered follow-through flips from
+0.21 to -0.58, the 31 added delivered signals run -1.18 (z -2.5), and the additions spread from one
product to three because the budget makes the change non-monotone. Modelling the budget needed no
change to the instrument, only a read-only driver that reuses its scoring functions.

---

## What I verified, and what I did not

**Ran, this leg:** a read-only regime driver over 5,023 episodes producing every figure in the table
above, including set-level emit and anchor comparisons and a per-product/side/confirmation breakdown
of the 30 added emits; a runner-seam probe reproducing `runner.py:712-713` verbatim on all three
verdicts; a vacuity probe on `test_the_fade_flag_replays_what_the_flip_transform_scored` printing its
convictions with the flag off and on; the D484 three-part toolset probe.

**Read at a fixed revision:** `src/booksmart/episodes/ledger.py` whole,
`src/booksmart/episodes/runner.py:709-784`, `scripts/score_ledger_output.py:76-140`, the D565 and
D581 test blocks, the three repaired fixtures, `tests/episodes/test_episode_runner.py:2860-2880` and
`:3200-3245`, the plan's Premises table and OPEN section, `tasks/operator-rulings.md:6004-6060`, and
ledger sections 8.62 and 8.67.

**Deliberately not re-run**, because the task states they already passed and re-running proves
nothing new: the full suite, ruff, the six-mutant matrix, the vacuity audit, contract check 5.

**Also ran, against the LIVE system rather than the repo:** `docker exec` into all three product
containers, reading `fade_promoted_break_accept`, `file_break_accept` and `conviction_threshold`
through the image's own `load_episodes_config`. All three agree: fade True, `file_break_accept`
absent, thresholds GC 0.36 / ES 0.40 / NQ 0.32. That independently confirms premise 4, confirms the
change is not deployed, and confirms my two production arms are calibrated to the live system.

**Could not check:** whether the operator saw the `ba_flip_promoted` versus `ba_off` comparison
(Q1). That is the only thing left open, and it is the operator's to answer rather than mine.


---

# CODEX LEG, RAW OUTPUT, VERBATIM

Captured before any finding from either leg was verified, per the council rule. Unedited.

- **Model:** `gpt-5.6-terra` at `-c model_reasoning_effort=xhigh`, `--sandbox read-only`,
  codex-cli 0.153.4. Single run, exit 0, 177,535 tokens.
- **Why not `gpt-5.6-sol`:** it is 400-blocked on this ChatGPT tier today. Recorded in the status
  block with the session id of the refusal.
- **Prompt:** the six attack surfaces, the commit range, the eight changed files, and the list of
  gates already passed. It was given NONE of the opus findings.
- **Full transcript**, all 14,475 lines including every command it ran:
  `docs/ba-vote-off-review-2026-09-22-codex-leg-transcript.txt`. What follows is the leg's own
  report; the transcript is the process behind it.

## Codex interim summary, printed mid-run

```
| Review slice | Result |
|---|---|
| Veto / activation | Verified a concrete path from an INVALIDATED BREAK_ACCEPT to an additional arm; the task’s own new test encodes it. |
| Replay composition | Verified that the `ba_off` scorer and live runner choose different evaluation cases for a silenced promoted BREAK_ACCEPT. |
| Fade regressions | Found one score-script D565 test whose two compared configs now both disable filing, so it no longer exercises the fade contribution. |
| M3 / M4 | Continuing only to confirm whether either is a real gate issue rather than a refuted candidate. |
hook: PreToolUse
```

## Codex final report

codex
## Final gate: BLOCK

Cull count: 6 raw candidates → 4 verified findings → 2 refuted.

| Severity | Finding | Tried to refute / suggested fix |
|---|---|---|
| **Blocker** | The default-off guard creates an activation-increasing path that the operator has not explicitly accepted. `file_break_accept=False` removes INVALIDATED BREAK_ACCEPT from the contradiction set (`76bbc7f6:src/booksmart/episodes/ledger.py:551-558`). The task’s own new test proves the difference: default-off emits after the invalidation, while filing-on vetoes it (`74bc6e3f:tests/episodes/test_ledger.py:1067-1100`). The runner deliberately batches same-cycle resolutions before arming, so this is reachable on the live path, not merely a direct-ledger artifact (`d138f098:tests/episodes/test_episode_runner.py:3018-3122`). | I tested the “fewer emits in aggregate” rationale against the actual semantic arm. It does not refute a concrete extra-emission path; it only reports a net historical result. Do not rebuild/deploy until the operator explicitly accepts removal of the invalidation brake. Otherwise retain INVALIDATED BREAK_ACCEPT as a veto while suppressing promoted filing, then remeasure the new regime. |
| **Major** | `ba_off` is not semantically identical to post-rebuild live routing. With D565 still enabled, the live runner observes the silenced event, then marks `filing_side(event)`—the opposite side for a promoted BREAK_ACCEPT (`76bbc7f6:src/booksmart/episodes/runner.py:712-724`, `76bbc7f6:src/booksmart/episodes/ledger.py:346-354`). The scorer’s upstream-drop branch instead evaluates the event’s own side (`76bbc7f6:scripts/score_ledger_output.py:128-135`). | I tried to reduce this to harmless cadence. A dropped event alone cannot provide a new confirmation, but the two paths still visit different cases and can change `conviction_met`, decision logging, and the measured arm’s meaning. Choose one canonical behavior: either make the runner use the scorer’s dropped-event routing, or score the actual default-off/fade-on runner semantics. Add event-level parity over `(side, conviction_met, emit)` before relying on `ba_off` as the deployment projection. |
| **Major** | The D565 score-script regression test was silently weakened. Both compared configs now inherit `file_break_accept=False` (`d138f098:tests/scripts/test_score_ledger_output.py:62-74`; default at `76bbc7f6:src/booksmart/episodes/ledger.py:99`). Thus neither branch files a BREAK_ACCEPT contribution; equality proves only equivalent no-ops, not the fade/flip equivalence its name claims. | I checked the two repaired fixtures: the replay-conviction and signal-narrative fixtures explicitly enable filing. This scorer test does not. Set `file_break_accept=True` in both test configs and assert a non-zero faded contribution as well as equality. |
| **Minor** | D585 correctly preserves the historical scoring instrument, but `shipped` no longer means what production will do after rebuild. It force-overrides both fade and filing (`76bbc7f6:scripts/score_ledger_output.py:92-103`), while the command’s output identifies only the fade regime and never prints the forced filing mode (`:207-213`). | The code comment and plan explain the intent, so this is not a logic defect. Rename the regime to a pre-D581 baseline, or print `file_break_accept=True; historical baseline, not post-deploy production` and add an explicitly named post-D581 regime. |

Refuted candidates:

- **M4:** equivalent. Reordering the BREAK_ACCEPT-disabled and EXPIRED predicates changes no state; both return `None` before lookup, filing, pruning, or logging (`76bbc7f6:src/booksmart/episodes/ledger.py:551-554`).
- **M3 changelog seam:** non-vacuous. The test forces a real decay line, and a `0.0` mutant would append BREAK_ACCEPT to pending evidence before `changelog` renders it, failing the absence assertion (`64e04ded:tests/episodes/test_ledger.py:1103-1127`; `76bbc7f6:src/booksmart/episodes/ledger.py:372-374,407`).

Open question: the historical frequency of the blocker’s same-cycle “enough positive evidence plus INVALIDATED BREAK_ACCEPT” shape is not established here. That affects expected rate, not whether the newly enabled path exists.

---

# CONSOLIDATED COUNCIL VERDICT

Written after both legs were on disk. Every finding below, from either leg, was re-verified against
the code and the runtime before it was kept.

## Verdict

**FIX-FIRST / BLOCK. Do not rebuild and deploy this as it stands.** Both legs ran and both reached
the same verdict independently: opus "fix-first, and the blocker is not in the code", codex
"Final gate: BLOCK". Neither leg's blocker is a defect in the shipped code, which does exactly what
the plan says. Both are defects in the *evidence the decision rests on*, and they point the same way.

## Cull

| leg | raw | verified | refuted |
|---|---|---|---|
| opus | 12 | 6 | 6 |
| codex | 6 | 4 | 2 |
| **merged** | **18, 12 after dedup** | **6** | **6** |

Six of the eighteen were duplicates: all four codex findings map onto opus findings, and both codex
refutations map onto opus refutations. The four-way overlap is the useful signal here, because the
legs were blind to each other and reached the same four by different routes.

## Findings, merged and attributed

| id | source | severity | finding |
|---|---|---|---|
| C1 | **both** | **blocker** | Losing the veto adds signals, and the deploy's before-state was measured on a regime production does not run |
| C2 | **both** | major | `ba_off` is not the post-rebuild live routing, and the parity check fails on two of three fields |
| C3 | **both** | major | A scorer test went vacuous under the new default |
| C4 | opus | major | No runner test covers BREAK_ACCEPT on the shipped default |
| C5 | **both** | minor | `shipped` no longer names what ships, and the tool never prints that filing is forced |
| C6 | opus | minor | Ledger 8.67's mechanism sentence is true only with the fade off |
| C7 | opus | minor | Both gate reports are currently gitignored |

---

### C1 [both] [blocker] The veto loss adds signals, and the deploy was measured against the wrong before-state

**Codex found the mechanism and said it could not size it.** Its words: "the historical frequency of
the blocker's same-cycle 'enough positive evidence plus INVALIDATED BREAK_ACCEPT' shape is not
established here. That affects expected rate, not whether the newly enabled path exists."

**The opus leg sized it, and the answer is that it matters.** Measured over `--since 2026-08-25`,
5,023 episodes, on the live thresholds read out of the running containers:

| | gate-level emits | delivered after the 3-per-session budget | 60 min with-side, delivered |
|---|---|---|---|
| production today | 595 | 146 | **+0.21 T3 (z +1.4) on 138** |
| production after the rebuild | 324 | 60 | **-0.58 T3 (z -1.7) on 50** |
| what the deploy ADDS | +30 | **+31** | **-1.18 T3 (z -2.5) on 25** |

So the answer to attack question 1, "is there any path where losing the veto makes the system emit
MORE?", is **yes, on all three products, and the added signals are the worst in the set.**

Three things neither leg had alone:

- **The plan's baseline is not production.** `tasks/ba-vote-off-2026-09-22.md:187-188` reports the
  expected effect as "FEWER emits (324 against 560)". 560 is the scorer's `shipped` regime, which
  runs `fade_promoted_break_accept=False`. Verified against the live system, not the plan: all three
  product containers return `fade=True`, `file_break_accept` **FIELD_ABSENT**, thresholds GC 0.36,
  ES 0.40, NQ 0.32, `emission_enabled=True`, `max_per_session=3`. Production today is 595, not 560,
  and the field's absence independently confirms the change is not yet live.
- **The decision statistic changes sign at the level that reaches a trader**, from +0.21 to -0.58.
  Every figure the decision was taken on is gate-level. The instrument says so itself:
  `scripts/score_ledger_output.py:212` prints "the session cap is downstream".
- **The change is not monotone, so "fewer emits" does not imply "a subset".** At the gate the
  additions are 30, all ES. Delivered they are 31, spanning ES 25, NQ 4, GC 2, because removing 301
  gate-level emits frees budget slots that other signals then occupy.

**Codex's independent reachability argument holds and is worth keeping**: the runner batches
same-cycle resolutions before arming, so the veto loss is reachable on the live path rather than
being a direct-ledger artefact (`d138f098:tests/episodes/test_episode_runner.py:3018-3122`).

**Adjudicated remedies, strongest first.**

1. **Do nothing, and justify moving at all.** Production's delivered follow-through is **+0.21
   today** and the deploy takes it to -0.58. Under the repo's own rule that a reason for not doing
   work is a load-bearing claim, the burden is now on the change. This is the option the measurement
   favours and neither the plan nor either leg had proposed it.
2. **Codex's option: keep INVALIDATED BREAK_ACCEPT as a veto, suppress only the PROMOTED filing,
   then remeasure.** This removes the +31 directly and keeps the contradiction brake. Two caveats
   the operator needs: `ba_off` does not model it, so it needs a new scored regime before it can be
   compared; and a negative contribution is still "contributing a side", so it arguably departs from
   the ruling's plain words and is an operator call, not a coding one.
3. **Ship as built, with the numbers above recorded and accepted.** Legitimate only as an explicit
   decision, because it knowingly moves the delivered statistic from +0.21 to -0.58.

Whichever is taken, the Premises table needs rows for the production arms and the -301/+31 split,
labelled **measured**, and the OPEN section's "FEWER emits" sentence is wrong as written.

---

### C2 [both] [major] `ba_off` is not the post-rebuild live routing, and the parity check fails on two of three fields

Both legs found the same seam independently. `scripts/score_ledger_output.py:131` is
`side = event.side if seen is None else ledger.filing_side(seen)`: for `ba_off` the event is dropped,
so the regime evaluates the event's **own** side. Production silences the event inside
`_signed_weight` instead, so `filing_side` still runs
(`76bbc7f6:src/booksmart/episodes/runner.py:712-724`,
`76bbc7f6:src/booksmart/episodes/ledger.py:346-354`), and with the fade on a PROMOTED BREAK_ACCEPT
routes to the **opposite** side.

**Codex asked for event-level parity over `(side, conviction_met, emit)` before `ba_off` is relied
on as the deployment projection. The opus leg ran exactly that, and it fails on two of the three:**

| field | `ba_off` | `prod_after` | parity |
|---|---|---|---|
| side (anchor keys) | 873 unique | 873 unique, 4138 shared | **FAILS** |
| conviction_met | 544 | 519 | **FAILS** |
| emit | 324 | 324, set-identical | passes |

So the plan's DECIDED-6 claim that dropping upstream "is the same semantics" is **true as an
observation about emits in this window and false as a mechanism**, which is the one-row-one-claim
failure the repo's Premises rule exists to catch. Runner probe, reproducing `runner.py:712-713`
verbatim on the shipped default:

```
LONG BREAK_ACCEPT PROMOTED    -> filed LONG=0.00 SHORT=0.00 | runner marks side=SHORT
LONG BREAK_ACCEPT INVALIDATED -> filed LONG=0.00 SHORT=0.00 | runner marks side=LONG
LONG BREAK_ACCEPT EXPIRED     -> filed LONG=0.00 SHORT=0.00 | runner marks side=LONG
```

**Fix.** Reword DECIDED-6 to the claim the evidence supports and label it **observed**. If `ba_off`
is to keep standing in for the deploy, add the post-D581 regime (fade on, filing off) to the scorer
so the projection is measured rather than argued.

---

### C3 [both] [major] A scorer test went vacuous under the new default

`tests/scripts/test_score_ledger_output.py:62-74`,
`test_the_fade_flag_replays_what_the_flip_transform_scored`. Both legs found it independently. Its
two configs set `conviction_threshold` and `fade_promoted_break_accept` only, so after `76bbc7f6`
both inherit `file_break_accept=False` and neither arm files a BREAK_ACCEPT at all. The two sides
agree because both are empty.

Measured, and the tell is worth remembering: the vacuous convictions `[0.1, 0.0977, 0.0955, 0.0]`
are the pure decay curve of one contribution, so a replay test whose convictions only ever decay is
filing nothing. With the repair they read `[0.1, 0.1977, 0.1432, 0.0]`.

**Why no gate caught it.** The vacuity audit flips the flag and reports tests whose verdict depends
on it. This test's verdict is invariant under the flag in both its vacuous and its meaningful state,
so it is outside that instrument by construction. This is the direct answer to attack surface 6.
`74bc6e3f` repaired three fixtures of exactly this shape and missed this one; premise 10a points at
a different test; D585's repair to `shipped_configs()` does not reach it because it builds its own
configs.

**Fix, and I ran it rather than proposing it:** set `file_break_accept=True` in both configs. Both
assertions still pass and the comparison is restored. **Adopt codex's addition too**, namely also
assert a non-zero faded contribution and not only equality, because equality alone is what let the
test go vacuous silently, and it would do so again.

---

### C4 [opus] [major] No runner test covers BREAK_ACCEPT on the shipped default

Individually the three fixture repairs in `74bc6e3f` are legitimate: each is an ARRANGE edit, which
D497 rules is not change-detector evidence, and every assertion is unchanged in all three. The
defect is in their composition.

`_arming_runner` (`tests/episodes/test_episode_runner.py:2876-2879`) is the shared helper, and it now
sets `file_break_accept=True`. **All six** BREAK_ACCEPT runner tests route through it, verified one
by one: `:3018`, `:3062`, `:3091`, `:3151`, `:3210`, `:3229`. `file_break_accept` appears exactly
once in that whole file. So there is no runner test on the shipped default.

The sharpest instance, and it is the same test codex cited as its reachability evidence:
`test_a_contradiction_on_the_same_bar_close_does_not_arm_on_the_promotion` (`:3018`) exists to pin
the veto, and it now runs under a configuration production will not have. Under the new default its
scenario arms. The behaviour is pinned at ledger level (`tests/episodes/test_ledger.py:1067`) and
nowhere at the runner, which is where the batching and the cross-side routing both live.

**Fix.** One test: feed a PROMOTED BREAK_ACCEPT to a runner built on the default `LedgerConfig`, and
assert the `episodes.emission_check` log still names `SHORT` while nothing is filed to either case
and no `EpisodeArmed` is published. It pins that the cross-side evaluation is deliberate, and it is
the arm that fails if someone later "simplifies" `runner.py:713` to `event.side`.

---

### C5 [both] [minor] `shipped` no longer names what ships, and the tool never prints that filing is forced

D585 itself is correct and I tried to break it and could not: forcing `file_break_accept=True` in
`shipped_configs()` is what keeps the eight regimes meaning what they meant when ledger 8.62 and
8.67 were written, and without it five of the eight would stop varying the type they exist to vary.

The residue is that `shipped` now describes a configuration that will never run anywhere.
**Codex's added detail is verified:** `scripts/score_ledger_output.py:213` prints "the D565 fade is
off in every regime; ba_flip_promoted reproduces it" and never mentions that filing is forced on, so
the tool's own output tells a reader about one override and not the other. C1 is what happens when
someone reads `shipped` as production.

**Fix.** Extend `:213` to name both overrides, or rename the regime to a pre-D581 baseline and add an
explicitly named post-D581 one. The first is cheaper and keeps the recorded tables reproducible.

---

### C6 [opus] [minor] Ledger 8.67's mechanism sentence is true only with the fade off

`docs/market-dynamics-ledger.md` section 8.67 carries as **mechanism** that "a dropped event still
evaluates the side it would have filed on". That holds with `fade_promoted_break_accept=False`, the
scorer's setting. With the fade on, which is production, the live runner evaluates the opposite
side. Same defect as C2, one document further on, and the ledger is the durable record, so the wrong
generalisation outlives the plan. **Fix:** qualify the sentence with the config it holds under.

---

### C7 [opus] [minor] Both gate reports are currently gitignored

`git check-ignore -v` returns `.gitignore:93:docs/*` for **both**
`docs/ba-vote-off-review-2026-09-22.md` and
`docs/ba-vote-off-review-2026-09-22-codex-leg-transcript.txt`. The repo's own rule requires a gate
report to be written to a *tracked* file, with the matching `!docs/` negation, precisely because a
report that exists nowhere durable is the failure that cost two full gates on
`docs/heatmap-poc-plan.md`. There are already 257 such negations.

This is handed over rather than done, because `.gitignore` is a config file and this review was told
to change none. The two lines needed, near the other negations:

```
!docs/ba-vote-off-review-2026-09-22.md
!docs/ba-vote-off-review-2026-09-22-codex-leg-transcript.txt
```

**Dispatching session's note, 2026-09-22, and it is not the reviewer's.** C7 is applied for the
report and deliberately NOT for the transcript, so one of the two lines above is absent by decision
rather than by oversight. `scripts/hooks/pre-commit` refuses the transcript: `check_encoding` finds
mojibake on 31 added lines, and the hook's prescribed byte round trip does not apply here, because
the file is only PARTLY double-encoded. Measured: `body.decode("utf-8").encode("cp1252")` raises on
`⚠️` at line 8528, which is a warning glyph this review itself wrote and which is correct
UTF-8, while the damaged region is unrelated skill documentation the leg's terminal captured. A
blanket re-encode would therefore repair third-party noise by corrupting the review's own prose.

Tracking it would mean editing a capture until it passes a gate, and an edited capture is no longer
a capture. The loss is bounded, which is why this is a decision and not a risk: the codex leg's
report is reproduced verbatim in this file under `# CODEX LEG, RAW OUTPUT, VERBATIM`, nothing here
cites the transcript by line, and it stays on disk at the path above, untracked. Recorded as D588.

---

## Disagreements between the legs

**There were none on substance, which is itself worth stating rather than glossing.** All four codex
findings map onto opus findings, both codex refutations match opus refutations, and the two legs
reached the same verdict from different directions. The differences are of kind, not of conclusion:

| point | opus | codex | adjudication |
|---|---|---|---|
| the blocker | quantified: wrong before-state, delivered statistic flips +0.21 to -0.58, +31 added | qualitative: an activation path the operator has not accepted, frequency not established | **Both, merged.** Codex's framing is the decision-rights argument, opus's is the size. Codex's open question is closed by opus's measurement. |
| remedy | do nothing, or record and accept | keep INVALIDATED as a veto, suppress PROMOTED filing, remeasure | **Codex's is the better constructive option** and is kept as remedy 2 under C1, with the caveat that it needs a new scored regime and is an operator call. |
| C2's fix | reword the claim | add event-level parity before relying on `ba_off` | **Both.** Codex named the check; opus had already run it, and it fails on two of three fields. |
| C3's fix | set the flag | set the flag **and** assert a non-zero contribution | **Codex's is stronger** and is adopted. |

## Where the legs agreed on a refutation

Both legs independently tried to break **M4** and could not: reordering the BREAK_ACCEPT guard and
the EXPIRED check changes no observable state, since both return `None` before any lookup, filing,
pruning or logging. **M4 is equivalent by construction. The implementer's claim stands.**

Both legs independently attacked `test_a_silenced_break_accept_never_reaches_the_changelog` and both
cleared it. It is sensitive at the right seam (a zero-weight mutant still reaches the pending list
that `changelog` renders), it has a positive control that stops the absence assertion going vacuous
(`tests/episodes/test_ledger.py:237-252` asserts the changelog does name episode types), and its one
wording coupling is already pinned by an exact-match test at `:280-283`, so it adds none.
**The test is sound on both of D497's axes.**

## Open questions

**Q1 [opus].** Whether D581 is meant to reverse the 2026-09-12 gate result. That ruling
(`tasks/operator-rulings.md:6033-6059`) delegated the BREAK_ACCEPT call and fixed the decision rule
as most with-side excursion, under which `ba_flip_promoted` wins and `ba_off` loses. D581 picks the
loser of the ruled comparison. Nothing in the plan, the D-rows or the register says whether that
comparison was ever put in front of the operator. This is the question C1 turns on and it is the
operator's to answer, not a coding decision.

## What the council verified

**Ran:** a read-only regime driver over 5,023 episodes producing every figure above, including
set-level emit and anchor parity and a per-product breakdown of the additions; a capped replay
applying the real emission budget key (product root plus DDMMYY and killzone, matching
`episode_emission.py:286-292` and `repository.py:276-286`); a runner-seam probe reproducing
`runner.py:712-713` on all three verdicts; a vacuity probe on the scorer test with the flag off and
on, including the proposed repair; `docker exec` into all three live product containers reading the
episode config through the image's own loader; the D484 three-part toolset probe; and the codex leg
itself at xhigh, verified to dispatch with a fixed-token echo before it was relied on.

**Read at fixed revisions:** the eight changed files, `runner.py:709-784`,
`score_ledger_output.py:76-140` and `:198-221`, `episode_emission.py`, `repository.py`, the plan's
Premises and OPEN sections, `tasks/operator-rulings.md:6004-6060`, and ledger 8.62 and 8.67.

**Deliberately not re-run**, because the task states they passed and re-running proves nothing new:
the full suite, ruff, the six-mutant matrix, the vacuity audit, contract check 5.

**Not checked:** Q1 above. Both legs reviewed the merged tree, and neither attempted a deploy nor
any write to the repository beyond these two report files.

---

## Revision drift, re-checked at close

Two sessions share this working tree, so the revision this review cites is not necessarily
the tip by the time it is read. Re-measured at the moment this file was finished:
`main` has advanced **13 commits** past `ce11bef1`, and `ce11bef1` is still an ancestor of
`HEAD`, so nothing was rewritten. **Zero of those 13 touch any of the eight reviewed files**,
and `git status --porcelain` over those paths is clean, so every line number cited here still
resolves and the findings stand against current main unchanged. Resolve a citation with
`git show <sha>:<path>` rather than by opening the working copy.
