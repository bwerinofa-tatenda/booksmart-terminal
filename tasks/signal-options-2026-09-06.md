# Signal option work, 2026-09-06

Options O1, O2 and O7, plus the O9 audit.
Implementation of the three options the operator took from the council
(`tasks/signal-council-2026-09-05.md` §5.2), plus the O9 reachability audit that council
ruled had to run before anything under the construction assessment is touched.

## STATUS

**STATUS:** IN PROGRESS. Two design legs are RUNNING. The O9 audit and the ATR premise are settled,
§1 and §3. The premise doctrine is committed and pushed.
**LAST UPDATED:** 2026-09-06, in the turn the design legs were dispatched.
**DONE:**
- O9 reachability audit, §1. The path observer produces nothing on any mech signal, measured.
- Peer-session crossover read and its two load-bearing claims re-verified by me, §2.
  Report `docs/signal-review/2026-09-05/peer-session-crossover.md`.
- The ATR premise, §3. The nightly prediction of 2026-08-24 is confirmed, and it is one of two
  populations. O1's original framing rested on a sample 150 times smaller than the real one.
- The premise-audit doctrine the operator asked for, `38b34f53`: a `## Premises` table required by
  `opus-planner`, audited by both plan reviewers, `diagnose` Phase 0 for the record search, and the
  rule restated at `AGENTS.md` lines 21 and 50.
- The design brief, `tasks/signal-design-brief-2026-09-06.md`.
**NEXT:** wait for both design legs, then adjudicate their disagreements TO THE OPERATOR rather than
averaging them. Dispatched 2026-09-06, both reading commit `38b34f53`, both blind to each other:

| leg | agent | reports to |
| --- | --- | --- |
| Opus 5 at max | `opus-planner`, output shape overridden to the brief's | `docs/signal-review/2026-09-06/design-opus.md` |
| Fable 5.1 at xhigh | `fable-plan-reviewer`, reframed from review to design | `docs/signal-review/2026-09-06/design-fable.md` |

  Scope given to both: the three design questions in the brief and nothing else. They decide what
  should be true, not how to build it, so neither returns a plan.
  Whether either got far enough to leave anything behind: `ls docs/signal-review/2026-09-06/`.
  Their findings cite lines against `38b34f53`, so resolve a citation with
  `git show 38b34f53:<path>` rather than by opening the working copy, which will have moved.
**DECIDED:**
- The Fable leg runs on `fable-plan-reviewer` for THIS session only. `.claude/agents/fable-designer.md`
  is written and tracked and is the right home for it, but the agent list is fixed at session start,
  so it does not resolve until the next session. `fable-plan-reviewer` pins the ruled model and
  effort exactly, `claude-fable-5-1` at `xhigh`; only its instructions are wrong, and the dispatch
  prompt overrides them. Use `fable-designer` next weekend.
- The O9 audit runs against the CODE and the live record, not against the peer session's
  documents, so the two are independent and can disagree. They did: §2.
- O7's remaining work is the READ half on the emission path, not persistence. §2.2.
- Design runs as a two-leg blind council on the design questions only: Opus 5 at max, Fable 5.1 at
  xhigh, adjudicated to the operator; one Opus max run then turns the settled design into the
  plan; `fable-plan-reviewer` reviews that plan. Operator ruling 2026-09-06.
- Implementation tier is split rather than blanket: O2 at `high`, O1 and O7 at `xhigh`. The plan
  restates this in its Risks section or the escalation does not happen.
**OPEN:**
- Whether `_path_observer_active` is True in the running processes. It does not change §1's
  conclusion, which holds under both branches, but it decides the shape of the fix.
- Which session the operator means on O9. The peer session holds nothing on it, §2.3.
- What causes the daytime null-ATR population, §3.3. Two days at 1.2% against 20% to 36% on every
  other day. This is an input to O1's design, not a blocker on starting it.

## 2. The peer session, and two corrections to what I told the operator

### 2.1 The deploy is NOT held. It ran on 2026-09-04, and I said otherwise

**Measured:** image `booksmart-booksmart` created `2026-09-04T17:47:43Z`; the three product
containers, the watchdog, the bridge and caddy all created `2026-09-04T17:48:2xZ`. So the peer
session's `src/` work and migration 0044 are **live**, and nothing of theirs is waiting.

I read the `DEPLOY:` line in their STATUS block, which says the operator held the deploy, and
repeated it. Three lines above it, in the same block, their own DONE records the deploy landing
with the image timestamp, and I had already quoted that timestamp to myself while reading. The
stale line is theirs; repeating it without checking the block it sits in is mine. **The
consequence matters more than the error: O1, O2 and O7 do not queue behind a held deploy**, so
the deploy argument for merging the two sessions is withdrawn.

### 2.2 O7 is a READ-half problem on the emission path, not a persistence one

There are two snapshot mechanisms under one label, and I had collapsed them:

| | fields | destination | carries `trend_1h` |
| --- | --- | --- | --- |
| `SynthInputs` (`mech_inputs.py`) | 22 | `staging_mech_directives.inputs_json`, migration 0044 | **yes**, `mech_inputs.py:346` |
| `EmissionDecision` snapshot (`emission.py:59-72`) | 12 | `signal_attempts.decision_json` | **no** |

And `trend_1h` is **not** unused: the directive synthesizer already consumes it at
`mech_directive.py:420-421`. What cannot see it is the **emission score**, because `trend_1h` is
not an `EmissionInputs` field at all, and `_SNAPSHOT_FIELDS` only stores what is already there
(`emission.py:56-58` says so).

So O7 as the council framed it, *confirm coverage and let history accumulate*, is wrong. The
persisted snapshot is already complete and live. The remaining work is threading the trend into
the score, which is a live emission-path behaviour change and needs red-before-green, not a
column and not a wait.

### 2.3 O9: the peer session holds nothing on it

The reader searched the whole D504 lineage, about 19 commits, plus `tasks/fix-plan-2026-08-20.md`,
for the construction assessment, the menu, the eligible set, `build_construction_menu`,
`_recipe_stops` and `placement_path`, and found no hits. **A search returning zero is weak
evidence and is not proof of absence**, so this is recorded as "not found where I looked" rather
than as "does not exist". The operator's belief that a neighbouring session was fixing this is
either about a different session or about work that was discussed and never written down.

### 2.4 Carried from the reader, NOT verified by me

DE-53 closed with its premise inverted; DE-52 and DE-54 revised the same day against a held-out
cross-validation showing **negative** skill; DE-55 blocked as written and still not runnable.
If the negative-skill result holds it strengthens the council's lifecycle answer, which said only
that directional sources measure near null out of sample. It is the reader's claim and carries
the reader's evidence bar until I run it.

`docs/prompt-hash-provenance.md` is **not** a peer artifact. My dispatch brief asserted it was.

## 1. The O9 audit: the construction assessment's evidence collector is dead

**The council's O9 was "audit or delete the construction assessment, whose eligible set is
empty". The audit says the assessment cannot be judged either way, because the instrument that
was supposed to be judging it has been returning nothing.**

**Measured, on the review window's 76 rows** (`booksmart_data.signals`,
`generated_at > 2026-09-01T21:15:03Z`):

| | count |
| --- | --- |
| rows | 76 |
| carrying `placement_path` | **0** |
| whose `raw_response` contains an entry-zone line | **0** |
| whose `raw_response` is NULL (the 31 `EP` emissions) | 31 |

So all 45 constructed signals have a raw response, and **not one of them contains the line the
observer parses.**

**The mechanism, read from the code.** `_init_placement_path` (`orchestrator.py:4036`) is called
on every emission at `:1755` and immediately calls `_reparse_entry_zone_bounds(raw_response)`
(`:217`), which requires `_ENTRY_RE` at `:187` to match `^\s*ENTRY\s+ZONE\s*:\s*<price>`. On no
match it returns `None`, and `:4055-4056` then returns without attaching anything. The docstring
at `:4045` says this is deliberate: *"Best-effort: any failure leaves the signal without an
observer rather than dropping the emission (measurement inertness)."*

**Why it never matches, and this is the part that makes it structural rather than a bug in the
regex.** `raw_response` on a mech signal is not a rendered trade plan at all. Sampled from the
two most recent rows:

```
489 | <brief_directive>.regime: CONTINUATION_UP.bias: LONG.conviction: MODERATE.primary_p: 0.60...
488 | <brief_directive>.regime: CONTINUATION_DOWN.bias: SHORT.conviction: WEAK.primary_p: 0.45...
```

It is the directive block. The mech path replaced the LLM's trade-plan render, and
`_reparse_entry_zone_bounds` is still reading for the render. There is no entry-zone line to
find and there will never be one, so the failure is permanent rather than intermittent.

**What follows for O9.** The construction assessment is in `shadow` on all three products
(`config/profiles/{gc,es-draft,nq-draft}.yaml:22` and `:25`), which is the mode whose whole
purpose is to accumulate evidence for a later decision. It has accumulated none. The empty
eligible set the diagnosis reported is therefore **not** evidence that the assessment is inert:
it is a reading taken through a broken instrument, and the two are indistinguishable from the
outside. Deleting the assessment now, which is what O9 as originally framed proposed, would
remove a checkpoint on the grounds of a measurement that was never taken.

**What is NOT affected, and this is why the boundary the council drew holds.**
`_recipe_stops` (`orchestrator.py:3690`) calls `build_construction_menu` **unconditionally**,
with no mode check, and feeds `required_stop` into `plan_trade_geometry` at `:3761`. That is
live stop geometry on every signal. The dead half is the observer and the assessment; the
construction machinery itself is load-bearing today.

**Ranked hypotheses that were ruled out before the parse one was accepted**, so they are not
re-raised:

1. *The mode is legacy, so the observer never runs.* Refuted: all three profiles declare
   `archetype_construction: shadow`, and `main.py:3138-3145` builds `construction_params`
   whenever the mode is not legacy, so both halves of `_path_observer_active`
   (`orchestrator.py:485-487`) pass.
2. *The path is attached but never persisted.* Refuted by the same query: the 0 entry-zone
   lines mean the attach cannot have happened, so a persistence defect could not be the first
   cause. It remains possible as a second one and is untested.
3. *The regex is too strict.* Not the cause. A looser regex still has nothing to match, because
   the text is a directive block.

## 3. The premise under O1, settled before design starts

### 3.1 The prior claim, which was never checked

`tasks/step2-d377-d378-2026-08-24.md:376-382` predicted this, and said so as a prediction:

> `atr_points` should go NULL from about 21:00Z and stay NULL until about 01:45Z, on all three
> products, every night, independently of any restart.

Its reason: `_trailing_contiguous` needs 15 contiguous 15-minute buckets and looks back only
`(period + 3)` of them, so the empty 21:00Z CME maintenance hour must break the run. The file
records that the first chance to check it was the following morning. Nothing checked it, and the
review of 2026-09-05 assigned a different cause, feed lag, to the same symptom without looking for
this one.

### 3.2 Measured

`booksmart_data.signal_attempts`, 3,659 rows created on or after 2026-08-25, which is every row
since migration 0041 added the column.

Null rate by UTC hour, all three products pooled:

| hour | 00 | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| % null | 100.0 | 87.0 | 8.0 | 0.0 | 0.0 | 2.5 | 9.3 | 21.6 | 33.3 | 33.3 | 25.9 | 11.7 |

| hour | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| % null | 14.8 | 22.2 | 31.5 | 35.2 | 27.8 | 21.7 | 21.3 | 22.2 | 41.7 | no rows | 100.0 | 100.0 |

**Hour 21 returns no rows at all**, which is the maintenance break itself.

By product, and by product over daytime hours only (02 through 20):

| instrument | rows | null | % | day rows | day null | day % |
| --- | --- | --- | --- | --- | --- | --- |
| ESU6:CME | 1217 | 411 | 33.8 | 1013 | 214 | 21.1 |
| GCZ6:COMEX | 1226 | 388 | 31.6 | 1022 | 191 | 18.7 |
| NQU6:CME | 1216 | 404 | 33.2 | 1012 | 207 | 20.5 |

Daytime hours only, by date:

| date | 08-25 | 08-26 | 08-27 | 08-28 | 08-31 | 09-01 | 09-02 | 09-03 | 09-04 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| % null | 27.2 | 24.4 | 21.5 | 22.6 | 26.0 | 20.6 | **1.2** | **1.2** | 36.3 |

Row counts are flat across those days, between 331 and 340, so the denominator is not what moves.

### 3.3 Verdict: the prediction holds for one population and is not the whole cause

**Two populations, and only the first is structural.**

1. **Night, hours 22 through 01 UTC.** 591 of 612 attempts carry no ATR. 100% at 22, 23 and 00,
   87% at 01, cleared by 03. Every night, all three products. This is the predicted mechanism,
   **confirmed**, running about an hour later than the prediction's window.
2. **Day, hours 02 through 20 UTC.** 612 of 3,047 attempts, near 20% on every product. **This one
   is not structural**, and the discriminator is free: two consecutive days sit at 1.2% while every
   other day sits between 20.6% and 36.3%. A bucket-contiguity defect cannot switch off for two
   days and back on. Something changed on 09-02 and changed back on 09-04.

**The cause of the daytime population is OPEN.** Labelled *observed*, not *mechanism*: what is
measured is a rate and a step change in it, and no code has been read that forces either.

### 3.4 What this does to O1

O1 was framed on 8 null rows attributed to feed lag. The population is 1,203 null rows of 3,659,
and the dominant block of it is a nightly condition that has nothing to do with staleness.

Emission rate by window and by whether the attempt had an ATR:

| window | has ATR | attempts | emitted | % |
| --- | --- | --- | --- | --- |
| day | yes | 2435 | 86 | 3.53 |
| day | no | 612 | 29 | 4.74 |
| night | yes | 21 | 1 | 4.76 |
| night | no | 591 | 35 | 5.92 |

**64 of the window's 151 emitted signals, 42.4%, came from an attempt with no ATR, and 35 of the
36 night signals did.** So O1 as originally framed, fail closed when the tape is stale, deletes
about two fifths of signal volume and almost all overnight signals, for a condition that is mostly
not staleness. That is a different change from gating 8 rows, and the design has to answer it.

Null-ATR attempts also emit at a *higher* rate than attempts with an ATR, in both windows. Recorded
as **observed** over these counts. No mechanism has been read that would force it and the gap is
small.
