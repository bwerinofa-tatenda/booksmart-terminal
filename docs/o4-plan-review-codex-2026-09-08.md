# O4 re-emission split plan - Codex review leg
Model: gpt-6-astra, effort xhigh. Reviewing tasks/o4-reemission-split-plan.md at fc68947d.
Date: 2026-09-08.

## Verdict

**REJECT** — the plan can expose suppressed signals through the live dashboard, leak lifecycle messages before classification, and pass an invalid timestamp-agreement measurement; its Step 3 also contradicts a mandatory test. Preserve the decision to track and persist the head, but repair the delivery contract, classification evidence, and executable gates before implementation.

Evidence boundary: I read the plan, the named source and test seams, the actual agree.sql and explain.sql in the dispatcher's scratchpad, and additional delivery consumers. HEAD was f18a515275292304bfc3dda34296b0e39aae767f; a path-scoped diff against fc68947d was empty for the plan and for src, scripts, tests, and frontend/src. No other review report was sought or read. No source, tests, configuration, index, or database was changed, and the test suite was not run.

Live database measurements remain **unverified by this review**. The read-only command `docker ps --format '{{.Names}}'` returned:

~~~text
permission denied while trying to connect to the docker API at npipe:////./pipe/docker_engine
~~~

Accordingly, reported live counts and EXPLAIN times below are attributed to the plan, not presented as measurements I reproduced. The scratchpad SQL was readable. Small, file-free Python probes over source ASTs and synthetic inputs verified the explicitly identified counterexamples below.

Sound foundations: the sole non-None return in generate_signal is after the tracking insertion (src/booksmart/ai/orchestrator.py:1765, :1814); _select_active_position reads tracking and geometry, not delivery (:1146). Preserving that insertion, attempt outcome, event publication, and scoring is the right architecture. The episode payload exclusion is also correct at src/booksmart/signals/episode_emission.py:94.

## Blockers

### B1 — The supposedly absent WebSocket consumer exists, and history strips the promised marker

**Lands on:** P16, P17, P57; O4-6; O4-11; Steps 3 and 5.

P16 searches for SignalGenerated/signal_generated, but those are not the wire event name. src/booksmart/websocket/serializers.py:415 emits **SIGNAL_CREATED** with entry, targets, stop, provider, and ACTIVE status. frontend/src/features/intel/useSignalFeed.ts:121 subscribes to that event, parses it, and inserts it into the displayed signal store. frontend/src/services/ws/topics.ts:27 requests the topic. The O4-11 assertion that no live frame carries a mech signal to a consumer is false.

The frame is serialized and buffered before the proposed delivery helper runs: src/booksmart/ai/orchestrator.py:1768; src/booksmart/websocket/server.py:1066. Keeping the bus unchanged therefore delivers the first-loop signal to the dashboard before the decision to withhold Telegram. Buffered frames retain that exposure on replay.

Nor does the stored row arrive at the dashboard “marked.” The server normalizes list/detail replies at src/booksmart/websocket/server.py:1478 and :1481. normalize_signal_full and normalize_signal_summary select fields; they do not return the payload verbatim (src/booksmart/websocket/serializers.py:537, :561). The passthrough tuple at :386 contains none of the proposed keys, and frontend/src/features/intel/signalCard.ts:48 also selects fields without them.

**Verified probe:** executing those existing serializer functions extracted from their AST, with a synthetic ACTIVE mech signal already carrying reemission_suppressed=True, produced:

~~~text
live event=SIGNAL_CREATED status=ACTIVE marker=None entry=2000
history event=None status=ACTIVE marker=None entry=2000
summary event=None status=ACTIVE marker=None entry=None
~~~

**Concrete failure:** a trader sees an ordinary actionable signal and geometry on the dashboard, and reopening history does not reveal that Telegram delivery was withheld. The Telegram-only tests all pass.

**Required change:** replace P16/P57 with the actual serialization-to-subscription trace. Close the trader-facing live/replay delivery leg after classification while retaining internal publication and tracking. If an archival pool remains available as O4-6 specifies, explicitly carry delivery state through both normalizers and the frontend parser; its presentation remains the operator's decision. Add live-frame, buffered-frame, and history-path checks. If the intended exemption is that the live dashboard may deliver these signals, state and obtain that scope decision explicitly; the present claim that the path does not exist cannot justify it.

Other paths inspected: episode emissions are outside the population because to_signal has neither ai_provider nor entry_price, and on_armed forwards that payload (src/booksmart/signals/episode_emission.py:94, :295, :318). The shadow path targets staging, with the source gates at src/booksmart/main.py:3208 and src/booksmart/telegram/bot.py:595; its current container flags were not independently verified. The scheduled attempts digest and /signal_stats summarize attempts/outcomes rather than resend individual signal geometry (src/booksmart/monitoring/signal_attempts_digest.py:24; src/booksmart/telegram/bot.py:550, :564). Regime advisories are driven by RegimeTransition, not this signal payload (src/booksmart/main.py:5114). Those are not evidence for a second hidden full-signal Telegram broadcast; the verified leak is the WebSocket/frontend route.

### B2 — Lifecycle events can capture “not suppressed” before the classifier has run

**Lands on:** O4-1, O4-5, O4-7; T4; Steps 3 and 5.

The tracked dict becomes visible at src/booksmart/ai/orchestrator.py:1765. generate_signal then awaits publication at :1768 and attempt persistence at :1790 before returning. main.py also awaits intervening delivery work at :5792, and Step 5 adds an awaited repository read before stamping the suppression marker. Meanwhile the independent feed loop calls check_signal_levels at src/booksmart/main.py:6481.

A target/stop tick during any of those awaits can construct a SignalUpdated event. Step 3 copies dict.get("reemission_suppressed", False) into that event; the marker does not exist yet, so the event permanently contains False. The later dict mutation does not update the copied bool. The Telegram subscriber gates on that event and can send it (src/booksmart/main.py:5046); target and stop sites are src/booksmart/ai/orchestrator.py:3989 and :4018.

**Verified probe:** I executed the existing check_signal_levels AST with only Step 3's proposed event keyword added in memory, an in-memory event recorder, and a no-op persistence callback. A target tick before the later marker assignment produced:

~~~text
planned_lifecycle_interleaving {'event': 'TARGET_HIT', 'event_suppressed': False, 'final_signal_suppressed': True}
~~~

This is an executable interleaving counterexample, not a claim that a live leak was observed.

**Concrete failure:** the first signal is eventually withheld, but its “target hit” or “stop hit” message has already been delivered. A slow directive read enlarges the exposure. T4 arranges the marker before constructing events and cannot detect this.

**Required change:** represent delivery as pending before the newly tracked signal can yield to lifecycle processing. Defer only Telegram lifecycle delivery until that decision resolves; continue tracking and persisting lifecycle outcomes immediately. Specify resolution on both known and unknown classifications. Add deterministic event/barrier tests for a tick before generate_signal returns, during the read, and after classification, plus rehydration of a suppressed ACTIVE row. This is a technical consequence of the recommended O4-7 behavior, not a recommendation about its wording or whether the operator should adopt it.

### B3 — The agreement probe misses a flip between timestamps and does not exercise the online read protocol

**Lands on:** P29–P30; O4-3 and O4-4; success criteria 3 and 5; Steps 3 and 8.

The actual scratchpad agree.sql selects the directive using s.pts at line 10. Both first_script_pts and first_script_saved subsequently subtract that SAME run_start (lines 22–25). The existing script instead selects the directive at signals.generated_at (scripts/sql/signal_directive_lag.sql:46). Thus “first_script_saved” is not the old script's classification: it changes the lag timestamp without independently changing the attachment timestamp.

A concrete synthetic case, in seconds from an arbitrary origin: old LONG run starts at 0; payload timestamp is 1200; a SHORT directive is timestamped 1201; save timestamp is 1202. The new definition attaches LONG and says repeat. The old script attaches SHORT and says first. agree.sql says repeat for both and reports no straddler. A file-free arithmetic probe returned:

~~~text
timestamp_counterexample {'new_pts_sql': 'repeat', 'old_saved_sql': 'first', 'agree_sql_saved_column': 'repeat', 'agree_sql_detects_straddler': False}
~~~

The proposed-read half of agree.sql is also one statement containing scalar subqueries. O4-4 asks the implementer for **three separate ORM selects**. One session is not a specified transaction-isolation guarantee: src/booksmart/core/booksmart_data.py:105 and :119 set no isolation level, and get_bd_session at :139 supplies no stronger read snapshot. I could not inspect the live isolation setting. Under statement-by-statement visibility, a delayed directive can commit after select 1, with timestamp between selected t and at; select 2 deliberately excludes it with its <=t bound, while select 3 can observe it. The single-statement historical probe does not test that protocol.

Finally, even a consistent read cannot see a directive whose timestamp precedes the signal but whose transaction commits later. Both clocks are Python wall clocks (src/booksmart/signals/repository.py:963, :996; src/booksmart/ai/orchestrator.py:1705). The historical query has no record of visibility at the time of sending. Its zero cannot measure that race, retries, or clock adjustments. Nor do 64 rows near the **603-second cutoff** establish coverage near the **directive-attachment boundary**; these are different boundaries.

**Concrete failure:** adoption can be approved on a false zero, and the deployed first/repeat decision can differ from the claimed old measurement or the subsequent SQL. The plan's “only remaining divergence” and acceptance verdict are not established.

**Required change:** compare two independently attached old/new classifications and run_start values with a full outer join over a frozen ID population. Include the counterexample above. Execute the actual proposed repository protocol against PostgreSQL with deterministic interleavings, or specify one statement/a stable read snapshot and test that contract. Persist the selected directive/run provenance and define how the audit treats directives not yet committed at classification time. Reassess the accepted residual using those observations rather than the current retrospective zero. Keep clock/late-write limitations explicit; do not silently redefine the measured rule to make agreement inevitable.

### B4 — Load-bearing acceptance claims remain outside the required evidence table

**Lands on:** Premises P12, P32–P38, P43, P54–P56; O4-3; O4-4; “Blockers: none open.”

The table is not compliant with its own one-claim/evidence rule. In addition to the falsified or inadequate premises covered above, these missing claims carry actual decisions:

| Claim carrying the decision | Where it is used | Evidentiary defect |
|---|---|---|
| The timestamp-to-commit window is milliseconds. | O4-3:220–222, to accept the race. | No premise measures this interval. P41 establishes minting before INSERT, not its latency distribution. |
| Emissions overlap directive writes with probability of order 1e-6. | O4-3:221–222. | No premise establishes the phase/independence model. These are scheduled processes, so a rate alone does not establish overlap probability. |
| The estimated 0.7–1.5 straddlers imply one disagreement every three to five weeks. | O4-3:212–215. | No premise measures the joint distribution of gap and boundary margin; multiplying marginal counts assumes the missing relationship. |
| 176 emissions represent seven weeks of traffic. | P54; O4-4:247. | P29 supplies a count, not the date span. This duration is used to dismiss read cost. |
| Current weekends already produce the same-bias gaps used to reject bounded reads. | P56; O4-4:264. | The cited SQL cutoff and earliest timestamp do not measure this gap distribution. The hypothetical correctness argument can stand as a mechanism; “already” is a separate observation requiring evidence. |

There are also several claims per row: P12 combines a code guard and three runtime configurations; P37 combines pair frequency, bias equality, timestamp uniqueness, index inventory, and created/generated equality; P43 combines a code observation, a semantic inference about EMITTED, and a consumer census under “measured.” P32/P33 cite Working notes and probe nicknames rather than recoverable query text or a durable executable artifact.

**Concrete failure:** an implementer treats unmeasured concurrency and cost assumptions as cleared facts, precisely the failure the mandatory premise table was introduced to prevent.

**Required change:** split each observation, mechanism, and inference into its own row; attach executable commands and retained outputs or directly supporting source anchors. Add separate rows for every probability, latency, duration, and reason for omission above. Unsupported load-bearing claims go to OPEN and cannot support “acceptable, not a blocker.” A source-backed mechanism need not be called measured, and a prior note is not a substitute for its probe.

### B5 — Step 3 cannot pass T5 as specified

**Lands on:** O4-1; O4-13/T5; Steps 2 and 3.

T5 requires that the entire orchestrator.py source contain neither “reemission” nor “directive_run_start.” Step 3 requires three occurrences of dict.get("reemission_suppressed", False) in that same file. The required green implementation necessarily violates the required test. This is independent of the live data, flags, or interpretation of the threshold.

A source-text probe returned T5_before_step3=True and T5_after_required_step3=False when the prescribed keyword expression was appended in memory. Step 2's statement that this arm already passes is true only before Step 3.

**Concrete failure:** the implementer must stop at the plumbing green gate, weaken an allegedly protected test, or omit the lifecycle behavior. There is no implementation that follows both instructions literally.

**Required change:** remove the global word ban. Protect the required behavior with the tracking/delivery and lifecycle tests, and if a narrow architectural check is retained, restrict it to classification/early-return behavior in generate_signal while explicitly allowing lifecycle metadata elsewhere. A rename-sensitive global source search is also a change detector, not evidence of resilience.

## Majors

### M1 — The cost probe is a different query on a nonexistent instrument, and the no-index decision has no growth evidence

**Lands on:** P37–P39, P54; O4-4; Step 3.

The plan actually **does reconcile the older 2.99 ms claim**: Working notes:734–743 explain that its underlying report was never written and supersede it. A bare “6x discrepancy” is therefore not a defensible finding.

The replacement evidence is still insufficient. The readable scratchpad explain.sql is a single scalar-subquery statement with literal instrument 'GC', not O4-4's three awaited ORM statements using 'GCZ6:COMEX'. The plan itself says 'GC' matched zero rows. This can measure some scan work, but not the selected-row path, actual ORM/connection/round-trip latency, or three-statement planning behavior. Without the full plan's actual rows/loops and “never executed” indicators, three named Seq Scan nodes do not prove three completed scans. I could not rerun it or inspect pg_indexes.

The model has only an id primary key and no composite index declaration (src/booksmart/core/booksmart_data_models.py:302, :335, :337). That primary key cannot directly serve the instrument/time predicates. If the reported live index inventory is accurate, growing the table grows the unbounded scan workload. An (instrument, generated_at) index could serve the latest-row and time-range access; IS DISTINCT FROM bias remains a residual condition and a long same-bias run still needs measurement. A low call frequency establishes low average query volume, not acceptable per-signal delay.

There is a timeout already: src/booksmart/core/booksmart_data.py:115 imports PG_COMMAND_TIMEOUT_S, which is 30 seconds at src/booksmart/core/database.py:48. Thus “no timeout anywhere” would be false. It is nevertheless a database-command limit, not a measured budget for this additional delivery-critical operation, its pool acquisition, or the complete three-select function.

**Concrete failure:** a small-table, empty-match observation is treated as a production latency guarantee. Slow reads delay save/send and enlarge B2; the loop awaits them and does not perform another signal iteration meanwhile.

**Required change:** retain exact SQL and full EXPLAIN (ANALYZE, BUFFERS) results for real instruments, run the actual async repository call end to end, and measure both ordinary and long same-bias runs at an explicit growth horizon. Record percentile latency, pool wait, and a total read deadline. Decide the index from that evidence; do not assume either that it is compulsory at today's size or that it cannot materially help.

### M2 — 603 seconds is exact rounding algebra, but the plan does not validate the edge's sensitivity to it

**Lands on:** P32, P39–P40; O4-2; Risks:582–587; Step 13.

For nonnegative lag, the strict 603-second boundary correctly represents PostgreSQL's one-decimal-minute cutoff. At 602.999999 seconds the rounded minutes are 10.0; at exactly 603 they are 10.1. The plan is right to use <, not <=, and there is no basis to call the conversion itself a fitted fudge.

That algebra does not establish that it reliably identifies the first scheduled loop. Using the plan's reported distribution, a five-second pre-stamp delay moves a 598.1-second first loop to 603.1: both the new SQL and production call it repeat. Zero disagreement still passes. The plan acknowledges this but leaves it as a later weekly review question, without a measured sensitivity table or a deployment gate on cohort composition.

There is also a metric transfer issue. scripts/reemission_split.py:547 partitions the main first/repeat rates by the 60-minute predecessor relation; :478 independently builds the first-loop population. Its bootstrap at :298 uses cluster position. The plan's own Working notes distinguish the seven later-loop cluster heads. Step 13 cannot compare an absolute delivered-cohort rate with an +18.0 percentage-point *gap* without naming both populations and denominators.

**Concrete failure:** a modest runtime phase/latency change lets the intended first loops through while every rule-agreement check stays green; a different cohort's statistic is then used to claim the expected improvement transferred.

**Required change:** keep 603 as the measured predicate pending evidence; do not retune it from this review. Reproduce the exact predicate's suppression/survivor IDs and outcome rates, and show sensitivity to boundary offsets and observed latency, including the narrow margin at 602.7. Separate the original cluster-gap statistic, the exact rule's retained-versus-withheld gap, and actual delivery counts. Add an explicit cohort-movement check independent of SQL agreement before treating the +18.0 pp expectation and +8.4 pp floor as validated for deployment.

### M3 — Fail-open is a policy assertion, and the outage cases can erase their own audit record

**Lands on:** O4-4 failure mode; O4-6; T3/M7; Steps 5, 12, and 13.

The plan gives a rationale for fail-open, so it is not merely an undocumented default. But “withholding everything would be the larger deviation” does not compare the consequences of the two choices. Unknown signals can include the negative-edge cohort O4 was introduced to withhold. Neither the historical edge nor the stated read-error test establishes that delivering unknowns is preferable.

The instruction “the re-check counts unknown” is also conditional on persistence succeeding. save_signal returns 0 without writing if bd_ready is false (src/booksmart/signals/repository.py:50); the existing live block logs save exceptions and continues at src/booksmart/main.py:5812. Under exactly the whole-store outage offered as the fail-open example, the new unknown marker may never reach a signals row. An empty weekly unknown count cannot certify that no fail-open delivery occurred.

**Concrete failure:** a database disturbance can disable O4 for the affected signals and remove those decisions from the proposed SQL audit, yet the planned re-check reports zero unknowns.

**Required change:** my recommendation is to fail closed on the **new signal-delivery leg** when classification is unavailable, while retaining tracking, attempts, and attempted persistence; this matches the stated purpose of suppressing an unverified negative cohort. This is a policy recommendation, not a statistical result proved by D517. If fail-open is retained, explicitly record that choice and test read exception, deadline, no matching row, bd_ready false, and save failure separately. Count classification failures in operational telemetry independent of the failing signals store, and distinguish “not observed because no row was saved” from zero. Do not delete the tracked head in either direction.

### M4 — The weekly check drops missing-directive rows and is verified only on an empty new-feature population

**Lands on:** O4-10; Steps 8 and 13; success criterion 5.

scripts/sql/signal_directive_lag.sql:43 uses an inner JOIN LATERAL, followed by an inner runs join at :50. An emitted mech row with no qualifying directive—the specified unknown/no-rows case—vanishes from the output. Adding two SELECT columns does not repair that loss. The current CSV loader at scripts/reemission_split.py:869 only keeps rows with a nonempty mins_since_flip, so even changing the join alone would not preserve an unknown for a reader built in that shape.

Step 8 verifies the new reporting code exclusively on pre-deploy rows whose rule_class is NULL and expects “0 rows with a rule class.” A reader that ignores both new columns can satisfy that test. No red test or mutant is specified for reporting disagreements, unknowns, withheld rows, or absent markers. O4-3 also requires disagreement row IDs; O4-10's implementing summary only names counts.

**Concrete failure:** precisely the records that should explain a fallback are omitted, and a broken agreement reader can ship green until the weekly check is needed.

**Required change:** start the audit from all in-scope persisted signal IDs, preserve unmatched directives with left joins, and retain rule metadata independently of whether a lag exists. Define a separate unclassifiable category and how unknown is counted against it. Add red-before-green CSV/report cases containing first, repeat, unknown/no-directive, deliberate disagreement, true/NULL suppression values, and pre-deploy rows, with exact disagreement IDs and denominator checks. Mutate the reader to discard rule columns and to drop unmatched rows; both must fail.

### M5 — The claimed M1 kill cannot reach its named assertion

**Lands on:** O4-1 guard; O4-13/T1 and M1; Steps 4 and 6.

M1 returns None before the insertion. T1 is ordered to call the delivery helper with the result, then assert the persisted marker, then ask for the next candidate's failed_gate. A literal helper call with None fails while accessing the signal; if the test instead follows main.py's existing None guard at :5784, the missing-persisted-marker assertion fails before the failed_gate assertion. Neither demonstrates the promised “killed by T1's MECH_POSITION_OPEN assert.”

This does not mean the early failure has no value; it means the named evidence for the load-bearing constraint is not what this test sequence can produce. The test also needs to hold the directive/bias and unhit geometry stable so another mech gate or a completed position does not obscure the seam (src/booksmart/ai/orchestrator.py:1146; tests/ai/test_mech_candidate.py:518).

**Concrete failure:** a mutation table can record M1 as killed by an incidental None dereference or missing-row assertion, leaving the advertised tracking-behavior proof unperformed.

**Required change:** arrange the full generation attempt, invoke delivery only if a signal was returned, and then test the next candidate's observable gate before any assertion requiring that returned signal or saved row. Separately assert persistence and non-delivery in the normal case. Record exact failure locations for M1 and M1b. Include the inverse control without an active head so MECH_POSITION_OPEN cannot be hardcoded and still satisfy the guard.

### M6 — The prefactor and actual flag wiring are not behaviorally exercised by the stated gates

**Lands on:** P51; O4-13 prefactor and T5; Steps 1, 3, and 5.

The extraction's proposed dependencies are plausible: the block needs signal, snapshot, slot_at, the save function, logger, the LOW predicate, and the broadcast/config values visible in src/booksmart/main.py:5798. No inherently unpreservable closure behavior was found. But “same statements, same order” is an implementation instruction, not the verification the plan claims to have established.

The named existing AST tests check the generate_signal provenance argument (tests/test_specialist_live_runtime.py:392) and the stale-feed gate (:757). They do not execute the save/broadcast block. T3 later supplies the new helper's flag directly. T6 checks Pydantic binding. T5 only counts a helper call. Passing a literal False from the live loop, omitting await, or sending a second broadcast outside the helper is not behaviorally covered by those proposed tests.

The plan also overstates that any ASSERT edit necessarily proves a bad test: that conclusion is valid only after the extraction's equivalence is demonstrated. A bad argument binding is a behavior change even if the statement names are unchanged.

**Concrete failure:** correct helper-level tests coexist with a production caller that never suppresses, or with a prefactor that changed exception/await behavior before the red tests were introduced.

**Required change:** keep the prefactor alone and leave test files untouched as required, but add a recorded differential probe of the original block and extracted helper using fake save/broadcast dependencies: success, LOW, reversal exemption, save exception/zero return, and broadcast exception. Compare calls, order, arguments, and exception propagation. After that commit, add a behavioral one-iteration caller check proving the configured on/off value reaches the helper and that exactly one delivery is possible. A harmless helper rename/extraction should leave these assertions unchanged.

### M7 — The rollback flag leaves the new read on the critical path

**Lands on:** O4-9; Risks:564–565; Steps 11 and 12.

O4-9 explicitly keeps classification running when the flag is off. This is coherent for collecting agreement data, but it means the advertised quick rollback does not remove the new failure/latency dependency. If directive_run_start is slow or defective, recreating with AI_SUPPRESS_FIRST_LOOP_DELIVERY=false still executes it before saving/sending.

The rollback recipe also needs a concrete way to create the env key: this plan ships using a code default and expects no override. A substitution that only replaces an existing assignment changes nothing if the key is absent. I did not inspect either protected env file and make no claim about its actual contents.

**Concrete failure:** the operator follows the documented rollback and the delay remains; an absent-key substitution can additionally leave suppression on. Default True means the behavior activates on the deployment recreate, so these are activation-time concerns.

**Required change:** distinguish “resume future first-loop deliveries while still auditing” from “remove the new classifier dependency.” Supply and test an emergency rollback that bypasses the new read or restores the prior known image. Specify an operator-managed idempotent upsert of the exact flag, rather than assuming an existing assignment, and verify the effective AIConfig value inside each product process. Preserve the historical suppressed markers; do not send old withheld signals or revive their lifecycle notices during rollback.

## Minors

### N1 — Database tests are incorrectly declared small

**Lands on:** O4-13 “All small”; T0, T1, T3; Steps 2 and 4.

T0 explicitly creates database tables through bd_session (tests/conftest.py:90–94); T1/T3 use real stores, and the generation harness reads wall-clock timestamps (src/booksmart/ai/orchestrator.py:1705). An in-memory SQLite database still violates this task's explicit small-test definition of no database. These are not small merely because no remote socket is used.

**Concrete failure:** the implementer cannot honestly supply the required test-size declarations, and SQLite-only tests appear to cover PostgreSQL isolation/dialect behavior they never exercise.

**Required change:** label database integration tests with the permitted larger size, freeze/arrange time explicitly, and reserve small for the pure classifier and dependency-fake delivery checks. Add the PostgreSQL integration cases required by B3 separately; no need to duplicate every pure boundary case on a live stack.

### N2 — The post-deploy criterion confuses a missing message with an O4 defect and omits the required lifecycle observation

**Lands on:** success criterion 4; Step 12.

Step 12 calls a repeat row without a Telegram message a defect, but O4 explicitly preserves the LOW gate (src/booksmart/main.py:5818) and flag-off behavior. A known healthy suppression path therefore produces that same absence. Telegram delivery failure is also different from an O4 classifier failure.

Conversely, success criterion 4 requires a signal_events row when the withheld signal first hits a level; Step 12 checks only the signal row, missing Telegram message, and log line. It never schedules or verifies that lifecycle observation.

**Concrete failure:** the check can raise a false O4 incident for a healthy LOW suppression and can declare the deployment verified without proving that its withheld cohort remains scoreable.

**Required change:** make the check conditional on the effective flags, O4 class, existing LOW decision, and observed send result. Inspect the first withheld signal's persisted lifecycle event when it occurs, and mark that check pending until then rather than silently satisfying it with the signal row alone. No change to trader-facing copy is required.
