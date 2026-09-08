# O4 re-emission split plan - Fable review leg
Model: Fable 5.1, effort xhigh. Reviewing tasks/o4-reemission-split-plan.md at fc68947d. Date: 2026-09-08.

```
STATUS: complete
LAST UPDATED: all findings written, cull stated, verdict set
TOOLS: Bash DEAD on both halves of the D484 preflight (side-effect probe file absent per PowerShell
       Test-Path = False; `git rev-parse HEAD` returned empty stdout). Every command in this review
       ran through the PowerShell tool. Files via Read, search via Grep. Live DB probes ran read-only
       over `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql` from
       PowerShell. No test suite run (the brief made it optional; nothing below needed it).
CHECKED: plan read in full (793 lines, four slices); git log path-filtered 65ddaeca..HEAD (fba79fe4)
         over every anchored path: empty (14 unfiltered commits), so every plan anchor still resolves;
         P1-P7, P9, P12, P15-P28, P36-P41, P45, P47-P52 opened at the line; frontend wire consumers;
         WS serializers; DB probes A-D; container env on all three product containers.
CONFIRMED: 2 blockers, 5 majors, 7 minors (14 findings carrying 16 verified observations)
CULL: 24 raw, 16 verified, 7 refuted (kept below with reasons), 1 trivial noted under "What I verified"
OUTSTANDING: none
```

I did not open `docs/o4-plan-review-codex-2026-09-08.md` or any other `docs/o4-plan-review-*` file.

## Verdict

**REJECT** (one revision; the architecture stands, the premises and the test plan do not). P16 is false at the wire name and it carries O4-6, O4-11 and P57: the frontend consumes the `SIGNAL_CREATED` frame that `SignalGenerated` serializes to, and the frame is published before the loop classifies, so a withheld signal is delivered live to the dashboard with full geometry and no marker, and the pool then shows it unmarked too. Separately, T5's tripwire forbids the very substring step 3 writes into `orchestrator.py`, so step 3's gate cannot pass as written. Both fixes are local; O4-1 to O4-5 and O4-9 survive this review and should not be re-argued.

## Blockers

### B1. P16 is false: the frontend consumes `SignalGenerated` under its wire name `SIGNAL_CREATED`, and the rule leaks on that path (P16, P57, O4-5, O4-6, O4-11)

**What is wrong.** P16 says "The frontend consumes no `SignalGenerated` frame; its only signal event is `SIGNAL_UPDATED`", labelled *measured*, on a grep for `signal_generated|SignalGenerated|signal_updated|SignalUpdated` over `frontend/src`. That grep searched the Python symbol. On the wire the event is not called that:

- `src/booksmart/websocket/serializers.py:399-441` `serialize_signal_generated` emits `"eventType": "SIGNAL_CREATED"` with `entry_price`, `targets`, `stop_loss`, `status`, `ai_provider`, `ai_model` and the `_PASSTHROUGH_KEYS` at `:386-396`.
- `frontend/src/features/intel/useSignalFeed.ts:119-124` is `ds.subscribe(product, 'SIGNAL_CREATED', (ev) => { const card = parseSignalCard(ev); if (card && belongsToProduct(card.instrument, root)) upsertCreated(product, card); })`. Supporting: `frontend/src/store/signals.ts:140` (`upsertCreated`), `frontend/src/services/ws/topics.ts:27` (`SIGNAL_CREATED` base topic), `frontend/src/types/events.ts:255` (`SignalCreatedEvent`).

So the frontend does consume the live frame, and it consumes it at publish, which is `orchestrator.py:1768-1776`, inside `generate_signal`, before the loop has classified anything (P15, `server.py:1059-1087`, serializes and buffers at publish; verified). Under O4-1 the `reemission_*` keys are stamped in the loop after `generate_signal` returns, so they cannot be in that frame even in principle.

**The second half, which makes O4-6's "marked" claim false as well.** The pool path is `server.py:1478` (`list_signals` -> `normalize_signal_summary`, `serializers.py:561`) and `server.py:1481` (`get_signal` -> `normalize_signal_full`, `serializers.py:537-558`). Both build the wire object from a fixed key list plus `_PASSTHROUGH_KEYS`, and `_PASSTHROUGH_KEYS` is `emission_decision, declared_confidence, placement_path, episode_emission, episode_type, confirming_at, level_price, conviction, conviction_threshold`. `reemission_suppressed` is dropped at the serializer. P17 is true of the repository row and says nothing about the wire; O4-5's "readable by the dashboard pool (P17)" and O4-6's "appears in the dashboard pool marked" are therefore false at the point the trader reads.

**Concrete failure.** After deploy, the first-loop mech signal is withheld from the Telegram thread, and in the same second a dashboard card for it appears with entry, stop and targets, indistinguishable from a delivered one. The negative-edge cohort D517 deletes is delivered on a second trader-facing path (`frontend/dist` is served at the public TLS edge by caddy, AGENTS.md). O4-11 says "WebSocket: no live frame carries a mech signal to a consumer (P16)"; that is the sentence that is wrong, and P57 ("Reason for NOT changing the dashboard") rests on it. This is the brief's "an uncovered path means the rule leaks" and its premise-table rule "a wrong confident claim carrying a decision" at once.

**Fix.**
1. Rewrite P16 to the measured truth (`useSignalFeed.ts:119-124`, `serializers.py:399-441`) and re-derive P57, O4-6 bullet 3 and O4-11's WebSocket bullet from it.
2. Backend, one edit, no product text: add `reemission_class`, `reemission_seconds_since_flip`, `reemission_suppressed` to `_PASSTHROUGH_KEYS` (`serializers.py:386`). That makes the pool marked, which is what O4-6 already claims, and it is covered by a small test on `normalize_signal_full` with the mutant "key dropped from the tuple". It does not fix the live frame, because the keys do not exist at publish.
3. For the live `SIGNAL_CREATED` frame the plan must choose, and record which: (a) compute the classification (label only, no delivery decision) inside `generate_signal` before `:1768`, which O4-1 currently rejects and would have to re-argue, since the rejection was written for the delivery decision rather than for a label; (b) a follow-up frame after the loop classifies (a new wire contract, and the frontend would need to consume it, which is product work); (c) accept that the live card shows the withheld signal and put that under OPEN as an operator decision, because what the dashboard shows is text a human reads. Any of the three is a plan; what is not acceptable is O4-11 recording the path as closed. My recommendation, stated as mine: (c) for this revision plus (2), with the live-card question in OPEN beside O4-7 and O4-8, because (a) moves code into the region O4-1 deliberately keeps clear and (b) is a frontend feature.

### B2. T5's tripwire forbids the substring step 3 writes into `orchestrator.py`, so step 3's own gate cannot pass (T5, Step 2, Step 3, O4-7)

**What is wrong.** T5 (O4-13 table) pins "`orchestrator.py` source contains neither `reemission` nor `directive_run_start`". Step 2 commits it as a tripwire that "passes already". Step 3 then edits the three `SignalUpdated(` sites in `orchestrator.py` to pass `delivery_suppressed=bool(<dict>.get("reemission_suppressed", False))`, and its verify line is "everything from step 2 green". The literal `"reemission_suppressed"` contains `reemission`. Read as written, the T5 arm goes red on the step 3 commit and the gate fails on a correct implementation.

**Concrete failure.** The implementer resolves it one of two ways and both are bad: weaken or delete the T5 arm in the green commit (a test edit in a green step, the exact thing the doctrine treats as a change-detector signal, and it removes the guard O4-1 relies on), or read the key through an indirection (`getattr`/a constant imported from `reemission.py`) purely to dodge a substring match, which puts an import of the rule module into the orchestrator, the migration T5 exists to prevent.

**Fix.** Narrow T5 to the rule's symbols rather than the substring: forbid `classify_reemission`, `directive_run_start`, `FIRST_LOOP_SECONDS` and `reemission_class` in `orchestrator.py`, and allow the payload-key read `reemission_suppressed` at the three publish sites (or, equivalently, assert that every occurrence of `reemission` in the file is the string literal `"reemission_suppressed"` inside a `SignalUpdated(` call). State in step 2's verify which arm is expected to stay green through step 3.

## Majors

### M1. 603.0 sits 0.6 s above the largest first-loop row, with a 190 s empty gap above it, and the plan calls the resulting fragility "a review finding" (O4-2, P32, §5 "Bound sensitivity is not divergence", Step 12)

**Measured (probe B, 179 rows, `payload->>'timestamp'`, the script's flip definition):** largest `first` row 602.403 s; smallest `repeat` row 792.286 s; 62 of 71 first-loop rows in [598, 603); bands 603-620: 0, 620-900: 2 (both at 792 s), 900-1190: 0, 1190-1230: 5, >= 1230: 101. So every bound in (602.4, 792.3) selects exactly the same 71 rows, and `603.0` is not a measured property of the data; it is `ROUND(x/60, 1) <= 10.0` re-expressed (P40), which puts the cut at 10.05 min by rounding accident, 0.6 s from the data.

**What is wrong.** O4-2 adopts the constant as if the sample fixed it, and §5 says any added latency "moves modal rows to `repeat` under both the rule and the SQL at once ... a review finding, not a code fix". The product effect of that event is that the rule silently stops withholding and delivers the 32.5% cohort again, with the flag on, every test green, and 0 disagreements in the re-check, because rule and SQL fail together. Step 12's criterion ("a `first` row with a message in the thread ... is a defect") passes vacuously when there are no `first` rows. One second of extra micro-call latency is enough, and the plan's own P34 shows the directive-to-snapshot gap already ranging up to 17.67 s.

**Fix.** (1) Add a premise row carrying the measured separation (max first, min repeat, the empty band) so the constant's margin is visible. (2) Either choose the bound deliberately inside the empty gap (for example `signal_interval_seconds + 60` = 660 s; any value in (603, 792) reproduces D517's 71 rows exactly, so it does not change what was measured, and step 8's SQL moves with it), or keep 603.0 and say why 0.6 s of margin is acceptable. (3) Whichever bound: step 12 gains "at least one `first` row across the three products after the first flip on each", and step 13 gains "first-loop share of mech rows within the sample's 71/179 by a stated tolerance", so a collapse is caught in days rather than read as a clean week.

### M2. T4 as specified does not pin the gate's ordering, and production runs with `AI_BROADCAST_LOW_SIGNALS=true`, where an appended check is inert (O4-7, T4, M11, P18, P19)

**Verified.** `main.py:822-832` `_signal_update_broadcast_suppressed` is `if broadcast_low: return False` first, then the REVERSED exemption, then the LOW check. `docker inspect` on `booksmart-booksmart-1`, `booksmart-booksmart-es-1`, `booksmart-booksmart-nq-1`: `AI_BROADCAST_LOW_SIGNALS=true` on all three. Every existing arm in `tests/test_broadcast_gates.py:1-46` passes `broadcast_low=False`.

**What is wrong.** O4-7 says the gate "returns True first when `event.delivery_suppressed` is set" (correct intent), but T4's row says only "returns True on `delivery_suppressed` for TARGET_HIT, STOP_HIT and REVERSED" with no `broadcast_low` value, and M11 is "ignores `delivery_suppressed`". An implementer who copies the file's style writes the three arms with `broadcast_low=False`; an implementation that appends `if event.delivery_suppressed: return True` after the existing early return passes all three arms and kills M11, and in production, where `broadcast_low` is True, it never runs. Lifecycle pings for withheld signals go to the thread with a green suite.

**Fix.** T4's three gate arms arrange `broadcast_low=True` (the production value) and one arm arranges `False`; add M11b "check placed after `if broadcast_low: return False`" to the mutant table, killed by the `True` arms. Note this is a technical consequence of O4-7 as recommended; if the operator overrules O4-7 the arms go, but the ordering fact about the gate stays true for anything else added to it.

### M3. T1 and T3 say "directive rows via the real store", and P41 says the real store cannot do that (T1, T3, P41, Step 4)

**Verified.** `src/booksmart/signals/repository.py:924-1000` `save_staging_mech_directive` mints `now = datetime.now(timezone.utc)` at `:963` and stores it as `generated_at` (`:996`); it takes no timestamp parameter. P41 records exactly this.

**What is wrong.** T1 needs "a directive row 300 s old through the real store" and T3 "directive rows via the real store". A backdated row cannot be written through that writer. Two competent readings: monkeypatch `datetime` inside `repository` for the write (fragile, and it patches the module the test is meant to exercise), or insert `StagingMechDirectiveModel` rows directly with `generated_at = now - 300 s` as T0 already does. The plan says T0 inserts directly and T1/T3 use "the real store", which reads as a deliberate distinction and sends the implementer to the first reading. Three smaller ambiguities in the same rows: `_init_bd` is file-local to `tests/ai/test_mech_candidate.py:157` (about twenty test files define their own), so T3's new file `tests/test_live_delivery.py` cannot use it without a copy or a promotion to `tests/conftest.py`; "300 s old" is relative to the wall clock `generate_signal` reads at `orchestrator.py:1705`, so T1 and T3 read the clock while declared small (the taxonomy forbids it; the existing harness already does this, so it is a declaration to make, not a redesign); and the delivery function takes `snapshot` and `slot_at`, whose five attributes the `specialist_*` stamps read (`main.py:5798-5802`), and neither test row says what object supplies them.

**Fix.** Rewrite T1's and T3's arrange as "insert `StagingMechDirectiveModel(instrument=..., bias=..., generated_at=<now - 300 s>)` directly, as T0 does"; state that the class is decided against the process clock and that 300 s of margin is the reason it cannot flake; say where `_init_bd` comes from for T3 (a copy, or a test-support prefactor moving it to `tests/conftest.py`, which is the doctrine's third legal shape); name the snapshot shape (a `SimpleNamespace` with `generated_at`, `cycle_id`, `panel_id`, `source_killzone`, `live`, or the real dataclass).

### M4. The operator checkpoint for O4-7 sits at step 7, after steps 2, 3 and 6 have built, committed and mutation-tested it (Step 7, O4-7, Step 2, Step 3)

**What is wrong.** O4-7 says the operator may rule "before the green step for it (§4 step 7)". Step 7 is not a green step; the O4-7 code (the `SignalUpdated` field, the three publish-site edits, the gate change) lands at step 3, its tests at step 2, its mutants M10 and M11 at step 6. An overruling at step 7 reworks three committed steps and a mutation record. The plan's own sentence at step 7 ("step 3's gate change or step 5's log line is adjusted") concedes the ordering.

**Fix.** Move the checkpoint ahead of step 2, or split O4-7 out of steps 2 and 3 into its own red/green pair placed after the checkpoint. O4-8 as recommended needs no code beyond a log line, so it can stay where it is.

### M5. Step 12 has no `unknown` criterion, so a structural fail-open (not an outage) delivers everything with only a warning until the weekly review (O4-4, Step 11, Step 12, Step 13)

**Direction, argued.** Fail-open is the right direction and the plan justifies it rather than merely stating it (O4-4 "a state the rule was never measured in"). The stronger reason, which the plan could add: under a real DB outage `save_signal` returns 0 silently (`repository.py:41-67`, `if not bd_ready(): return 0`), so a fail-closed rule would produce a signal that is neither sent nor persisted, which is the unscorable state the whole plan is built to avoid. `unknown` rows are delivered at the pre-rule baseline mix (45.1%, D517), which is the measured system.

**What is wrong.** The failure the plan does not name is the permanent one: an instrument-string mismatch between `signal["instrument"]` (`orchestrator.py:1693`) and `staging_mech_directives.instrument`, a `bd_ready()` false for the life of a process, or a renamed column, each classify every signal `unknown`, deliver it, and log one `logger.warning` per emission. Step 12's verify ("a `first` row with a message ... or a `repeat` row without one, is a defect") is satisfied when every row is `unknown`, and the first instrument that catches it is step 13, a week later. The rule has then never been on.

**Fix.** Step 12 adds "`reemission_class = 'unknown'` count is 0 across the three products, and the product logs carry no `directive_run_start` warning"; step 11's post-deploy verify adds the log grep. Also record, as a premise row, that `signals.instrument` and `staging_mech_directives.instrument` carry the same contract-form string today (P36 shows the join matches all 176; it is the evidence, and it is not stated as the claim).

## Minors

### N1. M1 as specified kills T1 by a crash, not through the `MECH_POSITION_OPEN` seam that success criterion 2 requires (O4-13 M1, §1 criterion 2, Step 6)

M1 is "`return None` inserted before `orchestrator.py:1765` when the rule would suppress". Under it `generate_signal` returns `None`; T1 then calls the delivery function on `None` and dies on the first subscript, or fails its "not broadcast" assert, before it reaches `_build_mech_candidate`. The mutant is killed, but not by the `failed_gate` assert, and criterion 2 says it must be. **Fix:** T1 treats a `None` return as "nothing to deliver" (skip the delivery call, keep the `_build_mech_candidate` assert), so M1 reaches the seam and dies at `failed_gate != "MECH_POSITION_OPEN"`; record that M1b (`del` after `:1765`) is the cleaner seam mutant and that M1 needs the suppress condition hand-coded inside the mutant because the classification does not exist in `generate_signal`.

### N2. P38 was measured cold, on a literal that matched no rows, and the plan supersedes the earlier 2.99 ms figure instead of reconciling the two (P38, P54, O4-4)

Re-measured (probe C): `EXPLAIN (ANALYZE, BUFFERS)` of the proposed three-subquery read for `'GCZ6:COMEX'` at `now()`: three `Seq Scan` nodes, Execution Time **2.586 ms**, Planning Time **0.283 ms**, 1,653 shared buffers hit. P38's 9.627 + 9.284 ms is a cold-plan, cold-cache run on `'GC'`, which the plan itself notes "matched zero rows". Both figures are real; the plan should carry both (warm 2.6 ms, cold about 19 ms) rather than treating the reconnaissance figure as unevidenced. The conclusion (no index, P54) holds at either number. Two facts P54 should also carry: the table is not a hypertable (probe A), so nothing trims it, and it grows about 50 rows per instrument-day (1,241 rows in 25 days), so the linear scan is about 7x in a year, still tens of milliseconds once per 600 s. The three ORM selects run through `get_bd_session()` (`core/booksmart_data.py:139`, async), so the loop is not blocked while they run.

### N3. P29, P30, P31, P36 and P38 cite scratchpad SQL files as evidence, which no reader can re-run (P29, P30, P31, P36, P38)

"scratchpad `agree.sql`" and "scratchpad `explain.sql`" are session-scoped paths. The doctrine's evidence column is a command or a `file:line`; a scratchpad file is neither once the session closes. I re-derived all five independently (probe B: 179 rows, `run_start_agree` 179, 71/71/71, straddle 0, [590, 603) 64; probe A: per-instrument counts). **Fix:** put the SQL into the plan as an appendix or under `scripts/sql/`, and cite that path.

### N4. P43 holds three claims under one label (P43)

An observation (the cooldown site records `OUTCOME_EMITTED` for a signal neither saved nor sent), an inference ("so `EMITTED` already means the orchestrator produced a directional signal"), and a measured consumer list, in one row labelled *measured (leg 2)*. The inference is the load-bearing half for O4-6 and it is not measured. Split into three rows.

### N5. P56's weekend claim is asserted, and the measured gap would permit the bound it rejects (P56, O4-4 "Rejected: a bounded window")

Measured (probe A): largest consecutive same-instrument gap in `staging_mech_directives` since 08-14 is about 288,000 s (3.33 days) on each instrument; gaps over 7 days: 0. So "weekends already produce multi-day same-bias gaps" is true at 3.3 days, and a 7-day bound would not have produced a false flip on any row in the table. The decision (unbounded) is still right, because the read costs 2.6 ms and a bound buys nothing; the rejection reason should say that, and carry the measured gap, rather than claim a hazard the data does not show.

### N6. The 1e-6 write-race estimate is prose, not a premise row (O4-3 "The residual after the change")

O4-3 accepts the residual divergence on "INSERT latency, milliseconds, against roughly seventeen directive writes per instrument per day ... of order 1e-6". That is a reason for not doing work and it is not in the table. The magnitude is defensible (P36, P37 support the rate; probe D found 0 rows with a directive inside the save gap), and the direction should be stated: the race yields `repeat` where the SQL says `first`, so its one effect is a delivered first-loop signal, which step 13 would count as a disagreement. Add the row, labelled as an estimate with its inputs.

### N7. The prefactor's proof of behaviour preservation is "by construction", and the plan's verify cannot see the block (O4-13 prefactor, Step 1, §5)

Verified: `main.py:5798-5826` is straight-line inside the loop's outer `try` at `:5827`, with no `continue`/`return`/`break` and no loop variable read other than `signal`, `snapshot`, `slot_at`, `bot`, `ai_config`; the AST tests pin only `_record_stale_feed_skip` and `get_live_specialist_bias` (`tests/test_specialist_live_runtime.py:744-802`), both above the block; no test under `tests/` references `_save_signal` or `_low_tier_broadcast_suppressed` inside the loop. So the extraction is safe and the plan's "not moved by it" claim is right. What is missing is the instrument: "full suite green before and after" cannot see the block, because the loop is not instantiated in any test (P51), so a green suite is the same evidence for a broken prefactor as for a good one. **Fix:** step 1's verify names a check that sees the move: `git diff --color-moved=plain --color-moved-ws=allow-indentation-change` (or `git diff -w`) showing only the `def`, the call, the two `return` lines and indentation, pasted into the commit body; and state that the call stays inside the `:5827` `try` so `logger.exception` semantics are unchanged.

## Refuted findings (kept, with reason)

- **R1. Step 8's "0 differences in `run_start`" gate would fail on the 25.45 s save-gap row.** Refuted by probe D: on 179 rows, attaching on `payload->>'timestamp'` versus `signals.generated_at` moves `run_start` on 0 rows, and 0 rows have a directive row inside their save gap (max gap 25.448 s). The gate is satisfiable today.
- **R2. D517 pooled three products and the rule is applied per product.** Refuted by `docs/work-inventory.md:545` (D517 row): per-instrument results are stated (ES +27.8, GC +18.5, NQ +25.6 pp; all three qualify, none reverses).
- **R3. The ARMED_SETUP drain at `main.py:5774-5783` leaks the withheld signal to the briefs thread.** Refuted: `_pending_armed_setup` is built at `orchestrator.py:1006` from the directional watch and the parsed brief (`_build_armed_setup_payload(watch, parsed_brief)`), gated at `:998`, and carries the directive's bias, not the signal's geometry.
- **R4. A Telegram command or a rendered brief lists active signals, so a withheld signal reaches the trader by text.** Refuted: `get_active_signals` (`orchestrator.py:3933`) has no caller in `src`; `load_active_signals` (`repository.py:158`) is called only by `rehydrate_active_signals` (`:4171`); the `telegram` package has no reference to either or to `list_signals`.
- **R5. The three ORM selects block the event loop.** Refuted: `get_bd_session` (`core/booksmart_data.py:139`) is an async context manager; the reads await.
- **R6. Step 3's "kwarg threaded but unused" fails the ruff gate on an unused-argument rule.** Refuted: `pyproject.toml:93-` `select` does not include `ARG`.
- **R7. The prefactor moves a node an AST test pins.** Refuted: see N7; the pinned nodes are above the block.

## What the plan gets right

- **O4-1 placement and P1/P2.** `orchestrator.py:1765` insert, `:1768-1776` publish, `:1790-1808` attempt, `:1814` the only `return signal`; the `except` path returns `None` at `:1835`; the cooldown at `:1716-1742` returns `None` before the insert. A loop that holds a signal cannot have skipped the insert. Correct, and the T1 seam design (through `_build_mech_candidate`, harness at `tests/ai/test_mech_candidate.py:508-522`, which does exist and arranges `_active_signals` privately) is the right instrument for it.
- **O4-3.** Reproduced on 179 rows: 71/71/71, 0 straddlers, 0 `run_start` moves under the attach-field change. The move to `payload->>'timestamp'` is the right closure of the timestamp divergence.
- **O4-4's read definition** agrees with the script on 179 of 179 (probe B, my own SQL, not the plan's scratchpad). Unbounded and unindexed is right at 2.6 ms warm.
- **Fail-open direction** (M5 above says why it is right and what is missing around it).
- **O4-9.** Env-backed field next to `broadcast_low_signals` (`config.py:216-231` verified), default on so no `.env.prod` staging, kill switch by targeted key edit plus the D340 discriminator plus a recreate limited to the three product services, markers written whether the flag is on or off. The flag reaches the only branch it must (the delivery function); the O4-7 gate correctly keys on the persisted marker rather than the flag, so rows withheld while the flag was on stay quiet after rollback.
- **Episode path exclusion.** `signals/episode_emission.py:87-111` `to_signal()` emits no `ai_provider` and no `entry_price` (verified at the line). **Shadow path**: `AI_SIGNAL_SHADOW_ENABLED=false` on all three containers (verified), `telegram/bot.py:595-597` early return (verified).
- **O4-12.** `tasks/placement-path-parse-plan.md` edits `_init_placement_path` only and never `:1765` (verified).
- **Greenfield.** No `reemission` or `delivery_suppressed` symbol exists in `src` today.

## Open questions (neither confirmed nor refuted)

- Whether `parseSignalCard` in the frontend drops a card that lacks `ai_provider`, which would decide whether the episode path was ever on the dashboard; not needed for B1, which is about mech signals that carry every key the card needs.
- Whether the `SIGNAL_CREATED` replay buffer (`server.py:1071`) is served to a dashboard that connects after the withholding, which would extend B1's live-frame leak to late connections. Analytic: the buffer holds the serialized frame, so yes; not traced to the client's replay handler.

## What I verified

Commands ran through PowerShell; results in brief.

- **Toolset.** Bash side-effect probe: file absent (`Test-Path` False); Bash `git rev-parse HEAD`: empty. PowerShell probe landed and read back.
- **Anchor drift.** `git log --oneline 65ddaeca..HEAD -- src/booksmart/ai/orchestrator.py src/booksmart/main.py src/booksmart/signals scripts/sql/signal_directive_lag.sql scripts/reemission_split.py tests/ai/test_mech_candidate.py tests/test_specialist_live_runtime.py tests/test_broadcast_gates.py tests/test_config_golden_snapshot.py src/booksmart/config.py src/booksmart/core/types.py`: empty. Unfiltered: 14 commits. HEAD `fba79fe4`. Every plan anchor I opened resolved at the stated line.
- **Opened at the line:** P1-P7 (`orchestrator.py:1693,1694,1705,1715-1742,1747-1756,1761-1765,1768-1776,1790-1808,1814,1835`; `main.py:5666,5669,5763-5790,5798-5827`; `repository.py:41-67`), P9 (`episode_emission.py:87-111`), P12 (`main.py:3208` and `docker inspect` on the three containers), P15 (`server.py:1059-1087`), P17 (`server.py:1473-1481`, `repository.py:308-336`), P18-P19 (`main.py:5040-5048,822-832`), P20 (`main.py:1597`), P22 (`core/types.py:823-840`), P23-P24 (`serializers.py:444-452`, `orchestrator.py:1137-1156`), P25-P26 (`orchestrator.py:3933,4194`), P27-P28 (`test_mech_candidate.py:65-80,157,178-192,471-522`), P41 (`repository.py:924-1000`), P45-P46 (`config.py:216-231`, `test_config_golden_snapshot.py:109-110,173,238-262`), P48 (`tests/conftest.py:78-98`), P50 (`test_broadcast_gates.py:1-46`), P51 (`test_specialist_live_runtime.py:355-369,726-802`), P52 (`tasks/placement-path-parse-plan.md`). All as stated except P16 (B1) and P12's container names, which are abbreviated (`-es-1` is `booksmart-booksmart-es-1`; `docker inspect booksmart-es-1` answers "no such object"): trivial.
- **DB probes (read-only, live `booksmart` DB, 2026-09-08).** A: 2,460 directive rows, 6,008 kB, PK-only index, not a hypertable; max same-instrument gap since 08-14 about 288,000 s, 0 over 7 d; `signals.instrument` distinct values match the directive table's contract form. B: population 179 (plan 176), `run_start_agree` 179/179, first_603 on payload ts 71, on saved 71, straddle 0; bands lt300 4, 300-590 3, 590-603 64, 603-620 0, 620-900 2, 900-1190 0, 1190-1230 5, >= 1230 101; max first 602.403 s, min repeat 792.286 s; 62 of 71 firsts in [598, 603); per instrument ES 37 rows / 16 first, GC 71 / 29, NQ 71 / 26. C: `EXPLAIN (ANALYZE, BUFFERS)` real instrument at `now()`: Execution 2.586 ms, Planning 0.283 ms, three Seq Scans, 1,653 buffers. D: `run_start_differs` 0, `directive_inside_save_gap` 0, max save gap 25.448 s.
- **Container env (boolean names only).** `AI_BROADCAST_LOW_SIGNALS=true` and `AI_SIGNAL_SHADOW_ENABLED=false` on all three product containers; no `AI_SUPPRESS_FIRST_LOOP*`, `AI_SIGNAL_INTERVAL*` or `AI_REVERSAL_SURFACING*` set. Image created `2026-09-07T06:28:59Z`.
- **Greps.** `broadcast_signal|_save_signal|_low_tier_broadcast_suppressed|specialist_live_signal_loop` over `tests`: no AST assert on the moved block. `_PASSTHROUGH_KEYS` and `normalize_signal_full|normalize_signal_summary` over `src/booksmart/websocket`. `get_active_signals\(|load_active_signals\(` over `src`. `withheld|delivery_suppressed|reemission` over `src`. `SIGNAL_CREATED` over `frontend/src`.
- **Not opened by me (plan rows I did not check and report as unverified, not as wrong):** P42 (`signals/attempts.py:143-218`), P44 (`score_week_signals.py:75,84`), P46's `docs/golden-config-provenance.md:53,108`, P53 (`tests/signals/test_emission_wiring.py:247`), the `is_repeat` block at `scripts/reemission_split.py:165-190`, P37's 61-pair count (I measured the gap distribution, not the pair count), and P33's four gap values individually (I confirmed the maximum only).
- **Not run:** the test suite; any frontend build; anything that writes.
