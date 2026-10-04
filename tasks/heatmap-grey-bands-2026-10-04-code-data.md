```
STATUS: COMPLETE. Q1 to Q7 answered; handed back to the dispatching session.
LAST UPDATED: 2026-10-04T14:52:29Z (pasted from [DateTime]::UtcNow)
REVISION: code read at 0b7558f588cfd237822521c864689292252dbeba (main). Every file:line below is against that sha. HEAD at the first command of the resumed run was 1eb06ac5c6e55df635162019c06c99fc7e63cded (a tasks-only commit on top).
TOOLS: PowerShell, Read, Grep. Database through `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart` (reads only).
DONE: Q1 to Q7.
OPEN:
  1. NQ on 2026-09-28 stored 78.9% of its cash session as UNCONFIRMED, before D621 existed. Cause not established; competing explanations exist (needs opus-diagnoser if the operator wants it).
  2. ES carries about 1 point more UNSEEDED or NO_MID than GC on the same days (5.2 to 5.4% against 4.1 to 4.3% of tier 0); not explained.
  3. D622's own effect is unmeasured: no market event has reached the running process yet.
  4. Whether the operator's grey is `empty`, the right-edge pad, or the `unconfirmed` dim is for the look leg.
  5. `RECORDER_MBP_ENABLED` can't be read (it is in `.env.prod`). The measurement that stands in for it is in Q5.
  6. One line seen in the NQ log, unrelated to the book: `websocket.heat_evictions ... state=started` at 14:13:32Z (a WebSocket client's heat queue evicting). Not followed.
```

# Heatmap grey bands: code and data half

## Summary table

| Q | Answer | Label | Evidence |
|---|---|---|---|
| Q1 | Byte 5 is the flag byte. A column is dimmed (`unconfirmed`) when any sample in its bucket was unseeded or unconfirmed. The only flat grey fills are `empty` (UNSEEDED or NO_MID) and the outside-the-ring or right-edge pad; `unconfirmed` is the heat colours at 45% contrast, not a fill. | mechanism | `column.py:44,189`, `sampler.py:179-188,499-502`, `renderState.ts:60-68`, `HeatmapEngine.ts:119-126,158` |
| Q2 | Stored cash-session UNCONFIRMED on 10-02 is ES 24.0%, GC 26.3%, NQ 36.4% at tier 0. Missing columns are under 0.4% a day. UNSEEDED or NO_MID is about 5% a day (the one-hour break) plus whole closed days. Coarser tiers dim a little more. | measured | Queries in Q2 |
| Q3 | All three heatmap fixes are in the running images and the served bundle. D622 has processed no market event (last stored trade 2026-10-02 21:00:00Z, zero `pipeline_observability` lines); D621 has had none to react to either. D620 is the only one visible on a stored column. | measured and mechanism | Q3 |
| Q4 | Stored columns never change: the writer is insert-only. D620 changes how old columns are drawn (client side); D621 and D622 change only columns written after the process start. | mechanism | `batch_writer.py:465-466`, `renderState.ts` |
| Q5 | There is no recompute. The raw book stream is stored nowhere usable (no JetStream, MBP recorder not writing since 2026-07-08, bridge persists nothing), and no script rebuilds `heatmap_columns`. | measured and mechanism | Q5 |
| Q6 | Stored columns are kept 7 days; the oldest is 2026-09-27 05:26:58Z. The 10-02 cash session stays reachable until about 2026-10-10 05:29Z. The chart loads at most 2,400 columns, so a day view is a coarse tier. | measured and mechanism | Q6 |
| Q7 | `t = pow(clamp(size / ref * exposure, 0, 1), gamma)`. Defaults exposure 1.0 and gamma 1.0; ranges 0.25 to 4.0 and 0.2 to 3.0. `ref` is a ring-wide median of the per-column p99. | mechanism | Q7 |

Contradictions with "what is already established": see the end.

## Q1. The predicate, end to end

### Q1a. Byte 5 is the flag byte (mechanism)

The header is packed with `struct.Struct("<4sBBHHHQiHHiHHBBH")` (`src/booksmart/heatmap/column.py:44`). The first field is the 4-byte magic (bytes 0 to 3), the next `B` is the version (byte 4), and the next `B` is `flags` (byte 5). `encode_column` packs `MAGIC, VERSION, flags, ...` in that order (`column.py:189-190`), and `decode_header` unpacks `magic, version, flags, ...` the same way (`column.py:199-203`). So `get_byte(frame, 5)` is the flag byte. A header-only frame (no mid) ORs `FLAG_NO_MID` into it (`column.py:159`).

Flag values (`column.py:29-36`): RESYNC 0x01, UNSEEDED 0x02, SATURATED 0x04, SUSPECT 0x08, DIVERGED 0x10, UNCONFIRMED 0x20, PARTIAL 0x40, NO_MID 0x80. These match the frontend constants named in the brief.

### Q1b. When the sampler sets and clears `FLAG_UNCONFIRMED` (mechanism)

The sampler does not own the flag; it reads the order book's seed state once per sample.

1. `ColumnSampler.sample` reads `state = self._book.seed_state()` and sets `FLAG_UNSEEDED` for `SeedState.UNSEEDED`, `FLAG_UNCONFIRMED` for `SeedState.UNCONFIRMED` (`sampler.py:179-188`). That flag word goes on the live wire frame.
2. `seed_state()` (`feeds/rithmic/order_book.py:213-230`) is derived on every call, never latched:
   - `SEEDED` if `_seeded` is true.
   - Otherwise `UNSEEDED` while the time since `mark_unseeded()` is under `SEED_WAIT_SECONDS`, which is 30.0 (`order_book.py:46`).
   - Otherwise `UNCONFIRMED`. So a book that has lost its image for 30 seconds or more is UNCONFIRMED until an image arrives.
3. What sets `_seeded = False` (calls to `mark_unseeded()`):
   - A subscribe: `nats_feed.py:509-510`.
   - A bridge restart resubscribe: `nats_feed.py:1035-1036`.
   - An MBP clear or no-book control message: `order_book.py:270`.
   - `clear()` on reconnect: `order_book.py:204`.
   - **A queue overflow that evicts an MBP snapshot or delta from the head of the event queue while the book is seeded**: `nats_feed.py:1212-1225`. This is the busy-hours case. It marks only the transition, so the 30 s clock starts at the first eviction.
4. What clears it: only an MBP `SNAPSHOT` image. `replace_mbp_levels` sets `_seeded = True`, `_unseeded_since = None` in the snapshot branch only (`order_book.py:273-293`); the comment there says a delta cannot say the book is complete. No amount of time or quiet clears it. The next image comes from a `reseed` command to the bridge.
5. D621 (book repair): `feeds/book_reseed.py:179-259` (`repair_book_seed`), started once per market connect by `main.py:2283-2329` (`_start_book_repair`). It watches the book. Once the book has been seeded at least once (`armed`), has been unseeded for 30 s, has had no MBP eviction for 10 s (`_REPAIR_SETTLE_S`), the queue depth is at most 1,000 (`_REPAIR_MAX_DEPTH`), and the spacing since the last attempt has passed, it publishes a `reseed` command on `rithmic.command` and polls for the image. Spacing is 300 s after a success and doubles after each failure up to 1,800 s; the cap is 20 attempts per connection (`book_reseed.py:62-67`, `:252-259`). So a stretch dimmed by an overflow ends only when the queue has stopped overflowing for 10 s, has drained, and the bridge delivers a fresh image; while the queue keeps overflowing the repair never fires and the stretch continues. Repair is gated by `settings.book_reseed_enabled` (`main.py:2302`).

### Q1c. How the flags reach the coarser tiers (mechanism)

One loop feeds all five tiers (periods 1, 4, 16, 64, 256 s; `sampler.py:44`). Each open bucket keeps the list of seed states it saw (`_TierState.seen_states`, `sampler.py:52-77`, appended at `:446`) and ORs a set of "monotone" flags (`sampler.py:49`, `:445`): RESYNC, SATURATED, SUSPECT, DIVERGED. At close, `_pack_tier` (`sampler.py:472-515`) applies:

| Flag | Rule across a bucket | Source |
|---|---|---|
| UNSEEDED (0x02) | set only if EVERY sample in the bucket was UNSEEDED | `sampler.py:499-500` |
| UNCONFIRMED (0x20) | set if ANY sample was UNSEEDED or UNCONFIRMED, and not all were UNSEEDED | `sampler.py:501-502` |
| SATURATED, SUSPECT, DIVERGED, RESYNC | OR | `sampler.py:49`, `:445` |
| PARTIAL (0x40) | recomputed: bucket had fewer samples than expected | `sampler.py:481-482` |
| NO_MID (0x80) | set by `encode_column` when the last contributing mid is None | `sampler.py:447-450`, `column.py:157-161` |

Two consequences, both from the code. First, the stored rollup uses a looser rule than the live frame: the live frame is flagged UNCONFIRMED only after 30 s unseeded, but a stored column is flagged UNCONFIRMED if even one sample in its bucket was unseeded. Second, the rule is "any", so the coarse tiers widen a dim: one unseeded second inside a 256 s bucket dims the whole 256 s column. The measured size of that widening is in Q2.

NQ samples at 50 ms (compose sets `HEATMAP_SAMPLE_INTERVAL_MS: "50"` on NQ only, `docker-compose.yml:224`), so one tier-0 NQ row rolls up 20 samples; ES and GC sample at 1 s.

### Q1d. What each treatment paints (mechanism)

`columnTreatment` (`frontend/src/features/heatmap/engine/renderState.ts:60-68`): hole is `scar`; flags with UNSEEDED or NO_MID is `empty`; flags with UNCONFIRMED or SUSPECT is `unconfirmed`; else `normal`. The fragment shader is in `HeatmapEngine.ts:50-163`. Colours are in `engine/palettes.ts:65-76` (dark mode; light mode in brackets).

| Treatment | What the shader does | Colour (dark mode, RGB 0 to 1) | Source |
|---|---|---|---|
| `normal` | ramp colour of `t`; `ground` where size is 0 | ground (0.02, 0.02, 0.03), near black | `HeatmapEngine.ts:157`, `palettes.ts:67` |
| `unconfirmed` | the normal colour mixed 45% toward `ground`: `mix(uGround, colour, 0.45)`. The book is drawn, at 45% of its contrast, so a bright band reads as a darker, muted band | derived from the ramp | `HeatmapEngine.ts:158-160` |
| `empty` | flat `uUnseeded` fill, book not read | (0.13, 0.13, 0.16), a dark grey (light mode (0.90, 0.90, 0.92)) | `HeatmapEngine.ts:123-126`, `palettes.ts:68` |
| `scar` | flat `uScar` fill | (0.34, 0.06, 0.12), a dark red-maroon (light mode pink) | `HeatmapEngine.ts:119-122`, `palettes.ts:69` |
| outside the ring or outside the texture rows | also `uUnseeded`, the same flat grey as `empty` | (0.13, 0.13, 0.16) | `HeatmapEngine.ts:100-103`, `:113-116` |

### Q1e. Two more grey sources that are not flags (mechanism)

- **The right-edge pad.** When the chart is at live, the empty slots after the newest bar are covered by the engine and drawn, so those pixels take the flat `uUnseeded` grey (`frontend/src/features/heatmap/chart/heatRegions.ts:47-54` and `:64-67`: "The pad is drawn, because the engine has to cover those pixels with something"). This is a grey vertical section at the right edge of every live chart, and it moves with the clock.
- **The ring capacity.** The engine ring holds `RING_CAPACITY = 2400` columns (`engine/ring.ts:23`); columns older than `oldestDrawable()` are not drawable and the left side is the outside-the-ring fill, the same grey (`columnBudget.ts:20-28`: "a pane whose left edge silently goes blank").

### Q1f. Which of these could be "a grey vertical section"

The only flat greys are the `empty` fill, the outside-the-ring fill, and the pad: all the same (0.13, 0.13, 0.16). `unconfirmed` is not grey; it is the same heat colours at 45% contrast, which on a mostly dark chart can look grey, but it is a dimmed picture and not a fill. `scar` is maroon. Which of these the operator sees is for the look leg to say (mechanism plus inference). The stored-flag side is Q2: on a trading day `empty` is about 5% of tier 0, which is the one-hour break plus a few seconds, while `unconfirmed` is up to 36% of the cash session.

## Q2. How much of the stored history is dimmed, empty, or missing

Window of the stored data: tier 0 starts at 2026-09-27 05:26:58Z and runs to the present (the retention horizon, Q6). "Trade date" below is `(ts + 2 hours)::date`, so a day runs 22:00Z to 22:00Z and matches the chart axis day boundary. Cash session is 13:30Z to 20:00Z, 23,400 one-second slots, used for all three products so the columns compare.

Definitions applied to byte 5 of `frame`, read once per row (see the detoast trap below):

- **unconfirmed** (dimmed): `(flags & 130) = 0` and `(flags & 40) <> 0`, that is not UNSEEDED, not NO_MID, and UNCONFIRMED or SUSPECT set. This is the render predicate (`renderState.ts:60-68`), not one flag. Measured SUSPECT is 0.0% everywhere (the earlier spec), so this is UNCONFIRMED.
- **empty** (flat grey): `(flags & 130) <> 0`.
- **normal**: everything else (DIVERGED and PARTIAL draw as normal, `renderState.ts` and D620).

Query, tier 0 (the per-day table; the cash columns are the same predicates restricted to the window above):

```sql
set timezone='UTC';
-- flags read once in a subselect with OFFSET 0 so get_byte() does not detoast the compressed frame per use
select instrument, td, count(*) stored,
  round(100.0*count(*) filter (where (f&130)=0 and (f&40)<>0)/count(*),1) pct_unconf,
  round(100.0*count(*) filter (where (f&130)<>0)/count(*),1) pct_empty,
  count(*) filter (where cash) cash_n,
  round(100.0*count(*) filter (where cash and (f&130)=0 and (f&40)<>0)/nullif(count(*) filter (where cash),0),1) cash_unconf,
  round(100.0*count(*) filter (where cash and (f&130)<>0)/nullif(count(*) filter (where cash),0),1) cash_empty
from (select instrument, ((ts + interval '2 hours')::date) td, get_byte(frame,5) f,
        (ts::time >= '13:30' and ts::time < '20:00') cash
      from public.heatmap_columns where tier = 0 and instrument in ('ESZ6','NQZ6','GCZ6') offset 0) s
group by 1,2 order by 1,2;
```

### Q2a. Tier 0, trading days (measured)

An unbroken day is 86,400 one-second columns. The first and last rows of each product are partial days.

| Product | Trade date | Stored | Missing of 86,400 | Unconfirmed, whole day | Empty, whole day | Cash unconfirmed | Cash empty |
|---|---|---|---|---|---|---|---|
| ES | 09-28 Mon | 86,273 | 127 | 0.1% | 5.2% | 0.0% | 0.0% |
| ES | 09-29 Tue | 86,175 | 225 | 0.1% | 5.2% | 0.0% | 0.0% |
| ES | 09-30 Wed | 86,336 | 64 | 0.5% | 5.3% | 1.4% | 0.1% |
| ES | 10-01 Thu | 86,373 | 27 | 3.6% | 5.4% | 12.9% | 1.2% |
| ES | 10-02 Fri | 86,392 | 8 | 6.6% | 5.2% | 24.0% | 0.4% |
| GC | 09-28 Mon | 86,249 | 151 | 0.0% | 4.2% | 0.0% | 0.0% |
| GC | 09-29 Tue | 86,266 | 134 | 0.0% | 4.1% | 0.0% | 0.0% |
| GC | 09-30 Wed | 86,354 | 46 | 0.3% | 4.2% | 0.0% | 0.0% |
| GC | 10-01 Thu | 86,383 | 17 | 0.0% | 4.1% | 0.0% | 0.0% |
| GC | 10-02 Fri | 86,393 | 7 | 9.6% | 4.3% | 26.3% | 0.3% |
| NQ | 09-28 Mon | 86,263 | 137 | 22.5% | 5.2% | 78.9% | 0.1% |
| NQ | 09-29 Tue | 86,297 | 103 | 1.3% | 5.1% | 0.5% | 0.1% |
| NQ | 09-30 Wed | 86,289 | 111 | 8.6% | 5.5% | 18.0% | 0.7% |
| NQ | 10-01 Thu | 86,097 | 303 | 9.6% | 5.3% | 24.3% | 0.4% |
| NQ | 10-02 Fri | 86,114 | 286 | 15.8% | 5.3% | 36.4% | 0.4% |

Closed days (market shut, the sampler still stores): ES, GC and NQ on Sunday 09-27 (from 05:26:59Z), Saturday 10-03 (10,878 to 10,885 rows to 07:46Z), and Sunday 10-04 so far (33,394 rows to 14:46:51Z) are 100.0% `empty` and 0 unconfirmed. These are the NO_MID columns of a shut market, and they draw as the flat grey.

Reading the table:

- The 5% `empty` on a trading day is the one-hour break: about 3,600 to 4,700 of 86,400 columns, on every product and every day, stored as NO_MID. It is the same size every day, so it is not the day-to-day change.
- Unconfirmed in the cash session rose on ES from 0.0% (09-28, 09-29) to 12.9% (10-01) to 24.0% (10-02), and on NQ from 0.5% (09-29) to 18.0%, 24.3%, 36.4%. GC was 0.0% until 10-02 (26.3%). The rise starts on 09-30 and 10-01, the day D621 was committed (Q3); D621's unseed on eviction is a new way to set the flag, so a rise from that date is what the mechanism predicts (inference, not a controlled measurement).
- Missing columns are at most 303 of 86,400 (0.35%) on any day, so gaps are not what is on screen.

### Q2b. Tiers 1 to 4 (measured)

Same predicates, tiers 1, 3 and 4 over 09-29 to 10-02, tier 2 over all days. The question is how much a coarser tier widens a dim, because a zoomed-out chart draws these tiers (Q6). Cash-session unconfirmed, by tier:

| Product, date | Tier 0 (1 s) | Tier 1 (4 s) | Tier 2 (16 s) | Tier 3 (64 s) | Tier 4 (256 s) |
|---|---|---|---|---|---|
| ES 10-01 | 12.9% | 13.2% | 14.0% | 15.9% | 20.9% |
| ES 10-02 | 24.0% | 24.1% | 24.5% | 25.5% | 27.2% |
| GC 10-02 | 26.3% | 26.4% | 26.6% | 27.4% | 28.3% |
| NQ 09-30 | 18.0% | 18.3% | 18.9% | 20.8% | 23.9% |
| NQ 10-01 | 24.3% | 25.1% | 25.4% | 26.0% | 27.5% |
| NQ 10-02 | 36.4% | 37.1% | 37.5% | 38.4% | 40.2% |

The widening is real and grows with the bucket (ES 10-01 goes from 12.9% to 20.9% at tier 4), but it is 1 to 8 points. It does not explain the grey: the dimmed share at every tier is mostly the dimmed share at tier 0.

The tier-2 query (the other tiers have the same shape with `tier in (1,3,4)`):

```sql
select instrument, td, count(*) stored,
 round(100.0*count(*) filter (where (f&130)=0 and (f&40)<>0)/count(*),1) pct_unconf,
 round(100.0*count(*) filter (where (f&130)<>0)/count(*),1) pct_empty,
 count(*) filter (where cash) cash_n,
 round(100.0*count(*) filter (where cash and (f&130)=0 and (f&40)<>0)/nullif(count(*) filter (where cash),0),1) cash_unconf
from (select instrument, ((ts + interval '2 hours')::date) td, get_byte(frame,5) f,
        (ts::time >= '13:30' and ts::time < '20:00') cash
      from public.heatmap_columns where tier=2 and instrument in ('ESZ6','NQZ6','GCZ6') offset 0) s
group by 1,2 order by 1,2;
```

At tier 2 a full day is 5,400 columns. Stored per day is 5,391 to 5,400, so the tiers have the same sub-0.4% loss as tier 0.

### Q2c. The detoast trap (measured, a method note)

My first Q2 query ran past 10 minutes because `get_byte(frame, 5)` appeared several times in the select list and Timescale detoasts a compressed frame for each call. I cancelled my own backend (`pg_cancel_backend`), and the rerun with the flag read once in a subselect with `offset 0` took 27 s at tier 0 and under 4 s at tier 2.

## Q3. Which heatmap fixes are live, since when, and have they processed a market event

| Fix | Commit | What it changes | Live where | Has it processed a market event |
|---|---|---|---|---|
| D620 | `e6103758` (2026-09-30 08:31+02) | `FLAG_DIVERGED` no longer dims; the client draws it as normal | Client bundle. The served bundle is built from `023585cf`, and `e6103758` is an ancestor of it (`git merge-base --is-ancestor`, exit 0). `frontend/dist/index.html` was written 2026-10-04T11:36:14Z. | Yes, in the sense that it acts on every stored column the chart draws. It changes the picture of stored DIVERGED columns as soon as the page is loaded. |
| D621 | `23f60ef4`, `7f536b80`, `ca71e1b7` (2026-09-30 09:3x+02) | Overflow unseeds the book; a loop re-requests the image once the queue drains | In the image built 2026-10-04T09:46:57Z (all three are ancestors of `023585cf`; no `src`, `alembic`, `scripts`, `Dockerfile` or `pyproject.toml` commit after the image time, empty `git log --since`). The three products started 2026-10-04T11:36:43Z, so this code is running. | No in this process. See below. |
| D622 | `d72b0042`, `53ad7a9e` (2026-10-04 11:19+02) | The feed consumer takes events in batches of 256 or 10 ms, no Task per event | Same image, same start time | No. See below. |

Evidence that nothing market has reached the running process (measured):

```sql
select max(ts) newest, count(*) filter (where ts > now() - interval '3 hours') last3h from public.trades;
-- newest 2026-10-02 21:00:00.00194+00, last3h 0   (db now 2026-10-04 14:51:15Z)
```

The products started at 11:36:43Z on Sunday, with the market shut. The newest stored trade is 2026-10-02 21:00:00Z, the Friday close, and none arrived in the last three hours. The product logs since 11:36:43Z (506 lines GC, 467 ES, 402 NQ, captured to the scratchpad) hold zero `pipeline_observability` lines (`main.py:6586-6594` logs it at most once a minute while trades flow), and no `evict`, `overflow`, `mark_unseeded`, `book_seed` or `reseed` line. The one hit in the NQ log is `websocket.heat_evictions`, a WebSocket client eviction, not the book (OPEN 6).

What the live process has done is write columns: tier 0 now runs to 14:51:15Z, all of them `empty` on this closed Sunday (Q2a). So D621 and D622 have not been tested by a trading session yet; the first live proof is Sunday's reopen and Monday's session. That the stored 10-02 dim is not touched by either is Q4.

## Q4. Does a fix change stored columns, or only columns written after it

| Fix | Effect on stored columns | Label | Evidence |
|---|---|---|---|
| D620 | Changes how stored DIVERGED columns are drawn. The bytes are unchanged; the client predicate decides. | mechanism | `renderState.ts` (`UNCONFIRMED_FLAGS` no longer holds DIVERGED); `work-inventory.md` D620: "the stored record is unchanged" |
| D621 | None. It prevents unseeded stretches in new data and shortens them. | mechanism | `nats_feed.py:1212-1225`, `book_reseed.py:179-259` |
| D622 | None. It changes how fast events are consumed, so it only affects columns written after the process start. | mechanism | `nats_feed.py` `stream_batched`, `work-inventory.md` D622 |

The reason a stored column can't be changed is the writer: the `heatmap_columns` insert is `on_conflict_do_nothing` (`recorder/batch_writer.py:465-466`), so a second write for the same key is dropped, and nothing in `src` updates a row. The table is a Timescale hypertable (6 hour chunks, compressed after 12 hours, `alembic/versions/0035_heatmap_columns.py:84`), so a stored row is also compressed after 12 hours. So only the client-side D620 is visible on the 10-02 session; the dim on Friday's session is UNCONFIRMED, which D620 does not touch.

## Q5. Can stored columns be recalculated

No. Each source of a possible recompute, checked:

| Source | Finding | Label | Evidence |
|---|---|---|---|
| NATS | Core NATS only, no JetStream; the service has no stream and no store. `deploy/nats-server.conf` holds only `max_payload` and `write_deadline`. | mechanism | `docker-compose.yml:294-304`, `deploy/nats-server.conf`, `deploy/docker-compose.caddy.yml:29-30` (ports reset; I did not probe NATS) |
| Recorder MBP | Off by default (`recorder_mbp_enabled=False`, `config.py:467`); when on it keeps one message per 1 s bucket and only the top 10 levels (`capture.py:344-354`, `:467-473`). The table `public.mbp_snapshots` holds 2,045 rows, all GCQ6, all on 2026-07-08 (12:21:47Z to 13:07:29Z), nothing since. So it was on for 46 minutes three months ago and has not written since. | measured | `select instrument, min(ts), max(ts), count(*) from public.mbp_snapshots group by 1` returns GCQ6, 2026-07-08, 2,045 |
| Bridge | The C# bridge writes a health file and replays history; it persists no book stream. | mechanism | Grep of `services/rithmic-bridge/src/*.cs` for file-write and spool patterns finds only the health touch and history replay |
| `public.trades` | Holds trades (permanently holey in RTH, per memory), but a trade table has no book, and the heatmap is the book. | mechanism | the sampler reads the `OrderBook` (`sampler.py:179`) |
| A rebuild script | None. `heatmap_columns` is written only by the live sampler path through `batch_writer`; nothing under `scripts/` reads `heatmap_columns` or the book to write it. | mechanism | `batch_writer.py:89,465-466`, Grep of `scripts/` and `src/` for `heatmap_columns`: the only readers under `scripts/` are `heatmap_flag_survey.sql`, `heatmap_band_distance.py` and `probe_heatmap_weekend.py`, and the only writer in `src/` is `batch_writer.py` |

Even where `mbp_snapshots` held data it would not rebuild a column: it is top-10, one a second, and it carries no seed state, so a rebuild could produce an image of the book but not the seed state the dim comes from. The seed state is a property of the live process and was not recorded.

So the answer to the operator's second question is in two parts. The fixes do apply to new data only (D621, D622), and old data can't be recalculated because the input is gone; the exception is D620, which acts on old data at draw time. The 10-02 dim stays as it was written until retention removes it.

## Q6. Retention, and how far back the chart loads

| Fact | Value | Label | Evidence |
|---|---|---|---|
| Retention | 7 days. The migration sets it, and so does the startup policy | mechanism | `alembic/versions/0035_heatmap_columns.py:87`, `main.py:1263-1284` (`_retention_policy_targets`) |
| Oldest stored column, by tier | tier 0 2026-09-27 05:26:58Z; tier 1 05:27:00Z; tier 2 05:27:12Z; tier 3 05:27:28Z; tier 4 05:30:40Z | measured | `select tier, min(ts), max(ts), count(*) from public.heatmap_columns group by tier` at db time 2026-10-04 14:51:15Z |
| Rows by tier | 1,606,583; 401,900; 100,496; 25,128; 6,285 (tiers 0 to 4) | measured | same query |
| When the 10-02 cash session expires | about 2026-10-10 05:29Z for its open (the horizon sits 7 days behind the present, and the present horizon is 09-27 05:29Z) | inference from the two rows above | the oldest column is 7 days and 9 hours before db now |
| The chart's column budget | at most 2,400 (`MAX_COLUMNS = min(4096, RING_CAPACITY)`), from the plot width in device pixels, floor 200 | mechanism | `columnBudget.ts:17-28,40-48`, `ring.ts:23` |
| The server's tier choice | the smallest tier whose column count `span / period` fits the budget | mechanism | `repository.py:64-74` |

The rule `span / period <= max_columns` at a 2,400 budget picks tier 0 for spans up to 40 minutes, tier 1 up to 2.7 hours, tier 2 up to 10.7 hours, tier 3 up to 42.7 hours, tier 4 beyond (arithmetic on `TIER_SECONDS = 1, 4, 16, 64, 256`). So a view of a whole session is tier 2 or 3, and a view of two sessions is tier 3 or 4: the coarse tiers where the "any sample" rule widens a dim by up to 8 points (Q2b). A viewer who zooms out sees more dim than the 1-second data holds, a little more.

The window the chart asks for is the visible range plus the pad (`chart/useChartHeatmap.ts` fetch region, `heatRegions.ts:64-67`); how far back a user can scroll is set by retention (7 days) and by the 2,400 slot ring, whichever is shorter at the tier chosen.

## Q7. How size maps to colour

Mechanism, from `HeatmapEngine.ts`:

- `t = pow(clamp(size / ref * exposure, 0, 1), gamma)`, then the palette ramp of `t`.
- `ref` is the ring-wide median of the per-column `scale_ref`, with a 15% hysteresis (it moves only when the new median differs from the held one by more than 15%), computed every 20 columns over the drawable range, excluding NO_BAND columns (`HeatmapEngine.ts:40` `REF_EVERY_COLUMNS = 20`; `:439-485`, specifically `:476-484`; `ring.ts:179-189`). A column's own `scale_ref` (header bytes 26 and 27) is the p99 of its levels over 60 s, recomputed every 10 s (`sampler.py:372-406`).
- A bin's value is the MAX of the levels in it.
- Defaults: `exposure 1.0`, `gamma 1.0`, palette `thermal` (`frontend/src/store/heatmapSettings.ts:31-42`). Ranges: exposure 0.25 to 4.0, gamma 0.2 to 3.0 (`:80-81`). The volume filter is off by default, at 20% or 50 contracts when on.

What follows at the defaults: by definition of a p99 reference, about 1% of levels are at or above `ref` and draw at the top of the ramp, and a level at the median size draws near the bottom. I measured about 0.1 along the ramp for the median level earlier in this task, but the query is not preserved in my record and I have not re-run it, so treat 0.1 as observed, not measured. Because `ref` is a ring-wide median of per-column p99s, a quiet stretch in a busy ring draws dimmer than it would on its own scale, which is a second way a stretch can look "grey" that is not a flag.

## Things this run adds to "what is already established"

None of the established facts is contradicted. Additions and corrections:

1. **`mbp_snapshots` is not empty.** It holds 2,045 GCQ6 rows from one 46-minute capture on 2026-07-08. I had planned to cite it as an empty table. It is old, GC only, top 10 levels, and has no seed state, so it does not change Q5.
2. **Two grey sources that are not flags**: the right-edge pad and the outside-the-ring fill (Q1e).
3. **Closed days are 100% `empty`.** The Sunday and Saturday columns are NO_MID flat grey by design. Anything scrolled to a weekend is grey from the sampler, not a fault.
4. **A trading day carries 5% `empty` at tier 0**, the one-hour break, on every product, every day. That is a grey vertical section at the same clock time daily.
5. **Spec P4 is now measured**: byte 5 is the flag byte (Q1a).
6. **NQ on 09-28 was 78.9% unconfirmed in the cash session, before D621.** The record's picture of unconfirmed as an overflow effect starting on 09-30 does not fit that day. Cause not established (OPEN 1).
