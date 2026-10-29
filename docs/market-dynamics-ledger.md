# Market dynamics ledger

Insights about how the market behaves, harvested from engineering sessions and kept for the
manuals.

## Why this file exists

Operator instruction, 2026-08-13: *"we are coming up with important market dynamics insights in
these sessions even though our focus is the code, I want all of them (past, future and present)
recorded, it could be useful for the trader manual. this also applies to some insights that come
up that may be useful to the risk manual."*

The problem it solves: a session opens to fix a gate, measures something real about the tape on the
way, ships the fix, and the measurement dies with the context window. The commit records what
changed in the code. Nothing records what was learned about the market. This file is that record.

**It is a source, not a chapter.** Nothing here is written for a reader. Entries are raw enough to
be argued with and specific enough to be lifted.

## How to add an entry

One heading per insight. Every entry carries:

- **Manual** - `trader`, `risk`, or `both`. Say which reader it serves.
- **Evidence** - one of the four fixed labels the manual contract uses: *measured*, *convention*,
  *mechanism*, *not measured and it matters*. Same vocabulary as the chapters, so an entry lifts
  without reclassification.
- **Source** - the command, the query, the file and line, or the session date. An entry whose
  source is "I recall" is not an entry.
- **Date** - when it was measured or ruled, not when it was written down.

Two standing rules from the manual writing contract apply here as well. Never state a thing that
can only be found in the code, because the reader has no code. Never drop a hedge that reports real
uncertainty in order to make a sentence shorter.

Add at the bottom of the relevant section. Do not rewrite an older entry when a newer measurement
disagrees with it; add the new one and note the disagreement in both. What changed and when is
itself the finding.

---

# 1. Order book dynamics

## 1.1 A level that disappears near price means two opposite things

**Manual:** trader. **Evidence:** *mechanism*, with the decision table at
`src/booksmart/indicators/liquidity/dynamics.py:220-270`. **Date:** 2026-08-13.

Resting size vanishing from a price is not one event. It is two, and they point opposite ways:

- The level was **filled**. Someone traded against it and price did not go through. Size was
  consumed and the price held. That is absorption, and it favours the side that did the absorbing.
- The level was **cancelled**. It went away untouched, with no prints against it. The interest was
  never real, or it left before it was tested. That removes whatever the level was providing.

A bid below the mid that gets eaten while price stays put means buyers took the other side of real
selling: bullish. The same bid withdrawn with nothing trading against it means the support was
never there: bearish. **Identical on a depth ladder. Opposite in meaning.** Only the prints
separate them.

This is worth a chapter section because the naive reading, the one a depth display invites, is that
disappearing bids are bearish and disappearing offers are bullish, full stop. That reading is right
for the cancel case and exactly backwards for the fill case.

## 1.2 The five readings, and why "bullish or bearish" cannot carry them

**Manual:** trader. **Evidence:** *mechanism*, `dynamics.py:43-47` and `:220-270`; the two columns
sit side by side at `src/booksmart/core/types.py:479` and `:502-507`. **Date:** 2026-08-13.

Two questions get asked of a level that changed, in this order, and the order is the doctrine.

**First, how far is it from price.** Far depth is noisy, frequently spoofed, and cannot be checked
by watching whether it gets deleted, because price never goes near enough to test it. A far level
publishes no direction at all, whatever else is true of it. A print two hundred ticks away can
never be read as absorption.

**Then, on a level that went away, was it filled or cancelled.** This question only arises for a
level that shrank. A level that grew has not gone anywhere.

That gives five readings:

| Reading | What happened | Direction |
|---|---|---|
| `MAGNET_TARGET` | Size building far from price | none, but it names a target at its own price |
| `DEFENDED_LEVEL` | Size building near price | against the side it sits on |
| `INTEREST_FADING` | Size leaving far from price | none, and it carries nothing |
| `ABSORPTION` | Size leaving near price, with prints against it | favours whoever absorbed |
| `PULL_UNFILLED` | Size leaving near price, with no prints | the level was never real |

**The point a trader takes from this is the two "no direction" readings, not the three directional
ones.** They are not the same event and collapsing them loses real information. A far stack is a
magnet: it has no opinion about direction but it names a price the market may travel to. A far pull
is interest leaving and carries nothing at all. Both are honestly "no directional opinion". Only
one of them tells you where to look.

That is the general lesson and it outlives this product: **a neutral tag can mean "no opinion" or
it can mean "an opinion of a kind this column cannot hold", and a reader who cannot tell the two
apart is losing information without knowing it.**

## 1.3 Where the direction tag comes from

**Manual:** trader. **Evidence:** *convention*. **Date:** 2026-08-13.

The bullish and bearish tag on a level event is a statement about **which side just proved
something**, not about where price will go. `DEFENDED_LEVEL` reads bearish above the mid because
offers are building into the path of any rally; that is the obstacle model, and for the stacking
case it is the right model. `ABSORPTION` reads bullish below the mid for the opposite kind of
reason: the bids there were hit and price did not fall.

So the same tag arrives by two different arguments, one about an obstacle standing and one about an
obstacle being consumed and holding. A chapter should say that plainly rather than presenting one
rule.

*Not measured and it matters:* nothing here is validated against outcomes. There is no measurement
of what price did after each of the five readings, because BookSmart does not record trades and
there is no outcome column to join against. Every direction above is reasoning about mechanism, and
should be written as such.

## 1.4 "Near price" turns out to be one half hour of travel, on all three products

**Manual:** trader. **Evidence:** *measured*. **Source:** the near cut in each product's own
configuration, against 30 days of live trades from production Timescale, weekdays only, all hours.
**Date:** 2026-08-13.

Entry 1.2 turns on a near/far cut and says nothing about where the cut sits. It sits in a very
different place on each product, and the three land on the same thing once you normalise them the
right way.

| Product | "near" cut | median 30-minute high-low range | ratio |
|---|---|---|---|
| ES | 8.00 index points | 8.25 index points | 0.97 |
| NQ | 62.50 index points | 62.75 index points | 1.00 |
| Gold | 10.00 dollars per ounce | 9.60 dollars per ounce | 1.04 |

Three products, cuts that differ nearly eightfold in raw terms, and every one of them lands within
4% of that product's own median half-hour travel. Normalising by price instead does **not** work:
as a fraction of the last price the three cuts read 0.10%, 0.21% and 0.23%, a spread of 2.2x. Range
is the variable that collapses them; price is not.

**What a trader takes from it.** The question "is this level near enough to matter" is really the
question "can price plausibly reach it inside my holding time". A level roughly one half-hour's
normal travel away is reachable; one several times that is scenery, and the fact that it is stacking
or pulling cannot be checked, because price will not go and test it inside the window you care
about.

*Hedge, and it is a real one:* whether the three cuts were chosen this way on purpose is not
recorded anywhere I can find, so the agreement may be a coincidence of three separate judgement
calls rather than a designed rule. The measurement stands either way; the intent behind it does not.

⚠️ **Qualified by 1.22, 2026-08-23, and the qualification lands on the trader paragraph above rather
than on the table.** "A level roughly one half-hour's normal travel away is reachable" was never
measured here, and when measured it is false: at the full cut, reach inside thirty minutes is a fifth
to a third. The reachable distance is about **half** the cut, because a range counts travel in both
directions while reaching a level needs a one-sided move. The intent hedge is also now partly
answered in the other direction: `docs/heatmap-architecture-decisions.md:921-924` records that gold's
cut was calibrated for clustering rather than for travel, so the agreement this entry found is a
coincidence rather than a designed rule, at least for gold. **And the ratios themselves have since moved**
because volatility did, not because any cut changed. Re-running this statistic on its own window and
source reproduces it exactly; on 2026-08-23 tape the three read 1.28, 1.31 and 1.00.

## 1.5 The book's character turns over on a clock of tens of minutes

**Manual:** trader. **Evidence:** *measured*, small sample. **Source:** container logs on the
running stack, gold, one day, plus four boots across three products. **Date:** 2026-08-13.

Two timescales, both measured on the same day, both larger than a trader expects.

**Time between changes.** With a known liquidity regime running normally, gold's regime changed
after 37.7, 27.0, 17.2 and 13.3 minutes. So the book's overall character (is size building, is it
leaving, is it balanced) holds for something like a quarter hour to three quarters of an hour at a
time. It is not a tick-by-tick property and reading it as one is reading noise.

**Time to form an opinion at all.** From depth first flowing to the first readable regime took
12m32s, 13m21s, 15m12s and 17m56s across four starts. Two starts of the *same* product on the same
day differed by 34%, with depth flowing normally in both cases.

The two facts together are one lesson: **there is no fixed number of book updates that equals a
duration.** The mapping from book events to wall-clock moves by a third from one hour to the next on
one product, so any rule phrased as "after N updates" is a rule with a floating time budget, and any
rule phrased as "after N minutes" is a rule with a floating evidence budget. Pick which one you
actually mean.

*Not measured and it matters:* four starts on one day, and the inter-change gaps are one product on
one day. This is a magnitude, not a distribution. It is enough to rule out "seconds" and enough to
rule out "hours", and it should be written with that hedge intact.

⚠️ **The distribution that hedge asked for, measured 2026-09-01, and it splits the five labels into
two populations rather than confirming one clock.** Evidence: *measured*. Source:
`public.liquidity_regimes`, gold (GCZ6), the seven days to 2026-09-01T14:00Z, n=441 transitions,
every row at `sample_count` 12000 and `window_fill_pct` 1.0000, so none of this is a thin window.
Dwell is the gap to the next transition, in seconds.

| Label | n | min | median | max |
|---|---|---|---|---|
| BREAKOUT_IMMINENT | 173 | 15 | 873 | 181,064 |
| TRANSITIONAL | 87 | 4 | 52 | 2,493 |
| RANGE | 65 | 3 | 136 | 1,185 |
| DOWNTREND | 63 | 12 | 916 | 9,025 |
| UPTREND | 62 | 9 | 1,125 | 5,102 |

**What survives.** The original magnitude holds for the three labels a trader would act on:
UPTREND, DOWNTREND, and BREAKOUT_IMMINENT run 14.5 to 18.8 minutes at the median, inside the
13.3-to-37.7-minute range measured off four samples in 2026-08. So "a quarter hour to three quarters
of an hour" was right about the states that matter, on a sample a hundred times larger.

**What does not.** TRANSITIONAL is a different animal, at a 52-second median, and RANGE at 136
seconds is closer to it than to the trend labels. Reading the section title as covering all five is
wrong: two of the five turn over on a clock of *seconds to a couple of minutes*. Note also that
every label has a minimum in the 3-to-15-second range, so the median is not a floor and a single
label can appear and vanish inside one glance at the screen.

**The distribution is the classifier's as much as the market's**, and that hedge is not in §1.5. The
labels come from a latch that only moves when the classification changes, so dwell measures how long
the book's mid-relative depth skew stays inside one threshold band, not how long any market
condition lasts. The two are the same statistic only if the bands are cut where the market's own
joints are, which is untested.

*Not measured and it matters:* one product. ES and NQ were not run, and the near-24x5 gold session
mixes Asian, London and US hours into one pool with no session split.

⚠️ **And the confidence number beside the label is close to uninformative, which changes how the
whole reading should be taught.** Evidence: *mechanism*, confirmed *measured*. Each label's formula
is bounded so tightly by its own trigger that the printed value is mostly a restatement of which
label fired: a trend label cannot print below 0.60 by construction and saturates at 1.00 after two
further ticks of skew, TRANSITIONAL is capped at 0.70, BREAKOUT starts at exactly 0.50, and RANGE's
fallthrough is a hardcoded 0.40. Measured over the same 441 rows: UPTREND min 0.624 with **52 of 62
prints sitting exactly at 1.000**, DOWNTREND min 0.628 with 60 of 64 at 1.000, TRANSITIONAL max
exactly 0.700, BREAKOUT min exactly 0.500. So `UPTREND 1.00` is the ordinary case and not a strong
one, and a manual must not teach the number as a strength reading.

⚠️ **And the window the label is computed over is not a duration at all; it is a frame count, so how
long it covers is set by how fast the book updates. `liquidity_regimes.window_seconds` changes
meaning at the C8 deploy.** Evidence: *mechanism* for the arithmetic, *measured* for
the implied rate, which is re-read out of this section's own warm-up timings rather than newly
collected. Source: `indicators/liquidity/config.py:19,81`, `heatmap.py:202`, `dynamics.py`
`_detect_regime`, and §1.5 above. Date: 2026-09-02. D490.

✅ **THE DEPLOY HAS NOW HAPPENED, 2026-09-04T17:48:38Z, and the block below is history rather than a
live warning. The real boundary is three lines further down.** Everything the paragraph says about
the pre-deploy state remains exactly true OF THAT PERIOD, which is why it is kept rather than struck:
it is what a query over rows written before that timestamp will find.

⛔ **THAT DEPLOY HAS NOT HAPPENED, and this entry dated it 2026-09-02 until 2026-09-04, which is the
date the change was WRITTEN. C12, leg B of the pre-deploy council, adjudicated as D505.** The batch
carrying it is held behind a live clock defect, so **every stored row on both surfaces is still on
the BEFORE side**: `window_seconds` is 1200.0 on every row, `signal_horizon` is SESSION on every
row, and the context dict still carries a hardcoded STRUCTURAL with no window field. A query written
off the old date would have read the whole table as post-deploy and found a constant where it
expected a distribution.

🔑 **The boundary is a deploy timestamp that does not exist yet, so it has to be recorded when the
deploy runs and not before.** That is the same failure this section already names one column over,
where `sample_count` was dated at a commit rather than at the F14 deploy; the shape here is the
third variant, a date taken from the calendar on the day the code was written. **Do not split this
table by date until the deploy timestamp is written into this paragraph.**

⏳ **THE DEPLOY STARTED 2026-09-04T17:45Z, and this paragraph is the stamp the sentence above asked
for. It is HALF of it: the split is still not permitted.** The build was announced by the session
running it and the start was corroborated against an independent clock read here at
`2026-09-04T17:45:00Z`, which matters because this host runs UTC+2 and a local stamp written as `Z`
lands two hours fast.

⚠️ **A deploy START is not the data boundary, and taking it as one would repeat the exact error this
section exists to correct**, one variant further along: a date from the calendar, then a date from a
commit, then a date from the moment a build was kicked off. **Rows change side when a PRODUCT PROCESS
starts on the new image**, which is later than the build start by however long the build, the
migration and the recreate take.

📏 **So the pre-deploy side is bracketed from below rather than left open.** Measured here at
`2026-09-04T17:45:22Z`, before anything landed: the running image was still
`2026-09-01T21:14:34.123Z`, and the three products had been up since
`booksmart-booksmart-1` `11:56:25.994Z`, `booksmart-booksmart-es-1` `11:56:26.346Z` and
`booksmart-booksmart-nq-1` `11:56:26.042Z`. **Every row written by those processes is on the BEFORE
side with certainty**, whatever the deploy then does.

🔑 **The boundary is PER PRODUCT, not one instant, and that is the trap left standing here.** The
three containers restart at three different moments, so rows written between the first and the last
process start are mixed and no single date separates them. The discriminator is
`docker inspect <container> --format '{{.State.StartedAt}}'` for each of the three, read AFTER the
deploy lands, not the deploy's own start time and not the image's `Created`. Until those three
timestamps are written in below, **the instruction above stands unchanged: do not split this table by
date.**

✅ **THE BOUNDARY, and the DO-NOT-SPLIT INSTRUCTION ABOVE IS NOW LIFTED.** Deploy landed 2026-09-04,
image `Created 2026-09-04T17:47:43.466Z`, and the three product processes started:

| Product | Container | `StartedAt` |
|---|---|---|
| NQ | `booksmart-booksmart-nq-1` | `2026-09-04T17:48:38.350151205Z` |
| ES | `booksmart-booksmart-es-1` | `2026-09-04T17:48:38.360124997Z` |
| GC | `booksmart-booksmart-1` | `2026-09-04T17:48:38.366143201Z` |

**Split at each product's own timestamp.** The mixed window this section warned about is real and is
**16.0 ms wide**, nq first and gc last, so in practice a single cut at `2026-09-04T17:48:38.367Z`
separates the two regimes for every product with nothing ambiguous inside it. Every start postdates
the image, which is the check that no product survived the deploy on the old code. *Measured*, read
here at `17:52:32Z` from `docker inspect` rather than taken from the deploying session's report; the
two agree to the nanosecond.

⚠️ **Expect an EMPTY GAP of roughly 12 to 18 minutes immediately after the boundary, and do not read
it as a fault.** The classifier needs `12000 // 4 = 3000` frames before a first regime is readable,
which is this section's own warm-up figure, so the new processes write no `liquidity_regimes` row at
all until then. A query that splits at the boundary and finds nothing on the after side has run too
early; it has not found a broken detector.

🔑 **And the third surface still cannot be split at all**, which is unchanged by the deploy: the AI
context dict is gzipped whole into `signal_attempts.context_gz`, so nothing inside it says which side
it came from. Only the two `liquidity_regimes` columns are queryable by date. What the deploy does
settle for that surface is that the prompt is now the new one: measured from inside the running GC
container at `17:52Z`, `load_specialist_prompt('liquidity')` returns 37,515 characters hashing to
`50ec4907`, carries all four of `regime_shift_ticks`, `regime_shift_basis`, `regime_dwell_seconds`
and `regime_window_seconds`, and leaves no `{{token}}` unresolved. That is the same figure the
byte-identity gate pins at `2006322e`, so the live mount, the repository, and the test agree.

The regime classifier holds a deque of `trend_shift_lookback_frames` frames, 12000 in production,
and capture is throttled to at most one frame per `frame_interval_ms`, 100 ms, so 10 frames a second
is a **ceiling and not a cadence**. At R frames a second a full deque covers about `12000 / R`
seconds. Three consequences, and the first is the one that inverts the obvious reading:

- **At the ceiling the span is 1200 s, so the old stored constant of 1200.0 was the BEST case rather
  than the typical one.** A book updating slower than 10 times a second can only make the window
  *longer*. The window has no upper bound short of a session reset.
- **The SESSION-to-STRUCTURAL boundary of 1800 s is crossed below 6.67 frames a second**, which is
  two thirds of the ceiling. Nothing about the market has to change for the label to move; the book
  only has to go quiet.
- **This section's four warm-up timings are an independent third measurement of that rate and they
  land below the crossing.** The first readable regime needs `12000 // 4 = 3000` frames, plus at most
  one 5 s check interval, so 12m32s, 13m21s, 15m12s and 17m56s imply **3.99, 3.75, 3.29 and 2.79
  frames a second**. A full deque at those rates covers 3008 to 4304 seconds, 50 to 72 minutes, which
  is STRUCTURAL throughout.

🔑 **So §1.15's unresolved rate conflict now decides what a stored column says.** Its wire readings
(14.9 to 55.1 depth edits a second) would peg capture at the 10 fps ceiling and report SESSION; its
warm-up inference (3.03 frames a second on gold) reports STRUCTURAL. The four timings above are a
third walk at the same question and they agree with the warm-up family, not the wire family. That
does not reconcile the conflict, and §1.15's instruction not to lift either number stands. It does
raise the cost of leaving it unreconciled, because the answer is now written into every row.

**The correction that came with this, and it is the premise the work started from.** *Mechanism.*
Feed **age** and inter-capture **span** are different measurements. A recorded feed-lateness peak of
1,440 to 2,791 s says frames arrived late, not that consecutive captures were far apart: a stall
followed by a burst delivers old timestamps quickly and leaves the span nearly unchanged. So the
lateness record is not evidence that the window stretches, and the rate above is.

**The deploy is the boundary, there are TWO stored surfaces rather than one, and before the deploy
the two disagreed with each other.** Read against the pre-C8 source at `1f98ae63^` rather than from
memory:

| Surface | Before the deploy | After |
|---|---|---|
| `public.liquidity_regimes.window_seconds` | the nominal `12000 * 100 / 1000` = **1200.0** | the measured span |
| `public.liquidity_regimes.signal_horizon` | `classify_horizon(1200.0)` = **SESSION** | that span's class |
| the AI context dict, so `signal_attempts.context_gz` and the liquidity specialist's prompt | a hardcoded **STRUCTURAL**, with no window field at all | the measured span's class, or `None` before the first evaluation |

⚠️ **The window field in that third row is `regime_window_seconds` and not `window_seconds`, so a
grep of an unpacked `context_gz` for the bare name finds the WRONG one.** The dict spreads the
marker entries in and those carry their own `window_seconds`, meaning the flush window, at roughly a
60x scale. Prefixed at D501 for that reason. The `liquidity_regimes` COLUMN keeps the bare name; the
two are different surfaces and only the dict was renamed.

🔑 **So one detector was publishing two different horizons for the same instant**, SESSION into the
table and STRUCTURAL into the model, and neither was an observation. Both are recoverable, because
each was a constant on every row without exception, but only the table can be split by query: the
context blob is gzipped whole, so nothing inside it says which side of the deploy it came from. This
is the `sample_count` trap of the F14 deploy repeating one column over, with a second column that
cannot be queried at all. The boundary is the deploy timestamp, not a commit sha.

*A dead default, recorded so it is not re-found as a live one:* `core/types.py` also carried
`window_seconds = 600.0` and `signal_horizon = STRUCTURAL` as dataclass defaults, reasoned in a
comment from "6000 frames * 100ms". Both construction sites always passed the pair explicitly, so no
row ever carried 600.0. The comment was stale in both numbers and the defaults encoded its wrong
answer; C8 removed them rather than correcting them.

*Not measured and it matters:* nobody has measured gold's actual overnight frame rate directly, so
how often the crossing fires in production is inferred, not observed. One query against
`liquidity_regimes.window_seconds` after the deploy answers it and is the natural follow-up.

✅ **That follow-up is now RUNNABLE rather than blocked, as of the 17:48:38Z boundary above**, and it
is the thing that decides §1.15's unresolved rate conflict: the wire family predicts SESSION, the
warm-up family predicts STRUCTURAL, and the stored column now reports which. **Wait out the warm-up
gap first.** Two cautions that will otherwise cost the query its answer:

- ⚠️ **Query the COLUMN `liquidity_regimes.window_seconds`, not the dict key.** The AI context dict's
  field is `regime_window_seconds`, prefixed at D501, and the dict additionally spreads in marker
  entries carrying their own `window_seconds` at roughly a 60x scale. A grep of an unpacked
  `context_gz` for the bare name finds the wrong one.
- ⚠️ **`liquidity_regimes` is in `public`, not in `booksmart_data`.** Ask the catalog rather than
  guessing at a prefix: `select table_schema, table_name from information_schema.tables where
  table_name = 'liquidity_regimes';`

---

## 1.6 Gold's touch flickers about four times as much as ES's, and almost all of it is sub-millisecond

**Manual:** trader (book character), risk (what a quoted best price is worth). **Evidence:** *measured*,
one 300 second window per product, run concurrently on one connection. **Date:** 2026-08-14.

Two independent views of the same instrument disagree about the best bid and offer more often than a
reader would expect, and the rate differs sharply between products. Measured by comparing the
exchange's own BBO messages against a book reconstructed from the depth stream, 300 seconds each,
running at the same time so the connection and the session are held constant:

| | ES (`ESU6`) | GC (`GCZ6`) |
|---|---:|---:|
| best-price quotes compared | 4,116 | 3,467 |
| quotes where the two views disagreed | 171 (4.2%) | 583 (16.8%) |
| separate disagreement episodes | 87 | 394 |
| median episode | 0.0 ms | 0.0 ms |
| p99 episode | 55.4 ms | 46.8 ms |
| longest episode | 55.4 ms | **1,188.1 ms** |
| total time disagreeing | 0.11 s of 300 s | 1.41 s of 300 s |

**Gold's touch is roughly four times less stable than ES's** on both measures that count events: 16.8%
against 4.2% of quotes, and 394 against 87 episodes. The plain reading is that gold's best price is
being rewritten far more often relative to how much depth activity it has, which is what a thinner,
faster-turning top of book looks like.

**But the durations do not follow the counts, and that is the part worth keeping.** Gold's p99 episode
is *shorter* than ES's (46.8 ms against 55.4 ms), and both medians are zero. So gold has many more
disagreements and they are not individually longer; the extra flicker is almost entirely
sub-millisecond. Total time spent disagreeing is 0.47% of the window on gold and 0.037% on ES, a 12x
gap that comes almost entirely from event count rather than event length.

**The one exception matters more than the averages.** Gold produced a single episode of 1,188 ms,
roughly p99.75, more than twenty times its own p99 and twenty times ES's worst. That is one moment in
five minutes where the two views of gold's best price stayed apart for over a second. Nothing in this
sample says whether it was a real book event, a gap in one stream, or a scheduling stall, and one
occurrence cannot distinguish them.

**What this does not license.** One window, one session, one connection, one contract each. It says
nothing about time of day, about the open or the roll, or about NQ, and a 300 second sample cannot
characterise a tail whose interesting member occurred once. *Not measured and it matters:* whether the
4x gap is a stable property of the two products or an artifact of this particular five minutes.

⚠️ **Added 2026-08-14: the product ordering here is contested.** 1.14 measures book restructuring on
a different instrument and gets the same ordering, gold ahead of the S&P, which strengthens this
entry. 1.8 and 1.15 get the opposite ordering on message rate. They are different quantities and
1.15 lays the four readings side by side; read it before treating "how fast does this book move" as
one number. 1.11 adds what this entry lacks, which is what gold's best price costs to cross.

## 1.7 The size of a big resting level holds still overnight, and gold's book is thinner per level than NQ's

**Manual:** trader (what counts as a large resting order), risk (whether "large" needs recalibrating
intraday). **Evidence:** *measured*, 600 seconds per product, 12,000 samples each, overnight session.
**Date:** 2026-08-14, 05:05 to 05:17 ET.

Sampling the whole visible book every 50 ms and taking the 99th percentile of resting level sizes, so
the number answers "how big is a big level right now", recomputed every 10 seconds:

| | NQ (`NQU6`) | GC (`GCZ6`) |
|---|---:|---:|
| samples | 2,435,860 | 2,307,386 |
| levels resting per snapshot | 203.0 | 192.3 |
| p99 level size, median over the run | **28 lots** | **11 lots** |
| p99 level size, range over the run | 19 to 35 | 8 to 41 |
| how often that figure changed | 5 times in 10 min | 17 times in 10 min |

**Two products, similar level counts, very different level sizes.** Both carry about 200 resting levels
at any moment, but NQ's 99th-percentile level is around 28 lots where gold's is around 11. So a 15 lot
order is unremarkable on NQ and sits near the top of the distribution on gold. A size threshold that
means "large" cannot be shared between them, and it is not obvious from level *counts*, which match.

**The figure is stable overnight.** NQ spanned 1.25x after the first minute and sat on one value for the
last 6.5 minutes unchanged; gold spanned 1.56x. So "large" is not a fast-moving target in the overnight
session, and a threshold set once holds for tens of minutes.

**One excursion, and it is probably the instrument.** Gold printed a single reading of 41 lots at one
recompute and returned to 10 immediately after, never approaching it again. That reading falls in the
window where the observing book was still filling, about a third of its eventual density, which inflates
any one large level's weight at the 99th percentile. Treat it as unexplained rather than as evidence of a
real regime.

**What this does not cover, and it is the case that matters most.** *Not measured and it matters:* this is
the overnight session, four and a half hours before the New York open. The behaviour worth knowing about,
a large level placed and then pulled, belongs to the open. Nothing here says what "large" does when the
session turns over, and one 10-minute window per product cannot say.

## 1.8 The depth wire is one price level per message, and NQ churns its book about four times as fast as ES

*Mechanism, and measured twice five weeks apart.*

Every message on the market-by-price feed carries exactly one price level, on exactly one side. Not one
carries two levels, and not one carries both sides at once. This was first measured on the live wire
(39,631 of 39,631 messages, maximum payload 97 bytes), and then confirmed independently against a stored
tape from 2026-07-08: all 2,045 archived gold rows hold a single level, one side populated and the other
empty. Two different instruments, two different dates, one shape.

The consequence is a mechanism rather than a preference. **The depth feed is a stream of edits, not a
stream of pictures.** Nobody watching it ever receives the book; they receive the changes and must build
the book themselves, and a level that never changes is never mentioned. A full picture arrives only at the
moment of subscribing, which means an observer who joins late is blind to exactly the resting size that
has been sitting still, which is the size a trader most wants to see.

**Rate, and it separates the products.** Passive count over 90 seconds of the overnight session,
2026-08-14 at about 05:50 New York time:

| product | depth edits per second | bytes per message |
| --- | --- | --- |
| NQ | 55.1 | 84.9 |
| gold | 29.9 | 86.9 |
| ES | 14.9 | 84.8 |

NQ rewrites its book roughly **3.7 times as fast as ES**, and gold sits between them at twice ES. Read
alongside 1.6, where gold's *touch* flickers about four times as much as ES's, the two orderings differ:
gold leads on flicker at the top of book but NQ leads on total book churn. Those are different phenomena
and a single "how fast is this instrument" number would blur them.

*Not measured and it matters:* this is the overnight session. The daytime multiplier is unknown, and any
sizing that depends on message rate scales with it.

⚠️ **Added 2026-08-14: the daytime question above is now partly answered, and the answer conflicts
with this entry.** Two afternoon readings put the S&P's depth rate above its overnight figure and the
Nasdaq's below, so the ordering here does not survive the session turn, and a third reading inferred
from buffer fill time reorders all three products and is an order of magnitude smaller. 1.15 sets the
four readings out together and states what is settled and what is not. The multiplier this entry asks
for is still not measured. 1.14 is a third ordering again, on book restructuring rather than message
rate.

## 1.9 "Large" is stable overnight and is not at the open, and the two products move opposite ways

**Manual:** trader (what counts as a large resting order, and when the answer changes), risk (whether
"large" needs recalibrating intraday, which 1.7 left open). **Evidence:** *measured*, 27 minutes per
product spanning the cash open, 162 readings each. **Date:** 2026-08-14, 09:25 to 09:52 New York time.

This is the case 1.7 named and could not reach: the same 99th-percentile resting level size, sampled the
same way, but across the New York open instead of overnight.

| | NQ (`NQU6`) | GC (`GCZ6`) |
|---|---:|---:|
| p99 level size, before the open | 14 to 17 lots | 25 to 27 lots |
| p99 level size, after the open | 15 to 30 | 21 to 41 |
| median over the run | 22 | 27 |
| worst swing inside any 4 minutes | **1.43x** | **1.95x** |
| the same figure overnight (1.7), median | 28 | 11 |

**Gold's "large" more than doubles between the overnight session and the cash open**, from a median of 11
lots to a median of 27. NQ's does not; it is if anything lower at the open than it was overnight. So a size
threshold carried across the session turn is wrong on both products and **wrong in opposite directions**,
too low on gold and too high on NQ. That is worse than a single shared error, because a desk that corrects
one product by feel will move the other further from the truth. This is the robust finding here and it
rests on the whole run, not on any single moment in it.

**The opening bell is not the event.** Neither product moved at 09:30:00. Gold sat flat at 27 from four
minutes before the bell to two minutes after it, and NQ oscillated across the same range throughout.
Whatever repositions the book around the open, the opening print itself is not the trigger, and a desk
waiting for the bell to tell it that "large" has changed will be reading the wrong moment.

**Gold showed one excursion that looks like a wall placed and pulled, and it must not be built on.** About
ten minutes after the open the 99th percentile climbs from 28 to 41 inside 20 seconds, holds near 40 for
about 70 seconds, then falls to 21 and sits there for five minutes. That is the shape a large resting level
entering and then leaving the book would make. *Not measured and it matters, and this is a confound rather
than a caveat:* the machine hosting the observer was already failing during that exact window. Its data
pipeline had been frozen since two minutes after the bell and the host returned its first error thirteen
seconds after the excursion ended. Nothing separates a real wall from an observation artifact here. The
reading is recorded because the shape is worth recognising, and **no trading conclusion should rest on it
until a clean run reproduces it.** Arguing that it is real: the observer held an exact ten-second sampling
cadence throughout and never touched the failing component. That is inference, not measurement.

**NQ did none of this.** Over the same 27 minutes it only climbed, 14 to 17 before the open, up to 23
through the first fifteen minutes, one step to 29 and then flat for the last five and a half. No excursion,
no reversal. Two products, one clock, and only one of them has an event, which is itself a reason to treat
the gold excursion carefully rather than as the session's signature.

**The practical reading.** Overnight, a threshold set once holds for tens of minutes (1.7). At the open it
does not, and the drift is real on both products even setting the disputed excursion aside: gold changes
its figure about once a minute and NQ about once every thirty seconds, against once every two minutes for
NQ overnight. So "recalibrate at the open" is justified. "Recalibrate continuously" is not supported, since
the total spread across the whole window is only about a factor of two.

*Not measured and it matters:* one open, one day, one window per product, and the second half of that
window measured on a degrading host. The observing book was also built from increments with no starting
picture, so every depth figure here is a lower bound (1.8). A clean re-run across an open is worth more
than another overnight window.

## 1.10 Top of book on the S&P holds nine times what gold or the Nasdaq hold, and only the S&P's changes across the session

**Manual:** trader (what a large order looks like at the touch), risk (whether the figure needs
recalibrating intraday). **Evidence:** *measured*, seven weekdays, full population, n = 20.0M S&P
regular-session values, both sides pooled. **Date:** 2026-07-30.

**Source:** `docs/work-inventory.md` D162, restated in `docs/es-calibration-plan.md:188-198`.

Level-one resting size in the regular session:

| | mean | p50 | p90 | p99 | overnight mean |
|---|---:|---:|---:|---:|---:|
| S&P | **17.86** | 17 | 31 | 52 | 9.36 |
| gold | 1.96 | 1 | 3 | 7 | 1.85 |
| Nasdaq | 1.86 | 2 | 3 | 5 | 1.61 |

The S&P's front queue is about nine times the other two. It is also the only one of the three that
changes across the session boundary: the S&P nearly doubles from overnight into the cash session, a
clean 1.9x, while gold (1.96 against 1.85) and the Nasdaq (1.86 against 1.61) barely move at all.

**A top-of-book statistic on the S&P has to state which session it was taken in.** The first version
of this measurement was drawn entirely overnight, 22:34 to 04:34 UTC, and came out about two times
away from the regular-session answer. The same error on gold or the Nasdaq would have been almost
invisible, which is why it survived long enough to be shipped.

*Extends 1.7 and 1.9, and the pair has to be read carefully.* Those measure the 99th percentile of
**all** resting levels and put the Nasdaq's levels well above gold's, 28 lots against 11 overnight.
This measures **level one only**, and puts the Nasdaq's touch at about the same as gold's. Different
quantities, not a contradiction, but a reader will assume otherwise unless both entries say so. This
also answers, for level one on the S&P, the session question 1.7 flagged as not measured.

⚠️ **The nine-times ratio and the 17.86 have both moved since. See 1.16**, measured 2026-08-20: the
S&P's regular-session touch runs about 40 and the ratio to gold about nineteen. The figure above was
correct when it was taken, and every setting derived from it inherits an input that has moved.

## 1.11 Gold quotes a five tick spread while showing one contract at the touch

**Manual:** trader. **Evidence:** *measured*, 5.15M quotes. **Date:** 2026-07-30.

**Source:** `docs/es-calibration-plan.md:43-44`.

Gold's tick is ten cents and its average quoted spread is **5.2 ticks, about 52 cents**. Top-of-book
depth over the same population is **p50 1, p75 2, p90 3, p99 5 contracts**, averaging 1.8 a side.

So gold's quoted market is wide and thin at the same time. Crossing it costs roughly **$52 a
contract** before any slippage, and a trader lifting two contracts is usually taking the whole
displayed offer. The two facts belong together: the cost of crossing is not the whole cost, because
the size available at that price runs out almost immediately.

*Sits under 1.6*, which measures how often two views of gold's best price disagree but not what that
price costs to cross. It is also the missing denominator for 1.7 and 1.9, which give resting size
with no spread beside it.

*1.16 gives the same pair of numbers for all three products* on one narrow window, where gold reads
3.21 ticks rather than the 5.2 here. Different populations, so treat that as a second reading and
not as a correction; whether gold's spread has actually narrowed is not answered by either.

## 1.12 The size of a single price level's change is four times larger on the S&P than on gold

**Manual:** trader. **Evidence:** *measured*. **Date:** 2026-07-29.

**Source:** `docs/work-inventory.md` D149 and D156.

Over one shared 87-minute wall clock, the median change at a single price level per minute was **gold
1.045, S&P 4.341, Nasdaq 1.441**. The S&P runs about three times the Nasdaq and four times gold.

**Use the median, not the pooled mean.** The pooled mean gives 4.85 for the same ratio, inflated by a
single S&P window that reached 11,383.

The tail of the same quantity, over about 35 one-minute windows per product, is the largest per-level
change inside a window: **gold p50 5, p90 10.0, max 14; S&P p50 52, p90 106, max 225; Nasdaq p50 15,
p90 36.5, max 114.** The S&P also carries far more active levels, a median of **249 changing levels a
minute with a maximum of 752**.

*Complements 1.7 and 1.8.* Those measure resting size and message rate. This is the third quantity,
the size of the change at a level, and it is not derivable from the other two.

## 1.13 Most stack and pull happens at a level the trader already has on the chart, and gold produces most of it

**Manual:** trader. **Evidence:** *measured*, fourteen days of thirty-minute buckets. **Date:**
2026-07-30.

**Source:** `docs/work-inventory.md` D160 and D159.

Stack and pull events were present in **46% of gold's buckets (311 of 672), 38% of the Nasdaq's (258)
and 11% of the S&P's (73)**, with a median of **27 events per active bucket on gold, 7 on the Nasdaq
and 3 on the S&P**. Gold exceeded fifty events in 100 of its 311 active buckets and peaked at **238
events across 69 distinct price levels** in one thirty-minute window, where the S&P and the Nasdaq
peaked at 36 and 27.

**The at-a-key-level flag is true on 59% to 83% of events, with no nulls anywhere.** So most of this
activity happens at levels a trader already has drawn, rather than at arbitrary prices. That is the
part worth carrying: the surface is not reporting noise scattered through the book.

The typical size change differs about ninefold across products: median absolute volume change **S&P
126, Nasdaq 44, gold 14**.

⚠️ **The S&P column is a floor, not a measurement of the S&P's book.** D160 traces the S&P's low count
to a detection threshold left at an unrevised placeholder, so the true S&P rate is higher by an
unknown amount. Gold and the Nasdaq stand. A second measurement of the same surface (1.14) sets that
threshold per product and was known to be loose on the S&P and the Nasdaq as well, so **no absolute
rate on this surface is safe yet. The orderings are.**

*Extends 1.1 to 1.5*, which say what a stack or a pull means but not how often either occurs.

## 1.14 Stack and pull arrive in bursts, with hours of nothing between them

**Manual:** trader. **Evidence:** *measured* twice, on different windows. **Date:** 2026-08-11 (D172)
and 2026-08-06 (the tape and SVI sprint).

**Source:** `docs/work-inventory.md` D172, and `docs/tape-svi-sprint-2026-08-06.md:518-522` and
`:533-539`.

The gap between one liquidity marker and the next has a **median of zero seconds** and a maximum of
**43,001 seconds, 11.9 hours, on the S&P**. Both ends are the finding. The sprint measured the same
shape over 24 hours and fills in the middle of the distribution:

| | mean gap | max gap | events per hour |
|---|---:|---:|---:|
| S&P | 483.9 s | **43,000.9 s (11.9 h)** | 7.3 |
| Nasdaq | 268.0 s | 16,912.0 s (4.7 h) | 13.4 |
| gold | 103.8 s | 15,496.8 s (4.3 h) | **34.6** |

So the events come several at a time or not at all, and **the thinnest book produces by far the most
visible restructuring**. A trader looking at this surface at a random moment is quite likely to see
either a cluster or an empty panel, and neither is representative of the day. An empty panel is the
normal quiet state here, not a fault.

⚠️ **The ordering is safe and the absolute rates are not**, for the reason 1.13 gives: the size
threshold deciding what counts as a stack or a pull is set per product, and was known to be loose on
the S&P and the Nasdaq when this was measured.

*Same ordering as 1.6*, where gold's touch flickers about four times as much as the S&P's, on a
different instrument. *Opposite ordering to 1.8*, where the Nasdaq leads on total book churn. 1.8
already explains why those are different phenomena; this is a third one, and 1.15 records what
happens when all of them get read as a single number.

## 1.15 How fast the book updates has five measurements, they fall into two families, and the families are measuring different things

**Manual:** trader, and study design. **Evidence:** *measured*, in conflict. Filed so it is not
re-derived from any one half. **Date:** 2026-07-29 (D147, D150), 2026-08-06 (the tape and SVI
sprint), 2026-08-11 (D172), against 1.8's figures of 2026-08-14.

**Source:** `docs/work-inventory.md` D147, D150 and D172; `docs/tape-svi-sprint-2026-08-06.md:574-582`;
and 1.8 above.

Four readings exist of what looks like one quantity. Three disagree with 1.8, and two disagree with
each other.

| reading | S&P | Nasdaq | gold | what it counted |
|---|---:|---:|---:|---|
| 1.8, overnight | 14.9 | **55.1** | 29.9 | depth edits a second, counted on the wire |
| D150, NY afternoon | 22.5 | 36.8 | not given | depth edits a second, counted on the wire |
| D147, NY afternoon | 41.8 | **66.8** | 10.4 | all futures subjects, trades and quotes and depth |
| the sprint, from warm-up | 3.64 | 4.90 | 3.03 | frames a second, inferred from buffer fill time |
| **direct, from stored transitions (2026-09-02)** | **3.12** | **5.32** | **3.39** GCZ6, **2.95** GCQ6 | frames a second, differenced off consecutive `liquidity_regimes` rows below saturation |

**On the session question the direction is indicative and the multiplier is still not measured.**
Against 1.8's overnight depth figures the S&P's rate rises about 1.5 times into the day while the
Nasdaq's falls. Both daytime readings were taken on a different day and by a different method from
1.8, so only one thing is settled: **the ordering is not stable across the session, so an overnight
message rate cannot be used to size anything that runs in the cash session.**

**On the frame-rate question the conflict is sharper and is unresolved.** Inferring a rate from how
long a 3,000 frame buffer takes to fill puts gold below the S&P; the wire puts gold above it. The
inferred numbers are also an order of magnitude smaller throughout. Capture is capped at ten frames a
second, which explains the level but not the reordering: at 29.9 edits a second gold should fill
nearly every slot and approach the cap, and it measures 3.03. **Do not lift either number as the book
update rate until one query reconciles them.** The candidates are that the warm-up path is not
counting what it appears to count, or that the sampler is starved by something other than message
arrival.

⚠️ **One of these numbers was already withdrawn at its source, and the two independent walks that
produced this entry did not notice.** D172 reports classifier cadences of **10.43, 5.62 and 2.95**
frames a second for the S&P, the Nasdaq and gold. The tape and SVI sprint withdrew the 10.43 figure
on the ground that a number above the ten-a-second cap cannot be a frame rate. So a reader coming to
D172 alone will take a retracted number as current. The surviving warm-up figures are the sprint's,
in the table above.

⚠️ **And one data fact belongs with all of it.** On 2026-07-29 the order-by-order feed delivered
**zero messages on all three products** while the price-level feed flowed normally. Any statistic
computed from individual orders over that window is empty by construction, not by market behaviour.

🔀 **ADDED 2026-09-02 (D499). A fifth reading, and it is the first DIRECT measurement of the frame
rate rather than an inference from how long a buffer took to fill. It does not settle the conflict by
splitting the difference; it settles it by showing there are two quantities here and not one.**
**Evidence:** *measured*. **Source:** `public.liquidity_regimes`, 2026-08-04 to 2026-09-02, read with
`psql`; recorded in D499 and in `tasks/cob-regime-followups-2026-09-02.md` §1.

**The method, which is the part worth reusing.** `sample_count` on a stored regime transition is
`len(self._regime_frames)`, so two consecutive transitions for one instrument, taken while the deque
had not yet saturated, give the frame rate directly as the change in `sample_count` over the change in
time. No instrumentation, no deploy, and it reads the same counter the classifier itself runs on.
Pairs are kept only where `sample_count` strictly increases, stays under 12,000, and the gap is 20 to
3,600 s.

**The frame-rate family now has two independent methods and they agree on all three products.**
Against the sprint's warm-up figures the direct medians land at S&P 3.12 against 3.64, Nasdaq 5.32
against 4.90, gold 3.39 against 3.03. Gold's older contract is closer still: **GCQ6's 2.95 matches
D172's gold cadence of 2.95 exactly.** Read that as corroboration and not as a coincidence worth
leaning on: the two were produced by different methods on different tape, and an exact match to two
decimals between a differenced counter and an inferred fill time is luckier than either method is
precise.

🔑 **So the sentence above, "do not lift either number as the book update rate", is refined rather
than lifted: there is no single book update rate, and the two families were never candidates for the
same slot.** The wire family (1.8, D150, D147) counts depth edits arriving on the wire. The frame
family counts frames the classifier actually appended. **Evidence:** *mechanism* for the gap between
them, and it is documented in the code rather than measured end to end: capture is throttled to at
most one frame per 100 ms, which caps the frame family at 10 a second whatever the wire does, and the
throttle slot is consumed **before** the BBO guard, so a frame rejected by the guard burns a slot
without appending. That is why 29.9 wire edits a second on gold can coexist with about 3 frames a
second, and it is the candidate this entry's older text was asking for. **It is not yet measured
directly**, and it would be, by counting guard rejections against throttle slots over one session.

**Two figures that fall out of it and are used elsewhere.** A full 12,000-frame deque therefore covers
a median 3,535 s on GCZ6, 4,019 s overnight and 2,516 s in the cash session, so the nominal 1,200 s
that the horizon classifier used before D490's C8 was the best case rather than the typical one. And
the share of measured pairs fast enough for a full deque to still read SESSION rather than STRUCTURAL
is GCQ6 2.7%, GCZ6 4.4%, ESU6 9.9%, **NQU6 28.1%** - so the instability in that label is a Nasdaq
phenomenon, not a gold one. That asymmetry is what decided D499 item 5.

⚠️ **The rate is not one number per product either, and the session split is larger than the gap
between two of the products.** GCZ6 runs a 2.99 median overnight against 4.77 in the cash session,
p90 4.46 against 6.90, so a figure quoted without its session is about as informative as no figure.
This is 1.8's own warning, arriving from the other direction.

📏 **Two controls came free in the same query and both check the instrument rather than the market.**
`min(sample_count)` is exactly **3,000** on all four instruments, which is the classifier's
quarter-of-the-lookback floor showing up in production data rather than being read out of the source;
and saturation is ordinary rather than exotic, with GCZ6 at a full deque on 1,035 of 1,331 rows
(77.8%), NQU6 2,762 of 3,325, ESU6 1,241 of 1,951, GCQ6 1,172 of 1,376. The second one matters for
reading this entry honestly: **the pairs this rate is computed from are the unsaturated minority**, so
they are drawn from warm-up and post-reset stretches rather than uniformly from the tape.

🔀 **NARROWED 2026-09-04 (D501), after a two-model council attacked this figure from both legs and
both concluded it survives. It is a rate over RETAINED UNSATURATED TRANSITION PAIRS, not over the
tape, and there are TWO selection mechanisms rather than the one above.** **Evidence:** *mechanism*
for both; neither is measured. The second is that `sample_count` is a deque length a restart resets,
so a pair straddling one reads a fall and is filtered out, while a pair whose reset still left the
count rising is retained with a rate that is wrong. 🔑 **The two push in OPPOSITE directions and
neither leg could dismiss the other's, so the direction of the net bias is not established and is
not claimed here.** What would settle it: a monotone appended-frame counter segmented by a persisted
reset generation, or a re-run off per-row measured `window_seconds` once enough post-C8 rows exist,
which is DE-50's gate anyway. **Until then quote the figure with its population attached**, because
the bare number reads as a property of gold's book and it is a property of gold's book during
warm-up.

*This answers the open question at the end of 1.8, and partly disagrees with both 1.8 and 1.6.* Both
of those carry a pointer here.

## 1.16 The S&P's touch has roughly doubled since late July while gold's has not moved, so 1.10's nine-times figure is now about nineteen times

**Manual:** trader (what a large order looks like at the touch), risk (whether a figure derived from
the touch needs re-deriving). **Evidence:** *measured*, five weekly windows, full population,
n = 17.0M S&P sides in the final week. **Date:** 2026-08-20.

**Source:** production Timescale, `public.bbo_quotes`, regular session only (09:30 to 16:00 New
York), weekly means of `(bid_size + ask_size) / 2`, front month throughout so no roll is involved.
D291.

| week beginning | S&P | gold | Nasdaq |
|---|---:|---:|---:|
| 2026-07-20 | 21.97 | - | 2.04 |
| 2026-07-27 | **17.46** | - | 1.81 |
| 2026-08-03 | 27.04 | 2.10 | 2.04 |
| 2026-08-10 | 36.17 | 2.20 | 2.32 |
| 2026-08-17 | **40.63** | 2.21 | 2.43 |

Quote counts per week are stable, 6.7M to 8.6M on the S&P, so this is not a sampling artefact. Over
the same five weeks gold is flat within 5% and the Nasdaq is up about 19% off its trough, against
**the S&P up 133%**.

The distribution over the last full week, per side: S&P mean **40.89**, p50 37, p75 55, p90 73, p99
130, max 1,073. Gold mean 2.20 and Nasdaq mean 2.41, both p50 2, p75 3, p90 4, p99 7. **So the S&P
now rests about 18.6 times gold's size at the touch and the Nasdaq about 1.1 times it.** The Nasdaq
keeps a gold-shaped book rather than an S&P-shaped one, which is the part a reader will not guess
from the two being the equity-index pair.

**The spread beside it is what makes the depth mean something**, and it separates the three the same
way. Over the same window and session the S&P averages **1.20 ticks** with p50 and p90 both exactly
1; the Nasdaq 2.67 with p50 3; gold 3.21 with p50 3. The S&P is locked one tick wide with a large
queue in front of you. The other two are three ticks wide with almost nothing resting. Queue
position, joining the bid, and how much size has to clear before price moves are three different
questions on those two structures.

**What follows for a reader.** Any figure derived from the S&P's touch by parity with another
product is now roughly half what the same derivation gives today. The heatmap wall setting is the
worked example: `min_cluster_volume: 45` came from gold-touch parity on the July value, `5 x 9.112`,
and the same derivation on today's ratio gives about 93. That was not a defect when it was taken; it
is a figure whose input moved. The calibration plans carry a re-derive rule at 20% drift and a 133%
move fires it.

*Not measured and it matters:* nothing here separates a genuine thickening of the S&P's book from a
change in how S&P sizes are reported to us. All three products share one bridge and one recorder,
and gold and the Nasdaq did not move the same way, which argues against a global reporting change
but not against a per-product one. Settling it needs an outside reference for S&P top-of-book depth
across July and August, which this system does not hold. Five weeks is also a short series and it
contains no macro shock.

*Supersedes the ratio in 1.10 and the spread figure in 1.11, and does not supersede either entry.*
1.10's session finding stands and is the reason this measurement is regular-session only; its 17.86
was correct on 2026-07-30 and sits inside the trough week here. 1.11's gold spread of 5.2 ticks is
measured on a different and larger population, so read the 3.21 above as this window rather than as
a correction to it. Whether gold's spread has genuinely narrowed is a separate question and is not
answered here.

*Answered on 1.17 below, for the gold spread question this entry leaves open, and narrowed on 1.18
for the reporting question.*

## 1.17 Gold's spread is a property of where the front month sits in its own life, and the five tick figure is what an expiring contract looks like

**Manual:** trader (what it costs to cross, and when), risk (a spread figure quoted without its
contract). **Evidence:** *measured*, full population, regular session only, n = 6.81M gold quotes
across the two contracts. **Date:** 2026-08-20.

**Source:** production Timescale, `public.bbo_quotes`, 09:30 to 16:00 New York, weekly means of
`ask - bid` divided by the 0.10 tick, split by contract, one-sided quotes excluded. This entry
exists because 1.16 measured gold at 3.21 ticks against 1.11's 5.2 and said in its own words that
whether gold's spread had genuinely narrowed was a separate question and not answered there. D315.

| week beginning | `GCQ6` | `GCZ6` |
|---|---:|---:|
| 2026-07-06 | 4.08 | - |
| 2026-07-20 | 3.59 | - |
| 2026-07-27 | 4.84 | - |
| 2026-08-03 | **5.31** | **3.63** |
| 2026-08-10 | - | 3.21 |
| 2026-08-17 | - | 3.09 |

**The week of 2026-08-03 is the whole finding, because both contracts are liquid enough to measure
in the same sessions.** The outgoing front month quotes 5.31 ticks and the incoming one 3.63, a 46%
difference between two contracts on the same product in the same hours on the same days. Nothing
about the market changed between those two numbers. The contract did.

Read the two columns and the mechanism is plain. A front month **widens as it dies**: gold's runs
4.08, 3.59, 4.84, 5.31 and ends at its widest. The next one **tightens as it matures**: 3.63, 3.21,
3.09. So a spread reading is a reading about a point in a contract's life as much as about the
product, and the range across one cycle is about 1.7 times.

**That reproduces 1.11 rather than refuting it.** 5.2 ticks is almost exactly what a gold front
month quotes in its final weeks, and 5.31 is what the expiring contract measured here. The figure
was never wrong. It was a figure about an expiring contract, carried forward as though it were a
figure about gold. The current front month is **3.09 ticks**, and that is the number a derivation
should use today, with the caveat that it will widen again on the way to December.

**The comparison beside it, over the same six regular sessions (2026-08-11 to 08-18), because the
shape matters more than the mean.** The S&P is one tick wide on **97.0%** of its quotes, with p50,
p90, and p99 all exactly 1. The Nasdaq is one tick wide on **3.4%** of its quotes, p50 3, p99 5.
Gold is one tick wide on **1.9%**, p50 3, p99 5. The two three-tick products get there differently:
the Nasdaq's mean is 2.62 ticks with a longer tail, gold's is 3.16 with a shorter one. **A trader
crossing the S&P pays one tick essentially always; on the other two, paying one tick is the rare
case rather than the normal one.**

Across all 33.7M quotes in that window there was **not one locked or crossed book**, which is worth
saying because it means the spread distribution has no lower tail to argue about: the minimum is one
tick and it is reached only on the S&P.

*Not measured and it matters:* one cycle, on one product. Gold rolls quarterly and this is a single
handover, so whether 1.7 times is the usual amplitude or this handover's amplitude is unknown. The
equity index products did not roll inside the stored window, so nothing here says their spread
behaves the same way, and 1.16 already measured that their spread does not behave like gold's in
level.

## 1.18 Contract age moves top of book by about a third on gold, which is real and is nowhere near enough to explain the S&P doubling

**Manual:** risk (whether a figure derived from the touch can be locked). **Evidence:** *measured*
for gold, *not measured and it matters* for the S&P. **Date:** 2026-08-20.

**Source:** same query and window as 1.17, on `bid_size` and `ask_size` pooled rather than on the
spread. D315.

| week beginning | `GCQ6` | `GCZ6` |
|---|---:|---:|
| 2026-07-06 | 1.88 | - |
| 2026-07-20 | 2.00 | - |
| 2026-07-27 | 1.91 | - |
| 2026-08-03 | **1.67** | **2.10** |
| 2026-08-10 | - | 2.20 |
| 2026-08-17 | - | 2.21 |

Gold's book thins at the touch as its front month expires and builds as the next one matures, the
same shape as the spread in 1.17 and pointing the same way: the dying contract is thin and wide, the
maturing one is deep and tight. The **full range across one handover is 1.67 to 2.21, about 32%**.

**That is the number to hold against 1.16, and it settles one of the two candidate explanations
there.** The S&P's touch rose 133% over five weeks with **no roll at all**, `ESU6` being front month
throughout. Contract age is a real driver, now measured, and on the only product where a whole cycle
is visible in the stored window it is worth about a third. It cannot produce four times that on a
contract that did not change. So maturation is not the explanation, and 1.16's move stands
unexplained rather than explained away.

**A second correction this measurement forces on the reading of 1.16, and it points the same way.**
1.16 records gold as flat within 5% over the five weeks, which was the control against a global
reporting change. Split by contract, gold is not flat: it falls to 1.67 and then climbs to 2.21. The
flatness is an artefact of averaging across the roll, where a dying contract and a maturing one move
in opposite directions inside the same weeks. The control still holds, because 32% in opposite
directions is not 133% in one, but it is a weaker control than it looked.

*Not measured and it matters:* what did move the S&P. The two candidates 1.16 named, a genuine
thickening and a change in how sizes are reported to us, are both still open, and neither can be
settled from inside this system. An outside reference for S&P top-of-book depth across July and
August would settle it in one query and we do not hold one.

## 1.19 A book rebuilt from updates alone shows about a third of the resting depth near price, and half of gold's real book sits more than fifty dollars away

**Manual:** trader. **Evidence:** *measured*, on a single snapshot, which is stated in full
below because it is this entry's main weakness. **Source:** a full-depth image of the gold front
month (`GCZ6`) taken 2026-08-21 08:58:10Z, read against §64 of `docs/heatmap-feasibility.md`,
which measured the same band passively over 12,000 samples on 2026-08-14. The price at the time
is the range of live trades over the six minutes around it, 4637.1 to 4642 across 512 prints.
**Date:** 2026-08-21.

Two ways of learning what a futures book holds disagree by a factor of three and a half.

A **passive** consumer attaches to the depth stream and learns a price level only when something
at that level changes. Every order resting quietly since before it attached is invisible, and
stays invisible until it moves. Measured that way over ten minutes of overnight tape, gold
carried **192.3** live price levels within about fifty dollars either side of the mid.

A **full-depth image** is the book as the exchange holds it, sent once on request. Taken at 04:58
New York time on 2026-08-21, gold carried **673** price levels in the same band: **3.50 times**
what the passive count sees.

**The second number is the more surprising one.** The image held **1,310** resting levels in
total, spanning **1000.0 to 6000.0** against a market trading near 4,640. So **48.6 per cent of
the resting book sat outside** the fifty-dollar band, where the passive measurement put that
share at **1.4 per cent**. Both are right about what they measured. A passive reconstruction
contains only levels that changed while it watched, and levels change near the price, so it is
biased toward the touch by construction and cannot see the far book at all.

**What a trader takes from it.** Depth read off a screen switched on mid-session is a lower
bound, and the shortfall is neither small nor uniform. It is worst for the quiet levels, which
are exactly the resting size a stack-and-pull read is about, and worst again immediately after a
reconnect. The far book it cannot see is mostly noise at these distances, but its absence is why
a passive count makes the book look far more concentrated around price than it is.

*Not measured and it matters:* this is one instant on one product, set against a
12,000-sample average. It does not say whether 3.50 times is stable through the session,
whether the ratio is larger at the open, or whether the S&P and the Nasdaq sit anywhere near it.
Each of those needs one more image on that product.

**UPDATED 2026-08-24: the Nasdaq's image landed, and it splits this entry's two findings apart.**
*Measured*, a second full-depth image, `NQU6` at 2026-08-24 08:13:11.8Z. It was taken the same way
and read against the same §64 passive baseline for the same product. The Nasdaq traded 29,164.50 to
29,188.25
over the six minutes around it across 457 prints, and its band is 512 ticks either side at a
quarter-point tick, so roughly 29,048 to 29,304.

| | gold, 2026-08-21 | Nasdaq, 2026-08-24 |
|---|---:|---:|
| passive levels near price (§64) | 192.3 | 203.0 |
| image levels in the same band | **673** | **642** |
| ratio, image over passive | **3.50x** | **3.16x** |
| total resting levels in the image | 1,310 | **2,216** |
| share of the book outside the band | 48.6% | **71.0%** |

**The first finding holds and now generalises; the second does not, and that is the useful half.**
The passive undercount is close to the same on both products, three and a sixth against three and a
half, so a screen switched on mid-session understates near-price depth by roughly the same factor
whichever of these two you trade. **The far book is where they part.** The Nasdaq's image carries
**2,216** resting levels against gold's 1,310, and **seven-tenths of them sit outside the band**
where gold puts half. So this entry's title is right about gold and understates the Nasdaq: the
share of the book a near-price view cannot see is a per-product property, not a constant.

*Not measured and it matters, and it is the same gap on both products:* the image's extremes are
reported but not explained. Gold spans 1000.0 to 6000.0 around a price near 4,640, which is wide but
plausible; the Nasdaq spans **500.0 to 295,370.0** around a price near 29,176, where the top of that
range is more than ten times the traded price. Whether those far entries are genuine deep limit
orders or something the feed pads the book with is unsettled, and until it is, the 71.0 per cent is
an upper bound on how much genuine resting depth a passive view misses. Tracked as **DE-19** in
`docs/work-inventory.md`. Nothing above depends on it except that one share: the in-band counts, the
ratio, and the comparison between products are unaffected either way. **The S&P still owes its
image.**

## 1.20 All five readings occur on live tape, and the near-price ones are seven in ten

**Manual:** trader. **Evidence:** *measured*, on the production record, pooled across all three
products. **Source:** `SELECT marker_state, count(*) FROM public.liquidity_dynamics GROUP BY 1`
against the production Timescale instance, run 2026-08-21. **Date:** 2026-08-21.

Entries 1.1 to 1.4 ruled how a stack or a pull should be read, and that ruling was made before
anything had produced the five readings at scale. The production record now carries **8,306**
classified markers, and the split says the scheme divides live tape rather than collapsing onto
one label.

| Reading | Markers | Share |
| --- | ---: | ---: |
| Defended level (stack, near price) | 2,912 | 35.1% |
| Pull unfilled (pull, near price, nothing traded) | 2,140 | 25.8% |
| Magnet target (stack, far from price) | 1,303 | 15.7% |
| Interest fading (pull, far from price) | 1,068 | 12.9% |
| Absorption (pull, near price, traded) | 883 | 10.6% |

Three things in it are worth a trader's attention.

**Stacking and pulling arrive in almost equal number.** 4,215 stacks against 4,091 pulls, which is
50.7% to 49.3%. Neither side of the book's behaviour is the exception.

**Near price is where most of it happens.** The three near-price readings are 5,935 of 8,306, or
**71.5%**. The distance test is therefore carrying most of the load. Had "near" been a rare
qualifier, four fifths of the record would have been far-book activity and the distinction 1.1
turns on would rarely have applied to anything.

**A pull near price usually leaves nothing behind.** Of the 3,023 near-price pulls, 883 had trades
against the disappearing side and 2,140 did not: **29.2% traded against 70.8% untouched**. The
ratio matters because the two readings point opposite ways. An offer above price that vanishes
untouched says the sellers left; the same offer vanishing after buyers traded into it says the
buying was absorbed there. So the inverted case is the minority at roughly three in ten, and a
trader who skipped the fill test and read every near-price pull the simple way would have the
direction backwards about three times in ten across just over half of what the book does near
price.

*Not measured and it matters:* this pools all three products and every session since the
classifier shipped, so it is a share of events and not a rate per hour, and stack and pull arrive
in bursts rather than evenly (1.14). It is not broken out per product, and "near" is a different
number of ticks on each of them (1.4), so a change in which product is busiest would move the
near-versus-far split on its own. It says nothing about whether any reading was correct, only
about how often each occurs. The 54,928 older rows that carry no reading are history from before
the classifier shipped; they are not a sixth state.

## 1.21 Loading precedes the move, and the shakeout is an optional stage, not a required one

**Manual:** trader. **Evidence:** *mechanism*, operator-stated doctrine ratified into the
signal-redesign workspace; the base rates are *not measured and it matters*, below. **Source:**
operator, signal-redesign conversation 2026-08-21; the three attached interpretations were the
desk's recommendation and the operator went with them. **Date:** 2026-08-21.

Before a significant move, participants load: sometimes over hours, sometimes over minutes. Two
modes. Aggressive loading is a string of large same-side prints with follow-through, arriving out
of a quiet regime. Passive loading is one side absorbing at a level while price stays put:
aggression keeps hitting it and keeps failing. In both modes the loading side is the direction of
the coming move.

Sometimes a fake move intervenes between the loading and the move: a fast push against the
eventual direction into nearby resting liquidity, to take the stops sitting there. Sometimes it
does not happen at all, so no reading may require it as a stage.

Three interpretations attach, recommended by the desk and taken by the operator:

- A sweep against the loaded direction that RECLAIMS upgrades the loaded bias rather than
  contradicting it: the stops that would have been fuel against the move are cleared, and the
  campaigner likely filled at better prices.
- A sweep that extends and gets ACCEPTED beyond the level refutes the loading read, and the
  refutation is immediate: the loaded bias is cut, not decayed.
- Large prints in trend arriving at a heavy resting level are a question, not a setup, and the
  level's outcome answers it. Broken with a real sweep is continuation, with the far stacks
  beyond as targets. Repeatedly held with the aggression absorbed is reversal risk.

*Not measured and it matters:* the base rate. How often genuine loading precedes a trend versus
precedes nothing is unknown, and the aggressive-loading signature is shared by a losing whale
exiting, spread legs, and roll flow. How often the shakeout intervenes between loading and move
is also unknown. Both numbers are the point of the log-first phase: episodes persist with no
influence on emission until the lift is measured.

## 1.22 A resting level is reached no more often than an empty price the same distance away, and the near cut is about twice the distance at which reaching it is a coin flip

**Manual:** trader. **Evidence:** *measured*, `public.liquidity_dynamics` joined to
`public.minute_bars` where `source='history'`, 6,745 gold rows and 847 and 1,530 on the S&P and
Nasdaq, 2026-08-14 to 2026-08-23. **Date:** 2026-08-23.

**Source:** `docs/de6-episode-near-cut-2026-08-23.md`. Closes DE-6. Qualifies 1.4 and answers the
question 1.4 left open.

Entry 1.4 established that the near cut equals one half-hour of normal travel and read that as "a
level this far away is reachable inside your holding time". The reachability half was never
measured. It is now, and it does not hold.

**Whether price touched the level within thirty minutes, by tenth of that product's own cut:**

| tenth of the cut | gold GCZ6 | the S&P | the Nasdaq |
|---|---:|---:|---:|
| 0 to 1 | 89.3 | 96.4 | 89.7 |
| 2 to 3 | 69.6 | 65.9 | 59.3 |
| 4 to 5 | 57.4 | 41.9 | 34.8 |
| 6 to 7 | 29.2 | 34.5 | 21.2 |
| 8 to 9 | 25.0 | 11.1 | 15.8 |
| beyond the cut | 3.1 | 0.0 | 1.8 |

**A level sitting in the outer half of its own "near" band is reached inside half an hour between a
fifth and a third of the time.** It is labelled near, and whether it stacks or pulls is treated as a
testable claim, when price does not arrive to test it. Beyond the cut, reach is 0 to 3 per cent, so
the outer boundary is real; it is the near side that does not mean what it says.

**The mechanism is arithmetic, not the market.** A range is a round trip, the high minus the low, so
it counts travel in both directions. Reaching a level needs a one-sided excursion. For a driftless
walk the range is about twice the typical one-sided move, so a cut set at the median range sits at
roughly twice the distance at which reaching it is a coin flip. Simulating 200,000 such walks puts
the coin flip at **0.443 of the median range**, and the measured curve tracks that simulated null
within a few points for eight of gold's ten buckets with no systematic sign.

**The control that decides it.** Reflecting each level through the mid and testing the identical
window gives an empty price at the same distance, same instant, same session, same volatility. Gold
markers are reached **+0.95 percentage points** more often than their mirrors across 4,917 rows, with
per-bucket excess running -3.6 to +6.6 and no sign structure. The S&P is -0.88 and the Nasdaq -6.91.
**A resting liquidity level is not a magnet.** What the near/far label encodes is geometry.

**What a trader takes from it, and it revises 1.4.** The right question is still "can price
plausibly reach it inside my holding time", but the answer is at roughly **half** the distance 1.4
implied, not the whole of it. At one half-hour's travel the coin has already been flipped and lost
more often than not. At half that, the level is a genuine even-money proposition inside the window.
And the level being heavy does not improve those odds; distance is the whole of the information.

⚠️ **The cut is perishable in a way nothing about it advertises.** Median half-hour travel on the
S&P fell 44 per cent and on the Nasdaq 37 per cent in the six weeks to 2026-08-23 while gold's rose
9 per cent. The S&P's cut was 0.71 times its median travel in July and is 1.28 times it now, with no
configuration changed. Any distance threshold written as a fixed number of ticks drifts from its own
meaning as volatility breathes, which is how this one came to be twice as wide as it reads.

❓ **Not measured and it matters.** Reach is "did price touch it at all", which is not "did the level
do anything when price got there"; touched-and-sliced scores the same as touched-and-held, and the
second is what a trader actually wants. Only gold has a real sample, 4,917 rows inside the cut
against 682 and 799, and the other two sit in a low-volatility regime 40 per cent below the
preceding six weeks, so they are read at one end of a range. The window is nine days with no roll,
no CPI print and no FOMC, and GCQ6 contributes nothing, so there is no second gold contract to check
against. Finally, this measures where a marker *is*, not how it *behaves*: whether stacking and
pulling carry information is the episode layer's premise and is untouched by any of it.

## 1.23 The far book is there continuously, not just in a snapshot, and the S&P's is a third the size of the Nasdaq's

**Manual:** trader. **Evidence:** *measured*, over two days of production sampling on all three
products. **Source:** `public.heatmap_columns` in the production database, 2026-09-05. The heatmap
sampler writes one column per second per product and records `dropped`, the count of resting price
levels it had to discard because they sat outside its 1,024 tick band, which is 512 ticks either
side of the mid. That is the same band §1.19 measures. Query: `select instrument, tier, count(*),
sum((dropped>0)::int), max(dropped), avg(level_count) from heatmap_columns where ts > now() -
interval '2 days' group by 1,2`. **Date:** 2026-09-05.

§1.19 measured the far book with two full-depth images, one per product, and said so as its own
main weakness: one instant, on one product, against a passive baseline. The sampler has been
counting the same thing every second for as long as it has been running, and nobody had read the
counter.

| | gold `GCZ6` | S&P `ESU6` | Nasdaq `NQU6` |
|---|---:|---:|---:|
| columns sampled, 2 days, 1 s tier | 149,839 | 149,620 | 149,478 |
| columns discarding at least one level | **91.6%** | **90.1%** | **90.4%** |
| mean levels kept, in band | 578.4 | 809.5 | 659.3 |
| most levels discarded in one column | **771** | **405** | **1,867** |
| implied share of the book outside the band | 57% | **33%** | 74% |
| §1.19's snapshot figure for the same share | 48.6% | not measured | 71.0% |

**Three things follow, and the third is new.**

The far book is a standing feature of the tape rather than an artefact of when the image was taken.
Nine columns in ten discard something, in every session, on every product, across 449,000 columns.
§1.19's snapshot shares survive the move to continuous measurement: gold 57 per cent here against
48.6 per cent there, the Nasdaq 74 against 71.0. The two methods are close enough that neither is
carrying a large bias the other does not.

**The S&P now has its answer, and §1.19 said it still owed one.** A third of the S&P's resting book
sits outside fifty dollars of equivalent travel, against half of gold's and three quarters of the
Nasdaq's. So the ordering §1.19 found between gold and the Nasdaq extends downward, and the S&P is
the product whose book a near-price view sees most of. Caveat carried forward unchanged: this is the
same passive depth stream, so `dropped` counts what the sampler's own book holds, and §1.19's open
question about whether the extreme far entries are genuine limit orders or feed padding
(**DE-19**) applies here too.

**The resting size distribution is a per-product shape, not just a per-product scale.** Decoded from
150 recent one-second columns per product on the same day, sizes are in contracts at one price
level:

| | median | p90 | p99 | p99.9 | largest seen |
|---|---:|---:|---:|---:|---:|
| gold `GCZ6` | 2 | 5 | 13 | 197 | 198 |
| S&P `ESU6` | 31 | 80 | 110 | 131 | 135 |
| Nasdaq `NQU6` | 1 | 5 | 12 | 319 | 463 |

The S&P's book is flat: its largest level is about four times its median, and the whole distribution
lives inside one order of magnitude. Gold and the Nasdaq are heavy tailed: the median level is one
or two contracts and the largest is a hundred to four hundred times that, so nearly all of the
resting size sits in a handful of levels. This is the same fact §1.7 reaches from the other side
when it says gold's book is thinner per level than the Nasdaq's; what is added here is that thinness
and tail heaviness travel together, and that the S&P has neither.

**What a trader takes from it.** On the S&P, "a big level" is a weak statement, because almost every
level is a similar size and the read has to come from where the size is rather than how much of it
there is. On gold and the Nasdaq the opposite holds: a level twenty times the median is common
enough to look for and rare enough to mean something. A visual tool that scales colour or width
against a single reference will show the S&P as uniformly loaded and gold as almost empty, and that
is a property of the two books rather than a fault in the tool.

*Not measured and it matters:* both tables are one two-day window and one 150-column decode per
product, taken in the same week. Whether the size shapes hold at the open, on a trend day, or across
a contract roll is unmeasured, and §1.9 has already found that "large" moves between the overnight
and the open on two of these products in opposite directions, which is a direct reason to expect
these medians to move too.

## 1.24 A normal session adds depth to the FAR book and almost none of it near price, so a holiday book is a fair sample of what sits close to the mid

**Manual:** both. **Evidence:** *measured*. **Source:** two reseed snapshots of the whole resting
book, taken through `rithmic.command` and read off the `update_type` 3 image, so they owe nothing to
our own band. The holiday capture is 2026-09-07 05:30Z and the live capture is 2026-09-09 between
14:37:54Z and 14:38:00Z, an hour into US cash. Archived with the script that reads them at
`docs/heatmap-snapshot-2026-09-07-holiday/` and `docs/heatmap-snapshot-2026-09-09-rth/`.
**Date:** 2026-09-09.

**The measurement.** Between the thinnest book of the year and a normal cash session, the Nasdaq's
resting book grew from 2,103 price levels to 2,506, up 19%. Almost none of that arrived near price.
Inside 512 ticks of the mid, which is about 0.43% on the Nasdaq, the share of levels moved 32.4% to
33.3%, and inside 1,024 ticks it moved 41.2% to 44.5%. So the extra 403 levels a live session brings
are overwhelmingly further out than one part in two hundred of price.

Gold and the S&P behave the same way at the near cut, in the opposite direction, and by an equally
small amount: gold's share inside 512 ticks fell 53.2% to 46.2% and the S&P's fell 75.9% to 73.4%,
while both books gained size close in. The stable quantity across the holiday and the session is
where the levels sit, not how many there are.

**The far tail is a real and permanent feature, not an artifact of a quiet day.** On both captures
the Nasdaq's farthest resting order sits about 116,000 ticks from the mid, which is an order parked
at roughly 500 against a mid near 29,500, and 98.3% of the way to zero. Gold's farthest was 24,694
ticks on the holiday and 36,530 on the session. These are genuine book entries that no chart will
ever reach, and any statement of the form "this window holds X% of the book" is undefined until
they are excluded. Cutting at 32,768 ticks removes 17 Nasdaq levels on the holiday and 18 on the
session, and none at all on the S&P.

**The three products are not comparable by tick count, only by percent of mid.** They sit at very
different prices on near-identical ticks, so the same window buys each of them a different slice of
the price axis. A window of 1,024 ticks either side of the mid is 3.34% of price on the S&P, 2.29%
on gold and 0.87% on the Nasdaq. Inside their own 1% of mid, the three hold 49.6%, 43.4% and 47.1%
of their levels, which is a much tighter spread than any tick-denominated comparison suggests.

**What a trader takes from it.** Two things. First, the depth that appears when a session opens is
not depth near the price you are trading; it is further out, and a book that looks four times
livelier at 09:30 can be holding the same wall two ticks away that it held overnight. Second, how
far a resting level is from price is worth reading as a percentage rather than in points or ticks,
because the same points figure means three different things on these three products.

*Not measured and it matters:* this is one holiday against one session, so it is a pair rather than
a distribution, and 05:30Z against 14:38Z confounds the holiday with the hour. Whether the near-mid
share is equally stable across a trend day, an economic release or a contract roll is unmeasured.
The size figures are also weaker than the level counts: §1.19 has already found that a book rebuilt
from updates alone shows about a third of the resting depth near price, and a snapshot image is a
different instrument again.

## 1.25 On the S&P, 97 of every 100 top-of-book updates change only the size, while gold changes price on about one in three

**Manual:** trader. **Evidence:** *measured*. **Source:** two queries over `public.bbo_quotes` for
the front months `GCZ6`, `ESZ6` and `NQZ6` on 2026-09-22, run from `timescaledb` with `psql`. The
price-change share compares each row with the previous row for its instrument (`lag()` over
`partition by instrument order by ts`) between 14:00Z and 14:10Z, and counts a row as a price change
when its bid or its ask differs. The rates are a per-second `count(*)` between 13:00Z and 16:00Z.
Recorded for D594 in `tasks/plan-bbo-sampling-2026-09-22.md`. **Date:** 2026-09-22.

**The measurement.** In the ten minutes from 14:00Z, the share of top-of-book updates that moved the
bid or the ask price was:

| front month | rows | price changed | size only |
|---|---|---|---|
| GCZ6 | 43,731 | 32.3% | 67.7% |
| NQZ6 | 300,842 | 25.0% | 75.0% |
| ESZ6 | 134,569 | 3.4% | 96.6% |

Over the three hours from 13:00Z, the rows per second were:

| front month | mean | p95 | max |
|---|---|---|---|
| NQZ6 | 351 | 674 | 2,712 |
| ESZ6 | 200 | 449 | 5,132 |
| GCZ6 | 64 | 158 | 2,187 |

**What a trader takes from it.** The S&P's touch price almost never moves between one update and
the next, and what does move is the size queued at the same two prices. That fits 1.10 and 1.16 (*mechanism*): the
S&P rests far more size at the touch than the other two, so a price change needs that queue to be
worked through, while the queue itself changes all the time. On the S&P, reading the touch means
reading its size, and a quote screen that seems busy is mostly re-sizing a price that has not
changed. Gold is the opposite case, with the fewest updates and the largest share that change price,
which fits its one-contract touch in 1.11 (*mechanism*, not tested here). The S&P's busiest second,
at 5,132 rows, is the highest of the three and 26 times its own mean. Gold's peak is 34 times its
mean and the Nasdaq's 8, so gold and the S&P quote in sharp bursts while the Nasdaq runs steadier.

*Not measured and it matters:* the share is one ten-minute window in US cash on one day, so it is a
single sample and not a distribution, and it has not been checked overnight, at the open, or around a
release. The rows are as stored, and the recorder keeps only the last quote when two share a
timestamp and an instrument (`recorder/batch_writer.py`, `_write_insert`), so these counts are a
lower bound on what the exchange sent. The price-change share counts a side going to zero as a
change, which matters only at the daily break.

**Later, 2026-09-27:** rows from the Sunday open of 2026-09-27 on are sampled, so this entry's two
queries measure the sampling rule on that side of the boundary, not the feed. See 3.29.

# 2. Flow and the volume clock

## 2.1 A volume bucket is not a unit of time, and it is not the same size on each product

**Manual:** both. **Evidence:** *measured*. **Source:** production Timescale, `svi_metrics`, 30
days to 2026-08-13, Saturdays excluded. Session cuts in UTC, stated so the numbers can be
reproduced: Asia 22:00 to 07:00, London 07:00 to 13:30, NY morning 13:30 to 18:00, NY afternoon
18:00 to 21:00. **Date:** 2026-08-13.

Buckets close on a contract count, not a clock, and **the count is per product**: ES 4,000, NQ
1,500, gold 500. That is an eight-fold spread, read from the `bucket_volume` the rows themselves
carry, so it is what ran and not what a template says. Median seconds to fill one bucket:

| Product | bucket | Asia | London | NY morning | NY afternoon |
|---|---|---|---|---|---|
| ES | 4,000 | 1393 | 745 | 188 | 226 |
| NQ | 1,500 | 661 | 546 | 105 | 189 |
| GC (Z6) | 500 | 365 | 226 | 285 | 861 |

⚠️ **A fill time on one product is not comparable with another's**, because the buckets are not the
same size. ES trades faster than NQ on the tape and still takes longer per bucket, purely because
its bucket is 2.7 times larger. Within one product, across sessions, the comparison is sound; across
products it is not, and reading this table as "ES is slower than gold" is an error this ledger made
on its first pass.

The within-product spread is the finding. ES fills 7.4 times faster in the New York morning than in
Asia, NQ 6.3 times. The ES Asia 90th percentile is **4055 seconds, which is 68 minutes for a single
bucket.**

What that means for the two rolling windows, in minutes, at the median fill rate:

| Product | | Asia | London | NY morning | NY afternoon |
|---|---|---|---|---|---|
| ES | fast, 10 buckets | 232 | 124 | **31** | **38** |
| | slow, 50 buckets | 1161 | 620 | 157 | 188 |
| NQ | fast, 10 buckets | 110 | 91 | **17** | **31** |
| | slow, 50 buckets | 551 | 455 | 87 | 157 |
| GC | fast, 10 buckets | 61 | 38 | 48 | 144 |
| | slow, 50 buckets | 304 | 188 | 238 | 718 |

**The fast window on the index futures already spans a 15 to 40 minute trade horizon during New
York**, which is the window a trader on that horizon should be reading. Overnight the same window
covers two to four hours and is a different instrument entirely, wearing the same name.

The trader consequence: "the current bucket" is a live number in New York and close to a stale one
overnight. Any display of an in-progress volume-clock statistic needs the elapsed time or the close
time beside it, or the reader will assume a freshness the number does not have.

The risk consequence, and this is the half worth a risk chapter: a position held through the Asian
session is being evaluated against a flow measure that may not have updated for an hour. Sizing or
stop decisions taken off a flow reading are taken off information whose age varies by a factor of
seven depending on the clock.

What size the bucket *ought* to be is the natural next question and it is measured in 2.11, along
with the reason it has no single answer.

## 2.2 Gold dies after the COMEX pit close, and session totals are hostage to where you cut

**Manual:** trader. **Evidence:** *measured*, with a large caveat that is itself the finding.
**Source:** production Timescale, `trades`, `source = 'live'`, same window and same session cuts as
2.1. Median contracts per session per day. **Date:** 2026-08-13.

| Product | days | Asia | London | NY morning | NY afternoon |
|---|---|---|---|---|---|
| ES | 17 to 22 | 39,098 | 104,115 | 209,767 | 80,173 |
| NQ | 17 to 22 | 35,914 | 50,649 | 88,672 | 36,215 |
| GC (Z6) | 8 to 10 | 14,009 | 31,142 | 12,742 | 3,179 |

⚠️ **Read the caveat before the numbers.** These are clock cuts, not product session definitions.
The COMEX gold pit opens at 12:20 UTC, which falls inside the London cut, so gold's busiest hours
are counted as London here. An earlier pass of this entry used different boundaries, got gold at
23,790 / 17,416 / 27,434 / 8,740, and concluded that **"gold's participation is nearly flat across
the twenty-four hours". That conclusion is withdrawn.** It was an artefact of where the cuts fell:
on these boundaries gold's busiest session is 9.8 times its quietest, a wider spread than ES's 5.4.
Session totals are the least robust number in this ledger. Treat any claim built on them as
provisional until someone defines sessions per product.

What survives both cuts, and is worth a chapter:

- **Gold's New York afternoon is genuinely dead.** 3,179 contracts against ES's 80,173, and it is
  gold's quietest window on either set of boundaries. The mechanism is the COMEX pit close at 13:30
  New York time; what trades after it is the electronic residue. ES's afternoon, by contrast, is a
  real session.
- **The index futures concentrate into the New York morning** and gold does not concentrate there at
  all: gold's New York morning, 12,742, is below its Asia.

Also note the gold sample is thin, 8 to 10 days against 17 to 22 for the index futures, because
GCZ6 only recently became the front month. See 3.1.

*Control run:* the flow tracker sees 79% to 85% of recorded ES tape, 88% to 99% of NQ, 96% to 101%
of GC, so the bucket figures are honest against the tape the system recorded. Whether the recorded
tape equals exchange volume is a separate question and is **not measured**. The soak record puts
ES and NQ tick feed uptime around 68% to 74%, so the absolute volumes above are a floor, not a
count.

## 2.3 What counts as a lopsided bucket is per product, not universal

**Manual:** trader. **Evidence:** *measured*. **Source:** per-bucket `|signed_imbalance|` over the
same window. **Date:** 2026-08-13.

Signed imbalance per bucket is the share of that bucket's volume that lifted offers minus the share
that hit bids. Distribution of its absolute value:

| Product | n | sd | p33 | p50 | p67 |
|---|---|---|---|---|---|
| ES | 1591 | 0.099 | 0.039 | 0.061 | 0.089 |
| NQ | 2804 | 0.099 | 0.039 | 0.063 | 0.092 |
| GC (Z6) | 1098 | 0.170 | 0.068 | 0.108 | 0.152 |
| GC (Q6) | - | 0.150 | 0.064 | - | 0.139 |

**Gold's buckets are about 1.7x as lopsided as the index futures' buckets, consistently.** A single
fixed threshold for "this bucket leaned" would call roughly 42% of ES and NQ buckets neutral and
only about 25% of gold's. Gold would look permanently one-sided and the index futures would look
permanently balanced, purely from the threshold.

Session dependence is real but smaller than the gap between products, and it has no shared
direction: gold's imbalance is highest in Asia, ES's is highest in the New York afternoon. So one
number per product is defensible; one number per product per session is not supported by the
spread measured here.

**Ruled 2026-08-13:** the neutral band is each product's own p67, so about a third of buckets carry
a directional tag. ES 0.089, NQ 0.092, gold 0.152.

### The control that had to be run, and what it found

The obvious objection is that this is not about gold at all: gold's bucket is 500 contracts against
ES's 4,000, so a gold bucket averages fewer trades and a mean over fewer draws is wider. If that
were the whole story, the "per product" band would be an artefact of bucket sizing and the right fix
would be to resize the buckets, not to calibrate the band. Measured:

| Product | trades per bucket | mean trade size | independent-trades floor | measured spread | ratio |
|---|---|---|---|---|---|
| ES | 3,112 | 1.29 | 0.018 | 0.067 | 3.8x |
| NQ | 1,380 | 1.09 | 0.027 | 0.064 | 2.4x |
| GC (Z6) | 434 | 1.15 | 0.048 | 0.108 | 2.2x |

The floor is what the spread would be if every trade's side were an independent coin, which falls as
one over the square root of the trade count. The last two columns are measured on fully warm buckets
only, which is why they are narrower than the all-buckets table above; depth fifty is only reached
in active sessions.

**Two findings, and the second answers the objection.**

*Aggressive flow arrives in runs, not independently.* Every product's measured spread is 2.2 to 3.8
times the independent-trades floor. Buying does not arrive one trade at a time and uncorrelated with
the last one; it comes in bursts, and that clustering is most of what the imbalance statistic
measures. This is the mechanism a trader is actually reading when they read a lopsided bucket.

*The per-product gap is real and is not the bucket size.* Sampling predicts gold should be 2.7 times
wider than ES; it measures 1.6 times. And NQ, which holds 2.3 times fewer trades per bucket than ES,
measures very slightly **narrower**, which is the opposite of what sampling requires. So resizing
buckets would not remove the difference, and calibrating the band per product is the right answer
rather than a workaround.

*Incidental, and worth knowing:* the median trade on all three products is **one contract**, and the
mean is between 1.09 and 1.29. The tape is overwhelmingly single-lot, and the large prints a trader
watches for are a thin tail on top of that.

## 2.4 Two windows on one series are not two sides

**Manual:** trader. **Evidence:** *measured*, plus *mechanism* for the ratio. **Date:** 2026-08-13.

A recurring trap, and it caught this desk. When a flow statistic is published over a short lookback
and a long lookback, the words "short" and "long" collide with the trading sense of short and long.
They are the same statistic over ten buckets and over fifty buckets. Neither one is the sell side.

The long window is narrower by construction. Averaging five times as many buckets shrinks the
spread by about the square root of five, which is 2.24. Measured at full warm, the ratio is 2.09.
Watching it develop confirms the mechanism directly: at one to ten buckets filled the two windows
are **identical**, because they cover the same data; as buckets accumulate to fifty the short
window's mean absolute value flattens near 0.035 while the long window's keeps falling to 0.017.

The trader lesson generalises beyond this indicator. **A threshold calibrated on a short lookback
cannot be reused on a long one.** The long series is quieter by construction, so any level that
looks meaningful on the fast reading is nearly unreachable on the slow one. Here that error had
shipped: a gate written as "long window past 0.35" was met by zero of the 27 qualifying rows in a
month, and on the rows the gate was actually asked about the long window never once exceeded 0.073.

## 2.5 Fast and slow flow disagreeing is ordinary, not a signal

**Manual:** trader. **Evidence:** *measured*. **Source:** warm buckets, same window. **Date:**
2026-08-13.

The short and long pressure windows disagree in sign on **32.5% to 36.6% of warm buckets**, across
all three products. Roughly one bucket in three.

So "fast flow and slow flow disagree" describes a third of all market conditions and is not by
itself a finding. What makes a divergence worth acting on is that the fast reading is currently
strong, meaning fresh flow is genuinely pushing against the accumulated picture. A rule that keys
on the disagreement alone will fire a third of the time; a rule that keys on the magnitude of the
slow reading will effectively never fire, for the construction reason in 2.4.

## 2.6 What fifteen and thirty minutes actually give you

**Manual:** both. **Evidence:** *measured*. **Source:** production Timescale, `trades`, 30 days,
live tape, weekdays excluded Saturday, every clock window that carried a print. **Date:**
2026-08-13.

High minus low inside a fixed clock window. This is the raw material for any decision about a
holding time, a target, or a stop, and it is worth having before either is chosen.

| Product | 15 min, median | 15 min, p90 | 30 min, median | 30 min, p90 | 30 min NY morning, median |
|---|---|---|---|---|---|
| ES | 6.00 pts | 13.75 | 8.25 pts | 20.00 | 13.88 pts |
| NQ | 44.50 pts | 98.50 | 62.75 pts | 133.35 | 98.50 pts |
| Gold | 6.95 usd | 13.00 | 9.60 usd | 20.36 | 11.50 usd |

**Three readings a trader can use directly.**

*Doubling the time does not double the range.* Fifteen to thirty minutes buys 1.38x, 1.41x and
1.38x more travel on ES, NQ and gold, not 2x. All three sit on the square root of two, 1.414, which
is what a pure random walk gives, and it is the arithmetic behind why holding twice as long for
twice the target does not work.

*The tail is about 2.2x the median, consistently.* p90 over median is 2.29 (ES), 2.21 (NQ) and 1.87
(gold) at fifteen minutes. So roughly one half hour in ten delivers a bit over twice the normal
range, and the other nine deliver the normal range or less. Any plan that needs the p90 window to
work is a plan that works one time in ten.

*Session matters more than the clock.* The New York morning half hour gives ES 13.88 points against
8.25 all-hours, a 1.68x lift, and NQ 98.50 against 62.75, 1.57x. Gold's lift is only 1.20x, which
is consistent with 2.2: gold's activity concentrates around the pit open in the London cut rather
than in the New York morning. Choosing the session moves the available range further than choosing
between a fifteen and a thirty minute hold does.

## 2.7 A directional flow reading does not predict the next flow

**Manual:** trader. **Evidence:** *measured*, small effective sample. **Source:** warm buckets
across four contracts, forward flow over the next five buckets, with a control. **Date:**
2026-08-13.

The question was whether being in a confirmed directional flow regime, and in the particular state
where the machine is deciding whether to hold that regime, says anything about whether the flow
keeps going.

| Contract | in the deciding state | flow continues | all directional rows (control) | difference |
|---|---|---|---|---|
| ES | 21 rows, 6 sessions | 0.619 | 0.492 | +0.127 |
| Gold (Q6) | 29 rows, 8 sessions | 0.483 | 0.557 | -0.074 |
| Gold (Z6) | 40 rows, 13 sessions | 0.350 | 0.400 | -0.050 |
| NQ | 57 rows, 13 sessions | 0.421 | 0.371 | +0.050 |

**Both signs appear and the mean difference is about +0.01.** Both columns sit near a coin flip.
The largest deviation, ES at 0.619, is about 0.6 standard errors from a coin flip at that sample
size, which is nothing.

The trader claim this supports is narrow and worth stating plainly: **a flow regime is a description
of what has just happened, not a forecast of what happens next.** It tells you the character of the
last hour of trade. Reading it as a prediction of the next hour is unsupported here, and the control
is what makes that a finding rather than a shrug, because being in a directional regime at all
performs the same as being in the specific state that was supposed to be informative.

*Not measured and it matters:* the outcome measured is **flow**, not price. Whether price continues
in the flow's direction is the question a trader actually has, and it needs a join to bar data that
carries its own contamination rules (see 3.1 and 3.2). It has not been run. Nothing above should be
read as evidence about price.

## 2.8 The slow reading you see at a session's end is usually not a slow reading

**Manual:** trader. **Evidence:** *measured*. **Date:** 2026-08-13.

The slow flow window needs fifty buckets to be what it claims to be. **13 of 19 ES sessions and 14
of 21 NQ sessions never reached fifty buckets at all.** So on roughly two sessions in three, the
number labelled as the session-scale reading is an average over fewer buckets than its name implies,
computed over whatever the session happened to deliver.

This is 2.1 stated as a consequence: the window is defined in volume and the session is defined in
clock time, and on most days the volume does not arrive. It matters most exactly where the slow
reading is most tempting to use, which is the end-of-session summary, because that is the moment the
window is least likely to be full.

Practical form: any slow reading should be read together with how many buckets are actually behind
it. A slow number with fifteen buckets behind it and a slow number with fifty behind it are
different measurements wearing the same label.

## 2.9 A drifting flow regime dies of sustained quiet, not of a blip

**Manual:** trader. **Evidence:** *measured*. **Source:** production Timescale, `svi_metrics`, warm
rows, four contracts, 103 quiet runs and 84 regime exits. **Date:** 2026-08-13.

How a mild directional flow regime actually ends.

**It lasts 4 to 5 buckets at the median**, with a maximum of 12 to 15 across the four contracts.
Priced in time using 2.1's fill rates, that is roughly 8 to 15 minutes in an active New York
morning and considerably longer in Asia. So a drift is a thing of about one trade horizon, not a
thing of a whole session.

**It ends in balance, not in reversal.** Of 84 exits from a confirmed drift, **73 went to neutral**.
Three escalated to a strong trend, three flipped to the opposite drift, four went to chop and one to
absorption. **Directional flow does not usually turn around; it fades out.** A trader waiting for
the opposite signal as their exit cue is waiting for something that happens about one time in
twenty-eight.

**And the quiet that ends it is sustained, not brief.** Of 103 runs of consecutive quiet buckets
that began while a drift was running, **56 ran five buckets or longer**, and the longest ran 34 and
47 buckets on the two index futures. Only 9 of the 103 were exactly three long. So the failure mode
people design hysteresis against, a real drift killed by a couple of quiet buckets, is close to
absent in this data: when the tape goes quiet under a drift it usually stays quiet.

The practical reading: **treat a drift going quiet as the drift ending, not as a pause in it.** The
measured base rate does not support waiting it out.

Everything above is about the flow statistic ending, not about price. That was the open half of this
entry and it has since been measured; see 2.10.

## 2.10 Price does nothing measurable when a drift fades, and nothing measurable while it runs

**Manual:** trader. **Evidence:** *measured*, and the finding is a null with a stated detection
limit. **Source:** production Timescale, `svi_metrics` joined to `trades` at `source = 'live'`, four
contracts, 30 days to 2026-08-13. **Date:** 2026-08-13.

This closes the caveat 2.9 left open. The question was whether price keeps travelling in the drift's
direction after the flow reading fades. Price is taken from the live trade tape rather than from
`minute_bars`, which avoids both traps in section 3: no `source` pooling and no contract pooling,
because `instrument` here is the contract itself.

Two arms. **Fade** is the bucket where a confirmed drift released to neutral. **In drift** is every
bucket while the drift was still running, which is the control, and it matters because without it a
number near a half looks like a finding rather than like the base rate. Continuation is scored as
price moving in the drift's own direction at 15 and 30 minutes after the bucket.

| Contract | arm | n at 15m | sessions | continued at 15m | continued at 30m |
|---|---|---|---|---|---|
| ES U6 | fade | 11 | 7 | 0.545 | 0.636 |
| ES U6 | in drift | 78 | 11 | 0.449 | 0.483 |
| NQ U6 | fade | 24 | 13 | 0.500 | 0.417 |
| NQ U6 | in drift | 156 | 17 | 0.506 | 0.514 |
| GC Q6 | fade | 10 | 8 | 0.600 | 0.500 |
| GC Q6 | in drift | 101 | 10 | 0.545 | 0.566 |
| GC Z6 | fade | 24 | 16 | 0.458 | 0.429 |
| GC Z6 | in drift | 170 | 20 | 0.459 | 0.544 |

**The fade arm sits on both sides of its own control on every product.** ES fades continued 55% and
64% against an in-drift 45% and 48%; NQ fades continued 50% and 42% against an in-drift 51%. If there
were an effect the two horizons on one product would at least agree in sign, and they do not.

⚠️ **Read these against the in-drift column, not against 50%.** The market rose on most days in this
window, so the rate at which price agrees with any directional label by accident is not one half; on
the same products over an overlapping period it was measured at 49.3% to 51.9%, and reading a 56%
against 50% instead of against that is how the same project reached the opposite conclusion on a
different surface. See `docs/trader-manual/findings/overnight-continuation-2026-08-04.md`. The
comparison here is safe because both arms sign by the regime's own direction over the same sessions,
so the drift affects them equally; **but the accidental-agreement rate for this specific pairing was
not computed**, so no single cell should be quoted on its own.

**The size of the move says the same thing more plainly.** Averaged over the fade arm, the *signed*
15-minute move is **-0.05 ES points against an absolute move of 9.35**, and **0.01 NQ points against
44 to 49**. The signed average is a rounding error on the size of the moves actually occurring. The
market is moving a great deal; it is simply not moving one way.

**The detection limit, which is the honest part of this entry.** The unit of independence here is the
session, not the row, for the reason in 3.4. The fade arm has **7 to 16 sessions per contract**, so
the standard error on a rate is roughly 0.13 to 0.19. Only a continuation rate above about 0.75 or
below about 0.25 would have been visible. **This rules out a large effect; it does not rule out a
small one**, and no realistic amount of further data on this system would settle a small one.

The trader reading: **the flow regime ending is information about flow, not a price forecast.** Use
it as 2.9 says, as the reason to stop treating the drift as live. Do not use it as an entry or an
exit trigger in its own right, and note that "in drift" is no better; being inside a running drift
predicts the next 15 minutes of price no better than the fade does.

## 2.11 A bucket sized in contracts and a bucket sized in time cannot both be held constant

**Manual:** both. **Evidence:** *measured*, with the design conclusion labelled as *convention*
where it is a choice rather than a fact. **Source:** production Timescale, `trades` at
`source = 'live'`, 30 days to 2026-08-13, Saturdays excluded, same session cuts as 2.1. **Date:**
2026-08-13.

2.1 records that a bucket is not a unit of time. This entry is what follows from that once you ask
what size the bucket ought to be.

**Start with where today's numbers land.** Pooled over all hours, the volume that actually passes
through a 15 and a 30 minute window:

| Product | bucket today | median volume, 15 min | median volume, 30 min |
|---|---|---|---|
| ES | 4,000 | 3,207 | 6,725 |
| NQ | 1,500 | 2,045 | 4,197 |
| GC (Z6) | 500 | 787 | 1,606 |

So on the pooled median, ES's bucket spans about 19 minutes, NQ's about 11 and gold's about 9.5.
**The three products are not sitting at a common horizon**, and nothing in the configuration says
they were meant to.

**But the pooled median is the least useful number here, because the spread across sessions is
larger than the spread across products.** The volume in a 15 minute window, by session:

| Product | Asia | London | NY morning | NY afternoon | max / min |
|---|---|---|---|---|---|
| ES | 1,722 | 3,339 | 13,899 | 8,184 | **8.1x** |
| NQ | 1,530 | 1,749 | 6,566 | 4,013 | **4.3x** |
| GC (Z6) | 757 | 1,103 | 815 | 351 | **3.1x** |

Read the gold row carefully: its busiest quarter hour is in the **London** cut, not the New York
one, because the COMEX pit opens at 12:20 UTC and that falls inside the London window. This is the
same cut-placement hazard as 2.2 and it is the reason gold's profile looks nothing like the index
futures'.

⚠️ **Those max/min figures are lower bounds, and the cut width is why.** An earlier study measured
the same thing by hour of day rather than by session, on five minute bars, front month only, and
found a far wider spread: the typical ES bar runs from 418 contracts at 19:00 ET to 16,648 at 10:00,
about **40x**, and gold from 126 at 16:00 to 833 at 09:00, about **6.6x**. See
`docs/trader-manual/findings/volume-thresholds-2026-08-05.md`. The two measurements do not conflict;
averaging over a nine-hour Asia block flattens the extremes that an hourly cut keeps. **Use the
hourly study for the true size of the intraday swing and the table above only for the session-level
comparison it was built for.** The conclusion below is strengthened, not weakened, by the difference.

**The consequence is arithmetic and there is no way around it.** One constant per product cannot
give a 15 minute bucket in every session when the volume through 15 minutes moves by a factor of
eight. Whatever single number is chosen, the bucket is a short-horizon instrument in New York and a
multi-hour one overnight, exactly as 2.1's fill-time table already showed from the other direction.

**Why "make the bucket proportional to how fast the tape runs" does not close the question.** It
resolves the cross-product comparison and leaves the cross-session one untouched, because the tape
speed being corrected for is itself a session-dependent quantity. Measured on clock windows in the
New York morning, ES runs **2.12 times** NQ's volume per unit time (13,899 against 6,566); their
buckets today stand at 2.67 times. Bringing that ratio to 2.12 would put the two products on a common
horizon in the New York morning and, because their session profiles differ (8.1x against 4.3x), on
different horizons everywhere else.

**The structural reason the question has no single answer.** Two quantities scale differently with
time, and a bucket definition has to pick one to hold constant:

- **Volume is linear in time.** Doubling the window from 15 to 30 minutes multiplies median volume by
  2.10 on ES, 2.05 on NQ and 2.04 on gold. Straight lines through the origin, on all three.
- **Price range goes as the square root of time.** The same doubling buys 1.38, 1.41 and 1.38 times
  the travel; see 2.6. That is a random walk, and it is why 2.6 records that choosing the *session*
  moves the available range further, 1.57x to 1.68x on the index futures, than choosing 30 minutes
  over 15 does.

A volume bucket is therefore a unit of roughly **constant information**: the same number of contracts
and, because the median trade is close to one contract on every product, roughly the same number of
trades, which is what sets the statistic's noise floor. A time bucket is a unit of roughly **constant
price opportunity**. Since one grows as *t* and the other as *sqrt(t)*, holding one constant
necessarily lets the other vary, and there is no bucket size that does both.

**The cost of switching to a time-constant bucket, stated in the units that matter.** Trades per 15
minute window, and the noise floor a sample of that many independent trades implies:

| Product | Asia | London | NY morning | NY afternoon |
|---|---|---|---|---|
| ES trades | 1,439 | 2,806 | 10,703 | 6,219 |
| ES floor | 0.0264 | 0.0189 | 0.0097 | 0.0127 |
| NQ trades | 1,406 | 1,578 | 6,209 | 3,678 |
| NQ floor | 0.0267 | 0.0252 | 0.0127 | 0.0165 |
| GC trades | 684 | 975 | 695 | 307 |
| GC floor | 0.0382 | 0.0320 | 0.0379 | 0.0571 |

A time-constant bucket would swing the ES noise floor by **2.7 times** between Asia and the New York
morning, so the same numerical imbalance would mean different things at different hours and every
threshold read against it would have to move with the clock. The volume bucket in use today is what
holds that floor still. **That is the actual argument for the current design**, and it is a better one
than the horizon argument, which the current numbers do not satisfy anyway.

**And the volume bucket turns out to hold price range nearly constant too, which is the argument
nobody had made for it.** This one is *derived*, not directly measured: it combines the volume ratios
above with the fixed-window range ratios in 2.6 under the square-root scaling that 2.6 itself
measured, so it inherits the error in both.

At a fixed clock window the New York morning gives 1.68x the range of the all-hours typical window on
ES and 1.57x on NQ; that ratio is the session's volatility per unit time. Under today's fixed
contract bucket the New York morning bucket fills 4.33x faster on ES, so it covers sqrt(4.33) = 2.08
times less time-derived travel. The two nearly cancel:

| Product | volatility lift, NY morning | bucket fills faster by | range per bucket varies by |
|---|---|---|---|
| ES | 1.68x | 4.33x | **1.24x** |
| NQ | 1.57x | 3.21x | **1.14x** |

Against a **fixed 15 minute bucket**, whose range would vary by the full 1.68x and 1.57x. So a
contract-counted bucket spans about a quarter more range in a quiet period than a busy one, where a
clock-counted bucket spans two thirds more. **The volume clock is closer to constant on both axes at
once**, on information and on price opportunity, because volume and volatility rise together while
range takes only the square root of the time the bucket gives back.

Gold does not follow, and 2.2 is why: its volume peaks in the London cut, so its New York morning
volume is barely above its all-hours figure while its range lift is 1.20x, and its bucket covers
about 1.18x *more* range in New York rather than less. Small in either direction, and the opposite
sign from the index futures.

**Three internally coherent targets, so the choice can be seen as a choice** (*convention*, not
measured):

| Target | ES | NQ | GC |
|---|---|---|---|
| Equal trades per bucket | ~1,900 | ~1,600 | ~1,700 |
| Equal 15 min span, all hours pooled | 3,207 | 2,045 | 787 |
| Equal 15 min span, New York morning | 13,899 | 6,566 | 815 |
| **In use today** | **4,000** | **1,500** | **500** |

The first row is nearly flat across products because the median trade is about one contract
everywhere; it is the choice that equalises statistical precision. The third differs from the second
by a factor of four on the index futures and barely at all on gold, which is the 8.1x against 3.1x
session spread showing up again.

⚠️ **There is a fourth target and it is the one actually in use, which the three rows above do not
show.** The ES and NQ templates label their bucket `0.43% of ADV, measured`, with gold's 500 named as
the anchor it was fitted to. So the shipped rule is **a constant fraction of the average day's
volume**, about 233 buckets per trading day on every product, and by that rule today's numbers are
correct rather than arbitrary. The reason it does not settle the question is that an ADV fraction is
a normalisation and not a horizon: because the products distribute volume across the day very
differently, the same fraction of the day buys **different amounts of time in the session that
matters**. In the active session one bucket runs about 4.3 minutes on ES, 3.4 on NQ and 6.8 on gold,
a two-fold spread, and gold is the long one precisely because its 3.1x session spread is the flattest
of the three.

This ledger does not rule on which target is right. That is a design decision and it needs the
horizon a reader of the flow statistic is actually working on, which no measurement here supplies.

*Not measured and it matters:* whether a per-session bucket would help or hurt in practice. It would
hold the horizon steady and let the noise floor move, which is the opposite trade to today's, and the
cost of a bucket size that changes at a session boundary, in warm-up and in comparability across the
boundary, has not been quantified.

## 2.12 A drift never argues with the tape; it only goes quiet, and the length of the quiet grades how dead it is

**Manual:** trader. **Evidence:** *measured*. **Source:** production Timescale, `svi_metrics`, 30
days to 2026-08-13, four contracts, 877 directional buckets under a confirmed drift, 149 quiet runs
and 159 releases. **Date:** 2026-08-13.

This sharpens 2.9, which established that a drift ends in balance rather than in reversal. The
stronger form: while a drift is confirmed, a bucket that is not quiet essentially always points the
drift's own way. ES **175 of 175**, NQ **265 of 265**, gold **431 of 437 (98.6%)**. Over thirty days
neither index future produced a single bucket whose flow pressure argued with the drift running over
it. A reversal inside a drift is not a rare event on this statistic; it is close to an absent one.

That leaves quiet as the only exit, and it makes the length of a quiet spell the whole of the
information about whether the drift is over. On gold, the share of quiet runs where the very next
bucket points the drift's own way again:

| quiet run length | runs | next bucket agrees | share |
| --- | --- | --- | --- |
| 2 | 11 | 9 | 82% |
| 3 | 9 | 5 | 56% |
| 4 | 6 | 4 | 67% |
| 5 or more | 21 | 10 | 48% |

Read those against the 98.6% base rate for an ordinary directional bucket under the same drift, not
against a coin flip. Every row is a large fall from the base, so even two quiet buckets carry real
information that the drift is weakening; by five the next bucket is close to even money.

**The practical reading for a trader:** quiet under a drift is the signal, and one quiet bucket is
not enough to read. Two is the first honest warning. By three, on gold, the drift is about as likely
to be over as not.

**And the machine that reads this for you already flaps hardest on gold.** Counting confirmed
transitions out of a drift into neutral, and asking whether the same drift comes back within six
buckets: ES **0 of 38**, NQ **3 of 58 (5.2%)**, gold **10 of 63 (15.9%)**. Gold's flow regime
reverses its own exit about one time in six; on ES that never happened in thirty days.

*Caveats.* Gold pools its two contracts. The two decisive cells hold eleven and nine runs, so the
82%-against-56% contrast is a direction rather than an established difference; what is solid is that
all four rows sit far below 98.6%. ES and NQ have too few short runs to tabulate, one and two at
length two. "Quiet" here is `|signed_pressure_short| <= 0.05`, the neutral threshold the classifier
itself uses, and not the classifier's full instant regime, which is not stored. The run count and the
release count come from different constructions and do not have to agree: 149 quiet runs began under
a drift over these thirty days (ES 28, gold 71, NQ 50), where 2.9's 103 is a shorter window with a
warm-row filter.

## 2.13 Gold's bucket clock inside the cash session, and the price of shrinking the bucket

**Manual:** both. **Evidence:** *measured*. **Source:** production Timescale, `public.trades` for
GCZ6, 323,791 trades and 391,424 contracts over 2026-08-06 to 2026-08-13, replayed through the
bucket rule at six volumes. Durations are cash-session only, 13:30 to 20:00 UTC, attributed to the
session the bucket closed in. **Date:** 2026-08-14.

2.11 measures the bucket clock pooled over all hours and finds gold's 500-contract bucket spanning
about 9.5 minutes on the median. This entry narrows the same question to the hours a trader is most
likely to be watching, and sweeps the bucket size rather than holding it fixed.

Durations are measured close to close, which is a bucket's actual life. Timing from the first trade
inside the bucket instead drops the idle gap in front of it; on gold's cash session, where prints
arrive about three and a half times a second, that error stays under two seconds and is harmless,
but it would grow to most of the bucket on a slow product or an overnight window.

| bucket size | closes | cash-session closes | duration p25 | **median** | p75 |
|---|---|---|---|---|---|
| 300 | 1,304 | 330 | 85 s | 209 s | 376 s |
| 350 | 1,118 | 281 | 111 s | 249 s | 427 s |
| 400 | 978 | 247 | 129 s | **298 s** | 541 s |
| 450 | 869 | 218 | 151 s | 326 s | 581 s |
| 500 | 782 | 196 | 165 s | **351 s** | 671 s |
| 600 | 652 | 163 | 226 s | 422 s | 868 s |
| 700 | 559 | 138 | 250 s | 498 s | 944 s |

**Inside the cash session gold's 500-contract bucket closes about every 5.9 minutes**, against the
9.5 minutes 2.11 measures pooled over all hours. The two agree: the cash session is the busy part of
gold's day, so the same bucket fills faster there. Anyone reasoning about "how long is a bucket" has
to say which hours they mean, and the honest answer differs by a factor of about 1.6 between those
two framings alone.

🔑 **Within the cash session it differs by a factor of ten, and that is the part no choice of size
can fix.** Median close-to-close duration by hour of the day:

| UTC hour | at 500 | at 400 | what it is |
|---|---:|---:|---|
| 12 | 75 s | 57 s | London, and the COMEX pit opens at 12:20 |
| 13 | 172 s | 138 s | pit hour, before the US cash open |
| 14 | 213 s | 146 s | cash session |
| 15 | 365 s | 288 s | cash session |
| 16 | 327 s | 310 s | cash session |
| 17 | 384 s | 346 s | cash session |
| 18 | 570 s | 516 s | after the pit close |
| 19 | 798 s | 557 s | last cash hour |

**At gold's busiest hour a 500-contract bucket closes every 75 seconds; in the last hour of the cash
session the same bucket takes 798.** Someone watching a volume-bucketed reading is watching
something that refreshes more than ten times faster at midday in London than late in the New York
afternoon, with no change in any setting and nothing on the display to say so. This is 2.2 seen from
the other side: gold dies after the pit close, and a bucket clock is the most direct way to feel it.

**So a five-minute or ten-minute target can only ever be a median.** At every size the quartile range
is roughly four to one: at 400 the middle half of cash-session buckets take between about two and
nine minutes. A size chosen to centre the median still delivers two-minute buckets and nine-minute
buckets in the same afternoon. This is 2.11's point at a finer grain: the contract clock and the
wall clock cannot both be held still, and picking a size only chooses where the middle sits.

🔑 **Shrinking the bucket makes every flow reading noisier, by a knowable amount.** A pressure
reading is an average over a fixed number of buckets, so cutting the bucket size raises the count of
buckets per unit volume and widens the distribution of that average. Measured across three windows,
the 95th percentile of the absolute short-pressure reading rose by a factor of 1.114, 1.121 and
1.128 when the bucket went from 500 to 400, against 1.118 predicted by the square root of the volume
ratio. The agreement is close enough that **the noise penalty of a smaller bucket can be computed
rather than measured** in this range: multiply by the square root of the ratio of the old size to
the new one.

The practical consequence is that a threshold expressed as an absolute pressure number is tied to
the bucket size it was derived at. Change the bucket and leave the threshold alone, and the threshold
silently loosens: on this tape, dropping the bucket from 500 to 400 while holding the gate fixed
roughly doubled to trebled how often the gate was cleared, across three windows.

❓ **Not measured and it matters:** whether the extra readings a smaller bucket produces are worth
having. Everything above is about the shape of the measurement, not about whether a faster flow
reading anticipates anything. 2.7 already records that a directional flow reading does not predict
the next one, which is a reason to be sceptical rather than an answer.

## 2.14 Directional volume grows about one and a half times when you stretch the window five times

**Manual:** trader. **Evidence:** *measured*, n = 143 / 513 / 62 windows. **Date:** 2026-07-28.

**Source:** `docs/work-inventory.md` D130.

Net directional volume is buys minus sells inside a window, and it does **not** scale with the length
of the window, because opposing flow cancels as the window widens. Stretching the window five times,
from sixty seconds to five minutes, multiplies the largest running net by **1.36 on gold, 1.71 on the
Nasdaq and 1.17 on the S&P**. A random walk predicts the square root of five, 2.24, so the
cancellation is *stronger* than chance, not weaker.

Net is also small against gross over the same window, **5% to 13%**: the S&P 373 of 5,838 (6.4%),
gold 31 of 244 (12.7%), the Nasdaq 141 of 2,579 (5.5%). Those gross five-minute averages are worth
keeping on their own, **S&P 5,838, Nasdaq 2,579, gold 244 contracts**.

**So a flow reading taken on one horizon cannot be rescaled to another by multiplying.** Doing so was
measured to make a five-minute test fire **0 times in 1,046 real windows over ten days, on every
product**, against per-product p99 values of S&P 1,185, gold 239 and Nasdaq 552.

*Bears on 2.6 and 2.11*, which price what different window lengths give you. Neither carries the
growth factor, and this is it.

## 2.15 Gold's net delta accumulates almost exactly as a random walk, and the same ladder on the S&P and the Nasdaq has never been measured

**Manual:** trader. **Evidence:** *measured* for gold; ❓ ***not measured and it matters*** for the
S&P and the Nasdaq. **Date:** 2026-07-30.

**Source:** `docs/es-calibration-plan.md:48` and `:225`, and the interim seeds in the S&P and Nasdaq
draft templates.

Gold's 95th percentile of net signed volume by horizon: **5m 221, 10m 344, 15m 431, 30m 619, 1h 866,
4h 1,554, 8h 1,839 contracts.**

**Derived:** that is 8.3 times the value over 96 times the clock, against 9.8 for a random walk. So
order-flow imbalance accumulates very slightly *more slowly* than chance. A trader waiting for a
longer window to deliver a proportionally larger imbalance will be disappointed, for the same reason
and to about the same degree as with price (2.6, and 5.2).

❓ **The second half matters more to anyone reading an S&P or Nasdaq number.** Those floors are gold's
multiplied by an average-daily-volume ratio, 8.5 for the S&P and 3.1 for the Nasdaq, and they are
still labelled interim. **No S&P or Nasdaq delta percentile has ever been measured into them.** A
number that looks per-product is a scaled copy of gold's.

*Touches 2.3*, which measures signed imbalance as a share of bucket volume rather than in contracts.
2.16 is the direct test of these floors against the tape.

## 2.16 The extreme of the flow-imbalance statistic is twice as large on gold as on the S&P, and one number was serving all three

**Manual:** trader. **Evidence:** *measured*, seven days, n = 698 / 353 / 553. **Date:** 2026-08-06.

**Source:** `docs/tape-svi-sprint-2026-08-06.md:424-432`, with the superseded reading at `:415-419`.

The 95th percentile of the short-window pressure reading is **0.1316 on gold, 0.0647 on the S&P and
0.0753 on the Nasdaq**, so gold's flow runs about twice as one-sided at the same rarity. The S&P's
99th percentile is 0.1059 and the Nasdaq's 0.1412, and the seven-day maxima are 0.1805 and 0.1653, so
**the whole S&P distribution lives inside gold's upper half**.

A single threshold of 0.13 was applied to all three. On gold it sat exactly at p95, where it was
designed to sit; on the Nasdaq between p95 and p99; on the S&P **beyond p99**. The trap is not that
the number was stale. It was correct for the product it was fitted to and had no per-product override
path, so two products silently inherited a gate they could essentially not reach.

⚠️ **Read this with 3.12**, which already cites the same 0.1316 and measures how far it moves between
sampling windows, about 12% across three. The threshold and the percentile it is pinned to are both
moving targets, and 3.12 is the entry that says by how much.

The superseded reading is named only because of how it moved: an earlier pass gave gold 0.110, the
S&P 0.085 and the Nasdaq 0.076, and on re-measurement **the S&P and Nasdaq values moved in opposite
directions**.

## 2.17 Gold's flow sits in different states than the index futures' flow, and two of the eight states almost never occur

**Manual:** trader. **Evidence:** *measured*, 1,503 buckets across three products over seven days.
**Date:** 2026-08-06.

**Source:** `docs/tape-svi-sprint-2026-08-06.md:434-445`.

| state | S&P | gold | Nasdaq |
|---|---:|---:|---:|
| neutral | 73.4% | 51.9% | 65.9% |
| drifting long | 12.9% | 5.9% | 5.6% |
| drifting short | 4.0% | **28.0%** | 7.8% |
| choppy | 6.2% | 0.3% | **17.3%** |
| absorbing | 0% | **11.5%** | 0% |
| warming up | 3.5% | 2.4% | 3.4% |
| trending long | 0% | 0% | 0% |
| trending short | 0% | 0% | 0% |

The three products do not distribute their flow the same way at all. The S&P is neutral three quarters
of the time; gold only half, and it spends 28% of its buckets drifting short, seven times the S&P's
rate in that state. **Gold is the only product that ever reads absorbing**, and the Nasdaq is the only
one that is meaningfully choppy.

**The two trending states are effectively empty on all three**, and that is the finding worth
carrying: sustained one-sided flow at this scale is genuinely rare, on the order of one bucket in two
hundred, so almost everything a flow reading says is a statement about degree rather than about trend.

⚠️ Two caveats and both matter. "0%" is one decimal place, not zero occurrences; the same window
carries three trending-long rows on gold. And the empty rows are partly an artifact of the shared
threshold 2.16 describes, so **do not read "trending never happens" as a pure market fact** until it
is re-measured on the per-product thresholds that shipped on 2026-08-13.

*Strongly complementary to 2.3*, which finds gold's buckets about 1.7 times as lopsided as the index
futures'. Two different statistics reaching the same conclusion, which is worth saying in both.

## 2.18 A fresh drift onset usually dies within three minutes

**Manual:** trader. **Evidence:** *measured*. **Date:** 2026-07-26.

**Source:** `docs/work-inventory.md` D74.

Between **63% and 83% of fresh drift onsets revert to neutral inside three minutes**, and the
five-minute horizon throws about **ten false onsets a day**. So the appearance of a directional drift
is, on its own, more likely to be noise than a state.

This is the measurement behind a doctrine ruling worth carrying beside it: a reversal signature needs
a **fade out of a trend first, then an onset the other way**, rather than a bare onset. Entering on a
bare onset is entering on a coin flip that has already been measured.

*Related to 2.9*, which says a drifting regime dies of sustained quiet rather than of a blip. That
entry is about how a drift **ends**; this is about how often a fresh one was never real.

## 2.19 A regime label at short horizons holds about ten minutes, whatever threshold you set

**Manual:** trader. **Evidence:** *measured*, 219,779 bars over 120 days across three front months.
**Date:** 2026-07-28 (D118) and 2026-07-29 (D140).

**Source:** `docs/work-inventory.md` D118 and D140.

Replaying 120 days minute for minute, 2026-03-30 to 07-28, the **median confirmed hold of a regime
label is 10 to 13 minutes at every calibration tested**, including the one deployed. Swept across four
different short-end thresholds, the fifteen-minute horizon holds exactly **10 minutes on all three
products at all four thresholds**; thirty minutes holds 11, with one 12 on gold at the loosest; one
hour holds 11 to 13.

**The hold does not respond to the threshold at all.** So the shortest horizons flap regardless of how
they are tuned. A "regime" at five or fifteen minutes is a description of the last ten minutes, not a
state to hold a position against, and no amount of calibration will make it one. D118 says as much in
its own words: this makes the card informative, it does not turn the shortest rungs into regimes.

*Supports 2.5 and 2.9*, and it is the persistence number section 4 records as missing for section 1.

## 2.20 A trend does not flip; it goes flat first, and the turn takes about an hour to confirm

**Manual:** trader. **Evidence:** *measured*, with a *mechanism* for the shape. **Date:** 2026-07-26.

**Source:** `docs/work-inventory.md` D74.

Over one census of the stored transition record (S&P 150 rows, Nasdaq 117, gold 50), **every fade left
a trending state and every onset entered from neutral**: all 22 fades, all 120 onsets. So a reversal
is a three-step sequence with an intermediate flat state in the middle, not a two-step flip.

Pairing each fade with a later opposite onset on the same instrument and window gives the timing:
**1 pairing at 30 minutes or less, 6 at 60, 9 at 90, 10 at 120.** Most confirmed turns take **about an
hour**, and almost none confirm inside half an hour.

⚠️ On the sixteen fades that landed in a drift rather than in neutral, the hop through neutral is a
separate event, so the three-step shape is the common case rather than the only one.

*Read with 2.21*, which shows those ten pairings are not ten independent events.

## 2.21 One market turn prints on every timeframe and on both index products at once

**Manual:** trader. **Evidence:** *measured*. **Date:** 2026-07-26.

**Source:** `docs/work-inventory.md` D74.

The ten reversal signatures in that six-day window are **two market episodes, not ten independent
events**. The first, 2026-07-23 between 13:18 and 15:49, was one down-to-up turn that printed on gold
at fifteen minutes, on the S&P at one hour twice, and on the Nasdaq at one hour. The second,
2026-07-24 between 15:30 and 16:13, was one up-to-down turn that printed on the S&P at fifteen, thirty
and sixty minutes twice, and on the Nasdaq at one hour twice.

So one turn appears **on several rungs of the timeframe ladder and on both correlated index products
at the same time**. A reader counting confirmations across timeframes, or across the S&P and the
Nasdaq, is counting one event several times and will read a rare signature as a strong one.

*Related to 2.4*, "Two windows on one series are not two sides". This is the same error committed
across **products** rather than across windows, and it is the more tempting of the two, because the
products look independent in a way two windows on one series do not.

## 2.22 Two flow legs agree on about one evaluated cycle in forty, and mostly the trouble is that one leg is absent

**Manual:** trader. **Evidence:** *measured*, 1,095 stored decision cycles. **Date:** 2026-08-12.

**Source:** `docs/work-inventory.md` D191.

Over 1,095 cycles from 2026-07-19 to 2026-08-12 across all three products, 579 reached the stage where
the fast and slow flow readings are compared. Of those: **418 had one leg still warming, 148 were
inconclusive, 13 were coherent, and none disagreed outright.** A coherent flow read is about **2% of
evaluated cycles**, and outright internal disagreement occurred **four times in 1,095**.

**The shape matters more than the rate.** The common failure is not that the two readings contradict
each other. It is that one of them is **unavailable**, which happens on **64.3% of stored readings,
801 of 1,245**. Any design that spends its effort resolving disagreement is optimising the rare case.

*Sharpens 2.5*, "Fast and slow flow disagreeing is ordinary, not a signal". This says outright
disagreement is not merely uninformative but nearly absent, and that the absence of one leg is the
real population.

## 2.23 Gold prints under a thousand times an hour where the S&P prints twenty-three thousand, and every size threshold sat above the tape's own extreme

**Manual:** both. **Evidence:** *measured*, 48 hours of live tape. **Date:** 2026-07-30.

**Source:** `docs/work-inventory.md` D158, with the percentile from `docs/es-calibration-plan.md`.

Prints per hour: **S&P 23,018, Nasdaq 13,368, gold 894.** Gold's tape is about **26 times sparser than
the S&P's by print count**, which is the opposite ordering from contract notional (5.4).

On the same tape, the **99.75th percentile of print size is S&P 10, gold 10, Nasdaq 6 contracts**. So
the three products differ far more in how **often** they print than in how **big** a print is, and a
size threshold copied between them transfers badly in both directions.

⚠️ **Every shipped large-trade threshold sat above the tape's own extreme**: 100 on the S&P, 20 on
gold, 15 on the Nasdaq, against a p99.75 of 10, 10 and 6. That is 10x, 2x and 2.5x above a level
already reached only about one print in four hundred.

The notional cross-check is the honest way to compare a size across products, and it is why the
thresholds sat where they did: gold 20 lots was **$8.11M**, Nasdaq 15 lots **$8.27M**, S&P 100 lots
**$36.89M**. The S&P value is the one that was never brought onto the rule.

*Related to 3.7*, which records an S&P-to-gold volume ratio near twelve to one over one three-hour
window. This is a **print count** ratio near twenty-six to one over 48 hours. Different quantities,
both true, and the pair is more useful than either alone.

## 2.24 A sweep arrives as hundreds of one-lot fills inside a single exchange millisecond

**Manual:** trader. **Evidence:** *measured*. **Date:** 2026-07-27.

**Source:** `docs/work-inventory.md` D104.

One stored follow-through window carried **278 contributing trades totalling 301 contracts, about 1.08
contracts a print, inside 1.657 milliseconds**.

That is what a sweep looks like on the tape: not one large print, but hundreds of minimum-size fills
sharing a single exchange millisecond stamp. **A reader watching print size alone sees nothing
unusual**; a reader watching prints per unit time sees the whole event. Read against 2.23, where the
99.75th percentile print is ten contracts, not one fill in this sweep would have cleared any size
threshold.

The same row adds that **32 of 53 follow-through rows sit within ten milliseconds of a large-print
alert**, because the print that tips a directional window over the line is very often itself a large
print. Proximity between the two events is ordinary, not evidence that one caused the other.

*Overlaps nothing else here.* Section 1 covers what a resting level does. This is what an aggressive
order looks like when it arrives.

## 2.25 Sustained follow-through after a large print is rare, and it clusters into a handful of days

**Manual:** trader. **Evidence:** *measured*, 43 days. **Date:** 2026-07-27.

**Source:** `docs/work-inventory.md` D104.

Sustained directional follow-through was recorded **53 times against 1,261 large-print alerts, a 4.2%
base rate**, and the true rate is lower still, because a burst of alerts on one instrument and side
shares a single measurement window rather than opening several.

**The distribution across days matters more than the rate.** The 53 rows land on **16 days and none on
27**, including a ten-day silence from 2026-07-10 to 07-19, and the four longest quiet stretches are
**252.6, 204.2, 118.7 and 97.1 hours**. So several days with no follow-through at all is the ordinary
condition of this measurement, not a sign that anything has broken. The row was filed after an earlier
reading took the densest five-day stretch in the record as its baseline and read the return to normal
as a regression.

*Directly useful as a prior:* a large print is followed by sustained directional volume about **one
time in twenty-five**.

## 2.26 Gold's overnight tape runs at three prints a minute and sometimes one

**Manual:** both (trader, and study design). **Evidence:** *measured*, seven days. **Date:**
2026-07-28.

**Source:** `docs/work-inventory.md` D108.

In the 02:00 to 07:00 UTC window, gold's **first-percentile minute holds three trades and the floor is
one**.

That is healthy quiet, not a failure, and it is why any coverage statistic built on prints per unit
time will reject genuinely quiet gold tape as cold. A complete four-hour window carrying one trade
every five seconds scores **0.1999 on a count-based measure and 0.9993 on a reach-based one**, and
only the second reading is right.

A bar-level number from the same row, worth keeping separately: **gaps longer than 60 seconds are 0.4%
to 0.8% of consecutive minute-bar transitions, and the 99th percentile inter-bar gap is exactly 60.0
seconds.**

*Puts a rate on 3.7's finding*, which says gold goes at most about two minutes without a print inside
a session. This says how thin the tape gets without ever stopping.

## 2.27 The S&P's event rate is above gold's around the clock, and peaks at the New York cash open

**Manual:** trader. **Evidence:** *measured*, with a stated confound. **Date:** 2026-07-29.

**Source:** `docs/work-inventory.md` D141.

Over 26.4 hours sampled at about 36-second cadence, pipeline pending-event depth was **gold p50 0, p95
0, p99 46, non-empty on 4.2% of samples**, against the **S&P mean 5,548, non-empty 43.4% of the time**.
Between 00:00 and 06:00 UTC the S&P averaged **2,000 to 8,400** where gold averaged **0 to 1**, so this
is not a peak-load story; the asymmetry runs all night. The peak of the day is the **New York cash
open**: hour 13 UTC averaged 18,729 and hour 14 averaged 17,660. The Nasdaq sits between them, with
its excess concentrated in 12:00 to 16:00 UTC.

⚠️ **Read the ordering and the shape, not the numbers.** A queue depth is arrivals minus consumption,
so it is a lower bound on the arrival asymmetry and it is contaminated by whatever the consumer was
doing. **This is the weakest of the per-product rate entries here; prefer 2.23 and 1.15 if only one
is wanted.**

## 2.28 Gold puts 46% of its volume into the six and a half hours of the New York cash session

**Manual:** trader. **Evidence:** *measured*, 30 trading days. **Date:** 2026-07-30.

**Source:** `docs/es-calibration-plan.md:45-47`.

Gold trades a **median of 55 contracts a minute and a mean of 91**, so the distribution is strongly
right skewed and the average minute is not the typical minute. Per five minutes: mean 451, median 299,
p90 931.

**Just under half its volume falls in the cash session**, which is 27% of the trading day. The
concentration is real but far from total: the other 54% is spread across the remaining seventeen and a
half hours, and that is the whole-day denominator the existing session tables lack.

The per-minute mean of 91 agrees exactly with a completely independent August measurement, 91 contracts
per ticked minute for gold in `docs/tape-svi-sprint-2026-08-06.md:72`. Two methods, two months, one
number.

*Supports 2.2 and 2.11* rather than adding to them; both already measure gold's session shape and both
warn that where the cuts fall changes the answer.

## 2.29 The equity index futures halt for fifteen minutes every weekday and gold does not

**Manual:** both. **Evidence:** *mechanism*, with a doctrine ruling on what it means. **Date:**
2026-07-27 (D95) and 2026-07-28 (D123).

**Source:** `docs/work-inventory.md` D95 and D123.

The S&P and Nasdaq futures carry a **16:15 to 16:30 New York maintenance break, five times a week**.
Gold carries none. Measured directly: at 16:27 New York time gold was open and both index products
were closed; at 16:10 and 16:35 all three were open. The exchange genuinely stops and no data flows,
so **on any feed the break is indistinguishable from an outage unless the calendar is consulted.**

The doctrine half is the part worth keeping: **a routine halt must not be presented to a trader in the
same language as a market closure.** A closure says stop trusting the screen; a scheduled fifteen
minute halt requires no action at all. Rendering the two identically five times a week is how a real
alarm becomes wallpaper, and the day it matters is the day the trader has already learned to ignore
it.

*Distinct from 3.7's halt clause*, which measures the **daily hour-long** break at 60.0 to 71.8
minutes. Two different breaks on two different product families, and a reader will conflate them.
*Related to 3.11*, which measures what the break hour contains in the record.

## 2.30 The trading day turns over at the Sydney open, and the session counters reset about a second late

**Manual:** both. **Evidence:** *convention*, with a *measured* offset. **Date:** 2026-07-27.

**Source:** `docs/work-inventory.md` D85.

Two conventions and one measurement. The running day total resets **once a day at the Sydney open**,
which is the trading-day boundary, and there are **four named sessions inside that day**. A
session-scoped total resets at each of the four. The two are different quantities and are easy to
confuse: **at three of the four boundaries, the day total is not the closing value of the session that
just ended.**

Measured across one 07:00 London open on the live record, the per-session reset lands about **one
second after the boundary**: 06:59:50 read minus 525, 07:00:00.06 read minus 518, 07:00:01 read 0,
07:00:02 read 5.

So the closing value of a session has to be read strictly **before** the boundary second. Reading at
or after it returns the new session's opening zero, and the cost of reading strictly before is at most
the final sub-second of tape.

*Mechanics for 2.2*, "Gold dies after the COMEX pit close, and session totals are hostage to where you
cut". 2.2 is the doctrine; this is where the cut actually falls, and by how much it misses.

## 2.31 Signed-volume imbalance says something 33% of the time; cumulative delta says something 5% of the time

**Manual:** trader. **Evidence:** *measured*. **Date:** 2026-08-17.

**Source:** `booksmart_data.staging_specialist_findings`, restricted to the mechanical classifiers
(`provider='mech'`, so no LLM output) and to non-degraded rows, over 2026-08-05 to 2026-08-17 across
GC, ES and NQ. 316 SVI rows and 463 cumulative-delta rows. Full working in
`docs/standaside-f1-m2-replay-2026-08-17.md`.

Two readings of the same signed-volume series, classified every panel by the same code, over the
same 13 days:

| SVI flow regime | share | cumulative delta | share |
| --- | --- | --- | --- |
| NEUTRAL | 66.8% | BALANCED | **95.0%** |
| DRIFT_SHORT | 13.6% | UNREWARDED | 2.4% |
| DRIFT_LONG | 10.8% | DIVERGENT | 1.5% |
| CHOPPY | 7.9% | TRENDING | 1.1% |
| TRENDING_LONG | 0.6% | | |
| ABSORBING | 0.3% | | |

**The delta leg is almost never anything.** It read BALANCED on 19 panels in 20, and it read
DIVERGENT seven times in thirteen days across three products. The imbalance leg reads directional
about a quarter of the time and non-directional two thirds.

Three things follow, and the third is the one that costs money.

**One.** These are two transforms of one series, and they are conventionally treated as a pair that
agree or disagree. On this evidence they are not symmetric readers at all: one of them speaks and
the other one is silent. A panel where the imbalance leg is directional and the delta leg is
BALANCED is not a disagreement between two witnesses. It is one witness and one absence.

**Two.** Divergence between price and cumulative delta is a staple of tape reading, and it is
supposed to be the tell that a move has no volume behind it. At 1.5% it is either genuinely that
rare on gold and the indices, or the threshold that declares it is set far too wide. Both are
possible from this measurement alone and it does not separate them.

**Three, and it is a warning about any rule built on the pair.** A classifier that returns the same
answer 95% of the time carries almost no information, whatever its threshold is nominally measuring.
Any doctrine that waits for the delta leg to confirm the imbalance leg will wait, on this evidence,
roughly forever. Confirmation has to come from a different dimension or the rule does not fire.

*Not measured and it matters:* whether the 95% is the market or the threshold. The direct test is to
recompute the classifier's own input distribution over the same window and read where the current
floor sits on it. That test is already scheduled as a separate ruling (re-seed the delta floors to a
measured p95), and this entry is evidence for taking it, not a substitute for it.

*Caveat on the comparison itself*: the SVI leg was degraded on more panels than the delta leg (316
non-degraded rows against 463), so the two columns are not drawn from an identical panel set.

## 2.32 A large buy with follow-through has no measurable edge on gold once you enter where a trader could actually enter

**Manual:** both. **Evidence:** *measured*, 35 events against a 58,037-minute control. **Date:**
2026-08-20, over gold tape from 2026-06-15 to 2026-08-18, both front months.

**Source:** the recorded follow-through events on the buy side, joined to the minute-bar record, with
forward moves taken only where the bar exactly N minutes later exists, so that an overnight gap
cannot enter the sample. The control is every minute in the same window under the same construction.
Entry is the close of the bar that **contains** the print, which is `date_trunc('minute')` of the
trigger **plus one minute**, because the bar label is the bar's close and not its open. See 3.25.

| horizon | after the trigger | control |
|---|---|---|
| 5 minutes | +0.45 | +0.01 |
| 15 minutes | **-0.62** | +0.03 |
| 30 minutes | **-3.52** | +0.09 |

Median at fifteen minutes is **-2.50 dollars against the control's -0.10**, and the share of events
simply up is **37.1% against 45.9%**. The t statistic at fifteen minutes is **-0.55**, so on this
sample the negative drift is not significant either. **The honest reading is that there is nothing
here**, with a hint of paying up at the top of an impulse that thirty-five events cannot establish.

**This entry originally reported a large positive edge and that number was wrong. It is worth
recording why, because the error is easy to repeat and it inflated the result by a factor of six.**
The first pass entered at the close of the bar the trigger's timestamp truncates to. Under a bar
label that means the bar's close, that bar **ends one minute before the print happens**, so the
measurement bought a minute of the future and then collected the print's own impulse as if it were
a forecast. It returned +4.04 dollars at five minutes and +3.88 at fifteen, with a t of 2.22, and
every one of those numbers is an artefact. **A look-ahead of a single bar was enough to manufacture
a significant-looking result out of a signal that has none.**

**The general lesson is the one to carry, not the gold number.** Any study that enters on a bar
close has to prove that the event it is keyed to had already finished when that bar closed. The
check is cheap: the entry bar's window must strictly precede nothing that the signal depends on. A
signal that looks strong at the shortest horizon and decays fast is the exact shape a look-ahead of
one bar produces, so treat that shape as a reason to re-derive the alignment rather than as a
finding about decay.

*Read with 3.25*, which establishes the bar-label convention this correction turns on.

## 2.33 Absorption at a level is a rare event, not a quiet-tape exception, so a dimension keyed to it is silent about nine times in ten

**Manual:** trader. **Evidence:** *measured*. **Date:** 2026-08-20 (D322).

**Source:** `docs/work-inventory.md` D322. Measured over every live context payload the three
products stored between 2026-08-04 and 2026-08-20, 3,929 slots in total, decompressed and counted
key by key.

The absorption block is handed to the classifier on **every** slot, and it is **empty on most of
them**. How often it carries anything at all:

| product | absorption non-empty | absorption **at a level** non-empty |
|---|---:|---:|
| S&P (ESU6) | 188 of 1,304, **14.4%** | 119, **9.1%** |
| gold (GCZ6) | 284 of 1,312, **21.6%** | 124, **9.5%** |
| Nasdaq (NQU6) | 138 of 1,313, **10.5%** | 31, **2.4%** |

So absorption occurs somewhere on one slot in five at best and one in ten at worst, and absorption
occurring **at a level the trader already has on the chart** is rarer still: about one slot in eleven
on the S&P and gold, and about one in forty on the Nasdaq.

**Two filters in series, and the second is the surprising one.** The level-keyed block is populated
only when the raw absorption block is non-empty, which the counts confirm exactly (188, 284 and 138
in both columns). But being populated is not the same as carrying a row: of the slots where it is
present, only **63% on the S&P, 44% on gold and 22% on the Nasdaq** hold anything. Gold produces the
most raw absorption of the three and converts the least of it into level-keyed absorption.

⚠️ **The phrasing this refutes is "whenever the tape is quiet".** That reading treats the empty case
as the exception and the populated case as normal. It is the other way round on all three products,
by a wide margin, and it is not a quiet-hour effect: these are the slots the system chose to evaluate
in the first place. Anything that treats absorption as a routinely available input is designing
around the minority case.

*Read with 2.22*, which finds the same shape one level up: two flow legs agree on about one cycle in
forty, and the usual reason is that one leg is simply absent rather than disagreeing. Absence, not
disagreement, is the common failure of a multi-input reading.

*Read with 1.13*, which measures that most stack and pull happens at a level the trader already has
on the chart and that gold produces most of it. That is the book-side event; this is how much of it
survives into the slot record as a usable input, and the answer is a small fraction.

## 2.34 The S&P takes a side in one cycle of seven where gold takes one in three, and the reason is the floor rather than the gate

**Manual:** trader. **Evidence:** *measured*, five days, n = 544 / 863 / 664 slot records.
**Date:** 2026-08-24.

**Source:** `public.svi_metrics` over 2026-08-17 to 2026-08-21, grouped by `instant_regime` and by
`abs(signed_pressure_short)` percentile. Recorded as D378 with the reasoning in
`tasks/fix-plan-2026-08-20.md` under F5.

Over one week the flow state was directional, meaning drifting or trending either way, on **14.3% of
the S&P's cycles, 22.4% of the Nasdaq's and 34.4% of gold's**. The S&P is the quietest of the three
by a factor of 2.4 against gold.

The obvious reading, that the S&P simply sits at neutral more often, is wrong and the numbers say so
plainly. **The Nasdaq is more neutral than the S&P, at 63.3% against 57.9%, and is still more
directional.** What separates them is chop: the S&P spends **27.2%** of its cycles in the chop state
against the Nasdaq's 10.7%. The S&P is not quiet. It is judged to be flipping.

Two thresholds decide this and they do different jobs. A floor separates chop from any directional
reading at all, and a gate separates a drift from a trend. **The floor is a single number applied to
all three products; the gate has a per-product value fitted to each product's own distribution.**
Against each product's measured spread of the short-window pressure reading, that one floor lands in
a different place: about the **78th percentile on the S&P, the 74th on the Nasdaq, and the 57th on
gold**. The share of cycles above the floor is what is left above that percentile, which predicts
22%, 26% and 43% against the measured 14.3%, 22.4% and 34.4%. The ordering is exact and the Nasdaq
matches to a tenth; the two others run under because the chop test uses a damped version of the same
reading.

⚠️ **Read this with 2.16, which is the same finding one layer up and is what makes this one
predictable.** That entry recorded a single gate of 0.13 serving all three products, correct for gold
and beyond the S&P's own 99th percentile, and it was fixed by giving each product its own value. The
floor underneath it was never given the same treatment, so the shape 2.16 describes survived the
repair in the constant nobody looked at.

Per the ledger's rule about disagreements: 2.16 measured the S&P's 95th percentile at **0.0647** on
2026-08-06, and this week the same product's **90th** percentile is 0.0643. So the distribution has
widened slightly over eighteen days and a value fitted at p95 now sits nearer p90. That drift is
small, and it moves in the direction of more signal rather than less, so it is not what makes the S&P
quiet.

**Not measured and it matters:** whether a product taking a side more often takes it better. The
regime reading is an input to the directive rather than an outcome anyone has scored, so nothing here
says the S&P's silence is costing money, only that it is produced by a constant rather than by the
tape.

## 2.35 A volume bucket sized as a share of daily volume fills seventeen times slower overnight than it does in New York

**Manual:** trader. **Evidence:** *measured*, five days, per session. **Date:** 2026-08-24.

**Source:** `public.svi_metrics.bucket_duration_seconds` over 2026-08-17 to 2026-08-21, bucketed into
Asia 22:00-06:00Z, London 06:00-13:00Z and New York 13:00-22:00Z. Same probe as 2.34; D378.

Median time to fill one volume bucket, by session:

| session | S&P | gold | Nasdaq |
|---|---|---|---|
| Asia | **2153 s** | 336 s | 806 s |
| London | 824 s | 188 s | 608 s |
| New York | 123 s | 172 s | 117 s |

**The S&P's fill time varies about seventeen times across the day and gold's varies about two.** In
five Asia sessions the S&P completed **40 buckets against gold's 238**, at a median of 36 minutes
each, so any reading built on a window of buckets was spanning hours of clock time.

The reason is that the two products' buckets were sized by different rules. The index futures' bucket
is a fixed share of average daily volume; gold's was re-derived to land its median fill near a chosen
number of seconds inside the cash session. **A share of a daily average is right in the session that
carries the volume and wrong in every other one**, because volume is concentrated rather than spread,
and the daily average is a number no individual session is near.

⚠️ **This is a second, separate cause and it does not explain New York.** In the cash session the
S&P fills in 123 seconds against the Nasdaq's 117, effectively the same, and the S&P is still chopping
29.7% of the time against the Nasdaq's 6.5%. So the slow-bucket finding and 2.34's floor finding
compound rather than substitute, and fixing either alone leaves part of the gap standing. They do
interact: a larger bucket averages more trades into one imbalance ratio and so compresses the reading,
which pushes a product further under a fixed floor. The existing gold configuration already records
that coupling, deriving its gate as the old value times the square root of the bucket ratio.

Related: **2.11** on a bucket sized in contracts against one sized in time, and **2.13** on gold's own
bucket clock inside the cash session.

---

## 2.36 A one-sided burst gets a second one about four times in nine, and the other side answers almost as often

**Manual:** trader. **Evidence:** *measured*, 21 days of gold tape. **Date:** 2026-08-25.

**Source:** the selection run behind `scripts/extract_loading_fixture.py`, which drove 21 days of
GCZ6 prints of 20 lots or more through the production burst clusterer with the loading lifecycle
applied continuously. Only `source='live'` prints were counted, for the reason 3.24 gives. The same
two counts are reproduced from replayed rows by
`tests/episodes/test_loading.py::test_both_de8_arming_definitions_are_computable_from_the_rows`.

Someone working an order in one direction leaves a burst of large same-side prints close together in
price and time. The question a trader has when they see one is whether it is the start of something.
Over 21 days, **186 first bursts opened**, and they went three ways:

| what happened next | count | share |
|---|---|---|
| a second same-side burst inside the hour | **81** | 44% |
| a qualifying burst on the OPPOSITE side first | **70** | 38% |
| nothing, the hour lapsed | 35 | 19% |

**The read is that a first burst is weak evidence and it is contradicted almost as often as it is
confirmed.** The two live outcomes are close to even, which is not what the pattern's name suggests:
one-sided accumulation is supposed to be the thing being detected, and 38% of the time the other side
turns up inside the same hour with size of its own.

Two hedges that matter. The hour and the count of two are **stated priors, not fitted**, so the split
moves if either does. And this counts CAMPAIGNS, not money: nothing here says what price did after a
campaign armed, which is the separate question the logged episodes exist to answer later.

## 2.37 Passive loading does not happen on gold, and it does happen on the S&P

**Manual:** trader. **Evidence:** *measured*, 30 days for gold and 14 for the S&P. **Date:**
2026-08-25.

**Source:** the same selection run, over held absorptions carrying a non-null absorbing side, paired
same-side within 0.4 points and 60 minutes. Recorded in
`scripts/extract_loading_fixture.py`, which captures its passive windows on ES because it could not
capture them on GC.

Passive loading is the other way to work size: rather than taking liquidity in bursts, one side keeps
absorbing at a level while price stays put. Looking for two of those at one level:

- **Gold has 19 held absorptions with a side at all in ten days, and NONE of them pair up.** The
  closest thing to a pair in thirty days is two rows fired at the same timestamp in two adjacent price
  buckets, which is one detection reported twice rather than a level defended on two occasions.
- **The S&P yields 17 genuine pairs in fourteen days.**

So the pattern is not rare on gold in the way a tail event is rare. On this instrument, over this
window, it does not occur. A trader waiting for repeated absorption at a gold level to confirm that
someone is defending it is waiting for something the tape has not produced. Related: **2.33**, where
absorption at a level is itself a rare event on gold, silent about nine times in ten.

## 2.38 Gold is almost never in a trending flow regime, and in the two windows where it was, every contested level broke

**Manual:** both. **Evidence:** *measured*, trailing 30 days. **Date:** 2026-08-24.

**Source:** `public.svi_metrics.flow_regime` for GCZ6 over the trailing 30 days, and the sweeps and
absorptions inside the two windows it found. Same probe as the LEVEL_RESOLUTION fixture capture.

**The trending state occurs on 29 of roughly 3,000 rows, about 1%, and those 29 fall in two windows
across 14 days.** Gold's flow spends effectively all of its time in the neutral, choppy, and drifting
states rather than trending.

Inside those two windows, where a level was under attack from large prints going with the trend, the
outcome was one-sided: **every sweep resolved BROKEN and every absorption resolved REJECTED, thirteen
for thirteen.** That agrees with a separate audit of gold levels generally.

Two things follow, and the second is the useful one. Any rule that requires gold to be trending
before it fires is a rule that fires on one percent of the tape, which is a design fact rather than a
tuning problem. And in the rare case where gold IS trending into a level, the level not holding was
the only thing that happened in the sample, so the prior on "this one holds" starts very low.
Thirteen is a small sample and the hedge stands: this is a direction, not a rate.

## 2.39 Four in five one-sided-flow events are followed by nothing that reaches their own floor

**Manual:** trader. **Evidence:** *measured*, 302 events over seven weeks, with a stated
approximation in the reference price. **Date:** 2026-08-25.

**Source:** `booksmart_data.flow_absorption_events`, all 302 rows dated 2026-07-08 to 2026-08-25,
across GCQ6, GCZ6, ESU6, and NQU6, joined to `public.minute_bars` at the event minute and five
minutes later. The classification is in `scripts/extract_flow_absorption_fixture.py`.

A one-sided-flow event fires when aggressive flow in one direction was NOT rewarded over the window
it was measured on. That is a backward-looking statement by construction, so the forward question has
to be asked separately: over the next five minutes, did price go on to move against the aggressor,
which is what absorption would mean, or did the aggressor get paid after all, which would mean the
flow was simply early? Judged against each event's own floor:

| five minutes later | count | share |
|---|---|---|
| moved AGAINST the aggressor by at least the floor | 40 | 13% |
| moved WITH him by at least the floor | 23 | 8% |
| neither | **239** | **79%** |

**So the common case by a wide margin is that nothing happens.** The event is a statement about what
already failed to happen, and four times in five the next five minutes add nothing to it in either
direction.

The population is also lopsided by detector: 274 of the 302 come from the delta-window method and
only 28 from large-trade follow-through, so any statement about the second is resting on very few
events.

⚠️ **One approximation, stated because it is large enough to matter.** The reference price above is
the close of the minute bar CONTAINING each event, which lands up to a minute after it. On the
six-episode sample checked by hand against the real prints, that substitution was out by 31.25 points
on one episode whose own floor was 30, and it was worth a whole verdict on another. **Treat the split
as the shape of the population and not as a calibration.** The measurement that fixes it is the
logged episodes, which take their reference from the last print.

## 2.40 The episode log's first live census, and it confirms two fixture findings through a mechanism that was not looking for them

**Manual:** trader. **Evidence:** *measured*, 35.6 hours of live tape on three products. **Date:**
2026-08-27.

**Source:** grouped counts over `public.pattern_episodes` in the production database, covering every
row the log has written since it started: **2026-08-25 18:16:40Z to 2026-08-27 05:51Z**, Tuesday to
Thursday, no weekend in the window. **446 rows.** The log ran through the container recreate at
2026-08-26 06:25Z without a hole (5 rows in the 06:00 hour, 7 in the 07:00 hour), and the largest gap
between consecutive rows is **120 minutes at 03:47 to 05:47Z**, which is the deadest part of the Asian
session rather than an outage. The next two gaps, 68 and 61 minutes, both sit on the daily turnover at
21:00 to 22:00Z that 2.29 and 2.30 describe.

This is the first thing here that watches all six patterns continuously and writes down what happened
next, so its base rates answer a question the fixture studies could not: how often would a trader see
one of these at all. The answer is that the six are nothing like each other.

| pattern | GC/day | ES/day | NQ/day | verdicts, all products |
|---|---|---|---|---|
| BREAK_ACCEPT | **52** | 31 | 30 | 106 promoted, 62 invalidated |
| LOADING_AGGRESSIVE | 13 | **111** | 32 | 117 promoted, 111 invalidated, 4 expired |
| FLOW_ABSORPTION | 7.4 | 3.4 | 4.7 | 20 expired, 2 invalidated, 1 promoted |
| LOADING_PASSIVE | 3.4 | 4.7 | 4.7 | 18 expired, 1 promoted |
| LEVEL_RESOLUTION | 0.7 | 0.7 | 0 | 2 expired |
| STOP_RUN_RECLAIM | 0.7 | 0.7 | 0 | 2 promoted |

**Two of the six are once-a-day-at-best events.** LEVEL_RESOLUTION and STOP_RUN_RECLAIM produced one
row each on gold and on the S&P over a day and a half, and none at all on the Nasdaq. Whatever either
is worth on the occasion it fires, a trader will not see one most sessions, and anything that needs a
run of them to be fitted needs weeks rather than days.

**Break-and-accept is the one pattern gold produces more of than the index products**, at 52 a day
against 31 and 30, and it is the only row in the table where that is true. It also promotes 63% of the
time, 106 of 168, and it skews short: 109 of its 168 rows are short-side.

✅ **RE-MEASURED 2026-08-28 at 03:55Z on 798 rows, nearly double the 446 above, and every shape in
this entry holds.** BREAK_ACCEPT promotes 170 of 278 (61.2%, against 63.1%) and LOADING_AGGRESSIVE
225 of 433 (52.0%, against 51.3%), so the commonest pattern is still a coin flip by verdict and
break-and-accept is still the only high-volume one with an edge. The two once-a-day patterns are the
finding that gets stronger rather than weaker: **doubling the window moved LEVEL_RESOLUTION from 2
rows to 5 and STOP_RUN_RECLAIM from 2 to 3**, so their rarity is a property of the tape and not of
the short capture, and anything needing a run of either still needs weeks. Row counts by product are
ES 400, NQ 211, and GC 187. The one number that moved is FLOW_ABSORPTION, which promoted 1 of 23 in
the first window and 2 of 33 now, so it remains a pattern that expires rather than resolving.

**2.39 holds on live tape, measured with the reference price that entry named as its own fix.** It
found 79% of one-sided-flow events going nowhere in the following five minutes, and closed by warning
that its substituted bar close was worth a whole verdict on one of six hand-checked episodes, so the
split was "the shape of the population and not a calibration". The logged episodes take their
reference from the last print instead. Live: **20 of 23 expired, which is 87%**, against 79% stored.
At 23 events that cannot separate 87% from 79% and does not try to. What it does say is that fixing
the reference left the finding pointing the same way.

**2.37 holds too, and this is the part worth the entry on its own, because the confirmation arrives
from a detector that was not built to test it.** That entry found no gold pair of held absorptions at
one level in thirty days, against 17 pairs on the S&P in fourteen. A LOADING_PASSIVE episode opens on
the first held absorption and promotes only if a same-side one follows at the same level, so an
expired row is precisely a first absorption that never paired. **All five of gold's passive rows are
expired.** The S&P's seven are as well, which is unremarkable over a day and a half against 1.2 pairs
a day. **The single promoted row is the Nasdaq's**, a product 2.37 never covered.

⚠️ **What the table is not.** It counts rows, not money. Nothing here says what price did after a
pattern armed, which is the scorer's separate question, and the verdict column is each detector's own
internal resolution rather than a trade outcome. The per-day rates rest on 1.5 days, so read them as
an order of magnitude.

⚠️ **And the LOADING_AGGRESSIVE row is mostly not about the market.** The S&P produces 8.7 times
gold's rate there, and 3.27 measures the supply of prints behind it as differing by 13.4 times, so the
shared threshold more than accounts for the whole gap.

## 2.41 Follow-through has no edge on the S&P or the Nasdaq either, and it marks the first print of a burst rather than the biggest one

**Manual:** trader. **Evidence:** *measured*, 346 follow-through events across three products.
**Date:** 2026-09-04, over 2026-08-04 to 2026-09-04, the window in which all three front months
are live at once.

**Source:** `public.large_trade_followthroughs` joined to `public.minute_bars`, entry taken at the
close of the first bar at or after `triggered_at`, direction taken from the follow-through's own
side. Signed points, so a positive number is the market rewarding the aggressor.

| product | events | +5 min | s.e. | up at 5 min | +15 min | s.e. | up at 15 min |
|---|---|---|---|---|---|---|---|
| ESU6 | 99 | -0.31 | 0.44 | 50.5% | +0.27 | 0.64 | 53.5% |
| GCZ6 | 148 | -1.30 | 0.74 | 51.4% | -1.01 | 0.93 | 47.3% |
| NQU6 | 99 | -9.35 | 3.94 | 42.4% | -13.41 | 6.53 | 46.5% |

**Nothing here is distinguishable from a coin.** Every mean sits within about two standard errors
of zero, and the Nasdaq's larger negative numbers are driven by outliers rather than by the middle
of the distribution: split by stage, its one-minute events have a mean of -5.63 against a median of
**+0.50**. **This extends 2.32 from gold buys to both sides of all three products**, on ten times
that entry's sample, and it agrees with it.

⚠️ **The same one-bar look-ahead that 2.32 corrected reappears the moment you anchor on the print
instead of on the trigger, and it is worth stating again because it manufactures a result that
survives every sanity check except the alignment one.** Measuring forward from the originating
print's own price and time returns **+2.98 points at fifteen minutes on gold, +1.90 on the S&P and
+7.74 at five minutes on the Nasdaq**, with the share up at five minutes reading 63.8%, 64.9% and
67.5% against unconditional rates near 50%. Every one of those is the follow-through's own volume
moving price, collected as if it were a forecast. The trigger arrives a median of 9.8 to 14.7
seconds after the print on the one-minute window and 105 to 210 seconds after it on the five-minute
window, reaching 287 seconds at the ninetieth percentile, so the interval bought is large.

**The structural finding is the more useful half, because it holds whatever the returns do.** The
tracker keeps one open window per instrument, side and stage, and a print arriving while a window is
already open does not get a window of its own. So the event's back-reference names **the first
qualifying print after the last window expired**, not the print that drove the flow. Over the same
period the referenced print was **not** the largest print inside its own window in 20 of 20 S&P
five-minute windows, 74 of 85 S&P one-minute windows, 29 of 41 and 31 of 58 on the Nasdaq, and 26 of
53 and 35 of 95 on gold. The S&P's five-minute windows hold 11.35 large prints on average. **A
trader told "this print followed through" is being pointed at an arbitrary member of a burst.**

⚠️ **And follow-through is not one thing.** The flow-absorption detector consumes the same
five-minute event to reach the opposite conclusion: a follow-through whose directional return stays
below its floor is recorded as one-sided flow that price refused to reward, which favours the other
side. The event says volume continued. It says nothing about whether price did.

---

# 3. Data and history, for anyone designing a study

These are carried forward from earlier sessions. They are recorded here because they change what a
measurement means, and a manual claim built on a contaminated sample is wrong in a way no amount of
careful writing fixes. **Verify before lifting any of these into a chapter:** each was true when
measured and names a mechanism that may since have changed.

## 3.1 Pooled history spans a contract roll

**Manual:** risk (study design). **Evidence:** *measured*, earlier session. **Date:** before
2026-08-13.

The minute bar store holds one contract per product at a time. The index futures' back months
traded single-digit lots per day before the roll, so any window that spans a roll pools a liquid
contract with an almost untraded one and skews every distribution built on it. Check weekly volume
before pooling any window.

## 3.2 The exchange's own record contains an hour the live tape does not

**Manual:** risk (study design). **Evidence:** *measured*, 2026-08-05, with a 2026-08-13
qualification below.

The CME maintenance break, 17:00 to 18:00 New York time, is genuinely silent on the live feed and
**populated in the exchange's historical record**, which carries the settlement crossing for that
window. Measured trade counts per hour on the live side: the hour before the break six figures, the
break itself zero on two products and three prints on the third, the hour after six figures again,
so the recorder was demonstrably running.

The trader-facing half of this is small but real: the settlement print is a genuine transaction at a
price the continuous market never showed, and it sits in an hour that looks like a session on a
history chart and like a gap on a live one. Two feeds of the same instrument will disagree about
whether that hour exists.

The study-design half is the expensive one. Pooling the two records makes every session look like it
opened an hour early. A recurring constant in a study's output, here the number 61 appearing in every
row of two successive keyings, is the tell that the input's shape is being measured rather than the
market.

⚠️ *Qualification, 2026-08-13:* the column that is supposed to separate the two records does not
reliably do so. It records which writer ran rather than where the row came from, and both mistakes
are reachable in either direction. Filtering on it is still the right first move and it is no longer
sufficient. Cross-check a suspicious block against its hour and its neighbours.

⚠️ *Second qualification, 2026-08-14, and it touches the main claim:* **3.11 re-measured this and the
"populated in history" half did not reproduce.** Over the ten days to 2026-08-14 the break hour holds
no trade rows at all, from either writer, on all three products, and in the bar record it is
near-empty on both writers alike. The silent-on-live half reproduces exactly. Neither entry is
withdrawn; the windows differ and a settlement crossing present in some months and absent in others
would satisfy both. Read 3.11 before applying this entry to a study, and check which record the
study actually reads, because the hazard is bar-level and did not reach the trade record at all.

## 3.3 Expired contracts leave the history plant

**Manual:** risk (study design). **Evidence:** *measured*, earlier session. **Date:** before
2026-08-13.

Research depth is capped at the life of the contract currently trading, roughly three months on the
index futures, because expired contracts are deleted upstream. Truncating a study to the front
month makes the sample smaller, not cleaner. Archive before expiry or the window is simply gone.

## 3.4 Rolling-window rows are not independent observations

**Manual:** risk (study design). **Evidence:** *measured*. **Date:** 2026-08-13.

Any statistic published on a rolling window republishes almost the same number on the next row.
Consecutive rows of the fifty-bucket flow statistic share **49 of their 50 buckets**. So a table
reporting 170 rows is not reporting 170 observations, and a confidence interval computed from the
row count is wrong by roughly the window length.

Measured on the same data, 93, 340 and 212 warm rows on the three products resolved to **6, 15 and 7
sessions**. That is the number that belongs in a standard error, and it is what makes a 30-point
margin unreadable on this data rather than obviously significant.

The general form, which applies to every rolling indicator and not just this one: **count the
independent units, not the rows.** For a session-anchored window that unit is the session.

## 3.5 Scoring a mechanism against its own output

**Manual:** risk (study design). **Evidence:** *measured*, worked example. **Date:** 2026-08-13.

A measurement of whether a hold rule was right asked whether the regime was still the same direction
five buckets later. It came back at 0.077 to 0.154, which reads as an emphatic no.

That measure is worthless, and the reason is worth carrying: **the regime is the output of the
machine the rule lives inside.** When the rule declines to hold, the regime changes *because* it
declined. The measure was scoring the rule against its own consequence, and it would have returned a
damning number no matter what the market did.

Re-run against the tape instead, using forward flow over a window disjoint from every window the
inputs are computed over, the same rows gave **0.350 to 0.619**. A factor of four apart, and only
one of them is about the market.

The check that catches it: for any outcome variable, ask what would move it besides the market. If
the mechanism under test is on that list, the measurement is circular.

## 3.6 A large margin from a small sample is what chance looks like

**Manual:** risk (study design). **Evidence:** *measured*, worked example. **Date:** 2026-08-13.

Twenty-eight candidate splits were computed across four contracts at 6 to 13 independent sessions
each, where the standard error on a margin is roughly 0.28 to 0.41. Under a pure null, about **9 of
28** margins should exceed one standard error. **Observed: 5.** Fewer large margins than chance
alone produces, which is the honest reading of a screen that found nothing.

The single cleanest demonstration is a pair. The best-scoring candidate produced a margin of
**-0.381 on one gold contract and +0.400 on the next**. Same product, same configuration, same code,
two contracts, two of the largest margins in the whole table, opposite signs. That is exactly what a
chance survivor looks like, and it was only visible because the contract roll split gold into two
pools. Pooling them would have shown one moderate margin and read as a weak positive.

Two rules follow, and they cost nothing to apply. **Compute how many large margins chance alone
would produce, before reading the output.** And **find a split the data already contains** (a
contract roll, a product, a session) and check the candidate holds its sign across it.

## 3.7 A hole in the tape is almost never the market being quiet

**Manual:** both (study design, and the trading day itself). **Evidence:** *measured*, seven days of
front-month trades on gold, S&P and Nasdaq futures. **Date:** 2026-08-13.

Any study that works from recorded trades has to decide what a stretch with no prints means. Two
readings sit on top of each other: nobody traded, or the recording stopped. They cannot be told
apart by looking at one product, because both produce the same thing, which is nothing.

**They separate on coincidence.** A recording failure hits every product in the same second. Genuine
quiet cannot, because the products are not equally liquid; over one three-hour window the S&P traded
**270,921** times against gold's **22,500**, a ratio near twelve to one. A lull long enough to leave
a hole in gold's tape leaves no hole at all in the S&P's.

Applied to seven days, the separation is total and there is nothing in between:

- **Every** gap of **9.3 minutes or more, on every product, was shared by all three at once.** There
  were no exceptions anywhere in the ranked list. All of them were recording failures or scheduled
  closes.
- The largest gap belonging to **one product alone** in the whole week was **1.90 minutes**. It was
  gold, and so were the next four, all of them in the thin hour after the evening reopen.
- **Nothing at all was observed between 1.90 and 9.3 minutes.**

So the honest working numbers: **inside a session, gold goes at most about two minutes without a
print, and the faster products do not stop at all.** A hole longer than that in a data set is a
property of the recording, not of the market, and treating it as quiet puts a phantom lull into
whatever is computed from it.

Two conventions came out of the same measurement and are worth having separately. **The daily halt
is not exactly one hour.** Measured at **60.0 to 71.8 minutes**, with the last print between 20:48
and 20:59 UTC and the resume at 22:00 UTC; the variable part is the tail, since the tape thins out
before the halt rather than stopping on a bell. **The weekend gap is 2,940 minutes**, about 49
hours. Neither is a gap in any useful sense and both have to be excluded structurally, by knowing
when the market is open, rather than by choosing a threshold big enough to swallow them. A threshold
that swallows the halt has to clear 72 minutes, at which point it also swallows every real failure
shorter than that, and most of them are.

⚠️ **Front month only.** The deferred contracts trade **61 to 118 times in two days**, with gaps
reaching **5.9 hours** that are entirely genuine. Everything above describes the contract currently
being traded, and applying it to a back month reclassifies a normally illiquid instrument as broken.

⚠️ **One trap, and it inverted the first answer.** Part of this trade history is reconstructed from
minute bars rather than recorded live. Those reconstructed prints sit on **exact 60-second spacing**
by construction, so pooling them put a suspiciously round 60.00 seconds at the top of the first
distribution on all three products. A round constant recurring in an output usually means the input
is what is being measured. See [3.2](#32-the-exchanges-own-record-contains-an-hour-the-live-tape-does-not),
which is the same hazard from the other side.

## 3.8 A rate computed over the system's own events is weighted by how often they happen

**Manual:** neither directly; this is study design. **Evidence:** *measured*, as a worked pair of
answers to one question. **Date:** 2026-08-13.

The volume-clock statistics are stored one row per bucket close. That makes `svi_metrics` the obvious
place to ask how fast a product's tape runs, and the obvious calculation, `bucket_volume` divided by
the median seconds a bucket took, gives an answer that is wrong in a way nothing in the output
reveals.

**The sample is bucket-weighted.** A fast hour closes many buckets and contributes many rows; a slow
hour closes few and contributes few. So the median row is drawn disproportionately from fast
conditions, and any between-product or between-session ratio built on it is compressed toward one.

Measured both ways on the same 30 days, ES against NQ in the New York morning:

| Method | one row is | ES / NQ |
|---|---|---|
| `bucket_volume` / median bucket duration | a bucket close | **1.48x** |
| volume summed in fixed 15 minute clock windows | a quarter hour | **2.12x** |

The second is the answer to the question "which tape runs faster", because that question is about
clock time. The first answers "per bucket close", which is a different question and one nobody was
asking. The gap is not small: 1.48 and 2.12 support different conclusions about whether the two
products' bucket sizes are proportionate to their speed.

**The general rule, and the tell.** Before reporting any rate or ratio, say what one row of the
sample is. If a row is an event the system emitted, the statistic is weighted by the frequency of
that event. The tell is that the denominator is a duration the system chose rather than one imposed
from outside: bucket duration, time between alerts, time between regime changes. Impose the window
before computing the rate.

This is the same family as [3.5](#35-scoring-a-mechanism-against-its-own-output), which is about
scoring a mechanism on rows the mechanism selected, and as 3.4, which is about rows that are not
independent. All three are cases of the sampling frame being inherited from the system under study
rather than chosen.

---

## 3.9 A threshold whose cost curve is flat across a 10x range was not chosen by the data

**Manual:** neither directly; this is study design. **Evidence:** *measured*, as a worked example.
**Date:** 2026-08-14.

A detector that fires on a condition lasting longer than some dwell time needs that dwell time set from
the null distribution: how long the condition lasts when nothing is wrong. The obvious way to validate a
candidate is to count how often it would have fired falsely, and a count of zero reads as confirmation.

It usually is not. Sweeping candidate thresholds against 300 seconds of the null on two products:

| threshold | false fires, ES | false fires, GC |
|---:|---:|---:|
| 25 ms | 2 | 4 |
| 50 ms | 1 | 3 |
| 100 ms | 0 | 1 |
| 200 ms | 0 | 1 |
| 500 ms | 0 | 1 |
| 750 ms | 0 | 1 |
| 1000 ms | 0 | 1 |

The candidate under test was 750 ms and it survives. So does 100 ms, identically, on both products. **The
cost curve is flat across a 10x range**, because above 100 ms the only surviving false fire is a single
tail episode that clears every threshold in the table. A validation that only asks "does my candidate
pass" gets a yes and stops; the sweep shows the yes was never about the candidate.

**Why it matters rather than being a curiosity.** The threshold also sets detection latency for the real
condition, and that cost is monotonic in the threshold while the false-fire cost is flat. So across the
flat range the tighter value is strictly better and the sweep is what reveals it. Reporting only that the
chosen value passed would have hidden a free 7x improvement in detection time.

**The general rule.** Sweep the parameter and report the whole curve, not the chosen point. If the metric
does not change across a wide range of candidates, the data has not selected a value; something else did,
and that something should be named. The tell is a validation table with one row in it.

## 3.10 The three products' options do not keep the same hours, and the index one goes dark for two thirds of the day

**Manual:** both. **Evidence:** *measured*, with a *mechanism* for the cause. **Source:** production
Timescale, `public.hedging_pressure`, 30 days to 2026-08-14, per instrument, gaps between consecutive
rows and the same gaps re-weighted by the time they occupy. **Date:** 2026-08-14.

Anything derived from an options chain inherits the hours of that chain, and those hours are not the
same across the three products. Gold's options and the S&P index options both trade close to around
the clock on the weekday session. The Nasdaq index options do not; they trade the regular session
only. That is a listing convention of the contract, not a property of the platform, and it is the
single biggest determinant of how old a gamma or wall reading can be.

Measured as the gap between one stored options-derived reading and the next:

| product | median gap | p95 gap |
| --- | ---: | ---: |
| ES | about 30 min | 77.1 min |
| gold | about 30 min | 82.8 min |
| NQ | about 30 min | **1061.3 min (17.7 h)** |

The medians agree because the refresh cadence is the same; the p95 is where the hours show. NQ's
17.7-hour tail is the overnight hole, and it is not an outage.

Re-weighted by the time it occupies, which is the form a trader should read, the question becomes: if
you look at the screen at a uniformly random moment, how likely is the newest options-derived reading
to be more than an hour old? **ES 29.8%, gold 26.3%, NQ 60.4%.** For most of the day on NQ, the
gamma picture is a stale one.

**The practical reading.** A wall or gamma level on NQ outside the regular session is the last thing
the options market said before it closed, not a current statement, and it can be most of a day old.
It is still worth reading, because those levels do not move while the chain is shut; what it cannot
do is confirm or deny anything that has happened to the future overnight. On gold and ES the same
caution applies for about a quarter of the day, and there the cause is ordinary gaps rather than a
closed session.

**A trap for anyone designing a study.** Pooling an options-derived series across the whole day
weights NQ heavily toward repeated copies of one closing reading. Two consecutive stored rows on NQ
overnight are not two observations. Filter to the regular session, or weight by gap, before computing
anything on that series.

*Not measured and it matters:* whether the level itself is still informative when the chain reopens.
The gap is a fact about the data; whether a 17-hour-old wall still holds price on the following
session was not tested here.

⚠️ **The 29.8 / 26.3 / 60.4 figures answer "at a uniformly random moment", and they are the wrong
instrument for "at a restart".** Recorded here 2026-08-26, out of a docstring in
`ai/mech_dimensions.py`, because they had been re-quoted for the second question and they overstate
it badly. **Measured 2026-08-14 against the 29 real recoveries in `docker-autoheal.jsonl`**, the
payload a hydrate would restore is stale and still accepted on **6.9% of ES recoveries, 3.4% of
gold's and 48.3% of NQ's**. The proxy overstates ES by about 4x and gold by about 8x; NQ is the
product that survives the correction, and it survives it for the reason this whole entry gives, that
the RTH-only chain leaves a 17.7-hour p95 gap which still falls under a 24-hour acceptance cut. The
mechanism behind the divergence is that restarts are not uniformly distributed over the clock, so
weighting by occupied time answers a different question from counting real events. **Evidence:**
*measured*, both halves. **Do not re-quote the time-weighted figures as a recovery rate.**

## 3.11 The maintenance-break asymmetry did not reproduce on the trade record

**Manual:** risk (study design). **Evidence:** *measured*. **Source:** production Timescale,
`public.trades` and `public.minute_bars`, all three front months, 10 days to 2026-08-14. Break hour
21:00 to 22:00 UTC against a 19:00 to 20:00 UTC control, counted per writer. **Date:** 2026-08-14.

⚠️ **This disagrees with half of 3.2 and the disagreement is recorded rather than resolved.** 3.2
says the break hour is silent on the live feed and populated in the exchange's historical record.
The live half reproduces exactly. The historical half did not, on these ten days.

| Table | Writer | Break hour | Control hour |
|---|---|---|---|
| `trades` | live | 0 on all three products | 351,472 / 12,778 / 151,754 |
| `trades` | history-side backfill | 0 on all three products | 0 |
| `minute_bars` | history | 2 to 3 bars per product | 119 to 198 |
| `minute_bars` | live | 5 to 6 bars per product | 281 to 360 |

**The trade record carries nothing at all in the break, from either writer.** In the bar record the
break is near-empty rather than populated, and near-empty by roughly the same amount on both
writers, which reads as edge-of-window bleed rather than a settlement hour. The single stray trade
in the sweep was a far-dated gold contract that no product trades.

**How to hold the two entries together.** 3.2 was measured on a different window and is not
overturned there; a settlement crossing that appears in some months and not others would satisfy
both. What is settled is narrower and more useful: **on a recent window, an analysis that consumes
the trade record cannot pick up a break-hour print at all**, so the "history contains an hour live
does not" hazard, which is real for bar-level and chart-level work, does not reach a study built on
trades. Confirm which record your study reads before deciding whether 3.2 applies to it.

This also sharpens 3.2's own 2026-08-13 qualification. The writer column separates writers, not
provenance, so the cleanest test of the hazard is not to filter on it but to count the break hour
against a control hour and see whether the two writers disagree. Here they did not.

## 3.12 A percentile taken on one week of tape moves about six percent on the next

**Manual:** risk (study design). **Evidence:** *measured*. **Source:** GCZ6 trades replayed through
the bucket rule over three windows, two of them disjoint (2026-08-03 to 08-09 and 08-09 to 08-15)
and one overlapping both. **Date:** 2026-08-14.

The 95th percentile of the absolute short-pressure reading, at a fixed bucket size, came out at
0.1136, 0.1244 and 0.1272 across the three windows, a spread of about 12 percent between the
extremes. All three sat below a figure of 0.1316 measured on an earlier window by an earlier
session. The tape was quieter in this fortnight; nothing was wrong with either measurement.

🔑 **The lesson is about what to carry forward, not about which number is right.** A ratio between
two settings measured on the same window was stable to about one percent across all three windows,
while the absolute level of either setting moved by twelve. So when a measured constant has to be
adjusted for a changed setting, deriving the new value from the ratio preserves the original
window's authority, and re-deriving it from a fresh absolute percentile silently replaces that
window with whatever fortnight happened to be available.

**A practical rule.** A threshold quoted as a percentile is only as stable as the window it was
taken on. Six or seven days of one contract is not enough to pin one to three decimal places, and
quoting it to three implies a precision the sample does not carry. Record the window alongside the
number, and treat a later re-measurement that differs by under about ten percent as agreement rather
than as a correction.

❓ **Not measured and it matters:** how much of the twelve percent is genuine market variation and
how much is the small sample. Separating those needs many more non-overlapping windows than the
twelve days of tape this contract has.

*2.16 is the worked consequence.* It takes the same 0.1316 and shows what happens when a percentile
that moves this much is frozen into a single threshold and applied to three products at once.

## 3.13 The newest stored trade is not the newest trade, and the gap swings by a factor of ten

**Manual:** risk (study design). **Evidence:** *measured*. **Source:** six readings five seconds
apart at 11:39 to 11:40 UTC, all three front months trading (113, 64 and 71 prints in the preceding
minute), comparing the newest stored trade timestamp against wall clock. **Date:** 2026-08-14.

The age of the newest stored trade rose to between 8 and 14 seconds, dropped back to about 1 second,
and repeated. Floor 0.62 s, peak 14.04 s, across a window in which no product was quiet.

🔑 **The two index products and gold moved in lockstep**, 8.74 against 8.59 seconds, then 14.04
against 13.89, then 1.35 against 1.16. Separate instruments printing one to two times a second do
not independently arrive at the same staleness at the same instant three times running. The pattern
is a shared write path flushing in batches, not the market going quiet.

**What this means for a study.** A query for "the latest price" or "the current state of the tape"
can be up to about fourteen seconds behind, and the row it returns carries nothing that says so.
Anything that joins a stored trade to a wall-clock event, or that compares two sources one of which
is live, inherits that swing. The safe habit is to treat the newest one or two rows as provisional
and to anchor a study on the row's own timestamp rather than on when the query ran.

⚠️ **This is a fact about the stored record, not about the feed.** A reading taken from the live
message stream does not pass through this path and is not delayed by it. Do not read the fourteen
seconds as latency the market is showing anyone.

✅ **Measured inside the cash session on 2026-08-14, and the answer is neither branch.** Seventeen
readings over 621 seconds on a freshly restarted stack, 13:53Z to 14:04Z. There is no swing to
narrow or widen, because inside RTH the gap stops oscillating: it grew from 5.6 s to 299.2 s without
a single fall back. The newest stored trade advanced 326 seconds of market time per 621 seconds of
wall clock, **52.5 %**, so the store falls behind at about half of real time for as long as
cash-session volume lasts. Between two samples 84 seconds apart the frontier moved three seconds.

⚠️ **So the safe habit stated above is too weak inside RTH.** Out of hours, treating the newest one
or two rows as provisional is enough. In the cash session the whole tail is provisional and the
depth of it depends on how long the process has been up: minutes, not seconds, and growing. A study
that windows on "the last N minutes of stored trades" during RTH is reading a window that mostly has
not been written yet. Anchor on the row's own timestamp, and check the newest row's age before
trusting any recency-bounded query.

The two candidate mechanisms in the original question were both wrong because both assumed the
batch keeps up and only the interval is in question. It does not keep up. See 3.14 for what that
costs, which is not staleness.

## 3.14 The trade record has permanent holes, and the bar record does not, so the two disagree by design

**Manual:** risk (study design). **Evidence:** *measured*. **Source:** RTH minute coverage of `ESU6`
in `public.trades` over nine days against `public.minute_bars` for the same minutes, plus
`public.data_coverage` and the recorder's own loss ledger. **Date:** 2026-08-14.

RTH is 390 minutes. Minutes of ES present in the stored trade record:

| day | 08-05 | 08-06 | 08-07 | 08-10 | 08-11 | 08-12 | 08-13 |
|---|---:|---:|---:|---:|---:|---:|---:|
| minutes present | 131 | 168 | 219 | 198 | 120 | 371 | 342 |

🔑 **The bars are complete over the same minutes**, and the reason is the whole entry. Where the live
writer covered only 72 minutes on 08-11, a history replay backfilled 319 more and the day reached
391. Raw trades get no such repair: 99.4 % of the table is `source='live'`, and the one other source
covers a single window on 08-11. **So a gap in the bars heals overnight and the same gap in the tape
is permanent.**

⚠️ **The two figures in that sentence expired, re-measured 2026-08-24, and 3.24 carries the
replacement.** The live share is **94.94%** and the other source, `backfill_vp`, spans **32 session
days** rather than one window. It is also about a hundred times denser in the far tail than live tape,
so it is safe to ignore for the coverage question this entry is about and never safe to ignore for a
question about print size.

**Why the gaps exist**, which connects this to 3.13. The recorder holds rows in memory and only a
flush writes them, so whatever the lag in 3.13 is holding dies if the process stops uncleanly. On
2026-08-14 the lag read 337.7 s at 13:40:50Z, the engine wedged at about 13:41Z, and the coverage
record ends at 13:35:30Z on a process that was alive and receiving ticks until the wedge. Minutes
13:36 to 13:45 hold no rows. The lag was an accurate forecast of the loss.

⚠️ **Do not read a hole as quiet tape**, which is 3.7 restated with a second cause. 3.7 covers a hole
that is a feed outage; this is a hole where the feed was fine and the bars prove it, because the same
minutes are present and complete on the bar side. If a study finds a trade-side gap, checking
`public.data_coverage` for that interval separates the two in one query.

⚠️ **A clean loss ledger is not evidence of a clean tape.** `booksmart_data.ingest_loss_events`
records flush failures and queue overflow, and both need the process alive to record anything. The
mode that loses the most data writes nothing at all, and its `trade` totals over these nine days run
between 5 and 364 rows a day, which is three to four orders of magnitude below what the coverage
table says is missing.

**What this means for a study.** Never compute a rate, a total or a participation share per unit of
time from `public.trades` without first counting how many minutes of the window are actually present.
A per-minute average over a day with 120 covered minutes is an average over a third of the session,
weighted toward whichever thirds survived, and nothing in the returned rows says so. Prefer
`minute_bars` for anything that needs complete time coverage, and reserve the trade record for
questions that genuinely need per-print detail, taken over a window whose coverage has been checked.

✅ **The surviving minutes are a biased sample, not merely a thin one, and the size of the bias
depends on what you are asking.** Measured the same day by joining every RTH bar to whether that
minute exists in the trade record. Prediction stated first: if processes die under load, the lost
minutes are the busier ones.

| | minutes | mean volume | mean prints | median volume |
|---|---:|---:|---:|---:|
| covered | 1,557 | 2,014 | 1,523 | 1,523 |
| **uncovered** | 1,175 | **2,441** | **1,833** | **1,817** |

**The prediction holds: the minutes that get lost carry 21 % more volume and 20 % more prints.** The
trade record is truncated toward the calm side, so any mean, total or participation share taken from
it reads calmer than the session was.

🔑 **But the percentiles are nearly unharmed, and that distinction is the practical one.** Against
the true distribution from the bars, calibrating from covered minutes only gives:

| | p90 | p99 | max |
|---|---:|---:|---:|
| true (all minutes) | 3,822 | 7,609 | 72,332 |
| covered only | 3,666 | 7,362 | 53,633 |
| error | **-4.1 %** | **-3.2 %** | **-25.9 %** |

So percentile calibration in the p90 to p99 band survives this table to within about four percent,
which is inside most of the margins such work is quoted at. **The extreme does not survive it**: the
single busiest minute of the nine days is absent, and the covered maximum understates the real one by
a quarter. Anything anchored above p99, and the existing gold anchors at p99.75 are exactly that,
should be taken from `minute_bars` rather than from the trade record.

⚠️ **The two comparisons above answer different questions and the numbers are not in conflict.** The
first table sets two disjoint groups against each other; the second sets a subset against the whole,
which is the right shape for "how wrong will my calibration be", and a subset always differs from its
own superset by less.

🔴 **Added 2026-08-14: a second measurement of this bias disagrees with the 21%, and by a lot.** 3.16
measures the same idea over a nearly identical window and finds dark minutes carrying **1.27 to 2.32
times** the volume of captured ones. The leading candidate explanation is the clock: 3.16 pools all
twenty-four hours where this entry is regular session only, so a pooled figure scores outages landing
in the busy part of the day against an average that includes the overnight. If that is the whole
story, the within-session bias is the smaller number here and most of 3.16's factor is the clock.
**It is not tested, and the control is one query: split 3.16's table by session.** Both entries stand
until someone runs it.

## 3.15 A coverage gap tells you which failure it was by its length

**Manual:** risk (study design). **Evidence:** *measured*, three instruments over five days. **Date:**
2026-07-26.

**Source:** `docs/work-inventory.md` D43.

**457 of 1,997 expected slots were missing, 22.88%.** Run length separates two failures that look
identical in a count:

- **Runs of one or two slots come to 30 slots, 1.50% of the total.** Those are the only ones a slow
  cycle can explain, because the maximum observed latency across 6,688 rows is 1,560 seconds, which is
  2.6 slots.
- **Everything else is runs of 4 to 106 slots**, simultaneous across all three products, with every
  minute bar in the window written by the history side and backfilled. That is whole-process downtime.

So a gap census that reports one number is reporting two mechanisms added together, **and the smaller
one is what most instrumentation is built to see.**

*Complements 3.7.* 3.7 separates genuine quiet from a recording failure by **coincidence across
products**. This separates two kinds of recording failure by **run length**. Together they classify a
gap three ways.

## 3.16 The volume the tape misses is the busy volume, and how much bias that is depends on whether the clock is held fixed

**Manual:** risk (study design). **Evidence:** *measured*, seven days to 2026-08-12, all three
products, full outer join of ticked minutes against bar minutes. **Date:** 2026-08-06.

**Source:** `docs/tape-svi-sprint-2026-08-06.md:29-33` and `:66-78`.

| product | ticked min | dark min | vol per ticked min | vol per dark min | dark / ticked |
|---|---:|---:|---:|---:|---:|
| S&P | 4,075 | 1,521 | 428 | 994 | **2.32** |
| Nasdaq | 3,522 | 1,674 | 245 | 487 | **1.99** |
| gold | 3,541 | 1,513 | 91 | 116 | **1.27** |

The stored tick tape holds **40.8% of S&P volume, 57.5% of gold's and 44.1% of the Nasdaq's** over the
week, split into whole dark minutes (34.8% to 46.6% of volume) and partial loss inside minutes that
were captured (7.7% to 12.6%). **The missing minutes are the busy ones**, so every percentile or floor
derived from observed tick minutes understates the upper tail.

🔴 **This disagrees with 3.14, and the disagreement is the point of the entry.** 3.14 measures the same
idea on the S&P over a nearly identical nine-day window and finds uncovered minutes carrying **21%
more volume, not 132% more**. The leading candidate explanation is the clock: this table pools all
twenty-four hours where 3.14 is regular session only. If that is the whole story, the within-session
bias is 3.14's smaller number and most of the 2.32 here is the clock. **Not tested. The control is one
query, splitting this table by session.** Both entries stand until someone runs it.

*Extends 3.14* to all three products and to a whole-minute against partial-minute decomposition, which
3.14 does not carry.

## 3.17 The depth feed loses messages where the trade feed does not, by two orders of magnitude

**Manual:** risk (study design). **Evidence:** *measured*, one window of 3 hours 53 minutes. **Date:**
2026-08-06.

**Source:** `docs/tape-svi-sprint-2026-08-06.md:94-95`.

Queue-overflow drops in one window: **depth 50,625, order-by-order 39,194, best bid and offer 18,020,
against trades 742.** The depth stream lost about **68 times** what the trade stream lost.

The mechanism is simply arrival rate. The book generates far more messages than the tape does, which
1.8 measures directly at 15 to 55 depth edits a second by product.

**The consequence for study design is that the two records are not equally trustworthy.** A trade-side
conclusion and a book-side conclusion drawn from the same window carry very different amounts of
missing data, and **the book side has no equivalent of the bar record to repair it.** 3.14 establishes
that the trade record's holes are permanent; this says the book record's holes are far larger and have
no second source at all.

## 3.18 A measurement taken at the quietest hour does not refute an incident filed at the busiest, and on the S&P that is a factor of twenty-two

**Manual:** risk (study design). **Evidence:** *measured*, one day, trade row counts by UTC hour.
**Date:** 2026-08-06.

**Source:** `docs/tape-svi-sprint-2026-08-06.md:658` and `:720`.

The S&P carries **12,314 trades in the 05Z hour against 271,675 at 14Z**, a factor of **22**. The
Nasdaq's swing is 11 to one and **gold's is only 2.2 to one**. Gold is much the flattest of the three
across the clock, which fits its volume concentrating around the pit open rather than the New York
equity morning (2.28).

**The methodological rule generalises, and the ledger states it nowhere else.** A defect that
reproduces at 05:23Z and is checked at 19:09Z has been checked against an hour twenty-two times more
favourable, and a "does not reproduce" from that check is not a refutation. The same holds for any
threshold, rate or alert count validated at a single time of day.

*2.11 carries a wider hourly measurement* on volume rather than print count: the S&P at 418 contracts
at 19:00 ET against 16,648 at 10:00, about 40x, and gold about 6.6x. This one adds the Nasdaq, which
that study's quoted figures do not include.

## 3.19 A per-window peak needs tens of windows before its fraction stabilises

**Manual:** risk (study design). **Evidence:** *measured*. **Date:** 2026-07-29.

**Source:** `docs/work-inventory.md` D156.

Measuring how often a per-minute **peak** clears a fixed threshold, the answer moved like this:

- at **3 windows**, "the threshold is about three times too high"
- at **13 windows**, the opposite direction: "the S&P is four times more permissive than the Nasdaq",
  from 36.4% against 7.7%
- at **35 windows**, 20.6% and 25.0%, and the difference had gone

**Both early readings were the same error, and both were confident.** A per-window maximum is a
high-variance statistic: a handful of windows will produce a decisive wrong answer in whichever
direction the sample happened to fall, and **the sign of the error is not predictable**. Even at
thirty-five windows the row calls the result a confirmation rather than a calibration.

*Same family as 3.6*, "A large margin from a small sample is what chance looks like". This is a worked
instance with the sample sizes attached, and it adds that the error can **reverse direction** as the
sample grows.

## 3.20 The buy and sell split of a minute bar is complete, so a bar-derived delta is measured rather than inferred

**Manual:** risk (study design). **Evidence:** *measured*, 48 hours across three front months.
**Date:** 2026-07-27.

**Source:** `docs/work-inventory.md` D84.

The buy and sell volume columns of the minute-bar record were **100% populated: 666, 664 and 666 rows,
zero nulls, and zero rows carrying volume with a zero split.** So a signed volume figure seeded from
bars is a real measurement rather than a fallback. That is not obvious, and it was worth checking
before trusting it.

**The reconciliation rule from the same row is the more transferable part, and it is that extremes and
sums do not merge the same way.** A high or a low merges by widening, which is order-free and
idempotent, so re-reading the same window twice costs nothing. **A delta is a sum**, and a bar carries
a complete minute, so adding a bar's delta to a minute a live stream already summed **double-counts
that whole minute**. A bar may only fill a minute nothing else covered.

*Sits beside 3.14 and 3.16*, which measure what the trade record misses. This is the same asymmetry
seen from the merge side, and it is what lets the bar record repair the tape without corrupting it.

*Read with 3.24*, which measures which of the two columns is the buying side. This entry establishes
that the split can be trusted; it never says which half is which, and the natural reading of the
column names is the wrong one.

*Read with 3.26*, which measures the same question one level down, on the tick record rather than the
bar record, and finds it answered differently by product: gold's tick tape carries no aggressor on
about one print in twenty, so gold's tick delta is part inference where its bar delta is not.

## 3.21 An individual option prints every few minutes at best, and the options tape repeats itself

**Manual:** trader. **Evidence:** *measured*, with a *mechanism* for the cause. **Date:** 2026-07-29
(D143) and 2026-07-30 (D145).

**Source:** `docs/work-inventory.md` D143 and D145.

The options feed republishes a symbol's most recent print as a snapshot on every re-subscription, so a
print collects one extra copy for each re-subscription that lands while it is still the newest thing
that symbol has done. **That turns the copy count into a measurement of how thin the option is.**
Median seconds to that symbol's next print, by copy count:

| copies | median wait to the next print |
|---|---:|
| 1 | 361 s |
| 2 to 3 | 782 s |
| 4 to 6 | 1,085 s |
| 7 or more | **23,893 s**, about six and a half hours |

Mean copies peak at **04:00 UTC and 20:00 to 21:00 UTC**, which is the thinnest options tape of the
day.

Two more numbers a study designer needs: a print stays the newest for a **median 279 seconds with a
p95 of 4,826 seconds**, and the busiest options hour in the week of 2026-07-22 carried **23,591
prints, all on the S&P**.

⚠️ **One fact about the exchange rather than about the platform:** two genuinely distinct fills of the
same option in the same microsecond happen routinely, so an identity built from symbol plus exchange
timestamp **collides on real trades**.

*Complements 3.10*, which covers options **hours**. This covers per-symbol print **cadence** inside
those hours, and the two together say how old a chain-derived number can be.

## 3.22 Most strikes in an options chain never trade, and the feed reports them anyway

**Manual:** trader. **Evidence:** *measured*, one window of 3 hours 53 minutes, cross-checked against
an earlier 1,392-interval sample. **Date:** 2026-08-06.

**Source:** `docs/tape-svi-sprint-2026-08-06.md:86-89`.

In just under four hours the options path emitted **32,119 snapshots carrying a price of zero and a
size of zero**, against 191,726 real trade messages on the futures side. Those are strikes that exist
in the chain and did not trade.

**A zero in a chain means "no interest here", not "missing data",** and a study that counts chain rows
is counting listings rather than activity.

⚠️ The counter carries no instrument attribution, so assigning these rows to the gold chain rests on
the earlier measurement rather than on this window.

*Touches 3.10 and 3.21.* Nothing else here says how much of a chain is inert at any moment.

## 3.23 A stored volume profile is not a session, because a restart truncates it silently

**Manual:** risk (study design). **Evidence:** *mechanism*, with *measured* coverage figures. **Date:**
2026-07-23 for the counts, 2026-08-09 for the mechanism.

**Source:** `docs/vp-dp-sprint-plan.md:641`, with the counts at `docs/work-inventory.md:1434-1459`.

A stored volume profile is built only from ticks that arrived while the process was running, is
cleared at the session boundary, and **has no path to rebuild itself from history**. Any restart
therefore removes part of the session from the profile, and **the stored row carries no field saying
which part, or how much.**

The measured coverage shows this is not a rare edge. On the sampled day: **gold 41 buckets at 100.0%
session coverage, the S&P 13 at 37.6%, the Nasdaq 24 at 46.6%.** Two of the three covered under half
their session.

**So anyone reading a point of control or a value area off a stored profile has to check coverage
first.** A profile at 37.6% coverage is a profile of whichever 37.6% survived, and it looks exactly
like a complete one.

*The same shape as 3.14 and 3.16, by a different mechanism.* Those holes come from flush loss; this
comes from a session-scoped accumulator with no backfill path. It is also why the S&P and Nasdaq
bucket counts in 7.2 cannot be trusted.

**Correction, 2026-10-05: a restart no longer truncates the profile, and the loss comes by two
other routes.** *Measured*, over the 10 sessions that end 2026-10-02, on all three products. A
process start now replays the stored trade tape from the session's open into the profile, so a
restart repairs a short profile and does not cause one; the four worst sessions in the window had no
start at all. A stored profile can still be short of its session. Either the feed's event queue
fills and drops trades before they reach the profile, or the feed arrives late and the row is stored
at the session boundary before the last trades have come. Over those 10 sessions the profile was
short by 1,038,095 contracts on the Nasdaq, 775,325 on the S&P, and 33,085 on gold.

**The check above still stands, and it now has a number:** the stored row's total volume over the
summed volume of the session's minute bars, read as complete at 0.99 or more. On those 10 sessions
that keeps 5 for the S&P, 7 for gold, and 2 for the Nasdaq. *Mechanism:* the live profile is the same
histogram as the stored row, so anyone who read a live point of control or value area in those
sessions read a short profile too. **Source:** `tasks/vp-snapshot-volume-shortfall-2026-10-05.md`.

## 3.24 The bid and ask volume columns of a minute bar are named the opposite way round from how they behave, so a bar delta computed the obvious way has the sign backwards

**Manual:** both. **Evidence:** *measured*, 18,104 gold bars across two independent feeds, plus a
930-bar directional test. **Date:** 2026-08-20.

**Source:** the minute-bar record for the December gold contract, 2026-07-01 onward. Correlation of
(ask volume minus bid volume) against the bar's own close-minus-open, computed separately for the two
writers that fill the table: **-0.492 on 6,057 replayed bars and -0.503 on 12,047 live bars.**

The name of each column says which side of the spread the volume traded at. Read that way, volume
traded **at the bid** is a seller hitting a resting buyer, so a bar full of bid volume should be a bar
that falls. **It is the other way round.** Restricted to bars that moved at least three dollars, so
that the mechanical link between aggression and price cannot be swamped by noise: **84.6% of the 492
rising bars carried more bid volume than ask volume, against 9.6% of the 438 falling bars.** The
separation is total and it points the wrong way for the names.

**So the buying side is the column called bid volume, and a delta has to be computed as bid minus
ask.** The obvious formula, ask minus bid, returns the correct magnitude with the sign inverted, which
is the worst kind of error to carry into a study: it reads as a real signal, it survives every
sanity check on size, and it turns every conclusion about which side was aggressive into its
opposite.

**The naming is the data vendor's, not ours.** Both columns are carried through from the feed
untouched, and the two writers that fill the table agree with each other to within one point of
correlation, so this is one consistent convention rather than a fault at one end. Whether the vendor
documents it this way was not established, and it does not change how the numbers have to be read.

*Read with 3.20*, which establishes that the split is complete and can be trusted. Completeness and
polarity are separate questions and 3.20 only answers the first.

## 3.25 A minute bar is labelled with the time it CLOSED, so the bar named 12:33 holds the trades that happened between 12:32 and 12:33

**Manual:** both. **Evidence:** *measured*, 226 dense minutes rebuilt from the raw trade record, plus
961 large prints checked by price containment. **Date:** 2026-08-20.

**Source:** gold, 2026-08-18 18:00Z to 2026-08-19 01:00Z. Every minute carrying at least thirty
trades was rebuilt independently from the tick record and compared with the stored bar carrying the
same label and with the bar carrying the label one minute later.

| the rebuilt minute matches | share |
|---|---|
| the bar with the SAME label | **0.4%** |
| the bar labelled ONE MINUTE LATER | **100.0%** |

Average volume difference against the same-label bar is **-8.7 contracts**; against the next label it
is **0.0, exactly**. The independent check on large prints agrees and is just as clean: a print's
price falls inside the same-label bar's high-low range **40.2%** of the time and inside the next
label's range **100.0%** of the time, over 961 prints.

**So the label is the close.** The bar named 12:33 covers clock time 12:32:00 to 12:33:00. The
obvious reading, that a bar is named for the minute it began, is wrong here and it is wrong by
exactly one bar.

**One thing that argues the other way and should not be trusted.** The row's creation time sits
about sixty seconds after its label, which is the pattern a start-labelled bar written on completion
would produce. It is a delivery lag on a close-labelled bar instead. **The tick comparison settles
it and the creation time does not**, because the first is a direct measurement of which trades are
in the bar and the second is an inference about when a writer ran. Where a timing convention is in
question, rebuild the bar from the ticks; do not reason from write times.

**Two errors this has already caused, both on 2026-08-20.** A study of large prints entered on the
bar the print's timestamp truncates to, which is the bar ending one minute *before* the print, and
manufactured a six-fold overstatement out of one bar of look-ahead; that is 2.32. And the chart draws
a point marker on the last bar whose label is at or before the marker's timestamp, which places every
one of them one bar to the left of the bar that actually contains it. **Anything that maps a
timestamp onto a bar has to add a minute first**, and the failure is silent in both directions: the
study looked significant and the chart looks plausible.

⚠️ **2026-09-11: this entry is true of the table as it stood when it was measured, and it is WRONG
for `public.minute_bars` today.** Migration 0037, deployed on 2026-08-20 (D303, D306), rebuilt
every row one minute earlier onto the opening edge, and the old rows are kept in
`public.minute_bars_pre0037` (374,286 rows, last written 2026-08-20 12:25:00Z). Re-measured on this
entry's own window, gold over 2026-08-18 18:00Z to 2026-08-19 01:00Z, on minutes carrying at least
30 live trades: of 227 minutes, 226 match the bar with the same label in today's table and 3 match
the next one (a minute can match both). The archive still reads end-labelled: on GCQ6 on
2026-06-19 the bar labelled 12:53 holds the 12:52 minute's volume of 112, and so on through the bar
labelled 13:00, which holds 38. So **add a minute first only when reading `minute_bars_pre0037` or
an extract taken before the migration**; a query against today's table applies no shift. 2.32
stands as a record of what went wrong on the old table. See 8.51 and 3.28.

## 3.26 Gold's tape omits the aggressor on about one print in twenty and the CME index products never do, so gold's tick delta is part inference and theirs is not

**Manual:** both. **Evidence:** *measured*, 30 days of live tape across five contracts.
**Date:** 2026-08-20.

**Source:** `docs/work-inventory.md` D295.

Every trade the recorder writes carries two side fields: `aggressor_raw`, which is what the exchange
put on the wire, and `side`, which is what the system will use. When the wire value is absent the
system derives one with a tick rule, and `aggressor_raw` keeps the zero, so the share of the tape
that is derived rather than reported is directly countable. Over 30 days of `source='live'`:

| Contract | Live trades | No wire aggressor | Share derived |
|---|---|---|---|
| ESU6 | 8,150,402 | 10 | 0.000% |
| NQU6 | 5,124,395 | 13 | 0.000% |
| GCZ6 | 767,065 | 34,914 | **4.55%** |
| GCQ6 | 297,908 | 21,666 | **7.27%** |

**The split is by venue, not by activity.** The two CME index products report the aggressor on
essentially every print; COMEX gold leaves it off on roughly one print in twenty, and on the older
contract closer to one in fourteen. So anything computed from signed tick volume on gold is a
blend of measurement and inference, while the same figure on the S&P and the Nasdaq is measurement
throughout. That reaches cumulative delta, the signed-volume imbalance buckets, and the buy and sell
halves of the volume profile.

**The derived half is not biased in direction, which is the part worth knowing before deciding
whether to care.** On GCZ6 the derived prints are 49.47% buy by count and 49.29% by lots, against
49.65% and 49.57% for the reported ones. On GCQ6 the derived population runs 52.17% buy against
49.21%, a three-point gap on the smaller sample. The tick rule is not pushing gold's delta one way.

**They are, however, systematically smaller prints:** 1.04 lots on GCZ6 and 1.10 on GCQ6, against
1.15 and 1.18 for the reported ones. The prints the exchange leaves unlabelled are the small ones,
which is worth holding onto, because a statistic weighted by size sees less inference than a
statistic weighted by count.

*Not measured and it matters:* whether the derived side is **correct**. Everything above measures how
often the rule runs and whether its output is skewed, and neither answers whether it agrees with what
the exchange would have said. The tape carries no ground truth for the prints in question, by
definition, so settling it needs a second source for the same window.

*Read with 3.20*, which establishes that the buy and sell split of a minute bar is complete. The two
together say something useful about which record to prefer on gold: the bar split is reported, the
tick split is one part in twenty derived, so a bar-derived delta is the cleaner measurement on gold
in a way it is not on the index products, where both are reported.

## 3.24 The synthetic half of the trade record is a hundred times denser in the far tail, so an unfiltered large-print study measures the repair rather than the tape

**Manual:** risk (study design). **Evidence:** *measured*. **Date:** 2026-08-24.

**Source:** `public.trades`, whole table, grouped by `source`.

| source | rows | share | mean lots | largest row | >=10 per 1k | >=20 per 1k | session days | span |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `live` | 17,753,120 | 94.94% | 1.22 | 1,500 | 2.79 | 0.69 | 44 | 06-15 to 08-24 |
| `backfill_vp` | 946,235 | 5.06% | 9.53 | 4,330 | 148.64 | 68.18 | 32 | 06-12 to 08-21 |

**The share of the table is 5% and the share of the far tail is most of it**, because the synthetic
rows are aggregates rather than prints. Counting the two populations directly:

| gate | `live` | `backfill_vp` | synthetic share of all rows past the gate |
|---|---:|---:|---:|
| >=10 lots | 49,494 | 140,746 | 74.0% |
| >=20 lots | 12,197 | 64,535 | **84.1%** |
| >=50 lots | 1,849 | 31,958 | 94.5% |
| >=200 lots | 163 | 6,285 | 97.5% |

So a query for large gold prints that does not name a source is answered 84% by rows the market never
printed, and the largest single row in the table, at 4,330 lots, is almost three times the largest
thing the live tape has ever carried. The mechanism is that the repair spreads a minute bar's volume
across the price grid, so one row stands for a minute of trade at a price rather than for a fill.

⚠️ **This is not a defect and must not be "fixed" by filtering it at the writer.** Two production
readers include it deliberately and are right to. `backfill/orchestrator.py:735-743` asks only whether
any row covers a time range, so that a range already repaired is not repaired twice; counting
synthetic rows is the whole point of that query. `backfill/seeder.py:38` sets
`_TRADE_SOURCES = ("live", "backfill_vp")` and uses both to warm SVI and delta state, where continuity
matters more than provenance. The rows are honestly labelled and the table is not lying. What is
missing is the filter at the *reader*, every time.

🔑 **The rule, and the two halves point opposite ways.** Anything about print SIZE, which is every
large-trade, tail, percentile or size-distribution study and every surface that draws a print, filters
`source = 'live'`. Anything about COVERAGE or continuity, which is gap detection, warm-up and
"was this range recorded", does not, because there a repaired range genuinely is covered.

⚠️ **Correcting 3.14, which is the entry that will otherwise send a study the wrong way.** Its
measurement of 2026-08-14 reads that "99.4% of the table is `source='live'`, and the one other source
covers a single window on 08-11". Both halves have expired: the live share is **94.94%**, not 99.4%,
and the other source spans **32 session days across ten weeks**, not one window on one day. A study
that reads the old sentence and concludes the non-live source is small enough to ignore will pool
946,235 rows that are 99 times denser at the twenty-lot gate. The finding 3.14 exists to carry, that a
hole in the bars heals and the same hole in the tape does not, is unaffected.

## 3.27 A size threshold held fixed across products counts supply, not behaviour

**Manual:** risk (study design). **Evidence:** *measured*, 35.6 hours of live prints. **Date:**
2026-08-27.

**Source:** `public.trades` over `ts >= '2026-08-25 18:00Z'`, filtered to `source='live'` for the
reason the synthetic-tail entry gives, counted against the episode rows in 2.40. The threshold is a
single module-level constant of **20 contracts** in the loading detector, serving all three products.
⚠️ **That synthetic-tail entry is numbered 3.24 and so is the bid-and-ask-column entry above it.** The
duplicate is a known defect in this file's numbering, left alone because renumbering breaks every
citation; the one meant here is the later of the two.

The aggressive half of the loading detector only sees prints of 20 lots or more. Twenty is one number
for gold, the S&P and the Nasdaq, and the three tapes do not offer it in anything like the same
quantity:

| | live prints | of which 20 lots or more | share | aggressive-loading episodes |
|---|---|---|---|---|
| ESU6 | 836,079 | **804** | 0.096% | 165 |
| NQU6 | 477,911 | 151 | 0.032% | 48 |
| GCZ6 | 148,244 | **60** | 0.041% | 19 |

**The naive read of the last column is that the S&P loads 8.7 times as often as gold. The supply of
prints that could possibly start a campaign differs by 13.4 times, so the threshold more than accounts
for the gap.** Turned round, the conversion rate inverts the story: gold turns **19 of its 60**
qualifying prints into an episode, which is 32%, the Nasdaq **48 of 151**, also 32%, and the S&P only
**165 of 804**, which is 21%. Per print that could have started one, gold clusters into a campaign
slightly more readily than the S&P, not less.

**The trap generalises well past this constant.** Any threshold in absolute units, whether contracts,
ticks, dollars or messages, held fixed across instruments of different depth, turns a population count
into a statement about that instrument's size distribution. Pooling the three products' loading
episodes to fit one arming rule would let the S&P supply 71% of the rows and then apply the answer to
gold, which contributes 8%. 3.1 is the same failure across a contract roll, and 3.9 is its cousin one
level up, where a threshold nobody chose from the data leaves a flat cost curve behind it.

⚠️ **This is a recorded design choice, not a defect.** A locked decision put the single constant
there, and the shipped code applies it in the runner rather than in the detector so that a replay and
the live path cannot disagree about it. What the measurement changes is how the output may be pooled,
not whether the number is right.

## 3.28 In 2026, Juneteenth and the observed Independence Day were half days on Globex: the morning traded and everything halted at 13:00 ET

**Manual:** both, and risk for study design. **Evidence:** *measured* for gold on 2026-06-19, from
the tick record; *mechanism* for the S&P and the Nasdaq that day and for all three on 2026-07-03,
where only bars exist. **Date:** 2026-09-11.

**Source:** `public.trades` and `public.minute_bars` for ESU6, NQU6 and GCQ6, the contracts the tape
carried, on 2026-06-18, 06-19, 07-02 and 07-03. Both holidays fell on a Friday, and the Thursday
before each is the control. All times are ET.

The tick record for gold, with `source` shown because the table mixes writers:

```sql
select instrument, (ts at time zone 'America/New_York')::date as et_date,
  max((ts at time zone 'America/New_York')::time) filter (where (ts at time zone 'America/New_York')::time < '17:00') as last_trade_before_1700,
  count(*) filter (where (ts at time zone 'America/New_York')::time >= '12:55' and (ts at time zone 'America/New_York')::time < '13:00') as n_1255_1300,
  count(*) filter (where (ts at time zone 'America/New_York')::time >= '13:00' and (ts at time zone 'America/New_York')::time < '17:00') as n_1300_1700,
  count(*) filter (where source = 'live' and (ts at time zone 'America/New_York')::time >= '13:00' and (ts at time zone 'America/New_York')::time < '17:00') as n_1300_1700_live,
  string_agg(distinct source, ',') as sources
from public.trades
where (ts >= '2026-06-18 04:00Z' and ts < '2026-06-20 04:00Z') or (ts >= '2026-07-02 04:00Z' and ts < '2026-07-04 04:00Z')
group by 1, 2 order by 1, 2;
```

```
 instrument |  et_date   | last_trade_before_1700 | n_1255_1300 | n_1300_1700 | n_1300_1700_live |     sources
------------+------------+------------------------+-------------+-------------+------------------+------------------
 GCQ6       | 2026-06-18 | 16:59:59.703875        |         434 |       14148 |            14148 | backfill_vp,live
 GCQ6       | 2026-06-19 | 12:59:56.288105        |         289 |           0 |                0 | live
```

Gold printed 289 times in the five minutes before 13:00 on Juneteenth, the last at 12:59:56, and
then nothing for four hours. The Thursday before carried 14,148 live prints in the same afternoon
window. **The query returns no rows at all for the S&P or the Nasdaq, or for any product on 07-02
and 07-03.** That absence says nothing about whether they traded, because the tick table has
permanent holes.

The bar record, all three products and both holidays:

```sql
select instrument, (timestamp at time zone 'America/New_York')::date as et_date,
  count(*) filter (where (timestamp at time zone 'America/New_York')::time < '17:00') as day_rows,
  max((timestamp at time zone 'America/New_York')::time) filter (where (timestamp at time zone 'America/New_York')::time < '17:00') as last_bar_before_1700,
  count(*) filter (where (timestamp at time zone 'America/New_York')::time >= '13:00' and (timestamp at time zone 'America/New_York')::time < '17:00') as rows_1300_1700
from public.minute_bars
where timestamp >= '2026-06-18 04:00Z' and timestamp < '2026-07-04 04:00Z'
  and instrument in ('ESU6', 'NQU6', 'GCQ6')
  and (timestamp at time zone 'America/New_York')::date in ('2026-06-18', '2026-06-19', '2026-07-02', '2026-07-03')
group by 1, 2 order by 1, 2;
```

| | Thu 06-18 | **Fri 06-19** | Thu 07-02 | **Fri 07-03** |
|---|---|---|---|---|
| ESU6: bars before 17:00, last label, bars 13:00 to 16:59 | 1,020, 16:59, 240 | **780, 12:59, 0** | 1,020, 16:59, 240 | **780, 12:59, 0** |
| NQU6 | 1,020, 16:59, 240 | **780, 12:59, 0** | 1,020, 16:59, 240 | **779, 12:59, 0** |
| GCQ6 | 1,020, 16:59, 240 | **780, 12:59, 0** | 1,020, 16:59, 240 | **779, 12:59, 0** |

**On both holidays all three products carry the overnight and morning session and stop on the same
bar.** 1,020 bars is exactly 00:00 to 16:59, and 780 is exactly 00:00 to 12:59. The two 779s are
each one bar short somewhere before 12:59, which was not located.

**The labels are the opening edge, checked on these rows.** Bar volume equals the volume of live gold
trades in the same clock minute on all 14 bars, 16:54 to 16:59 on 06-18 and 12:52 to 12:59 on 06-19:
17, 21, 34, 94, 66, and 20 on the Thursday, then 112, 61, 42, 108, 58, 67, 71, and 38 on Juneteenth.

```sql
with t as (
  select date_trunc('minute', ts) as m, sum(volume) as v from public.trades
  where source = 'live' and instrument = 'GCQ6'
    and ((ts >= '2026-06-18 20:54Z' and ts < '2026-06-18 21:00Z') or (ts >= '2026-06-19 16:52Z' and ts < '2026-06-19 17:00Z'))
  group by 1)
select (b.timestamp at time zone 'America/New_York') as bar_et, b.volume as bar_vol, t.v as live_trade_vol, b.volume = t.v as equal, b.source
from public.minute_bars b left join t on t.m = b.timestamp
where b.instrument = 'GCQ6'
  and ((b.timestamp >= '2026-06-18 20:54Z' and b.timestamp < '2026-06-18 21:00Z') or (b.timestamp >= '2026-06-19 16:52Z' and b.timestamp < '2026-06-19 17:00Z'))
order by 1;
```

So the bar labelled 12:59 holds 12:59:00 to 13:00:00, and the halt is at 13:00. ⚠️ **Do not apply
3.25's rule of adding a minute here.** That rule describes `minute_bars` before migration 0037
re-based it on 2026-08-20; see the dated note on 3.25.

**What it means for a reader of the tape.** On these days Globex is neither shut nor normal. It opens
the evening before as usual, trades through the morning, and stops at 13:00, four hours before the
normal 17:00 close, while the stock market is closed all day. A study that drops the day as a holiday
throws away a real overnight and morning session. A study that keeps it as an ordinary day reads four
hours of halt as four hours of no interest, and any per-minute baseline pooled across it is wrong for
the afternoon either way. ⚠️ **The 13:00 time is what the tape shows. The exchange's holiday notice
was not read for this entry**, so the halt time on any other holiday, or in any other year, is not
established here.

**Our two calendars disagree, and the one that is wrong is the one the session logic reads.**
Measured against the shipped code on 2026-09-11. The NYSE cash calendar that the mech calendar facts
read (`core.market_holidays`) calls both days a full closure, which is right for the cash session and
the index options. The Globex table that `MarketHoursSpec.is_open` reads lists 07-03 and omits 06-19,
so for all three products it reports the market open at 14:00 on Juneteenth, during the halt, and
closed at 10:00 on 07-03, during the morning that traded. That table holds holidays as whole dates,
so a 13:00 halt has no representation, and neither date can be fixed by adding or removing a row. The
call to record this rather than fix it, and the gate that reopens it, are D562.

## 3.29 From the Sunday open of 2026-09-27, the top-of-book table keeps every price change and at most one size-only update a second, so any count of quote updates splits there

**Manual:** trader. **Evidence:** *measured* for the switch-over instant, *mechanism* for what the
rows mean after it. **Source:** the three product services were recreated from commit `e6e7f89c`
and started at 2026-09-27 05:38:17Z; the sampling interval read inside each running process at
05:41Z was 1000 ms on all three; the newest `public.bbo_quotes` row for each of `GCZ6`, `ESZ6` and
`NQZ6`, queried at 05:34:47Z, was the Friday close, 2026-09-25 21:00:00Z. The rule is D594, and its
plan is `tasks/plan-bbo-sampling-2026-09-22.md`. **Date:** 2026-09-27.

**What changed.** Up to the Friday close of 2026-09-25, `public.bbo_quotes` held a row for every
top-of-book update the feed delivered, less the same-timestamp collapse that 1.25 describes. From
the Globex open on Sunday 2026-09-27 at 22:00Z, it holds every update whose bid or ask price differs
from the previous update for that contract. Of the updates that change only a size, it keeps at most
one per contract per UTC second: the last update of that second, when that update changed only a
size. The market was shut from the switch-over to the open, so no session straddles the boundary
(*mechanism*; the first row after the Friday close should carry a timestamp at or after 22:00Z on
2026-09-27, and that query has not been run yet).

**What it means for a study.** Anything that counts rows, measures an update rate, or reads the size
at the touch between price changes has to split at this boundary. 1.25's price-change share and its
rates per second can't be re-measured on the rows after it: the share of price changes rises by
construction and the row rate falls. Replaying one window through the rule, 14:00Z to 14:10Z on
2026-09-22, cut the rows by 74.9% on the Nasdaq, 96.2% on the S&P and 66.6% on gold (*measured* on
that one window only, D594). The bid and ask price path is complete on both sides of the boundary,
because no price change is dropped. Undoing the switch is a configuration change with no code
change, so a second boundary is possible later; D594's row records it if that happens.

# 4. Open

Things named as insights but not yet written up here.

**This is not the end of the file.** Sections 5, 6 and 7 follow it. The number stays as it is because
other entries cite section 4 by number.

- **A backfill pass over earlier sessions.** The operator asked for past insights too. Partly done,
  and the boundary is worth stating because the first version of this line overstated it.
  - **Done:** the three most recent sessions' own task records, swept 2026-08-13. The five-state
    marker work, the flow-statistic selection pass, and the liquidity warm-up measurement. Those
    produced 1.1 to 1.5, 2.7, 2.8 and 3.4 to 3.6.
  - **Done:** the study-design carries from memory, 3.1 to 3.3.
  - **Ruled, 2026-08-13: `docs/trader-manual/findings/` is NOT copied into this file.** Its
    twenty-four studies are already durable, already carry their own method and limits sections, and
    already sit where a manual author looks. This ledger exists to catch measurements that would
    otherwise die with a context window, and those did not die. Duplicating them would create two
    records that drift apart, and the newer copy would be the lossy one. **Treat that directory as
    the second source and read both**; an entry here that touches a surface a study covers should
    cite the study by path, as 2.10 and 2.11 now do. The reverse also holds: those two entries were
    each corrected by a study on first contact, so the check is worth running in both directions.
  - **Done, 2026-08-14:** the decision log in `docs/work-inventory.md`, both sprint documents, the
    calibration record and the regime ladder. This was the whole of what the line above used to call
    "not started". Two background walks returned **51 candidates**, queued with sources and quotes at
    `docs/ledger-backfill-candidates-inventory-2026-08-14.md` and
    `docs/ledger-backfill-candidates-sprints-2026-08-14.md`. All 51 are now written, as **1.10 to
    1.15, 2.14 to 2.30, 3.15 to 3.23, and the whole of sections 5, 6 and 7**. Several candidates
    merged, so there are 46 headings for 51 candidates. Three of them did not simply append and
    carry ⚠️ or 🔴 disagreement notes in both directions: 1.15 on the book update rate, 3.16 against
    3.14 on how much volume the tape misses, and 6.4 against its own design percentiles.
  - **Still not walked, and this is the honest boundary of the backfill.** The two walks took the
    documents the line above named and nothing else. `docs/` holds about seventy more files, and
    these are named because their subject is a measurement, not because anyone has checked them:
    `regime-onset-es-nq-results.md` and `regime-onset-study-guide.md`, the three `uoa-*` documents,
    `conditioner-sweep-report.md`, `mech-m5-error-baseline.md`, `signal-lab-research-sprint.md`,
    `gc-roll-volume-crossover-plan-2026-07-23.md`, `calibration-guide.md`, `heatmap-feasibility.md`,
    `heatmap-architecture-decisions.md`, `value-area-trigger-spec.md`,
    `rithmic-gateway-incident-report-2026-07-27.md`, and the four probe reports dated 2026-08-14.
    Sections 7.1 and 7.3 reached two of those only through the sprint plan that quotes them, so at
    least that much is known to be reachable.
- **Outcome attribution for everything in section 1.** Every direction tag there is mechanism. There
  is no measurement of what price did afterwards, and there cannot be one until trade records exist
  to join against. Note that this is now a section 1 problem only: the flow side of it was closed on
  2026-08-13 by 2.10, which joins the flow regime to the live trade tape and finds nothing at 15 or
  30 minutes. The order-book readings in section 1 have no equivalent join available.
- **Which bucket target the products should be sized to. RULED 2026-08-13, and the ruling is the
  operator's, not this file's.** The standard is **about five minutes in the active session**. 2.11
  measures the coherent answers and prices each one; the choice needed the trade horizon a reader of
  the flow statistic is working on, which is an operator decision rather than a measurement, and it
  has now been made. By that standard ES (4.32 min) and NQ (3.43) already sit right and **gold (6.80)
  is the outlier**. How gold gets there is now measured rather than open: cutting its confirmation
  count was measured and refused (2.12), and **`bucket_volume` 400 lands the cash-session median at
  298 s against the 300 s standard** (2.13), which needs `regime_pressure_threshold` to move with it
  to 0.145 or the same size change makes gold's flow regime fire 2.2 times as often. See D234 in
  `docs/work-inventory.md`.
  ✅ **APPLIED 2026-08-15, both halves, and the blocker with them.** `bucket_volume` is 400 and
  `regime_pressure_threshold` 0.145 in the dataclass defaults, in `gc-default.yaml` and in the golden
  fixture, and both are live in the GC container. The blocker this entry named was that the shared
  specialist prompt hardcodes 0.13 and would go on stating the old number; it now substitutes
  `{{svi_gate}}` per product, measured live at GC 0.145, ES 0.065, NQ 0.075. That last part fixed a
  second defect the entry did not know about: the same literal was telling ES and NQ a gate near
  twice the one their own trackers classify on.
  ⚠️ **What the size change did NOT move, which is the load-bearing part of applying it.** Ten tests
  went red and none of them was the ladder. Every gold scenario in `tests/test_svi.py` built its
  slugs as a literal 500 lots, so the tape was only faithful while one slug closed exactly one
  bucket; at 400 each slug re-partitioned across bucket boundaries and the anti-persistent tape lost
  CHOPPY outright. Sized from the config instead, **every seeded pin reproduces unchanged**: 62
  TRENDING_LONG in the tail, 11 alerts, 7 neutral changes, first ABSORBING at 31, 99 CHOPPY. Those
  were captured against a 500-lot gold in June and reproduce exactly on a 400-lot gold, which is the
  strongest available statement that the regime ladder itself did not move.
  ⚠️ **2.13 also shows the standard cannot be met at any single size**: gold's own cash session runs
  a ten-to-one spread of bucket durations by hour, so 400 centres the median and nothing more.

---

# 5. Price, distance and stops

## 5.1 Scaling a distance between products by tick size or by price gives the wrong answer, and only measured movement gives the right one

**Manual:** both. **Evidence:** *measured*, each product's own 120-day minute-bar distribution, taken
as the median across all 36 rungs of the movement ladder. **Date:** 2026-08-11.

**Source:** `docs/work-inventory.md` D168.

Multiplier against gold: **the S&P 1.000 in points and 0.400 in ticks; the Nasdaq 6.786 in points and
2.714 in ticks.** Prices at the time were about the S&P 7,366, the Nasdaq 27,414 and gold 4,049.

Two natural scalings both fail, and they fail in different ways:

- **By tick.** The S&P and the Nasdaq share a 0.25 tick, so a tick-denominated rule hands them
  **identical** distances for every point-denominated quantity, while their measured movement differs
  about sixfold.
- **By price.** The Nasdaq is 3.7 times the S&P in price and 6.8 times gold in movement, so the two
  ratios are not the same number and neither substitutes for the other.

So any distance a trader sets in points, a stop, a target, a proximity band, has to be scaled by
**measured movement**, and the only defensible source for that is each instrument's own recent
distribution. The coincidence worth knowing on its own is that **the S&P and gold move almost exactly
the same number of points**, which makes them look interchangeable in a way tick value does not.

## 5.2 Gold's distance grows as the square root of time out to about an hour, and slightly faster beyond it

**Manual:** both. **Evidence:** *measured*, GCQ6, 60 days ending 2026-07-10, 56,072 bars. **Date:**
2026-07-11.

**Source:** `scripts/gc_regime_cdf.json`.

Net displacement is the absolute difference between the close now and the close one window ago, with
the anchor bar required to exist exactly so that no window straddles a gap. The median across nine
horizons:

| window | 5m | 10m | 15m | 30m | 1h | 4h | 8h | 12h | 24h |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| median move, $ | 2.0 | 2.9 | 3.5 | 4.9 | 7.0 | 14.6 | 22.8 | 30.3 | 45.8 |

**From five minutes to one hour the median grows 3.5 times over twelve times the clock, against 3.46
for a pure random walk.** That is agreement to under 2%. Over the full span it grows 22.9 times over
288 times the clock against 17.0 for a random walk, an implied exponent of **0.55** rather than 0.50,
so gold's longer moves compound a little faster than chance. That is what a mild trend looks like.

**The shape of the distribution is constant over the same range and then compresses.** The ratio of
p99 to p50 across the nine horizons runs 6.75, 6.69, 6.80, 7.02, 7.34, 6.74, 5.59, 4.27, 3.81. So out
to four hours the tail sits a little under **seven times the median**, and only past eight hours does
it fall in.

⚠️ **The two longest rows cannot carry a p99.** The samples are rolling windows, so 42,591 of them at
24 h over 60 days is about **sixty independent observations**; the 24 h p99 is one or two episodes,
and the compression at 12 h and 24 h may be sampling rather than market. The 5 m to 1 h rows carry
1,440 to 17,280 independent windows and are safe. One contract, one 60-day window, and gold trended
through part of it.

*Extends 2.6*, which gives range only, at 15 and 30 minutes only, on all three products. This is gold
alone but covers nine horizons and adds displacement, which the ledger has nowhere else. It also
**reproduces 2.6's headline independently**: derived from this file the 15-to-30-minute range step is
11.9 / 8.5 = 1.40, against 2.6's measured 1.38 on a different source over a different window. *2.15
runs the same scaling test on gold's net delta* and finds it very slightly slower than chance, which
is the mirror of this entry.

## 5.3 Gold covers about two and a half dollars of ground for every dollar it keeps, at every horizon a trader would hold for

**Manual:** both. **Evidence:** *measured*, derived from two grids of one file. **Date:** 2026-07-11.

**Source:** `scripts/gc_regime_cdf.json`, the displacement and range grids of all nine windows.

Median range divided by median displacement, horizon by horizon: **2.50, 2.41, 2.43, 2.43, 2.43,
2.41, 2.35, 2.17, 2.25** at 5m, 10m, 15m, 30m, 1h, 4h, 8h, 12h and 24h. The ratio is essentially flat
at about **2.4 across three orders of magnitude in time**.

Read plainly: a five-minute window that ends two dollars higher has usually swung five. **A target set
from a range figure and a stop set from a displacement figure are not on the same scale**, and the
correction between them is roughly a factor of 2.4 rather than something that has to be re-measured at
each horizon.

*This is also the honest reading of 5.2.* Displacement and range scale together, so the mild
persistence 5.2 reports is not an artefact of having measured the wrong one.

## 5.4 One contract is a different amount of money on each product, and the spread is about 50%

**Manual:** risk. **Evidence:** *measured*, from the tape's own prices. **Date:** 2026-07-30.

**Source:** `docs/work-inventory.md:331`, the D162 working.

At prices of the S&P 7,372 at $50 a point, gold 4,049 at $100 and the Nasdaq 27,481 at $20, one
contract carries about **$369k of notional on the S&P, $405k on gold and $550k on the Nasdaq**.
**Derived:** the Nasdaq is **1.49 times** the S&P per contract.

So a position of equal contract count across the three is not a position of equal size, and **the
ordering is not the one a desk would guess from either price or tick value.** This is the arithmetic
behind sizing a large-trade threshold by notional parity rather than by contract count.

*2.23 cites this entry*: gold's tape is about 26 times sparser than the S&P's by print count, which is
the opposite ordering from notional. *Pairs with 5.5*, which makes the same comparison in volatility
rather than in money and does not agree about which product is the outlier.

## 5.5 In percentage terms the S&P is half as volatile as the other two, and gold and the Nasdaq are near twins

**Manual:** both. **Evidence:** *measured* for gold's own tape. ⚠️ **The S&P and Nasdaq figures are
web-researched average-true-range readings rather than this system's measurements**, and their own
source says so and grades them medium and medium-high confidence rather than high. **Date:**
2026-07-06.

**Source:** `docs/es-calibration-plan.md:73-75` and `docs/nq-calibration-plan.md:73-75`.

Fourteen-day average true range as a fraction of price: **gold 2.87%, the Nasdaq 2.47%, the S&P
1.33%.** In money the same readings are gold $120, the Nasdaq 100.3 points and the S&P 738 points,
which is why the frame has to be declared before the numbers mean anything.

**A threshold carried between products has to say which frame it is in.** The absolute frame and the
percentage frame diverge by about **2.2 times on the S&P** and by almost nothing on the Nasdaq; the
Nasdaq plan says as much directly, that the two families rarely fight there, unlike on the S&P.

*Pairs with 5.4 and disagrees with it about which product is the outlier.* In money the Nasdaq is the
extreme and gold and the S&P are close together; in volatility the S&P is the extreme and gold and the
Nasdaq are close together. Neither reading is wrong. They answer different questions, and a sizing
rule has to pick one on purpose rather than by accident.

## 5.6 A stop smaller than the median five-minute bar is not a stop

**Manual:** risk, and trader second. **Evidence:** *measured*, a replay of stored minute bars against
every June gold signal that carried a numeric stop. **Date:** 2026-07-27.

**Source:** `docs/work-inventory.md` D76.

**115 of 115 stopped-out signals genuinely had price reach the stop**, a median **12.7 minutes** after
emission, and 22 of the 24 that survived correctly never did. So the stop-outs were real trading
outcomes rather than a bookkeeping fault.

**The cause was the size of the stop.** The average stop was **4.29 points** against a **median
five-minute gold range of 4.70 points**, so **58% of five-minute bars and 91.6% of fifteen-minute bars
exceeded the whole stop on their own.** A stop set inside the ordinary range of the bar the trade is
being held through is not protecting the position; it is guaranteeing an exit on noise, and the timing
says that exit arrives about twelve minutes in.

⚠️ **Two facts about how the population was distorted, and any re-measurement has to carry them.** A
four-day burst produced **123 of that contract's lifetime 168 signals**, 73% of them, up to 15 in a
single session slot; and **77 signals on the prior contract carried no stop at all**, so they could
never be counted as stopped, which makes any ratio pooled across the two contracts meaningless.

*This is the one place in the record where price was joined back to a stop.* Section 4 records that
outcome attribution is missing across sections 1 and 2, and it still is. This entry is the exception,
not a repeal.

---

# 6. The regime ladder

## 6.1 "Drifting" is deliberately a common event at long horizons and a rare one at short ones

**Manual:** trader. **Evidence:** *convention*. It is a choice, not a measurement, and a reader has to
know that. **Date:** 2026-07-28.

**Source:** `scripts/calibrate_regime_cdf.py:73-85`, with the resulting label frequencies in
`scripts/gc_regime_cdf.json`.

The rung that decides whether a horizon is called balanced, drifting or trending **is not a price. It
is a percentile of that product's own distribution**, and the percentile slides with the horizon:

| | 5 minutes | 24 hours |
|---|---:|---:|
| drift rung | 85th percentile | 63rd |
| trend rung | 96th percentile | 86.5th |

So **at five minutes only the top 15% of moves are called drift, and at a day the top 37% are.** The
schedule is linear in the logarithm of the window length, which is why the values in between are not
round numbers.

**The same label does not describe the same rarity at two horizons, and it was built that way on
purpose** so that a long horizon is not permanently balanced. Locking each rung to the value its own
distribution takes at that percentile is also what makes the ladder comparable across products, since
none of the rungs is denominated in that product's price units.

*This is the definition behind every entry that uses the words balanced, drifting or trending,*
including 2.9, 2.18, 2.19, 2.20 and 6.4.

## 6.2 A ladder written in price units cannot hold one meaning across horizons, and gold's did not

**Manual:** trader. **Evidence:** *measured*, and the correction is the lesson. **Date:** 2026-07-28.

**Source:** `scripts/calibrate_regime_cdf.py:77-83`, which records what it replaced and why.

The rungs in force before the schedule of 6.1 were **round dollar figures on a coarse grid**, $10 from
five through fifteen minutes, $20 at thirty minutes and an hour, and so on, while the underlying
distribution grows smoothly with the horizon. The mismatch was not small:

- The same **$10 rung sat at the 97.5th percentile of five-minute moves and the 89.2nd of
  fifteen-minute moves.**
- The step to $20 at thirty minutes overshot so far that **thirty minutes was harder to move off
  balanced than either of its neighbours**: p95.5 at 30m against p89.9 at 15m and p89.7 at 1h. The
  ladder was **not monotone in the horizon**, so the same word meant a rarer event in the middle of
  the ladder than at either end of it.
- **Five of the nine horizons returned balanced between 88% and 97% of the time**, which is a label
  carrying almost no information.

The fix was to stop reading each rung off the distribution one horizon at a time and to impose a
smooth percentile schedule instead.

*Touches 2.3*, which rules that the neutral band for the flow statistic is each product's own 67th
percentile. That is the same idea applied to a different statistic, and the two were ruled
independently.

## 6.3 A flat percentile makes the cross-horizon read tautological, so the schedule has to taper

**Manual:** trader. **Evidence:** *measured*, 120 days, with a structural argument that stands on its
own. **Date:** 2026-07-28.

**Source:** `docs/work-inventory.md` D118.

**The structural half.** If every horizon is seeded at the same percentile of its own distribution,
then every horizon leaves its neutral state **equally often by construction**, and a statement like
"fifteen minutes is drifting while eight hours is trending" carries no information. A multi-horizon
ladder is read for alignment, and alignment only means something if the horizons are allowed to
differ.

**The measured half.** Against 120 days, a flat ladder took gold's published transitions from **41.1
to 129.6 a day for no gain in persistence at all.**

The adopted taper is the schedule in 6.1, interpolated in the log of the window length, with each
product seeded from its own 120-day distribution. It publishes **more** total events than a flat
ladder while feeding **fewer** into the decision path, because it keeps the short windows tight where
onsets are frequent and spends the loosening on the long windows where they are rare.

*2.19 is the consequence measured on the tape*: a regime label at the short horizons holds about ten
minutes whatever threshold is set, which is what the tight short rungs are buying.

## 6.4 Every rung sits above its design, so the market is read as quieter than intended, and the error grows with the horizon

**Manual:** trader. **Evidence:** *measured*, 30 days per product. **Date:** 2026-08-06.

**Source:** `docs/tape-svi-sprint-2026-08-06.md:213-223`.

Each rung is meant to sit at the designed percentile of that product's own distribution. Measured
against thirty days of tape, **every rung on every product sits above its design**, which means every
product is called balanced more often than intended. Percentile points above design:

| horizon | designed at | gold | the S&P | the Nasdaq |
|---|---|---:|---:|---:|
| 5m | p85 | **+6.3** | +4.8 | +3.2 |
| 8h | p67.3 | **+10.9** | +1.0 | +0.1 |

**Gold is the worst calibrated and the Nasdaq is the best**, within about four points everywhere. Gold
reads balanced **90.8%** of the time at five minutes against a designed 85%. The error is not uniform:
it roughly doubles between the shortest horizon and the longest.

⚠️ **Carry the contract trap with the number.** The thirty-day gold figure was measured on GCQ6, whose
bars stop on 2026-08-03, because the loader picks one volume-dominant contract for the whole window.
Shortening the window to reach the live contract leaves about 3.3 days, whose long-horizon rows are
roughly three independent observations and were correctly not treated as evidence. So **the gold
column is a reading of the previous contract**, and the live one has not been measured at these
horizons.

*A fresh instance of 3.1*, which is the general warning that pooled history spans a contract roll.
*Read with 6.2*, without which the shape of the residual error is easy to misread as random.

## 6.5 The same fixed delta floor is a one-in-ten event on gold and a one-in-three event on the S&P

**Manual:** trader. **Evidence:** *measured*, 30 days per contract. **Date:** 2026-08-06.

**Source:** `docs/tape-svi-sprint-2026-08-06.md:225-234`.

How often a flat net-delta floor is actually exceeded:

| horizon | floor, contracts | GCQ6 | GCZ6 | the S&P | the Nasdaq |
|---|---:|---:|---:|---:|---:|
| 5m | 150 | 4.96% | 10.5% | **31.9%** | 19.2% |
| 30m | 300 | 7.68% | 21.8% | 39.9% | 27.2% |
| 1h | 400 | 9.13% | 19.1% | 41.9% | 30.1% |

**One threshold produces three completely different event rates.** At five minutes the same 150
contracts is a one-in-three event on the S&P and a one-in-ten event on live gold. Across the ladder
the floors demand 150 to 800 contracts and gold delivered 3 to 369.

Two further readings sit inside the same table:

- **The gold column splits by contract**, 4.96% on GCQ6 against 10.5% on GCZ6. That is a two-fold
  difference between two contracts of the same product, and another instance of 3.1.
- **It confirms 2.15 independently.** If gold's 95th percentile of five-minute net delta is 221
  contracts, a floor of 150 should be exceeded a little over 10% of the time. It is exceeded 10.5%, on
  a different table and a different window.

❓ **Not measured and it matters:** 2.15 records that the S&P and Nasdaq floors were seeded from gold's
by a volume ratio and never measured on their own tape. This table is what that seeding produced, not
a replacement for the measurement.

---

## 6.6 The S&P and Nasdaq delta floors have now been measured on their own tape, and both overshoot

**Manual:** trader. **Evidence:** *measured*, all stored `public.delta_metrics` rows with no time
bound (ES 505,812, NQ 614,822). **Date:** 2026-08-17.

**Source:** `docs/es-nq-calibration-measurements-2026-08-17.md` Q7.

This closes the open item 6.5 left behind. That entry recorded that the S&P and Nasdaq floors were
seeded from gold's by a volume ratio and never measured on their own tape, and asked for the
measurement. Here it is, against the floors those products actually run:

| horizon | S&P floor | S&P p95 | S&P p99 | Nasdaq floor | Nasdaq p95 | Nasdaq p99 |
|---|---:|---:|---:|---:|---:|---:|
| 5m | 1750 | 684 | 1328 | 600 | 324 | 640 |
| 30m | 5000 | 1589 | 2717 | 1750 | 812 | 1638 |
| 1h | 7000 | 2237 | 4132 | 2500 | 1189 | 2163 |
| 8h | 13500 | 5948 | 9553 | 5000 | 2734 | 4058 |

**Both products' floors are documented in their templates as "the p95 rule" and neither is at p95.**
The S&P sits at 2.3 to 3.7 times its own measured p95, and above its own **p99 in every bucket** of
the seven-row ladder. The Nasdaq sits at 1.8 to 2.7 times p95, landing at or just under p99. So a
level described as one the tape clears twenty times in four hundred windows is one the S&P clears
fewer than four times in four hundred.

**It cross-validates 6.5 rather than replacing it.** That entry measured a 150-contract floor at five
minutes as a 31.9% event on the S&P. The p50 of the S&P's five-minute net delta measures 84 here, so
a 150 floor being exceeded about a third of the time is the same distribution seen from the other
side, on a different table and a different window. What changed between the two entries is not the
tape, it is the floor: the S&P's five-minute floor is now 1750 rather than the 150 that table probed,
and that is the whole of the overshoot.

**Mechanism, and it is why this is not a tidiness point.** The same numbers are the mechanical
dimension classifier's own thresholds, not merely prompt decoration. `configure_reward_floors` writes
the template block into module-level dicts and the classifier compares `abs(delta) < floor` against
those dicts rather than re-deriving the predicate, deliberately, so it cannot drift from the
renderer. A floor above p99 therefore means the cumulative-delta dimension reports "genuinely small
two-sided flow" almost always, on a product whose tape is not small. Read with the finding that the
flow legs come from this classifier whenever the language specialists are off, it says the delta leg
is flat because of its threshold and not because of the market.

❓ **Not measured and it matters:** whether the S&P's large prints carrying 19.04% of total volume at
its alert threshold against the Nasdaq's 4.81% is stable or an artifact of the current contract. The
two products are near parity in alert RATE by design, so if that volume-share gap holds, parity in
how often the desk is told something is not parity in how much of the tape it is being told about.

---

## 6.7 The p95 delta floor is p95 in no session at all, and it leaves the S&P's Asian session permanently dark

**Manual:** trader. **Evidence:** *measured*, all stored `public.delta_metrics` rows per contract
(ESU6 605,291 per timeframe over 29 days, NQU6 735,972 over 29, GCQ6 381,436 over 32, GCZ6 232,379
over 17). **Date:** 2026-08-23.

**Source:** `docs/de9-delta-floor-measurements-2026-08-23.md` sections 1 and 2. Closes DE-9's first
half.

6.6 recorded that the S&P and Nasdaq floors were re-seeded to their own tape at p95 on 2026-08-17,
which fixed the overshoot it had found. This measures the same floors again with the tape split by
session, and the rule does not survive the split.

**Every shipped floor sits between p83.5 and p100.0 of the session it is applied in. Not one is at
p95.** The pattern is the same on all three products: roughly p85 in New York and p97 to p100 in the
other three sessions. Pooling is what does it. New York supplies the busiest tape, so a quantile
taken across all four sessions lands near the New York p85 and far out in the tail of the rest. The
rule was applied correctly and the pooling broke it.

| where the floor lands | ASIA | LON | NY | SYD |
|---|---:|---:|---:|---:|
| the S&P, 15m, floor 1148 | 99.9 | 97.1 | 85.5 | 98.0 |
| the Nasdaq, 15m, floor 583 | 98.9 | 98.8 | 86.4 | 98.3 |
| gold GCZ6, 15m, floor 500 | 97.9 | 97.3 | 98.7 | 100.0 |

**Nine cells are dead, admitting fewer than one instant in a thousand, and one of them is not a
corner case: the S&P's Asian session is dead at all five horizons.** The others are gold's Sydney
session at 10m through 1h on GCQ6, at 15m and 1h on GCZ6, and the Nasdaq's Sydney session at 1h.
This is not decoration. `ai/mech_dimensions.py` has the mechanical dimension classifier compare
`abs(delta) < floor` against the same dicts the prompt renders from, so for those hours the
cumulative-delta dimension reports genuinely small two-sided flow whatever the tape does.

**How much the session is worth, as the ratio of the busiest session's p95 to the quietest:** the
S&P 3.6 to 4.6, the Nasdaq 2.5 to 3.2, gold 1.1 to 3.1. So session bucketing is clearly required on
the two index products, and is the weaker case on gold.

**Gold's two contracts disagree about which session is busiest**, which is a stability finding and
another instance of 3.1. GCQ6 puts New York highest and London lowest at five minutes; GCZ6 puts
London highest and New York third. They agree only that Sydney is quietest.

**The effect attenuates as the window outgrows the bucket, which is the internal check that the
bucketing is measuring what it claims.** The S&P's ratio falls from 4.61 at five minutes to 2.77 at
eight hours, because a trailing eight-hour window observed during Sydney is mostly New York tape. It
is the reason the four-hour and eight-hour rungs should keep a single pooled floor.

**Unlike large trades, the percentile arm binds everywhere here.** 7.11 found a static 20-lot floor
sitting past p99.9 in every session, so the percentile half of a hybrid would never have bound. The
smallest cell in this table is 130 contracts and every cell is a live threshold, so the static half
is the one that would be dead. The two findings are opposite in exactly the way the underlying
distributions differ.

❓ **Not measured and it matters:** these are overlapping rolling windows sampled every four seconds
and flushed on trade arrival, so quiet stretches are under-sampled and consecutive rows are strongly
autocorrelated. The point estimates are sound; the effective sample size is far below the row count,
so no confidence interval should be read off these numbers.

---

## 6.8 Delta explains the move it just accompanied and says almost nothing about the next one, until the horizon reaches an hour

**Manual:** trader. **Evidence:** *measured*, `public.delta_metrics` joined to `public.minute_bars`
where `source='history'`, 5,235 to 13,411 joined minutes per instrument and horizon. **Date:**
2026-08-23.

**Source:** `docs/de9-delta-floor-measurements-2026-08-23.md` section 3. Closes DE-9's second half,
and refutes the hypothesis inside the question.

The trailing delta over a window, against the **forward** return over an equal window:

| horizon | the S&P | the Nasdaq | gold GCZ6 | gold GCQ6 |
|---|---:|---:|---:|---:|
| 5m | -0.007 | 0.040 | -0.024 | 0.015 |
| 10m | 0.038 | 0.030 | 0.000 | 0.015 |
| 15m | 0.066 | 0.025 | 0.022 | 0.016 |
| 30m | 0.075 | 0.071 | 0.103 | 0.002 |
| 1h | 0.245 | 0.118 | 0.103 | 0.114 |

**At five, ten, and fifteen minutes the correlation is indistinguishable from zero on every
instrument, and sign agreement at five minutes is 45 to 50 per cent, which is at or below a coin
flip.** The
same delta, measured against the return it accompanied rather than the one that follows, correlates
0.288 to 0.452 with sign agreement 61 to 73 per cent in all twelve control cells. So the join is
sound and the information is real; it is simply contemporaneous and not predictive.

**The floor earns its keep at exactly one horizon.** Restricting to the rows that clear the shipped
floor lifts the one-hour figure to 0.394 on the S&P, 0.433 on GCZ6, and 0.579 on the Nasdaq, with
sign agreement of 69.2, 79.9, and 72.6 per cent. At five, ten, and fifteen minutes the same
restriction changes nothing worth having. The floor is working as a selector, and only where there
is something to select.

**This refutes the horizon pair the question proposed.** DE-9 asked to confirm that fifteen and
thirty minutes are the horizons worth acting on. They are not. One hour is, thirty minutes is
marginal, and the three shortest rungs are descriptive only.

**Read with 6.7 it also explains a shape the desk sees.** A dimension whose floor is dead in three
sessions out of four, applied at horizons that carry no forward information, will look flat for
reasons that have nothing to do with the market being quiet.

❓ **Not measured and it matters, and the first of these argues against the finding.** GCQ6 dissents
at one hour, correlating -0.030 with 38.8 per cent sign agreement over 325 clearing rows, against
the other three instruments' 0.39 to 0.58. The clearing subsets are small everywhere, 55 to 383
rows, and are autocorrelated windows rather than independent draws, so GCZ6's 0.716 at fifteen
minutes on 56 rows is noise and is not a finding. The join also keeps only minutes carrying a
history bar at both ends, 6,165 of roughly 42,000 S&P delta-minutes, and which minutes survive is a
selection nobody has characterised. Finally, one hour was tested against a one-hour forward window
only; whether the one-hour delta says anything about the next fifteen minutes or the next four hours
is untested, and would change what a decision layer should do with it.

---

# 7. Volume at a price

## 7.1 Two nodes of the same height mean different things, and only the signed profile separates them

**Manual:** trader. **Evidence:** *convention*, the desk's own reading. The outcome half is ***not
measured and it matters***. **Date:** 2026-08-05.

**Source:** `docs/feature-requests-operator-workflow.md:74-81`, transcribed at
`docs/vp-dp-sprint-plan.md:47-49`; the reading convention at `:67-69` of the same source.

**Volume at a price says where trade happened. It cannot say who won there.** A node built on balanced
two-way trade is an acceptance area. A node of **identical height** built almost entirely on one side
is a node where one side was absorbed. The two are indistinguishable on an unsigned profile and mean
opposite things.

The reading convention that carries the distinction is a pair: an **unsigned total** at each price and
a **signed delta** at the same prices, read together. Neither alone separates a balanced node from an
absorbed one. How that pair is drawn belongs to the user manual, not here.

The decision it serves is stated narrowly and is worth keeping narrow: **on a return to a known high
volume node, expect the balanced one to hold and treat the one-sided one as different.**

❓ **Not measured and it matters:** no measurement of what price actually does on either kind of retest
exists, and the source claims none. This is the operator's reading of a surface he uses.

*The same shape as 1.1*, which distinguishes a level that was filled from one that was cancelled and
notes that they look identical on a depth ladder and mean opposite things. This is that distinction
applied to a completed profile rather than to live depth.

## 7.2 The price grid a profile counts into is one constant fraction of price, and a different number of ticks on each product

**Manual:** trader. **Evidence:** *convention* for the grid, *measured* for the bin counts, with one
of those counts ***not measured and it matters***. **Date:** 2026-08-05 for the grid, 2026-07-23 for
the counts.

**Source:** `docs/vp-dp-sprint-plan.md:178-180`, from
`docs/feature-requests-operator-workflow.md:116-127`.

The bin is **$2.00 on gold, 4.00 points on the S&P and 15 points on the Nasdaq**, which is 20, 16 and
60 ticks. **Derived** against the prices in 5.4, those are **0.049%, 0.054% and 0.055% of price**. So
the grid is deliberately one constant fraction of price rather than one constant number of ticks, and
**the tick counts differ by nearly four times only because the tick sizes do.**

Anything said about a point of control, a value area or a node inherits this grid, so a node is never
finer than these figures.

⚠️ **Superseded in part on 2026-08-18, and only for the volume profile.** The profile was given its
own grid, two to four times finer: **$1.00 on gold, 1.00 point on the S&P, 5 points on the Nasdaq**,
which is 10, 4 and 20 ticks. The 20/16/60 figures above remain correct for the **book's key levels**,
which is what the trader is quoted on the phone and what a level tag refers to. So the two surfaces
no longer sit on one grid, and a value node and a book level agreeing is now a matter of proximity
rather than of equality. The bin-count figures in this entry are on the old grid. See 7.5 for what
the refinement does to the number of shelves a session appears to have.

A gold session covered **41 bins, so about $82 of price**, which is a usable figure for how wide a
day's trade is.

⚠️ **The equivalent index figures cannot be used.** The S&P's 13 bins and the Nasdaq's 24 come from
sessions **37.6% and 46.6% covered**, for the reason 3.23 gives, so **the full-session bin count on
either index product is not measured and it matters.**

## 7.3 Spreading each side of the tape through the grid and then adding is not the same profile as spreading the total

**Manual:** risk (study design). **Evidence:** *mechanism*. **Date:** 2026-08-13.

**Source:** `docs/heatmap-architecture-decisions.md:1748-1752`, quoted at
`docs/vp-dp-sprint-plan.md:365-369`.

A bar's volume has to be distributed across the price bins the bar spanned, and that distribution
leaves remainders. **The two sides' remainders divide differently**, so spreading buy volume and sell
volume separately and adding them per bin gives a different bin total than spreading the combined
volume once.

Neither is wrong. They are **different profiles**, and a study that reconstructs a profile from bars
has silently chosen one of them. Anyone comparing a reconstruction against a stored profile, or one
implementation against another, has to match the order of operations before treating a difference as
real.

*Which one production draws was ruled on 2026-08-13*: the volume profile is one unsigned total per
price bin and is never split, and the delta profile is the only consumer that needs the two sides
apart. So the trap is not in the shipped surface; it is waiting for the next person who rebuilds a
profile from bars to check it.

*This is a study-design entry sitting in the volume-profile section on purpose,* because it is not
readable without 7.2's grid. Its family is section 3, beside 3.5.

## 7.4 The week has two dead days, and pooling them into an hour-of-day profile hides the fact completely

**Manual:** risk (study design). **Evidence:** *measured*, with a *convention* underneath it.
**Date:** 2026-08-15.

**Source:** `booksmart_data.signal_attempts` and `public.trades`, production, 14 days to 2026-08-15.

These products trade 24/5, not 24/7. Measured on the platform's own activity rather than assumed:
signal attempts by day of week over 14 days run **Mon 795, Fri 718, Tue 661, Thu 647, Wed 623, Sun
72, and Saturday does not appear at all**. Sunday's 72 is one evening, the reopen. The last trade
before a weekend lands at **21:00Z Friday** to the second, and the tape resumes **22:00Z Sunday**.

**The trap is what a pooled hour-of-day profile does to this.** Counting the same 14 days into 24
hourly buckets returns **133 to 177 attempts in every hour, including 00:00 to 05:00**, which reads
as a flat, reliably productive 24-hour cycle. The two closed days are averaged into every bucket, so
the profile does not merely lose precision, it **asserts activity in hours that are dead two days in
seven**. On a real weekend that profile makes a normal quiet period look like a nine-hour outage,
which is exactly how it was found.

**What follows for any study on this data.** Cut by day of week before cutting by hour, and check any
gap against the 21:00Z Friday boundary before calling it a fault. The weekday numbers above are also
the honest denominators: a rate computed as total over 14 days understates the weekday rate by about
40%, because two of the fourteen contribute almost nothing.

*Not measured and it matters:* the holiday calendar does the same thing at lower frequency, and
nothing here quantifies it. `market_hours` carries the closures; no study in this repo has yet
excluded them from a pooled distribution.

## 7.5 How many high-volume shelves a session has is a property of the grid, not of the session

**Manual:** trader. **Evidence:** *measured*, with the *mechanism* underneath it. **Date:**
2026-08-18.

**Source:** nine sessions on GCZ6, ESU6 and NQU6, 2026-08-14 to 2026-08-18, replayed through the
platform's own shelf detector at three grid settings. Mechanism at
`src/booksmart/indicators/volume_profile/analytics.py`.

A high-volume node is defined **against its neighbours, not against a quantity**. A bin is a shelf
when it holds more than the bin immediately above it and the bin immediately below it, and when it
clears a fraction of the session's busiest bin. Nothing in that definition names an amount of
volume, so nothing in it is a fact about the tape on its own.

**The consequence is large and it is not intuitive.** Make the bins two to four times finer, change
nothing else, and the same nine sessions publish **23 shelves before and 51 after**. Same tape, same
detector, same thresholds; a bin that was buried inside a wide bar becomes a bar with a dip either
side of it. Splitting the shelf-separation rule away from the bin width, so that two shelves still
have to be a key-level width apart to count as two, brings it to **36**. All three numbers are
correct readings of the same nine sessions.

**The cap turns into a filter as the grid refines.** The platform publishes at most nine shelves per
session. On the coarse grid that ceiling bound on **1 of 9 sessions**; on the fine grid, **4 of 9**.
Past a certain fineness a shelf list stops meaning *the shelves this session built* and starts
meaning *the nine largest of many*, which is a different statement and reads identically.

**A minimum separation between shelves does nothing until it exceeds twice the bin width.** The
beats-both-neighbours rule already guarantees two accepted shelves are at least two bins apart, so
any separation smaller than that rejects nothing. What merges shelves on a coarse grid is the
coarseness itself. Anyone who thinks they have tuned a de-clustering distance on a profile should
check it against twice the bin width before believing it did anything.

**What follows for a reader.** "How many shelves does this session have" is not a question about the
market until the bin width is stated with it. When comparing two days, two products or two charts,
match the grid first; a product whose profile is drawn finer will look like it built more structure.

## 7.6 A session's traded range has no holes in it, at four to twenty ticks of resolution

**Manual:** trader. **Evidence:** *measured*, on a small sample. **Date:** 2026-08-18.

**Source:** the same nine sessions as 7.5, 27 product-session profiles, 532 interior bins examined.

Between a session's lowest and highest traded price, **every single bin held at least one contract**.
Not one unoccupied interior bin occurred in 532. The bins are 4 to 20 ticks wide depending on the
product, which is $1.00 of gold, a point of S&P or five points of Nasdaq.

So on these products a **low-volume node is a thin bin, never an empty one**. Price slows through a
level it does not want; it does not skip it. A gap in a session's profile is therefore worth
treating as a data problem before it is treated as a market event.

*Not measured and it matters:* five days and nine sessions is a small sample, and it contains no gap
open and no limit move, which are exactly the events that would leave a genuine hole. Whether an
overnight gap on the index products leaves an empty interior bin once the profile spans it is
unmeasured, and it is the case that would refute this entry rather than extend it.

## 7.7 Gold ranges twice as far as ES in a session, measured as a fraction of its own price

**Manual:** trader and risk. **Evidence:** *measured*, on a small sample. **Date:** 2026-08-18.

**Source:** `public.volume_profile_snapshots`, production, 30 days to 2026-08-18. Sessions at or
above 40% of that product's own median session volume, which removes the partial sessions the raw
table carries: GCZ6 and GCQ6 n=11, ESU6 n=16, NQU6 n=13.

Session high minus session low, divided by the session's POC so the three products are on one
scale, as a percentage:

| product | min | p25 | median | p75 | max |
|---|---|---|---|---|---|
| **GC** | 1.267 | 1.475 | **1.820** | 2.469 | 4.787 |
| **NQ** | 0.786 | 1.224 | **1.668** | 2.270 | 3.790 |
| **ES** | 0.428 | 0.668 | **0.894** | 1.278 | 2.385 |

**Gold's median session covers about twice as much of its own price as ES's, and the two barely
overlap at all.** GC's smallest session in the sample, 1.267%, is below ES's 75th percentile by
one thousandth of a percent, so on this sample roughly three quarters of ES sessions are tighter
than every gold session measured. NQ sits with gold rather than between the two, at 1.67% against
gold's 1.82%.

**The roll does not produce this**, which matters because the gold rows pool two contracts across
one. Split, GCQ6 medians 1.903% over four sessions and GCZ6 1.820% over seven, with minima of
1.267% and 1.294%. The two agree closely, so the pooling is carrying a product and not a contract.

**Where this was found, and why it did not look like a market fact at the time.** It came out of
choosing volume-profile bin widths (D268). Measured as a fraction of price the three bin widths
were within 10% of each other, GC 0.045%, ES 0.051%, NQ 0.050%, and yet the average session drew
37.4 bars on gold, 26.9 on NQ and 16.8 on ES. A near-identical grid producing twice as many bars
is a statement about the range, not about the grid. **ES is not a coarse product; it is a tight
one**, and any per-product setting expressed in ticks inherits that whether or not it means to.

**What follows for a reader.** A stop, a target or a value-area width quoted in ticks is not
comparable across these three, and neither is one quoted as a fraction of price without saying
which product. Gold gives roughly twice the room ES does for the same percentage risk, and a
setting tuned on ES and carried to gold will bind about half as often as it did.

*Not measured and it matters:* 11 to 16 sessions per product over 30 days is a small sample, and
the window holds no macro shock, so the upper tail is unconstrained; GC's 4.787% maximum is a
single session. Nothing here separates RTH from the overnight, and the profile is the whole
session, so a product whose range is built overnight and one that builds it in the cash session
read identically.

## 7.8 A stop under half the instrument's own ATR is a coin flip the direction cannot win

**Manual:** trader and risk. **Evidence:** *measured*, on a small sample. **Date:** 2026-08-20.

**Source:** `booksmart_data.signals` joined forward against `public.minute_bars`, production. Every
signal emitted in the ten days to 2026-08-20, n=27, walked minute by minute from `generated_at` to
whichever came first: the stop, or T3. Scored against **T3**, never T1, at the operator's
instruction that T1 "is always so close it shouldn't count for much". Bars pool the `live` and
`history` writers, which is conservative in the direction of finding FEWER stop-outs.

Twenty of the twenty-seven were stopped out, 74.1%, at a median of **seven minutes** from emission,
eleven of them inside five minutes. Stop distance expressed in the instrument's own ATR separates
the two populations:

| outcome | n | median stop, in ATR | under 0.50 ATR | median stop, in 1-minute bars |
|---|---|---|---|---|
| **stopped** | 20 | **0.42** | 10 of 20 | 2.52 |
| **reached T3** | 7 | **0.75** | 2 of 7 | 3.49 |

**Ten of the twenty stop-outs reached T3 anyway**, inside the same eight-hour window. The trade was
right and the stop was not survivable. The clearest instance is five NQ longs emitted between 09:10
and 10:00Z on 2026-08-19: every one stopped within one to four minutes, and every one reached T3
around 12:30Z, about two and a half hours after it was emitted. The stop that would have survived was between
five and thirty-two times the stop used.

**The mechanism is that the stop is pinned to structure while the entry chases price**, so the
distance is whatever the gap happens to be at the moment of emission rather than a property of the
instrument. Four consecutive NQ signals carried the same stop price at four different entries, and
the distance collapsed from 10.50 points to 2.00 as entry drifted toward the anchor.

**What follows for a reader.** Half an ATR is the point below which the distribution of one-minute
noise, not the direction of the trade, decides the outcome. A stop quoted in ticks, or anchored to
a level without asking how far that level currently sits, carries no information about whether it
can survive the next ten minutes. The same fact in the other direction is the more useful one: when
a stop must be tight because the level is close, the honest response is to widen to the volatility
and accept the worse reward-to-risk, or to pass, but not to keep the tight stop and advertise the
better ratio.

*Not measured and it matters:* 27 signals over ten days is a small sample, and it is not evenly
spread across products (GC 11, NQ 14, ES 2), so the ES column is decorative. The separation is real
and in the predicted direction but it is **not total** - two winners had tight stops and one loser
had a seven-bar stop - so stop width is the dominant measured factor rather than the only one; the
direction defect recorded the same day is the other. Nothing here measures what the stop-out rate
would have been at a wider stop, because that counterfactual is not in the tape: it is inferred
from how far price later travelled, which assumes the trade would still have been taken and held.

## 7.9 The hour with the heaviest selling was the hour gold rose the most, and it began the rally rather than ending it

**Manual:** trader. **Evidence:** *measured*, on two hours of one product. **Date:** 2026-08-20.

**Source:** aggressor-signed volume aggregated by hour from `public.trades` filtered to
`source='live'`, against hourly open and close from `public.minute_bars`. GC, 2026-08-20, New York
session.

| hour, UTC | aggressor delta | what price did over the hour |
|---|---|---|
| 14:00Z | **-1147** | 4535.8 up to 4572.0 |
| 15:00Z | -415 | up into the session high at 4597.1 |

Gold ran from 4529 to 4597 across that afternoon, and the two hours carrying the heaviest aggressive
selling of the day are the two hours it did most of the running.

**The mechanism is absorption.** Aggressor-signed delta counts who crossed the spread, not who won
the exchange. A resting bid that absorbs 1,147 contracts of aggressive selling without giving ground
has taken the other side of every one of those prints, and the seller is the one who has to buy them
back. So a large delta pushing against a price that will not move is evidence about **which side is
trapped**, and it points the opposite way to the sign on the number.

**What follows for a reader.** Delta is a measure of aggression, not of outcome, and it is only a
directional read while price agrees with it. Where delta and price disagree over the same window,
the disagreement is itself the observation and it names the side being absorbed; treating the sign
alone as the direction turns the start of a rally into a short. The practical test is cheap, because
both terms are already on the screen: before taking delta as a direction, check that price over the
same window went the way delta says.

*Not measured and it matters:* this is two hours, on one product, on one day, so it is an existence
proof rather than a base rate. Nothing here measures how often a large opposing delta precedes
continuation instead of reversal, which is the number that would decide how much weight the
disagreement deserves. The 68-point rally is measured; attributing it to absorption **at those
specific hours** is a mechanism claim, not a measured one, and the resting-bid account is not the
only one that fits - a seller simply running out of size produces the same two columns.

## 7.10 A price level is far more two-sided than a session is: the typical bin keeps five to seven per cent of the volume that traded through it

**Manual:** trader. **Evidence:** *measured*, three products, 21 days. **Date:** 2026-08-21.

**Source:** `public.volume_profile_snapshots`, per bin, `abs(buy_volume - sell_volume) / volume` over
the 21 days to 2026-08-21. The quantity is the share of a level's own traded volume that survives as
net imbalance, so it is bounded at 0 and 1 by construction and is directly comparable across products
and across price.

| product | median | p90 | share of bins at or past 1/3 |
|---|---|---|---|
| ESU6 | 0.047 | 0.170 | 3.4% |
| GCZ6 | **0.071** | **0.239** | **5.8%** |
| NQU6 | 0.048 | 0.187 | 3.7% |

Half of all price levels keep under five per cent of what traded through them. Nine in ten keep under
a quarter. A level that is genuinely one-sided, meaning a third or more of its volume is net, is a
**one-in-twenty event on gold and a one-in-thirty event on the two index products**.

**Gold is the outlier in both columns and by roughly the same factor.** Its median imbalance is about
half again the index products' and its p90 is about a third higher, which is consistent with 3.26 in
this ledger: gold's tape is thinner and its prints are larger, so a single participant moves a level's
net further than the same participant would on ES or NQ.

**What follows for a reader.** The lean visible at a price is small next to the trade that happened
there, and that is the normal state rather than a quiet-tape exception. Two consequences. First, a
level that *is* one-sided is rare enough to be worth reading as information rather than as noise, and
the threshold for "one-sided" is much lower than intuition suggests: a fifth of a level's volume as
net is already past the ninetieth percentile. Second, any display that draws the imbalance on the same
axis as the volume is drawing a quantity that is typically a twentieth of its neighbour, which is why
the delta profile needed a constant multiplier to be legible at all (D342). The multiplier is a
drawing decision and changes nothing about the measurement.

*Not measured and it matters:* this is the distribution over bins pooled across sessions, so it says
nothing about whether the one-sided bins cluster inside a session or scatter through it, and nothing
about whether a one-sided level predicts anything at all. Whether a bin past the ninetieth percentile
is followed by continuation, rejection, or neither is the question a trader would actually want
answered, and no part of this touches it. One artefact was found and excluded rather than averaged
in: GCQ6 returns a median of 0.861 over 18 bins, which is the residue of a contract that had already
rolled away, not a gold session behaving differently.

## 7.11 The tape is one-lot in every session, and a 20-lot print is past the 99.9th percentile in all of them

**Manual:** trader. **Evidence:** *measured*, three products, 21 days to 2026-08-22. **Date:** 2026-08-22.

**Source:** `public.trades`, `source='live'`, front months GCZ6 / ESU6 / NQU6, sessions bucketed in
UTC as ASIA 22:00-07:00, LONDON 07:00-13:00, NY 13:00-21:00, CME break excluded. Run the same day
DE-4 and the DE-5 validity check were opened, which closed both.

| product | session | mean lot | p50 | p99 | p99.75 | % of prints >= 20 | contracts/min | minutes per 400 |
|---|---|---|---|---|---|---|---|---|
| ESU6 | ASIA | 1.20 | 1 | 4 | 9 | 0.061 | 98.4 | 4.1 |
| ESU6 | LONDON | 1.25 | 1 | 5 | 11 | 0.092 | 245.0 | 1.6 |
| ESU6 | NY | 1.40 | 1 | 7 | 13 | 0.112 | 1,506.3 | 0.3 |
| GCZ6 | ASIA | 1.12 | 1 | 4 | 8 | 0.039 | 65.0 | 6.2 |
| GCZ6 | LONDON | 1.17 | 1 | 5 | 10 | 0.061 | 103.3 | 3.9 |
| GCZ6 | NY | 1.14 | 1 | 4 | 9 | 0.059 | 99.9 | 4.0 |
| NQU6 | ASIA | 1.09 | 1 | 3 | 6 | 0.037 | 97.2 | 4.1 |
| NQU6 | LONDON | 1.11 | 1 | 4 | 7 | 0.048 | 123.2 | 3.2 |
| NQU6 | NY | 1.08 | 1 | 3 | 6 | 0.030 | 590.8 | 0.7 |

Four findings, and each one killed a design idea the same day it was measured.

First, the tape is one-lot dominated everywhere: the median print is 1 contract in every session on
all three products, and the mean never leaves 1.1 to 1.4. Second, sessions barely differ in print
SIZE. The prediction going in was that gold's Asia p99 would land well under 20 while NY sat over
it, meaning the 20-lot floor masked a smaller Asian institutional tail. Measured: GC p99 is 4 in
Asia and 4 in NY, and 20 sits at roughly p99.95 in every session. There is no hidden Asian tail,
and a session percentile at p99 would never reach the floor, so `max(20, p99)` equals 20 always: the
proposed hybrid threshold is a constant in costume, and a percentile high enough to ever bind would
be estimated from the top handful of prints in a session, which is noise. Third, what sessions DO
differ in is RATE, and the spread is a property of the product: GC runs 65 contracts a minute in
Asia against about 100 in London and NY (1.5x), while ES runs 98 against 1,506 (15x) and NQ 97
against 591 (6x). A 400-contract bucket therefore carries a near-constant 340 to 370 prints in
every session on GC and NQ, so the volume clock already delivers constant information per bucket
and the participant-mix case for per-session bucket sizes is refuted; what stretches overnight is
only the bucket's wall-clock duration. Fourth, of the 487 GC prints of 20 lots or more in the
window, not one - in any session - was followed by an empty 60-second window, or even an empty
10-second window, so the follow-through clocks are never data-starved at this threshold and the
worry that overnight labels pool "no follow-through" with "no data" is refuted.

*Not measured and it matters:* `public.trades` has permanent RTH holes and the lost minutes are 21%
busier than the kept ones, so the NY tail shares may be understated; that biases the percent-at-20
comparison between sessions but cannot move a p99 of 4 anywhere near 20. And nothing here is
outcome-conditioned: whether a 20-lot print in Asia predicts anything different from the same print
in NY is untouched, and that is the question the episode logs exist to answer.

## 7.12 Three different print thresholds gate the same event, because notional parity and tail density happen to agree

**Manual:** trader. **Evidence:** *measured*, three products, 25 days to 2026-08-24. **Date:** 2026-08-24.

**Source:** `public.trades` with `source='live'` for the population and `public.large_trade_alerts`
for what was actually emitted. Window 2026-07-30 06:00Z to 2026-08-24, which begins when ES moved
from 100 to 25 (D162) and is therefore the first period in which all three products carry their
shipped values at once. Front months ESU6, NQU6, and GCZ6 with GCQ6 before the 2026-08-04 roll.

| product | threshold | notional 2026-08-24 | live hours | live prints | alerts | alerts/hour | alerts per 100k prints | threshold percentile |
|---|---|---|---|---|---|---|---|---|
| GC | 20 | $9.40M | 296 | 976,449 | 512 | 1.73 | 52.4 | p99.947 |
| ES | 25 | $9.60M | 300 | 5,841,437 | 3,160 | 10.53 | 54.1 | p99.935 |
| NQ | 15 | $8.77M | 307 | 3,778,429 | 1,960 | 6.38 | 51.9 | p99.943 |

Three findings, and the second is the one that will mislead anyone who measures only the obvious
number.

First, the three thresholds are equivalent, and by a wider margin than the method that set them
claimed. D162 set them for notional parity and accepted a spread of 1.14 times between the products.
Measured today the spread is 1.09 times, so parity improved without anyone touching a template: gold
rallied about 16% over the window, from the 4,049 that D162 measured to 4,698.60, and that pulled
gold's notional up toward ES's rather than away from it. The agreement extends to an axis nobody
designed for. Each threshold sits between the 99.93rd and 99.95th percentile of its own product's
print-size distribution, a band two hundredths of a percentile wide, and gold's p99.947 independently
reproduces the "roughly p99.95" that 7.11 measured a different way two days earlier.

Second, the hourly alert rate differs by six times across the three products and this is not a
calibration fault. Gold emits 1.73 large-trade alerts an hour against ES's 10.53, which is the exact
shape of the defect D162 fixed, where ES at a threshold of 100 emitted 0.81 an hour against NQ's
8.42. It is not the same thing. Per hundred thousand prints the three sit within 4% of each other,
at 52.4, 54.1 and 51.9, and the feed was up for a comparable number of hours on all three, 296 to
307. What differs is how much tape there is: gold carries about 3,300 prints an hour against ES's
19,500. The discriminator worth keeping is that the ES defect showed on every axis at once, gating
$36.86M of notional against gold's $8.10M, while gold today shows on one axis only, and it is the one
axis that does not control for the size of the tape it is measured against. **An alerts-per-hour
comparison between products is not a calibration measurement.** It confounds the threshold with the
product's print rate, and on these three products the print rate spans a factor of six.

Third, the coincidence in the second paragraph is not guaranteed and is worth naming as a
coincidence. Equal-notional thresholds land on equal percentiles only because the products' lot-size
tails differ in a way that roughly cancels the difference in contract count. ES needs the highest
contract count of the three, 25, and also has the fattest tail, so the two effects offset. Nothing
makes them stay offset, and the mechanism is not understood well enough here to say they will.

*Not measured and it matters:* nothing watches this for decay. The one automated guard,
`test_es_print_threshold_shares_nqs_notional_parity_family`, pins the ES to NQ ratio in **contracts**
and is deliberately blind to price, since its job is to catch a wrong re-derivation rather than a
moving market; its own docstring says the band is wide enough to survive price drift. So the 16% move
in gold that improved parity over this window would equally have degraded it in the other direction
with nothing failing anywhere. At today's prices the notional ratios against the gold anchor are ES
1.02 and NQ 0.93. The gold to NQ price ratio would have to reach about 0.200, from 0.161 today, to
push NQ down to 0.75 of gold's notional, which is roughly gold at 5,850 against an unchanged NQ.
That is the trigger to re-measure, and it is recorded as DE-21 rather than left here, because a
ledger entry is a fact and not a schedule.

## 7.13 The far tail thins overnight where the bulk of the tape does not, and the effect is product-specific and not monotonic

**Manual:** trader. **Evidence:** *measured*, three products, 25 days to 2026-08-24. **Date:** 2026-08-24.

**Source:** `public.trades` with `source='live'`, window 2026-07-30 06:00Z to 2026-08-24, sessions
bucketed in UTC as ASIA 22:00-07:00, LONDON 07:00-13:00, NY 13:00-21:00 with the CME break excluded,
and the session-day shifted by two hours so an Asian session groups with the day it ends in.

| product | session | >=10 /day | >=15 /day | >=20 /day | >=25 /day | share >=20 per 100k | tape coverage | >=20 /day, coverage-corrected |
|---|---|---|---|---|---|---|---|---|
| GC | ASIA | 39.4 | 14.9 | 8.1 | 5.1 | 38.1 | 65.0% | 12.5 |
| GC | LONDON | 52.5 | 21.6 | 12.8 | 9.4 | 60.6 | 69.3% | 18.5 |
| GC | NY | 44.4 | 19.4 | 12.7 | 9.2 | 59.1 | 52.9% | 24.0 |
| ES | ASIA | 73.5 | 31.7 | 18.7 | 11.5 | 55.5 | 70.1% | 26.7 |
| ES | LONDON | 184.3 | 83.8 | 49.9 | 32.4 | 88.5 | 77.5% | 64.4 |
| ES | NY | 1,391.0 | 557.4 | 307.0 | 193.9 | 110.7 | 53.1% | 578.2 |
| NQ | ASIA | 42.5 | 20.1 | 12.4 | 7.5 | 35.1 | 70.2% | 17.7 |
| NQ | LONDON | 51.6 | 26.6 | 15.7 | 9.9 | 48.1 | 78.3% | 20.1 |
| NQ | NY | 199.9 | 88.3 | 51.5 | 33.1 | 30.2 | 59.0% | 87.3 |

**The coverage column is not decoration and the two right-hand columns must not be read together
carelessly.** Coverage is the share of the session's minutes that carry any live trade at all, and per
3.14 the holes are permanent rather than incidental. It is WORST in NY on all three products, 52.9%
to 59.0% against 65.0% to 70.2% overnight, so a raw per-day count understates NY by more than it
understates Asia and flatters the overnight surface. The corrected column divides by coverage, which
assumes the missing minutes resemble the kept ones; 3.16 measures that they do not, being busier, so
the corrected figures are a floor rather than a point estimate. The per-100k share needs no such
correction, because a lost minute removes prints from the numerator and the denominator together.
What residual bias it carries points the same way as the finding rather than against it: if the busy
minutes 3.16 identifies as the lost ones also carry proportionally more large prints, the share is
understated most where coverage is worst, which is NY, so correcting it would raise NY further above
Asia. The headline below is therefore a floor on both measures at once.

This refines 7.11 rather than contradicting it, and the distinction is the point. 7.11 measured that
print SIZE barely differs by session: the median is one lot everywhere and p99 is 4 in gold's Asia and
4 in its NY. Both remain true. What differs is the FAR tail, four orders of magnitude out from the
median, which no percentile at p99 can see. Gold's share of prints at or past 20 lots runs 38.1 per
hundred thousand in Asia against 59 to 61 in London and NY, so a 20-lot print is about 1.6 times rarer
overnight relative to the tape around it. ES is stronger at 2.0 times, 55.5 against 110.7.

**NQ inverts, and that is why no session multiplier can be shared across products.** Its thinnest
relative tail is NY, at 30.2 per hundred thousand against 35.1 in Asia and 48.1 in London. The reason
is visible in the second column: NQ's NY print count is five times its Asian one, and the added volume
arrives as small prints, so the denominator grows faster than the tail does. ES shows the same volume
explosion, ten times, and its tail share still rises. So the two index products respond to the NY open
in opposite directions on this measure, and any rule of the form "overnight is thinner, so scale the
threshold by k" is fitted to whichever product it was derived on.

In absolute terms the overnight surface is sparse rather than empty, and the gap is wider than the
stored counts show. Gold's Asian session carries 8.1 prints at or past 20 lots as stored against 12.7
in NY, which reads as a factor of 1.6; corrected for coverage the same figures are 12.5 and 24.0, a
factor of 1.9. About a fifth of the apparent similarity between the two sessions is the recorder
rather than the market. At the corrected rate a nine-hour Asian session yields one such print roughly
every 43 minutes. Dropping the gate to 15 doubles the stored Asian count to 14.9 and dropping it to
10 gives 39.4.

*Not measured and it matters:* whether an overnight 20-lot print means the same thing as a daytime
one. Everything here is frequency. The tail is thinner overnight relative to a thinner tape, which is
consistent both with fewer institutional actors present and with the same actors working smaller
clips, and nothing measured separates those. That is an outcome question and the episode logs are
where it gets answered.

## 7.14 One number gates a phone alert and a chart mark, and only the phone was ever calibrated

**Manual:** trader. **Evidence:** *measured*. **Date:** 2026-08-24.

**Source:** `public.trades` at `source = 'live'`, 30 days to 2026-08-24, Asian session on 7.13's cut
(22:00-07:00 UTC, session-day shifted two hours). Price binned on **the volume profile's own grid**,
which is $1.00 on gold, 1.00 point on the S&P and 5 points on the Nasdaq: `gc-default.yaml:81`
`cluster_ticks: 10`, `es-draft.yaml:88` `4`, `nq-draft.yaml:88` `20`, each times the product's tick
size. That is 7.2's refined profile grid and **not** its 20/16/60-tick key-level grid.

**What the 20-lot gate actually draws in a gold Asian session.** Every session below is at or above
90% tape coverage, so these are not holes.

| session | coverage | marks at >=20 | bins | marks at >=10 | bins | bins carrying only 10-19 |
|---|---:|---:|---:|---:|---:|---:|
| 2026-08-24 | 100.0% | 13 | 10 | 53 | 30 | 20 |
| 2026-08-21 | 100.0% | 20 | 15 | 67 | 37 | 22 |
| 2026-08-18 | 99.3% | 10 | 8 | 42 | 24 | 16 |
| 2026-08-17 | 99.1% | **3** | 3 | 45 | 25 | 22 |
| 2026-08-14 | 92.8% | 8 | 5 | 65 | 32 | 27 |
| 2026-08-10 | 99.3% | 5 | 5 | 27 | 17 | 12 |
| 2026-08-07 | 99.4% | 16 | 13 | 85 | 43 | 30 |
| 2026-07-29 | 95.2% | **1** | 1 | 16 | 12 | 11 |
| 2026-07-28 | 93.5% | 15 | 12 | 55 | 24 | 12 |
| 2026-07-27 | 99.6% | 13 | 10 | 52 | 20 | 10 |
| **mean** | | **10.4** | **8.2** | **50.7** | **26.4** | **18.2** |

Three of the ten sessions draw five marks or fewer across nine hours and one draws a single mark.
Dropping the drawing floor to ten lots multiplies marks by 4.9 and occupied bins by 3.2, and 69% of
the bins it occupies hold no twenty-lot print at all.

**Within the session the far tail is a double hump, and the swing is about two times rather than the
order of magnitude a session-boundary comparison suggests.** Pooled over 30 days, per thousand prints:

| UTC hour | 22 | 23 | 00 | 01 | 02 | 03 | 04 | 05 | 06 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| >=10 | 1.98 | 2.34 | 2.31 | 1.88 | 1.46 | 1.25 | 1.66 | 1.77 | **2.61** |
| >=20 | 0.28 | 0.57 | 0.49 | 0.35 | 0.36 | 0.28 | 0.31 | 0.44 | 0.54 |

Peak to trough is 2.09 times on the ten-lot measure and 2.04 on the twenty, with the troughs at 02:00
to 04:00 and peaks at the Tokyo morning and again at 06:00.

⚠️ **A study-design trap that follows from the last column: the density is still climbing at 06:00,
so a session cut that annexes 07:00 to 09:00 into Asia takes London's densest hours and reports them
as Asia's.** The rise from 03:00 is monotonic (1.25, 1.66, 1.77, 2.61) and 7.13 measures London higher
again. Using an 00:00-09:00 cut instead of this one roughly doubles the apparent Asian far tail and
turns a two-times intra-session swing into an order of magnitude.

**Control: the marks are not a redrawing of the volume profile, at either floor.** Ranking each
session's bins by total volume and separately by volume in prints past the gate, and asking how often
the top five agree:

| product | sessions | top-5 bins at >=10 | also top-5 by total volume | top-5 bins at >=20 | also top-5 by total volume |
|---|---:|---:|---:|---:|---:|
| ES | 18 | 90 | 50.0% | 88 | 43.2% |
| GC | 16 | 81 | **35.8%** | 69 | **29.0%** |
| NQ | 18 | 90 | 33.3% | 85 | 27.1% |

The majority is novel on every product at both floors: on gold 64% of the ten-lot size levels and 71%
of the twenty-lot ones are not where the profile puts its volume. The cost of the lower floor is a
consistent **6 to 7 points** of extra overlap with the profile, and it is 6.8, 6.8 and 6.2 on the
three products, which is the same answer three times.

**Control: nothing distinguishes 20 from its neighbours for this purpose.** Correlation across bins
between total volume and volume in prints past each gate, averaged per session:

| product | bins/session | >=5 | >=10 | >=15 | >=20 | >=30 |
|---|---:|---:|---:|---:|---:|---:|
| ES | 29 | 0.731 | 0.572 | 0.480 | 0.398 | 0.295 |
| GC | 54 | 0.666 | 0.473 | 0.357 | 0.298 | 0.186 |
| NQ | 50 | 0.626 | 0.458 | 0.375 | 0.300 | 0.249 |

The decay is smooth and monotonic on all three and **there is no break at 20**. What the curve does
have is a shape: on gold the loss of independence per lot of threshold runs 0.039, 0.023, 0.012 and
0.011 across the four steps, so it halves by ten to fifteen lots and is flat after. Below ten a
drawing floor starts paying steeply in redundancy with a surface the chart already carries.

⚠️ **The grid is load-bearing and getting it wrong fabricates a cross-product difference.** On a
one-point Nasdaq grid rather than the profile's five-point one, NQ reads 243 bins a session, 24.5%
overlap and 0.335 at ten lots, which presents as NQ's size being far more independent of its volume
than the other two. It is not. Correcting the grid moves those to 50, 33.3% and 0.458, in line with
gold. Any statement about bins inherits 7.2, and finer bins mechanically lower both statistics.

🔑 **What the entry is for.** The 20/25/15 print gates are calibrated, and 7.12 measures that they
still are on notional parity and on tail density. Both of those calibrations are about **how often a
message fires and what the models are told is large**. Neither is a statement about how many marks a
chart should carry over nine hours, and the flat decay above says the tape offers no natural answer at
20 either. So the number is doing two jobs, one of which was specified and one of which it inherited.

*Not measured and it matters:* whether a ten-lot print means anything a twenty-lot print does not.
Everything here counts marks and measures how much they duplicate the profile. Nothing measures
whether either predicts a move, which is 7.13's open question restated one floor lower.

---

## 7.15 Ninety-six percent of level reactions are the grind case, and half the breaks were never confirmed

**Manual:** trader. **Evidence:** *measured*, over 81 days; the explanation is *mechanism*. **Date:**
2026-08-27.

**Source:** `booksmart_data.level_reactions`, production, every row carrying a terminal `scenario`.
7,162 reactions over the 81 days to 2026-08-27 across four contracts and 353 distinct level prices. The
mechanism half is `indicators/liquidity/level_reaction.py`, `_reversal_step`, and `_break_step`, against
the `HeatmapConfig` defaults.

| `scenario` | label | n | share |
|---|---|---|---|
| `S5_WATCH` | WATCH | **6,880** | **96.1%** |
| `S2_CONFIRMED` | BROKEN | 235 | 3.3% |
| `S3_CONFIRMED` | TRAP | 24 | 0.34% |
| `S1_CONFIRMED` | HELD | 16 | 0.22% |
| `S6_PHANTOM` | PHANTOM | 6 | 0.08% |
| `S4_BALANCE` | BALANCE | 1 | 0.01% |
| `NAKED_*`, `VALUE_*` | four states | **0** | none |

**One outcome is the population and the other nine share four percent.** A reaction flag on the chart
is, on any prior, a WATCH. The mechanism explains it: S5 fires on three tests inside 45 minutes **or** a
refill sequence that decreased three times running, and a terminal recycles the level straight back to
TRACKING, so one stubborn level re-emits S5 all session. Every other terminal needs a conjunction of
three or four conditions to hold at once. S5 is therefore not really an outcome in the sense the other
labels are; it is a recurring status on a level that will not resolve.

**Of the 235 breaks, 125 were never confirmed.** The acceptance clock starts when price pushes beyond
the bin and runs for 120s. On expiry the monitor emits `S2_CONFIRMED` **whether or not the volume test
passed**: at or above 150 contracts traded beyond, confidence is 0.9 when the block was eaten and 0.75
when it was pulled; under 150, it emits the same terminal at confidence **0.5** with
`evidence.path = "ambiguous"`, on an explicit in-code decision to default to continuation. Measured, that
ambiguous arm is 125 of 235, **53.2%**. The confirmed remainder is 94 eaten against 16 pulled, so a break
that does earn acceptance is almost always one that traded through rather than one that was withdrawn.

**Every HELD, BALANCE, and PHANTOM in the window is gold.** ESU6 produced nothing but 717 S5, 8 S2, and
1 S3; NQU6 produced nothing but 1,116 S5, 46 S2, and 1 S3. Neither index future has produced a single
HELD reading in 81 days, while GCQ6 and GCZ6 produced 16 between them.

**What follows for a reader.** BROKEN at 0.5 is not a weak break; it is the monitor reporting that the
level went unresolved and that continuation was assumed on its behalf, which is a weaker claim than the
word carries, and it is the majority case. On this terminal the confidence field is not decoration, it is
the part that says whether anything was confirmed. Read HELD as the rare event it is rather than as the
natural opposite of BROKEN: BROKEN outruns it about fifteen to one, and on ES and NQ it has never fired
at all. WATCH is the default state of the machine and carries almost no information on its own.

*Not measured and it matters:* the four zero rows are not evidence the naked and value paths are broken,
because the value pair is flag-gated and the naked path needs a Tier-C high or low with no resting block
at all; this counts occurrences, not opportunities. Nothing here measures what price did after each
label, so none of this says a HELD is worth trading or a 0.5 BROKEN is not. The window spans a contract
roll, so GCQ6 and GCZ6 are the same instrument at different times and their rows should not be read as
two independent samples. And S5's dominance is a count of emissions rather than of levels: 353 distinct
prices produced 6,880 of them, so the rate per level is the figure that would actually calibrate a
filter, and it is not computed here.

# 8. How the streams are read

Eleven doctrine rulings settled on 2026-08-22 when the operator answered the 25 open design questions
in `tasks/signal-redesign-workspace-plan-2026-08-21.md`. They are *convention* rather than *measured*:
each is a decision about what an event MEANS, taken so that the code has something to be right or
wrong about, and several carry a deferred measurement that may revise them. The engineering half of
those answers is in `docs/work-inventory.md` D372 and does not belong here; what follows is only the
part that is a claim about the tape. Where an answer has a measurement pending, the row that tracks it
is named.

## 8.1 The flip from continuation loading to a trap being set is resolved by an event, not by a clock

**Manual:** trader. **Evidence:** *convention*. **Date:** 2026-08-22.

One-sided pressure that runs for many buckets with no price progress is the same reading at minute two
and at minute forty. What changes it is not elapsed time and not the magnitude of the pressure, but a
level breaking or a level holding. So no timeout constant enters the design, and no pressure threshold
gets to declare a trap on its own.

The reason to prefer the event is that the alternative encodes an assumption nobody can defend: a
duration cutoff asserts that pressure decays into a trap at a particular age, which is a claim about
patience that varies by session, by product and by what else is on the tape. The event is observable,
the clock is a guess wearing a number.

*Not measured and it matters:* whether the resolving event arrives often enough for this to be
actionable. If a large fraction of loading episodes end without either a break or a defended hold, the
design has no verdict for them and the honest label is unresolved rather than trap.

## 8.2 Session cumulative delta is day-anchored, and a killzone reset erases exactly what it exists to carry

**Manual:** trader. **Evidence:** *convention*. **Date:** 2026-08-22.

Session CVD earns a seat as a running conviction input because the classifier reads only rolling
windows, so "buyers have been net long all day" is invisible to the vote even though the tracker
computes it. The anchoring is the whole of the input. A CVD reset at each killzone boundary produces a
number that is accurate and useless: it says what happened since the last reset, which is what the
rolling windows already say.

The claim is that a session has one accumulation story, not four, and the value of the input is that it
spans the boundaries the other inputs stop at.

## 8.3 A rejection is worth about double a hold as reversal evidence, because surplus outranks sufficiency

**Manual:** trader. **Evidence:** *convention*. **Date:** 2026-08-22.

A HELD absorption event proves the defenders had ENOUGH size to stop the aggression. A REJECTED event
proves they had MORE than enough, because price was pushed back through the aggressor's own level. The
two are not degrees of the same fact: one is a boundary condition and the other is evidence of surplus
capacity that was not needed to hold and was spent anyway.

The doubling is a prior, not a measurement, and it is deliberately coarse. What it encodes is only the
ordering plus a rough sense that the gap is large rather than marginal.

*Not measured and it matters:* whether the follow-through after REJECTED actually differs from HELD by
anything like a factor of two, and whether the difference survives conditioning on distance from value.

## 8.4 The absorption stream is all drama and no denominator, so any probability attached to it is conditioned on firing

**Manual:** trader and risk. **Evidence:** *mechanism*. **Date:** 2026-08-22.

Fizzles, the bursts that resolved into nothing, never reach the AI at all. Only events that fired are
delivered. So "absorption at this level" carries no base rate: the model sees the numerator and never
the denominator, and every probability it forms is implicitly conditioned on an event having occurred
rather than on how often occurrence means anything.

The fix ruled on is to deliver fizzle counts as context, which turns a stream of verdicts into a
frequency. Six bursts that died at this level before this one held is a different fact from a hold with
no history, and today the two are indistinguishable downstream.

This is a property of the delivery path rather than of the market, which is why it is labelled
*mechanism*. It is recorded here because it silently biases every reading built on the stream.

## 8.5 Concentration outranks size: a high-HHI burst says more than a single large print, and a low-HHI burst of the same volume says least

**Manual:** trader. **Evidence:** *convention*. **Date:** 2026-08-22.

Given the same traded volume, the ordering is a concentrated burst first, one large print second, a
diffuse burst last. A concentration index near one means a single actor is working a meta-order, which
is persistent intent and tends to continue. The same volume spread thinly across many participants is a
crowd event, usually news-driven, and usually mean-reverting once the crowd is finished.

The single large print sits between them because it demonstrates one actor with size, but says nothing
about whether that actor is still working. The burst says the actor is still there.

*Not measured and it matters:* where the concentration cut actually falls on gold. The ordering is
defensible without a number; acting on it needs one.

## 8.6 A level price will not reach carries location only, because its stacking and pulling cannot be tested

**Manual:** trader. **Evidence:** *convention*, resting on a *measured* boundary. **Date:** 2026-08-22.

The book shows intent before it trades, and the price of that privilege is that intent can be withdrawn
for free. Distance is what decides whether the intent is testable. On all three products the near cut
lands within four per cent of the median half-hour's travel, so near operationally means reachable
inside about thirty minutes. Beyond that, size sitting on the book is scenery: it can be stacked or
pulled at no cost and nothing will come to ask whether it was real.

So far states contribute LOCATION and nothing else. They mark where a level is, not what anyone at that
level intends. Near states carry the fill-versus-cancel question, which is the part that is worth
weighting, and among them the rarest and best evidenced ranks highest: absorption is prints-confirmed
and cannot be faked, a defended level or an unfilled pull is inference from the book alone.

*Not measured and it matters:* whether the episode layer's own near cut should be tighter than the
marker's. The primitives are persisted so the boundary is fittable by query, and that fit is DE-6.

## 8.7 The session-anchored profile is the market's memory; a rolling window forgets the morning

**Manual:** trader. **Evidence:** *convention*. **Date:** 2026-08-22.

Once a session is mature, the session-anchored volume profile matters more than the rolling
120-minute developing window. The rolling window is the right instrument early, when there is nothing
else, and the wrong one late, because it discards the part of the session that established where
business actually got done.

Value exists to answer where the market last agreed on fair. A window that forgets the morning answers
a narrower question, which is where it has agreed recently, and that is a question the flow streams
already answer better.

## 8.8 Value does not vote, because a map should not vote

**Manual:** trader. **Evidence:** *convention*. **Date:** 2026-08-22.

Value stays voteless by design even once it has a real classifier available. It is the slowest and most
load-bearing stream in the stack, and it is the only one with no vote, which reads as a defect until the
question is put plainly: value tells you WHERE YOU ARE, not what to do.

Every other stream describes behaviour relative to the agreement value records. Giving the map a vote
in the same tally as the behaviour it provides the frame for double-counts the frame, and it makes the
geometry compete with the flow rather than locate it.

## 8.9 A blunt regime call may subtract conviction without being trusted to add it

**Manual:** trader and risk. **Evidence:** *convention*, resting on a *mechanism*. **Date:** 2026-08-22.

The options regime call is literally the sign of one number, total gamma exposure. It is a climate
reading with wide error bars, not a signal. The asymmetry ruled on follows directly: a mean-reversion
regime fades continuation conviction, and a momentum regime gets NO mirror that adds conviction back.

The general form is worth carrying past this one case. An instrument accurate enough to warn is not
automatically accurate enough to encourage, because the two errors cost differently: a false damp
forgoes a trade, a false boost takes one.

## 8.10 Gold's options field is structurally poorer than the index products', so the dimension is weighted per product

**Manual:** trader. **Evidence:** *mechanism*. **Date:** 2026-08-22.

Two facts about the plumbing, not about gold's behaviour. The GC chain carries monthly expiries only and is thin, so its
walls move slowly and carry less information than ES and NQ walls of nominally the same shape. And the
dealer-flow enrichment, vanna and charm, exists only on the CBOE path, which serves ES and NQ; GC runs
on the Rithmic path and never sees it.

So a uniform weight across products does not treat them equally, it overweights the product with the
worst data. The per-product weight is what makes the treatment equal.

## 8.11 A campaign is repeated by definition, so one burst does not arm the ledger

**Manual:** trader. **Evidence:** *convention*. **Date:** 2026-08-22.

Arming the loading ledger requires two or more same-side bursts within a window rather than one. A
single burst is an event; a campaign is a pattern, and the word carries the repetition. Arming on one
burst admits every one-off into the population and poisons whatever base rate the logged episodes are
supposed to establish.

This is the log-mode prior only. Both definitions are measured from the same logged episodes and the
prior is what the fit moves away from, which is DE-8.

## 8.12 Net delta over a window is small and product-scaled, so a p95 reward floor is silent by construction

**Manual:** trader. **Evidence:** *measured*. **Date:** 2026-08-24.

Measured over `public.delta_metrics`, 14 days to 2026-08-24, GCZ6 178,738 samples, ESU6 222,627, NQU6
279,913. Median absolute net delta per window, in contracts:

| TF | GC | ES | NQ |
| --- | --- | --- | --- |
| 5m | 41 | 99 | 65 |
| 10m | 60 | 150 | 97 |
| 15m | 76 | 196 | 125 |
| 30m | 116 | 324 | 182 |
| 1h | 181 | 523 | 250 |
| 4h | 399 | 1,372 | 701 |
| 8h | 594 | 1,905 | 884 |

Two things follow. The scale is product-specific by a factor of two to three, so any absolute contract
count applied to all three products is a different percentile on each one. And the numbers are small in
absolute terms: gold's typical five-minute window nets 41 contracts, which is well under one percent of
the volume that traded in it. Aggressor flow over a short window is close to balanced almost all the
time, and the interesting readings are the tail.

That is what makes the p95 reward-floor rule of `docs/es-calibration-plan.md:238` a rare-event gate
rather than a status threshold. A floor at p95 is cleared on about one sample in twenty per timeframe
by definition, so any surface gated on it is quiet by design, not by fault. Measured against the
per-product floors in force, the clear rate runs 1.7% to 7.5% on GC, 7.6% to 16.6% on ES and 7.6% to
16.3% on NQ, rising with the window because longer windows accumulate more one-sided flow.

Two corrections to the record fall out of the same measurement. The plan's claim that GC's floors "sit
at p93 to p96 across all seven horizons" holds at 5m and 8h only; on the stored tape the 10m through 4h
floors sit at p96 to p98, because GC's measured p95 is 290 / 361 / 520 / 677 / 1,273 against floors of
400 / 500 / 600 / 800 / 1,600. And the contract roll is not the cause: GCQ6 and GCZ6 p95 agree within
about 10% at every horizon, so the prior front month carried the same distribution.

The sampler writes no rows for dead tape. All 249,843 GCZ6 rows carry `trade_count > 0`, so these
percentiles are live-tape percentiles already and need no session filter.

## 8.13 The ATR needs fifteen unbroken quarter hours, so a restart leaves the stop blind for nearly four

**Manual:** both. **Evidence:** *measured* for the requirement and the restart cost;
*not measured and it matters* for the nightly consequence at the end. **Date:** 2026-08-24.

**Source:** `src/booksmart/signals/geometry.py:230` and `:264`; production
`booksmart_data.signal_attempts.atr_points`, the first day that column existed.

The averaged true range behind the fallback stop is not built from minutes. It is built from
**15-minute buckets, and it needs fifteen of them, contiguous**, each holding at least 12 of its 15
minutes. Fifteen rather than fourteen is the ordinary fencepost: fourteen ranges need fifteen closes.
It also computes over live tape only, so bars written by a history heal to close a restart gap do not
count, which means **the heal closes the gap for everything except the ATR**.

Measured on 2026-08-24 against a restart at 11:17Z. Live tape resumed at 11:19, so the first whole
bucket was 11:30 and the fifteenth closed at 15:15. Every attempt carried no ATR until then, **72 of
them**, and all three products carried a value on the very next round at 15:20: gold 15.64 points,
the S&P 9.89, the Nasdaq 69.04. **The blind window is three hours forty-five minutes after any
restart**, and because emission is itself conditional on the ATR, what a restart costs is emissions
rather than merely stops. That day it took the whole New York morning in gold.

**The part that is not measured and matters.** Gold's tape carries no bars in the 21:00 to 22:00 UTC
hour, which 3.11 measures as near-empty on both writers. Four consecutive buckets must therefore fail
the 12-bar minimum every single day, and the lookback is only three buckets longer than the window,
so the run cannot reach across the gap. **That predicts the ATR goes dark from about 21:00Z to about
01:45Z every night on all three products, independently of any restart.** It has not been observed,
because
the column is one day old at the time of writing; the first chance to check it is the following
morning.

If it holds, the consequence is not confined to the quiet part of the night. Gold's mean per-minute
volume by UTC hour over the seven days to 2026-08-24 runs 46 at 20:00, nothing at 21:00, 42 at 22:00
and 49 at 23:00, but then **83 at midnight and 126 at 01:00**, against a 329 peak at 13:00. So the
predicted dark window would end only after gold's busiest overnight hour had already passed.

**The practical corollary for anyone scheduling a restart.** The cheapest three hours forty-five
minutes in gold's day begins at **20:00Z**, because it spans the two quietest live hours with the
dead break in the middle. The most expensive begins in the New York morning, which is where a restart
naturally lands if nobody checks.

### 8.13a Update, 2026-08-24 22:30Z: the restart cost is confirmed twice, the nightly prediction is confirmed in part and wrong in two details

**Evidence:** *measured* throughout, from `booksmart_data.signal_attempts` at attempt resolution.
The relight half is still *not measured and it matters*.

**The three-hour-forty-five-minute restart cost is confirmed on a second, independent event.** GC was
recreated at 16:14:52Z. Its last ATR before that was **16.95 at 16:10:00Z** and its first after was
**11.56 at 20:00:00Z**, with every attempt between carrying NULL. That is 3 h 45 min from the
recreate, and it also settles a question the first measurement could not: a container **recreate**
costs exactly what a full restart costs, because the ATR is rebuilt from live tape either way. Note
the relight lands on 20:00 rather than 20:15 because the tape resumed within seconds of 16:14:52,
so the 16:15 bucket cleared the 12-bar minimum and counted as the first of the fifteen.

**The nightly prediction holds where it can be tested.** At 22:00, 22:10 and 22:20 every attempt on
all three products carries NULL. The window is real and it is not restart-driven, because ES and NQ
had not restarted.

**Correction 1, and it is why the window cannot be read off this column alone: there are no attempts
at all between 21:00Z and 22:00Z.** Not attempts carrying NULL, no rows. All three products stop and
resume together at 22:00. So for that hour the ATR is neither dark nor lit in the record, and a query
that counts NULL attempts will silently skip the very hour the prediction is about. Anyone testing
this needs to check for **absent rows**, not null values.

**Correction 2: the onset is neither a clean 21:00 edge nor simultaneous across products.** ES and NQ
began failing at **20:30**, and they flickered rather than switching: NULL at 20:30, a value again at
20:40 (ES 6.66, NQ 40.52), NULL at 20:50. GC stayed lit through 20:50 at 9.80. The flicker is what a
marginal 12-of-15-minute bucket test looks like as the index products thin into the break, and gold
holds longer because its evening minute coverage is better. The prediction's "on all three products"
is right about the destination and wrong about the path.

**Still open: the relight.** The predicted return is ~01:45Z, being 22:00 plus fifteen quarter hours.
It was not observable at the time of writing, and a deploy was under discussion for that night which
would have masked it by imposing a restart window of its own. It is a nightly event, so the next
clean observation is any morning after an undisturbed night: query `signal_attempts` for the first
non-NULL `atr_points` after 22:00Z and compare against 01:45.

### 8.13b Update, 2026-08-25 04:35Z: the relight is measured, and the nightly break decomposes into two mechanisms in series

**Evidence:** *measured*, from the same source at the same resolution as 8.13a. This closes the last open half of
8.13. The night of 2026-08-24 into 08-25 was undisturbed, so it is the clean observation 8.13a asked
for.

**The relight is 01:50:00Z on all three products, against a prediction of 01:45Z.** Attempts run on a
ten-minute cadence, six an hour on the exact minute, so 01:50 is the first sample at or after the
predicted time and the previous sample at 01:40 was still NULL. The measurement therefore bounds the
true return to the interval (01:40, 01:50], and the prediction falls inside it. Confirmed to the
resolution of the instrument, which is as tight as this column can be read.

| Product | Last ATR before the break | First ATR after | Value at relight | Dark for |
| --- | --- | --- | --- | --- |
| ESU6:CME | 08-24 20:40:00Z | 08-25 01:50:00Z | 4.02 | 5 h 10 min |
| NQU6:CME | 08-24 20:40:00Z | 08-25 01:50:00Z | 34.27 | 5 h 10 min |
| GCZ6:COMEX | 08-24 20:50:00Z | 08-25 01:50:00Z | 10.45 | 5 h 00 min |

**The onset is staggered and the relight is not, and that asymmetry is the useful part.** 8.13a
measured the products falling out one at a time, ES and NQ flickering from 20:30 and gold holding to
20:50, and this night reproduces it: ES and NQ last carry a value at 20:40, GC at 20:50. All three
return on the same attempt. A thinning tape degrades each product on its own coverage, so the way out
is ragged; a hard resume starts every product's rebuild from the same instant, so the way back in is
not. Do not expect the two edges to look alike.

**So the five-hour break is not one phenomenon. It is two in series, and only the second is ours.**
The exchange halt runs 21:00Z to 22:00Z and leaves **no attempt rows at all**, which reproduces
8.13a's Correction 1 on a second night. Tape resumes at 22:00. `MinuteBarATR` then needs fifteen
contiguous quarter-hour buckets of live tape, which is 3 h 45 min, landing at 01:45. The first sample
that can see it is 01:50. Every figure in the table above follows from those two facts, so the
mechanism is now derived rather than merely observed.

🔑 **The consequence for operations is the part to carry.** The halt is fixed and costs an hour. The
rebuild is ours and costs 3 h 45 min, and it is the same 3 h 45 min a restart or a recreate costs at
any other hour, because the cause is identical. A recreate taken during the halt therefore costs **no
extra ATR blindness at all**: the tape is already stopped, the ATR is already going to rebuild from
22:00, and the window closes at 01:45 whether or not a container was replaced inside it. A recreate
at any other hour costs a fresh 3 h 45 min on top of whatever else is happening. That makes 21:00Z to
22:00Z the cheapest hour in the day to deploy, and it is the reverse of the usual instinct to wait
for the quiet small hours, which are precisely when the rebuild is running.

Stated narrowly on purpose: this is a claim about **ATR blindness only**, which is what 8.13 measures.
A recreate still discards other warm state, still reconnects the feeds, and still detonates any
staged `.env.prod` edit, and none of those are cheaper inside the halt than outside it. *Not measured
and it matters:* what the rest of that warm state costs to rebuild, and whether any of it also lands
near 3 h 45 min.

## 8.14 Aggressor delta starts agreeing with price at about one and a half times a product's own median, and then stops improving

**Manual:** trader. **Evidence:** *measured*. **Date:** 2026-08-24.

8.12 established that net delta over a window is small and product-scaled. This asks the next
question: at what size does the sign of that delta start telling you anything about the sign of the
price change over the same window?

Method. One sample per instrument per minute of the 30m `public.delta_metrics` row, joined to
`public.minute_bars` closes at the sample minute and thirty minutes earlier, over 2026-08-04 to
2026-08-24 on GCZ6, ESU6, and NQU6. "Agreement" is the share of samples where net delta and the price
change over the same window carry the same sign. Zero-delta samples are excluded. A flat price counts
against agreement, which is conservative.

Agreement by decile of absolute delta, with the decile's median size in contracts:

| Decile | GC size | GC agree | ES size | ES agree | NQ size | NQ agree |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 8 | 49.0% | 17 | 49.5% | 12 | 50.2% |
| 2 | 24 | 55.0% | 55 | 56.9% | 36 | 53.2% |
| 3 | 44 | 59.7% | 96 | 62.9% | 62 | 65.7% |
| 4 | 64 | 64.1% | 141 | 64.2% | 91 | 73.2% |
| 5 | 84 | 68.4% | 194 | 65.9% | 125 | 78.0% |
| 6 | 109 | 76.3% | 260 | 71.4% | 160 | 80.6% |
| 7 | 144 | 78.9% | 361 | 63.9% | 209 | 88.3% |
| 8 | 185 | 80.8% | 503 | 65.8% | 284 | 86.9% |
| 9 | 257 | 80.2% | 851 | 66.3% | 428 | 86.0% |
| 10 | 432 | 75.2% | 1,706 | 85.6% | 828 | 84.0% |

**The bottom decile lands on 49.0%, 49.5% and 50.2%. That is the control, and it passes**: when the
window nets almost nothing, the sign of what it nets is a coin flip on all three products, which is
what a working instrument should say. It also means the curve above it is measuring something rather
than reflecting how the two series were built.

Normalising size by each product's own median absolute 30m delta (GC 128, ES 278, NQ 180) makes the
shape comparable:

| Size in medians | GC n | GC agree | ES n | ES agree | NQ n | NQ agree |
| --- | --- | --- | --- | --- | --- | --- |
| under 1x | 3,796 | 62.2% | 3,365 | 61.4% | 3,934 | 66.6% |
| 1x to 2x | 1,552 | 79.7% | 1,168 | 66.0% | 1,435 | 87.5% |
| 2x to 3x | 537 | 79.0% | 466 | 62.0% | 538 | 85.9% |
| 3x to 5x | 328 | 81.7% | 451 | 72.3% | 463 | 82.1% |
| 5x to 8x | 69 | 63.8% | 318 | 88.1% | 172 | 86.6% |
| 8x plus | 20 | 0.0% | 132 | 89.4% | 100 | 88.0% |

Three readings.

**The information arrives early and then stops.** Gold and the Nasdaq are already at 79.7% and 87.5%
in the first band above their own median, and neither improves materially over the next two bands.
Whatever a large delta reading is worth, most of it is present by about one and a half times typical
size. Demanding several times typical size buys little and costs most of the occasions.

**The three products are not equally delta-driven.** In the 1x to 2x band the Nasdaq reads 87.5%,
gold 79.7% and the S&P 66.0%. The S&P needs five times its own median before it reaches the high
eighties. So the same normalised size does not carry the same weight across the three, and the S&P is
the one where aggressive flow most often fails to move price, which is consistent with 1.10 and 1.16
finding its touch an order of magnitude deeper than the other two: there is more resting size there
to absorb it.

**Gold's far tail may invert, and this is labelled *not measured and it matters*.** Gold's 5x-to-8x
band reads 63.8%, below every band from 1x to 5x, and the 8x-plus band reads 0.0%. The second of
those is **one hour on one day**, 20 overlapping samples of a single episode, and is not evidence of
anything; it is reported only so nobody rediscovers it and believes it. The 5x-to-8x band is weaker
but real, 154 samples spread over 23 hours on 13 days. Neither the S&P nor the Nasdaq shows it. The
mechanism it would fit is absorption, aggressive flow arriving into size that holds and does not move
price, which is the reading 1.21 already describes on the book side. It needs its own measurement
before anyone acts on it.

**Caveat that bounds all of the above.** Consecutive samples are one minute apart on a thirty-minute
window, so they share twenty-nine thirtieths of their input and the effective sample count is far
below the row count. The shape of the curve is robust to that; the precision of any single cell is
not.

## 8.15 The S&P reaches burst-scale volume at a single price by ambient churn, and sub-minute vibration dwarfs the current break bands on all three products

Measured, 2026-08-25, seven RTH days of `minute_bars` and ten days of emitted sweep events; the full
audit is `docs/absorption-sweep-audit-2026-08-25.md`.

Median RTH one-minute range, in each product's own ticks: S&P 8, gold 22, Nasdaq 50. Even the
quietest quartile of minutes (6 / 14 / 35 ticks) exceeds every configured break band (3 / 5 / 12
ticks), so over any 45-second window, ordinary vibration alone crosses the band on all three
products.

The products differ sharply in how a fixed per-level volume threshold is reached. Gold's tape
reaches 50 contracts at one price inside 45 seconds only through a genuine burst: its emitted
sweeps run 91% one-sided with a median 0.88 delta ratio over 8.5-second windows of 23 trades. The
S&P's book is thick enough that ambient two-way churn concentrates 500-plus contracts on one level
in half a minute with no burst at all: its emitted "sweeps" run 19% one-sided, median delta ratio
0.10, 457 trades of 1.4 lots each. The Nasdaq sits between (63% one-sided, 0.47). Mechanism: the
S&P's median RTH minute prints 1,864 contracts across a median 8-tick range, so a handful of levels
soak the whole minute's volume; gold's 123 contracts spread across 22 ticks leave every level thin.
This is the same thick-book character that 8.14 reads from the delta side, where the S&P is the
product whose aggressive flow most often fails to move price.

Consequence for any level-based detector on these products, and the reason this entry exists: a
volume trigger alone does not select bursts on the S&P, and a displacement band sized below the
one-minute noise floor does not select breaks anywhere. Both selections must be made against the
product's own measured ambient distribution, not carried across products by ADV or ATR scaling.

## 8.16 Four in five flow-absorption events resolve to nothing in five minutes, and absorption beats continuation by only about seven to four

Measured, 2026-08-25, on all 302 rows of `booksmart_data.flow_absorption_events` dated 2026-07-08
through 2026-08-25, against `public.minute_bars` closes. A dispatched probe measured this first and
it was then re-run independently here; both readings agree exactly. The query is stated below so the
next session re-measures rather than re-argues.

Forward measure, deliberately not the `directional_return_points` already on the row, which is
trailing and near-always satisfied: take the close of the minute the event landed in, take the close
five minutes later, sign it by the aggressor's own side, and judge it against **that event's own**
`returns_floor_points`.

| outcome at +5 min | meaning | rows | share |
|---|---|---|---|
| moved AGAINST the aggressor by at least the floor | the absorption held | 40 | 13.2% |
| moved WITH the aggressor by at least the floor | the aggressor went through | 23 | 7.6% |
| neither | no verdict in the window | 239 | 79.1% |

Zero rows are missing a bar at either end, so the 79.1% is a real outcome rather than a coverage
hole. The split by aggressor side is even (BUY 16/11/114, SELL 24/12/125), so the asymmetry is not
one side of the book.

Two things follow, and the second is the one that matters for anything built on this feed. First,
the event does carry information: absorption holding beats the aggressor breaking through by about
seven to four, which is a real edge over a coin. Second, **the dominant outcome by far is silence**,
so any episode detector folding this feed in should expect roughly four rows in five to resolve as a
non-verdict, and a design that reads a non-verdict as a failure would report this feed as far worse
than it is. Sizing the window or the floor differently is a separate question this does not answer.

```sql
WITH e AS (SELECT id, ts, instrument, side, returns_floor_points
           FROM booksmart_data.flow_absorption_events),
     c AS (SELECT e.*,
       (SELECT b.close FROM public.minute_bars b WHERE b.instrument = e.instrument
          AND b.timestamp = date_trunc('minute', e.ts)) AS c_at,
       (SELECT b.close FROM public.minute_bars b WHERE b.instrument = e.instrument
          AND b.timestamp = date_trunc('minute', e.ts) + interval '5 min') AS c_5 FROM e)
SELECT CASE WHEN c_at IS NULL OR c_5 IS NULL THEN 'missing_bar'
  WHEN (c_5 - c_at) * (CASE WHEN upper(side) LIKE 'B%' THEN 1 ELSE -1 END)
       <= -returns_floor_points THEN 'against'
  WHEN (c_5 - c_at) * (CASE WHEN upper(side) LIKE 'B%' THEN 1 ELSE -1 END)
       >=  returns_floor_points THEN 'with'
  ELSE 'neither' END AS bucket, count(*) FROM c GROUP BY 1 ORDER BY 2 DESC;
```

## 8.17 A level that holds against a large print in trend is rare enough that stored gold tape may hold no clean example

Measured by a dispatched probe on 2026-08-25 and **not independently re-run here**; the full
candidate tables are in `docs/p3-fixture-probe-loading.md`. Recorded now because it shaped a fixture
and will shape a detector, and because a later session should either confirm it or retire it.

The probe went looking for a level resolution that ends in a HOLD: a large print attacking a tracked
level while the regime is trending, where the level then defends itself rather than giving way. In
the two gold trending windows the stored event tape covers, **every other in-band print resolved
BROKEN**, and the single hold candidate had exactly one qualifying defensive signal inside fifteen
minutes, with a REJECTED absorption at the same instant arguing the other way.

What this is evidence of is deliberately narrow. It is two windows on one product, so it is not a
base rate for holds, and the search was over emitted events rather than over the raw tape, which
means it inherits whatever selection the absorption and marker detectors already apply. What it does
say is that the hold branch of any level-resolution pattern cannot be validated from this tape as it
stands, so that arm has to be constructed rather than replayed, and the branch's real base rate is
an open question worth measuring properly before anything is conditioned on it. See 8.15 for the
neighbouring finding that break bands themselves sit inside the one-minute noise floor on all three
products, which is one plausible reason BROKEN dominates.

## 8.18 Range is not excursion, and conditioning on active minutes almost exactly cancels the difference

Measured, 2026-08-25, 14 days of RTH `public.minute_bars`, 3,910 minutes per product, in each
product's own ticks. This is the calibration behind the recalibrated break and hold bands, and it
corrects a magnitude stated in `tasks/absorption-sweep-fix-plan.md`.

A level detector that opens a candidate at a price and watches for 45 seconds measures **excursion
from a fixed anchor**, which for a one-minute bar is `greatest(high - open, open - low)`. It does
not measure **range**, `high - low`. The two are routinely conflated, and 8.15 quotes the range.

| product | range p50, all minutes | excursion p50, all minutes | excursion p50, active minutes | excursion p90, active minutes |
|---|---|---|---|---|
| ES | 7 | 6 | 8 | 15 |
| GC | 19 | 15 | 23 | 46 |
| NQ | 45 | 35 | 52 | 109 |

Two effects run in opposite directions and very nearly cancel. Excursion is about **0.78 of range**
on the same minutes (ES 0.86, GC 0.79, NQ 0.78), because a bar's high and low usually sit on
opposite sides of its open. Restricting to **active minutes** (volume at or above the product's
own median minute volume) raises excursion by about **1.45**. The product of the two is
close to 1, which is why the median excursion on active minutes (8 / 23 / 52) reads almost
identically to the median range on all minutes (7 / 19 / 45) and can be mistaken for it. They are
different statistics on different samples that happen to agree.

**The correction.** The plan records that range "overstates one-sided excursion by roughly 2x". It
does not. Measured on the same minutes the factor is **1.17 to 1.29**, not 2. The 2x figure came
from a theoretical expectation rather than from this tape and was never measured. It changed no
band, because the bands were computed from the excursion expression directly rather than by
deflating a range, but the number should not be carried forward.

Consequence for calibration on these products: state which statistic and which sample a threshold
was cut from, because on this tape the two most natural choices differ by a factor of about 1.85
(all-minute excursion p50 versus active-minute excursion p50) while two others agree by accident.

## 8.19 No sweep or absorption class shows forward directional edge distinguishable from a coin flip

Measured, 2026-08-25, on the full stored history 2026-06-08 to 2026-08-25: 1,742 rows of
`public.sweep_events` and 1,292 of `public.absorption_events`, scored against `public.minute_bars`
closes at +1m, +5m and +15m, signed into the event's own direction. Twenty-four cells, four classes
(one-sided sweep, mixed sweep, HELD, REJECTED) across three products.

The continuation rate against a 0.5 null, largest |z| in any cell, is **2.31**. The Bonferroni
threshold for 24 comparisons is **2.87**, so nothing clears it. Events also arrive in bursts that
share forward windows, so effective n is below row n and the true z values are smaller still. Gold's
one-sided sweeps, the class with the most rows at 792 and the cleanest label at 91% one-sided, read
**0.472 at five minutes and 0.494 at fifteen**, which is as flat as the sample can express.

**A prediction stated before the run was refuted.** The prediction was that gold's one-sided sweeps
would show continuation. They do not. Recorded here because the refutation is the finding: the
mechanism looked sound from the tape's construction and did not survive contact with the outcome.

**What this does and does not license, and the boundary matters.** It does not license "these events
are worthless". Close-to-close return at a fixed horizon is a crude instrument; these events are
context fed to specialists alongside other dimensions rather than standalone entry signals; and an
absorption HELD asserts something about a **level**, not about the next five minutes' close. What it
does license is refusing to certify any change to this channel by a forward-return yardstick, since
an instrument that cannot discriminate cannot certify. The open question is whether the channel
carries information under some conditioning at all, which needs its own design: conditional on level
and regime, and scored by excursion against the level rather than by close-to-close return. Until
that is measured, no probability quoted off this channel is supported. Neighbouring entries: 8.16
measures the same flatness on the separate flow-absorption table, and 8.4 makes the prior point that
any probability attached to this stream is conditioned on it having fired at all.

## 8.20 A bigger volume bucket buys much less smoothing than averaging predicts, because flow inside a bucket is strongly autocorrelated

Measured, 2026-08-25, on the NY session only (13:00 to 22:00 UTC) across 2026-08-17 to 08-22, from
`public.svi_metrics` joined to live-sourced `public.trades`. Prints per bucket, computed as
`bucket_volume / avg_trade_size`, and the standard deviation of `signed_pressure_short`:

| product | bucket_volume | prints per bucket | SD of signed pressure |
|---|---|---|---|
| GC | 400 | 354 | 0.07139 |
| NQ | 1500 | 1379 | 0.04782 |
| ES | 4000 | 2774 | 0.04049 |

The ordering is what averaging predicts: a bucket holding more prints produces a signed pressure
closer to zero. The **rate** is not. If the prints in a bucket were independent draws, the standard
deviation would fall as the inverse square root of their count, giving an exponent of 0.5. Measured,
it is **0.2947** for NQ against GC and **0.2755** for ES against GC, so the measured widths sit
**1.32 and 1.59 times** above what independence predicts. ES averages nearly eight times as many
prints as gold and gets about a 1.8-fold reduction in noise where independence would give 2.8.

The mechanism is that trades inside one bucket are not independent: they arrive in directional runs,
so a bucket is closer to a handful of correlated episodes than to three thousand separate votes.

**The practical consequence is a bad trade, and it is worth stating plainly because the intuition
runs the other way.** Enlarging a bucket costs lag in proportion to its size, since a bucket that
holds twice the volume takes about twice as long to fill, while it buys noise reduction only as
roughly the fourth root of that size. Anyone proposing a larger bucket to get a cleaner pressure
read should expect to pay full price in staleness for a fraction of the promised smoothing. This
sits beside D387's separate finding that the cross-session ratio of prints per bucket is invariant
under any uniform resize, and the two together are why resizing keeps failing to solve the problems
it is reached for.

## 8.21 The chance of travelling a fixed distance in an hour swings from nothing to certainty between adjacent clock hours, so a session-average baseline describes no hour in the session

Measured, 2026-08-26, over 2026-08-25 18:20Z to 2026-08-26 03:46Z, from `public.minute_bars` on all
three products. For every minute of the window with a full hour of tape after it, the question asked
is whether maximum favourable excursion over that hour reaches a T3-scale distance, which is
`3 * min_t1_ticks * tick` from `LOCKED_PRODUCT_PARAMS`: **GC 9.00 points, ES 7.50, NQ 56.25**. No
condition, no signal, no event. This is the unconditional reach rate of the tape.

Short side, by clock hour. The long side has the same shape with the peak hours swapped.

| hour UTC | GC | ES | NQ |
|---|---|---|---|
| 18:00 | 0.0% | 33.3% | 12.8% |
| 19:00 | 1.7% | 1.7% | 0.0% |
| 20:00 | 23.7% | 0.0% | 0.0% |
| 22:00 | 43.3% | 30.0% | 38.3% |
| 23:00 | **100.0%** | 76.7% | **100.0%** |
| 00:00 | 70.0% | 63.3% | 70.0% |
| 01:00 | 5.0% | 0.0% | 0.0% |
| 02:00 | 86.7% | 0.0% | 0.0% |
| 03:00 | 29.8% | 0.0% | 0.0% |
| **session** | **42.0%** | **23.6%** | **26.5%** |

The 21:00 hour is the CME break and holds no bars.

**Three things in that table are worth separating.** The swing is the first: gold runs 0.0% at 18:00
and 100.0% at 23:00, and the two sit five hours apart in one session. The second is that the session
figure describes no hour in it: gold's 42.0% is within ten points of exactly one of the nine hours
measured, and it is the average of a bimodal distribution whose modes are near zero and near one.
The third is the cross-product synchrony: 23:00 is at or near ceiling on all three at once and 01:00
through 03:00 is at floor on both index products, so this is not an instrument-specific artifact.

**The mechanism is that the target is fixed and the hour's range is not.** An hour whose entire
range is smaller than the target cannot produce a hit from any minute inside it, and an hour that
travels several multiples of the target hits from nearly every minute. Gold's hourly ranges in this
window run from 1.2 to 31.5 points against a 9.00-point target, which is the same distribution seen
from the other side.

**The practical consequence is a measurement trap, and it has already fired once.** Any statistic
that compares an event's forward outcome against a session-average baseline is, to first order,
measuring which hour the event happened in. Events cluster in time because the conditions that
produce them cluster in time, so the two are not independent and the error does not average out. On
the first P5 run this manufactured a **+37 point** lift for one bucket of nineteen episodes, of
which eighteen sat inside the two hours at the top of that table; against a time-matched control the
same bucket read +4.3. The rule that follows is that a forward-outcome control has to be measured in
the neighbourhood of the events it is controlling for, not across the window they were drawn from.
Recorded as **D418**; the run is `docs/p5-episode-outcome-scores-2026-08-26.md`.

⚠️ **Not measured and it matters, added 2026-08-26 after the P5 phase review, and it applies to the
two lift figures in the paragraph above rather than to the table.** Neither +37 nor +4.3 carries an
error term, and the effective sample behind both is far smaller than the nominal one. Adjacent
control minutes share 58 of the 59 bars of their forward windows, so a plus-or-minus 60 minute
neighbourhood holds about 121 samples drawn from a 180 minute span and carries the independent
information of two or three blocks; and the nineteen episodes overlap inside one two-hour move, which
is close to one observation rather than nineteen. At an effective n near 3 the standard error on a
hit rate is about 25 points. **So the replacement figure is no more precise than the one it replaced,
and the correction's DIRECTION is what this entry rests on, not its magnitude.** The table above is
untouched by this: it is a direct count over every minute of nine hours with no episode selection in
front of it. Open as **DE-35**; the arithmetic is `docs/p5-outcome-scorer-phase-review.md:290`.

**Not measured and it matters:** this is one session, and a falling one. Whether the bimodality is a
general property of the tape or a feature of this particular day is exactly what a second and third
session would settle, and nothing here should be read as a distribution until then. The direction of
the trap, though, does not depend on the shape: any within-session variation at all makes a flat
baseline favour whichever hours the events landed in.

**Second finding, on the same rows: bucket-to-bucket persistence differs sharply by product and is
not ordered by bucket size.** Mean lag-1 persistence of signed pressure reads **NQ 0.1879, ES 0.0572,
GC 0.0030**. Gold's flow is close to memoryless from one bucket to the next; the Nasdaq's carries a
real directional echo. The gap is large enough that a chop or persistence threshold set on one
product describes a different animal on another: a threshold of -0.15 on lag-1 is crossed by NQ in
**none** of 447 NY buckets.

**Not measured and it matters.** The exponent is fitted across three products rather than by varying
bucket size within one, so it conflates the effect of bucket size with the effect of each product's
own flow character, and both pairs share gold as the reference. A clean measurement would resize one
product and re-measure it against itself; nothing here does that, so read 0.28 as the order of the
effect rather than as a constant. Whether the exponent is stable across sessions or across
volatility regimes is also unmeasured, and the NY-only window is the calmest case for it, since fill
times there are within about 2x across the three products where they diverge by up to 17x in Asia.
Neighbouring entry: 8.12 makes the related point that a statistic scaled to a product cannot be
compared across products at a shared absolute threshold.

## 8.22 The one-minute bar proxy behind the break bands is accurate on gold and the Nasdaq and 28% low on the S&P

**Measured**, 2026-08-26, ten days of `source='live'` tape from `2026-08-16T00:00Z` to
`2026-08-26T00:00Z`, nine trading dates from the Sunday reopen, replayed through the shipped
absorption detector by `scripts/replay_absorption_offline.py`. 622,903 GC trades, 1,935,527 NQ,
3,387,585 ES. Method and every intermediate number: `tasks/absorption-replay-harness.md`.

8.18 measured the excursion `greatest(high - open, open - low)` at p90 over active RTH minutes and
got **ES 15, GC 46, NQ 109** in each product's own ticks. D392 scales that one-minute figure to the
detector's 45-second confirmation window by `sqrt(45/60) = 0.866`. That reproduces all three shipped
bands exactly, so the provenance is not in doubt: `15 x 0.866 = 12.99` against a shipped 13,
`46 x 0.866 = 39.84` against 40, `109 x 0.866 = 94.40` against 95.

Measuring the same quantity **directly**, as the detector itself computes it, gives a different
answer on one product:

| | GC | NQ | ES |
|---|---|---|---|
| bar proxy, scaled to 45 s | 39.84 | 94.40 | 12.99 |
| directly measured p90 | **41.5** | **93.0** | **18.0** |
| proxy / direct | 0.96 | 1.02 | **0.72** |

The proxy is within 4% on gold and within 2% on the Nasdaq. On the S&P it is **28% low**. The
consequence is that the S&P's break band fires as a **p81** event rather than the p90 event it is
defined to be: 19.18% of resolved candidates clear it, against 12.08% on gold and 9.44% on the
Nasdaq.

**Mechanism, for why a direct measurement needs care at all.** The band censors the statistic it is
calibrated from. `indicators/absorption/detector.py:318-321` updates a candidate's peak and tests the
band on the same tick, and a candidate that clears it with one-sided flow is emitted and popped, so
its observation ends and its recorded peak is a lower bound. Reading the raw p90 off such a sample
returns a truncated tail, which on the S&P reads 16.0 rather than 18.0. The figures above are taken
from runs where the bracket between the truncated floor and the untruncated ceiling collapses to a
point, confirmed at two separate band settings per product.

**Not measured and it matters.** Why the proxy fails on the S&P alone is not established. Two
candidate causes, neither tested: the two statistics are taken over **different populations**, since
the bar figure conditions on active RTH minutes while the detector's sample is candidates promoted by
a per-price-level volume burst; and `sqrt` time scaling assumes independent increments, which a
sub-minute path with directional persistence would violate, understating the shorter window. 8.20
measured lag-1 persistence of signed pressure at NQ 0.1879, ES 0.0572, GC 0.0030, which does **not**
order the products the way this discrepancy does, so persistence alone does not explain it. Whether
ten days is itself long enough is also open: over two days the Nasdaq's p90 read 76.0 and over ten it
reads 93.0, so a two-day window would have cut that band by roughly a quarter on a statistic that had
not converged.

Neighbouring entries: 8.18 is the bar-derived measurement this one checks, and it already warns that
two natural choices of statistic and sample can agree by accident on this tape. 8.15 quotes a range
where an excursion was meant, which is the error 8.18 corrected.

---

## 8.23 A day of tape holds about 26 independent hour-observations however it is sliced, so no single-session study of a one-hour outcome can measure anything

**Measured**, 2026-08-26, over all 323 rows of `public.pattern_episodes` spanning
`2026-08-25T18:20:40Z` to `2026-08-26T19:40:44Z`, scored by `scripts/score_episode_outcomes.py` at
`5c443a23`. Full run: `docs/p5-episode-outcome-scores-rerun-2026-08-26.md`.

**Mechanism.** Outcomes measured over a forward window are not independent when the windows
overlap. Two episodes five minutes apart share 55 of their 60 forward minutes and very nearly
always agree, so counting them as two observations overstates what is known. The effective count
is bounded by the non-overlapping horizon-length blocks the sample spans:

```
n_eff <= (span + horizon) / horizon
```

**The consequence is sharper than it first looks, and it is why this is a tape fact rather than a
statistics note: the bound is a property of the SPAN, not of the sample.** This population spans
25h20m against a one-hour horizon, so **no slice of it can exceed about 26 effective observations
however it is cut**. Collecting more episodes inside the same day does not help. Sub-dividing into
finer cells cannot help. Only more days can.

Measured against that ceiling: the largest n_eff anywhere in the run is **23.5**, on the biggest
matrix cell there is (47 episodes). Sliced by instrument, side and verdict instead, the twelve
scored buckets run **17.5 to 23.4**. Every one of them would read as a hundred-odd samples on a
naive row count.

**What it takes to resolve a real effect.** `SE = sqrt(p(1-p)/n_eff)`, worst case `p = 0.5`, so a
10-point lift at two standard errors needs `n_eff >= 100`. That is a span of about 100 hours of
continuously logged tape, so **roughly a week is the floor** before the first and largest cell
becomes measurable, and proportionally longer for the finer ones.

**Convention this sets.** An outcome study on this tape labels its cells from the effective n and
not from the row count. `scripts/score_episode_outcomes.py` does this in code, so the label cannot
drift from the counts printed beside it.

**Not measured and it matters.** The bound above is a ceiling, not an estimate. The true effective
count is lower whenever episodes cluster inside the span, which 8.21 establishes they do, and no
attempt was made here to measure how much lower. Treat 23.5 as the optimistic end.

Neighbouring entries: 8.21 is the same problem seen from the control side, where a session-average
baseline describes no hour in the session; this entry is why the *episode* side cannot be rescued
by collecting more episodes in that session. 8.19 reports no forward directional edge
distinguishable from a coin flip, and this entry bounds how much of that is a real absence rather
than a sample too small to have shown one.

## 8.24 Same-side episodes arrive at about 2.8 an hour, so a decaying evidence sum equilibrates near 0.16 and a threshold at 0.60 is unreachable

⚠️ **"Unreachable" holds for five of the six product-sides and is FALSE for the sixth. See 8.26,
which replays 50.5 hours through the production class and finds ES LONG peaking at 0.981.** The
arithmetic below is correct and is the thing to reuse; what generalised too far is this heading.
The miss was a window, not an error: the capture ends at 00:20Z on 2026-08-27 and the ES run began
about fourteen hours after that. The paragraph headed "not measured and it matters" is what called
it, so read that one first in any entry carrying it.

**Measured**, 2026-08-27, over 292 `episodes.emission_check` log lines read out of the three
running product containers, spanning `2026-08-26T06:00Z` to `2026-08-27T00:20Z`. The hourly
histogram is continuous with exactly one empty hour, the 21:00Z CME break, which is a free internal
consistency check that no capture window was lost. Trading time in the span is 17.3 hours.

**Arrival, which is the tape fact.** 292 episodes resolved across three products and two sides:
GC SHORT 50, GC LONG 12, ES SHORT 92, ES LONG 79, NQ LONG 36, NQ SHORT 23. That is **16.9 an hour
across the whole platform, 5.6 an hour per product, and 2.8 an hour per product-side**, and the
cells are lopsided by a factor of nearly eight between the busiest and the quietest.

**Mechanism, and it is a closed form worth keeping because it sizes any threshold on this tape
without a simulation.** For contributions of mean weight `w` arriving at rate `lambda` and decaying
with half-life `H`, the expected value of the decayed sum is:

```
E[score] = lambda * w * tau,   where tau = H / ln(2)
```

At the shipped priors (`H` 1800 s so `tau` 2597 s, mean weight about 0.08) and the measured
`lambda` of 2.8 an hour, that predicts an equilibrium of **0.162**. The measured median of the same
population is **0.122** and the p90 is 0.325, so the closed form is right and slightly optimistic,
which is the expected direction: invalidated episodes file negative contributions on their own
side, and the true mean weight sits below 0.08.

**The consequence.** A threshold has to be read as a multiple of that equilibrium, not as a point
on a 0 to 1 scale. `conviction_threshold` 0.60 is **3.7 times equilibrium**, and over 17.3 hours
the highest reading anywhere on any product-side was 0.467, which is **2.9 times**. The gate
therefore never passed once in 292 evaluations. Quantiles: p50 0.122, p90 0.325, p99 0.428,
max 0.467.

**Convention this sets, and it generalises past this one gate.** Any additive decaying evidence
score on this tape is sized from `lambda * w * tau` before a threshold is chosen for it. The
failure it prevents is calibrating against a worked example instead: the prior here came from an
illustration that opens at 0.48, which is itself five or six live contributions, so the example
silently presumed an arrival density about four times what the tape produces. Nothing about that
was visible from reading the example, and everything about it was computable from the config
without any tape at all.

**Not measured and it matters.** 17.3 hours is well under 8.23's one-week floor, so the arrival
rate above is a single-session figure and the six cells are one day's mix of regimes. A quiet
overnight and a busy US open plainly differ, and the span covers one of each rather than a
distribution of them. The equilibrium figure is also a mean, and what a threshold actually has to
clear is the upper tail of a heavy-tailed quantity, which one day cannot characterise. Treat 2.8 an
hour as this session's rate rather than as the tape's rate.

Neighbouring entries: 8.23 says a single session holds about 26 independent hour-observations, so
the arrival rate here is measured well but its *stability* is not. 8.19 is the reason this entry
does not end in a recommendation to lower the threshold: the population the gate would emit shows
no forward edge distinguishable from a coin flip, so a gate that declines to fire is not obviously
failing at anything.

## 8.25 An index-product overnight tape closes one or two SVI volume buckets an hour, so a reconnect wipe puts the warm-up half a day away

**Measured**, 2026-07-27, over 48 hours of specialist slots across the three products. Moved here
2026-08-27 out of `main.py`'s reconnect comment under the comment budget (D429), because nothing
else in the tree carried it.

**The tape fact.** SVI buckets close on VOLUME, not on the clock, so the close rate is a direct
reading of how much the tape is doing. On a quiet overnight ES tape the rate is **one to two closed
buckets an hour**. `SVIConfig.warm_up_buckets` is 20 and no shipped template overrides it, so a
tracker starting from nothing on that tape is **10 to 20 hours** from a full warm-up window.

**The consequence, and it is why a feed gap must not be treated as a session end.** Wiping the
warm-up on every reconnect leaves ES and NQ permanently SVI-gated, because the window is then
unreachable between reconnects. Over the measured 48 hours SVI was degraded on **55.9%** of
specialist slots, and the share of panels carrying zero degraded specialists ran **ES 4.2%, NQ 8.7%,
GC 23.8%**.

**Mechanism behind the ES/NQ versus GC split.** The CME equity-index products carry a 16:15 to 16:30
ET break that closes the feed, and COMEX metals carry no equivalent, so ES and NQ take a daily wipe
GC cannot. That sits on top of incidental reconnects, which hit all three.

**Convention this sets.** A feed gap interrupts the tape without ending the session, so closed
buckets stay valid and only the straddling in-flight one is dropped. The genuine session boundary is
the 21:00/22:00 UTC cron, and a contract roll.

**Not measured and it matters.** 48 hours is well under 8.23's one-week floor, so the bucket-close
rate is one regime's figure rather than the tape's. GC is also the only one of the three not exposed
to a daily index break, so the three-way comparison is not a clean control for the reconnect effect
on its own.

Neighbouring entries: 8.13 is the same shape one indicator over, where a restart leaves the ATR
blind for nearly four hours because it needs fifteen unbroken quarter hours. D103 carries the
matching measurement for the delta windows, which is the same defect with the opposite correct
remedy.

## 8.26 A conviction threshold of 0.60 is unreachable on gold and the Nasdaq and comfortably reached on the S&P, so 8.24's headline generalised one window

⚠️ **This CORRECTS the title of 8.24, not its arithmetic.** That entry measured 292
`episodes.emission_check` lines over 17.3 hours and concluded that "the gate therefore never passed
once", with a maximum reading anywhere of 0.467. Everything it measured is reproduced below. What
does not survive is the generalisation in its heading, and 8.24's own "not measured and it matters"
paragraph predicted exactly this: it said 17.3 hours is well under 8.23's one-week floor and to
treat the arrival rate as that session's rather than the tape's.

**Measured**, 2026-08-27, by replaying all 764 rows of `public.pattern_episodes` through the
production `BiasLedger` class at the shipped `LedgerConfig` defaults. The span is **50.5 hours**,
2026-08-25T18:20Z to 2026-08-27T21:39Z, which is 2.9 times 8.24's window. This is a different
instrument from 8.24 as well as a longer one: that entry read lines the running system emitted,
this drives the real class over stored rows. Two routes agreeing is a cross-check; here they
disagree, and the reason is the window rather than either measurement.

| product-side | p50 | p90 | p99 | max | crossed 0.60 |
|---|---|---|---|---|---|
| ES LONG | 0.152 | 0.553 | 0.911 | **0.981** | yes, 15 times |
| ES SHORT | 0.151 | 0.303 | 0.440 | 0.464 | no |
| GC LONG | 0.016 | 0.131 | 0.232 | 0.266 | no |
| GC SHORT | 0.047 | 0.225 | 0.384 | 0.405 | no |
| NQ LONG | 0.032 | 0.190 | 0.305 | 0.375 | no |
| NQ SHORT | 0.037 | 0.191 | 0.287 | 0.355 | no |

**The tape fact, and it is the part worth carrying.** Five of the six product-sides behave exactly
as 8.24 describes and never come within a third of the threshold. The sixth reaches 0.981. So the
gate is not miscalibrated against the tape in general; it is calibrated to fire on something ES
does and gold does not.

🔑 **All 15 crossings are ONE run of tape, not 15 events.** They fall between 14:49:59Z and
16:02:34Z on 2026-08-27, a single 73-minute directional episode on ES LONG. That matters twice
over. It is why 8.24 missed it, since its capture ended at 00:20Z on 08-27 and the run began about
fourteen hours later. And it means the honest count of what the tape produced in 50.5 hours is
**one qualifying event**, not fifteen. The delivery path caps a session at three
(`max_emissions_per_session`), so at most three of the fifteen would ever have reached a trader.

**Mechanism: it is arrival density, and 8.24's closed form predicts it correctly.** That entry gives
`E[score] = lambda * w * tau`. ES resolves 7.60 episodes an hour against gold's 3.40, and the run
above was more lopsided still. At the peak the ES LONG case held **38 live contributions
accumulated over 108 minutes**; gold's busiest case never held anything like it. So the threshold
is a rate detector before it is anything else, and 0.60 selects for a product-side clearing roughly
double the platform's median arrival rate for an hour and a half together.

⚠️ **The replay overstates what the live system would have accumulated, and the size of the
overstatement is bounded.** The ledger is process-local and a restart wipes both cases, while the
replay runs unbroken for 50.5 hours. The epsilon prune bounds the memory: at the smallest shipped
weight a contribution survives `log2(0.05 / 0.005)` half-lives, so the case forgets everything
inside about 100 minutes. The peak above needed **94 to 119 minutes of uninterrupted
accumulation**, which is right at that bound, so a restart anywhere inside the run would have
prevented it and a restart three hours earlier would not have mattered at all. Reading 8.24 and
this entry together, the live capture seeing a maximum of 0.467 while the replay sees 0.981 is
consistent with both being right.

**Not measured and it matters.** 50.5 hours is still well under 8.23's one-week floor, and the
whole of the finding rests on **one** 73-minute run. One event cannot establish a rate, so nothing
here supports a claim about how often ES LONG does this. It refutes "unreachable" and it does not
replace it with a frequency. Whether the episodes such a run emits carry any forward edge is a
separate question that 8.19 answers in the negative for the general population.

**A bound worth watching.** `BiasLedger.MAX_CONTRIBUTIONS` is 64, and its docstring reasons that
"the detectors do not produce anything like 64 resolutions per side in that window". The ES LONG
case reached **40**. That is still under the cap and the cap is a backstop rather than a live
limit, but the margin is 1.6 times rather than the order of magnitude the comment assumes.

Neighbouring entries: 8.24 is the entry this corrects and its arithmetic is the thing to reuse.
8.23 is why neither entry can claim a rate. 8.19 is why neither ends in a recommendation to move
the threshold.

### 8.26a Update, 2026-08-28 07:5xZ: confirmed by a second instrument, and eleven more hours of tape add no second event

**Measured**, by recomputing the decayed evidence sum in raw SQL directly over
`public.pattern_episodes`, at every resolution instant, with the shipped weights, the 0.5
invalidated fraction, the 1800 s half-life and the 0.005 epsilon prune applied per contribution.
**823 rows over 61.2 hours**, 2026-08-25T18:16:40Z to 2026-08-28T07:30:59Z. This is a different
instrument from 8.26, which drove the production `BiasLedger` class over the same table: the two
share the stored rows and share nothing else, so an agreement is a real cross-check on the class
rather than a re-run of it.

| product-side | 8.26 max (replay) | this max (SQL) | crossed 0.60 |
|---|---|---|---|
| ES LONG | 0.981 | **0.9815** | yes, 19 anchors |
| ES SHORT | 0.464 | 0.4636 | no |
| GC LONG | 0.266 | 0.2658 | no |
| GC SHORT | 0.405 | 0.4055 | no |
| NQ LONG | 0.375 | 0.3753 | no |
| NQ SHORT | 0.355 | 0.3552 | no |

All six agree to three or four decimal places, and the peak live-contribution count agrees exactly
at **40**. Two independent computations of a decayed sum landing on the same six maxima is about
as strong as this kind of confirmation gets.

🔑 **The finding, and it is a negative one: 10.7 hours of NEW tape produced ZERO new crossings.**
The 19 anchors above 0.60 all fall between **14:49:59Z and 16:02:34Z on 2026-08-27**, one day, one
run, the same window 8.26 named to the second. So 8.26's "one qualifying event" is now one event
in **61.2** hours rather than one in 50.5, and the extra tape moved the estimate of the rate down
rather than up. Gold's LONG case still never reaches 0.30 at all.

⚠️ **This does NOT establish a rate either, and 8.23 is still the reason.** One event in 61 hours
and one event in 50 hours are the same single observation. What the extra window buys is only that
the run was not the first of a series that continued.

⚠️ **Method note, because it nearly produced a false correction of 8.26 and the trap generalises.**
The first version of this recomputation grouped the self-join by `(instrument, side, resolved_at)`
rather than by the anchor's row `id`. This tape resolves episodes simultaneously: two
`LEVEL_RESOLUTION` rows on ES LONG both carry `resolved_at 19:59:15`. Where two anchors share a
timestamp the group merges both anchors' join rows, and the sum **doubles** silently. That
manufactured a phantom crossing of 0.768 at 19:59:15Z, four hours after the real run, which read
exactly like a second qualifying event that 8.26 had missed. Hand-arithmetic over the visible
contributions gave 0.376, and 0.376 times two is what exposed it. 🔑 **Key an aggregate on row
identity, never on a timestamp, on any table where two rows can share an instant** - and this
repo already knows its clocks tie, which is why a fixture here cannot order by one either.

Neighbouring entries: 8.26 is what this confirms, 8.24 is what 8.26 corrects, 8.23 is why none of
the three may claim a rate.

## 8.27 The three products carry conviction on different SCALES, and ES is the only one that bursts

**Measured**, 2026-08-28, over 832 resolved episodes and 61.8 hours (`2026-08-25T18:20:40Z` to
`2026-08-28T08:05:59Z`), recomputing the bias ledger from `public.pattern_episodes` in SQL. Sides
pooled per product; the anchor is every episode's own `resolved_at`.

| product | n | p90 | p95 | p97.5 | p99 | max |
|---|---|---|---|---|---|---|
| ES | 409 | 0.435 | 0.583 | 0.776 | 0.884 | **0.9815** |
| GC | 190 | 0.223 | 0.299 | 0.338 | 0.364 | 0.4055 |
| NQ | 227 | 0.229 | 0.272 | 0.300 | 0.319 | 0.3753 |

**The scales differ by a factor of 2 to 4 at every quantile, and the gap widens toward the tail.**
At p90 ES is 1.9x GC; at the maximum it is 2.4x. This is not a sample-size artifact of GC's smaller
n, because the two smaller-n products agree closely with each other and it is the larger-n product
that separates.

🔑 **The shape differs, not only the level, and that is the part with teeth.** GC and NQ have smooth
tails that simply run out - neither reaches 0.45 on any anchor, ever. ES has a **burst**: its entire
population above 0.60 is 19 anchors inside one 72-minute window on 2026-08-27, `14:49:59Z` to
`16:02:34Z`, on ES LONG alone. Ten of those sit above 0.80. So ES's distribution is really two
regimes stitched together, a quiet one indistinguishable from NQ's and one violent excursion, and
any statistic taken from its upper tail is a statistic about that single event.

**What follows for anything that thresholds this score.** A constant shared across products is
mechanically incapable of meaning the same thing on all three: a value ES reaches nineteen times in
2.6 days is a value GC and NQ cannot reach at all. The shipped 0.60 is the worked example - 19
crossings on ES LONG, and exactly zero on the other five product-sides. **Not measured and it
matters:** whether ES's burst regime recurs, and at what frequency. One occurrence in 61.8 hours
cannot distinguish a weekly feature from a one-off, so a fit to ES's upper tail is provisional in a
way GC's and NQ's are not.

Acted on in **D464**, which sets `conviction_threshold` per product at each product's own p99.
Neighbouring entries: 8.26 and 8.26a measure the same window from the emission side; 8.23 is why
none of these may be turned into a rate claim.

## 8.28 GC's live option chain is 11 expiration roots, and the weeklies together match the monthly

**Measured**, 2026-08-31 14:1xZ, on the NATS wire during the US morning (gold in a strong rally):
a 12-second subject census of `rithmic.options.bbo.>` saw **2,444 distinct GC strikes quoting
across 11 expiration roots**. The monthly **OGV6 alone is 782 strikes and ~30% of ALL feed
messages**; the five week-1 roots (`OG1U6`, `G1RU6`, `G1WU6`, `G1TU6`, `G5MQ6`, ~254-319 strikes
each) sum to ~35%; week-2 roots ~8%. Bridge discovery that morning merged 7,012 candidate
contracts and subscribed 1,440 after filtering.

🔑 **Quote traffic outnumbers option TRADE traffic by roughly three orders of magnitude**: option
trades ran ~4/s across the whole complex while option quotes ran ~9,000/s at the open sample. Any
options-flow doctrine built on "activity" must say which of the two it means, because the chain is
never quiet in quote terms even when nothing trades.

**Mechanism** for why this matters to delivery rather than only to doctrine: the quote load is
~73% of total feed volume, and when total demand crosses the delivery path's throughput ceiling
the whole tape queues upstream and runs late (the 08-31 backlog, peak ~81 s; last week's peaks
1,440-2,791 s). The infrastructure half lives in `tasks/feed-latency-2026-08-31.md`.

**Not measured and it matters:** how chain breadth moves with the rally (whether 11 quoting roots
is the rally's signature or gold's new normal), and what fraction of the quoting strikes GC's
greeks/GEX analytics actually consume.

## 8.29 The stop-run reclaim produced its first invalidations in its fifth week, so a pattern that had never failed now fails about as often as it works

**Manual:** trader. **Evidence:** *measured*. **Date:** 2026-09-01.
**Source:** `python scripts/de_population_census.py`, over all 1,445 resolved rows of
`public.pattern_episodes` spanning 2026-08-25T18:20Z to 2026-09-01T04:00Z. The denominator is
**102 active tape hours**, meaning distinct clock hours carrying at least one episode, rather than
the 153.7-hour wall span, because 2026-08-29 and most of 08-30 are the weekend and the log is empty
across them.

`STOP_RUN_RECLAIM` is the rarest detector on the platform, at 17 rows in 102 active hours, or about
one every six hours. Gold supplies 15 of the 17, the S&P 2, and the Nasdaq has never produced one.

| reading | date | rows | promoted | invalidated | expired |
|---|---|---|---|---|---|
| first | 2026-08-27 | 2 | 2 | 0 | 0 |
| second | 2026-08-28 | 3 | 3 | 0 | 0 |
| third | 2026-09-01 | 17 | 5 | **5** | 7 |
| third, gold alone | 2026-09-01 | 15 | 4 | 5 | 6 |

**The finding is the invalidated column becoming non-constant.** Until 2026-08-28 every reclaim this
platform had ever recorded was promoted, and a pattern that has never failed cannot have a boundary
fitted to it, because there is nothing on the other side of the boundary to separate. Forty-one
further active hours produced five failures.

⚖️ **The detector did not change underneath the measurement, and that was checked rather than
assumed.** `git log --since="2026-08-28" -- src/booksmart/episodes/detectors config/templates`
returns three commits, all configuration and none of them this detector: an S&P follow-through bar,
the S&P and Nasdaq arming, and the per-product conviction thresholds. So the change is in the tape.

**What a trader should and should not take from this.** Take the shape: a stop run that reclaims its
level is not the near-certain continuation the first three observations suggested, and roughly two in
five simply run out their deadline with nothing decided. Do not take a rate. Seventeen observations
is far below the floor 8.23 sets for anything judged over an hour-long outcome, and that entry's
arithmetic applies directly here, since this is about six independent observations a day. A
five-against-five split on seventeen rows is consistent with anything from a real edge to a coin.

**Not measured and it matters:** whether the split holds as the sample grows, and whether it is
gold's alone. Fifteen of the seventeen are gold, so the platform has no meaningful reading on either
index product, and 8.27 has already shown the three products carrying episode evidence on different
scales.

## 8.30 Four in five flow-absorption events still resolve to nothing, now on a fourth reading, a tripled sample, and a second instrument

**Manual:** trader. **Evidence:** *measured*. **Date:** 2026-09-01.
**Source:** `python scripts/de_population_census.py`, the same 102 active tape hours and the same
1,445 rows as 8.29.

`FLOW_ABSORPTION` is 80 rows (gold 50, the Nasdaq 15, the S&P 15), of which 68 expire. The expiry
rate has now been read three times on this instrument and has not moved:

| date | rows | expired | rate |
|---|---|---|---|
| 2026-08-27 | 23 | 20 | 87.0% |
| 2026-08-28 | 33 | 29 | 87.9% |
| 2026-09-01 | 80 | 68 | **85.0%** |

⚠️ **This corroborates 8.16 without replicating it, and the distinction is worth keeping.** That
entry measured 79.1% "no verdict" over 302 rows of `booksmart_data.flow_absorption_events`, judging
the close five minutes on against that event's own returns floor. This one counts an `EXPIRED`
verdict filed by the episode layer against its own deadline, on a different table, a different
sample and a different definition of nothing having happened. Two independent instruments landing
between 79% and 88% is stronger evidence for the shape than either alone, but they are not the same
statistic, and a later session should not quote one as the other's re-measurement.

🔑 **The practical consequence is a denominator, and it is why this keeps being re-measured.** The
population that can ever be fitted or compared is the *contributing* one, meaning the verdicts the
bias ledger actually files, and an expired episode files nothing. So 80 rows is 12 usable events
(gold 8, the S&P 2, the Nasdaq 2). The contributing rate has roughly doubled since the second
reading, from 0.065 to 0.118 events per active hour, which is about one and a half a day at the
12.75 active hours a day this window ran. **Reading the 80 as the sample is the error this entry
exists to prevent**, and it would overstate the available evidence by about seven times.

**Not measured and it matters:** whether an expired absorption is genuinely uninformative, or whether
the deadline is simply shorter than the move it is waiting on. Those two produce an identical stored
row and nothing recorded separates them.

## 8.31 The bias-ledger conviction score does not order forward outcomes, on two instruments, and on all three products it points slightly the wrong way

**Manual:** trader. **Evidence:** *measured*, with one hypothesis explicitly labelled as such.
**Date:** 2026-09-01.
**Source:** the production `BiasLedger` and `emission_check` replayed over all 1,454 resolved rows of
`public.pattern_episodes`, `2026-08-25T18:20:40Z` to `2026-09-01T05:09:58Z`, 103 active tape hours,
1,451 gate evaluations. Forward outcomes from `public.minute_bars` on a 60-minute horizon at the
T3 scale of `research/episode_outcomes.py` (gold 9.00 points, the S&P 7.50, the Nasdaq 56.25). Full
write-up, including the controls and the delivered-rate table:
`docs/emission-threshold-recommendation-2026-09-01.md`.

**The naive reading says the score works.** Binning by conviction, gold's mean favourable excursion
rises monotonically from 10.4 points to 45.1 and its hit rate from 47.6% to 85.7%; the S&P's hit rate
rises from 48.6% to 71.4%.

⚠️ **It is volatility, not direction, and one control shows it.** Scoring each anchor's excursion
against its own side as well as with it, both sides rise together. Gold's top band is 85.7% with the
side and **85.7%** against it, an edge of zero. The S&P's top band is 71.4% with and **76.2%**
against, an edge of minus 4.8 points. The mechanism is in the clock: high conviction concentrates in
the US cash session, where both directions travel furthest. Gold reaches 0.30 or more in 11 of its 44
anchors at 14Z and 5 of 11 at 15Z. High conviction is first of all a statement about the hour.

**On the decision-relevant statistic the score is null.** An emission names a side, so the question is
which bar is touched first, the T3 target with the side or the same distance against it. Collapsing
correlated anchors into runs, where 30 minutes of silence starts a new run, and testing with an exact
two-sided binomial against 50%:

| product | anchors >=0.10 | p | runs >=0.10 | p |
|---|---|---|---|---|
| gold | 58W/57L, 50% | 1.000 | 18W/17L, 51% | 1.000 |
| S&P | 233W/222L, 51% | 0.639 | 16W/13L, 55% | 0.711 |
| Nasdaq | 25W/57L, 30% | **0.0005** | 5W/19L, 21% | **0.0066** |

🔑 **The clustering correction is the method note, and it is the same trap 8.26 recorded once
already.** The S&P long side reads 105 of 186, 56%, p=0.091 at anchor level, which looks like a
near-significant edge. At run level it is 14W/15L, p=1.000. The apparent significance was 186
correlated readings of 29 events. Anchors minutes apart share nearly the same forward window, so they
are not independent trials; **collapse to runs before testing anything on this table.**

**The Nasdaq inversion is real at the pooled run level and does not survive a split.** Long runs are
3W/10L (p=0.092) and short runs 6W/13L (p=0.167). What argues against it being an artifact of the
week's direction is the low-conviction control band, which is clean: below 0.10 the Nasdaq long side
runs 48% (p=0.822) and the short side 58% (p=0.360). The Nasdaq also rose over the window, from
29,017 to 29,811, so a simple trend artifact would hurt the short side, and it is the long side that
loses.

**Hypothesis, not a finding: conviction may be inverted rather than merely inert.** Run-level win rate
declines with the threshold on every product, three of three in the same direction:

| product | >=0.10 | >=0.20 | >=0.30 |
|---|---|---|---|
| gold | 51% | 45% | 25% |
| S&P | 55% | 48% | 29% |
| Nasdaq | 21% | 10% | 0% |

Neither gold's nor the S&P's decline is individually significant. The mechanism that would explain
all three is that high conviction means high arrival density, high arrival density means the detectors
have been firing one way for a while, and a market already extended mean-reverts more readily than it
continues. **Labelled a hypothesis on purpose.** Testing it is what the instrumentation half of P8
should be built to do.

**Second-order, and it is why a fitted threshold is not stable:** the conviction distribution moved
materially in 41 further active hours. Against 8.27's 61.8-hour basis, which D464 fitted the shipped
thresholds to, the p99 went gold 0.364 to 0.419 (+15.1%), the S&P 0.884 to 0.804 (-9.0%), the Nasdaq
0.319 to 0.355 (+11.3%). A p99 on 200 to 400 samples tracks whatever the largest excursion in the
window happened to be.

**Not measured and it matters:** whether the ledger score orders outcomes on any horizon other than 60
minutes, and whether it orders *magnitude* even though it does not order *direction*. Both are
answerable from the same stored rows and neither was asked here.

## 8.32 The emission thresholds sit 8 to 16 times above the steady state of the evidence supply they gate, so 78% to 94% of sessions cannot emit at all

**Manual:** trader. **Evidence:** *measured*, plus one *mechanism* stated as arithmetic.
**Date:** 2026-09-01.
**Source:** the production `BiasLedger` instrumented at every evaluation over the same 1,454 resolved
`public.pattern_episodes` rows and 103 active tape hours as 8.31. Full write-up:
`docs/emission-threshold-recommendation-2026-09-01.md` section 9.

🔑 **The mechanism, and it is computable in advance rather than needing a replay.** Conviction is a
decayed additive sum with no normalisation, so its steady state is a pure supply quantity:
`arrival rate x mean signed weight x (half life / ln 2)`. At the shipped 1800s half-life the mean
lifetime of a contribution is **43.3 minutes**, and the measured supply of contributing verdicts,
meaning everything except `EXPIRED`, which files nothing, runs at **0.9 to 3.6 per active hour** per
product-side against mean signed weights of **0.024 to 0.036**.

| product-side | per active hour | mean signed weight | steady state | threshold | ratio |
|---|---|---|---|---|---|
| S&P long | 3.26 | 0.031 | 0.072 | 0.88 | 12x |
| S&P short | 3.64 | 0.031 | 0.080 | 0.88 | 11x |
| gold long | 0.91 | 0.035 | 0.023 | 0.36 | 16x |
| gold short | 1.79 | 0.029 | 0.037 | 0.36 | 10x |
| Nasdaq long | 1.50 | 0.024 | 0.026 | 0.32 | 12x |
| Nasdaq short | 1.46 | 0.036 | 0.038 | 0.32 | 8x |

**Only clustering ever gets a case to its threshold**, which is the same fact 8.31 found from the
outcome side, seen here from the supply side: the score fires when episodes bunch, and episodes bunch
in the cash session.

⚠️ **The statistic to carry is SESSION REACH, not the emission count, because a budget cannot rescue
a threshold no session attains.** Taking the peak conviction inside each product-killzone: gold
reaches its threshold in **3 of 19** sessions, the S&P in **1 of 18**, the Nasdaq in **4 of 18**. So
78% to 94% of trading sessions cannot emit whatever happens in them, and **the 3-per-killzone budget
has never been the binding constraint.** A later session reading a low emission count should measure
reach before touching the cap.

**Negative drag is larger than the entry it opposes, and this was not expected.** Invalidated
episodes file at minus half weight. They are present at **83% to 91%** of all evaluations, with a
mean drag of **-0.126** on the S&P against a median conviction of 0.156 to 0.174, **-0.069** on gold
against 0.062 to 0.079, and **-0.067** on the Nasdaq against 0.065 to 0.103. Roughly half the
positive evidence the detectors supply is cancelled before it counts. Read with 8.30's 85% expiry
rate, the ledger is fed a stream that is mostly silence and contradiction.

**A conviction is usually one detector repeating, not a case.** By distinct evidence type, a single
type accounts for 45.6% of gold evaluations, 34.1% of the S&P and 52.6% of the Nasdaq; three or more
types agree in 12.4%, 15.6% and **0%**. The Nasdaq never once had three different detectors agreeing
inside a decay window across 103 hours.

**The lever that follows, measured:** the decay half-life, not the threshold. Raising it from 1800s
to 3600s takes budgeted arms from 14 to 35 across the platform with no threshold moved. It is not a
relabelled threshold cut, since the two populations overlap only 55% on gold, 25% on the S&P and 75%
on the Nasdaq. ⚠️ **It is measured NOT WORSE rather than measured better**: at matched volume every
outcome cell is null at 1 to 7 independent runs. The freshness window is **inert**, changing zero
arms from 900s to 3600s, and is the knob an intuition reaches for first.

**Supply headroom, for the record:** over the same window the ledger consumes 1 of 5 stored event
streams, and not the largest. `public.liquidity_dynamics` runs at 114 rows per active hour and
`booksmart_data.uoa_alerts` at 47, against `public.pattern_episodes` at 14 of which 78% contribute.
Neither of the two larger streams reaches the ledger, and neither is a directional verdict, so
neither is a drop-in.

**Not measured and it matters:** whether a longer half-life is genuinely better rather than merely
not worse. That needs the 300-active-hour re-measure, and it is the first thing to check there.

## 8.33 The invalidation penalty is unearned, expiry is not information-free on gold, and normalising by supply nearly collapses the three products onto one scale

**Manual:** trader. **Evidence:** *measured*, at the sample sizes stated on each line.
**Date:** 2026-09-01.
**Source:** the same replay as 8.31 and 8.32, with each stored verdict raced forward at its own
product's T3 over 60 minutes from the resolution instant. Run at the run level as well as the anchor
level, per 8.31's clustering rule.

**A. The invalidation penalty is unearned, and it is the largest conviction suppressor in the
system.** `LedgerConfig.invalidated_fraction` is **0.5**, so an `INVALIDATED` episode files minus
half its weight, betting the opposite side. 8.32 measured that penalty sitting on 83% to 91% of all
evaluations. Racing the side the ledger actually bets:

| product | n | anchors | p | runs | p |
|---|---|---|---|---|---|
| gold | 124 | 49/108, 45% | 0.387 | 14W/19L | 0.487 |
| S&P | 304 | 119/253, 47% | 0.379 | 12W/14L | 0.845 |
| Nasdaq | 138 | 45/87, 52% | 0.830 | 12W/15L | 0.701 |

🔑 **Null on all three, at both levels, on 566 episodes.** An invalidated episode does not predict
against its own side. **The constant was never measured**, and on this evidence the honest value is
near zero rather than 0.5. This is the single highest-leverage uncalibrated number in the ledger:
it suppresses the most conviction, on the most evaluations, for the least reason.

**B. `EXPIRED` is not information-free on gold, and the ledger discards it by design.**
`_signed_weight` returns `None` for `EXPIRED`, on the doctrine that a deadline passing says nothing
about direction. Racing the episode's own side:

| product | n | anchors | p | runs | p |
|---|---|---|---|---|---|
| **gold** | 80 | 23/64, **36%** | **0.033** | 11W/23L | **0.058** |
| S&P | 46 | 16/32, 50% | 1.000 | 10W/12L | 0.832 |
| Nasdaq | 38 | 6/15, 40% | 0.607 | 6W/9L | 0.607 |

⚠️ **Suggestive rather than established**, and the run-level p of 0.058 is the number to quote, not
the anchor-level 0.033. But on gold an expired episode is followed by a move *against* its own side
in 64% of scorable cases across 34 runs. If it holds, gold is discarding an informative stream worth
**0.78 events per active hour against a contributing supply of 2.7**, so about a 29% supply increase
from rows already stored. This is the direct answer to 8.30's open question, which asked whether an
expired absorption is genuinely uninformative or whether the deadline is simply shorter than the move
it waits on. **The second reading now has evidence and the doctrine does not.**

**C. The Nasdaq inversion of 8.31 localises to CONFIRMED verdicts, so it is a detector property and
not a ledger-aggregation one.** Racing each verdict class on its own side, Nasdaq `CONFIRMED` is
**40/104, 38%, p=0.024** at anchor level and 10W/21L, p=0.071 at run level, while its `INVALIDATED`
and `EXPIRED` classes are both null. Gold `CONFIRMED` leans the right way at 56% (p=0.207) and the
S&P is flat at 52%. **So the Nasdaq detectors confirm and the market goes the other way**, which is a
narrower and more actionable finding than 8.31's pooled result.

**D. Normalising conviction by evidence supply removes about half the per-product divergence, and
nearly all of it once one outlier is set aside.** Conviction is an unnormalised sum, so it scales
with arrival rate, which is why D464 had to fit a threshold per product. Dividing each product-side's
p99 by its own steady state from 8.32:

| product-side | raw p99 | steady state | normalised |
|---|---|---|---|
| S&P long | 0.887 | 0.1559 | 5.69 |
| S&P short | 0.507 | 0.1734 | **2.92** |
| gold long | 0.232 | 0.0478 | 4.85 |
| gold short | 0.491 | 0.0933 | 5.26 |
| Nasdaq long | 0.321 | 0.0727 | 4.42 |
| Nasdaq short | 0.355 | 0.0772 | 4.60 |

**Raw spread 3.82x, normalised spread 1.95x**, and five of the six sit inside **4.42 to 5.69, a
1.29x spread**. 🔑 **The whole of the residual divergence is one cell, the S&P short side**, which
carries the largest supply of any product-side and the second-lowest p99, meaning its evidence
arrives and fails to stack. **A score normalised by supply would be close to scale-free**, which would
replace three separately fitted thresholds with one and remove the refitting that 8.31 showed is
unstable at these sample sizes.

**Not measured and it matters:** why the S&P short side alone fails to stack. Alternation, a higher
invalidation share, or a detector filing repeatedly on the same level would all produce it, and the
stored rows can separate them.

⚠️ **ANSWERED by 8.34, and the question was wrong: the S&P short side never failed to stack.** All
three candidate mechanisms above are refuted, and the divergent cell is the LONG side, not the short
one. Read D against 8.34 before quoting it.

## 8.34 The S&P short side never failed to stack: the long side's p99 is a single session, and supply normalisation collapses the two SIDES of a product but not the three products

**Manual:** trader. **Evidence:** *measured*, at the sample sizes stated on each line.
**Date:** 2026-09-01.
**Source:** `scripts/replay_ledger.py`, the tracked instrument promoted in this sprint's EI-2 and
validated in EI-1b against the live gate log at 303 joined evaluations, 303/303 agreeing to 4
decimal places. 8.31 to 8.33 were computed by scratchpad probes; this is the first entry whose
instrument is tracked, tested, and joined to production. Window: 1,524 episodes, 1,520 anchors, 109
active hours, against 8.33's smaller sample.

**A. The three mechanisms 8.33 named are all refuted, and each dies to the same control.** 8.33D
asked why the S&P short side alone fails to stack and offered alternation, a higher invalidation
share, or one detector refiling on the same level. The control is the S&P LONG side, which reaches
p99 0.887 on the same instrument in the same window:

| product-side | n | invalidated | promoted | expired | alternation | repeat level | detector mix |
|---|---|---|---|---|---|---|---|
| **S&P long** | 362 | 41% | 54% | 6% | 46% | 8% | LOADING_AGGRESSIVE 77%, BREAK_ACCEPT 17% |
| **S&P short** | 421 | 39% | 55% | 6% | 44% | 9% | LOADING_AGGRESSIVE 76%, BREAK_ACCEPT 18% |

🔑 **Every axis matches to within two points, and the short side is the FAVOURABLE one on two of the
three** - it carries a lower invalidation share and lower alternation. A mechanism present in equal
measure in the healthy case is not the cause of the sick one.

**B. Burstiness, the obvious fourth candidate, is refuted in the opposite direction.** Conviction is
a decaying sum, so it stacks only when contributions land inside a decay window of each other, and
two sides with equal composition can still peak differently if one arrives in bursts. Measuring
arrivals inside one 1800s half-life:

| product-side | n | max per 30 min | p90 per 30 min | median gap | p99 conviction |
|---|---|---|---|---|---|
| S&P long | 362 | 20 | 11 | 198s | 0.887 |
| **S&P short** | 421 | **26** | **12** | 215s | **0.507** |

⚠️ **The short side has more supply AND bigger bursts, and still peaks 1.75x lower.** Every
composition and timing explanation available in the stored rows now points the wrong way.

**C. What it actually is: one session.** Dropping each product-side's single best day and refitting:

| product-side | p99 | best day | p99 without it | collapse |
|---|---|---|---|---|
| **S&P long** | 0.887 | 2026-08-27 | **0.445** | **-50%** |
| S&P short | 0.507 | 2026-08-28 | 0.448 | -12% |
| gold long | 0.232 | 2026-08-26 | 0.214 | -8% |
| gold short | 0.491 | 2026-08-28 | 0.361 | -27% |
| Nasdaq long | 0.321 | 2026-08-26 | 0.321 | 0% |
| Nasdaq short | 0.355 | 2026-08-28 | 0.288 | -19% |

🔑 **The S&P long side loses half its p99 to one day, twice the next-worst collapse, and lands on
0.445 against the short side's 0.448.** Its daily peaks are 0.981 on 08-27 and then 0.500, 0.467,
0.448, 0.297, 0.154, 0.100: the best session is nearly double the second best. The top 1% of its
anchors is three evaluations in one 30-minute cluster on one day. **So the two S&P sides are the
same to within half a percent, and 8.33D's divergent cell is the long side rather than the short
one.** The asymmetry was one session, not a mechanism.

**D. Supply normalisation collapses the two SIDES of a product almost exactly, and does not collapse
the three products.** Refitting 8.33D on its own definition, p99 divided by the sum of absolute
signed weight per active hour:

| product-side | p99 | steady state | normalised |
|---|---|---|---|
| S&P long | 0.887 | 0.2450 | 3.62 |
| **S&P short** | 0.507 | 0.2852 | **1.78** |
| gold long | 0.232 | 0.0791 | 2.93 |
| gold short | 0.491 | 0.1553 | 3.16 |
| Nasdaq long | 0.321 | 0.1255 | 2.56 |
| Nasdaq short | 0.355 | 0.1370 | 2.59 |

Raw spread 3.82x, normalised 2.04x over all six, and five of six inside **1.41x** against 8.33's
1.29x. **The structure replicates**: the single low outlier is still the S&P short side. But read by
product rather than by rank, the picture is different and sharper. Within a product the two sides
agree to **1.01x on the Nasdaq and 1.08x on gold**; across products they differ by up to 1.71x, and
they cluster by product rather than converging. The S&P's own 2.03x side split is section C's one
session, not a third pattern.

🔑 **So normalising by supply answers the question it was built for - why one product's sides sit on
different scales - and does not answer the one 8.33 hoped for**, which was replacing three fitted
thresholds with one scale-free score. 8.33D's "a score normalised by supply would be close to
scale-free" is too strong on this sample. What survives is narrower and still useful: supply
explains the SIDE asymmetry, so a per-product threshold does not need a per-side one.

**E. The re-measure of 8.33A and 8.33B, on a larger sample.** Both are re-run here because the
sprint's decision rules read them at 300 active hours and the window is 109.

| question | 8.33 | now | movement |
|---|---|---|---|
| invalidation penalty earned? | null, 566 episodes | null, **587** episodes, no run-level p below 0.31 | **replicated** |
| expiry informative on gold? | 36% own-side, run p **0.058** | 38% own-side, run p **0.1325** | **weakened** |

⚠️ **The gold expiry effect moved AWAY from significance as the sample grew**, which is the pattern
that D464-to-8.31 already punished once. It is the reason the sprint gates every recommendation at
300 active hours rather than acting on 8.33.

**F. One incidental result worth its own line: the Nasdaq inversion of 8.33C persists.** Racing
`PROMOTED` episodes on their own side, the Nasdaq returns 43/107, **40%**, anchor p=0.0527, run
level 11W/21L p=0.1102. Gold leans the right way at 56% and the S&P is flat at 53%. **The Nasdaq
detectors promote and the market goes the other way**, on a second reading with a larger sample.

**What this changes.** The S&P threshold of 0.88 was fitted to the p99 of section C's single
session, which is why the S&P reaches it in 1 session of 19 and has emitted nothing. That is now a
measured mechanism rather than the suspicion recorded in `config/templates/es-draft.yaml:186`
("p99 off one burst; recalibrate on a second"). The operator's pending decision to cut it to 0.40
is supported independently by this: 0.40 sits just under the 0.445 and 0.448 that both S&P sides
reach once the outlier session is removed.

**Not measured and it matters:** whether the 08-27 S&P session is a data artifact or a real
one-off regime. Section C establishes that it is one session, not that the session is spurious.

## 8.35 Three of the four unread stored streams carry a direction and none of them predicts the tape, and the fourth is our own output racing below chance

**Manual:** trader. **Evidence:** *measured*, at the sample sizes stated on each line.
**Date:** 2026-09-01.
**Source:** the EI-2 race harness in `scripts/replay_ledger.py`, validated in EI-1b. Window
2026-08-25 onward. Counts drift by a few rows between queries because all five tables are live.
⚠️ **Every figure here is PRE-DEPLOY.** Operator ruling 2026-09-01: a committed, undeployed batch
changes the micro and macro pipelines materially, so the stored record describes the shipped image
and not the one about to ship. The deploy is a boundary in the data and pooling across it is
contamination, the same shape as the contract roll and the `sample_count` boundary already recorded
here. Re-measure after the deploy rather than extending this window through it.

**A. The census.** The bias ledger reads `public.pattern_episodes` and nothing else. Four stored
streams sit unread. The question for each is whether it carries a direction at all, and whether its
occurrence predicts the same T3 first-touch race the episodes were raced on: a symmetric barrier at
the product's own T3 distance, 60 minutes, WIN when the row's own side is touched first.

| stream | rows | carries a direction | field | decided by the tape |
|---|---|---|---|---|
| `public.liquidity_dynamics` | 12,277 | 7,475, 61% | `implication` | 5,545 |
| `booksmart_data.uoa_alerts` | 4,937 | 2,196, 44% | `directional_bias` | 1,659 |
| `public.absorption_events` | 280 | 280, 100% | `absorbing_side` | 207 |
| `booksmart_data.signals` | 95 | 95, 100% | `signal_type` | 71 |
| *`public.pattern_episodes`, read* | *1,525* | *1,525* | *`side`* | *(8.31 to 8.33)* |

Two of the mappings were read off the producer rather than assumed, and one of the two would have
been backwards. `absorption_events.outcome` has a `REJECTED` value that reads like a failed
absorption and is not: `indicators/absorption/detector.py:296-298` defines it as the level pushing
price back **against** the aggressor, so it points the same way as `HELD` and harder. And
`booksmart_data.uoa_alerts` carries `directional_bias` next to a `conviction_weight double
precision` - a stream built with exactly the two fields the ledger consumes, and never wired in.

**B. The race. All four are null.** Run level clusters rows within an instrument at a 30-minute gap
and collapses each run to its majority, because rows minutes apart share a forward window and are
not independent trials.

| stream | WIN | LOSS | hit | runs W-L | run p |
|---|---|---|---|---|---|
| `liquidity_dynamics` | 2,790 | 2,755 | 0.503 | 54-40 | 0.180 |
| `uoa_alerts` | 822 | 837 | 0.495 | 55-58 | 0.851 |
| `absorption_events` | 106 | 101 | 0.512 | 42-28 | 0.120 |
| `signals` | 25 | 46 | **0.352** | 14-23 | 0.188 |

🔑 **The two large streams are at chance to within three parts in a thousand, on 5,545 and 1,659
decided rows.** That is a real negative rather than an underpowered one: whatever
`liquidity_dynamics` and `uoa_alerts` are measuring, their own direction field does not survive to a
one-hour horizon at T3 scale. Neither is a candidate ledger input on this evidence.

**C. A second pass on one pre-specified gate per stream, from the producer's own strength field, and
no gate revives anything.** Sixteen tests in total, so the bar to act on any single p is that it
survives being one of sixteen, and none comes close.

| gate | bucket | hit | runs W-L | run p |
|---|---|---|---|---|
| `at_key_level` | true | 0.504 | 53-42 | 0.305 |
| `conviction_weight` | above median | 0.589 | 24-14 | 0.143 |
| `outcome` | REJECTED | 0.561 | 15-7 | 0.134 |
| `confidence` | LOW | **0.323** | 11-20 | 0.150 |

The two that lean, high-conviction UOA at 0.589 on 141 rows and REJECTED absorption at 0.561 on 57,
lean the *right* way and are the two smallest samples in the table. They are worth re-reading at the
300-hour gate rather than acting on now.

**D. `booksmart_data.signals` is categorically different from the other three and its number is the
one to carry.** It is the system's own published output, so it is not a candidate ledger input at
all - feeding it back would close a loop on ourselves. Its census value is diagnostic, and the
diagnosis is uncomfortable: **25 wins against 46 losses, 0.352.** At the tick level that is
p=0.017; at the run level, which is the honest test, 14-23 and p=0.188. The Nasdaq alone is 4-16,
tick p=0.012. The LOW confidence tier carries it at 0.323 and the MEDIUM tier is 5-4 on nine rows.

⚠️ **This is 71 decided rows over one week and it is NOT significant at the run level, so it is a
flag and not a finding.** Two caveats are load-bearing before anyone quotes it. A signal ships with
its own stop and target geometry and its own intended horizon; a symmetric T3 barrier at 60 minutes
is one reasonable reading of "was it right" and it is not the product's own. And the sample is one
week of a live system. What makes it worth a ledger line anyway is the direction and the company it
keeps: it is the same sign as 8.34F's Nasdaq inversion, where promoted episodes race at 40%, and
the two are measured off different tables by different code.

**What this changes.** EI-4's question is answered in the negative, which is the useful answer: the
ledger is not leaving a directional edge unread in the stored streams, so the next round of work
belongs on the episodes it already consumes rather than on wiring a fifth input. The reason to
revisit `uoa_alerts` is its shape rather than its score - it is the only unread stream that already
carries a conviction weight - and the trigger is the 300-hour gate.

⚠️ **E. CORRECTION TO D, SAME DAY, AND IT REVERSES THIS ENTRY'S CLOSING LINE.** D closed by saying
the deciding test "needs the trade-journal outcome data that BookSmart does not yet record". **That
is wrong. BookSmart has recorded it since 2026-07-08.** `booksmart_data.signal_events` carries
`TARGET_HIT` and `STOP_HIT` per signal with a `target_index`, 303 rows, still writing today. The
measurement D called impossible was one query away, and the T3 proxy was never needed.

Keyed correctly, on the signal code **and** the instrument, over 157 resolved signal-instrument
pairs since 2026-07-08:

| product | target first | stopped first | reaches a target first |
|---|---|---|---|
| S&P | 21 | 25 | 45.7% |
| gold | 30 | 36 | 45.5% |
| Nasdaq | 19 | 26 | 42.2% |
| **all** | **70** | **87** | **44.6%** |

`TARGET_R_MULTIPLES` is `(1.0, 2.0, 3.0)` (`signals/geometry.py:49`) and T1 is floored at the
product's `min_t1_ticks`, so the first leg is a roughly symmetric barrier: about 1R of reward
against a 1R stop. **44.6% on that barrier is below break-even on the first leg**, and the three
products agree to within 3.5 points. Whether the system is profitable overall depends on the exit
policy across the 2R and 3R rungs, which is not recorded and is not inferred here.

🔑 **So section D's flag is corroborated, on a better instrument and a longer window, and it stops
being a flag.** The T3 proxy said 35.2% on 71 rows over one week; the product's own tracker says
44.6% on 157 pairs over eight weeks. Both are below half. **The two caveats D attached still bind
in one direction only**: the geometry objection is now answered, because this IS the product's own
ladder, and the sample objection is weakened rather than removed.

⚠️ **Three defects in the outcome record, all found while keying the join, all measured.**
1. **`signal_code` is not unique and collides ACROSS PRODUCTS.** 37 codes over 83 of 407 signal
   rows, 20%. The code is a date, killzone and sequence with **no product component**, and each
   product process numbers independently, so `260826ASIA1` is three different signals on ES, GC and
   NQ. Any lookup by code alone silently mixes products; `signal_events` is saved only because it
   carries its own `instrument`. Keyed on the code alone this same measurement returns 41.0% on 117
   rows, so the contamination moves the headline number by 3.6 points.
2. **13 signals record a `TARGET_HIT` after their `STOP_HIT`.** Either the tracker keeps running
   past the stop, which inflates any naive "did it reach a target" count, or the stamps are
   unreliable. Counting targets without ordering them against the stop gives 59.9% rather than
   44.6%, so this is the difference between a winning-looking system and a losing one.
3. **`target_index` reaches 4 on 6 signals against a three-rung ladder** whose valid indices are 0,
   1 and 2.

**Not measured and it matters:** the exit policy across the 2R and 3R rungs, which is what turns
44.6% into an expectancy. And every figure in this entry is **pre-deploy** (see the source note),
so it describes the shipped image rather than the one awaiting deployment.

## GC options off-RTH: quotes stay dense, trades effectively stop

**Measured** 2026-09-01T23:16Z to 23:45Z on the live Rithmic feed, market open since the 22:00Z
reopen, from NATS counts inside the compose network. Collected while proving Step 0(b) of
`tasks/options-strike-trim-2026-08-31.md`; that file holds the method and the confounds.

**The asymmetry is the entry.** GC option **quoting** stays heavy overnight while GC option
**trading** stops almost completely.

- **Quotes:** 1,467 to 2,400 distinct GC option symbols quote in any 30 to 60 second window,
  across 11 expiration roots. A representative 30s sample: OGV6 3,100 messages over 384 distinct
  symbols, then G1WU6 1,933/287, G2TU6 1,002/171, OG1U6 954/184, G1RU6 865/141.
- **Trades:** the **entire** options feed, every root and every strike, produced **1, 4, 0 and 13
  trades** in four consecutive windows totalling about four minutes.

⚠️ **The rate is not stable and the swing is far larger than the mean.** The same firehose measured
**345/s, 370/s, 1,931/s, 311/s and 69/s** inside forty minutes, a 28x spread with no market event
behind it and none of it caused by the probe. Two consequences, and the second is the one that
costs time:

1. Any options-volume figure quoted from a single short window is close to meaningless off-RTH.
   Take several, and report the spread rather than the mean.
2. **A before/after count with no concurrently measured control is void here**, because the
   background can move 5x mid-experiment. This voided one real measurement during the Step 0 run
   before it was caught.

🔑 **Why it matters beyond the trim.** It is direct evidence for the trim's premise, that GC's own
option quotes are the demand driving the path-loss ceiling in
[[feed-latency-is-a-path-loss-ceiling]]: the wire stays saturated with quote traffic through a
period when essentially nothing trades, so the cost is being paid for data no execution is using.
It also bounds what any off-RTH probe can establish. Anything reading a **trade** signal needs an
RTH window; anything reading a **quote** signal runs fine overnight.

**Not measured and it matters:** whether the ratio holds in the US afternoon peak, where the
lateness episodes actually occur. The trade side there is certainly higher; whether the quote side
rises proportionally decides how much of the peak load the trim removes.

## 8.36 The mech brief's probabilities are five constants, and the stand-aside constant is wrong by 15 to 25 points on the S&P and the Nasdaq, in the direction that says "something will happen"

**Measured** 2026-09-04 over the mech directives since 2026-08-21, one per product per hour, 762 rows
across the 18 reported cells and every one scorable. The resolving event is a first-touch race at the research T3 bar
(GC 9.00, ES 7.50, NQ 56.25 points) inside 60 minutes, from the last `minute_bars` close at or
before the anchor. Method, SQL and the per-cell table: `tasks/brief-directive-diagnosis-2026-09-04.md`
§3.4 and §10.

**Mechanism first, because it is what makes the calibration question answerable at all.**
`mech_directive.py:731-733` derives every alternative probability from the primary:
`alt1_p = 0.6 x (0.95 - primary_p)` rounded to 0.05, `alt2_p` the remainder. A WAIT brief is therefore
always `NEUTRAL 0.30, alt1 0.40, alt2 0.25` (or `0.35 / 0.35 / 0.25`), with 0.05 assigned to nothing.
Across the 762 scored rows the primary probability took five values in all. **The headline
probability is not the mode of its own distribution**: on 627 of the 762 rows the brief said "stand
aside, 0.30" while assigning 0.40 to a direction one line below, and on a further 70 it said 0.35
against an alternative at 0.35.

**What the tape did after a WAIT brief**, all WAIT cells pooled per product:

| product | n | side-1 bar first | side-2 bar first | neither in 60 min | brief's stated "neither" |
|---|---|---|---|---|---|
| S&P | 239 | 28.5% up | 28.0% down | **43.5%** | 0.30 to 0.35 |
| gold | 221 | 35.7% up | 37.6% down | **26.7%** | 0.30 to 0.35 |
| Nasdaq | 237 | 27.8% up | 20.7% down | **51.5%** | 0.30 to 0.35 |

Gold's constants are close to calibrated. The S&P and the Nasdaq are not, and the error runs the
dangerous way: a trader reading "stand aside, probability 0.30" reads a 70% chance of a move they are
not positioned for, when the measured chance is 48% to 56% that nothing reaches a bar at all.

**Gold's alternative ordering carries direction; the S&P's and the Nasdaq's do not.** `alt1_bias`
on a WAIT brief is the panel's dominant side (`mech_directive.py:724`). On gold, alt1 LONG resolves
up 42.3% against down 32.2% (n=149), and alt1 SHORT resolves up 18.5% against down 50.0% (n=54). On
the S&P the same split is 25.9/25.9 and 30.2/27.9. On the Nasdaq 26.3/18.3 and 28.6/28.6. As
reliability terms of a three-way Brier score against each product's own base rate: gold 0.008 and
0.014, S&P 0.054, Nasdaq 0.088.

**The directional briefs, all conviction cells pooled, n=65.** Named side's bar first **18 (28%)**,
the opposite bar first **24 (37%)**, neither 23. Stated probability 0.40 to 0.60. Eighteen against
twenty-four is p of about 0.44 two-sided, so this is not evidence the brief points the wrong way; it
is the absence of any evidence that it points the right way, at a stated confidence 12 to 32 points
above the realised rate.

**Not measured and it matters.**
1. The T3 bar's comparability across products. 56.25 Nasdaq points may be a wider bar in ATR terms
   than 7.50 S&P points, which would manufacture the Nasdaq's "neither" majority. Re-run on an
   ATR-normalised bar before quoting the Nasdaq figure as a property of the brief rather than of the
   bar.
2. The RTH against overnight split. A stalled ES clock in Asia (8.36 sits on the same cycles as the
   diagnosis) means the S&P's WAIT rows are overnight-heavy, where a 7.50 bar is far in an hour.
3. Whether the 0.05 unassigned mass is intended. Deferred as **DE-53**.

**What was ruled off the back of this, 2026-09-04, D504.** The constant probability comes off the
stand-aside line entirely: a corrected constant is still a constant, and this one names no resolving
event. Replacing it with a measured per-product rate is deferred to **DE-54**. The SVI neutral
quantile that sets the directional ceiling does NOT move on this evidence, and that decision is
deferred rather than closed: **DE-52** reopens it automatically when the first Brier report lands.
Items 1 and 2 above are scoped into that report rather than left open.

**Convention, and it is a choice this entry makes rather than one the product made:** the brief's
"Probability" names no resolving event. Scoring the primary hypothesis's bar first, with stand-aside
resolved as "neither bar", is the natural reading and the one a trader would apply; a different
reading changes the numbers and not the shape.


## 8.37 The mech brief's conviction ladder ORDERS outcomes correctly and states them about 15 points too high, so its directional failure is calibration and not discrimination

**Measured** 2026-09-04 over every mech directive in `booksmart_data.staging_mech_directives`
carrying a bias, 2,421 rows raced against `public.minute_bars`. 2,309 scored, 112 excluded as
UNSCORABLE. Resolving event as in 8.36: first touch of `reference +/- T3` inside 60 minutes. Scored
with the multiclass Brier and split exactly by Murphy. Instrument `scripts/score_directives.py`,
report `docs/brief-brier-2026-09-04.md`, 34 arms, and 26 mutants killed.

**Overall skill is -0.021**, so the brief is worth slightly less than its own base rate. Per
contract: ESU6 -0.038, GCQ6 +0.012, GCZ6 -0.011, NQU6 -0.047.

**The finding that is new here, and it is the opposite of what the headline number suggests.** Only
128 of the 2,309 rows are directional, and on those the brief genuinely separates outcomes.
Resolution runs one to two orders of magnitude above the stand-aside arm on every contract: ES
0.0943 against 0.0011, GCQ6 0.3673 against 0.0149, GCZ6 0.0776 against 0.0026, NQ 0.0649 against
0.0026. Their skill is negative anyway because reliability is larger still.

**The conviction ladder, pooled over all directional cells**, is the cleanest form of it:

| conviction | n | stated | realised | gap |
|---|---|---|---|---|
| WEAK | 92 | 0.409 | 0.250 | -0.159 |
| MODERATE | 30 | 0.578 | 0.433 | -0.145 |
| STRONG | 6 | 0.708 | 0.333 | -0.375 |

WEAK to MODERATE is correctly ordered and the realised rate rises 18 points with the tier, which is
the ladder doing exactly its job. Both tiers overstate by about 15 points. **STRONG carries six rows
and says nothing; do not quote its gap.** Overall the named side is reached first on 29.7% of the
128 directional rows.

**Convention:** subtracting roughly 0.15 from the directional probabilities would move these cells
from negative to positive skill without changing one direction the brief calls. That is a
calibration change, not a model change, and it is far smaller than moving the SVI neutral quantile.

**Not measured and it matters:** whether the cells a LOWER neutral quantile would admit behave like
these. They are the weaker reads by construction, and no statistic over admitted rows bounds them.

## 8.38 An hourly ATR cannot be computed on two thirds of the tape, and the third it can be computed on is RTH by selection

**Measured** 2026-09-04, same population as 8.37. Racing to one hourly ATR instead of the T3 bar
scores **766 of 2,424 rows and drops 1,658 as UNSCORABLE**. An hourly ATR needs about 15 contiguous,
well-filled hours before the anchor, and `public.trades` carries permanent holes that are worst
overnight, so the rows that survive sit behind unusually complete tape.

**The selection is severe and it runs along the session axis.** ES scores 242 RTH rows against
**12** overnight, NQ 243 against 18, and GCQ6 has **no** overnight rows at all. On the T3 bar the
same products are majority overnight (ES 528 of 783). Three overnight groups return a degenerate
climatology - every race resolving the same way on 12, 32 and 18 rows - so their skill is undefined
rather than bad.

**Mechanism:** this is the same tape-hole fact recorded for `public.trades`, surfacing as a
measurement bias rather than as missing data. The ATR pass looks like a second opinion and is not
one, because it scores a different population.

**Convention:** an ATR-distance figure is quotable for the DIRECTION of a calibration error and for
nothing per-product or per-session. At the wider bar P(NEITHER) reaches 0.488 at its lowest and
0.755 at its highest against a stated 0.30, which confirms 8.36's direction independently.

## 8.39 Fixing every probability in the mech brief is worth about four and a half points of Brier skill, and 8.37's directional half does not survive cross-validation

**Measured** 2026-09-04, same population as 8.37, driver at `e12f85b3`. Replacing every cell's
forecast with that cell's own observed rate drives reliability to zero and moves neither resolution
nor uncertainty, because the cells and the outcomes are untouched. The Brier therefore falls to
`UNC - RES` and the skill becomes exactly `RES / UNC`. **No recalibration of any form beats that**,
whatever shape it takes, because recalibration changes the numbers attached to cells and never
changes which rows share a cell.

Measured over 2,315 scored rows: skill as published **-0.022**, ceiling **+0.023**, leave-one-out
**-0.002**.

**Mechanism:** the ceiling is the whole of what the calibration question is worth, and it is small
because the resolution is small. A brief with no resolution has nothing for better numbers to
recover. Improving this brief means giving it something new to separate outcomes with; the
probabilities attached to what it already separates are worth four and a half points of skill in
total, and only if fitted perfectly.

**Measured, and it splits the two arms in opposite directions.** On the stand-aside arm the held-out
fit takes ES from -0.035 to -0.003 and NQ from -0.042 to -0.001, removing about nine tenths of the
loss and landing the brief level with its own base rate. Those arms' ceilings are 0.002 and 0.004,
so the fix stops the loss and buys nothing past it. On the directional arm every group's held-out
skill sits far below its ceiling and below zero: ES 0.145 against -0.154, GCZ6 0.126 against -0.149,
NQ 0.103 against -0.067, GCQ6 0.562 against -1.358 on 7 rows.

⚠️ **Not measured and it matters: whether the directional resolution in 8.37 is real.** Leave-one-out
is structurally pessimistic by about `(1-p)/(k-1)` per cell, which is a thousandth on the 634-row and
591-row stand-aside cells and over a tenth on a 7-row one. The directional arm is 129 rows across 20
cells with 12 of them at 5 rows or fewer, so the held-out figures above are a lower bound and not a
verdict. **8.37's "states them about 15 points too high" is a direction on thin evidence, not a
magnitude to ship**, and correcting the emission path by that number would be fitting it to noise.
The stand-aside constant is the one this population can actually support, and it moves UP rather
than down: the brief prints 0.30 where NQ realises 0.427 and ES 0.379.

**Convention:** quote the ceiling beside any future score of this brief. A skill without the ceiling
it is measured against reads as a problem to fix when it is often a bound to accept.

## 8.40 A late feed produces signals that are internally consistent and already dead, and the live tracker then judges them on the same late prints

**Measured** 2026-09-05, weekly signal review (`docs/signal-review/2026-09-05/diagnosis.md` class
A and F, `tasks/signal-review-2026-09-05.md` §7.1 and §7.5). On 2026-09-04 `bridge.feed_age_seconds`
climbed from 100 s at 13:30Z to 3,451 s at 16:15Z, about 100 s every five minutes, identically on
GC, ES and NQ, while `feed.last_tick_age_seconds` read 0.1 to 0.5 s and dropped ticks read zero.
The stream never stopped; it ran late. A smaller episode on 09-03 13:35Z to 14:50Z peaked at 496 s.

Ten of the week's 45 constructed signals and seven of its 31 `EP` emissions were sent inside those
windows. At the moment each message left, the exchange was already through the stop on two (482,
485, GC LONG, 25 and 30 minutes late), past T1 on six (459, 479, 480, 486, 487, 488) and between
the two on two (461, 478). The tape scores five of the ten as T1 before the stop and three as T3
before the stop; none of those verdicts was reachable at the printed entry.

**Mechanism.** Every consumer between the bridge and the Telegram send reads the same delayed
stream: directive, panel, specialist findings, trigger, geometry, and the live tracker. Each is
consistent with the others, so no gate fires. The one component that notices, the hourly ATR
provider (`geometry.py:246`, staleness 180 s), returns `None`, and `geometry.py:432-438` reads
that as "no volatility floor" rather than "no signal": `atr_points` and `stop_floor_ticks` are null
on exactly the eight rows 478, 479, 480, 482, 485, 486, 487, and 488, and present on the other 37. Two
of those eight shipped an 18-tick stop on gold (1.8 points, against a floor of 28 to 70 ticks where
present), and those two are the two dead-on-arrival rows.

**Measured, the tracker half.** The live record disagrees with the tape on 19 of 45 signals, 18 of
them inside the lag windows: signal 478 was stopped at 14:18:52Z on a price the exchange printed at
13:59 to 14:03Z, before the signal existed; 486 and 487 were stopped within 30 s of being sent on
14:37 and 14:51 prints. The nineteenth (426) is a one-print touch that a once-per-second sampler
missed.

**Not measured and it matters:** the cause of the lag itself. It is upstream of the bridge and
identical on three products, which the 08-24 to 08-28 path-loss episodes already showed. What is
new here is the consequence: the signal path has no notion of feed age at all.

## 8.41 A T3 payer is recorded as INVALIDATED because nothing terminal happens at T3

**Measured** 2026-09-05, same review, class F. Of the 14 constructed signals whose tape verdict is
T3 before the stop, 9 carry live `status=INVALIDATED` (416, 421, 446, 469, 472, 479, 480, 486, 487).
Five of them (416, 421, 446, 469, 472) have no lag disagreement at all: the tracker saw all three
targets, wrote the `TARGET_HIT` events, kept checking the stop, and wrote `STOP_HIT` when price
came back through it hours later.

**Mechanism.** `STOP_HIT` sets the terminal status; a T3 hit sets nothing terminal, so the stop
check continues after the ladder is complete. The record the operator reads calls nine of the
week's fourteen best trades invalidated, and any live-record hit rate is biased down by exactly
this.

**Convention:** score outcomes on the tape (`scripts/score_week_signals.py`), not off
`payload.status`, until the live status is terminal at T3.

## 8.42 The emission score restates the directive's conviction three times, so the tier is the conviction relabelled

**Measured** 2026-09-05 on the 45 `decision_json` rows of the review window. `net = E1 + E3 + E4 +
P1 + P2 + TRANSITION_ALIGN`. E3 and E4 are functions of the directive's conviction word on all 45
rows: (1.0, 0.25) under WEAK (28 rows), (1.5, 0.5) under MODERATE (11), (2.0, 1.0) under STRONG
(6). E1, the aligned minus opposed specialist dimensions, equals the conviction's rank on 41 of 45
and differs by one on the other four. P1 never fired; `FRESH_FLOW` and `UOA_CONFIRM` are reserved
at zero; P2 fired on five rows and `TRANSITION_ALIGN` on eight. Net takes eleven distinct values
and two of them, 2.25 and 4.0, cover 31 of the 45 rows. Tier: every WEAK row is LOW; every STRONG
row is MEDIUM; HIGH needs four of six dimensions aligned and no cycle this week had four, so 414
and 443 at net 7.0 were clamped to MEDIUM.

**Measured, the consequence.** Tier LOW reached T1 first on 15 of 30 (50%), MEDIUM on 8 of 15
(53%). One row moves the MEDIUM cohort by seven points, so the split is no signal, which is what
a relabelling predicts. The shadow-mode floor on ES and NQ (`SCORE_BELOW_FLOOR`, `net < 2.5`)
refused 23 signals that were sent anyway: the refused 23 reached T1 first on 11 (48%), the accepted
22 on 12 (55%). The floor does not separate winners from losers on this evidence.

**Mechanism.** All three components read the same specialist panel, and the conviction word is set
from that panel. The trigger's side, the feed age, the stop's distance in ATR units and the
re-emission count are in hand at decision time and none is read.

**Convention:** quote a tier split beside its sample resolution. 8.37 and 8.39 already showed the
directive's own conviction orders outcomes on thin evidence and does not cross-validate; a score
that copies the word cannot do better than the word.

## 8.43 Half the week's signals were re-emissions of a thesis already sent, and the repeats outperformed the originals

**Measured** 2026-09-05, class E. 23 of 45 constructed signals had a same-side constructed signal on
the same instrument in the previous 60 minutes: every cluster in the window is one hourly directive
re-emitted at the 10-minute loop cadence under a new large-trade trigger. The trigger's side never
enters the score, and 23 of 45 signals carried a large trade on the side opposite to the signal;
those reached T1 first at 52% against 45% for the 20 whose trigger agreed, so the trigger decides
when and not whether.

**Measured, and it points away from a stricter dedup.** First-of-thesis signals reached T1 first on
7 of 22 (32%); repeats on 16 of 23 (70%). The first signal leaves at the directive flip, the
earliest and least confirmed moment; the repeats enter after the first hour has moved.

**Mechanism.** The dedup window equals the loop cadence, so the time check never catches a repeat on
the next slot, and `MECH_POSITION_OPEN` guards only the mechanical-candidate path.

⚠️ **Not measured and it matters:** this is one week, 22 against 23 rows. The live record holds 157
resolved pairs since 07-08 keyed on `(signal_code, instrument)`, and the same split runs on them
for the cost of one script. Until that is done the 32% against 70% is a direction, not a rule.

## 8.44 The constructed plan resolves inside one hour's noise: the stop sits at two thirds of an hourly ATR and T1 at the same distance the other way

**Measured** 2026-09-05, class G, on the 37 of 45 rows carrying an ATR. The stop distance R is 0.65
(GC), 0.68 (NQ) and 0.80 (ES) of the hourly ATR at the median, with a minimum of 0.51 on every
product, which is the 0.5 ATR floor binding. T1 is one R by construction. The median adverse
excursion over the following 24 hours is 6.2 R and the median favourable 6.7 R, several hourly
ATRs each, so the stop and T1 both resolve inside the first hour's oscillation. T1 was reached
before the stop on 23 of 45 (51%), which is the expected value of a 1:1 race at that distance.

**Measured, the side split, and it is larger than the sample resolution.** SHORT 8 of 18 (44%) T1
first against LONG 15 of 27 (56%); SHORT median MFE 2.50 R and MAE 9.21 R, LONG 9.65 R and 2.87 R,
in a window where GC closed up from 4380 to 4480, ES from 7646 to 7726, and NQ from 29134 to
29540. The directive carries no trend input (DE-55, blocked on `trend_1h` not being persisted), so
nothing in the pipeline could tell a short in an up week from any other short.

**Mechanism.** The directive was validated at the research T3 distance over 60 minutes (D504 R1);
the plan measures itself at 0.65 of an hourly ATR either side of the last print. The two horizons
are not the same instrument, and the plan's is the shorter.

**Not measured and it matters:** how much of the favourable travel a wider geometry would have
captured before the stop. That is the capture measurement of the same review, and it gets its own
entry when it lands.

**Convention** the plan is built on: structure stop with a floor of 0.5 hourly ATR, ladder at 1R,
2R, 3R from the last print.

## 8.45 The tape ran a median 5.8 R past the third target on the fourteen signals that reached it, and the brief already named a reachable level past it on five of them

**Measured** 2026-09-05, class K of the weekly review, on `public.minute_bars`, by
`scripts/score_week_capture.py` (`d70a02be`, `865e47c1`); the full tables are in
`docs/signal-review/2026-09-05/capture.md`. Over the 43 constructed signals with a bar before the
stop (482 and 485 have none), the favourable excursion ran a median 1.32 R past the last target
reached before the stop, 149.3 R in total. Over the 14 that reached T3 before the stop the median is
5.80 R and the total 118.2 R, and 10 of the 14 went 3 R or more past T3: 445 went 24.0 R further,
443 22.7 R, 452 14.1 R, 451 13.8 R, 420 12.4 R. The ceiling, off the unconditional 24-hour
excursion and so not conditional on the stop, is 338.9 R over the 45, median 5.57 R. By side, LONG
left 122.7 R of the 149.3 R on the table over 27 rows and SHORT 26.6 R over 18.

**Measured, was there a way at generation.** The brief's `KEY LEVELS & TRIGGERS` block was in the
payload of all 45. Of 94 key-level candidates on the signal side beyond entry, 39 (41%) were reached
before the stop; the trigger's stacking or pulling price 19 of 38 (50%); ATR multiples 46 of 148
(31%); the prior day's and the prior cash session's high and low 13 of 69 (19%), mostly out of
reach. Past mechanical T3 specifically, 10 of 45 signals carried a candidate of any family that the
tape reached before the stop, 5 of them a key level the brief named: 420 (VAH and call wall), 421
(VAL), 443 (call wall), 445 (POC, VAH, and call wall), 451 (call and put wall).

**Measured, the ladders.** Each rung raced against the stop, R credited for the furthest rung
reached first, R read off the printed price rather than the rung's index. Mechanical 1R/2R/3R: 39.3
R over the 45 (0.87 per signal). Mechanical plus a fourth rung at the nearest key level past T3:
50.7 R (1.13), five fourth rungs hit, nothing before T3 moved. ATR multiples 1/2/3: 47.8 R (1.06),
but 8 rows fell back to the mechanical score for want of an ATR, and it costs the shorts (8.2 R
against the mechanical 13.0 R). The nearest three key levels alone: 38.3 R, worse, 15 rows fell
back. **The 11.35 R the fourth rung adds is 8.05 R from one row**, 443's call wall at 4500, reached
11.05 R out; the other four add between 0.30 R and 1.38 R each. By side the rung adds 11.05 R to
LONG and 0.29 R to SHORT.

**Mechanism.** A level-aware target placer already exists and already reads the structural set at
the moment the targets are built. `_clamp_targets_to_blocks` (`ai/orchestrator.py:3822`) pulls a
rung sitting on or inside a Tier-A or Tier-B heatmap block onto the block's front-run price, and by
rule only ever toward entry (`:3894-3898`). It moved 11 rungs on 9 rows this week; 5 of the 11
discarded raw prices were reached before the stop, and the R given up by the move sums to 0.93.
`_target_prices` (`signals/geometry.py:375`) floors T1 at the product's minimum T1 distance, which
moved T1 on 11 rows. So the levels are machine-readable where the ladder is built; what the ladder
lacks is a rung beyond 3R, not the data to place one.

**Convention.** MFE before the stop excludes the bar that touches the stop whatever else that bar
holds. `beyond_r` is negative when the stop ended the move before T1. A candidate at or behind
entry is dropped rather than raced. Prior day is the New York calendar day before the signal's;
prior cash session is the last 09:30 to 16:00 New York session that had closed.

**Not measured and it matters:** one week, and the fourth-rung gain is one signal's. Whether a
trader holds a fourth rung through the pullbacks that stopped 446, 469, and 472 hours after T3 is a
behaviour question the tape cannot answer. And the extra rung changes nothing about the 1R/2R/3R
ladder that decided 31 of the 45 rows before T3 was reached.

## 8.46 The reference LLM call had no directional edge over the mech synthesizer, and its apparent edge was bin count

**Measured** 2026-09-06, DE-59, by `scripts/score_directives.py --compare-brain` (`3320e08a`) over
`booksmart_data.staging_mech_directives`; full report in `docs/de59-brain-vs-mech-2026-09-06.md`.
While `AI_BRIEF_MODE=mech_shadow` ran, 2026-07-19 to 2026-08-05, one reference LLM call fired
alongside the synthesizer on the same inputs and persisted its own directive on the same row. 433 of
those rows score on both engines at the T3 distance and a 60-minute horizon. **Held-out skill is
negative for both and worse for the LLM: mech -0.050, brain -0.119 under an even completion of the
unpublished mass and -0.119 under a NEITHER completion.** The brain trails on every product except
NQ, where it leads by 0.002 on 152 rows and then trails by 0.331 at the ATR distance on 41.

**Mechanism, and it is the part that generalises past this pair.** The brain's in-sample resolution
is 0.1303 against mech's 0.0376, 3.5 times, which read alone says the LLM separates outcomes far
better. It does not. Its forecasts fall into **85 cells against mech's 24 over the identical rows**,
and resolution rises mechanically with cell count, so a forecaster that emits more distinct
probabilities scores higher resolution before it has predicted anything. Leave-one-out prices it,
and held out the LLM loses more than twice the skill mech does. **Read `res` next to `cells` or not
at all.**

**Convention.** The brain publishes a headline call and one probability with no alternatives, so the
remaining mass was supplied under two rules and both are reported. Both were given the synthesizer's
own 0.95 total, so the unassigned residual is identical on both arms.

**Not measured and it matters:** the window closes 2026-08-05, so the mech side of every pair is the
pre-D378 engine and this answers whether the LLM produced resolution at all, not whether it beats
today's synthesizer. The 214 shadow rows carrying no probability are reference failures rather than
missing data, so excluding them drops the LLM's worst cases. Both limits flatter the LLM. No later
window can reproduce this: `mech` mode fires no reference call, so 0 of 1,753 rows since 08-05 carry
one.

## 8.47 The first signal at a directive flip loses; the repeat over a stopped prior does not

**Measured** 2026-09-06, D517, on mech-produced signal rows 2026-08-14 to 2026-09-05 (n=175, 173
scored: GC 71, NQ 67, ES 37); full report in `docs/signal-review/2026-09-06/o4-reemission-split.md`,
pre-registration `docs/signal-review/2026-09-06/o4-o8-preregistration.md`. On a 1:1 race of
T1-before-stop, the first emission after a directive flip wins 25 of 77 (32.5%) and a repeat wins 53
of 96 (55.2%), a gap of +22.7 pp; per instrument ES +27.8, GC +18.5, NQ +25.6. Two-proportion
z=2.99, p=0.0028; within-cluster permutation p=0.0001; cluster bootstrap 95% CI [+8.4, +37.7] pp;
out-of-sample slice +18.0 pp, p=0.0487. Repeats are indistinguishable from a coin (p=0.36); firsts
are significantly worse than one.

**Measured, the mechanism.** 77 of 98 repeats fired over a prior the tape had already stopped,
median 6.0 min from prior to stop; a first that goes on to be a prior is stopped in a median 7.0 min
against 19.0 min for the population. Firsts carry the wider stop (55.0 against 41.5 ticks) and MAE
at 60 min is 2.34 R against 0.72 R, so R-size and fill are ruled out.

⚠️ **Not measured and it matters:** whether the gap survives once the first emission is recorded and
not sent, because the rule deletes the cohort that was measured; and whether 60 minutes is the right
boundary for a repeat.

## 8.48 Same-level re-emission bursts within an hour were the direction paying, not noise

**Measured** 2026-09-06, D518, in the week 2026-08-31 to 2026-09-05; full report in
`docs/signal-review/2026-09-06/o8-dedup-replay.md`. 31 emissions scored R +18 on the 60-minute race;
the six bursts (repeat emissions at one level and side inside an hour) produced 15 R of that 18, and
every burst was net profitable; 5 of the 6 bursts are same-side repeats. A level-and-side
one-per-hour rule leaves 24 emissions at R +13; a 5-minute side-hold leaves 31 at R +16; the union
leaves 24 at R +13 with zero bursts.

⚠️ **Not measured and it matters:** six bursts in one week is the whole sample; whether a burst set
is net-positive in other weeks is unknown, and the harness `scripts/replay_episode_dedup.py`
re-runs the measurement over any window.

## 8.49 Friday is quiet overnight and into the close, and is NOT quiet in the cash session, which refutes the course claim we were about to build a rule on

**Measured** 2026-09-07 on `public.minute_bars`, `source='history'`, start-labelled, US Eastern,
with an hour-of-day control on every claim. Full report and SQL:
`docs/mech-calendar/2026-09-07/tape-calendar-effects.md` sections 1.2 to 1.6. Usable sample after
filtering is 89 GC, 37 ES and 39 NQ sessions, which is 17 Fridays on gold and 7 on each index
product.

**What survives the hour control.** Friday's overnight band (18:00 to 08:59 ET) and Friday's
closing band (14:00 to 16:00 ET) run 10% to 18% below the all-week level on both volume and range,
on all three products, and the mean and the median agree. Gold alone is *busier* than usual in the
first cash hour, at 1.20 on volume and 1.12 on range, where the S&P is 0.91 and the Nasdaq 0.98.
Gold's within-session tilt on a Friday, morning index minus afternoon index, is +0.34 on volume
against a flat baseline on other weekdays, t = 2.6, and it holds on a split-half of the 17 Fridays.

⛔ **Refuted, and this is the entry's point.** The course material the operator uses states that
Friday's ATR runs 60% to 80% of Wednesday's and that Friday afternoon breakouts fail. That is not
what this tape says. Gold's Friday RTH range is **1.03**, which is no effect at all. The S&P and
Nasdaq do show a full-session deficit, 0.83 and 0.81, but it is **entirely overnight**: the cash
session does not carry it. So the claim as written would have produced a mechanical rule that
suppresses Friday cash-session activity on evidence that describes the Globex hours instead.

⛔ **Two further apparent effects that are artifacts, both worth naming because both look real in a
mean.** The Wednesday closing-band spike reads 1.27 to 1.42 on the mean and 0.85 to 0.97 on the
median, and it is one date, 2026-06-17, firing on all three products at once. Gold's Friday midday
elevation is 1.121 on the mean and 0.961 on the median. **On this tape a mean without its median
beside it is not a finding**, which is a rule about the instrument rather than about the market.

⚠️ **Not measured and it matters:** 7 Fridays on each index product is a description, not a result,
and the S&P and Nasdaq draw those 7 from the same calendar dates, so their agreement with each
other is one sample and not two. Gold's 17 is the only weekday figure here worth treating as a
measurement.

## 8.50 Gold's option expiry days are QUIETER, not busier, and every other calendar effect we tried to measure was too thin to call

**Measured** 2026-09-07, same sample and same controls as 8.49; report sections 2 to 4.

**Gold expiry days run 0.86 on volume and 0.74 on daily range**, and the effect survives the
hour-of-day control. The direction is the opposite of the intuition that an expiration day is an
active day, and it is the kind of negative worth holding, because a rule written from the intuition
would have raised expected activity on exactly the days the tape lowers it. Price also closes
nearer the day's midpoint on expiry days, 0.53 on gold and 0.49 on the S&P, which is the pinning
proxy behaving as expected.

⚠️ **The pinning number rests on 4 gold dates and 3 S&P dates, so it is a description.** Say it as
one.

⛔ **Gold's month-end range effect was a sample-boundary artifact and does not exist.** It first
read 1.218 at t = 2.09, which is the shape of a finding. The 2026-03 block is gold's entire March
sample and carries no ordinary days to compare against, so the month-end days were being measured
against a different month. Dropping it gives 1.085 at t = 0.85. **Month end is now unmeasured in
either direction rather than measured as present.**

⚠️ **Not measured at all, for lack of sample:** quarter end (1 complete quarter end per product),
the day after monthly expiry (1 usable session, because one candidate is Juneteenth and another
falls in a July data hole), and quad witching as distinguishable from an ordinary expiry (1 date,
which is also the quarterly roll, so the two cannot be separated). These are absences of sample,
not absences of effect, and the distinction is the whole of what makes them safe to record.

## 8.51 Minute bars are START-labelled, and the study that is cited as the methodological authority for this tape says the opposite

**Mechanism**, measured 2026-09-07 and re-measured independently before it was written down. A bar
stamped `m` covers clock minute `m` to `m+1`, not `m-1` to `m`.

The decisive cell is the maintenance break. Under end-labelling the last bar before the 17:00 to
18:00 ET break would be stamped 17:00, so 17:00 would be present on every trading day; it is absent
on all of them but one. The bar stamped 18:00 is present, and the control that makes it count is
the weekday split, because Sunday opens at 18:00 ET under either convention and would otherwise
confound the test: 18:00 bars appear Monday through Thursday too, and under end-labelling those
would sit inside the break and could not exist.

`docs/trader-manual/findings/timing-study-2026-08-04.md` control 2 asserted end-labelling and has
been corrected in place. **Its conclusions are unaffected**, confirmed two ways: an era split
across its own sample boundary shows the convention stable on both sides, so this was an error in
the study rather than a change in the data, and its minute table turns out to match raw labels, so
its headline that 09:30 is the most extreme minute of the index day stands.

**Why this is in the ledger rather than only in that document:** every tape study starts by choosing
band boundaries, and the study is what they read to choose them. At hour-band resolution the error
is one minute in sixty and harmless. At minute resolution it moves the opening print into the wrong
bar, which is precisely where the largest effect in this tape lives.

⚠️ **2026-09-11: the convention above is right for today's table, and the paragraph on the timing
study is WRONG about why the two disagree.** The data did change. Migration 0037, deployed on
2026-08-20 (D303, D306), rebuilt every row of `public.minute_bars` one minute earlier onto the
opening edge, so an era split over today's table compares two halves that were both rewritten and
cannot see the change. The archive the migration left, `public.minute_bars_pre0037`, is the control
that can: across the break it holds bars labelled 17:00 (46, 42, and 105 for ES, NQ, and GC) and
none labelled 18:00, while today's table holds those same counts at 16:59 and none at 17:00. The
archive's 18:01 counts (63, 66, and 131) sit at 18:00 today. So the timing study's control 2 was
right for the table it read, and the 2026-09-07 correction to it is corrected in place; the table
is in `docs/mech-calendar/2026-09-07/tape-calendar-effects.md`. **Before calling a documented
convention an error, check `alembic/versions/` for a migration that rewrote the table**, because a
split inside the rebuilt table returns stable on both sides whether or not anything changed.

## 8.52 What the published record on expiration actually supports, and the four claims it does not

**Source: outside literature, weighed 2026-09-07** for the mech calendar task
(`docs/mech-calendar/2026-09-07/literature.md`, which carries the citations and marks every claim by
source class). This entry records the conclusions, because the manuals will otherwise reach for the
folklore versions of all four rejected claims. Nothing here is measured on our tape; where our tape
has an opinion it is noted, and 8.49 and 8.50 are the tape entries.

**Strong enough to build on.**

- **Gamma per unit of underlying move scales as 1 over the square root of time to expiry.** Textbook
  and derivable. One day against thirty days is roughly 5.5 to 1 for a near-the-money option. The
  consequence is that the same notional of open interest is not the same hedging force at different
  tenors, and summing expiring notional flat across tenors understates the near leg badly.
- **Expiration effects follow the settlement PROCEDURE, not the calendar date.** This is the
  strongest result in the area and it comes from a natural experiment: the June 1987 change to S&P
  500 settlement, replicated on the ASX in 1997. It is a mechanism claim, so unlike a return anomaly
  it does not decay. Practically, an AM-settled contract and a PM-settled contract sharing a third
  Friday behave oppositely through that day, and treating them as one pool is the error.
- **Standard CBOE SPX and NDX monthlies are AM-settled in all twelve months and stop trading the
  Thursday before.** Exchange rulebook. So on the third Friday a large block of what looks like
  expiring gamma is already gone before the session starts.
- **0DTE is about 48 percent of index option volume**, monthly volume having gone from 0.08M
  contracts in 2011 to 34.4M in 2023 (BIS). This weakens the third Friday rather than strengthening
  it: expiration is now a daily event on the index complex, so research built on a market where it
  was monthly is less applicable, not more.
- **Dealer positioning SIGN is visible only to clearing members.** Every published gamma-exposure
  number, ours included, substitutes an assumption for it. A GEX-derived regime is a computed
  quantity under a named assumption and is never an observed fact.

**Four claims the record does not support, and the manuals should not carry.**

- **Opex-week and week-after returns.** Two peer-reviewed papers with OPPOSITE signs. It is also the
  claim class McLean and Pontiff measure as losing 58 percent of its effect after publication, and it
  sits inside Sullivan, Timmermann and White's data-snooping category. No directional or volatility
  expectation should be attached to expiration week.
- **The day-of-week RETURN effect.** Clearly present in developed markets in the 1980s, faded through
  the 1990s, and largely dissolves under a data-snooping correction. It is established, and
  established as extinct. Note this is about returns; 8.49 records a real but narrow ACTIVITY
  pattern, which is a different claim.
- **Gold month-end central-bank buying.** Nothing above vendor and blog class exists in either
  direction. The plausible real month-end mechanism in gold is the contract roll, which this repo
  already records as a contaminant of any naive history pool, so anyone measuring the effect on an
  unadjusted pool will find one and it will be the roll.
- **Pinning to strikes, as applied to our data.** The stock-level result is strong and replicated,
  about 16.5 basis points, but half its mechanism is single-name manipulation which cannot operate on
  an index. Worse for us, the one futures result available (Golez and Jackwerth, 1990 to 2008) finds
  S&P 500 futures pin toward the FUTURES-option strike and are pushed AWAY from the INDEX-option
  strike, and the index chain is the one we hold. A pin rule built on our chain is possibly
  sign-inverted.

⚠️ **One trap named explicitly, because our own tape looks like it agrees and does not.** Leg 3's
`pin_own` statistic measures how close the close sits to the day's own range midpoint, which is a
quiet-day measure. Pinning means closeness to a STRIKE. The two are unrelated and `pin_own` must not
be cited as our tape confirming the pinning literature.

🔑 **Where our tape beats the published work**, and it is worth knowing which way this runs: the
day-of-week literature is built on daily closes, which fuse the overnight and cash sessions. 8.49
separates them and finds the equity-index Friday deficit lives entirely in the overnight hours. That
distinction is invisible to the published work and is ours.

## 8.53 The quote stream and the book disagree about the best bid and offer far more often on the Nasdaq than on the S&P, and the gap is nineteen to one

**Manual: both. Evidence: measured. Date: 2026-09-07.**

⛔ **READ THE AMENDMENT AT THE END OF THIS SECTION BEFORE USING ANY NUMBER IN IT. Measured
2026-09-08: the three rates below are not on a common denominator, and the headline ratio is
confounded with a difference in how often each product is sampled.** The heading is left as first
written rather than silently corrected, because what the amendment establishes is that the
comparison was never valid, not that a different ratio is right.

**Source:** `public.heatmap_columns`, the stored frame header's flag byte, over 2026-08-31 to
2026-09-07. The one-second rate is the fraction of stored one-second columns on which the two
sources disagreed for long enough to be recorded.

At one-second resolution the two disagree on **0.92% of seconds on the S&P, 3.20% on gold and
17.24% on the Nasdaq**. The Nasdaq's rate is about nineteen times the S&P's and about five times
gold's. Anyone reading a depth display should know that the product with the busiest book is also
the one whose two views of the touch agree least often.

**The disagreement arrives in episodes rather than as scattered seconds, and the episodes run about
seventy seconds.** That length is derived rather than timed directly: over a two-hour Nasdaq window
on 4 September the affected seconds group into runs averaging about four sixteen-second buckets.
Two consequences follow for anyone designing a study. A count of affected seconds is not a count of
independent events, so the effective sample is far smaller than the nominal one, the same trap 2.x
records for overlapping forward windows. And an average taken over a long window understates what a
busy window looks like: that same Nasdaq midday window ran at **32.28%**, roughly twice the
product's own weekly figure.

**The episodic structure is why a coarser view does not average the disagreement away, and instead
concentrates it.** *mechanism.* Widening a bucket by four does not give four independent looks at
the touch, because adjacent seconds usually sit inside the same episode. Solving for how many
independent looks a fourfold widening actually buys gives about **1.27 at the one-to-four-second
step, rising to about 2.21 at the sixty-four-to-two-hundred-fifty-six-second step**, never the four
that independence would give. The rise is the signature of the episode length: at four seconds a
bucket usually sits inside one episode, and at two hundred and fifty-six seconds it usually spans
several.

**The strongest evidence that this is a property of how the streams are reconciled rather than a
property of any one product's tape:** the *rate* differs nineteenfold across the three products
while the *widening factor* does not. Gold and the S&P both amplify about 8.2 and 8.1 times from
the one-second view to the two-hundred-fifty-six-second view, agreeing to within a twentieth of one
percent at the widest step, despite the S&P's underlying rate being three and a half times lower. A
property of the tape would scale with the tape; this does not. The Nasdaq's smaller 3.2 times is
saturation, not a third behaviour: at a 42.69% input there is little room left to grow.

⚠️ **Not measured and it matters: why the Nasdaq's rate is nineteen times the S&P's.** 1.8 records
that the Nasdaq churns its book about four times as fast as the S&P, which points the right way and
is nowhere near large enough on its own. Whether the remainder is message rate, ordering between
the two streams, or something in how the depth view is maintained has not been established, and the
difference is large enough that a study comparing depth quality across products would be measuring
it without meaning to.

### 8.53a Amendment, 2026-09-08: the three products are not sampled at the same rate, so the rates above are not comparable and the nineteen-to-one figure does not stand

**Evidence: measured.** The instrument that produced 8.53 is not the tape. It is a detector whose
sensitivity is set by how often it is asked, and it is asked twenty times more often on the Nasdaq
than on the other two.

**The Nasdaq's heatmap sampler runs at 50 ms and gold's and the S&P's run at 1000 ms.** *measured.*
The environment of the three running containers carries `HEATMAP_SAMPLE_INTERVAL_MS=50` on the
Nasdaq service and nothing on the other two, which take the code default of 1000. The stored frames
confirm it without reference to the environment: the mean source count per column is 19.99, 79.96,
319.71, 1278.07 and 5083.87 across the five bucket widths on the Nasdaq, against 1.00, 4.00, 16.00,
63.96 and 254.28 on the other two. **So a one-second column is one observation on gold and the S&P
and twenty observations combined on the Nasdaq**, and 8.53's "fraction of stored one-second columns
on which the two sources disagreed" therefore means two different things in the same sentence.

**The detector's threshold is set by the sampling interval rather than by its own dwell.**
*mechanism.* It requires a disagreement to persist across a wall-clock interval, and it treats an
episode as over only when it observes agreement. Neither condition can be evaluated between
samples. The practical threshold is therefore about 100 ms on the Nasdaq and about 1000 ms on the
other two, a tenfold difference in what counts as a disagreement worth recording.

**Driven over a scripted timeline in which the disagreement is held identical and only the sampling
cadence changes, the detector returns opposite verdicts.** *measured.* One continuous 150 ms
disagreement is recorded at the fast cadence and is invisible at the slow one. Two unrelated 60 ms
disagreements a second apart, with genuine agreement between them, are correctly ignored at the
fast cadence and are recorded as one event at the slow one, because the agreement between them
falls between samples. And on identical input, introducing a single 950 ms gap in sampling turns no
recorded events into two.

**What follows for anyone reading 8.53.** The gold-to-S&P comparison survives untouched, because
both are sampled once per second: gold disagrees about three and a half times as often as the S&P,
and that is a like-for-like figure. The Nasdaq's rate cannot be placed on the same scale from the
stored data at all, because the flag is a single bit written after twenty observations are combined
and the underlying count is not retained. From the sampling geometry alone the true per-observation
gap between the Nasdaq and the S&P lies somewhere between about 0.6 and 11 times, which spans
"quieter than the S&P" and "much noisier than the S&P" and therefore settles nothing.

**The paragraph 8.53 calls its strongest evidence is right, and it is now better supported than it
was.** *mechanism.* It argued that the pattern is a property of how the two streams are reconciled
rather than of any one product's tape. That is correct, and the reconciliation turns out to be
cadence-dependent in a way nobody intended, which is a stronger version of the same claim. Read
separately by product, the widening effect is cleanest on gold and the S&P, whose buckets are
almost always complete: their complete-bucket rates climb from 3.11% to 24.03% and from 0.89% to
5.81% as the bucket widens from one second to two hundred and fifty-six.

⚠️ **The Nasdaq's apparent widening is mostly an artefact of incomplete buckets and should not be
read as the same effect.** *measured.* Splitting its columns by whether the bucket received every
sample it expected, the complete ones run 10.00%, 9.13%, 9.01%, 6.39% and 0.82% as the bucket
widens, which falls rather than rises, while the incomplete ones sit at 74.02%, 72.63%, 70.96%,
70.98% and 74.16%, which is flat across a two-hundred-and-fifty-six-fold range of bucket width. What
rises with the bucket width is the share that are incomplete, from 10.5% to 72.2%, for the
mechanical reason that a wide bucket needs a long unbroken run of samples to be complete. **A
bucket missing a tenth of its samples is nearly seven times more likely to be flagged than a
complete one**, which no per-observation probability can produce and which a clock that keeps
running while observation stops produces directly.

⚠️ **The seventy-second episode length in 8.53 is not refuted, but it inherits the same doubt and
should be treated as an upper estimate.** *not measured and it matters.* It was derived from how
affected seconds group into runs on the Nasdaq, and both the twenty-fold combination and the
gap-driven false positives act to lengthen an apparent run.

⚠️ **Not measured and it matters, restated: whether the Nasdaq's book and quote genuinely disagree
more often at all.** 8.53 asked why the gap is nineteenfold. The prior question is whether there is
a gap, and answering it needs either a count of disagreeing observations per bucket rather than one
combined bit, or the three products sampled at a common rate. Neither exists today. **Until one
does, no study should use these three numbers to compare depth quality across products**, which is
the exact error 8.53's closing paragraph warned about, arriving through the instrument rather than
through the tape.

## 8.54 A gold monthly option NEVER terminates on a Friday, and the modal day is Tuesday

**Measured** 2026-09-08, by evaluating `GCContractCalendar.calculate_option_expiry` over every
contract month from 1990 to 2070.

**972 contracts, 81 years, zero Fridays.**

| weekday | contracts | share |
|---|---|---|
| Monday | 159 | 16.4% |
| Tuesday | 423 | 43.5% |
| Wednesday | 151 | 15.5% |
| Thursday | 239 | 24.6% |
| **Friday** | **0** | **0.00%** |

The five terminations in view are OGV6 2026-09-24 Thursday, OGX6 2026-10-27 Tuesday, OGZ6 2026-11-24
Tuesday, OGF7 2026-12-28 Monday and OGG7 2027-01-26 Tuesday.

**The mechanism is that the rule avoids Friday on purpose.** *mechanism.* Gold's option terminates on
the 4th-to-last business day of the month PRIOR to the contract month, and when that day is a Friday
it walks back one business day. Friday is therefore excluded by the rule's own branch rather than by
accident of the calendar, which is why the zero is exact rather than merely small.

⚠️ **One code path could in principle produce a Friday and never does in 972 contracts.** The
pre-holiday branch walks back from a Monday through the weekend and lands on Friday, and nothing
re-checks the Friday condition afterwards. It needs the 4th-to-last business day of a month to be a
Monday whose Tuesday is a holiday, and the US market holiday set does not cluster that way at
month end. Recorded so the zero is read as measured over a range rather than proven for all time.

**Why this matters more than a calendar curiosity.** The intuition is that gold options expire on the
third Friday, and that intuition is wrong twice over: wrong rule, and wrong weekday class. A rule
keyed on a weekday would fire on gold's expiration day essentially never. This is the same conclusion
leg 5 reached from the listed chains when it killed the GC day-of-week line, and it is consistent with
8.50, where gold's expiry days measure quieter rather than busier. **Identify a monthly termination
from the calendar rule. Never from `weekday() == 4`.**

⛔ **A remembered figure did NOT survive and must not be written anywhere: that a gold monthly lists
"five to seven times" the strikes of its largest weekly.** What was actually measured on the live
chain is 160 strikes on each of the two monthlies in view against 32 on the following week's dailies.
That is a ratio of 5, but the 32-strike weeks are FAR weeks, and near-week and far-week listing depth
differ on their own. The comparison confounds listing depth with contract type, and no near-week
weekly was measured against a monthly. **Listing size is not yet a validated discriminator for a
monthly. The calendar rule is.**

⚠️ **`options/feeds/config.py`'s `resolve_option_expiration` returned the third Friday of the contract
month until this was found**, which is 22 days wrong for OGV6 and lands on a weekday gold never
terminates on. The correction is step 1 of `tasks/mech-calendar-plan-2026-09-08.md`. Whether that
wrong value reached a live brief is a separate question and is **not measured**.

---

## 8.55 GC's 60-minute adverse excursion in the London morning is 6.3 points at the median

*measured* 2026-09-08, over `public.minute_bars` for `GCZ6`, last 30 days. For every entry at the top
of an hour between 05:00Z and 11:00Z, the maximum adverse excursion over the following 60 minutes,
long side, n=149.

| statistic | points |
|---|---|
| p25 | 3.6 |
| **median** | **6.3** |
| p75 | 10.1 |

**What it is for: sizing a stop against noise rather than against a round number.** A stop is a claim
that price moving this far means the idea was wrong. This distribution says what price does in that
window when nothing at all is happening, so it is the floor a stop has to clear before it is testing
anything. At 6.3 points, a stop of that size is stopped out by the median hour on its own.

**The working figure is roughly double it.** A 12-point stop sits near the 80th percentile of pure
noise, which is defensible: it survives four hours out of five with no adverse information at all. Read
the other way, a stop under about 7 points in this window is a coin flip dressed as risk management.

⚠️ **The window is specific and does not generalise.** 05:00Z to 11:00Z is the London morning, which
is before the COMEX cash session opens at 12:20Z. Excursion in the cash session is a different
distribution and has not been measured here. Do not carry the 6.3 across the open.

⚠️ **This is the noise floor and not the whole stop question.** It bounds the stop from below. It says
nothing about the target, and a stop cleanly above the noise still loses money when the target sits at
the same distance, because clearing noise is not the same as having an edge. Worked example in
`docs/trade-journal-review-2026-09-08.md`, where 18 live trades carry 12-point stops that are correctly
sized by this measure and still lose in all twenty stop and target combinations tested.

---

## 8.56 The trading day divides into 46 half-hour slots whose available movement varies seven-fold, and not one of them carries a direction

*measured* 2026-09-09, over `public.minute_bars`, 272,986 bars, 1 June to 8 September 2026, front
month selected per product per day by daily volume. For every half-hour slot on every day, entry is
the open of the slot's first minute bar; the statistic is `greatest(max(high) - entry, entry -
min(low))` over the following 60 minutes, which is **the move that was available** to a position
opened then, whichever way it went. Deliberately direction-blind. Window is June onward because ES
and NQ minute coverage before then is structurally partial (9, 127, 221 and 313 bars per day for
February to May, against roughly 1,100 from June). GC is healthy throughout and its slot ranking is
near-identical between the June window and its full history, top eight slots the same set in the
same order, which is the control that the short window is not distorting the result.

**The peak is common to all three products and it is the New York cash open.** Median available move,
and the same figure as a multiple of that product's own median slot.

| UTC | local | platform | GC pts | GC vs typ | ES pts | ES vs typ | NQ pts | NQ vs typ |
|---|---|---|---|---|---|---|---|---|
| 12:30 | 14:30 | 15:30 | 18.7 | 1.73 | 11.5 | 1.24 | 78.5 | 1.17 |
| 13:00 | 15:00 | 16:00 | 21.9 | 2.06 | 22.5 | 2.40 | 168.0 | 2.50 |
| **13:30** | **15:30** | **16:30** | **22.7** | **2.08** | **24.4** | **2.65** | **196.3** | **2.88** |
| 14:00 | 16:00 | 17:00 | 18.7 | 1.74 | 23.1 | 2.46 | 142.8 | 2.08 |
| 15:00 | 17:00 | 18:00 | 17.9 | 1.72 | 18.9 | 2.04 | 122.3 | 1.78 |

**Gold runs on two clocks and the indices run on one.** GC has a second peak in the Shanghai morning
at 00:30 to 01:00Z (1.72 and 1.79 times typical, 91% and 94% of days delivering at least 25 basis
points). ES is at 1.00 and 0.91 in those same slots and NQ at 1.15 and 1.02, so there is no index
case for trading the Asian session at all. This is the one structural difference between the products
that the profile shows, and it is large.

**The quietest comparable slots**, excluding 20:30Z for the reason below. GC 20:00 at 0.62 typical,
then 22:30 at 0.70, then 10:00 at 0.82. ES 22:30 at 0.62, then 03:00 and 03:30 at 0.65. NQ 22:30 at
0.66, then 10:00 at 0.67, then 04:00 at 0.67. **So the ratio between the busiest and quietest slot is
about 3.4x on GC, 4.3x on ES and 4.4x on NQ**, and against the true floor at 20:30 it is closer to
five to seven.

🔑 **NO SLOT HAS A DIRECTIONAL BIAS, and this is the finding that decides how the rest is usable.**
Re-run with a symmetric 25 basis point bracket above and below the entry, recording which side is
touched first inside the hour: across all 138 product-slot combinations the share of days touching
the upside first runs 34% to 63%, centred on 50. The largest gap anywhere is GC at 12:00Z, 57%
down-first against 33% up-first, which is about 2.1 standard errors; testing 46 slots needs roughly
3.3 before it means anything. Nothing comes close. An earlier pass over GC's full history agreed by a
different route: per-slot drift runs -2.53 to +2.50 points against a standard deviation of 6 to 20,
maximum |t| about 2.86 at 02:30Z.

**So the clock is a filter and never a signal.** It says when there is something to trade. It says
nothing about what to do, and a trigger at a high-movement time is the only shape the measurement
supports. This pairs exactly with the no-edge result in
`docs/trade-journal-review-2026-09-08.md`.

**The "enter the slot before the big one" premise is nearly right and slightly backwards.** Entering
at 13:00Z rather than 13:30Z keeps 96% of the available move on GC, 92% on ES and 86% on NQ; entering
at 12:30Z keeps 82%, 47% and 40%. Being early costs movement and buys nothing, because being early is
a directional bet by construction and the paragraph above says there is no direction to bet on. The
usable form is a window, 12:00 to 15:00Z, not a timed entry.

**The dead-time figure is the one to quote at a trader.** Share of days where neither side of that
25bp bracket is touched within the hour: GC 70% at 10:00Z, 63% at 09:00Z, against **3%** at 13:00Z
and 13:30Z. That is the same quantity as `100 - pct_25bp` from the first pass and the two agree to
the point everywhere, which is the internal consistency check on both.

⚠️ **20:30Z is EXCLUDED and its raw number must not be published as a result.** The CME maintenance
break is 21:00 to 22:00Z (measured: 1 stray bar across 68 days in those two slots), so the forward
60-minute window from 20:30 contains only about 29 tradeable bars rather than 59. It passes the
`nb >= 30` filter by a hair and is therefore measured over half a window. It is genuinely the
quietest slot; its printed 0.40 to 0.48 multiple is not comparable to any other row.

⚠️ **Availability is not profit, and the gap is worst exactly where the ranking is highest.** This
measures the move that existed on mid prices, not the move a trader could capture. Real fills slip,
and they slip most in the peak slots. A study of time-of-day alone also cannot separate a slot that
is reliably busy from one distorted by a handful of large scheduled-release days, and most of why
12:30 to 13:30Z looks the way it does is scheduled US macro.

**Published for the trader as** `Forty-Six Half Hours`,
<https://claude.ai/artifact/2dpbMJq4oxLdFH91oYjZuc>. Query sources kept in the
session scratchpad as `all3b.sql` (slot profile) and `first2.sql` (first-touch bracket); the second
needs indexed temp tables and a LATERAL, because the range join against an unindexed CTE is a nested
loop that does not finish.

---

## 8.55 When a GC options chain gets its open interest back after a closure

*measured*, 2026-09-09, over `booksmart_data.options_snapshots` joined to `options_strike_data`.
Found while diagnosing `tasks/gc-oi-dark-2026-09-08.md`, and it is a fact about the WIRE rather than
about this codebase, which is why it is here rather than only there.

**On a normal Sunday reopen, open interest is on the chain almost immediately.** Either side of the
2026-08-28 to 2026-08-30 weekend: the Friday close snapshot at 20:44Z holds 960 strikes of which 511
carry OI; the chain then rebuilds, and the **first full snapshot after the reopen, 08-30 22:19Z,
carries 668 OI-positive strikes of 1,088**. That is nineteen minutes after the session opens, and
668 is larger than the 511 the Friday snapshot held, so the number cannot have come from anything
this system stored. It came off the wire.

**Volume behaves completely differently at the same instant, and the asymmetry is the useful part.**
Across the same four hours, volume-positive strikes run 51, 71, 85, 94, 103, 120, 148, 164, 177, 219.
Open interest arrives as a block, because it is a daily figure the exchange republishes; volume
accumulates, because it is a count of what has traded since the reset. **So on a reopened chain,
OI-positive count is an availability signal and volume-positive count is an activity signal, and
reading a low volume count in the first hour as a quiet market is a mistake.**

⚠️ **After a holiday closure it took 9.8 hours instead of 19 minutes, and that is not explained.**
The 2026-09-08 reopen at 04:00Z returned 1,312 strikes with **zero** OI-positive, and the first OI
arrived at 13:49:23Z, which is 19 minutes after the equity cash open. The 08-30 case had a
48.96-hour closure behind it and the 09-08 case had 79.18 hours including Labor Day. Whether the
difference is the holiday, the length, or something on the subscription side is **not measured and
it matters**: the logs that would separate them were in containers recreated inside the gap.

**A healthy GC chain carries OI on 61% to 69% of its strikes**, measured over 2026-08-31 to
2026-09-03 at 61.0, 68.7, 67.9 and 63.1 percent, which is 635 to 703 strikes in absolute terms. Most
of a GC chain legitimately has no open interest at all, so a raw OI-positive count means nothing
without that denominator. This one already cost a diagnosis a wrong number: 490 read as a 37%
collapse against the full chain, when it is 72% to 77% against the healthy count.

**The CME weekend is a 49-hour hole in every options history and it is not a gap to explain.**
A `lag()` census over every consecutive snapshot pair since 2026-06-04 returns 49.56, 49.09, 49.06,
49.03, 49.12, 49.03 and 48.96 hours, running Friday about 21:00Z to Sunday about 22:00Z. Any study
over options history that treats a weekend absence as missing data is counting the exchange's own
calendar as an outage.

## 8.57 The London morning is the weakest block on two independent outcome measures, and it carries the easiest targets rather than the hardest

*measured* 2026-09-09, over the 70 tracked post-sprint signals in `booksmart_data.signals` from
2026-09-01, the non-`EP` code family only, joined to `booksmart_data.signal_events` on
`(signal_code, instrument)`. This is the outcome companion to 8.56, which measured available
movement per half-hour slot and found no direction in any of them.

**The benchmark has to be computed per signal, and this is the part that is easy to get wrong.**
For a driftless walk that stops at 1R, the probability of reaching a target at *k*R first is
1/(1+*k*). That equals one in three only when the target genuinely sits at 2R, and on 17 of these
70 signals it does not: a minimum-distance floor on the first target pushes the whole ladder out,
so the second target ranges from 2R to 13.5R and averages 2.46R. Applying a flat one in three to
that mixture is not a benchmark, it is three different questions added together. *mechanism*, and
it is a property of the platform rather than of the tape: `signals/geometry.py:449-457`, recorded
as **D548**.

**Scored correctly, the emitted signals sit slightly below a driftless walk and the shortfall is
inside noise.** Summing 1/(1+*k*) signal by signal gives 22.0 expected hits with a standard
deviation of 3.86 against **17 observed**, so *z* = -1.30. Restricted to the 53 signals whose
second target really is 2R, the flat null applies and gives 17.67 expected against **14 observed**,
*z* = -1.07. A third and independent measure, comparing each entry's favourable excursion to its
adverse excursion from the fill rather than from emission, returns 27 of 60 against a 50% null.
**No measure has found an edge, and none of the shortfalls is large enough to call a loss.**

**The block ranking is where the signal is, and two measures that share no arithmetic agree on it.**
On the clean 2R cohort, by whether price reached the second target: ASIA 21:00 to 06:00 UTC returns
5 of 11 (45%), NY 13:00 to 15:00 returns 5 of 14 (36%), NY afternoon 16:00 to 20:00 returns 2 of 9
(22%), and **London 07:00 to 12:00 returns 2 of 19, or 11%**. By the excursion measure, which uses
no targets at all, London returns 5 of 21 against New York's 11 of 17. London against every other
block is a gap of 24.8 points at *z* = 1.96; London against its own 1/3 null is *z* = -2.11,
meaning those signals do worse than no directional skill at all.

🔑 **The multiple-comparisons objection does not land here, and the reason is worth stating because
it usually does.** London was named as the suspect block **before** any of these outcomes were
computed, by 8.56's movement study and by the operator's own trading record. This is one
pre-specified contrast, not the worst of four picked out afterwards.

🔑 **And the ladder does not explain it. It points the other way.** London carries the easiest
targets of any block, mean *k* = 2.08, while ASIA carries the hardest at 2.96 and returns the best
rate. If target distance were driving the ranking, these two would be the other way round.

⚠️ *not measured and it matters*: whether the London result reflects the tape or the pipeline. 8.56
establishes that London's half hours do carry movement, so "there is nothing to trade" is not the
available explanation; what is untested is whether the reads themselves are worse there, or whether
R is mis-set for that block, which is the whole subject of **D544**. ⚠️ *not measured*: n = 19 for
London on the clean cohort, so every figure here moves on a handful of signals and this section
should be recomputed rather than quoted after another few weeks of emission.

✅ **The first of those two is now measured and it is 8.58 below: the tape's own 2R reachability in
the London morning is the worst contiguous run of GC's day.** So London's outcome shortfall is at
least partly a property of the tape rather than of the reads, and 8.57's open question narrows
rather than closes.

## 8.58 Reaching two units of risk before one is a property of the clock, and it varies four-fold across the day

*measured* 2026-09-09 and 2026-09-10, over `public.minute_bars` from 2026-06-01 to 2026-09-08, the
per-day front month by traded volume, for GC, ES and NQ. This is the **feasibility** companion to
8.56 and 8.57: 8.56 measured how far the tape moves in a half hour, 8.57 measured how the emitted
signals did, and this measures the only question that sits between them, which is whether a target
at twice the risk was physically reachable before the stop was.

**The method deliberately uses no signals and assumes no skill.** At every half-hour boundary, enter
at that minute's open in **both** directions, put the stop one R away and the target two R away, and
ask which was touched first inside 60 minutes. R is held fixed at the median risk the pipeline
actually issues for that product, so the number answers "could this have worked" rather than "did
this work". Averaging the long and the short case removes direction by construction: what is left is
pure reachability. 60 minutes is the platform's own `HORIZON_SECONDS` (`signals/path_metrics.py:29`),
not a number chosen here.

**The result is a four-fold spread and it is systematic.** GC runs from **9.2%** at 20:00 UTC to
**38.2%** at 00:30. ES runs from **7.7%** at 02:30 to **36.8%** at 13:30. NQ is much the flattest,
**19.7%** at 03:00 to **37.3%** at 13:00. Every slot sits below the 33.3% that an unbounded driftless
walk would give, which is expected rather than surprising: the 60-minute cap leaves a share of paths
unresolved, and those count against the rate here.

🔑 **The products disagree about which hours are good, and that is the finding with a design
consequence.** GC's best slot of the entire day, 00:30 at 38.2%, is among ES's worst at 16.2%. GC at
20:00 is 9.2% while NQ at the same minute is 24.2%. **A single clock gate applied across all three
products would be wrong for at least one of them at almost every hour**, so any gate built on this
has to be per product.

🔑 **London is genuinely poor on the tape, and this is what narrows 8.57's open question.** Across
07:00 to 10:30 UTC, GC reads 21.3, 22.8, 21.0, 18.4, 15.7, 14.7, 10.4 and 19.4 percent, bottoming at
**10.4% at 10:00**. That is GC's second-worst contiguous run of the day, rivalled only by 20:00 and
the 03:00 to 04:00 pre-London hours. ES over the same window is 11.4 to 20.8. NQ alone is moderate at
23.8 to 34.4. So the block where the emitted signals do worst is also the block where the tape offers
the least, for two of the three products.

✅ **This independently corroborates a trader recommendation that was adopted from an unrelated
instrument.** The operator's ruling of 2026-09-09 to stop trading 07:00 to 10:30 UTC came from their
own MT5 record, on different instruments and by a different measure entirely. The futures tape agrees
about the same clock window. ⚠️ Read that as convergence rather than confirmation: the two measures
share a clock and nothing else, and neither establishes the mechanism the other is seeing.

**The same question asked of the emitted signals rather than of random entries.** Path-ordered over
the 70 post-sprint signals, reading R off the persisted payload: **19 reached 2R before the stop, 35
stopped first, 1 was ambiguous inside a single bar, and 15 resolved neither way inside the hour.**
Conditional on resolving, that is **19 of 54, or 35.2%, against the 33.3% null.** By block, NY 45.8%,
London 29.4%, ASIA 23.1%. ⚠️ **A naive version of this measurement, taking the maximum and minimum
over the whole window instead of the first touch, returns 70% and is meaningless**, because it credits
movement that happened after the stop was already hit. The average adverse excursion over the hour
runs 3.15 to 6.69 R, so nearly every one of these signals is dead long before the window closes. **If
this measurement is ever repeated, it has to be path-ordered.**

🔑 **Minute bars are adequate to resolve the ordering, and that was checked rather than assumed,
because it is the obvious way for this measurement to be wrong.** The median one-minute bar is
**0.26R** for the clean cohort and **0.96R** for the floored one. A bar wide enough to span both the
stop and the 2R target occurs on **2 of 18** floored signals and **0 of 52** clean ones, and the
target and the stop fall in the same bar exactly **once** in 70. The stop reconstruction was also
validated against the platform's own recorded outcomes: of 70 signals, 42 agree that a stop happened
inside the hour, 6 agree that none did, and **22 disagree in one direction only**, where the tape sees
no stop inside 60 minutes but a `STOP_HIT` was recorded later. **Zero disagree the other way**, so the
reconstruction never invents a stop it cannot see. Where both fire, the recorded timestamp trails the
bar by a median of 60.7 seconds, which is one bar and is the expected granularity artifact.

⚠️ *not measured and it matters*: **whether the entry price was fillable at all.** Every figure here
assumes a fill at the emitted entry. That assumption is weakest exactly where R is smallest, since
entry and stop are then within a tick or two of each other.

⚠️ *not measured*: the surface holds R fixed at the product median. A signal issued with an R far from
that median sits on a different surface, and nothing here says how steeply the rate moves with R.

⚠️ *not measured*: 20:30 UTC carries **2** GC observations against 65 to 70 everywhere else, so it is
a boundary artifact of the settlement break rather than a slot. Do not read it.

## 8.59 The resting book reaches far outside the heatmap band, and on the Nasdaq the majority of it does

*measured*, 2026-09-11, over `public.heatmap_columns` tier 0 in the frozen window `2026-09-07
06:29:34+00` to `2026-09-10 22:41:00+00`, one trading week of live tape.

**Of the book levels the sampler is offered, the share that falls outside the band and is discarded
is 56.69% for NQ, 35.02% for GC and 25.04% for ES.** NQ's mean is **849.1** levels dropped per
column against 188.4M kept over 290,420 columns, p50 1,294 and p95 1,409; ES's mean is 203.2 and
GC's 317.8. So on the Nasdaq the band holds a minority of the resting book, and on the S&P it holds
three quarters of it.

*mechanism*: a level is dropped when its row offset falls outside `[0, row_count)`
(`heatmap/column.py:155-161`), counted rather than clamped to an edge row, deliberately, because
clamping paints a wall of liquidity that does not exist. The bands these rates were measured at are
2,048 ticks for NQ and GC and 1,024 for ES.

🔑 **The ordering is not a simple function of how wide the band is.** GC and NQ ran the same 2,048
ticks over this window and dropped 35.0% against 56.7%, so the Nasdaq's resting book is spread
substantially further from mid, in its own tick units, than gold's. ES's rate is the lowest of the
three on HALF the band width of the other two.
⚠️ *not measured*: the same comparison expressed as a percentage of price, which needs each
product's tick value and a reference price and is not derivable from the columns read here. The
tick-unit comparison above is what the data supports.

🔑 **Doubling the band recovered about 7.5 points, and that figure needed a concurrent control to
be worth anything.** NQ's band went from 1,024 to 2,048 rows at `2026-09-07 06:29:34+00` and its
drop share fell 66.655% to 56.690%, a fall of 9.97 points. ES changed nothing at all across the same
two windows and still fell 27.474% to 25.039%, 2.44 points, so a fifth of NQ's apparent improvement
was the tape rather than the change.
⚠️ **And the absolute count moves the other way, which is why the share is the better instrument
here.** ES's mean dropped per column ROSE 187.9 to 203.2, up 8.2%, with no configuration change of
any kind. Book activity over a week is enough to move a raw count by that much, so a before-and-after
on counts alone would read a busier tape as a regression.

⚠️ *not measured and it matters*: **where the dropped levels actually sit.** A dropped level is
discarded at encode time and never reaches the stored frame, so nothing in the store says whether
the levels outside 2,048 ticks are just past the edge or far beyond it. That is the one question
which would say how much a wider band buys, and it cannot be answered from stored history at any
band width. It needs an instrument at the sampler, or a live capture of the raw book.
⚠️ *not measured*: whether the 7.5-points-per-doubling slope continues past 2,048 ticks. One
doubling was measured; extrapolating it assumes a tail shape nothing here establishes.

## 8.60 Break-and-accept is two minute closes, and on that definition it trails its own tape at an hour while the loading campaign on the S&P is one flurry split by a five-second timeout

*measured*, 2026-09-11, `scripts/score_episode_outcomes.py --control-window-minutes 60` at both
horizons over all 3,541 rows of `public.pattern_episodes` (2026-08-25 18:20Z to 2026-09-11 08:25Z),
plus grouped SQL over the same table, `public.absorption_events` and `public.ledger_gate_decisions`
since 2026-09-01.

**Lift against the local control, T3 target, PROMOTED rows only.**

| type | scored | 60 min rate | 60 min lift | 15 min lift |
|---|---|---|---|---|
| LOADING_AGGRESSIVE | 949 | 52.1% | -0.1 | +2.6 |
| BREAK_ACCEPT | 585 | 45.5% | **-7.2** | -0.6 |
| STOP_RUN_RECLAIM | 14 | 64.3% | +9.6 | +21.3 |
| LOADING_PASSIVE | 11 | 63.6% | +4.7 | +5.2 |
| FLOW_ABSORPTION | 22 | 54.5% | -1.7 | -0.7 |
| LEVEL_RESOLUTION | 7 | 42.9% | -17.5 | -13.8 |

Break-and-accept is the only high-volume pattern that is WORSE than no information, and it is worse
on both sides (SHORT -6.5, LONG -8.3). The rerun of 2026-08-26 read -19.5 on 71 rows; the sign held
on eight times the sample. By regime it is a drift-entry problem: NEUTRAL/LONDON -13.9 on 117,
DRIFT_SHORT/ASIA -15.1 on 41, DRIFT_SHORT/LONDON -20.3 on 14, while CHOPPY/LONDON is +10.7 on 29 and
CHOPPY/NEW_YORK +2.6 on 17. A break out of chop carries something; a break inside a drift is late.

*mechanism*: what the detector calls acceptance is `acceptance_min_closes = 2` and
`acceptance_min_volume = 150` in `indicators/volume_profile/config.py`, borrowed from the level
reaction machine by VP.1 and never fitted. Every row on all three products carries `mc=2 mv=150` in
its priors; `VolumeProfileTemplate` exposes neither field, so the ES template's
`acceptance_min_volume: 1250` at line 70 is the LIQUIDITY section's key and does not reach this
tracker. Median PROMOTED duration is 59 s on ES, 71 s on NQ and 88 s on GC: the second close
promotes, and the "run" is one minute old. Median volume outside on a promoted ES run is 823
contracts against a floor of 150, so the volume prior binds nowhere. Two closes outside a 70% value
area is a poke, not value migrating, and the scorer says so.

**The S&P's loading campaign is not a campaign.** Since 09-01: ES 945 LOADING_AGGRESSIVE rows,
NQ 212, GC 125. Median ES PROMOTED duration is **36.5 s** (p25 13 s); GC's is 444 s, NQ's 190 s.
The arming rule is a second same-side burst inside an hour, and a burst ends after
`burst_timeout_seconds = 5.0`, so on a tape with 804 prints of 20 lots per 35 hours (3.27) the
second burst is the same flurry re-opened five seconds later. 8.11's premise that repetition is
what makes a campaign is defeated by the burst boundary on ES. This is also why ES is the product
that emits: 126 bias emissions since 09-01 against GC 15 and NQ 31, and 106 of ES's 126 were
confirmed by LOADING_AGGRESSIVE.

**Passive loading is starved by a single-slot tracker, not by the tape.** HELD absorptions with a
side since 09-01: ES 93, GC 96, NQ 52. Opens: ES 29, GC 40, NQ 27. A HELD arriving while a campaign
is open at another level is dropped silently (`_PassiveLoading.on_absorption`), and a campaign lives
an hour, so on ES 64 of 93 candidates never opened anything. Of those arriving within an hour of
the previous HELD, only ES 9, GC 3, NQ 2 were same-side within four ticks, which is the pair the
definition needs. Verdicts since 09-01: ES 6 promoted / 22 expired, GC 1 / 39, NQ 1 / 24.

**"Episodes rarely fire on ES and NQ" is refuted by the log.** Rows since 08-25: ES 1,886, GC 866,
NQ 789. The chart shows no episode rows at all (only bias-emission marks in the bottom pad); the
orderflow tape shows every verdict, with EXPIRED and INVALIDATED painted neutral by design.

*not measured and it matters*: whether a 3-close or 5-close acceptance restores the edge. It cannot
be run from history: the tracker publishes only STARTED, REJECTED and the acceptance event, so the
closes a run reached after promotion are not stored. A replay over `public.trades` with the
value-area tracker is the instrument.

## 8.61 No episode type precedes more movement than the hour around it already carries, and break-and-accept is a symmetric fade of a fifth of a T3

*measured*, 2026-09-12, `scripts/score_episode_followthrough.py --horizons 15,60`, the PROMOTED
rows of `public.pattern_episodes` (3,674 rows of every verdict, 08-25 to 09-12) whose forward
window is complete, against the
same +/-60 min local control as 8.60. Units are T3 distances (ES 7.5, GC 9, NQ 56.25 points). Three
statistics per row: realised range over the horizon (direction-agnostic), favourable excursion in
the episode's side (MFE), adverse excursion against it (MAE); each reported as own minus local.

**At one hour, every type is flat on range.** `d_range` is within +/-0.05 T3 for the three
high-volume types (LOADING_AGGRESSIVE 977 rows -0.00, BREAK_ACCEPT 586 -0.01, LOADING_PASSIVE 13
+0.05). The share of rows whose range beat their own neighbourhood is 44%, 45% and 38%. An episode
does not mark the start of a move; it sits inside a period that was already moving, which is why
its neighbourhood matches it.

**BREAK_ACCEPT is a fade, uniformly.** At 60 min `d_mfe` -0.21 and `d_mae` +0.20 on 586 rows: the
tape goes a fifth of a T3 further against the side than the neighbourhood does, and a fifth less
with it. The sign holds on every product (ES -0.26/+0.22, GC -0.22/+0.19, NQ -0.15/+0.19), every
regime (NEUTRAL -0.21/+0.23, CHOPPY -0.13/+0.21, DRIFT_SHORT -0.19/+0.14, DRIFT_LONG -0.27/+0.10)
and every session with 20 rows. 8.60's regime split on the T3 hit rate (CHOPPY/LONDON +10.7 on 29)
does not survive as an excursion: CHOPPY is against-side on the mean. A hit rate is a threshold
statistic on a small cell; the excursion mean is the steadier instrument and it says fade.

**Longer does not help either detector.** By open-to-promote duration at 60 min: BREAK_ACCEPT
<60 s -0.18/+0.18 (266), <300 s -0.23/+0.21 (317). LOADING_AGGRESSIVE >=900 s, which is the
campaign 8.11 meant, is flat with no side at both horizons (15 min +0.00 range, -0.01/+0.01; 60 min
+0.01, +0.02/-0.01, 93 rows). The only cell with any range lift is the <60 s flurry on ES that 8.60
called a non-campaign: +0.14 T3 at 15 min, z +5.0 on 561 rows, and no side (+0.05/+0.09). So a
minimum inter-burst gap would remove the one thing the detector finds and add no direction, and a
slower acceptance has no support from the stored rows.

**What does precede movement, on small samples.** STOP_RUN_RECLAIM at 15 min: range +0.50 T3,
MFE +0.39, MAE +0.11 on 16 rows (z +2.2), the only with-side cell in the log; at 60 min its MAE is
-0.71 against a range of -0.50, so the adverse side is capped after the reclaim while the
neighbourhood keeps moving. FLOW_ABSORPTION precedes quiet: range -0.61 T3 at 60 min (z -2.3, 23
rows, 26% beat), MFE -0.54. LOADING_PASSIVE at 60 min is +0.25/-0.20 on 13 rows, the right shape and
too few to read.

*mechanism*: the three high-volume detectors trigger on consequences of activity (a burst of 20-lot
prints, two closes outside value), so their local control is drawn from the same active hour and
they cannot lead it. A leading marker has to fire on something that precedes activity, which is
what a stop run and a passive campaign are and a break is not.

*not measured and it matters*: the fade on BREAK_ACCEPT is measured against the side the detector
assigned; whether inverting it clears the ledger's conviction threshold on the same rows is a
`scripts/replay_ledger.py` question, not run. STOP_RUN_RECLAIM's 16 rows need a trades replay to
reach a sample that can carry a decision. 8.62 answers the first.

## 8.62 What the bias ledger emits fades at one hour, and filing an accepted break for the other side removes the fade without adding an edge

*measured*, 2026-09-12, `scripts/score_ledger_output.py --horizons 15,60`. One real `BiasLedger`
per instrument on each product's shipped template (thresholds GC 0.36, ES 0.40, NQ 0.32, half-life
3600 s, default weights), fed every row of `public.pattern_episodes` (3,674, every verdict, 08-25 to
09-12) in resolution order. An emit is an evaluation where conviction meets the threshold and an
unspent fresh confirmation exists; the cap of 3 emits per session sits downstream and is not
applied. Each emit is scored as in 8.61, in T3 distances against the +/-60 min local control, and
the statistic is the mean of `d_mfe - d_mae` per emit, called with-side below. A regime rewrites
the event stream before the ledger sees it (`off` never files the type, `flip` files it on the
opposite side, `flip_promoted` flips only its PROMOTED rows) or halves a weight. The first five
rows of the table were registered before the run; the last three were added after it was read.

| regime | emits (conviction met) | 15 min, all | 15 min, BREAK_ACCEPT-confirmed | 60 min, all | 60 min, BREAK_ACCEPT-confirmed |
|---|---|---|---|---|---|
| `shipped` | 496 (754) | -0.04 (z -0.8, 484) | -0.14 (z -1.9, 111) | -0.41 (z -5.1, 453) | -0.50 (z -3.4, 106) |
| `ba_off` | 300 (507) | +0.04 (z +0.7, 292) | none | -0.28 (z -2.7, 273) | none |
| `ba_flip` | 483 (740) | +0.08 (z +1.8, 471) | +0.12 (z +1.5, 83) | -0.03 (z -0.4, 435) | +0.47 (z +2.7, 76) |
| `la_off` | 46 (76) | -0.29 (z -2.7, 45) | -0.26 (z -2.3, 42) | -0.43 (z -1.7, 42) | -0.32 (z -1.2, 39) |
| `ba_flip_la_off` | 46 (65) | +0.19 (z +1.9, 45) | +0.19 (z +1.9, 41) | +0.47 (z +1.9, 43) | +0.40 (z +1.6, 39) |
| `ba_flip_promoted` | 514 (779) | +0.07 (z +1.6, 501) | +0.11 (z +1.5, 111) | -0.00 (z -0.0, 464) | +0.41 (z +2.9, 103) |
| `la_half` | 232 (343) | -0.04 (z -0.8, 231) | -0.20 (z -2.3, 75) | -0.51 (z -4.8, 220) | -0.41 (z -2.3, 70) |
| `ba_flip_la_half` | 200 (287) | +0.07 (z +1.1, 199) | +0.15 (z +1.6, 63) | -0.00 (z -0.0, 191) | +0.46 (z +2.4, 59) |

**Shipped emits fade at one hour and precede a quieter hour.** With-side is -0.41 on 453 emits, and
`d_mfe` is negative in all six product-and-side cells (ES LONG 184 -0.33/+0.20, ES SHORT 177
-0.09/-0.02, NQ SHORT 33 -0.17/+0.26, GC SHORT 23 -1.04/+0.47, NQ LONG 23 -0.41/+0.47, GC LONG 13
-0.24/+0.35). The fade is not confined to emits a break confirmed: emits LOADING_AGGRESSIVE
confirmed carry -0.24/+0.11 (332). The hour after an emit also carries less range than its
neighbourhood, -0.11 T3 (z -2.7, 38% beat), so the gate does not select for movement either. At
15 min the same emits are flat on both counts.

**Filing PROMOTED BREAK_ACCEPT rows for the other side removes the fade and adds no edge.** All
emits read -0.00 at 60 min and +0.07 at 15, and the range deficit is unchanged at -0.11 (z -2.7).
Emits LOADING_AGGRESSIVE confirmed move to -0.11/+0.00 (343) and emits BREAK_ACCEPT confirmed to
+0.21/-0.21 (103). It is not uniform by product: ES LONG still runs against its side (179,
-0.20/+0.05), GC SHORT precedes quiet (20, range -0.97 T3, z -3.6), and at 15 min NQ SHORT moves
(37, range +0.24, z +2.1) with the excursion on the adverse side (+0.03/+0.21). Flipping INVALIDATED
rows as well (`ba_flip`), or halving LOADING_AGGRESSIVE on top of that (`ba_flip_la_half`), lands
within 0.06 T3 and 0.7 z of it on both statistics at both horizons.

**Each product emits on a different detector.** Never filing LOADING_AGGRESSIVE leaves 46 emits:
under `la_off` 42 of the 45 scored at 15 min sit in GC and NQ cells, so ES keeps 3 or 4, and under
`ba_flip_la_off` 5 or 6, against 388 ES emits scored under `shipped`. Never filing BREAK_ACCEPT
leaves GC at most 5 of the 292 emits scored at 15 min, against 38, and still fades at one hour
(-0.28, z -2.7). The +0.47 of `ba_flip_la_off` is 43 emits, 39 of them BREAK_ACCEPT-confirmed: the
flipped break again, on a tenth of the emits and at z +1.9. Halving LOADING_AGGRESSIVE's weight
makes `shipped` worse (-0.51, z -4.8) and, on top of `ba_flip`, cuts the emits from 483 to 200 for
the same statistic.

*mechanism*: with-side is mirrored. At one instant the opposite side's MFE is this side's MAE, and
the local control scores both sides at every minute, so an emit filed on the other side scores the
exact negative of the same instant. The flip's BREAK_ACCEPT-confirmed +0.41 is therefore largely
`shipped`'s -0.50 read from the other side, not independent evidence. What the replay adds to 8.61
is what the ledger's arithmetic does with the moved rows: every product keeps emitting, all emits go
from -0.41 to -0.00, and emits no break confirmed move with them, as expected when conviction is a
decayed sum over one side and the confirming type is only its newest positive contribution.

*not measured and it matters*: whether the fade holds forward. The regime was chosen on the rows
whose fade suggested it, three of the eight regimes were added after the first five were read, and
08-25 to 09-12 is one stretch of tape; the test is this scorer with `--since` over rows resolved
after the change ships. The emit counts ignore the per-session cap, so what reaches a trader is not
measured. LOADING_AGGRESSIVE's weight once the flip is in is step 4 of
`tasks/episodes-followthrough-2026-09-12.md`.

## 8.63 No mechanical dimension's bias predicts direction at one or four hours, and a signal that fades the last hour loses to one that goes with it

*measured*, 2026-09-20, `tasks/signal-diagnosis-2026-09-20/component_accuracy.py` and
`decompose.py`; reports in `docs/signal-review/2026-09-20/`. Every directional bias a mechanical
dimension expressed in the 09-01 through 09-18 window, one per component per product per 30 minutes, against the
sign of the close-to-close move: liquidity 50.2% at 60 minutes (n=239), cumulative delta 51.9%
(n=79), options 46.2% (n=210), svi 44.0% (n=150). The fusion panel's dominant side is 46.6% (n=367)
and the emitted side 44.1% (n=136), 40.9% at 240 minutes. Aggregating the parts recovers nothing.

*measured*, same run, the 125 constructed signals. T1 before the stop by tercile of the signal's
alignment with the prior 60-minute move, in units of one hour's noise: against the move 29% (n=41,
z -2.63 against its own random-walk null), middle 39% (n=41), with the move 53% (n=43). NQ fired
against the move on 64% of its 59 signals and is the worst cohort on every measure; GC fired with
it on 64% of 42 and is the only product at its null. This agrees with 8.62, where what the bias
ledger emits fades at one hour.

*measured*, same run. After a stop, the tape reaches the level the same distance further against
the signal more often than it returns to T1: 70% against 54% within 240 minutes, 82% against 73%
within 1440 (n=74). So a stopped signal here was more often wrong than early. The median stop is
0.49 of one hour's noise (sigma of 1-minute changes over the prior 240 minutes, times root 60).

*mechanism*: the dimension states describe the present condition of the tape (pressure, resting
liquidity, positioning) and the pipeline reads each as a forecast of the next hour. Nothing measured
here supports that reading at 15 to 240 minutes.

*not measured and it matters*: whether any state predicts at horizons under 15 minutes, where
order-flow information usually lives; whether the alignment spread holds forward, since it is one
month of one regime and the signals cluster in runs; and the post-09-14 era, which sits at the null
rather than below it on 30 signals.

## 8.64 Index-futures volume leaves the expiring contract on the Monday of expiry week, four days before it expires, and a volume-clocked reading stalls on what is left

*measured*, 2026-09-21, daily sums of `public.minute_bars.volume` by UTC date. The September index
contracts expired on Friday 09-18 at 13:30Z. ESU6 traded 1.26M to 1.51M contracts a day on the four
days 09-08 through 09-11, then 713,835 on Monday 09-14, 256,465 on Tuesday, 159,515, 100,069, and 7,074 on expiry
day. NQU6 traded 470K to 543K, then 295,768, 90,745, 85,254, 30,671 and 2,783. So the expiring
contract kept about half its volume on the Monday of expiry week, 18% on the Tuesday and 7% on the
Thursday. The control is GCZ6 over the same days, which is not expiring: 116K to 178K the week
before and 123K to 227K in expiry week. The table holds no `ESZ6` or `NQZ6` bar, so where the volume
went is inferred and not measured.

*measured*, same day, `staging_specialist_findings` and `signal_attempts` since 09-14T16:35Z. SVI was
degraded with reason `stale_clock` on 78 of 102 ES panels and 81 of 102 NQ panels against 14 of 103
on GC, and ES and NQ together recorded 927 `MECH_WAIT` refusals, no `GATED` row, and no signal after
Monday evening. Figures from `docs/signal-review/2026-09-20/past-week.md`.

*mechanism*: SVI buckets are a fixed volume, so its clock runs at the speed of the tape. On a
contract that has lost four fifths of its volume a bucket takes five times as long to fill, the
stall check in `_svi_stale_class` trips, and a directive that needs SVI to name a continuation waits.
A reading on a volume clock therefore goes quiet on the old contract before a time-clocked reading
does, and it goes quiet without reporting a fault, because every component is working as built.

*not measured and it matters*: the day the December contract's volume passed September's, since no
December bar is stored; whether the 10 ES and NQ signals of Monday 09-14, whose stops were 0.02 to
0.26 of one hour's noise, were that tight because of the thinning book or for another reason; and
whether the quarterly pattern is the same in December, March, and June.

## 8.65 The minute bar's `bid_volume` is BUY-aggressor volume, which is the opposite of what that name means in most order-flow vocabulary

*measured*, 2026-09-21, against `public.delta_metrics`, which BookSmart's own delta tracker writes.
That tracker classifies each print off `trade.side == Side.BUY` as it arrives on the tape and stores
`buy_volume - sell_volume`, so it is an independent instrument and not a statistic derived from the
columns under test. Over 1,258 five-minute windows on five contracts, each window's `buy_volume` was
compared against `sum(bid_volume)` and against `sum(ask_volume)` from `public.minute_bars` over the
same five minutes. Reading `bid_volume` as buy: GCZ6 correlation +0.9844 over 278 windows, mean
absolute error 10.6 lots; ESU6 +0.9234 over 421 windows, 17.9 lots; ESZ6 +0.9996 over 94, 7.4; NQU6
+0.9829 over 364, 8.3; NQZ6 +0.9972 over 101, 4.2. Reading it as sell gives each correlation negated
and mean absolute errors of 56.1, 80.0, 144.2, 43.8 and 66.2 lots. Sign agreement on the four index
contracts runs 396/421, 88/94, 345/364 and 100/101. The ES and NQ figures are split across two
contracts because the September ones expired mid-window, and `minute_bars` is keyed
`(timestamp, instrument)` with no duplicate minutes in the sample, so nothing is double counted.

*mechanism*: the residual under the correct reading is structural rather than slack in the result.
The tracker's 5m figure is a rolling window emitted on every tick, so its edges don't fall on minute
boundaries, and about 12.9 contracts per window are classified as neither side. That unclassified
remainder is `volume - bid_volume - ask_volume` and it matches the `no_aggressor_volume` field the
Rithmic time bar carries beside the other two.

*convention*: the name is the whole trap. In most order-flow vocabulary "bid volume" means volume
that traded at the bid, which is the SELL aggressor. Here it means the opposite, so delta off a
stored bar is `bid_volume - ask_volume`. Anyone reasoning from the name alone gets the sign backwards
and gets it backwards silently, because a delta of the wrong sign is still a plausible number. Three
sites in the frontend already read it correctly, at `ChartController.ts:640-641`,
`vpProfile.ts:155-157` and `useStructureLive.ts:308`; the one site that read it by the name is D578.
The Python serializers pass both columns through verbatim, so the frontend field carries exactly what
the table holds.

*not measured and it matters*: whether the label is applied by Rithmic, by the C# bridge, or by the
ingest path, so whether a bridge or protobuf revision could silently swap it; and what the
unclassified volume consists of, since `no_aggressor_volume` reaches the store but nothing reads it.

## 8.66 Acceptance is time AND volume, one quantity with two components, and the practitioner never quantifies it

Source: the volume profile corpus of 1,271 daily and weekly plans, 2022-09 to 2026-09, measured
2026-09-22 by `D:\vpx-work\acceptance_doctrine.py` and `acceptance_doctrine2.py`. Recorded here
because it decides how our own acceptance rule should be shaped, and because the manuals will need
the same distinction. Full record: sections 16 and 17 of
`tasks/vp-specialist-upgrade-2026-09-21.md`, and concept register v2.

*convention*: the practitioner tests acceptance with time and volume together, as a single idea.
Of 8,843 sentences stating an acceptance test, 1,186 name time and only 178 name volume, which
reads at first as time beating volume seven to one. It is the wrong read. Nearly every volume
sentence is the phrase "time and volume", which appears as one idiom in 32 sentences across 29
posts and is how he defines established value outright: "note where we have established value,
meaning where we have spent the most time and volume" (2022-11-27). A break is accepted when both
have been spent at the new prices, and a rule that carries only one of them is testing half of it.

*convention*: the quantity is spent AT the new prices, not merely during the period in which price
closed there. That distinction is what our own `acceptance_min_volume` gets wrong: it sums every
contract printed in a minute that closed beyond the edge, so contracts printed back inside the value
area count toward acceptance of prices they never traded at.

*measured*: he states no threshold. 15 of 3,022 acceptance sentences carry a number at all, which is
0.5%, and reading all 15 shows the numbers are balance widths ("the prior 5 day balance area"), the
initial balance definition ("the first 60 minutes of RTH"), or narration of what happened. So four
years of daily plans supply no prior for how many closes or how many contracts make acceptance. That
is a real result and not a gap in the reading: the judgement is made against the particular
structure, and the threshold is not the kind of thing he carries.

*convention*: the call is made fast. The two narration sentences among those 15 put it within
roughly 5 to 10 minutes of the break: "after spending less than 5 minutes trading below the 5253
level, with the H-period forming an outside bar, the afternoon session completely retraced the
morning weakness" (2024-06-03), and "sellers failed to establish acceptance below
5550, as buyers reclaimed the level 10 minutes after the break" (2025-03-31). Two sentences are a
scale and not a measurement, so this is the weakest claim here. It matters because our own
`ACCEPTANCE_DEADLINE_S` is 1,800 s, which is an order of magnitude longer than that window.

*not measured and it matters*: whether any of this transfers to gold. Every sentence above is ES.
Gold has no single regular session, doing 42.3% of its volume in the New York cash hours against
ES's 80.6%, so "the first 60 minutes of RTH" and the pace that 5 to 10 minutes implies are both
anchored to a session structure GC does not share.

## 8.67 The one-hour fade that killed the break-and-accept vote is not an artifact of where its window ended

*measured*, 2026-09-22, `PYTHONPATH=src python scripts/score_ledger_output.py --since 2026-08-25
--horizons 15,60`, from `0af69252` on the unchanged tree. Same instrument, same start date, and the
same regime definitions as 8.62, run ten days later so the window ends 09-22 rather than 09-12. It
was run as the before-side of a parity check for D581 and not as a study, which is why only the two
regimes the ruling turns on are recorded here.

| regime | window | emits (conviction met) | 60 min, with-side, all emits |
|---|---|---|---|
| `shipped` | 08-25 to 09-12 (8.62) | 496 (754) | -0.41 (z -5.1, 453) |
| `shipped` | 08-25 to 09-22 | 560 (848) | -0.42 (z -5.8, 506) |
| `ba_off` | 08-25 to 09-12 (8.62) | 300 (507) | -0.28 (z -2.7, 273) |
| `ba_off` | 08-25 to 09-22 | 324 (544) | -0.30 (z -3.0, 288) |

**Ten more days of tape moved both statistics by 0.02 T3 and moved neither sign.** The gap between
the two regimes is what the ruling turns on, and it is 0.13 T3 on the old window against 0.12 on the
new one. Both z scores grew with the sample, which is what a stable effect does as n rises. So the
decision to stop BREAK_ACCEPT voting does not rest on where 8.62's window happened to stop.

*mechanism*, and ⚠️ **it holds only inside this section's regimes, which all run the fade OFF; see
the correction two paragraphs down before carrying it anywhere else**: `ba_off` evaluates the same
4,971 anchors as `shipped` by construction, and `ba_flip`
evaluates 4,969. `score_ledger_output.py:128` reads `side = event.side if seen is None else
ledger.filing_side(seen)`, so a dropped event still evaluates the side it would have filed on, which
is what keeps the anchor cadence identical under `ba_off`. A flipped event is not dropped, so it
evaluates the other side instead, and a cycle whose two events collapse onto one side after the flip
produces one anchor where the shipped stream produced two. The docstring at `:112` states the first
half of this as the intended behaviour.

⚠️ *measured*, **2026-09-22, correcting the scope of the paragraph above.** Raised as C6 by the close
council on D581 and re-measured here rather than taken on its report. The sentence "a dropped event
still evaluates the side it would have filed on" is an identity between `ba_off` and the config that
ships, and it is true for every regime this section scores, because all of them force
`fade_promoted_break_accept=False`. It is **false for production**, which runs the fade ON. With the
fade on, a PROMOTED BREAK_ACCEPT is not dropped, so `filing_side` runs and returns the **opposite**
case, while a dropped event evaluates its own side. So `ba_off` is not a model of the post-D581
routing, however closely its emit counts match.

Replaying both over the same 5,034 episodes since 08-25, `ba_off` against a regime built with the
fade on and filing off: both produce 5,022 anchors, `conviction_met` differs **544 against 519**,
and **875 anchor keys are present in one and absent in the other, each way**. The emit set is
**identical**, 324 either way, side included. 🔑 **The one field that agrees is the one the decision
was read off, and that is what got the generalisation believed.** The 875 disagreeing keys are all
non-emitting by construction: a silenced BREAK_ACCEPT files nothing, so the faded-side anchor it
creates carries no new conviction, and `ba_off`'s own-side anchor carries none either. Two ways of
producing nothing, on different sides. The safe reading is the narrow one: `ba_off` reproduces the
shipped stream's anchor CADENCE under a fade-off definition, and nothing here licenses reading it as
what production will do. The council measured 873 keys and the same 544 against 519 over 5,023
episodes ten minutes earlier; the difference is 11 episodes of live tape, which is this section's
own +36-per-4h49m cadence.

*measured*, 2026-09-22, and it upgrades the paragraph above from a reading of `:128` to an
observation: the same command was re-run 4 h 49 m later from the merged tree, as the after-side of
D581's parity check. The scorer read **4983 episodes before and 5019 after**, and **all eight arms
gained exactly 36 anchors** (`shipped` 4971 to 5007, `ba_flip` 4969 to 5005). So the anchor cadence
is identical across regimes in the increment as well as in the level, which is what the mechanism
predicts and what makes a before-and-after over a growing window readable at all. `shipped` and
`ba_off` held **every** scored figure to the digit across those five hours, conviction met, emits and
the whole 60-minute row. 🔑 **The only arms that moved an emit count are the three `ba_flip*` ones**,
so the fade is what kept the new rows below threshold on the shipped definition. Read that last
clause as one afternoon and 36 episodes, not as a finding.

*mechanism*, and this one is arithmetic on rounded figures rather than a second measurement: the 53
additional scored emits run at about -0.51 T3, from `(506 * -0.42 - 453 * -0.41) / 53`, which the
rounding in those four figures bounds to [-0.60, -0.41]. The days after the regimes were chosen
therefore carry the fade at least as hard as the days that chose them. Two things stop this being
the forward test 8.62 asks for, and both matter. The window still CONTAINS the original, so this is
a stability check on the end date rather than an out-of-sample run. And the 53 are not all new tape:
both runs leave emits unscored at 60 min, 43 in 8.62 and 54 here, so an unknown part of the
difference is old emits that became scorable rather than emits from the new days.

*not measured and it matters*: the clean forward test 8.62 named is still not run, and nothing above
substitutes for it. The scorer takes `--since` and has no `--until` (`scripts/score_ledger_output.py:196`),
so a window starting after 09-12 cannot be asked for without adding the flag, which is why the
decomposition here is arithmetic over two runs instead of a third run. The test that settles it is
this scorer over rows resolved after D581 ships, against a tree where BREAK_ACCEPT no longer files.

## 8.68 The faded break-and-accept is the only confirmation in the ledger that beats its control, and most of what it contributes is carried on OTHER episodes

*measured*, 2026-09-22, over 5,051 episodes resolved since 2026-08-25, giving 5,039 anchors. The
three candidate configurations were driven through `replay_regime` as real `LedgerConfig` objects
rather than selected by a regime name, which is the correction 8.67 records: the scorer's `shipped`
regime forces the D565 fade off and is not a state any image runs. At the gate, with the 60-minute
with-side statistic against the same plus or minus 60-minute local control:

| configuration | gate emits | GC / ES / NQ | with-side, all emits |
|---|---|---|---|
| fade ON, BREAK_ACCEPT files (what runs today) | 595 | 49 / 459 / 87 | -0.01 T3 (z -0.1) on 530 |
| fade ON, BREAK_ACCEPT files nothing | 324 | 3 / 311 / 10 | -0.30 T3 (z -3.0) on 288 |
| fade ON, only PROMOTED silenced | 275 | - | -0.28 T3 (z -2.6) on 243 |

*measured*, and it is the part worth carrying. A gate emit at the same instant on the same side
scores identically in both arms, so the difference between those two rows decomposes exactly.
**The 294 emits common to both score -0.32 T3 (z -3.0). The 301 that only the filing arm produces
score +0.30 (z +3.2) on 270. The 30 that appear only when BREAK_ACCEPT stops filing score -0.12
(z -0.4) on 28, and every one of them is LOADING_AGGRESSIVE.** So the ledger's aggregate is flat
today because one group is carrying it, and that group is the one a removal takes out.

*measured*: **the carried group is mostly not BREAK_ACCEPT's own rows.** Of those 301, 132 are
BREAK_ACCEPT-confirmed at +0.41 T3 (z +3.4) and **127 are LOADING_AGGRESSIVE** at +0.20 (z +1.5),
and the remaining rows are FLOW_ABSORPTION or STOP_RUN_RECLAIM. The direction is the same on all three products,
GC +0.29 (z +1.0, n=44), ES +0.38 (z +3.1, n=153) and NQ +0.14 (z +1.0, n=73), so only ES reaches
significance on its own while none of the three points the other way.

*mechanism*: a faded PROMOTED break files 0.1 of conviction on the side opposite the break. That is
large against thresholds of 0.32 to 0.40, so it is often the increment that lifts a
LOADING_AGGRESSIVE or FLOW_ABSORPTION confirmation over the line. Read the episode as a conviction
multiplier on other evidence rather than as a signal generator: its own 132 rows are the best group
in the measurement, and the 127 it lifts are better than the 294 that never needed it.

*not measured and it matters*: all of the above is the gate, and the three-per-session cap sits
downstream, so none of it states what a trader receives. It is one instrument over one four-week
window. And it sits awkwardly beside the standing result that the signal side has no edge, which is
measured on delivered direction rather than on excursion against a local control; the two are not
the same claim and no run has yet put them in the same frame.

## 8.69 No dimension state precedes movement on its own side beyond the local control, and the flow states lean slightly against the side they name

**Manual:** both. **Evidence:** *measured* for the tables, *not measured and it matters* for the
side lean. **Source:** `scripts/score_dimension_states.py` run from `main` at `cff3d527` with its
defaults; output and reading in `tasks/dimension-edge-results.md`; D595. **Date:** 2026-09-23.

*measured*, over every non-degraded specialist finding since 2026-09-01, 4,062 of 6,450, scored at
15 minutes (3,888 rows) and 60 minutes (3,613). Each finding's forward range, favourable excursion
and adverse excursion, in T3 units, is set against every tape minute within plus or minus 60 minutes
on the same contract. No directional state reaches an action bin at 60 minutes in the pooled table
or in any product. At 15 minutes one per-product cell does: options CONTINUATION on GC, 44 rows, range 0.09
T3 above its control at z +2.0, and it is gone at 60 minutes.

*measured*, same run. The side columns are small beside the range they sit in, which is about 0.9
T3 at 15 minutes and 1.8 at 60. At 60 minutes, pooled, favourable minus adverse excursion against
the control is liquidity BREAKOUT +0.02, options BALANCE -0.01, options CONTINUATION -0.05, svi
DRIFT_SHORT -0.15, cumulative delta UNREWARDED -0.18 and svi DRIFT_LONG -0.22. The three flow
states lean against the side they name, at both horizons.

*measured*: one state sits outside flat, and it has no side. Large trades NEUTRAL shows more range
than its control, +0.13 T3 (z +4.3, n=124) at 15 minutes and +0.09 (z +3.1, n=110) at 60, on ES and
NQ separately and not on GC. Its control is low, 0.55 T3 at 15 minutes against about 0.86 across
the table, so it marks a quiet stretch that then gets busier. It cannot vote a side.

*mechanism*: findings arrive every few minutes, so neighbouring rows share most of a forward window
and every z here overstates independence. That weakens the large trades result. It cannot move a
flat cell out of flat.

⚠️ **The paragraph above has the cadence wrong, corrected 2026-09-23 the same day.** *measured*:
findings are hourly per instrument and specialist, with a median gap of 60.0 minutes over 6,438
gaps and 504 gaps under 50 minutes (premise 1 of `tasks/edge-screen-round-two-2026-09-23.md`).
*mechanism*: so rows of one cell on one contract share no 15 minute window, and at 60 minutes
adjacent rows abut rather than overlap. The dependence left is ES and NQ at the same hour moving
together, which inflates only the pooled z. The large trades result per product, z +3.3 on ES and
on NQ at 15 minutes, stands and is stronger than the paragraph said.

This is a third instrument returning the answer of 8.61 and 8.63. Those measured episodes against
the hour's movement and dimension biases against the close-to-close sign; this one measures every
state against a local control, and none of the three finds a state that leads price on its own side.

*not measured and it matters*: whether the against-side lean is real. The screen tests range and not
side, so the leans carry no z, and the largest is about an eighth of the hour's range. Volume
profile could not be screened at all, since every one of its 1,075 findings in the window is
degraded while its developing value area is unimplemented. And it is one three-week window in one
regime.

⚠️ **The lean was tested as a trade later the same day, in 8.70, and it does not survive a
holdout.**

## 8.70 A bracket trade on any specialist state earns nothing out of sample, and what paid on the discovery dates was going with the last hour, whatever the state

**Manual:** both. **Evidence:** *measured* for the tables, *mechanism* for the cost figure.
**Source:** `scripts/score_state_expectancy.py` run from `main` at `4816b501`; output and reading in
`tasks/state-expectancy-results.md`; D597. **Date:** 2026-09-23.

*measured*, over every non-degraded specialist finding since 2026-09-01, up to 2026-09-23, 3,327 of
6,486, each taken as a bracket trade: a stop of one third or two thirds of a T3, a target of half to
three times the stop, and a one or four hour limit, scored in units of the stop after a two-tick
round trip. Directional states were traded with and against the side they name. Neutral states, and
every panel time regardless of state, were traded with and against the last hour's move. Alternate
session dates chose the best geometry and the other dates tested it, so the two halves below are
interleaved days across the same three weeks rather than the two halves of the month. Fifteen
states and rules passed the first half and none passed the second, where about one would pass by
chance.

*measured*, same run. Going with the last hour, at a stop of two thirds of a T3 and a target of
twice that, earned +0.15 R a trade over 393 panel times in the first half and -0.04 R over 398 in
the second. Fourteen of the fifteen first-half passes were that same momentum trade on a subset of
the panel times, and none beat the plain version by more than noise in the second half. The two S&P
states that beat the S&P's plain momentum most in the first half, balanced cumulative delta and
balanced options, were the two worst in the second, at -0.25 and -0.27 R.

*measured*: the lean against the side that 8.69 observed on the flow states does not make a trade.
Fading an svi long drift at a two-thirds-T3 stop and a 3 R target earned +0.48 R over 46 trades in
the first half and -0.07 R over 40 in the second. Fading an svi short drift or an unrewarded
cumulative delta did not pass the first half. Trading with the side a directional state names did
not pass anywhere.

*mechanism*, and measured on the same rows: a two-tick round trip is a different share of the stop
on each product, because the stop is set in T3 units and T3 is a different number of ticks. At two
thirds of a T3 it is 0.10 R on the S&P, 0.03 on gold and 0.01 on the Nasdaq, and 0.20 R on the S&P
at one third. An S&P edge has to clear three times gold's cost before it shows.

This is the fourth instrument to find no state that leads price, after 8.61, 8.63 and 8.69, and the
first to score what a trade on it would earn.

*not measured and it matters*: an edge smaller than about a quarter of R. With eight sessions a
half, that is roughly the smallest the first half could see, so this says no state carries an edge
that large in this window, not that none carries a smaller one. It is also three weeks in one
regime, with volume profile absent again because all its findings were degraded. The fifteen first
half passes are fixed as candidates and are scored on later sessions only.

## 8.71 A failed auction at a session reference happens two to four times a session, two in three come back inside within three minutes, and almost none has an absorbing wall behind it

**Manual:** trader. **Evidence:** *measured*, except where marked. **Source:**
`scripts/failed_auction_census.py` run from `main` at `7274d856`; tables in
`tasks/book1-census-results.md`, events in `tasks/book1-census-events.csv`, reading in
`tasks/book1-screen-2026-09-24.md` section 8. **Date:** 2026-09-25.

*measured*, on the one-minute bars of 2026-06-01 to 2026-09-24 for the S&P and the Nasdaq (83
sessions), and on gold's since 2026-04-01 (126). A failed auction here is a bar whose high or low
trades past a session reference by a small margin (1.6 ticks on the S&P, 5 on gold, 12.5 on the
Nasdaq), followed by a close back inside within three bars. The references are the prior cash
session's high and low, the overnight high and low (from the cash open on), the prior full day's,
and the prior week's. Counting only the first at each reference and side in a session, there are 2.5
a session on the S&P and the Nasdaq and 4.1 on gold. The prior week's high and low fail least, each
about one S&P session in ten.

*measured*: of the probes that come back inside within thirty minutes, about two in three do it
within three bars on all three products, four in five within five on the S&P, and nine in ten
within ten. About one probe in six or seven doesn't come back within thirty
minutes.

*measured*: most failed auctions are shallow. Only about one in six of the S&P's went past the
reference by the distance that marks a sweep as an impact move (18 ticks).

*measured*, since 2026-08-25 only: an absorption on the defending side, near the reference and
within five minutes of the reclaim, came with 4.5% of the S&P's failed auctions and 2% of the
Nasdaq's and gold's. The failed auction and the absorbing wall are mostly separate events, which
fits 2.33's finding that absorption at a level is rare.

*measured*, same window: a signal on the fade side had already been sent within the hour for 8% of
the S&P's events.

*observed*: against nine dated examples from a practising trader's posts, this definition finds
five. On three of the other four days our tape lacks the reference, and on the fourth the price came
back inside on the seventh bar.

*observed, not tested*: the signed move toward the fade side one hour after the close back inside,
in T3 units, was positive on the S&P in every week from mid-June to mid-August, and negative in six
of the seven weeks since. The split was chosen after reading the weekly table, so it is a candidate
and not a finding; a random sequence runs too.

*not measured and it matters*: whether fading a failed auction pays after costs. This census counted
and located the events; it scored no trade.

## 8.72 Four setups built from minute bars earn nothing measurable after costs, and the flow give-back has usually happened before a trader could enter it

**Manual:** trader. **Evidence:** *measured*, except where marked. **Source:**
`scripts/first_screen.py --half discovery` run from `main` at `08307cb3`; tables in
`tasks/first-screen-results.md` and `tasks/first-screen-cells-discovery.csv`, committed at
`9bc7fa1e`; every rule was fixed before any trade was scored, in `tasks/first-screen-2026-09-25.md`.
**Date:** 2026-09-27.

*measured*, on the one-minute bars of gold's 64 discovery sessions (2026-05-01 to 2026-08-10) and 28
each on the S&P and the Nasdaq (2026-07-20 to late August). Four setups from the combination
catalog, each traded on both sides:

- **F1**: fade a move of three hourly standard deviations whose second half was bought less than
  its first, after a quiet hour, on a 15-minute candle where sellers are in control.
- **F4**: fade a one-sided flow episode (the 15-minute delta beyond its half-hour slot's 90th
  percentile, with price going the same way) at the first 5-minute lower high 15 to 55 minutes after
  the episode ends, for a give-back of a third of its move.
- **A4**: buy a 15-minute buyer candle whose delta ran against it, with its low within a quarter of
  a T3 of a session reference (the session VWAP, the prior session's high or low, the overnight high
  or low, or the initial balance's), for 2 R.
- **A5**: in a one-hour trend, buy the first 5-minute candle with buying delta after a 5 to 30-minute
  pullback on selling delta whose low held near such a reference, for 2 R.

The stop sits beyond the setup's extreme and never closer than two thirds of a T3, a trade has four
hours, and it pays a two-tick round trip. Each trade's control is 20 random entries on its side and
at its distances, drawn from its half-hour slot in other sessions.

*measured*: no cell passed, which is P15's answer C, so the holdout sessions stay unspent for a
later round: 31 on gold starting 2026-08-11, 13 on the S&P starting 08-28 and 14 on the Nasdaq
starting 08-27.
Of 120 cells (each setup and product whole, and split by four clock buckets and five weekdays), 25
had the 30 trades on 5 sessions needed to be tested, and none cleared the bar of the 132-test family;
about 0.013 would have by chance. The whole-sample cells, where `t0` tests net R against zero and
`tc` tests it against the control, both with standard errors clustered by session date:

| Setup | Product | Trades | Sessions | Net R a trade | `t0` | `tc` | Bar |
|---|---|---|---|---|---|---|---|
| F1 | gold | 3 | 3 | +1.20 | 1.08 | 1.06 | too few |
| F4 | gold | 263 | 63 | -0.06 | -1.13 | -0.51 | 3.54 |
| A4 | gold | 106 | 53 | +0.08 | 0.61 | 0.53 | 3.58 |
| A5 | gold | 51 | 34 | +0.24 | 1.02 | 1.64 | 3.71 |
| F1 | S&P | 4 | 3 | +0.76 | 1.11 | 0.89 | too few |
| F4 | S&P | 103 | 28 | -0.18 | -1.90 | -1.12 | 3.80 |
| A4 | S&P | 46 | 26 | -0.46 | -2.83 | -2.56 | 3.83 |
| A5 | S&P | 36 | 21 | -0.09 | -0.46 | 0.48 | 3.97 |
| F1 | Nasdaq | 1 | 1 | -0.26 | 0.00 | 0.00 | too few |
| F4 | Nasdaq | 117 | 28 | -0.07 | -1.06 | -0.68 | 3.80 |
| A4 | Nasdaq | 37 | 18 | -0.20 | -1.04 | -0.54 | 4.09 |
| A5 | Nasdaq | 49 | 20 | -0.36 | -2.11 | -1.76 | 4.00 |

*measured*, same run: F1's four conditions together fired 8 times in 120 sessions, too rarely to
test at all.

*measured*, same run: nine permutation tests asked whether net R depends on the half-hour slot of the
entry, shuffling outcomes within each session date. The smallest p was 0.106 (A4 on gold), against
a pass at 0.00038. The winning and losing sessions ran in what looks like a random order: every
Wald-Wolfowitz z lies between -1.35 and 1.27. The longest losing run was 14 sessions of A4 on the
S&P, which won on 5 of its 26.

*measured*, same run: on two F4 firings in three (533 of 800 on gold, 209 of 318 on the S&P, 257 of
376 on the Nasdaq), the price had already given back a third of the episode's move when the lower
high allowed an entry, so there was no trade. The F4 trades that remained won 59% to 64% of the time
and still lost 0.06 to 0.18 R a trade after costs.

*measured*, same run: the round trip cost about 0.09 R a trade on the S&P, 0.03 on gold and 0.01 on
the Nasdaq, close to what 8.70 found at a stop of two thirds of a T3.

The best numbers were A5 on gold, +0.24 R over 51 trades with `t0` 1.02 against a bar of 3.71, and
A4 on gold overnight, +0.19 R over 60. The worst was A4 on the S&P, -0.46 R over 46 trades with
`t0` -2.83, short of the -3.83 at which even the reversed trade would be recorded as a candidate.

This is the fifth instrument to find no edge, after 8.61, 8.63, 8.69 and 8.70, and the first on
setups defined from bars alone and scored against a random entry at the same time of day.

*not measured and it matters*: a smaller edge. The smallest true edge that would clear the `t0` bar
half the time is the bar times the standard error, and the standard error is the mean over `t0` in
the table: about 0.2 R for F4 on gold and the Nasdaq, 0.36 R for F4 on the S&P, and 0.5 to 0.9 R for
A4 and A5. So these setups carry no edge that large in this window, which is not the same as none.
It is also one summer: gold from May, the index products from late July.

## 8.73 Retuning the four minute-bar setups on a walk-forward schedule finds no out-of-sample edge on gold, and the retuned parameters did no better than the fixed ones

**Manual:** trader. **Evidence:** *measured*, except where marked. **Source:**
`scripts/walk_forward_tuner.py` run once from `main` at `1dc03056`; tables in
`tasks/walk-forward-tuner-results.md` and `tasks/walk-forward-tuner-trades.csv`, committed at
`acdcf82a`; every rule was fixed before any trade was scored, in
`tasks/walk-forward-tuner-2026-09-26.md`. **Date:** 2026-09-27.

*measured*, on gold's 64 discovery sessions of 8.72 (2026-05-01 to 2026-08-10), the same bars
(fingerprint unchanged). Each of the four setups of 8.72 got a 3 x 3 grid of two parameters
centred on its fixed values. The tuner chose a point on the first 20 sessions, traded the next 5
at that point, then refitted on everything before and moved on: 9 folds, 44 sessions traded out
of sample (2026-06-01 to 2026-08-10). Two comparisons per setup, in one family of 48 tests with a
bar near 3.3: the retuned trades against their random-entry control (8.72's cells, its slot
permutation test, and its runs), and the retuned trades against the fixed parameters' trades on the
same 44 sessions. The gold holdout of 8.72 was not touched.

*measured*: nothing passed. That's the plan's reading C for all four setups. 15 of the 48 tests had
enough trades to run, and about 0.016 would have passed by chance.

| Setup | Trades | Sessions | Won | Net R a trade | Control | `t0` | `tc` | Bar | Slot `p` |
|---|---|---|---|---|---|---|---|---|---|
| F1 | 2 | 2 | 100% | +2.305 | -0.105 | | | too few | not run |
| F4 | 131 | 42 | 56% | -0.188 | -0.031 | -2.97 | -2.44 | 3.29 | 0.996 |
| A4 | 81 | 34 | 37% | -0.029 | -0.035 | -0.22 | 0.04 | 3.34 | 0.543 |
| A5 | 60 | 35 | 38% | +0.231 | -0.023 | 1.04 | 1.08 | 3.33 | 0.233 |

*measured*, same run: the retuned parameters against the fixed ones, as the difference in net R a
trade with its `t` clustered by session date:

| Setup | Retuned | Fixed | Difference | `t` | Bar |
|---|---|---|---|---|---|
| F1 | +2.305 (2) | +2.305 (2) | 0.000 | | too few |
| F4 | -0.188 (131) | -0.123 (169) | -0.065 | -2.10 | 3.28 |
| A4 | -0.029 (81) | +0.082 (70) | -0.111 | -0.80 | 3.32 |
| A5 | +0.231 (60) | +0.200 (43) | +0.031 | 0.14 | 3.33 |

Retuning made F4 and A4 worse on these sessions and A5 no better. A5's fixed parameters earned
+0.20 R on these 44 sessions, close to the +0.24 R they earned over all 64 in 8.72, and still far
under the bar.

*measured*, same run, the timing component: of the 36 bucket and weekday cells, 6 had enough trades
to test and none passed. The best was A5 overnight, +0.52 R over 36 trades on 23 sessions with `t0`
1.63 and `tc` 2.22 against a bar of 3.49; A5 in the cash open, midday, and on Mondays lost. F4 lost
in every bucket and on every weekday, worst on Fridays (-0.53 R over 12 trades) and Wednesdays
(-0.31 R over 36, won 39%). The three slot permutation tests found no dependence on the half-hour
slot. The winning and losing sessions ran in what looks like a random order: z 0.24 for F4, -0.17
for A4 and 1.35 for A5; the longest losing runs were 5, 6, and 3 sessions.

*measured*, same run, stability: every setup's choice counts as stable under the plan's rule
(moved at no more than half of the 8 refits). F1 never moved, because no grid point ever had the 10
training trades needed to be scored, so it traded its fixed values throughout. F4 moved twice and
settled on a higher episode threshold (95th percentile). A4 moved 4 times, the most allowed, and
never chose its fixed point. A5 moved 3 times and mostly chose a wider reach to the reference (half
a T3) and a 3 R target.

This is the sixth instrument to find no edge, after 8.61, 8.63, 8.69, 8.70 and 8.72, and the first
to let the parameters move with the data.

*not measured and it matters*: a smaller edge. Under the strategy library's standard-error model
of 1.41 R over the square root of the trade count, the true edge that would clear the bar half the
time is 0.41 R for F4, 0.52 R for A4 and 0.61 R for A5, at their out-of-sample trade counts. The
standard errors this run measured give 0.21 R for F4 and 0.74 R for A5 (A4's `t0` is too near zero
to give one). F1 fired too rarely to test at any size. So retuning found no edge that large on 44
sessions of one summer, which is not the same as none.

## 8.74 Overnight S&P tape often trades less than one SVI bucket in 30 minutes, so its SVI reads stale on quiet tape where the Nasdaq's and gold's almost never do

**Manual:** trader. **Evidence:** *measured*, except where marked. **Source:**
`tasks/signal-diagnosis-2026-09-20/svi_stale_causes.sql`, run 2026-09-27 over every mech panel since
2026-09-20T21:00Z, up to the 2026-09-25 close; the finding is under Step 7 of
`tasks/divergence-gate-2026-09-22.md`. **Date:** 2026-09-27.

*mechanism*: the SVI clock marks itself stale when its latest volume bucket took more than 1,800 s
to fill, or closed more than 1,800 s ago, on exchange time. The bucket is 4,000 lots on ES, 1,500
on NQ and 400 on GC.

*measured*, the median fill time of the latest bucket at a panel outside the cash session
(08:30 to 15:15 Chicago, weekdays): 1,277 s on ES, 861 s on NQ, 350 s on GC. ES's median sits
within about 9 minutes of the gate, so its tail crosses it.

*measured*, stale panels by cause over the five sessions:

| Product | Panels | Feed late | Process freeze | Quiet tape |
|---|---|---|---|---|
| ES | 123 | 10 | 2 | 30 |
| NQ | 123 | 10 | 2 | 2 |
| GC | 126 | 10 | 2 | 0 |

The late-feed and freeze panels are the same events on every product. Quiet tape is ES's alone:
24 panels with less than one 4,000-lot bucket traded in the 30 minutes before, 5 whose last bucket
took over 30 minutes, and 1 at the Sunday open before the first bucket. So about one ES panel in
four has no SVI reading because the overnight S&P doesn't trade 4,000 lots in half an hour, not
because anything failed.

*not measured and it matters*: whether a smaller ES bucket would give an SVI reading worth having
on that tape, or only a noisier one. Five sessions of one week in late September.

## 8.75 A 30-minute candle's own delta opposes its body about a third of the time, and the stored depth for studying candle states is 130 days on gold and about 72 on the index futures

**Manual:** trader. **Evidence:** as marked. **Source:** `tasks/candlestick-specialist-plan.md`
(N29) and `tasks/candle-replay-results.md`; the decision is D617. **Date:** 2026-09-28.

*measured*, 2026-09-21, on `public.minute_bars`, volume-resolved front contract per root, trading
days holding at least 900 one-minute bars, 30m candles holding at least 15 bars. Delta is
`bid_volume - ask_volume`, because `bid_volume` is the buy aggressor here (8.65). Candles: ES 3,305,
GC 5,905, NQ 3,218. Share of candles whose delta sign opposes the body: ES 0.3093, GC 0.3497,
NQ 0.2652. `abs(delta) / volume` at p25, p50 and p75: ES 0.0172, 0.0360, 0.0704; GC 0.0243, 0.0515,
0.0915; NQ 0.0156, 0.0347, 0.0657. Body as a share of the full range at p25, p50 and p75: ES 0.222,
0.450, 0.667; GC 0.236, 0.447, 0.658; NQ 0.235, 0.459, 0.669. On one-minute bars since 2026-08-03
the delta sign agrees with the bar's direction at ES 0.7424 (n 39,858), GC 0.7151 (n 44,565) and
NQ 0.7429 (n 45,411).

*measured*, same day: usable depth. Front-month trading days per root, all, then with at least 900
bars, then with at least 1,200: ES 157, 73, 67; GC 143, 130, 122; NQ 155, 71, 66. So a study of
these states has about 130 days of gold and about 72 of each index future. A bar count by calendar
day suggests 185 and 183, which overstates it.

*measured*, same day: a live bar keyed at minute T is written at about T plus 120 s (p50 120.1 s on
all three products over five days, p99 120.3 s to 121.2 s), so a candle that ends at E is complete
in the table at about E plus 61 s. The candle reader waits 150 s.

*mechanism*: a candle's shape says who held the close and nothing about who traded. The share of
candles whose own delta disagrees with the body is large enough, a quarter to a third, that the
body's direction is a poor stand-in for the flow's. That is the reason the candle state and the
flow state are always read as a pair and never the candle alone.

*measured*, 2026-09-28, by `scripts/candle_replay.py` over every emitted post-sprint signal since
2026-09-01. Right means `TARGET_HIT` with `target_index` at least 1, and each share
is of the resolved signals. Hard gate H12 would have denied 8 of 38 ES signals, right on 25% of
the denied (2 of 8) against 33% of the kept (10 of 30); 7 of 56 on GC, 14% (1 of 7) against 25%
(12 of 48); 17 of 82 on NQ, 24% (4 of 17) against 25% (16 of 65); and 32 of 176 pooled, 22% (7 of
32) against 27% (38 of 143). Against the lean of the last closed 30m candle at the panel each
signal used: on ES, 15 signals went with it and were right on 27% (4 of 15), 12 went against it at
25% (3 of 12), and 11 had no lean; on GC, 25 with at 24% (6 of 25), 9 against at 11% (1 of 9), 22
with none; on NQ, 38 with at 21% (8 of 38), 21 against at 33% (7 of 21), 23 with none; pooled, 78
with at 23% (18 of 78), 42 against at 26% (11 of 42), 56 with none at 29% (16 of 55). A group of
a dozen signals carries a standard error of about 14 points, so no gap here is a result: the
widest, the 13 points that separate GC's signals with the lean from those against it, has 9
signals on one side. The replay shows what the two rules would
have done to the signals that existed, not that either one separates winners from losers.

## 8.76 Out of sample, a break that passes the acceptance test continues no more often than one that fails it, and at the session's own value edge it continues less often

**Manual:** trader. **Evidence:** as marked. **Source:** `tasks/vp-acceptance-replay/holdout.md` on
branch `vp-upgrade` at `2facc1f0`; the decision is D633. **Date:** 2026-10-05.

What was tested. A run starts at the first one-minute close beyond a reference edge. It is accepted
when it holds a set number of closes in a row beyond the edge with a set volume traded beyond it
(8.66). It is rejected when a close comes back inside, or the other edge is taken, before that.
Each event is then followed for 60 minutes, and the question is which came first: travel of the
product's distance in the direction of the break, or the same distance against it. The distance is
6.1 points on gold, 5.375 on the S&P, and 20 on the Nasdaq. An accepted run is followed from the
close that accepted it, and a rejected run from the close that ended it. The number of closes and
the volume were chosen per product on earlier days (2026-09-02 to 2026-09-17 on gold, 2026-09-02 to
2026-09-11 on the index futures) and weren't changed afterwards. The base rate is what each
accepted event's direction was worth at its own hour of the day, over every judged minute of the
held-out days.

*measured*, 2026-10-05, on the held-out trading days, 2026-09-18 and later, on tape that ends at
2026-10-04T21:00Z, 12 sessions per product. Each figure is the events that continued over the
events whose race was decided.

| Reference | Product | Accepted | Rejected | Base rate |
| --- | --- | --- | --- | --- |
| The session's own value area | Gold | 63 of 108, 0.583 | 132 of 214, 0.617 | 0.513 |
| The session's own value area | S&P | 42 of 85, 0.494 | 135 of 220, 0.614 | 0.512 |
| The session's own value area | Nasdaq | 42 of 76, 0.553 | 162 of 259, 0.625 | 0.507 |
| The prior day's value area | Gold | 24 of 49, 0.490 | 56 of 110, 0.509 | 0.511 |
| The prior day's value area | S&P | 41 of 71, 0.577 | 16 of 28, 0.571 | 0.507 |
| The prior day's value area | Nasdaq | 20 of 35, 0.571 | 35 of 63, 0.556 | 0.517 |
| The prior day's high and low | Gold | 32 of 65, 0.492 | 14 of 27, 0.519 | 0.508 |
| The prior day's high and low | S&P | 32 of 51, 0.627 | 13 of 21, 0.619 | 0.461 |
| The prior day's high and low | Nasdaq | 16 of 33, 0.485 | 5 of 7, 0.714 | 0.486 |

No reference passes on all three products. At the session's own value area the accepted breaks
continued less often than the rejected ones on every product. Where an accepted break did beat a
rejected one, the gap is 0.006, 0.008, and 0.016, on 28, 21, and 35 events on the smaller side,
which is far inside what chance gives at that size. On four of the nine rows (both prior-day
references on the S&P, and the prior day's high and low on gold and the Nasdaq) the earlier days
were too thin to choose a gate, so those rows were read at two closes and 150 contracts.

So acceptance, as time and volume beyond an edge, did not separate the breaks that went on from
the ones that didn't in this fortnight. That is in line with 8.62 and 8.67, where filing an
accepted break for either side added no edge.

*not measured and it matters*: whether the rejected rate at the session's own value area is a
result. It reads 0.617, 0.614, and 0.625 against base rates near 0.51, the same on all three
products: after a break of the session's edge fails and a minute closes back inside, price went on
to travel the distance in the break's direction about six times in ten. Three things stand against
reading it as an edge. It isn't the question the test fixed in advance. The events of one session
aren't independent, there are 12 sessions, and the S&P and the Nasdaq move together, so three
products are fewer than three samples. And the test had no split by time of day. It is a candidate
for a study with its own held-out days, and 8.71's failed auction is the nearest thing measured.

## 8.77 The net side of the recent large prints doesn't say where price goes in the next hour, and the leans whose side is losing did no worse than the ones whose side is winning

**Manual:** trader. **Evidence:** as marked. **Source:**
`tasks/large-trades-study-2026-10-07.md`, "The measurement's result"; the script is
`scripts/large_trade_study_measure.py`. **Date:** 2026-10-07.

What was tested. Every half hour, for each contract, the large prints of the last 24 hours were
read in four windows: 30 minutes, 1 hour, 4 hours, and the session. The first window with enough
prints decides. If every print in it is on one side, or the net volume is a large enough share of
the total, the read leans to that side. The lean counts as a vote only when that side is in profit:
the last price at or above the average price of the large buys, or at or below the average price of
the large sells. Each vote was then followed for 60 minutes. The outcome is the price change on the
vote's side, less what the product drifted on average over the same half of the days, in units of
the product's distance (6.1 points on gold, 5.375 on the S&P, 20 on the Nasdaq). "Enough prints" was
tried at 2, 3, and 5, and "a large enough share" at 0.20, 0.33, and 0.50. The nine pairs were scored
on alternate session dates, one pair was chosen there, and it was tested once on the other dates.
The rules were written before any price was read.

*measured*, 2026-10-07, on the stored prints of 2026-06-15 to 2026-10-07 at each product's current
floor (25 contracts on the S&P, 15 on the Nasdaq, 20 on gold): 7,509 read times over 83 session
dates, the three products pooled.

| Half | Votes | Sessions | Mean outcome | Wins | z |
| --- | --- | --- | --- | --- | --- |
| Chosen on (5 prints, 0.33) | 653 | 34 | -0.038 | 49.8% | -0.57 |
| Tested on | 699 | 34 | +0.039 | 49.1% | +0.54 |

On the dates the pair was chosen from, all nine pairs had a mean below zero, between -0.038 and
-0.102. The pair with the least negative z was the one carried forward, and on the other dates it is
indistinguishable from zero. At 15 and 30 minutes the picture is the same. So a lean in the large
prints, read this way, is not a direction for the next hour.

*measured*, the same run, reported beside the vote and not used to choose anything: the leans that
did not vote because their side was out of profit.

| Half | Leans out of profit | Sessions | Mean outcome | Wins | z |
| --- | --- | --- | --- | --- | --- |
| Chosen on | 672 | 36 | +0.111 | 54.5% | +1.62 |
| Tested on | 686 | 35 | +0.065 | 55.1% | +1.33 |

Price went the way of the large prints slightly more often when those prints were under water than
when they were in profit, in both halves. Neither half reaches the bar of 1.65.

*measured*, by time, on the votes of both halves. No part of the day (overnight, the first cash
hour, midday, the last cash hour, after the close) and no weekday passes its bar. The last cash hour
is the weakest: 13 wins in 50, a mean of -0.434. The 46 half hours of the day, tested as one
question by shuffling outcomes inside each session date, give p = 0.013, so the time of day does
change how the vote does. Five of the 39 half hours with at least 20 votes stand beyond a z of
1.96, two above and three below, where chance gives about two. Across sessions the sign of the
daily mean changes as often as a coin's would (37 runs against 34.5 expected).

*not measured and it matters*: whether a lean whose side is losing is a read of its own. It is the
nearest thing here to an absorbed order: large aggression that price has not paid. It was not the
question fixed in advance, 55% on about 680 leans a half is small, and leans inside one session
overlap, since each reads up to a day of the same prints. It needs its own held-out days.

*not measured and it matters*: which half hours are different. The test says the day isn't flat. It
doesn't say which slot is the cause, and a slot picked from this table is picked on noise until
other days confirm it.

## 8.78 The common bar patterns don't say where price goes in the next two bars, on gold, the S&P or the Nasdaq, at any timeframe from 15 minutes to 4 hours

**Manual:** trader. **Evidence:** as marked. **Source:**
`tasks/bar-patterns-results-2026-10-20.md`, "Reading"; the script is `scripts/bar_patterns.py`.
**Date:** 2026-10-20.

What was tested. Ten patterns, each on its long and short side: the outside bar, the engulfing bar,
the inside bar, a small bar after a wide one, the tweezer, the key reversal, follow-through,
the pin bar, the three-bar reversal, and the narrowest range of seven. They were found on 15-minute,
30-minute, 1-hour and 4-hour bars of the front month, from March (gold) or June (the S&P and the
Nasdaq) to 2026-10-19. The outcome is the move over the next two bars on the pattern's side, less
what the product drifted on average in the same half of the days, in units of the mean bar range of
the previous five sessions. Each product's sessions were split at the median date. A pattern had to
reach a session-clustered t of 2 on the earlier half and then hold on the later half. The patterns,
the horizon and the bar were fixed before any number was read.

*measured*, 2026-10-20: 240 cells, 142 with enough events to test (at least 30 events and 10
sessions in each half).

| Step | Cells | Chance gives |
| --- | --- | --- |
| Clear the earlier half | 2 | 3.23 |
| Then hold on the later half | 0 | |
| Window or weekday cell at t >= 2 | 8 of 412 | 9.37 |
| Half-hour slot test clearing its line | 0 of 89 | |

Both cells that cleared the earlier half were the S&P inside bar on the short side, at 15 and 30
minutes, and both faded on the later half (+0.512 to -0.276, and +0.901 to +0.068 units). Hit rates
across the table sit between about 47% and 60%, and the best and worst excursions after a pattern
are of similar size. So none of these patterns is a direction on its own on these bars.

*not measured and it matters*: whether a pattern helps in context, at a level the trader already
has, or together with the tape. This study read the pattern alone. The published evidence for these
patterns is on daily stock charts, and nothing here tests it there.

## 8.79 How far a bar carries on from the one before it doesn't say where price goes next, and the candle's flow doesn't change that

**Manual:** trader. **Evidence:** as marked. **Source:**
`tasks/follow-through-results-2026-10-20.md`, "Reading"; the script is `scripts/follow_through.py`.
**Date:** 2026-10-21.

What was tested. Every pair of consecutive bars of one session, on 15-minute, 30-minute and 1-hour
bars of the front month, on the same data, unit, outcome, and split as 8.78. Bar 1 is the push, scored
by its direction, body, size and whether its delta agreed with its body. Bar 2 is the answer,
scored by how far its close carried on in bar 1's direction, as a share of bar 1's range (F). The
primary question was one slope per product at 30 minutes: does the move over the next two bars, on
bar 1's side and net of the drift, rise with F? The second was the engulfing case with flow: when
bar 2 closes past bar 1's open, is the move different if bar 1's flow opposed its body and bar 2's
flow agreed with its own? Four readings (continuation, pause, reversal, failed push) were reported
as cells. All cut points were fixed before any number was read.

*measured*, 2026-10-21:

| Question | Tested | Clear the earlier half | Chance gives | Then hold |
| --- | --- | --- | --- | --- |
| 30m slope on F | 3 | 1 | 0.14 | 0 |
| 15m and 1h slopes | 6 | 0 | 0.27 | 0 |
| Flow contrast, 30m | 3 | 0 | 0.14 | 0 |
| Four readings | 32 | 2 | 1.46 | 0 |

The three 30m slopes are all slightly negative (gold -0.006, the S&P -0.042, the Nasdaq -0.052 units
per unit of F), so more carry on bar 2 came with a little less move after it. The flow contrast is
within 0.04 units of zero on all three products. No window, weekday or half-hour slot clears its
line.

*observed*, not tested: the bars that carried furthest (F at least 1) were followed by a give-back
on all three products at 30 minutes, -0.07 to -0.19 units.

*not measured and it matters*: whether the answer of bar 2 means more at a level the trader
already has, or on the days a move starts. This read every pair alike, and the question was chosen
after 8.78 had been read on the same months.

## 8.80 A session that has stopped out three two-close entries tends to keep stopping them out

**Manual:** trader. **Evidence:** as marked. **Source:**
`tasks/bias-backtest-optimise-2026-10-21.md`, section 3; the script is
`tasks/bias-backtest-optimise-2026-10-21/cluster_probe.py`. **Date:** 2026-10-21.

What was tested. The 30m-bias backtest on gold and the Nasdaq, 21 sessions (2026-09-21 to 10-19),
run with no daily loss limit: an entry on two adjacent 5-minute closes on the bias side, a 1.5 ATR
stop, and targets at 2 and 3 ATR. Each trade was grouped by how many losses the same product had
already taken in that session.

*measured*, 2026-10-21: 391 trades taken after a third loss averaged -0.108R (t -1.96, clustered by
session), and they lost in both halves of the sample (-0.134R, then -0.087R). The same run, unlimited,
returned -35.9% against +32.8% with a stop after three losses or -3R.

*observed*, not tested: the trades after exactly two losses averaged +0.288R, but that fell from
+0.449R to +0.079R between the halves, so the cut at three is not a measured optimum.

*not measured and it matters*: whether this is the market (chop that persists through a session) or
this entry rule (one that keeps firing into the same range). Nothing here measures the session apart
from the rule.

## 8.81 A 30-minute bias read from candle shape alone has no edge on gold or the Nasdaq

**Manual:** trader. **Evidence:** as marked. **Source:** `tasks/candle-bias-2026-10-22.md` and
`tasks/candle-bias-2026-10-22/results.md`; the script is `tasks/candle-bias-2026-10-22/candle_bias.py`.
**Date:** 2026-10-22.

What was tested. A fixed rule, written before any result: at each 30-minute close, take the side the
30-minute candle's shape leans to, unless the last 4-hour candle leans the other way, the 15-minute
candle shows the other side in control, or a prior session or cash-session high or low sits within
one typical 30-minute range in the bias direction. No order book, no delta, no prints. Front-month
history, 153 sessions: gold from 2026-03-23, the Nasdaq from 2026-06-15.

*measured*, 2026-10-22: the 60-minute move after a bias averaged +0.008 ATR (t +0.17, clustered by
session); gold -0.041, the Nasdaq +0.090 (t 1.11). Trading it with the two-close entry returned
+0.021R a trade (t +0.53, 948 trades), positive in the first half and negative in the second. No
30-minute slot of the day stood out (permutation p 0.46 on the move, 0.63 on the trades).

*measured*, 2026-10-22: on the 22 sessions from 2026-09-21, the rule never took the side opposite
the order-flow model's bias. It said nothing on about two marks in three, mostly where the model had
a side.

*not measured and it matters*: years of history. The 2018 to 2022 sessions exist on the vendor's
history service and are not loaded.

## 8.82 The direction of the latest 15-minute Master Pattern expansion has no edge on gold or the Nasdaq

**Manual:** trader. **Evidence:** as marked. **Source:** `tasks/mp-expansion-bias-2026-10-22.md` and
its `results.md`; the script is `tasks/mp-expansion-bias-2026-10-22/mp_bias.py`. **Date:** 2026-10-22.

What was tested. The bias is the side of the most recent Master Pattern expansion on the 15-minute
chart (a break out of a contraction box, or a swing break after the other side failed), filtered by
the same 4-hour, 15-minute and room-to-level checks as 8.81. Prices are the CFD proxies XAUUSD and
US100, 66 sessions from 2026-07-21 to 10-20; on 15-minute returns they track the futures at
r 0.997 to 0.999.

*measured*, 2026-10-22: the 60-minute move after a bias averaged +0.040 ATR (t +0.65, clustered by
session); gold +0.011, the Nasdaq +0.067. Trading it with the two-close entry lost: F1 -0.031R a
trade (t -0.69, 576 trades), gold -26.1R and the Nasdaq +8.5R.

*observed*, not a result: the 60-minute move differs by 30-minute slot more than chance would give
(permutation p 0.003). It is a candidate for a held-out window, nothing more.

Superseded in part by 8.83: the filters above were not what the operator asked for.

## 8.83 The 15-minute Master Pattern expansion on its own: still no edge, but no longer losing

**Manual:** trader. **Evidence:** as marked. **Source:** `tasks/mp-expansion-bias-2026-10-22.md` (rev 2)
and its `results.md`. **Date:** 2026-10-22.

What was tested. The same proxies and sessions as 8.82, without the 4-hour, 15-minute and
room-to-level filters: the bias is short while the latest 15-minute expansion's liquidity line sits
above price and has not been traded through, long while it sits below. The line is live at about 97%
of 15-minute closes, so taking the side until the next expansion gives nearly the same numbers.

*measured*, 2026-10-22: the 60-minute move after a bias averaged +0.058 ATR (t +1.24, clustered by
session), positive in both halves; gold +0.034, the Nasdaq +0.081. With the two-close entry, F1
returned +0.037R a trade (t +1.01, 686 trades) and F3 +0.066R (t +1.25); F2, which adds to winners,
lost (-0.045R). None reaches the t 2.0 bar. Against 8.82, dropping the filters turned F1 from
-17.6R to +25.6R on the same sessions.

*observed*, not a result: the 60-minute move again differs by 30-minute slot (p 0.0002), and it is
weakest into the close. A candidate for a held-out window only.

*not measured and it matters*: anything longer than three months. The proxy files go back to 2018.

## 8.84 The 30-minute bias earns nothing in the half hours that move the most, and loses its edge when it trades only there

**Manual:** trader. **Evidence:** as marked. **Source:** `tasks/slot-filter-2026-10-26.md` and its
`results.md`. **Date:** 2026-10-26.

What was tested. The model's 30-minute bias backtest (cases C1 to C5 and F1 to F3, GC and NQ,
sessions 2026-09-21 to 2026-10-23) with entries and adds allowed only from 30 minutes before to the
end of each product's ten busiest half hours in 8.56: gold 00:00 to 02:00 and 11:30 to 15:30 UTC,
the Nasdaq 23:30 to 00:30 and 11:30 to 17:00 UTC. The slot ranking predates every session tested.

*measured*, 2026-10-26: every bias case went from a gain to a loss. C1 +24.3R to -17.0R, F1 +35.2R
to -14.9R, F3 +39.2R to -14.9R; both products and both window blocks lost. In the ungated runs the
trades that filled inside the windows averaged about zero (C1: gold -0.024R, the Nasdaq -0.038R a
trade), while the ones outside carried the gain (+0.146R and +0.116R). The no-bias control C5 also
lost more when gated (-17.2R to -25.3R).

*mechanism*, not measured: 8.56 ranks a slot by how far price travels, not which way, and the
two-close entry with a 1-ATR stop is stopped out more where the travel is two-sided. The data here
doesn't separate that from chance.

*observed*, not a result: the gated C1 and F3 runs don't differ by 30-minute slot (p 0.27 and 0.08).

## 8.85 A session-bias framework on 1-minute Master Pattern expansions: no gross edge, and the spread loses it

**Manual:** trader. **Evidence:** as marked. **Source:** MasterPattern project
`tasks/session-framework.md`, `tasks/session-framework/backtest-report.md` and `eval-report.md`.
**Date:** 2026-10-29.

What was tested. On broker MT5 CFD data (XAUUSD from 2018-10-22, US100 and US500 from 2020-11-23),
the previous day's candle read by the candle classifier sets the bias for London afternoon and NY;
the reversed 16:00 to 17:00 New York hour sets it for Asia and the London open. Entry on the bar
after a 1-minute expansion in the bias direction whose line is within a cap (gold $5, NAS100 50,
US500 8 points), stop 10% of the cap beyond the line, half off at 2 caps, runner trailed by one cap,
3 losses per product a day. Every parameter was fixed before the first run.

*measured*, 2026-10-29: 16,622 trades, 24.9% winners, -0.243R a trade net (SE 0.020). Gross of the
spread it is +0.034R: gold +0.014, NAS100 +0.038, US500 +0.056. The spread costs 0.16R to 0.46R a
trade because the stops are small (median $1.73 on gold, 3.05 points on US500). TP1 fills on about
10% of trades. NY is the best window, gross +0.115R, net -0.077R. Through the Alpha 10k evaluation
rules at 0.5% a trade, 0.6% of 2,068 rolling starts pass, all of them in 2025 or 2026.

*measured*, not a result: 2026 is +0.02R to +0.05R a trade net on every product, and US500's median
spread fell from about 1.4 points to 0.55 in 2025. One year is not a held-out test.

*mechanism*, not measured: a 1-minute stop is close to the size of the spread, so a framework with a
thin gross edge loses most of it to cost before the stop distance or the target matters.

*measured*, 2026-10-30, two variants chosen after the result above (so neither is a holdout;
`variants-summary.md`). TP1 at 2R of the stop with a 1R trail wins 34.4% instead of 24.9%, but the
gross edge falls to +0.014R (NY +0.056R) and the net to -0.276R, worse on every product: the gross
edge sat in the runner. Taking only entries graded A at entry (NY +1, room to the next level, spread
under 0.10 of the stop, day range used) cuts the spread to 0.11R a trade and loses -0.082R (SE 0.023),
-0.084R before 2025 and -0.079R after. The same grade read off the trades the full rules took was
+0.045R, so the A entries that the one-position rule and the daily loss limit had skipped did worse. 6% to
12% of Alpha starts pass, with a median of 42 to 84 trading days.

*measured*, 2026-10-30, a third variant with its bar set before the run (net above 0 pooled and in
both periods): skip a setup when the last closed 15-minute candle leans against it under the same
classifier. It fails: net -0.270R and gross +0.010R against +0.034R. It is worse on every product
and in both periods. It blocks 37% of in-cap setups, but the trade count only falls 4%, so the entries against
the last 15-minute lean were not the weak ones. On grade A entries it changes nothing beyond noise:
-0.076R a trade (SE 0.025) against -0.082R.

A second design on the same broker data, measured 2026-10-30: bias from the last 4h Master Pattern expansion,
entry on a 15m expansion, no entry while the 30m, 1h, 4h or daily chart is in a box, and the stop one cap from
entry. On the three evaluation products it lost 0.043R a trade (SE 0.023, 3,972 trades): 0.046R before 2025 and
0.029R after. Five FX pairs with a 30-pip stop lost 0.106R, and lost before costs too. Trades outside the four
session windows lost 0.183R, with costs about twice those inside them.
