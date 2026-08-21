# Heatmap POC Phase 2 — final council report

Revision reviewed: `2f44f7e6dcdc8c28ddc4b9b578c9f6bd6838411b`

I found no defect that currently breaks the shared event loop, signal path, Telegram path, scheduler, NATS consumers, or the public frontend. The deployed compose state correctly arms only NQ. I found one major test-guard gap and two minor issues.

## Findings

### FINAL-M1 — Major — The compose test does not enforce the one-product rollout

The shipped compose is correct: only `booksmart-nq` has both live settings at `docker-compose.yml:182` and `docker-compose.yml:183`.

The guard is weaker than the requirement. `tests/test_compose_rollout_flags.py:124` asserts only that at least one carrier exists. Adding the complete live/cadence pair to GC or ES still satisfies pairing, cadence, and nonempty-carrier checks.

I reproduced this by loading the immutable compose, adding the pair to GC in memory, and executing the test’s predicates:

```text
@'
import subprocess, yaml
rev='2f44f7e6'
repo=r'C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal'
text=subprocess.check_output(
    ['git','-c','safe.directory=C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal',
     'show',f'{rev}:docker-compose.yml'],
    cwd=repo, text=True,
)
needle='      HEATMAP_STORE_ENABLED: "false"\n'
mut=text.replace(
    needle,
    needle +
    '      HEATMAP_LIVE_ENABLED: "true"\n'
    '      HEATMAP_SAMPLE_INTERVAL_MS: "50"\n',
    1,
)
# Execute the pairing, nonempty-carrier and cadence predicates.
...
'@ | python -B -
```

Output:

```text
mutated carriers: ['booksmart', 'booksmart-nq']
existing pairing predicate: True
existing nonempty-carrier predicate: True
existing cadence predicate: True
required exactly-one-NQ predicate: False
```

Impact: this does not make the present deployment unsafe, because the immutable compose actually has one carrier. It leaves the rollout invariant unprotected against a later edit that would activate another 20 Hz sampler.

Required closure:

```python
assert carriers == ["booksmart-nq"]
```

The mutation above must then fail that test.

### FINAL-N1 — Minor — A direct NQ heat URL initially configures GC with the heat topic

`DataSourceProvider` always bootstraps `DEFAULT_PRODUCT = 'gc'` at `frontend/src/app/providers.tsx:22`. It captures `?heat=1` at `frontend/src/app/providers.tsx:67`, adds the heat topic at `frontend/src/app/providers.tsx:110`, and calls `replaceTopics(DEFAULT_PRODUCT, ...)` at `frontend/src/app/providers.tsx:113`.

Only after the datasource has been created does `ProductProvider` calculate the route product at `frontend/src/products/ProductProvider.tsx:40` and replace all topic sets at `frontend/src/products/ProductProvider.tsx:68`.

Reproduction:

```text
git ... grep -n \
  -e "DEFAULT_PRODUCT" \
  -e "bootHeatRef" \
  -e "const bootTopics" \
  -e "replaceTopics(DEFAULT_PRODUCT" \
  -e "const active:" \
  -e "product === active" \
  2f44f7e6 -- \
  frontend/src/app/providers.tsx \
  frontend/src/products/ProductProvider.tsx
```

Output:

```text
frontend/src/app/providers.tsx:22:const DEFAULT_PRODUCT: ProductId = 'gc';
frontend/src/app/providers.tsx:67:  const bootHeatRef = useRef(liveHeatRequested(useLocation().search));
frontend/src/app/providers.tsx:110:    const bootTopics = activeProductTopics(bootSectionRef.current, {
frontend/src/app/providers.tsx:111:      heat: bootHeatRef.current,
frontend/src/app/providers.tsx:113:    void source.replaceTopics(DEFAULT_PRODUCT, bootTopics)...
frontend/src/products/ProductProvider.tsx:40:  const active: ProductId =
frontend/src/products/ProductProvider.tsx:68:      if (product === active) topics = activeProductTopics(section, { heat });
```

The integration test covers GC only:

```text
git ... grep -n \
  -e "renderAt('/gc/chart?heat=1')" \
  -e "renderAt('/nq" \
  2f44f7e6 -- frontend/src/features/heatmap/liveHeatWiring.test.tsx
```

Output:

```text
frontend/src/features/heatmap/liveHeatWiring.test.tsx:108:    renderAt('/gc/chart?heat=1');
frontend/src/features/heatmap/liveHeatWiring.test.tsx:134:    renderAt('/gc/chart?heat=1');
frontend/src/features/heatmap/liveHeatWiring.test.tsx:152:    renderAt('/gc/chart?heat=1');
frontend/src/features/heatmap/liveHeatWiring.test.tsx:167:    renderAt('/gc/chart?heat=1');
```

On a production cold connection, the later route update will normally replace `desiredTopics` before the socket connects. That makes actual transmission to GC timing-dependent rather than guaranteed. The datasource-level request is nevertheless wrong, and the D362 active-product-only contract is not true throughout bootstrap.

It does not activate a second sampler in this rollout: GC has no server-side live arm. The stable topic set after `ProductProvider` runs is also correct.

Required closure: derive the bootstrap product from the route, or suppress bootstrap heat unless the route product is GC. Add `/nq/chart?heat=1` coverage asserting:

- NQ contains `HEAT_COLUMN`.
- GC and ES never contain it.
- The same route without `heat=1` contains it nowhere.

### FINAL-N2 — Minor — One load-bearing tier-isolation test was added in the green commit

The regression test from `98addeca` was correctly committed before the implementation. However, the green commit `35808b82` also added `test_two_failing_tiers_surface_the_first_failure_and_not_the_last`, now at `tests/heatmap/test_sampler.py:1669`.

Command:

```text
git ... diff 98addeca..35808b82 -- tests/heatmap/test_sampler.py
```

Output begins:

```diff
+def test_two_failing_tiers_surface_the_first_failure_and_not_the_last() -> None:
+    ...
+    with pytest.raises(RuntimeError, match="tier 0 store failed"):
+        sampler.sample(3000, emit=emit)
```

That test guards the newly introduced `first_failure is None` selection, but it has no preceding red commit. This is a red-before-green history violation, not a runtime defect. The test passes now and the corresponding mutation is recorded as killed.

The history cannot be repaired with an ordinary follow-up commit. Record it as an explicit process exception unless the caller intends to rewrite the unpublished commit sequence.

## Live-path and event-loop audit

B1 is closed at its mechanism.

The sampler now adds at most one scale observation per epoch second at `src/booksmart/heatmap/sampler.py:435`. The 60-second window is pruned at `src/booksmart/heatmap/sampler.py:437`, and the periodic `sorted()` at `src/booksmart/heatmap/sampler.py:445` therefore sees roughly 60 observations instead of 1,200.

The immutable progress record reports:

```text
                         1 Hz control   20 Hz pre-fix   20 Hz fixed
lag_over_100ms           0              30              0
lag_over_50ms            0              58              20
lag_p99_ms               16.62          31.51           24.46
CPU pct                  1.35           12.34           11.33
```

Those values are recorded at `tasks/heatmap-phase-2-2026-08-21.md:95` through `:108`.

The remaining 11.33% of one core is the intended 20 Hz sampling cost, not the former sort amplification. It is paid only when an explicit subscriber exists. The live gate is evaluated inside each slot at `src/booksmart/heatmap/sampler.py:322`, before `sample()` at `src/booksmart/heatmap/sampler.py:326`.

With no subscriber, the sampler still performs the deliberate O(1) divergence-monitor poll at `src/booksmart/heatmap/sampler.py:323`. That is required to close re-review F1. It does not walk or sort the book.

I found no new unbounded, blocking, or synchronous per-sample operation outside the intended sample/encode/broadcast path.

## Prior-finding closure audit

No prior code finding is closed in name only.

| Prior finding | Audit result |
|---|---|
| Opus B1 | Closed by the one-observation-per-second scale window. |
| Opus B2; first Codex blocker; re-review Codex Blocker 1 | Closed at the cost and production-composition mechanisms. The dynamic server gate exists and the production browser can request and receive a decoded column. FINAL-N1 is a narrower bootstrap-product defect, not the old absence of a consumer. |
| Opus M1 | Closed. Heat requires explicit topic membership at `src/booksmart/websocket/server.py:919`; a never-subscribed compatibility client does not count as a heat subscriber. |
| Opus M2; first Codex major | The BENCH3 definition was corrected in the plan. The container measurement remains deliberately post-deploy and is not represented as code-closed. |
| Opus M3; re-review Codex Major 2 | Closed. `has_heat_subscribers` checks explicit membership, and the sampler evaluates the callback each slot. The mid-run subscriber test passes. |
| Opus M4 | Closed. Heat remains the last mailbox drained in `src/booksmart/websocket/server.py:943` onward. |
| Opus M5 | Closed. Tier accumulation is skipped when there is no store callback. |
| Opus M6 | Closed. Main passes `has_heat_subscribers` independently at `src/booksmart/main.py:2119`; the store and wire arms remain separate. |
| Opus N1/N2; first Codex Minor 2; re-review Opus F3 | Closed. Cadence validation is at `src/booksmart/heatmap/sampler.py:115`, and construction failure is contained at `src/booksmart/main.py:2092`. |
| Opus N3; re-review Opus F4 | Closed in the sampler/broadcast documentation. |
| Opus N4; re-review Opus F6 | Closed. Slot exceptions are contained, counted cumulatively, periodically re-logged, and reported at shutdown at `src/booksmart/heatmap/sampler.py:343` and `:366`. |
| Re-review Codex Major 1 | Closed. Each tier has its own failure boundary beginning at `src/booksmart/heatmap/sampler.py:464`, and the first exception is re-raised after all tiers process the slot. |
| Opus N5 | Still deliberately carried to post-deploy BENCH3. It is not falsely described as code-closed. |
| Opus N6 | Closed. Partial views are copied with their correct extent before transfer at `frontend/src/services/ws/protocol.ts:252`. |
| Opus N7 | Closed. Topics are removed before the mailbox during teardown at `src/booksmart/websocket/server.py:877` and `:883`. |
| Opus N8 | Still deliberately carried. The reviewed revision was isolated by immutable Git objects, and final path equality was checked. |
| Opus N9 | Closed by product-keyed forwarding at `frontend/src/services/ws/ConnectionManager.ts:294` and multi-product mailbox tests. |
| First Codex Minor 1 | Closed to the enforceable boundary. Unsubscribe clears the heat mailbox at `src/booksmart/websocket/server.py:1362`; only a send already committed before the reply can still arrive. |
| Re-review Opus F1 | Closed. The divergence monitor continues to observe skipped subscriber slots. |
| Re-review Opus F2 | Closed in the deployed compose. Both keys reside together on NQ, outside `.env.prod`. FINAL-M1 concerns the test protecting that closure. |
| Re-review Opus F5 | Closed. The dead `emit is not None` branches were removed. |

The three deliberately incomplete items are therefore visible rather than disguised:

- BENCH3 runtime/container measurement.
- N5 missed-slot measurement.
- N8 shared-tree deployment discipline.

## Frontend consumer audit

Default-off behavior is correct in both stable directions.

- `liveHeatRequested` returns true only when `heat=1` at `frontend/src/services/ws/topics.ts:84`.
- `activeProductTopics` adds the topic only when `options.heat` is true at `frontend/src/services/ws/topics.ts:99`.
- `ProductProvider` recomputes the active route’s set and gives inactive products their non-heat topic sets at `frontend/src/products/ProductProvider.tsx:68`.
- Removing the topic clears the server mailbox at `src/booksmart/websocket/server.py:1362`.

The mailbox registry is bounded:

- Its runtime keys come from the three registered `ProductId` connections.
- Each per-product mailbox holds four columns at `frontend/src/features/heatmap/heatMailbox.ts:20`.
- Overflow retains the newest four at `frontend/src/features/heatmap/heatMailbox.ts:43`.
- The registry is cleared when the datasource is destroyed at `frontend/src/app/providers.tsx:100`.

It therefore cannot grow with reconnect count, URL changes, or frame count. Product switches may leave at most four timestamped columns for each of three fixed products until drain or teardown. No Phase 2 renderer consumes stale rows.

Reconnect behavior is correct. `ConnectionManager` stores the desired set and reissues it after reconnect at `frontend/src/services/ws/ConnectionManager.ts:126`. A topic removed before reconnect is not resurrected.

Forwarding the undecoded `ArrayBuffer` is the correct seam. The transport remains concerned with framing and product identity; the registry owns codec containment and logging. The worker transfers the buffer rather than duplicating it, and a bad frame cannot escape `HeatMailboxes.accept`.

An older server that rejects `HEAT_COLUMN` degrades without breaking the dashboard. `tolerateTopicError` explicitly accepts subscribe-topic rejection at `frontend/src/services/ws/subscribeSafety.ts:22`, and a first-subscribe rejection leaves the server’s normal compatibility fallback in place. It does not create a heat subscriber because heat requires explicit membership.

## Compose and partial-recreate audit

The actual immutable state is:

```text
booksmart    store=false  live=<absent>  cadence=<absent>
booksmart-es store=false  live=<absent>  cadence=<absent>
booksmart-nq store=false  live=true      cadence=50
```

The live and cadence settings therefore hold together on exactly one service. The store arm remains independently false, as required by D345.

The live-only combination is supported by main:

- It starts nothing only when both the writer is absent and live is false at `src/booksmart/main.py:2053`.
- It binds broadcast and subscriber-gate callbacks when live is true at `src/booksmart/main.py:2118` and `:2119`.

A partial recreate does not create an unsupported state:

- New NQ plus old GC/ES is the intended staged state.
- New backend plus old frontend has no subscriber, so the book-walk gate stays closed.
- New frontend plus an older backend receives a tolerated unknown-topic rejection.
- A bad cadence disables only the sampler helper; it no longer takes down the product.

## Deploy-order audit

The effective activation order is safe.

`scripts/deploy.ps1`:

1. Builds the frontend into `frontend/dist.next` at `scripts/deploy.ps1:310` and `:334`. This does not touch the public mount.
2. Builds the Python image.
3. Runs `alembic upgrade head` from that image at `scripts/deploy.ps1:573`. Failure aborts before any live swap or recreate at `scripts/deploy.ps1:575`.
4. Atomically swaps the staged frontend at `scripts/deploy.ps1:583`.
5. Runs `compose up -d` at `scripts/deploy.ps1:585`, activating the Python services and NQ flags.
6. Force-recreates caddy at `scripts/deploy.ps1:591`, which is when the new frontend inode reaches the public edge.

Although the directory swap precedes `up -d`, the old caddy container continues to hold the old bind-mount inode until its explicit recreate. The effective production order is therefore Python first and frontend second.

Failure behavior is compatible:

- Frontend or Python build failure touches neither live side.
- Migration failure leaves the previous containers and public frontend intact.
- Backend recreation failure occurs before caddy recreation, so the old frontend remains served.
- Caddy recreation failure leaves the new backend with the old compatible frontend.
- Old frontend/new backend is inert because no browser asks for heat.
- New frontend/old backend degrades through the unknown-topic policy.

The excluded refill migration’s contents were not reviewed, as required by the brief. This conclusion covers the deploy mechanism and the heatmap fix set only.

## Test and mutation evidence

Independent backend checks:

```text
PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
python -B -m pytest -s -p no:cacheprovider -p pytest_asyncio.plugin \
  tests/heatmap/test_sampler.py \
  tests/heatmap/test_store_wiring.py \
  tests/test_compose_rollout_flags.py \
  -q -k "not test_the_two_settings_bind_to_their_env_names"
```

Output:

```text
105 passed, 1 deselected, 1 warning in 8.11s
```

The deselected test uses `tmp_path`; this sandbox cannot create a temporary directory.

Focused closure tests:

```text
6 passed, 1 warning in 0.41s
```

The six passing tests covered:

- Subscriber arrival during a run.
- Divergence monitoring across a subscriber gap.
- Shutdown reporting after failures.
- Per-tier failure isolation.
- Invalid-cadence product containment.
- Binding the cost gate to the server subscriber predicate.

Static Python quality gate:

```text
python -B -m ruff check --no-cache src scripts tests
```

Output:

```text
All checks passed!
```

Frontend lint:

```text
npx.cmd eslint <eight reviewed frontend files>
```

Output: none, exit code 0.

The same-revision progress artifact records the complete gate as:

```text
6320 passed, 27 skipped, 0 failed
```

with Vitest, typecheck, legacy-client, ESLint, Ruff, and Vale green at `tasks/heatmap-phase-2-2026-08-21.md:339`.

I could not independently rerun Vitest or typecheck in this leg because the filesystem sandbox is globally read-only:

```text
Vitest: EPERM: operation not permitted, mkdir
'C:\Users\TATEND~1\AppData\Local\Temp\...\web'
```

```text
TypeScript TS5033: Could not write ... node_modules/.tmp/tsconfig.*.tsbuildinfo:
EPERM: operation not permitted
```

A detached worktree and an isolated clone both failed before creation:

```text
fatal: could not create directory of '.git/worktrees/...': Permission denied
fatal: could not create work tree dir ...: Permission denied
```

Accordingly, historical red commits could not be independently checked out and executed. Their structure is correct for the six actual red/green pairs, and the immutable progress record contains the red results. The four commits `29ab90f9`, `76ede394`, `9643ae53`, and `5b076275` are mutation-pin/strengthening commits, not claimed regression-red commits.

The exception is FINAL-N2: one new guard test was added in `35808b82` rather than its preceding red commit.

## Refuted candidates

| Candidate | Refutation |
|---|---|
| The B1 sort stall remains at 20 Hz | The scale pool is now one observation per second and bounded to the window; the recorded fixed benchmark has zero heartbeat stalls above 100 ms. |
| No-subscriber operation is still paying the book walk | It polls only the divergence monitor, then continues before `sample()`. This is the deliberate F1 continuity cost. |
| One failed store tier still shortens coarser tiers | Per-tier exceptions are isolated; the decoded-frame comparison and focused test pass. |
| A live callback failure can end the sampler | The slot boundary catches it, counts it, re-logs it, and continues. |
| The mailbox registry grows with product switches or reconnects | Three fixed product keys, four columns per mailbox, and provider teardown clearing give a hard bound of twelve retained columns. |
| A reconnect resurrects a removed heat topic | Reconnect sends the current `desiredTopics`, which `replaceTopics` overwrites on every route/query change. |
| Undecoded forwarding loses offsets or aliases transferred storage | Protocol routing preserves whole buffers and copies partial views before transfer. Decode and rejection containment occur once in the mailbox registry. |
| An unsupported heat topic breaks normal dashboard traffic | Subscribe rejection is tolerated; the older server retains/falls back to its normal topic behavior and does not count the client as a heat subscriber. |
| The compose settings imply that the store is armed | Store and live are read independently; NQ is explicitly live-only and main supports a missing writer. |
| A failed backend recreate publishes the staged frontend | Caddy is force-recreated only after successful `up -d`; the old bind inode remains served beforehand. |
| The current shared-tree changes contaminated the reviewed paths | Final status and `git diff 2f44f7e6 -- <15 reviewed paths>` were empty. |

## Shared-tree integrity

I made no filesystem changes.

The main tree as a whole was not unchanged during the review: another session advanced HEAD from `17f695bb` to `befc20a8` and changed the broad diff hash. The final broad status was:

```text
 M frontend/src/features/options/optionsHistory.test.tsx
 M frontend/src/features/orderflow/lastSession.test.ts
?? frontend/src/test/must.ts
```

Those are outside all 15 reviewed paths. At the end:

```text
REVIEWED_PATH_STATUS=
REVIEWED_PATH_DIFF_FROM_REV=
```

Thus every reviewed file remained byte-identical to `2f44f7e6`, but the requested broad `git diff -- src frontend/src docker-compose.yml` was not unchanged because of concurrent out-of-scope work.

## OUT OF SCOPE

No out-of-scope defect was used in this verdict. The refill migration and indicator/options/core/recorder changes were not reviewed. Only the heatmap hunks in `src/booksmart/main.py` were assessed.

**ACCEPT-WITH-FIXES — 0 blockers / 1 major / 2 minor — The reviewed deployment may proceed; the current rollout arms only NQ and none of these findings breaks its live path, but FINAL-M1 must be closed before any rollout expansion.**