# Why NQ reads FLAG_DIVERGED for the whole cash session

Read-only diagnosis, 2026-09-30, main at `d4c5eadd`. Nothing under `src/`, `config/`, `skills/`, `frontend/`, `scripts/`, compose files or `.env*` was touched, and nothing was written to the database, NATS, the bridge, or a container.

## Verdict

**The NQ book is corrupt, and the flag is telling the truth.** From the first second of the US cash session the NQ event queue (`maxsize=50000`) overflows. On overflow `NatsFeed._enqueue_event` destroys the oldest queued event, which is often an MBP delta, and that includes the size-0 message that would have deleted a level. `OrderBook._set_mbp_level` removes a level only on such a message, so every lost delete leaves a ghost level in the book. Nothing repairs it: the re-seed lever (`book_reseed.ensure_book_seeded`) runs once per market connect, and the book is only ever replaced by an MBP snapshot (type 3) or cleared at the daily feed shutdown (20:15Z). The book then carries bid levels above the ask, up to about 200 points above the market (ghost bid 30724 against an ask of 30522 at 17:00Z), for the rest of the session. `best_bid_ask()` returns the highest BUY key, which is a ghost, so it never equals the BBO and the monitor fires on every sample.

Label: **measured** for the timing, the crossed book and the controls; **mechanism** for "a lost size-0 delta is what leaves the ghost level" (the code path and the 6.06M destroyed MBP events are measured, the identity of one specific lost message is not).

The dispatch's first hypothesis is right in substance and wrong in form. The diverged share does **not** track the overflow counter minute by minute (it stays at 100% for hours after the counter stops rising). It tracks it as cumulative damage: the overflow does the harm once, and the flag then stays on until the book is replaced.

## Phase 0: the record

Grep of `tasks/` for `diverged` against `NQ`: `tasks/heatmap-continuity-2026-09-07.md` P60, P63, P75, P81 and D532 explain the older 18 to 64% RTH rates and a 10% floor on complete tier-0 buckets as a dwell and cadence artefact (dwell timed on the wall clock, NQ samples 20x more often). None of it predicts 99% with a byte-37 mean of 196 to 228. The overflow hypothesis appears only as an untested note in `tasks/heatmap-drop-dim-2026-09-30.md`. So the 09-07 explanation covers the baseline of about 10% and this diagnosis covers the rest.

## What "disagree" means (read before any theory)

- `divergence.py` `BboDivergenceMonitor.check()`: `quote = book.get_bbo()`, `bid, ask = book.best_bid_ask()`; flags when `quote.bid != bid or quote.ask != ask` **exact float equality, no tolerance**, continuously for at least `dwell_ms=100`, and returns 0 while either M8 counter is rising (`get_drop_counts()`: MBP events evicted from the queue, BBO events shed at the door).
- `book.get_bbo()` is the last processed BBOEvent (`main.py` `order_book.update_bbo(event)`). `best_bid_ask()` (`order_book.py`) is `max(BUY prices)` and `min(SELL prices)` over `_levels`, the MBP-built book.
- Tier 0 is the roll-up of 20 samples at 50 ms (NQ). The flag is the OR of the 20; byte 37 is `round(255 * diverged_sources / sources)`. Byte 37 of 245 to 249 (the values seen from 16:10Z) means 96 to 98% of the samples diverged.
- An M8 counter that has stopped rising no longer suppresses. That is the assumption that fails here: M8 treats a book that drifts as one that will come back, and a destroyed delta does not come back.

## Probes and output

### P1. Diverged share against the queue, NQZ6 tier 0, 2026-09-29, 10-minute blocks

Prediction if overflow-per-minute were the cause: the share is high only where `ovf > 0`. Prediction if the flag is a persistent book fault: it stays high after `ovf` returns to 0.

```
with h as (select date_trunc('hour', ts) + floor(extract(minute from ts)/10)*interval '10 min' as b, count(*) n,
  avg(((get_byte(frame,5) & 16)>0)::int)::numeric(5,3) as div_share, avg(get_byte(frame,37)) filter (where (get_byte(frame,5)&16)>0) as b37
  from heatmap_columns where instrument='NQZ6' and tier=0 and ts>='2026-09-29 12:00+00' and ts<'2026-09-30 00:00+00' group by 1),
m as (select date_trunc('hour', time) + floor(extract(minute from time)/10)*interval '10 min' as b,
  max(value) filter (where metric_name='event_queue_depth') as qmax, round(avg(value) filter (where metric_name='event_queue_depth')) as qavg,
  max(value) filter (where metric_name='queue_overflow_drops') - min(value) filter (where metric_name='queue_overflow_drops') as ovf
  from system_metrics where instrument='NQ' and time>='2026-09-29 12:00+00' and time<'2026-09-30 00:00+00' group by 1)
select to_char(h.b,'HH24:MI') t, h.n, h.div_share, round(h.b37) b37, m.qavg, m.qmax, m.ovf from h left join m using (b) order by h.b;
```

Excerpt (full table run; `system_metrics` keys are plain `queue_overflow_drops` and `event_queue_depth` with an `instrument` column, so no dotted-key split applies here):

```
   t   |  n  | div_share | b37 | qavg  |   qmax   |   ovf
 13:00 | 600 |     0.138 |  44 |    22 |      146 |       0
 13:20 | 600 |     0.117 |  36 |    18 |      193 |       0
 13:30 | 597 |     0.961 | 113 | 46085 |    50000 | 1311340
 14:00 | 599 |     0.992 | 152 | 45694 |    50000 |  732387
 14:50 | 600 |     0.992 | 206 | 29773 |    50000 |  214997
 15:00 | 600 |     1.000 | 242 | 20388 |    44658 |    7646
 15:10 | 600 |     1.000 | 247 |  4190 |    20929 |       0
 15:20 | 600 |     1.000 | 246 |   558 |     4315 |       0
 16:10 | 600 |     1.000 | 229 |  6108 |    39240 |       0
 17:20 | 600 |     1.000 | 247 |   104 |     1124 |       0
 18:20 | 600 |     1.000 | 249 |     6 |       58 |       0
 19:30 | 600 |     1.000 | 248 |    90 |      472 |       0
 19:50 | 542 |     0.753 |  86 | 42987 |    50000 |  135460
 20:00 | 587 |     0.882 | 172 | 30626 |    50000 |  633701
 20:10 | 600 |     0.275 | 230 |    33 |      312 |       0
 20:20 | 600 |     0.000 |     |     0 |        0 |       0
 21:00 | 600 |     0.000 |     |    35 |      559 |       0
 23:50 | 600 |     0.002 |  13 |     8 |      111 |       0
```

Reading: the share is about 12% before 13:30 (the known dwell/cadence baseline, 20 sources per bucket), jumps to 96% in the 10 minutes that start at 13:30, and stays at 100% through 20:00 **including blocks with an empty queue and zero overflow** (18:20: mean depth 6, ovf 0, share 1.000). It drops to 0 at 20:20, after the book is cleared at 20:15. The per-minute form of the hypothesis is refuted; the cumulative form is not.

### P2. Onset, to the second (NQZ6, 2026-09-29)

Log `D:\booksmart-data\nq\logs\booksmart.log.1` lines 18057 to 18063:

```
NATS event queue overflow: dropped=3747000 maxsize=50000  2026-09-29T13:30:09.298295Z
NATS event queue overflow: dropped=3748000 maxsize=50000  2026-09-29T13:30:09.402056Z
NATS event queue overflow: dropped=3749000 maxsize=50000  2026-09-29T13:30:09.726781Z
```

Tier-0 frames decoded from `heatmap_columns` (scratch `dvg_onset.py`, header layout from `heatmap/column.py`; a "stale bid" is a bid level more than one price row above the lowest ask level):

```
13:29:59 flags 0x40 b37   0 bidmax 30706.0 askmin 30706.0 stale_bids  0
13:30:00 flags 0x00 b37   0 bidmax 30707.0 askmin 30706.0 stale_bids  0
13:30:10 flags 0x50 b37  85 bidmax 30705.0 askmin 30706.0 stale_bids  0
13:30:13 flags 0x50 b37 113 bidmax 30712.0 askmin 30706.0 stale_bids  1   <- first crossed
13:30:30 flags 0x50 b37 119 bidmax 30724.0 askmin 30694.0 stale_bids 21
13:31:30 flags 0x10 b37 115 bidmax 30724.0 askmin 30666.0 stale_bids 46
13:32:30 flags 0x50 b37  94 bidmax 30724.0 askmin 30655.0 stale_bids 50
```

The first overflow warning (13:30:09) precedes the first diverged column (13:30:10) and the first crossed book (13:30:13) by one to four seconds. (The 40-second `system_metrics` sampler read depth 1073 at 13:30:17 and 50000 at 13:31:06; a single sample can land in a momentary trough.)

### P3. The book is crossed, and the crossing is what the flag reports

Every 30th second of 2026-09-29 12:00 to 22:00Z, tier 0, decoded (scratch `dvg_cross.py`, `dvg_conf.py`). NQ, 10-minute blocks (`div%` is the flag, `crossed%` is a bid level above the lowest ask, `stale_bid` the mean count of such levels, `ex` is bid-max, ask-min, mid of the first sample):

```
13:20  div 0   crossed 0    stale_bid   0.0  ex (30664.0, 30665.0, 30664.5)
13:30  div 100 crossed 100  stale_bid  68.0  ex (30724.0, 30694.0, 30710.25)
14:00  div 100 crossed 100  stale_bid 146.4  ex (30724.0, 30548.0, 30624.0)
16:00  div 90  crossed 100  stale_bid  13.2  ex (30724.0, 30567.0, 30568.5)
18:20  div 100 crossed 100  stale_bid  12.0  ex (30724.0, 30572.0, 30573.25)
19:50  div 100 crossed 100  stale_bid  11.7  ex (30724.0, 30642.0, 30642.75)
20:00  div 80  crossed 100  stale_bid  14.8  ex (30638.0, 30620.0, 30626.5)
20:20  no mid (feed closed)
```

The same ghost bid (30724) sits above the market from 13:30 to 20:00 while the ask walks between 30522 and 30695. The stale-ask counts printed by the script are not meaningful (they count legitimate asks below a ghost bid) and are not used.

Per-sample agreement of the two signals (flag vs crossed book), 2026-09-29, 12:00 to 22:00Z, one frame per minute:

```
NQZ6 n=522 (diverged, crossed): FF 114, FT 3, TF 7, TT 398
ESZ6 n=521                    : FF 497, FT 9, TF 2, TT 13
GCZ6 n=537                    : FF 525, FT 2, TF 1, TT 9
```

NQ: 512 of 522 samples (98%) agree. So a crossed book is the whole story for NQ, not a coincidence.

### P4. The destroyed events are MBP deltas (cumulative since the 09-28 process start, 45 h)

From the last `large_trade.pipeline_observability` line of each container's log (06:24 to 06:26Z 2026-09-30):

```
NQ: queue_overflow_drops 10451273  by_type {"mbp": 6788606, "bbo": 3498571, "trade": 164096}
    dropped_from_queue_by_type {"bbo": 754363, "mbp": 6058148, "trade": 140191}
ES: queue_overflow_drops   633765  dropped_from_queue_by_type {"trade": 37124, "mbp": 300468, "bbo": 52056}
GC: queue_overflow_drops    68337  dropped_from_queue_by_type {"mbp": 41510, "bbo": 9939, "trade": 675}
```

`dropped_from_queue_by_type["mbp"]` counts only events evicted from the head of a full queue (`nats_feed.py` `_enqueue_event`), that is, book updates that were discarded unapplied. NQ lost 6.06 million.

### P5. The control: ES and GC do the same thing when they overflow, and are clean when they don't

ES and GC are clean (0% crossed, flag 0 to 10%) in every block from 12:00 to 19:40Z. Both overflow for the first time at 19:00 to 20:00Z (ES `event_queue_depth` max 50000 in hours 19 and 20, `queue_overflow_drops` +263,989 and +298,009; GC depth 50000 in hours 19 and 20, +45,443 and +12,124). At once:

```
ES 19:50 div 29  crossed 100  stale_bid 10.4      GC 19:50 div 71  crossed 71  stale_bid 13.3
ES 20:00 div 60  crossed 100  stale_bid 11.0      GC 20:00 div 50  crossed 60  stale_bid  3.3
ES 20:20 no mid (cleared 20:15)                   GC 20:10 div  0  crossed  0
```

So the cause is present in ES and GC only when they overflow, and the effect follows it. NQ differs only in overflowing for the whole cash session, from the 13:30 open, instead of for the last ten minutes.

NQ's own control: NQ from 20:20 to 23:59Z, and from 12:00 to 13:20Z, no overflow, 0% crossed, flag 0 to 0.13.

### P6. Ghosts heal only if the price returns, or the book is replaced

- The book clears at the daily feed shutdown: NQ log, 2026-09-29 20:15Z, `order_book` "cleared (reconnection)", "Market feeds disconnected: market_closed".
- 2026-09-25 (NQ, hourly flag share and overflow): hour 14 0.96, hour 15 0.94, hour 16 0.72 (overflow 15.2M), hour 17 0.21 (no overflow), hour 18 0.33 (overflow 63k), hour 19 0.13. A partial heal within the session, consistent with a ghost level being overwritten when a real MBP message touches that price. Not traced to a specific message.

## Ranked hypotheses

Ranked before testing. "Pred." is what each predicts.

| # | Hypothesis | Prediction | Result |
| - | - | - | - |
| 1 | Overflow destroys MBP deltas; ghosts persist; flag stays on (cumulative damage) | Onset within seconds of first overflow; persists after the counter stops; frames show bids above asks; ES/GC show it exactly when they overflow; NQ without overflow is clean | **Confirmed**, P1 to P5 |
| 2 | Per-minute overflow makes the book stale (dispatch form) | Share tracks the counter minute by minute | **Refuted as stated**: 100% at ovf 0 from 15:10 to 19:40 (P1). Replaced by #1 |
| 3 | Tick size or price scale is wrong for NQ in the comparison | NQ would also diverge overnight; the frame would not be internally crossed | **Ruled out**: same code, same tick (0.25), 0 to 0.13 share and 0% crossed overnight (P1, P3); crossing is in the book alone, no BBO involved |
| 4 | BBO stale, or for another contract, or thinned by D594 | Frame mid (from the live BBO) would disagree with the book's touch on both sides | **Ruled out**: the frame mid tracks the book's ask side on NQ (ask-min equals mid within a tick); the only inconsistent levels are extra BUY levels. D594 (`tasks/plan-bbo-sampling-2026-09-22.md`) samples the recorder's `bbo_quotes` rows and does not touch `order_book.update_bbo` |
| 5 | NQ's 20-per-second cadence and the 100 ms dwell (D532) | Would show in tier 0 overnight as well | **Contributes only the ~10 to 13% baseline** (P1, 12:00 to 13:20 and after 20:20), which D532 and P60 already measured; cannot make 99% and is absent after the book is cleared |
| 6 | Something at the cash open other than overflow (option-chain resubscribe, a cash-hours reset) | ES and GC would diverge at 13:30 too | **Ruled out**: ES and GC are 0% crossed at 13:30 (P5); onset follows the first overflow warning by 1 second (P2) |

## Root cause

**Measured:** NQ overflows its 50,000-event queue from 13:30:09Z on 2026-09-29 (log), the tier-0 book is crossed from 13:30:13 (frames) and stays crossed until the 20:15Z clear, and the flag equals the crossed state in 98% of NQ samples. NQ lost 6.06M MBP events from the queue over 45 hours.

**Mechanism:** an evicted MBP delta is never re-sent. `_set_mbp_level` deletes a level only on a size-0 message for that exact price, so a lost delete leaves the level for good; a snapshot is the only thing that replaces the levels and none arrives mid-session. M8's suppression only covers the time the counters are rising, and the book does not recover when they stop.

**Why NQ:** it overflows for the whole session. Why it overflows was not re-measured here. The record already ties overflow to the event loop stalling (`tasks/plan-bbo-sampling-2026-09-22.md`: `flush_ms_bbo_quotes` 53,949 ms at 14:56Z on the product's event loop; `tasks/feed-lag-2026-09-22.md` finding 2) and to NQ's message volume (not re-checked here). This log shows a monitoring alert at 20:08Z on 09-29 that the bridge "cannot keep up" (NQ log line 29369).

**Two things worth knowing beyond the flag:**

1. The corrupt book is not only in the heatmap. `order_book` is the shared book: the liquidity, absorption, refill and level-reaction indicators read it. On 09-29 the NQ book carried 12 to 150 bid levels above the market for seven hours.
2. The dim is doing its job. `tasks/heatmap-drop-dim-2026-09-30.md` option A (stop dimming `FLAG_DIVERGED`) draws NQ's ghost walls undimmed. That was ruled by the operator, so this is not a recommendation to reverse it, but the chart it un-dims is wrong on NQ for the whole session, not merely unconfirmed.

Not measured: ghost levels that sit **below** the touch (a cancelled bid or ask deeper in the book) cannot be seen by the crossing test or by the BBO comparison; they probably exist in the same numbers and would draw as walls too. A specific lost delete was not matched to a specific ghost, because MBP messages are not stored (`public.mbp_snapshots` holds 2,045 rows, all written on 2026-07-08 in the 46 minutes after 12:21Z, none for 2026-09-29).

## Proposed fix (not applied)

The fix has two independent parts. The first is the repair and the second is the cause.

**Part 1, repair the book after it has been damaged** (recommended, small, load-independent):

1. `src/booksmart/feeds/nats_feed.py`, `_enqueue_event`, in the branch that pops `dropped_event`: when `dropped_event` is an `OrderBookSnapshot`, call `self.order_book.mark_unseeded()` (the feed already calls it at lines 504 and 993). This states what M8's first counter already measures: the book no longer equals the exchange's.
2. `src/booksmart/feeds/book_reseed.py` and its starter `_start_book_reseed` in `src/booksmart/main.py`: today `ensure_book_seeded` runs once per market connect and returns early on `is_seeded()`. Make it re-armable: a loop that, while the book is unseeded **and** the queue depth is under a threshold and the M8 MBP counter has stopped rising for a few seconds, publishes `{"action": "reseed", ...}` on `rithmic.command` (the existing command) and waits for the seed flag, with a backoff between attempts. A snapshot (`update_type == 3`) already replaces every level in `replace_mbp_levels`. This is the only step that clears ghosts on both sides of the touch.
3. Optional invariant as a second trigger, catching causes other than eviction: a book whose `best_bid_ask()` has bid greater than ask for more than the dwell is corrupt by definition; `BboDivergenceMonitor` (or the feed) requests the same re-seed. It sees only crossing ghosts, so it is a backstop and not a substitute for step 1.

Consequences to plan for: while unseeded the sampler already writes `FLAG_UNSEEDED` and `FLAG_UNCONFIRMED` (`sampler.py` `sample()`), and the frontend treats those as a render state, so during an overflow NQ's columns would flag as unconfirmed instead of diverged; whether the chart blanks or dims there is a treatment decision for the operator. The reseed command cycles the market-data subscription, which the module docstring notes head-of-line blocks `rithmic.command`, and a re-seed requested while the queue is full can lose its own snapshot, hence the queue-depth gate and the retry. This is a change that touches the live feed and the bridge command path, so it needs the plan, red-then-green and the STOP-condition review; `BaseFeed`/`BaseOptionsFeed` are not touched.

**Part 2, remove the cause**: stop NQ overflowing. Out of scope of this diagnosis and already the subject of the feed-lag work (D592, D594, `tasks/feed-lag-2026-09-22.md`); the new fact from here is that every overflow is permanent book damage, not a transient, which raises its priority above what a "lateness" framing gave it. Options to weigh in that work: keep MBP out of the evict-oldest policy (evict a BBO or trade instead, which is state-free for the book), give the book its own consumer so the recorder's flush stalls cannot back it up, or reduce per-event work in `process_feed` for MBP (`heatmap.on_book_update` and `level_reaction_monitor.on_book` run per event).

## Premises used (label, evidence, date)

| Claim | Label | Evidence | Date |
| - | - | - | - |
| NQ diverged share 12% before 13:30, 96% from 13:30, 100% to 20:00, 0% after 20:20 | measured | P1 | 2026-09-30 |
| First overflow warning 13:30:09.298Z, first diverged column 13:30:10, first crossed book 13:30:13 | measured | P2 | 2026-09-30 |
| NQ book carries bid levels above the ask (ghost bid 30724 from 13:30 to 20:00) | measured | P3 | 2026-09-30 |
| Flag equals crossed book in 98% of NQ samples | measured | P3 | 2026-09-30 |
| ES and GC are clean until they overflow at 19:50Z, then crossed | measured | P5 | 2026-09-30 |
| NQ evicted 6,058,148 MBP events from the queue since the 09-28 start | measured | P4 | 2026-09-30 |
| A lost size-0 MBP delta leaves the level in the book permanently | mechanism | `order_book.py` `_set_mbp_level` (delete only on size <= 0); no periodic snapshot (`book_reseed` runs once per connect) | 2026-09-30 |
| M8 suppression ends when counters stop rising | mechanism | `divergence.py` `_counters_rising`, `check` | 2026-09-30 |
| Why NQ overflows all session | not measured, and it matters | Record only (`tasks/feed-lag-2026-09-22.md`, D594 plan) | 2026-09-30 |

## Side observation (not chased)

Frame mids appeared to lag the `trades` and `bbo_quotes` tables (which carry exchange timestamps) by about 4 to 6 minutes on ES (observed during the session; the comparison numbers were not preserved, so treat the size as approximate and re-measure before relying on it). It would match the feed-lateness record (`tasks/feed-lag-2026-09-22.md`), and it changes none of the results above, because the crossing is an internal property of the book. Not diagnosed here.

## Reproduction

Scratch scripts (decoders for the BKH2 frame, header layout `<4sBBHHHQiHHiHHBBH`, entries at offset 40): `dvg_decode.py`, `dvg_cross.py`, `dvg_conf.py`, `dvg_onset.py` in the session scratchpad. Log source: `D:\booksmart-data\nq\logs\booksmart.log.1`. `docs/` is gitignored, so this file needs a `!docs/nq-rth-divergence-2026-09-30.md` line to be tracked.
