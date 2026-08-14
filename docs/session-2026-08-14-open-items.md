# Session 2026-08-14 — status and open items, for an operator ruling

Written before any further action, so the view exists on disk rather than in a context window.
Every number below was measured in this session; the measurement time is stated wherever the
answer can move.

---

## 1. The item that needs a ruling first

🛑 **T20 / D226: the deploy shipped the commit the inventory names as blocking it.**

`docs/work-inventory.md:513` reads "THE DEPLOY IS BLOCKED, and it is blocked on `714a92b` alone".
The council verdict on that row is FIX FIRST. `714a92b` is in the image now running.

**Confirmed live, not relayed.** `src/booksmart/ai/context_engine.py:718-749` sets
`meta["hedging_pressure"]` from the restored payload and never sets `meta["options"]`. Both
consumers that grade options staleness read `meta["options"]`, so after a `hydrate_latest` the
options block has no freshness key at all, `_freshness_stamp` (`ai/specialists/runtime.py:720-734`)
returns `""`, and `skills/specialists/options.md:88-97` then applies its standing "at most 30
minutes" caveat. A restored value that is 22 hours old therefore reads to the specialist as fresher
than a live value that has aged out.

This is live on all three products, on the AI emission path.

**The fix is finished and unapplied**, at `tasks/t20-blocker-fix-unapplied.md`: three lines inside
the existing `if hp:` block, after line 740. Section 3 of that file carries a warning that must be
read with it — an existing green test asserts the defect as its premise and will go red when the
fix lands. That test needs re-pinning, not deleting.

Per the no-autonomous-fix rule this is handed over finished rather than applied. The decision is one
word: **apply**, **revert**, or **accept the label** as the documented behaviour.

---

## 2. What this session completed

| Item | Evidence |
|---|---|
| SVI 3-bucket composition bar (D235) deployed and verified on all three products | `composition_buy_pct` non-null: ESU6 2/2 (0.5055 to 0.5136), GCZ6 10/10 (0.4807 to 0.5747), NQU6 3/3 (0.4902 to 0.4996). Served bundle carries `COMPOSITION · 3 BKT`, and `PRESSURE · SLOW` returns zero occurrences in it |
| D224 PENDING DEPLOY block released | All five commits confirmed in the image: `83cf6c5`, `b54d0b8`, `7b55170`, `714a92b`, `fb1e961` |
| Deploy `6b1b72a-dirty` | DB migrated 0030 to 0034, health gate passed on 5 containers, caddy edge check passed |
| Seed gauges clean after the recreate | `completed=1`, `suites_failed=0`; `replay_rows` ES 26388 / GC 28882 / NQ 29534; `svi_buckets` ES 7 / GC 65 / NQ 21 |
| Gold `confirmation_buckets_default: 2` refused by its own gating measurement (D234) | `e3dce17`, `087333f` |
| Docker wedge recovered and the lesson recorded | `a748f23`; auto-heal had already recovered at 05:36:35Z in 60 s, so my restart was redundant and cost about another minute of darkness |

**A cost with no action attached:** 13 `ingest_loss_events` rows in the 10 minutes around the
recreate. That is a permanent hole in the tape, the second today after the wedge.

---

## 3. Re-measured today, and the status changed

- **T25 (filed 🚨 LIVE INCIDENT at 2026-08-13 15:50Z) is not reproducing at 2026-08-14 07:51Z.**
  Trade lag 7 to 9 s on all three products; minute bars 75 s, which is a closed bar and not a lag.
  ⚠️ **This is not a close.** 07:51Z is not the hour the row was filed at, and closing a row on a
  single sample taken at a quiet hour is exactly the trap that re-opened T5 (D203). Re-measure
  inside RTH before ruling on it.

- **T1 was answered on 2026-08-12** (`docs/deploy-notes.md:358`, and the numbers under T1/D169).
  The bridge is not where the tape is lost. Everything volume-anchored in Phase 10 that was waiting
  on that read is ungated.

- **A new PENDING DEPLOY has opened underneath this one.** HEAD is `d05ecf6`; the running image is
  `6b1b72a-dirty`, which is **9 commits behind**. `2058d2a` ("fix(cboe): parse the chain off the
  event loop") touches `src/`, and `src/` is not bind-mounted, so it is committed and not running.

---

## 4. Phase status

- **Phase 11 (UI polish):** all five items DONE (U1 through U5).
- **Phase 12 (DDIA alignment):** DONE — #150, #151, #152, #153, #156, #160, #161, #162.
  Open — #154 (MBO sequence gap detection, M), #159 (cross-subject ordering flips an inferred
  aggressor, M), #155 (`HistoryPlantLease` wired to nothing, M), #157 (ctx and ladder not persisted,
  M), #158 (no leader election for shared housekeeping, S after a ruling).
- **Phase 10 (tape integrity, then SVI):** open rows are T5, T6, T10, T4, T15, T18, T20, T21, T22,
  T23, T24, T25, T26. T2 is rooted with the fix written.

---

## 5. Open items, in recommended order

Rulings first because they are cheap and they unblock; then the security item, which is the one
piece of outstanding risk that no deploy resolves; then one deploy that carries all the code;
then diagnosis, closeout, design and housekeeping.

| # | Item | Why here | Kind |
|---|---|---|---|
| 1 | **T20 / D226 ruling** (section 1) | Live defect on all three products' emission path, fix already written, decision is one word | Ruling |
| 2 | **iVolatility credential rotation, vendor side** | Measured just now: `OIC_EMAIL`, `OIC_PASSWORD`, `OIC_USER_ID`, `OIC_BEARER_TOKEN` and `IVOL_BEARER_TOKEN` are still in the environment of both `booksmart-booksmart-1` and `booksmart-rithmic-bridge-1`. D217 deleted the code path; it did not revoke the credential. This is the urgent half and no deploy touches it | Operator only |
| 3 | **`.env.prod` seven-key removal** | The exact `sed` is recorded on the OIC row. Pairs with item 2 | Operator only |
| 4 | **Redeploy** | Carries whatever item 1 rules, plus `2058d2a` and the other 8 commits. One deploy, not two | Deploy |
| 5 | **T22: seed on cold Postgres loses warm-up on every recovery** | Newly diagnosable — `83cf6c5` is now deployed, so `suites_failed` is readable in production for the first time. It is the amplifier under the warm-up loss | Diagnosis |
| 6 | **T21: wedge detection gap** | 2136 s to detection against a bound of about 400 s. Same family as item 5; both sit under the recreate churn. Today's wedge is a fresh data point | Diagnosis |
| 7 | **No-LLM stop-loss check** (AFTER block) | Directional signals may emit with no stop. Cheap check, high consequence if it fires | Check |
| 8 | **Remaining AFTER-block checks** | `HEATMAP_` env vars gone from all three containers (#139); ES `min_cluster_volume` reads 45 (D168) | Check |
| 9 | **Browser check of the composition panel** | The panel link is verified by inference only (bundle string plus DB column). One look closes it | Check |
| 10 | **T25 re-measure inside RTH** | See section 3. Do not close it on the 07:51Z sample | Check |
| 11 | **CME maintenance break against the 3-bucket window** | Design ruling, not code. The break is empty on live tape and populated in history | Ruling |
| 12 | **Gold escalation follow-on to D234** | `bucket_volume: 400`, a gold-only p95 re-derivation of `regime_pressure_threshold`, and a rewrite of `tests/test_svi_pressure_calibration.py` | Design |
| 13 | **Housekeeping** | T5 "seed to a bucket target"; the remaining market-dynamics ledger backfill; the D-number per-file prefix ruling | Housekeeping |

---

## 6. Mention only, and the recommendation is no action

- `KitchenSink.tsx:290` carries a demo gauge still labelled `PRESSURE · SLOW`. It is not in the
  production bundle.
- `docs/frontend-spec/data-contracts.md` has a stale `SVIUpdate`. It was already stale, and `docs/`
  is gitignored.
- Dead `if (!enabled)` guards at `useFlowLive.ts:289` and the `!enabled` half of `:265`. Both
  pre-existing, so the do-not-delete-what-you-did-not-touch rule applies.

---

## 7. Still not measured

- Why the docker-desktop VM went down at about 05:00Z.
- The divergence where the auto-heal recorded three probe timeouts while a `docker ps` in this
  session returned a fast 500. Those are different failure signatures and nothing explains the split.
