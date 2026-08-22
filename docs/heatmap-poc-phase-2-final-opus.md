# Heatmap POC Phase 2, final council gate, opus leg

```
STATUS: in progress
LAST UPDATED: SLICE 1 (prior-finding closure audit) written, 28 prior findings audited against the
      code at 2f44f7e6. Source read complete (sampler, main.py, server.py, compose, all 5 frontend
      files + the 3 unchanged frontend files they reach). Worktree at 2f44f7e6 in use (inherited).
      Backend heatmap+ws+compose 419 passed and frontend heatmap+topics 58 passed are INHERITED
      results, not re-run by this leg.
LEGS: opus: blind review IN PROGRESS (this file) / codex: run by the CALLER, not visible here.
      This leg has NOT opened docs/heatmap-poc-phase-2-final-codex.md and will not.
CONFIRMED: (none yet - findings start after slice 2)
OUTSTANDING: slice 2 deploy-order answer, slice 3 B1 re-measurement, slice 4 mutation battery,
      then the frontend-consumer / compose / test-load-bearing questions.
```

> ⚠️ **PARTIAL, and it carries NO verdict. Committed by the caller, not by the leg.** This leg
> (`ac6f5790462b66779`) was killed by a session limit after writing slice 1. Slices 2 to 4, which
> are the deploy-order answer, the B1 re-measurement and the mutation battery, never ran, and the
> Findings section is empty because findings started at slice 2. **Read "25 of 28 closed" as one
> leg's closure audit, not as this leg's gate result.** The council verdict, if this leg does not
> finish, rests on the codex leg alone and on that fact being stated. The leg is re-dispatched at
> `tasks/heatmap-phase-2-2026-08-21.md`; the four resume facts are there.

**Revision under review:** `2f44f7e6dcdc8c28ddc4b9b578c9f6bd6838411b`
**Fix set:** 17 commits `0f1ae357..2f44f7e6`, 15 paths, 1,419 insertions / 103 deletions.
**Role:** this is the OPUS leg of a two-model council. It is blind to the codex leg by construction.
The caller consolidates.

**Main-tree baseline, recorded before any work started** (so drift caused by this gate is
distinguishable from the other session's):

```
$ git diff -- src frontend/src docker-compose.yml | git hash-object --stdin
ed08a9a18f6cba9c4e4c2f84b91b52f6d2cde9a9

$ git status --porcelain -- src frontend/src docker-compose.yml
 M frontend/src/features/options/optionsHistory.test.tsx
 M frontend/src/features/orderflow/lastSession.test.ts
?? frontend/src/test/must.ts
```

Those three belong to the OTHER session, not to this fix set. The fingerprint is re-checked at the
end of this report.

---

## Slice 1 - prior-finding closure audit, against the code

Audited against the source at `2f44f7e6`, not against `tasks/heatmap-phase-2-2026-08-21.md`. Where
the log and the code disagree the code wins, and the disagreement is stated.

Sources: `docs/heatmap-poc-phase-2-council-opus.md` (B1, B2, M1-M6, N1-N9),
`docs/heatmap-poc-phase-2-council-codex.md` (BLOCKER, MAJOR, MINOR 1, MINOR 2),
`docs/heatmap-poc-phase-2-rereview-opus.md` (F1-F6),
`docs/heatmap-poc-phase-2-rereview-codex.md` (BLOCKER 1, MAJOR 1, MAJOR 2). 28 ids in total; the
brief's "22" undercounts, because it does not separate the two codex rounds' same-named ids.

| id | claim | verdict | evidence at `2f44f7e6` |
|---|---|---|---|
| B1 | `_recompute_scale_ref` appends per SAMPLE, so 60 s = 1,200 entries at 50 ms and `sorted()` stalls the loop | **closed, mechanism** | `sampler.py:426` gates the append on `self._scale_samples[-1][0] != epoch_s`, so one entry per SECOND at any cadence. Deque bounded at `scale_window_seconds`+1 by `:436-438`. Residual cost re-measured in slice 3. |
| B2 | 20 Hz cost paid with no possible subscriber; the plan's "inert" deploy-order argument is false | **closed** | `sampler.py:322` `if emit is None and live_wanted is not None and not live_wanted(): continue`, per slot, before `self.sample()`. Wired at `main.py:2117-2119` to `ws_server.has_heat_subscribers`. |
| M1 | a client that never sent `subscribe` receives HEAT_COLUMN once any other client subscribes | **closed** | `server.py:911-920` re-checks explicit membership rather than trusting `_topics_allow`, which returns True for `topics is None` (`:890-892`). `has_heat_subscribers` (`:1121-1123`) counts only recorded sets. |
| M2 | BENCH 3 measures the two methods that are not the cost | **NOT closed - deliberately deferred behind the deploy** | `scripts/probe_column_stream.py` does not exist (`ls` -> No such file). The log at `tasks/heatmap-phase-2-2026-08-21.md:526,807,1417` puts 2.9/BENCH 3 *after* the deploy on purpose. See FINAL-O1. |
| M3 | `has_heat_subscribers` unpinned; the natural wrong implementation passes | **closed** | `tests/websocket/test_heat_stream.py:99-147` drives the wrong implementation (`any(self._topics_allow(...))`) by name and pins both directions (`:142` False, `:147` True). |
| M4 | drain order unpinned; draining heat FIRST passes the suite | **closed** | `server.py:964-976` orders control, replay, hot, heat. Pinned by `test_heat_stream.py:233` (`test_heat_does_not_evict_the_trade_tape`) and `:280`. |
| M5 | `_accumulate` does observable-free work with no store consumer - the POC's own NQ config | **closed** | `sampler.py:222` `if emit is not None:` guards the whole ladder. Pinned by `tests/heatmap/test_sampler.py:449`. |
| M6 | `HEATMAP_LIVE_ENABLED` gates the sampler's start, not its cost | **closed** | superseded by B2's per-slot gate; `server.py:1136-1144` docstring corrected to say so. |
| N1 | `HEATMAP_SAMPLE_INTERVAL_MS=0` crash-loops the product | **closed** | `sampler.py:115-119` raises, and `main.py:2085-2097` contains the raise so it costs the heatmap and not the product. Pinned `test_sampler.py:1414`, `test_store_wiring.py:439,492`. |
| N2 | an interval that does not divide 1000 silently corrupts the roll-up | **closed** | same guard, `1000 % interval_ms != 0`. Pinned `test_sampler.py:1441,1461`. |
| N3 | sampler docstring still reasons from the 1 Hz window | **closed** | `sampler.py:135-140` and `:417-425` both restate the window in seconds and name B1. |
| N4 | one exception from `live`/`emit` kills the stream for the process's life | **closed** | `sampler.py:297-352` per-slot try/except with `continue`. Pinned `test_sampler.py:1483,1545`. |
| N5 | 3.7% of grid slots missed at 20 Hz under a 10 ms co-resident ticker | **CARRIED, not closed** | log `:8-10,535` carries it deliberately into BENCH 3. Re-measured independently in slice 3. |
| N6 | `frameToWorkerMessage` / `HeatMailbox.accept` discard `byteOffset`/`byteLength` | **closed** | `frontend/src/services/ws/protocol.ts:250-252` takes `slice()` when the view does not span its buffer; `heatMailbox.ts:39-40` documents that its parameter is an ArrayBuffer so there is no offset to lose. |
| N7 | the disconnect guard in the heat branch is unreachable and its mutant survives | **closed** | guard deleted; `server.py:861-885` `_forget_client` drops `_client_topics` FIRST, which is what makes `self._client_heat[websocket]` at `:926` safe without a guard. Pinned `test_heat_stream.py:165-180`. |
| N8 | the deploy builds from the shared working tree, not from a fixed revision | **CARRIED, still true** | log `:1020` turns it into a deploy-time precondition. It is a live constraint on the deploy, answered in slice 2. |
| N9 | `heatMailbox.test.ts`'s manager arm uses one product, so a wrong-key mutant dies on a constant | **closed** | `frontend/src/features/heatmap/heatMailbox.test.ts:179` `keys each frame by the connection it arrived on, not by a shared id`. |
| codex-1 BLOCKER | the production browser has no heat subscriber and no consumer | **closed** | the whole frontend half of this fix set: `topics.ts:69-100`, `heatMailboxes.ts`, `WebSocketDataSource.ts:28,47`, `providers.tsx:67,98,100`, `ProductProvider.tsx:38,68,73`. |
| codex-1 MAJOR | BENCH 3 unbuilt and unrun, and it is the acceptance gate | **NOT closed - deferred behind the deploy** | same as M2. FINAL-O1. |
| codex-1 MINOR 1 | a queued frame is delivered after HEAT_COLUMN is unsubscribed | **closed** | `server.py:1361-1380` drops the pending heat slot on a subscribe that no longer names HEAT_COLUMN, after validation. Pinned `test_heat_stream.py:357,381,403` (all three arms: drop, keep, rejected-subscribe). |
| codex-1 MINOR 2 | the sample interval is unvalidated | **closed** | same as N1/N2. |
| F1 | the B2 gate carries `BboDivergenceMonitor`'s dwell across an unobserved gap | **closed** | `sampler.py:323-324` polls `_extra_flags()` on the skipped slot and discards the answer. Pinned `test_sampler.py:1090`. |
| F2 | `.env.prod` cannot express a one-product rollout | **closed** | `docker-compose.yml` NQ block declares `HEATMAP_LIVE_ENABLED: "true"` and `HEATMAP_SAMPLE_INTERVAL_MS: "50"` per service. Pinned `tests/test_compose_rollout_flags.py`. |
| F3 | the N1/N2 guard converts a config typo into an unrecoverable boot crash on every product | **closed** | `main.py:2085-2097` try/except returning None. Pinned `test_store_wiring.py:439,471,492`. |
| F4 | `broadcast_heat_column`'s docstring asserts the model B2/M6 refuted | **closed** | `server.py:1136-1144` rewritten and names the correction explicitly. |
| F5 | two `emit is not None` guards inside `_accumulate` can never be false | **closed** | `_accumulate` (`sampler.py:461-530`) calls `emit(...)` unconditionally at `:492` and `:515`; the single live guard is at the call site, `:222`. |
| F6 | N4's containment has no ceiling, no re-log, no counter, and it removed A-D32's shutdown report | **closed** | `sampler.py:159` `self.failed_slots`, `:165` `_RELOG_EVERY_SLOTS = 1200`, `:345` the re-log bound, `:356-371` the `finally` shutdown report. Pinned `test_sampler.py:1323,1345,1374`. |
| codex-2 BLOCKER 1 | the production browser still cannot create a heat subscriber or consume a frame | **closed** | as codex-1 BLOCKER. |
| codex-2 MAJOR 1 | a transient store-callback failure silently corrupts every coarser tier containing that slot | **closed** | `sampler.py:478-530` per-tier try/except, first failure re-raised so N4 still logs and counts. Pinned `test_sampler.py:1605,1669`. |
| codex-2 MAJOR 2 | the live-subscriber guard is correct but unpinned against being captured once | **closed** | `test_sampler.py:1000` (`test_run_still_samples_once_a_subscriber_arrives`) and `:1017` (`..._resumes_on_the_shared_grid`), plus `test_store_wiring.py:583` `assert gate.__func__ is type(ws_server).has_heat_subscribers`. |

**Closure audit result: 25 of 28 closed in code. Three are not closed, and all three are recorded
as deliberate:** M2 / codex-1 MAJOR (BENCH 3 unbuilt, moved behind the deploy), N5 (3.7% slot miss,
folded into BENCH 3), N8 (the build reads the working tree, turned into a deploy precondition).
None of the 25 "closed" claims in the log was found to be false against the code.

---

## Findings

(slice 2 onward)

## Refuted candidates

| id | candidate | why it is refuted |
|---|---|---|
| R1 | An unauthenticated / login-only socket could arm the 20 Hz book walk permanently: `_handle_subscribe` writes `_client_topics[ws]` (`server.py:1361`) and the login-only branch (`:581-594`) never calls `_forget_client`, so a leaked topic set carrying HEAT_COLUMN would make `has_heat_subscribers()` True forever with no client to deliver to. | Refuted at `server.py:1291`: `subscribe` is refused with `unauthorized` before reaching `_handle_subscribe`, and `_handle_login` (`:1397-1415`) issues a token WITHOUT setting `booksmart_authenticated`, so a login-only connection can never promote itself in place. The flag is set at handshake (`:1246-1259`) only. |
| R2 | `stop()` clears `_client_heat` (`server.py:550`) BEFORE `_client_topics` (`:554`), the opposite order to `_forget_client`, so it reopens the N7 window: `has_heat_subscribers` True with the mailbox already gone, and `self._client_heat[websocket]` at `:926` raises KeyError. | Refuted: `:542` clears `self._clients` first, so `broadcast_heat_column`'s fan-out loop (`:1151`) iterates an empty tuple; and `:548-554` contain no `await`, so no other coroutine can observe the intermediate state. |

## Open questions

(slice 2 onward)
