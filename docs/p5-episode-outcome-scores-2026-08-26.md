# P5: episode outcome scores, first run

> ⚠️ **SUPERSEDED 2026-08-26 by `docs/p5-episode-outcome-scores-rerun-2026-08-26.md`. Do not quote
> a number from this document.** The P5 phase review found four defects in the instrument that
> produced it, `scripts/score_episode_outcomes.py` at `f27f7e52`, and the population has since
> grown from 104 episodes to 323.
>
> **What is wrong, and which way each one pushes:**
>
> - **P5-1** - `_window_complete`'s `+ BAR` slack admitted a control window missing its final bar,
>   and every control minute sits exactly on that boundary, so the baseline was measured over
>   slightly different minutes than the episodes were.
> - **P5-2** - `control_samples` dropped a truncated window *before* computing the excursion while
>   `score_episode` tests the target *first*. Right-censoring applied to the control and not to
>   the episodes, which **inflates lift**. P5-1 and P5-2 move the numbers in **opposite**
>   directions, so the net effect on any single figure here is not predictable from this notice.
> - **T2** - the matrix's fourth axis was hardcoded to None, so it was three-dimensional while
>   claiming four. No lift moved.
> - **P5-10** - the T3-scale justification was arithmetically false; corrected at `4c96e472`. The
>   choice it defends is unchanged, and no number here depends on it.
>
> **Three specific lines are false as they stand:**
>
> - `:36`, the reference-price row - the justification given describes when the forward **window**
>   starts, not what the **reference price** is. The two are different choices and only one is
>   argued.
> - `:37` - "Zero episodes in this run were affected" by the partial-horizon rule. P5-1 and P5-2
>   change which windows count, so this cannot stand as written.
> - `:105` - "All 104 episodes scored; none unscorable." False for the same reason; the re-run
>   returns non-zero unscorable counts in most buckets.
>
> **What survives, and it is most of the document's value.** Section 3 is unaffected: the
> session-wide control inflated the result, the reasoning is the measured hourly low argument
> rather than the scorer's arithmetic, and the re-run reaches the same conclusion on three times
> the data. The headline in section 1 also survives. The **magnitudes** quoted in section 3 and in
> D418 came from the defective run and are the operator's call to restate; see section 7 of the
> re-run.

**Date:** 2026-08-26
**Instrument:** `scripts/score_episode_outcomes.py` at `f27f7e52`, over `src/booksmart/research/episode_outcomes.py`
(it ran as `src/booksmart/episodes/outcomes.py`; the module moved package on 2026-08-26 and the
arithmetic did not change)
**Command:** `python scripts/score_episode_outcomes.py`
**Population:** all 104 rows of `public.pattern_episodes`, resolved 2026-08-25T18:20:40Z to 2026-08-26T03:46:59Z

This is the measurement half of P5 (workspace plan 5.5). It produces the numbers the
calibration matrix is supposed to be seeded from, and its main result is that **the sample does
not support seeding it**. That is a real answer, and the document says so rather than filling
the matrix with the numbers that happen to be available.

---

## 1. The headline, stated first

**No episode type in this sample beats the tape it was standing in.** The three cells with any
weight behind them read −7.9, −2.9 and −0.3 points of lift against their own control. Every
positive figure in the run either sits on fewer than five episodes or disappears when the
control is measured correctly.

**And the first version of this run said the opposite.** That reversal is the finding worth
carrying, so it is section 3 rather than a footnote.

---

## 2. Method, and the three definitions that could have gone another way

| choice | value | class | why |
|---|---|---|---|
| target | T3-scale, per product | *convention* | `TARGET_R_MULTIPLES[-1] * min_t1_ticks * tick` from `LOCKED_PRODUCT_PARAMS`. GC 9.00, ES 7.50, NQ 56.25 points. An episode has no stop, so it has no R; the shipped T1 floor is the 1R proxy, which borrows a live constant instead of inventing a prior. |
| horizon | 1 hour | *convention* | D374 ruled 1h for DE-9's forward measurement after the control killed the longer horizons. Reused rather than re-argued. |
| statistic | maximum favourable excursion | *mechanism* | A target is taken on touch. Scoring the close would call a move that reached T3 and retraced a miss. |
| reference price | close of the bar containing `resolved_at` | *convention* | The forward window starts strictly after that bar, so an episode cannot be scored on the minute it resolved inside. |
| verdict on a partial horizon | HIT stands, otherwise UNSCORABLE | *mechanism* | Nothing the missing tail could hold takes a touch back, but a not-yet-hit episode with 40 minutes still ahead of it is not a miss. Zero episodes in this run were affected: the tape runs an hour past the last one. |

`UNSCORABLE` is kept apart from `MISS` throughout. Pooling them drags every rate toward zero by
however much of the horizon sits past the end of the data.

---

## 3. The control inverted the result, and this is the finding

The first run compared each bucket against **one baseline per instrument and side**, measured
over the whole session. On that basis the run read:

| bucket | n | rate | lift, session baseline | lift, time-matched |
|---|---|---|---|---|
| GCZ6 SHORT | 19 | 78.9% | **+37.0** | **+4.3** |
| BREAK_ACCEPT, all | 48 | 47.9% | **+14.0** | **−4.1** |
| BREAK_ACCEPT SHORT | 30 | 60.0% | **+24.7** | **+0.9** |
| LOADING_AGGRESSIVE, all | 42 | 23.8% | −2.9 | −10.1 |

**What the session baseline was measuring.** *Measured:* 18 of the 19 gold short episodes
resolved inside the hours 23:00 and 00:00 UTC. Gold's low fell from 4710.3 in the 23:00 hour to
4691.1 in the 00:00 hour and 4686.2 in the 01:00 hour, so a short resolving in that stretch
needed 9 points and the tape delivered more than forty. The session baseline averaged those two
hours together with the 04:00 hour, whose entire range was 5.5 points, and the 05:00 hour, whose
range was 1.2. Those are hours in which a 9-point target cannot be reached from any minute at all.

So the 78.9% was the move. The detector's contribution to it, once the comparison is against the
minutes the episodes actually stood in, is +4.3 points on 19 samples, which is nothing.

**The fix.** `local_rate` (`research/episode_outcomes.py`) takes the control's per-minute hit series and
returns the mean over a ±60 minute neighbourhood of the episode. Every lift below is against
that. The session-wide table still prints, labelled as context only.

**Why it generalises.** Episodes cluster in time because the conditions that produce them cluster
in time, and so does volatility. Any control that is flat across a session hands every cluster
that landed in a move a lift it did not earn. This is DE-9's control-first method taken one step
further, and it is the same failure shape the DE-9 write-up records: the forward number looked
like a result until the control was run.

**A second thing the control separates.** Several buckets read 0.0% with a lift of exactly +0.0:
`FLOW_ABSORPTION` SHORT, `LOADING_PASSIVE` SHORT, `LEVEL_RESOLUTION`. Their neighbourhoods scored
zero too. Those episodes did not fail; the tape could not reach the target from any minute near
them. Read as failures, they would have been the strongest evidence in the document for
retiring two detectors.

---

## 4. Control: the hit rate of no information

Session-wide, for context. 60-minute horizon, both sides, every minute with a complete window.

| instrument | side | minutes | hits | rate |
|---|---|---|---|---|
| ESU6 | LONG | 491 | 114 | 23.2% |
| ESU6 | SHORT | 491 | 116 | 23.6% |
| GCZ6 | LONG | 505 | 189 | 37.4% |
| GCZ6 | SHORT | 505 | 212 | 42.0% |
| NQU6 | LONG | 491 | 136 | 27.7% |
| NQU6 | SHORT | 491 | 130 | 26.5% |

The 19-point spread between GC and ES is on its own enough to make any pooled hit rate
unreadable, before the time-clustering above is considered.

---

## 5. Results

Lift is observed minus expected in points of hit rate, expected being the sum of each episode's
own ±60 min control rate. All 104 episodes scored; none unscorable.

### By instrument and side

| instrument | side | n | hit | rate | lift |
|---|---|---|---|---|---|
| ESU6 | SHORT | 22 | 5 | 22.7% | +12.2 |
| GCZ6 | SHORT | 19 | 15 | 78.9% | +4.3 |
| ESU6 | LONG | 18 | 2 | 11.1% | **−30.6** |
| NQU6 | LONG | 18 | 2 | 11.1% | **−28.7** |
| GCZ6 | LONG | 16 | 7 | 43.8% | +3.8 |
| NQU6 | SHORT | 11 | 3 | 27.3% | −2.0 |

### By episode type

| episode type | n | hit | rate | lift |
|---|---|---|---|---|
| BREAK_ACCEPT | 48 | 23 | 47.9% | −4.1 |
| LOADING_AGGRESSIVE | 42 | 10 | 23.8% | −10.1 |
| FLOW_ABSORPTION | 8 | 0 | 0.0% | −12.9 |
| LOADING_PASSIVE | 5 | 1 | 20.0% | +8.7 |
| LEVEL_RESOLUTION | 1 | 0 | 0.0% | +0.0 |

### By type and side

| episode type | side | n | hit | rate | lift |
|---|---|---|---|---|---|
| BREAK_ACCEPT | SHORT | 30 | 18 | 60.0% | +0.9 |
| LOADING_AGGRESSIVE | LONG | 29 | 5 | 17.2% | **−24.9** |
| BREAK_ACCEPT | LONG | 18 | 5 | 27.8% | −12.5 |
| LOADING_AGGRESSIVE | SHORT | 13 | 5 | 38.5% | +23.1 |
| FLOW_ABSORPTION | SHORT | 5 | 0 | 0.0% | +0.0 |
| FLOW_ABSORPTION | LONG | 3 | 0 | 0.0% | −34.5 |
| LOADING_PASSIVE | SHORT | 3 | 0 | 0.0% | +0.0 |
| LOADING_PASSIVE | LONG | 2 | 1 | 50.0% | +21.7 |
| LEVEL_RESOLUTION | SHORT | 1 | 0 | 0.0% | +0.0 |

**The long side is where the signal is, and it is negative.** `LOADING_AGGRESSIVE` LONG at −24.9
on 29 episodes is the largest effect in the run and the only one on a bucket big enough to look
at twice. Long episodes on ES and NQ read −30.6 and −28.7. *Not measured and it matters:*
whether this is the detectors or the session. One session that fell is exactly the shape that
produces a uniform long-side penalty, so this needs a second session before anything is done
about it. It is a hypothesis with a number attached, not a finding.

---

## 6. The 5.5 matrix

Full output in the run; the shape is what matters here.

- **20 populated cells** out of `5 types × 5 regimes × 3 sessions × 1 value position` = 75 possible
  on the axes that exist.
- **3 cells hold 10 or more episodes**, and they carry 68 of the 104 between them.
- **11 cells hold fewer than 3.**

| type | regime | session | n | rate | lift |
|---|---|---|---|---|---|
| LOADING_AGGRESSIVE | NEUTRAL | NEW_YORK | 37 | 24.3% | −7.9 |
| BREAK_ACCEPT | DRIFT_SHORT | ASIA | 20 | 40.0% | −2.9 |
| BREAK_ACCEPT | NEUTRAL | SYDNEY | 11 | 63.6% | −0.3 |

Everything below those three is a cell of 1 to 4 episodes, where a single outcome moves the rate
by 25 to 100 points. `BREAK_ACCEPT / NEUTRAL / ASIA` reads 100% at +34.8 lift on **four**
episodes; it is in the table because dropping it would be selection, not because it means
anything.

**So the matrix stays at its priors.** Three cells are measured, weakly, and all three read at or
below their control. Nothing here licenses a weight change.

---

## 7. Two structural gaps the run exposed

**7.1 The fourth axis does not exist on the row.** *Measured:* every key in
`pattern_episodes.priors` across all 104 rows is a detector parameter: `acceptance_deadline_s`,
`delta_threshold`, `campaign_window_s`, `level_role` and their siblings. There is no
value-position field anywhere, so position in value reads `UNKNOWN` for every episode and the
matrix is three-dimensional in practice.

This is the same shape as **D417**, which deferred session CVD and firmness for the same reason:
the context a calibration needs is live at detection time and is not written down. The fix is
also the same and needs no migration, because `priors` is JSONB. Stamp the context in at
resolution time. One change closes D417 and this together.

**7.2 The session vocabulary differs from DE-9's.** *Measured:* episodes carry `ASIA`,
`NEW_YORK`, `SYDNEY`; DE-9's measurements use `NY`, `SYD`, `LON`. Any cross-reference between
this document and the DE-9 material has to map them, and `LONDON` does not appear in this
sample at all. Not a defect, but it will silently produce empty joins.

---

## 8. What this does not license

- **No weight change**, in either direction. The three measured cells all read at or below their
  control, and a null result on 104 episodes from one session is not evidence that a detector
  is worthless.
- **No detector retirement.** `FLOW_ABSORPTION` and `LEVEL_RESOLUTION` look worst in the tables
  and are exactly the two whose controls also scored zero. `LEVEL_RESOLUTION` has fired once.
- **No claim about the long side** beyond section 5's hypothesis.
- **Nothing about the emission gate.** P4's threshold and freshness window are untouched by this
  and stay *not measured and it matters*.

**The binding constraint is the sample, and only wall-clock time fixes it.** The replay path has
no data, because the two tick recordings are zero-byte files on a contract that expired months ago, so
the episode log cannot be grown backwards. A second and third session of live tape, on days that
did not all fall, is the whole of what this needs.

---

## 9. Reproduce

```
python scripts/score_episode_outcomes.py
python scripts/score_episode_outcomes.py --horizon-minutes 30 --control-window-minutes 120
```

Reads only, through `docker compose exec`, since the caddy overlay publishes no host port for
Postgres. The arithmetic is pinned by `tests/research/test_episode_outcome_scorer.py` (26 arms), which
includes the boundary at exactly T3, the partial-horizon rule, and the empty-neighbourhood case
that keeps a control of zero apart from no control at all.
