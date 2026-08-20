# Design-completeness gate on POC plan rev 2

**Provenance.** opus-planner, Opus 5 at max effort, run 2026-08-13. Recovered verbatim from the session transcript on
2026-08-14 and written to disk unedited, matching how council 1's review is held in
`docs/heatmap-poc-plan-council-review.md`. It was not written out when it was produced;
that omission, and why it was not surfaced at the time, is recorded in `tasks/lessons.md`.

Nothing below is edited, summarised or reordered. Where it conflicts with a later
measurement, the later measurement wins and the conflict is noted in
`docs/heatmap-feasibility.md`, not here.

---

**VERDICT: READY WITH GAPS** — the substance of 6 of the council's 8 items genuinely landed and the design is internally coherent, but four gaps stop a builder outright (BENCH 3 has no runnable transport, Step 0.7's mutation targets a test no step creates, Step 2.7 names an insertion point that cannot see its own discriminator, and D12's SUSPECT can never clear through the API D10 specifies), and four source files carry citation drift of 8 to 150 lines.

---

## 1. §0 disposition audit (plan lines 34-50)

| # | Council item (`docs/heatmap-poc-plan-council-review.md`) | Ruling | Evidence |
|---|---|---|---|
| 1 | Delete Step 0.1, substitute §22 BENCH 0, take Risk 1's STOP to operator (review:308-309) | **LANDED** | Step 0.1 deleted (plan:601-603); §22 numbers quoted (plan:172-181); Risk 1 closed at plan:938-942. Confirmed against `heatmap-feasibility.md:5016` "Ruled and applied 2026-08-12" and §46.5 (`:5208-5245`). The STOP was escalated and discharged before rev 2. |
| 2 | Rule F14's scope; S2 + Step 0.12 rewritten; decision-log entry with owner and removal trigger (review:310-312) | **LANDED, row mis-cites** | Branch B ruled (plan:79-81); S2 rewritten (plan:105-112); §5.1 entry has Owner (plan:930) and Removal trigger (plan:932-934), verified against `BridgeMetrics.cs` claim in feasibility §47.2 (`:5324-5333`). **But the row says "Step 0.12"; in rev 2 Step 0.12 is the pytest/ruff gate (plan:675-678) and the S2 work is Step 0.13 (plan:680-687).** Rev 1 numbering carried into the table. |
| 3 | Drive `mark_unseeded()` from the condition, not uptime (review:313) | **PARTIAL** | D10's five triggers (plan:326-336) and D11 (plan:376-379) are right. **Trigger 3, `OrderBook.clear()`, has no test arm and no mutation.** Step 0.8's seven arms (plan:646-649) cover `mark_unseeded`, CLEAR, NO_BOOK, snapshot and the clock, not `clear()`. Step 0.9's two mutations (plan:661-662) do not target it either. Also the counting is inconsistent: D10 lists 5 triggers (2 in-book), Step 0.10 says "four arms, one per non-book trigger" (plan:664) for 3 non-book triggers, and Step 0.11 says "Wire the four triggers" then names 3 sites (plan:670-672). A builder can ship Step 0.9 omitting the `clear()` line with every named test green. |
| 4 | SUSPECT latches, all three counters, mechanism 3 at 750 ms (review:314-315) | **PARTIAL** | Three counters verified present at `nats_feed.py:192,193,194`; latch at plan:388-391; D21 at plan:497-521 with the 750 ms figure matching `heatmap-feasibility.md:4506-4520`. `BboDivergenceMonitor(book,…)` is executable: `get_bbo()` returns `self._bbo`, written from the independent BBO stream at `main.py:6040`, while `get_depth(1)` is the reconstructed book — a real two-source comparison. **But the latch cannot be released.** D12 says SUSPECT clears "only by a `SNAPSHOT_IMAGE`" and Step 1.3 arm 11 tests it (plan:719), yet D10's `OrderBook` API (plan:367-368) is `_seeded`, `_unseeded_since`, `is_seeded()`, `seed_state()`, `mark_unseeded()`. A queue drop does not unseed the book, so `is_seeded()` never transitions and the sampler has no way to observe a snapshot. No snapshot counter or generation is specified. |
| 5 | Absolute-target clock (review:316-317) | **LANDED** | D22 at plan:523-561 with the drift-corrected loop; Step 2.4 (plan:777-788) uses it and mutates it back to `sleep(0.05)`. |
| 6 | Define `session_open_ms`, source, rollover, negative case (review:318) | **LANDED** | D4 (plan:244-271) retires the name, derives per sample, proves the negative case impossible, pins rollover through `absIdx`, and Step 1.3 arm 8 (plan:718) tests all three boundary values. Strongest row in the table. |
| 7 | Name the four broken tests, extend not shadow, drop the duplicate, `VALID_TOPICS`, own deque, fix 2.6 mutation, add mutations (review:319-321) | **PARTIAL** | Extend-not-shadow ✔ (0.3, 0.6, 0.10 all extend existing files); duplicate explained ✔ (plan:630-634); `VALID_TOPICS` ✔ (D23 + Step 2.4, and `server.py:154-183` is a hardcoded set so the change is self-contained); own deque ✔ (D13); 2.6 mutation fixed to offset 31 ✔ (plan:804-807). **Two failures:** the four broken tests are named but the fourth is mis-cited and under-specified (Finding 5 below), and **two further tests that Step 0.7 breaks are not named at all** (Finding 2). |
| 8 | Per-slot generation, wrap tests, force a re-derive in BENCH 4 (review:322-323) | **LANDED, row mis-cites** | D17 rewritten (plan:459-483); five wrap arms present; forced-re-derive arm present. **But the row says "Step 3.5 gets the five wrap arms; Step 3.6 gets a forced-re-derive arm."** In rev 2 the wrap arms are Step **3.2** (plan:834-840), Step 3.5 is the dev route (plan:855), Step 3.6 is the Playwright gate (plan:859), and the forced re-derive is Step **3.7** (plan:873-877). D17's own body repeats the error at plan:482: "Tested at five arms in Step 3.5." |

**Table verdict: 4 LANDED, 3 PARTIAL, 1 LANDED-with-stale-citation; 0 NOT LANDED.** The claim at plan:36 that "Nothing on this list is deferred" survives on substance. Rows 2 and 8 point council 2 at the wrong steps, which is the cheapest thing here to fix and the most visible if left.

---

## 2. Findings, most serious first

### F1 — BENCH 3 and S2's verification have no runnable transport. BLOCKS.
`docs/heatmap-poc-plan.md:739` (Step 1.6) "Run from the host (`scripts/` is not in the image)"; `:609` (Step 0.2) "host-run alongside `scripts/probe_mbp_depth.py`"; `:682` (Step 0.13) "Read `rithmic.command` from a host NATS subscriber."

Both halves are closed against the production stack:
- `Dockerfile` COPY block ends at `:19` `COPY config/ config/`. There is no `COPY scripts/`, so `docker compose exec booksmart python /app/scripts/...` fails.
- `deploy/docker-compose.caddy.yml:29-30` is `nats: ports: !reset []`, wiping `docker-compose.yml:166-167`'s `4222:4222`. Feasibility §48.1 (`docs/heatmap-feasibility.md:5415-5451`) measured `HostPortBindings={}` on the running container and states plainly: "Probes run inside a container … which is the correct method here and not a workaround." `scripts/probe_mbp_depth.py:109` still defaults `--url` to `nats://localhost:4222`.

So the script cannot run in the container and cannot reach NATS from the host. This blocks S3 (plan:114-118) and the Python clause of S2 (plan:107-109) — the two success criteria Phases 0 and 1 exist to produce. Note the plan already knows one half of the constraint and not the other, so it reads as settled.

**Smallest fix:** add one line to the build-artifacts block at plan:582-586 stating the probe transport, and pick one: add `COPY scripts/ scripts/` to the Dockerfile as part of Phase 0's rebuild (cleanest, since Phases 0/1/2 rebuild anyway), or bind-mount `./scripts:/app/scripts` on `booksmart-nq` only. Then change "Run from the host" at `:739`, `:609` and `:682` to the container form.

### F2 — Step 0.7 silently breaks two vitest tests, neither named, and its verify list cannot catch them. BLOCKS at Step 2.8.
`docs/heatmap-poc-plan.md:640-641`: "remove the three `mbo_*_count` fields from `frontend/contract/ws_contract.json` (`LIQUIDITY_MARKER` and `liquidity_markers`) and the matching TS types."

`frontend/src/services/mock/fixtures/contract.test.ts:44` asserts **exact** set equality:
```
expect(keysExcept(payload, 'eventType')).toEqual(new Set(contract.events[eventType]));
```
and `:65` does the same for history rows. The mock producers still emit all three fields: `frontend/src/services/mock/fixtures/events.ts:265-267` (LIQUIDITY_MARKER) and `frontend/src/services/mock/history.ts:384-386` (liquidity_markers). Dropping the fields from the contract fails both.

Step 0.7's verify (plan:642-644) is `tests/websocket/test_frontend_contract.py` + `npx tsc --noEmit` + a mutation. `tsc` will not catch it — both builders return `Record&lt;string, unknown&gt;`, so there is no excess-property check. **`npm run test` is absent from Step 0.7 and does not appear until Step 2.8** (plan:819), one phase later, where the failure reads as a Phase 2 regression.

The Python side is safe: `tests/websocket/test_frontend_contract.py:196` computes `required - actual`, so a shrunk contract passes.

**Smallest fix:** name `frontend/src/services/mock/fixtures/events.ts:265-267` and `frontend/src/services/mock/history.ts:384-386` in Step 0.7's change list, and add `cd frontend &amp;&amp; npm run test` to its verify.

### F3 — Step 0.7's mutation targets a test no step in the plan creates. BLOCKS.
`docs/heatmap-poc-plan.md:643-644`: "mutate `sample_count` back to the MBO sum and **the marker test asserting a non-zero count on an MBP-only book** fails."

No step writes that test. Step 0.6 (plan:628-634) writes the prompt test; nothing else in Phase 0 touches marker emission. The `sample_count` repoint at `dynamics.py` is a live-path behaviour change (it changes the value persisted at `models.py` and served to the frontend) and it carries **no red-first arm at all** — only a mutation clause pointing at a test that does not exist. This is precisely the S7 violation S7 was written to close.

**Smallest fix:** insert a red-first sub-step before 0.7: an arm in `tests/test_liquidity_indicator.py` driving MBP-only level changes and asserting `event.sample_count == acc.stacking_count + acc.pulling_count` and `&gt; 0` with all three `mbo_*_count` at zero. The file already has the harness at `:341-343`.

### F4 — Step 2.7's insertion point cannot see the discriminator it branches on. BLOCKS.
`docs/heatmap-poc-plan.md:810-814`: "add the mailbox to `frontend/src/services/ws/ConnectionManager.ts` dispatch (`:144-163`) **as an explicit branch on the heat `WorkerMessage` variant, placed before the `eventType` string check at `:150-151`**."

`dispatch` has signature `private dispatch(frame: Record&lt;string, unknown&gt;)` (`ConnectionManager.ts:144`) and is only ever reached from `case 'event': this.dispatch(msg.event)` at `:127`. The `WorkerMessage` union is switched on in `onWorkerMessage` at `:109-141`. A new `{ type: 'heat'; … }` variant is unreachable from `dispatch` by construction — a branch placed there is dead code that type-checks and never fires, which is the silent-success failure mode the plan elsewhere calls "the worst available symptom."

Rev 2 resolved the council's 2.6/2.7 inconsistency (review:226-228) correctly in the design ("the variant wins") and then wrote the wrong function.

**Smallest fix:** change `:811-812` to "add `case 'heat':` to the `onWorkerMessage` switch at `ConnectionManager.ts:111-141`, alongside `case 'event'` at `:126-128`." `dispatch` is not touched.

### F5 — Systematic citation drift in four files the plan did not re-verify. BLOCKS on `dynamics.py`.
Rev 2 explicitly re-verified `nats_feed.py` (plan:163-165) and `order_book.py` (plan:370-371). I confirmed both, plus every `websocket/server.py` and frontend TS citation, as exact. Four other files were not re-verified and have all moved:

| Plan cite | Actual | Delta |
|---|---|---|
| `dynamics.py:342` `sample_count = mbo_add + mbo_del + mbo_mod` (plan:155, :637) | `:477` | +135 |
| `dynamics.py:575-578` emits `mbo_event_counts_last_interval` (plan:154, :637) | `:725-728` | +150 |
| `dynamics.py:358-360` `liquidity.window_flush` fields (plan:158) | `:486-500` | +130 |
| `dynamics.py:79-81 / 181-185 / 234-240` accumulators (plan:154) | `:103-106 / :297-306 / :355-361` | +24 to +120 |
| `prompt_builder.py:1612-1618` the MBO prompt line (plan:156, :636) | `:1654-1660` | +42 |
| `tests/test_prompt_builder_render_fields.py:510` (plan:639) | `:578` | +68 |
| `tests/test_prompt_builder_render_fields.py:515-518` (plan:632) | `:583-586` | +68 |
| `main.py:1862` `order_book = OrderBook()` (plan:239, :731) | `:1900` | +38 |
| `main.py:1992` `product_spec.tick_size` (plan:240, :732) | `:2030` / `:2089` / `:2180` | +38+ |
| `main.py:5458` `await feed.subscribe([active_instrument])` (plan:394) | `:5509` | +51 |
| `indicators/liquidity/heatmap.py:163-217`, `:311-330`, `:593-597` (plan:212, :220, :76, :945) | `:171-…`, `:319-…`, `:601-609` | +8 |

The `dynamics.py:342` case is the one that bites: Step 0.7 says "repoint `dynamics.py:342` from `mbo_add + mbo_del + mbo_mod`", and `:342` is now `acc.pulling_count += 1` — one of the two values the repoint is meant to use. A literal edit is wrong and looks plausible.

Cause and consequence for task 5: the F16 build of §49/§50 rewrote `dynamics.py`. `dynamics.py:480` is `marker_state=marker_state`, **three lines below** the `sample_count` line Step 0.7 edits, inside the same `LiquidityMarkerEvent(...)` constructor. See F9.

**Smallest fix:** re-verify those eleven citations against HEAD at implementation start and correct them in place. Add one sentence to plan:163-165's re-verification note listing which files were checked and which were not.

### F6 — `HEAT_COLUMN` has no client-side type story. BLOCKS Step 3.5.
D23 (plan:566) adds `HEAT_COLUMN` to `VALID_TOPICS`, which is a plain frozenset at `server.py:154-183` (26 entries against the contract's 29), so the server change is self-contained. But the dev route must subscribe, and `ConnectionManager.subscribe` takes `readonly ContractEventType[]`, a union generated from `frontend/contract/ws_contract.json` (`frontend/src/types/events.ts:2,17`). Two branches, and the plan picks neither:
- Add `HEAT_COLUMN` to `ws_contract.json` → `frontend/src/services/mock/fixtures/contract.test.ts:29` `toHaveLength(29)` fails, `:44` demands a `buildEvent('HEAT_COLUMN', …)` fixture, and `tests/websocket/test_frontend_contract.py:200` demands a Python serializer fixture. Three new obligations for a binary frame that is not a contract event.
- Keep it out and cast, as `frontend/src/services/ws/topics.ts:26` already does: `'KILLZONE_UPDATE' as ContractEventType`.

**Smallest fix:** one sentence in D23 or Step 3.5 ruling the second branch and naming `topics.ts:26` as the precedent.

### F7 — S1's baseline is pinned to a commit the tree has left. Produces a false STOP at the first gate.
`docs/heatmap-poc-plan.md:94-95`: "The baseline is **5459 passed, 27 skipped, exit 0, ruff clean at `ca993d8`**, which is the state this plan starts from."

HEAD is `9fa3040`. Between `ca993d8` (2026-08-12) and now, the F16 work landed: `efab316`, `f8d74e0`, `d98be62`, `c90ecfd`, `d9b2fdc`, `6c25e41`, `1ecdc01`. `heatmap-feasibility.md:5519-5521` records `c90ecfd` alone adding "five tests … three of them red beforehand". The working tree also carries uncommitted edits to `tests/ai/test_prod_orchestrator_unchanged.py`, `tests/ai/test_wp4_prompt_byte_identity.py` and `tests/ai/test_skill_load_failure.py` from the parallel session. So 5459 will not reproduce, and Step 0.12 (plan:676-678) reads a mismatch as a STOP condition.

**Smallest fix:** Step 0.0 — re-run the gate at the actual start commit, record `&lt;count&gt; passed, &lt;count&gt; skipped at &lt;sha&gt;` into S1, and state that the SHA travels with the number.

### F8 — Step 3.3 is the largest behaviour change in the plan and carries no red-first and no mutation.
`docs/heatmap-poc-plan.md:842-847`. Step 3.3 writes the whole `HeatmapEngine.ts`: ring texture, `texelFetch`, per-column upload, re-derive on base-tick departure, palette, `UNSEEDED` rendering nothing, `UNCONFIRMED` rendering with a distinct treatment, and missing-index/`SUSPECT`/`DIVERGED` scars. Its verify is "`npx tsc --noEmit` clean; 3.1 and 3.2 pass; **unit tests for the re-derive trigger pass**."

Three problems: the re-derive tests are described so loosely that two implementers write different tests (no arm list, no threshold values, no boundary); there is no mutation; and the render half of **S5** (plan:126-128, "renders nothing and says so, visibly … proven by tests") is pinned nowhere — Step 1.3's `UNSEEDED`/`UNCONFIRMED` arms are server-side flag arms, not render arms. Colour and layout are exempt under `AGENTS.md`; "renders nothing when unseeded" and "a gap renders as a scar" are not.

**Smallest fix:** split 3.3 into a red-first `reDerive.test.ts` with named arms (base_tick inside the middle 1024 → no re-derive; one row outside on each side → re-derive; mutation: widen the threshold to 2048 and the boundary arms die) and a red-first `renderState.test.ts` asserting the three states produce three distinguishable outputs on a stub GL context.

### F9 — The "different surface" claim at plan:24-27 is true of doctrine and false of files.
`docs/heatmap-poc-plan.md:24-27` says §49 and §50 are "a **different surface**: backend label semantics in `dynamics.py`, the prompt doctrine and the bias tracker, none of which this plan touches. Confirmed by search, not by assumption; this document mentions `marker_state` nowhere."

The `marker_state` search is sound and the doctrine surfaces genuinely do not overlap. But `dynamics.py` is named in that sentence as the other surface, and **Step 0.7 edits `dynamics.py`**, in the `LiquidityMarkerEvent(...)` constructor at `:455-483`, three lines from `marker_state=marker_state` at `:480`. Two sessions share this tree with no branches. The evidence of collision is already visible: every one of the plan's `dynamics.py` citations is pre-F16 (F5 above).

**Smallest fix:** rewrite `:24-27` to "§49/§50 move no decision here, but F16 rewrote `dynamics.py`, which Step 0.7 edits; re-verify every `dynamics.py` citation at implementation start."

### F10 — BENCH 3 measures a loop that Phase 1 does not contain.
`docs/heatmap-poc-plan.md:743-745`: "The period distribution is the arm that answers whether D22's absolute-target clock actually holds on Linux under load." D22's clock is written in Step **2.4** (plan:777), inside `_heat_broadcast_loop` in `server.py`. Step 1.6's `scripts/probe_column_stream.py` (plan:736-740) must therefore write its own loop, and the plan does not say it must be D22's. If the probe uses a naive sleep, BENCH 3's period distribution measures the probe and certifies nothing about production. This is an ordering dependency stated in prose and absent from the step order.

**Smallest fix:** move the drift-corrected loop into `src/booksmart/heatmap/sampler.py` as `ColumnSampler.run(emit)` in Step 1.4, have both `probe_column_stream.py` and `_heat_broadcast_loop` call it, and state that in D22.

### F11 — Step 2.4's mutations reference two tests that no red-first step creates.
`docs/heatmap-poc-plan.md:786-788`: "remove the subscriber gate and **a test asserting `sample()` is not called with zero subscribers** dies; replace the absolute target with `sleep(0.05)` and **a fake-clock test asserting one column after a 1 s jump** dies." Neither is among Step 2.3's four arms (plan:768-775). Both are named only in D23 (plan:576) and D22 (plan:559-560). Same shape as F3, lower severity because the tests are described precisely enough to write.

**Smallest fix:** add both as arms 5 and 6 of Step 2.3.

### F12 — The fourth broken test's disposition is under-specified.
`docs/heatmap-poc-plan.md:639`: "delete the now-broken assertion at `tests/test_prompt_builder_render_fields.py:510`". The real target is `test_f15_markers_render_mbo_counts_line` at `:575-580`, which has **three** assertions (`:578`, `:579`, `:580`) and exists for no other purpose. Delete the assertions and a test remains that asserts nothing; delete the function and the disposition differs. §0 row 7 claims all four are "named with dispositions"; this one is named at the wrong line with an ambiguous disposition.

**Smallest fix:** "delete the whole of `test_f15_markers_render_mbo_counts_line` (`:575-580`); Step 0.6's new test replaces it. `test_f15_markers_omit_mbo_line_when_absent` (`:583-586`) stays green and is unaffected."

### F13 — The plan's blocked-probe list is the version `AGENTS.md` retracted the same day.
`docs/heatmap-poc-plan.md:982-985`: "Production DB reads via `docker compose exec psql`, `scripts/deploy.ps1` and `schtasks /Create` are refused by the permission layer."

`AGENTS.md` re-measured this on 2026-08-13 and two of three are wrong: `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "…"` runs and returns rows, and `schtasks /Query` works from PowerShell. Only `scripts/deploy.ps1` survives. A builder reading Risk 8 will route around a probe that works.

**Smallest fix:** replace with "~~`scripts/deploy.ps1` is blocked;~~ nothing else this plan needs is. Re-test before repeating that a probe is blocked."

⚠️ **ANNOTATED 2026-08-20. The finding was right and its prescribed replacement has since expired, which is this finding's own lesson landing on itself.** F13 caught the plan repeating a list `AGENTS.md` had retracted; the fix it prescribed kept the one entry that survived the 2026-08-13 re-measurement, and the operator removed that entry too on 2026-08-16 (`tasks/operator-rulings.md:385-393`). So the correct text is now "nothing this plan needs is blocked **by a rule**", and the re-test clause the finding added is what catches it. The qualifier is load-bearing: the Claude Code classifier is a separate gate the ruling does not reach, and it still denies the deploy on some attempts and not others (`tasks/book-persistence-plan.md:1004-1009`, D288). The plan itself has been corrected at both sites: §0.13 in rev 4, and Risk 8, which was still asserting the old answer until today. This annotation is left rather than the line rewritten, because a gate report is a dated record of what was found and the drift is the more useful thing to preserve.

### F14 — Not-blocking, worth one line each
- **Step 3.6's gate has no filename, no npm script, and no place in the final gate.** `frontend/package.json:13-30` shows the convention is one `headless-*.mjs` per surface plus a `headless:*` script. Step 3.6 (plan:859) says "in the style of `frontend/scripts/headless-check.mjs`" and Step 3.8 (plan:881-882) omits any headless command, so the new gate is never run by the plan's own close.
- **No deploy command is given** for the three "rebuild the Python image, recreate `booksmart-nq`" steps (plan:680, :820), in a plan that is otherwise command-exact. ~~`scripts/deploy.ps1` is blocked, so the compose form should be written out once.~~ ⚠️ **2026-08-20: the reason expired on 2026-08-16, the recommendation did not.** `deploy.ps1` is not blocked, but the plan still wants the compose form written out, for a different reason it discovered later: rev 4 at plan §0.13 needs **two named services with an ordering between them**, which `deploy.ps1` does not express. Right conclusion, wrong premise, and the premise is what would have been inherited.
- **Step 1.5's "logs the sampler's construction"** (plan:734) specifies no event key, against the repo's stable-key `structlog` convention.
- **Step 0.11 mutates 3 of its 4 arms** (plan:672-673): no mutation is named for the `_handle_bridge_restart` trigger.
- **Step 3.4 has a red and no mutation** (plan:849-853).
- **Step 2.7 has a red and no mutation** (plan:809-815) for the ConnectionManager branch itself.

---

## 3. Red-before-green and mutation discipline (task 3)

S7 (plan:134-138) holds for the four steps it names — 1.1, 2.5, 2.7 and 3.1 all now carry an explicit stub-then-assert clause (plan:704-706, :794-795, :814-815, :832). Beyond those four it does not hold uniformly. Full sweep of all 26 steps:

- **Correctly exempt as measurement:** 0.2 (says so explicitly at plan:609), 1.6, 3.7. **Gates, nothing to pin:** 0.12, 1.7, 2.8, 3.8. **Wiring/route only:** 1.5, 3.5.
- **Red + mutation, complete:** 0.3+0.4, 0.5, 0.6, 0.8+0.9 (except `clear()`), 0.10+0.11 (3 of 4 arms), 1.1+1.2, 1.3+1.4 (partial, below), 2.1+2.2, 2.3+2.4 (partial, F11), 2.5+2.6, 3.1, 3.2, 3.6.
- **Behaviour change with no red at all:** the `sample_count` repoint and the contract-field removal in Step 0.7 (F3, F2).
- **Behaviour change with a red and no mutation:** Step 2.7, Step 3.4.
- **Behaviour change with neither:** Step 3.3 (F8) — and it is the step that carries S5's and S6's render halves.
- **Arm-level gaps inside Step 1.4** (plan:727-729 names five mutations for twelve arms in Step 1.3): unmutated are arm 1 (`base_tick` → row 0), arm 2 (`base_tick+1023` → row 1023), arm 4 (clamp + `SATURATED`), arm 5 (`UNSEEDED` → `row_count 0`), arm 6 (`UNCONFIRMED`), arm 8 (day-boundary indices) and arm 11 (`SUSPECT` clears on snapshot — unimplementable, §0 row 4).

§0 row 7's claim that "Every behaviour-changing step now carries a mutation clause" is true at step granularity for every step except 2.7, 3.3 and 3.4. S7's own wording is "**every behaviour change**", which is arm granularity, and at that granularity it is not met.

---

## 4. Are the six operator decisions non-blocking for Phases 0-3? (task 4)

Yes, all six. Checked one at a time for the Phase-0-to-3 work that would stall on the opposite ruling:

1. **F12 (host surface)** — D19 (plan:489-490) and Step 3.5 keep it open by building on a dev-only route; an opposite ruling adds a mount, it does not change anything built. Non-blocking. The related client-typing gap (F6) is an internal omission, not this decision.
2. **Single-canvas rule for B1** — Phase 3 needs only the standalone reading, and Step 3.4 pins it mechanically (plan:849-853). Non-blocking.
3. **Trade bubbles** — out of scope; the column frame has no trade plane (plan:67-68). Non-blocking.
4. **Mechanism 2 at marking-only** — an opposite ruling adds a re-seed lever after D12's marking exists; no Phase 0-3 step is invalidated, and no success criterion depends on it. Non-blocking.
5. **`order_count` constant 1** — already true today: `ca993d8` made MBP the sole writer of the live level view, and MBP has always written `order_count=1` at `order_book.py:276`. F14 changes nothing about it. Verified. Non-blocking, and the plan says so correctly at :76-78.
6. **Bridge-side MBO orphan** — an opposite ruling adds a C# change and a bridge image rebuild on top; Phases 0-3 as written still execute, and only Step 0.13's second verify clause inverts. Non-blocking.

The plan's first sentence at plan:56 is correct as written. No serious finding on this axis.

---

## 5. Is the §45-§50 delta absorbed? (task 5)

- **§45** (`heatmap-feasibility.md:4917-5017`) — absorbed. D1's "what F14 no longer buys" (plan:197-204) restates it accurately, and Risk 1 is correctly closed rather than carried.
- **§46** (`:5020-5296`) — absorbed. §46.3's withheld-snapshot measurement drives the bounded wait (plan:348-365), §46.4 drives the D1 dependency note (plan:689-695), §46.6 answers open question 4 (plan:1018). All three check out against the source.
- **§47** (`:5299-5384`) — absorbed by construction, as claimed. §47.2's `mbo_active`/`mbo_count` becomes §5.1's removal trigger; §47.3's 1 Hz floor becomes D10's stated limit (plan:344-346); §47.4's 36.8 percent becomes F14's leading argument; §47.5 closes the `RITHMIC_INSTRUMENTS` question (plan:1016); §47.6's C# gating refinement is reproduced verbatim (plan:916-918).
- **§48** (`:5385-5451`) — **NOT absorbed.** §48 proper is corroboration and moves nothing, as the plan says. **§48.1 is a different matter and the plan does not reference it anywhere.** It is the section that closes the host-side NATS path, and it directly refutes the transport in Steps 0.2, 0.13 and 1.6. This is Finding F1 and it is the single most consequential item in the delta.
- **§49 / §49.1 / §50** (`:5453-5558`) — the parent's expectation is confirmed on the narrow question and wrong on the broad one. §49.1's *stated rule* (a change spanning `src/` and a bind mount ships on two clocks, the bind-mounted piece ungated) does technically apply: Phase 2 spans the Python image and `frontend/dist`, which the plan names as a bind mount at plan:584. Severity is low — Step 2.8 orders them inside one step, and a half-landed Phase 2 degrades to "nothing renders" (D23's subscriber gate means the server loop does not even run without a client), not to a system that asserts something false. One line in the build-artifacts block would close it. The plan touches no `skills/` or `config/` file, confirmed by reading §4 in full, so §49.1's actual incident class cannot recur here. **But §49/§50's file footprint does reach the plan**, via `dynamics.py` — Finding F9 and F5.

The plan's characterisation at plan:24-27 therefore holds for decisions and fails for files.

---

## 6. Correctness observations — out of my scope, handed to council 2

Recorded briefly, not investigated:

1. **D12's SUSPECT latch may be unclearable in principle, not just unspecified.** Even given a snapshot counter, `heatmap-feasibility.md:5087-5169` (§46.3) measured that a command-driven re-subscribe returns **no** `SNAPSHOT_IMAGE`. So on the roll path a latched SUSPECT would persist until the next connection-level reconnect. That is the same failure shape §46.3 forced a bounded wait for on `UNSEEDED`, and D12 has no equivalent bound.
2. **D13's `HEAT_QUEUE_SIZE = 40` versus D22's resync branch.** D22 resynchronises `k` when more than one period late (plan:547-551), so the sampler never emits a burst; combined with a 40-deep heat deque, the plan may have two independent catch-up suppressors where one would do. Worth a look for redundancy, not for correctness.
3. **`scale_ref` recomputed every 200 columns over a 50,000-sample ring** (D8, plan:310) is 10 s of recompute cadence over roughly 40 minutes of samples at 1024 rows x 20 Hz. Whether that window is stable across a session open is untested and BENCH 3 is asked to answer it, which reads right, but the two numbers are not obviously commensurate.
4. **`OrderBook.iter_band(lo_price, hi_price)`** (Step 1.4, plan:724) takes prices while D7's band is defined in ticks, and `_levels` is keyed on float prices. Step 1.3's arms 1, 2 and 3 pin both endpoints, so the boundary is covered by test; the float conversion rule itself is not stated.

---

*Run cost, from the transcript: 170,922 subagent tokens, 67 tool uses, 12 minutes wall clock.*
