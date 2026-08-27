# Heatmap POC, Phase 3: `HeatmapEngine`, WebGL2, the live ring, on a column source

## STATUS

- **STATUS:** 🟢 **STARTED 2026-08-27 on the operator's "start phase 3, remove the blockers".** The
  hold that stood since *"stop just before phase 3"* is lifted and is recorded in
  `tasks/operator-rulings.md` under the 2026-08-27 heading. Phase 3 is frontend only and rebuilds no
  image, so nothing here touches the running stack.
- **LAST UPDATED:** 2026-08-27, step 3.0 opening.
- **DONE:**
  - (nothing committed yet)
- **NEXT:** step 3.0, the seam. Move `HeatmapHistoryColumn` out of `fetchHeatmapHistory.ts` into
  `frontend/src/features/heatmap/column.ts` and re-export it from where it lives today, then write
  `frontend/src/features/heatmap/engine/columnSource.contract.test.ts` RED FIRST with the plan's
  three arms. Command: `cd frontend; npx vitest run src/features/heatmap`.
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

(appended as each step closes)
