# Prior findings, 2026-09-13 weekly signal review

Extraction with citations from the 2026-09-05 diagnosis (classes A to K, options O1 to O10),
`docs/market-dynamics-ledger.md` entries 8.40 to 8.62, and `docs/work-inventory.md` decision
rows D506 to D566. Week's image boundary: `a9698f44` (D527, deployed 2026-09-07T06:28:59Z).
"in week image" reports whether a named sha is an ancestor of `a9698f44`.

| id | finding | status | ruled by | implementing commits | in week image | citation |
|---|---|---|---|---|---|---|
| A | Ten constructed and seven EP signals sent while feed lag reached 3,451s; several already past stop or T1 at send. | deferred | D520 | 588ccaf7, 1c266c20, f9920705, 8adc7df4 | yes | docs/signal-review/2026-09-05/diagnosis.md:105 |
| B | Shadow mode sent 23 signals the floor had refused; refused signals reached T1 first more often than accepted ones. | no ruling found (grep: `\bO5\b` over docs/work-inventory.md) | no ruling found | none named | n/a | diagnosis.md:132 |
| C | Volatility floor failed open on a stale average; atr_points and stop_floor_ticks null on 8 of 45 rows. | deferred | D520 | 588ccaf7, 1c266c20, f9920705, 8adc7df4 | yes | diagnosis.md:147 |
| D | Emission score restates the directive's conviction word and reads nothing else on 45 rows. | adopted-not-built | D508 | none named | n/a | diagnosis.md:156 |
| E | Half the week's signals are re-emissions; first-of-thesis 32% T1-first against repeats' 70%. | applied | D517 (adopted); D556 (implemented) | 1e3bb2e2 | no | diagnosis.md:166 |
| F | Live record disagrees with the tape on 19 of 45 rows and labels 9 of 14 T3-payers INVALIDATED. | applied | D519 | 36b1da77, aed11688, b81655a6, 4af71ce2 (D519); extended by cad9b52d, be696087, e2222a31, 133bf0a3, 43b96cda (D525) and d3e82ba6, bbca18ed (D526) | yes | diagnosis.md:180 |
| G | Constructed plan resolves inside one hour's noise; stop at 0.65 to 0.80 hourly ATR, T1 the same distance. | rejected | D508 | none named | n/a | diagnosis.md:196 |
| H | Shorts underperformed longs in an up week, 44% against 56% T1-first, on 18 signals. | deferred | D516 | none named | n/a | diagnosis.md:210 |
| I | EP emissions fire in bursts; a session budget of 3 was spent inside one impulse on 31 emissions. | rejected | D518 | none named | n/a | diagnosis.md:217 |
| J | Construction is inert on every product; H5_NO_RECIPE fires on 45 of 45, gate refused by profiles.py. | adopted-not-built | D508 | none named | n/a | diagnosis.md:226 |
| K | Plan stops asking at the third target; tape ran a median 1.32R past the last target reached, 5.80R on T3 payers. | deferred | D508 | none named | n/a | diagnosis.md:233 |
| O1 | Fail closed on a stale tape (addresses A, C). | deferred | D520 | 588ccaf7, 1c266c20, f9920705, 8adc7df4 | yes | diagnosis.md:347 |
| O2 | Stop tracking a signal at T3 and sample the whole second (addresses F). Second half (one-print miss) has no implementing row. | applied (shipped, not deployed) | D519 | 36b1da77, aed11688, b81655a6, 4af71ce2 (first four of nine); extended by D525, D526 | yes | diagnosis.md:369 |
| O3 | Collapse the score to the one input it has (addresses D). Council keeps E1, drops E3 and E4, reversing the recommendation. | adopted-not-built | D508 | none named | n/a | diagnosis.md:381 |
| O4 | Test whether the first emission of a thesis should wait (addresses E). | applied | D517 (adopted); D556 (implemented) | 1e3bb2e2 | no | diagnosis.md:401 |
| O5 | Decide what shadow mode on ES and NQ is for (addresses B). | no ruling found (grep: `\bO5\b` over docs/work-inventory.md) | no ruling found | none named | n/a | diagnosis.md:414 |
| O6 | Put the stop and T1 at the horizon the directive was scored on (addresses G). Rejected as framed: reasons about an hourly ATR the code does not compute. | rejected | D508 | none named | n/a | diagnosis.md:423 |
| O7 | Unblock the trend evaluation (addresses H, DE-55). | deferred | D516 | none named | n/a | diagnosis.md:438 |
| O8 | One episode emission per level per side per hour (addresses I). | rejected | D518 | none named | n/a | diagnosis.md:446 |
| O9 | Delete the construction gates or make them reachable (addresses J). Binary rejected both directions, replaced by a reachability audit. | adopted-not-built | D508 | none named | n/a | diagnosis.md:458 |
| O10 | Add a fourth rung at the nearest printed key level past the third target (addresses K). Priced +1.39R all rows, -0.87R excluding row 443. | deferred | D508 | none named | n/a | diagnosis.md:467 |
| 8.40 | Late feed produces internally consistent, already-dead signals; live tracker judges them on the same late prints. | measured-only | none | none named | n/a | docs/market-dynamics-ledger.md:6714 |
| 8.41 | T3 payer recorded INVALIDATED because nothing terminal happens at T3; stop check continues after the ladder completes. | measured-only | none | none named | n/a | :6747 |
| 8.42 | Emission score restates directive conviction three times; tier is the conviction relabelled, on 45 decision_json rows. | measured-only | none | none named | n/a | :6763 |
| 8.43 | Half the week's signals were re-emissions of a sent thesis; repeats outperformed originals, 32% against 70% T1-first. | measured-only | none | none named | n/a | :6789 |
| 8.44 | Constructed plan resolves inside one hour's noise: stop at two thirds hourly ATR, T1 the same distance the other way. | measured-only | none | none named | n/a | :6809 |
| 8.45 | Tape ran a median 5.8R past the third target on 14 signals reaching it; brief named a reachable level past it on 5. | measured-only | none | d70a02be, 865e47c1 | yes | :6835 |
| 8.46 | Reference LLM call had no directional edge over the mech synthesizer; apparent NQ edge was a bin-count artefact (85 cells against 24). | measured-only | none | 3320e08a | yes | :6884 |
| 8.47 | First signal at a directive flip loses (32.5% T1-first); repeat over a stopped prior does not (55.2%), p=0.0028. | applied | D517 | none named | n/a | :6914 |
| 8.48 | Same-level re-emission bursts within an hour were the direction paying, not noise; every burst net profitable. | rejected | D518 | none named | n/a | :6934 |
| 8.55 | GC's 60-minute adverse excursion in the London morning is 6.3 points at the median, n=149. | measured-only | none | none named | n/a | :7275 |
| 8.56 | Trading day divides into 46 half-hour slots whose available movement varies seven-fold; not one carries a direction. | measured-only | none | none named | n/a | :7308 |
| 8.57 | London morning is the weakest block on two independent outcome measures; carries the easiest targets, not the hardest. | measured-only | none | none named | n/a | :7427 |
| 8.58 | Reaching 2R before 1R is a property of the clock and varies four-fold across the day; London genuinely poor on the tape. | measured-only | none | none named | n/a | :7480 |
| 8.60 | Break-and-accept is two minute closes; trails its own tape at an hour (-7.2 lift) while loading on ES is one flurry. | measured-only | none | none named | n/a | :7594 |
| 8.61 | No episode type precedes more movement than the hour around it already carries; break-and-accept is a symmetric fade of a fifth of a T3. | measured-only | none | none named | n/a | :7653 |
| 8.62 | What the bias ledger emits fades at one hour (-0.41 z-5.1); filing an accepted break for the other side removes the fade without adding an edge. | measured-only | D565 | none named | n/a | :7701 |
| D506 | First weekly signal review run and closed over 45 constructed and 31 EP signals since `5f29deb4`; ten options routed to the operator. | recorded-no-action | none | none named | n/a | docs/work-inventory.md:536 |
| D508 | Two-model council over D506's ten options returns a merged verdict, corrects five diagnosis numbers; three options reverse the recommendation. | recorded-no-action | none | none named | n/a | :534 |
| D513 | score_directives.py's cell key gains primary_p; Murphy decomposition was order-dependent (19 distinct cells against 48 forecast vectors). | applied | none | none named | n/a | :541 |
| D515 | DE-59 answered NO: reference LLM call has no directional edge over mech synthesizer; apparent NQ edge is a bin-count artefact. | measured-only | none | 3320e08a | yes | :543 |
| D516 | O7's score half does not happen now and needs no code; trend_1h already persisted; weighting deferred to DE-54's re-run, ripe about 2026-10-04. | deferred | none | none named | n/a | :544 |
| D517 | O4 ADOPTED: first emission after a directive flip records and does not send; firsts 32.5% against repeats' indistinguishable-from-coin, p=0.0028. | adopted-not-built (at this row; applied via D556) | none | 5cf6f5ab, 98e96040, 83145010 (pre-registration, report, predicate confirmation; analysis artifacts, not code) | yes | :545 |
| D518 | O8 REJECTED, both pre-registered rules and their union; every one of six bursts profitable; dedup removes the week's returns; closed not deferred. | rejected | none | 5cf6f5ab, b3f08b1b, 1be67503, e803806a | yes | :546 |
| D519 | O2 implemented: a completed ladder is written CLOSED at the same persist as the completing target hit, preventing a later stale STOP_HIT. | applied (shipped, not deployed) | none | 36b1da77, aed11688, b81655a6, 4af71ce2 | yes | :547 |
| D520 | O1 implemented: every signal_attempts row and emitted payload carries atr_reason from a nine-code closed vocabulary; fail-closed emission gate explicitly not built. | deferred | none | 588ccaf7, 1c266c20, f9920705, 8adc7df4 | yes | :548 |
| D525 | Build council fix-first verdict implemented: closes complete ladders at the REHYDRATION boundary (extends O2); richer ATR seam healthy-value arm (extends O1). | applied | none | cad9b52d, be696087, e2222a31, 133bf0a3, 43b96cda | yes | :553 |
| D526 | Weekly scorer's clash detector taught the terminal CLOSED status, exempting signals that genuinely completed and then stopped from spurious unexplained rows. | applied | none | d3e82ba6, bbca18ed | yes | :554 |
| D527 | DEPLOYED `a9698f44-dirty` on 2026-09-07 06:28:59Z; alembic 0044 to 0045 applied, atr_reason column live; defines the week's image boundary. | applied | none | none named (deploy row; a9698f44 is the boundary itself) | yes (definitional) | :555 |
| D539 | parse_brief_directive (bias_tracker.py) carries three defects; RECORDED AND DEFERRED. | deferred | none | none named | n/a | :567 |
| D544 | R re-priced on emission slot, not ATR alone; stop_source is structure on 70 of 70 signals; RECORDED AND DEFERRED. | deferred | none | none named | n/a | :572 |
| D545 | Silenced or gated signals must be recorded before any slot gate ships; RECORDED AND DEFERRED, partly implemented via D548. | deferred (partly implemented) | none | f0f24a5a | no | :573 |
| D548 | Target ladder collapses to about 1R when the min_t1_ticks floor binds; both reject-geometry and achieved-multiple-label options IMPLEMENTED; new code H4_RISK_UNDER_MIN_T1. | applied | none | 4db1a4e6, a7225054, 75633a46, f0f24a5a, c6b9eef3, 3bd2e2a1, 94eec315, 85a4719f, 4863d763, caf7cc52, ca2d043d, 4437fc3f, eccf763f, 10e613a3 | no | :576 |
| D552 | Stop three ticks from entry reaches signal construction, untested, upstream of D548; floored cohort stops out 72.2% against clean 55.8%. OPENED, NOT DIAGNOSED. | deferred | none | none named | n/a | :580 |
| D556 | Mech signal in the first loop after a directive flip is classified, persisted, withheld from Telegram; carries D517 into the live loop. | applied | D517 | 1e3bb2e2 | no | :584 |
| D558 | D548's F3: severity INVERTED, payload is the outlier not row or ladder; proposed structural fix REJECTED, ships as one logger.warning. | applied | none | a1f7d19e, 302f3fd0, e44df8ba | no | :586 |
| D562 | Mech calendar facts read the NYSE cash calendar, not the Globex table, for 2026-06-19 and 2026-07-03; CME_HOLIDAYS_2026 wrong on both dates, not corrected. | recorded-no-action | none | 3c1c5709, 463d77a7, 7aa48847, 8f3e1021 (step 8's own commits; this row's own call changes no code) | no | :590 |
| D565 | Bias ledger: PROMOTED BREAK_ACCEPT files on the opposite case; fade_promoted_break_accept defaults True; not deployed, src/ hold question OPEN. | applied (not deployed) | none | none named (row cites "the green sha" with no literal hash) | n/a | :593 |
| D566 | replay_ledger.py and score_ledger_output.py read each product's conviction threshold off its template instead of a stale hardcoded copy (ES 0.88 against deployed 0.40). | applied | none | none named (row states shas are "appended at close" and are absent from the read text) | n/a | :594 |

## Excluded

**Ledger entries excluded** (heading read, body checked, no bearing on signals, emission,
targets, stops, tiers, directives, episodes, or the bias ledger): 8.49 (Friday calendar activity),
8.50 (gold expiry-day activity), 8.51 (minute-bar label convention), 8.52 (outside literature on
expiration), 8.53 and its 8.53a amendment (quote-versus-book disagreement rate, heatmap sampler
artefact), 8.54 (gold option termination weekday), 8.55 second occurrence at line 7388 (options
chain OI-after-reopen mechanics), 8.59 (resting book outside the heatmap band).

**D-numbers excluded** (signal path checked; heatmap, deploy, journal, options-feed, docs
tooling, test infra and process rows excluded): D507, D509, D510, D511, D512, D514, D521, D522,
D523, D524, D528, D529, D530, D531, D532, D533, D534, D535, D536, D537, D538, D540, D541, D542,
D543, D546, D547, D549, D550, D551, D553, D554, D555, D557, D559, D560, D561, D563, D564.
D509 to D512 were confirmed by reading, not assumed from the number: all four are heatmap shader
and Telegram-monitoring-routing rows with no bearing on the signal path.

**Shas that failed to resolve:** none. All 43 shas collected from the included rows (39 from the
O-item and D-row implementing-commit lists, plus 4 from D562's step-8 citation) returned exit 0
or exit 1 from `git merge-base --is-ancestor <sha> a9698f44`; none returned any other exit code.
