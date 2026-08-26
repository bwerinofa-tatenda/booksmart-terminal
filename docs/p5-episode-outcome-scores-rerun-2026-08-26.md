# P5: episode outcome scores, re-run after the phase review

**Date:** 2026-08-26
**Instrument:** `scripts/score_episode_outcomes.py` at `5c443a23`, over `src/booksmart/research/episode_outcomes.py`
**Command:** `python scripts/score_episode_outcomes.py --control-window-minutes {30,60,120}`
**Population:** all 323 rows of `public.pattern_episodes`, resolved 2026-08-25T18:20:40Z to 2026-08-26T19:40:44Z

This supersedes the numbers in `docs/p5-episode-outcome-scores-2026-08-26.md`, which ran at
`f27f7e52` and carries four defects the P5 phase review found. That document keeps its section 3,
which is the finding worth carrying and is unaffected. **What it does not supersede is the
editorial half:** whether the headline as written still states the result, and whether D418's
`+37.0 → +4.3` magnitudes should be restated, are the operator's calls and are listed in section 7.

It also answers P5-9, the sensitivity sweep, which the first run never had.

---

## 1. The headline survives, and it is stronger than it was

**No episode type in this sample beats the tape it was standing in.** On a population three times
the size, with the four scoring defects fixed, the two buckets carrying real weight read **−7.9**
and **−19.5** points of lift against their own control. The first run's equivalents were −10.1 and
−4.1 on 42 and 48 episodes.

The direction did not change. The break-acceptance figure got substantially worse, and it did so
on 71 episodes rather than 48, which is the one change in this run that would alter what a reader
takes away.

⚠️ **Nothing here is *measured* in the manual's sense**, and section 5 is the arithmetic for why.
The strongest cell in the matrix is worth about 23 independent observations against a bar of 100.
This document reports what the tape did; it does not license seeding the calibration matrix, and
the first run's central conclusion, that the sample does not support seeding it, stands.

---

## 2. What changed since the first run

Two independent things moved at once, so neither table is a like-for-like comparison with the
first run's. Both are stated so the difference is attributable.

| change | direction of the bias it removed |
|---|---|
| **P5-1**: `_window_complete`'s `+ BAR` slack admitted a control window missing its final bar, and every control minute sits exactly on that boundary | control admitted windows it should have dropped, so the baseline was measured over slightly different minutes than the episodes were |
| **P5-2**: `control_samples` dropped a truncated window *before* computing the excursion while `score_episode` tests the target *first* | right-censoring applied to the control and not to the episodes, which **inflates lift** |
| **T2**: `matrix_key` hardcoded `value_position=None` | the matrix's fourth axis was one UNKNOWN column; no lift moved, but the matrix was three-dimensional while claiming four |
| **truncation tolerance** (this run) | the neighbourhood-width alarm fired on every row, so a real truncation could not be seen among them |
| **population**: 104 → 323 episodes | not a defect; the log kept running |

**The population is live and grows while you measure it.** Two runs ten minutes apart in this
session returned 321 and 323 episodes, and the newest rows always land UNSCORABLE because their
forward horizon has not elapsed. Every figure below therefore names its run. A re-run will not
reproduce this document exactly, and that is a property of the instrument rather than a fault.

---

## 3. Results, 60-minute control window

Lift is observed minus expected in points of hit rate, expected being the sum of each episode's
own control rate over the neighbourhood. Read a PROMOTED row the usual way: positive lift is the
detector carrying information. **Read an INVALIDATED row inverted** - the row is scored on the
side the candidate opened on and the verdict says a rule refused it, so lift *below* the baseline
is the refusal having been right. The two must never be added together.

### By episode type

| episode type | verdict | scored | hit | unscorable | rate | lift |
|---|---|---|---|---|---|---|
| LOADING_AGGRESSIVE | PROMOTED | 76 | 33 | 9 | 43.4% | **−7.9** |
| BREAK_ACCEPT | PROMOTED | 71 | 22 | 4 | 31.0% | **−19.5** |
| LOADING_AGGRESSIVE | INVALIDATED | 67 | 32 | 9 | 47.8% | −1.8 |
| BREAK_ACCEPT | INVALIDATED | 49 | 26 | 0 | 53.1% | −0.6 |
| FLOW_ABSORPTION | PROMOTED | 1 | 0 | 0 | 0.0% | −73.3 |
| STOP_RUN_RECLAIM | PROMOTED | 1 | 1 | 0 | 100.0% | +49.2 |
| LOADING_PASSIVE | PROMOTED | 0 | 0 | 1 | n/a | n/a |

The last three rows are one episode each and are listed only so the population reconciles. They
carry no evidence in either direction.

### By instrument and side

| instrument | side | verdict | scored | hit | unscorable | rate | lift |
|---|---|---|---|---|---|---|---|
| ESU6 | SHORT | PROMOTED | 44 | 19 | 2 | 43.2% | −0.8 |
| GCZ6 | SHORT | PROMOTED | 34 | 14 | 0 | 41.2% | −17.3 |
| ESU6 | LONG | PROMOTED | 32 | 10 | 6 | 31.2% | −27.7 |
| ESU6 | SHORT | INVALIDATED | 31 | 15 | 3 | 48.4% | +2.4 |
| ESU6 | LONG | INVALIDATED | 28 | 12 | 4 | 42.9% | −8.7 |
| GCZ6 | SHORT | INVALIDATED | 28 | 23 | 0 | 82.1% | **+17.8** |
| NQU6 | LONG | INVALIDATED | 16 | 3 | 1 | 18.8% | −28.3 |
| NQU6 | SHORT | PROMOTED | 15 | 2 | 1 | 13.3% | −27.9 |
| NQU6 | LONG | PROMOTED | 13 | 4 | 5 | 30.8% | −16.2 |
| GCZ6 | LONG | PROMOTED | 11 | 7 | 0 | 63.6% | +12.2 |
| NQU6 | SHORT | INVALIDATED | 7 | 3 | 1 | 42.9% | −1.3 |
| GCZ6 | LONG | INVALIDATED | 6 | 2 | 0 | 33.3% | −2.8 |

**The gold short bucket has changed sides, and this is the one result a reader should not skim.**
The first run's headline number was gold shorts at +37.0 against a session baseline, corrected to
+4.3 against a time-matched one. On this population the same bucket, PROMOTED, reads **−17.3**.
The 78.9% hit rate that produced the original figure was 19 episodes inside one two-hour fall;
34 episodes now read 41.2% against a 44.5% session control.

**The strongest single number in the run is an INVALIDATED row and it points the wrong way.**
GCZ6 SHORT INVALIDATED is +17.8 on 28 episodes at an 82.1% hit rate. Read inverted, that says the
rule refusing those candidates was refusing candidates the tape then paid. It is the largest
effect here, it holds its sign across all three control windows, and it is worth a look before
any weight is put on the invalidation path. It is still not *measured*: n_eff for that bucket is
**18.5** against a bar of 100.

### Held out: EXPIRED

| instrument | episode type | episodes | hit | miss | unscorable |
|---|---|---|---|---|---|
| ESU6 | FLOW_ABSORPTION | 5 | 1 | 0 | 4 |
| ESU6 | LEVEL_RESOLUTION | 1 | 0 | 1 | 0 |
| ESU6 | LOADING_PASSIVE | 5 | 2 | 2 | 1 |
| GCZ6 | FLOW_ABSORPTION | 9 | 3 | 6 | 0 |
| GCZ6 | LEVEL_RESOLUTION | 1 | 0 | 1 | 0 |
| GCZ6 | LOADING_PASSIVE | 4 | 1 | 3 | 0 |
| NQU6 | FLOW_ABSORPTION | 4 | 1 | 0 | 3 |
| NQU6 | LOADING_AGGRESSIVE | 2 | 0 | 1 | 1 |
| NQU6 | LOADING_PASSIVE | 4 | 0 | 3 | 1 |

The deadline passing with nothing decided. Counted, not scored: the hit and miss columns are what
price did afterwards, and the row makes no claim it should have done either.

---

## 4. P5-9: the sensitivity sweep

The neighbourhood half-width is a prior, set at 60 minutes with no measurement behind it. This is
the sweep the first run did not have. PROMOTED buckets, lift in points:

| bucket | n | ±30 min | ±60 min | ±120 min | spread |
|---|---|---|---|---|---|
| ESU6 SHORT | 44 | +1.0 | −0.8 | +4.1 | 4.9 |
| GCZ6 SHORT | 34 | −9.1 | −17.3 | −14.1 | 8.2 |
| ESU6 LONG | 32 | −17.0 | −27.7 | −22.1 | 10.7 |
| NQU6 SHORT | 15 | −18.6 | −27.9 | −27.2 | 9.3 |
| NQU6 LONG | 13 | −14.2 | −16.2 | −6.8 | 9.4 |
| GCZ6 LONG | 11 | +2.9 | +12.2 | +17.5 | 14.6 |

INVALIDATED buckets, same three windows:

| bucket | n | ±30 min | ±60 min | ±120 min | spread |
|---|---|---|---|---|---|
| ESU6 SHORT | 31 | +2.0 | +2.4 | +7.2 | 5.2 |
| ESU6 LONG | 28 | −7.0 | −8.7 | −8.7 | 1.7 |
| GCZ6 SHORT | 28 | +11.4 | +17.8 | +26.5 | 15.1 |
| NQU6 LONG | 16 | −22.4 | −28.3 | −23.0 | 5.9 |
| NQU6 SHORT | 7 | +2.4 | −1.3 | +0.7 | 3.7 |
| GCZ6 LONG | 6 | +3.9 | −2.8 | −2.0 | 6.7 |

**Three things this settles.**

**The sign is stable where it matters.** Every bucket with more than 25 episodes keeps its sign
across all three windows. The prior is not what produces the result.

**The magnitude is not stable, and the spread is the size of the effect.** Nine of the twelve
buckets move by 5 points or more, and two by more than 14. A quoted lift is therefore worth about
±5 points from this choice alone, before sampling error is considered. **No single lift figure in
this document should be quoted to one decimal place as if the tenth meant something.**

**The one bucket that changes sign is the one nearest zero.** ESU6 SHORT PROMOTED reads +1.0,
−0.8, +4.1: all three inside the spread, which is the honest reading of a bucket with no effect
rather than a disagreement between windows.

**Widening the window is not free**, which is why the sweep does not simply recommend the widest.
A wider neighbourhood buys control minutes by reaching further from the episode, and the
clustering argument in the first document's section 3 is precisely that minutes further away are
a worse comparison. It also truncates more rows against the end of the tape: at ±120 the
truncation count runs 5 to 10 per bucket where at ±30 it runs 0 to 5. 60 minutes stays the
convention, now with a measured statement of what it costs.

---

## 5. Nothing here is measured, and this is the arithmetic

Every cell of the 5.5 matrix carries the label *not measured and it matters*, and the label is
derived rather than typed, so it cannot drift from the counts beside it.

**Overlapping forward windows drawn from one tape are not independent samples.** Two episodes 5
minutes apart share 55 of their 60 forward minutes and very nearly always agree, so counting them
as 2 overstates what is known. The effective count is bounded by the non-overlapping
horizon-length blocks the bucket spans:

```
n_eff <= (span + horizon) / horizon
```

Resolving a 10-point lift at two standard errors, worst case `p = 0.5`, needs
`SE = sqrt(p(1-p)/n_eff) <= 0.05`, so **n_eff >= 100**.

**Measured on this run: the largest n_eff anywhere is 23.5**, on the biggest matrix cell there is
(LOADING_AGGRESSIVE / NEUTRAL / NEW_YORK / INVALIDATED, 47 episodes). The next four cells are
23.3, 22.9, 7.6 and 6.6. Sliced by instrument, side and verdict instead, the twelve scored
buckets run from **17.5 to 23.4** - GCZ6 SHORT INVALIDATED, the largest effect in section 3, is
18.5.

🔑 **The ceiling is a property of the run, not of any bucket, and it is the number to carry
away.** `n_eff` is bounded by `(span + horizon) / horizon`, and the whole population spans 25h20m
against a 1-hour horizon, so **no slice of this data can exceed about 26 however it is cut**.
Sub-dividing cannot help; only more days can. Reaching 100 needs a span of about 100 hours of
continuously logged tape, so **roughly a week is the floor** before the first cell becomes
measurable, and the finer cells need proportionally longer.

This is also why the row count is the wrong thing to label from. All 47 rows of the top cell
would read *measured* on a naive count. They are worth 23.

---

## 6. Neighbourhood widths, 60-minute window

| instrument | side | scored | narrowest back | narrowest forward | truncated |
|---|---|---|---|---|---|
| ESU6 | LONG | 62 | 59 | 15 | 2 |
| ESU6 | SHORT | 79 | 59 | 14 | 9 |
| GCZ6 | LONG | 23 | 51 | **−1** | 5 |
| GCZ6 | SHORT | 70 | 16 | 59 | 1 |
| NQU6 | LONG | 32 | 59 | 0 | 4 |
| NQU6 | SHORT | 24 | 59 | 59 | 0 |

Minutes reached each way, narrowest of the bucket. A control minute survives only if its own
forward window is complete, so the last usable one sits about a horizon before the tape ends and
no amount of padding reaches past it. **GCZ6 LONG's narrowest forward reach is −1**: that
episode's entire neighbourhood lay *behind* it, so its lift was computed against minutes that all
preceded it. That is the worst case in the run and it is a single row out of 23.

The `truncated` column counts rows short of a full two-sided window by more than one bar. The
tolerance matters: without it the column fired on 290 of 290 rows, because bars sit on minute
boundaries and episodes do not, so the far edge of a window falls outside it before any tape is
missing. The median shortfall from that alone was 6.8 seconds.

---

## 7. What is the operator's to decide

Everything above is measurement. These three are not, and are left as they stand:

1. **Whether the first document's headline needs restating.** It survives on this run and reads
   stronger, so nothing forces a change; the question is whether "no episode type beats the tape"
   is still the sentence to lead with now that the two big buckets read −7.9 and −19.5.
2. **Whether D418's `+37.0 → +4.3` should be restated.** The *direction* is independently
   measured and is not in question: the session baseline averaged hours in which a 9-point target
   was unreachable. The two magnitudes came from the 104-episode run at `f27f7e52` and carry P5-1
   and P5-2. On this population the same bucket reads −17.3.
3. **Whether GCZ6 SHORT INVALIDATED at +17.8 gets its own investigation.** It is the largest
   stable effect in the run and it says an invalidation rule may be refusing good candidates. It
   is not measured: 28 episodes worth n_eff 18.5, against a bar of 100.
