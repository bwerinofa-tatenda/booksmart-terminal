# Heatmap grey bands: what they are, and why the fixes don't show

```
STATUS: INVESTIGATION COMPLETE, read-only. Both legs are back and filed, the look matches the prediction, and the answer is in "Findings". The operator went with my recommendation and said to proceed to planning; the plan is written, in `tasks/heatmap-look-plan-2026-10-04.md`. No product code changes here; implementation needs a go in words.
LAST UPDATED: 2026-10-04T15:51:39Z (pasted), by the dispatching session
DONE:
- The render predicate read (P1); the dimmed stretches of 2026-10-02 listed from the stored flags (P2), which is the prediction the look is checked against. Committed `1eb06ac5`.
- Code and data: `sonnet-investigator` (Sonnet 5.5 at high) returned at 14:52:29Z with Q1 to Q7 answered. Report: `tasks/heatmap-grey-bands-2026-10-04-code-data.md`, against commit `0b7558f5`. Filed in `c4a2207a`.
- This session re-checked the report's load-bearing claims against the source and the database, and all nine hold. It also measured two things the report doesn't have: each dimmed stretch starts with 30 seconds of flat fill, and on ES a dimmed stretch lasts exactly as long as the event queue stays at its cap. Both are in "What the dispatching session measured" below.
- The look, first run: stopped at about 14:52Z by the model's own safeguard (an API error on `claude-sonnet-5-5`, detail `reasoning_extraction`), 17 minutes in, with no report. It left about 80 images under `%TEMP%\claude-chrome-screenshots-4mEqwy\` (numbers 9 to 90) and no narrative to read them by. This session then checked the tab at 14:55Z: on `/nq/chart`, Heatmap settings at Contrast 1.00, Exposure 1.00, thermal, volume filter off, hover info off, which are the code defaults, so the stopped run left no setting changed.
- The look, second run (attempt 2 of the same task, a fresh dispatch and not a resume): a `general-purpose` leg with `model` set to Sonnet, which inherits this session's effort, xhigh, because no defined agent carries the browser tools. Dispatched 14:57Z, returned at about 15:09Z with all five steps. Report: `tasks/heatmap-grey-bands-2026-10-04-look.md`. It reads the running site (bundle `index-UOWLGZti.js`, built from `023585cf`) and cites no source lines. Every predicted stretch of four minutes or more was seen as dimmed heat on ES, NQ, and GC, the controls were clean, and it saw no flat fill wider than a few pixels.
- This session then used the tab itself, between 15:09Z and 15:13Z: the settings on all three products read as first seen, the session shading overlay was unticked and ticked again on NQ, and ES at 15M was zoomed out and read twice. Results are in "What the tab showed after the look".
- The plan for the look: `opus-planner` (Opus 5.5 at high), dispatched 15:29Z, returned at about 15:51Z with three phases: A the session shading, B the marker strip, C the deploy and the look. Filed in the commit that carries this line, with seven of its premises re-read by this session against `7a6ba78e`.
NEXT: the operator's ruling on the look in the plan's "For the operator's eye" (a strip 3 px tall in the warning colour along the top edge of the map, and the wording of one legend line), and a go in words for phase A. On the go: date the plan's FROZEN line, allocate the decision number in `docs/work-inventory.md`, make the worktree with `frontend/node_modules`, run one vitest file there so the implementer's runs are warm, and dispatch step A1. Phase B waits for Monday's measurement of D622 and its own go. The plan ends the work. Nothing was left changed in the tab (it is open on `https://localhost/es/chart`, 1M). The first evidence that D622 stops new dimmed stretches is track C's check at 22:01Z today and Monday's cash session; both are in the STATUS of `tasks/queue-overflow-fix-2026-10-04.md`.
  The settings are kept per product, and the first sight of each is what a later look must leave behind. GC: Contrast 1.00, Exposure 1.00, Hover info ON, in the first run's image 10 at 14:35:23Z, taken straight after it opened the panel (the pointer is still on the settings button). ES: Contrast 0.75, Exposure 1.00, Hover info off, in the first run's image 53 at 14:44:42Z and again when the second run first opened the panel. NQ: Contrast 1.00, Exposure 1.00, Hover info off, in image 78 at 14:50:26Z and in this session's own read at 14:55Z. I read the ES 0.75 as the operator's alteration (their message says the ES contrast had been altered); that the first run moved it before 14:44Z isn't ruled out.
DECIDED:
- Two Sonnet legs, not one Opus diagnosis: both halves are fact-finding (what is on screen, what the code and the table say). The cause of the queue overflow was diagnosed already (track C of `tasks/heatmap-and-large-trades-2026-10-04.md`). If the code and data leg ends on a choice among causes, it stops with OPEN "needs `opus-diagnoser`".
- The prediction is written before the look (`diagnose`, measurement branch), and it queries the render predicate, not one flag (`tasks/lessons.md`, 2026-09-08).
- The look may change the heatmap contrast once and must restore it. The operator named zoom and shift "etc"; I read contrast as a chart operation of the same kind. It reads no browser storage, because the session token may live there.
- The second run may also tick the panel's "Hover info" box and must untick it: the chart's own hover text is the one place the product might name what a column is.
- The safeguard stop is retried once on the same model with a fresh dispatch, and the attempts are counted (two so far). No theory of what tripped it is recorded, because none was tested. The second brief is shorter because the code and data half had narrowed the question to dimmed heat against a flat fill, not to steer around the safeguard.
- After the look, this session unticked the "Session shading" overlay on NQ once and ticked it again. I read an overlay tick as a chart operation of the same kind as the contrast change, and the look had named the overlay as untested.
- The operator went with a decision I recommended (D298, mine; the words are in `tasks/operator-rulings.md`, 2026-10-04): option 1 now, option 2 if the look still bothers after Monday, and the session shading keeps its labels and drops its fill over the heatmap. One plan carries both frontend changes. The marker strip is planned in full now, and its implementation waits for Monday's measurement and for a go.
- The plan is one to three phases (the shading, the strip, the deploy and the look), so it goes to `opus-planner` at high. If it finds four or more, it stops for the xhigh tier.
OPEN:
- NQ was 78.9% dimmed in the cash session of 2026-09-28, from 14:52:08Z to 19:59:59Z, two days before the book repair shipped, with ES and GC at 0.0%. The cause isn't established. It is a choice among causes, so it needs `opus-diagnoser`, and only if the operator wants that day explained.
- Whether the ES Contrast of 0.75 is the operator's. It is the only setting whose first sight came after a run had already been using the tab.
- For track D of `tasks/heatmap-and-large-trades-2026-10-04.md`, seen by the look and not examined: the heatmap is blank for some seconds after a pan or a zoom-out; a darker rectangle inside ES's 15:30 to 16:30 section; long single-colour blocks with hard ends in ES's overnight hours; small black shapes at the top edge on ES and GC.
- From the code and data report, still open: ES carries about one point more `empty` columns than GC; `RECORDER_MBP_ENABLED` wasn't read; one NQ log line `websocket.heat_evictions` at 14:13:32Z wasn't followed.
```

## What was asked

The operator, 2026-10-04 (`tasks/operator-rulings.md`), on priority 1, the heatmap:

1. There are grey vertical sections in the heatmap. What are they, and how do we fix them?
2. "i cant see the how the fixes landed". Is that because the fixes apply to new data only, and the
   data already stored needs to be recalculated?
3. Context from the operator: the ES heatmap seen in the earlier look had its contrast altered; at
   the base contrast everything is bright, as it is now.

## Premises

| # | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| P1 | The renderer has four treatments. `unconfirmed` (dimmed) is `FLAG_UNCONFIRMED` or `FLAG_SUSPECT` (0x20, 0x08). `empty` is `FLAG_UNSEEDED` or `FLAG_NO_MID` (0x02, 0x80). `scar` is a slot with no column. `FLAG_DIVERGED` and `FLAG_PARTIAL` draw as normal. | observed | `frontend/src/features/heatmap/engine/renderState.ts:46`, `:53`, `:60-68` at `0b7558f5` | 2026-10-04 |
| P2 | On 2026-10-02 the stored tier 0 columns carry the dimmed flags in the stretches of the table below, and nowhere else for four minutes or more. | measured | The runs query in "Prediction" | 2026-10-04 |
| P3 | Tier 0 in `public.heatmap_columns` holds one column a second (3,587 to 3,600 an hour on ES and GC; NQ 3,500 to 3,600). | measured | The hourly query in "Prediction" | 2026-10-04 |
| P4 | The flags are read from header byte 5 of `frame`. | observed | `tasks/heatmap-and-large-trades-2026-10-04.md`, M4, which measured with it; not re-derived from `column.py` today (Q1 asks the leg to) | 2026-10-04 |
| P5 | The bridge reads `connected` 1.0 on all three products at 14:29Z, and the table has columns up to 14:29:49Z, so columns are stored while the market is closed. | measured | `public.system_metrics`, `component = 'bridge'`; `max(ts)` per tier in `public.heatmap_columns` | 2026-10-04 |

Not yet evidenced, so they are questions and not premises: that the grey sections on screen are the
`unconfirmed` treatment; that D622 has processed no market event; that the raw book stream isn't
stored.

## Prediction

Written before the look. If the grey sections are the `unconfirmed` treatment, they sit at these
times on 2026-10-02 and nowhere else for long. The chart axis is UTC+2.

```sql
with c as (select instrument, ts, (get_byte(frame,5) & 40) <> 0 as dim
           from public.heatmap_columns
           where tier = 0 and ts >= '2026-10-01 22:00+00' and ts < '2026-10-02 21:00+00'),
     g as (select *, sum(case when dim then 0 else 1 end)
                     over (partition by instrument order by ts) as grp from c),
     runs as (select instrument, min(ts) s, max(ts) e, count(*) n
              from g where dim group by instrument, grp)
select * from runs where e - s >= interval '4 minutes' order by instrument, s;
```

| Product | Start UTC | End UTC | Minutes | On the axis (UTC+2) |
|---|---|---|---|---|
| ES | 13:30:47 | 14:28:24 | 57.6 | 15:30 to 16:28 |
| ES | 15:14:52 | 15:50:13 | 35.4 | 17:14 to 17:50 |
| ES | 20:15:46 | 20:30:15 | 14.5 | 22:15 to 22:30 |
| GC | 12:31:02 | 12:59:55 | 28.9 | 14:31 to 14:59 |
| GC | 13:02:40 | 13:09:38 | 7.0 | 15:02 to 15:09 |
| GC | 13:32:14 | 14:41:25 | 69.2 | 15:32 to 16:41 |
| GC | 15:17:11 | 15:50:30 | 33.3 | 17:17 to 17:50 |
| NQ | 07:59:22 | 08:19:37 | 20.3 | 09:59 to 10:19 |
| NQ | 12:06:25 | 12:11:53 | 5.5 | 14:06 to 14:11 |
| NQ | 12:30:52 | 16:00:53 | 210, in five runs with breaks under two minutes | 14:30 to 18:00 |
| NQ | 20:15:34 | 20:30:05 | 14.5 | 22:15 to 22:30 |

By hour, the share of tier 0 columns that are dimmed: ES 48.7% at 13Z, 47.4% at 14Z, 60.2% at 15Z,
24.2% at 20Z; GC 48.2% at 12Z, 57.9% at 13Z, 69.1% at 14Z, 55.5% at 15Z; NQ 32.7% at 08Z, 57.7% at
12Z, 99.4% at 13Z, 97.1% at 14Z, 93.0% at 15Z, 24.3% at 20Z. `FLAG_SUSPECT` is 0.0% everywhere.
`FLAG_UNSEEDED` is at most 1.7% in any hour. `FLAG_PARTIAL` is on NQ only, 6% to 92% of an hour,
and draws as normal.

The controls: ES from 16:00Z to 20:00Z and the whole overnight session carry no dimmed stretch, so
they must show no grey.

## What the dispatching session measured after the code and data report

Run on 2026-10-04 between 14:59Z and 15:04Z, while the second look was out. Each row is a check of a claim
the answer to the operator rests on.

| Claim | Result | Label | Evidence |
|---|---|---|---|
| A dimmed column keeps 45% of its normal colour and takes the rest from the ground colour. A flat fill is drawn for an `empty` column, for a column outside what the engine holds, and for a row outside the texture. | Holds | mechanism | `frontend/src/features/heatmap/engine/HeatmapEngine.ts:100-103`, `:113-116`, `:123-126`, `:158-160` at `0b7558f5` |
| The book loses its confirmed state when the full event queue evicts a book update, and only a snapshot image restores it. | Holds | mechanism | `src/booksmart/feeds/nats_feed.py:1212-1225`; `src/booksmart/feeds/rithmic/order_book.py:213-230`, `:273-293` |
| The repair asks for a new image only when the book has been unseeded for 30 s, no book update was evicted for 10 s, the queue depth is at most 1,000, and 300 s have passed since the last request. | Holds | mechanism | `src/booksmart/feeds/book_reseed.py:62-67`, `:205-226` |
| A stored column is flagged unconfirmed if any sample in its bucket was unseeded or unconfirmed. | Holds | mechanism | `src/booksmart/heatmap/sampler.py:498-502` |
| Stored columns are never rewritten. | Holds | mechanism | `src/booksmart/recorder/batch_writer.py:465-466` |
| Retention is 7 days and compression starts at 12 hours. | Holds | mechanism | `alembic/versions/0035_heatmap_columns.py:84`, `:87` |
| Contrast is the gamma and Exposure is a linear gain, both 1.0 by default, and the settings are kept per product. | Holds, and "per product" is new | mechanism | `frontend/src/store/heatmapSettings.ts:25-28`, `:31-42`, `:85-89` |
| The newest stored trade is the Friday close, so the running processes have had no market event. | Holds: `2026-10-02 21:00:00.00194+00` at database time 14:59:23Z | measured | `select now(), (select max(ts) from public.trades)` |
| NQ was 78.9% dimmed in the cash session of 2026-09-28, before the book repair existed. | Holds: 78.9%, first dimmed column 14:52:08Z, last 19:59:59Z; ES and GC 0.0% | measured | The Q2 predicate over tier 0, 13:30Z to 20:00Z on 2026-09-28 |

Two measurements the report doesn't have.

**Each dimmed stretch starts with 30 seconds of flat fill.** ES and GC, tier 0, 2026-10-02, 12:25Z to
16:00Z, runs of `empty`, `dim`, and `normal`:

| Product | Flat fill (`empty`) | Then dimmed | Dimmed for |
|---|---|---|---|
| ES | 13:30:17 to 13:30:46 (30 s) | 13:30:47 to 14:28:24 | 57.6 min |
| ES | 15:10:51 to 15:11:20 (30 s) | 15:11:21 to 15:12:05 | 45 s |
| ES | 15:14:23 to 15:14:51 (29 s) | 15:14:52 to 15:50:13 | 35.4 min |
| GC | 12:30:32 to 12:31:01 (30 s) | 12:31:02 to 12:59:55 | 28.9 min |
| GC | 13:02:09 to 13:02:39 (31 s) | 13:02:40 to 13:09:38 | 7.0 min |
| GC | 13:31:43 to 13:32:13 (31 s) | 13:32:14 to 14:41:25 | 69.2 min |
| GC | 15:16:42 to 15:17:10 (29 s) | 15:17:11 to 15:50:30 | 33.3 min |

That is the mechanism to the second: an eviction unseeds the book, the column is `empty` for the
30-second wait, and it is dimmed from then until an image arrives. So each band is a thin flat
stripe and then a dimmed stretch.

**A dimmed stretch lasts as long as the queue stays full.** ES on 2026-10-02, `public.system_metrics`,
`component = 'feed'`, five-minute buckets:

| UTC | Queue depth (minimum to maximum) | Events dropped | Columns |
|---|---|---|---|
| 13:20 to 13:29 | 0 to 2,058 | 0 | normal |
| 13:30 to 14:24 | 32,309 to 50,000 (the cap) | 5,119 to 354,238 in every bucket | dimmed since 13:30:47 |
| 14:25 to 14:39 | 109 to 33,523, draining | 0 | normal again at 14:28:25 |
| 14:40 to 15:09 | 0 to 18,517 | 0 | normal |
| 15:10 to 15:49 | 5,892 to 50,000 | 5,482 to 179,538 in every bucket | dimmed since 15:14:52 (and 45 s at 15:11) |
| 15:50 to 15:59 | 0 to 649 | 0 | normal again at 15:50:14 |

The log check of 2026-10-04 in `tasks/book-repair-2026-09-30.md` (LIVE CHECK) found that every
repair request on ES and GC was followed by a seeded image, so on these two products no stretch was
lengthened by a failed request. The stretch ends when the queue drains. The queue being pinned at
its cap through the cash session is what track C of `tasks/heatmap-and-large-trades-2026-10-04.md`
diagnosed and what D622 changes.

**Two things the second look saw that the dim flags don't explain**, checked at 15:06Z while it was
still running:

| What the look saw | What it is | Label | Evidence |
|---|---|---|---|
| A dark line about 3 px wide at axis 22:15 on ES and NQ, and none on GC | The scheduled equity-futures break, 20:15Z to 20:30Z. No trade is stored in it on 2026-10-01 or 2026-10-02 on ES or NQ (GC trades throughout), so the chart has no bars there and the 15 minutes take a few pixels. Of the 960 tier 0 columns from 20:15Z to 20:31Z, ES has 867 `empty` on 2026-10-02 and 873 on 2026-09-29; NQ has 865 and 867; GC has none. So the line is a flat fill, drawn every trading day, and it is older than the book repair. | measured | Trades in five-minute buckets, 20:00Z to 20:45Z, both days; the flag count over the 16 minutes; `src/booksmart/products/base.py:118-120` names the break |
| A fainter band on NQ from axis 09:00, left of the 09:59 dimmed stretch | Not a flag. Every NQ column from 06:00Z to 07:58Z on 2026-10-02 is normal at tiers 0, 2, and 3. Axis 09:00 is 07:00Z, where the LONDON session starts, and the chart's "Session shading" overlay, which the look found ticked, puts a 4.5% grey fill on two sessions: SYDNEY, and LONDON. | The flags are measured. The shading was mechanism when this row was written, and it was then observed in the tab: see "What the tab showed after the look". | The flag count at three tiers; `src/booksmart/websocket/hello.py:14-19`; `frontend/src/features/chart/engine/ChartEngine.ts:1224-1235` |

The first row corrects the prediction. Its ES row for 20:15:46Z to 20:30:15Z and its NQ row for
20:15:34Z to 20:30:05Z named a dimmed stretch, because the runs query tests the two dim bits alone.
Nearly all of those columns carry an `empty` bit as well, and the renderer tests `empty` first
(`renderState.ts:64-67`), so they draw as a flat fill.

## What the tab showed after the look

This session, in the operator's tab, between 15:09Z and 15:13Z. No image was saved; each check takes
a minute to repeat.

| Check | Result |
|---|---|
| Heatmap settings on ES | Contrast 0.75, Exposure 1.00, Hover info off: as first seen |
| Heatmap settings on NQ | Contrast 1.00, Exposure 1.00, Hover info off: as first seen |
| Heatmap settings on GC | Contrast 1.00, Exposure 1.00, Hover info on: as first seen |
| NQ at 1M, the same framing, "Session shading" unticked | The grey veil that starts under the LONDON label at axis 09:00 goes, and the columns there are as dark as the ASIA columns to their left. The session labels go too. The dimmed stretch at 09:59 stays. So the fainter band is the overlay (observed, which replaces "mechanism" in the table above). Ticked again and read back ticked. |
| ES at 15M, zoomed out four steps | Read at once: heat on the right half only, and the empty pane background with the "MARKET CLOSED" watermark on the left. Read ten seconds later: heat across the whole pane. So the look's "no heatmap before 1 Oct 14:45 at 15M" was a view that hadn't finished loading. ES was put back to 1M. |

## Findings

### The vertical marks, by kind

| On screen | Where | What it is | Changes if |
|---|---|---|---|
| A dark section with the heat still visible, sharp edges | New York hours: Friday on ES 15:30 to 16:28 and 17:14 to 17:50 on the axis; on GC four stretches from 14:31 to 17:50; on NQ 09:59 to 10:19, 14:06 to 14:11, and 14:30 to 18:00. Thursday too. | The `unconfirmed` treatment: the stored column says the book lost updates and hasn't had a fresh image, and the renderer keeps 45% of its colour. Each stretch is one episode of the event queue at its cap. | The queue stops overflowing (new columns only), or the draw rule changes (all columns at once) |
| A grey veil over several hours, sharp left edge | Every LONDON session (07:00Z to 13:00Z) and every SYDNEY session (21:00Z to 00:00Z), on every day | The chart's "Session shading" overlay, a 4.5% grey fill. It has nothing to do with the book. The LONDON veil was seen and toggled; the SYDNEY one is read from the source and wasn't looked at. | It is unticked in OVERLAYS, per product, or the fill is no longer drawn over the heatmap |
| A dark line a few pixels wide at axis 22:15 on the two equity products (ES, NQ) | Every trading day | The scheduled equity-futures break. The columns are `empty`, and with no bars the chart gives the 15 minutes a few pixels. | Nothing proposed |
| A dark line at axis 00:00 | Every trading day | The one-hour daily break, the same way | Nothing proposed |
| A dark-grey strip about 25 px wide at the right edge | At the latest bar | The pad between the last bar and the price scale | Nothing proposed |
| No heat for some seconds | After a pan or a zoom-out | The view loading | Track D |

### Why the fixes don't show

| Fix | What it changed | Reaches stored columns | State |
|---|---|---|---|
| D620, 2026-09-30 | The renderer stopped dimming `DIVERGED` columns | Yes, all of them, at the next page load | In force. It removed the grey that the coarser tiers spread across the pane. |
| D621, 2026-09-30 | The feed marks the book unconfirmed when the full queue evicts a book update, and asks for a fresh image once the queue has drained | No. It changes what is written from then on. | In force. Its visible effect IS the dark sections: before it, an eviction left the book wrong with no flag, so a stretch like these was drawn as normal. |
| D622, 2026-10-04 | The feed consumer takes events in batches, so the queue shouldn't reach its cap | No. It changes what is written from then on. | Deployed, and it has processed no market event: the newest stored trade is Friday's close. First data at 22:00Z today, first cash session on Monday. |

So the operator's reading is right for D621 and D622: they apply to new columns only. Nothing on
screen can show D622 yet.

### Whether the stored columns can be recalculated

They can't. A column is a sample of the live book at that second, and the book stream isn't stored:
the bus keeps no history, `mbp_snapshots` holds 2,045 rows of one contract from July, and no script
writes `heatmap_columns` (the code and data report, Q5 and Q6; the writer and the retention were
re-checked here). The flag could be cleared by a database write, but that would call a book trusted
when the feed had recorded that it lost updates, so it isn't offered as an option. The stored
stretches leave by retention: Friday's on about 2026-10-10.

### Options, for the operator

For the dark sections:

| Option | What changes | Takes effect | Cost |
|---|---|---|---|
| 1. Leave the draw rule, verify D622 | Nothing in the product | New sessions have no dark sections if D622 holds; the three stored days leave by 2026-10-10 | The stored days stay dark until then. If D622 doesn't hold, the sections keep coming. |
| 2. Replace the full-column dim with a small marker (a thin strip along the top or bottom of the pane over the same columns) | The renderer, in the frontend only | Every stored column at the next page load after a frontend deploy | The heat in those stretches looks trusted at a glance; the warning is still there but easy to miss |
| 3. Soften the dim (keep more than 45% of the colour) | One constant in the shader | The same | Bands that are fainter and still there, and a warning that says less |
| 4. Stop dimming `unconfirmed` altogether | The render predicate | The same | The chart shows a book the feed knows is incomplete as if it were sound. D620 did this for `DIVERGED` because the rollup spread that flag; here the flag is accurate. |

For the session veil: untick "Session shading" on each product (today, no deploy), or change the
overlay so it keeps the session labels and drops the fill while the heatmap is shown (a frontend
change).

My recommendation, to be recorded as mine if taken (D298): option 1 now, because tonight and Monday
say whether new sections still appear, and that decides how much the draw rule matters. If the look
of the stored and any future stretches still bothers after that, option 2 over 3 and 4, because it
is the only one that removes the bands and keeps the warning. For the veil, drop the fill over the
heatmap and keep the labels. Options 2 to 4 and the veil change are how the chart looks, so they are
the operator's, and each needs a plan and a go in words.

## Questions

For the look: does the grey sit where the table says, on each product; what does it look like up
close; what else is vertical and wrong (blank columns, seams, steps in brightness); how does it
change with zoom; what do earlier sessions show; what does the base contrast do.

For code and data:

- Q1. The predicate, end to end: where the sampler sets and clears `FLAG_UNCONFIRMED`, what the
  shader draws for each of the four treatments, and whether byte 5 is the flag byte.
- Q2. How much of the stored history is dimmed, empty, or missing: per product, per day, per tier.
- Q3. Which heatmap fixes are live, since when, and whether each has processed a market event.
- Q4. Whether a fix changes stored columns or only columns written after it.
- Q5. Whether stored columns can be recalculated: is the raw book stream stored anywhere, and does
  any script rebuild `heatmap_columns`.
- Q6. How long stored columns are kept, and how far back the chart loads.
- Q7. How size maps to colour: the normalisation, the contrast setting's default and range.
