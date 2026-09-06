# O8: the episode dedup replay

STATUS: COMPLETE
LAST UPDATED: 2026-09-06
DONE: `b3f08b1b` harness (`scripts/replay_episode_dedup.py`), null arm reproduces the record exactly,
both pre-registered rules run and scored, 27-test guard at `tests/scripts/test_replay_episode_dedup.py`
with 16 of 16 mutants killed
NEXT: nothing. The verdict is REJECT for both rules; no production code was changed and none should
be changed on this result alone.
DECIDED: replay source is the recorded gate decisions, not a re-drive of `BiasLedger`; hold duration
for rule (ii) is 5 minutes; primary scoring anchor is the gate stamp
OPEN: none in this leg. The observation in the last section is for whoever plans next, not a verdict.

## The control, first

**PASSED** (**measured**). Run with dedup disabled, the replay reproduces all 31 actual emissions
exactly, with no row missing, none invented, and no level mismatch. The other arms are therefore
readable. Full detail, and a second control that pins the scorer separately from the emission set,
in `## 1. The null-arm control` below. This is stated here as well as there because the
pre-registration requires the control to be read before any verdict is; had it failed, this document
would report that and stop.

## Verdict

| Rule | Emissions | Total R | vs null | Bursts left | Verdict |
| --- | --- | --- | --- | --- | --- |
| null (production today) | 31 | +18 | - | 6 of 6 | control |
| (i) level-and-side dedup, 60 min, within T3 | 24 | +13 | -5 | 1 of 6 | **REJECT** |
| (ii) side-must-hold, 5 min | 31 | +16 | -2 | 5 of 6 | **REJECT** |

Both fail both clauses of the pre-registered rule
(`docs/signal-review/2026-09-06/o4-o8-preregistration.md:84-87`). Total R falls under each, and
neither reduces every burst to at most one emission. The two rules do not disagree, so no
recommendation between them is required; if one has to be named as the better of two rejects it is
**(i)**, which removes five of the six bursts against (ii)'s one, and loses more R doing it.

The R clause is anchor-sensitive and the burst clause is not. Under the alternative anchor in
`## Anchor sensitivity` both rules tie the null instead of falling, which would satisfy the R clause.
The verdict does not move, because the burst clause fails under every anchor: it is a statement about
emission times and levels, and no scoring convention touches it.

**The single most useful finding is not either verdict.** It is that the diagnosis's own claim about
rule (ii) is false. `docs/signal-review/2026-09-05/diagnosis.md:450-453` calls the side-hold rule
"the simpler rule" and says it "covers both". Measured, it covers one burst of six. A side-hold rule
can only ever see an opposite-side arm, and five of the six bursts are same-side repeats, so the rule
is structurally blind to them. The two rules are complements, not alternatives: (i) cannot touch the
opposite-side flip and (ii) cannot touch the same-side repeat.

## Method, and what each number means

Everything below is labelled **measured** (a command was run and its output is what is quoted),
**mechanism** (read off named source lines), or **observed** (a pattern in measured output, which is
weaker than either).

**The instrument.** `public.ledger_gate_decisions` records every `emission_check` the live ledger
ran, armed or refused, not only the ones that became rows (**mechanism**,
`src/booksmart/episodes/store.py` `record_gate_decision`, and `src/booksmart/episodes/runner.py`
`_flush_ledger` calls `_store_gate_decision` before `_arm`). The replay reads those armed decisions
and re-runs the delivery layer over them.

**Why the armed set is invariant under a delivery-layer rule, which is what makes this a replay and
not a reconstruction** (**mechanism**, `src/booksmart/episodes/ledger.py:428-429`): `emission_check`
advances `self._spent[side]` whenever `conviction_met and is_new`, before it returns, independent of
`enabled` and of everything downstream. The budget lives further out, in `EpisodeEmitter.build`'s
`issued >= self.max_per_session` (`src/booksmart/signals/episode_emission.py:171`), which reads a
count of persisted rows. So a rule applied where the budget is applied cannot change which
evaluations armed. It can only change which armed evaluations are spent on, and that is exactly the
freed-budget counterfactual.

**Population** (**measured**, one query, 2026-09-06):

```sql
select count(*) as rows, count(*) filter (where emit) as emit_true,
       count(*) filter (where enabled) as enabled_true, min(at), max(at)
from public.ledger_gate_decisions where at >= '2026-09-02' and at < '2026-09-05';
```

1053 gate decisions, 153 with `emit = true`, 1053 with `enabled = true`, spanning
2026-09-02 00:03:58Z to 2026-09-04 20:14:26Z, over 3 instruments. `enabled` is true on every row, so
the flag suppressed nothing in this window and the 153 are the whole armed population.

**122 of the 153 arms produced no emission, and that is the healthy case, not a fault.** A budget of
three per product per killzone means most arms are refused by design. The absence of a row for an
arm is what a working budget looks like; it is the population this leg exists to price, not evidence
of anything broken.

**Level recovery.** `ledger_gate_decisions` carries `fresh_type` and `fresh_age_s` but no
`level_price`, so the level is joined back from `public.pattern_episodes` on instrument, side,
`episode_type = fresh_type`, `verdict = 'PROMOTED'` and
`resolved_at = at - fresh_age_s` (**mechanism**: `_fresh_confirmation` admits only strictly positive
contributions, and only PROMOTED is positive). **Measured**: all 153 arms resolve to exactly one
level, 0 unjoinable and 0 with more than one candidate. **Measured**: all 153 armed rows have
`fresh_age_s = 0`, so the gate stamp and the confirming stamp coincide on every one of them and the
join key is exact rather than approximate.

**R, declared before the numbers.** Each emission's level is raced both ways at the product's T3
distance over 60 minutes from the anchor. R is +1 when the named side is reached first, -1 when the
opposite side is, and 0 for NEITHER, AMBIGUOUS, or UNSCORABLE. This is the EP scoring convention the
review already uses (`docs/signal-review/2026-09-05/scores.md:81`), and 60 minutes is the primary
horizon because the diagnosis's own EP headline is stated at 60 minutes. AMBIGUOUS and UNSCORABLE
are never folded into a denominator. **Measured**: T3 distances are GC 9.00, ES 7.50, NQ 56.25
points, from `t3_distance` in `src/booksmart/research/episode_outcomes.py`.

**Scoring anchor.** The gate decision stamp, uniformly, for every arm in every rule. A counterfactual
emission has no send time, so the only stamp every arm owns is the gate's. The consequence is
measured and reported in `## Anchor sensitivity` rather than assumed away.

**Budget allocation.** Keyed on the product root and `EpisodeEmitter.session_prefix(at)`, cap 3,
applied in time order, which is the emitter's own key (**mechanism**,
`src/booksmart/signals/episode_emission.py` `session_prefix`, and
`count_signals_for_session` at `src/booksmart/signals/repository.py:209-248`). No killzone crosses
midnight UTC (**mechanism**, `src/booksmart/killzones/scheduler.py` `session_start`), so the window
boundaries cut no session.

**Command.** Everything in this report comes from one run:

```
PYTHONPATH=src python scripts/replay_episode_dedup.py --since 2026-09-02 --until 2026-09-05 \
    --hold-min 5 --dedup-window-min 60
```

## 1. The null-arm control

**PASSED. The null arm reproduces all 31 actual emissions exactly, with no row missing, no row
invented, and no level mismatch** (**measured**).

The comparison is against `booksmart_data.signals` where `signal_code LIKE 'EP%'` in the same window,
matched on instrument, side and the confirming stamp, which is the emission payload's own join key
back to the episode. That query returns 31 rows (**measured**), the same 31 the review scored.
The harness prints:

```
=== null-arm control (31 rows in the record) ===
null arm reproduces all 31 emitted rows exactly
```

No rows differ. The replay is therefore readable and the other arms below are readable with it.

**A second, unasked control also passed, and it is worth recording because it validates the scorer
rather than the emission set.** Re-scored at each row's own `generated_at` instead of the gate stamp,
the null arm's 31 verdicts reproduce the 60-minute race column of
`docs/signal-review/2026-09-05/per-emission.md` row for row, for a total of R +12 (**measured**). So
the harness agrees with the already-published table when given the same anchor, and the two controls
between them pin the emission set and the scoring independently.

## 2. Verdict per rule

### Rule (i): at most one emission per hour, per side, per level within T3

Suppress an arm when an emission has already been **issued** for the same product and side within the
previous 60 minutes at a level within `t3_distance(product)`. Keyed on emissions issued rather than
on arms seen, deliberately: keying on arms would restart the clock at every refusal and turn a dedup
into a rolling blackout, which is a different rule from the one pre-registered. That distinction is
pinned by a test and by a mutant.

| Metric | Null | Rule (i) | Clause |
| --- | --- | --- | --- |
| Total R (gate anchor) | +18 | **+13** | FAIL, R falls by 5 |
| Emissions | 31 | 24 | |
| Mean R per emission | +0.581 | +0.542 | |
| Decided races | 28 | 21 | |
| Named side first | 23 of 28 (82.1%) | 17 of 21 (81.0%) | |
| Bursts remaining | 6 | **1** | FAIL, one burst survives |

**REJECT**, on both clauses.

The surviving burst is `NQ SHORT 09-03 13:33:56 @ 29249.75` and `NQ LONG 09-03 13:34:59 @ 29250.00`,
which is exactly the class I side flip. A per-side rule cannot see it, because the two emissions are
on opposite sides and the rule keys on side. The pre-registered burst definition is not per side
(`o4-o8-preregistration.md:85-86`), so this is a genuine failure of the clause and not a definitional
quibble.

**Why R falls is not that the freed budget was spent badly.** The suppressed rows scored 10 R over 15
emissions (0.67 each) and the newly admitted rows scored 5 R over 8 (0.63 each), which is close to
the same rate (**observed**). R falls mostly because the arm emits **seven fewer times**: after
deduplication several product-killzones simply ran out of admissible arms before spending three.
Total R is an unnormalised sum, so it charges a rule for volume. The mean-per-emission column is
given above so the reader can separate the two effects; on that column rule (i) is still slightly
worse than the null, so the conclusion does not turn on the choice.

### Rule (ii): the side must hold for 5 minutes before emitting

Suppress an arm on side S when the same product **armed** the opposite side within the previous 5
minutes. Read over arms rather than over emissions, because the flip the rule exists to catch is the
ledger changing its mind, and that happens whether or not the budget paid for the other side. Also
pinned by a test and a mutant.

**The hold duration, and how it was fixed.** 5 minutes. Two things chosen before any outcome was
known: it is the pre-registration's own burst window (`:85`), which is an anchor written before this
leg was dispatched and independent of anything measured here; and the observed opposite-side flip
intervals justify it. **Measured**, over the 153 armed decisions: 78 opposite-side flips, of which 39
fall within one hour, at these intervals in seconds:

```
22, 23, 63, 83, 178, 186, 197, 242, 265, 281, 303, 383, 419, 457, 493, 514, 585, 592, 625, 663,
686, 702, 705, 711, 718, 729, 739, 767, 882, 916, 952, 1243, 1256, 1431, 2199, 2205, 2306, 3023, 3500
```

A 5-minute hold covers 10 of the 39, including all four sub-90-second flips and the 63-second NQ
457/458 flip that class I names. **Disclosure, because the pre-registration is explicit that the hold
must not be picked by trying several and keeping the best**: 5 minutes was the harness default and is
the value the verdict is taken on. A grid over 2, 5, 10, 15 and 30 minutes was run afterwards and is
reported in `## Sensitivities` as a sensitivity only. It did not select the value, and it could not
have improved the verdict, because every entry on it fails the burst clause.

| Metric | Null | Rule (ii) | Clause |
| --- | --- | --- | --- |
| Total R (gate anchor) | +18 | **+16** | FAIL, R falls by 2 |
| Emissions | 31 | 31 | |
| Mean R per emission | +0.581 | +0.516 | |
| Decided races | 28 | 28 | |
| Named side first | 23 of 28 (82.1%) | 22 of 28 (78.6%) | |
| Bursts remaining | 6 | **5** | FAIL, five bursts survive |

**REJECT**, on both clauses, and the burst clause fails badly rather than marginally.

The rule did precisely what the diagnosis predicted on the case the diagnosis named, and nothing
else. It suppressed `NQ LONG 09-03 13:34:59 @ 29250.00`, the 63-second flip against the SHORT at
13:33:56, and it left the other five bursts untouched because they are same-side repeats with no
opposite-side arm in front of them.

**A second effect worth naming, because it limits what any hold rule can do here** (**observed**):
the rule also suppressed `NQ LONG 09-03 13:38:21 @ 29260.00`, and the freed budget immediately went
to `NQ LONG 09-03 13:38:59 @ 29260.00`, the same product, the same side and the same level, 38
seconds later. A backward-looking hold does not remove an emission, it postpones it by the residual
of the hold and then admits the next arm that clears. So the emission count is unchanged at 31.

## 3. The emissions the freed budget newly admits

This is the set a filter over the 31 rows cannot produce. None of these exists in any table; each is
an armed gate decision that the live budget refused because earlier duplicates had already spent it.

### Rule (i), the eight emissions newly admitted, worth +5

| Product side | Gate stamp (UTC) | Level | Conviction | 60-min race | R |
| --- | --- | --- | --- | --- | --- |
| ES LONG | 09-02 14:00:13 | 7655.75 | 0.7277 | UP | +1 |
| ES LONG | 09-02 14:11:57 | 7665.00 | 0.8036 | UP | +1 |
| ES LONG | 09-03 13:33:37 | 7717.00 | 0.7345 | UP | +1 |
| ES LONG | 09-03 13:48:43 | 7725.00 | 0.9489 | DOWN | -1 |
| NQ SHORT | 09-03 13:57:07 | 29363.25 | 0.3502 | DOWN | +1 |
| ES SHORT | 09-04 14:31:59 | 7732.00 | 0.4264 | DOWN | +1 |
| ES SHORT | 09-04 14:48:38 | 7723.00 | 0.5157 | DOWN | +1 |
| NQ SHORT | 09-04 15:02:46 | 29520.00 | 0.6033 | NEITHER | 0 |

**The freed budget goes to much higher-conviction arms** (**observed**): five of the eight sit above
0.50 and three above 0.72, against a null-arm range of 0.3259 to 0.5811. The single highest-conviction
emission in the whole replay, ES LONG at 0.9489, is one of these, and it is the one that lost. That
is one row and nothing should be built on it, but it is the direct counterexample to the intuition
that the budget is being wasted on low-conviction duplicates.

### Rule (i), the fifteen emissions suppressed, worth +10

| Product side | Gate stamp (UTC) | Level | 60-min race | R |
| --- | --- | --- | --- | --- |
| NQ SHORT | 09-02 03:15:58 | 29085.00 | NEITHER | 0 |
| GC LONG | 09-02 12:21:59 | 4380.00 | UP | +1 |
| ES LONG | 09-02 12:21:59 | 7650.00 | DOWN | -1 |
| GC LONG | 09-02 12:40:59 | 4380.00 | UP | +1 |
| GC LONG | 09-02 13:01:58 | 4381.00 | UP | +1 |
| GC LONG | 09-02 13:02:04 | 4383.90 | UP | +1 |
| ES LONG | 09-02 13:34:47 | 7649.25 | UP | +1 |
| ES LONG | 09-02 13:34:56 | 7650.00 | UP | +1 |
| GC LONG | 09-03 13:21:03 | 4536.00 | DOWN | -1 |
| ES LONG | 09-03 13:31:03 | 7710.25 | UP | +1 |
| ES LONG | 09-03 13:32:40 | 7710.75 | UP | +1 |
| NQ LONG | 09-03 13:38:21 | 29260.00 | UP | +1 |
| ES SHORT | 09-04 13:45:37 | 7744.00 | DOWN | +1 |
| ES SHORT | 09-04 13:48:53 | 7742.00 | DOWN | +1 |
| NQ SHORT | 09-04 14:26:25 | 29627.00 | DOWN | +1 |

Net: 8 admitted at +5, 15 suppressed at +10, and 31 - 15 + 8 = 24 emissions at R +13.

### Rule (ii), the two emissions it swaps

| Direction | Product side | Gate stamp (UTC) | Level | Conviction | 60-min race | R |
| --- | --- | --- | --- | --- | --- | --- |
| admitted | NQ LONG | 09-03 13:38:59 | 29260.00 | 0.4972 | UP | +1 |
| admitted | NQ LONG | 09-03 13:45:22 | 29299.75 | 0.5419 | DOWN | -1 |
| suppressed | NQ LONG | 09-03 13:34:59 | 29250.00 | 0.3328 | UP | +1 |
| suppressed | NQ LONG | 09-03 13:38:21 | 29260.00 | 0.4002 | UP | +1 |

Net: 31 - 2 + 2 = 31 emissions at R +16.

## 4. Per-burst breakdown

Keyed on the six bursts the null arm produces, so the columns are comparable. A burst is two or more
emissions within 5 minutes on levels within the product's T3 distance, which is the pre-registered
definition and is not per side.

| Burst (null arm) | Null | Rule (i) kept | Rule (ii) kept |
| --- | --- | --- | --- |
| GC LONG 09-02 13:01:58 @ 4381.00, 2 emissions | R +2 | 0, R 0 | 2, R +2 |
| ES LONG 09-02 13:31:59 @ 7646.25, 3 emissions | R +3 | 1, R +1 | 3, R +3 |
| ES LONG 09-03 13:30:21 @ 7708.25, 3 emissions | R +3 | 1, R +1 | 3, R +3 |
| NQ 09-03 13:33:56 @ 29249.75, 3 emissions, both sides | R +3 | 2, R +2 | 1, R +1 |
| ES SHORT 09-04 13:45:37 @ 7744.00, 2 emissions | R +2 | 0, R 0 | 2, R +2 |
| NQ SHORT 09-04 14:26:25 @ 29627.00, 2 emissions | R +2 | 1, R +1 | 2, R +2 |

**Every burst in the week was profitable.** All six carry positive R in the null arm, 15 R of the
null's 18 total, and the result does not come from one of them: the smallest contributes +2 and the
largest +3. This is the substance behind the diagnosis's own tradeoff note that the defect is the
shape of the output and not its direction. Deduplicating these bursts removes winning emissions, and
that is why both rules lose R rather than gaining it.

Two rows in the table look wrong and are not. Rule (i) keeps **zero** emissions from two bursts,
because the whole burst is a duplicate of an emission issued earlier and outside the burst, so the
burst has no first member to keep. The GC burst at 09-02 13:01:58 is suppressed against the GC LONG
issued at 12:10:59 at 4378.00, and the ES burst at 09-04 13:45:37 against the ES SHORT issued at
13:33:23 at 7746.25. **The first of those crosses a killzone boundary**: 12:10:59 is LONDON and
13:01:58 is NEW_YORK. Rule (i)'s 60-minute window is a wall-clock window and is not killzone-scoped,
while the budget it interacts with resets at every killzone. That asymmetry is a design detail
whoever plans this will have to settle, and it is not stated either way in the diagnosis
(**observed**). Rule (ii) never keeps more than the null, and it keeps every one of the null's
emissions in five of the six bursts, because it never looks at same-side arms.

## 5. The one-row guard

The metric here is a race verdict of +1, -1 or 0, so **no single row can carry more than 1 R** and the
O10 failure shape, where 8.05 of an 11.35 R gain sat in one signal
(`docs/signal-review/2026-09-05/diagnosis.md:478-479`), cannot occur by construction. The guard is
still reported in the form the pre-registration asks for, and it runs the other way here: dropping
the single most favourable contributor makes each result **worse**, because both deltas are already
negative.

| Rule | Delta R | Largest single contributor | Delta with it dropped |
| --- | --- | --- | --- |
| (i) | -5 | +1 | -6 |
| (ii) | -2 | +1 | -3 |

The REJECT is not an artefact of any one row. It would take five separate rows going the other way
to overturn rule (i) and two to overturn rule (ii).

## 6. Why the replay was required, measured

A filter over the 31 emitted rows, applying the same admission predicate without re-allocating the
freed budget, would have reported this (**measured**, same run):

| Rule | Filter over the 31 rows | Replay |
| --- | --- | --- |
| (i) | 16 emissions, R +8, 1 burst | 24 emissions, R +13, 1 burst |
| (ii) | 29 emissions, R +16, 5 bursts | 31 emissions, R +16, 5 bursts |

For rule (i) the filter understates the emission count by 8 and R by 5, which is 38% of the replayed
R. Those 8 emissions are the table in section 3 and they exist in no database.

**Rule (ii) is the more instructive line, because the filter and the replay agree on R and the
agreement is a coincidence.** The filter drops two emissions and admits nothing; the replay drops the
same two and admits two replacements scoring +1 and -1, which net to zero. An analyst running the
filter alone would have got the right total for rule (ii) and would have had no way to know it, and
would have been wrong by 38% on rule (i) with the same method.

## 7. Anchor sensitivity

The primary anchor is the gate stamp for every arm, because a counterfactual emission has no send
time. The actual 31 rows do have one, and the save lag between the two is large on some rows: it
ranges from 0.0 to **28.8 minutes** (**measured**), which reproduces the lag column of
`per-emission.md`. Six of the 31 rows race differently under the two anchors: ids 429, 430, 457, 460,
483, and 484.

A hybrid arm was therefore run as a robustness check: score a row at its own `generated_at` where it
has one, and at the gate stamp otherwise. It is inconsistent across rows by construction, and that
is the point, since it is the arm that could overturn a REJECT taken on the uniform anchor.

| Arm | Total R, gate anchor | Total R, hybrid anchor |
| --- | --- | --- |
| null | +18 | +12 |
| rule (i) | +13 | +12 |
| rule (ii) | +16 | +12 |

**Under the hybrid anchor both rules tie the null rather than falling, which satisfies the R clause.**
This is reported rather than buried: the R half of the verdict is anchor-dependent, and a plan built
only on "R falls" would be built on a convention. The verdict itself does not move, because the burst
clause fails under every anchor.

## 8. Sensitivities

**Rule (ii) hold grid.** Reported as a sensitivity, not used to select the hold. Every entry fails
the burst clause.

| Hold | Emissions | Total R | Bursts left |
| --- | --- | --- | --- |
| 2 min | 31 | +18 | 6 |
| 5 min (the verdict arm) | 31 | +16 | 5 |
| 10 min | 31 | +16 | 5 |
| 15 min | 31 | +16 | 5 |
| 30 min | 31 | +16 | 5 |

A 2-minute hold matches the null exactly on both metrics, and everything from 5 minutes to 30
minutes gives the same answer, so the rule is insensitive to the hold over the range that matters.
That is expected from the mechanism in section 2: the rule postpones rather than removes.

## 9. Outside the pre-registration, as an observation only

The pre-registration says no leg may adopt a rule it does not contain, so this is recorded for
whoever plans next and is **not adopted, not recommended and not a verdict**.

Applying (i) and (ii) together gives **24 emissions, R +13 on the gate anchor and +12 on the hybrid
anchor, and zero bursts remaining** (**measured**). It is the only arm run here that satisfies the
burst clause, which follows directly from the two rules being complements: (i) removes the same-side
repeats and (ii) removes the opposite-side flip. On the gate anchor its R still falls, by 5, so it
would fail the R clause on the primary anchor and pass it on the hybrid.

If the shape of the output is worth 5 R of a weekly 18, the union is the candidate to price. That is
a product judgement about what an emission is for, not a measurement, and it is not this leg's to
take.

## 10. Limits, and what was not measured

- **One week, three products, 31 emissions, 153 arms.** No significance test is offered and none
  would carry: the pre-registered rule is a comparison of totals, not a hypothesis test, and 31 rows
  of a metric with three values cannot support one.
- **The forward-looking reading of rule (ii) was not run.** "Require the side to hold" can also mean
  delay the emission and re-check after N minutes, rather than refuse it. That version changes the
  delivery anchor, so its emissions would be raced from a different price than the ledger armed at,
  and it is a different rule from the one pre-registered. Naming it here so it is a decision rather
  than an omission.
- **The replay reproduces the budget, not the send path.** Newly admitted emissions are scored at
  their gate stamp with no save lag, while the actual rows carried lags up to 28.8 minutes. Section 7
  measures how much that matters for the rows where both are known.
- **Nothing here says the emission budget of three is right.** The pre-registration and the diagnosis
  both hold the budget fixed and dedup within it. Every arm in this report spends at most three per
  product-killzone.

## Artefacts

| Path | What it is |
| --- | --- |
| `scripts/replay_episode_dedup.py` | the replay harness, read-only, no production code touched |
| `tests/scripts/test_replay_episode_dedup.py` | 27 tests, size `small`, over the admission predicates, the allocator, the burst definition, and the R convention |

**Verification.** `python -m ruff check --no-cache src scripts tests` returns `All checks passed!`.
`PYTHONPATH=src python -m pytest tests/scripts/test_replay_episode_dedup.py -q` returns 27 passed.
A mutation pass applied 16 mutants at the seam the tests observe, one at a time, and **all 16 were
killed**: the budget cap, a refused arm consuming budget, the budget key losing the product and
losing the killzone, rule (i)'s T3 boundary, side check, window check and issued-versus-seen keying,
rule (ii)'s side, instrument and hold boundary, the burst definition's side grouping, distance and
window, and both halves of the R convention. Two mutants were re-run in a second form after the first
form died of a `NameError` rather than of a behaviour difference, and both died again by the intended
test.

**One thing that is not mine and is not fixed.** `tests/websocket/test_heatmap_history_action.py`
has two failing tests on this working tree. They come from another session's uncommitted changes
under `src/booksmart/heatmap/` and its own red-first commit `c60fb553`, they reproduce with this
leg's files removed, and this leg touched nothing in that area.
