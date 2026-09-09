# Post-deploy measurement work order - opened 2026-09-01

**Why this file exists.** Operator ruling of 2026-09-01. The quote is verbatim; it is fenced off
from Vale because these are the operator's own words:

<!-- vale off -->
*"my priority is to finish this work so we can deploy once. so lets structure our work in such a way
that if there is measurement needed after deployment we can add it to our work order: if this is to
adjust or update values we set today thats what the future session will be for. the longer this work
goes on the longer the old images run and contaminate our data."*
<!-- vale on -->

Everything that has to be in the image or the schema ships in the batch now. Everything that can
only be answered by tape the new image produces is a row here.

**The one rule this file enforces.** A row here is a measurement, not a hold. Nothing on this list
is a reason to delay a deploy, and no value on it is left unset in the meantime: each row names the
value that is live now, the query that would move it, and the gate that has to be met first.

⚠️ **The deploy is a boundary in the data.** Every row below starts its sample AT the deploy, not
before it. Pooling pre-deploy and post-deploy rows is contamination of the same shape as the
contract roll and the `sample_count` boundary already on record. The ruling is in
`tasks/operator-rulings.md`, 2026-09-01, "the stored emission record is PRE-DEPLOY".

**Read first:** `tasks/episode-instrumentation-2026-09-01.md` (the sprint this closes),
`docs/emission-threshold-recommendation-2026-09-01.md` section 9 (the values), ledger entries 8.31
to 8.35.

## Filling in the deploy stamp

Every gate below is counted from the deploy. Record it here once, in UTC, and every query reads it
from this line rather than re-deriving it:

    DEPLOY STAMP: 2026-09-01T21:15:03.035471451Z

The stamp is the container start. It is neither the commit nor the image build. The three product
processes read `config/` and `skills/` once and cache them, so a process that started before the
batch is still running the old generating process whatever the image date says.

## The order

| # | row | gate | value live now | what moves it |
|---|---|---|---|---|
| W0 | the three template edits read back from the running processes | first gate decision after the deploy | ES 0.40, GC 0.36, NQ 0.32, half-life 3600 | nothing; it either matches or the deploy did not take |
| W1 | EI-6, the sprint's completion proof | first active session after the deploy | n/a | rows landing in `ledger_gate_decisions` and `observed` populating |
| W2 | EI-3a `invalidated_fraction` | 300 active hours AND 800 episodes, both restarted at the deploy | 0.5 | a null re-race recommends the D457 floor |
| W3 | EI-3b EXPIRED on gold | 300 active hours | `_signed_weight` returns None | run-level p < 0.05 earns a drafted branch |
| W4 | EI-3c supply normalisation | 300 active hours | raw per-product p99s | raw drift > 15% while normalised holds inside 1.3x |
| W5 | the four section 9 values, re-fitted | 300 active hours | set today, see below | a post-deploy conviction distribution |
| W6 | `uoa_alerts` re-read for shape | 300 active hours | unread | its own above-median bucket at 0.589 on a bigger sample |
| W7 | our own signals' hit rate | 200 resolved pairs post-deploy | 44.6% pre-deploy | `signal_events` keyed on (code, instrument) |
| W8 | the Nasdaq CONFIRMED inversion | `observed` has tape | untouched | ledger 8.33 finding C, a detector question |

### W0 - read the three template edits back out of the running processes

The first thing to run, and the only row here that is not a measurement of the tape. Step 9 edits
three files on the `config/` bind mount. That mount is live the instant the `Edit` returns and is
read once per process and cached, so the edit landing on disk and the edit reaching the gate are two
different claims, and only the second one matters. Nothing downstream is worth reading until this
passes: every other row on this list is computed from rows the gate wrote, so a product still
running the old threshold silently contaminates its own re-fit.

    SELECT split_part(instrument, ':', 1) AS product,
           min(threshold)          AS threshold_min,
           max(threshold)          AS threshold_max,
           min(decay_half_life_s)  AS half_life_min,
           max(decay_half_life_s)  AS half_life_max,
           count(*)                AS decisions
      FROM public.ledger_gate_decisions
     WHERE at > '<DEPLOY STAMP>'
     GROUP BY 1
     ORDER BY 1;

Expect three rows: GC 0.36, ES 0.40, NQ 0.32, every half-life 3600, and min equal to max on all
four. A min that differs from its max is the interesting failure and the reason the query asks for
both rather than for a single value: it means one process picked the edit up and another did not, so
two thresholds are live under one product at once and the boundary sits inside the sample rather
than at the deploy.

✅ **W0 PASSED at 2026-09-01T21:20Z, ahead of the gate table having any rows, by reading the config
back out of each running PROCESS instead.** The SQL above is the right instrument once decisions
exist; immediately after a deploy inside the CME break there is no tape and therefore no decision to
read, so a zero-row result would have been ambiguous between "the edit did not land" and "nothing
has been gated yet". The process read has no such ambiguity and answers the same question:

| container | conviction_threshold | decay_half_life_s |
| --- | --- | --- |
| `booksmart-booksmart-1` (GC) | **0.36** | **3600.0** |
| `booksmart-booksmart-es-1` (ES) | **0.40**, from 0.88 | **3600.0** |
| `booksmart-booksmart-nq-1` (NQ) | **0.32** | **3600.0** |

    docker exec <c> python -c "from booksmart.products.profiles import load_profile; from booksmart.products.templates import load_template; e=load_template(load_profile('<profile>').instance.template).episodes; print(f'thr={e.conviction_threshold} half_life={e.decay_half_life_s}')"

All three were recreated in the same `up -d` at 21:15:03Z, so the split-brain case the min/max
columns exist to catch cannot apply to this deploy. **Still run the SQL once decisions accumulate**,
because it is the only form that proves the value reached the GATE rather than merely the process,
and that is the distinction this row was written for.

A product missing from the result is not proof of anything on its own. The row is written when a
gate decision is taken, so a product with no confirmed episode yet has nothing to write. Re-run it
after that product has traded before reading a missing row as a failure.

⚠️ **The cheap discriminator, and it does not need the database.** Compare each container's
`StartedAt` against the mtime of the template it reads: a process that started BEFORE the edit is
still running the old value however the file reads now. Run this before the query rather than after
it, because it separates "the deploy did not take" from "this product has not decided yet", which
the query alone cannot.

Routing: Sonnet. Two commands, and the expected values are on this page.

### W1 - EI-6, close the loop

The completion proof for the whole instrumentation plan, and the first entry of the standing audit
trail. Three checks, all mechanical, and they can run within an hour of the deploy:

1. `ledger_gate_decisions` has rows for all three products. One `SELECT instrument, count(*) FROM
   public.ledger_gate_decisions WHERE at > '<DEPLOY STAMP>' GROUP BY 1;`
2. `observed` is non-empty on new rows in `pattern_episodes` from **all five** detectors, not two:
   `stop_run_reclaim`, `break_accept`, `loading`, `flow_absorption`, and `level_resolution`. This
   check read two until D493 closed the last of them, so a run of it against the older wording
   would pass while three detectors wrote nothing. Legacy rows stay empty by design and are not a
   failure. ⚠️ **One empty dict is CORRECT and must not be read as a miss:** a `flow_absorption`
   candidate whose contract rolls before either sample point never measured a move, so it carries
   `{}` on purpose. `level_resolution` has no such case, since it writes its count on every exit.
3. Re-run EI-1b's join against the table instead of the logs, at **1e-9** rather than the log's 4
   decimal places, with restart windows excluded. The table inherits the live ledger's amnesia, not
   the replay's continuity, so the restart-exclusion rule is unchanged.

Routing: Sonnet. The comparison is arithmetic and the rule is already written.

### W2 to W4 - the three EI-3 questions held at the gate

All three were run once on 2026-09-01 to pin the pipeline and all three were held. Their decision
rules are written out in `tasks/episode-instrumentation-2026-09-01.md` section 3 and are not
restated here, because a rule copied twice is a rule that drifts. **What changed is the clock**: the
109 active hours already accumulated are pre-deploy and do not count toward the 300. Restart the
count at the deploy stamp.

W2 carries one trap that costs a production incident if it is missed. `invalidated_fraction` below
about 0.119 at a 3600s half-life is refused by the D457 coupling floor at construction
(`ledger.py:159-173`), and the value lives on the live `config/` mount, so a below-floor number in a
template **refuses boot** and the watchdog then crash-loops all three products. The recommendation
is floor-or-code, never a bare number.

### W5 - re-fit the four values that were set today

Set on 2026-09-01 under the ruling that values are set now and tuned later. All four are my calls
under D298, not the operator's, and all four were fitted on pre-deploy tape:

| value | pre-deploy | set today | why it survives a distribution change, or does not |
|---|---|---|---|
| `decay_half_life_s` | 1800 | 3600 | a statement about how long a contribution stays informative, not a percentile. Survives |
| ES `emission_threshold` | 0.88 | 0.40 | 8.34C showed 0.88 is an artefact of one session's p99; 0.445 and 0.448 are where both ES sides land once that session is out. Survives better than a percentile fit, but it IS still a fit |
| GC `emission_threshold` | 0.36 | 0.36, held | no action, so nothing to re-fit until the distribution moves |
| NQ `emission_threshold` | 0.32 | 0.32, held | as GC |

Re-fit at 300 hours by re-cutting the per-product p99 on post-deploy rows only, and compare against
these four. **The ES number is the one to watch**, both because it moved and because it is the only
one now below a conviction the shipped image was measured reaching.

### W7 - our own signals, and the three record defects

44.6% of signals reached a target before their stop pre-deploy (70 of 157 resolved pairs since
2026-07-08, ledger 8.35E). T1 is about 1R against a 1R stop, so the first leg is below break-even.

Before anyone quotes a post-deploy number, confirm the three defects found on 2026-09-01 are fixed
in the rows being counted, because two of them move the headline from 59.9% to 44.6%:

1. `signal_code` collides across products, and ✅ **that is now SETTLED: the collision STAYS, by
   design, so the second half of this instruction is the permanent rule rather than a fallback.
   Key every query on (signal_code, instrument) and never on the code alone.** ED-14 in the sprint
   plan carries the measurement. The absent product component is a recorded decision, not a defect:
   `count_signals_for_session` makes the sequence per-product because each product has its own
   Telegram group, WS endpoint and bot, and a unique constraint cannot coexist with a per-product
   sequence. The scope predicate is the mechanism that makes it safe, and nine readers already
   carried it.
   What the batch fixed is the readers that had been MISSED, three of them: `summarize_signal_events`
   (`75a04787`), which feeds `/signal_stats` and was the one live reader with no product scope, and
   the two offline replay scripts (`adf4efaa`). Measured before the fix on production: 304 events
   over four contracts reachable by an unscoped window, and 70 first-target events fanning out to
   116 join rows of which 46 paired across products, taking the confidence tier from a row the event
   never belonged to.
   ⚠️ **So a post-deploy hit rate computed by anything OUTSIDE those readers is still exposed.** A
   hand-written query in a notebook or a psql session inherits none of this. The predicate to carry
   is `split_part(instrument, ':', 1)` on both sides of any join, because the stored instrument is
   exchange-qualified from `003c746f` onward while older rows are bare.
2. Thirteen signals log a `TARGET_HIT` after their `STOP_HIT`. Not fixed, not diagnosed. Order the
   events before counting them, and treat the count as an upper bound until it is.
3. `target_index` reaches 4 against a three-rung ladder. Not fixed, not diagnosed.

Expectancy across the 2R and 3R rungs still cannot be computed: the exit policy is not recorded.
That is a design question, not a measurement, and it does not belong on this list.

### W8 - the Nasdaq CONFIRMED inversion

Ledger 8.33 finding C localises it to CONFIRMED verdicts, which makes it a detector question rather
than a ledger one. It gets its own evidence file and its own high-effort session once `observed` has
accumulated tape, and it stays off the instrumentation plan on purpose: folding detector logic
changes under an instrumentation heading is how a sprint stops having a boundary.

### W9 - A-V15, whether the coverage rail is per-product or desk-wide

**A decision first, a one-keyword change second, and it is on this list rather than in the batch for
that reason alone.** `history_api.py:925-931` declares the `coverage` domain with `keying="optional"`
and no `product_stamped`, so `_resolve_key` returns `None` and the instrument filter is skipped,
while `public.data_coverage` mixes products and carries a literal `*` row. Every sibling domain
carries the keyword; `signal_events` was the same shape and was fixed as F2 at `3f5103eb`.

**Why F2 shipped and this did not.** F2 was unambiguous: a signal lifecycle event belongs to exactly
one product, so a foreign one on a local timeline is wrong under any reading. Coverage is not like
that. A desk-wide feed-health rail may be what a trader should see, and the `*` row exists because
something already treats it that way, so the fix is not determined until somebody says what the rail
is for. That is text a human reads, which the autonomous-fix ruling sends back.

⚠️ **It is NOT deploy-gated, and my own earlier report said otherwise.** I wrote that all three
operator items were image-resident and so none could wait past the window. Image-resident and
deploy-gated are different claims: the `coverage` spec is byte-identical in the running image and in
the tree, so the deploy neither creates this nor cures it, and the rail behaves the same on either
side of the stamp.

**When it is answered:** if per-product, add `product_stamped=True` and the arm every sibling domain
has, which is the F2 change with one name substituted. If desk-wide, the domain is correct and the
docstring says so, so the next reviewer stops re-finding it. Recorded in D492.

### W10 - NQ's heatmap band width, the capture a holiday could not settle

**TUESDAY 2026-09-08, DURING US RTH.** Added 2026-09-07 on the operator's instruction to note the
outstanding work somewhere it survives this session. This is the one row on the list with a **date**
rather than a sample threshold, because what gates it is a normal session and Monday was Labor Day.

**What is live now, shipped by the 2026-09-07 deploy:** `heatmap_band_rows` is **2048 on GC and NQ**
and the 1024 default on ES, set at `src/booksmart/products/gc.py` and `products/nq.py` under W5 and
D514. Those are **field defaults in the image**, not config, so re-fitting NQ costs a rebuild and a
recreate. That is the accepted cost of deploying today rather than waiting; see the ruling of
2026-09-07 in `tasks/operator-rulings.md`.

**The measurement, and it is deploy-independent.** Publish a reseed on `rithmic.command` and capture
the `update_type` 3 snapshot image, which is Rithmic's whole resting book and owes nothing to our
band. The exact commands, the `delay_ms` trap and the send spacing are written out in
`tasks/heatmap-range-colour-2026-09-05.md` under NEXT. Proven end to end on 2026-09-07: three images
about 40 seconds after the command, probe exit 0, 61 seconds in total.

⚠️ **This row's sample does NOT start at the deploy, and it is the one exception on this list.** The
file's standing rule is that every row starts its sample at the deploy boundary, because our own
emissions before and after come from different generating processes. A reseed snapshot is the
exchange's book read directly off the wire, so the boundary does not apply and the 2026-09-07 holiday
capture is a legitimate control rather than contaminated history. What the deploy **does** move is
stored-frame coverage, since the producer now writes 2048 rows on GC and NQ; any comparison against
`heatmap_band_distance.py` output from stored frames is subject to the usual boundary.

**The holiday control, measured 2026-09-07 05:30Z and archived at
`docs/heatmap-snapshot-2026-09-07-holiday/`.** Coverage as level% / size%:

| | 1024 rows | 2048 rows | 4096 rows |
|---|---|---|---|
| ES | 75.9 / 89.5 | 85.8 / 92.6 | 94.6 / 96.1 |
| GC | 53.2 / 32.1 | 67.7 / 40.3 | 80.1 / 64.7 |
| NQ | 32.1 / 33.5 | 40.8 / 41.8 | 51.6 / 51.0 |

All eighteen cells come in under the stored-week figures, with no exception, which is the direction
the stored-frame method predicts: a stored frame holds the band only, so out-of-band mass was never
written and cannot be counted. **The stored week is an upper bound on coverage, not the coverage.**

🔑 **The finding that decides the SHAPE of the answer, and a holiday cannot weaken it because it is
arithmetic.** A band is a count of **ticks**, and the three products sit at very different prices on
near-identical ticks, so a shared row count buys each of them a different slice of the price axis. At
4096 rows the reach is **ES +/-6.64% of mid, GC +/-4.60%, NQ +/-1.73%**. NQ sees **3.8x less of the
price axis than ES at the same width**, which accounts for the whole of its coverage gap with no
claim about how its liquidity is distributed. Matching ES's reach would take about **15,700 rows**.

**So the value is set in PERCENT OF MID and converted to ticks**, not chosen from the same menu as
ES's. That is direct support for the per-product width at B6.2 and against a single wide shared band.

⚠️ **Exclude the junk tail or the target has no finite answer.** The farthest resting level is ES
28,862 ticks, GC 24,694, and **NQ 116,442 ticks, an order parked at about 500.0 against a 29,610.50
mid**. Those are real book entries and no band reaches them, so "cover X% of levels" is unbounded
until the tail is cut. NQ is the one that matters: its levels do not decay until 32,768 ticks
(11.7% at 4096-8192, 13.1% at 8192-16384, 8.1% at 16384-32768), where ES falls off a cliff past 4096
and GC decays steadily.

**The gate:** a normal session with a real near-mid book. A Labor Day book at 01:30 ET is the
thinnest of the year, so every far-tail percentage in the table above is inflated by a small
denominator, and a width chosen from it would be chosen on the worst sample available.

**What moves:** NQ's `heatmap_band_rows`, possibly GC's. **W5's width stays unchosen** per D514 until
this runs. Recorded as **D524**, and the deploy that shipped the provisional 2048 as **D527**.

#### ✅ Answered on 2026-09-09 by D546

⛔ **The answer is a NEGATIVE and nothing moves: NQ's `heatmap_band_rows` stays at 2048.**

The capture ran on **Wednesday 2026-09-09**, a day later than this row asked for, because the RTH
window on the Tuesday closed before the capture could be set up. It is the same gate either way: a
normal session with a real near-mid book. Three `update_type` 3 images landed 14:37:54Z to 14:38:00Z,
probe exit 0, container removed, archived with its publisher and its analysis script at
`docs/heatmap-snapshot-2026-09-09-rth/`.

**The method is the recorded method, and the control proves it rather than asserting it.** Re-running
the same script over the holiday files returns **ES 6.64%, GC 4.60% and NQ 1.73% at 4096 rows**, which
are the three reach figures written four paragraphs above. The reach model is the code's own, at
`products/base.py:671-674`: the band is this many ticks either side of the mid, halved.

**Live RTH coverage, level% / size%:**

| | 1024 rows | 2048 rows | 4096 rows | 8192 rows |
|---|---|---|---|---|
| ES | 73.4 / 92.9 | 88.3 / 96.4 | 95.4 / 98.3 | 98.4 / 99.5 |
| GC | 46.2 / 48.4 | 64.0 / 59.5 | 78.7 / 72.9 | 91.7 / 86.6 |
| NQ | 33.3 / 40.7 | 44.5 / 55.0 | 55.3 / 66.7 | 68.4 / 77.4 |

**The holiday control was NOT materially misleading, which is worth recording because this row was
written on the suspicion that it would be.** NQ's book grew from 2,103 to 2,506 levels, up 19%, and
its near-mid coverage barely moved: 32.4% to 33.3% at 1024 rows. The gate was still worth waiting
for; it simply confirmed the holiday reading rather than overturning it.

⚠️ **That 32.4% disagrees with the 32.1% in the holiday table above, and the cause is the DENOMINATOR
rather than a re-measurement.** Re-running the analysis over the same holiday files reproduces ES and
GC cell for cell, all twelve of them, and moves only NQ's six. NQ is the one product with levels past
the 32,768-tick cut, 17 of them, and dividing by the kept set rather than by every level raises each
NQ cell by about 0.4 points: 32.4 rather than 32.1, 41.2 rather than 40.8, 52.1 rather than 51.6.
Both are defensible and the newer one is used from here on, because a percentage of a population no
band can reach is not a coverage figure. The gap is 17 parked orders and nothing else.

**Reach at the LIVE widths: ES 1024 rows is 1.67% of mid, GC 2048 is 2.29%, NQ 2048 is 0.87%.** So NQ
sees 1.9x less of the price axis than ES and 2.6x less than GC on a near-identical tick, which is the
arithmetic finding above restated at the widths that actually shipped.

🔑 **Production's own counter agrees with the wire snapshot, and two independent instruments on one
claim is the strongest thing in this row.** `public.heatmap_columns` over the last six hours at tier 0
gives dropped-level shares of **NQ 54.89%, GC 35.84%, ES 15.14%**, against snapshot-implied 55.5%,
36.0% and 26.6%. NQ and GC agree inside 0.6 points. ⚠️ **ES does not agree, at 15.14% against 26.6%,
and that gap is not explained here.** It does not touch the decision, because ES is not what moves.

⚠️ **The 54.89% headline overstates the harm, and the size axis is the honest one.** The levels NQ
drops carry only about 45% of resting size, so NQ's size coverage at its live 2048 is 55.0% against
GC's live 59.5%. That is comparable rather than starved.

⛔ **And the decision is not made on any of that, because the client will not accept a wider NQ band.**
`BAND_ROWS` (`frontend/src/features/heatmap/engine/reDerive.ts:34`) is a single client-wide stride,
documented there as the widest any product emits, and `DRIFT_BUDGET = TEX_ROWS - BAND_ROWS`. NQ at
4096 against `TEX_ROWS` 4096 makes the drift budget **zero**, so `needsReDerive` fires on every tick of
mid movement and rebuilds 39.3 MB each time. Worse, a server-side bump alone renders NQ as **nothing**:
`widenColumn` returns an over-wide column unchanged and its docstring says `ring.write` refuses it by
name. Raising `TEX_ROWS` to 8192 costs another 78.6 MB and is rejected by D426 and D514 as
device-dependent. The 2-tick bin D514 floated collides with the operator's zoom direction of
2026-09-07, whose whole content is that levels must not be combined.

**Storage was never the constraint.** Frames cost **4.05 bytes per level** on all three products
regardless of band width, so a wider band bills only the levels it admits.

**Outcome: NQ stays at 2048, GC stays at 2048, ES stays at 1024. No rebuild, no recreate, no config.**
The one question that returns to the operator is whether the heatmap may require an 8192-row texture,
which is a device-support call rather than a coding one. Full row: **D546**.

## What is NOT on this list

- Anything that could have shipped in the batch. If it belongs in the image or the schema and it is
  not in the batch, that is a miss to report, not a row to defer.
- The exit policy across the 2R and 3R rungs. Design, not measurement.
- A second deploy window. The whole point of the ruling that opened this file is that there is one.
