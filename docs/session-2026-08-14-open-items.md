# Session 2026-08-14 — status and open items, for an operator ruling

Written before any further action, so the view exists on disk rather than in a context window.
Every number below was measured in this session; the measurement time is stated wherever the
answer can move.

---

> ✅ **CLOSE-OUT, later on 2026-08-14.** The operator ruled **apply** on item 1 and authorised the
> close-out. Items 1, 4, 7 and 8 are now done and the outcome is recorded as **D237**. Items 2 and 3
> remain operator-only and are the outstanding risk. Everything else below stands as written and
> carries forward. Section 8 is the close-out record.

## 1. The item that needs a ruling first

✅ **RULED: apply. Applied, deployed and verified. Recorded as D237.** The section below is left as
it was written, because it is the diagnosis the ruling was made on. What changed is in section 8.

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
| 1 | ✅ **T20 / D226 ruling** (section 1) | Live defect on all three products' emission path, fix already written, decision is one word. **RULED apply. Done: `b05eafc`, deployed, D237** | Ruling |
| 2 | **iVolatility credential rotation, vendor side** | Measured just now: `OIC_EMAIL`, `OIC_PASSWORD`, `OIC_USER_ID`, `OIC_BEARER_TOKEN` and `IVOL_BEARER_TOKEN` are still in the environment of both `booksmart-booksmart-1` and `booksmart-rithmic-bridge-1`. D217 deleted the code path; it did not revoke the credential. This is the urgent half and no deploy touches it | Operator only |
| 3 | **`.env.prod` seven-key removal** | The exact `sed` is recorded on the OIC row. Pairs with item 2 | Operator only |
| 4 | ✅ **Redeploy** | Carries whatever item 1 rules, plus `2058d2a` and the other 8 commits. One deploy, not two. **Done: `17a6095-dirty`, DB at head, health and caddy gates passed** | Deploy |
| 5 | **T22: seed on cold Postgres loses warm-up on every recovery** | Newly diagnosable — `83cf6c5` is now deployed, so `suites_failed` is readable in production for the first time. It is the amplifier under the warm-up loss | Diagnosis |
| 6 | **T21: wedge detection gap** | 2136 s to detection against a bound of about 400 s. Same family as item 5; both sit under the recreate churn. Today's wedge is a fresh data point | Diagnosis |
| 7 | ✅ **No-LLM stop-loss check** (AFTER block) | Directional signals may emit with no stop. Cheap check, high consequence if it fires. **PASS: `GCZ6:COMEX SHORT 4380.2`, stop non-NULL** | Check |
| 8 | ✅ **Remaining AFTER-block checks** | `HEATMAP_` env vars gone from all three containers (#139); ES `min_cluster_volume` reads 45 (D168). **Both PASS** | Check |
| 9 | **Browser check of the composition panel** | The panel link is verified by inference only (bundle string plus DB column). One look closes it | Check |
| 10 | **T25 re-measure inside RTH** | See section 3. Do not close it on the 07:51Z sample | Check |
| 11 | ✅ **CME maintenance break against the 3-bucket window** | **RULED: no code change (section 14).** The stated reason here, "empty on live tape and populated in history", is refuted by measurement: `trades` holds 0 break-window rows from either writer over 10 days. The real crossing is the re-seed's 8-hour lookback, it is deliberate, and the 10- and 50-bucket pressure windows carry it 3x and 17x longer than the bar does | Ruling |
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
- ~~How often a hydrate actually carries a genuinely old payload.~~ **MEASURED. See section 11.**

---

## 8. Close-out record, 2026-08-14

**Ruling:** apply. Operator authorised the recommendations and the close-out in one turn.

### What shipped

| | |
|---|---|
| Fix | `b05eafc` — `src/booksmart/ai/context_engine.py` grades `meta["options"]` from the restored read, guarded so it never overwrites a real snapshot grade and never fires on a payload with no timestamp |
| Tests | `tests/ai/test_context_engine_freshness.py` — two new tests, plus one existing test corrected because it asserted the defect as its premise |
| Red first | The new test failed on `KeyError: 'options'`, which is the defect itself rather than an assertion mismatch |
| Suite | 5,610 passed, 27 skipped. `ruff check src scripts tests` — All checks passed |
| Deploy | `17a6095-dirty`. DB migrated to head, health gate passed on all five containers, caddy edge check passed |
| In-image proof | `grep -c 'not in meta' /app/src/booksmart/ai/context_engine.py` returns 1 inside `booksmart-booksmart-1`. The fix is confirmed running, not inferred from the tag |
| Post-deploy health | Seed `completed=1`, `suites_failed=0` on all three. `replay_rows` ES 39,181 / GC 36,567 / NQ 38,075. Feed lag 2 to 6 s |
| Infra | `timescaledb` (up 3 h) and `nats` (up 38 h) were **not** recreated, so this deploy cost no `ingest_loss_events` |
| Decision | **D237** in `docs/work-inventory.md` |

### The finding that was not in the plan

`tasks/t20-blocker-fix-unapplied.md:140-143` prescribed a mutation and named the test that would
catch it. **The mutation survived: 1,375 `tests/ai` tests passed with that half of the guard
removed.** The guard only runs when the hedging payload carries its own timestamp, and every
snapshot test in that file builds its payload from a helper that sets none, so the named class of
test could not reach the branch under any input. The guard's second clause had never been pinned by
anything. The second new test exists because of that measurement. Recorded in `tasks/lessons.md`
(`80068d2`): run every prescribed mutation and check **which** test dies, not merely that one does.

### Carrying forward, and what is still risk

🛑 **Items 2 and 3 are untouched and operator-only, and item 2 is the only outstanding security
exposure on this list.** `OIC_EMAIL`, `OIC_PASSWORD`, `OIC_USER_ID`, `OIC_BEARER_TOKEN` and
`IVOL_BEARER_TOKEN` were measured present in the environment of both `booksmart-booksmart-1` and
`booksmart-rithmic-bridge-1`. D217 deleted the code path; the credential stays valid at the vendor
until it is rotated there. No deploy changes this.

~~⛔ **The larger half of T20 is not fixed.** `ai/mech_dimensions.py:860-874` still turns a 22-hour
restored row into `state=CONTINUATION bias=LONG degraded=False` with a weight-1.0 `DimVote`. The
fix shipped here makes the *label* honest for the specialist; it does not stop the mechanical
dimension voting full weight on a day-old read.~~

✅ **FIXED at 11:34 on 2026-08-14 by `63370a2`, after this section was written.** `_hedging_stale`
(`mech_dimensions.py:865`) now runs first in `classify_options` and returns
`DEFER(failure_class="hedging_data_stale")` on a payload outside the pipeline's coverage horizon,
so the mechanical dimension no longer votes full weight on a day-old read. `b330ce4` repaired an
encoding the mutation pass mangled in the same file. **Both are committed and NOT yet running**;
they are in the deploy that carries this section. The sizing is section 11, corrected: NQ 48.3 %,
ES 6.9 %, GC 3.4 %.

Also carrying forward, unchanged from section 5: item 5 (T22), item 6 (T21), item 9 (browser check
of the composition panel, not run — no browser was used this session), item 10 (T25 inside RTH),
item 11 (CME break against the 3-bucket window), item 12 (gold escalation follow-on to D234) and
item 13 (housekeeping).

---

## 9. Item 10 measured a different way, and it changes what T25 can be read from

A live sample inside RTH was not available at the time this was worked (09:30Z, RTH opens 13:30Z),
and one live sample is the trap that re-opened T5 anyway. The system records its own instrument for
T25's exact symptom, `system_metrics` `bridge` / `heartbeat_rtt_ms`, with ten days of history. That
allows every RTH window in the period to be read instead of one moment.

**Predictions stated before running:** the 08-13 incident hour shows p95 at or above 15,000 ms; a
healthy RTH hour sits under about 2,000 ms; and if T25 was a one-off, no later hour approaches it.

**Measured, `instrument='ES'`, RTH 13:30 to 20:00Z, ten days:**

| day | dow | RTT p50 | RTT p95 | loop lag p50 | loop lag p95 | distinct RTT values / samples |
|---|---|---:|---:|---:|---:|---:|
| 08-04 | Tue | 117,993 | 146,050 | 113.9 | 2,702 | 40 / 456 (8.8%) |
| 08-05 | Wed | 89,089 | 132,197 | 123.4 | 2,071 | 55 / 544 (10.1%) |
| 08-06 | Thu | 88,355 | 137,116 | 105.0 | 2,073 | 60 / 605 (9.9%) |
| 08-07 | Fri | 72,469 | 141,666 | 73.3 | 2,124 | 89 / 537 (16.6%) |
| 08-09 | Sun | 228 | 313 | 3.6 | 23 | 260 / 676 (38.5%) |
| 08-10 | Mon | 99,109 | 131,898 | 68.4 | 1,988 | 80 / 622 (12.9%) |
| 08-11 | Tue | 76,943 | 134,493 | 90.0 | 1,818 | 62 / 343 (18.1%) |
| 08-12 | Wed | 62 | 58,757 | 568.2 | 2,452 | 304 / 476 (63.9%) |
| 08-13 | Thu | 3,604 | 26,119 | 196.6 | 1,766 | 497 / 621 (80.0%) |

All values in milliseconds. 08-14 has no row because RTH had not opened.

🔴 **The day filed as a LIVE INCIDENT is the best day in the window on this metric.** 08-13 reads
p95 26 s against 132 to 146 s on 08-04 through 08-11. The row was filed on a real symptom and the
log capture in it (10 to 30 s round trips) agrees with the database for that day, so the reading is
not wrong; it is that nobody had looked at the preceding week, where the same metric was five times
worse and no row was ever opened.

❌ **The obvious reading, that those were starvation days, is REFUTED by control.** `event_loop`
`lag_ms` is *anti-correlated* with it: its worst day is 08-12 at 568 ms p50, which is the heartbeat
metric's second best at 62 ms. `specialist` `panel_latency_ms` p95 is 0 to 11 ms on every day but
one. Two independent latency metrics say those sessions were ordinary.

✅ **The distinct-value column is what resolves it, and the prediction was stated first:** if the
number is held rather than measured, distinct values will be a small fraction of the sample count.
**8.8% on 08-04, against 80.0% on 08-13.** The gauge was frozen. A p50 of 118,000 ms on 08-04 is
one held reading republished about eleven times, not a distribution, and roughly forty genuine
heartbeat replies were recorded across a six-and-a-half hour session where the 30 s send interval
predicts about 780.

🔑 **Premise check, and it is why this is not a fix task.** `69d9d9b` (2026-08-12 16:34,
"fix(rithmic-bridge): detect link death by frame arrival") is the only change to
`HeartbeatManager.cs` since the initial commit, and the break in the table is exactly there:
18.1% distinct on 08-11, 63.9% on 08-12, 80.0% on 08-13. The old maxima corroborate it, clustering
at 140,288 to 149,492 ms against the 150,000 ms reply timeout that commit removed. Live now, the
metric reads 30.3 to 148.5 ms with every consecutive sample distinct, against the 33.2 ms p50 the
class docstring records. **The behaviour was already fixed, one day before the incident row was
filed.**

⛔ **What survives as a live defect, and it is separate from anything `69d9d9b` did.** The gauge
still carries no age. `_lastRttMs` is written only in `HandleHeartbeatResponse`
(`HeartbeatManager.cs:128`) while `metrics.HeartbeatRttMs` is republished every second
(`Program.cs:133,143`), so if replies stop again the value freezes exactly as it did, and nothing
downstream can tell "the round trip is 118 s" from "there has been no reply for forty minutes".
The `> 5000 ms` WARNING (`monitoring/service.py:81-85`) reads the frozen number as current. The
bridge already publishes `heartbeat_count` and `last_heartbeat_utc` and `nats_feed.py:459-489`
extracts neither, so the fix is Python-side and needs no bridge rebuild.

📌 **Item 10 is NOT closed by this.** This closes the *bridge heartbeat* half of T25 with ten days
of evidence rather than one sample. The *feed lag* half, whether the newest exchange timestamp runs
behind wall clock inside RTH, still needs a live reading at 13:30Z or later; `trades` carries no
ingest timestamp (`ts`, `instrument`, `price`, `volume`, `side`, `aggressor_raw`, `trade_id`,
`source`), so lag cannot be recomputed from stored history and there is no substitute for the live
sample.

---

## 10. Item 5 (T22) re-diagnosed, and the cause I first wrote down was wrong

I diagnosed T22 as "the seed races a cold Postgres", committed a red test for it and implemented a
retry gate in the seeder. **All three were wrong and all three are reverted** (`c622537`). The gate
duplicated `wait_for_postgres` (`core/database.py:133`), which `e3700f6` added for this exact hole
and which `main.py:1826` already calls before the seed runs. Reverting also returns a pre-existing
test from 27.06 s to 0.06 s.

🔑 **The control that killed it.** `main.py:1853-1857` gates the recorder on the same
`postgres_ready` flag the boot gate sets. Had Postgres not been ready, `batch_writer` would be
`None` and that process would write no trades at all for its whole life. It wrote them in every
window where a seed came back empty, so the database was serving each time.

**The window reconstruction is exact, so the zero is real.** For the 13:58Z restarts the seed's own
predicate resolves to `[08-12 22:00Z, now)` over `source IN ('live','backfill_vp')`:

| product | rows available in its own seed window | `seed.replay_rows` recorded |
|---|---:|---:|
| GC | 40,444 | 40,444 |
| ES | 117,287 | 117,329 |
| NQ | **85,377** | **0** |

GC matches to the row, which is what validates the reconstruction; ES differs by 42 because the real
`now` was a few seconds later than the value I substituted. NQ read zero with 85,377 rows sitting in
its window.

**Twelve restart events are visible in the seed gauges across 08-13 and 08-14, and the zeros fall
into two groups.** Restart times come from gaps in the `heartbeat`/`alive` stream. For the NQ-only
cases the gap is corroborated rather than assumed: ES's `replay_rows` changes value at the same
instant, which requires a new process, and NQ's gap opens at the same microsecond.

- **All three products zero together: 09:11Z and 20:08Z.** The 09:10:10Z one is the recovery whose
  log capture recorded `CannotConnectNowError` on all five suites, already quoted in
  `seeder.py:127-129`. The 20:08Z one is new and no log survives it.
- **NQ zero alone: 13:58Z, 15:15Z and 16:34Z.** NQ restarted at all three and seeded zero each time,
  while ES and GC restarted within the same fifteen seconds and seeded 117k to 357k and 40k to 61k
  from the same database. NQ recovered at 18:28Z with 256,696.

**What is left, narrowed to two branches.** With the tape present, the window right, the database
serving and no timeout (`seed.completed` is 1 on every sample of all three products, so
`asyncio.wait_for` never fired), `replay_rows == 0` can only be:

1. the `trade_indicators` suite threw before its first row and `_run_suite` swallowed it, or
2. the query ran against a resolved instrument that matches no rows.

Branch 2 is constrained: `NQZ6` would have returned 25 rows in that window rather than 0, and the
provider falls back to a calendar-computed contract rather than to a root, so only a symbol matching
nothing at all yields exactly zero.

⛔ **The two are not separable from data that still exists**, because the 08-13 container logs went
with the recreate and `seed.suites_failed` did not exist until 05:58Z on 08-14. That gauge is now
deployed, reads 0 across all six seeds since, and `_run_suite` already logs the traceback with
`exc_info=True`. **The next occurrence names its own cause with no further change.** On that reading
T22's instrument is complete and what remains is an occurrence, not work.

---

## 11. How often a hydrate carries a genuinely old payload (section 7, third bullet)

**Measured against the 29 real recoveries in `docker-autoheal.jsonl`, not a uniform-restart proxy.**
For each recovery the payload a hydrate would restore is the newest `hedging_pressure` row written
before that moment, and its age decides which of three outcomes the process gets.

| product | fresh | hydrated AND stale | refused, past 24 h | defect share | median defect age |
|---|---:|---:|---:|---:|---:|
| ES | 27 | 2 | 0 | 6.9 % | 824 min |
| GC | 28 | 1 | 0 | 3.4 % | 763 min |
| NQ | 12 | **14** | 3 | **48.3 %** | 743 min |

"Fresh" is inside the pipeline's own coverage horizon (`coverage_complete`, two pipeline intervals,
1 h). "Refused" is past `HYDRATE_MAX_AGE` (`options/engine.py:53`, 24 h), which `engine.py:1208`
declines outright, so it is a different and safer outcome than a stale payload that is accepted.

⚠️ **The proxy figure in the T20 commit overstated two products badly.** It assumed a uniform
restart distribution and read 29.8 % ES, 26.3 % GC, 60.4 % NQ. Against real recovery times that is
about 4x too high on ES and about 8x too high on GC. NQ is what survives, and it is the finding:
**about half of NQ's recoveries restore a payload that is stale and accepted.**

**Control.** ES and GC run identical hydrate code, the same constant and a near-identical restart
history, which isolates the cause to the poll duty cycle rather than to the hydrate path. NQ's is
the narrowest of the three: `nq.py:81` sets `rth_only=True`, so its options poll window is 09:15 to
16:30 ET and its `hedging_pressure` writes stop overnight and all weekend, while `es.py:83` sets
`False` and polls near 24x5.

**This sized the remaining half of T20** (section 8, "the larger half"): the mechanical dimension
voted full weight on a restored row, and on NQ that row is stale on roughly half of all recoveries.

✅ **That half is now fixed, by `63370a2` at 11:34.** These are the numbers the guard is sized on,
and the `mech_dimensions.py` docstring was corrected to carry them: the commit originally quoted
the superseded 29.8 / 26.3 / 60.4 % proxy from this section's own warning.

---

## 12. Item 6 (T21) measured, and the question the script left open is settled

**Probe:** all 123 records of `C:\booksmart-logs\docker-autoheal.jsonl`, 2026-08-06 to 08-14, with
`probeSeconds` printed next to `downSeconds`.

**Prediction stated first:** if `probeSeconds` is near 100 on the long records the loop holds its
bound and the missing time is outside it; if it is near 2,000 the loop overran its own bounds.

✅ **The loop holds. `probeSeconds` is 100 to 145 s on all 15 instrumented records**, against the
~100 s the defaults predict. `docker_autoheal.ps1:250-256` records this as an open question and says
one number on the record would settle it. It is settled: the probe loop is not where the time goes.

**Detection latency, 31 wedges over 8 days:**

| | |
|---|---:|
| `downSeconds` min / median / max | 22 / 521 / 4,226 |
| past a 400 s bound | 22 of 31 |
| past a generous 700 s worst case | 10 of 31 |

700 s is the honest bound rather than 400: the last healthy probe can fall a full 300 s tick before
the wedge starts, the next tick is up to 300 s after it, and probing costs about 100 s. Ten records
are past even that.

**The largest gap, 2,136 s on 08-14, is not explained, and the instrument that would explain it is
switched off.**

- Last healthy probe 04:59:56Z, wedge declared 05:35:32Z.
- **Nothing at all was logged in between.** Every branch that reaches a decision either logs
  (`wedge-detected`, `skipped`) or advances `lastHealthyUtc`. So no run completed for about seven
  consecutive ticks.
- ❌ **Host sleep is refuted by control.** No `Kernel-Power` 42/107 pair spans the window; the host
  was awake. The only such pair in nine days is a 2 s transition on 08-12 at 06:25:52Z, which lands
  on the exact second of that day's wedge detection.
- The task is configured correctly and is firing: repeat every 5 minutes, no end, `Last Result 0`,
  and both `lastRunStartedUtc` and `lastHealthyUtc` advanced on the current tick, so the state write
  is not silently failing now.
- The stack was flapping rather than flat: all three products published `system_metrics` at 05:03
  to 05:04Z and again 05:16 to 05:19Z, and were dark 05:04 to 05:16Z and 05:19 to 05:37Z.

⛔ **`Microsoft-Windows-TaskScheduler/Operational` is DISABLED** (`IsEnabled=False`), so it carries
no record of whether the task fired. **Its silence is a false negative and must not be read as "the
task did not run".** Enabling it is the one cheap change that makes the next occurrence decidable.
It is a host setting, so it is handed over in section 13 rather than applied.

**Three questions the script poses in its own comments, answered free from the same log:**

- `:45-50` asks whether the stale host port-proxy "really does recur every time, which nobody
  currently knows". **It recurs on 22 of 29 recoveries, 76 %.** Not every time, and common enough
  that the HTTP check earns its place.
- `:42-44` treats relaunching Docker Desktop as an escalation, assuming it usually rebuilds the VM
  unprompted. **It did, on 28 of 29 recoveries**; `desktop-relaunched` fired once.
- `engineBackSeconds` over the 29 recoveries: **median 49 s, max 207 s.** This is the number T22's
  neighbour turns on, because it is how long the database can be unavailable to a product process
  that has already started.

**And the likely driver of the wedge rate itself, measured now:**

| | |
|---|---:|
| containers resident | 6.84 GiB |
| WSL VM total | 7.756 GiB |
| `MemAvailable` | **277 MiB (3.5 %)** |
| largest single container (`booksmart-nq-1`) | 2.871 GiB (37 %) |

The script's header names a `.wslconfig` cap as one durable fix and says the wedge rate is the input
that fix has to be argued from. The rate is now measured at **31 wedges in 8 days**, and the VM is
running at 96.5 % memory use. That is the argument, and the direction is to raise the cap, not lower
it.

---

## 13. Handed over, finished but unapplied

Each of these is blocked on a rule rather than on effort, so it arrives with the exact command and
the reason, and the decision is one word.

| # | What | Exact action | Why I did not do it |
|---|---|---|---|
| A | Make the next wedge decidable | `wevtutil sl Microsoft-Windows-TaskScheduler/Operational /e:true` (elevated) | Host system setting. Without it, section 12's central question cannot be answered on the next occurrence either |
| B | Give the VM headroom | Raise `memory=` in `%USERPROFILE%\.wslconfig` above the current 8 GB default on this 16 GB host, then `wsl --shutdown` | Host system setting. Measured driver: 277 MiB available of 7.756 GiB |
| C | iVolatility credential rotation | Rotate `OIC_*` and `IVOL_*` vendor-side at iVolatility | Vendor account action, operator only. Unchanged since section 8 and still the only outstanding security exposure |
| D | `.env.prod` seven-key removal | The `sed` recorded on the OIC row of `docs/work-inventory.md` | Ruled deferred by the operator ("do not fully wipe it now"); pairs with C, and C is the half that matters |
| E | Append the section 14 ruling to the decision log | Paste the row printed at the end of section 14 into the `## 📋 DECISION LOG` table of `docs/work-inventory.md` | That file is dirty with the OTHER session's in-progress D239 row, and a path-scoped commit of it would carry their work. Re-grep the highest `**Dnnn**` across all three D-number files before pasting; D240 was free when this was written |

---

## 14. Item 11 ruled: the CME break against the 3-bucket composition window

**Ruling: no code change.** The composition bar keeps its unguarded 3-bucket window across the
17:00-18:00 ET break. No session tag on buckets, no truncation at the boundary.

### What actually happens at the break

The daily cron fires at 21:00 UTC under DST and 22:00 otherwise (`main.py:4067-4092`), inside the
break itself. It does two things in order:

1. `svi.reset_session()` (`main.py:4072`), which clears `_completed_buckets` and zeroes
   `_total_buckets_completed` (`tracker.py:679-685`).
2. `reseed_svi(now)` (`main.py:4079`), which replays a **volume-anchored 8-hour lookback**
   (`seeder.py:371-377`, from `seed_delta_hours`), so back to roughly 13:00Z.

That lookback lies entirely inside the session that is ending. At the 22:00Z reopen every bucket in
the deque is therefore old-session tape, and the first live bucket of the new session closes into a
window that already holds three of them.

⚠️ **I had this mechanism wrong earlier in the session.** I recorded that the re-seed window came
from `_current_gc_session_open`, which at 21:00Z rolls back a day. It does not; `reseed_svi` never
calls it, and the window is the 8-hour delta lookback. Both routes land on old-session tape, so the
ruling is unchanged, but only the real one explains why the crossing is uniform across products
rather than tied to gold's session clock.

### What the reader sees

`_composition_buy_pct` (`tracker.py:441-464`) takes `list(self._completed_buckets)[-3:]` with **no
time guard, no session guard and no gap guard**. So for the first two completed buckets of every new
session the bar mixes old-session and new-session volume and presents it as one contiguous reading.

The contaminated span is exactly two buckets, which is `2 x bucket_volume` contracts: 1,000 on gold
at the current 500 (800 once D234's 400 lands), 3,000 on NQ, 8,000 on ES. In time that is minutes on
gold and, on ES at the 1-2 buckets/hour the reset docstring documents for the overnight session
(`main.py:4057`), **one to two hours**.

### Why that is not a defect

🔑 **The crossing is deliberate, and it is not specific to this field.** `seeder.py:352-356` states
it outright: the re-seed is the same volume-anchored replay that startup already runs, which
deliberately reaches back across a session boundary for SVI, and only the volume profile is gated on
the session open. `on_feed_gap` (`tracker.py:698-723`) carries the same doctrine for reconnects and
for the scheduled market break: closed buckets survive, and only the in-flight bucket is discarded.

🎯 **The composition bar is the least exposed consumer of that crossing, not the most.**
`_signed_pressure` (`tracker.py:435-439`) slices `[-window:]` off the same deque with the same
absence of guards, at windows of 10 (`signed_pressure_short`) and 50 (`signed_pressure_long`). Three
against ten and fifty means the published pressure numbers carry the crossing three and seventeen
times longer than the bar does.

⛔ **So the rule cannot be scoped to the bar.** Any principle saying the composition window must not
straddle the break applies with more force to the 10- and 50-bucket windows, and enforcing it there
would blank most of the overnight session on ES. That is precisely the outcome `reseed_svi` was
written to prevent (`main.py:4056-4059`). Scoping the guard to the 3-bucket window alone is worse
than either extreme: two fields on one panel would then disagree about what a bucket is.

The alternative also has to answer what the panel shows with zero or one post-break bucket, and the
only honest answer is `None`, so no reading at the reopen. That is a moment the reader wants one.
Trading a slightly mixed number for no number is not an improvement.

### What this ruling does not claim

❓ **Not measured, and it matters:** whether flow composition is actually discontinuous across the
hour break. Everything above argues coherence between fields; none of it is evidence that a
pre-break bucket misleads about post-break flow. If composition is continuous across the break the
question is moot. If it is sharply discontinuous the case for a guard gets stronger, and it would
then have to be argued for all three windows at once rather than for the bar. The measurement is a
recomputation over stored `svi_metrics`, comparing the last pre-break buckets against the first
post-break ones across many sessions. Nothing else in this session depends on it.

### The premise the open-items row was written on is refuted

Row 11 of section 5 gives its reason as "the break is empty on live tape and populated in history".
That asymmetry would matter, because `_iter_trade_rows` admits **both** writers:
`_TRADE_SOURCES = ("live", "backfill_vp")` (`seeder.py:38`), so a history-written row inside the
break would enter an SVI bucket that live tape never produced. Measured against the production
database, 10 days to 2026-08-14, break hour 21:00-22:00Z against a 19:00-20:00Z control:

| Table | Instrument | Source | Break 21:00-22:00Z | Control 19:00-20:00Z |
|---|---|---|---|---|
| `trades` | ESU6 | `live` | 0 | 351,472 |
| `trades` | ESU6 | `backfill_vp` | 0 | 0 |
| `trades` | GCZ6 | `live` | 0 | 12,778 |
| `trades` | GCZ6 | `backfill_vp` | 0 | 0 |
| `trades` | NQU6 | `live` | 0 | 151,754 |
| `trades` | NQU6 | `backfill_vp` | 0 | 0 |
| `minute_bars` | ESU6 | `history` / `live` | 2 / 6 | 196 / 282 |
| `minute_bars` | GCZ6 | `history` / `live` | 3 / 5 | 198 / 281 |
| `minute_bars` | NQU6 | `history` / `live` | 2 / 6 | 119 / 360 |

**`trades` carries nothing at all in the break, from either writer**, on all three products across
all 10 days. The seeder therefore cannot pick up a break-window trade, and the history-versus-live
asymmetry this row was written against does not exist on the path that would consume it. In
`minute_bars` the break is near-empty rather than empty, and it is near-empty on **both** sources at
roughly one bar per break, which is edge-of-window bleed and not a populated hour.

⚠️ **This does not reproduce the recorded "populated in history" claim.** That claim was taken on a
different window and I am not overturning it there. What is recorded here is that on the 10 days to
2026-08-14 it does not hold, and that it does not hold at all for `trades`, which is the table this
question actually turns on. The single stray row in the table above is one GCM7 print, a far-dated
contract that no product trades.

The measurement was:

```sql
SELECT instrument, source,
       count(*) FILTER (WHERE (ts AT TIME ZONE 'UTC')::time >= '21:00'
                          AND (ts AT TIME ZONE 'UTC')::time <  '22:00') AS brk_2100_2200,
       count(*) FILTER (WHERE (ts AT TIME ZONE 'UTC')::time >= '19:00'
                          AND (ts AT TIME ZONE 'UTC')::time <  '20:00') AS ctl_1900,
       count(*) AS total
FROM public.trades
WHERE ts >= now() - interval '10 days'
GROUP BY instrument, source ORDER BY instrument, source;
```

### Decision-log row, for handover row E

```
| **D240** | **The SVI composition bar keeps its unguarded 3-bucket window across the CME break. No session tag on buckets, no truncation at the boundary, no code change.** Item 11 of this session, ruled on the mechanism rather than on taste. | 🔑 **The crossing is designed and documented.** The 21:00Z cron calls `reset_session()` then `reseed_svi` (`main.py:4067-4092`), and the re-seed replays an 8-hour volume-anchored lookback (`seeder.py:371-377`) that lies wholly inside the ending session, so every bucket at the 22:00Z reopen is old-session tape. `seeder.py:352-356` records that reaching across a session boundary is deliberate for SVI and that only the volume profile is gated on session open. 🎯 **It is not specific to the bar.** `_composition_buy_pct` slices `[-3:]` unguarded (`tracker.py:460`), but `_signed_pressure` slices `[-window:]` the same way at 10 and 50 (`tracker.py:435-439`), so the published pressure fields carry the crossing 3x and 17x longer. ⛔ Enforcing a boundary guard consistently would blank most of the overnight ES session, which is the outcome `reseed_svi` exists to prevent (`main.py:4056-4059`); enforcing it on the bar alone would make two fields on one panel disagree about what a bucket is. 📏 **Exposure is bounded at two buckets**, `2 x bucket_volume`: 1,000 on gold, 3,000 on NQ, 8,000 on ES, which on ES overnight at the documented 1-2 buckets/hour is one to two hours. 📊 **The premise the open item was raised on is refuted by measurement.** It read "empty on live tape and populated in history", which would matter because `_TRADE_SOURCES` admits `backfill_vp` as well as `live` (`seeder.py:38`). Over 10 days to 2026-08-14 the 21:00-22:00Z break holds **0 `trades` rows from either writer** on ESU6, GCZ6 and NQU6, against 351,472 / 12,778 / 151,754 live rows in a 19:00-20:00Z control. In `minute_bars` the break is near-empty on both sources alike (2-3 history, 5-6 live, versus 119-360 in the control), which is edge bleed, not a populated hour. So no history-versus-live asymmetry reaches the seeder. ❓ **Not measured and it matters:** whether composition is actually discontinuous across the break. The argument above is about coherence between fields, not evidence that a pre-break bucket misleads. | Yes. A session tag on `_VolumeBucket` is additive and no consumer would need to change to add one later. |
```
