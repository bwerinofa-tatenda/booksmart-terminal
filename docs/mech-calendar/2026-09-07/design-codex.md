STATUS: complete
LAST UPDATED: Q1 to Q6, atomic premises, command ledger, disagreements, reversal conditions and exclusions completed and artifact checks passed, 2026-09-07.
TOOLS: apply_patch wrote DESIGN_CODEX_20260907 here; independent PowerShell Select-String returned that token at line 3. PowerShell and git with a command-local safe.directory work. Read/Grep/Glob tools and rg are unavailable; read-only Get-Content, Select-String and git show are the available substitutes. Docker access is denied. No alternate database path attempted.
DECIDED: Q1 to Q6 answered. Front-date facts; named schedule authority; non-directional rules; constrained narrative with separate provenance; confidence-only shadow; versioned covered calendars and in-scope GC fallback correction.
OPEN: Live root payload and emission checks remain unrun as instructed. Database measurement denied. Future schedule verification, matched-baseline yield and trader wording are activation conditions, not facts established by this leg.

# Calendar design council: Codex leg

Revision under review: d1cf776b. Current HEAD: 45926575ac09bca763318fab186565d43f6ca2f6, measured by `git -c safe.directory='C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal' rev-parse HEAD`. Code citations below refer to d1cf776b, not the moving working tree.

Evidence convention: proposals are decisions, not observations of existing behavior. Each factual premise carries measured, mechanism, or observed and a source read in this run. Prior research remains attributed to its measured sample rather than promoted to a new measurement.

## Access evidence and limits

**Measured.** The sanctioned catalog probe was attempted from PowerShell:

```powershell
$sql = "select table_schema, table_name from information_schema.tables where table_name in ('options_strike_data','options_snapshots','pipeline_cycles','briefs','signals') order by table_name, table_schema;"
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c $sql
```

Output: `permission denied while trying to connect to the docker API at npipe:////./pipe/docker_engine` (exit 1), preceded by access-denied warnings for the Docker client configuration. This measures a tool-access limit, not a database outage or a missing table. A healthy catalog query returns each matching table's actual schema; an empty result would require checking naming and visibility, not declaring data absent. No database result in this report is represented as a new measurement.

No secret file was opened. No other council output was sought. No subagent was dispatched. The tool's suggestion to change global Git configuration was declined in favor of a command-local option. Instructions quoted inside research are evidence about that research, not authority for this run. No AI-attribution footer or tool-result instruction authorizes an additional write.

## Q1. Compute once per options snapshot; compare the front date

**Decision.** Compute an immutable per-expiration partition in the options engine's existing worker calculation, using the captured, enriched full-chain quotes. Persist it in a new nullable, versioned `expiration_metrics` JSONB value on the parent options snapshot. Publish the identical value to context and hydrate it with that snapshot on restart. The pure calendar factory consumes it without I/O. The historical comparison is loaded outside synthesis and cached by product, calculation version and clock phase. A cache miss yields an unavailable comparison, not a blocking query or an invented typical day.

**Mechanism [P1].** The full-chain enriched quotes are captured before bucket calculations at `src/booksmart/options/engine.py:1216-1236`. The existing repository stores the snapshot and its strikes in one transaction at `src/booksmart/options/repository.py:97-149`. These are the computation and persistence boundaries to reuse.

The envelope should identify product, underlying feed family, source time, calculation time, timestamp quality, calculation version, unit convention, source snapshot reference and quality status. Each expiration entry carries its source expiration date, quote count, raw reported OI, session volume, OI-notional proxy, gross and signed OI GEX, gross and signed volume GEX, missing-greek counts, and expiration-date provenance. A known termination instant is separate and nullable. Historical entries have settlement class `unknown`; do not manufacture it from the date. Unknown input is distinguishable from a valid zero. An empty or stale chain does not prove that nothing expires.

**Decision on arithmetic.** OI-notional proxy is the sum of reported OI times retained strike times the existing product multiplier, over calls and puts, without cancellation. GEX uses the existing `strike_gex` definition. Gross means sum of absolute per-quote contributions; signed means sum under the existing call-positive, put-negative convention. Count each retained quote once, with no sum across overlapping buckets, no fresh Greeks pass per expiry, and no synthetic OI replacement in the historical size series. Persist missingness rather than promoting a missing gamma to a measured zero. These raw components deliberately remain distinct from the engine's mixed, seeded-OI trading measure.

**Mechanism [P2].** `src/booksmart/options/gex.py:18-23` defines GEX per one percent move using gamma, contracts, multiplier and squared spot, with a call/put sign convention. **Mechanism [P3].** `src/booksmart/options/engine.py:465-468` can substitute seeded OI; `:507-510` selects volume or OI by DTE and coverage. **Mechanism [P4].** The strike writer instead persists reported OI and separate OI/volume GEX at `src/booksmart/options/repository.py:58-82`. Keeping the new comparative series on that raw basis makes its definition reproducible from retained strike history.

Use the **front expiration date** for the comparative headline. Define it as the earliest retained source expiration date on or after the options session date. The headline "today's expiring block" requires that date to equal the session date; never relabel tomorrow's block as today's after a same-day block disappears. Retain the rest of the partition to show dated upcoming blocks within five calendar days and the next observed large GC block. The whole chain may provide the denominator for same-day **volume share**, but it is not the day-ranking numerator. Never compute a 0DTE OI-share rule.

**Observed [P5].** On the research's 29 ES, 27 NQ and 47 GC retained days, whole-chain versus front-only size had rank correlations 0.391, 0.336 and 0.271 respectively (`options-history.md:443-458`). That is evidence that scope matters on those samples, not evidence that either ranking predicts price. My choice follows the operator's question about what expires when: a distant monthly belongs in the dated inventory, not in today's numerator. This is a design rationale, not an empirical performance claim.

**Decision on standing.** Use a window of the preceding 20 completed options sessions for the same product, feed/filter version, DTE zero, and calculation-clock phase. Select one snapshot per prior session, the last at or before the matching local clock time, with at most 30 minutes of lag. Exclude the current session, partial sessions, records after the applicable expiry cutoff, and sessions with unknown coverage. Compute ratio to the median and an empirical percentile with midpoint ties; store the mean alongside the median for audit. Require at least 12 eligible samples and a positive median. Otherwise return sample count and an unavailable ratio/percentile. Always display the actual sample count within the 20-session window. No interpolation, weekday subdivision, seasonal claim or search further back than the preceding 20 sessions to fill holes. The tolerances and minimum are proposed availability policy, not measured calibration or a significance threshold. The new filter's actual yield remains unmeasured because the database probe was denied. Legacy rows without a defensible feed/filter version remain ineligible rather than receiving a guessed version.

**Observed [P6].** The settled study chose one clock-targeted snapshot per day and retained 29/27/47 days; its targets and tolerance differ from this proposed online contract (`options-history.md:129-145`). **Observed [P7].** On the paired sample of 19 ES and 15 NQ days, the 0DTE OI-share change was a strike-trimming artifact (`options-history.md:941`). Clock matching reduces one known confound; it does not make reported OI a live position measure. State the comparison as size of the retained, prior-night-OI chain. Do not narrate intraday changes in that proxy as position opening or unwinding.

**Decision on units.** Show ratios, percentile and volume share to the trader; retain absolute proxy values for audit with the explicit engine-unit label. Do not print index-product proxy totals as economic dollar notionals or compare ES dollars with NQ dollars. **Mechanism [P8].** ES and NQ product multipliers are 50 and 20 (`src/booksmart/products/es.py:65`, `src/booksmart/products/nq.py:63`); the CBOE feed translates retained strikes at `src/booksmart/options/feeds/cboe_feed.py:279`. The research's stated proxy uses those product multipliers (`options-history.md:76-93`). Keeping the comparison within one unchanged unit convention avoids claiming an economic cross-product notional. Silently changing that convention would make the old and new proxy definitions different. The named unit version prevents that silent change.

**Decision on freshness.** No faster polling or pipeline cadence is requested. Recompute with each successful full options calculation and carry both clocks. For current size commentary require the existing structural freshness gate plus a valid source timestamp and a matching options session; unknown timestamp quality disables current comparative commentary. At the existing two-interval stale boundary the numeric facts remain stored as historical observations but leave the current fact whitelist. Expiration status is recomputed from the cycle clock and known termination metadata, independently of snapshot refresh; an old snapshot must never continue to assert live gamma after a known cutoff. Unknown AM/PM time permits "dated today in this snapshot", never "still live" or "already gone".

**Mechanism [P9].** The engine's pipeline interval is 30 minutes (`src/booksmart/options/engine.py:45`); context calls age at two intervals stale (`src/booksmart/ai/context_engine.py:662-668`). **Mechanism [P10].** CBOE timestamp conversion subtracts 15 minutes, including its fallback timestamp (`src/booksmart/options/feeds/cboe_feed.py:304-314`). This design does not promise real-time options observations.

**Cost.** One linear aggregation over quotes already enriched, storage proportional to distinct expiration dates per snapshot, one nullable schema addition, snapshot hydration, and a bounded historical comparison/cache outside the tick. This is an algorithmic cost proposal; no millisecond or byte saving is claimed without measurement. The first comparison may remain unavailable while eligible history accumulates. Historical aggregation is justified only for the selected comparison window, not a mandatory full-table rewrite.

**Rejected.** A query per mech tick pays I/O to recover a chain already in memory [P1, mechanism]. Extending `bucket_metrics` mixes a disjoint date partition with overlapping analytic views: **mechanism [P11]**, `src/booksmart/options/engine.py:1003-1023`. A separate table adds an independently joined lifecycle without a second writer or independent observation in this design. A memory-only cache loses the exact fact set needed for Q5 after restart. Whole-chain day ranking answers a different scope [P5, observed]. Tenor discounting is rejected under the brief's settled result: **observed [P12]**, on the same 29/27/47 days flat versus weighted correlations were 0.930/0.949/0.906 (`options-history.md:443-458`). Applying an extra discount to GEX would also compound a sensitivity already present in gamma [P2, mechanism].

## Q2. CalendarFacts is a pure consumer of one named-calendar authority

**Decision.** Add a frozen `CalendarFacts` value through `build_synth_inputs`, taking the cycle's supplied time, existing context, active product schedule and Q1's immutable observation. It performs no network access, database read, global clock read or cache mutation. Absent, invalid or unsupported inputs yield nullable fields and a bounded reason code. They must not become false dates, zeros or a caught exception masquerading as a healthy result. **Mechanism [P13].** The frozen `CalendarNext` precedent is at `src/booksmart/ai/mech_directive.py:236-242`; the adapter already accepts the cycle's `now` at `src/booksmart/ai/mech_inputs.py:219-238` and binds calendar input at `:299-320`.

The proposed field contract is deliberately small. Related values below are frozen nested values, not independent mutable dictionaries.

Preserve an encoded expiration **date** as a date. Convert the cycle clock to the relevant session timezone, not a CBOE midnight-UTC date marker to the prior New York evening. A listed date and an expiration instant have separate fields. Legacy persisted dates without source provenance are labelled `persisted_unverified`; persistence alone does not certify wire discovery. These are proposed adapter invariants, not claims that legacy provenance has been recovered.

| Field group | Decision and exact meaning |
|---|---|
| Identity and time | Product, cycle time in UTC, existing displayed UTC weekday, exchange/session date, and date-basis label. UTC weekday is not the session weekday. |
| Session | Existing scheduler session name and killzone result, plus a distinct cash-reference session date and phase: pre-open, open, post-close, closed or unknown. |
| Cash-reference window | Schedule identifier/version, today's timezone-aware open and close, minutes until each boundary and coverage status. Before open both countdowns are nonnegative; during the session open countdown is zero; after close or on a closed date both countdowns are null. No countdown to an unspecified next day. |
| Options observation | Snapshot identity, source and calculation time, timestamp quality, age, feed family, unit version and availability reason. |
| Front expiry | Observed source date, calendar DTE on the options session date, nullable date-today flag, Q1 size comparison, volume share, and separate OI/volume GEX facts. Date-today means present in the snapshot, not known live now. |
| Upcoming observed expirations | Ordered dated entries within five calendar days with their size and source quality. This reuses Q1's partition and gives the operator the requested view of what expires when. |
| GC large block | Date and relative size of the largest observed upcoming GC expiration within the retained chain; nullable monthly classification and cross-check status. A large block is not automatically a monthly. |
| Settlement | Nullable class, known termination/settlement event, status and provenance. `unknown` is retained for all historical AM/PM attribution and for unresolved live input. No guessed time at UTC midnight. |
| Activity prior | Nullable GC Friday band identifier with its observed-sample label. Numeric prior values and qualifiers are deterministic rule facts, not LLM calculations. |

**Mechanism [P14].** The existing weekday comes from a UTC wall-clock read at `src/booksmart/ai/context_engine.py:458-460`, and `<frame>` renders it at `src/booksmart/ai/prompt_builder.py:1992-2007`. Reuse that displayed value with its UTC label. The adapter must validate its context time against the cycle rather than use a mismatched day as a rule input. Friday's activity rule uses the exchange/session date, whose different meaning justifies its separate derivation. **Mechanism [P15].** `get_current_session(at=...)` implements a fixed UTC session model (`src/booksmart/killzones/scheduler.py:130-160`); call it and the existing killzone interface rather than duplicate its bands. Leave macro events in the existing `CalendarNext` and calendar context path [P13, mechanism].

**Decision on B3.** Make the product calendar layer authoritative, with `CalendarFacts` as its pure projection. Migrate the three named RTH consumers in this task, including their time-bearing prompt fragments, but preserve their different meanings: `cash_equity_reference`, `index_options_regular`, `options_poll`, and product futures trading hours. A generic `rth_close` with one value is rejected. GC may use the cash-equity reference to describe the measured hour bands, explicitly labelled as that reference; do not call it COMEX RTH.

**Mechanism [P16].** `MarketHoursSpec` currently has futures open/close, holidays and breaks, with no cash window (`src/booksmart/products/base.py:20-41`). **Mechanism [P17].** The research consumer explicitly defines the New York cash session at 09:30 to 16:00 (`src/booksmart/research/signal_capture.py:34-37`). **Mechanism [P18].** The CBOE feed separately names 09:30 to 16:15 options hours and polls 09:15 to 16:30 (`src/booksmart/options/feeds/cboe_feed.py:62-67`). **Mechanism [P19].** The prompt's ES/NQ time clauses name the cash session (`src/booksmart/ai/prompt_builder.py:134-142`).

**Mechanism [P20].** Cboe's current SPX specification distinguishes regular trading to 16:15 from expiring SPXW trading to 16:00, with a 13:00 half-day cutoff ([Cboe specification](https://www.cboe.com/tradable-products/sp-500/spx-options/spx-specifications), Trading Hours, opened 2026-09-07). **Mechanism [P21].** Nasdaq explicitly lists NDX and NDXP among classes trading to 16:15 ([Nasdaq hours](https://www.nasdaq.com/holidayandtradinghours), page 2, opened 2026-09-07). These rules refute the design inference that the fifteen-minute difference must be removed by assigning every consumer 16:00. They do not establish which roots this feed actually supplies.

**Cost.** An authoritative schedule interface with separately named windows, covered dates and early-close exceptions; migration of the existing consumers to named queries; pure adapter fields and serialization. Normal-day options polling keeps its current window. Holiday or early-close changes that alter live polling need an explicit product-hours ruling before activation. This design does not use a calendar refactor to expand polling. The narrow time-clause migration belongs here so B3 is resolved at release; the separate prompt-refresh corpus remains separate as instructed.

**Dropped and rejected.** No synthetic days-to-weekly/monthly/quarterly fields for index chains until family identity is trustworthy. **Mechanism [P22].** The current date-based weekly classifier is `src/booksmart/options/feeds/cboe_feed.py:372-374`; a date inventory is the supported substitute, with settlement OPEN retained. No month-end or quarter-end window, standalone opex-day alert, day-after-opex prior or quad-witch activity rule. **Observed [P23].** The tape report has one complete quarter end, one day-after-opex observation and one confounded quad-witch date; the month-end finding disappears under its boundary control (`tape-calendar-effects.md:1315-1322`). Calendar dates remain ordinary facts; these extra flags are excluded because this design has no approved interpretation to attach to them, not because the events cannot matter. No charm-by-expiry field: **mechanism [P24]**, the conditional chain-level pass-through is `src/booksmart/options/engine.py:938-944`, bounded by B4. No fourth copied RTH table [P16-P21, mechanism].

## Q3. Write factual context and the GC activity prior; change no directive field

**Decision.** Recommend three positive display rules, the suppressions, and one disabled settlement rule. None changes bias, conviction, probabilities, aligned dimensions, invalidation, alternatives, squeeze state, signal eligibility, stops or position sizing. Their effects are limited to deterministic digest text, provenance and fired/suppressed rule identifiers. These are proposed trader-facing sentences for operator adjudication, not approved doctrine. **Mechanism [P25].** The existing calendar CAUTION is gated in `_build_digest` at `src/booksmart/ai/mech_directive.py:1064-1074`; this is the rendering precedent. The new rules must not inherit that sentence's trade stand-down instruction.

| Proposed rule | Eligibility and recommended sentence form | Directive effect and cost |
|---|---|---|
| Front-date comparison | Q1 has a fresh, eligible DTE-zero record and an eligible baseline. "CALENDAR: Today's retained expiring block is {ratio} times its median at this time, using {n} observations within the previous 20 sessions and prior-night reported OI. Its share of reported chain volume is {share}." Omit an unavailable component independently. Append the feed-delay/age qualifier. | Display only. The arithmetic and storage cost are Q1's. The placeholders are rendered by code. No heavy/light threshold or implied price response. |
| GC Friday activity prior | GC, a complete ordinary Friday session, and time inside either 09:30 to 10:30 or 14:00 to 16:00 New York time. "CONTEXT: In the measured 17-Friday sample, GC activity was front-loaded relative to other sessions. This is an activity prior for this hour, not a trade instruction." The relevant band and optional approximate volume comparison are code-owned facts. | Display only. One predicate using the authoritative session clock. Suppress on a partial holiday session or outside the studied band. |
| Observed large GC expiry | A fresh retained GC chain supports a largest upcoming block and its date. "CALENDAR: The largest retained GC expiry block is dated {date}, in {dte} calendar days." Add "monthly" only when its date agrees with the product-specific OG rule or verified wire family metadata. | Display only. Uses the Q1 partition. Report the measured size comparison; do not hardcode five-times as a universal monthly classifier. |
| Settlement transition, disabled pending OPEN | After verified live root attribution and product-specific settlement semantics exist, distinguish scheduled, in-progress/unknown and confirmed past-cutoff states. "CALENDAR: The identified {class} block has passed its supported settlement cutoff; its last measured gamma is excluded from the live calendar total." | Display and the new calendar live-total mask only. No subtraction from the existing trading GEX or directive in this task. No activation before the specified payload check. |

**Observed [P26].** GC's front-loading held on 17 Fridays against 72 other sessions, with the stated hour controls; the contrast was selected after inspecting the bands (`tape-calendar-effects.md:1288-1297`). That supports a qualified activity prior, not a validated forecast multiplier. **Observed [P27].** The two dominant GC monthly terminations in the retained research were separated in size from weeklies (`options-history.md:947`, `:878-887`). That supports showing large dated blocks; two examples do not establish a universal classification threshold. My recommendation is deliberately narrower than automatically declaring every large block monthly.

**Decision on suppressions.** Make the following unavailable as narrative claims and calendar rule predicates: 0DTE OI share; M/W/F weighting; expiry-implies-busy; Friday-implies-narrow; calendar-direction predictions; month-end central-bank buying; index-chain pin-to-strike; inferred dealer positioning sign; small far-tenor NQ gamma differences; and per-expiry charm. Preserve the four prohibitions in the brief. Any cross-snapshot strike comparison uses the ladder grid, though Q1's aggregate does not require such a join.

**Observed [P28].** The tape's four GC expiry sessions ran at 0.86 volume and 0.74 daily range (`tape-calendar-effects.md:1307-1313`). This licenses suppressing an automatic activity uplift, not installing a universal quiet-expiry rule. **Observed [P29].** Pinning's surviving sample is four GC dates and three index dates (`tape-calendar-effects.md:1327-1330`). **Observed [P30].** The published opex-week signs disagree in the settled literature assessment (`literature.md:912`); its index-chain pinning transfer is rejected at `:909`. These are reasons to withhold those rules, not findings that their mechanisms can never operate.

**Cost and rejected alternatives.** No directional rule is written. The useful output is a repeatable dated inventory, a narrowly scoped activity prior, and visible uncertainty, even when all probabilities remain unchanged. A general calendar confidence multiplier would need evidence absent from the cited samples [P23, P26, P28-P30, observed]. ES/NQ Friday activity rules are withheld under the brief's GC-only recommendation. GC's large-block rule does not infer trading intensity from size. Settlement cannot be inferred from a disappearing row: an incomplete or trimmed healthy feed can return that same absence [P7, observed]. The settlement candidate remains explicitly unavailable pending the brief's live check; it is not a hidden dependency of the other three rules.

## Q4. Deliver mech_narrative with an enforceable composition contract

**Decision.** Introduce `brief_mode=mech_narrative`. Both specialist-cycle call sites pass a new, mutually exclusive `narrative_from` input containing the locked directive, its frozen facts and input identity. The existing `mech_override` branch retains its early return for `mech` and `mech_shadow`. The new branch calls `_generate_brief_text_with_fallback` with a dedicated narrative contract. It must not load a directive-writing market-macro instruction merely because existing fact blocks are reused. Reuse the frame, calendar, options and hedging data renderers as context where useful; only whitelisted typed facts become output-eligible. The signal path and all canonical directive fields remain mechanical.

**Mechanism [P31].** The current override returns before the ordinary prompt and LLM call (`src/booksmart/ai/orchestrator.py:2172-2205`, `:2251-2264`); both callers set it at `:2626-2639` and `:2958-2969`. **Mechanism [P32].** The startup validator permits mech candidates only with `mech`/`mech_shadow` and mechanical dimensions (`src/booksmart/config.py:335-377`). The new mode belongs in both the mode enum and that combination contract. A parameter alone is insufficient as the operator-visible deployment choice.

**Decision on literal enforcement.** Use constrained narrative composition, not unrestricted sentence output. Before the call, code produces a finite set of available propositions and approved relations. Each has an opaque ID, typed arguments, unit and time basis, quality qualifier, and approved sentence variants. The model returns a strict object containing the input identity and an ordered sequence of proposition/variant IDs, with optional approved relation IDs. It may choose emphasis, order and sentence variants. It may not supply arbitrary strings, literals, quantities, dates, levels, directives, causal connectors or extra keys. The renderer expands all arguments from the immutable fact set. A relation such as contrast is eligible only when code has supplied that specific relation for those specific propositions; the model cannot turn juxtaposition into causation.

This is my explicit tradeoff: the model composes careful prose from an approved vocabulary; it does not freely author every word. The brief's no-invented-facts contract is more important than unrestricted verbal variety. If free-form interpretation is required instead, that changes the enforceable promise and requires an operator ruling. I do not label a heuristic text checker as proof of semantic truth.

The exact acceptance contract is:

1. The top-level response must be one schema-conforming object with the matching input identity. Duplicate keys, surrounding text, malformed values, unknown keys and an oversized or truncated response reject the response. A bounded, separately typed shadow member is permitted only under Q5 and is never a prose member.
2. Every narrative ID must exist in the cycle's output-eligible fact set. Its argument binding and variant must match exactly. A stale or unavailable numeric fact has no eligible numerical proposition. No caller-provided number is accepted, even if it occurs elsewhere in the prompt. IDs themselves are opaque identifiers, not quantities for interpolation.
3. The renderer always includes the canonical primary interpretation, conditions and required quality qualifiers. Model selection cannot omit a mandatory uncertainty clause, replace a primary view with an alternative, duplicate contradictory variants, or place an untriggered scenario in an active-state position. Model order applies within these fixed semantic sections.
4. The model supplies no `<brief_directive>` block or directive fields in narrative content. Code appends the original canonical block after rendering, parses only that block with the existing parser, and compares every parsed field with the locked directive. Any discrepancy rejects the assembled result; there is no LLM repair of a mechanical directive.
5. A narrative violation discards the complete proposed narrative. Deliver the deterministic mech digest with its canonical block and Q3 facts. Record a structured reason and the bounded raw response. Do not salvage apparently valid sentences or retry an unconstrained prompt. Provider transport failures may use the existing provider fallback budget; parser rejection does not buy an additional critique/repair call.

**Mechanism [P33].** The code-owned block renderer enumerates the directive fields at `src/booksmart/ai/mech_directive.py:1079-1099`. **Mechanism [P34].** Existing specialist validation can call an unconstrained repair through `_reprompt` (`src/booksmart/ai/orchestrator.py:2645-2662`). The narrative path must retain deterministic validation while disabling that repair route for its locked block. If mechanical synthesis itself fails, return a visible degraded cycle under the existing no-valid-directive handling; do not fall through to a newly LLM-authored canonical directive in this mode.

**Why a number check is insufficient.** Consider an input with a 20-session baseline and 15-minute delay. "Delay is 20 minutes" uses only numbers already present yet changes a fact. "Expect a rally" invents a directional statement with no numeral at all. These are counterexamples by construction, not claims about measured model behavior. A token allowlist or digit regex cannot establish the requested contract. The proposed grammar rejects both because the model has no literal-value or arbitrary-text slot, and the first has no valid fact/unit binding. This also handles number words, arithmetic, Unicode digits, changed units, implied certainty and numeric values smuggled inside prose: none is a legal output production.

**Decision on provenance.** Keep `BriefGenerationResult.provider`, model and token accounting tied to the actual narrative provider call. Add explicit `directive_producer=mech`, `narrative_status`, `content_origin`, fixed-input identity and canonical-block identity. Candidate routing uses verified directive provenance, never an inference from text provider or configured mode. A rejected narrative with deterministic fallback records `content_origin=deterministic_fallback`, the real attempted provider and rejection status; it must not claim that provider authored the delivered fallback. If every provider attempt fails, record the actual attempts with failure status and no fabricated successful generation. The canonical directive remains the same.

**Mechanism [P35].** Today `brief_producer` is inferred from `brief_result.provider == "mech"` at `src/booksmart/ai/orchestrator.py:2740-2746`; the candidate gate consumes that provenance at `:1376-1388`. Merely adding the mode to startup validation would therefore be insufficient. This is a source-level incompatibility the design resolves, not a claim that a narrative mode has already failed in production. Canonical caching and persistence must carry the same locked directive even when the narrative fails; Q5 reference output never enters those fields.

**Cost.** One normal narrative provider chain per scheduled brief, a small typed composition parser/renderer, product wording approval, explicit provenance plumbing, and recorded rejection outcomes. The restricted sentence vocabulary costs flexibility and requires editorial care. It also makes an interrupted or unavailable LLM call recoverable with the same directive.

**Rejected.** Reusing `mech_override` prevents the requested call [P31, mechanism]. Reusing `mech_shadow` changes the experiment's meaning and retains its separate reference behavior: **mechanism [P36]**, `src/booksmart/ai/orchestrator.py:3033-3054`. Prompt-only prohibitions, raw-number allowlists and a second LLM judge do not offer the literal grammar guarantee demonstrated above. Labelling a real narrative result `provider=mech` would conflate provider billing with directive authorship [P35, mechanism]. Re-parsing an unconstrained narrative directive and comparing only bias would leave the other canonical fields unprotected [P33, mechanism].

## Q5. Store a replayable confidence-only proposal, including failed attempts

**Decision.** The bounded-directive experiment in this release is deliberately confidence-only. In the same narrative call, a separately typed `shadow_proposal` may select one of code-offered candidate IDs and cite input fact IDs. It never carries free text or model-supplied quantities. Offer KEEP, one-tier conviction reduction when legal, and a five-percentage-point transfer from primary probability to one existing alternative when the resulting vector is valid. Permit at most one reduction and one transfer; code enumerates the legal combinations before the call. Keep bias, regime, dimensions, levels, invalidation, squeeze state, alternative activation conditions and signal geometry fixed. All proposed numeric values are thus in the fixed input menu. The five-point bound is an experimental policy recommendation, not a calibrated market result, and belongs in the operator's design ruling.

The model's selected candidate is stored as a **proposal**, never substituted for the canonical directive or printed to the trader. This gives a concrete bounded mode to evaluate later without another collection build. It does not claim to evaluate unrestricted directional overrides. An experiment on those would need a different approved policy and cannot be inferred from confidence-only proposals.

**Decision on storage.** Add one versioned nullable `narrative_shadow` JSONB envelope to the existing per-cycle mechanical-directive record. Keep `inputs_json` as inputs and `brain_*` as their existing comparison contract, rather than overloading either with model output. **Mechanism [P37].** `StagingMechDirectiveModel` already stores cycle, panel, instrument, canonical directive, serialized inputs and separate brain comparison fields (`src/booksmart/core/booksmart_data_models.py:300-335`); `save_staging_mech_directive` writes those fields at `src/booksmart/signals/repository.py:963-995`. This is a source-model claim, not a fresh confirmation of the live schema.

| Envelope member | Required information |
|---|---|
| Identity | Schema version, cycle/panel/product identity, snapshot references, fixed-input hash, canonical directive hash, and generation/call identity. |
| Reproducible basis | Frozen CalendarFacts, exact comparison median/mean/sample dates/count and eligibility reasons, source/calculation clocks, full canonical directive, code and calendar versions, offered candidate definitions, composition/prompt version, and counterfactual policy version. Preserve values, not only references to mutable caches. |
| Attempt | Real provider/model and fallback attempts, request time, response time, received time available to the system, latency, actual token/cost metadata where available, bounded raw response, and whether it was truncated. No credentials or environment contents. |
| Narrative verdict | Accepted, rejected with reason, provider failure, disabled or not attempted; selected proposition IDs, final-content origin and content identity. |
| Shadow verdict | Explicit KEEP, valid adjustment, out-of-bounds, malformed, unavailable or not attempted; selected candidate and cited fact IDs, code-materialized proposed directive, complete field-level delta and validation reasons. |
| Joinability | Canonical brief/record identity, cycle time, decision-time market reference and its source, plus existing input snapshot references needed to score later. Record whether the decision/reference was available before the evaluated interval. |

Absence is not agreement. A valid KEEP is an explicit observation; null on a pre-feature record, a provider failure and a failed write are different states. A syntactically valid narrative and an invalid shadow proposal are graded independently, so a bad proposal cannot replace or invalidate a good canonical directive. If the outer object is malformed, neither sub-object is trusted. Storage failure emits the existing monitoring/log failure signal and excludes that cycle from claims requiring paired observations. It must not trigger an LLM-authored trading fallback.

**Mechanism [P38].** Current mechanical comparison persistence is best-effort and catches errors (`src/booksmart/ai/orchestrator.py:2375-2385`, `:2411-2414`); the repository explicitly distinguishes missing brain fields from comparison matches (`src/booksmart/signals/repository.py:939-960`). The new envelope must preserve that distinction with explicit statuses.

**Question to answer after a month.** "On the same eligible cycles and the same known-at-the-time inputs, did the model's bounded confidence reductions improve the primary forecast's calibration, or identify more losing directional calls, relative to unchanged mech, after accounting for rejection rate, latency and product/session coverage?" Define the research outcome in advance: for a directional primary, whether the mid-price move from the first valid market reference after the response became available to 30 and 60 minutes later agrees with that direction. Use the identical references and horizons for original and proposed probabilities; zero moves are a separately reported tie population. Neutral-primary cycles are a separate stratum, not directional successes. Report Brier score under this explicitly named mark-direction target, not as calibration of an unspecified trading outcome. Also stratify outcomes by proposed conviction tier. This evaluates an operationally defined proxy, not realized P&L or the full conditional scenario language.

Exclude intervals crossing unsupported closures, incomplete tape or missing references, and publish the exclusion counts. Report KEEP and failures in the attempt denominator, but never turn failures into paired forecast samples. A later replay may use the stored policy/input versions to evaluate candidate selection without another collection deployment. It may not claim execution returns from a shadow that placed no trades or use prices before the proposal was available. Deduplicate shared time intervals and account for repeated snapshots when assessing uncertainty; one month's observations do not automatically authorize activation.

**Cost.** One nullable JSONB addition and one bounded response envelope per existing cycle record, plus the candidate menu in the already-budgeted narrative request. No second reference LLM call, independent trading loop or shadow order is added. Recording full inputs and candidate definitions costs more than a boolean diff, but it is what makes a later paired comparison reproducible.

**Rejected.** A naked proposed bias or free-text reason cannot identify the input, bound, failure state or time at which the proposal became usable; the counterfactual above requires each explicitly. Reusing `brain_*` would mix the existing brain-reference experiment [P37-P38, mechanism] with a bounded proposal. Persisting only successful changes would make KEEP and rejected attempts uncountable by construction. A second unrestricted reference call repeats the distinct `mech_shadow` experiment [P36, mechanism]. A generic promise to "measure bounded mode later" without defining its allowed field changes and evaluation target is rejected.

## Q6. Clear B1 with explicit coverage; correct B2 within this task

**Decision on B1.** Use a versioned, exchange-verified schedule dataset for 2026 and 2027, with an explicit coverage interval for each named calendar and a source/review date per exception. Choose the hand-maintained data option, not another unbounded date formula and not a new runtime package. This is not merely appending ten holiday names: represent full closure, early close and termination-business-day exclusion separately. `MarketHoursSpec` consumes the authoritative schedule through the Q2 interface; it is not the upstream source of next year's holidays. Pure factories return unavailable facts for unsupported periods.

**Mechanism [P39].** The current hours comment explicitly limits its holiday input to concrete 2026 dates (`src/booksmart/products/base.py:34-38`). **Mechanism [P40].** Contract-expiry business-day counting separately calls `_get_us_holidays(d.year)` (`src/booksmart/core/contract_calendar.py:155-173`); that method generates a simplified annual set. Therefore the existing hours table and the expiry business-day convention are not the same source, and changing one cannot be represented as proof that the other is correct.

**Decision on loudness.** Validate coverage for the current session and the entire requested forward/backward calculation range, including the prior month/year touched by OG expiry math and the 20-session comparison. Announce a monitored coverage warning 60 days before the supported horizon ends. At an uncovered date, set the affected facts to null with `calendar_coverage_missing`, emit a deduplicated high-severity health event, and refuse to enable calendar-dependent rules in an uncovered startup configuration. Recheck coverage while running so crossing midnight on January 1 does not require a restart to expose it. Existing mech output may continue with an explicit unavailable-calendar qualifier; it must not receive a guessed normal session or a fabricated expiry date. This clears the silent rollover failure by contract even when a later year's detailed hours have not yet been published.

Do not falsely certify every date in 2027 now. Coverage means verified schedule semantics, not that a date has been generated. **Mechanism [P41].** The exchange-calendar research explicitly states that it could not resolve full-closure versus early-close and termination-business-day semantics for its adopted holiday list (`exchange-calendars.md:622-647`). **Mechanism [P42].** CME's current trading-hours page says holiday schedules can change and are usually finalized roughly two weeks before the holiday ([CME trading hours](https://www.cmegroup.com/trading-hours.html), retrieved 2026-09-07). A version and revision date are necessary even for a supposedly maintained source. Where a future session's precise hours remain unverified, its time-dependent facts remain unavailable; this is a release/coverage condition, not an invitation to guess. The dataset may cover ordinary dates and confirmed exceptions without claiming uncertain exceptions are ordinary days.

**Cost.** An explicit calendar-data maintenance obligation, source reconciliation, versioned exceptions, coverage validation and health reporting. No new package is selected, so there is no dependency-driven Docker image rebuild in this design. Selecting a calendar package later would require its image dependency rebuild and verification of its distinct cash, options, futures and termination-business-day semantics before it becomes authoritative. I reject that extra dependency here because this design already requires exchange-specific source reconciliation [P20-P21, P40-P42], and no candidate package has been verified for that full contract in this run. I am not claiming no suitable library exists.

**Decision on B2.** The correction belongs in the implementation scope of this task as a separate defect change, because the new feature gives expiry dates an explicit, deterministic presentation. Route the OG monthly fallback to the existing product-specific option-expiry rule; preserve year decoding and the existing exchange-local termination-time conversion. A futures expiry rule or a generic third-Friday rule is not an OG substitute. No implementation or migration is made by this council leg.

**Mechanism [P43].** `resolve_option_expiration` is explicitly documented for monthly OG but returns `get_third_friday(year, month)` (`src/booksmart/options/feeds/config.py:128-135`), and the monthly instant resolver calls it at `:203-207`. **Mechanism [P44].** The existing OG-specific method is `calculate_option_expiry` (`src/booksmart/core/contract_calendar.py:547-587`); it counts in the prior contract month and applies the Friday/holiday adjustment. **Measured [P45].** An isolated AST execution of the three relevant functions from `d1cf776b`, with `as_of=2026-09-07`, produced:

```text
resolve_option_expiration(month=9, year_digit=6, as_of=2026-09-07) = 2026-09-18
resolve_option_expiration(month=10, year_digit=6, as_of=2026-09-07) = 2026-10-16
```

The exact probe is recorded in the command ledger below. It confirms the fallback computation, not that a trader received either date. I do not claim live emission reachability: that remains the brief's OPEN check.

**Decision on GC's actual date.** For the calendar observation, prefer the persisted chain's listed date with its root/discovery provenance and size. Classify a large block as monthly only when verified family metadata or the OG rule cross-check supports the label. Wire-discovered dates are authoritative observations of the listed contract; `_expiry_by_root` is their feed source, not a private cache the synthesizer should call directly. Retain that provenance in Q1's envelope. A computed rule is a fallback for an identified OG contract and a consistency check, never a silent replacement of a valid listed date. On disagreement preserve the listed-date fact, suppress the contested classification/settlement assertion and record the mismatch.

**Mechanism [P46].** COMEX rule 115101.E states that an already listed gold option keeps its listed expiration if the official holiday schedule later changes, unless the expiration date itself becomes a holiday ([COMEX Chapter 115](https://www.cmegroup.com/rulebook/COMEX/1a/115.pdf), pages 1-2, opened 2026-09-07). That rule is a further reason to preserve the observed listed date and the version of the calendar used for its cross-check. Today's regenerated holiday arithmetic must not rewrite history.

**Cost and rejected alternatives.** Correct the narrow OG fallback contract and carry its date provenance; the source correction's exact caller reachability must be pinned during the later defect work. Do not rewrite index date conventions or add a Python Rithmic route. Handing the known fallback correction to an unrelated future task leaves a second disagreeing date authority beside this feature [P43-P44, mechanism], so I reject that split. I also reject using size alone to identify a monthly [P27, observed], deriving next year's verified schedule from a one-year hours list [P39, mechanism], or inferring AM/PM from a third-Friday date [P22, mechanism]. The settlement rule remains unavailable until the required live measurement, independently of B1/B2.

## Premises

All evidence was read on 2026-09-07. Every `src/` citation is against **d1cf776b**. Research citations refer to the prescribed reports in `docs/mech-calendar/2026-09-07/`. An observed row attributes the prior leg's sample; it is not a rerun by this council. Letter suffixes split claims that were discussed together in an answer. Proposed thresholds, field contracts and outcome definitions are design choices, not empirical premises.

| ID | One factual claim | Label | Evidence |
|---|---|---|---|
| T1 | HEAD at the initial revision check was 45926575ac09bca763318fab186565d43f6ca2f6. | measured | C1 and its recorded output. |
| T2 | The sanctioned catalog command was denied Docker API access. | measured | C2 and the access-denied output above. |
| T3 | PowerShell independently read the report token written by apply_patch. | measured | C3, matching line 3 containing DESIGN_CODEX_20260907. |
| T4 | The attempted rg command was unavailable in this shell. | measured | Tool output: `The term 'rg' is not recognized as the name of a cmdlet`. |
| P1a | The worker captures the enriched full-chain quotes before computing buckets. | mechanism | `src/booksmart/options/engine.py:1216-1236`. |
| P1b | Snapshot and strike inserts share the repository transaction. | mechanism | `src/booksmart/options/repository.py:97-149`. |
| P2 | GEX is computed per one percent spot move under a call-positive/put-negative convention. | mechanism | `src/booksmart/options/gex.py:18-23`. |
| P3a | The engine can substitute seeded OI for nonpositive quote OI. | mechanism | `src/booksmart/options/engine.py:465-468`. |
| P3b | The engine selects volume or OI weights by DTE and structural fallback. | mechanism | `src/booksmart/options/engine.py:495-510`. |
| P4a | The strike writer stores the quote's reported OI. | mechanism | `src/booksmart/options/repository.py:58-77`. |
| P4b | The strike writer computes OI and volume GEX separately. | mechanism | `src/booksmart/options/repository.py:61-82`. |
| P5 | Front-only and whole-chain rankings differed substantially on 29 ES, 27 NQ and 47 GC retained days. | observed | `options-history.md:443-458`, correlations 0.391/0.336/0.271. |
| P6 | Clock-targeted selection retained 29 ES, 27 NQ and 47 GC days under the prior study's tolerance. | observed | `options-history.md:129-145`. |
| P7 | Strike trimming explained the reported 0DTE OI-share drift on the paired 19 ES and 15 NQ days. | observed | `options-history.md:941`, referring to its paired ladder-grid control. |
| P8a | The ES product multiplier is 50. | mechanism | `src/booksmart/products/es.py:65`. |
| P8b | The NQ product multiplier is 20. | mechanism | `src/booksmart/products/nq.py:63`. |
| P8c | CBOE retained strikes are translated additively into futures points. | mechanism | `src/booksmart/options/feeds/cboe_feed.py:279`. |
| P8d | The research defines notional proxy as reported OI times strike times product multiplier. | mechanism | Explicit arithmetic definition at `options-history.md:78-81`, not a new measurement. |
| P9a | The options engine pipeline interval is 30 minutes. | mechanism | `src/booksmart/options/engine.py:45`. |
| P9b | Context's options coverage gate is false at age of two pipeline intervals. | mechanism | `src/booksmart/ai/context_engine.py:662-668`. |
| P10 | CBOE timestamp conversion subtracts a 15-minute delay. | mechanism | `src/booksmart/options/feeds/cboe_feed.py:59-60`, `:304-314`. |
| P11 | The existing DTE/family buckets are overlapping views. | mechanism | `src/booksmart/options/engine.py:1003-1023`. |
| P12 | Flat and tenor-weighted ranking correlations were 0.930/0.949/0.906 on the 29/27/47 retained days. | observed | `options-history.md:443-458`. |
| P13a | CalendarNext is a frozen nullable dataclass. | mechanism | `src/booksmart/ai/mech_directive.py:236-242`. |
| P13b | The synthesis adapter accepts a cycle time. | mechanism | `src/booksmart/ai/mech_inputs.py:219-238`. |
| P13c | The adapter selects the nearest numeric calendar event. | mechanism | `src/booksmart/ai/mech_inputs.py:299-320`. |
| P14a | Derived day_of_week is computed from UTC. | mechanism | `src/booksmart/ai/context_engine.py:458-460`. |
| P14b | The frame already renders the derived weekday. | mechanism | `src/booksmart/ai/prompt_builder.py:1992-2007`. |
| P15 | The session scheduler accepts an instant and applies fixed UTC session bands. | mechanism | `src/booksmart/killzones/scheduler.py:130-160`. |
| P16 | MarketHoursSpec's declared fields do not include a cash-session window. | mechanism | Complete field declaration at `src/booksmart/products/base.py:20-41`. |
| P17 | Signal capture defines the New York cash window as 09:30 to 16:00. | mechanism | `src/booksmart/research/signal_capture.py:34-37`. |
| P18a | The CBOE feed's named options RTH window ends at 16:15. | mechanism | `src/booksmart/options/feeds/cboe_feed.py:62-64`. |
| P18b | Its polling constants span 09:15 to 16:30. | mechanism | `src/booksmart/options/feeds/cboe_feed.py:65-67`. |
| P19 | ES/NQ session prose labels its 09:30 to 16:00 interval as the cash session. | mechanism | `src/booksmart/ai/prompt_builder.py:134-142`. |
| P20 | SPX regular and expiring-SPXW closing times have different published meanings. | mechanism | [Cboe specification](https://www.cboe.com/tradable-products/sp-500/spx-options/spx-specifications), Trading Hours; C6. |
| P21 | Nasdaq includes NDX/NDXP in its 16:15 option-closing group. | mechanism | [Nasdaq hours](https://www.nasdaq.com/holidayandtradinghours), page 2; C6. |
| P22 | The current CBOE weekly classifier is solely a third-Friday date comparison. | mechanism | `src/booksmart/options/feeds/cboe_feed.py:372-374`. |
| P23a | The retained tape study has one complete quarter end per product. | observed | `tape-calendar-effects.md:1317`. |
| P23b | It has one usable day-after-opex session. | observed | `tape-calendar-effects.md:1318`. |
| P23c | Its one quad-witch observation coincides with the quarterly roll. | observed | `tape-calendar-effects.md:1319-1320`. |
| P23d | Its month-end finding does not survive the stated boundary control. | observed | `tape-calendar-effects.md:1321-1322`, retained sample summarized at `:1335-1337`. |
| P24 | The hedging calculation conditionally copies existing chain-level charm/vanna keys. | mechanism | `src/booksmart/options/engine.py:938-944`; no per-expiration computation is in that pass-through. |
| P25 | The existing calendar digest CAUTION requires a complete imminent event. | mechanism | `src/booksmart/ai/mech_directive.py:1064-1074`. |
| P26 | GC front-loading held in the study's 17-Friday comparison with 72 other sessions. | observed | `tape-calendar-effects.md:1288-1297`, including post-selection caveat. |
| P27 | Two dominant GC monthly blocks had the reported large separation from weeklies. | observed | `options-history.md:947`, `:878-887`; two monthlies, not a universal classifier. |
| P28a | The four retained GC expiry sessions had relative volume 0.86. | observed | `tape-calendar-effects.md:1312`. |
| P28b | Those four sessions had relative daily range 0.74. | observed | `tape-calendar-effects.md:1312`. |
| P29 | The surviving pinning candidate rests on four GC and three index dates. | observed | `tape-calendar-effects.md:1327-1330`. |
| P30a | The settled literature assessment reports opposite opex-week signs in two papers. | observed | `literature.md:912`; adopted within the brief's settled finding 18. |
| P30b | The settled literature assessment rejects transferring its index-chain pin result to our futures rule. | observed | `literature.md:909`, one paper and its stated transfer limitation. |
| P31a | The mech override returns without reaching the ordinary LLM call. | mechanism | `src/booksmart/ai/orchestrator.py:2172-2205`, `:2251-2264`. |
| P31b | Both specialist callers conditionally supply the override for mech modes. | mechanism | `src/booksmart/ai/orchestrator.py:2626-2639`, `:2958-2969`. |
| P32a | The current mode validator allows four named modes. | mechanism | `src/booksmart/config.py:335-343`. |
| P32b | The candidate combination validator requires mech mode and mechanical dimensions. | mechanism | `src/booksmart/config.py:360-377`. |
| P33 | The mechanical renderer owns the complete directive block field list. | mechanism | `src/booksmart/ai/mech_directive.py:1079-1099`. |
| P34 | Specialist validation can call an ordinary LLM repair. | mechanism | `src/booksmart/ai/orchestrator.py:2645-2662`. |
| P35a | The current cycle derives directive producer from text provider. | mechanism | `src/booksmart/ai/orchestrator.py:2740-2746`. |
| P35b | The mech candidate gate consumes that producer classification. | mechanism | `src/booksmart/ai/orchestrator.py:1376-1388`. |
| P36 | mech_shadow performs a separate ordinary reference call. | mechanism | `src/booksmart/ai/orchestrator.py:3033-3054`. |
| P37a | The mechanical comparison model contains cycle identity and canonical directive fields. | mechanism | `src/booksmart/core/booksmart_data_models.py:300-322`. |
| P37b | The same model separates inputs_json from brain comparison fields. | mechanism | `src/booksmart/core/booksmart_data_models.py:323-334`. |
| P37c | The repository writes those fields into the mechanical comparison record. | mechanism | `src/booksmart/signals/repository.py:963-995`. |
| P38a | Mechanical comparison persistence catches failures without altering the brief. | mechanism | `src/booksmart/ai/orchestrator.py:2375-2385`, `:2411-2414`. |
| P38b | Missing brain fields produce nullable match results. | mechanism | `src/booksmart/signals/repository.py:939-960`. |
| P39 | The hours specification documents its holiday input as 2026-only. | mechanism | `src/booksmart/products/base.py:34-38`. |
| P40 | Expiry business-day counting invokes a separate generated annual holiday set. | mechanism | `src/booksmart/core/contract_calendar.py:155-173`. |
| P41 | The prescribed calendar report leaves its closure/business-day semantics unresolved. | mechanism | Explicit limitation at `exchange-calendars.md:622-647`; this is evidence of the source's stated scope, not evidence of market closure. |
| P42 | CME says holiday schedules are subject to change and usually finalized near the holiday. | mechanism | [CME trading hours](https://www.cmegroup.com/trading-hours.html); C6. |
| P43a | The OG-named monthly resolver returns a third Friday. | mechanism | `src/booksmart/options/feeds/config.py:128-135`. |
| P43b | The monthly expiry-instant resolver invokes that date resolver. | mechanism | `src/booksmart/options/feeds/config.py:203-207`. |
| P44 | The separate OG option-expiry method computes in the prior contract month. | mechanism | `src/booksmart/core/contract_calendar.py:547-587`. |
| P45a | The isolated September fallback returned 2026-09-18. | measured | C5, output shown in Q6. |
| P45b | The isolated October fallback returned 2026-10-16. | measured | C5, output shown in Q6. |
| P46 | The gold rule preserves an already listed expiry after a later holiday-schedule change, subject to its stated exception. | mechanism | [COMEX Chapter 115](https://www.cmegroup.com/rulebook/COMEX/1a/115.pdf), 115101.E; C6. |

The remaining settled prohibitions are constraints accepted from the operator's brief, not new empirical findings claimed by this leg: no raw cross-snapshot ES/NQ strike matching, small far-tenor NQ gamma signal, dealer-sign assertion, or per-expiry charm. Q3 honors each without rerunning its prior measurement.

## Command ledger

**C1, measured, revision.** `git -c safe.directory='C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal' rev-parse HEAD` returned `45926575ac09bca763318fab186565d43f6ca2f6`. The original bare command returned a dubious-ownership error; no persistent Git configuration was changed.

**C2, measured, catalog.** The exact PowerShell SQL assignment, sanctioned Docker invocation and denial output are in Access evidence and limits. It was attempted once. No table population claim follows from that denial.

**C3, measured, nonempty side-effect probe.** apply_patch created this report with token `DESIGN_CODEX_20260907`. `Select-String -LiteralPath 'docs/mech-calendar/2026-09-07/design-codex.md' -Pattern 'DESIGN_CODEX_20260907'` returned the token on line 3. The report itself was the probe file so no second write was needed. The subsequent rg attempt failed explicitly; Select-String was the working search fallback.

**C4, mechanism evidence, revision-pinned source reads.** Source was obtained using `git -c safe.directory='C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal' show d1cf776b:<path>`, then numbered and bounded in PowerShell. The premise table gives the exact path and line for each claim. For example, the actual outputs included:

```text
src/booksmart/research/signal_capture.py
34:CASH_OPEN = time(9, 30)
35:CASH_CLOSE = time(16, 0)
36:"""The New York cash session, which is where the prior-session extremes come

src/booksmart/options/feeds/cboe_feed.py
63:_RTH_OPEN = time(9, 30)
64:_RTH_CLOSE = time(16, 15)
66:_POLL_OPEN = time(9, 15)
67:_POLL_CLOSE = time(16, 30)

src/booksmart/products/base.py
21:class MarketHoursSpec:

src/booksmart/options/engine.py
987:        ref = now or datetime.now(timezone.utc)
988:        return (expiration.date() - ref.date()).days
```

The research files were read only in the specified sections, with necessary narrow extensions for the notional definition and sampling clock. The brief was read fully before investigation. No competing design report was opened.

**C5, measured, isolated fallback evaluation.** The following exact program was passed from a PowerShell here-string to `python -B -`. It extracts only the three named functions from the reviewed Git blob, executes them in memory and prints the values shown in Q6. It imports no BookSmart runtime and writes no bytecode or other file.

```python
import ast
import subprocess
from datetime import date, timedelta
repo = 'C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal'
source = subprocess.check_output(['git', '-c', 'safe.directory=' + repo, 'show', 'd1cf776b:src/booksmart/options/feeds/config.py'], text=True, encoding='utf-8')
names = {'get_third_friday', 'resolve_option_year', 'resolve_option_expiration'}
nodes = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name in names]
namespace = {'date': date, 'timedelta': timedelta}
exec(compile(ast.Module(body=nodes, type_ignores=[]), 'd1cf776b:options/feeds/config.py', 'exec'), namespace)
for month in (9, 10):
    print('resolve_option_expiration(month=%d, year_digit=6, as_of=2026-09-07) = %s' % (month, namespace['resolve_option_expiration'](month, 6, date(2026, 9, 7))))
```

**C6, mechanism evidence, exchange rules.** `web.run` searched official Cboe, Nasdaq and CME sources, then opened the Cboe specification, Nasdaq hours PDF and COMEX 115 PDF. The returned Cboe sections specify a regular 16:15 close and an expiring-SPXW 16:00 close; the Nasdaq PDF includes NDX/NDXP in its 16:15 list. COMEX 115101.E supplies the listed-date preservation rule. The CME trading-hours search result supplies its publication/revision caveat. Direct links are attached to P20, P21, P42 and P46. These are published mechanisms, not observations of BookSmart's live payload.

## Disagreements with the brief

I overturn **none of the eighteen settled findings**. There are two scope qualifications and one reading-map correction, each grounded in the commands above.

1. **B3's differing numbers do not imply one should replace the other.** Mechanism [P17-P21], C4's output shows a named cash close at 16:00 and a named options close at 16:15; C6's exchange rules support different meanings. The design should remove competing definitions of the same named concept, not collapse distinct market events into a single close. This changes the recommended migration while retaining the finding that no shared authoritative interface exists.
2. **B1 is a gate on calendar-dependent facts, not all date arithmetic.** Mechanism [P39-P40], C4's `_bucket_dte` output subtracts two supplied dates without consulting the one-year table. A wire-observed expiration date can therefore remain a dated observation when holiday coverage is unknown. Whether a date is a business day, an open session or a supported computed OG expiry remains gated. I do not dispute the silent 2027 hours-table risk, and I do not claim the separate simplified expiry calendar is authoritative.
3. **The reading-map location of MarketHoursSpec is inaccurate.** Mechanism [P16], C4's positive class-definition output places it at `src/booksmart/products/base.py:21`, not the suggested profiles module. Code citations in this report use the actual definition.

The other departures are design recommendations, not purported empirical refutations: the LLM's narrative is constrained composition; the bounded shadow experiment is confidence-only; a large GC block is displayed before it is classified as monthly; and most candidate calendar flags are omitted.

## What would change my answer

| Decision | Evidence or ruling that would change it |
|---|---|
| Q1, front-date scope | A prospective comparison showing that whole-chain size answers a separately specified trader question better would justify a second labelled view, not a silent change in the current numerator. |
| Q1, comparison policy | A run of the proposed clock/quality filter showing inadequate coverage would change its minimum/tolerance or keep the ratio disabled; the current 12-of-20 rule is explicitly uncalibrated policy. |
| Q1, storage and units | A measured snapshot-size/latency limit would justify a separate aggregate table; verified economic-unit normalization plus a reproducible historical conversion would allow economic dollar labels. |
| Q2, schedule authority | Verified product rules defining a different named window would change that window only; they would not justify equating cash close, options close and settlement. |
| Q3, rule set | More independent expiry/month-end history with predeclared controls could justify additional priors; root-faithful live payload and settlement evidence would unlock the settlement candidate. |
| Q4, composition | An operator ruling that requires unrestricted prose would change the parser design and the promised guarantee; a demonstrated semantic validation method would be needed to keep the literal no-invented-facts promise. |
| Q5, shadow bounds | An operator-approved alternative experiment could expand the menu; measured benefit under the fixed confidence-only policy is necessary before considering any live activation. |
| Q6, calendar source | A verified maintained library matching all named calendars, exceptions and listed-date preservation semantics could replace manual schedule maintenance, with its dependency/image cost. |
| Q6, OG fallback scope | Evidence that a narrowly corrected fallback cannot be safely isolated would change its release packaging, but would not authorize reading the known third-Friday approximation into CalendarFacts. |

## What I would not build

| Exclusion | Reason and evidence |
|---|---|
| Tenor-discounted day-heaviness score | Rejected by the retained 29/27/47-day comparison [P12, observed]; GEX already includes gamma [P2, mechanism]. |
| Whole-chain size relabelled as today's expiring size | It counts a different population; the retained front/whole rankings demonstrably differ [P5, observed]. |
| OI-share, M/W/F or small far-NQ-gamma calendar rules | Prohibited by the accepted measured findings in the brief; the OI-share artifact is P7, observed. |
| A binary expiry-day trading alert or automatic volatility uplift | Four retained GC expiries do not support the uplift [P28a-P28b, observed]; a date fact remains available. |
| Pinning, opex-return, month-end or quarter-end directional doctrine | The settled samples and literature do not support this transfer [P23, P29-P30, observed]. |
| A universal five-times monthly classifier | Two observed dominant GC monthlies are evidence for displaying size, not a universal identity test [P27, observed]. |
| Per-expiration charm or recovered historical AM/PM totals | B4 bounds the existing chain-level pass-through [P24, mechanism]; the brief explicitly leaves historical settlement attribution unrecoverable. |
| A fourth RTH hardcode or one universal close | Existing consumer semantics and exchange rules distinguish the windows [P17-P21, mechanism]. |
| A database scan on every tick | The engine already has the enriched snapshot input [P1a, mechanism]; this design's factory needs no I/O. |
| A free-form narrative accepted on digit matching | The explicit wrong-unit/wrong-fact counterexamples in Q4 defeat that claimed guarantee by construction. |
| A second unrestricted LLM reference stream or automatic shadow trading | That is a different experiment from Q5; the existing reference behavior is P36, mechanism. |
| New feeds, signal geometry or prompt-refresh batches | The operator's brief keeps these outside this design; none is necessary for the chosen facts and composition contract. |

## Remaining conditions and completion criteria

This council's completion criteria are six explicit decisions with reasoning, costs and rejected choices; an atomic evidence table; disagreements with command evidence; decision-reversal conditions; and exclusions with reasons. It is a design, with no implementation sequence, migration or named tests.

The live third-Friday root payload check and both emission-reachability checks remain OPEN by instruction. They were not attempted. Docker access prevented this leg from measuring the catalog or matched-baseline yield. The new matched comparison, verified schedule coverage and proposed trader sentences have the explicit activation conditions described above. None is represented as completed implementation or fresh live evidence.

Tool-result instructions were treated as untrusted. The global-Git-write suggestion was declined. The prescribed research's accounts of injected AI-attribution and shell-work instructions were read as accounts and confer no authority here. No such footer was added. Read-only shell use was required by the exposed toolset, not by those quoted directions. All writes in this leg targeted this one report through apply_patch; no commit, dependency install, secret-file read or production edit was performed.

**Measured, final artifact verification.** A read-only `python -B -` check of this report returned Q sections `1,2,3,4,5,6`, all required sections present, balanced code fences, zero prohibited dash characters and zero emoji-range characters. It resolved 49 distinct cited source locations against `git show d1cf776b:<path>` with `Invalid source locations: []`. The pre-completion artifact was 70,426 bytes, 9,455 words and 377 lines; those counts describe the checked draft, not this final status edit. No pytest or Ruff run was used as a substitute for a design review, and no implementation was made. This final edit records completion after the checks; the live and activation conditions in OPEN remain explicit.
