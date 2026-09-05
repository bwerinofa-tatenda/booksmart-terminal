# Signal option work, 2026-09-06

Options O1, O2 and O7, plus the O9 audit.
Implementation of the three options the operator took from the council
(`tasks/signal-council-2026-09-05.md` §5.2), plus the O9 reachability audit that council
ruled had to run before anything under the construction assessment is touched.

## STATUS

**STATUS:** IN PROGRESS. The O9 audit is done and it found a live defect, §1. O1 not started.
**LAST UPDATED:** 2026-09-06, after the O9 audit returned.
**DONE:**
- O9 reachability audit, §1. The path observer produces nothing on any mech signal, measured.
- Peer-session crossover read and its two load-bearing claims re-verified by me, §2.
  Report `docs/signal-review/2026-09-05/peer-session-crossover.md`.
**NEXT:** nothing is running. Start O1, whose ATR half is the first thing to build.
**DECIDED:**
- The O9 audit runs against the CODE and the live record, not against the peer session's
  documents, so the two are independent and can disagree. They did: §2.
- O7's remaining work is the READ half on the emission path, not persistence. §2.2.
**OPEN:**
- Whether `_path_observer_active` is True in the running processes. It does not change §1's
  conclusion, which holds under both branches, but it decides the shape of the fix.
- Which session the operator means on O9. The peer session holds nothing on it, §2.3.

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
