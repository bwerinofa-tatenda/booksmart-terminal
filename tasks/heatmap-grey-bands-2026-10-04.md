# Heatmap grey bands: what they are, and why the fixes don't show

```
STATUS: INVESTIGATING, read-only. Two legs are running. No product code changes here; a fix needs its own plan and a go in words.
LAST UPDATED: 2026-10-04T14:37:49Z (pasted), by the dispatching session
DONE: the render predicate read (P1); the dimmed stretches of 2026-10-02 listed from the stored flags (P2), which is the prediction the look is checked against.
NEXT: TWO LEGS ARE RUNNING, both read-only, dispatched together between 14:33:35Z (this file's first write) and 14:36:33Z (the code and data leg's first write to its report).
  1. The look: a `general-purpose` leg with `model` set to Sonnet (no defined agent carries the browser tools, so it is a built-in type and inherits this session's effort, which the operator set to xhigh at about 14:20Z). It uses the operator's logged-in Chrome tab at `https://localhost/` and keeps it open. Report path: `tasks/heatmap-grey-bands-2026-10-04-look.md`. It reads the running site (bundle `index-UOWLGZti.js`, built from `023585cf`) and cites no source lines. Scope: where the grey sections are on ES, NQ, and GC against the prediction below, what they look like at three zoom levels, earlier sessions, and one contrast change that it restores. Left anything: `ls tasks/heatmap-grey-bands-2026-10-04-look.md`.
  2. Code and data: `sonnet-investigator` (Sonnet 5.5 at high). Report path: `tasks/heatmap-grey-bands-2026-10-04-code-data.md`. It reads commit `0b7558f5` and the database. Scope: questions Q1 to Q7 below; no write to the database, no edit but its report. Left anything: `ls tasks/heatmap-grey-bands-2026-10-04-code-data.md`.
  When both return: match the look against the prediction, then answer the operator's three questions in a table with the options for a fix. The options are design input, so they go back to the operator.
DECIDED:
- Two Sonnet legs, not one Opus diagnosis: both halves are fact-finding (what is on screen, what the code and the table say). The cause of the queue overflow was diagnosed already (track C of `tasks/heatmap-and-large-trades-2026-10-04.md`). If the code and data leg ends on a choice among causes, it stops with OPEN "needs `opus-diagnoser`".
- The prediction is written before the look (`diagnose`, measurement branch), and it queries the render predicate, not one flag (`tasks/lessons.md`, 2026-09-08).
- The look may change the heatmap contrast once and must restore it. The operator named zoom and shift "etc"; I read contrast as a chart operation of the same kind. It reads no browser storage, because the session token may live there.
OPEN:
- Everything in "Questions" until the legs return.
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
