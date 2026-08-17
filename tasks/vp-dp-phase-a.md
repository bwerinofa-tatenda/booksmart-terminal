# VP/DP Phase A progress log (V1 to V6)

The spec is `docs/vp-dp-sprint-plan.md` and it is not restated here. This file is the progress log
that `AGENTS.md` requires for multi-step work, plus the one measurement V1 asks to be recorded
before it ships.

**Why this is the work in front of us.** `docs/implementation-order-2026-08-15.md` tier 3 is "the
largest block of ready work with no decision outstanding", and it is scheduled precisely for the
state we are in: every remaining row of the persistence plan (tier 4) is blocked on an operator
item, so tier 3 is what runs in the meantime. The build order inside tier 3 is ruled and is not
ours to change: VP/DP Phase A, then the whole gutter redesign, then VP/DP Phase B.

---

STATUS: V1's pre-change measurement is TAKEN. No code has changed yet.

LAST UPDATED: 2026-08-17.

DONE (committed, newest first, each line with its sha):
      (this commit)
               The V1 bucket-count measurement below, and the two "not measured and it matters"
               claims in the sprint plan repaired at the claim rather than restated.

NEXT: V1's red test. Two of them, per the work item:
      (1) a case in the existing tracker test module asserting
          `get_state()["price_buckets"] == snapshot(...)["price_buckets"]` for a tracker fed three
          known trades, failing on `KeyError`;
      (2) a serializer test asserting the emitted payload carries the buckets with all four fields
          for a non-empty profile, failing on the missing key.
      Both committed ALONE, before any implementation, so the red state is in git history.
      Then the change: `get_state()` gains `price_buckets` built by a private helper that
      `snapshot()` also calls, so the two cannot drift, and `serialize_volume_profile_state`
      passes it through.
      Mutation that proves the guard: have the helper emit `{price, volume}` only; the serializer
      test must fail on the missing `buy_volume`.
      Verify: `PYTHONPATH=src python -m pytest tests -q` and `python -m ruff check src scripts tests`.

DECIDED:
- **V1 is implemented at `xhigh`**, per the sprint plan §9. It touches the live emission path:
  `serialize_volume_profile_state` feeds `volume_profile_ws_loop` (`main.py:5184-5198`), which
  broadcasts to every connected client every 30 s on all three products, so a malformed payload
  breaks the VOLUME_PROFILE frame for every consumer including the POC and VAH lines that work
  today. Everything else in Phase A is frontend render and store code at `high`.
- **The bucket shape on the wire is `{price, volume, buy_volume, sell_volume}`**, which is VD8 and
  is not reopened here. It is what `snapshot()` writes, what `history_api.py:416-429` ships and what
  `parseBuckets` in `useStructureHistory.ts:89-100` already reads.

OPEN:
- **The drawn profile will be coarse, and that is a design fact the operator may want before V6
  draws it.** See the measurement below: a full ES session is about 10 to 17 bars and its widest
  recorded day is 45. This is not a defect and nothing here changes it; the bin grid is
  `cluster_ticks x tick_size` and is the operator's (`docs/feature-requests-operator-workflow.md:116-127`).
  It is recorded because "what the band looks like" is a decision whose product is a human-read
  design, not a coding call.

---

## The V1 pre-change measurement, taken 2026-08-17

The sprint plan carries a claim in two places, §2.7 and §5.3, that **the bucket count on a full
uninterrupted ES or NQ session is not measured and it matters**, because it sets the byte cost of
putting the buckets on the live wire every 30 seconds. The work item requires the measurement before
the change. This is it.

Taken against the production database from inside the running stack. `price_buckets` is already
`jsonb`, so the plan's `::jsonb` cast is dropped; the database is `booksmart`, not `booksmart_data`.

```powershell
docker compose --env-file .env.prod -p booksmart exec -T timescaledb `
  psql -U booksmart -d booksmart -c `
  "select instrument, count(*) as days, min(date), max(date),
          max(jsonb_array_length(price_buckets)) as max_buckets,
          round(avg(jsonb_array_length(price_buckets))) as avg_buckets
     from volume_profile_snapshots group by instrument order by instrument;"
```

| Instrument | sessions | first | last | max buckets | mean buckets |
|---|---|---|---|---|---|
| ESU6 | 19 | 2026-07-20 | 2026-08-14 | **45** | 17 |
| NQU6 | 18 | 2026-07-20 | 2026-08-14 | **66** | 27 |
| GCZ6 | 8 | 2026-08-04 | 2026-08-14 | **77** | 39 |
| GCQ6 | 26 | 2026-06-05 | 2026-08-03 | **84** | 41 |

The newest fully traded session, 2026-08-14, reads ES 10 buckets on 586,990 lots, NQ 17 on 271,184
and GC 44 on 100,885. 2026-08-13 is a broken day on all three (2, 3 and 3 buckets on a tenth of the
volume) and is not read as a session.

**The byte cost, measured rather than estimated**, since the column stores the JSON the wire would
carry:

```
select instrument, date, jsonb_array_length(price_buckets) as buckets,
       octet_length(price_buckets::text) as json_bytes
  from volume_profile_snapshots order by jsonb_array_length(price_buckets) desc limit 5;
```

| Instrument | date | buckets | JSON bytes |
|---|---|---|---|
| GCQ6 | 2026-06-17 | 84 | **6,207** |
| GCQ6 | 2026-06-24 | 79 | 5,904 |
| GCZ6 | 2026-08-05 | 77 | 5,643 |
| GCZ6 | 2026-08-07 | 73 | 5,409 |
| GCQ6 | 2026-06-18 | 66 | 4,915 |

**The claim is discharged and the answer is that the byte cost is not a constraint.** The worst
profile ever recorded on any product is 6,207 bytes, which is 2.5% of `PAGE_BYTE_BUDGET = 240 * 1024`,
every 30 seconds per product. The plan's estimate of "roughly 3 to 4 KB" for GC's 41 buckets was
right and the extrapolation was conservative.

⚠️ **The direction of the surprise is worth naming, because the plan predicted the opposite.** §2.7
recorded ES at 13 buckets and NQ at 24 on sessions only 37.6% and 46.6% covered, and reasoned that
the full-session figures were therefore unknown and probably higher. They are **lower**: ES means 17
across nineteen sessions and NQ means 27 across eighteen, so the truncated figures were already
close to the full ones. The bucket count is set by the session's price RANGE against a fixed bin
grid, not by how much of the session was captured, and a truncated session usually covers most of
the day's range anyway. So coverage was the wrong variable to worry about.

**What that leaves as the real consequence, and it is a drawing question rather than a wire
question.** ES's grid is 16 ticks = 4.00 points, so a typical ES session is a profile of about ten
to seventeen bars. GC's is $2.00 and gives forty. A band drawn at ES's resolution will look blocky
next to the same band on GC. Nothing in V1 to V6 changes the grid and nothing should; it is carried
in OPEN above so V6 does not meet it as a surprise.
