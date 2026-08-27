# Heatmap POC, Phase 3: `HeatmapEngine`, WebGL2, the live ring, on a column source

## STATUS

- **STATUS:** 🟢 **STARTED 2026-08-27 on the operator's "start phase 3, remove the blockers".** The
  hold that stood since *"stop just before phase 3"* is lifted and is recorded in
  `tasks/operator-rulings.md` under the 2026-08-27 heading. Phase 3 is frontend only and rebuilds no
  image, so nothing here touches the running stack.
- **LAST UPDATED:** 2026-08-27, step 3.0 closed.
- **DONE:**
  - `a10b1f22` the go-ahead recorded, this log created.
  - `9a7f1903` **step 3.0 RED.** The three-arm seam contract, plus the column type moved to
    `column.ts` and re-exported, plus the S7 stub. All three arms fail on their own assertions.
  - `bcb29a6b` **step 3.0 GREEN.** `HeatmapEngine.ingest` takes `readonly HeatmapHistoryColumn[]`
    and the module names no transport. 55 passed across 6 files, `npm run typecheck` clean.
  - **2.8 gate, Python leg: GREEN at `500c9a3c`.** 7006 passed, 27 skipped in 589 s; ruff
    `--no-cache` clean. This was precondition 2's open half and it is now closed at a pinned sha.
- **NEXT:** step 3.1. Red first, `frontend/src/features/heatmap/engine/mapColumn.test.ts` for the
  pure `mapColumnIntoScratch(column, viewportBaseTick, texRows, scratch)`: full overlap, partial low,
  partial high, no overlap, and the scratch zeroed outside the run. No GL. Per S7 the module is
  stubbed to return a wrong value so the red lands on the assertion. Implement per D16, then mutate
  `dstStart` by one. Command: `cd frontend; npx vitest run src/features/heatmap`.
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
