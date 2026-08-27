# Heatmap POC, Phase 3: `HeatmapEngine`, WebGL2, the live ring, on a column source

## STATUS

- **STATUS:** 🟢 **STARTED 2026-08-27 on the operator's "start phase 3, remove the blockers".** The
  hold that stood since *"stop just before phase 3"* is lifted and is recorded in
  `tasks/operator-rulings.md` under the 2026-08-27 heading. Phase 3 is frontend only and rebuilds no
  image, so nothing here touches the running stack.
- **LAST UPDATED:** 2026-08-27, step 3.1 closed.
- **DONE:**
  - `a10b1f22` the go-ahead recorded, this log created.
  - `9a7f1903` **step 3.0 RED.** The three-arm seam contract, plus the column type moved to
    `column.ts` and re-exported, plus the S7 stub. All three arms fail on their own assertions.
  - `bcb29a6b` **step 3.0 GREEN.** `HeatmapEngine.ingest` takes `readonly HeatmapHistoryColumn[]`
    and the module names no transport. 55 passed across 6 files, `npm run typecheck` clean.
  - `ed2443f5` step 3.0's step-log entry, with its four mutants. Pushed.
  - `00b8ba20` **step 3.1 RED.** Five arms over `mapColumnIntoScratch`, plus the S7 stub. All five
    fail, each on its own expectation.
  - `9a23f3e3` **step 3.1 GREEN.** D16 as written. 60 passed across 7 files, `npm run typecheck`
    clean, `npx eslint src/features/heatmap` clean. Four mutants, all killed.
- **NEXT:** step 3.2. Red first, `frontend/src/features/heatmap/engine/ring.test.ts`, the five wrap
  arms of D17 on the pure ring logic with no GL: a slot written before wrap reads back; one written
  after wrap reads back; a jump of exactly 2,400 clears rather than aliasing onto the same modulo
  slot; a jump of more than 2,400 clears; a backwards `ts` clears. Each asserts a stale slot reads
  as a HOLE and not as data. Implement `slotIdx: Float64Array(2400)` per D17 as amended by D25, with
  the slot index derived from the column's own `ts` as `Math.floor(column.ts / 50)`. Mutate: drop
  the `slotIdx` equality check on read and the arm for a jump of exactly 2,400 dies; use `Int32Array` and
  the absolute-index arms die on overflow. Command: `cd frontend; npx vitest run src/features/heatmap`.
- **DECIDED:**
  - The plan at `docs/heatmap-poc-plan.md:2857-3061` is the authority for every step. Read it there
    rather than from this file, which is a progress log and not a second specification.
  - Red before green is binding: the failing test is committed on its own, first, then the code.
  - Every guard gets a mutation, applied, killed, reverted, and reported.
- **OPEN:**
  - **Step 3.7's live arm is not mine and no instruction can make it mine.** It needs Caddy's
    internal CA trusted on this host and then the WebSocket passphrase typed into a browser field.
    Trusting a CA is a system security change; typing a passphrase into a field is credential entry.
    Both are refused to me outright. Handed to the operator with the exact commands below. It gates
    **the live arm of 3.7 alone**: steps 3.0 to 3.6 and 3.7's forced-re-derive arm all run without it.

## The two things handed back, with the commands

Neither is a blocker on starting, and both are needed before 3.7 can produce the POC's verdict.

1. **Trust Caddy's internal CA on this host.** `curl` against the local TLS edge exits 60 today.
   This also clears DE-22, which has been waiting on the same thing, which is the argument for doing
   it once. Export the root from the caddy container and add it to the Windows trust store:

   ```powershell
   docker compose cp caddy:/data/caddy/pki/authorities/local/root.crt .\caddy-root.crt
   Import-Certificate -FilePath .\caddy-root.crt -CertStoreLocation Cert:\LocalMachine\Root
   ```

   The second line is the system security change and is the operator's to run.

2. **The WebSocket passphrase, typed into the browser by the operator** when the dev route asks for
   it. It is never written into a file, a commit, or an artifact here.

## Step log

### Step 3.0: the seam, and the red state IS the mutant

The engine consumes `HeatmapHistoryColumn` and imports nothing that names a transport. The type moved
from `fetchHeatmapHistory.ts` to `column.ts`, re-exported from where it was, so no existing importer
changed.

🔑 **S7 made the red honest and produced something better than it asked for.** A test that fails on a
missing module has not been seen to fail for its stated reason, so `HeatmapEngine.ts` landed first as
a stub that is wrong in the way the step forbids: it ingested `ArrayBuffer[]`, decoded internally, and
reached into the history client for its own input type. **That stub is word for word the mutation the
plan names for this step**, so the red run at `9a7f1903` is the plan's mutant applied and killed, in
git history rather than in a transient edit. The test file did not change between the red and green
commits, so the red run certifies the same test that is green now.

Three further mutants against the committed fix at `bcb29a6b`, each isolating one arm, all killed:

| mutant | predicted | arms that died | verdict |
|---|---|---|---|
| M1: ingest `ArrayBuffer[]`, decode internally, import from the fetcher (the plan's) | arms 1 and 3 | 1, 2 and 3, at `9a7f1903` | KILLED |
| M2: import the type through `fetchHeatmapHistory` instead of `column.ts` | arm 3 alone | 3 | KILLED |
| M3: `ingest` keeps only the first column | arms 1 and 2 | 1 and 2 | KILLED |
| M4: the engine imports nothing at all | arm 3, on its PREMISE guard | 3 | KILLED |

**M2 is the one that earns its place.** M1 kills all three arms at once, which proves the contract is
pinned but not that arm 3 pins anything on its own; M2 changes only an `import type` specifier, which
is erased at runtime, so arms 1 and 2 pass unchanged and arm 3 dies alone. **M4 exists because a
premise guard can be the defect**: arm 3 asserts the import list is non-empty before filtering it,
and without that check an engine importing nothing would satisfy "no transport import" vacuously.

⚠️ **Two harness defects on the first pass, and the second is the instructive one.** The arm detector
scanned the whole of vitest's output for `> arm N`, which also matches the source snippet vitest
prints as error context, so M2 and M3 both reported all three arms dead and both readings were wrong
in the flattering direction. It now reads the arm off the `FAIL` banner alone. Separately, M4's second
pattern was written as `readonly HeatmapHistoryColumn[] = []` where the file says
`ingested: HeatmapHistoryColumn[] = []`, so it matched nothing. **The harness refused it rather than
reporting a pass**, which is the guard that matters: a mutant that cannot apply is indistinguishable
from one that survived, and both read as a green suite.

**Verified:** `npx vitest run src/features/heatmap` 55 passed across 6 files; `npm run typecheck`
clean. The typecheck is half of arm 1's assertion, since two shapes being one type is a compile fact
that vitest erases, which is why this step's verify is not `npx vitest run` alone.

### Step 3.1: D16's placement, and the arm that no other arm can cover

`mapColumnIntoScratch(column, viewportBaseTick, texRows, scratch)` is D16 exactly as the plan writes
it: `srcStart`, `dstStart`, `count`, then one `set` into a cleared scratch. The two bands are
contiguous and ascending, so their intersection is a single run and there is no gather.

Five arms, at `texRows` 8 rather than 2048, because the expected scratch is then readable as a
literal and the arithmetic has no scale in it. The payload identifies its own rows, bid `100 + row`
and ask `200 + row`, so an assertion says which SOURCE row landed at which destination row; a
payload of equal values would pass a mapping that copied the right count from the wrong place.

**The disjoint arm asserts exact touch as well as well-past**, because exact touch is where an
off-by-one shows up as a single written row, and it is where D16's own verification spent 380 of its
4,225 configurations.

Four mutants against the committed fix at `9a23f3e3`, all killed, and every prediction was written
before the run and matched exactly:

| mutant | predicted | arms that died | verdict |
|---|---|---|---|
| M1: `dstStart` off by one (the plan's) | 1, 2, 3 and 5; **arm 4 survives** | 1, 2, 3, 5 | KILLED |
| M2: `srcStart` pinned to zero | 2 and 4 | 2, 4 | KILLED |
| M3: the `texRows` clamp dropped from `count` | 3, 4 and 5, each on a `set` past the end | 3, 4, 5 | KILLED |
| M4: the scratch not cleared | arm 5 alone | 5 | KILLED |

**M4 is the one that earns its place**, the way M2 did at step 3.0. Every other arm is handed a
fresh `Uint16Array`, which is already zero, so a missing `scratch.fill(0)` is invisible to all four
of them; arm 5 is the only one given a dirty scratch and it is the only thing standing between a
short column and the previous column's liquidity showing through. That is also why the clear runs
BEFORE the disjoint return rather than after the count test: a disjoint column must leave nothing of
its predecessor behind, and a `count <= 0` early return placed above the clear would have kept it.

⚠️ **Arm 4 surviving M1 is the expected result, not a gap.** The plan's own mutation is a placement
error, and the disjoint case writes nothing to place; `dstStart + 1` leaves `count` at zero in all
four of its sub-cases. An arm that dies to every mutant is not pinning anything in particular.

**Verified:** `npx vitest run src/features/heatmap` 60 passed across 7 files; `npm run typecheck`
clean; `npx eslint src/features/heatmap` clean.
