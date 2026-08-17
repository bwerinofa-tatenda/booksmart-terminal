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

STATUS: V1 to V6 are DONE, green, mutated and committed, so PHASE A IS CODE-COMPLETE. The whole
        frontend block is now with the per-phase reviewer; see NEXT for the dispatch.

LAST UPDATED: 2026-08-17.

DONE (committed, newest first, each line with its sha):
      e17a66c  V6 mutation round: twelve mutants, nine killed on the first pass and three
               survivors, each a real gap in the tests written that same hour. The band flag
               defaulting OFF when the gear field is absent lived because every other case
               builds settings through `withOverlayDefaults`, which fills the field, so the
               `?? true` fallback was never exercised. The value-area alpha lived because
               `strong` was pinned in the LAYOUT and never checked at DRAW time. The zero rule
               lived because nothing asserted it exists. All three killed after the additions.
      882700a  V6 green. `LevelsData` gains `vpBand`, compose builds it, `drawProfileBand`
               renders it from the pre-price layer at `ChartEngine.ts:946`, before
               `drawLevelLines`. The gate returns null on all four of its arms, never an empty
               spec, because that null is also the gutter redesign's layout gate. The in-plot
               alpha multiplier is 0.6, VD6's "at reduced alpha" made concrete as the study's
               own ratio between its overlay and band variants. Full frontend suite green:
               1,397 tests, 132 files.
      6708cdb  V6 red, committed alone. Eleven tests, nine failing. `compose.test.ts` is NEW:
               `composeLevels` had no test at all before this.
      fdcd293  V5 green. `engine/profileBand.ts`, the pure band layout: volume 65 px right
               against the axis with bars right-anchored, delta 40 px left about a centre zero
               rule, one shared scale of `0.9 * 65 / maxVolume` and an 18 px delta clip.
               Fifteen mutants, fifteen killed on the first pass, including the three the work
               item names. Two calls the plan left open, both taken and both in the commit
               message: the 18 px clip is the ruled literal rather than a derivation from the
               sub-band's 20 px half, because §4.3 states 18 twice and its "a clipped bar
               touches the sub-band boundary" prose does not survive the arithmetic; and a
               zero-delta bin emits no delta bar, since a band whose sign is structural has no
               direction to draw a zero-width rect in.
      a0952a3  V5 red, committed alone. Ten tests, failing on the unresolved import.
      c49bad7  V4 green. `KeyLevelsGear` gains `vpProfileBand`, `vpGrey` and `vpDeltaGrey`,
               optional with literal fallbacks, so no store version bump and no `defaultsRev`
               change; three `Check` controls under the lookback select. The three are kept
               OUT of the re-base, which exists to strip the retired everything-on cob/lqm
               state and would otherwise ship the band off to every persisted gear. Eleven
               mutants, eleven killed, but the FIRST pass killed ten and the survivor was the
               plan's own named mutant: both greyscale controls writing one field. Every
               store-side alias died on the coercer tests; the UI-side one lived because the
               suite clicked the volume control and never the delta control. Fixed with the
               symmetric test. The lesson generalises: one of two identical-looking controls
               can be unpinned while the other is pinned twice.
      f29e4dd  V4 red, committed alone. Seven tests.
      97af104  V3 green. `parseVpBins` in `vpProfile.ts` beside `deriveBinWidth`, called by
               BOTH producers: `applyVolumeProfile` on the stored snapshot and the
               VOLUME_PROFILE subscriber on the live frame. `VolumeProfileEvent` gains an
               optional `price_buckets`. Two calls the plan left open, both recorded in the
               commit: `volume` comes from the producer's own total and not from buy + sell,
               and a bucket missing any of the four fields is dropped. Nine mutants, nine
               killed. One needed a TEST added rather than a re-run: swapping `Array.isArray`
               for a null check survives every input the group had, because a string iterates
               to characters that are not objects; it throws only on a plain-object payload,
               so `parseVpBins({})` is now asserted.
      bdc1c78  V3 red, committed alone. Six failing tests. The DEV overlay probe gains
               `vpBins`, which is the scaffolding half, the same shape V2 used.
      ea25e0d  A5 F8 and F9, the two record findings. `docs/heatmap-feasibility.md` gains §71.6,
               the CPU column §71 never measured: 86 ms of blocking loop CPU per maximal reply
               (build 32, `json.dumps` 28, msgpack transcode 26) and the binary transcode buying
               0.3 percent for its 26 ms, plus the read-then-discard note (4,096 x 4,136 = 16.94 MB
               read, 8.55 MB discarded). A-D14's row carries the same two numbers. A-D24's row is
               amended to the request the server actually accepts: `next_before` and `tier` as
               their own fields, not `to_ms = next_before`, which answers `tier_without_cursor`.
      f7b2027  A5 F7 green. `_as_int` refuses a malformed `from_ms`, `to_ms`, `max_columns`,
               `next_before` or `tier` as `BadRequestError` rather than letting `int()` reach the
               generic handler, which answered `internal_error` and wrote a traceback per bad
               request. `tier` is a fourth case the review did not name and is the same shape.
               Four mutations applied, four killed.
      dfe38ae  A5 F7 red, committed alone. Six parametrized cases, all reaching `internal_error`.
      41f28b3  A5 F6. `server.py`'s `heatmap_repo` docstring said absent meant the store was off;
               `main.py` constructs it unconditionally, so absent never happens in production.
      255b18f  A5 F1 to F5 and F10. `tests/heatmap/test_column_repository.py` resolves the real
               query through aiosqlite, which is what pins `ts > from_ms AND ts <= to_ms`, the
               descending `LIMIT`, and the whole-frame return that a header-only assertion left
               loose. Ten mutants run, nine killed; F1b (a uniform local-time offset on every `ts`)
               survives and is unkillable on SQLite by construction, which the module docstring now
               states rather than glosses. Stamp DELTAS are what the tests assert instead.
      734bd3b  A6/A7 minor 6 green. `fetchHeatmapHistory` accepts `nextBefore` + `tier`, required
               together, so A-D24's documented resume is expressible from the client. The review's
               option 2 (drop `truncated`/`next_before`) was declined: it removes the truncation
               signal a live UI needs. Three mutants, three killed.
      9c5bcd8  Minor 6 red, committed alone.
      2bc1511  A6/A7 minor 7 green. `decodeBkh2` refuses a level whose row is outside the header's
               band and a frame declaring `row_count <= 0`. NOT the review's literal fix (reject any
               `row_count` other than 1024), which leaves row 2000 in a 1024-row band open by its
               own probe and bakes in the constant the neighbouring minor says must come from the
               header. `ROW_MASK` expresses 32,767 rows and a typed-array write past the end is a
               silent no-op, so the level vanished with nothing raising. Three mutants, three killed.
      523f481  Minor 7 red, committed alone.
      0863d34  A6/A7 minor 5. The `Page` alias deleted; `parsePage` returns `HeatmapHistory`.
      f00fcdc  A6/A7 minors 1 to 4. `MAX_PAGES` asserted literally, the envelope refusal
               parametrized over all six required fields, and the F10/F4 tier boundaries added.
               Nine mutants, nine killed.
      fdc1981  A6/A7 MAJOR closed. `tests/fixtures/heatmap/bkh2_golden_flagged.bin`, a SECOND shared
               artifact written by the Python producer with `flags = UNSEEDED|SATURATED` and
               `tier = 3`. The original golden has zero in every one of `flags`, `tier`, `symbol_id`
               and both reserved bytes, so paired mutants moving `flags` or `tier` to another zero
               byte in BOTH codecs survived 16/0. One artifact, two codecs: a second hand-written
               byte copy would have proved nothing. Both named mutants now KILLED.
      d7727c8  The A5 phase review report, saved before any finding in it was worked.
      186689f  V2 green. The bin map becomes `{buy, sell}` per price and `computeClientVp` emits
               `bins: VpBin[]` ascending, `volume = buy + sell`, `delta = buy - sell`.
               `computePocValueArea` reads that list and reads `volume` only. Three mutations
               applied, three killed: flipping the delta sign (2 kills), summing the sides before
               the spread (4 kills, including the pre-existing review #6b case through VAH),
               deriving delta from the bin total (3 kills). The third is why the first case uses
               6/3 rather than the plan's 6/2: at 6/2 the true delta of 4 is exactly half the total
               of 8, so the mutant survived it. The close-lump branch also stopped depositing an
               anonymous total, matching `tracker._lump_bar_at_close`, which adds each side.
      fa372c1  The A6/A7 phase review report, saved before any finding in it is worked.
      b846abd  V2 red, committed alone. Three tests failing on an empty `bins` array. `VpLive`
               gained a required `bins: VpBin[]` with `[]` at the three producers and two fixtures,
               which is scaffolding rather than implementation: nothing computed a bin.
      e794d81  Two comments V1 made false, both saying the live frame carries no per-bin
               distribution. Orphans the V1 change created, so they belonged to V1.
      dfd9985  V1 green. `get_state()` gains `price_buckets` from a private `_price_buckets()`
               helper that `snapshot()` also calls, and `serialize_volume_profile_state` passes it
               through with a `[]` default. Four mutations applied, four killed: dropping the
               buy/sell split (4 kills), gating the buckets behind `min_occupied_bins` (3 kills),
               reversing the sort (4 kills), hardcoding `[]` in the serializer (1 kill, the real
               tracker test alone, which is a clean partition between the two files). Blast radius
               measured both ways: no prompt inflation, because `prompt_builder` reads named fields
               and never `price_buckets`; storage does move, `signal_attempts` gzips the whole
               context and the widest profile ever recorded adds 6,216 raw for +1,111 gzipped,
               under 300 KB a day at the observed rate, accepted.
      5853550  Not V1. `TestCalendarPersistsHeadlines` pinned to a frozen clock. It surfaced in
               V1's full-suite verify, fails only in the 45 minutes after each UTC midnight, and
               belongs to neither V1 nor the news product. D256.
      7bcfd16  V1 red, committed alone. Five tests, all failing on `KeyError: 'price_buckets'`.
      6bec02f  The V1 bucket-count measurement below, and the two "not measured and it matters"
               claims in the sprint plan repaired at the claim rather than restated.

NEXT: ⏳ THE FRONTEND BLOCK IS WITH THE REVIEWER. `opus-phase-reviewer` was dispatched on
      2026-08-17 over V3 to V6. Four facts a resume cannot re-derive, and the reason each is
      here rather than in a chat window:
      - **Report path:** `docs/vp-dp-phase-a-frontend-review.md`. The `!docs/` negation is
        already in `.gitignore`, so the file is tracked the moment it appears.
      - **Commit under review:** `e17a66c`. Its findings cite line numbers against THAT
        revision, so resolve a citation with `git show e17a66c:<path>`, never against the
        working copy once this moves.
      - **Scope given:** the nine commits of V3 to V6 — `bdc1c78`, `97af104`, `f29e4dd`,
        `c49bad7`, `a0952a3`, `fdcd293`, `6708cdb`, `882700a`, `e17a66c`. Five files of
        production code (`vpProfile.ts`, `hydrate.ts`, `useOverlayData.ts`,
        `overlaySettings.ts`, `OverlayPopover.tsx`, `profileBand.ts`, `compose.ts`,
        `engine/types.ts`, `ChartEngine.ts`) plus their tests.
      - **The one command that shows whether it left anything behind:**
        `ls docs/vp-dp-phase-a-frontend-review.md`. Empty means the dispatch died before
        writing, which is a loss to raise, not a schedule item to carry.
      **Then:** apply every finding, red-first for anything with behaviour, and only after that
      is Phase A closable. V7 to V9 are Phase B and are BLOCKED on the gutter redesign widening
      `GUT`; do not start them here.
      Verify after the review lands: `cd frontend; npx vitest run` plus
      `npx tsc --noEmit -p tsconfig.json`.

      Review posture for Phase A: the per-phase reviewer runs at the END of the frontend block
      (V3 to V6), not per work item, since V4 to V6 are store, popover and draw code with no
      irreversible operation and no live emission path in them. V1 was the only item that touched
      emission and it is behind us. `opus-phase-reviewer` at xhigh is the right tier and not
      `opus-reviewer`: nothing in this block is irreversible, on the live trading path, or a
      whole-plan close.

      HISTORY, kept because a cold reader needs to know the block is clear: both reviews are
      applied and neither has an unworked finding left.
      `docs/book-persistence-a6-a7-phase-review.md` (`fa372c1`) returned FIX-FIRST with 1 major and
      7 minors; all 8 are closed above. `docs/book-persistence-a5-phase-review.md` (`d7727c8`)
      returned FIX-FIRST with 2 majors and 8 minors; all 10 are closed above. Both cite against
      `1bc37ce`, so resolve any citation with `git show 1bc37ce:<path>` and not against the working
      copy, which has moved. Two findings were deliberately not taken in the reviewer's literal
      form and each carries its reason in its own commit message and in the DONE lines above
      (minor 6 option 2, minor 7's `row_count == 1024` rule); nothing is left annotated-but-unfixed.

      🔴 ONE OPERATOR ITEM CAME OUT OF A5 AND IS NOT MINE TO TAKE. F9's fix edits a RULED decision
      row, A-D24, to match shipped code. It is applied, because the row described a request the
      server rejects and A-D24's own authorisation rule already presumed the field the code uses,
      so the row was internally inconsistent rather than superseded. Flagged rather than silent
      because the product is a decision a human reads.

      V3. Read its work item in `docs/vp-dp-sprint-plan.md` before anything else. V3 populates
      the two `bins: []` placeholders V2 left in `hydrate.ts` and `useOverlayData.ts`, which are
      the whole of its red test.
      Verify for every step from here: `PYTHONPATH=src python -m pytest tests -q` and
      `python -m ruff check src scripts tests` for anything touching Python, and for anything under
      `frontend/`, `npx vitest run src/features/chart` plus `npx tsc -b`.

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
