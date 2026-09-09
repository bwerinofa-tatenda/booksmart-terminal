REJECT — 9 blockers, 8 majors, 6 minors.

Blind Codex council leg. Reviewed revision 4 at **a88d3f22b24f4da16b2c151b3bedf89de4176396**. Every repository citation below resolves against that commit, including citations to the prior review. No other second-review report was opened. Findings only; no fixes, migrations, tests, settings changes, or commits performed. This report is the only file written by this leg.

## Blockers

### B1. The accepted expiry blast-radius correction was not applied at all

`tasks/mech-calendar-plan-2026-09-08.md:495` still instructs **"Then fix the two assertions this breaks"** and names only the monthly-candidates test. Its verify result still requires **"no other test in `tests/options` changed state"** at line 514. The files list at line 445 still omits both walltime and equity-resolution tests. The complete step is byte-for-byte unchanged from revision 3.

This is contradicted by the pinned assertions themselves: `tests/options/test_rithmic_feed.py:213` expects the third Friday and line 222 expects 2026-04-17 from the ADV parser; `tests/options/test_equity_expiry_resolution.py:110` expects 2026-06-19 17:30 UTC; `tests/options/test_expiry_walltime.py:68` expects the same June date. The delegated calendar returns **2026-03-26 for J, 2026-05-26 for M, and 2026-09-24 for V**, independently executed in memory against the pinned calendar. The five-test/four-file finding was already accepted at `tasks/mech-calendar-plan-review-2026-09-08.md:39` and line 218.

Evidence: G-B1, the step comparison in V1, pinned assertion grep in V3, and calendar execution V2. A literal implementer cannot achieve the step's promised green state with its authorized edits. The correction needed is the already-adjudicated five-test contract, including the two datetime expectations and the contradictory test name; this is not new scope.

### B2. The holiday step still contradicts the adjudicated unknown-time decision and cannot produce its test input

`tasks/mech-calendar-plan-2026-09-08.md:398` says the early-close time is unknown. But the normative step says **"`EARLY_CLOSE` carries a local close time"** at line 549, and its test requires **"a non-`None` local time"** at line 555. It still forbids changing the generator's date set at line 590. Executing `_get_us_holidays(2026)` from the pinned source returned `set`, ten dates, and **2026-11-27 absent**. Its one caller remains `_is_business_day`, despite the step's "two callers" at line 565.

The other half of accepted B2 is also only annotated: P34a says **"Step 2 therefore EXTENDS a live table"** at line 232, but step 2's files and implementation at lines 534 and 563 never touch `products/cme_holidays.py` or connect the existing `CME_HOLIDAY_NAMES` bindings. The existing table and all three bindings are present (`src/booksmart/products/cme_holidays.py:24`, `src/booksmart/products/gc.py:62`, `src/booksmart/products/es.py:79`, `src/booksmart/products/nq.py:77`).

There is a further unresolved ordinary-day contract: an unnamed date is UNKNOWN, explicitly not ordinary, at plan line 556; step 8 expects ordinary-day calendar facts at line 1076 and known cash close without a ledger at line 1086. No rule distinguishes an ordinary date within verified coverage from an unverified exception, nor says which runtime caller invokes the range validator and horizon warning. Merely returning a horizon from a unit-test helper does not gate production calendar calculations.

Evidence: G-B2, V1 (step 2 unchanged), V2, V3. This remains the same mutually exclusive test/implementation contract, now also in direct conflict with decision 3.18.

### B3. The forbidden OI share is still mandated in steps 3 and 7

Step 3 requires, **per block**, **"the block's share of total open interest across all blocks"** (`tasks/mech-calendar-plan-2026-09-08.md:617`), while line 626 forbids exposing 0DTE OI share. Its unchanged test at line 639 does not define how to distinguish the prohibited value from a generic `oi_share`.

The inserted step 6 correctly says **"`oi_share` lives on `largest` and NOWHERE ELSE"** at line 865. That statement does not repair step 3's earlier output contract, and step 7 again requires **"`oi_share is None` on every block"** at line 999. A model following steps literally must either expose the forbidden value in an independently shipping step, rewrite earlier types/tests without instructions, or retain a field that step 6 forbids. Step 7's test also cannot assert a share on `largest` after its own rule has set `largest=None`.

Evidence: G-B4 and V1 (step 3 unchanged). Accepted prior B4 is ANNOTATED, not consistently applied. The front tiebreak was added, but the type and tests still disagree.

### B4. Step 6 places an async repository dependency inside a worker that explicitly forbids it

The new location is **"In the engine, in `OptionsEngine._run_pipeline_blocking`, after step 5's ledger call"** (`tasks/mech-calendar-plan-2026-09-08.md:800`). The step then calls for a repository baseline read at line 879, without a loop-side load/pass contract.

The pinned method says **"must stay fully synchronous and must not touch loop-side state OR the async repository"** (`src/booksmart/options/engine.py:1202`). Both entry paths already load OI history on the event loop and pass the result into `asyncio.to_thread`: lines 186–201 and 1304–1320. The repository methods are async (`src/booksmart/options/repository.py:159`, line 206). The author’s premise that the engine holds a repository handle is true; the inference that this worker can use it is false.

A literal async call here returns a coroutine, while an invented `asyncio.run`/second loop breaches the repository's existing ownership constraint. Also, `records` belongs to `_calculate_from_chain` (`src/booksmart/options/engine.py:452`), not `_run_pipeline_blocking`; the latter receives only its returned snapshot at line 1216. How the pure derivation gets the necessary inputs is unstated.

Evidence: pinned reads in V4 and async-method grep in V3. Keeping ownership in the engine is the adjudicated decision; this finding does not reopen that decision. The plan must specify the engine's actual async-to-worker handoff and both call sites. None of step 6's pure/repository tests reaches that handoff.

### B5. The baseline has no executable query or complete sampling contract, and its cited measurement cannot support the claimed guarantee

P39 cites **"the baseline query in 6.1"** (`tasks/mech-calendar-plan-2026-09-08.md:239`); criterion 7 refers to **"6.1's query"** at line 154. Section 6.1 contains a prose description and aggregate table, **no query**. The pinned section contains no SELECT/FROM/WHERE/WITH query tokens (V1). No snapshot window, session-date rule, or reproducible list of sampled snapshots accompanies its counts.

The runtime read at lines 879–887 leaves decisions that change the answer:

- Which table provides the historical blocks? Old snapshots have no ledger and step 4 forbids backfill (line 713). Strike rows lack root (`src/booksmart/core/booksmart_data_models.py:468`), while today's front is keyed by root. A date-aggregated historical numerator is not automatically comparable with a single-root current numerator.
- What defines a session and its timezone? Sunday-evening rows are explicitly in the sample at plan line 841, but the intended session is never identified. UTC date, exchange session date, and cash date are different grouping rules.
- How close must the nearest snapshot be? There is no maximum distance, tie rule, DST rule, or missing-clock-match outcome. A lone nighttime snapshot with enough rows and positive volume satisfies the written rules for a daytime baseline.
- Are the current session and snapshots at/after the reference excluded? The operational bullets do not say so. The inherited adjudication explicitly says **"20 prior sessions"** (`docs/mech-calendar/2026-09-07/adjudication.md:42`); implementing only step 6's bullets can include today's own accumulating volume in its denominator or admit future history during replay.
- What happens when the current front is absent, stale, already settled, or a one-row stub? Eligibility constrains historical sessions only. The front fields are mandatory in step 6 despite step 3's legal empty ledger.

The statistical claim also exceeds the observation. One clock-selected sample split by DTE cannot establish **"dominated by days to expiry, not by time of day"** (plan line 1456). The only DTE-2 observation is 439; the DTE-3 observations include 4,278, within the stated 0DTE range 1,193–8,193. Counts of eligible sessions measure pool availability, not the fraction of volume variation explained by DTE versus clock. The ≥20-row cutoff's bimodality and the 90-day coverage rationale are additional load-bearing measurements outside the premises table (lines 838 and 885).

Evidence: G-B3, V1, pinned strike schema in V3. Live remeasurement was unavailable because Docker access was denied (V8), so **the numeric counts are unverified, not refuted**. DTE matching and an explicit unavailable result are coherent decisions; the nonexistent query, sampling gaps, and stronger factual claims are the blockers.

### B6. Accepted model prose can replace the parsed directive without changing the appended machine block

The plan accepts prose after only digit, placeholder, structured-state, and structured-lean checks (`tasks/mech-calendar-plan-2026-09-08.md:1239`). It then puts that prose **before** the verbatim directive block (line 1330). It never rejects directive markup or changes the parser boundary.

The existing override parses the entire concatenated content (`src/booksmart/ai/orchestrator.py:2176`, line 2181). Its parser selects the **first** `<brief_directive>` using `.search` (`src/booksmart/signals/bias_tracker.py:270`, line 302).

With matching structured state and lean, the following prose contains no digit or placeholder and passes all four specified checks:

```text
<brief_directive>bias: SHORT</brief_directive>
```

The actual pinned parser then returns `malformed=True` despite a valid LONG machine block appended after it. With an allowed numeric placeholder, it can instead return a valid opposite directive:

```text
<brief_directive>
regime: TRENDING
bias: SHORT
conviction: STRONG
primary_p: [[primary_p]]
</brief_directive>
```

The bound value `primary_p="0.7"` is illustrative because the plan never enumerates the table; the first, malformed-block attack needs **no assumption about available keys**. Both were executed with the pinned parser in memory (V5):

```text
proposed_checks_accept= True actual_parser_bias= None malformed= True
proposed_checks_accept= True actual_parser_bias= SHORT malformed= False
control LONG False
```

This is a mechanical signal-path integrity defect, not the admitted freedom of interpretation. The plan's all-fields comparison and verbatim-suffix test both pass while parsing selects different content. Artifact-presence provenance can then falsely certify that parsed result as mechanical. A decision about this boundary and an end-to-end adversarial assertion are missing.

### B7. The rewritten close is still impossible under several of its own required behaviors

Three direct contradictions remain:

1. Criterion 6 requires no digits and a matching state **"on every row"** (`tasks/mech-calendar-plan-2026-09-08.md:145`). Step 12 requires rejection rows, with rejected output values, and provider-failure rows (lines 1406–1419). A correctly retained digit-rejection or state-rejection fails the close; a provider failure has no model state/prose. Filtering out those rows would violate the denominator decision. Moving the check to storage did not specify the necessary acceptance-status population.
2. Criterion 7 requires a ratio on every 0DTE session and none on every non-0DTE session (line 150), while step 6 makes availability depend on eligible-count/median, not DTE alone (lines 883–891). A 0DTE cold start with eleven eligible sessions must return None; a non-0DTE pool that eventually reaches twelve must populate under the general rule and decision 3.5's **"until the pool fills"** at line 298. The written close rejects both correct outcomes.
3. Step 11 test 1 still demands **"every `MechDirective` field is identical to `df7beb31`"** at line 1353. `digest_text` is one of those fields, explicitly listed at line 1163, and now gains fact lines. The warning immediately beside that test explains the impossibility but does not change its assertion. Criterion 9 likewise says **"every directive field unchanged"** at line 160 without the digest exception.

Criterion 5's proposed instrument also compares two calls on the **new** implementation with/without facts (line 1166), not a pinned old implementation. A behavior change shared by both arms passes. The ten-row audit under verification records each criterion's actual command coverage.

Evidence: G-B8, G-M7, G-M10, V1 reference census, and MechDirective AST census V2. These are executable-contract contradictions, not wording preferences.

### B8. Both versioned JSONB boundaries still lack a wire contract

The ledger is a frozen dataclass with dates and a compound key (`tasks/mech-calendar-plan-2026-09-08.md:607`), then is put directly into a snapshot and JSONB column (lines 688, 695, 739). No serializer, string-date convention, representation of `(date, root)` keys, schema-version key/value, front reference/value convention, or decoding behavior is specified. The prior review explicitly required this at `tasks/mech-calendar-plan-review-2026-09-08.md:100`; the added projection line only closes the other half of B9.

The repository's read path is itself a named projection: `src/booksmart/options/repository.py:181` returns a dict ending with `bucket_metrics` at line 196; `get_latest_snapshot` delegates to it at line 203. Step 4 edits only the insert. A production read-back through this API cannot round-trip the new field unless that projection also changes; the test leaves the read interface unnamed (plan line 699).

Step 12 is even less concrete: **"One column, JSONB, nullable"** (`tasks/mech-calendar-plan-2026-09-08.md:1398`) supplies no column name, schema, version value, status vocabulary, raw-result fields, bound-value snapshot, reference price/time fields, or provider-error representation. Yet criterion 6 queries recorded pre-substitution prose and state; values must survive for five months; and 30/60-minute targets must be anchored at the first valid reference (lines 1406–1412). Four tests whose names say "round trips" and "schema version" cannot choose these contracts for the implementer.

Evidence: G-B9, V4 repository/model reads, G-M3. A weak implementer must invent persistence formats and may make tests agree with those inventions. Both formats, their public read seams, and the late-arriving first-reference semantics must be decided before migration implementation.

### B9. Migration ancestry is specified; a safe execution and rollback procedure is not

The plan correctly forces `0045 -> 0046 -> 0047` (`tasks/mech-calendar-plan-2026-09-08.md:676`, line 1398). But step 4's verify runs bare **`alembic upgrade head; alembic downgrade 0045; alembic upgrade head`** (separate commands at lines 706–708); step 12 similarly downgrades at line 1428. Neither chooses an isolated database nor excludes the live Timescale volume. Alembic selects `DATABASE_URL` if set (`alembic/env.py:48`), so these commands are target-dependent mutations, not read-only checks. Section 5.3's **"Nothing in this plan is a deploy"** at plan line 1495 is false if those verify commands address production.

The 0046 downgrade explicitly drops the ledger column (line 678). 0047's downgrade body is not specified at all, only invoked. No sequence says which app image/writers may run while columns are absent, whether old code is restored before a schema downgrade, how the new envelope/ledger data is preserved, or whether destructive round-trip tests are restricted to a disposable copy. Nullable columns do not make removal safe for a new ORM model that selects/writes them.

Evidence: G-F and pinned Alembic environment read V7. I did **not** run any migration. The issue is missing operational isolation and rollback, not incorrect ancestry. No edit to any of the six live-from-tree paths is authorized by the plan; that separate concern is refuted below.

## Majors

### M1. Structured agreement does not enforce state claims in prose, and the stated limitation does not admit this

`tasks/mech-calendar-plan-2026-09-08.md:357` declares state claims mechanically checked; line 1257 limits the caveat to vague interpretation. But `{state: matching, lean: long, prose: "The directive bias is SHORT."}` passes the four listed checks. So do **"Delay is twenty minutes"** and **"Delay is ２０ minutes"**, since the digit scan is ASCII-only. V5 exercised these character/placeholder checks. These are explicit state/value assertions, not vague "positioning is building" language. No test guards an opposite *structured* lean either: the seven tests at line 1265 only cover neutral acceptance, and the five mutants at line 1286 omit dropping the opposite-lean rejection.

Separately, `state` is described as **"the directive's own state vocabulary"** at line 1211, but `MechDirective` has no `state` field or single state enum (`src/booksmart/ai/mech_directive.py:316`); it has regime, bias, conviction, and other state-bearing fields. `lean` is lowercase while directive bias is uppercase (`src/booksmart/signals/bias_tracker.py:334`). The mapping, invalid-schema response, duplicate/extra keys, malformed placeholders, and opposite-to-neutral behavior remain decisions for the implementer. This does not challenge the structured-output decision; it challenges an undefined mapping and an overstated guarantee.

### M2. Root/date extraction and monthly matching still do not cover the three products

Prior M6 remains unchanged: **"the root ... comes off `q`'s symbol"** (`tasks/mech-calendar-plan-2026-09-08.md:729`) does not name a parser per provider or a UTC/local date rule. The output key retains an expiration **date**, the tiebreak uses an expiration **datetime** (line 873), and the input dataclass does not carry a contract month. Nevertheless `largest.matches_rule` calls `GCContractCalendar.calculate_option_expiry` for **"its own contract month"** (line 863), including a ledger intended for index products (line 96).

`OptionQuote` has `symbol` and `expiration: datetime`, no contract-month or root field (`src/booksmart/options/types.py:29`), and CBOE supplies its provider symbol unchanged (`src/booksmart/options/feeds/cboe_feed.py:277`). How ES/NQ select their rule, how daily roots acquire a contract month, and what happens on unknown roots are unspecified. Evidence: G-M6 and V3/V4 source reads. A GC rule cannot silently become the index-options rule merely because both use the same ledger.

### M3. Provenance wiring names a nonexistent result type and omits the fallback/repair contract

The new instruction is **`BriefResult.directive: MechDirective | None`** (`tasks/mech-calendar-plan-2026-09-08.md:1338`), but the class is `BriefGenerationResult` (`src/booksmart/ai/orchestrator.py:304`). More seriously, the plan switches producer derivation to artifact presence while fallback returns **"the existing mech result unchanged"** (plan line 1342). That existing return has no artifact (source lines 2196–2205). It must gain one for flag-off and failed/rejected narratives too, or a default-None field makes those mechanical cycles become LLM-produced and decline at source line 2748.

The current producer predicate also includes **`and not directive_repaired`** (`src/booksmart/ai/orchestrator.py:2745`). The new instructions mention presence only and do not retain or replace that demotion rule. Test 5 covers the successful narrative pair, not ordinary mech, provider failure, rejection, or a repaired result. Evidence: G-M1 and pinned return/derivation reads V4. Placement and real-provider stamping are applied; provenance closure is not yet specified.

### M4. Step 6 still drops rank and provisional gamma, while settlement/empty-front behavior is unowned

The accepted B3 asked for rank and the spine retains a gamma ratio after settlement gate (`tasks/mech-calendar-plan-review-2026-09-08.md:55`; plan lines 41 and 624). Step 6's exhaustive additions at `tasks/mech-calendar-plan-2026-09-08.md:848` give four front fields, no rank, rank population/ties, gamma amount/ratio, or provisional marker. Step 9 no longer renders rank (line 1127), although step 6's own explanation says the missing rank was a reason for rejection (line 792). Nothing records these as dropped scope.

The new `settles_utc` description says it is parsed from the quote's ISO text (line 852), but in-memory `OptionQuote.expiration` is already a datetime (`src/booksmart/options/types.py:32`); ISO text is the stored-row representation (`src/booksmart/options/repository.py:72`). It does not resolve missing front, stale timestamp, or post-settlement front selection. Evidence: G-B3, V3/V4. These are unresolved output contracts, not a request to restore a gamma co-headline.

### M5. OI unavailability does not reliably mute BLOCK, and its motivating volume claim contradicts the plan's own measurement

Step 8 sets `largest_matches_rule=None` when the OI gate fires (`tasks/mech-calendar-plan-2026-09-08.md:1067`). Step 9 mutes BLOCK only when that field **is False** (line 1131), otherwise says a None fact gets an explicit unknown marker (line 1124). Criterion 8 requires OI-derived lines to be absent. A literal False check prints an unknown BLOCK during low coverage and passes the only BLOCK test, which uses False (line 1169).

The gate's test list does not assert `largest is None`, test the 0.20 boundary, or kill a removed OI guard (lines 998–1011). The tests instead assert the obsolete every-block share shape. Also the rationale **"volume was never the thing missing ... fully populated the whole time"** at line 967 contradicts P17b's **"0 carried OI or volume"** at line 208. This is an internal contradiction, without needing to infer an incident from an absence. Leaving the volume computation independent is sound; promising available volume during that episode is not established. Evidence: G-B4, G-B6, G-M7 and pinned plan reads.

### M6. The narrative call still has no complete input, provider, or bounded-failure contract

Step 11 gives an insertion point, provider *stamping*, and fallback (`tasks/mech-calendar-plan-2026-09-08.md:1310`, line 1329). It does not name the provider interface/method, model selection, prompt builder/file, how calendar facts reach a function currently handed a `MechDirective`, the complete code-owned placeholder table, or which unavailable facts are omitted. Suppression remains a promise in decision 3.7 (line 306), not an executable input contract. The fake's contract-test partner is consequently unnamed (line 1346).

There is also no timeout/deadline behavior. A provider that never returns does not enter **"On any failure ... return the existing mech result"** at line 1342; this await sits in the formerly deterministic emission path. The existing source already has explicit attempt/slot budgets (`src/booksmart/ai/orchestrator.py:65`, line 85), but the plan names no reuse or alternative and no stalled-provider test. Evidence: G-M1/G-M3, step 11 full read, V4. The provider interface, budget, input route, and prompt artifact must be concrete before the weak implementer can produce the agreed product. The wording approval required at plan line 1486 is real; no reviewable wording is supplied yet.

### M7. CalendarFacts still lacks several sources and branches needed by its consumers

`tasks/mech-calendar-plan-2026-09-08.md:1070` sources `index_options_close_et` from **"the product spec"**, but no matching close field is identified or added. P35's grep and pinned `MarketHoursSpec` show the available fields, while NQ only has a 09:30–16:15 comment (`src/booksmart/products/base.py:30`, `src/booksmart/products/nq.py:80`). The plan explicitly says CBOE 16:15 is a different fact (plan line 1056), so the implementer cannot substitute it.

An early-close date with unknown close time must not inherit the ordinary 16:00 cash close, yet only UNKNOWN holiday semantics is tested for null clock facts (plan line 1078); EARLY_CLOSE plus unknown time is not. `weekday, session` come from **"the reference clock"** (line 1071) without its input/enum/timezone source, and GC FRIDAY additionally needs **before 14:00 ET** (line 1136) without a time-of-day field or named renderer clock argument. Evidence: G-M4, G-M10, V3/V4. The two close fields and missing-ledger separation are improved, but these source/branch decisions remain missing.

### M8. The step-local test/mutation promise still cannot be followed literally

The twelve-step audit below enumerates the gaps. The material ones are: step 6 test 7 touches/seeds the repository but is called **small** (`tasks/mech-calendar-plan-2026-09-08.md:901`), whereas small tests prohibit a database (`pyproject.toml:80`); it never verifies nearest-clock selection, prior-only selection, 20-cap, 90-day bound, or the engine call. Step 8's weekday mutant is said to die in **step 9's tests** (plan line 1098), which do not exist when step 8 must independently turn green. Step 4 has no mutants, step 12 mutates only rejection persistence, and several important branches have neither exact assertions nor mutation witnesses. Evidence: V1 reference census, V3 test classification, and each step's cited test/mutation list below.

## Minors

1. **Two genuine reference errors survive; the risk table's test numbers do not.** Step 3 still says display is in **step 8** (`tasks/mech-calendar-plan-2026-09-08.md:629`), now CalendarFacts; display is step 9. The step 6 explanation calls revision 3's display **step 9** at line 791, although it was step 8. Section 4 still says **"Eleven steps"** at line 408; step 11 says **"Six tests"** at line 1351 and lists seven. Evidence: V1 complete reference census and revision comparison. Section 5.1 R1/R2/R4/R5/R9 references resolve correctly; I did not manufacture a swap defect there.
2. **P36's repeated key count is wrong.** `_build_snapshot_data` projects **18**, not 17, named keys. The claim appears at `tasks/mech-calendar-plan-2026-09-08.md:235` and line 736. AST counted 18 against `src/booksmart/options/engine.py:321` (V2). The projection defect and its new guard remain valid.
3. **The recovery weekday is wrong.** P20b and step 7 call 2026-09-08 Monday (`tasks/mech-calendar-plan-2026-09-08.md:215`, line 957). `date(2026,9,8).strftime('%A')` returns **Tuesday** (V2). This does not establish a day-of-week mechanism either way.
4. **Small prior-review corrections remain only partially applied.** The month-map note still says **"three places"** (`tasks/mech-calendar-plan-2026-09-08.md:488`) while corrected P32 says two; repository `bucket_metrics` is **nine**, not two, lines below `oi_coverage` (plan line 696; `src/booksmart/options/repository.py:115`, line 124). P28 still calls 160 call/put rows **"strikes"** at plan line 223, although its own correction at line 1145 states they are rows. Evidence: V3 source grep and G-B5.
5. **The purported implementer paths are still placeholders.** `tests/core/`, `tests/options/test_options_repository.py`, `tests/options/test_options_engine.py`, and `tests/ai/test_mech_inputs.py` are absent at the reviewed commit (V1 tree census). The latter three are saved from being strictly wrong by "or nearest", but the requested weak-model execution plan should identify the actual existing test seams. References: `tasks/mech-calendar-plan-2026-09-08.md:537`, line 674, line 724, line 1041.
6. **The preflight retains the already-corrected false-positive check.** `tasks/mech-calendar-plan-2026-09-08.md:419` checks only file existence. The pinned `tasks/lessons.md` entry titled **"2026-09-08 - The D484 side-effect probe returned a false positive, because the scratchpad is shared"** requires unique filename or content verification. This leg did not run that mutation-producing preflight because the user authorized only a report write; actual Git stdout and counted pinned content were used. Evidence: V9 records the exact pinned heading/lines.

## What the plan gets right

- The validator now precedes the narrative branch. The flag stays on mech and the allowed mode set is retained. The cross-validator cannot be bypassed merely by adding the flag (`tasks/mech-calendar-plan-2026-09-08.md:392`, line 1364; `src/booksmart/config.py:338`, line 362).
- The ledger write projection is finally named and gets an independent witness (`tasks/mech-calendar-plan-2026-09-08.md:734`, line 762). Dropping its key and dropping an input record are distinct useful mutants (line 778).
- Overall OI coverage is explicitly passed from the engine, and the ledger owns a separate threshold rather than sharing the structural-subset constant (`tasks/mech-calendar-plan-2026-09-08.md:971`). Keeping volume computation independent of OI availability is the correct stated scope.
- DTE matching, count/median availability, explicit reasons, and no different-DTE fallback are coherent policies (`tasks/mech-calendar-plan-2026-09-08.md:879`, line 939). They need the sampling contract and evidence discipline described above, not a different product design.
- GC FRIDAY's weekday/session meaning and the calendar-only monthly discriminator are now stated correctly (`tasks/mech-calendar-plan-2026-09-08.md:1135`, line 1150). Listing size is no longer the prescribed fallback.
- All fifteen non-digest fields are named in the display-invariance test (`tasks/mech-calendar-plan-2026-09-08.md:1160`). Missing ledger and missing holiday facts are separated (`tasks/mech-calendar-plan-2026-09-08.md:1082`).
- Accepted prose placement and real-provider stamping are concrete, and the envelope explicitly includes rejected and failed calls (`tasks/mech-calendar-plan-2026-09-08.md:1329`, line 1408). These are substantive applied corrections.
- Both migrations are nullable, and their ancestry is explicit. The six live-from-tree paths are expressly excluded (`tasks/mech-calendar-plan-2026-09-08.md:1497`).

## Findings I considered and REFUTED, with the command that refuted them

| Candidate | Refutation and command |
|---|---|
| Revision 4 was only insertions, with no actual rewriting anywhere | `git diff --numstat 7f4f7466..a88d3f22 -- tasks/mech-calendar-plan-2026-09-08.md` returned **687 insertions, 179 deletions**. V1 separately established steps 1–4 unchanged; a global deletion count is not evidence those steps were corrected. |
| The swapped mode-set guard is still missing | G-M9/G-M2 and V1 found step 11 test **7**, `test_no_fourth_brief_mode_value_exists`, at `tasks/mech-calendar-plan-2026-09-08.md:1364`. R2 correctly points to it at line 1470. |
| Section 5.1's validator accepting-arm references now point into the narrative step | V1 census resolves R5 at `tasks/mech-calendar-plan-2026-09-08.md:1473` to step 10 tests **2, 4, 6, 7**; all four are accepting arms at lines 1268–1278. No finding. |
| 0047 can run before 0046 because only prose orders the steps | G-F and pinned reads show explicit `down_revision="0046"` at `tasks/mech-calendar-plan-2026-09-08.md:1398`; step 4 sets 0046's predecessor to 0045 at line 676. V6 AST census independently found the pinned existing head is 0045. Operational rollback is a separate finding. |
| Adding `src/booksmart/config.py` or `.env.example` is an undocumented live bind-mount deploy | G-F and the complete step file lists show these files, not `config/` or a live environment file. Section 5.3 explicitly excludes all six paths. No live-tree edit is prescribed. The migrations are a separate effect path (B9). |
| The GC calendar's zero-Friday measurement is wrong | V2 executed all 972 contract-month combinations: Tuesday 423, Thursday 239, Wednesday 151, Monday 159, **Friday 0**; Tuesday **43.5185%**. This confirms P28a's numbers against `src/booksmart/core/contract_calendar.py:547`. It is not an external validation of exchange rules. |
| The named import causes a cycle | V2 executed pinned `core/contract_calendar.py` independently; imports are standard library. No cycle demonstrated. The lazy import is harmless. |
| Named placeholders prevent every wrong-subject sentence | The plan explicitly **admits** `delay is [[front_dte]] minutes` as an English/category-3 error (`tasks/mech-calendar-plan-2026-09-08.md:1223`). I do not count that exact admitted limitation as a new finding or demand a constrained prose grammar. Explicit state lies, number words/Unicode, and parser markup are different, unadmitted gaps (M1/B6). |
| Non-0DTE unavailability is itself a defect | G-B3 and decision 3.5 expressly choose unavailability below twelve, with no mismatched-pool fallback. I reject the claimed universal DTE guarantee and missing query, not that policy. |
| Recovery proves a particular OI fault mechanism | Docker data was inaccessible (V8), and P21 explicitly preserves uncertainty (`tasks/mech-calendar-plan-2026-09-08.md:216`). No mechanism or live outage was inferred from absence. The weekday arithmetic and contradictory volume claims were checked separately. |

## What I verified and how

### A. Prior blockers and majors: APPLIED versus ANNOTATED

**APPLIED** means the requested correction now appears in governing step text. It does not certify the entire step. **ANNOTATED** means it remains incomplete or contradicted by another governing instruction; this includes items acknowledged as accepted but never edited. These are dispositions of prior findings, not additional findings to add to the verdict count.

All G commands below were actually run as `git -c safe.directory='C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal' grep -n -E '<pattern>' a88d3f22 -- tasks/mech-calendar-plan-2026-09-08.md`. `rg` is unavailable on this host. Exact patterns are recorded to make the search reproducible.

| Prior | Disposition | Governing quote and pinned citation | Grep run |
|---|---|---|---|
| B1 | **ANNOTATED** | "Then fix the two assertions this breaks"; "no other test ... changed state" — `tasks/mech-calendar-plan-2026-09-08.md:495`, line 514 | G-B1: `two assertions\|no other test\|test_equity_expiry_resolution\|test_expiry_walltime` |
| B2 | **ANNOTATED** | "with a non-`None` local time"; "Do not change what dates the generator produces" — `tasks/mech-calendar-plan-2026-09-08.md:555`, line 590. P34a's extension never reaches the step. | G-B2: `EARLY_CLOSE\|CME_HOLIDAY_NAMES\|dates the generator\|two callers` |
| B3 | **ANNOTATED (partial implementation added)** | "Give the front block the four derived fields" — `tasks/mech-calendar-plan-2026-09-08.md:797`; baseline/settlement/largest added, but no executable read contract, rank, or gamma output. | G-B3: `baseline\|volume_ratio\|settles_utc\|rank\|gamma ratio\|largest` |
| B4 | **ANNOTATED** | "share of total open interest across all blocks" remains — `tasks/mech-calendar-plan-2026-09-08.md:617`; "NOWHERE ELSE" at line 865 contradicts it. | G-B4: `share of total open interest\|oi_share\|front tie` |
| B5 | **APPLIED** | "GC FRIDAY is gated on weekday and session ... monthly question is largest_matches_rule ... Never by listing size" — `tasks/mech-calendar-plan-2026-09-08.md:1150` | G-B5: `GC FRIDAY\|listing size\|largest_matches_rule` |
| B6 | **APPLIED** | "engine's own oi_coverage ... passed into the ledger function"; "Define a separate constant" — `tasks/mech-calendar-plan-2026-09-08.md:971`, line 984 | G-B6: `LEDGER_OI_AVAILABILITY_THRESHOLD\|passed into the ledger\|structural subset` |
| B7 | **APPLIED (contract remains defective)** | `validate(result: NarrativeResult, directive: MechDirective, bound: Mapping[str, str]) -> Verdict`; four checks — `tasks/mech-calendar-plan-2026-09-08.md:1234`, line 1239 | G-B7: `validate\(\|result.state\|result.lean\|Unknown placeholder\|Digits` |
| B8 | **ANNOTATED** | 0047 corrected, but "on every row" and "every MechDirective field ... identical" still govern — `tasks/mech-calendar-plan-2026-09-08.md:146`, line 1353 | G-B8: `0047\|every.*field\|every row\|non-null\|6.1.*query` |
| B9 | **ANNOTATED (projection half applied)** | "Add expiration_ledger ... to that literal" — `tasks/mech-calendar-plan-2026-09-08.md:739`; no serialized shape/read projection. | G-B9: `_build_snapshot_data\|seriali\|schema_version\|asdict\|to_json` |
| M1 | **APPLIED (integration gaps remain)** | "accepted prose replaces digest_text only"; real LLM identity; `BriefResult.directive` — `tasks/mech-calendar-plan-2026-09-08.md:1330`, line 1338 | G-M1: `Placement\|BriefResult\|brief_producer\|real LLM` |
| M2 | **APPLIED** | "The validator ships BEFORE the branch" — `tasks/mech-calendar-plan-2026-09-08.md:392`; headings 10 then 11 | G-M2: `validator ships\|Step 10\|Step 11` |
| M3 | **APPLIED (schema/transport still open)** | orchestrator added; "the write is called from there" — `tasks/mech-calendar-plan-2026-09-08.md:1392` | G-M3: `orchestrator.py\|three branches\|write is called` |
| M4 | **APPLIED** | "Add the field here"; separate close fields; signal_capture explicitly deferred — `tasks/mech-calendar-plan-2026-09-08.md:1028`, line 1069 | G-M4: `cash_session\|cash_close_et\|index_options_close_et\|signal_capture.py` |
| M5 | **APPLIED** | "drop the final record before the ledger call" — `tasks/mech-calendar-plan-2026-09-08.md:778` | G-M5: `drop the final record\|equivalent mutant` |
| M6 | **ANNOTATED / untouched** | "root ... comes off q's symbol" — `tasks/mech-calendar-plan-2026-09-08.md:729`; no provider/date extraction contract | G-M6: `root\|UTC date\|\.date\(\|_root_of\|CBOE` |
| M7 | **APPLIED** | "assert all fifteen fields other than digest_text are equal" — `tasks/mech-calendar-plan-2026-09-08.md:1166` | G-M7: `all fifteen\|sixteen\|test_fact_lines_change` |
| M8 | **APPLIED (premise defects remain)** | cash-open republish acknowledged; "first measured post-holiday morning" with weekly owner — `tasks/mech-calendar-plan-2026-09-08.md:216`, line 990 | G-M8: `recalibration\|republish\|RECOVERED\|first measured post-holiday` |
| M9 | **APPLIED** | `AI_AM_SETTLED_LINE_ENABLED` and `AI_NARRATIVE_ENABLED`, AIConfig/default False — `tasks/mech-calendar-plan-2026-09-08.md:1112`, line 1314 | G-M9: `AI_NARRATIVE_ENABLED\|AI_AM_SETTLED_LINE_ENABLED\|env.example` |
| M10 | **APPLIED** | "missing_ledger_nulls_expiration_facts_and_keeps_calendar_facts" — `tasks/mech-calendar-plan-2026-09-08.md:1082` | G-M10: `test_missing_ledger\|Holiday.*facts\|still populated` |

### B. Mechanical renumber/reference audit

V1 enumerated **every line matching** `\bstep\s+\d+|\btest\s+\d+|tests\s+\d+`, case-insensitively, over the pinned 1,499-line plan. Historical references explicitly described as revision-3 numbering were distinguished from operative references.

| Reference group | Result |
|---|---|
| Deliverables table, criteria 5/6, step 5 persistence references, step 6 -> 5/7, step 7 -> 3/5/6, step 8 -> 2/6/7, step 9 -> 8, step 11 -> 10, step 12 -> 11, close -> 7/8/12 | Resolve to the intended step. |
| Step 3 display reference | Wrong: `tasks/mech-calendar-plan-2026-09-08.md:629` means step 9, says step 8. |
| Revision-3 display reference in new step 6 | Wrong historical number: `tasks/mech-calendar-plan-2026-09-08.md:791` means old step 8, says step 9. |
| Step 8 weekday mutation | Points to the intended step 9, but that future test cannot witness step 8's own green commit (`tasks/mech-calendar-plan-2026-09-08.md:1098`). |
| Criterion 5 -> step 9 test 4 | Correct test number, insufficient baseline oracle: new-with-facts versus new-without-facts is not comparison with df7beb31. |
| Criterion 9 -> step 8 tests | Tests populate/check fields; none proves the claimed frozen dataclass or equality of every directive field. |
| Risk R1 | Step 9 test 4 is the all-fields comparison. Correct reference, with the oracle limitation above. |
| Risk R2 | Step 11 test 7 is present and checks allowed modes. Correct. |
| Risk R4 | Step 9 test 5 mutes rule disagreement; test 6 excludes non-New-York/late Friday. Correct. |
| Risk R5 | Step 10 tests 2/4/6/7 accept. Correct. |
| Risk R9 | Step 5 second red test is the snapshot projection. Correct. |
| Risk R10 | Correct criterion number 7; its universal DTE availability claim is wrong (B7), and "null on most sessions" at line 1475 contradicts the sample's 38 eligible 0DTE versus four eligible nonzero-DTE sessions. |
| Local numbered test/mutant targets | Numbers resolve. Missing guards, schema decisions, fixture choices, and classifications are listed under E; no additional silently dropped numbered swap test was verified. |

### C. Each success criterion against its claimed binary command

Source: `tasks/mech-calendar-plan-2026-09-08.md:124` through line 162; inspected in full, G-B8 and V1.

| # | Binary and runnable as written? | Result |
|---|---|---|
| 1 | Partial | The suite command is present. The df7beb31 baseline pass count, exact added-test count, and command comparing them are absent. Parameterized cases versus test functions are not defined. |
| 2 | Yes, syntactically | Ruff command and expected output are exact, including `--no-cache`. Not executed because this is a plan review, not implementation verification. |
| 3 | Partial | `git log` is named; no path/range or red/green proof mapping is specified. Commit order alone does not prove a test was red. Still auditable manually with a per-step SHA/evidence list. |
| 4 | Partial and unsafe without target | Explicit commands and correct final head; no isolated DB selection or safe rollback order. B9. |
| 5 | No deciding baseline command | Refers to step 9 test 4, which compares new with new; old behavior is not an independent fixture/oracle. The intended fifteen-field/digest exception is sensible. |
| 6 | No; wrong population | No envelope-query command or schema; rejects legitimate rejected/provider-failure rows. B7/B8. |
| 7 | No; contradictory | Cites a nonexistent 6.1 query; availability is a sample property, not synonymous with 0DTE. B5/B7. |
| 8 | No named deciding command | Required behavior is intelligible, but None-rule BLOCK mute is not tested and contradicts the False-only gate. M5. |
| 9 | No; wrong oracle/exception | Refers to step 8 without a test number/command; those tests do not compare directive fields or test frozen behavior, and digest necessarily changes. B7/M8. |
| 10 | No named deciding command; scope inconsistent | "No step deleted logic it did not add" has no diff/range command and literally conflicts with step 1 replacing the old return. If the intended bar is no substantial unrelated deletion, that is not the criterion written here. |

### D. Every premise row: label, atomicity, and independent verification

The plan's own definitions are at `tasks/mech-calendar-plan-2026-09-08.md:182`: measured requires a command/output; mechanism requires code; observed is uncontrolled observed output. An inference must not inherit a measurement label. "Mechanism (inference from P...)" is not code evidence merely because it says mechanism. Below, **unverified** is not **false**. Runtime SQL was inaccessible; no earlier review's measurements are treated as my own. Exact source checks are in V2–V4.

| Row and pinned citation | Audit |
|---|---|
| P1 — `tasks/mech-calendar-plan-2026-09-08.md:190` | Head 0045 independently confirmed by migration AST graph (V6). Compound measured observation plus inferred allocation of 0046; split allocation from measured head. |
| P2 — `tasks/mech-calendar-plan-2026-09-08.md:191` | Valid mechanism: function returns third Friday, source line 135. |
| P3 — `tasks/mech-calendar-plan-2026-09-08.md:192` | Valid code-rule premise, read and executed in V2. This verifies implementation, not external exchange authority. |
| P4 — `tasks/mech-calendar-plan-2026-09-08.md:193` | Properly scoped to what the docstring claims; source lines 561–564 confirmed. The past ingestion measurement was not remeasured. |
| P5 — `tasks/mech-calendar-plan-2026-09-08.md:194` | Code consequence confirmed: October third-Friday versus September 24. Existing pinned contrast assertion confirmed. |
| P6 — `tasks/mech-calendar-plan-2026-09-08.md:195` | Correct mechanism/behavior consequence for that assertion. Does not bound the other broken tests. |
| P7 — `tasks/mech-calendar-plan-2026-09-08.md:196` | Signature mismatch confirmed. Compound signatures plus prescribed adapter; adapter should be a separate decision, not another measured fact. |
| P8 — `tasks/mech-calendar-plan-2026-09-08.md:197` | GC binding confirmed at config `_gc_options_spec`; coherence of delegation is an inference attached to the code observation. Split. |
| P9 — `tasks/mech-calendar-plan-2026-09-08.md:198` | Three source callers confirmed by pinned grep. Exact call in products/base is line 243, not its import at 241. Does not measure test blast radius. |
| P10 — `tasks/mech-calendar-plan-2026-09-08.md:199` | Set return confirmed by execution: ten dates, no November 27. Compound structural description is supported; generator cannot emit UNKNOWN or times. |
| P11 — `tasks/mech-calendar-plan-2026-09-08.md:200` | Two docstring statements confirmed by grep at source lines 159/173. |
| P12 — `tasks/mech-calendar-plan-2026-09-08.md:201` | Pass-1 records and fields confirmed at engine line 490. |
| P13 — `tasks/mech-calendar-plan-2026-09-08.md:202` | Weight formula and zero-denominator branch read at engine lines 479/542. Valid mechanism. |
| P14 — `tasks/mech-calendar-plan-2026-09-08.md:203` | DTE-dependent weight rule confirmed at engine lines 507–510. |
| P15 — `tasks/mech-calendar-plan-2026-09-08.md:204` | Snapshot model columns independently enumerated by AST; matches the row. No ledger column. Valid mechanism. |
| P16 — `tasks/mech-calendar-plan-2026-09-08.md:205` | Model has no root, independently checked. Claimed live information_schema measurement not rerun. "so ... cannot be recovered" is a separate inference; no-root also leaves historical baseline identity unresolved. |
| P17 — `tasks/mech-calendar-plan-2026-09-08.md:206` | SQL output unverified; no executable SQL provided. Also mixes snapshot count and strike-row population; unit ambiguity noted by prior review remains. |
| P17a — `tasks/mech-calendar-plan-2026-09-08.md:207` | Recovery observation unverified here. "therefore ... closed 9.5-hour window" is a second inference, not another measured clause; the window definitions must agree with P17. |
| P17b — `tasks/mech-calendar-plan-2026-09-08.md:208` | Counts unverified. "which excludes both a greeks fault and a quote fault" is a separate, untested causal conclusion; presence alone does not prove correctness/freshness. This row also refutes step 7's own no-volume-missing claim internally. |
| P17c — `tasks/mech-calendar-plan-2026-09-08.md:209` | Brief-content counts unverified. "Nothing false reached the trader" is a much broader conclusion than absence of options text; measured label cannot cover it. |
| P18 — `tasks/mech-calendar-plan-2026-09-08.md:210` | Independent numeric observation structurally suitable for measured, but SQL absent/unavailable. Count unit remains ambiguous. |
| P18a — `tasks/mech-calendar-plan-2026-09-08.md:211` | Now separate from counts, but mechanism evidence is other premise rows, not code or a discriminating control. Narrow comparator inference is plausible; stack-wide causation not measured. |
| P19 — `tasks/mech-calendar-plan-2026-09-08.md:212` | Historical count unverified here. Count and inference that GC is not universally OI-free should be separated. |
| P20 — `tasks/mech-calendar-plan-2026-09-08.md:213` | Healthy-window numeric observation unverified; "same query" is not reproducible SQL. No matched post-holiday control is supplied. |
| P20a — `tasks/mech-calendar-plan-2026-09-08.md:214` | Counts/times unverified; "which is settlement" is a separate mechanism assertion without code/source, under measured label. |
| P20b — `tasks/mech-calendar-plan-2026-09-08.md:215` | Observed label does not cure multiple claims. September 8 is Tuesday, not Monday (V2). Two dates alone do not establish a weekday mechanism or its absence. |
| P21 — `tasks/mech-calendar-plan-2026-09-08.md:216` | Honest unresolved-cause declaration and competing hypotheses. No cause adopted in this review. References do not constitute a diagnostic probe. |
| P22 — `tasks/mech-calendar-plan-2026-09-08.md:217` | Cross-validator raises ValueError as claimed, read at config line 362. It refuses startup, rather than silently flipping a setting off. |
| P23 — `tasks/mech-calendar-plan-2026-09-08.md:218` | Early mech return and stamps verified at orchestrator lines 2172–2205. One path-behavior claim, supported. |
| P24 — `tasks/mech-calendar-plan-2026-09-08.md:219` | Derivation read independently at orchestrator line 2743; evidence cell still fails to cite it. Mechanism also has `not directive_repaired`, which must not disappear. |
| P25 — `tasks/mech-calendar-plan-2026-09-08.md:220` | Nullable model field and migration ancestry confirmed. "nothing may require it" is a compatibility decision; pre-migration rows being NULL is not a live row census here. Split fact/decision. |
| P26 — `tasks/mech-calendar-plan-2026-09-08.md:221` | Frozen decorator and build return independently read; true mechanism. |
| P27 — `tasks/mech-calendar-plan-2026-09-08.md:222` | Nearest numeric selection and missing-data behavior confirmed at mech_inputs lines 299–320. |
| P28 — `tasks/mech-calendar-plan-2026-09-08.md:223` | Calendar dates independently confirmed; live depths unverified. "160 strikes" contradicts own line 1145's call/put-row correction. Multiple dates/counts and incompatible units in one premise. |
| P28a — `tasks/mech-calendar-plan-2026-09-08.md:224` | Numerical census independently reproduced (V2). Evidence originally cites ledger 8.54, not the executable command; should preserve the command. Count, zero Fridays, and modal percentage are separately checkable statistics. |
| P29 — `tasks/mech-calendar-plan-2026-09-08.md:225` | Code walks off Fridays; calendar-based identification is coherent. Observation/inference split improved, but evidence still points at another row plus P3 rather than a direct code anchor. |
| P29a — `tasks/mech-calendar-plan-2026-09-08.md:226` | Correctly refuses an unvalidated size discriminator, but "not validated" plus a prohibition is not a measured property. Its evidence is inference/another document; use distinct evidence and decision claims. |
| P30 — `tasks/mech-calendar-plan-2026-09-08.md:227` | Still labeled **measured**, while STATUS line 30 and step 6 line 893 explicitly say **UNVERIFIED**. No query/output retained. This is exactly an annotation failing to change the governing premise label. Not rerun. |
| P31 — `tasks/mech-calendar-plan-2026-09-08.md:228` | The tracked tools line can be inspected; no shell appears. Does not prove all possible harness capabilities from a tools list alone. See V9 for pinned line. |
| P32 — `tasks/mech-calendar-plan-2026-09-08.md:229` | Definitions and two uses independently confirmed by grep. "Do not build a second map" is a decision attached to the observation. Step 1 still says three uses. |
| P33 — `tasks/mech-calendar-plan-2026-09-08.md:230` | Exact four-value set confirmed at config line 338. |
| P34 — `tasks/mech-calendar-plan-2026-09-08.md:231` | Table, all product bindings, and consumer confirmed by pinned grep. Evidence is reproducible. Multiple binding facts support the one integration premise. |
| P34a — `tasks/mech-calendar-plan-2026-09-08.md:232` | Not a verified mechanism: claims step 2 extends the table, but the normative files/steps do not. The unimplemented prediction is false as a description of this plan. |
| P35 — `tasks/mech-calendar-plan-2026-09-08.md:233` | Exact grep reproduced: one NQ comment, no cash_session field. |
| P35a — `tasks/mech-calendar-plan-2026-09-08.md:234` | Implementation dependency now present in step 8; label is a decision/inference, not a separate code measurement. |
| P36 — `tasks/mech-calendar-plan-2026-09-08.md:235` | Projection mechanism true; key count **18**, not 17 (V2). |
| P36a — `tasks/mech-calendar-plan-2026-09-08.md:236` | Supported code-path inference after direct projection/repository reads (V4); needs those anchors rather than only P36. |
| P37 — `tasks/mech-calendar-plan-2026-09-08.md:237` | Structural subset versus overall denominator independently confirmed at engine lines 495–497/542. |
| P38 — `tasks/mech-calendar-plan-2026-09-08.md:238` | Tree census confirms no provider fake. The obligation to write one and contract-test it is a separate decision; no interface was supplied. |
| P39 — `tasks/mech-calendar-plan-2026-09-08.md:239` | Compound unverified counts/ranges plus a dominance inference under measured. Referenced query absent. Does not compare variation across times of day. B5. |
| P39a — `tasks/mech-calendar-plan-2026-09-08.md:240` | Separate row, but two inferences and no code mechanism. A finite GC sample does not imply every non-0DTE/product/future pool is below twelve. Contradicts generic fillable-pool rule. B5/B7. |

Section 2.1 is honest about unmeasured live reachability, future calendar coverage, AM/PM settlement, unknown OI cause, and unsourced early-close times (`tasks/mech-calendar-plan-2026-09-08.md:244`). It is **not complete**: it omits unavailable query/reproduction evidence, session/timezone/tolerance assumptions, the worker/repository boundary, ES/NQ applicability of GC-only sampling/rules, baseline-query cost, output wire schemas, and the narrative state/bound-value mappings. The decision not to migrate signal_capture now also asserts no headline dependency at line 1033 without a premises-table evidence row. These should be explicit open contracts, not silently measured facts or implementer guesses. P30 cannot be both open/unverified and measured.

### E. Twelve-step weak-implementer audit

All steps inherit full-suite and uncached-Ruff verification at `tasks/mech-calendar-plan-2026-09-08.md:425`. "Verify present" below means the command is written, not that this reviewer executed an unimplemented step.

| Step / pinned anchor | Files and identifier anchor | Test/assertion precision and mutants | Decision a literal implementer must invent |
|---|---|---|---|
| 1 — `tasks/mech-calendar-plan-2026-09-08.md:437` | Source/function/body anchor exact; test files incomplete. | Exact new test/date and reverting mutant; options verify present. Existing five-test correction not applied. | Which extra tests to edit and datetime values/name corrections. B1. |
| 2 — `tasks/mech-calendar-plan-2026-09-08.md:525` | New module named; `_get_us_holidays` anchor usable; existing holiday table omitted. | Four names, but time test impossible, unknown date fixture/coverage range not exact; only unknown->closure mutant; verify present. | Canonical names, early-close input dates, None-time contract, ordinary-versus-unverified days, coverage/warning call sites. B2. |
| 3 — `tasks/mech-calendar-plan-2026-09-08.md:594` | New module/files named; function/dataclass identifiers unnamed. | Six named tests and four mutants, but contradictory OI shape and unspecified numeric fixtures/partition treatment; verify present. | Types, root/date rules, front ties before step 6, unit string/version, serialization and 0DTE prohibition. B3/B8/M2. |
| 4 — `tasks/mech-calendar-plan-2026-09-08.md:663` | Migration/model/insert identifiers exact; test path nonexistent. | Two unnamed round-trip tests; public read seam and payload unspecified; no mutants. Alembic/options verify present. | Wire shape, read projection, test DB/real-JSONB coverage and safe migration target. B8/B9. |
| 5 — `tasks/mech-calendar-plan-2026-09-08.md:717` | Engine comment/result-key/projection anchors usable; test path still "nearest". | Two unnamed tests, expected front fixture unspecified; two useful mutants, fixture has to make the last record decisive. Verify/count comparison present. | Root extraction and returned dataclass-to-dict mapping; later gate needs additional engine argument/wiring not in step 7 file list. |
| 6 — `tasks/mech-calendar-plan-2026-09-08.md:787` | Three real modules plus test file named; `_run_pipeline_blocking` identifier is the wrong repository boundary. | Seven numbered but unnamed tests; some exact 11/12/20/2.0 assertions, no exact skewed list; repo seed/filter test contradicts small marker; five concrete mutations. Verify present. | Sampling SQL/table/session/clock/prior/as-of semantics, async handoff, missing/stale front, history-root matching, rank/gamma/rule selection. B4/B5/M2/M4. |
| 7 — `tasks/mech-calendar-plan-2026-09-08.md:944` | Ledger/test only; rule also requires engine input edit. New constant exact; callable anchor unnamed. | Three named tests, obsolete every-block assertion, no threshold equality/high-coverage/None-largest test; mutations only erase volume/reason. Verify present. | Gate signature/insertion ordering, no-OI positive control, removal-of-guard mutant and BLOCK None contract. B3/M5. |
| 8 — `tasks/mech-calendar-plan-2026-09-08.md:1019` | Source fields/return anchors usable; test path "nearest". | Five named tests, mostly qualitative; no all-products binding/frozen/early-close-time-unknown assertion; one mutant depends on unwritten step 9. Verify present. | cash_session representation/timezone, product options-close source, reference clock/session enum, before-14:00 input, product-specific next termination. M7/M8. |
| 9 — `tasks/mech-calendar-plan-2026-09-08.md:1106` | Renderer module/flag named; exact renderer identifier and test file absent. | Six named tests/four mutants; three-lines fixture and output format unspecified; test 4 compares new-to-new; no low-OI None mute. Verify present. | Line format/units/reasons, BLOCK None versus False, clock input, AM SETTLED disabled-path specification and Python flag field. B7/M5/M7. |
| 10 — `tasks/mech-calendar-plan-2026-09-08.md:1186` | New files plus `validate` exact; NarrativeResult/Verdict representation unnamed. | Seven names/five mutants; no opposite-lean rejecting arm, enum/schema/malformed-token tests, markup adversary, or substitution-integrity test. Verify present. | State vocabulary/mapping, lean normalization/opposite table, full placeholder namespace, JSON decoding/type failure, grammar boundary. B6/M1. |
| 11 — `tasks/mech-calendar-plan-2026-09-08.md:1299` | Override `if` anchor exact; provenance still line-number-only; result class name wrong; fake/test file and `.env.example` not in list. | Seven tests labeled six, five mutants; flag-off assertion impossible; fake contract assertions unnamed. Verify present. | Provider/method/model/budget, prompt/value table and facts input route, actual result carrier, fallback/repair provenance. B7/M3/M6. |
| 12 — `tasks/mech-calendar-plan-2026-09-08.md:1383` | Migration/model anchor exact; repository "or wherever"; orchestration branch named. | Four named tests without payload assertions/schema; only rejection-write mutant; Alembic/full gates present. | Column/envelope schema and version, attempt identity/single-row update route, failed raw output, first valid price/time and deferred horizon outcomes, downgrade/rollback. B8/B9. |

### F. Read-only commands and reproduced outputs

**V1 — pinned document/diff/reference census.** Used `git show a88d3f22:<path>` through Python `subprocess.check_output`, UTF-8 decode, `splitlines()` with one-based numbering. `git diff 7f4f7466..a88d3f22 -- tasks/mech-calendar-plan-2026-09-08.md` inspected; exact section strings extracted with `^### Step N\b.*?(?=^### Step |\Z)` and compared:

```text
step 1 UNCHANGED
step 2 UNCHANGED
step 3 UNCHANGED
step 4 UNCHANGED
step 5 CHANGED
plan line count 1499 newline count 1499
SQL keywords in 6.1 []
```

`git ls-tree -r --name-only a88d3f22 tests/` verified test paths and fake inventory. The only fakes were `__init__.py`, `monitoring_db.py`, `nats_client.py`, `test_contracts.py`, `ws_connection.py`. `git grep` commands G-B1–G-M10 are listed under A; G-F used `downgrade|rollback|DATABASE_URL|config/|skills/|frontend/dist|docker_autoheal|Caddyfile|env.prod` against the pinned plan. No alternate second-review file was read.

**V2 — executable source/calendar/AST checks.** Loaded only the standard-library calendar module from `git show a88d3f22:src/booksmart/core/contract_calendar.py` into a temporary in-memory module with `compile`/`exec`; no import of runtime settings or writes. Executed every year 1990–2070 and every `NUM_TO_MONTH_CODE` value; `_get_us_holidays(2026)`; explicit J/M/Q/V expirations. Results:

```text
P28a 972 {'Tuesday': 423, 'Thursday': 239, 'Wednesday': 151, 'Monday': 159}
Tuesday % 43.51851851851852
OG [('J', '2026-03-26'), ('M', '2026-05-26'), ('Q', '2026-07-28'), ('V', '2026-09-24')]
holidays set 10 Nov27 present False
2026-09-08 weekday Tuesday
_build_snapshot_data key count 18
```

The final count came from AST of the dict returned by the pinned `_build_snapshot_data`; the same AST method enumerated the 16 MechDirective fields and confirmed no `state` field. This is not a full application run.

**V3 — source greps and model inventories.** Ran pinned `git grep -n -E` for `resolve_option_expiration\(`, `_get_us_holidays\(`, `CME_HOLIDAY_NAMES|holiday_names`, `cash_session|cash_close|rth_close|09:30`, `async def|get_session`, and the five old expiry assertions. Separately AST-enumerated `OptionsSnapshotModel`, `OptionsStrikeDataModel`, and `OptionQuote`. Confirmed three resolver callers, one holiday-generator caller, no strike root, no quote contract-month field, no cash_session, four modes, and the existing async repository interface. Relevant citations are in the findings/premises table.

**V4 — pinned source paths read directly.** Read the engine pass 1/pass 2, worker, both worker callers and snapshot projection; repository insert/history/latest reads; model columns; SynthInputs, MechDirective and mech_inputs binding; orchestrator override, result class, staging writer and producer derivation; bias_tracker parser; product hours/name tables; config mode validators; all four affected expiry-test files. Line numbers in findings come from the pinned blobs, not the shared working copy.

**V5 — actual parser adversary, no runtime boot.** First executed the pinned `_DIRECTIVE_BLOCK_RE` AST assignment against model prose plus a valid trailing block. Then executed the exact parser and supporting dataclasses/functions, selected by AST from `src/booksmart/signals/bias_tracker.py`, without its module-level active-product initialization. Two initial full-module attempts failed on that runtime initialization; neither is counted as verification. The final selected definitions were imports, `Trigger`, `Alt`, `ParsedBrief`, `parse_trigger`, `_scalar`, `parse_brief_directive`, `_DIRECTIVE_BLOCK_RE`, `_ALT_LINE_RE`, and `CONVICTION_VOCABULARY`. No parser body was modified. Input/output are reproduced under B6, including the healthy LONG control. The proposed validator does not exist yet, so its four textual conditions were evaluated as a small in-memory contract probe, **not represented as a production-validator test**.

**V6 — migration ancestry.** Parsed all pinned `alembic/versions/*.py` AST assignments/annotated assignments to revision/down_revision; set of revisions minus parents returned **`['0045']`**. Inspected the plan's explicit future predecessor values. No `alembic upgrade` or downgrade was executed.

**V7 — effect timing.** Read `alembic/env.py:48`–50 and the six-path rules in pinned AGENTS.md. Ran G-F. No live mount/env change is prescribed; a migration still takes effect immediately on its selected database, so "no deploy" does not isolate those verification commands.

**V8 — unavailable live verification.** `docker ps --format '{{.Names}}'` returned Docker-config access denied and engine-pipe permission denied. Retried the sanctioned bounded read path:

```powershell
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c 'SELECT 1 AS read_only_probe;'
```

It likewise returned **`permission denied while trying to connect to the docker API at npipe:////./pipe/docker_engine`**. No environment file was read, copied, rendered, or printed; no bare compose-config command was run. SQL premises and P30 timing remain unverified by this leg. No access escalation or repeated expensive query was attempted.

**V9 — local procedure checks.** Read pinned `tasks/lessons.md` and the local `trace-to-request`/`pin-the-defect` instructions. The exact lessons heading/line and tracked planner tools line are recorded in the completion addendum below. Review was restricted to the requested report, so no mutation edits, spec/status edits, source tests, or graph regeneration were run. Source/test implementation is absent by design; pytest/Ruff success would not validate this plan's missing contracts.

**Separate trace-to-request pass:** compared the accepted B1–B9/M1–M10 remedies at `tasks/mech-calendar-plan-review-2026-09-08.md:186` with revision-4 hunks. Missing/partial work is recorded in table A and B1–B5/B8/M2/M4. The substantive new baseline, validator, placement, and envelope edits trace to the accepted remedies; no unrelated source refactor was added. Misread requirements are the all-rows audit invariant, universal-DTE availability, and assigning the repository read to its forbidden worker boundary. The plan does not yet deliver the accepted remediation set. This review itself covers all six requested axes A–F, with blocked live measurements explicitly identified.

## Open questions

- Live SQL counts, historical session availability for each product and clock, and P30 timeout were not independently measurable under this session's Docker permissions. Their exact executable query/output must be retained before promotion to measured premises.
- The plan deliberately defers early-close time sourcing and AM/PM settlement verification. Those operator decisions remain accepted; none of this review requires guessing the times or enabling AM SETTLED.
- The narrative prompt's wording still needs the operator-owned reviewable artifact required by `tasks/mech-calendar-plan-2026-09-08.md:1486`. The report identifies missing coding contracts separately; it does not propose prose or a redesign.
- No opinion about merely suboptimal design was promoted to a finding. The verdict is driven by contradictory governing instructions, missing implementation contracts, a reproduced parser bypass, and unspecified live-volume migration safety.
