# Phase 0 gate, council leg B: Codex `gpt-5.6-sol` at `xhigh`

```
STATUS: complete (this file is the leg only, not the council)
LAST UPDATED: the leg returned and its final answer is captured here verbatim
LEGS: <codex: raw output captured, below> <opus: separate leg, in docs/heatmap-poc-phase-0-gate.md>
CONFIRMED: nothing yet; verification is the caller's consolidation step and happens after this file
OUTSTANDING: adversarial merge with leg A, then the council verdict
```

**Why this file is separate from the gate report.** Leg A was still running and owned
`docs/heatmap-poc-phase-0-gate.md` when this leg returned. The protocol's hard boundary is that the
raw output lands on disk **before the first finding is verified**, and a file another agent owns is
not somewhere to land it. So it lands here, tracked, and the consolidation merges the two.

## Provenance, so the tier is checkable from the file rather than from a claim

| field | value |
|---|---|
| dispatch command | `codex exec --model gpt-5.6-sol -c model_reasoning_effort=xhigh --sandbox read-only -` |
| model, as the run reported it | `gpt-5.6-sol` |
| reasoning effort, as the run reported it | `xhigh` |
| sandbox | `read-only` |
| session id | `01a01ffe-63af-7f42-9e4e-dfec6d45721e` |
| tokens used | 276,719 |
| exit code | 0 |
| commit reviewed | `28ac97b`; the leg re-checked that no reviewed path moved by `003138b` |
| prompt | the same text leg A received, sent on stdin |

The flags are separate ARGV tokens before the positional prompt, and the prompt itself was piped on
stdin rather than embedded, so the silent-flag trap that has burned this workflow before cannot
apply here: the run's own header echoes the model and the effort it actually used.

**The full transcript is 15,520 lines and is session-local** at the scratchpad's `codex-leg.txt`,
final answer at lines 15427 to 15472. It does not survive the session. What survives is below, and
it is the leg's deliverable rather than its trace.

**This leg ran once.** There is no second run to disclose.

## Raw output, unedited

~~~~
Verdict: fix-first.

Line references for the plan resolve against `28ac97b`, as its STATUS block requires.

## Cull

12 raw candidates → 5 verified → 7 refuted.

Refuted:

1. Python still consumes live MBO: false; `NatsFeed` opens only trade/BBO/MBP subjects.
2. Contract version must change for the three removed fields: false; the server wire shape did not remove them, and nothing branches on version.
3. Prompt/template residue: no removed MBO-count token or golden fixture remains.
4. Live-bind deployment mismatch: none of the four commits touches `.env`, `config/`, `skills/`, `scripts/docker_autoheal.ps1`, or `frontend/dist`.
5. Part A loses seeding state: false; `ColumnSampler` persists `UNSEEDED` and `UNCONFIRMED` flags.
6. New tests pass for unrelated reasons: refuted by source inspection and 61 targeted passing cases.
7. Steps 0.2/0.2a gate Phase 0: false; their outcomes govern Phases 2 and 3. Step 0.11a is the omitted Phase 0 gate.

## Findings

- `[blocker] docs/heatmap-poc-plan.md:113: Phase 0 is declared closeable after 0.13 while its own mandatory Step 0.11a remains unbuilt -> Step 0.11a at :1832 requires ConnectionGeneration and bridge-side MBO gating; S2 at :563 requires MBO to stop on both sides; 0.12 at :1850 requires dotnet tests; and 0.13 at :1856 is explicitly a two-image deploy. The current bridge still subscribes depth-by-order during every connect and roll and publishes it to NATS, while ConnectionGeneration is absent -> implement 0.11a and its tests before closing, or obtain an operator re-scope that consistently rewrites S2, 0.11a, 0.12, 0.13, and the phase exit. A Python-only deploy cannot satisfy the current plan.`

- `[major] src/booksmart/indicators/liquidity/dynamics.py:477: sample_count changes from an MBO-event count to stacking_count + pulling_count in the existing column -> core/models.py:198 persists both meanings under one column and history_api.py:381 serves them under one API field without a row-level semantic discriminator; created_at is not exposed by that history response, and a contract-version bump alone would not distinguish rows -> before deployment, preserve one meaning by adding a level_change_count field, or persist and expose an explicit sample_count_kind/schema generation and backfill existing rows.`

- `[major] docs/heatmap-poc-plan.md:1509: Phase 0 promises to copy scripts into the Python image, but Dockerfile:14-19 has no COPY scripts/ scripts/ and compose mounts no scripts directory -> the container-only probes that Step 0.2 and Phase 2 assume will still be absent after 0.13, recreating G1 immediately after Phase 0 is closed -> add the COPY step before 0.13 and verify the required probe exists in the built image.`

- `[minor] src/booksmart/feeds/nats_feed.py:308: the class contract still says NatsFeed subscribes to rithmic.mbo.* and converts those messages -> F14 makes that false for the live path, leaving the primary feed documentation contradicting the implementation -> list trade/BBO/MBP as subscribed subjects and describe MBO decoding as retained compatibility code.`

- `[minor] frontend/src/services/mock/fixtures/events.ts:274: mock sample_count remains an independent random value, as does frontend/src/services/mock/history.ts:387 -> live F14 defines it as stacking_count + pulling_count, so both mock producers violate the new invariant and cannot protect a future consumer of that relationship -> derive the mock field from the generated stacking and pulling counts.`

## Open questions

- Whether bridge-side MBO should remain available for the later §46/§53 work is still an operator decision. That choice does not resolve the missing ConnectionGeneration half of Step 0.11a.
- Repository search found no current consumer comparing `liquidity_dynamics.sample_count`, but external database or WebSocket consumers cannot be confirmed from this repository.

## What I verified

- Inspected all four commits with `git show`; their touched files match the claimed ownership. No reviewed behavior path changed between `b9cba68` and current HEAD `003138b`.
- Traced all `sample_count`, `mbo_*_count`, prompt, serializer, history, migration, frontend, and C# bridge references with `git grep`.
- Confirmed the bridge’s three direct `SubscribeDepthByOrder` sites and unconditional MBO publication through `NatsPublisher.PublishMbo`.
- Queried the existing graph: 39,333 nodes and 90,357 edges; it identified the contract conformance path, which was then checked against source.
- Targeted test command passed: `61 passed, 2 warnings in 1.52s`. Normal pytest capture could not start because the read-only environment has no usable temporary directory; `-s`, disabled cache, and explicit asyncio plugin loading avoided writes.
- At 16:34:47Z, available host memory was 1,678 MB and GC was still inside the documented RTH window. The Step 0.13 hold therefore remained valid.
- I did not rerun the supplied full-suite, ruff, TypeScript, or Vitest gates. I did not run .NET tests because the required 0.11a code and tests do not exist.
- I did not read environment files, run compose configuration, build, deploy, restart, migrate, or read the other council leg’s untracked report.
~~~~
