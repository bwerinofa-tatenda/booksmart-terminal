# Options page, package A fix plan (2026-09-18)

```
STATUS: complete
LAST UPDATED: Risks / escalation is on disk, and it is the last section. The file now holds, in
  order: CONTRACT (unfrozen), Working notes, Premises (six sub-tables plus two added while writing
  Steps and Risks), Decisions (D-A1.1 to D-A5.3 plus D-A1.5 and D-A4.5), Steps S1 to S13, and
  Risks / escalation. Nothing is outstanding.
TOOLS: Bash and PowerShell both answered the D484 three-part probe at 2026-09-18 (side-effect
  file `probe-opusplan-k7m2q.txt` content read back; `git rev-parse HEAD` -> a5cfeb814c2c...;
  `wc -l AGENTS.md` -> 1054 in Bash, 1055 lines via PowerShell Get-Content). Container execs go
  through PowerShell per AGENTS.md. Re-probed PowerShell while writing Steps: `(Get-Content
  <plan>).Count` -> 657 and `git rev-parse --short HEAD` -> a5cfeb81, both non-empty.
DECIDED:
  - A1 anchor rule: strictly-after, calendar-derived, implemented as
    `GCOptionSymbology.settlement_contract`, with `_underlying_for_root` collapsed to one
    delegating body. Serial-month hypothesis CONFIRMED by open interest.
  - A1 second half: report loudly, do NOT add a retry. Three reasons recorded below.
  - A2: pass the already-computed composite into `_compute_buckets` as `all_hedging` and reuse a
    `dict()` copy of it for the `all` bucket. Reader census done; no signal path is affected.
  - A3: one-line map change to `"OTM"` in `_UOA_SIGNAL_TYPE_MAP`, which serves both the live and
    the history wire path. No frontend code change: the label is the wire value, measured.
  - A4: extract an exported pure `zeroGammaY()` from `LadderBars.tsx` and place the marker by
    interpolating the ORDINAL row axis, clamped. Measured 27 px / 26.6 points of error live.
  - A5: pin `timeZone: 'Africa/Harare'` in `fmtTs`. Nine consumers inherit the drift today.
  - The CONTRACT block ships UNFROZEN. The orchestrating session dates it after review.
OPEN: nothing about the design; no blocker. Three items belong to the DISPATCHING session, not to
  the implementer, and all three are in Risks:
  1. Decide where S9 to S13 run. A fresh worktree has no `frontend/node_modules`, and `npm install`
     is minutes against a 30 s per-command ceiling, so those five steps stall with nothing to show.
     Run them in the main checkout, or install into the worktree first.
  2. Warm the vitest cache with one run from `frontend/` before dispatch. Cold measured 39 s, warm
     2.5 s.
  3. Freeze the CONTRACT block by dating its `**FROZEN:**` line after review, before the first
     implementation commit.
```

## CONTRACT

**FROZEN:** YYYY-MM-DD

### Deliverables

1. **A1 (item 6) — GC option roots anchor to the calendar, and a missing monthly root is
   reported.** `_underlying_for_root` returns the first contract in the product calendar's
   `contract_months` cycle whose last trade date is strictly after the option expiry, computed
   from the calendar alone and never from `_expiry_by_root`. A chain subscribe whose requested
   monthly roots are absent from the discovered expiry map logs a WARNING naming them and makes
   `current_options_status` report degraded.
2. **A2 (item 4b) — the `all` bucket's hedging carries the composite's `oi_shift`.** The hedging
   dict the `all` bucket publishes on `OPTIONS_LADDER`, persists in `bucket_metrics` and shows the
   specialists carries the same `oi_shift_score` as the composite persisted to
   `public.hedging_pressure`. The four other buckets are unchanged.
3. **A3 (item 1a) — `SHORT_DATED_OTM` gets its own wire value.** `_UOA_SIGNAL_TYPE_MAP` maps it to
   `"OTM"` instead of colliding with `VOLUME_SPIKE`'s `"SPIKE"`, on both the live and the history
   UOA paths.
4. **A4 (item 5) — the zero-gamma marker sits on the ladder's ordinal row axis.** Its y is
   interpolated between the two rows bracketing the zero-gamma price and clamped to the end rows
   when the price sits outside them.
5. **A5 (item 8b) — `fmtTs` pins `Africa/Harare`**, like every other time surface in the app.

### Checks that decide done

- Every deliverable has its failing test committed **alone and first**, so the red state is in git
  history, and the test asserts at the seam the user observes: the published `rithmic.command`
  payload (A1), the serialized `OPTIONS_LADDER` payload and the persisted `bucket_metrics` (A2),
  the serialized UOA payload (A3), the computed marker y (A4), the rendered time text (A5).
- `PYTHONPATH=src python -m pytest tests/options/test_rithmic_feed.py tests/options/test_gex_buckets.py tests/e2e/test_uoa_contract.py -q` passes.
- `node node_modules/vitest/vitest.mjs run src/products/format.test.ts src/components/micro/micro.test.tsx` passes, run from `frontend/`.
- `npx tsc -b` passes, run from `frontend/`.
- `python -m ruff check --no-cache src tests` passes.
- Each mutation named in Steps, applied to the finished fix, makes the named test fail, and is
  reverted.
- The six pre-existing assertions in `tests/options/test_rithmic_feed.py:560-620` are unchanged in
  the diff. That is the resilience evidence for A1 and it is a check, not a hope.

### Anti-goals

- No package B item: P/C sentinel, 0DTE stale OI, 1DTE, UOA ratio and severity, unreachable
  signal types, pipeline interval.
- No change to `BaseFeed` or `BaseOptionsFeed`, and no change to `EquityIndexOptionSymbology`.
- No Rithmic protobuf shape change and no Python Rithmic path.
- No edit under `config/`, `skills/`, `deploy/`, or any `.env*` file.
- No restart, build, deploy, or `npm run build`.
- No retry of a timed-out discovery root, and no new scheduled re-discovery job.
- No `oi_shift` term for the `0dte`, `1dte`, `weekly` or `monthly` buckets.
- No frontend source change for A3 and no update to the mock fixtures' signal-type vocabulary.
- No `hourCycle` option added to `fmtTs`, and no change to the other eleven pinned time sites.
- No edit to an existing `assert` or `expect` line, except the single shape-only `fmtTs`
  assertion that Step A5.2 replaces because the value it called TZ-dependent stops being so.
- No rename of an existing test and no rewording of an existing docstring, except the one rename
  and three docstrings named in Step A1.2b.
- The six assertions in `tests/options/test_rithmic_feed.py:560-620` do not move.

## Working notes

Established (each with its citation) and ruled out, as the investigation proceeds.

- Scope is the five package-A deliverables A1..A5 in `tasks/options-bugs-2026-09-18.md:121-141`.
  Anti-goals at `:155-157`.
- Diagnosis read: item 6 at `tasks/options-bugs-2026-09-18-diagnosis.md:55-181`, item 4/4b at
  `:372-486`, item 5 at `:585-663`, item 1 at `:666-804`, item 8 at `:807-861`.

### A1 findings so far

- `_underlying_for_root` is `src/booksmart/options/feeds/nats_options_feed.py:260-291`. GC takes
  the bottom branch because `GCOptionSymbology` (`src/booksmart/products/base.py:199-305`) defines
  no `settlement_contract`; only `EquityIndexOptionSymbology` does (`base.py:443`).
- The bridge swallows a per-root discovery timeout and publishes a payload with that root simply
  absent: `services/rithmic-bridge/src/Nats/CommandListener.cs:379-400` catches `TimeoutException`
  per `optionContract`, logs `rithmic.discovery_timeout`, and falls through to publish `merged`.
  The payload (`:440-456`) carries no list of requested or failed roots. So the Python side cannot
  currently tell a complete payload from a partial one.
- The bridge's own `underlying` field on each discovered instrument is **not** authoritative:
  `services/rithmic-bridge/src/Rithmic/SubscriptionManager.cs:735-740` says it is the
  `"GC" + root[2:]` slice, "correct for 4-char monthly OG roots only and meaningless for 5-char
  weekly roots", and "informational". RULED OUT as a source of truth for the anchor.
- Python's own discovery timeout is 150 s (`nats_options_feed.py:71`) and did not fire; the bridge
  answered inside it with a partial payload, so `_chain_needs_retry`
  (`nats_options_feed.py:1381-1390`) reads first-hand + non-empty and the retry loop stands down.
  RULED OUT: "the existing retry loop would have caught this".
- The payload-free primitive already exists: `GCContractCalendar.calculate_option_expiry`
  (`src/booksmart/core/contract_calendar.py:547-587`) returns the OG termination date for any
  month code including serials, and `GCOptionSymbology.candidate_monthly_contracts`
  (`products/base.py:273-305`) already walks calendar months with it to seed discovery.
- Today's persisted chain `D:\booksmart-data\options_chains\GCZ6_COMEX.json`, saved
  2026-09-18T06:39:10Z, holds 1,084 instruments over 12 roots and **no `OGV6`**; the only 4-char
  root is `OGX6` (expiration 20261027).

### A1: the serial-month hypothesis is CONFIRMED (this was the open measurement)

The Adjudication's unmeasured hypothesis was that `"GC" + root[2:]` is wrong for serial months.
It is, and the instrument that settles it is **open interest, not trades**: OI is published per
strike on the same `_CHAIN_UPDATE_BITS` as trades whether or not the strike trades, so it removes
the "far-dated chains are illiquid" confound that makes a trade count unreadable.

- `booksmart_data.oi_daily`, `underlying='GC'`, every expiry from 2026-09-15 forward:
  09-15 (357 rows), 09-16 (233), 09-17 (237), 09-18 (184), 09-21 (192), 09-22 (146), 09-23 (130),
  09-24 (3,693). **Nothing at all for 09-25, 09-28, 09-29, 09-30, 10-01, 10-02 or 10-27.**
  2026-09-24 is exactly `OGV6`'s termination, which is where the anchor flips `GCV6` -> `GCX6`.
  All of those later expiries were discovered and subscribed: the evidence log's own
  `subscribe_options_underlying` lines carry `expiration_date` 20260925, 20260928, 20260929,
  20260930, 20261001, 20261002 and 20261027, all `underlying=GCX6`
  (`tasks/options-bugs-2026-09-18-evidence-0639z.log` lines 69-99).
- Monthly roots over all history: OI exists for `OGQ6` (1,242 rows) and `OGV6` (3,693) only, both
  **cycle** months. `OGU6` (Sept, serial) was the near monthly chain from 2026-08-24 and has zero
  OI rows and zero trades ever; `OGX6` (Nov, serial) is in the payload today with 160 strikes and
  has zero of both.
- A DTE cut is ruled out as the explanation: `OGV6` first OI observation is 2026-07-17, 69 days
  before its expiry, and the weeklies' OI starts about 10-14 days out, matching
  `weekly_max_days_to_expiry: 14`. Expiry 09-28 entered that window on 09-14 and still has zero.
- The repo already treats a non-cycle month as not a contract:
  `ContractCalendar.contract_for_symbol` (`core/contract_calendar.py:380-382`) raises
  `ValueError("names a month GC does not deliver")` for any month outside
  `GCContractCalendar.GC_CONTRACT_MONTHS = (2, 4, 6, 8, 10, 12)` (`:498`). `"GC" + root[2:]`
  fabricates `GCX6` / `GCU6`, which the product's own calendar refuses.
- ES and NQ are the working control and they show the shape of the right rule: today's evidence
  log sends `underlying=ESZ6` / `NQZ6` for **every** expiration from 20260918 to 20261002, that is
  always a cycle contract, via `EquityIndexOptionSymbology.settlement_contract`
  (`products/base.py:443-463`), and both products are healthy today.
- RULED OUT: "a strictly-after rule is speculation". `G5WN6` expires 2026-07-29, exactly `GCQ6`'s
  last trade date, and it was healthy (360 OI rows, 32,263 trades). Pre-2026-08-24 the candidate
  walk could only emit cycle-month OG codes, so its anchor was `OGV6` -> `GCV6`, not `GCQ6`. A
  strictly-after rule reproduces that; an on-or-after rule would have sent `GCQ6` and is refuted.

### A1: the "~22:00Z re-discovery self-heals it" premise is REFUTED

The brief flagged this as carrying no command (`tasks/options-bugs-2026-09-18.md:128-129`); the
diagnosis asserts it three times (`-diagnosis.md:158`, `:163`, `:881`). It is false.

- `grep -n "add_cron_job\|add_interval_job" src/booksmart/main.py` returns 25 registrations and
  **not one re-runs options discovery**. The jobs near that hour are `reset_svi_session` and
  `reset_delta_session` (21:00/22:00), `record_uoa_daily_volumes` (:05), `record_options_eod_oi`
  (:12, `main.py:4540-4541`) and `run_roll_gate` (:15, `main.py:179-180`).
- `record_options_eod_oi` is the closest candidate by name and does not discover: grepping its
  body for `subscribe_chain|_do_subscribe|discover` exits 1 (no match). It writes EOD open
  interest.
- `run_roll_gate` is a volume-crossover gate, not a clock-driven rediscovery
  (`main.py:169-180`), and its options hook returns early when the contract does not change:
  `_on_options_contract_roll` is `if old == new: return` (`main.py:2880-2888`). GC is already on
  `GCZ6`, so the gate is a no-op for weeks.
- The real re-discovery triggers, all of them: process start (`main.py:6055`), bridge restart
  (`main.py:2867-2870`), contract roll (`main.py:2890`), spot drift past half the strike band
  (`_spot_recalibration_loop`, `nats_options_feed.py:1327-1366`, 60 s tick, threshold
  `strike_band_dollars * 0.5` = $100 today), and `_discovery_retry_loop`, which stands down here.
- Consequence for the plan: without the fix the bad anchor persists until a restart or a $100
  move. The fix must not lean on a self-heal, and A1's second half is what makes the state
  visible.

### A1 design, locked

**The rule.** The settlement contract is the first contract in the product calendar's own
`contract_months` cycle whose last trade date is **strictly after** the option's expiry date.
Calendar-derived, so it never reads the discovery payload and never depends on which monthlies
came back. Reproduces every healthy case measured (OGV6 -> GCV6, OGQ6 -> GCQ6, weeklies
09-18..09-23 -> GCV6, G5WN6 -> GCV6) and corrects the broken ones (OGX6 -> GCZ6, and every weekly
after 2026-09-24 -> GCZ6).

**Where it goes.** `GCOptionSymbology.settlement_contract(root, expiry, calendar)` in
`src/booksmart/products/base.py`, the same hook `EquityIndexOptionSymbology` already implements
(`base.py:443-463`). `_underlying_for_root` then collapses to a single delegating body, so there
is ONE implementation of the rule rather than a hook plus a fallback that disagree.

- Safe by construction: production always has a symbology.
  `src/booksmart/products/gc.py:81` passes `symbology=GCOptionSymbology()`, and
  `src/booksmart/options/feeds/factory.py:125` is
  `symbology=getattr(options_spec, "symbology", None) or GCOptionSymbology()`. The `None` case is
  bare test construction only, and the collapsed body defaults to `GCOptionSymbology()` for it.
- No new import cycle: `nats_options_feed.py:19` already does
  `from ...products.gc import GC`, so `products.base` is loaded transitively today.
- RULED OUT: putting the rule in `nats_options_feed`. That leaves GC's rule in the feed and ES/NQ's
  in the symbology, which is the split that produced this bug.

**Second half: report loudly, do not retry.** The brief allows either
(`tasks/options-bugs-2026-09-18.md:124`). Three reasons, each a not-doing-work claim that gets its
own Premises row:

1. Once the anchor is calendar-derived, a monthly root missing from the payload costs only that
   monthly chain. Every weekly keeps its correct anchor, so the blast radius is no longer the
   whole tape and the case for an automatic retry weakens accordingly.
2. A retry keyed on a missing monthly is unbounded by construction. `_discovery_retry_loop` runs
   `while self._connected` and exits only when `_chain_needs_retry()` is False
   (`nats_options_feed.py:1381-1390`), so a candidate month that is simply not listed would re-run
   a 70-110 s bridge search every 300 s for the whole session.
3. The existing retry already covers the two failure shapes it was built for, empty payload and
   cached payload; today's is neither, which is why it stood down.

**"Loudly" means two sites**, both cheap and both already-existing patterns:
- A WARNING in `_do_subscribe_chain` naming the requested monthly roots absent from the payload.
  Computed as `_candidate_option_contracts()` minus `_expiry_by_root`; the map is seeded on both
  the first-hand and the cached path inside `_discover_listed_options`
  (`nats_options_feed.py:1294` and `:1300`), so it is populated by the time the caller sees
  `discovered`.
- A degraded reason in `current_options_status` (`nats_options_feed.py:507-548`), appended as the
  last branch before `return True, ""`, so it is the weakest degradation and cannot mask a worse
  one. That ladder reaches monitoring and the WebSocket through `_publish_status` ->
  `_status_callback`, wired at `main.py:2874`.

### A2 findings: the divergence is real, and it is measured in production

The mechanism is two lines apart. `_run_pipeline_blocking` computes the composite WITH `oi_shift`
(`src/booksmart/options/engine.py:1293`), then `_compute_buckets` recomputes the `all` bucket's
hedging from the **identical** snapshot object WITHOUT it (`:1109-1120`); `_compute_buckets`'s own
docstring says so at `:1086-1087`. The `all` snapshot is passed in and reused (`:1303` ->
`:1109-1110`), so the only difference between the two dicts is the 0.15-weighted OI-shift term
(`:940-950`).

Measured on production, 2026-09-18, over the last 2 days:

- `public.hedging_pressure` carries a nonzero `oi_shift_score` in 96 of 96 ES rows, 35 of 90 GC
  rows and 10 of 10 NQ rows.
- `booksmart_data.options_snapshots.bucket_metrics->'all'->'hedging'->>'oi_shift_score'` is
  nonzero in **0 of 96, 0 of 90 and 0 of 10**. Same window, same row counts.
- Joined on `s.fetched_at = h.timestamp` for GC, all 90 rows pair: the largest
  `|composite.score - all.score|` is **0.0471**, and the **`direction` word disagrees on 2 of the
  90**. So this is not only a component being zero; the label the ladder renders contradicts the
  label the signal path reads, twice in 90 cycles.

**Reader census, which the brief asked for first. Nothing in the signal, specialist or Telegram
path reads the `all` bucket.** The four readers of `hedging["buckets"]`:

| reader | `file:line` | reads | affected |
|---|---|---|---|
| LLM prompt bucket block | `ai/prompt_builder.py:1851-1870` | every bucket, `score` + `direction` | YES |
| OPTIONS_LADDER | `websocket/serializers.py:969-987` | every bucket via `_ladder_bucket_hedging` | YES |
| 0DTE context view | `ai/context_engine.py:490-498` | `buckets["0dte"]` only | no |
| persisted `bucket_metrics` | `options/engine.py:353` | whole dict as JSON | value only |

The signal path reads the TOP-LEVEL composite, which is already correct:
`ai/mech_dimensions.py:760`, `ai/specialists/adapters.py:191` and `:581` all take
`ctx["hedging_pressure"]`, set from `get_latest_hedging_pressure()` at `context_engine.py:230`.
So A2 cannot move a signal; it corrects what the model is told and what the ladder renders.

The prompt case is the sharper one: `prompt_builder.py` emits the composite as
`<hedging_pressure>` and then the buckets as `<hedging_pressure_buckets>`, whose own note calls
`all` "the master view". Today those two blocks give the model two different scores for the same
view.

**Decision: ship the real composite (pass it in), not a second `oi_shift` computation.** Both
candidates in the brief produce an equal number, so the tie is broken on structure and cost:

- Passing the composite makes the two the same value by construction, so they cannot drift again.
  Recomputing leaves two call sites that must be kept equal by convention, which is what failed.
- It deletes a whole `_compute_hedging_pressure` call per cycle, exactly as `all_snapshot` already
  deletes a `_calculate_from_chain` call. Same pattern, one parameter over.
- RULED OUT: giving `0dte` / `1dte` / `weekly` / `monthly` the term too. `get_oi_shift_inputs`
  filters on `spot +/- band` and **not on expiration** (`options/repository.py:209-239`), so the
  OI-shift statistic is a whole-chain quantity. It is correct for `all` and would be a
  misattribution on any expiry subset. This keeps A2 inside the brief's wording as well.

**The shallow copy is load-bearing, not tidiness.** The caller assigns
`hedging["buckets"] = buckets` at `engine.py:1306`, immediately after `_compute_buckets` returns.
Sharing the object would make `buckets["all"]["hedging"] is hedging` and the structure
self-referential. The WS seam happens to survive that (`"buckets"` is in
`_HEDGING_NON_COMPONENT_KEYS`, `websocket/serializers.py:905-917`), but
`_build_snapshot_data` persists the whole `buckets` dict as JSON (`engine.py:353`) and a cycle
raises there. So the fix copies with `dict(...)`, and a test pins it.

### A3 findings: the collision hides 39% of what the SPIKE chip shows

`_UOA_SIGNAL_TYPE_MAP` (`src/booksmart/websocket/serializers.py:601-606`) sends both
`VOLUME_SPIKE` and `SHORT_DATED_OTM` to the single wire value `SPIKE`. One map serves **both**
wire paths: the live serializer (`serializers.py:626-628`) and the history normalizer, which
imports it (`websocket/history_api.py:67` and `:554`). So one line fixes both.

Measured on production, `public.uoa_events`, last 30 days:

| backend signal_type | rows | wire value today |
|---|---|---|
| VOLUME_SPIKE | 31,501 | SPIKE |
| SHORT_DATED_OTM | 20,159 | SPIKE |
| BLOCK_TRADE | 2,685 | BLOCK |
| SKEW_SHIFT | 0 | (UNUSUAL_RATIO, never emitted) |

`SHORT_DATED_OTM` is 37.1% of all UOA output and **39.0% of everything the `SPIKE` chip
currently renders**. It is the second-largest detector by volume, not a corner case.

**The frontend needs no code change, and that is a measured claim rather than an assumption.**
`signal_type` is typed `string` (`frontend/src/types/events.ts:300`), parsed verbatim
(`features/options/optionsLogic.ts:115`), rendered verbatim (`features/options/UoaFeed.tsx:54`,
`<span className="uoa-sig">{row.signalType}</span>`), and styled by one class with no per-value
branch (`features/options/options.css:68`). There is no label map and no union to widen, so the
wire value IS the label. `ACCUMULATION`, which the serializer comment names as a frontend value,
appears **nowhere** in `frontend/src`.

**The change that actually gates this is a test, and it is already there.**
`tests/e2e/test_uoa_contract.py:233-248` pins `valid_frontend = {"BLOCK", "SPIKE",
"UNUSUAL_RATIO", "ACCUMULATION"}` and asserts every map value is in it, so the fix cannot land
until that set is updated. The file declares `pytestmark = pytest.mark.small` at `:23`, so it runs
in the default `-m "not large"` selection despite living under `tests/e2e/` and the implementer
can verify it file-scoped.

- Decision: write the set as `{"BLOCK", "SPIKE", "UNUSUAL_RATIO", "OTM"}`, dropping
  `ACCUMULATION`. That line has to change either way, and keeping a token no producer emits and no
  consumer names would leave a false claim on a line being edited. Recorded here so the removal is
  deliberate rather than silent.
- RULED OUT, with a row in Premises: updating the mock vocabulary
  (`frontend/src/services/mock/fixtures/events.ts:479`, `services/mock/history.ts:549`,
  `fixtures/degraded.ts:71`, and five assertions in
  `features/options/optionsHistory.test.tsx`). Those name the MOCK's generated vocabulary, not the
  wire contract; the wire contract's guard is the e2e test above, which does change. Touching them
  is four files and five assertions for a dev-only chip, outside the brief's A3 wording. It goes
  to `docs/work-inventory.md` with a trigger instead.

### A1 correction to a note above, and the rule simulated against every measured case

CORRECTION. The note under "the serial-month hypothesis is CONFIRMED" says the fix sends "every
weekly after 2026-09-24 -> GCZ6". That is WRONG for 2026-09-25, which goes to **GCV6**, because
`GCV6`'s last trade date is 2026-09-28 and the rule is strictly-after. The OG option termination
(09-24) and the GC futures LTD (09-28) are four days apart and I collapsed them. The corrected
table is below; the confirmation of the hypothesis itself is unaffected.

The rule needs no new primitive and no new import: `src/booksmart/products/base.py:17` already
imports `NUM_TO_MONTH_CODE` and `ContractCalendar`, and `core/contract_calendar.py` imports
nothing from `products/`, so there is no cycle. ⚠️ **`get_front_month` is the WRONG seed and must
not be used to walk from:** it liquidity-rolls at first notice, so `get_front_month(2026-07-02)` is
`GCV6` while the correct anchor for a 2026-07-02 option is `GCQ6` (LTD 2026-07-29). Walk the
delivery cycle with `get_contract(NUM_TO_MONTH_CODE[m], year)` instead.

Simulated with `GCContractCalendar` on 2026-09-18 (`PYTHONPATH=src python -c ...`):

| case | expiry | today | rule | verdict |
|---|---|---|---|---|
| `OGQ6` (existing test, both arms) | 06-04, 07-28 | GCQ6 | GCQ6 | unchanged |
| `G1RM6` (existing test) | 2026-06-04 | GCQ6 | GCQ6 | unchanged |
| `G1RN6` (existing test) | 2026-07-02 | GCQ6 | GCQ6 | unchanged |
| `G1MQ6` (existing test) | 2026-08-07 | GCV6 | GCV6 | unchanged |
| `G1RM6`, no monthlies (existing test) | 2026-06-04 | GCQ6 | GCQ6 | unchanged |
| `G5WN6` live, healthy | 2026-07-29 | GCV6 | GCV6 | unchanged |
| weeklies live, healthy | 09-18..09-23 | GCV6 | GCV6 | unchanged |
| `OGV6` live, healthy | 2026-09-24 | GCV6 | GCV6 | unchanged |
| weekly, zero OI | 2026-09-25 | GCX6 | **GCV6** | FIXED |
| weeklies, zero OI | 09-28..10-02 | GCX6 | **GCZ6** | FIXED |
| `OGX6`, zero OI | 2026-10-27 | GCX6 | **GCZ6** | FIXED |

🔑 **All six existing assertions in `tests/options/test_rithmic_feed.py:560-620` still pass**, so
the behaviour change is confined to serial-month roots and to weeklies past a futures LTD, which
no existing test covers. That is the resilience axis satisfied: the rule is a restructuring for
every case the suite already pins.

GC cycle LTDs used, from the repo's own calendar: GCM6 2026-05-27, GCQ6 2026-07-29, GCV6
2026-09-28, GCZ6 2026-11-25, GCG7 2027-01-27.

### A4 findings: the marker is 27 px out on the live ladder

Rows are drawn on an **ordinal** axis, one slot per row regardless of strike spacing:
`const y = i * rowH + rowH / 2` (`frontend/src/components/micro/LadderBars.tsx:65`, with
`rowH = H / sorted.length` at `:53`). The zero-gamma marker is placed on a **linear price** axis:
`const yz = ((hi - ann.zeroGamma) / span) * (H - rowH) + rowH / 2` (`:94`). The two agree only
when the strikes are evenly spaced, and the GEX ladder is a top-N-by-GEX subset, so they never are.

Measured on the latest GC snapshot in `booksmart_data.options_snapshots`, 2026-09-18. Strikes
descending 4500, 4450, 4425, 4405, 4400, 4390, 4375, 4300, 4280, 4250; `zero_gamma`
4363.41025881302; `height={220}` from `features/options/modules/GexLadderModule.tsx:64`, so
`rowH = 22`:

- current formula: **119.18 px**
- ordinal formula: **146.40 px** (between row 6, strike 4375, and row 7, strike 4300, at fraction
  0.1545)
- row centres: 11, 33, 55, 77, 99, **121**, 143, 165, 187, 209

So the line is drawn within 1.8 px of row 5's centre, whose strike is **4390**, while zero gamma is
**4363.4**. The trader reads the flip level 26.6 points too high, and the error is 12.4% of the
module's height.

**Design: extract the y as an exported pure function and test that, because the brief names "the
computed marker y" as the seam.** A canvas assertion can only say "something was drawn"; the
existing `micro.test.tsx:87-99` does exactly that and cannot see this defect. The function is
total (handles n = 0 and duplicate strikes) and clamps to the end rows, so its result is always in
`[rowH/2, H - rowH/2]`. That makes the old `if (yz >= 0 && yz <= H)` guard at `:95` provably dead,
and it is removed with the path it guarded rather than left behind.

### A5 findings: `fmtTs` is the one formatter that never got the pin

`fmtTs` is `new Date(...).toLocaleTimeString('en-GB', { hour12: false })` with no `timeZone`
(`frontend/src/products/format.ts:61-64`), so it renders in the **viewer's** zone. Every other
time surface in the app pins `Africa/Harare`: `features/chart/engine/axes.ts:188` (`AXIS_TZ`),
`features/intel/SignalBoard.tsx:69` and `:90`, `features/intel/format.ts:3`, `shell/Clocks.tsx:26`
and `:33`.

The codebase already knows: `features/intel/SignalBoard.tsx:88` carries the comment "bare `fmtTs`
follows the host TZ", and defines a local CAT formatter to work around it. `fmtTs` has nine
consumers (`features/flow/detail/DeltaDetail.tsx:86`, `SviDetail.tsx:60` and `:71`,
`features/intel/GatedAttempts.tsx:38`, `PlacementSection.tsx:134`,
`intel/specialists/CycleTimeline.tsx:227-228`, `features/options/detail/HedgingDetail.tsx:52`,
`features/options/UoaFeed.tsx:47`, `features/orderflow/TapeList.tsx:80`), all of which inherit the
drift.

- The existing test is the weak kind this replaces: `products/format.test.ts:79-82` asserts only
  the shape, `/^\d{2}:\d{2}:\d{2}$/`, with the comment "exact value is TZ-dependent". After the
  pin the value is no longer TZ-dependent and can be asserted.
- `process.env.TZ` reassignment works here: `features/intel/SignalBoard.test.tsx:215-235` uses it
  and passes today.
- Pinning makes `features/chart/markerCardContent.test.ts` MORE consistent, not less: its header
  at `:22-39` already formats expected stamps through `Africa/Harare` and says a host-following
  card "agrees with the axis here and disagrees for every other viewer".
- Test constant: `1_789_000_000` (the repo's own idiom in `SignalBoard.test.tsx:159`) renders
  `02:26:40` in `Africa/Harare` and `20:26:40` in `America/New_York`, measured on node v25.4.0.
  Chosen away from midnight so no ICU `24:00:00` variation can reach the assertion.
- RULED OUT: adding `hourCycle: 'h23'`. Measured on node v25.4.0, `en-GB` with `hour12: false`
  already renders midnight as `00:00:00`, and none of the six existing pinned sites sets it, so
  adding it here would make this one site differ for no behaviour gain.

### Verification commands, timed, because the implementer's limit is 30 s

Measured 2026-09-18 on this host:

| command | wall | note |
|---|---|---|
| `PYTHONPATH=src python -m pytest tests/options/test_gex_buckets.py tests/e2e/test_uoa_contract.py -q` | 13 s | 21 passed |
| `npx vitest run src/products/format.test.ts` (COLD) | **39 s** | over the limit; 18.5 s of it is jsdom env setup |
| `npx vitest run src/products/format.test.ts` (warm) | 3 s | |
| `node node_modules/vitest/vitest.mjs run src/products/format.test.ts` (warm) | 2 s | |
| `node node_modules/vitest/vitest.mjs run src/components/micro/micro.test.tsx` (warm) | 3 s | |

🔑 **The cold vitest run exceeds the 30 s limit, so the dispatching session must run one vitest
command to warm the cache BEFORE dispatching.** With the cache warm every form fits easily. This
is the only measured collision with the implementer's ceiling.

### Corrections to the notes above, re-measured while building the Premises table

1. The A5 note says "nine consumers". It then lists **ten** call sites across **eight** components.
   Ten is right: `HedgingDetail.tsx:52`, `TapeList.tsx:80`, `SviDetail.tsx:60` and `:71`,
   `DeltaDetail.tsx:86`, `UoaFeed.tsx:47`, `GatedAttempts.tsx:38`, `PlacementSection.tsx:134`,
   `CycleTimeline.tsx:227` and `:228`.
2. The A1 note's row counts for `booksmart_data.oi_daily` came from a window that is not the one
   re-run today, so the numbers differ while the finding does not. Re-measured over six days and
   scoped to GC, the SET of expiries carrying open interest is identical to what the note claims:
   2026-09-15, 09-16, 09-17, 09-18, 09-21, 09-22, 09-23, 09-24 and **nothing after 09-24**. The
   row counts on that window are 96, 68, 100, 73, 118, 85, 83 and 456.
   ⚠️ **And a trap worth recording, because I walked into it: `oi_daily.underlying` holds the
   PRODUCT (`GC`, `ES`, `NQ`), not the futures contract.** An unscoped query over that table pools
   all three products and returns 30 healthy-looking expiries, which reads as a refutation of the
   finding. Scope on `underlying='GC'`.

## Premises

Every load-bearing claim, one claim per row. Evidence is the command with its output or the
`file:line` read during this run, never a citation to another document.

### A1, item 6: the anchor

| claim | label | evidence | when |
|---|---|---|---|
| GC open interest exists for option expiries 2026-09-15 to 2026-09-24 and for no expiry after 09-24 | measured | `psql -c "select expiration::date, count(*), sum(open_interest) from booksmart_data.oi_daily where underlying='GC' and observation_date >= current_date - 6 group by 1 order by 1;"` → 8 rows, 09-15 to 09-24, counts 96/68/100/73/118/85/83/456 | 2026-09-18 |
| That absence is not a table-wide gap: ES carries 28-29 distinct expiries and NQ 27 on the same observation dates | measured | `psql -c "select observation_date, underlying, count(*), count(distinct expiration::date) from booksmart_data.oi_daily where observation_date >= current_date - 6 group by 1,2 order by 1,2;"` → ES 28/29/29/28, NQ 27/27/27/27, GC 7/6/5 | 2026-09-18 |
| GC option trades over seven days come only from September (`U6`) weekly roots and `OGV6`; no `V6`-lettered weekly root and no `OGX6` appears | measured | `psql -c "select substring(symbol from '^[A-Z0-9]+') as root, count(*), max(ts) from public.options_trades where underlying='GC' and ts >= now() - interval '7 days' group by 1 order by 1;"` → G2MU6, G3MU6, G3RU6, G3TU6, G3WU6, G4TU6, G4WU6, OG2U6, OG3U6, OGV6 | 2026-09-18 |
| Today `_underlying_for_root` answers `GCX6` for a weekly expiring 2026-10-01 when `_expiry_by_root` holds OGV6 (09-24) and OGX6 (10-27) | measured | scratchpad `a1_red_probe.py` on a bare `NatsOptionsFeed()` → `G1WV6 2026-10-01 seeded=True -> GCX6` | 2026-09-18 |
| Today `_underlying_for_root` answers `GCX6` for root `OGX6` and `GCU6` for root `OGU6` | measured | same probe → `OGX6 2026-10-27 -> GCX6`, `OGU6 2026-08-25 -> GCU6` | 2026-09-18 |
| Today `_underlying_for_root` answers `GCV6` for a weekly expiring 2026-09-18 and for `OGV6` at 2026-09-24, so the healthy half is healthy | measured | same probe → both `GCV6` | 2026-09-18 |
| `GCU6` and `GCX6` name no contract: GC delivery months are Feb/Apr/Jun/Aug/Oct/Dec | mechanism | `src/booksmart/core/contract_calendar.py:498`, `GC_CONTRACT_MONTHS = (2, 4, 6, 8, 10, 12)` | 2026-09-18 |
| The prescribed strictly-after cycle rule returns the right contract on all 16 measured cases, including all six assertions already in `tests/options/test_rithmic_feed.py:560-620` | measured | scratchpad `rule_sim2.py` → `ALL MATCH: True` over the 16-case table above | 2026-09-18 |
| `get_front_month` is not usable as the seed: it rolls at first notice, a month before last trade date | measured | `rule_sim2.py` → `GCV6 LTD 2026-09-28 FND 2026-08-31`; `get_front_month(2026-07-02) -> GCV6` while GCQ6's LTD is 2026-07-29 | 2026-09-18 |
| A bare `NatsOptionsFeed()` has `_symbology is None`, so a fix placed only on `GCOptionSymbology` would not reach the test feed | measured | `a1_red_probe.py` prints `symbology is None`; the default is `symbology=None` at `src/booksmart/options/feeds/nats_options_feed.py:95` | 2026-09-18 |
| `products/base.py` already imports what the rule needs, and `core/contract_calendar.py` imports nothing from `products/`, so there is no new import and no cycle | mechanism | `src/booksmart/products/base.py:17`; `rg "^from|^import" src/booksmart/core/contract_calendar.py` names no `products` module | 2026-09-18 |
| `nats_options_feed.py` already reaches `products` at import time, so importing `GCOptionSymbology` adds no edge | mechanism | `src/booksmart/options/feeds/nats_options_feed.py:19`, `from ...products.gc import GC`, and `src/booksmart/products/gc.py:30` imports `GCOptionSymbology` | 2026-09-18 |
| Exactly two symbologies exist and both will carry `settlement_contract` after the change, so the `getattr` fallback at `:276` becomes dead | mechanism | `src/booksmart/products/base.py:199` and `:308`; the union at `:569` names only those two | 2026-09-18 |
| Discovery's timeout path is not silent: it logs a WARNING, serves the cached chain and re-populates `_expiry_by_root` from it | mechanism | `src/booksmart/options/feeds/nats_options_feed.py:1274-1295` | 2026-09-18 |
| **NOT doing a retry** is safe because after A1a no anchor depends on what discovery returned, so a missing root costs that root's strikes and cannot mis-anchor another root | mechanism | the rule reads only `expiry` and `calendar.contract_months`; `_expiry_by_root` is not referenced by the new body | 2026-09-18 |
| **NOT doing a retry** is also the smaller change because `_discovery_retry_loop` already exists and stands down by design once a chain came back | mechanism | `src/booksmart/options/feeds/nats_options_feed.py:1381-1390` (`_chain_needs_retry`) and `:890-896` | 2026-09-18 |
| **NOT resetting `_missing_monthly_roots` on disconnect** is safe because `current_options_status` returns on `not self._connected` before it could be read | mechanism | `src/booksmart/options/feeds/nats_options_feed.py:508-509` | 2026-09-18 |

### A2, item 4b: the `all` bucket's `oi_shift`

| claim | label | evidence | when |
|---|---|---|---|
| On 90 paired GC rows over two days the composite carries a nonzero `oi_shift_score` on 36 and the persisted `all` bucket on 0 | measured | `psql` join of `public.hedging_pressure` and `booksmart_data.options_snapshots` within 2 s → `GC | 90 | 36 | 0 | 0.0471` | 2026-09-18 |
| On those same 90 rows the largest `score` gap is 0.0471 | measured | same query, `max_score_gap` column | 2026-09-18 |
| On those same 90 rows the `direction` word disagrees on 2 | measured | same join selecting `count(*) filter (where c.direction <> b.bucket_dir)` → `90 | 2` | 2026-09-18 |
| `_compute_buckets` computes every bucket's hedging with no `oi_shift`, which is the mechanism | mechanism | `src/booksmart/options/engine.py:1120`, `"hedging": self._compute_hedging_pressure(snapshot),` | 2026-09-18 |
| The pipeline mutates the composite after the buckets are built, so the `all` bucket must hold a COPY | mechanism | `src/booksmart/options/engine.py:1306`, `hedging["buckets"] = buckets` | 2026-09-18 |
| Without the copy the persisted `bucket_metrics` is self-referential and fails to serialize | measured | scratchpad `a2_probe2.py` → `PERSIST no-copy: json.dumps raised -> Circular reference detected` | 2026-09-18 |
| The `OPTIONS_LADDER` payload is NOT circular even without the copy, because `_ladder_bucket_hedging` rebuilds a fresh dict, so a wire-only assertion cannot kill that mutant | measured | same probe → `wire json len: 2991` with the no-copy graph in place | 2026-09-18 |
| No serializer change is needed: unknown hedging keys pass through as `components` | mechanism | `src/booksmart/websocket/serializers.py:905-951`, `_HEDGING_NON_COMPONENT_KEYS` does not name `oi_shift_score` | 2026-09-18 |
| Only two readers consume a bucket's hedging dict, and neither is the signal path | mechanism | `src/booksmart/ai/prompt_builder.py:1849-1870` (`<hedging_pressure_buckets>`) and `src/booksmart/websocket/serializers.py:986`; the specialists' directional read is the top-level composite block immediately above `:1849` | 2026-09-18 |
| **NOT giving the term to `0dte`, `1dte`, `weekly` and `monthly`** is correct because the OI-shift inputs are filtered by a spot band only and carry no expiration filter, so the same number would be attributed to four disjoint expiry views | mechanism | `src/booksmart/options/repository.py:209-239`, `get_oi_shift_inputs(self, spot, band=100.0)` filters `spot +/- band` and nothing else | 2026-09-18 |
| Red-test literals: with the OI maps in Step A2.1 the composite is `oi_shift_score` 0.3799 and `score` 0.182, while the bare call is 0.0 and 0.125 | measured | scratchpad `a2_probe.py` → those four values | 2026-09-18 |

### A3, item 1a: the `SHORT_DATED_OTM` collision

| claim | label | evidence | when |
|---|---|---|---|
| Over 30 days `public.uoa_events` holds VOLUME_SPIKE 31,574, SHORT_DATED_OTM 20,159 and BLOCK_TRADE 2,696, and no SKEW_SHIFT row at all | measured | `psql -c "select signal_type, count(*), round(100.0*count(*)/sum(count(*)) over (), 1) from public.uoa_events where ts >= now() - interval '30 days' group by 1 order by 2 desc;"` → 58.0% / 37.0% / 5.0%, three rows | 2026-09-18 |
| SHORT_DATED_OTM is 39.0% of what the SPIKE chip renders | measured | arithmetic on the same query: 20159 / (31574 + 20159) = 0.3897 | 2026-09-18 |
| One map serves both wire paths, so one line fixes both | mechanism | `src/booksmart/websocket/serializers.py:601-606` and `src/booksmart/websocket/history_api.py:67` and `:554` | 2026-09-18 |
| **NO frontend source change is needed**: the value is typed `string`, rendered verbatim into one CSS class, with no per-value branch | mechanism | `frontend/src/types/events.ts:258` and `:300`; `frontend/src/features/options/optionsLogic.ts:92` and `:115`; `frontend/src/features/options/UoaFeed.tsx:54` | 2026-09-18 |
| The gate that must move is a `small` test that runs in the default selection | mechanism | `tests/e2e/test_uoa_contract.py:23` (`pytestmark = pytest.mark.small`) and `:237` (`valid_frontend = {"BLOCK", "SPIKE", "UNUSUAL_RATIO", "ACCUMULATION"}`) | 2026-09-18 |
| **NOT updating the mock vocabulary** leaves no test red: the two assertions naming the three-value set score the MOCK's generated values, which this change does not touch | mechanism | `frontend/src/features/options/optionsHistory.test.tsx:82` and `:92` assert over rows from `frontend/src/services/mock/history.ts:549`, whose generator list is unchanged | 2026-09-18 |

### A4, item 5: the zero-gamma marker

| claim | label | evidence | when |
|---|---|---|---|
| Rows are drawn on an ordinal axis while the marker is placed on a price-linear axis | mechanism | `frontend/src/components/micro/LadderBars.tsx:65` (`const y = i * rowH + rowH / 2`) against `:94` (`const yz = ((hi - ann.zeroGamma) / span) * (H - rowH) + rowH / 2`) | 2026-09-18 |
| On the latest live GC ladder the two axes put the marker 27.2 px apart on a 220 px module | measured | `node -e` over strikes 4500/4450/4425/4405/4400/4390/4375/4300/4280/4250 with `zeroGamma` 4363.41025881302 → ordinal 146.3996574148475, current 119.1790750200882 | 2026-09-18 |
| The current position reads as strike 4390 while zero gamma is 4363.41, a 26.6-point error | measured | same run: row centres are 11, 33, 55, 77, 99, 121, ...; 119.18 is 1.82 px from the 4390 row's centre | 2026-09-18 |
| The existing LadderBars test cannot see this: it asserts only that the canvas was sized | mechanism | `frontend/src/components/micro/micro.test.tsx:87-99`, whose only assertion is `expect(canvas.width).toBe(300)` via `expectDrawn` | 2026-09-18 |
| Red-test literals: for strikes 4400/4390/4300 at height 300 and `zeroGamma` 4345, the ordinal answer is 200 and the current code gives 160 | measured | `node -e` → `ordinal 200 current 160` | 2026-09-18 |
| The clamp and degenerate arms are total and produce no NaN: above-range 50, below-range 250, exactly-on-a-row 150, fewer than two rows null, interior duplicate strikes 150 | measured | same `node -e` run | 2026-09-18 |
| **Deleting the `yz >= 0 && yz <= H` guard is safe** because the new function's range is `[rowH/2, H - rowH/2]` by construction | mechanism | every return is `centre(i)` or `centre(i) + f * rowH` with `0 <= f <= 1` and `0 <= i <= n-1` | 2026-09-18 |

### A5, item 8b: `fmtTs`

| claim | label | evidence | when |
|---|---|---|---|
| `fmtTs` is the only time formatter with no `timeZone`, so it renders in the viewer's zone | mechanism | `frontend/src/products/format.ts:63` | 2026-09-18 |
| Six application-source sites already pin `Africa/Harare` | measured | `rg -n "Africa/Harare" frontend/src` → `shell/Clocks.tsx:26` and `:33`, `features/intel/format.ts:3`, `features/chart/engine/axes.ts:188`, `features/intel/SignalBoard.tsx:69` and `:90` (the rest of the hits are test files and comments) | 2026-09-18 |
| The codebase already knows about the defect and works around it locally | mechanism | `frontend/src/features/intel/SignalBoard.tsx:88`, "bare `fmtTs` follows the host TZ", above a local CAT formatter at `:90` | 2026-09-18 |
| Ten call sites across eight components inherit the drift | measured | `rg -n "fmtTs" frontend/src` → `HedgingDetail.tsx:52`, `TapeList.tsx:80`, `SviDetail.tsx:60` and `:71`, `DeltaDetail.tsx:86`, `UoaFeed.tsx:47`, `GatedAttempts.tsx:38`, `PlacementSection.tsx:134`, `CycleTimeline.tsx:227` and `:228` | 2026-09-18 |
| The existing `fmtTs` test asserts only the shape and says why | mechanism | `frontend/src/products/format.test.ts:80-81`, "exact value is TZ-dependent, so just assert the shape" | 2026-09-18 |
| A `process.env.TZ` arm works in this vitest setup and is the repo's own pattern | mechanism | `frontend/src/features/intel/SignalBoard.test.tsx:215-239`, which passes today in the two-file run below | 2026-09-18 |
| Epoch 1,789,000,000 renders `02:26:40` in `Africa/Harare` and `20:26:40` in `America/New_York` | measured | `node -e` → those two values, node v25.4.0 | 2026-09-18 |
| **NOT adding `hourCycle: 'h23'`** costs nothing: `en-GB` with `hour12: false` already renders midnight as `00:00:00` on this ICU, and no existing pinned site sets it | measured | `node -e` on 2026-09-10T22:00:00Z in `Africa/Harare` → `00:00:00` | 2026-09-18 |
| Pinning makes the chart marker tests more consistent, not less | mechanism | `frontend/src/features/chart/markerCardContent.test.ts:26` and `:33` already format expected stamps through `Africa/Harare` | 2026-09-18 |
| TypeScript is outside the comment budget, so A4's and A5's docstrings are ungated | mechanism | `scripts/comment_budget.py:215` filters `-- "*.py"` | 2026-09-18 |

### Verification, and the implementer's 30 s ceiling

| claim | label | evidence | when |
|---|---|---|---|
| The three-file pytest selection runs in 4.5 s wall | measured | `$env:PYTHONPATH="src"; python -m pytest tests/options/test_rithmic_feed.py tests/options/test_gex_buckets.py tests/e2e/test_uoa_contract.py -q` → `101 passed in 2.12s`, `ELAPSED_SECONDS=4.5` | 2026-09-18 |
| The two-file vitest selection runs in 2.5 s wall with a warm cache | measured | `node node_modules/vitest/vitest.mjs run src/products/format.test.ts src/components/micro/micro.test.tsx` from `frontend/` → `Test Files 2 passed (2)`, `Tests 22 passed (22)`, `ELAPSED_SECONDS=2.5` | 2026-09-18 |
| A COLD vitest run exceeds the implementer's 30 s ceiling | measured | first `npx vitest run src/products/format.test.ts` of the session took 39 s, 18.47 s of it environment setup | 2026-09-18 |
| Today the feed reports `(True, "")` after a discovery that returned nothing for a requested monthly root | measured | scratchpad `a1b_probe.py`, which drives `_do_subscribe_chain` with `_candidate_option_contracts` stubbed to `["OGQ6", "OGV6"]` and the fake returning only `OGQ6` → `status after quote: (True, '')` | 2026-09-18 |
| `_do_subscribe_chain` leaves `_awaiting_first_quote` True, so a status test must clear it and seed one quote to reach the tail of the ladder | measured | same probe → `status before quote: (False, 'Waiting for first live options quote')`, then `(True, '')` once both are arranged | 2026-09-18 |
| `_filter_discovered_options` applies no membership check against the candidate monthly list, so a serial root survives it | mechanism | `src/booksmart/options/feeds/nats_options_feed.py:1012-1098`: put/call, product allow-list, parse, strike band, DTE, and nothing else | 2026-09-18 |
| `OGX6 C2650` and `OGU6 C2650` parse and pass the filters with `product_code` `OG`, spot 2650 and a 40-day expiry | measured | `python -c` on a bare feed → both parse; `option_products ['OG']`, `max_days_to_expiry 75`, `strike_band_dollars 200.0` | 2026-09-18 |

### Added while writing Steps and Risks

Five checks run after the Decisions section was already on disk. None of them moved a decision; two
of them moved what is written in Risks, and the fifth strengthened D-A1.3.

| claim | label | evidence | when |
|---|---|---|---|
| A serial root survives discovery end to end and the feed publishes `underlying=GCU6` for it today | measured | scratchpad `a1_serial_payload_probe.py`, driving `_do_subscribe_chain` with a fake returning `OGU6 C2650` at +54 days → `matched: 1`, `sub cmd count: 1`, `underlying: GCU6 expiration: 20261111` | 2026-09-18 |
| A feed built with no symbology takes the futures-chain fallback for its candidate roots, returning `['OGZ6', 'OGG7']` today | measured | same probe → `candidates: ['OGZ6', 'OGG7']`, against the serial-aware pair `GCOptionSymbology.candidate_monthly_contracts` produces | 2026-09-18 |
| `_compute_buckets` has exactly one production call site | measured | `Grep "_compute_buckets\(" src` → `engine.py:1066` (the def) and `engine.py:1299`; every other hit is a test | 2026-09-18 |
| `NatsOptionsFeed` has TWO production constructors, the second a per-product UOA trade tap | mechanism | `src/booksmart/options/feeds/factory.py:122` and `:261`; the second passes `calendar=calendar` and `uoa_source.symbology`, and `:270` records that nothing consumes its snapshot queue | 2026-09-18 |
| Both production constructors always pass a symbology, so `_GC_SYMBOLOGY` is a test-path fallback | mechanism | `factory.py:125` is `getattr(options_spec, "symbology", None) or GCOptionSymbology()`; `factory.py:264` is `symbology=uoa_source.symbology` | 2026-09-18 |
| `comment_budget.py` scores only the ADDED lines inside a region, so growing an existing docstring by 4 lines cannot trip the 15-line cap | mechanism | `scripts/comment_budget.py:146`, `count = sum(1 for lineno in region.lines if lineno in added)`, compared against `CAPS[region.kind]` at `:147-148` | 2026-09-18 |
| E501 is not enforced here, so none of the new lines can fail on length | mechanism | `pyproject.toml:87` sets `line-length = 100` and `:120` records E501 as declared but never enforced | 2026-09-18 |

**A reason for NOT doing work, with the same evidence bar.** Three of them:

| claim | label | evidence | when |
|---|---|---|---|
| A3 needs no frontend source change, so none is planned | mechanism | `frontend/src/features/options/optionsLogic.ts:92` types `signalType` as bare `string`; `UoaFeed.tsx:54` renders `{row.signalType}` under one CSS class with no per-value branch | 2026-09-18 |
| The four `['SPIKE', 'BLOCK', 'UNUSUAL_RATIO']` assertions in `optionsHistory.test.tsx` need no edit, so none is planned | mechanism | `optionsHistory.test.tsx:82`, `:92`, `:101`, `:132` score values produced by `services/mock/history.ts:549` and `services/mock/fixtures/events.ts:479`, which pick from their own three-value tuple and are not changed | 2026-09-18 |
| No test can reach the `all_hedging=hedging` keyword at `engine.py:1299`, so S6 verifies it by reading rather than by a test | mechanism | the red test calls `_compute_buckets` directly, and `_run_pipeline_blocking` runs on a worker thread with a live repository; the only other instrument would be an integration test the CONTRACT does not ask for | 2026-09-18 |

## Decisions

**D-A1.1 — The anchor is the first contract in the calendar's own `contract_months` cycle whose
last trade date is strictly after the option expiry.** It reads only the expiry and the calendar,
so no root's anchor can move because another root failed to discover, which is the whole defect.

**D-A1.2 — Seeded by walking the delivery cycle with `get_contract`, never by `get_front_month`.**
`get_front_month` rolls at first notice, a month before last trade date, so it answers GCV6 for a
2026-07-02 option whose real settlement is GCQ6 (LTD 2026-07-29).

**D-A1.3 — Strictly after, not on-or-after.** An option expiring on the future's last trade date
cannot settle into a contract that stops trading that day; `EquityIndexOptionSymbology` already
draws the same line for its weeklies at `products/base.py:451-462`.

**D-A1.4 — It lives on `GCOptionSymbology.settlement_contract`, mirroring the equity one.** That
keeps the product grammar in the product module and leaves `_underlying_for_root` as a two-line
delegation, which is what the brief asked for.

**D-A1.5 — A bare feed falls back to a module-level `GCOptionSymbology()`, not to inline logic.**
`_symbology` defaults to `None`, and `_parse_symbol` already takes exactly this shape at
`nats_options_feed.py:119`; without it the fix would not reach any test that constructs the feed
bare, which is every test in the file.

**D-A1.6 — No prefactor commit for A1, and the reason is structural rather than a shortcut.** The
old body reads `self._expiry_by_root`, and a `settlement_contract(root, expiry, calendar)`
signature cannot see it, so no behaviour-preserving move exists: deleting that read IS the fix.
The resilience evidence is instead the CONTRACT check that the six existing assertions do not move.

**D-A1.7 — A missing monthly root is reported, not retried.** After D-A1.1 a missing root can no
longer mis-anchor anything, so the residue is one expiry's strikes; the timeout path already logs,
serves a cached chain and re-seeds the expiry map, and `_discovery_retry_loop` already exists for
the case where nothing came back at all.

**D-A1.8 — The degraded branch goes LAST in `current_options_status`, immediately before
`return True, ""`.** Every branch above it describes a worse state, and a partial chain must not
mask "not connected" or "waiting for first quote".

**D-A1.9 — `EquityIndexOptionSymbology` is not touched.** ES and NQ carry 27 to 29 expiries with
open interest today, which is the control that says their rule is right.

**D-A2.1 — The composite is passed into `_compute_buckets` as `all_hedging` and reused, not
recomputed.** `_compute_hedging_pressure` is not idempotent-cheap and the composite already exists
two statements earlier; recomputing it would also need the `oi_shift` pair threaded in, which is
more surface for the same answer.

**D-A2.2 — The `all` bucket holds `dict(all_hedging)`, a shallow copy.** The pipeline then does
`hedging["buckets"] = buckets`, so storing the object itself makes `bucket_metrics` self-
referential and `json.dumps` raises `Circular reference detected`; the copy is taken before that
mutation, so it never grows a `buckets` key.

**D-A2.3 — Only the `all` bucket gets the term.** `get_oi_shift_inputs` filters by a spot band and
not by expiration, so the same number applied to `0dte`, `1dte`, `weekly` and `monthly` would
attribute one whole-chain measurement to four disjoint expiry views.

**D-A2.4 — No serializer and no prompt-builder change.** Unknown hedging keys already pass through
as opaque `components`, so the term reaches both readers the moment the engine puts it there.

**D-A3.1 — The wire value is `OTM`.** It is the brief's working value, it is not already in the
frontend union, and the operator may change the string without changing anything else in this plan.

**D-A3.2 — One line in `_UOA_SIGNAL_TYPE_MAP` serves both wire paths.** `history_api.py:67`
imports the same map, so the live feed and the history replay cannot drift.

**D-A3.3 — No frontend source change.** `signal_type` is typed `string`, rendered verbatim into
one CSS class with no per-value branch, so the new value renders as its own label already.

**D-A3.4 — The mock fixtures keep their three-value vocabulary.** Their assertions score the
mock's own generated values, not the wire contract, so nothing goes red; touching four files and
five assertions for a dev-only chip is outside the brief. It gets a `docs/work-inventory.md` row
with the trigger "next time the UOA mock is regenerated".

**D-A4.1 — The marker y becomes an exported pure function, `zeroGammaY`.** The brief names "the
computed marker y" as the seam, and a canvas assertion cannot see a wrong y; the existing test
proves that by passing today.

**D-A4.2 — A4 gets a prefactor commit.** The extraction is pure arithmetic with no state, so it
can be done behaviour-preservingly and alone, touching no test file; if it forces a test edit,
that edit is the change-detector evidence.

**D-A4.3 — Out-of-range prices clamp to the end rows rather than returning null.** A zero-gamma
level above the top row is real information (the flip is above the whole ladder) and the row it
pins to is the nearest true row; the old code silently drew nothing.

**D-A4.4 — The `yz >= 0 && yz <= H` guard is deleted with the path it guarded.** The new range is
`[rowH/2, H - rowH/2]` by construction, so the guard can never be false and leaving it in would
imply a case that cannot occur.

**D-A5.1 — `fmtTs` pins `Africa/Harare`.** It is the only time surface in the app that does not,
six application-source sites already do, and `SignalBoard.tsx:88` already documents this exact
defect while working around it locally.

**D-A5.2 — No `hourCycle`.** `en-GB` with `hour12: false` already renders midnight `00:00:00` on
this ICU and no existing pinned site sets it, so adding it would make this one site differ for no
behaviour gain.

**D-A5.3 — The shape-only assertion is replaced rather than joined.** Its own comment says "exact
value is TZ-dependent", which stops being true; keeping it would leave a test that passes under
the defect it now exists to prevent.

### Decisions added while writing Steps

Both were reached while drafting the exact edits below, and both are additive. Nothing above is
reopened.

**D-A1.5 — `_candidate_option_contracts` keeps its own symbology lookup and its own no-symbology
fallback. The new `_GC_SYMBOLOGY` fallback reaches the ANCHOR only.** The two are separate
`getattr` sites (`nats_options_feed.py:276` for the anchor, `:1115` for the candidates) and they
answer different questions. Widening the fallback to the candidate walk would change which roots a
bare feed asks the bridge for: measured today, the no-symbology fallback returns `['OGZ6', 'OGG7']`
while `GCOptionSymbology.candidate_monthly_contracts` returns the serial-aware pair, so several
existing payload tests would move. That is outside A1. It is production-inert either way, because
live GC always carries `GCOptionSymbology` - its live `_expiry_by_root` holds `OGX6`, a November
serial, and the futures-chain fallback can only emit cycle letters, so it could not have produced
that root.

**D-A4.5 — `zeroGammaY` keeps a `hi === lo ? 0 : ...` guard for adjacent duplicate strikes, even
though the loop order makes that band unreachable.** The proof that it is unreachable is real (a
price equal to a duplicated strike always matches the band above it first, and the `i === 0` case
is taken by the clamp), but it is a three-step argument about loop order. Twelve characters that
make a pure numeric helper total over its declared input type is the better trade than asking the
implementer to carry that proof. This is not error handling for an impossible scenario: duplicate
strikes are a legal `readonly LadderRow[]`.

---

## Steps

Thirteen commits, in this order. Every step names the exact text to find and the exact text to put
in its place, one verification command that runs in well under 30 s, and - for a green step - the
mutation its test must kill.

**Rules that bind every step.**

- **Red before green, and the red commit is its own commit.** The failing test is committed alone
  so the red state is in git history. Do not squash a red step into its green step.
- **`PYTHONPATH=src` is mandatory** for every pytest command. Without it `booksmart` resolves to a
  different checkout and a red suite is not necessarily yours. In PowerShell: `$env:PYTHONPATH="src"`.
- **Never run the whole suite, `npx tsc -b`, or a bare `npm run build`.** The whole-suite runs
  belong to the dispatching session; a bare `npm run build` writes straight into the live
  `frontend/dist` bind mount that serves the public TLS edge.
- **Ruff after each Python commit**, uncached: `python -m ruff check --no-cache src tests`. The
  `--no-cache` is load-bearing; the cache is keyed on mtime and will report clean on a tree that is
  not.
- **The pre-commit hook will run** `ruff` on staged Python, `scripts/comment_budget.py` and
  `scripts/test_hygiene.py`. Every comment block written below is 3 lines or shorter and every
  docstring is 15 lines or shorter, so none of them trips. Do not add `--no-verify`.
- **Commit subjects** cap at 72 characters with at most 50 after the `type(scope):` prefix, no
  trailing period, no em dash, no AI attribution footer. The subjects below are already inside
  those limits; use them verbatim.
- **The vitest cache must already be warm.** A cold `npx vitest run <file>` measured 39 s on this
  host, over the 30 s ceiling; warm it is 2.5 s. The dispatching session warms it before dispatch -
  see Risks.

| # | commit | subject | files |
|---|---|---|---|
| S1 | A1.1 red | `test(options): pin the gc serial-month settlement anchor` | `tests/options/test_rithmic_feed.py` |
| S2 | A1.2 green | `fix(options): anchor gc chains on the futures calendar` | `src/booksmart/products/base.py`, `src/booksmart/options/feeds/nats_options_feed.py`, `tests/options/test_rithmic_feed.py` |
| S3 | A1.3 red | `test(options): pin a missing monthly root as degraded` | `tests/options/test_rithmic_feed.py` |
| S4 | A1.4 green | `fix(options): report a partial options chain as degraded` | `src/booksmart/options/feeds/nats_options_feed.py` |
| S5 | A2.1 red | `test(options): pin oi_shift on the all bucket hedging` | `tests/options/test_gex_buckets.py` |
| S6 | A2.2 green | `fix(options): reuse the composite for the all bucket` | `src/booksmart/options/engine.py` |
| S7 | A3.1 red | `test(uoa): pin short_dated_otm as its own wire value` | `tests/e2e/test_uoa_contract.py` |
| S8 | A3.2 green | `fix(uoa): give short_dated_otm the OTM wire value` | `src/booksmart/websocket/serializers.py`, `tests/e2e/test_uoa_contract.py` |
| S9 | A4.1 prefactor | `refactor(chart): extract zeroGammaY from the ladder draw` | `frontend/src/components/micro/LadderBars.tsx` |
| S10 | A4.2 red | `test(chart): pin the zero-gamma marker to the row axis` | `frontend/src/components/micro/micro.test.tsx` |
| S11 | A4.3 green | `fix(chart): place zero-gamma on the ladder row axis` | `frontend/src/components/micro/LadderBars.tsx` |
| S12 | A5.1 red | `test(chart): pin fmtTs to CAT regardless of host tz` | `frontend/src/products/format.test.ts` |
| S13 | A5.2 green | `fix(chart): pin fmtTs to Africa/Harare` | `frontend/src/products/format.ts` |

---

### S1 - A1.1 red: pin the GC settlement anchor

**Three edits, all in `tests/options/test_rithmic_feed.py`.**

**S1a.** Give `_FakeNats` a settable symbol, so a serial root can be put on the wire.

FIND:

```python
        def __init__(self, expiration: str = "20260728") -> None:
            self.is_connected = True
            self.published: list[tuple[str, dict]] = []
            self.subscribed: list[str] = []
            self.expiration = expiration
```

REPLACE:

```python
        def __init__(
            self, expiration: str = "20260728", symbol: str = "OGQ6 C2650"
        ) -> None:
            self.is_connected = True
            self.published: list[tuple[str, dict]] = []
            self.subscribed: list[str] = []
            self.expiration = expiration
            self.symbol = symbol
```

FIND:

```python
                                "symbol": "OGQ6 C2650",
                                "put_call_indicator": "C",
```

REPLACE:

```python
                                "symbol": self.symbol,
                                "put_call_indicator": "C",
```

**S1b.** The two anchor-rule tests. FIND (the anchor includes the `def` line that follows, because
the four lines before it appear twice in this file):

```python
    def test_underlying_for_root_weekly_falls_back_to_front_month(self):
        """With no discovered monthlies, the calendar front month is used."""
        feed = self._make_feed()
        assert feed._expiry_by_root == {}
        underlying = feed._underlying_for_root(
            "G1RM6", datetime(2026, 6, 4, tzinfo=timezone.utc)
        )
        assert underlying == "GCQ6"

    def test_filter_weekly_rejected_beyond_weekly_cap(self):
```

REPLACE:

```python
    def test_underlying_for_root_weekly_falls_back_to_front_month(self):
        """With no discovered monthlies, the calendar front month is used."""
        feed = self._make_feed()
        assert feed._expiry_by_root == {}
        underlying = feed._underlying_for_root(
            "G1RM6", datetime(2026, 6, 4, tzinfo=timezone.utc)
        )
        assert underlying == "GCQ6"

    def test_underlying_for_root_serial_monthly_anchors_to_a_cycle_month(self):
        """A serial-month OG root settles into the next listed GC contract.

        COMEX lists gold options on Jan/Mar/May/Jul/Sep/Nov as well, and there
        is no GCU6 or GCX6 future for those to exercise into. Spelling the
        underlying from the root's own letter therefore asks the bridge for a
        contract that does not exist, and a template-105 subscription on one
        returns no trades and no open interest while the per-symbol quotes
        keep arriving (D-A1.1).
        """
        feed = self._make_feed()
        cases = [
            ("OGU6", datetime(2026, 8, 25, tzinfo=timezone.utc), "GCV6"),
            ("OGX6", datetime(2026, 10, 27, tzinfo=timezone.utc), "GCZ6"),
            ("OGV6", datetime(2026, 9, 24, tzinfo=timezone.utc), "GCV6"),
        ]
        for root, expiry, expected in cases:
            got = feed._underlying_for_root(root, expiry)
            assert got == expected, (
                f"{root} expiring {expiry.date()} anchored to {got}, expected "
                f"{expected}: the first listed GC contract whose last trading "
                f"day is after the option's termination"
            )

    def test_underlying_for_root_weekly_ignores_the_discovered_monthlies(self):
        """A weekly anchors on the calendar, not on what discovery returned.

        The map below is this morning's live one: the September serial chain
        timed out inside the bridge, so only OGV6 and the serial OGX6 came
        back. The old rule read the letter of the nearest monthly ON or AFTER
        the weekly, which made every weekly's anchor a function of the last
        search rather than of the listing calendar.
        """
        feed = self._make_feed()
        feed._expiry_by_root["OGV6"] = datetime(2026, 9, 24, tzinfo=timezone.utc)
        feed._expiry_by_root["OGX6"] = datetime(2026, 10, 27, tzinfo=timezone.utc)
        cases = [
            (datetime(2026, 10, 1, tzinfo=timezone.utc), "GCZ6"),
            (datetime(2026, 9, 25, tzinfo=timezone.utc), "GCV6"),
            (datetime(2026, 9, 18, tzinfo=timezone.utc), "GCV6"),
        ]
        for expiry, expected in cases:
            got = feed._underlying_for_root("G1WV6", expiry)
            assert got == expected, (
                f"weekly expiring {expiry.date()} anchored to {got}, expected "
                f"{expected}; _expiry_by_root held {sorted(feed._expiry_by_root)}"
            )

    def test_filter_weekly_rejected_beyond_weekly_cap(self):
```

**S1c.** The seam test: what actually goes out on `rithmic.command`. FIND:

```python
        # Raw (spaced) symbol stays the subscribed-symbols key.
        assert "OGQ6 C2650" in feed._subscribed_symbols

    @pytest.mark.asyncio
    async def test_disconnect_sends_unsubscribe_options_underlying(self):
```

REPLACE:

```python
        # Raw (spaced) symbol stays the subscribed-symbols key.
        assert "OGQ6 C2650" in feed._subscribed_symbols

    @pytest.mark.asyncio
    async def test_subscribe_underlying_never_names_an_unlisted_contract(self):
        """The published underlying is always a month COMEX lists a GC for.

        Asserted on the wire rather than on the helper, because this payload
        is what the bridge turns into a template-105 subscription. A relative
        expiry keeps the discovery filter's DTE cap satisfied whatever the
        wall-clock date, so the assertion is on the month LETTER rather than
        on a literal contract that would rot (D-A1.2).
        """
        exp = (datetime.now(timezone.utc).date() + timedelta(days=54)).strftime("%Y%m%d")
        fake = self._FakeNats(expiration=exp, symbol="OGU6 C2650")
        feed = self._make_feed(fake)

        await feed._do_subscribe_chain("GC", spot=2650.0)

        sub_cmds = [
            p for s, p in fake.published if p.get("action") == "subscribe_options_underlying"
        ]
        assert len(sub_cmds) == 1
        underlying = sub_cmds[0]["underlying"]
        assert underlying[2] in "GJMQVZ", (
            f"published underlying {underlying!r} names a month COMEX lists no "
            f"gold future for; the bridge answers a template-105 subscription "
            f"on an unlisted contract with no trades and no open interest"
        )

    @pytest.mark.asyncio
    async def test_disconnect_sends_unsubscribe_options_underlying(self):
```

**Verify:**

```
$env:PYTHONPATH="src"; python -m pytest tests/options/test_rithmic_feed.py -q -k "underlying_for_root or never_names_an_unlisted"
```

**Expected: `3 failed, 5 passed`.** The three failures, and these are the assertions that must fail:

| test | first failing case | got today | expected |
|---|---|---|---|
| `..._serial_monthly_anchors_to_a_cycle_month` | `OGU6` @ 2026-08-25 | `GCU6` | `GCV6` |
| `..._weekly_ignores_the_discovered_monthlies` | weekly @ 2026-10-01 | `GCX6` | `GCZ6` |
| `..._never_names_an_unlisted_contract` | published payload | `GCU6` | a `GJMQVZ` letter |

The five passes are the existing anchor tests, which the new rule does not move. Each new test also
carries a case that passes today (`OGV6` @ 2026-09-24, and the weekly @ 2026-09-18): those are the
positive controls, and a green run must keep them green.

---

### S2 - A1.2 green: anchor on the calendar

**S2a.** Add `settlement_contract` to `GCOptionSymbology` in `src/booksmart/products/base.py`.
`NUM_TO_MONTH_CODE` is already imported at `:17`; add no import. FIND:

```python
            month += 1
            if month > 12:
                month, year = 1, year + 1
        return codes


class EquityIndexOptionSymbology:
```

REPLACE:

```python
            month += 1
            if month > 12:
                month, year = 1, year + 1
        return codes

    def settlement_contract(self, root: str, expiry: datetime, calendar) -> str:
        """The GC futures contract an option chain exercises into.

        The first contract in ``calendar.contract_months`` whose LAST TRADING
        DAY is strictly after the option's termination. COMEX lists gold
        options on the serial months too and no GCU6 or GCX6 exists to spell,
        so the root's own letter cannot be read (D-A1.1). Last trading day and
        not first notice: OGQ6 terminates 2026-07-28 and GCQ6 trades until
        2026-07-29, while its first notice was 2026-06-30.
        """
        target = expiry.date()
        year, month = target.year, target.month
        for _ in range(24):
            if month in calendar.contract_months:
                contract = calendar.get_contract(NUM_TO_MONTH_CODE[month], year)
                if contract.expiry_date > target:
                    return contract.symbol
            month += 1
            if month > 12:
                month, year = 1, year + 1
        raise ValueError(f"no settlement contract for {root} expiring {target}")


class EquityIndexOptionSymbology:
```

**S2b.** Import it and hold one instance, in
`src/booksmart/options/feeds/nats_options_feed.py`. FIND:

```python
from ...products.gc import GC
```

REPLACE:

```python
from ...products.base import GCOptionSymbology
from ...products.gc import GC
```

FIND:

```python
_DISCOVERY_TIMEOUT_SECONDS = 150.0

# Oldest persisted chain still worth serving. Not about expiry, which
```

REPLACE:

```python
_DISCOVERY_TIMEOUT_SECONDS = 150.0

# The settlement rule for a feed constructed with no symbology. Pure calendar
# arithmetic over the product's own contract_months, so it is right for any
# product; it lives on the GC symbology because GC is where it was needed.
_GC_SYMBOLOGY = GCOptionSymbology()

# Oldest persisted chain still worth serving. Not about expiry, which
```

**S2c.** Collapse `_underlying_for_root`. FIND the whole of `:260-291`, from the `def` line through
`return self._calendar.get_front_month(expiry.date()).symbol`:

```python
    def _underlying_for_root(self, root: str, expiry: datetime) -> str:
        """Return the GC futures contract a chain settles into.

        Monthly OG roots (4 chars) embed their settlement contract month, so
        ``OGQ6`` exercises into ``GCQ6``. The front-month calendar must NOT be
        used here: ``get_front_month(2026-07-28)`` is GCV6, because the calendar
        liquidity-rolls off GCQ6 on 2026-06-30, which would point the live
        monthly subscription at a contract its chain never settles into.

        Weekly roots (5 chars, e.g. ``G1RM6``) settle into the underlying of the
        first monthly OG expiry on/after their own expiry (CME listing rule),
        anchored to the real expiries discovery seeded into ``_expiry_by_root``
        (probe-pinned 2026-06-04: GCQ6 streamed every weekly family). The
        front-month calendar is only a fallback: its early roll would mis-anchor
        a weekly in the back half of a monthly window (a July-2 weekly is GCQ6).
        """
        fn = getattr(self._symbology, "settlement_contract", None)
        if fn is not None:
            # Equity-index path (B1b): monthlies settle into the first quarterly
            # future expiring ON/after the option, weeklies strictly AFTER. Never
            # read the discovery payload's ``underlying``; it is informational.
            return fn(root, expiry, self._calendar)
        if len(root) == 4:
            return "GC" + root[2:]
        monthly_after = [
            (exp, monthly_root)
            for monthly_root, exp in self._expiry_by_root.items()
            if len(monthly_root) == 4 and exp.date() >= expiry.date()
        ]
        if monthly_after:
            return "GC" + min(monthly_after)[1][2:]
        return self._calendar.get_front_month(expiry.date()).symbol
```

REPLACE:

```python
    def _underlying_for_root(self, root: str, expiry: datetime) -> str:
        """Return the futures contract an option chain settles into.

        Delegated to the product symbology, which reads the listing CALENDAR
        and never the discovery payload: which monthlies came back is a
        property of the bridge's last search, so a root that timed out used to
        move the anchor of every weekly around it (D-A1.1). A feed built with
        no symbology falls back to the GC rule, which is calendar-generic.
        """
        symbology = self._symbology if self._symbology is not None else _GC_SYMBOLOGY
        return symbology.settlement_contract(root, expiry, self._calendar)
```

**S2d.** Three stale references, none of them optional, because each now describes a rule that is
gone. In `tests/options/test_rithmic_feed.py`, FIND:

```python
    def test_underlying_for_root_weekly_falls_back_to_front_month(self):
        """With no discovered monthlies, the calendar front month is used."""
```

REPLACE:

```python
    def test_underlying_for_root_weekly_with_no_discovered_monthlies(self):
        """Discovery is not consulted at all, so an empty map changes nothing."""
```

FIND:

```python
        """Weekly G1RM6 (expiry 2026-06-04) settles into GCQ6 (probe-pinned).

        Anchored to the first discovered monthly expiry on/after the weekly's
        own expiry (OGQ6, 2026-07-28).
        """
```

REPLACE:

```python
        """Weekly G1RM6 (expiry 2026-06-04) settles into GCQ6 (probe-pinned).

        GCM6 stopped trading 2026-05-27, so GCQ6 is the first listed contract
        still alive at the weekly's expiry. The seeded map is now inert here.
        """
```

FIND:

```python
        """A July-2 weekly still anchors to OGQ6 (expiry July 28) -> GCQ6.

        The front-month calendar would answer GCV6 here (it liquidity-rolls
        off GCQ6 on 2026-06-30) — the monthly-expiry anchor is what keeps
        late-window weeklies on the contract they actually settle into.
        """
```

REPLACE:

```python
        """A July-2 weekly still anchors to GCQ6.

        ``get_front_month`` would answer GCV6 here, because it rolls on FIRST
        NOTICE (2026-06-30) and GCQ6 trades until 2026-07-29. Last trading day
        is the right seed and this is the case that separates them.
        """
```

**Verify:**

```
$env:PYTHONPATH="src"; python -m pytest tests/options/test_rithmic_feed.py -q
```

**Expected: all pass, 0 failed.** Then `python -m ruff check --no-cache src tests`, expected
`All checks passed!`.

**Mutations this step's tests must kill** - apply, confirm the named test fails, revert:

| mutation in `settlement_contract` | test that must fail |
|---|---|
| `contract.expiry_date > target` to `>=` | none directly; instead use the next row |
| `contract.expiry_date > target` to `contract.first_notice_date > target` | `test_underlying_for_root_weekly_past_monthly_boundary` and `..._monthly_uses_settlement_contract` (GCQ6 first notice 2026-06-30 is before the 2026-07-28 expiry, so it answers GCV6) |
| delete the `if month in calendar.contract_months:` guard | `..._serial_monthly_anchors_to_a_cycle_month` (OGU6 then answers `GCU6`) |
| `year, month = target.year, target.month` to `target.year, target.month + 1` | `..._monthly_uses_settlement_contract` at expiry 2026-07-28 (skips August, answers GCV6) |
| in `_underlying_for_root`, `_GC_SYMBOLOGY` to `self._calendar.get_front_month(expiry.date())` | `..._weekly_past_monthly_boundary` |

---

### S3 - A1.3 red: a missing monthly root must not report healthy

One edit, in `tests/options/test_rithmic_feed.py`, inside `TestOptionsCommandPayloads`. FIND:

```python
    @pytest.mark.asyncio
    async def test_disconnect_sends_unsubscribe_options_underlying(self):
```

REPLACE:

```python
    @pytest.mark.asyncio
    async def test_status_degrades_when_a_requested_root_returned_nothing(self):
        """A chain missing a root the bridge was asked for reports degraded.

        Measured 2026-09-18 on the live GC feed: one requested root timed out
        inside the bridge, discovery answered with the others, and every check
        in the status ladder still passed because quotes for the roots that DID
        come back kept arriving. The hole is invisible by construction, since
        the missing symbols are absent rather than wrong (D-A1.4).
        """
        fake = self._FakeNats(expiration="20261027", symbol="OGQ6 C2650")
        feed = self._make_feed(fake)
        feed._subscribe_requested_underlying = "GC"
        feed._candidate_option_contracts = lambda: ["OGQ6", "OGV6"]

        await feed._do_subscribe_chain("GC", spot=2650.0)
        feed._quotes["OGQ6 C2650"] = MagicMock()
        feed._awaiting_first_quote = False

        ok, reason = feed.current_options_status()
        assert ok is False, (
            f"status reported healthy with reason={reason!r} while discovery "
            f"returned no OGV6 listing at all"
        )
        assert "OGV6" in reason, (
            f"degraded reason {reason!r} does not name the missing root, so the "
            f"monitoring line cannot say which part of the chain is dark"
        )

    @pytest.mark.asyncio
    async def test_disconnect_sends_unsubscribe_options_underlying(self):
```

**Verify:**

```
$env:PYTHONPATH="src"; python -m pytest tests/options/test_rithmic_feed.py -q -k status_degrades_when_a_requested_root
```

**Expected: `1 failed`,** on the first assertion, reading
`status reported healthy with reason='' while discovery returned no OGV6 listing at all`. That
`(True, "")` was measured on this tree today with exactly this setup; it is the defect.

The `_candidate_option_contracts` stub is load-bearing, not cosmetic: a feed built with no
symbology takes the futures-chain fallback, which today returns `['OGZ6', 'OGG7']`, and the test
needs a requested set it controls.

---

### S4 - A1.4 green: report the partial chain

Two edits, both in `src/booksmart/options/feeds/nats_options_feed.py`.

**S4a.** Initialise the field next to the other discovery counters. FIND:

```python
        self._last_matched_count
```

and read the surrounding `__init__` line (it is at `:159`); insert directly after that line:

```python
        self._missing_roots: list[str] = []
```

If the exact line reads `self._last_matched_count: int | None = None`, the replacement is that line
followed by the new one. Keep the existing annotation untouched.

**S4b.** Compute it on every discovery. FIND:

```python
            discovered = await self._discover_listed_options(contract, exchange, spot)
            self._last_discovered_count = len(discovered)
            if not discovered:
```

REPLACE:

```python
            discovered = await self._discover_listed_options(contract, exchange, spot)
            self._last_discovered_count = len(discovered)
            requested = self._candidate_option_contracts()
            returned = {self._root_of(str(item.get("symbol", ""))) for item in discovered}
            self._missing_roots = [root for root in requested if root not in returned]
            if self._missing_roots and discovered:
                # A root the bridge never answered for leaves a partial chain
                # whose symbols are absent rather than wrong, so no downstream
                # check can notice it (D-A1.4).
                logger.warning(
                    "Options discovery returned no listings for %s: asked %s, got %s",
                    ", ".join(self._missing_roots),
                    ", ".join(requested),
                    ", ".join(sorted(returned)),
                )
            if not discovered:
```

Computed before the `if not discovered:` early return on purpose: every path that reaches discovery
now writes the field, so there is no way to read a stale value from an earlier cycle. The
`and discovered` keeps the fully-empty case on its existing dedicated warning rather than doubling
up.

**S4c.** The status branch, last in the ladder. FIND:

```python
        if self._cached_chain_age_days is not None:
            return False, (
                f"Serving cached options chain, {self._cached_chain_age_days:.1f} days old"
            )

        return True, ""
```

REPLACE:

```python
        if self._cached_chain_age_days is not None:
            return False, (
                f"Serving cached options chain, {self._cached_chain_age_days:.1f} days old"
            )

        # Quotes are arriving, so every check above passes, but a monthly root
        # the bridge never answered for means the chain has a hole nothing else
        # can see: its symbols are absent, not wrong (D-A1.4).
        if self._missing_roots:
            return False, (
                f"Options chain incomplete: no listings for {', '.join(self._missing_roots)}"
            )

        return True, ""
```

**Verify:**

```
$env:PYTHONPATH="src"; python -m pytest tests/options/test_rithmic_feed.py -q
```

**Expected: all pass, 0 failed.** Then `python -m ruff check --no-cache src tests`.

**Mutations to apply, confirm, revert:**

| mutation | test that must fail |
|---|---|
| `self._missing_roots = [...]` to `self._missing_roots = []` | `test_status_degrades_when_a_requested_root_returned_nothing`, first assertion |
| delete the new `if self._missing_roots:` branch in `current_options_status` | same, first assertion |
| drop `{', '.join(self._missing_roots)}` from the reason string | same, second assertion |
| `if root not in returned` to `if root in returned` | same, first assertion (the list becomes `["OGQ6"]`, which is present, so `ok` stays False) - if it does NOT fail, the second assertion covers it, and that is the one to report |

---

### S5 - A2.1 red: the `all` bucket must carry `oi_shift`

One edit, in `tests/options/test_gex_buckets.py`.

**S5a.** Imports. FIND:

```python
from __future__ import annotations

from datetime import datetime, timezone

from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.types import OptionQuote, OptionsChainSnapshot, OptionType
```

REPLACE:

```python
from __future__ import annotations

import json
from datetime import datetime, timezone

from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.types import OptionQuote, OptionsChainSnapshot, OptionType
from booksmart.websocket.serializers import serialize_options_ladder
```

**S5b.** The test, appended at the end of the file. FIND the file's last assertion:

```python
    assert buckets["all"]["snapshot"] is precomputed
```

REPLACE:

```python
    assert buckets["all"]["snapshot"] is precomputed


_OI_SHIFT = (
    {"G1RM6 C3300": ("C", 520), "G1RM6 P3200": ("P", 480)},
    {"G1RM6 C3300": ("C", 500), "G1RM6 P3200": ("P", 500)},
)


def test_all_bucket_hedging_carries_the_composite_oi_shift():
    """The `all` view on the wire carries the composite's own oi_shift term.

    `all` admits every quote, so it IS the chain the composite describes, and
    the composite is what public.hedging_pressure stores. Recomputing it here
    without the OI pair made the two disagree on score and sometimes on
    direction while claiming to describe one book (D-A2.1).
    """
    engine = _engine()
    chain = _mixed_chain()
    snapshot = engine._calculate_from_chain(chain, now=NOW)
    composite = engine._compute_hedging_pressure(snapshot, _OI_SHIFT)

    # Positive control: the fixture really does move the term, so the
    # comparison below cannot pass by both sides being 0.0.
    assert composite["oi_shift_score"] == 0.3799
    assert composite["score"] == 0.182

    buckets = engine._compute_buckets(
        chain, NOW, all_snapshot=snapshot, all_hedging=composite
    )
    composite["buckets"] = buckets

    payload = serialize_options_ladder(
        hedging=composite, snapshot=snapshot, symbol="GC", timestamp=NOW
    )
    wire = payload["buckets"]["all"]["hedging"]
    assert wire["components"]["oi_shift_score"] == composite["oi_shift_score"], (
        f"OPTIONS_LADDER bucket 'all' publishes oi_shift_score="
        f"{wire['components'].get('oi_shift_score')!r} while the composite "
        f"persisted to public.hedging_pressure carries "
        f"{composite['oi_shift_score']!r}"
    )
    assert wire["score"] == composite["score"], (
        f"OPTIONS_LADDER bucket 'all' publishes score={wire['score']!r} while "
        f"the composite carries {composite['score']!r}"
    )

    persisted = engine._build_snapshot_data("rithmic", snapshot, buckets, NOW, "live")
    try:
        json.dumps(persisted["bucket_metrics"], default=str)
    except ValueError as exc:
        raise AssertionError(
            f"bucket_metrics will not serialize, so the snapshot row cannot "
            f"persist: {exc}. The `all` bucket must hold a COPY of the "
            f"composite, because the pipeline then sets composite['buckets']"
        ) from exc
```

**Verify:**

```
$env:PYTHONPATH="src"; python -m pytest tests/options/test_gex_buckets.py -q -k all_bucket_hedging_carries
```

**Expected: `1 failed`,** with `TypeError: _compute_buckets() got an unexpected keyword argument
'all_hedging'`. That is a legitimate red: the parameter is part of the behaviour being pinned. If
you prefer the red to be an assertion rather than a signature error, the plan does NOT ask for it -
do not add the parameter in this commit.

The two literals are measured on this tree: `_oi_shift_score(_OI_SHIFT)` is `0.3799` and the
composite's `score` is `0.182`, against `0.0` and `0.125` for the bare recomputation.

---

### S6 - A2.2 green: reuse the composite

One file, `src/booksmart/options/engine.py`, three edits.

**S6a.** The signature. FIND:

```python
        pre_enriched: bool = False,
        all_snapshot: dict | None = None,
    ) -> dict:
```

REPLACE:

```python
        pre_enriched: bool = False,
        all_snapshot: dict | None = None,
        all_hedging: dict | None = None,
    ) -> dict:
```

**S6b.** The docstring. FIND:

```python
            all_snapshot: the caller's own full-chain result. The ``all``
                predicate admits every quote, so with pre-enriched quotes that
                view IS the top-level pass and passing it in skips a second
                zero-gamma profile. Its ``hedging`` is still computed here and
                still WITHOUT ``oi_shift``. Omit it and the original five run.
        """
```

REPLACE:

```python
            all_snapshot: the caller's own full-chain result. The ``all``
                predicate admits every quote, so with pre-enriched quotes that
                view IS the top-level pass and passing it in skips a second
                zero-gamma profile. Omit it and the original five run.
            all_hedging: the caller's composite, shallow-copied onto the
                ``all`` view so it carries the same ``oi_shift`` (D-A2.1). The
                copy matters: the caller then sets ``["buckets"]`` on the
                original, which would otherwise make this a cycle.
        """
```

**S6c.** The bucket assembly. FIND:

```python
            buckets[name] = {
                "snapshot": snapshot,
                "hedging": self._compute_hedging_pressure(snapshot),
                "quote_count": len(subset),
            }
```

REPLACE:

```python
            if name == "all" and all_hedging is not None:
                hedging = dict(all_hedging)
            else:
                hedging = self._compute_hedging_pressure(snapshot)
            buckets[name] = {
                "snapshot": snapshot,
                "hedging": hedging,
                "quote_count": len(subset),
            }
```

**S6d.** The call site. FIND:

```python
        buckets = self._compute_buckets(
            self._enriched_chain(chain, persist_quotes),
            now,
            pre_enriched=True,
            all_snapshot=snapshot,
        )
```

REPLACE:

```python
        buckets = self._compute_buckets(
            self._enriched_chain(chain, persist_quotes),
            now,
            pre_enriched=True,
            all_snapshot=snapshot,
            all_hedging=hedging,
        )
```

**Verify:**

```
$env:PYTHONPATH="src"; python -m pytest tests/options/test_gex_buckets.py tests/options/test_zero_gamma_status.py tests/options/test_zero_gamma_profile.py tests/options/test_dealer_flow_engine.py -q
```

**Expected: all pass, 0 failed.** Those three extra files are every other caller of
`_compute_buckets`; all of them omit the new keyword, so the original five-bucket path must be
byte-identical for them. Then `python -m ruff check --no-cache src tests`.

**Mutations to apply, confirm, revert:**

| mutation | test that must fail |
|---|---|
| `dict(all_hedging)` to `all_hedging` | `test_all_bucket_hedging_carries_the_composite_oi_shift`, the `json.dumps` arm, on `Circular reference detected` |
| `if name == "all" and all_hedging is not None:` to `if False:` | same test, the `oi_shift_score` assertion |
| `all_hedging=hedging` at the call site to `all_hedging=None` | not covered by a unit test, because the red test calls `_compute_buckets` directly. Verify this one by reading `engine.py` after the edit and confirming the keyword is present; it is the one seam a unit test at this level cannot reach, and it is why the `_run_pipeline_blocking` call site is named explicitly in the CONTRACT |

---

### S7 - A3.1 red: `SHORT_DATED_OTM` needs its own wire value

One edit, in `tests/e2e/test_uoa_contract.py`. FIND:

```python
    def test_uoa_signal_type_mapping(self):
```

REPLACE:

```python
    def test_short_dated_otm_has_its_own_wire_value(self):
        """SHORT_DATED_OTM serializes as OTM, not folded into SPIKE.

        Measured over 30 days of public.uoa_events: SHORT_DATED_OTM is 37.0%
        of all rows and 39.0% of what the SPIKE chip renders, so folding it in
        makes two different findings indistinguishable on the desk. The feed
        renders the string verbatim, so the wire value IS the label (D-A3.1).
        """
        event = UOAEvent(
            timestamp=datetime(2026, 3, 31, 14, 30, 0, tzinfo=timezone.utc),
            symbol="OGJ6C2800",
            underlying="GC",
            strike=2800.0,
            expiry=datetime(2026, 4, 15, tzinfo=timezone.utc),
            option_type=OptionSide.CALL,
            signal_type=UOASignalType.SHORT_DATED_OTM,
            volume=500,
            open_interest=1000,
            volume_oi_ratio=0.5,
            volume_vs_adv=5.0,
            delta=0.45,
            premium=50000.0,
            trade_side=TradeSide.BUY,
            dte=15,
            moneyness=Moneyness.ATM,
            severity=Severity.HIGH,
        )

        serialized = serialize(event)

        assert serialized["signal_type"] == "OTM", (
            f"SHORT_DATED_OTM serialized as {serialized['signal_type']!r}, so a "
            f"short-dated OTM sweep and a volume spike render the same chip"
        )

    def test_uoa_signal_type_mapping(self):
```

**Verify:**

```
$env:PYTHONPATH="src"; python -m pytest tests/e2e/test_uoa_contract.py -q
```

**Expected: `1 failed, 9 passed`,** reading
`SHORT_DATED_OTM serialized as 'SPIKE', so a short-dated OTM sweep and a volume spike render the
same chip`.

---

### S8 - A3.2 green: give it the `OTM` value

**S8a.** In `src/booksmart/websocket/serializers.py`, FIND:

```python
    # Backend: VOLUME_SPIKE | BLOCK_TRADE | SHORT_DATED_OTM | SKEW_SHIFT
    # Frontend: BLOCK | SPIKE | UNUSUAL_RATIO | ACCUMULATION
    _UOA_SIGNAL_TYPE_MAP: dict[str, str] = {
        "VOLUME_SPIKE": "SPIKE",
        "BLOCK_TRADE": "BLOCK",
        "SHORT_DATED_OTM": "SPIKE",
        "SKEW_SHIFT": "UNUSUAL_RATIO",
    }
```

REPLACE (note the leading indentation of the real file; match whatever is there and change only
the two comment lines and the one value):

```python
    # Backend: VOLUME_SPIKE | BLOCK_TRADE | SHORT_DATED_OTM | SKEW_SHIFT
    # Frontend: BLOCK | SPIKE | OTM | UNUSUAL_RATIO | ACCUMULATION
    _UOA_SIGNAL_TYPE_MAP: dict[str, str] = {
        "VOLUME_SPIKE": "SPIKE",
        "BLOCK_TRADE": "BLOCK",
        "SHORT_DATED_OTM": "OTM",
        "SKEW_SHIFT": "UNUSUAL_RATIO",
    }
```

This one map fixes both wire paths: `history_api.py:67` imports it and `:554` applies it to the
history rows, so the live event and the replayed row agree without a second edit.

**S8b.** The contract guard now describes a vocabulary that is one value short. In
`tests/e2e/test_uoa_contract.py`, FIND:

```python
        valid_frontend = {"BLOCK", "SPIKE", "UNUSUAL_RATIO", "ACCUMULATION"}
```

REPLACE:

```python
        valid_frontend = {"BLOCK", "SPIKE", "OTM", "UNUSUAL_RATIO", "ACCUMULATION"}
```

This edit belongs to the green commit, not the red one: without it the green commit turns
`test_uoa_signal_type_mapping` red, and a step that closes one test by opening another is not green.

**Do NOT touch** `frontend/src/features/options/optionsHistory.test.tsx:82`, `:92`, `:101` or
`:132`, which assert `['SPIKE', 'BLOCK', 'UNUSUAL_RATIO']`. Those score values the mock generator
in `frontend/src/services/mock/` produces for itself, and the mock is not changed, so they stay
green. `optionsLogic.ts:92` types `signalType` as a bare `string`, so no frontend type widens
either.

**Verify:**

```
$env:PYTHONPATH="src"; python -m pytest tests/e2e/test_uoa_contract.py -q
```

**Expected: `10 passed`.** Then `python -m ruff check --no-cache src tests`.

**Mutations to apply, confirm, revert:**

| mutation | test that must fail |
|---|---|
| `"SHORT_DATED_OTM": "OTM"` back to `"SPIKE"` | `test_short_dated_otm_has_its_own_wire_value` |
| `"SHORT_DATED_OTM": "OTM"` to `"SHORT_DATED_OTM": "OTMM"` | same |
| delete the `SHORT_DATED_OTM` key entirely | `test_uoa_signal_type_mapping`'s second loop, plus the new test |

---

### S9 - A4.1 prefactor: extract `zeroGammaY`, behaviour unchanged

**This commit touches no test file.** If it forces a test edit, stop and report it: that is the
change-detector evidence the resilience axis is looking for, and it is a finding rather than an
obstacle. `micro.test.tsx:87-99` asserts only `canvas.width === 300`, so it should not move.

In `frontend/src/components/micro/LadderBars.tsx`, FIND:

```tsx
  // zero-gamma dash-dot line at its interpolated strike position
  if (ann.zeroGamma !== undefined && sorted.length > 1) {
    const first = sorted[0];
    const last = sorted[sorted.length - 1];
    const hi = first.strike;
    const lo = last.strike;
    const span = hi - lo || 1;
    const yz = ((hi - ann.zeroGamma) / span) * (H - rowH) + rowH / 2;
    if (yz >= 0 && yz <= H) {
```

REPLACE:

```tsx
  // zero-gamma dash-dot line
  const yz = zeroGammaY(sorted, ann.zeroGamma, H);
  if (yz !== null) {
    {
```

Then FIND the two closing braces that used to close those two `if` blocks - the block ends:

```tsx
      ctx.fillText('ZERO-Γ', right + 6, yz + 3);
    }
  }
}
```

and leave it exactly as it is. The extra `{` opened above keeps the brace count identical, so the
body needs no re-indentation. If that reads as a trick, the alternative is to delete the inner `{`
and outdent the block by two spaces; either is acceptable, but do not change any statement inside
it.

Then add the function above `function draw(` - FIND:

```tsx
const MONO = '8.5px "JetBrains Mono Variable", ui-monospace, monospace';
```

REPLACE:

```tsx
const MONO = '8.5px "JetBrains Mono Variable", ui-monospace, monospace';

/** y for a zero-gamma price on the ladder, or null when it cannot be placed. */
export function zeroGammaY(
  sortedDescending: readonly LadderRow[],
  price: number | undefined,
  height: number,
): number | null {
  if (price === undefined || sortedDescending.length < 2) return null;
  const rowH = height / sortedDescending.length;
  const hi = sortedDescending[0].strike;
  const lo = sortedDescending[sortedDescending.length - 1].strike;
  const span = hi - lo || 1;
  const y = ((hi - price) / span) * (height - rowH) + rowH / 2;
  return y >= 0 && y <= height ? y : null;
}
```

**Verify:**

```
npx vitest run src/components/micro/micro.test.tsx
```

run with the working directory set to `frontend/`. **Expected: all pass, and `git diff --stat` shows
one file changed and no file under a `test` name.**

---

### S10 - A4.2 red: pin the marker to the row axis

One edit, in `frontend/src/components/micro/micro.test.tsx`. FIND:

```tsx
import { LadderBars } from './LadderBars';
```

REPLACE:

```tsx
import { LadderBars, zeroGammaY } from './LadderBars';
```

Then append at the end of the file:

```tsx
describe('zeroGammaY', () => {
  // Rows are UNEVENLY spaced on purpose: 4400/4390 are 10 apart and 4390/4300
  // are 90 apart, which is what a real GEX ladder looks like and what the old
  // strike-linear formula could not read. H = 300, so the row centres are 50,
  // 150 and 250.
  const rows = [
    { strike: 4400, value: 3 },
    { strike: 4390, value: -2 },
    { strike: 4300, value: 1 },
  ];

  it('places a price between two rows at the interpolated band centre', () => {
    // 4345 is halfway between 4390 and 4300, so it is halfway between their
    // band centres: 150 + 0.5 * 100.
    expect(zeroGammaY(rows, 4345, 300)).toBe(200);
  });

  it('clamps a price outside the ladder to the nearest end row', () => {
    expect(zeroGammaY(rows, 4500, 300)).toBe(50);
    expect(zeroGammaY(rows, 4200, 300)).toBe(250);
  });

  it('returns the row centre for a price sitting exactly on a row', () => {
    expect(zeroGammaY(rows, 4390, 300)).toBe(150);
  });

  it('returns null with fewer than two rows or no price', () => {
    expect(zeroGammaY([{ strike: 4400, value: 1 }], 4400, 300)).toBeNull();
    expect(zeroGammaY(rows, undefined, 300)).toBeNull();
  });

  it('does not produce NaN when adjacent strikes repeat', () => {
    const dup = [
      { strike: 4400, value: 1 },
      { strike: 4390, value: 1 },
      { strike: 4390, value: 1 },
      { strike: 4300, value: 1 },
    ];
    expect(Number.isFinite(zeroGammaY(dup, 4390, 300) as number)).toBe(true);
  });
});
```

**Verify:**

```
npx vitest run src/components/micro/micro.test.tsx
```

from `frontend/`. **Expected: 3 of the 5 new tests fail**, and these are the values:

| test | got today | expected |
|---|---|---|
| interpolated band centre | `160` | `200` |
| clamps outside the ladder | `null`, `null` | `50`, `250` |
| exactly on a row | `70` | `150` |

The other two pass today and are the positive controls. On the live GC ladder the same defect
measures 27.2 px on a 220 px module, which reads as strike 4390 while zero gamma is 4363.41.

---

### S11 - A4.3 green: ordinal placement

One edit, in `frontend/src/components/micro/LadderBars.tsx`. FIND the whole function added in S9:

```tsx
/** y for a zero-gamma price on the ladder, or null when it cannot be placed. */
export function zeroGammaY(
  sortedDescending: readonly LadderRow[],
  price: number | undefined,
  height: number,
): number | null {
  if (price === undefined || sortedDescending.length < 2) return null;
  const rowH = height / sortedDescending.length;
  const hi = sortedDescending[0].strike;
  const lo = sortedDescending[sortedDescending.length - 1].strike;
  const span = hi - lo || 1;
  const y = ((hi - price) / span) * (height - rowH) + rowH / 2;
  return y >= 0 && y <= height ? y : null;
}
```

REPLACE:

```tsx
/** y for a zero-gamma price on the rows' ORDINAL axis, or null if unplaceable.
 *
 * Rows are equal-height bands whatever their strikes, so a price is placed by
 * interpolating between the band centres of the two rows that bracket it, and
 * clamped to the end row when it sits outside the ladder. Strike-linear
 * placement reads correctly only on an evenly-spaced ladder (D-A4.1).
 */
export function zeroGammaY(
  sortedDescending: readonly LadderRow[],
  price: number | undefined,
  height: number,
): number | null {
  const n = sortedDescending.length;
  if (price === undefined || !Number.isFinite(price) || n < 2) return null;
  const rowH = height / n;
  const centre = (i: number) => i * rowH + rowH / 2;
  if (price >= sortedDescending[0].strike) return centre(0);
  if (price <= sortedDescending[n - 1].strike) return centre(n - 1);
  for (let i = 0; i < n - 1; i += 1) {
    const hi = sortedDescending[i].strike;
    const lo = sortedDescending[i + 1].strike;
    if (price <= hi && price >= lo) {
      const t = hi === lo ? 0 : (hi - price) / (hi - lo);
      return centre(i) + t * rowH;
    }
  }
  return centre(n - 1);
}
```

The `y >= 0 && y <= height` guard is deleted with the formula it guarded: the new range is
`[rowH/2, height - rowH/2]` by construction, so a surviving guard would imply a case that cannot
occur (D-A4.4). The call site added in S9 already reads `yz !== null` and needs no change.

**Verify:**

```
npx vitest run src/components/micro/micro.test.tsx
```

from `frontend/`. **Expected: all pass.**

**Mutations to apply, confirm, revert:**

| mutation | test that must fail |
|---|---|
| `centre(i) + t * rowH` to `centre(i)` | `places a price between two rows at the interpolated band centre` (200 becomes 150) |
| `if (price >= sortedDescending[0].strike) return centre(0);` deleted | `clamps a price outside the ladder to the nearest end row` (falls through the loop to `centre(n - 1)`, so 50 becomes 250) |
| `const t = ... (hi - price) / (hi - lo)` to `(price - lo) / (hi - lo)` | `places a price between two rows...` still returns 200 for the symmetric case, so use `returns the row centre for a price sitting exactly on a row` instead, which becomes 50 |
| `n < 2` to `n < 1` | `returns null with fewer than two rows or no price` |

---

### S12 - A5.1 red: pin `fmtTs` to CAT

One edit, in `frontend/src/products/format.test.ts`. FIND:

```tsx
  it('formats an epoch (seconds) to a time string', () => {
    // 24h HH:MM:SS shape; exact value is TZ-dependent, so just assert the shape.
    expect(fmtTs(1_700_000_000)).toMatch(/^\d{2}:\d{2}:\d{2}$/);
  });
```

REPLACE:

```tsx
  it('renders CAT regardless of the host timezone', () => {
    // Same arm as SignalBoard.test.tsx:216. 1_789_000_000 is 00:26:40Z, so a
    // host in New York must still read the CAT 02:26:40 rather than 20:26:40.
    const tz = process.env.TZ;
    try {
      process.env.TZ = 'America/New_York';
      expect(fmtTs(1_789_000_000)).toBe('02:26:40');
    } finally {
      process.env.TZ = tz;
    }
  });
```

The shape assertion is replaced rather than joined: its own comment says the exact value is
TZ-dependent, which stops being true, and keeping it would leave a test that passes under the
defect (D-A5.3).

**Verify:**

```
npx vitest run src/products/format.test.ts
```

from `frontend/`. **Expected: `1 failed`,** reading `expected '20:26:40' to be '02:26:40'`.

---

### S13 - A5.2 green: pin the timezone

One edit, in `frontend/src/products/format.ts`. FIND:

```ts
/** Epoch SECONDS → `HH:MM:SS` (24h). `—` if unavailable. */
export function fmtTs(epochSeconds: number | null | undefined): string {
  if (epochSeconds == null || !Number.isFinite(epochSeconds)) return EMDASH;
  return new Date(epochSeconds * 1000).toLocaleTimeString('en-GB', { hour12: false });
}
```

REPLACE:

```ts
/** Epoch SECONDS → `HH:MM:SS` (24h, Africa/Harare). `—` if unavailable. */
export function fmtTs(epochSeconds: number | null | undefined): string {
  if (epochSeconds == null || !Number.isFinite(epochSeconds)) return EMDASH;
  return new Date(epochSeconds * 1000).toLocaleTimeString('en-GB', {
    hour12: false,
    timeZone: 'Africa/Harare',
  });
}
```

No `hourCycle`: `en-GB` with `hour12: false` already renders midnight as `00:00:00` on this ICU,
and no other pinned site here sets it (D-A5.2).

**Verify:**

```
npx vitest run src/products/format.test.ts
```

from `frontend/`. **Expected: all pass.** Then, still from `frontend/`:

```
npx vitest run src/features/intel/SignalBoard.test.tsx src/features/options
```

**Expected: all pass.** Those are the components with the most `fmtTs` call sites, and this is the
cheapest check that pinning the zone did not move a rendered string a test already asserts.

**Mutations to apply, confirm, revert:**

| mutation | test that must fail |
|---|---|
| delete `timeZone: 'Africa/Harare',` | `renders CAT regardless of the host timezone` (reads `20:26:40`) |
| `'Africa/Harare'` to `'UTC'` | same (reads `00:26:40`) |
| `'en-GB'` to `'en-US'` with `hour12: false` retained | same, on the hour-cycle rendering |

---

## Risks / escalation

### This plan touches a high-risk surface, and it is A1

⚠️ **S2 and S4 change the live emission path.** `_underlying_for_root` decides the `underlying`
field of the `subscribe_options_underlying` command published on `rithmic.command`, and the bridge
turns that field into a template-105 `RequestMarketDataUpdateByUnderlying` subscription. A wrong
value does not fail: it returns quotes and silently returns no trades and no open interest for the
whole chain, which is precisely the defect being fixed. So a regression here is invisible in the
same way the bug was, and it will not show up in a log.

Three consequences for how this is reviewed and shipped.

- **The seam test is the gate, not the helper test.** S1c asserts on the published payload rather
  than on the helper's return, because the payload is what the bridge reads. If S1c is dropped or
  weakened during implementation, the package has no test on the live surface at all.
- **After the deploy, confirm the anchor on the wire and not in the code.** Read one
  `subscribe_options_underlying` command out of the bridge log and check the month letter is in
  `GJMQVZ`, then confirm that `public.options_trades` and `booksmart_data.oi_daily` start carrying
  rows for expiries past the current cycle month. Today GC open interest covers only 2026-09-15 to
  2026-09-24 and stops; that is the number the fix has to move.
- **S2 removes the `getattr(self._symbology, "settlement_contract", None)` guard.** After it, a
  symbology without that method raises `AttributeError` at subscribe time instead of quietly
  falling into the old GC branch. Both shipped symbologies have the method after S2 and the union
  type at `products/base.py:569` names only those two, so this is safe today. It is the one line
  that would bite a third product added later, and the enforcement is that union type.

**What this plan does NOT touch, stated so it does not have to be re-derived:** no schema
migration, no `alembic/versions/` change, no concurrency primitive, no purge, delete or rewrite of
production data, no `BaseFeed` or `BaseOptionsFeed` interface change, no Rithmic path in Python, no
`.env` write, no `config/` or `skills/` edit. None of the STOP conditions in `AGENTS.md` is in
scope. In particular, deleting the old `_underlying_for_root` body in S2c is a replacement named in
the CONTRACT, not "deleting substantial implemented logic that was not yours" - do not stop on it.

### Blocker-shaped: the frontend toolchain against a 30 s ceiling

⚠️ **The implementer is capped at 30,000 ms per command with no flag to raise it. Two frontend
facts collide with that, and the second is the dangerous one.**

1. **A cold `npx vitest run <file>` measured 39 s on this host**, 18.47 s of which is jsdom setup;
   warm it is 2.5 s. Every frontend verify command in S9 to S13 assumes a warm cache.
   **Mitigation, and it belongs to the dispatching session, before the brief goes out:** run
   `npx vitest run src/products/format.test.ts` once from `frontend/` in the session's own shell.
   That single run warms the cache the implementer then hits.
2. **If the implementer runs in a fresh git worktree, `frontend/node_modules` does not exist**, and
   `npm install` is minutes, so every one of S9 to S13 dies at the timeout with nothing to show. The
   implementer cannot fix this, because the fix is itself over the ceiling.
   **Mitigation: run S9 to S13 in the main checkout rather than a worktree, or install into the
   worktree from the dispatching session first.** Decide this before dispatch, not after the first
   timeout. This is the single most likely way the package stalls.

Python has no equivalent problem: the four file-scoped pytest selections in this plan run in 2.12 s
of test time and 4.5 s of wall clock together.

### Things that should force a stop and a hand-back

- **A find-string does not match.** Every anchor in Steps was read at HEAD `a5cfeb81`. Two sessions
  share this working tree, so a file can move under the plan. On `String to replace not found`,
  stop and report the step number and the exact string. Do not search for something similar and
  edit that: a near-miss inside `_underlying_for_root` or `current_options_status` is a live-path
  edit made blind.
- **A red step is not red, or is red for a different reason than the table says.** Each red step
  above names the value the assertion returns today. A different value means the tree is not the
  one this plan was written against.
- **A green step turns a test red that this plan does not name.** S6's verify deliberately runs the
  three other `_compute_buckets` callers for this reason, and S13's runs the heaviest `fmtTs`
  consumers. An unnamed failure is a premise of this plan being wrong, not a test to adjust.
- **A mutation survives.** Report which one and against which test. Do not add an assertion to make
  it die without saying so; a mutation that survives is a finding about the test.
- **The S9 prefactor forces an edit to a test file.** That is the change-detector evidence and it is
  a result, not an obstacle. Report it and stop; do not edit the test to make the prefactor land.

### Deploy shape, and one correction to the brief

| deliverable | what has to ship | why |
|---|---|---|
| A1 (S1-S4) | image rebuild | `src/booksmart/products/base.py`, `src/booksmart/options/feeds/nats_options_feed.py` |
| A2 (S5-S6) | image rebuild | `src/booksmart/options/engine.py` |
| A3 (S7-S8) | image rebuild **only** | `src/booksmart/websocket/serializers.py`; see the correction below |
| A4 (S9-S11) | frontend build | `frontend/src/components/micro/LadderBars.tsx` |
| A5 (S12-S13) | frontend build | `frontend/src/products/format.ts` |

⚠️ **Correction to the brief's deploy shape: A3 is image-only, not "image + frontend".** The brief
assumed a frontend change would be needed for the new label. Measured: `optionsLogic.ts:92` types
`signalType` as a bare `string`, and `UoaFeed.tsx:54` renders `{row.signalType}` verbatim under one
CSS class with no per-value branch, so the new wire value reaches the chip with no frontend source
change. The frontend build is still needed for A4 and A5, so the package as a whole ships both -
the correction only matters if A3 is split off and shipped alone.

🔑 **The frontend half ships through `scripts/deploy.ps1` and nothing else.** `frontend/dist` is
bind-mounted into the running caddy container and served to the public TLS edge, and vite's default
`outDir` IS that mount, so a bare `npm run build` on this tree replaces the live site mid-build with
no image, no restart and no gate in front of it. `deploy.ps1` builds into `dist.next`, aborts there
on failure, swaps atomically and keeps `dist.rollback`. **No step in this plan runs a build**, and
the implementer must not add one: `npx vitest run <file>` is the whole of the frontend verification
it needs.

### Two consequences of the fixes themselves, which are correct but will be noticed

- **A4's `_missing_roots` branch will report GC options degraded as soon as it deploys**, because a
  requested monthly root really is missing on the live chain right now. That is the fix working, and
  the monitoring topic will carry it. Anyone reading that line without this context will read it as
  a new fault. It clears when the bridge answers for every requested root.
- **A2 changes what is persisted to `options_snapshots.bucket_metrics` from the deploy forward, and
  nothing backfills.** The `all` bucket's `hedging.score` and `oi_shift_score` will step at the
  deploy boundary: on 90 paired GC rows over two days, the composite carried a nonzero
  `oi_shift_score` on 36 of them while the persisted `all` bucket carried it on none, with a maximum
  `score` gap of 0.0471 and a `direction` disagreement on 2. A chart that spans the boundary shows a
  discontinuity. No rewrite of historical rows is proposed, and none should be: the old rows are a
  true record of what the engine computed.

### A4's new branch reaches a SECOND feed, and it is not GC's chain

⚠️ **Written as a check to run, then run while writing this section, and the answer was not the
expected one. Recorded here rather than left as the original guess.** `NatsOptionsFeed` has two
production constructors, not one:

| site | what it is | symbology |
|---|---|---|
| `options/feeds/factory.py:122` | the GC options chain feed | `getattr(options_spec, "symbology", None) or GCOptionSymbology()` |
| `options/feeds/factory.py:261` | a **UOA trade tap**, built per product with that product's own `calendar` | `uoa_source.symbology` |

So ES and NQ do construct a `NatsOptionsFeed` even though their options chain comes from CBOE: the
tap exists to read option trade prints. `factory.py:270` records that nothing consumes that feed's
snapshot queue, but the feed still runs discovery, so **A4's `_missing_roots` will be computed on
the ES and NQ taps too**, and `nats_options_feed.py:567` and `:1465` publish a status off it.

**Bounded, and it cannot break anything:** the new branch only changes a status string, and
`monitoring/service.py:744` reads `current_options_status` off `self._options_feed` behind a
`hasattr` guard, which for ES and NQ is the CBOE feed and not the tap. **Not measured:** whether
the tap's own published status reaches the monitoring topic by another route, and whether the taps'
requested roots are routinely answered in full. If they are not, A4 adds recurring noise on two
products that have no options chain to be incomplete.

**Escalation, and it is a deploy-time question rather than an implementation one:** after the
deploy, watch the monitoring topic for `Options chain incomplete` lines naming ES or NQ. If they
appear, the fix is to scope the new status branch to the chain feed rather than to revert it - the
tap and the chain feed are the same class doing two jobs, which is the real finding and belongs in
`docs/work-inventory.md` with a trigger rather than inside this package.

**One good consequence of the same measurement:** `factory.py:125` already writes
`... or GCOptionSymbology()`, so the module-level `_GC_SYMBOLOGY` fallback added in S2b is the house
pattern applied one level lower, not a new idea. D-A1.3 stands and is better supported than when it
was written.
