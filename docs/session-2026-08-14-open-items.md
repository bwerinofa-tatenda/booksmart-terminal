# Session 2026-08-14: status and open items, for an operator ruling

Written before any further action, so the view exists on disk rather than in a context window.
Every number below was measured in this session; the measurement time is stated wherever the
answer can move.

---

> ✅ **CLOSE-OUT, later on 2026-08-14.** The operator ruled **apply** on item 1 and authorised the
> close-out. Items 1, 4, 7 and 8 are now done and the outcome is recorded as **D237**. Items 2 and 3
> remain operator-only and are the outstanding risk. Everything else below stands as written and
> carries forward. Section 8 is the close-out record.

> 🔒 **READ SECTION 24 BEFORE EDITING ANYTHING UNDER `config/` OR `skills/`.** Both directories are
> bind-mounted into the running product containers from this working tree, so an edit there is in
> production the instant it is written, ahead of any code that has to understand it. Two changes hit
> that on 2026-08-14, both are reverted, and both are waiting on one image rebuild. Rows F and G of
> section 13 are gated behind it.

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
read with it; an existing green test asserts the defect as its premise and will go red when the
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
- **Phase 12 (DDIA alignment):** DONE: #150, #151, #152, #153, #156, #160, #161, #162.
  Open: #154 (MBO sequence gap detection, M), #159 (cross-subject ordering flips an inferred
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
| 2 | **iVolatility credential rotation, vendor side** | Measured just now: `OIC_EMAIL`, `OIC_PASSWORD`, `OIC_USER_ID`, `OIC_BEARER_TOKEN` and `IVOL_BEARER_TOKEN` are still in the environment of both `booksmart-booksmart-1` and `booksmart-rithmic-bridge-1`. D217 deleted the code path; it did not revoke the credential. This is the urgent half and no deploy touches it. **The other half of the ask is now verified and recorded at section 22**: the retired path is inert in `src/` and `config/`, and its absence is pinned by four test files rather than merely observed, so a reintroduction fails a test instead of shipping quietly | Operator only |
| 3 | **`.env.prod` seven-key removal** | The exact `sed` is recorded on the OIC row. Pairs with item 2 | Operator only |
| 4 | ✅ **Redeploy** | Carries whatever item 1 rules, plus `2058d2a` and the other 8 commits. One deploy, not two. **Done: `17a6095-dirty`, DB at head, health and caddy gates passed** | Deploy |
| 5 | ✅ **T22: seed on cold Postgres loses warm-up on every recovery** | **RE-DIAGNOSED, and my first cause was wrong (section 10).** The cold-Postgres race is refuted by control and the fix for it is reverted (`c622537`). The real signature is narrower: NQ alone seeded 0 rows on three restarts with 85,377 rows in its own window. Two branches remain and they are not separable from surviving data, but `seed.suites_failed` is now deployed and `_run_suite` logs with `exc_info=True`, so the next occurrence names its own cause. The instrument is complete; what is left is an occurrence, not work | Diagnosis |
| 6 | ⏳ **T21: wedge detection gap** | **MEASURED (section 12).** The probe loop is exonerated: `probeSeconds` is 100 to 145 s on all 15 instrumented records, which settles the open question the script itself records at `:250-256`. **33** wedges in 9 days, **24** past a 400 s bound and **11** past a generous 700 s, recounted in section 20b after two more landed today. The 2,136 s outlier stays unexplained and host sleep is refuted by control; the log that would decide it is switched off, so it is handover row A. The likely driver is measured: 277 MiB available of 7.756 GiB, which is the argument row B needs. Today's wedge #33 ran 728 s inside the cash session and cost about 5.5 minutes of tape permanently (row I) | Diagnosis |
| 7 | ✅ **No-LLM stop-loss check** (AFTER block) | Directional signals may emit with no stop. Cheap check, high consequence if it fires. **PASS: `GCZ6:COMEX SHORT 4380.2`, stop non-NULL** | Check |
| 8 | ✅ **Remaining AFTER-block checks** | `HEATMAP_` env vars gone from all three containers (#139); ES `min_cluster_volume` reads 45 (D168). **Both PASS** | Check |
| 9 | ✅ **Browser check of the composition panel** | **CLOSED without a browser, and harder than a browser would have (section 17).** No dashboard is being served on this host and the WebSocket port is not published, so a dev server would have shown an empty gauge and proven nothing. Instead the chain is traced hop by hop from `tracker.py:441` to `SviBody.tsx:87`, and the last hop is pinned: swapping the bound field for a neighbour fails two tests. Only a purely visual defect could now survive | Check |
| 10 | ✅ **T25 re-measure inside RTH** | **CLOSED on a clean cash-session sample (section 20d), and section 18's prediction is refuted.** Seventeen samples over 621 s on a healthy engine: the frontier advances 326 s of market time per 621 s of wall clock, **52.5 % of real time**, so the lag does not sawtooth and has no peak to quote; it grew 5.6 s to 299.2 s and keeps going while cash-session volume lasts. Section 18 predicted the peaks would come down inside RTH and named the opposite branch as the one worth acting on. Following the number past the item found what it is actually for, which is row I | Check |
| 11 | ✅ **CME maintenance break against the 3-bucket window** | **RULED: no code change (section 14).** The stated reason here, "empty on live tape and populated in history", is refuted by measurement: `trades` holds 0 break-window rows from either writer over 10 days. The real crossing is the re-seed's 8-hour lookback, it is deliberate, and the 10- and 50-bucket pressure windows carry it 3x and 17x longer than the bar does | Ruling |
| 12 | ✅ **Gold escalation follow-on to D234** | **MEASURED, finished and unapplied (section 15).** `bucket_volume: 400` is confirmed by measurement, not assumed: timed close to close it lands the median cash-session bucket at 297.7 s against the ruled ~300 s, where today's 500 gives 350.7 s. The gate derives to `0.13 * sqrt(500/400) = 0.145`. Costs +25% bucket closes and +54.5% gate-clearing closes, so it is an operator decision, and it is blocked behind item 14. The same measurement shows gold's cash session runs a ten-to-one spread of bucket durations by hour, so 400 centres the median and no size does better than that | Design |
| 13 | ⏳ **Housekeeping** | **D-number ruling DONE (section 19), as D241**, and it is not the per-file prefix this row asked for; the prefix renames every existing number to fix what is an allocation problem, so the second allocator was closed instead. **Ledger backfill DONE**: 2.13 and 3.11 to 3.13 written earlier in the day with 2.13 corrected to the close-to-close clock, then the walk itself landed in six commits (`d99b9cd`, `1926c9b`, `f9b6c6f`, `e4313a8`, `37ee20b`, `a67a54f`), turning 51 candidates into 46 headings across sections 1, 2 and 3 plus three new sections 5, 6 and 7. The file carries 82 entries under 7 section heads. Three findings disagreed with an entry already there and carry two-way notes rather than a rewrite, per the ledger's own rule; the sharpest is 3.16 against 3.14, where the tape misses 2.32x the ticked volume on ES against 21% by the older reading. Section 4 now names sixteen documents the walk did not reach, hedged as unchecked rather than claimed clean. **T5 stays gated by T24**, which is still surfaced and not patched, so "seed to a bucket target" is not measurable yet and nothing about it changed today | Housekeeping |
| 14 | 🛑 **The SVI specialist prompt states the wrong TRENDING gate on ES and NQ** | Found while measuring item 12 (section 16). `skills/specialists/svi.md:100,102` hardcodes `0.13` in a file that is otherwise tokenised per product; ES resolves 0.065 and NQ 0.075, and the prompt's worked example is inverted for both. Live AI path, not patched per the no-autonomous-fix rule. Fix is one derived token; at today's values the GC render stays byte-identical | Bug |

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
| Fix | `b05eafc`, in `src/booksmart/ai/context_engine.py`: grades `meta["options"]` from the restored read, guarded so it never overwrites a real snapshot grade and never fires on a payload with no timestamp |
| Tests | `tests/ai/test_context_engine_freshness.py`: two new tests, plus one existing test corrected because it asserted the defect as its premise |
| Red first | The new test failed on `KeyError: 'options'`, which is the defect itself rather than an assertion mismatch |
| Suite | 5,610 passed, 27 skipped. `ruff check src scripts tests`: All checks passed |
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
of the composition panel, not run; no browser was used this session), item 10 (T25 inside RTH),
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
| B | ⬆️ Give the VM headroom. **Re-measured, and this is the one row in this table I would not drop** | Raise `memory=` in `%USERPROFILE%\.wslconfig` from the 8 GB default to **11 GB** on this 16 GB host, then `wsl --shutdown`, outside RTH | Host system setting. ⚠️ The driver stated here was "277 MiB available of 7.756 GiB", a snapshot that reads as transient. Section 25 replaces it from `system_metrics.memory_mb`: peak combined product memory is **6563 MB**, the fixed stack is another **1234 MB**, and the VM is **7942 MB**, so the stack peaks at **98.2% of its ceiling** with 145 MB spare. Four wedges in two days follow from that. The per-product curves plateau flat after eighty minutes (GC pinned at 1074 MB for an hour, NQ at 2621), so **this is not a leak and raising the ceiling is not a band-aid**. Row I inherits its severity here: B is how often the stack stops uncleanly, I is how much tape dies each time |
| C | iVolatility credential rotation | Rotate `OIC_*` and `IVOL_*` vendor-side at iVolatility | Vendor account action, operator only. Unchanged since section 8 and still the only outstanding security exposure |
| D | `.env.prod` seven-key removal | The `sed` recorded on the OIC row of `docs/work-inventory.md` | Ruled deferred by the operator ("do not fully wipe it now"); pairs with C, and C is the half that matters |
| E | ✅ Append the section 14 ruling to the decision log | Done: `75e8904`, as **D240** | The other session committed their D239 row at `921a3c4`, which cleared the block. Re-grepped all three D-number files first: work-inventory topped at D239, the tape/SVI sprint at D218, UI polish at D173, so D240 was still free. Committed path-scoped and pushed within the turn |
| F | ✅🔒 Correct the SVI gate in the specialist prompt | ⚠️ **SUPERSEDED, twice. Current status: built, tested and committed; held out of production on ONE image rebuild. The live action is now in section 24's gate table, not here.** Six commits, red first throughout: lazy renderer `a4fc3fd` / `ab7bc57`, profile-resolved template `7aa16cf` / `12c2939`, the gate token itself `930421e` / `7ba3a54`, with test migration in `fd669b8`. `6f5ce22` reverts the last pair and the two generated copies are still on disk, both deliberately, because `config/` and `skills/` are bind-mounted into the running containers from this working tree and each change crash-loops the currently deployed image. After the rebuild, in either order: `git revert --no-commit 6f5ce22`, and `git rm config/templates/es-default.yaml config/templates/nq-default.yaml`. **Until then the defect is unchanged live:** ES classifies on 0.065 and NQ on 0.075 while both specialists are still told 0.13. The original action on this row was refuted before any of that; section 23 records why and is left standing as the diagnosis. Old text follows | Deployment needs `scripts/deploy.ps1`, which the permission layer refuses. Nothing else blocks it: the six commits are green, six mutations were applied and killed, and a render probe confirms GC 0.13 / ES 0.065 / NQ 0.075 |
| F (old) | 🛑 superseded, kept for the record | ⚠️ **The action first written on this row was refuted; section 23 replaces it.** Adding `tokens["svi_gate"]` and substituting at `svi.md:100` and `:102` renders **0.13 for all three products**, which is the number already hardcoded there; the ES and NQ hashes it named do not exist anywhere; and the worked example at `:102` turns self-contradictory as soon as the token resolves to a real ES or NQ value. Root cause is a superseded template path, `registry.py:44` rendering specialists from `<product>-default.yaml` while the tracker reads the profile's `-draft.yaml`. The recommended fix, its measured import-time blast radius and the three steps are in section 23 | Authorised by the operator ("ok fix both") and stopped anyway, under the STOP-and-re-plan rule rather than the no-autonomous-fix one. Two reasons: the recorded change does nothing, and the effective change makes ES and NQ **more active** on the live AI path, which is flagged before it ships rather than after. Section 16's diagnosis stands; only its proposed fix does not |
| G | Gold's D234 follow-on | `bucket_volume: 500 -> 400` and `regime_pressure_threshold: 0.13 -> 0.145`, together, across `gc-default.yaml`, `svi/config.py`, `golden_config_gc.json` and `test_svi_pressure_calibration.py` | It makes gold more active on the live emission path (+25% closes, +54.5% clearing the gate), which is flagged before it ships, and D234 itself said this "needs its own decision". Measurement, both options and the exact patch are in section 15. **Do F first**, or the prompt states a gate the tracker no longer uses. ⚠️ **Two things section 24 adds to this row.** First, F is now itself gated on the image rebuild, so G inherits that gate: `skills/specialists/svi.md` still hardcodes 0.13 and does not gain the token until after the rebuild, so applying G before it would put GOLD into the same tracker-versus-prompt divergence that F exists to remove, this time at 0.145 against 0.13. **Order: rebuild, then F's two gate items, then G.** Second, G's own patch straddles the mount boundary and must not be applied as one edit: `config/templates/gc-default.yaml` is bind-mounted, so `bucket_volume: 500 -> 400` is live in the running GC container the instant it is written, with no deploy, while the `svi/config.py` half waits for the image. Verified 2026-08-14: that file carries `bucket_volume: 500` at line 31 and carries no `regime_pressure_threshold` at all |
| H | ✅ The bridge RTT gauge has no staleness guard, so a total stop reads healthy | **Done**: `0a9cf17` carries the failing tests alone, `32fe61c` the four sites that turn them green. Publishes an age beside the RTT and alerts on the age, not the value, at 120 s. The probe ran at 19:13Z and `last_heartbeat_utc` is a valid age, so the fix is Python-side and needs no bridge rebuild. The server-initiated increment path contributed 0 of 146 heartbeats across a whole 73-minute process life that contained 3 unanswered ones; my prediction was the opposite and is refuted. Measurement, its whole-process control and the one thing it does not show are in section 20a. **What shipped, its three deviations from the plan and the seven mutations are in section 21a**: four sites rather than the two section 9 implied, because the bridge gauges are set by hand and a new key reaches no rule until it is named in `service.py` too; a 120 s threshold calibrated on 152 observed gaps | Was blocked by the no-autonomous-fix rule; the operator lifted it for this row and row F in those words ("ok fix both"). Row F did not ship and section 23 records why. **Both arms are now witnessed in production ninety minutes apart** (section 20a): replies absent and the gauge served `86.5000` for eight minutes with the WARNING silent, then replies merely slow and the same gauge tracked 9.5 to 27.8 s and fired correctly at 14:11:06Z. The second is the positive control, so "alerting was broken" is eliminated |
| I | 🛑 The recorder loses the tape it is holding whenever the stack stops uncleanly | No patch proposed on purpose. First break `last_flush_ms` out per table to size the `bbo_quotes` share of a flush cycle; that measurement picks between flushing tables concurrently, capping the per-table batch, and making the `bbo_quotes` upsert cheaper | A defect on the live ingest path, and the three directions trade off differently against connection count, ingest correctness and the `bbo-tie-first-write-wins` fix, so picking one autonomously would be the stopgap-by-default the design principles rule out. Root cause and six confirming measurements are in section 20e. **The observability half is the urgent one**: the loss ledger cannot record this mode, so a clean `ingest_loss_events` is not evidence of a clean tape |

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

---

## 15. Item 12 measured: the D234 gold follow-on, finished and unapplied

D234 refused gold's `confirmation_buckets_default: 2` and named the remaining route: "a
`bucket_volume` of 400 ... needs its own decision because it forces a p95 re-derivation and makes
gold more active on the live path". Both halves are now measured. The change is **not applied**,
because making a product more active is flagged before it ships, and because it is blocked on a
separate defect found while measuring it (section 16).

### The instrument, and its control

Stored `svi_metrics` cannot answer this. Every row in them was produced at `bucket_volume` 500, and
smaller buckets are noisier, so a p95 read off 500-volume buckets understates the gate 400 needs.
The buckets have to be rebuilt from the raw tape at each volume.

The replay copies `SVITracker` rather than approximating it: close at `>= bucket_volume`
(`tracker.py:139`), trim the overflow off the last trade's side and carry it into the next bucket
(`tracker.py:146-155`, `:309-314`), `signed_imbalance = (buy - sell) / total` (`tracker.py:75-79`),
`signed_pressure_short` as the mean of the last 10 completed buckets (`tracker.py:435-439`).

**Control, run first.** The same replay at 500 must reproduce the recorded calibration in
`tests/test_svi_pressure_calibration.py:11`, p95 0.1316 over n=698 for GCZ6 with 5.16% of closes
clearing the gate. Measured over 08-06 to 08-13, GCZ6, 323,791 trades and 391,424 contracts:

| | recorded | replayed | gap |
|---|---|---|---|
| p95 of `|spl_short|` | 0.1316 | 0.1272 | 3.4% |
| closes clearing 0.13 | 5.16% | 4.48% | 0.7pp |
| n | 698 | 782 | replay counts seeded closes, `svi_metrics` does not |

Close enough to use. The `side` column is a `smallint`, 1 for BUY and 2 for SELL
(`backfill/orchestrator.py:29-30`, `recorder/capture.py:273-279`); the direction does not affect a
distribution of absolute values, only the consistency of the split does.

### The number the change actually exists for

The operator ruled the bucket horizon at about five minutes in the active session. Nothing had
measured what 400 produces. Sweeping `bucket_volume` against RTH bucket duration (13:30-20:00 UTC,
attributed by close), same window:

⚠️ **This table was re-measured after the first version of this section was committed, because the
first version timed the buckets wrongly.** It started a bucket's clock at the first trade that
landed in it, which measures the span of the trades inside the bucket and drops the idle gap in
front of them. A bucket's life runs close to close. Redone correctly, with buckets counted only when
both ends fall inside the window so that the first bucket of a session does not carry the overnight
gap:

| `bucket_volume` | closes | RTH closes | duration p25 | **median** | p75 | p95 of `|spl_short|` | clears 0.13 |
|---|---|---|---|---|---|---|---|
| 300 | 1,304 | 330 | 84.5 s | 208.6 s | 375.8 s | 0.1687 | 12.19% |
| 350 | 1,118 | 281 | 110.9 s | 249.2 s | 427.0 s | 0.1560 | 10.38% |
| **400** | **978** | **247** | 128.6 s | **297.7 s** | 541.1 s | **0.1435** | 7.98% |
| 450 | 869 | 218 | 151.3 s | 326.2 s | 581.3 s | 0.1356 | 6.67% |
| 500 (today) | 782 | 196 | 165.0 s | 350.7 s | 671.1 s | 0.1272 | 4.48% |
| 600 | 652 | 163 | 225.8 s | 422.3 s | 867.6 s | | |
| 700 | 559 | 138 | 249.9 s | 498.1 s | 944.1 s | | |

**The correction changed nothing that mattered**, which is worth recording as much as the number:
400 moved from 296.5 s to 297.7 s and 500 from 349.1 s to 350.7 s. Gold prints about three and a
half times a second inside the cash session, so the gap in front of a bucket is sub-second and the
wrong clock cost almost nothing here. It would not stay harmless on a slower product or an overnight
window, where the dropped gap is most of the bucket's life. The p95 column is unaffected either way
because it involves no clock.

🎯 **400 lands the median cash-session bucket at 297.7 s against a ruled target of 300 s**, a miss of
0.8%. Today's 500 gives 350.7 s. So the value D234 proposed is confirmed by measurement rather than
assumed, and no neighbouring value is close: 450 gives 326.2 s and 350 gives 249.2 s.

### But "the active session" is doing a lot of work in that sentence

⚠️ **Gold's rate varies about tenfold inside its own day, so no single bucket size meets a
five-minute standard everywhere.** Median close-to-close duration by UTC hour:

| UTC hour | at 500 | at 400 | what it is |
|---|---:|---:|---|
| 12 | 75 s | 57 s | London, and the COMEX pit opens 12:20 |
| 13 | 172 s | 138 s | pit hour, US pre-cash |
| 14 | 213 s | 146 s | cash session |
| 15 | 365 s | 288 s | cash session |
| 16 | 327 s | 310 s | cash session |
| 17 | 384 s | 346 s | cash session |
| 18 | 570 s | 516 s | after the pit close |
| 19 | 798 s | 557 s | last cash hour |

**At the busiest hour of gold's day a 500-bucket already closes every 75 seconds; in the last hour
of the cash session it takes 798.** The five-minute figure is a median over that whole spread, not a
horizon the reader ever actually experiences for long. This is ledger 2.2 restated: gold dies after
the pit close, and any statistic cut across that boundary is an average of two different markets.

📌 **What that means for the ruling.** 400 centres the 13:30 to 20:00 median on the standard, and
across the core cash hours 15 to 17 it gives 288, 310 and 346 s, which is the tightest fit any of
the candidates makes. If "the active session" were instead read as the pit hours from 12:20, the
median there is already well under the standard at 500 and shrinking it further would be the wrong
direction entirely. **I am reading the standard as the US cash session**, because that is the window
the operator's other rulings in this file use and because it is the one where 500 currently misses.
If that reading is wrong, the recommendation inverts, so it is stated here rather than assumed.

### The gate the change forces

Three windows, of which A and B are disjoint and `main` overlaps both:

| window | p95 at 500 | p95 at 400 | ratio |
|---|---|---|---|
| main, 08-06 to 08-13 | 0.1272 | 0.1435 | 1.128 |
| A, 08-03 to 08-09 | 0.1136 | 0.1265 | 1.114 |
| B, 08-09 to 08-15 | 0.1244 | 0.1395 | 1.121 |

🔑 **The ratio is stable and the absolute level is not.** The three ratios sit inside 1.114 to 1.128
around a theoretical 1.118, which is `sqrt(500/400)`, the noise scaling of a mean over buckets whose
count per unit volume rose by 1.25. The absolute p95 at 500 moves 0.1136 to 0.1272 over the same
three windows, a spread of 12%, and all three sit **below** the recorded 0.1316. So my windows are
quieter than the one the existing calibration was taken on, and a straight absolute re-derivation
would silently substitute my window for theirs and lower the gate.

That makes the derivation `0.13 * sqrt(500/400) = 0.1453`, and the recommendation **0.145**. It
corrects only for the volume change and leaves the calibration's provenance alone. The direct
measurement on the widest window, 0.1435, agrees to within 1.3%.

### What it costs in activity, which is the half that needs the ruling

Priced on the disjoint pool (A + B, 1,480 closes at 500 and 1,850 at 400):

| | closes | clearing the gate | vs today |
|---|---|---|---|
| today: 500 at 0.13 | 1,480 | 44 (2.97%) | baseline |
| **proposed: 400 at 0.145** | 1,850 | 68 (3.68%) | **+54.5%** |
| naive: 400 at 0.13 unchanged | 1,850 | 132 | +200% |
| conservative: 400 at 0.1545 | 1,850 | 44 (2.38%) | +0.0% |

⚠️ **Gold gets 25% more bucket closes by identity and about 55% more gate-clearing closes.** That is
the "more active on the live path" D234 warned of, now sized. Leaving the gate at 0.13 would treble
them, which is why D234 called the re-derivation forced rather than optional.

The conservative option holds activity exactly flat at a gate of 0.1545, but it sets gold's gate
from a rate target while ES and NQ set theirs from a percentile, so it breaks the one method T9
established across all three products. I recommend against it and record it because the choice is
the operator's.

### The exact change

Four files, plus a fifth that is blocked. `bucket_volume` and the gate move together or not at all.

```yaml
# config/templates/gc-default.yaml:30-35
 svi:                               # SVIConfig defaults  (svi/config.py)
-  bucket_volume: 500
+  bucket_volume: 400               # [median RTH bucket 296.5s vs the ruled ~300s; was 500 at 349.1s; measured 12d GCZ6 2026-08-14; D234 follow-on; M]
   short_window: 10
   long_window: 50
   warm_up_buckets: 20
   directional_min_buckets: 5
+  regime_pressure_threshold: 0.145 # [0.13 * sqrt(500/400); the 400/500 p95 ratio measured 1.114/1.121/1.128 over three windows against 1.118 theoretical; D234 follow-on; M]
```

`src/booksmart/indicators/svi/config.py:31` and `:52` take the same two values, because this file's
defaults are documented as the gold figures (`:17`) and gold's yaml has always restated them.

`tests/fixtures/golden_config_gc.json:290` and `:306` follow, or the golden-config test goes red.

`tests/test_svi_pressure_calibration.py`: the `gc-default.yaml` row of `LIVE_TEMPLATES` becomes
`0.145`; `test_gold_keeps_the_dataclass_default` keeps its shape and its number becomes `0.145`; the
module docstring gains the sweep above as the sample that produced it, in the same form as the ES
and NQ rows it already carries.

⛔ **`skills/specialists/svi.md:100,102` also quotes the gate, and it cannot simply be edited to
0.145. See section 16.**

### What this does not claim

❓ Only 12 days of GCZ6 tape exist (`trades` starts 2026-08-02), so the three windows overlap more
than I would like and none of them is the window the recorded 0.1316 came from. The ratio is stable
across all three and matches theory, which is why the recommendation rests on the ratio. The
absolute level does not, and a future re-derivation on a busier tape should expect a higher number.

❓ Bucket duration was measured on gold only. ES and NQ were not swept and their `bucket_volume` is
not in question here.

---

## 16. A live defect found while measuring item 12, surfaced and not patched

🛑 **The SVI specialist prompt tells ES and NQ that the TRENDING gate is 0.13. It is 0.065 and
0.075.**

`skills/specialists/svi.md` is one of the six SHARED specialist files. It is parameterised per
product by `{{token}}` substitution, and it does carry tokens: `{{vp_product}}`, `{{svi_bucket}}`,
`{{root}}`, `{{svi_dmin_note}}`, `{{svi_session_note}}`. The gate is not one of them. Line 100 reads

> `regime_pressure_threshold = 0.13 (TRENDING needs |pressure| past this)`

as a raw literal, and line 102 builds a worked example on it:

> `short=+0.11 staying NEUTRAL/DRIFT (not TRENDING) is correct, not a miss` because `it is below the 0.13 trend gate`

**Root cause.** `_load_skill` reads the file and applies `_substitute_skill_tokens` and nothing else
(`prompt_builder.py:348`), so a literal that is not a token cannot vary by product. The token map
(`prompt_builder.py:167-215`) has no entry for the gate. Meanwhile
`tests/test_svi_pressure_calibration.py:37-38` pins ES at 0.065 and NQ at 0.075, and those are what
the tracker actually reads.

The neighbouring token shows the shape the gate should have had. `prompt_builder.py:291` is

```python
tokens["svi_bucket"] = str(svi.bucket_volume)
```

so `{{svi_bucket}}` is derived from the resolved spec rather than hardcoded per root, and the
prompt's bucket figure already tracks the template automatically.

**Why it matters rather than being a stale comment.** The same paragraph instructs the model to
"Read every pressure number against these gates, never as an absolute". The worked example is
inverted for both products: a reading of +0.11 is *above* ES's 0.065 and NQ's 0.075, so it is
exactly the TRENDING case the prompt teaches the model to call a non-miss. This is on the AI
emission path for two of three products.

**Not patched, per the no-autonomous-fix rule.** The fix is also not the one-character edit it
looks like, which is the second reason to hand it over: changing the literal to 0.145 for the D234
follow-on would leave ES and NQ reading a number that is wrong by more than twice.

**The shaped fix**, for the operator's decision. One line next to `:291`,

```python
tokens["svi_gate"] = str(svi.regime_pressure_threshold)
```

and `{{svi_gate}}` replacing the literal at `svi.md:100` and `:102`. Derived, not hardcoded per
root, for the same reason `svi_bucket` is: it cannot then drift from the value the tracker reads.

Two properties worth having before the operator rules on it. GC resolves 0.13 today, so **GC's
render stays byte-identical** and only the ES and NQ renders change, which is the condition the WP4
gate already imposes and the reason its pinned hash in `tests/ai/test_wp4_prompt_byte_identity.py`
needs a re-pin note rather than a new baseline. And a derived token means **section 15 then needs no
`svi.md` edit at all**: moving gold's template value to 0.145 carries into the prompt by itself.

**Order.** Section 15 is blocked behind this. Tokenize first at today's values, which changes no
gold behaviour and corrects ES and NQ; then the D234 follow-on moves gold's value alone.

---

## 17. Item 9 closed without a browser, and more tightly than a browser would have closed it

Item 9 existed because the composition panel was "verified by inference only: bundle string plus DB
column". Two facts were known and the link between them was not: the served bundle contains the
string `COMPOSITION · 3 BKT`, and `composition_buy_pct` is non-null in the database on all three
products. Nothing showed that the gauge carrying that label reads that field.

**Why I did not use a browser.** Measured at 11:34 UTC: nothing is listening on 5173, 8765, 8000 or
3000 on this host, so no dashboard is being served. The WebSocket port is not published by compose
either, which `AGENTS.md` records, so a dev server started here would render the panel with no data
and show an empty gauge. That demonstrates nothing about the binding, which is the only thing item 9
was open on. Publishing the port to fix that is an infrastructure change to the live stack and is
not mine to make.

**The chain, read end to end.** Every hop exists and is one grep apart:

| Hop | Where |
|---|---|
| computed | `indicators/svi/tracker.py:441` `_composition_buy_pct()`, attached at `:260` |
| on the event | `core/types.py:702` |
| stored | `core/models.py:283`, a nullable `Numeric(5, 4)` column |
| on the live wire | `websocket/serializers.py:169` |
| on the history wire | `websocket/history_api.py:257` |
| typed in the client | `frontend/src/types/events.ts:116`, nullable number |
| mapped | `frontend/src/features/flow/useFlowLive.ts:100`, `ev.composition_buy_pct` to `compositionBuyPct` |
| rendered | `frontend/src/features/flow/SviBody.tsx:87`, into the gauge labelled at `:66` |

**And the binding is pinned, which is the part a look could not have given.** A green test only
proves the test and the code agree, so I mutated the last hop, swapping `svi?.compositionBuyPct` for
a neighbouring real field on the same object. Two tests failed:

```
AssertionError: expected 'SVI · FLOW REGIMETRENDING↑COMPOSITION…' to contain 'B 58% · S 42%'
AssertionError: expected ... to contain 'B 1% · S 99%'
   FlowModules.test.tsx:442  and  :460
```

The mutation was reverted and the file is back to its committed state; 23 of 23 pass. So the gauge
demonstrably reads that field and no other, and a future rewiring of it cannot pass silently.

❓ **What is still not verified, and it is smaller than it sounds.** Nobody has looked at the
rendered pixels in the deployed dashboard, so a purely visual defect, something hidden behind an
overflow or painted in the background colour, would survive all of the above. The served bundle
already carries the label and the data path is proven, so the remaining risk is CSS, not wiring.
Worth one glance the next time a browser is open in front of a running dashboard; not worth standing
infrastructure up for.

---

## 18. Item 10 advanced but not closed, and the sample found something else

Section 9 closed the bridge-heartbeat half of T25 and left the feed-lag half needing a live reading
at 13:30Z or later, with no stored-history substitute because `trades` carries no ingest timestamp.
**RTH had not opened when this session ran** (11:40Z against a 13:30Z open), so that reading is still
owed. What I could do instead was take the sample in a window that is not the 07:51Z quiet hour: at
11:39Z all three products were actively trading, and for gold the London hours are its busiest
stretch of the day, not a lull.

**One sample is the trap section 9 names**, so I took six, five seconds apart:

| clock | ESU6 | GCZ6 | NQU6 |
|---|---:|---:|---:|
| 11:39:35 | 8.74 | 8.59 | 3.03 |
| 11:39:40 | 14.04 | 13.89 | 8.33 |
| 11:39:46 | 5.26 | 3.22 | 13.67 |
| 11:39:51 | 1.35 | 1.16 | 0.62 |
| 11:39:56 | 6.81 | 2.54 | 3.15 |
| 11:40:02 | 1.52 | 1.89 | 1.30 |

Seconds between the newest stored trade and wall clock. Trade counts in the preceding minute were
113 on ES, 64 on GC and 71 on NQ, so none of these is a dead market.

🔑 **The shape is a sawtooth, and that is the finding.** The number climbs to somewhere between 8
and 14 seconds, then drops back to about 1, repeatedly. **ES and GC move in lockstep**: 8.74 against
8.59, then 14.04 against 13.89, then 1.35 against 1.16, then 1.52 against 1.89. Two separate
instruments, each trading one to two times a second, do not happen to have their newest trade be the
same age at the same instant three times in a row. That is a shared write path flushing in batches,
not two independent feeds drifting.

📏 **So the honest reading of this probe is an upper bound, not the lag.** It measures the staleness
of the newest *stored* trade, which is true feed lag plus the batch flush interval plus whatever gap
happens to sit before the next print. The floor of the sawtooth, 0.62 to 1.52 s, is the tighter
bound on end-to-end lag; the 14 s peaks are the write path, not the feed.

⚠️ **What this does and does not touch.** The live indicator path consumes from NATS, not from the
database, so a batched write does not delay it. What it does delay is anything reading stored
trades, which is the history API and any panel served from it. A consumer that reads "the newest
trade" and treats it as current can be up to about 14 seconds behind, and nothing in the row it gets
back says so.

📌 **Still owed, and the exact command.** The RTH reading, from 13:30Z, is the same six-sample loop:

```sql
SELECT to_char(now(),'HH24:MI:SS') AS t, instrument,
       round(EXTRACT(EPOCH FROM (now() - max(ts)))::numeric, 2) AS lag_s
FROM public.trades WHERE ts >= now() - interval '120 seconds'
GROUP BY instrument ORDER BY instrument;
```

The prediction to state before running it, since RTH is busier and the flush should therefore fire
more often: **the sawtooth floor stays near 1 s and the peaks come down**, because a batch fills
faster when prints arrive faster. If the peaks instead grow inside RTH, the batching is time-driven
rather than size-driven and the staleness gets worse exactly when the data matters most. That is the
version worth acting on, and it is why the reading should not be skipped.

---

## 19. Item 13's D-number ruling, and it is not the one the row asked for

Item 13 carried this as "the D-number per-file prefix ruling". The prefix is the wrong fix and the
ruling went the other way. Recorded as **D241** in `docs/work-inventory.md`.

**Measured before ruling, because the row's own framing turned out to be loose.** AGENTS.md says the
sequence is spread over three files. It is spread over two:

| file | owns | tops at |
|---|---|---|
| `docs/work-inventory.md` | rows | D241 |
| `docs/tape-svi-sprint-2026-08-06.md` | rows | D218 |
| `docs/ui-polish-sprint-2026-08-06.md` | **nothing** | its one `**D173**` is a citation |

**The mechanism is allocation, not naming.** Two files drew from one counter while two sessions share
one working tree with no branches, so neither allocator was ever warned. That is what produced D193
and D194 in both files with different content. It is live rather than historical: the sprint file was
still allocating on 2026-08-13, at D217 and D218.

🎯 **So the second allocator is closed, and nothing is renamed.** A notice above the sprint file's own
table says new numbers come from the inventory; every existing row and every reference to it stays
valid. The per-file prefix (`WI-D241`, `TS-D219`) would have renamed every number in the project to
label a problem instead of removing it.

**The replacement pattern already existed here**, which is what makes this cheap rather than novel:
`docs/vp-dp-sprint-plan.md:785` carries local `VD1` to `VD14` identifiers and says they get `Dnnn`
numbers allocated in the inventory at close, and `docs/work-inventory-ui-2026-07-26.md` uses local
`Snn`. A sprint document that wants a decision visible in context cites the number.

⚠️ **AGENTS.md's convention bullet is replaced, not amended.** The old rule was "grep all three files
before allocating", and it is a discipline that has already failed once and nearly failed again
inside a single turn, so leaving it in place next to the new rule would just offer the reader a
choice. **D193 and D194 stay duplicated**, deliberately: renumbering a shipped decision breaks every
reference to it.

**Reversible in one paragraph.** Nothing was renamed, so reopening the sprint file's numbering is a
deletion of the notice.

---

## 20. RTH opened and three separate things happened at once

Item 10's owed reading was taken at 13:36Z. It did not come back clean, and what interrupted it is
worth more than the reading was. All five findings are recorded separately because they have
different owners and different fixes, and merging them is how a session ends up fixing the wrong one.

### 20a. The frozen bridge RTT gauge, witnessed live in production

Section 9 recorded this as a live defect read from source. It is now measured on the running system,
which is a stronger claim than the code reading was.

**The bridge stopped getting heartbeat replies at 13:30:48Z** and said so every 30 seconds without
a break: `rithmic.heartbeat_unanswered` fired 13 consecutive times through 13:36:48Z. The last
successful reply is in the same log at **13:29:48.614Z with `rtt_ms=86.4889`**.

**What monitoring saw over the same window:**

| time | `bridge.connected` | `bridge.heartbeat_rtt_ms` |
|---|---:|---:|
| 13:34:24Z | 1.0000 | 86.5000 |
| 13:35:04Z | 1.0000 | 86.5000 |
| 13:36:22Z | 1.0000 | 86.5000 |
| 13:37:36Z | 1.0000 | 86.5000 |
| 13:38:08Z | 1.0000 | 86.5000 |

Identical on all three products, and **86.5 is 86.4889 rounded**, so the gauge is provably still
serving the 13:29:48Z reading eight minutes later. The `> 5000 ms` WARNING
(`monitoring/service.py:81-85`) read 86.5 as current and stayed silent through the whole thing.

🔑 **Why the bridge's own guard could not catch it, which is the part the code reading missed.**
`ProactiveHeartbeatLoop` does have a 90 s liveness check (`HeartbeatManager.cs:185`), but it tests
`_lastFrameTicksUtc`, and `NotifyFrameReceived()` is called on **any** inbound frame rather than on a
heartbeat reply. The tick stream never stopped: `feed.last_tick_age_seconds` read 0.0003 to 0.19 s on
all three products throughout. So the link stayed "alive" by the only test the bridge applies, and
`IsLinkDead` never fired. The comment at `HeartbeatManager.cs:197-199` names this shape exactly, and
calls an unanswered heartbeat on a frame-carrying link "no longer fatal, but worth seeing". It is
worth seeing and there is nowhere to see it: that WARNING is a log line and reaches no gauge.

⚠️ **A correction to the fix recorded in section 9, and it may make the fix bigger.** Section 9 says
the bridge already publishes `heartbeat_count` and `last_heartbeat_utc` so the fix is Python-side
with no rebuild. The first half is confirmed (`BridgeMetrics.cs:153-154`, asserted in
`BridgeMetricsTests.cs:181,233`). The second half is now doubtful. `_lastRttMs` is written **only** in
`HandleHeartbeatResponse` (`:128`), but `_lastHeartbeatUtc` and `_heartbeatCount` are written **there
and also** in `HandleServerHeartbeatRequest` (`:115-116`), which handles a heartbeat Rithmic sends
*us*. If that path is live in production, both published fields stay fresh while the RTT freezes, and
neither is a valid age for the RTT gauge.

⛔ **Not resolved, and the reason is stated rather than guessed.** The server-initiated path logs at
Debug, and the bridge emits no Debug lines at all (509 lines across the process life: 481 info, 19
warning, 9 error), so the log cannot answer it. The probe that would is a read of `heartbeat_count`
off two `rithmic.status` messages 70 s apart while `heartbeat_unanswered` is firing: frozen means the
Python-side fix is sufficient, climbing means the fix needs a bridge-side timestamp stamped at
`HeartbeatManager.cs:128` only, and therefore a rebuild. It is written and ready at
`scratchpad/hb_probe.py`; the stack restarted underneath it before it could run, which reset the
condition it needs.

✅ **Resolved 2026-08-14 19:13Z. The paragraph above stands as the record of what was tried; the
blocker in it is cleared, and the probe stopped needing the degraded condition at all.** That design
waits for `heartbeat_unanswered` to fire and reads `heartbeat_count` across it, which is exactly why a
restart killed it. Reading `HeartbeatManager.cs` gives a stronger test that runs in any condition: the
server-initiated path logs `rithmic.heartbeat_responded` at **Debug** and the bridge emits no Debug
lines, while the reply path **always** logs, at Information (`rithmic.heartbeat`) or Warning
(`rithmic.heartbeat_slow`). So the count delta minus the visible reply lines over one window isolates
the server path exactly, degraded or healthy.

**Predicted first, and refuted.** I expected the delta to exceed the logged reply lines, which would
have made `last_heartbeat_utc` invalid and forced a rebuild. Over `19:10:55.546Z` to `19:13:25.631Z`,
`heartbeat_count` went 146 to 151, **delta 5**; reply-path lines in that same window: **5** (rtt
587.5, 32.3, 30.5, 92.2, 129.1 ms, on a 30 s cadence), with 0 `heartbeat_slow` and 0 `unanswered`.
`last_heartbeat_utc` moved 19:10:27Z to 19:12:57Z, matching the last reply line to the second.

**The whole-process control, which is the part that carries the claim.** 150 s is a small sample and
that window was healthy. `uptime_seconds` read 4407 at T0 and `BridgeMetrics._startTime` is a field
initializer (`BridgeMetrics.cs:13`), so the process started at 17:57:28.5Z; nothing anywhere resets
`_heartbeatCount`. Reply-path lines from that instant to T0: **146**. `heartbeat_count` at T0:
**146**. Difference **0**, across 73 minutes containing **3** `heartbeat_unanswered` (18:10:00,
18:11:00, 18:14:00Z). The boundary is unambiguous: the derived start falls in a clean log gap between
the previous process's last event at 17:56:25.0Z and this one's first heartbeat at 17:58:01.3Z.

🔑 **So section 9's fix stands as written: Python-side, no bridge rebuild.** `last_heartbeat_utc`
tracks the RTT one for one and is a valid age for the gauge. The ⚠️ correction above is itself
corrected: the doubt it raised was real and is now measured away.

⚠️ **What this does not show.** It shows the server-initiated path did not fire once in one process
life of 73 minutes on 2026-08-14, not that it is dead code; Rithmic may send `RequestHeartbeat` under
conditions this sample never reached. The residual risk is bounded, and saying how is what makes
shipping the Python-side fix safe rather than merely convenient: if that path ever does fire,
`last_heartbeat_utc` advances while the RTT freezes, so the staleness check degrades back toward
precisely the blindness section 9 exists to fix, and no further. It fails the way the gauge already
fails today.

✅ **The positive control arrived on its own at 14:11Z, and it makes the defect exact.** The link
degraded again an hour later, but this time replies kept coming, only slowly. The gauge tracked them
faithfully, 9,559 then 13,775 then 23,616 then 26,385 ms across all three products, and the alert
fired on its own:

```
{"key":"bridge.heartbeat_rtt_ms","severity":"WARNING",
 "message":"Bridge heartbeat RTT high: 23616ms","event":"monitoring.alert_fired",
 "timestamp":"2026-08-14T14:11:06.974179Z"}
```

🔑 **So the alert path is proven working, on the same gauge, on the same day, ninety minutes apart.**
That removes the one alternative explanation for the 13:34Z silence, which is that alerting was
broken generally. It was not; it was fed a stale number and had no way to know. **The defect is
precisely a missing staleness guard, and both of its arms are now witnessed in production**: replies
slow and the gauge is right, replies absent and the gauge lies. The dangerous arm is the second one,
because it is the more serious outage and it is the one that reads healthy.

⚠️ **Live at the time of writing, and it is an operator matter rather than a code one.** Round trips
to Rithmic of 9.5 to 27.8 seconds, sustained, inside the cash session, on a link whose `connected`
gauges all read 1.0 and whose tick stream never stopped. The alert is firing correctly, so nothing
here is hidden; what it is reporting is a badly degraded upstream link.

### 20b. Wedge #33, live, inside RTH, and section 12's counts move

Docker Desktop wedged mid-measurement. The engine returned `502 Bad Gateway` on the
`dockerDesktopLinuxEngine` pipe at about **13:41Z** and still `500` at **13:51:40Z**, when every
container read "Up 1 second".

**The auto-heal's own record, which is more exact than my sampling:**

```
{"ts":"2026-08-14T13:51:56Z","event":"wedge-detected","downSeconds":728,
 "probes":"timeout,timeout,timeout","probeSeconds":109}
{"ts":"2026-08-14T13:52:57Z","event":"recovered","engineBackSeconds":44,
 "recoveryCount":31,"totalSeconds":54}
```

**728 s of downtime inside the US cash session**, which puts it past section 12's generous 700 s
worst case, not merely past the 400 s bound. `probeSeconds` 109 is inside the 100 to 145 s band, so
the probe loop held again and section 12's exoneration of it survives a third occurrence.
`engineBackSeconds` 44 is under that section's 49 s median.

⚠️ **Section 12's three headline counts are now stale by two wedges**, both from today: an 11:14Z one
at 493 s and this one. Recounted over all 33 records:

| | section 12 (08-14 morning) | now |
|---|---:|---:|
| wedges, 08-06 to 08-14 | 31 | **33** |
| past a 400 s bound | 22 | **24** |
| past a generous 700 s | 10 | **11** |

Min, median and max are unchanged at 22 / 521 / 4,226 s.

It is a restart rather than a recreate, consistent with the standing finding that the auto-heal never
recreates: `.Created` on `timescaledb` still reads 05:57:15Z and on `nats` 2026-08-12, while the
product containers read 11:57Z from an earlier event, not from this one.

📌 **This is the occurrence section 12's handover row A exists for**, and it was still not decidable,
for exactly the reason recorded there: `Microsoft-Windows-TaskScheduler/Operational` is disabled.

### 20c. T22 did not reproduce on this recovery, and the instrument worked

The restart at 13:51:39Z is the "next occurrence" section 10 said would name its own cause. It named
nothing, because nothing failed. All three products seeded cleanly about 90 to 120 s after the
restart:

| product | `replay_rows` | `svi_buckets` | `suites_failed` |
|---|---:|---:|---:|
| ES | 106,384 | 25 | 0 |
| GC | 64,528 | 84 | 0 |
| NQ | **82,465** | 38 | 0 |

**NQ is the one that matters.** It read zero on three separate restarts on 08-13 with tens of
thousands of rows sitting in its own window; here it replayed 82,465. So the failure is intermittent
rather than deterministic on a cold start, which narrows section 10's two branches no further but
does rule out "NQ always fails this way". All three also cleared `warm_up_buckets = 20` on the seed
alone, which is not the usual outcome and is explained by the hour: 13:51Z is just inside the cash
session, the most favourable time of day for a volume-anchored seed, which is T5's whole point.

### 20d. Item 10: the recorded prediction is refuted, and the sample is confounded

Three stored-trade lag readings inside RTH before the wedge took the rest:

| wall clock | newest stored trade | age |
|---|---|---:|
| 13:36:2xZ | 13:32:52Z | 230.4 s |
| 13:38:5xZ | 13:34:05Z | 287.5 s |
| 13:40:50Z | 13:35:12Z | 337.7 s |

**The prediction stated in section 18 was that the peaks would come down inside RTH**, because a
size-driven batch fills faster when prints arrive faster. It is refuted: the *floor* here is 230 s
against a 14 s peak outside RTH, sixteen times worse, and the age grew across all three samples
rather than sawtoothing. Section 18 named that branch in advance as "the version worth acting on".

⚠️ **Those three points are confounded** and must not be quoted on their own. The wedge was already
developing when they were taken, and they cannot separate "the recorder falls behind under RTH
volume" from "the engine was degrading". The clean re-run they owed was taken after the restart and
is below; it removes the confound and closes the item.

**The clean series, on a healthy engine, inside RTH.** Seventeen samples from 13:53:43Z to 14:04:04Z,
621 seconds of wall clock, starting two minutes after the 13:51:39Z restart. ES shown; GC and NQ track
it within about 2 s at every sample.

| wall clock | newest stored trade | age |
|---|---|---:|
| 13:53:43Z | 13:53:38Z | 5.6 s |
| 13:55:38Z | 13:55:01Z | 36.6 s |
| 13:56:58Z | 13:55:43Z | 74.5 s |
| 13:58:22Z | 13:55:46Z | 155.8 s |
| 14:00:30Z | 13:56:54Z | 216.7 s |
| 14:02:38Z | 13:57:58Z | 280.2 s |
| 14:04:04Z | 13:59:04Z | 299.2 s |

🔑 **Read the middle column, not the right one.** The frontier advanced from 13:53:38Z to 13:59:04Z,
which is **326 seconds of market time persisted in 621 seconds of wall clock, or 52.5 %**. The
recorder sustains about half the rate it needs, so the lag does not sawtooth and does not plateau; it
grows for as long as cash-session volume lasts. There is no peak to quote. Between 13:56:58Z and
13:58:22Z the frontier moved three seconds in eighty-four.

**Item 10 is closed, and section 18's prediction is refuted on a clean sample.** Section 18 predicted
the peaks would come down inside RTH because a size-driven batch fills faster when prints arrive
faster, and it named the opposite branch in advance as "the version worth acting on". The floor
inside RTH is worse than the out-of-hours *peak* by more than an order of magnitude.

### 20e. Why the lag matters, which is not staleness: it is the size of the loss window

This is the part that changes what the lag is for. It was surfaced by following item 10's number
rather than stopping at it, and it is a defect, so it is recorded and **not patched**.

**The lag is exactly the data that dies if the process stops uncleanly.** The recorder holds rows in
memory and `flush_once` is the only thing that writes them. A graceful stop flushes (`run()` calls
`flush_once` from both its `CancelledError` handler and its `finally`), but an engine wedge or a kill
gives that no chance to run, so whatever the lag was holding is gone for good. Today's wedge is the
worked example, confirmed by two independent instruments:

- `public.data_coverage` records the ES trade interval ending at **13:35:30Z**, while the process was
  alive and receiving ticks until about 13:41Z.
- `public.trades` has **no rows at all for 13:36 through 13:45**.

The 337.7 s lag measured at 13:40:50Z was not a display problem. It was a forecast of how much tape
was about to be lost, and it was accurate.

**How much this costs, measured over nine days.** RTH is 390 minutes. Minutes of ES present in
`public.trades`:

| day | 08-05 | 08-06 | 08-07 | 08-10 | 08-11 | 08-12 | 08-13 |
|---|---:|---:|---:|---:|---:|---:|---:|
| minutes present | 131 | 168 | 219 | 198 | 120 | **371** | **342** |

⚠️ **Do not read that row as a trend.** It tracks how many times the stack was interrupted that day,
not a code regression, and the two most recent full days are the two best. What it does establish is
that losing hours of RTH tape is the normal case here rather than an incident.

**`minute_bars` does not share the holes, and the reason matters.** Bars come out complete because the
history replay repairs them: 08-11 is 72 live bars plus 319 backfilled, 08-13 is 298 plus 93, both
reaching 391. Raw trades have no equivalent repair. 99.4 % of `public.trades` is `source='live'`, and
the only other source, `backfill_vp`, covers one window on 08-11 and was a one-off. So a gap in the
tape is permanent, while the same gap in the bars heals overnight.

⛔ **The recorder's own loss ledger cannot see this**, which is the observability half of the defect.
`booksmart_data.ingest_loss_events` records `flush_failure` and `overflow`, and its `trade` totals are
tiny: 5, 51, 30, 56, 35, 290, 364 and 45 rows on the nine days. Both recorded modes require the
process to still be alive to record them. The mode that actually dominates, a queue discarded when the
process dies, writes nothing, so the CRITICAL `ingest_loss_rows` alert is silent through exactly the
event that loses the most data. **A clean loss ledger here is not evidence of a clean tape.**

**Root cause of the lag itself, measured rather than reasoned.** `_drain()` takes every queue whole and
`flush_once` writes the tables **sequentially**, awaiting one transaction per table, so a cycle costs
the sum of all tables and every table shares one frontier. Two controls pin it:

- **It is not `trades` starving behind a bigger table.** `trades` and `bbo_quotes` read the *same*
  newest timestamp, 14:00:47Z, at the same 312.9 s age. They move as one unit, as the shared cycle
  predicts.
- **It is the total volume, and `bbo_quotes` dominates it.** Over the same ten minutes: `bbo_quotes`
  173,955 rows against `trades` 14,854, a ratio of **11.7 to 1**, with `mbp_snapshots` at zero.
  `bbo_quotes` also takes the most expensive path in `_write_insert`: a Python-side dedupe over the
  whole batch followed by an upsert, where every other table gets a plain insert.

Retention is ruled out: the policy on `trades` is `drop_after: 730 days`.

⛔ **Surfaced, not fixed, and deliberately not designed here.** Three directions exist (flush tables
concurrently; cap the per-table batch so one table cannot own a cycle; reduce what `bbo_quotes`
writes or make its upsert cheaper), and they trade off differently against connection count, ingest
correctness and the `bbo-tie-first-write-wins` fix the upsert exists to serve. Choosing between them
changes the live ingest path under load, which is not a call to make autonomously, and a one-line
patch here would be the stopgap-by-default the design principles rule out. **The measurement that
picks the direction** is the share of a flush cycle spent inside the `bbo_quotes` write, which
`last_flush_ms` already tracks in aggregate but is not broken out per table.

**What it blocks.** `backfill/seeder.py` reads `public.trades` for the restart replay, so this is also
the upstream half of T22: a seed that finds nothing to replay may be reading a window the recorder
never flushed. That does not explain 20c's clean run, but it does mean T22 cannot be closed against
`replay_rows` alone without checking coverage for the same window.

**The mechanism underneath it is known and deliberate, so this is not a new defect.** `D141`
already measures ES pinned at the 50,000-slot cap and NQ reaching it, with market data discarded
oldest-first, and `monitoring/service.py:517-528` records that no threshold is set because one would
sit permanently lit. Today's cumulative `feed.queue_overflow_drops` was still 0 at the time of the
reading, and the queue peaked at 3,982 on ES and 5,016 on NQ, which is the *quietest* RTH open in
nine days. For scale, the same counter reached **3,419,879 on ES and 5,957,854 on NQ** in a single
process life on 08-12. What item 10 adds to D141 is the downstream consequence in seconds rather
than in dropped events.

---

## 21. Row H's fix written out, then applied on the operator's word

Row H was the last handover row carrying a direction rather than a change. Section 20a's probe
answered what blocked it, so the change is now exact. It stays unapplied: a live defect is a bin 2
item under the no-autonomous-fix rule, and the point of writing it out is that the decision is one
word instead of a sprint.

⚠️ **It is four sites, not the two section 9 implied.** Section 9 says "the fix is Python-side and
needs no bridge rebuild", which is true and is now measured. But the bridge gauges are **not** copied
out of `get_status()` by prefix: `monitoring/service.py:537-547` sets each one by hand. A new key in
the feed therefore reaches no rule until it is also named there. A one-line reading of section 9
would have shipped a metric that nothing evaluates.

**Site 1, `feeds/nats_feed.py`.** A module-level helper; `datetime` and `timezone` are already
imported at `:10`, so no import changes.

```python
def _heartbeat_age_seconds(last_heartbeat_utc: str | None) -> float | None:
    """Seconds since the bridge last recorded a heartbeat, or None if unknown.

    The bridge stamps this in HandleHeartbeatResponse beside the RTT, so it
    ages exactly when the RTT stops being current. The one other path that
    stamps it, HandleServerHeartbeatRequest, contributed 0 of 146 heartbeats
    across a whole process life measured 2026-08-14; see section 20a.
    """
    if not last_heartbeat_utc:
        return None
    try:
        stamped = datetime.fromisoformat(last_heartbeat_utc.replace("Z", "+00:00"))
    except ValueError:
        return None
    return max(0.0, (datetime.now(timezone.utc) - stamped).total_seconds())
```

and one key in `get_status()`, directly under `bridge.heartbeat_rtt_ms` at `:460`:

```python
"bridge.heartbeat_age_seconds": _heartbeat_age_seconds(
    bridge_status.get("last_heartbeat_utc")
),
```

**Site 2, `monitoring/service.py`, inside the `bridge.state` block after `:541`.** Guarded, because
the helper returns `None` before the first status message and a `None` must not become a `0.0` that
reads as perfectly fresh:

```python
hb_age = status.get("bridge.heartbeat_age_seconds")
if hb_age is not None:
    self._registry.set_gauge("bridge.heartbeat_age_seconds", float(hb_age))
```

**Site 3, `monitoring/service.py`, a new rule after the `bridge.heartbeat_rtt_ms` rule at `:80-86`.**

```python
{
    # The RTT alone cannot see a total stop. `_lastRttMs` is written only in
    # HandleHeartbeatResponse, while Program.cs:133,143 republishes the last
    # value every second, so when replies stop the gauge freezes at whatever
    # it last read and the `> 5000` rule above reads it as current. On
    # 2026-08-14 it served 86.5 ms for eight minutes with that rule silent.
    #
    # 120s is calibrated, not guessed: 152 gaps between answered heartbeats
    # in one process life run 30.0s median, 36.5s p95, worst 45.1s. 120s is
    # four missed heartbeats and 2.7x that worst legitimate gap. The
    # degraded process in the same log ran a 1,109s gap, so this catches the
    # real mode with sixteen minutes to spare.
    #
    # WARNING, not CRITICAL, on purpose: ticks kept flowing throughout the
    # 2026-08-14 episode (feed.last_tick_age_seconds read 0.0003 to 0.19s),
    # so this is a degraded control channel, not lost data. The FEED STALE
    # CRITICAL rule already owns "no data".
    #
    # sustain 0 for the same reason as feed.last_tick_age_seconds: the
    # metric IS a duration, and evaluation still needs two consecutive
    # violating cycles.
    "key": "bridge.heartbeat_age_seconds",
    "op": "gt",
    "value": 120,
    "severity": "WARNING",
    "template": (
        "Bridge heartbeat stale: no reply for {value:.0f}s; the RTT gauge "
        "is frozen rather than low, so check the Rithmic link."
    ),
    "sustain": 0,
},
```

**Site 4, `monitoring/service.py:443`, and this is the one that is easy to miss.** Add
`self._alert_state.pop("bridge.heartbeat_age_seconds", None)` beside the existing pops. The comment
already at `:445-449` gives the reason and it applies unchanged: the market-closed filter at `:439`
removes the key from evaluation but `_evaluate_thresholds` skips an absent key **without clearing its
state**, so a clock started before the 17:00 to 18:00 ET break survives it and fires on the first
cycle after reopen. `sustain: 0` does not exempt it, because evaluation still requires two
consecutive violating cycles.

**The tests that pin it**, in the two files that already own these surfaces:

- `tests/integration/test_nats_feed_status.py`: a status carrying `last_heartbeat_utc` 300 s in the
  past yields `bridge.heartbeat_age_seconds` within a second of 300; a missing key, an empty string
  and an unparseable string each yield `None` rather than 0.
- `tests/integration/test_monitoring_bridge.py`: the rule fires at 121 s and is silent at 119 s; a
  `None` age sets no gauge at all; and the alert state is cleared across a market-closed cycle, which
  is the only test that would catch site 4 being skipped.

**Mutations that prove they are load-bearing**, per `pin-the-defect`: flip site 3's `op` to `lt`, and
the threshold test must fail; return `0.0` instead of `None` from the helper's two guard paths, and
the `None` test must fail; delete site 4's pop, and the market-closed test must fail. Each applied,
killed, reverted.

📌 **Red before green applies when this is picked up.** These are behaviour changes, so the failing
tests are committed on their own first, per the rule in `AGENTS.md`.

⚠️ **What the change does not cover.** The age compares the bridge's wall clock against the
consumer's; both containers share the host kernel clock so skew is nil, but that is a property of
this deployment rather than of the code. And `BridgeMetrics.cs:106` initialises `LastHeartbeatUtc` to
construction time, so between process start and the first reply the age measures uptime rather than
heartbeat silence. That window is about 33 s in the sample measured and `bridge.connected` covers it,
so it is recorded rather than handled.

### 21a. ✅ Applied. What shipped, and where it differs from the plan above

The operator lifted the no-autonomous-fix rule for this row and for row F, in those words: "ok fix
both". Row H shipped. Row F did not, and section 23 records why.

**Red first, in two commits, so the red state is in git history rather than asserted.** `0a9cf17`
carries the tests alone and fails against its own parent for the stated reason: `KeyError:
'bridge.heartbeat_age_seconds'` on eight feed-side tests, and `StopIteration` at collection on the
monitoring file, because `next(r for r in _THRESHOLDS if r["key"] == KEY)` finds no such rule.
`32fe61c` turns them green with the four sites, 79 insertions and no deletions.

**Three deviations from the plan above, all deliberate.**

1. **The monitoring tests went in a new file**, `tests/integration/test_monitoring_bridge_heartbeat_age.py`,
   not in `test_monitoring_bridge.py` as written at line 1353. That file owns gauge *registration*
   and holds no threshold machinery. `test_monitoring_feed_staleness.py` is the real precedent: a
   threshold rule with a calibration constant, a market-closed pop and a control gets its own file,
   and this rule is that shape exactly. The new file follows it closely enough that the two read as
   siblings, including resolving the limit out of the production `_THRESHOLDS` list so a retune moves
   the tests rather than silently outdating them.
2. **A skew clamp was added that the plan did not name.** `max(0.0, ...)` in the helper, with its own
   test. The paragraph above records skew as "nil in this deployment, a property of the deployment
   rather than of the code" and that is still true; the clamp is what stops it being a property of
   the deployment. Without it a bridge host running fast yields a negative age, which is below every
   threshold and reads as perfect health.
3. **The tests are stamped in the bridge's own format**, `%Y-%m-%dT%H:%M:%SZ`, taken from
   `BridgeMetrics.cs:154` rather than from `datetime.isoformat()`. This is the positive-control trap:
   a healthy case built from a shape production never sends can pass against a parser that would fail
   on the real wire format.

**Seven mutations, applied and reverted one at a time by a harness that restores in a `finally` and
verifies the tree afterwards. None survived.**

| Mutation | Killed |
|---|---|
| Site 3 `op` `gt` to `lt` | 6 tests, including the control and the boundary |
| Threshold 120 to 40, below the measured worst gap | `test_measured_worst_gap_is_not_the_threshold` and `test_a_beat_late_does_not_fire` |
| Helper returns `0.0` for a missing stamp | the missing, empty and no-status tests |
| Helper returns `0.0` for an unparseable stamp | `test_an_unparseable_stamp` |
| Drop the `is not None` guard on `set_gauge` | `test_an_unreadable_stamp_sets_no_gauge_and_cannot_fire` |
| Drop site 4's market-closed pop | `test_sustain_clock_does_not_survive_a_scheduled_break` |
| Drop the skew clamp | `test_a_stamp_from_the_future_clamps_to_zero` |

The threshold mutation is the one worth naming. Moving the limit to 40 s does **not** break the
firing tests, because 600 s still exceeds 40 s; it breaks the guard that asserts the measured worst
legitimate gap sits strictly below the limit. Without that guard a retune could quietly make every
no-false-fire test vacuous while they all stayed green.

**Verification.** `ruff` clean on both source files and both test files. 176 pass across the new
files and their five neighbours. A wider sweep of everything matching feed, monitor, bridge, nats or
status: **745 passed, 1 skipped, 0 failed** in 3m53s. The full suite is not covered; it does not
finish inside this harness's ten-minute cap and `pytest-xdist` is not installed here.

⚠️ **This makes the system more active, which is flagged rather than assumed.** It is a new WARNING
page to the monitoring channel. Three things bound it: it is gated on market-open, it needs two
consecutive violating cycles, and 120 s is four missed beats and 2.7x the worst gap in 152 observed.
The full distribution of those 152, against a 30 s nominal cadence, is 21.4 s min, 30.0 s median,
36.5 s p95 and 45.1 s max, and the only gap above 45 s sat at the edge of a degraded episode through
which market data kept flowing (`feed.last_tick_age_seconds` 0.0003 to 0.19 s), which is why the
rule is a WARNING rather than a CRITICAL: this is a control channel gone quiet, not a dark desk. On
the 73-minute
sample in section 20a it would have fired **zero** times, including across the three
`heartbeat_unanswered` events at 18:10, 18:11 and 18:14Z, because each was answered again inside the
next cadence. The threshold is one number in `_THRESHOLDS` and the tests follow it, so a retune is
cheap.

---

## 22. Items 2 and 3: the retired OIC path verified inert, which was the actual ask

The instruction on these two was not to finish the removal: "we retired OIC but we dont have to fully
wipe it now because that spans many files and is a bigger task, we can just ensure that it doesnt
affect the rest of the project in any way." Nothing in this document recorded that check having been
run. It is run and recorded here.

**Code: inert.** A word-boundary grep for `\bOIC_`, `\bOIC\b`, `IVOL_`, `ivolatility`,
`OptionsProvider.OIC` and a quoted `oic`, across the repo outside `docs/`, returns in `src/` exactly
two hits, and both are comments recording the removal: `options/uoa/snapshot_adapter.py:80` and
`options/engine.py:295`. `config/` returns nothing at all. A first pass without word boundaries
matched `choice`, `choices` and `voice`, so the count above is from the anchored pattern and the
loose one should not be repeated.

**The absence is pinned rather than merely observed**, which is the stronger result and the one worth
having:

- `tests/test_config_env_aliases.py:151-186` asserts the five retired credential env names no longer
  reach `OptionsConfig`, field by field, and that `OptionsProvider("oic")` raises.
- `tests/test_options_provider_scheduling.py:89-183` asserts the **rithmic** arm no longer accepts
  `"oic"`. That is the one that matters, because GC's arm is rithmic and until D217 a single env line
  could point GC's options analytics at a GLD ETF proxy. It also asserts
  `create_options_feed(provider="oic")` fails.
- `tests/test_config_golden_snapshot.py:53-63` pins the six keys leaving the golden config, and
  `tests/options/test_options_spec_wp1c.py:74` pins the two proxy spec fields.

So an edit that reintroduces the path fails a test rather than shipping quietly. That is what "cannot
affect the rest of the project" means in a form that outlives this session.

⚠️ **What is not inert, and it is unchanged: the credential.** Re-checked just now by `docker
inspect` with values redacted, all five names are still in the environment of **both** containers,
`booksmart-booksmart-1` and `booksmart-rithmic-bridge-1`: `OIC_EMAIL`, `OIC_PASSWORD`, `OIC_USER_ID`,
`OIC_BEARER_TOKEN`, `IVOL_BEARER_TOKEN`. Deleting code revoked nothing; those stay valid at
iVolatility until they are rotated vendor-side. That is item 2, it is the half that matters, and no
deploy touches it. Item 3's `sed` takes them out of `.env.prod`, which I cannot verify directly
because that file may not be opened, and that constraint is itself why the removal is handed over
rather than done.

📌 **The answer to the ask**: the retired path cannot affect the running system, and what survives is
a live vendor credential rather than a code path. Items 2 and 3 stay operator-only and unchanged.

---

## 23. Row F was authorised, and it did not ship. The recorded fix is inert

The operator lifted the no-autonomous-fix rule for rows F and H together ("ok fix both"). Row H
shipped, at section 21a. Row F stopped, and this section is why. It is not that the work got
expensive. It is that resolving the value through the production path, which is the first thing
`diagnose` Phase 2 asks for, refuted the change written on the row.

### The one command

```
what the SPECIALIST renderer (registry.py:44 PromptBuilder()) would resolve:
  GC: product_id=GC -> gc-default.yaml  gate=0.13
  ES: product_id=ES -> es-default.yaml  gate=0.13
  NQ: product_id=NQ -> nq-default.yaml  gate=0.13

what the TRACKER reads (profile-resolved -draft for ES/NQ):  GC 0.13  ES 0.065  NQ 0.075
```

and, per template file, with the dataclass default applied where the file is silent:

| file | `svi.regime_pressure_threshold` in the YAML | effective |
|---|---|---|
| `gc-default.yaml` | absent | 0.13 |
| `es-default.yaml` | absent | **0.13** |
| `es-draft.yaml` | 0.065 | 0.065 |
| `nq-default.yaml` | absent | **0.13** |
| `nq-draft.yaml` | 0.075 | 0.075 |

`SVITemplate.regime_pressure_threshold` is `float | None = None` (`templates.py:89`), so a silent
file falls through to `SVIConfig`'s own default of 0.13 (`indicators/svi/config.py:52`). No
`-default.yaml` carries the key. Only the two `-draft` files do.

### So row F's recorded action is wrong three times over

1. **It is inert.** Adding `tokens["svi_gate"] = str(svi.regime_pressure_threshold)` and substituting
   it at `svi.md:100` and `:102` renders **0.13 for all three products**, which is the number already
   hardcoded there. The defect would be reported fixed and nothing would change.
2. **The hashes it says to re-pin do not exist.** `tests/ai/test_wp4_prompt_byte_identity.py` is
   GC-only: `_GOLDEN_SPECIALIST_SHA` has six keys, one per specialist, and svi's is
   `947e650a…f8c881d4`. There are no ES or NQ specialist hashes anywhere in the repo.
3. **It leaves the worked example false.** `svi.md:102` reads "short=+0.11 staying NEUTRAL/DRIFT (not
   TRENDING) is correct, not a miss, it is below the 0.13 trend gate". Substitute a token that
   actually resolves to ES's 0.065 or NQ's 0.075 and the sentence contradicts itself: +0.11 is
   **above** both. The example has to be rewritten, not tokenised, and rewriting it moves GC's render
   and does force a documented re-pin of the one hash that does exist.

### The root cause, which is a superseded path that survived

`registry.py:44` is `_PROMPTS = PromptBuilder()` with no arguments. That default path resolves
`load_product_template(spec)`, which is hardcoded to `<product_id>-default.yaml`
(`templates.py:364-370`). Its own docstring records the status: "WP2 resolves the template from the
active product; **WP3 supersedes this with the profile-selected template path.**" WP3 landed, the
profile selects `es-draft.yaml` and `nq-draft.yaml` for the tracker, and this call site was never
moved. `main.py:2738` builds a *second* `PromptBuilder(spec=…, template=analysis_template)` with the
correct profile-resolved template, but that instance serves the top-level personas; the specialist
renderer is the module-level singleton and reads the `-default` files.

⚠️ **This is a second defect, wider than row F.** Any token derived from the template can diverge the
same way. Today the only other one is `svi_bucket`, and it happens to agree by coincidence
(`es-default` 4000 = `es-draft` 4000, `nq-default` 1500 = `nq-draft` 1500), so nothing else is
currently wrong. That coincidence is the whole reason this has been invisible.

### Two ways to fix it, and what each costs

**Option A, give the `-default` files the value.** Write `regime_pressure_threshold: 0.065` into
`es-default.yaml` and `0.075` into `nq-default.yaml`, tokenise, and add a test pinning `-default`
equal to `-draft` for the key. Small, local, no import-time risk. It is also precisely the stopgap
the design principles rule out: it keeps a superseded path alive by maintaining a copy of the truth
inside it, and the test that guards the copy is the admission. Every future template value inherits
the same obligation.

**Option B, make the specialist renderer read what the tracker reads.** The long-term shape, and it
deletes the divergence rather than guarding it. **Measured blast radius, and it is not small:**
`load_profile_from_env()` raises `ProfileError` when `BOOKSMART_PROFILE` is unset, by design, because
there is no implicit-GC boot path. `registry.py:44` runs at **module import**. Today
`import booksmart.ai.specialists.registry` with no profile env succeeds and resolves spec `GC`;
routed through the profile it would raise on import for every test, script and tool that has not set
the variable.

📌 **Recommendation: B, with the singleton made lazy first.** Turning `_PROMPTS` into a
lazily-built, cached accessor removes the import-time failure, after which the profile-resolved
template is a safe default and Option A's duplication is never created. That is three steps rather
than one, and step 3 is the behaviour change.

### The half that needs the ruling regardless of A or B

⚠️ **Correcting the gate makes ES and NQ more active on the live AI path**, so it is flagged before
it ships rather than after. The specialist is currently told the trend gate is 0.13 when ES's tracker
uses 0.065 and NQ's uses 0.075. It is therefore calling flow "correctly NEUTRAL, below the gate" that
the tracker already classifies as TRENDING, and the prompt hands it a worked example that says so in
as many words. Fixing it moves the specialist toward calling **more** flow TRENDING on two of three
products. The direction is not incidental to row F; it *is* row F. The size of it is not measured,
and measuring it needs a render diff plus a specialist replay, not an argument.

📌 **Reversibility.** Steps 1 and 2 (lazy singleton, profile-resolved template) are byte-identical in
render today and revert cleanly. Step 3 (the number itself, and the rewritten worked example) changes
what the ES and NQ specialists are told, is one commit, and reverts by reverting it. Nothing here
touches the tracker, so the classifier's own behaviour is unchanged under every option.

### 23a. Option B approved, and it turns out to be a recorded obligation from 2026-07-20

The operator took the recommendation. Before implementing, two facts surfaced that were not in the
section above and that change how this is executed.

**The `-default` copies are generated, and they exist because of this exact bug.**
`config/templates/es-default.yaml:1-6` says so in its own header: "GENERATED COPY of es-draft.yaml,
do not edit directly, keep in sync", because `load_product_template` "a WP2-era leftover the WP3
profile system never migrated" resolves `{product_id}-default.yaml` at import, and **the ES and NQ
processes crash-loop without the file** (first hit at the 2026-07-20 relaunch). So Option A is not
"introduce duplication"; the duplication is already there, deliberately, as containment. What went
wrong is narrower and worse: the copy is hand-synced, and when `regime_pressure_threshold: 0.065`
was added to `es-draft.yaml` on 2026-08-13 the copy was not regenerated. `tests/test_es_nq_products.py`
already pins `-default` equal to `-draft` for `options_engine` and `heatmap`, and not for `svi`.

**Option B is already the recorded obligation**, in `tasks/backend-relaunch-review-log.md:65-66`:
"OBLIGATION (next planning session): make the bare `PromptBuilder()` default resolve the active
profile's template path and delete the copies." Never done. So this is not a new architectural call;
it is executing a decision that was taken and then carried.

**The plan, four steps, one commit each, value first.**

| # | Step | Render change today | Verify |
|---|---|---|---|
| 1 | `registry.py:44` singleton becomes lazy and cached | none | import with no `BOOKSMART_PROFILE` still succeeds, as a subprocess test |
| 2 | bare `PromptBuilder()` resolves product and template from the profile | none, no token reads the gate yet | ES resolves `es-draft.yaml`, gate 0.065; GC byte-identity holds |
| 3 | `{{svi_gate}}` token, `svi.md:100` and `:102` rewritten, GC golden svi hash re-pinned | **yes, and this is the behaviour change** | red first: the ES render states 0.065 |
| 4 | delete the two generated copies | none | four test files move off `-default`: `test_es_nq_products`, `test_skill_load_failure`, the two `test_mech_dimensions_*`, `test_regime_ladder_shape` |

Step 4 is separable and is the "replace, do not accumulate" half. Steps 1 and 2 are the enabler and
are byte-identical; step 3 alone changes what the ES and NQ specialists are told.

---

## 24. INCIDENT: `skills/` and `config/` are production, mounted live from this working tree

**Raised 2026-08-14 while executing steps 3 and 4 of section 23a. Two edits in this repository
reached the running product containers the instant they were written to disk, and each of them would
have crash-looped ES and NQ on their next restart. Both are reverted, and production is confirmed
recovered. This section is the record; the deploy gate it creates is at the end.**

### The fact that was not written down anywhere

```
> docker inspect booksmart-booksmart-es-1 --format '{{range .Mounts}}{{.Source}} -> {{.Destination}}{{println}}{{end}}'

C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\config -> /app/config
D:/booksmart-data -> /app/data
C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\skills -> /app/skills
```

`src/` is not in that list; it lives inside the image. So the three payloads a session edits have
three different routes to production:

| what you edit | when it reaches production |
|---|---|
| `skills/**` | **immediately.** This working tree *is* the mount. |
| `config/**` | **immediately.** Same mount, same instant. |
| `src/**` | only after an image rebuild and redeploy. |

AGENTS.md carries the config half already, as "Config ships on a container restart. Code needs the
deploy." That is understated in the way that bit here: **there is no restart in it.** The file is
read at the moment the code reaches for it, so a template or a prompt is live for the next *read*,
not for the next boot. And it never named `skills/`, which is the one that fails hardest, because the
prompt builder refuses a half-filled prompt by design.

### Failure one: the prompt token, step 3

`skills/specialists/svi.md` was rewritten to carry `{{svi_gate}}`. The code that fills that token is
in `src/`, so the running image does not have it. Probed inside the live ES container:

```
RAISED ValueError unresolved skill token(s) ['svi_gate'] for product 'ES'
  - no substitution value in the token dict
```

This is a hard failure and not a degradation. `_load_skill` raises rather than shipping a prompt with
an unresolved placeholder, which is correct behaviour and is exactly why the mismatch is fatal rather
than cosmetic.

### Failure two: deleting the generated copy, step 4

`config/templates/es-default.yaml` was deleted. The running image still resolves that literal path at
import time, through `templates.py:370` reached from `registry.py:44`. With the file gone the
container could no longer import `booksmart.ai.specialists` at all:

```
FileNotFoundError: [Errno 2] No such file or directory:
  '/app/config/templates/es-default.yaml'
```

Section 23a had this in front of it and did not read it as a live constraint: the header of that very
file says the ES and NQ processes crash-loop without it, and the first crash-loop was the 2026-07-20
relaunch. The step-4 row says "delete the two generated copies" with a render-change column of
"none", which is true of the render and false of production.

### Blast radius, measured rather than assumed

Neither failure faulted the running processes. Both containers had imported the module and cached the
prompt before the edits, so nothing re-read either file in the window. Confirmed against the live
log: 800 lines spanning `2026-08-14T19:38:21Z` to `21:58Z`, filtered for `unresolved skill token`,
`FileNotFoundError`, `es-default` and `Traceback`, **0 hits**, with the newest line current.

That is luck, not safety. The exposure was the next restart, on a host that runs a
`booksmart-watchdog-1` container.

### Recovery, and the order it was done in

Both yaml files restored with `git checkout HEAD --`, `svi.md` restored from `7ba3a54^`, and then the
prompt half reverted wholesale by checking out `12c2939` for the four affected files, so the bad
`svi.md` was never put back on disk even momentarily. Verified live:

```
> docker compose --env-file .env.prod -p booksmart exec -T booksmart-es python -c \
    "from booksmart.ai.specialists import load_specialist_prompt as L; t=L('svi'); \
     print('LOADED_OK len=', len(t), 'unresolved=', '{{' in t)"

LOADED_OK len= 15169 unresolved= False
```

### Where row F stands

**Fixed in the repository, held out of production.** The image-resident halves are committed and
inert until the rebuild: the lazy renderer (`a4fc3fd`, `ab7bc57`), the profile-aware template
resolution (`7aa16cf`, `12c2939`), and the test migration off the copies (`fd669b8`). The two live
halves are reverted by `6f5ce22` and wait on the same rebuild.

⚠️ **Until that rebuild ships, the defect is still live and unchanged:** the ES tracker classifies on
0.065 and the NQ tracker on 0.075, while both specialists are still told the trend gate is 0.13 and
are still handed a worked example built on 0.13.

✅ **BOTH REBUILDS HAVE SHIPPED AND ROW F IS CLOSED. Corrected 2026-08-15; see the end of the deploy
gate section below for the measurement.** Every commit named in the paragraph above is deployed, the
two live halves landed at `cdc2d60` and `942d0b2`/`77099e1`, and the specialists are now told their
own product's gate: GC 0.145, ES 0.065, NQ 0.075. The warning above is left in place because it is
the correct warning for the state it describes and the ordering rule it enforces is permanent.

### 🔒 The deploy gate, two items. ⚠️ CORRECTED 2026-08-15: it is TWO rebuilds, not one

~~`scripts/deploy.ps1` is refused by the permission layer, so this is an operator action.~~ Both
items are finished work, not pending work.

⚠️ **CORRECTED 2026-08-20. The refusal expired on 2026-08-16 and the handoff clause with it.** The
operator ruled that day that `deploy.ps1` is not blocked and that deploying is an action a session
runs when a task calls for it; `tasks/operator-rulings.md:385-393` is the record, and the
blocked-probe list in `AGENTS.md` was corrected to match. That reaches the rule and not the Claude
Code classifier, which is a separate gate and still denies it on some attempts and not others; see
`AGENTS.md`'s `deploy.ps1` entry. So this section's "operator action" was
already wrong when the gate closed the day before, and would have stayed wrong for anything that
inherited it. What does **not** change is everything the ruling left standing: the STOP conditions,
the ordering check on the `config/` and `skills/` bind mounts and on `scripts/docker_autoheal.ps1`,
and `deploy.ps1`'s own internal build-then-migrate-then-recreate order. Nothing here is re-run,
because the gate above is discharged on measurement and the deploy is owned elsewhere.

**The rebuild this section was waiting for HAS shipped.** Measured 2026-08-15: the image was built
`2026-08-14T22:21:35Z` and the containers created `22:22:10Z`, off `7111821`, and
`git merge-base --is-ancestor` puts `12c2939`, `7aa16cf`, `fd669b8` and `6f5ce22` all inside it. So
the gate as originally written is discharged. The two items still do not release together, and the
reason is a distinction the original paragraph collapsed.

| # | Action | Command | State, 2026-08-15 |
|---|---|---|---|
| 1 | Re-apply the held prompt change | `git revert --no-commit 6f5ce22` (restores `930421e` and `7ba3a54`) | ✅ **DONE 2026-08-15**, `19b8955` red then `cdc2d60` green. Not by revert: see below |
| 2 | Delete the two generated copies | `git rm config/templates/es-default.yaml config/templates/nq-default.yaml` | ✅ **DONE 2026-08-15.** The `git rm` was NOT refused this time. Landed split across `942d0b2` and `77099e1`: see below |

#### ✅ Both items are closed. Three things happened that this table did not predict

Written 2026-08-15 by the session that ran them. Recorded as D245 and D246 in `docs/work-inventory.md`.

**Item 1 was not run as a revert, and should not have been.** The second rebuild it was blocked on
had already happened, so the token was fillable; but `7ba3a54`'s test half pinned GC's gate at 0.13,
and gold moved to 0.145 in between, so a straight `git revert` would have restored a test asserting a
number that is no longer true. It was re-applied by hand instead, red first (`19b8955`) then the
mount (`cdc2d60`), with GC re-pinned at 0.145. Gated on measurement from inside the containers, both
before and after: `_build_skill_tokens` in the deployed image contains `svi_gate` and all three
products build it, and after the write all three render it with no unresolved token, at 15,185 /
15,302 / 15,320 chars. The `svi` golden SHA is re-pinned for the fifth time, and the GC render was
diffed before and after to confirm one hunk moved.

**`git rm` was not blocked.** The paragraph below says it was refused by the permission classifier;
re-tested 2026-08-15, it ran and printed both `rm` lines. That entry is left in place because it was
true when written, but treat it the way AGENTS.md says to treat every blocked-probe claim: re-test
before repeating it.

**And the two-file warning below was right, which is why the split hurt.** The deletion and the
`tests/test_svi.py` count were staged as one change and came apart, because the parallel session's
`942d0b2` staged wholesale and took the two deletions into a commit about a docs retraction. `main`
was red until `77099e1` landed the count. Full account in `tasks/lessons.md`, 2026-08-15.

#### ⚠️ Item 2 needs a second edit, and the `git rm` alone leaves the suite red

Added 2026-08-15 by the heatmap session, which tried to run item 2 and stopped.

**The safety of the deletion is now settled by measurement, not by reading.** Four checks:

- `src/booksmart/products/templates.py` is **byte-identical** between the working tree and the
  deployed image (`git diff 7111821 -- src/booksmart/products/templates.py` is empty), and
  `load_product_template` at `:388-420` resolves through the profile, then through
  `template_path_by_product()`. It constructs no `<product>-default.yaml` name anywhere.
- All three profiles name a file that survives the deletion: `config/profiles/gc.yaml:8` names
  `gc-default.yaml`, `es-draft.yaml:8` names `es-draft.yaml`, `nq-draft.yaml:8` names
  `nq-draft.yaml`. So `es-default.yaml` and `nq-default.yaml` are named by nothing.
- Nothing in `src/` globs the templates directory. The only glob over it in the whole repo is in
  a test, and that test is the problem below. `src/booksmart/products/templates.py:375` globs
  `PROFILES_DIR`, which is a different directory and is unaffected.
- The stack restarted on its own at 06:06:30Z this morning, bringing the **deployed image** up
  against the **current** `config/` bind mount. All three product containers report `running`,
  `restarts=0`, no `FileNotFoundError` and no template resolution error. Numbers in
  `docs/wsl-shutdown-recovery-cost-2026-08-15.md`.

**The blocker nobody had noticed.** `tests/test_svi.py:742-743` iterates the templates directory by
glob and asserts a hand-kept count:

```python
templates = sorted(TEMPLATES_DIR.glob("*.yaml"))
assert len(templates) >= 5, f"expected the five product templates, got {templates}"
```

There are exactly five files there today. The deletion takes it to three, so **`git rm` on its own
turns that test red**, and the failure message would send the next reader looking for a missing
template rather than at a deliberate deletion. The count has to move to 3 in the same commit, with
the comment saying why. Do not weaken it to `>= 3` ahead of the deletion; with five files present
that change is silently green and just leaves a looser guard if the deletion never happens.

**Why this session did not do it.** The `git rm` was refused by the permission classifier. That is
a reasonable refusal on a tracked-file deletion and it was not worked around. Handing it over per
the blocked-probe rule.

**The whole change, so the decision is one word:**

```bash
git rm config/templates/es-default.yaml config/templates/nq-default.yaml
# then in tests/test_svi.py, the assertion above becomes:
#   assert len(templates) == 3, f"expected gc-default, es-draft, nq-draft; got {templates}"
# with the comment recording that es-default.yaml and nq-default.yaml were the WP2-era copies
# no profile ever named, deleted once 12c2939 made the bare builder resolve the profile template.
PYTHONPATH=src python -m pytest tests/test_svi.py tests/test_es_nq_products.py tests/test_config_golden_snapshot.py -q
```

`gc-default.yaml` stays. It is named by GC's profile and pinned equal by
`tests/fixtures/golden_config_gc.json`. Deleting it is a different and much larger change.

**Why item 1 did not release with item 2, and this is the sentence that was wrong.** The original
text read "after the image, either order is safe, because the code then resolves the profile's
template and fills the token itself". Those are two different capabilities and only the first one
shipped. `12c2939` fixed template **resolution**, and it is deployed. The **token filling** was
removed by `6f5ce22`, which is also deployed, and it came back to the tree at `47e22aa` on
2026-08-15 07:24:50, which is **after** the image was built. Measured directly:
`git show 7111821:src/booksmart/ai/prompt_builder.py` contains no `svi_gate` at all, while
`git show HEAD:...` has it at `:301`.

So the running containers can resolve the right template and still cannot fill `{{svi_gate}}`.
Running item 1 today writes that token into `skills/specialists/svi.md`, which is a **live bind
mount on all three product services**, and the next process to build a prompt raises
`ValueError unresolved skill token(s)`. That is the 2026-08-14 incident repeated move for move, and
the damage is invisible until the next restart because the running processes have already cached.

**Item 1 releases when an image carrying `47e22aa` is deployed.** Nothing else gates it.

✅ **THAT CONDITION IS SATISFIED AND ITEM 1 HAS SHIPPED. Corrected 2026-08-15, and the three
paragraphs above are kept only because the ORDER they enforce is the reusable part.** The second
rebuild went out, and D246 records the gate it was held behind: *before* the skill file was written,
`_build_skill_tokens` was read **from inside the running containers** and confirmed to contain
`svi_gate`, with all three products building it, GC 0.145, ES 0.065, NQ 0.075. Only then was
`skills/specialists/svi.md` edited, at `cdc2d60`. That is the mount-forced order executed exactly as
this section demands, so the `ValueError` above was never armed.

⚠️ **This file contradicted itself for part of a day and the contradiction ran in the dangerous
direction, which is why it is corrected rather than deleted.** The table at the top of this section
already said item 1 was **DONE**, `19b8955` red then `cdc2d60` green; the prose below it went on
saying the token was undeployed and that `svi.md:100` "still carries the literal". Measured
2026-08-15: that line and two others carry `{{svi_gate}}`, and `47e22aa` is an ancestor of `HEAD`. A
reader who reached the prose first would have concluded a shipped fix was unsafe and held or reverted
it, which puts the ES and NQ specialists back on 0.13 against trackers classifying on 0.065 and
0.075. **A stale warning is not a safe failure mode; it is a live instruction to undo working code.**

⚠️ **The defect at the head of this section is CLOSED**, on three products rather than the two it was
written for: GC was also quoting a gate its own tracker had stopped classifying on once D245 moved
gold to 0.145.

### The rule this creates

**Before editing or deleting anything under `skills/` or `config/`, check the mounts.** One command,
`docker inspect <container> --format '{{range .Mounts}}...'`. If the path is mounted, the edit is a
production change and the question is no longer "does the test pass" but "does the *currently
deployed image* still work against this file". A change that needs new code to be understood cannot
go on a mounted path until that code is deployed.

---

## 25. Row B re-measured: the VM is not short of headroom, it is at 98% of its ceiling

The operator's read on the blocked rows was that none of them look critical. Three of the five agree
with that on inspection. Row B does not, and the reason is a number the row did not have when it was
written. It said "Measured driver: 277 MiB available of 7.756 GiB", which is a snapshot and reads as
a transient. The instrument for the real question was already in the database.

### The steady state, per product, from a cold start

`public.system_metrics` has carried `memory_mb` per instrument since 2026-05-15 for GC and
2026-07-19 for ES and NQ. All three product containers started at `2026-08-14T19:38:06Z`, so the
whole warm-up is on the record. Twenty-minute means, MB:

| bucket | GC | ES | NQ |
|---|---:|---:|---:|
| 19:40 | 427 | 606 | 981 |
| 20:00 | 779 | 1236 | 2101 |
| 20:20 | 900 | 1429 | 2308 |
| 20:40 | 1009 | 1566 | 2508 |
| 21:00 | 1074 | 1667 | 2621 |
| 21:20 | 1074 | 1688 | 2621 |
| 21:40 | 1074 | 1666 | 2621 |
| 22:00 | 1074 | 1690 | 2621 |

🔑 **It plateaus, and that is the finding.** Every product rises steeply for about eighty minutes and
then goes flat to the megabyte: GC pinned at 1074 for a full hour, NQ at 2621. **This refutes the
leak reading**, which matters more than it sounds, because a leak would make row B a band-aid that
buys hours. It is not one. This is a working set being hydrated once at boot and then held.

The 2.4x spread between GC and NQ is the tape, not a defect. All three run the same image.

### The ceiling, and how close the peak gets to it

Per-product rows are not written on a shared timestamp, so summing with `group by time` catches
whichever product happened to flush at that instant and undercounts by roughly a third. Bucketed to
the minute and restricted to minutes carrying all three products, the combined product total is:

| day | peak MB | mean MB |
|---|---:|---:|
| 08-08 | 5003 | 4987 |
| 08-09 | 6052 | 1163 |
| 08-10 | 6494 | 4920 |
| 08-11 | **6563** | 4678 |
| 08-12 | 5761 | 2935 |
| 08-13 | 6442 | 3921 |
| 08-14 | 6388 | 4689 |

Against that, the rest of the stack measured at 22:05Z: `timescaledb` 1014 MiB, `rithmic-bridge` 96,
`watchdog` 96, `nats` 16, `caddy` 12, so about **1234 MiB that is never not there**.

```
peak products 6563 + fixed stack 1234  =  7797 MB
VM total (free -m inside docker-desktop) =  7942 MB
                                            ------
                                    headroom  145 MB, or 98.2% utilised
```

### What that makes row B

Not a comfort measure. **The stack's own peak demand sits inside 2% of the VM ceiling, and there have
been four wedges in two days** (#31 to #34, `docs/autoheal-detection-latency-2026-08-14.md`), one of
them live inside RTH. A workload that peaks at 98% of its ceiling does not need a spike to wedge; it
needs an ordinary busy minute.

⚠️ **Row I inherits its severity from this.** The recorder loses whatever it is holding on an unclean
stop, and section 20e measured that the recorder persists only 52.5% of market time inside RTH, so
the lag grows monotonically through the cash session and the loss window grows with it. That defect
costs nothing if the stack stops cleanly once a month and costs tape four times in two days at the
current wedge rate. **B is the frequency, I is the cost per event.** Fixing B is what makes I
academic; fixing I alone leaves the wedges.

📌 **Recommendation.** Raise `memory=` in `%USERPROFILE%\.wslconfig` from the 8 GB default to 11 GB on
this 16 GB host, then `wsl --shutdown` and restart the stack. That puts the fixed stack plus a full
peak at about 71% and leaves roughly 3.2 GB of true headroom, while still leaving 5 GB for Windows.
Host system setting, so operator only. **Take the outage deliberately**, outside RTH, because
`wsl --shutdown` stops everything and section 20e says an unclean stop is exactly when the tape dies.
