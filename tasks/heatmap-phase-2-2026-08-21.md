# Heatmap POC, Phase 2: transport, the 50 ms live tail, a decoded column in the browser

## STATUS

- **STATUS:** IN PROGRESS, step 2.4 (implementation)
- **LAST UPDATED:** 2026-08-21
- **DONE:**
  - Phase 0 closed and deployed: `84ff070` (D312), `b4e7e2e` (D316), `df9d8a7` (D337), `8effa30`.
    F14 complete in the running image (`subscribe_depth_by_order` 3 -> 0), image built
    `2026-08-21T07:28:43Z`.
  - `97cd0fc` this log.
  - `d5ecba3` **2.1 red.** `tests/websocket/test_binary_frame_relay.py`, three arms. The binary arm
    failed on `UnicodeDecodeError` at byte 0xe8 out of `_encode_binary`, exactly as the plan
    predicted; the JSON arm is the positive control and was green.
  - `ecea75b` **2.2 green.** `_QueuedOutboundMessage.message` widened to `str | bytes`,
    `_make_outbound_message` and `_broadcast` to match, early bytes branch in `_send_to_client`.
    Mutation applied and killed. 293 passed 9 skipped across `tests/websocket` and the e2e contracts.
  - `f3a43e6` the operator's Phase 3 reviewer ruling, in all three destinations.
  - `ae8e1dc` **D345**, resolving the Step 2.4 / Step 2.4a / D24 contradiction. Plan amended in
    place with the superseded text left visible.
  - `550d50c` **2.3 red.** `tests/websocket/test_heat_stream.py`, six arms, five red on the missing
    `_client_heat` mailbox and the unregistered topic. The sixth asserts an absence and is green
    until the type exists; its evidence is the mutation at 2.4.
- **NEXT:** implement step 2.4 in `src/booksmart/websocket/server.py` per D345: `HEAT_COLUMN` into
  `VALID_TOPICS`, `_client_heat` and `_client_heat_evictions` alongside `_client_hot` at its four
  sites, `broadcast_heat_column(frame)` with the D23 short circuit, drain heat LAST in
  `_drain_client_queue`. No `_heat_broadcast_loop`.
  Run: `PYTHONPATH=src python -m pytest tests/websocket/test_heat_stream.py -q`
- **DECIDED:**
  - The spec is `docs/heatmap-poc-plan.md` §Phase 2 at rev 4 (`:2331-2581`). This file is the
    progress log, not a second spec. Where the two differ the plan wins.
  - Nine steps, in order: 2.1, 2.2, 2.3, 2.4, 2.4a, 2.4b, 2.5, 2.6, 2.7, 2.8, 2.9. Red-first is
    binding on every one that changes behaviour, and the red is committed on its own first.
  - The stored tier ladder is NOT renumbered by 2.4a. `TIER_SECONDS` is untouched, because `tier`
    is a column in `heatmap_columns` and a cursor field in `fetchHeatmapHistory`.
  - Deploy order at 2.8 is Python image FIRST, frontend second. The reverse ships a route that
    subscribes to a topic the server does not serve; this order is inert on the half-landed state
    because D23 gates the loop on a subscriber.
  - `scripts/deploy.ps1` is the only thing allowed to produce a `frontend/dist` here.
  - **The gate for this phase is a two-model COUNCIL, and it runs at step 2.8 BEFORE the deploy.**
    Operator question 2026-08-21. Phase 2 ends with two irreversible production actions on two
    clocks, a Python image on the live emission path and a `deploy.ps1` frontend deploy to the
    public TLS edge, so it clears the high-blast-radius bar that reserves the council. A gate that
    runs after the deploy is a post-mortem. Phase 3 is frontend only with no image rebuild, so it
    gets `opus-phase-reviewer` instead; the whole-plan close gets a council again.
  - **Phase 3's phase reviewer runs at `max`, not the definition's `xhigh`.** Operator ruling
    2026-08-21, recorded in `tasks/operator-rulings.md`. It stays one leg and does not become a
    council. Effort binds on the `agent()` call, so the dispatch is
    `Agent(subagent_type: "opus-phase-reviewer", model: "opus", effort: "max", ...)`; without that
    argument the review silently runs a tier low.
- **OPEN:**
  - Whether `permessage-deflate` is worth paying at 20 Hz. Measured at 2.8, not assumed
    (rev 3's "compresses hard" reasoning inverts under BKH2, which has no zero run).
  - Whether 1,024 rows is the right band. BENCH 3 at 2.9 decides it, before any GPU work depends
    on it.

## Anchor drift, measured 2026-08-21

The plan's rev-4 line numbers for `server.py` are uniformly about **+10** at HEAD. Anchor on the
identifier, not the number.

| Identifier | Plan says | At HEAD |
|---|---|---|
| `VALID_TOPICS` | `:154` | `:154` (exact) |
| `_QueuedOutboundMessage` | `:195-201` | `:195-201` (exact) |
| `_encode_binary` | `:620-627` | `:630-637` |
| `_send_to_client` | `:629` | `:639` |
| `_make_outbound_message` | `:806-813` | `:816` |
| `_enqueue_for_client` | `:825-851` | `:835` |
| `_drain_client_queue` | `:853` | `:863` |
| `_broadcast` | `:993` | `:1003` |
| `_client_hot` | `:348`, `:510`, `:570`, `:608` | `:357`, `:520`, `:580`, `:618` |
| `self._depth_task` | `:480`, `:517-523` | `:490`, `:527-533` |

`sampler.py` matches the plan exactly: `sample` `:127`, the two `_bucket_close_ms(now_ms, 0)` calls
at `:150` and `:159`, `run` `:164`, the grid anchor `:179`, the sample call `:190`,
`_bucket_close_ms` `:265`, `_accumulate` `:271` with `range(1, len(self._tiers))` at `:273`.

## What is on disk before this phase starts

Present: `tests/heatmap/test_sampler.py` (part A), `frontend/src/features/heatmap/bkh2.ts` and
`bkh2.test.ts`, `joinColumns.ts`, `fetchHeatmapHistory.ts`, `frontend/src/services/ws/codec.ts`,
`worker.ts`, `protocol.ts`, `ConnectionManager.ts`.

Absent, and therefore this phase's output: `tests/websocket/test_binary_frame_relay.py`,
`tests/websocket/test_heat_stream.py`, `src/booksmart/heatmap/divergence.py`,
`frontend/src/features/heatmap/heatMailbox.ts`, `frontend/src/services/ws/codec.test.ts`.

## Step log

| Step | What | Commit | State |
|---|---|---|---|
| 2.1 | red: binary frame relayed unwrapped | `d5ecba3` | done |
| 2.2 | widen `_QueuedOutboundMessage.message` to `str \| bytes` | `ecea75b` | done |
| 2.3 | red: `test_heat_stream.py`, six arms (seventh discharged by part A) | `550d50c` | done |
| 2.4 | `broadcast_heat_column`, `HEAT_COLUMN`, one-slot mailbox (D345) | | in progress |
| 2.4a | the ingestion seam: stamp and tier-0 emit honour `interval_ms` | | |
| 2.4b | `divergence.py`, `dwell_ms` 100 | | |
| 2.5 | red: codec returns a `BKH2` frame raw | | |
| 2.6 | transport: magic check, transferable post, `decodeBkh2` at the seam | | |
| 2.7 | client mailbox of 4, `case 'heat':` in `onWorkerMessage` | | |
| 2.8 | gate and deploy, Python image first | | |
| 2.9 | BENCH 3 against S3 | | |
