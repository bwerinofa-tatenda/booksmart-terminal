# Does the type of day change what you should do at the three-hour mark? 2026-08-05

## Read this box before you read anything else

**This study is EXPLORATORY, not pre-registered.** While deciding how to size it I looked at the
cell counts, and in doing so I saw part of the data the contrasts would later be drawn from. The
discipline that governs the other studies here, written in
`marker-test-PREREGISTRATION-2026-08-04.md`, exists exactly so that a look taken afterwards cannot
be dressed up as a prediction made beforehand. It was not followed here. Everything below is a
description of one sample, not a test that anything survived.

**It is also underpowered, by roughly the factor that killed the marker study.** The whole sample is
32 to 42 exchange sessions per product. The single cell the manual's rule turns on has 75 readings
spread over 17 sessions. C-058 established that resolving a five point effect on this kind of data
needs somewhere near 200 sessions. This has a fifth of that.

**So nothing here changes a rule.** What it does is answer a doctrinal question, in the weak sense
of showing that a difference which ought to be large if the doctrine were right is instead small
and sits inside its own error band, in every stratum, in both directions.

---

## The question

chapter 9.9 tells you what to do when three hours have passed and the trade has neither reached its
target nor been stopped. The version the manual now carries checks the **position**: is it in
profit. The version the council objected to checked the **day**: is this a trending day, and is the
trade pointed the same way the day is pointed.

Those are two different instructions and they disagree often enough to matter. The question is
whether the day-type condition earns its place, that is, whether knowing the type of day and the
direction of the day tells you anything **once you already know whether the position is in profit.**

A second question falls out of the same data: at the three-hour mark, does holding on beat closing?

---

## How it was built

Anchors on a thirty minute grid across the **full exchange session** (18:00 ET to 17:00 ET the next
day), on ESU6, GCQ6 and NQU6, from history bars only.

Each anchor is read **twice**, once as a long and once as a short. That is deliberate. It makes the
construction baseline for "which side is the day pointed" exactly 50 percent, so a result of 50
percent means the pipeline found nothing rather than that the data was balanced by luck.

- **Stop and target** at one noise floor for that product and that session, from chapter 9.3. New York
  hours and outside New York hours use different floors. An earlier build of this study applied the
  New York floors to overnight anchors and produced a still-open rate of 42.5 percent against
  C-055's 16 to 19 percent, which is how the error was caught.
- **Resolution** by which barrier the price touched first, on minute bars, over six hours.
- **The population studied** is the anchors still open at three hours: neither barrier touched.
- **In profit** means the close at the three-hour mark is beyond the entry in the trade's direction.
- **Trending day** means the session moved a net distance of at least 55 percent of its own range,
  measured from the session open to the three-hour mark. Nothing after the decision point is used.
- **With the day** means the trade points the same way as that net move.

| product | anchors with a complete six-hour record | sessions | first | last | still open at 3h |
|---|---|---|---|---|---|
| ES | 914 | 32 | 2026-06-04 | 2026-08-02 | 9.0% |
| GC | 1224 | 42 | 2026-05-19 | 2026-07-27 | 7.1% |
| NQ | 912 | 34 | 2026-06-04 | 2026-08-02 | 6.6% |

The still-open rate of 6.6 to 9.0 percent is the sanity check against C-055, which found 16 to 19
percent unresolved at three hours on a sample built a different way. Same order of magnitude, lower
here because these floors are tighter on the overnight hours where most of these anchors sit.
46.2 percent of the sample sits on a day the trending test calls trending.

---

## Result 1: is the day-type condition even true?

Before asking whether it helps, ask whether the two conditions travel together. If being in profit
at three hours already tells you that you are with the day, then the day-type check is not adding a
second piece of information, it is restating the first one.

Cluster-robust, session as the unit, so the band accounts for many readings coming from one day.

| day type | at 3h | pointed with the day | ±2SE |
|---|---|---|---|
| trending | in profit | 66.9% | ±16.8 |
| trending | not in profit | 33.3% | ±16.7 |
| rotational | in profit | 49.4% | ±13.3 |
| rotational | not in profit | 50.3% | ±13.3 |

**The rotational rows are the control and they pass.** Against a construction baseline of exactly 50
percent they come back at 49.4 and 50.3. The pipeline is not manufacturing structure.

The trending rows show what you would expect: on a day that has gone one way, a position in profit
is more often the one pointed that way. Two thirds of the time, not all of the time.

---

## Result 2: does the day-type condition change the outcome?

Percentage of still-open trades that go on to reach the target rather than the stop, over the next
three hours. Session-clustered bands.

| day type | at 3h | with the day | sessions | resolved | reached target | ±2SE |
|---|---|---|---|---|---|---|
| trending | in profit | yes | 17 | 68 | **76.0%** | ±16.5 |
| trending | in profit | no | 12 | 29 | **78.5%** | ±18.4 |
| trending | not in profit | yes | 12 | 30 | 22.8% | ±18.7 |
| trending | not in profit | no | 17 | 69 | 24.0% | ±16.5 |
| rotational | in profit | yes | 21 | 55 | 67.8% | ±18.3 |
| rotational | in profit | no | 23 | 49 | 62.8% | ±17.2 |
| rotational | not in profit | yes | 23 | 49 | 37.9% | ±17.4 |
| rotational | not in profit | no | 21 | 59 | 33.5% | ±18.5 |

### What is real here and what is not

**The gap between in profit and not in profit is large and mostly mechanical.** Roughly 76 against
23 on trending days, 65 against 36 on rotational ones. It is not a discovery. A trade in profit at
three hours is simply nearer to its target than to its stop, so it reaches the target more often.
Any measure of "is this working" would show the same thing. It is worth stating because it tells you
the position check is measuring something with real content, but it is not evidence for a strategy.

**The with-the-day comparison is the finding, and it is null.** Read the pairs:

- trending, in profit: 76.0 with the day against 78.5 against it. The trade pointed *against* the
  trending day did marginally better.
- trending, not in profit: 22.8 against 24.0. Same again, on the losing side.
- rotational, in profit: 67.8 against 62.8.
- rotational, not in profit: 37.9 against 33.5.

Every one of these four differences is a few points inside a band of roughly plus or minus 17. Two
lean one way and two lean the other. **Once you know whether the position is in profit, knowing the
day type and the direction of the day adds nothing that this sample can see.**

---

## Result 3: at three hours, is holding better than closing?

Same population. Two rules compared on the same trades, priced in R, where one R is the noise floor
used as the stop.

- **Close at 3h**: take whatever the price is at the three-hour mark.
- **Hold to 6h**: keep the stop and target where they are; if neither is touched by six hours, take
  the price then.

| day type | at 3h | with day | close at 3h | hold to 6h | gain from holding | ±2SE |
|---|---|---|---|---|---|---|
| trending | in profit | yes | +0.394R | +0.489R | +0.094R | ±0.350 |
| trending | in profit | no | +0.274R | +0.522R | +0.248R | ±0.369 |
| trending | not in profit | yes | −0.269R | −0.500R | −0.231R | ±0.373 |
| trending | not in profit | no | −0.392R | −0.487R | −0.095R | ±0.350 |
| rotational | in profit | yes | +0.298R | +0.328R | +0.030R | ±0.372 |
| rotational | in profit | no | +0.328R | +0.250R | −0.078R | ±0.374 |
| rotational | not in profit | yes | −0.322R | −0.235R | +0.087R | ±0.379 |
| rotational | not in profit | no | −0.289R | −0.303R | −0.015R | ±0.376 |

**Every gain is inside its band.** The largest is +0.248R against a band of ±0.369.

There is a shape in the signs, and it is the shape the manual already teaches: holding helps
slightly when the trade is in profit and hurts slightly when it is not. But it is a shape in
numbers that cannot be distinguished from zero, on four cells each way, so it is a description of
this sample and not a result. It does not license "hold longer" and it does not license "always
close at three hours". It says this sample cannot tell the two apart.

---

## What this changes

**Nothing, as a rule.** Specifically:

- **chapter 9.9 stands as written.** The position check is what it uses, and the day-type condition it
  does not use turned out to add nothing measurable on top of the position check. The rewrite was
  right, and now it is right for a reason that was looked at rather than only argued.
- **C-076 keeps its operator ruling.** Three hours stands as the working rule with its provenance
  stated in the text, to be replaced when a study returns a measured horizon. **This study did not
  return a measured horizon.** The replacement trigger has not fired.
- **No claim from this study may be quoted as evidence for anything.** It is exploratory and
  underpowered, and it is registered that way.

## What would settle it

A pre-registered re-run on roughly 200 sessions per product, with the contrast, the day-type
threshold and the null conditions all written down before the query runs. The 55 percent trending
threshold in particular was chosen by me and not by anything; a pre-registration would have to fix
it in advance or test its sensitivity honestly.

Until history coverage reaches that depth, the question stays open, and chapter 9.9 keeps a rule that
is defensible on reasoning rather than on measurement, and says so.
