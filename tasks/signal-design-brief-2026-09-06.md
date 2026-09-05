# Design brief for three signal options, 2026-09-06

The options are O1, O2, and O7, as the 2026-09-05 council numbered them.

You are **one blind leg of a two-model design council**. Another model has the identical brief and
you will not see its answer, nor it yours. The caller adjudicates disagreements to the operator
rather than averaging them, so **a confident, defended, minority answer is worth more here than a
hedged consensus one**. Say what you would do and why. Where you are genuinely unsure, say that
too, and say what would settle it.

**Your job is the DESIGN, not the plan.** Do not write file lists, step orders, or test names. Those
come from a later run that turns the settled design into an implementable plan. What is wanted from
you is the set of decisions that run has to be handed.

## The rule that binds this brief

Every factual claim you make about the codebase or the running system carries one of three labels,
at the claim:

- **measured** - a command you ran, whose output is about the exact quantity claimed
- **mechanism** - a `file:line` that forces the claim, read by you in this run, not remembered
- **observed** - a pattern over N samples, worded as *"held on the N measured"*, never as
  "always" or "exactly"

An unlabelled claim is treated as unsupported. This brief exists partly because an unchecked premise
sent the last pass at O1 in the wrong direction, so the standard is not decoration.

## What is already settled, and must not be re-litigated

From the 2026-09-05 council (`tasks/signal-council-2026-09-05.md` §5.2) and the corrections in
`tasks/signal-options-2026-09-06.md` §2:

1. **O1 is two jobs, not one.** The ATR test measures the **bar** stream; the class A lag that
   motivated the option is on the **trade** stream. "The pipeline already computes the fact it
   needs" is false. Only the ATR half is in scope here.
2. **O2's whole-second sampling half is wrong as written.** The throttle keeps the **first** print
   of each exchange second, not the last. A terminal status frees no position, because the selector
   already excludes a full ladder. Only 5 of the 9 invalidated T3 winners have clean events.
3. **O7 is a READ-half problem.** `staging_mech_directives.inputs_json` already carries `trend_1h`
   and the directive synthesizer already consumes it at `mech_directive.py:420-421`. What cannot
   see it is the **emission score**, because `trend_1h` is not an `EmissionInputs` field.
   `emission.py:56-72` stores only what is already there. No new column. The council's framing of
   O7 as "confirm coverage and wait for history" is superseded.
4. **The construction path observer is dead** and the construction assessment has accumulated no
   evidence, `tasks/signal-options-2026-09-06.md` §1. The live half, `_recipe_stops` feeding
   `plan_trade_geometry`, is untouched by that and is load bearing today.

## The premise that changed since the council sat

Measured 2026-09-06 over `booksmart_data.signal_attempts`, 3,659 rows since migration 0041 added
the column. Full working in `tasks/signal-options-2026-09-06.md` §3.

| fact | label |
| --- | --- |
| 1,203 of 3,659 attempts carry no `atr_points`, 32.9% | measured |
| Hours 22 through 01 UTC: 591 null of 612. Hour 21 has no attempts at all, being the CME break | measured |
| Daytime hours 02 through 20: near 20% null on each of the three products | measured |
| Two consecutive days sit at 1.2% while every other day runs 20.6 to 36.3, on a flat denominator | measured |
| `_trailing_contiguous` needs 15 contiguous 15-minute buckets and looks back `(period + 3)`; `ATR_PERIOD` 14 and `ATR_BUCKET_MINUTES` 15 at `geometry.py:29-33`, so the horizon is about 3.5 hours, not one | mechanism, verify it yourself |
| 64 of the window's 151 emitted signals came from an attempt with no ATR, and 35 of the 36 overnight signals did | measured |
| Null-ATR attempts emit at a slightly higher rate than attempts with an ATR, in both windows | observed |

**The cause of the daytime population is OPEN.** The two clean days rule out a purely structural
explanation for it. Nobody has read code that forces either cause.

**The consequence, and it is why this brief exists:** O1 was framed on 8 null rows read as feed lag.
Fail closed on a missing ATR, as originally written, removes about two fifths of signal volume and
nearly all overnight signals, for a condition that is mostly not staleness.

## The three design questions

### Q1. What should the system do when the ATR is unavailable?

The original option was "fail closed on a stale tape". Given the measurement above, is that even the
right frame? Candidates to attack, and you are not limited to them:

- **A. Gate emission on a null ATR.** Costs the volume above. Is the lost volume worth losing?
- **B. Gate only when the null is attributable to staleness.** Requires separating the two
  populations at decision time, from something other than the nullness itself. Does such a signal
  exist, and where?
- **C. Repair rather than gate.** Make the ATR computable across the maintenance break, by skipping
  the empty bucket, widening the lookback, or changing what contiguity means. Then the nightly
  population disappears and the gate has far less to do. What breaks if the window is no longer
  contiguous?
- **D. Degrade rather than gate.** Geometry falls back to a non-ATR stop basis and the signal
  carries a marker. What is the fallback basis, and what does the marker change downstream?
- **E. Gate the geometry consumers, not emission.** Signals still emit; only the ATR-derived
  quantities are withheld or substituted.

Answer at least: which of these, why, what it costs, and what the overnight population specifically
should do, since it is the block that decides the volume answer.

### Q2. What is "terminal at T3", as a predicate?

The status half of O2 survived review; the sampling half did not. State the predicate exactly:
what condition, evaluated on what data, at what point in the lifecycle, makes a signal terminal.
Then say what changes as a result, given the settled finding that a terminal status frees no
position. If the honest answer is that it changes only the record and not behaviour, say so, and
say whether that is worth doing.

### Q3. Where does `trend_1h` enter the emission score?

It is available and consumed by the synthesizer today. It is absent from `EmissionInputs`. Decide:
does it enter as an input to the score, as a gate, as a tiebreak, or not at all? With what weight
or threshold, and derived how, given there is little out-of-sample history? What happens when it is
absent, and does that interact with Q1's answer, since "unavailable" is the same shape of problem?

**Say explicitly if you think one of these three should not be done.** The order O1, O2, O7 came
from the earlier council and is not protected.

## Sources

| path | what it is |
| --- | --- |
| `docs/signal-review/2026-09-05/diagnosis.md` | the review. §5 states O1 to O10. Read its corrections banner first |
| `tasks/signal-council-2026-09-05.md` §5 | the merged council verdicts and the four self-measured corrections |
| `tasks/signal-options-2026-09-06.md` | the O9 audit, the peer corrections, and §3, the premise above |
| `tasks/step2-d377-d378-2026-08-24.md` | where the nightly ATR prediction was first written, and never checked |
| `src/booksmart/signals/emission.py` | `EmissionInputs`, the score, `_SNAPSHOT_FIELDS` |
| `src/booksmart/signals/geometry.py` | ATR constants and `_trailing_contiguous` |
| `src/booksmart/ai/mech_directive.py`, `mech_inputs.py` | the synthesizer and the 22-field snapshot |

The database is reachable and you should use it:

```
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "..."
```

Run it from **PowerShell**, not Bash, because Git Bash rewrites container paths. Signals and
attempts are in the `booksmart_data` schema; detector output and bars are in `public`. Ask
`information_schema` which schema owns a table rather than guessing.

**Never open `.env.prod` or `.env.staging`** with any tool, and never run bare `docker compose
config`, which prints the file in full. Inspect variable names only, through a redacting `sed`.

## Toolset probe, first minute

A dead shell makes every check report false-clean, silently, because a passing check is empty
output. Probe with a **side effect**, never with `echo` alone: write a file with a token, then look
for the file. `Bash` and `PowerShell` are separate tools here; if one is dead, use the other.
PowerShell 5.1 has no `&&`, no `||` and no ternary, so chain with `;` and `if ($?) { }`. Put the
result in `TOOLS:` in your first write. A dead tool is not a reason to stop: reason from reading and
label every such claim analytic.

## Output

Write to the report path the caller names, **creating it with the status block before you
investigate** and appending as you go. A design that exists only in a context window dies in the
next compaction, which has already cost this project two full gates.

```
STATUS: in progress | complete
LAST UPDATED: <what you had just finished when you last wrote>
TOOLS: <what works and what does not>
DECIDED: <the questions you have answered so far>
OPEN: <what you could not settle, and what would settle it>
```

`STATUS: complete` is the last edit of the run. A file left at `in progress` is a correct state.

Then, in the file and in your reply:

1. **Answers**, one section per question, each with the decision, the reasoning, the cost, and what
   you rejected and why. A rejected option with its reason is worth as much as the chosen one.
2. **Premises**: a table of every factual claim you leaned on. Each row carries its label and the
   evidence behind it.
3. **Disagreements with this brief.** Anything in "what is already settled" that you believe is
   wrong, with the evidence. It is settled against the caller's measurement, not against yours.
4. **What would change your answer.** One line per decision.
