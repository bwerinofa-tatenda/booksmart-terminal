# Placement-path entry-zone parse repair: plan

```
STATUS: implementing (priority row 9). The plan's steps 1 to 3, plus the code half of D573's F1 (`docs/tracker-intra-second-review.md`), which done criterion 6 depends on
LAST UPDATED: 2026-09-27T16:15Z, at the implementer's dispatch
DONE: worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-placement`, branch `placement-path`, cut from main at `ad6fca2a`. Pre-verified in scratch at `ad6fca2a` (scratch deleted): the mech shadow signal carries no path at red and a point zone 2000.0/2000.0 with both fixes; the LLM control holds at red (3372.0, 3373.0) and mutant M2 turns it to (3372.5, 3372.5); F1 scenarios A, B, C measured at red as ('ACTIVE', 2 samples, min 4449.0), ('PENDING_ENTRY', 2), ('ACTIVE', 3, max 4455.0) and at green as TERMINAL STOP_HIT (3, min 4446.5, terminal at the 2.0 s print), TERMINAL STOP_HIT (3), TERMINAL TARGET_LADDER_COMPLETE (4, max 4457.0); the O1 and S3 guards pass at red
NEXT: RUNNING, one Space Bunny leg (`opencode/space-bunny-free --variant max`) in that worktree at `ad6fca2a`, on `row9-brief.md` in the worktree root (untracked, with its commit messages `r9-msg-1.txt` to `r9-msg-4.txt`). Scope: four commits (red parse tests, green fallback, red F1 tests with the O1 and S3 guards, green status-gate move) and eight mutants. Output `<scratchpad>\r9-leg.log`, exit code `<scratchpad>\r9-leg.rc`, report `row9-report.md` in the worktree. What it left: `git -C <worktree> log --oneline ad6fca2a..HEAD`, four commits when done. Then this session: re-run the red checks and mutants, the full suite and ruff in the worktree, the Dnnn row (D1 to D5, the F1 fix, the restart residual below, and D573's trigger), merge to main, and the deploy to the operator
DECIDED: D1 point zone from signal["entry_price"] as the fallback inside _init_placement_path, prose parse kept first; D2 :3663 untouched (LLM-only, correct); D3 both producers keep working, prose-first then point; D4 no backfill in this task, a read-only replay study is a separate item; D5 no change to emission logic or Telegram, the dashboard Placement section becomes visible on mech cards; no prefactor; implementer at xhigh; one Dnnn row needed (highest seen D529). Added 2026-09-27, mine: the F1 fix moves the status gate below the sampler, so grid prints keep feeding a path that is not TERMINAL after production stops or closes the signal, which is the replay's model; the review's "replay comparison of terminal reasons" is read as the three off-grid tests asserting the terminal reason and extrema the replay reaches on the same tape, with the replay script unchanged. Review need check: needed, because the change reaches the running system; one review covers this row at merge
OPEN: (1) Residual, recorded not fixed: rehydration restores only ACTIVE signals, so an INVALIDATED signal whose path is not TERMINAL at a restart stays stranded. (2) The deploy needs the operator's go in words
```

Revision 1, 2026-09-07. Tree read at `55619e94` on `main`. The brief file said `022ad724` or later and the dispatch header said `5dc1f3b0`; `git rev-parse --short HEAD` answered `55619e94`, and every `file:line` below cites that revision. Anchor on the identifier when the numbers drift.

## 1. Goal and success criteria

**Goal.** A mech-produced LONG or SHORT signal leaves `generate_signal` with `signal["placement_path"]` attached, so the observer samples it and O9 of the weekly signal review can be answered from real rows. The LLM micro path keeps the range it parses today.

**Done and verified means all of these hold:**

1. Two new tests in `tests/ai/test_mech_candidate.py` fail at the red commit with `KeyError: 'placement_path'` and pass at the green commit, with no test file changed between the two commits.
2. The three mutants in Step 3 are each killed by one of the new tests, applied and reverted, and the kill list is in the green commit message body or the D row.
3. `$env:PYTHONPATH="src"; python -m pytest tests -q` green, `python -m ruff check --no-cache src scripts tests` clean, `python scripts/vale_changed.py` clean, all run from PowerShell with output shown.
4. A `Dnnn` row exists in `docs/work-inventory.md` for the call, carrying the rejected options in section 3.
5. After the deploy, the first constructed LONG or SHORT row with `generated_at` later than the deploy carries `payload ? 'placement_path'` = true, and inside its 60-minute horizon the stored path leaves `PENDING_ENTRY` (state `ACTIVE` or `TERMINAL`). Query in Step 6.
6. No stopped-out or closed signal is left with a live path. Expect 0 from `select count(*) from booksmart_data.signals where payload->>'status' in ('INVALIDATED','CLOSED') and payload ? 'placement_path' and payload->'placement_path'->>'state' <> 'TERMINAL'`. **This criterion exists because D573 activates a defect here**, and criterion 5 passes on the defective state: since D573 the tracker crosses stops and targets on every print while the sampler still takes the first print of each second, so production can stop or close a signal on a print the sampler never sees, after which the status gate stops the path being fed at all. This plan is what makes that reachable on every mech signal. Fix, root cause and the O1 test to land with it: `docs/tracker-intra-second-review.md` F1, and `tasks/tracker-intra-second-2026-09-18.md`.

## 2. Premises

One row, one claim, one label. All checks run 2026-09-07 against `55619e94`; DB queries against the live `booksmart` database, schema `booksmart_data` for `signals` and `public` for `trades`.

| # | claim | label | evidence | when |
|---|---|---|---|---|
| P1 | `_ENTRY_RE` matches only a line that begins `ENTRY ZONE:` followed by one price or a price range | mechanism | `src/booksmart/ai/orchestrator.py:193-196`: `^\s*ENTRY\s+ZONE\s*:\s*({_PRICE})(?:\s*[-–—]\s*({_PRICE}))?`, `re.IGNORECASE \| re.MULTILINE` | 2026-09-07 |
| P2 | `_reparse_entry_zone_bounds` returns `None` when no line matches, and that `None` is what makes `_init_placement_path` return without attaching a path | mechanism | `orchestrator.py:235-245` (`if not entry_matches: return None`), `:4078-4080` (`bounds = _reparse_entry_zone_bounds(raw_response or "")`, `if bounds is None: return`) | 2026-09-07 |
| P3 | On the mech path `raw_response` is the `<brief_directive>` block and nothing else | mechanism | `orchestrator.py:3501` and `:3510` set `raw_response` from `parsed_brief.raw`; `src/booksmart/signals/bias_tracker.py:316` sets `raw=block.group(0)` where `block` is the `<brief_directive>...</brief_directive>` match | 2026-09-07 |
| P4 | The brief's premise that mech `raw_response` also carries "the five-section canonical brief" is false on the stored rows: all 175 directive-shaped rows are 304 to 342 characters long and none contains a section header | measured | `select count(*), min(length(payload->>'raw_response')), max(length(payload->>'raw_response')), count(*) filter (where payload->>'raw_response' like '%KEY EVIDENCE%' or payload->>'raw_response' like '%## PRIMARY%') from booksmart_data.signals where payload->>'raw_response' like '<brief_directive>%'` -> `175 \| 304 \| 342 \| 0` | 2026-09-07 |
| P5 | The directive block renders no entry, stop or target field, so there is no entry to parse out of it | mechanism | `src/booksmart/ai/mech_directive.py:1085-1100` renders `regime`, `bias`, `conviction`, `primary_p`, `dimensions_aligned`, `invalidation`, `squeeze_watch`, `alternatives` and nothing priced | 2026-09-07 |
| P6 | The mech candidate's `entry_price` is the live context price at emission, rounded to 2 dp by the geometry pass | mechanism | `orchestrator.py:3585` `signal["entry_price"] = bias_tracker.current_price_from_context(context)`; `:3754-3759` fills it from context when `None`; `:3780` `signal["entry_price"] = round(float(entry), 2)` | 2026-09-07 |
| P7 | Every one of the 175 mech rows carries a numeric `entry_price` and a numeric `stop_loss` | measured | `select count(*) filter (where (payload->>'entry_price') is null), count(*) filter (where (payload->>'stop_loss') is null) from booksmart_data.signals where payload->>'raw_response' like '<brief_directive>%'` -> `0 \| 0` | 2026-09-07 |
| P8 | `SignalPathSampler.initialize` accepts `entry_zone_low == entry_zone_high` and returns `None` only when either bound is non-numeric or the type is not LONG/SHORT | mechanism | `src/booksmart/signals/path_metrics.py:142-153` (`if signal_type not in ("LONG","SHORT"): return None`; `try: low = float(...); high = float(...) except: return None`; `if low > high: low, high = high, low`) | 2026-09-07 |
| P9 | A point zone activates on an inclusive touch of that price or on a prior-to-current segment crossing it | mechanism | `path_metrics.py:419-434` `_activation_price`: `if low <= price <= high: return price`; then the segment-cross branch returns the bound crossed | 2026-09-07 |
| P10 | The second `_ENTRY_RE.finditer` site at `:3663` is inside `_extract_trade_plan`, whose only caller is `_parse_signal_response` | mechanism | grep `_extract_trade_plan` over `src/` returns the definition `:3645` and one call `:3629`; `:3663` is inside the definition | 2026-09-07 |
| P11 | `_parse_signal_response` runs only on the LLM micro branch, which the mech branch bypasses | mechanism | `orchestrator.py:1379` `mech_produced = self._mech_candidate_enabled and brief_producer == "mech"`; `:1395-1402` the mech branch builds `micro_result` from `signal["raw_response"]` and never calls the parser; `:1433` is the only `_parse_signal_response` call, on the non-mech branch | 2026-09-07 |
| P12 | The LLM micro path is still reachable in the shipped code when the mech flag is on: any `generate_signal` call whose `brief_producer` is not `"mech"` takes it | mechanism | `orchestrator.py:1379-1387` and `:1403-1433` | 2026-09-07 |
| P13 | `AI_MECH_CANDIDATE_ENABLED=true` is in the environment of all three product containers, and all three were created and started at `2026-09-07T06:29Z` | measured | `docker inspect booksmart-booksmart-1 booksmart-booksmart-es-1 booksmart-booksmart-nq-1 --format '{{.Name}} {{.Created}} {{.State.StartedAt}}'` plus `(docker inspect <c> \| ConvertFrom-Json).Config.Env \| ? { $_ -like 'AI_MECH_CANDIDATE_ENABLED*' }` -> `true` on each | 2026-09-07 |
| P14 | All three profiles set `archetype_construction: shadow` | mechanism | `config/profiles/gc.yaml:23`, `config/profiles/es-draft.yaml:26`, `config/profiles/nq-draft.yaml:26` | 2026-09-07 |
| P15 | The observer is armed exactly when the construction mode is not `legacy` and construction params are present; the sampler's tick comes from those params | mechanism | `orchestrator.py:491-498` | 2026-09-07 |
| P16 | Since 2026-08-14 every constructed row is directive-shaped, none carries an `ENTRY ZONE` line, and none carries a `placement_path` | measured | per-day query over `booksmart_data.signals` grouping `generated_at::date` by `raw_response like '<brief_directive>%'`, `raw_response ~* 'ENTRY ZONE'`, `payload ? 'placement_path'`: every day from 2026-08-14 shows directive rows > 0, entry-line rows 0, path rows 0 | 2026-09-07 |
| P17 | Exactly 27 rows carry a path; all are dated 2026-07-20 to 2026-08-04, all TERMINAL, none with equal zone bounds | measured | `select count(*), min(generated_at)::date, max(generated_at)::date, count(*) filter (where payload->'placement_path'->>'state'='TERMINAL'), count(*) filter (where (payload->'placement_path'->>'entry_zone_low')::float = (payload->'placement_path'->>'entry_zone_high')::float) from booksmart_data.signals where payload ? 'placement_path'` -> `27 \| 2026-07-20 \| 2026-08-04 \| 27 \| 0`; terminal reasons 13 STOP_HIT, 7 ENTRY_NOT_TOUCHED, 6 HORIZON_60M, 1 TARGET_LADDER_COMPLETE | 2026-09-07 |
| P18 | The observer worked end to end on the LLM producer: the 27 paths above are on rows whose `raw_response` carries an `ENTRY ZONE` line | measured | same query with `and payload->>'raw_response' ~* 'ENTRY ZONE'` -> 27 | 2026-09-07 |
| P19 | In `src/`, `placement_path` is read by the orchestrator, `path_metrics.py`, `main.py` (task start) and the WebSocket serializer passthrough, and by nothing else | measured | grep `placement_path` over `src/` returns files: `ai/orchestrator.py`, `signals/path_metrics.py`, `main.py:6599-6600`, `websocket/serializers.py:386-396` | 2026-09-07 |
| P20 | The Telegram signal formatter reads `entry_price`, `stop_loss`, `targets`, `bias_reasoning`/`raw_response` and `status`, and does not read `placement_path` | mechanism | `src/booksmart/telegram/formatters.py:589-606`; grep `placement_path` over `src/booksmart/telegram/` returns nothing | 2026-09-07 |
| P21 | The WebSocket serializer forwards `placement_path` verbatim when present and omits it when absent | mechanism | `src/booksmart/websocket/serializers.py:383-396` `_PASSTHROUGH_KEYS` includes `"placement_path"` and copies present keys only | 2026-09-07 |
| P22 | The frontend renders a Placement section only when the payload carries the key | mechanism | `frontend/src/features/intel/SignalBoard.tsx:155` and `:270`; `frontend/src/features/intel/PlacementSection.tsx:3` ("rendered ONLY when the signal payload carries a `placement_path`") | 2026-09-07 |
| P23 | The frontend's zone arithmetic is safe on a point zone: the zone is reduced to its midpoint, the R multiple guards a zero planned risk, and the excursion bar's entry anchor is activation price, then zone midpoint, then card entry | mechanism | `frontend/src/features/intel/placementPath.ts:102-106` (`entryZoneMid`), `:123-126` (`rMultiple` returns `null` when `plannedRisk` is 0), `PlacementSection.tsx:108` (`entry = view.activationPrice ?? entryZoneMid(view) ?? entryPrice`) | 2026-09-07 |
| P24 | A path is a function of post-emission samples: `initialize` writes the PENDING skeleton with null extrema, and every later field is written by `observe` from prints delivered through `check_signal_levels` | mechanism | `path_metrics.py:166-202` (skeleton), `:206-309` (`observe`), `orchestrator.py:3936-3980` (`check_signal_levels` -> `_sample_placement_path`) | 2026-09-07 |
| P25 | The replay harness reads zone bounds off the stored path and counts a pathless row as uncovered rather than reconstructing a zone | mechanism | `scripts/replay_signal_construction.py:588-597` (`_record_from_db_row` returns `None` when `payload.get("placement_path")` is missing, else reads `entry_zone_low`/`entry_zone_high` off it), `:433-439` (coverage counts) | 2026-09-07 |
| P26 | The harness treats the stored path's terminal fields as the authoritative outcome | mechanism | `scripts/replay_signal_construction.py:363` docstring: "The AUTHORITATIVE source is the payload placement_path.terminal_reason" | 2026-09-07 |
| P27 | Stored tape exists after every mech row: all 175 have at least one `public.trades` row in the hour after emission, and 161 have at least 54 of the 60 minutes | measured | join on `split_part(s.instrument, ':', 1) = t.instrument` and `t.time between s.generated_at and s.generated_at + interval '60 minutes'` -> `175 \| 175 \| 161` | 2026-09-07 |
| P28 | `public.trades.instrument` is the bare root (`GCZ6`, `ESU6`, `NQU6`) while `booksmart_data.signals.instrument` is mostly root:exchange (`GCZ6:COMEX`), so an unmapped join returns 0 | measured | the same join without `split_part` -> `175 \| 0 \| 0`; `select distinct instrument from public.trades` -> bare roots; the harness itself maps with `split_part` at `replay_signal_construction.py:88` and `:99` | 2026-09-07 |
| P29 | The only test on this behaviour pins the dark state: it asserts that `_reparse_entry_zone_bounds(signal["raw_response"])` is `None` on a mech signal | mechanism | `tests/ai/test_mech_candidate.py:719-745` | 2026-09-07 |
| P30 | No test exercises the `_init_placement_path` wiring on either producer | measured | grep `_init_placement_path\|_path_observer_active\|_path_sampler` over `tests/` returns only the docstring at `tests/ai/test_mech_candidate.py:724` | 2026-09-07 |
| P31 | `tests/signals/test_construction_wiring.py` already builds a shadow-mode orchestrator on the LLM path with a range entry line, so an LLM-path control needs no new harness | mechanism | `:43-51` `_LONG_SIGNAL` with `Entry Zone: 3372.0 - 3373.0`; `:131-161` `_orchestrator(*, construction_mode, construction_params=None, ...)` passing `archetype_construction_mode` and `construction_params`; `:199-201` a test calling `orch.generate_signal("GCM6")` | 2026-09-07 |
| P32 | `tests/ai/test_mech_candidate.py`'s `_orchestrator` helper passes no construction kwargs, so the observer is dark in every test there today | mechanism | `tests/ai/test_mech_candidate.py:65-80`; constructor defaults at `orchestrator.py:416-417` (`archetype_construction_mode: str = "legacy"`, `construction_params = None`) | 2026-09-07 |
| P33 | `_init_placement_path` runs inside `generate_signal` before the signal is returned, and the whole dict, including any `placement_path`, is what `save_signal` persists as `payload` | mechanism | `orchestrator.py:1758-1763` (call), `:1814` (`return signal`); `src/booksmart/signals/repository.py:54-62` (`payload=signal`); `src/booksmart/main.py:5804` (`_save_signal(signal)` in the `SignalGenerated` handler) | 2026-09-07 |
| P34 | The whole of `_init_placement_path` runs inside `try/except Exception`, so a fault in the fallback logs and never blocks emission | mechanism | `orchestrator.py:4077` `try:` ... `:4095-4099` `except Exception: logger.warning(...)` | 2026-09-07 |
| P35 | HEAD read this run is `55619e94` | measured | `git rev-parse --short HEAD` -> `55619e94` | 2026-09-07 |
| P36 | The highest allocated decision row is `**D529**` | measured | grep `^\| \*\*D5[0-9][0-9]\*\*` over `docs/work-inventory.md`, last hit D529 | 2026-09-07 |
| P37 | The Bash tool executed nothing this session | measured | `echo probe > <scratchpad>/bashprobe-k4m2.txt; ls -la <scratchpad>` returned empty; PowerShell `Test-Path` on that path -> `False` | 2026-09-07 |

## 3. Decisions

Each decision is locked. Rejected options are recorded with the reason so the next run does not re-propose them.

### D1. The entry zone on a mech signal is the structured `entry_price`, as a point zone with equal bounds

**Decision.** Inside `_init_placement_path`, when `_reparse_entry_zone_bounds` returns `None`, fall back to `(signal["entry_price"], signal["entry_price"])` and hand that to `sampler.initialize`, which already accepts equal bounds (P8) and already rejects a non-numeric one (so a signal with no `entry_price` still gets no path, with no new guard). Nothing is parsed out of the directive block.

**Why.** The mech producer carries no prose entry (P3, P4, P5) and does carry a structured one on every row (P6, P7). The design authority for the observer, `tasks/archetype-construction-build-sheet.md:320` (§1.11), already says a single price becomes equal bounds. The point is the price the trader was told to enter at (P20 prints `entry_price`), so the observer measures the entry the trader received. `initialize` writes the point back into the path as `entry_zone_low == entry_zone_high`, which the frontend handles (P23).

**Rejected.**

- *Build the entry-timing layer that D28/F6 named* (`docs/mech-sprint-decision-log.md:303-320`). That is a design change to what the trader receives (entries would move off the emission print) and is the operator's decision, not a repair. This plan makes O9 answerable; it does not pre-empt F6.
- *Teach `_ENTRY_RE` or `_reparse_entry_zone_bounds` to read the directive block.* There is nothing in the block to read (P5). Any zone produced that way would be invented by the regex, not declared by the producer.
- *Render an `ENTRY ZONE:` line into the mech `raw_response` so the old regex matches.* `raw_response` is persisted and is printed to the trader in the Telegram reasoning block (P20), so that changes delivery, and it uses prose as transport for a value that already exists as a field.
- *Widen the point to a tolerance band (entry plus or minus some ticks).* Invents a zone the producer did not declare and is a doctrine call about what counts as filled; the observer would then activate on prints the trader was never told were entries. Nobody asked for it.
- *Seed the path `ACTIVE` at emission (market-fill semantics).* Needs a sampler change and gives mech rows a different state model from the 27 LLM rows, so the two populations stop being comparable in the harness (P25, P26). The point zone reaches the same outcome whenever the print returns, and `ENTRY_NOT_TOUCHED` is the honest record when it does not.

### D2. The second `_ENTRY_RE` site at `:3663` is correct as written and is not touched

**Decision.** Leave `_extract_trade_plan` alone.

**Why.** It is reached only from `_parse_signal_response` (P10), which runs only on the LLM micro branch (P11), where the regex matches its own producer's render. It is not the same defect (the mech path never enters it) and not a different defect (it does what the LLM path needs). Touching it would be a change to LLM-path parsing with no failing case behind it.

**Rejected.** *Route the mech path through `_extract_trade_plan`.* The mech path sets `entry_price` itself (P6) and there is no entry line for the function to find (P5); it would write nothing and add a call with no effect.

### D3. Both producers keep working: prose parse first, point fallback second

**Decision.** The order inside `_init_placement_path` is unchanged for the LLM path: `_reparse_entry_zone_bounds` runs first and, when it returns a range, that range is used. The point fallback runs only when the parse returns `None`.

**Why.** The LLM micro path is still reachable in the shipped code (P12) and its 27 rows prove the observer's range semantics on that producer (P17, P18). Keeping the parse first costs one `if` and keeps every existing row comparable with new LLM rows should the producer come back. The fallback also covers an LLM response whose entry line failed to parse but whose geometry pass filled `entry_price` from context (`orchestrator.py:3754-3759`, `:3780`), which today gets no path either.

**Rejected.**

- *Point zone for both producers, delete the prose parse.* Drops the range on a reachable path and orphans `_reparse_entry_zone_bounds`, whose doc at `:228` ties it to `_extract_trade_plan`'s pre-header rule. More deletion, less information, no requirement asking for it.
- *Branch on `signal["ai_provider"] == "mech"`.* A second condition that must be kept in sync with `:1379`, and it misses the LLM-parse-failed case above. The `None` check needs no knowledge of the producer.

### D4. Backfill is out of scope for this task; a read-only replay study is a separate item

**Decision.** No existing row is modified. The plan does not write a `placement_path` into any stored `payload`.

**Why, and each reason is a premise row.** A path is built from post-emission samples, not from a parse (P24), so "backfill" here means a replay, not a re-parse of `raw_response`. The instrument that already exists for a replay, `scripts/replay_signal_construction.py`, treats a pathless row as uncovered and takes the stored path's terminal fields as authoritative (P25, P26); a replay-derived path written into `signals.payload` would then read as live telemetry to the harness and to the dashboard (P21, P22), with nothing in the row saying it was reconstructed. Writing 175 rows of the live signals table is also an irreversible data operation on a table three sessions share.

**What the measurement says about the follow-on, so it is not re-derived.** Tape coverage does not block a study: all 175 mech rows have stored trades in the following hour and 161 have at least 90% of the minutes (P27). Note the instrument-spelling mismatch (P28) or the join returns zero and reads as an outage. The right shape for that item is a harness-side change that synthesises the point zone for pathless mech rows *in its own report*, never touching `signals`. That is a separate task with its own plan; it is recorded here so the next run does not re-propose an in-place backfill.

**Rejected.** *Backfill `placement_path` in place from a replay.* Reasons above (P24, P25, P26). *Backfill only `entry_zone_low/high` into the payload without a path.* The frontend and the harness key on the whole `placement_path` object (P22, P25); a half-object is a third shape nobody reads.

### D5. What the trader receives does not change; the dashboard Placement section becomes visible on mech cards

**Decision.** No change to emission logic, geometry, or Telegram. The one visible effect is on the WebSocket wire and the dashboard, and it is the surface as designed.

**Why, stated loudly as the brief asked.** `placement_path` is read by nothing that decides whether or what to emit (P19); the Telegram formatter does not read it (P20). So the Telegram message a trader receives is byte-for-byte what it is today. The WebSocket serializer forwards the key when present (P21), and the frontend renders a Placement section only then (P22); today that section never appears on a mech card, and after the deploy it will, showing `PENDING_ENTRY` at emission and the excursion figures as the path samples. That is the P15 surface as shipped and tested (`frontend/src/features/intel/SignalBoard.placement.test.tsx`), and it rendered for the 27 LLM-era rows. It is not a new design and needs no operator ruling, but the operator should know it will start appearing. The point zone renders as a midpoint with guarded ratios (P23).

**Rejected.** *Gate the fallback behind a new flag so the section stays hidden until reviewed.* Configurability nobody asked for, and the observer is already gated by `archetype_construction` (P14, P15), which is the operator's existing switch for exactly this.

### D6. No prefactor; implementer runs at `xhigh`

No code moves before the behaviour fits: the change is a fallback branch inside one function. The edit sits inside `generate_signal`'s emission block (P33), and the payload it adds rides the WebSocket wire (P21), so the implementer runs at `xhigh` per the brief's escalation rule. The `try/except` around the function (P34) bounds the failure mode to "no path, one warning", which is today's behaviour.

## 4. Steps

All shell work from PowerShell (P37). Run `$env:PYTHONPATH="src"` in each PowerShell call that runs pytest.

### Step 1 (red): tests only, one commit

Files: `tests/ai/test_mech_candidate.py`, `tests/signals/test_construction_wiring.py`. No source change.

1a. In `tests/ai/test_mech_candidate.py`, extend the `_orchestrator` helper (`:65-80`) with two keyword-only passthroughs, `archetype_construction_mode: str = "legacy"` and `construction_params=None`, forwarded to `SignalOrchestrator(...)`. Existing callers are unchanged. Import `GC` from `booksmart.signals.construction_params` (the module-level locked params; `tests/signals/test_construction_wiring.py:19-25` shows the import used there, copy that form).

1b. Add `test_a_mechanical_candidate_arms_the_placement_observer_on_its_entry_price` (unmarked, so small, in memory via the file's `_init_bd` fixture, which is the file's existing convention). Arrange as `test_a_candidate_is_produced_with_the_llm_chain_dead` (`:161-193`) does, with `_orchestrator(mech_candidate_enabled=True, archetype_construction_mode="shadow", construction_params=GC)`, the same `_brief(...)`, `_ctx()` and `asyncio.run(o.generate_signal(..., brief_producer="mech"))`. Assert through the seam, on the returned dict:
   - `signal["placement_path"]["state"] == "PENDING_ENTRY"`
   - `signal["placement_path"]["entry_zone_low"] == signal["entry_price"]` and `entry_zone_high == signal["entry_price"]`
   - `signal["placement_path"]["planned_risk_points"] == pytest.approx(abs(signal["entry_price"] - signal["stop_loss"]))`
   - the `planned_price` of each entry in `signal["placement_path"]["target_crosses"]` equals the `price` of `signal["targets"]` in order.
   Failure at red: `KeyError: 'placement_path'`.

1c. Add `test_the_point_zone_is_the_signals_entry_price_not_the_emission_print`, small, no DB. Arrange a signal dict with `signal_type="LONG"`, `entry_price=2000.0`, `stop_loss=1997.0`, `targets=[{"price": 2003.0, "label": "T1"}]`, `raw_response="<brief_directive>\nbias: LONG\n</brief_directive>"`. Build `o = _orchestrator(mech_candidate_enabled=True, archetype_construction_mode="shadow", construction_params=GC)`. Call `o._init_placement_path(signal, signal["raw_response"], datetime(2026, 9, 7, 12, 0, tzinfo=timezone.utc), emission_price=1999.0)`. Calling the private method is an arrange, which the hygiene rule permits; the asserts read the returned payload only: `signal["placement_path"]["entry_zone_low"] == 2000.0`, `entry_zone_high == 2000.0`, `emission_price == 1999.0`. This is the discriminator for mutant M3 below, because on the `generate_signal` seam `entry_price` and `emission_price` come from the same context read (P6) and cannot be told apart. Failure at red: `KeyError: 'placement_path'`.

1d. Rename `test_the_placement_observer_is_dark_for_a_mechanical_candidate` (`:719`) to `test_the_prose_entry_parse_finds_no_zone_in_a_mechanical_directive` and rewrite its docstring to say the parse returns `None` on the directive and the point fallback is pinned by 1b and 1c. Its assertions do not change; they remain true after the fix and are what proves the fallback is reached.

1e. In `tests/signals/test_construction_wiring.py`, add a control, `test_the_llm_path_keeps_its_parsed_entry_range`, async, using `bd_session` as its neighbours do, `_orchestrator(construction_mode="shadow", construction_params=_gc_params(), ctx={"delta": {"last_price": 3373.0}})`, `await orch.generate_signal("GCM6")`, asserting `signal["placement_path"]["entry_zone_low"] == 3372.0` and `entry_zone_high == 3373.0`. This test is green before and after (P31, P18); it is the control that D3's ordering holds and the discriminator for mutant M2.

-> verify: `python -m pytest tests/ai/test_mech_candidate.py tests/signals/test_construction_wiring.py -q` shows exactly two failures (1b, 1c) each on `KeyError: 'placement_path'`, and 1d and 1e pass. `python -m ruff check --no-cache tests/ai/test_mech_candidate.py tests/signals/test_construction_wiring.py` clean. Commit the two test files only: `git commit --only -- tests/ai/test_mech_candidate.py tests/signals/test_construction_wiring.py` (never `git add -A`, never stash: three sessions share the tree). `scripts/test_hygiene.py` runs off the pre-commit hook and must pass without a `# hygiene:` pragma; 1c's private call is an arrange, not an assert.

### Step 2 (green): source only, one commit

File: `src/booksmart/ai/orchestrator.py`, function `_init_placement_path` (`:4060-4099`).

2a. Replace `:4078-4081`

```python
bounds = _reparse_entry_zone_bounds(raw_response or "")
if bounds is None:
    return
low, high = bounds
```

with

```python
bounds = _reparse_entry_zone_bounds(raw_response or "")
if bounds is None:
    entry = signal.get("entry_price")
    bounds = (entry, entry)
low, high = bounds
```

`sampler.initialize` at `:4082-4091` already receives `low`, `high` and returns `None` on a non-numeric bound (P8), so a signal with no `entry_price` still ends with no path and no new guard is needed.

2b. Update the docstring of `_init_placement_path` (`:4064-4072`) to say: a parsed `ENTRY ZONE` range is used when present (LLM render); otherwise the structured `entry_price` becomes a point zone with equal bounds (mech render, which carries no entry line). Keep it inside the 15-line docstring cap. Update the sentence at `:231` in `_reparse_entry_zone_bounds`'s docstring, "Returns `None` when no entry line parses (no observer is then attached)", to "Returns `None` when no entry line parses; the caller then falls back to the structured entry price". No other comment; the D row carries the record.

2c. No emoji, no history in the docstring, no comment block over 3 lines.

-> verify: `python -m pytest tests/ai/test_mech_candidate.py tests/signals/test_construction_wiring.py -q` all green. Commit `src/booksmart/ai/orchestrator.py` only, then run Step 3.

### Step 3 (pin the defect): mutations, applied, killed, reverted, after the green commit lands

⚠️ **Caller's correction, 2026-09-07.** This heading read "before the green commit lands" as delivered, which contradicts the ordering the step's own body recommends two lines down and which the body is right about. Mutating an uncommitted fix means `git checkout --` deletes the fix rather than the mutant, so the green is committed first and the mutants are applied on top of it. Step 2's verify line is corrected to match. Nothing else in the step changes.

Each mutant is applied to the working copy of `orchestrator.py`, the two test files run, the killing test named, and the mutant reverted with `git checkout -- src/booksmart/ai/orchestrator.py` **only if the fix is already committed**; while the fix is uncommitted, revert by re-applying the edit, because a checkout deletes the fix (this repo's own recorded trap). Recommended order: commit the green fix first, then mutate, then record the kills in the D row.

- M1: replace the fallback with `return` (restore the dark behaviour). Expect 1b and 1c to fail.
- M2: swap the order, point zone first: `entry = signal.get("entry_price"); bounds = (entry, entry)` unconditionally, ignoring the parse. Expect 1e to fail (LLM range lost, bounds become the midpoint 3372.5 from `_extract_trade_plan`'s `entry_price`).
- M3: use `emission_price` instead of `signal.get("entry_price")` in the fallback. Expect 1c to fail (zone 1999.0, not 2000.0).

-> verify: three applied, three killed by a named test, three reverted, tree diff empty against the green commit (`git diff --stat -- src/booksmart/ai/orchestrator.py` empty).

### Step 4 (gates): full suite, lint, prose

-> verify, all from PowerShell with output shown:
- `$env:PYTHONPATH="src"; python -m pytest tests -q` green.
- `python -m ruff check --no-cache src scripts tests` clean.
- `python scripts/vale_changed.py` clean (it covers the D row's prose in Step 5; run it after Step 5's edit as well).

### Step 5 (record): one `Dnnn` row, one commit

Allocate the next number in `docs/work-inventory.md` immediately before the `Edit`, and nowhere else (highest seen this run is D529, P36; recount at allocation time). The row carries: the defect (parse reads for a render the mech producer does not emit), the fix (point zone from `entry_price`, prose-first), the five decisions above with their rejected options, the three mutants and their killers, and the O9 consequence: on mech rows `ENTRY_NOT_TOUCHED` means "price never returned to the emission print inside the horizon", not "no trade", and the O9 re-audit must run `--since` the deploy so the pathless rows before it are read as uncovered rather than as failures. Also record that the deploy-window signals that rehydrate `ACTIVE` across the recreate stay pathless (Risks R2).

-> verify: `python scripts/vale_changed.py` clean; commit `docs/work-inventory.md` only.

### Step 6 (deploy and observe): the change is in `src/`, so it ships on an image rebuild

`src/` is copied into the image (`Dockerfile:15`), not mounted, so nothing is live until `scripts/deploy.ps1` rebuilds and recreates. Nothing under `config/`, `skills/`, `frontend/dist`, `deploy/` or `.env.prod` is touched by this plan, so no live-mount ordering check applies; still run the cheap staged-`.env.prod` discriminator before the recreate, names only, per AGENTS.md: `(Get-Item .env.prod).LastWriteTimeUtc` against `docker inspect <c> --format '{{.Created}}'` for the five `env_file` services. If the file is older than every container, nothing is staged.

Timing is the caller's: a build costs host memory and a build is what bounced the engine mid-RTH on 2026-08-18, so read `Memory\Available MBytes` first and prefer a closed market. The classifier may refuse `deploy.ps1`; that is retryable, count the attempts and report the count, and do not read a refusal after a grant as the grant failing.

-> verify, after the first constructed LONG or SHORT row lands (not on the Labor Day tape; an absence on 2026-09-07 is not a fault):

```
select id, instrument, signal_type, generated_at,
       payload ? 'placement_path' as has_path,
       payload->'placement_path'->>'state' as state,
       payload->'placement_path'->>'entry_zone_low' as zl,
       payload->'placement_path'->>'entry_zone_high' as zh,
       payload->>'entry_price' as entry
from booksmart_data.signals
where generated_at > '<deploy time UTC>' and signal_type in ('LONG','SHORT')
order by generated_at desc limit 5;
```

Pass: `has_path` true, `zl == zh == entry`, `state` `PENDING_ENTRY` on the first read and `ACTIVE` or `TERMINAL` within 60 minutes of `generated_at` (the flush loop writes every 60 s, `orchestrator.py:4131-4151`). Then O9 can be re-run with `scripts/replay_signal_construction.py --since <deploy time>`.

## 5. Risks and escalation

**Implementer runs at `xhigh`.** The edit is inside `generate_signal`'s emission block (P33) and the payload it adds is forwarded on the WebSocket wire to the dashboard (P21). No schema migration, no concurrency change, no irreversible data operation is planned.

- R1. *Bash is dead this session (P37).* A gate run through Bash returns empty, which is what a pass looks like. Run every gate from PowerShell, and if Bash is used at all, probe it first with a file write and a `Test-Path`.
- R2. *Signals `ACTIVE` across the recreate stay pathless.* `_init_placement_path` runs at emission only; a row rehydrated from the DB after the restart has no path and gets none. Bounded to the signals open at deploy time; recorded in the D row, not fixed here.
- R3. *`ENTRY_NOT_TOUCHED` semantics on a point zone.* A gap away from the emission print that never returns ends as `ENTRY_NOT_TOUCHED` (P9, P24). That is the honest record for a limit at the print, and the D row says how O9 reads it. It is not an argument for a tolerance band (D1 rejected).
- R4. *The dashboard Placement section starts appearing on mech cards (D5).* Not a decision this plan takes, but the operator should expect it. Telegram is unchanged (P20).
- R5. *Mutant M3 is equivalent on the `generate_signal` seam.* `entry_price` and `emission_price` are the same context read there (P6); 1c is the discriminator and must stay a direct call with distinct values. If a future refactor moves `emission_price` off the context read, 1c is the test that notices.
- R6. *The `_orchestrator` helper edit in 1a is an arrange change, not an assert change*, so it is not change-detector evidence under the prefactor rule; no prefactor exists here anyway (D6).
- R7. *Deploy refusal by the classifier.* Retryable; count and report. If it cannot run, the plan is complete through Step 5 and the deploy is handed to the caller with the Step 6 query, finished but unapplied.
- R8. *STOP conditions.* None fires: no logic is deleted, `BaseFeed`/`BaseOptionsFeed` are untouched, no Rithmic path in Python, no `.env` write. The brief's "repair, not deletion" constraint holds: `_ENTRY_RE`, `_reparse_entry_zone_bounds` and `_extract_trade_plan` all stay.
- R9. *The brief's premise about `raw_response` carrying the canonical brief is false (P4).* It does not change the design (there is still no entry line), but the D row and any reviewer should not repeat it.

## Working notes

Established this run, each with its anchor. Nothing here is a decision; the decisions are in section 3.

- `_ENTRY_RE` is `orchestrator.py:193-196`, matching `^\s*ENTRY\s+ZONE\s*:\s*<price>[ - <price>]`, multiline. `_reparse_entry_zone_bounds` is `:223-245`: pre-`Targets:` region, last match, `(min, max)`, `None` on no match.
- Second call site `:3663` is inside `_extract_trade_plan` (`:3645-3675`), which writes `signal["entry_price"]` as the midpoint. Its only caller is `_parse_signal_response` at `:3629` (grep over `src/` confirmed one call), which is the LLM micro path (`:1433`). The mech path never enters it: `_build_mech_candidate` (`:3478-3593`) is "the mechanical counterpart of `_parse_signal_response`" and sets `entry_price` itself at `:3585` from `bias_tracker.current_price_from_context(context)`; `_apply_mechanical_geometry` (`:3723-3821`) fills entry from context when `None` (`:3754-3759`) and rounds to 2 dp (`:3780`).
- On the mech path `raw_response` is `parsed_brief.raw` (`:3501`, `:3510`), and `parse_brief_directive` sets `raw=block.group(0)` (`bias_tracker.py:316`), so it is the `<brief_directive>` block alone. Measured on the 175 stored mech rows: length 304 to 342, none with `KEY EVIDENCE` or `## PRIMARY`. The brief's "plus the five-section canonical brief" is wrong; the design does not depend on it. `response_text = micro_result.content = signal["raw_response"]` (`:1396`, `:1402`), stored at `:1707`.
- `_init_placement_path` (`:4060-4099`) is called at `:1761-1763` behind `self._path_observer_active`, which is `archetype_construction_mode != "legacy" and construction_params is not None` (`:491-493`); `_path_sampler = SignalPathSampler(construction_params.tick)` (`:494-498`). It passes `entry_price=signal.get("entry_price")`, `stop`, `targets` into `sampler.initialize` (`:4082-4091`). Whole body in `try/except Exception` (`:4077`, `:4095-4099`). `generate_signal` returns at `:1814`. Constructor kwargs `:416-417`, `mech_candidate_enabled` `:428`.
- `SignalPathSampler.initialize` (`path_metrics.py:126-202`) accepts `entry_zone_low == entry_zone_high` and returns `None` only if either is non-numeric or the type is not LONG/SHORT (`:142-153`). `_activation_price` (`:419-434`) activates on inclusive touch or a prior-to-current segment cross, so a point zone activates on a touch or a cross of that price.
- Sampling seam: `check_signal_levels` (`:3936-3980`) calls `_sample_placement_path` before the stop-first logic; persistence via `_persist_signal_mutation` -> `update_signal_payload` (`repository.py:70`); 60 s flush loop `:4131-4151`, started in `main.py:6600`. `save_signal` persists the dict as `payload` (`repository.py:54-62`), called from `main.py:5804` on `SignalGenerated`.
- Consumers of `placement_path` in `src/`: orchestrator, `path_metrics.py`, `main.py:6599-6600` (comment plus task), and `websocket/serializers.py:386-396` (`_PASSTHROUGH_KEYS`, forwarded verbatim when present). Nothing in `telegram/` reads it (`formatters.py:589-606` reads `entry_price`, `stop_loss`, `targets`, `bias_reasoning`, `raw_response`, `status`). Frontend renders it: `frontend/src/features/intel/SignalBoard.tsx:155,270` and `PlacementSection.tsx:3` show a Placement section ONLY when the key is present; `placementPath.ts:102-106` `entryZoneMid` is a midpoint, `:123-126` `rMultiple` guards zero risk, `PlacementSection.tsx:108` entry anchor is activation, then zone mid, then card entry. No division by zone width found in either file. `SignalBoard.placement.test.tsx:124` fixtures a PENDING_ENTRY path with a range zone.
- Existing test pinning the dark state: `tests/ai/test_mech_candidate.py:719-745`, `test_the_placement_observer_is_dark_for_a_mechanical_candidate` (F15). It asserts `_reparse_entry_zone_bounds(signal["raw_response"]) is None`, `"Entry" not in signal["raw_response"]`, and the micro-text control `(1999.5, 2000.5)`. No test in `tests/` exercises `_init_placement_path` or `_path_sampler` wiring (grep returned only that docstring). Helpers in that file: `_orchestrator(*, mech_candidate_enabled=True)` `:65-80` with no construction kwargs, `_llm_call_recorder` `:83-108`, `_brief(...)` `:111-124`, `_ctx(last_price=2000.0, *, levels=True)` `:142-150` (`{"instrument": "GCZ6:COMEX", "delta": {"last_price": ...}}` plus VA at three ticks either side), `_init_bd` fixture `:156-158`, goal test `:161-193` using `asyncio.run(o.generate_signal("GCZ6:COMEX", macro_brief_override=(parsed.raw, parsed), ctx_override=_ctx(), brief_producer="mech"))` and asserting `entry_price == 2000.0`.
- LLM-path shadow harness: `tests/signals/test_construction_wiring.py:1-260`, `_LONG_SIGNAL` (`:43-51`, `Entry Zone: 3372.0 - 3373.0`), `_gc_params()`, `_VP_LEVELS`, `_orchestrator(*, construction_mode, construction_params=None, emission_mode="shadow", ctx=None, responses=None)` (`:131-161`), async tests with `bd_session` (`tests/conftest.py:79-90`, in-process `sqlite+aiosqlite://`), `orch.generate_signal("GCM6")` (`:199-201`), ctx `{"delta": {"last_price": 3373.0}}`.
- Prior record (Phase 0): `docs/mech-sprint-decision-log.md:303-320` D28 records F15 with the cause F6, "no entry-timing layer replaced the micro ... real design work, out of scope for a fix pass". `tasks/signal-options-2026-09-06.md:429-489` is the O9 audit (76 rows, 0 with a path, 0 with an entry line). `tasks/signal-council-2026-09-05.md:337-338` left "why `_reparse_entry_zone_bounds` never parses the mech render" open. `tasks/archetype-construction-build-sheet.md:316-349` (§1.11) says "single price -> equal bounds". `tasks/plan4-commit-review-log.md:25-44` notes `check_confirmation` as an uncalled INVALIDATION producer that would strand a path (unchanged by this plan). `docs/work-inventory.md` rows D462, D496, D508 mention the observer; highest allocated row seen this run `**D529**`.
- Production state: `AI_MECH_CANDIDATE_ENABLED=true` on all three product containers, all created and started `2026-09-07T06:29Z`; `archetype_construction: shadow` in `config/profiles/gc.yaml:23`, `es-draft.yaml:26`, `nq-draft.yaml:26`. `config.py:307` `mech_candidate_enabled  # env: AI_MECH_CANDIDATE_ENABLED`.
- DB, `booksmart_data.signals` (columns: id, instrument, signal_type, confidence, trigger, signal_code, payload jsonb, generated_at; `raw_response` lives in `payload`, so `payload->>'raw_response'`). Whole table 2026-09-07: 489 rows, all directional; 262 with an ENTRY ZONE line, 175 with `<brief_directive>`, 43 NULL raw, **27 with `placement_path`** (all 2026-07-20 to 2026-08-04, all TERMINAL: 13 STOP_HIT, 7 ENTRY_NOT_TOUCHED, 6 HORIZON_60M, 1 TARGET_LADDER_COMPLETE, none with equal bounds). From 2026-08-14 every non-EP row is directive-shaped and none has a path. All 175 mech rows have `entry_price` and `stop_loss`.
- Newest three constructed rows (489, 488, 487): `ai_provider=mech`, `entry_price` set (4479.8, 29520.75, 29526.75), `stop_loss` set, three mechanical targets, `raw_response` begins `<brief_directive>`, no `placement_path` key.
- Tape after mech rows: joining `public.trades` on `split_part(s.instrument, ':', 1) = t.instrument` gives 175 of 175 with any trade in the following hour and 161 of 175 with at least 54 of 60 minutes. Without the mapping the join returns 0 of 175, because `trades.instrument` is the bare root and `signals.instrument` is mostly root:exchange. The harness maps the same way (`replay_signal_construction.py:88`, `:99`); it reads bounds off the stored path (`:588-597`), counts pathless rows as uncovered (`:433-439`), treats stored terminal fields as authoritative (`:363`), reads `BOOKSMART_RO_URL` (`:58`), and has `--since` (`:804`, `:828`).

Ruled out:
- "The second `_ENTRY_RE` site is the same defect": no. It is only reached on the LLM path, where the regex matches its own producer. Left alone (D2).
- "Mech `raw_response` carries the canonical brief too": no, measured (P4). It is the directive block alone.
- "Tape gaps make a replay study infeasible": no, measured (P27). The study is out of scope for other reasons (D4), not for that one.
- "The frontend cannot render a point zone": no, read (P23). Midpoint and guarded ratios.
