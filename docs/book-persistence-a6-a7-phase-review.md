# A6 + A7 phase review (book-persistence plan)

```
STATUS: complete
LAST UPDATED: all eight findings written up with their measurements; verdict, cull and the clean list are on disk. Final check closed: no size cap anywhere in frontend/src/services/ws.
CHECKED: bkh2.ts, joinColumns.ts, fetchHeatmapHistory.ts, bkh2.test.ts, fetchHeatmapHistory.test.ts (all at the anchor; working copy verified byte-identical to it). Server oracle: src/booksmart/heatmap/repository.py, column.py, sampler.py, src/booksmart/websocket/server.py:1373-1376 and :1140-1188. Client seam: frontend/src/services/ws/rpc.ts, ConnectionManager.ts:188-193, worker.ts, codec.ts, lib/guard.ts. Plan: tasks/book-persistence-plan.md A6 (:5070-5114), A7 (:5116-5148), A-D24 (:3893), A-D9 (:3878), A-D17 (:3886), NEXT block (:840-931).
CONFIRMED: 8 findings, 1 major and 7 minor. 36 mutants applied for real in an anchor sandbox; 11 survived, 5 of them equivalent. Suite green 16/16, tsc -b exit 0, check:no-legacy-client CLEAN.
OUTSTANDING: nothing. Everything below is on disk.
```

**Anchor revision: `1bc37ce`.** Every line number below is resolved with
`git show 1bc37ce:<path>`. Verified once at the start: `git diff 1bc37ce HEAD --
frontend/src/features/heatmap/ src/booksmart/heatmap/` is empty and
`git status --porcelain frontend/src/features/heatmap/` is empty, so the working copy
and the anchor are the same bytes for every reviewed path.

Subject: A6 (`b2d0be3` RED, `c1949ba` GREEN) and A7 (`07238cd` RED, `745ec71` GREEN),
the BKH2 TypeScript decoder, `joinColumns` and `fetchHeatmapHistory`, all under
`frontend/src/features/heatmap/`.

Out of scope by the task: A7 step 3 (renderer, canvas, texture offset, POC Phase 3 by
A-D31), the plan document's own bookkeeping, the Python backend beyond reading it as the
contract oracle, and whether the plan should exist.

---

## Verdict

**FIX-FIRST.** One major, seven minors. A PASS is no blocker and no major (D252), and the
major is not met. There is no live defect in the shipped code: everything found is either
a guard that no mutation kills, or an interface shape that is redundant or unusable. No
escalation to the final gate: this phase is frontend-only, touches no irreversible
operation, no emission path and no live trading surface.

**Cull: 19 raw candidates -> 8 verified -> 9 refuted, 2 merged.**

---

## How the mutants were run

A mutation sandbox rather than an argument. `git archive 1bc37ce frontend
tests/fixtures/heatmap` extracted into the session scratchpad, with
`frontend/node_modules` supplied as a directory junction to the real tree, so nothing in
the repository was written to. The sandbox reproduces the phase's own figure before any
mutation: `npx vitest run src/features/heatmap` gives **2 files, 16 tests, 16 passed**.
Each mutant is applied to the sandbox copy, the suite is run with the JSON reporter, and
the file is reverted. 36 mutants in three rounds. The harness and the sandbox live in the
scratchpad and are not in the repo.

---

## Findings

### [major] frontend/src/features/heatmap/bkh2.test.ts:129 - the golden fixture cannot license the builder for any header field whose golden value is zero, and `flags` is one of them

**Problem.** The file's own docstring (`bkh2.test.ts:20-23`) and the plan's NEXT block
(`tasks/book-persistence-plan.md:846-848`) both state that the first test closes a named
hazard: *"Without that check the builder and the decoder could agree on the same wrong
offsets and every assertion below would pass against them."* Measured, it closes that
hazard only for the header fields the golden fixture happens to carry as non-zero. The
golden frame has `flags = 0`, `tier = 0`, `symbol_id = 0`, `reserved0 = 0` and
`reserved1 = 0`, so moving any of those to any other zero-valued byte leaves
`packFrame(GOLDEN_SPEC)` byte-identical to `GOLDEN` and the licensing test green.

**Measured, not argued.** Two paired mutants, each editing the builder and the decoder
together, which is the exact scenario the docstring poses:

- **P3** - `bkh2.test.ts:79` writes `flags` at offset 37 instead of 5, and `bkh2.ts:75`
  reads `getUint8(37)` instead of `getUint8(5)`: **SURVIVED, 16 passed / 0 failed.**
- **P4** - the same swap for `tier` (builder offset 36 -> 37, decoder `getUint8(36)` ->
  `getUint8(37)`): **SURVIVED, 16 passed / 0 failed.**

The licensing check does have discriminating power, and I ran the controls rather than
assuming it: **P1** (builder writes `scale_ref + 1`) and **P2** (builder writes `mid_tick`
at offset 30 instead of 28) are both **killed, 15/1, and the failing test is exactly
`packs the golden fixture byte for byte, which is what licenses the builder`.** So
`toEqual` really does compare the bytes. The gap is not the assertion, it is the fixture's
content.

**Why it is wrong rather than merely incomplete.** After P3, the two codecs are silently
incompatible: `column.py:42` packs `flags` into byte 5, the mutated TypeScript reads byte
37, and every stored frame decodes with `flags = 0`. That erases UNSEEDED, NO_MID,
SATURATED, PARTIAL, SUSPECT and DIVERGED at once. UNSEEDED is the bit POC D10's render
rule keys on, and A-D19 exists specifically so that bit travels with the frame; A-D10
chose `base_tick = 0` and `scale_ref = 1` on a header-only frame precisely so that
"a decoder that ignores the flag still cannot produce a plausible-looking picture", which
is a defence that assumes the flag itself is read from the right byte. Nothing mechanical
in this repository establishes that today. The only cross-language artifact is the one
golden file, and success criterion 4 rests entirely on it ("one artifact, two codecs").
For `flags` that artifact carries no information.

Note what this is not: the current decoder is **correct**. I checked
`struct.Struct("<4sBBHIQiHHiHHBBH")` offset by offset against `bkh2.ts:73-86` and all
twelve fields agree. The defect is that the phase's stated mechanism does not demonstrate
it, on the one field where a silent drift would be worst, and this repository's recorded
lesson is that two green reviewed tests once encoded the very bug they guarded.

**The honest counter-argument, so it can be down-graded knowingly.** Nine of the twelve
header fields are licensed (version, epoch_ms, base_tick, row_count, scale_ref, mid_tick,
level_count, dropped, source_count are all non-zero in the golden frame), and of the three
that are not, `symbol_id` is dead by A-D9 ("written 0 always", no producer anywhere) and
the frame's `tier` is redundant with the reply envelope's. So the live exposure narrows to
`flags`. If the operator reads one unlicensed field as a minor, that is defensible; I grade
it major because `flags` is the header field with the largest blast radius and because
this is the phase's own headline mechanism failing on it.

**Smallest fix.** One more shared fixture, written by `column.py` and read by both codecs'
golden tests: `tests/fixtures/heatmap/bkh2_golden_flagged.bin` with a non-zero `flags`
(for example `FLAG_UNSEEDED | FLAG_SATURATED` = 0x06), a non-zero `tier` (3) and a
non-zero `symbol_id` if one is ever produced. One `it` in `bkh2.test.ts` decoding it and
asserting `flags` and `tier`, and the matching assertion on the Python side. That restores
success criterion 4 over the whole header rather than over nine twelfths of it. It touches
A1's fixture directory, which is outside A6's file list but inside A6's own success
criterion.

---

### [minor] frontend/src/features/heatmap/bkh2.ts:66 - the `byteLength` half of the DataView guard changes behaviour and no test pins it

**Problem.** `new DataView(frame.buffer, frame.byteOffset, frame.byteLength)` carries two
arguments and A6's ninth test (`bkh2.test.ts:240`) was added to pin the first one. It pins
only the first one.

**Measured.** **M1** - drop `byteLength`, leaving `new DataView(frame.buffer,
frame.byteOffset)`: **SURVIVED, 16/0.** **M2** - drop both: killed 15/1 by the ninth test.
So the offset is guarded and the length is not.

**Why it is wrong.** The length argument is not decoration; it is what makes the decoder
refuse a frame that claims more entries than it holds. Measured with a scratch probe
against the real module: a frame whose `level_count` is 4 while only 2 entries are present,
handed in as `padded.subarray(0, inner.length)` of a larger buffer, throws
`RangeError: Offset is outside the bounds of the DataView` with the code as it stands, and
with M1 applied it throws **nothing** and decodes two bytes of neighbouring padding as a
level. That is silent corruption on a truncated frame, which is exactly the failure class
the `dropped`/band work elsewhere in this plan is careful about.

A second mutant on the same seam also survives: **P8** - ignore `header.level_count` and
walk `(byteLength - HEADER_SIZE) / ENTRY_SIZE` entries instead: **SURVIVED, 16/0.** Every
frame in the suite is exactly `HEADER_SIZE + level_count * ENTRY_SIZE` bytes long, so no
test distinguishes "read what the header says" from "read to the end of the frame". The
two mutants together say the payload-length seam is unpinned in both directions.

**Smallest fix.** Extend the ninth test, which already builds a padded buffer, with one
more case: pack a frame, over-state its `level_count` by one, embed it in a padded buffer,
take a subarray of the frame's true length, and assert `decodeBkh2` throws. That kills M1
and P8 together in about six lines.

---

### [minor] frontend/src/features/heatmap/bkh2.ts:93 - nothing proves the plane width comes from the header rather than from a constant, and the test file already carries the unused knob that would prove it

**Problem.** `const dense = new Uint16Array(header.row_count * 2);` is the line A6 step 2
specifies. `bkh2.test.ts:184` deliberately asserts `dense.length` against
`header.row_count * 2` rather than against a literal, and the comment there explains why:
POC D17's `texRows = 2048` is a different quantity that happens to be the same number
today. But the assertion compares the code's output to the code's own input, so it cannot
tell the two apart either.

**Measured.** **M5** - replace the line with `new Uint16Array(2048)`: **SURVIVED, 16/0.**
Every frame in the suite has `row_count = 1024`, so the literal and the header agree in
every case.

**Why it matters, mildly.** A-D12 exists because the band may widen later; `band_ticks` was
made a row column precisely so that a future widening is legible. A decoder with 2048
baked in would then be silently wrong, and by A-D8's own B9 note a typed-array write past
the end is dropped without an error, so the symptom would be a missing top half of the band
rather than a crash.

**Smallest fix, and it is one line.** `FrameSpec` at `bkh2.test.ts:64` already declares
`rowCount?: number`, `packFrame` at `:85` already honours it, and **no case in the file
passes it**. Adding `rowCount: 512` to one non-golden case and asserting
`dense.length === 1024` kills M5 and gives the dead field a purpose. Measured against the
real module with a probe: a frame declaring `row_count = 512` with a level at row 900
returns `dense.length = 1024` and zero non-zero entries.

---

### [minor] frontend/src/features/heatmap/fetchHeatmapHistory.ts:32 - the page cap's value is asserted against itself, so the constant can be changed to anything without a test noticing

**Problem.** `fetchHeatmapHistory.test.ts:158-159` reads
`expect(calls).toHaveLength(MAX_PAGES)` and `expect(history.columns).toHaveLength(MAX_PAGES)`,
where `MAX_PAGES` is imported from the module under test (`:5`). The assertion moves with
the constant.

**Measured.** **N3** - `export const MAX_PAGES = 8` becomes `16`: **SURVIVED, 16/0.**
The loop bound itself is pinned, and I ran that separately rather than assuming it:
**P5** - `fetched < MAX_PAGES` becomes `fetched < MAX_PAGES + 8`: **killed, 15/1**, failing
on `stops at the page cap and reports the shortfall rather than looping`.

**Why it is worth saying.** The plan's NEXT block at
`tasks/book-persistence-plan.md:881-882` records *"THIRTEEN MUTATIONS APPLIED, twelve
killed on the first pass, including both the step implies: dropping tier from the paged
request, and loosening the page cap."* Under the loop-bound reading that claim is true
(P5); under the constant reading it is false (N3). The record should say which was run,
because "the cap is guarded" and "the loop is guarded relative to the cap" are different
guarantees and only the second one holds.

**Smallest fix.** Assert the number once, literally: `expect(MAX_PAGES).toBe(8)` beside the
existing assertions, or write `toHaveLength(8)` at `:158-159`. One line.

---

### [minor] frontend/src/features/heatmap/fetchHeatmapHistory.ts:111-121 - five of the six envelope guards are unpinned, and `tier` is the one where a silent default does real damage

**Problem.** `parsePage`'s docstring at `:99-106` claims the reply is refused whole: *"a
reply missing a field is a real shape rather than an impossible one, and a `tick_size` that
became NaN on the way through would put the price axis out with nothing raising
anywhere."* The only test for it (`fetchHeatmapHistory.test.ts:206-213`) nulls
`tick_size` and nothing else, so `tick_size` is the only guard that is load-bearing.

**Measured.** Each of these replaces one guard with a silent default and leaves the suite
green at **16/0**:

| mutant | line | change |
| --- | --- | --- |
| P6 | :111-112 | `instrument` defaults to `''` instead of throwing |
| P7 | :115 | `tier` defaults to 0 instead of throwing |
| N9 | :116 | `tier_seconds` defaults to 0 |
| N8 | :118 | `row_count` defaults to 0 |
| N10 | :119 | `band_ticks` defaults to 0 |

**Why `tier` is the sharp one.** With P7 applied, a reply that omits `tier` yields
`tier = 0`, and `:148` then sends `tier: 0` on the paged request. `repository.py:144-146`
accepts tier 0 as a valid tier when it arrives with a cursor, so page 2 comes back at
1-second buckets while page 1 was at 256-second buckets, and `:157` reports the first
page's tier over the concatenation. That is gate 3 blocker 4's defect exactly, arriving
through a missing-field path instead of a re-selection path, and the module's whole opening
comment is about preventing it.

**Smallest fix.** Turn the single refusal test into `it.each(['instrument', 'tier',
'tier_seconds', 'tick_size', 'row_count', 'band_ticks'])` over the same body, asserting the
rejection names the field. The message already interpolates the key
(`requireNumber` at `:86`), so the assertion is the same shape for all six.

---

### [minor] frontend/src/features/heatmap/fetchHeatmapHistory.ts:73-75 - `Page` is exactly `HeatmapHistory`, so the `Omit` is dead indirection

**Problem.**

```ts
interface Page extends Omit<HeatmapHistory, 'columns'> {
  columns: HeatmapHistoryColumn[];
}
```

`HeatmapHistory.columns` is already `HeatmapHistoryColumn[]` (`:66`), so the `Omit` removes
a member and the body puts back the identical member. `Page` and `HeatmapHistory` are the
same type.

**Measured, with a control.** A scratch `typecheck.ts` in the sandbox asserted
`Equal<Page, HeatmapHistory> = true` and a control asserting
`Equal<Different, HeatmapHistory> = true` where `Different` re-adds `columns` as
`readonly HeatmapHistoryColumn[]`. `npx tsc --noEmit -p tsconfig.app.json` reported exactly
one error, on the control line: `error TS2322: Type 'true' is not assignable to type
'false'`. So the identity holds and the assertion has discriminating power.

**Why it is wrong.** It reads as though the page envelope and the assembled result differ
in their column type, which is the one thing a reader would check here, and they do not.
This is the "no indirection that is not load-bearing today" rule.

**Smallest fix.** Delete the interface and use `HeatmapHistory` at `:107` and `:140`.

---

### [minor] frontend/src/features/heatmap/fetchHeatmapHistory.ts:43-48 and :67-70 - the result documents a resume the options type cannot express, and the only available resume re-opens the defect the module exists to prevent

**Problem.** `next_before` is documented at `:69-70` as *"Where a later call should resume,
or null when there is nothing left"*, and `:167` returns a live cursor whenever the walk
stopped at the cap. But `FetchHeatmapHistoryOptions` (`:43-48`) is
`{instrument, fromMs, toMs, maxColumns?}` with no cursor and no tier, so the only way a
caller can act on that cursor is to call again with `toMs = next_before`. That is a first
request, so `repository.py:132-134` re-runs `select_tier` over the **narrower** remaining
span, which is precisely the case A-D24 and this module's own opening comment (`:5-11`)
exist to prevent: *"Page two asks over a strictly narrower span, so re-running the
selection rule on it can return a FINER tier; the pages would then concatenate cleanly at
two resolutions with nothing saying so."*

**Reachability, computed rather than asserted.** Reaching `MAX_PAGES` needs more than eight
truncated pages. `select_tier` guarantees the bucket count is at most `max_columns`
whenever any tier qualifies, so more than one page requires that **no** tier qualified,
which pins tier 4 and `span / 256 > max_columns`. Getting a finer tier on the resume then
requires the remaining span to satisfy `S' / 64 <= max_columns`. Both hold together for
`max_columns` near the 200 floor and a span in `(409,600 s, 422,400 s]`, that is between
about 4.74 and 4.89 days, which sits inside A-D13's 7-day retention. Contrived, but real,
and it needs only a caller passing `maxColumns: 200`.

**Why it is minor rather than major.** With the default `max_columns = 2600` and 7-day
retention, the archive cannot hold enough tier-4 columns to exhaust eight pages
(2,363 at most), so the field is null in every realistic call and no consumer exists yet.

**Smallest fix, pick one.** Either accept `nextBefore?: number` and `tier?: number` in the
options and forward both, so the documented resume is expressible at the pinned tier; or
drop `truncated`/`next_before` from the returned type and throw when the cap is hit, so no
caller is offered a resume that cannot be taken correctly. The first is the smaller change
and matches A-D24; the second matches the module's current "this helper walks the whole
window" framing.

---

### [minor] frontend/src/features/heatmap/bkh2.ts:93-100 - the decoder silently discards levels the Python decoder keeps, and nothing says so

**Problem.** The plane is sized from `header.row_count` and the write at `:99` is
`dense[(addr & ROW_MASK) * 2 + side] = size`. `ROW_MASK` is `0x7fff`, so a row offset up to
32,767 is expressible, while the plane holds `row_count` rows. A JavaScript typed-array
write out of range is a no-op, so any level whose row is at or beyond `row_count` vanishes
with no error and no counter. `column.py:170-194` decodes the same frame into a dict keyed
by absolute tick and loses nothing.

**Measured with a scratch probe against the real module.**

- `row_count = 0`, `level_count = 4`: returns `dense.length = 0`, all four levels gone,
  no throw.
- `row_count = 1024` with an entry at row 2000: returns a 2048-entry plane with zero
  non-zero cells.
- `row_count = 512` with an entry at row 900: returns a 1024-entry plane, zero non-zero
  cells.

**Why it is worth a line.** A-D9 says `row_count` is *"always 1024, never 0"*, and A-D8's
own B9 note is that a silently dropped out-of-range write is the hazard the 1024-row band
was chosen to avoid. The producer honours both invariants today, so this is not a live
defect; what it costs is that a corrupt `frame bytea`, or a future producer regression,
renders as a plausible half-empty column rather than as an error, and the two codecs
disagree about the same bytes. It is also the reason M5 above is invisible.

**Smallest fix.** One guard at the top of `decodeBkh2`:
`if (header.row_count !== 1024) throw new Error(...)`, mirroring the magic check that is
already there for the same reason. That is A-D9 stated in the decoder, and it makes the
out-of-band write unreachable rather than silent.

---

## Refuted (raw candidates that did not survive verification)

1. **"Decoding a full page blocks the main thread."** Measured in the sandbox: the ruled
   3-day span at the measured N=203 is 1,012 columns / 0.82 MiB and decodes in **12 ms**;
   a full byte-cap page at N=1024 is 2,028 columns / 8.00 MiB and decodes in **43 ms**,
   base64 loop included. Not a finding.
2. **"`ConnectionManager` does not satisfy `HeatmapClient`."** `WebSocketDataSource.ts:54`
   calls a three-argument `manager.request(product, action, params)`, which looked like a
   mismatch. It is the pool at `ConnectionManager.ts:289`. The per-connection class at
   `:188` is two-argument and matches exactly. The doc claim at
   `fetchHeatmapHistory.ts:37` is correct.
3. **"The client never checks that the server honoured the pinned tier."** True, and
   redundant: A5 pins the server half with `test_paging_holds_one_tier_across_both_pages`,
   and `repository.py:144` echoes the requested tier by construction. A client-side
   cross-check would be indirection that is not load-bearing.
4. **"A7 deviates from A-D24, which says pass back `to_ms = next_before`."** The client
   sends `next_before` as its own field. That is what `repository.py:128-129` accepts, and
   `:142-143` will not honour a client `tier` without it, so the literal form of A-D24
   could not carry the tier at all. Recorded as a settled call at
   `tasks/book-persistence-plan.md:876-877`. Not drift.
5. **"`joinColumns.ts` is scope drift; A6 step 2 names only `bkh2.ts`."** The section title
   names both and the call is recorded at `tasks/book-persistence-plan.md:849-851`. Not
   silent.
6. **"The walk can spin against a hostile server."** Bounded at 8 by `:143`, and P5 shows
   the bound is load-bearing. Cursor non-progress is also bounded by the same cap.
7. **"Some other fixture asserts a shape the server does not produce."** Checked field by
   field against `repository.py:148-190`: every materialised fixture's `next_before` equals
   its oldest `ts` minus one, `tier_seconds` matches `TIER_SECONDS[tier]`, `row_count` and
   `band_ticks` are 1024, and `tick_size` 0.1 matches `products/gc.py:36`. The only
   unproducible shape is the `reply()` **base** object's `columns: []` together with
   `next_before: 999` (`fetchHeatmapHistory.test.ts:71-73`), and every one of the eight
   tests overrides `columns`, so it is never materialised.
8. **"`truncated: raw.truncated === true` is too strict."** N12 (`Boolean(raw.truncated)`)
   survives and is an equivalent mutant: `repository.py:185` assigns a Python `bool`, which
   serialises as a JSON boolean.
9. **"The tier carried between pages is unpinned."** N4 (report the last page's tier) and
   N15 (send the first page's tier on every page) both survive and are both equivalent
   under the server contract, which requires the echoed tier to equal the sent one.

Merged rather than dropped: **M3** (`symbol_id` read from offset 8 survives, 16/0) is the
same defect as the major above and is subsumed by it; A-D9 also makes it an equivalent
mutant in isolation, since `symbol_id` is written 0 always and has no producer. **P8**
(ignore `level_count`) is merged into the `byteLength` minor, since both are the one
payload-length seam.

---

## Clean areas, recorded so a resume does not re-check them

- **Header layout, field for field.** `column.py:42`
  `struct.Struct("<4sBBHIQiHHiHHBBH")` unpacks to offsets 0/4/5/6/8/12/20/24/26/28/32/34/36/37/38.
  `bkh2.ts:73-86` reads version 4, flags 5, symbol_id 6, epoch_ms 12, base_tick 20,
  row_count 24, scale_ref 26, mid_tick 28, level_count 32, dropped 34, tier 36,
  source_count 38. All twelve agree, and signedness agrees: `i` maps to `getInt32` for
  `base_tick` and `mid_tick`, `H` to `getUint16`, `B` to `getUint8`.
- **All eight flag constants, bit for bit.** `bkh2.ts:24-31` against `column.py:28-35`:
  RESYNC 0x01, UNSEEDED 0x02, SATURATED 0x04, SUSPECT 0x08, DIVERGED 0x10,
  UNCONFIRMED 0x20, PARTIAL 0x40, NO_MID 0x80. Identical names, identical values.
  `SIDE_BIT 0x8000` and `ROW_MASK 0x7fff` match `_SIDE_BIT` and `_ROW_MASK`. Mirroring all
  eight rather than the two the tests use is the right call and costs nothing.
- **The header-only distinction (A-D9, gate 2 M8) is enforced on the decode side**, and the
  plan's named mutation is real: M7 (treat `level_count == 0` as a zero-width plane) is
  killed 15/1 by `bkh2.test.ts:190`.
- **`joinColumns` against A5's inequality.** `joinColumns.ts:36-37` is `ts <= tJoinMs` for
  history and `ts > tJoinMs` for live; `repository.py:105-106` is
  `ts > from_ms AND ts <= to_ms`. The same inequality, closed at the top, so the seam column
  belongs to history on both sides, per A-D17 and A-D26. Both directions pinned: M11
  (history bound made strict) and M12 (live bound made inclusive) are each killed 15/1, and
  P9 (history unfiltered) is killed.
- **Axis 1's central question resolves in the implementation's favour, and the guard is
  load-bearing.** The server sets `next_before` whenever `kept` is non-empty
  (`repository.py:186-190`) and never consults `truncated`. The client's walk at
  `fetchHeatmapHistory.ts:143` leads with `page.truncated`. **N1**, rewriting the walk to
  page on the cursor's presence, is **killed at 14/2**. The corrected fixture at
  `fetchHeatmapHistory.test.ts:63-76` is what makes it die.
- **`truncated: true` with `next_before: null` is not producible by the server**, so the
  client's secondary null check costs nothing: `truncated` is
  `byte_capped or len(rows) >= max_columns` (`:185`), `byte_capped` requires `kept`
  non-empty, and `len(rows) >= max_columns` requires `rows` non-empty given
  `max_columns >= 200`.
- **Axis 2's "name every other site" answer is: there are none.** Ripgrep over
  `frontend/src` finds `.buffer` in exactly two places: `bkh2.ts:66`, which passes both
  extra arguments, and `bkh2.test.ts:76`, where `bytes` is a fresh exact-size allocation so
  offset 0 is correct by construction. `services/ws/codec.ts` wraps an `ArrayBuffer` whole.
  No other typed-array view exists in the tree.
- **The reply the client parses is the reply the server sends.** `server.py:1160-1161`
  passes `_dispatch_history_action`'s return into `_send_reply(..., data=data)` and
  `rpc.ts:97` resolves with that `data` unwrapped, so `parsePage` sees the flat envelope.
  No field is read that the server does not send.
- **No client-side size cap stands between the reply and the decoder.** `worker.ts:160-163`
  hands `evt.data` straight to `decodeFrame`, and a ripgrep of the whole of
  `frontend/src/services/ws` for `maxSize|max_size|MAX_SIZE|byteLength|maxPayload|limit`
  returns **no matches**, so A-D15's 10.67 MiB worst case reaches the client. The
  `max_size` obligation really is Python-client-only, as the plan's correction at
  `tasks/book-persistence-plan.md:900-904` states.
- **A6 sub-guards individually load-bearing (measured kills):** M2 (drop `byteOffset`),
  M4 (drop `ROW_MASK`), M6 (`tier` read from the reserved byte), M8 (invert the side bit),
  M9 (`epoch_ms` read as u32), M10 (drop the magic check).
- **A7 sub-guards individually load-bearing (measured kills):** N2 (drop `tier` from the
  paged request), N5 (report the requested instrument instead of the reply's), N6 (drop the
  page reversal), N7 (always carry `next_before` out), N13 (always send `max_columns`),
  N14 (name a tier on the first request), P10 (take `ts` from the frame instead of the
  envelope).
- **The step text's own list is covered.** A6 step 1's four named cases all exist
  (`bkh2.test.ts:162`, `:190`, `:217`, `:268`) and A7 step 1's five all exist
  (`fetchHeatmapHistory.test.ts:81`, `:148`, `:116`, `:164`, `:200`). Nothing named was
  skipped.

---

## What I verified, and what I could not

Run and reported:

- `npx vitest run src/features/heatmap` from `frontend/`: **2 files, 16 tests, 16 passed**
  (bkh2 8, fetchHeatmapHistory 8). Reproduced identically in the anchor sandbox.
- `npx tsc -b` from `frontend/`: **exit 0**, no output.
- `npm run check:no-legacy-client`: **CLEAN, no residual `client/` references.** Worth
  saying because the plan's NEXT block records this gate failing before A6 on an untracked
  scratch file in the repo root, and `rev7_531d03b.md` is untracked in the root again at
  the time of this review. It does not trip the gate.
- **36 mutants applied for real**, in three rounds, each reverted after its run. 25 killed,
  11 survived, of which 5 are equivalent (M3, N4, N12, N15, and P8 as a standalone). The
  full table is in the finding bodies.
- Two scratch probes against the real module for the decoder's edge behaviour
  (`row_count = 0`, an out-of-band row address, a truncated frame both as a whole buffer
  and as a subarray, and the same with `byteLength` removed) and one for decode cost.
- A `tsc --noEmit` type-identity check with a negative control for the `Page` finding.

Not checked, and named rather than glossed:

- **The join has no consumer**, so `joinColumns` is exercised by its own test alone. That is
  A-D31's design (POC Phase 3 mounts it) and out of scope here, but it means the join's
  behaviour against real ring columns is untested by construction.
- **No end-to-end run against a live server.** Every statement about the wire shape is read
  off `repository.py` and `server.py` at the anchor, not observed. A5's own review is the
  place that measurement belongs.
- **`atob` availability and behaviour under the browser's real WebSocket** is assumed from
  the vitest environment, not measured in a browser.
