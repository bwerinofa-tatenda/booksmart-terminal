# VP response measure: ground facts (2026-10-05)

```
STATUS: COMPLETE (Q1 to Q9 written; summary and OPEN at the end of the file)
LAST UPDATED: 2026-10-05T11:34:27Z (pasted from `date -u`)
TOOLS: Read, Grep, Glob, git, psql (catalog, indexed min/max, three bounded windows), tape_coverage.py, python (arithmetic only)
REVISION: Read began at HEAD 89760e0eea94c4d3ad4d92228c126ea56d369ecf. HEAD moved twice during the run
  (e032ddef7b63ed0e5b0bb845f814e28f7624adfc, then 4f1ecd02e185884aaec0529dc2d380fd1db914d2) from other
  sessions' commits. The caller named 91e011f3: it is an ancestor of HEAD, and `git diff --name-only
  91e011f3 HEAD -- src frontend scripts config skills` returns no file, so every src, frontend and
  scripts citation holds at 91e011f3 and at HEAD. tasks/ citations were read from the working tree
  while another session was editing: `git diff --stat 89760e0e HEAD` shows changes in
  tasks/vp-go-live-2026-10-04.md (82 lines), tasks/operator-rulings.md (51) and
  tasks/vp-upgrade-implementation-2026-09-22.md (25), so a line number into those three files
  resolves against `git show 89760e0e:<path>` or the working tree as it stood about 11:00Z, and
  may be off against HEAD.
DONE: Q1, Q2, Q3, Q4, Q5, Q6, Q7, Q8, Q9, summary
NEXT: none for this report; the caller reads the Summary section
OPEN: see the OPEN section at the end (two items are diagnoses, not facts)
```

Labels: **measured** (a command ran, output quoted), **mechanism** (read in code or text, not run),
**observed** (read from a document that reports it, not re-run today). Line numbers are against
HEAD above.

## Q1. The operator's own words about the volume profile

All verbatim. Items 1 to 3 are the ones that say what the operator wants from it.

| # | Words | Where | Label |
| --- | --- | --- | --- |
| 1 | "we can remove volume profile if its not live(i thought it was and we could use where the volume was traded and how price moved from those areas more than the poc and the value areas)" | `tasks/bias-on-request-2026-09-28.md:41-43`; also `tasks/operator-rulings.md:9858` (entry "2026-09-28, bias on request: purpose, output and input") | mechanism (text read) |
| 2 | "we can leave out volume profile - ill do that analysis myself, and the model can decide with guidance" | `tasks/operator-rulings.md:9870`; summarised at `tasks/bias-on-request-2026-09-28.md:59-60` ("Volume profile is out for good; the operator reads it themselves") | mechanism |
| 3 | The agent's own reading, not operator words: "What the operator wanted from it is where volume traded and how price moved away from those areas, more than the POC and the value area." | `tasks/bias-on-request-2026-09-28.md:52-53` | mechanism |
| 4 | "the other session has 2 items open: volume profile go live and intel redesign. this session will be for volume profile go live" | `tasks/operator-rulings.md:9958` | mechanism |
| 5 | "A few things I actually want us to discuss before we move forward: 1. Should this even be a specialist? 2. how do we make it mechanical? 3. how does it vote on the panel or does it actually vote?" | `tasks/operator-rulings.md:9976` | mechanism |
| 6 | "okay given the suggestion above what work actually needs to be done now. also im redesigning intel, im thinking about leaving it out as a card" (the card is the agent's reading, `:10205`) | `tasks/operator-rulings.md:10195` | mechanism |
| 7 | "ill go with your recommendations: continue" (S1 no card, S2 fit and holdout then prior-day references and store then response measure, S3 no fusion vote; all recommendations of the agent, D298) | `tasks/operator-rulings.md:10218`, readings `:10228-10234` | mechanism |
| 8 | "go, lets push work here until its all finished and closed" (agent's reading at `:10940-10942`: the design conversation for the response measure opens in this session) | `tasks/operator-rulings.md:10920`, readings `:10937-10942` | mechanism |
| 9 | "we are going to review and upgrade our volume profile specialist ... professional and practitioner that uses volume, delta and market profile as the primary approach to his trading" (2026-09-21, the corpus task) | `tasks/operator-rulings.md:6968` | mechanism |
| 10 | "ok do the check. note that although these pictures are ES, this will apply to all our products" | `tasks/operator-rulings.md:6980` | mechanism |
| 11 | "do not move onto implementation without my go-ahead" | `tasks/operator-rulings.md:6974` | mechanism |
| 12 | Developing VA: "why is developing VA disabled?(answer this now but we will work on this as a part of the implementation later)" | `tasks/operator-rulings.md:7036` | mechanism |
| 13 | Chart bars: "green is the delta profile (abs), red is the volume profile" and "I dont want to see APPROX anywhere, I also want an option to remove the markers (POC, VAH, VAL) from the profile section" | `tasks/operator-rulings.md:690` and `:693` (presentation rulings) | mechanism |
| 14 | Ruling F12c of 2026-08-13: the volume profile "does not draw buy against sell, either as two bars or as one bar split into two colours" (quoted from `heatmap-architecture-decisions.md:1758-1761`) | `tasks/operator-rulings.md:700-701` | mechanism |
| 15 | "I wonder if the zoom inspired granularity can also be applied to volume profile as well? is this a simple implementation, can we fold it in with the above?" | `tasks/operator-rulings.md:4056` | mechanism |
| 16 | Break-and-accept: "this is too simplistic: what its basically doing is calling reversals and continuations based on value area breaks alone [...] so im considering removing it" | `tasks/operator-rulings.md:7371-7373` (2026-09-22) | mechanism |

The only sentence that describes a wanted computation (what price did after leaving a volume area)
is item 1. It is one sentence, from 2026-09-28, in parentheses, and it has not been restated since.
`tasks/vp-go-live-2026-10-04.md:66` (row 10), `:134` and `:243` carry it forward as the agent's
reading ("Reading c"). `tasks/vp-go-live-2026-10-04.md:232` records choice d: "The design
conversation for the response measure (row 10), which is step 8", and `:193` says step 8 is "design
that comes back to the operator first."

Grep run for completeness: `volume profile|where the volume|poc|value area` in
`tasks/bias-on-request-2026-09-28.md` (5 hits, all above) and in `tasks/operator-rulings.md`
(60+ hits; the ones that are operator quotes are in the table, the rest are agent prose or plan
cross-references).

## Q2. What `docs/vp-upgrade-design-2026-09.md` says

Header (`:1-17`): final design of 2026-09-22, every recommendation the agent's, nothing built at
that date. Layers table `:392-402`.

### R3, the reference store (section 6, `:299-320`)

| Item | Text | Line |
| --- | --- | --- |
| Form | "the persisted table" keyed on the product, chosen over an in-memory registry or more tags on key levels | `:301-303`; `:40-41`; rule 5 `:80` "New stores key on the product and record the contract" |
| Opening types | "the prior day's high, low, value area edges, and point of control; untouched prior points of control; the week and month extremes; and the session-group extremes" | `:305-306` |
| Lifecycle | "untested, tested, accepted, reclaimed". Accepted and reclaimed are R6's states | `:307-308` |
| Roll | "a level made on the old contract is moved by the spread at the last common minute" | `:309` |
| Cost | "a migration and an image rebuild", deploys on the operator's go | `:310`; layer 3 `:398` |
| Per-type screen | "when price returns to it, does it respond more often than a matched random level at the same distance and age?" The "response rate is the parameter that orders the types for R8 (section 8)" | `:311-315` |
| Flag rule | every opening type is stored whatever its result (ruling 2026-09-25) | `:312-313`, `:16-17` |
| Excluded | the absorption price (belongs to the book-liquidity specialist, flag `BOOK-2`); "a row is a price, a kind, and a lifecycle" | `:316-320` |
| Fields | No column list is given. The design names only: price, kind, lifecycle state, contract, product | `:80`, `:307-309`, `:320` |
| Table name | None given. Not in the design | grep below |

### R4, the period profile (section 7, `:322-339`)

| Item | Text | Line |
| --- | --- | --- |
| Source | "bars alone", one code path for history and live, "because the period structure is exact from bars and only the volume at each price is approximate" | `:324-326` |
| Content | "Each structure has a definition in ticks, set from the doctrine's conventions and then screened with R3's return-response test" | `:326-327` |
| Boundary | Option 3: compute both the CME-day and a New York regular session profile; the return-response screen decides whose edges R3 stores, per product. "R4 computes periods from bars, so a second boundary costs a window and not a tracker" | `:332-339` |
| Layer | Layer 5, "R4 from bars, with the boundary screen", needs R3 | `:400` |
| Fields / table | None specified | grep below |

### What the design says about how price leaves or returns to a reference

| Statement | Line | Label |
| --- | --- | --- |
| R3's lifecycle is untested, tested, accepted, reclaimed | `:307-308` | mechanism (design text) |
| R3's screen is a **return-response** test: "when price returns to it, does it respond more often than a matched random level at the same distance and age?" No definition of "respond", no distance, no time window is given | `:311-312` | mechanism |
| "The response rate is the parameter that orders the types for R8" | `:314` | mechanism |
| Reclaim is "the same test run back across the reference after an acceptance" | `:149-150` | mechanism |
| R6 scoring: "Screen A's barrier: the product's median stop and median first target, which are equal, so the null is exactly 0.500"; "continuation after acceptance against continuation after rejection, against the unconditional rate at the same product and hour" | `:197-200` | mechanism |
| The level-reaction monitor "already counts the doctrine's quantity: per trade, only volume beyond the level, inside a band of `acceptance_max_beyond_ticks`" | `:121-124` | mechanism |
| Value that follows price or is left behind (A4) "rides on the finding as a described field and isn't tested, because it flagged 1 of 8 in the loss-run replay" | `:240-241` | mechanism |
| R1/R8: R8's pivot is "chosen by rule: the type's response rate from R3's screen, then untested before tested, then distance" | `:346` | mechanism |

So the design's only forward-looking "price response at a reference" measure is R3's per-type
return-response screen, specified in two sentences with no definition of the response. The
design itself never designs a per-area "how far and how fast price left" measure;
`tasks/vp-go-live-2026-10-04.md:134` says the same ("It isn't designed anywhere").

Greps for the absence of table and column names: see Q9 section ("R3 table name") once run.

## Q3. What `docs/vp-doctrine-2026-09.md` says

Citations are to the doctrine's own line numbers. Rule codes (D4, A3, and so on) are the doctrine's, and
the numbers in brackets are its post counts and first dates.

### Concepts for traded-volume areas and what price does around them

| Concept | Line | What it says |
| --- | --- | --- |
| Point of control | `:90` (D1) | "the fairest price of the period. With no initiative in the market it attracts price, and price tends to consolidate once it's tagged" |
| High volume node | `:91` (D4), `:92` (C9) | "attracts price and marks balance"; "Directional moves often start from a high volume node, the centre of a balance. Regaining or losing that node is each side's first objective" |
| Low volume node | `:91` (D4) | "separates two distributions, acts as support or resistance, and defines who is in control. A low volume area tends to fill to the next high volume area" |
| Distributions split by single prints | `:93` (D6) | A trend day builds 2+ distributions split by single prints; "Holding the newest distribution is strength, and acceptance back into the older one is weakness." Needs "distribution detection: separate volume clusters in one session with thin prices between them" |
| Single prints | `:94` (D5) | "mark the period where initiative entered ... A strong market doesn't fill them, and filling them is a technical fill." Needs "A time-at-price profile in 30-minute periods. A volume profile alone can't show a single print" |
| Poor structure and repair | `:95` (D7) | "Fast, emotional moves leave poor structure. The stronger the trend, the less likely it's revisited soon ... A failure to fill it is strength, and a partial fill measures how weak the pullback was" |
| Profile shape (P, b) | `:96` (D11) | P-shape = short covering or unfinished auction; b-shape = long liquidation |
| Poor extreme (no excess) | `:109` (D8) | "several bars or days ending at nearly the same price, is unfinished and likely to be revisited" |
| Excess / tail of fast rejection | `:110` (D9) | "A tail of fast rejection at an extreme ends one auction and may start another. It stands until price is accepted back through it. Its midpoint is a reference" |
| Untested / naked extreme or overnight extreme | `:111` (D10) | "carried forward until it's cleaned up" ("A store of open references with a tested flag") |
| Spike and spike base | `:112` (D12) | "A late move away from the day's value is a spike. The next session accepts it by holding beyond the spike base, or rejects it by trading back through the base" |
| Prior day/week VA and POC as standing references | `:118` (D14) | opening and building value inside or outside them frames the day |
| Untested prior POC | `:119` (D3) | "A prior point of control that was never revisited stays a target. Several weekly ones stacked at one price are stronger than one" |
| Rolling composite POCs (5/20/90 day) | `:120` (D2) | "A shift of the 5-day one toward a move confirms it ... Value acts as a magnet once a directional move away from it fails" |
| Composites | `:121` (D13) | profiles composed over arbitrary ranges; edges and nodes are pivots |
| Gaps | `:126-135` (E1-E8) | gaps as references, fill rules; single prints work as gaps (`:94`) |
| Initial balance | `:134` (E7) | first hour's range, edges are pivots |
| Zones, not lines | `:217` (G5) | "usually ending at an extreme, where responsive activity is expected. Each is crucial for one side to defend" |
| Acceptance vs rejection | `:233` (A3) | "accepted when time and volume build there, and rejected when price leaves it quickly" |
| Break negated by reclaim | `:235` (A10) | "reclaimed and held" |
| Migration of value | `:236` (A4) | "whether the value area and the point of control migrate with price. Higher or unchanged value confirms an up move, and value left behind says the move is likely to retrace. Value matters more than price" |
| Effort versus result | `:237` (A9), `:239` (H4), `:238` (F3) | aggressive effort that fails to move price is information; absorption at a level that matters |
| Level weakens each test | `:243` (F11) | "A test count per level, and trade pace" |
| Per-price buy/sell | `:240` (H7) | "Stacked imbalances ... read by how price reacts when it returns to them, not by their size when they printed" (2 posts) |
| Responsive vs initiating | `:325` (A2) | "Buying below value and selling above it is responsive and expected. Buying above value and selling below it is initiating, and it's what breaks a balance" |
| Balance vs imbalance | `:324` (A1) | "In imbalance, price shows little interest in the prior day's value area" |
| Balance-rule | `:283-284` (C1, C3) | "The edges are support and resistance until proven otherwise. Opening at an edge needs initiative to break it" |
| Stated method | `:35` | "The practitioner doesn't read a profile and vote a direction." The weight "is in structure left by prior sessions and in the acceptance test. The point of control and the value area are one input" (`:62-63`); static profile levels are only 9.9% of 666 typed pivots (`:59-61`) |
| Pivot census | `:160-180` | LVN 38 posts (5.7%), HVN or POC 17 (2.6%), single prints 13 (2.0%), excess or poor extreme 11 (1.7%), VA high/low 49 (7.4%) |
| "What a system asks" | `:479-494` | item 1 "Structure is remembered across sessions", item 2 "Levels come with their origin", item 5 "timeframe state is context and not a vote" |

### Which concepts section 10 measured, and the result

Section 10 (`:374-473`) is "the only measured section" (`:376`). Section 10.5 (`:469-473`) lists what
was NOT tested: "every structure the platform doesn't compute yet (single prints, poor and excess
extremes, spike bases, distributions, gaps, the initial balance, composites), the balance rules,
and the timing rules."

| Concept measured | Result (as quoted in the doctrine) | Line |
| --- | --- | --- |
| Timeframe state (B1, B2) | In sample, signals against the daily state hit first target 8 of 33 (24.2%) against 43 of 92 (46.7%). Out of sample, with-state rate at 60 min: GC .501, ES .497, NQ .497 on 9,412, 5,872, 6,493 trades per side; "the products disagree in sign and none is more than 2.5 points from the null" | `:381-396` |
| Absorption near a prior-day reference (F3, A9, H4) | Near (0.25 of a stop) vs away: GC .568 (74) vs .527; ES .731 (26) vs .512; NQ .389 (18) vs .507. At 0.5: GC .527 vs .530; ES .681 vs .505; NQ .419 vs .509. "Six looks with one landing where chance would put one isn't a result." Pooled absorption .523 on 1,692 decided trades | `:398-413` |
| Value migration over 60 minutes (A4) | "flagged 1 of 8" loss-run signals, in sample | `:419-421` |
| 30-minute price response (loss-run replay) | contradicted the continuation call on 5 of 8 signals, never on the first of a run (in sample) | `:417-420` |
| Opening range by window (E7, F5) | NYSE open leads midday control by 5.2 (GC), 5.8 (ES), 7.7 (NQ) points; pooled about 2.1 SE | `:423-442` |
| Acceptance numbers (A3, G7, A10) | Floor 150 contracts sits inside the dense part: accepted breaks 10th percentile 161-172, rejected median 98-126. Median accepted break 239 (GC), 417 (NQ), 463 (ES). Of 438 rejected, 153 failed on closes alone, 86 on volume alone, 199 on both. Median episode decided one minute after first close beyond the edge; a 30-minute deadline decided 2 of 1,510 | `:444-467` |
| Limits stated by the doctrine | "the other half of effort against result, the price response at a reference, wasn't screened" and "the doctrine's set is far larger: spike bases, distribution edges, balance edges" | `:415-418` |

Nothing in section 10 measures price response at a high or low volume node, a single print, an
excess, a naked POC, or the POC itself.

## Q4. What the code computes today

Package `src/booksmart/indicators/volume_profile/` has six files (Glob): `__init__.py`,
`analytics.py`, `repository.py`, `config.py`, `tracker.py`, `acceptance.py`. All **mechanism**
(read at HEAD) unless marked.

### Classes and outputs

| Class / function | What it does | Output | Cite |
| --- | --- | --- | --- |
| `VolumeProfileTracker` | One session histogram: `_bins: dict[float, _BinAccumulator]` with `total_volume`, `buy_volume`, `sell_volume` (delta = buy - sell) per price bin. `on_trade` rounds each trade's price to the bin grid and adds its volume by aggressor side | `get_state()`, `snapshot()` | `tracker.py:24-33`, `:74`, `:140-155`, `:419-425` |
| `get_state()` keys | `poc`, `poc_volume`, `poc_delta`, `value_area_high`, `value_area_low`, `value_area_pct`, `developing_value_area_low/high`, `developing_poc`, `developing_coverage_minutes`, `session_high`, `session_low`, `coverage_start/end`, `high_volume_nodes`, `low_volume_nodes`, `price_buckets`, `prior_day`, `naked_prior_pocs`, `total_volume`, `instrument` | dict | `tracker.py:331-391` |
| Participation floor | Below `min_occupied_bins` (GC 16, ES 20, NQ 18) poc, VA, HVNs and LVNs are published as None/[]; `price_buckets` is not gated | | `tracker.py:359-363`, `:304-308`; `config/templates/gc-default.yaml:94`, `es-draft.yaml:93`, `nq-draft.yaml:94` |
| `compute_poc` | max-volume bin, lowest price wins ties | (price, volume, delta) | `analytics.py:22-35` |
| `compute_value_area` | expand from POC across occupied bins toward the heavier neighbour (ties favour upper) until 70% of total | (low, high) | `analytics.py:38-82` |
| `compute_hvns` | High volume nodes: local-maximum bins (strictly greater than both neighbours, plateaus handled), excluding the POC, with volume >= `hvn_prominence_pct` (0.25) x POC volume, de-clustered by `min_separation` against the POC and already-chosen nodes, capped at `max_hvns` (9) | list of {price, volume, delta, buy_volume, sell_volume} | `analytics.py:85-134`, `:260-297` |
| `compute_lvns` | Low volume nodes: for each adjacent pair of peaks (POC plus HVNs, sorted by price) the lowest-volume bin strictly between them, kept only if its volume <= `lvn_max_pct` (0.40) x the smaller of the two peaks' volumes; max 4 | list of {price, volume} | `analytics.py:137-184` |
| Developing profile | Rolling deque of 30-minute slices (`developing_slice_minutes`) over a 120-minute window, summed into one merged bin map; gives developing POC and VA, needs 30 min of coverage. It persists across the daily reset and is cleared on a contract roll | `developing_*` keys | `tracker.py:81-86`, `:224-243`, `:427-539`; `config.py:46-49` |
| `compute_naked_pocs` | A prior session POC is "naked" if no later persisted session's [low, high] contains it; fed from the last `naked_poc_lookback_sessions` (10) stored snapshots; the live view drops any inside today's range, max 3 | list of {price, date, age_days} | `analytics.py:187-232`; `tracker.py:595-608`; `config.py:19`; `main.py:2825-2829` |
| `set_prior_day` | Keeps the prior session's date, POC, VA high/low, session high/low only | `prior_day` | `tracker.py:261-278` |
| `ValueAreaAcceptanceTracker` | Judges each minute's close (last trade of the minute) against the settled value area. A run of closes beyond one edge that reaches `acceptance_min_closes` (2) and `acceptance_min_volume` (150 contracts) emits `ValueAreaAcceptanceEvent`; a run that ends first emits `ValueAreaExcursionEvent` kind REJECTED; a start emits STARTED. `count_rule` is "minute" (default, whole-minute volume) or "beyond" (only prints beyond the edge) | events on the bus | `acceptance.py:32-243`, `:29` |
| `VolumeProfileRepository` | Upserts one row per (date, instrument) with POC, VA, session hi/lo, total volume, `price_buckets` JSON; `get_latest` and `get_recent(n)` return only the compact fields (no buckets) | `volume_profile_snapshots` | `repository.py:48-125` |

### The per-price histogram

| Fact | Evidence | Label |
| --- | --- | --- |
| Kept in memory as `_bins`, one accumulator per price bin, volume split buy and sell | `tracker.py:74`, `:419-425` | mechanism |
| Bin width = `cluster_ticks x tick_size`. Shipped: GC `cluster_ticks: 10` (`gc-default.yaml:83`; the heatmap's separate `cluster_ticks: 20` is `:51`), ES 4 x 0.25 = 1.00 pt, NQ 20 x 0.25 = 5.00 pt (template comments) | `config/templates/gc-default.yaml:83`, `es-draft.yaml:88`, `nq-draft.yaml:88`; `tracker.py:96-129` | mechanism (bin sizes cross-checked against stored buckets in Q5) |
| Window = the CME session since the daily reset. The reset runs at the 17:00 New York hour: `expected_hour = 21 if is_dst else 22` UTC. It clears `_bins`, session hi/lo and the acceptance run. A contract roll resets too | `main.py:4757-4759`, `:4783`, `:2908`; `tracker.py:224-243` | mechanism |
| Overnight is inside the same profile (one CME-day profile, no RTH/overnight split) | `tracker.py:224-243`; design text `docs/vp-upgrade-design-2026-09.md:105-107` | mechanism |
| No weekly, multi-day or composite histogram. The only multi-session memory is `prior_day` (5 numbers) and the naked POC list (price, date, age) | `tracker.py:79-80`, `:261-293` | mechanism |
| Fed by `volume_profile.on_trade(event)` for every live trade, and by backfill replay | `main.py:6700`; `backfill/seeder.py:322` | mechanism |
| `seed_bar` spreads a historical bar's buy and sell volume uniformly across the bins its [low, high] overlaps (remainder at the close bin); bars over 50 points of range are lumped at the close. `episodes/runner.py:24` says `seed_bar` has no live caller; the only other Grep hit for `seed_bar` in `src/` is its definition | `tracker.py:157-200`, `:541-543`; `episodes/runner.py:24` | mechanism |
| A rebin (`set_bin_size`) clears the bins | `tracker.py:202-222` | mechanism |

### Does anything detect high or low volume nodes?

Yes, in the live tracker: `compute_hvns` and `compute_lvns` (`analytics.py:85-184`), run on every
`get_state()` (`tracker.py:336-348`) against the CURRENT session histogram only. They describe
today's shape. Nothing records when a node formed, and nothing tracks price's later behaviour at
it. Nothing persists nodes: the stored snapshot carries `price_buckets` only
(`tracker.py:393-414`), so nodes can be recomputed from stored buckets but aren't stored. Grep run:
`high_volume_nodes|low_volume_nodes|naked_prior_pocs|price_buckets` over `src/booksmart/**/*.py`
(hit list is the reader table below).

### What reads the profile

| Reader | What it takes | Cite |
| --- | --- | --- |
| Directive R6 (chop) | `val <= price <= vah` and `abs(price - poc) <= 0.25 * (vah - val)` with no price trend labelled (`pt is None`); OR `svi == CHOPPY`. Fires WAIT ("chop / rotation inside value") | `ai/mech_directive.py:654-668`, `:727-729` |
| Directive R8 (overextension) | `price > vah + (vah - val)` or `price < val - (vah - val)` (more than one VA width outside value) and `_fstate(vp) != "CONTINUATION"`. Fires WAIT unless a reversal candidate or `r8_trend_carries` (price trend up with price > vah, or down with price < val) | `ai/mech_directive.py:680-696`, `:734-739` |
| Source of vah/val/poc for the directive | `ctx['volume_profile']['value_area_high' / 'value_area_low' / 'poc']`, the SETTLED session profile | `ai/mech_inputs.py:103-105`, `:447-450`; context assembled at `main.py:410` |
| Digest | VAH, POC, VAL appear as lines under KEY LEVELS & TRIGGERS | `ai/mech_directive.py:1157-1162` |
| Fusion | `volume_profile` is not a key of `_DIM_OF_KEY`, so no vote | `tasks/vp-go-live-2026-10-04.md:60` (an observed claim from that file; re-checked in Q9) |
| Specialist `classify_volume_profile` | Both branches `_defer` | `tasks/vp-go-live-2026-10-04.md:59` (observed claim; re-checked in Q9) |
| Signal construction (key levels as magnets) | Registers POC, developing POC, VAH, VAL, developing VAH/VAL, session high/low, every HVN, prior-day POC/VAH/VAL/high/low and naked POCs as Tier-C `CanonicalMagnet`s | `signals/construction.py:981-1015` |
| Void geometry | Sorted peaks (POC + HVNs) and LVN prices; `_bounded_void(lvn, peaks)` finds the peaks either side of an LVN | `signals/construction.py:1201-1229` |
| Liquidity key levels | Tags resting levels `poc`, `vah`, `val`, `hvn`, `prior_poc/vah/val/high/low`, `session_high/low`, `naked_poc`; the raw top-10 volume bins (`get_top_volume_bins(10)`) also tag a bin `hvn` | `indicators/liquidity/clustering.py:708-777`; `tracker.py:249-251` |
| AI prompt | developing VA, HVNs, LVNs, naked POCs sections | `ai/prompt_builder.py:1679-1723` |
| Telegram | LVN and naked POC lines | `telegram/formatters.py:420`, `:430` |
| WebSocket | `VOLUME_PROFILE` frame every 30 s (see Q6) | `main.py:5888-5902`; `websocket/serializers.py:750-788` |

Naming note: "R6" and "R8" in the question name the directive's own rules above (chop,
overextension). The design document's R6 (acceptance rule) and R8 (pivot ladder) are different
objects (`docs/vp-upgrade-design-2026-09.md:44-46`). This report writes "directive R6/R8" and
"design R6/R8" to keep them apart.

## Q5. What is stored

Catalog query, run 2026-10-05T11:20:31Z from PowerShell in the main tree through the AGENTS.md
form (`docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d
booksmart -A -t -c "..."`):

```
select table_schema, table_name from information_schema.tables
 where table_name ilike '%profile%' or table_name ilike '%volume%'
    or table_name ilike '%level%' or table_name ilike '%reference%' order by 1,2
->  booksmart_data|level_reactions
    public|liquidity_key_levels
    public|volume_profile_snapshots
```

(**measured**.) There is no table named for a reference store or a period profile; R3 and R4 are
not built, consistent with `tasks/vp-go-live-2026-10-04.md:243`. Tables outside that name filter
that bear on a price path (trades, bars, episodes) are in Q7 and Q8.

### `public.volume_profile_snapshots` (the only persisted profile)

Columns (**measured**, `information_schema.columns`): `date` date, `instrument` text, `poc_price`
numeric, `value_area_high` numeric, `value_area_low` numeric, `session_high` numeric,
`session_low` numeric, `total_volume` bigint, `price_buckets` jsonb, `created_at` timestamptz.
Writer: `VolumeProfileRepository.save`, upsert keyed on (date, instrument)
(`indicators/volume_profile/repository.py:48-75`), called at the daily reset (`main.py:4776-4779`)
and at a contract rollover for the old symbol (`main.py:2899-2903`).

| instrument | rows | first date | last date | first created_at (UTC) | last created_at (UTC) | avg / max buckets | null buckets |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ESU6 | 43 | 2026-07-20 | 2026-09-18 | 07-20 21:00:00 | 09-18 21:00:00 | 43 / 106 | 0 |
| ESZ6 | 10 | 2026-09-21 | 2026-10-02 | 09-21 21:00:00 | 10-02 21:00:02 | 80 / 134 | 0 |
| GCQ6 | 26 | 2026-06-05 | 2026-08-03 | 06-05 21:00:03 | 08-03 21:00:01 | 41 / 84 | 0 |
| GCZ6 | 42 | 2026-08-04 | 2026-10-02 | 08-04 21:00:02 | 10-02 21:00:05 | 89 / 194 | 0 |
| NQU6 | 42 | 2026-07-20 | 2026-09-18 | 07-20 21:00:00 | 09-18 21:00:00 | 56 / 120 | 0 |
| NQZ6 | 10 | 2026-09-21 | 2026-10-02 | 09-21 21:00:01 | 10-02 21:00:02 | 102 / 193 | 0 |

Query (**measured**, 2026-10-05T11:20Z): `select instrument, count(*), min(date), max(date), min(created_at),
max(created_at), round(avg(jsonb_array_length(price_buckets))), max(jsonb_array_length(price_buckets)),
count(*) filter (where price_buckets is null) from public.volume_profile_snapshots group by 1`. Total
173 rows.

| Fact | Evidence | Label |
| --- | --- | --- |
| **The per-price histogram is persisted**, not only POC and VA: `price_buckets` is a JSON list of `{price, volume, buy_volume, sell_volume}` per bin, ascending | one row each: ESZ6 2026-10-02 first bucket `{"price": 7724.0, "volume": 196, "buy_volume": 63, "sell_volume": 133}`, GCZ6 `{"price": 4154.0, "volume": 67, ...}`, NQZ6 `{"price": 30770.0, "volume": 8, ...}` | measured |
| Bin width as stored: ES 1.00 (7724, 7725, 7726), GC 1.00 (4154, 4155, 4156), NQ 5.00 (30770, 30775, 30780) | same query on `price_buckets->0..2` | measured |
| The bucket volumes sum exactly to `total_volume` on every row: `sum(bucket volume) = total_volume` is true for 43, 10, 26, 42, 42, 10 rows (all 173) | `select instrument, count(*) filter (where sum_ok) from (select instrument, (select sum((b->>'volume')::bigint) from jsonb_array_elements(price_buckets) b) = total_volume as sum_ok from public.volume_profile_snapshots) s group by 1` | measured |
| Cadence: one row per CME session per contract symbol, written at the daily reset, `created_at` 21:00:0x UTC (the DST reset hour) on every row shown. Newest rows are 2026-10-02 (a Friday); 10-03 and 10-04 are a weekend and today's row is written at the 21:00Z reset | `created_at` column of the rows above; `main.py:4757-4759` | measured (cadence), mechanism (reset rule) |
| Keyed by the contract symbol (ESU6 then ESZ6, GCQ6 then GCZ6, NQU6 then NQZ6), so the table is contract-specific across a roll. It has no continuous-contract key and no spread adjustment | `instrument` column values above | measured |
| It records the whole CME session from the reset (overnight plus regular), as one histogram. No intraday time dimension: no bucket carries a time, no row carries first-visit or last-visit time per price | `repository.py:55-65`; column list above | measured (columns), mechanism (writer) |
| Read back by `get_latest` and `get_recent` WITHOUT the buckets (compact POC, VA, hi/lo only); the buckets are read by `normalize_volume_profile_history` for the history API | `repository.py:100-115`, `websocket/history_api.py:431-444` | mechanism |

### `booksmart_data.level_reactions`

Columns (**measured**): `id`, `created_at`, `instrument`, (ordinal 4 absent), `price` double, `role`,
`tier`, `state`, `scenario`, `confidence`, `block_size`, `block_age_s`, `distance_ticks`,
`evidence_json` jsonb, `signal_id`, `source_tags`, `horizon`, `level_age_days`. Indexes on `id`,
`created_at`, `scenario`. This is the level reaction monitor's log (the reaction gate; see Q8), not a
profile table. Its `source_tags` column tags rows with profile origin (**measured**, `select source_tags, count(*) ... group by 1`: `["resting"]` 4,221; `["resting","hvn"]` 2,893; `["resting","poc"]` 888; `["resting","val","hvn"]` 431; `["resting","session_high"]` 426; empty 393; `["resting","hvn","vah"]` 250; `["resting","session_low"]` 225; `["resting","val"]` 152; `["resting","vah"]` 135), so a share of its rows are reactions at a profile level. Every tagged row in that list carries `resting` (393 rows have no tag).

| instrument | rows | oldest created_at | newest created_at |
| --- | --- | --- | --- |
| ESU6 | 2,251 | 2026-07-20 13:57 | 2026-09-17 16:11 |
| ESZ6 | 2,043 | 2026-09-21 05:32 | 2026-10-05 10:42 |
| GCQ6 | 4,425 | 2026-06-08 05:34 | 2026-07-29 18:50 |
| GCZ6 | 2,379 | 2026-08-04 11:52 | 2026-10-05 06:05 |
| NQU6 | 1,629 | 2026-07-20 15:10 | 2026-09-15 12:58 |
| NQZ6 | 509 | 2026-09-21 14:22 | 2026-10-02 13:45 |

(**measured**, `group by instrument` over about 13k rows.) Scenario counts: S5_WATCH 12,727;
S2_CONFIRMED 440; S3_CONFIRMED 41; S1_CONFIRMED 20; S6_PHANTOM 6; S4_BALANCE 2.

### `public.liquidity_key_levels`

Columns (**measured**): `id`, `timestamp`, `instrument`, `price_zone`, `zone_width_ticks`,
`avg_volume`, `max_volume`, `role`, `event_type`, `persistence_pct`, `distance_ticks`, `score`,
`trend`, `created_at`, `bucket_start`, `bucket_end`, `signal_horizon`, `window_seconds`,
`sample_count`, `snapshot_ts`. About 1.23 million rows (`pg_class.reltuples`), oldest 2026-06-15
13:27:12Z, newest 2026-10-05 11:21:03Z (`select min(l.timestamp), max(l.timestamp)`, **measured**, one
indexed min/max, global not per instrument). It is a resting-order (book) key-level log, not traded
volume.

Not queried: a per-price tape table (that is Q7), and `pattern_episodes` (Q8).

## Q6. What the terminal shows

Two surfaces draw the profile: the Structure page module and the chart overlay. All **mechanism**
(read at HEAD, not run in a browser) unless marked.

### Structure page: `frontend/src/features/structure/modules/VolumeProfileModule.tsx`

| Fact | Evidence |
| --- | --- |
| The histogram comes from the PERSISTED snapshot, not the live frame: `get_history` domain `volume_profile`, limit 1, newest row's `price_buckets`, refreshed on an interval. Only `{price, volume}` are parsed from each bucket; buy and sell volume are dropped at the client | `useStructureHistory.ts:89-100` (`parseBuckets`), `:141` (fetch, limit 1) |
| The histogram needs at least 5 positive-volume bins to draw | `VolumeProfileModule.tsx:26` (`MIN_PROFILE_BINS`) |
| Markers and the key-value block come from the LIVE `VOLUME_PROFILE` event: POC, VAH, VAL, session high and low, a "VA 70%" badge from `value_area_pct`, prior-day POC/VAH/VAL ("PD ..."), and the HVN list (price, volume, delta) | `useStructureLive.ts:250` (subscribe), `:108-121` (`parseVp`), `:65-76` (`VpView`), `VolumeProfileModule.tsx:93-114` |
| It draws no LVNs, no naked POCs, no developing value area, and no field that measures where price went after leaving an area | `VpView` has ten fields and none of them is one of those (`useStructureLive.ts:65-76`) |
| Detail route `/${product}/structure/profile` calls `get_history` domain `volume_profile` limit 1 | `ProfileDetail.tsx:54-56` |
| The Intel page names the profile twice (specialist cycle text) | `specialistCycle.ts:32,41` |

### Chart: `frontend/src/features/chart/overlays/vpProfile.ts`

This file is not a feed. It is a client-side computation that mirrors the backend math:
`deriveBinWidth` (smallest consecutive price delta in `price_buckets`), `parseVpBins`
(live or stored `price_buckets` to `{price, volume, delta}`) and `computeClientVp(bars, binSize)`.
`computeClientVp` builds POC, VAH, VAL and window high and low from MINUTE BARS: it spreads each
bar's buy and sell volume uniformly across the bins the bar covers, takes a 70% value area with
banker's rounding, and returns `priorDay: null`.

| Fact | Evidence |
| --- | --- |
| The client computation serves the non-SESSION lookbacks (`resolveVp`) | `useOverlayData.ts:159-195` |
| It also draws historical per-session POC/VAH/VAL segments and S-HIGH/S-LOW/PDH/PDL | `historyLevels.ts:74` |
| Live session profile: `VOLUME_PROFILE` subscription builds `data.vp = {poc, vah, val, sessionHigh, sessionLow, priorDay{poc,vah,val}, bins}` from `ev.price_buckets` | `useOverlayData.ts:455-490` |
| Stored fallback on a cold load: `get_history volume_profile` | `hydrate.ts:405-434` |
| The band is composed in `overlays/compose.ts:101-118` and drawn by `engine/profileBand.ts`: one bar per row, length = unsigned volume, delta drawn coincident at `|delta| * DELTA_SCALE` (12, D630), POC/VAH/VAL tags | `profileBand.ts` (header) |
| Key-level lines drawn: POC, VAH, VAL, HOD, LOD, PD POC, PD VAH, PD VAL | `overlays/keyLevels.ts:100-111` |
| The chart draws no HVNs, no LVNs and no naked POCs from the profile. Grep run: `hvn` (case-insensitive) in `overlays/keyLevels.ts`, no hit; the "naked" tag there comes from `LEVEL_REACTION`, not from the profile | grep, `keyLevels.ts` |

### The feed behind both: backend sender, followed

| Step | Fact | Cite |
| --- | --- | --- |
| Sender | `volume_profile_ws_loop` every 30 s while `market_data_allowed()`; it sends `volume_profile.get_state(active_symbol)` | `main.py:5888-5902` |
| Serializer | `serialize_volume_profile_state` emits `eventType` VOLUME_PROFILE, `ts`, `instrument`, `poc`, `poc_volume`, `poc_delta`, `vah`, `val`, `value_area_pct`, `session_high`, `session_low`, `hvns` (price, volume, delta), `price_buckets` (full per-bin list) and `prior_day` (date, poc, vah, val) | `websocket/serializers.py:750-788` |
| Not in the frame | LVNs, naked POCs and the developing value area are in `get_state()` (`tracker.py:331-391`) but the serializer does not carry them | `serializers.py:750-788` against `tracker.py:331-391` |
| History route | `normalize_volume_profile_history` returns `ts` (the date), `instrument`, `poc`, `vah`, `val`, high and low, `total_volume`, `price_buckets`; domain cap `VOLUME_PROFILE_CAP = 10` rows per page because the buckets are large | `websocket/history_api.py:431-444`, `:86-89`, `:874-881` |
| Topic and event names | `topics.ts:31,46`; `types/events.ts:349` | `frontend/src/services/ws/topics.ts`, `frontend/src/types/events.ts` |

Consequence stated as a fact about what is shipped, not a design: the terminal receives, per
30 s frame and per stored session, a price histogram with buy and sell volume, plus five levels
and the HVN list. No message, route or component carries any quantity about price's motion after
leaving a level, other than the separate `LEVEL_REACTION` feed (Q8).

## Q7. What tape a response measure could be computed from

All queries below were run 2026-10-05, 11:24Z to 11:29Z, from PowerShell in the main tree through the
AGENTS.md database form. The only reads past the catalog are an indexed `min/max` per instrument
and three bounded windows (named where used). No scan of `public.trades`.

### The price series that exist

| Series | Grain | Columns that matter | Span per instrument (min .. max, UTC) | Label |
| --- | --- | --- | --- | --- |
| `public.trades` | one row per print (`source='live'`) or per synthetic interval row (`source='backfill_vp'`) | `ts`, `instrument`, `price`, `volume`, `side` (smallint), `aggressor_raw`, `trade_id`, `source` | ESU6 2026-07-16 23:09 .. 09-18 14:18; ESZ6 08-12 15:06 .. 10-05 11:24; GCQ6 06-12 14:44 .. 08-04 01:41; GCZ6 08-02 22:00 .. 10-05 11:24; NQU6 07-16 23:09 .. 09-18 14:19; NQZ6 08-12 15:09 .. 10-05 11:24 | measured (`select min(ts)||' .. '||max(ts) from public.trades where instrument='X'`, indexed `ix_trades_instrument_ts`) |
| `public.minute_bars` | one row per instrument per minute | `timestamp`, `instrument`, OHLC (numeric), `volume`, `bid_volume`, `ask_volume`, `num_trades`, `source`, `created_at`. No per-price volume | ESU6 2026-02-12 19:58 .. 09-18 13:29; ESZ6 09-17 23:26 .. 10-05 11:22; GCQ6 03-04 21:10 .. 08-03 22:17; GCZ6 08-02 22:00 .. 10-05 11:22; NQU6 02-13 13:32 .. 09-18 13:29; NQZ6 09-17 23:26 .. 10-05 11:22 (plus GCM6, 03-04 .. 06-03, per the segment table in `tasks/tower-autodesk-2026-09-23/data-and-references.md:242-247`) | measured (same form on `minute_bars`, index `ix_minute_bars_lookup`) |
| `public.daily_bars` | one row per day | `trade_date`, OHLC, `settlement_price`, volume | **empty**: `select count(*) from public.daily_bars` returns 0 | measured |
| `public.volume_profile_snapshots` | one row per session per contract (Q5) | per-bin buy and sell volume; no time axis | 2026-06-05 .. 10-02 | measured (Q5) |
| `public.pattern_episodes` | one row per episode | `episode_type`, `side`, `level_price`, `verdict`, `opened_at`, `resolved_at`, `priors`, `observed` | 2026-08-25 .. 10-05 (counts in Q8) | measured |
| `public.absorption_events`, `public.bbo_quotes`, `public.large_trade_alerts`, `public.large_trade_followthroughs`, `booksmart_data.flow_absorption_events`, `public.refill_episodes` | event tables | not read for this report | not queried | catalog only (names listed by `information_schema.tables`) |
| `research.*` (31 objects, two views) | scratch tables left by earlier studies, among them `value_areas`, `va_fade`, `va_x`, `forward_paths` (anchor, entry, up/down excursion at 30/60/120/180 minutes), `mae`, `thrust`, `bar5`, `front_month` | per table | not queried | measured (catalog: `select table_name, table_type from information_schema.tables where table_schema='research'`); their harness is `docs/trader-manual/findings/harness/` (Q8) |

The `research` schema is the 2026-08 directional sprint's workspace (`docs/trader-manual/findings/harness/README.md:15`: "Everything writes into the `research` schema and is safe to drop and rebuild"). Whether those tables still hold current rows was not read.

### What the existing replay instrument reads (the project's own tape choice)

`scripts/replay_value_area_acceptance.py` (the instrument behind D633, 8.76) takes its tape from three statements:

| Use | Source | Cite |
| --- | --- | --- |
| Profile-building prints: price and summed volume per minute per price, all `source` values, by root | `public.trades` | `scripts/replay_value_area_acceptance.py:112-117` (`PRINTS_SQL`) |
| Minute closes: last print of each minute, `source = 'live'` only | `public.trades` | `:130-139` (`CLOSES_SQL`) |
| The forward price path for the race (high, low, close, volume) | `public.minute_bars` | `:141-146` (`BARS_SQL`) |
| Lossy-minute screen | `public.system_metrics` `queue_overflow_drops` | `:119-128` (`OVERFLOW_SQL`) |

The race itself is `research/episode_outcomes.py:241-278` `first_touch_race(reference, distance, bars)`: UP or DOWN for whichever of `reference +/- distance` a bar's high or low touched first, AMBIGUOUS if one minute holds both, NEITHER if a complete window touched neither (mechanism, read at HEAD). The forward window is `(at, at + horizon]` from `forward_window` (`:210-238`); scoring wrapper `research/acceptance_scoring.py:19-23` (DISTANCE GC 6.1, ES 5.375, NQ 20.0; HORIZON 60 minutes).

### Coverage, from the project's instrument

`PYTHONPATH=src python scripts/tape_coverage.py --days 7`, run 2026-10-05T11:23Z, exit 0 in about 1.2 s. It reads `public.minute_bars` (`scripts/tape_coverage.py:32-41`), not `public.trades`. Output (**measured**):

| Day | ESZ6 actual/expected | GCZ6 | NQZ6 |
| --- | --- | --- | --- |
| 2026-09-29 | 1366/1365 (100.1%) | 1379/1380 (99.9%) | 1366/1365 (100.1%) |
| 2026-09-30 | 1367/1365 | 1377/1380 (99.8%) | 1366/1365 |
| 2026-10-01 | 1366/1365 | 1380/1380 | 1366/1365 |
| 2026-10-02 | 1246/1245 | 1260/1260 | 1246/1245 |
| 2026-10-03 | 0/0 (closed) | 0/0 | 0/0 |
| 2026-10-04 | 120/120 (Sunday open) | 120/120 | 120/120 |
| 2026-10-05 (partial) | 681/684 (99.6%) | 682/684 (99.7%) | 682/684 (99.7%) |

Healthy case for this query: expected equals actual with a live-written share near 100%, which is
what every row shows. A closed market prints `0 0 -`, as on 10-03. The tool's own footer reads:
"live-written counts rows written within 3 minutes of the minute they cover. It reads the row's
timing, not its source label, which a heal rewrites." The live-written share is 97% on 10-02 and 99
to 100% on the other days.

**What the coverage run does not say.** It counts bar ROWS. It says nothing about the volume in a
bar or about `public.trades`. Two measurements below show that the stored profile volume is not
always the bar volume.

### Caveats, each with its source

| # | Caveat | Evidence | Label |
| --- | --- | --- | --- |
| 1 | **A stored profile can hold much less volume than the bars of the same session.** Snapshot `total_volume` against `sum(minute_bars.volume)` for the same CME-day window (prior 21:00Z to this date's 21:00Z), 10 sessions 2026-09-21 to 10-02. Ratio snapshot over bars: ESZ6 0.797 to 0.999 (median 0.997; 3 of 10 sessions under 0.95); GCZ6 0.889 to 1.000 (median 0.997; 2 of 10); **NQZ6 0.524 to 0.991 (median 0.849; 8 of 10)**. Lowest per product: ESZ6 09-24 0.797, GCZ6 10-02 0.889, NQZ6 10-02 0.524 (299,939 against 572,202). The 21:00Z window edge assumes DST, which holds until 2026-11-01. | psql from PowerShell: `select s.instrument, s.date, s.total_volume, (select sum(m.volume) from public.minute_bars m where m.instrument=s.instrument and m.timestamp >= (s.date-1)::timestamptz + interval '21 hours' and m.timestamp < s.date::timestamptz + interval '21 hours') from public.volume_profile_snapshots s where s.instrument in ('ESZ6','GCZ6','NQZ6') and s.date >= '2026-09-21'` (30 rows) | measured (ratio); the CAUSE is not measured, see OPEN |
| 2 | Mechanism recorded for the same shortfall in 2026-07 and 08: a stored profile is built only from ticks that arrived while the process ran, is cleared at the session boundary, and the stored row carries no field saying which part of the session it holds | `docs/market-dynamics-ledger.md:3490-3512` (entry 3.23: "gold 41 buckets at 100.0% session coverage, the S&P 13 at 37.6%, the Nasdaq 24 at 46.6%", 2026-07-23). A backfill seeder now exists (`src/booksmart/backfill/seeder.py:322`, `tracker.seed_bar`), and the snapshot table still has no coverage column (Q5 column list) | mechanism (3.23), measured (columns) |
| 3 | `public.trades` holds two kinds of row. `backfill_vp` rows are per-interval synthetic aggregates, one row per price per minute per side, stamped at the minute start, with `aggressor_raw` NULL and `trade_id` of the form `vp:<epoch>:<price>:B|S` | `src/booksmart/backfill/orchestrator.py:1163-1210` (`_vp_bars_to_trade_rows`); `src/booksmart/monitoring/service.py:967-975` ("166,077 backfill_vp rows, which are per-interval synthetic aggregates rather than real prints") | mechanism |
| 4 | The history API filters trades to `source == 'live'` because "backfill_vp rows are MINUTE AGGREGATES, 74.0% of the tail at ten lots" | `src/booksmart/websocket/history_api.py:1441-1445` | mechanism (the 74.0% is quoted from D383, not re-run) |
| 5 | A freshness probe on `public.trades` needs the writer in the grouping: `backfill_vp` kept inserting while live prints were dead on 2026-08-19 to 20, so `max(ts)` read healthy | `tasks/lessons.md:4463-4469`; `monitoring/service.py:967-975` | measured (2026-08, quoted) |
| 6 | `public.trades` has recurring regular-hours holes in LIVE rows. On `ESU6` source `live`, 13:30Z to 20:00Z (390 minutes): 2026-08-12 371 present, 08-13 342, 08-14 280, 08-17 298, 08-18 298; "Every day loses RTH minutes. A 32-minute hole sits inside the normal range." The file ties this to the standing defect "public.trades has permanent RTH holes" and "the stored-trade frontier lags inside RTH". Those figures are from 2026-08 and were NOT re-measured today | `tasks/tape-hole-diagnosis-2026-08-20.md:50-63` | measured (2026-08-20, quoted, not re-run) |
| 7 | A closed-market or outage hole and a healthy day return the same empty row set. The project's own control for "is a gap an outage" is `scripts/tape_coverage.py` (expected minutes from `MarketHoursSpec`), which today reports no gap on `minute_bars` | `tape_coverage.py` output above | measured |
| 8 | **`minute_bars` and `public.trades` hold ONE contract per product per period.** The front month is `ESU6` to 2026-09-18 then `ESZ6`, `GCQ6` to 08-03 then `GCZ6`, `NQU6` to 09-18 then `NQZ6`; a roll is a break in every series. Measured overlap at the ES roll: on 2026-09-17 23:00Z to 09-18 15:00Z, `ESU6` has 615 bars (last 13:29Z) and `ESZ6` has 934 (first 23:26Z) | `select instrument, count(*), min(timestamp), max(timestamp) from public.minute_bars where instrument in ('ESU6','ESZ6') and timestamp >= '2026-09-17 23:00' and timestamp < '2026-09-18 15:00' group by instrument`; `tasks/combination-ideas-2026-09-24.md:232` ("a roll is a break in every series") | measured (overlap), mechanism (one front month at a time) |
| 9 | `minute_bars.source` says which writer ran, not which contract traded. In the last week 98% of rows carry `history`: 2026-09-28 to 10-05, ESZ6 7,198 `history` and 316 `live`; GCZ6 7,263 and 317; NQZ6 7,197 and 317. A heal rewrites the label, so the label is not a measure of whether a bar was recorded live | `select instrument, source, count(*) from public.minute_bars where timestamp >= '2026-09-28' and instrument in ('ESZ6','GCZ6','NQZ6') group by 1,2`; `tape_coverage.py` footer; `tasks/atlas-city-2026-10-02/make-model.mjs:656` | measured |
| 10 | Bar volume is aggressor-split under a misleading name: `bid_volume` is BUY-aggressor volume | `docs/market-dynamics-ledger.md:7896` (8.65) and 3.24 at `:3514` | measured (2026-08-20, quoted) |
| 11 | Expired contracts are not served by the history plant: `ESU6` and `NQU6` (expired 2026-09-18) and `GCQ6` (expired 2026-08-27) return `rp_code 7` "reference data not available" | `tasks/rithmic-history-recheck-2026-09-27.md:98-100` | measured (2026-09-27, quoted) |
| 12 | `public.trades` is a compressed hypertable; old chunks are compressed (the 2026-09-23 census lists ESU6 trades as 18,342,047 rows inside compressed chunks to 09-08) | `tasks/tower-autodesk-2026-09-23/data-and-references.md:233-241` | observed (quoted; the compression state was not re-queried) |
| 13 | Depth: the 2026-09-24 inventory gives about six and a half months of GC bars and about four of ES and NQ, and findings-tier data at about three weeks | `tasks/combination-ideas-2026-09-24.md:226-236` | observed (quoted) |

### Reading of what each tape can and cannot supply (facts about content, not a design)

| Question a response measure would ask | `minute_bars` | `public.trades` live | `volume_profile_snapshots` |
| --- | --- | --- | --- |
| Where price went after leaving a level, in time order | yes: high, low, close per minute | yes, per print, with holes (caveat 6) | no time axis |
| Volume at each price during a session | no (one total per bar; the repo's own `computeClientVp` and `seed_bar` spread it uniformly across the bar's range, Q4 and Q6) | yes | yes, one histogram per CME day, completeness varies (caveat 1) |
| When in the session a given price was traded (time at price, first and last visit) | no | yes, by recomputation from prints | no |
| Aggressor side per price | no (bar-level split only) | yes (`side`), absent on `backfill_vp` rows' `aggressor_raw` | yes (`buy_volume`, `sell_volume`) |
| History depth | 2026-02-12 (ES), 03-04 (GC), 02-13 (NQ) | 2026-06-12 (GC), 07-16 (ES, NQ) | 2026-06-05 (GC), 07-20 (ES, NQ) |

## Q8. Earlier measurements of price reacting at a level

One line of result each, with the source. "Not re-run" means the figure is quoted from the named
file at HEAD. Entry numbers are `docs/market-dynamics-ledger.md` section numbers.

### Acceptance at a value or reference edge (the VA-edge family)

| Item | One-line result | Source | Label |
| --- | --- | --- | --- |
| **D633 / entry 8.76** (the failed holdout; not re-measured) | Out of sample (2026-09-18 on, 12 sessions per product), no reference passes on all three products. At the session's own value area an accepted break continued LESS often than a rejected one: accepted 0.583 (63/108) GC, 0.494 (42/85) ES, 0.553 (42/76) NQ; rejected 0.617, 0.614, 0.625; base 0.513, 0.512, 0.507. Prior-day VA: GC 0.490 / 0.509, ES 0.577 / 0.571, NQ 0.571 / 0.556; prior-day high and low: GC 0.492 / 0.519, ES 0.627 / 0.619, NQ 0.485 / 0.714 (accepted / rejected; base near 0.51, ES prior-day high-low 0.461) | `docs/market-dynamics-ledger.md:8446-8497` | measured (2026-10-05, quoted) |
| 8.76, the file's own flag | The rejected rate at the session VA (0.614 to 0.625 against a base near 0.51, same on all three products) is "not measured and it matters": it was not the question fixed in advance, 12 sessions are not independent, ES and NQ move together, and there was no split by time of day. "A candidate for a study with its own held-out days, and 8.71's failed auction is the nearest thing measured" | `ledger:8490-8497` | measured (quoted), candidate not a finding |
| Race definition used by 8.76 | Which came first within 60 minutes: travel of the product's distance in the break's direction or the same distance against. Distance 6.1 points GC, 5.375 ES, 20 NQ; accepted runs followed from the accepting close, rejected runs from the close that ended them; the gate (closes, volume) fitted per product on 2026-09-02 to 09-17 (GC) and 09-02 to 09-11 (ES, NQ) | `ledger:8451-8461`; `src/booksmart/research/acceptance_scoring.py:19-23`; `src/booksmart/research/episode_outcomes.py:241-278` | mechanism |
| 8.60 (the "2 closes and 150 contracts" priors) | BREAK_ACCEPT scored against its local control at the T3 yardstick: 60 minute lift -7.2 on 585 scored PROMOTED rows (15 minute -0.6); the sign held from the 2026-08-26 rerun (-19.5 on 71). The priors are `acceptance_min_closes = 2` and `acceptance_min_volume = 150`, "borrowed from the level reaction machine by VP.1 and never fitted"; median PROMOTED duration 59 s ES, 71 s NQ, 88 s GC; median volume outside on a promoted ES run 823 against the floor 150 | `ledger:7667-7724`; values at `indicators/volume_profile/config.py:33-34` | measured (2026-09-11, quoted); mechanism for the priors |
| 8.61 | No episode type precedes more movement than the hour around it already carries; break-and-accept is "a symmetric fade of a fifth of a T3" (entry title) | `ledger:7726` | measured (title read; body not re-read here) |
| 8.62 | The bias ledger's emits fade at one hour: with-side -0.41 T3 (z -5.1, 453 emits). Filing PROMOTED BREAK_ACCEPT for the other side removes the fade (-0.00 at 60 minutes) and adds no edge | `ledger:7774-7818` | measured (2026-09-12, quoted) |
| 8.67 | The 8.62 one-hour fade is stable: ten more days moved both statistics by 0.02 T3 and neither sign (`shipped` -0.42, z -5.8, 506 emits) | `ledger:7971-7989` | measured (2026-09-22, quoted) |
| 8.66 | Practitioner acceptance is time AND volume spent AT the new prices; no threshold is stated in 4 years (15 of 3,022 acceptance sentences carry a number, all of them widths or narration); the call is made within about 5 to 10 minutes. Our own volume count includes contracts printed back inside the value area during a minute that closed outside | `ledger:7930-7969` | convention (doctrine), measured (the 15 of 3,022 count, quoted) |
| Doctrine 10.4 | Over 979 stored break-and-accept episodes since 2026-09-02 at floor 150 and 2 closes: median episode decided one minute after the first close beyond the edge; a 30-minute deadline decided 2 of 1,510 episodes; of 438 rejected breaks 153 failed on closes alone, 86 on volume alone, 199 on both | `docs/vp-doctrine-2026-09.md:444-467` | measured (quoted) |
| Doctrine 10.2 | Absorption near a prior-day reference (VA edges, POC, session extremes) against away: GC .568 (74) vs .527 at 0.25 of a stop, ES .731 (26) vs .512, NQ .389 (18) vs .507; "six looks with one landing where chance would put one isn't a result". It then states: "the other half of effort against result, the price response at a reference, wasn't screened" | `docs/vp-doctrine-2026-09.md:398-421` | measured (quoted); the response screen is stated as not run |

### Earlier value-area behaviour studies (2026-08, the `research` schema harness)

| Item | One-line result | Source | Label |
| --- | --- | --- | --- |
| Value-area fade, 62 product-days, 355 trades | Fading value-area edges does not beat a random entry on the same product, day and side: pooled excess +5.4 points (95% interval -3.8 to +14.5); the fade's win rate tracks the day's own random rate (29.4 vs 25.5 on days fighting the side, 53.8 vs 49.5 neutral, 67.0 vs 69.8 favouring it) | `docs/trader-manual/findings/value-area-fade-2026-08-05.md:18-59` | measured (2026-08-05, quoted) |
| Value-area construction | The same fade-LONG below prior value held two hours runs from +11.6 to -6.7 points depending only on how the value area is drawn (percentile or contiguous band; typical-price or spread histogram); every construction is a null | `docs/trader-manual/findings/value-area-construction-2026-08-08.md:8-11` | measured (2026-08-08, quoted) |
| Pre-registration: buy below prior value, 120 minutes | Filed 2026-08-08 for a holdout from 2026-08-05 onward under `c_spread`; the file says "no measurement adjudicates" the construction and that "the production profile snapshots were checked and are unusable, carrying 5 to 59 buckets a day and session volumes as low as 37 contracts" (as of 2026-08-08; the snapshots now average 41 to 102 buckets, Q5). Whether the pre-registered test was run was not read | `docs/trader-manual/findings/prereg-fade-long-2h.md:1-68` | measured (quoted); run status unread |
| Forward-path dataset | `research.forward_paths`: 214,462 rows, one per minute bar on ESU6, NQU6, GCQ6 2026-02-12 to 2026-08-04, with furthest up and down travel at 30, 60, 120 and 180 minutes and the bar count in each window; about 54% of ES and NQ anchors had complete three-hour windows (the plant's history coverage was about a quarter of trading minutes at the time) | `docs/trader-manual/findings/forward-paths-baseline-2026-08-04.md:11-27` | measured (2026-08-04, quoted) |

### Failed auction and level reactions

| Item | One-line result | Source | Label |
| --- | --- | --- | --- |
| 8.71, failed auction census | At a session reference (prior cash high and low, overnight, prior full day, prior week; NOT value area or POC) a probe that closes back inside within three bars happens 2.5 times a session on ES and NQ and 4.1 on gold; two in three return within three bars, nine in ten within ten on the S&P; an absorbing wall near the reclaim accompanied 4.5% of ES failed auctions and 2% of NQ and GC; no trade was scored | `ledger:8180-8222`; `scripts/failed_auction_census.py` | measured (2026-09-25, quoted) |
| 8.71, the timing observation | The signed move toward the fade side one hour after the reclaim was positive on the S&P every week mid-June to mid-August and negative in six of the following seven; the split was chosen after reading the table | `ledger:8216-8219` | observed, not tested (the entry's own label) |
| `FAILED_AUCTION` episodes live | 85 rows in `public.pattern_episodes`, 2026-09-28 to 2026-10-05: PROMOTED 44, INVALIDATED 41 | `select verdict, count(*), min(opened_at)::date, max(opened_at)::date from public.pattern_episodes where episode_type='FAILED_AUCTION' group by 1`, 2026-10-05T11:30Z | measured |
| 7.15, level reactions | 96.1% of 7,162 reactions (every row carrying a scenario) over 81 days were `S5_WATCH`; 235 `S2` breaks of which 125 (53.2%) were the "ambiguous" arm at confidence 0.5 (volume under 150 beyond); HELD, BALANCE and PHANTOM all gold; `NAKED_*` and `VALUE_*` zero rows | `ledger:4973-5017` | measured (2026-08-27, quoted) |
| `level_reactions` today | Counted by the first matching source tag (poc, then vah or val, then hvn, then session high or low, else other): `poc` S5 1,125, S2 22; `va_edge` S5 1,561, S2 24, S3 1; `hvn` S5 3,983, S2 104, S3 7, S1 2, S4 1; `session_hl` S5 905, S2 36, S3 5, S6 3, S1 1, S4 1; `other` S5 5,153, S2 254, S3 28, S1 17, S6 3. So profile-tagged levels (`poc`, `va_edge`, `hvn`) already log reaction scenarios, almost all of them `S5_WATCH`. These rows are levels the order book also marked (every tagged row carries `resting`), so they measure book behaviour at a profile price, not traded-volume response | `select case ... end as cls, scenario, count(*) from booksmart_data.level_reactions group by 1,2` (cases on `source_tags::text like '%"poc"%'` and so on), 2026-10-05T11:27Z | measured |
| 8.45 (the one place price is scored against profile levels by name) | On 45 signals, of 94 key-level candidates on the signal side beyond entry, 39 (41%) were reached before the stop; the prior day's and prior cash session's high and low 13 of 69 (19%). Past T3, 10 of 45 signals had a reachable candidate and 5 of those a key level the brief named: VAH and call wall (420), VAL (421), call wall (443), POC, VAH and call wall (445), call and put wall (451). Signals, not profile areas, are the unit; a level is scored by whether the tape reached it before the stop | `ledger:6908-6926` | measured (in sample, quoted) |
| 7.1 | "No measurement of what price actually does on either kind of retest [of a high-volume node, balanced or one-sided] exists, and the source claims none" | `ledger:4379-4404` | not measured and it matters (the entry's own label) |
| 7.10 | Share of a level's own volume that survives as net imbalance: median 0.047 ES, 0.071 GC, 0.048 NQ; one-sided (a third or more) is 5.8% of GC bins and 3.4 to 3.7% of ES and NQ bins; "whether a bin past the ninetieth percentile is followed by continuation, rejection, or neither is the question ... no part of this touches it" | `ledger:4673-4712` | measured (21 days to 2026-08-21, quoted) |
| 7.5 and 7.6 | The count of high-volume shelves depends on the grid: the same nine sessions gave 23 shelves on the coarse grid, 51 on the fine grid and 36 with the separation rule split off; a session's traded range had no empty interior bin in 532 bins examined (small sample, no gap open) | `ledger:4491-4544` | measured (2026-08-18, quoted) |
| 3.23 | A stored profile is "a profile of whichever 37.6% survived" when a restart truncates it (S&P 37.6%, Nasdaq 46.6%, gold 100% on one sampled day) | `ledger:3490-3512` | mechanism with measured counts (2026-07-23, quoted); see Q7 caveat 1 for today's ratios |

### VALUE_REJECT

| Fact | Evidence | Label |
| --- | --- | --- |
| The flag `value_reject_enabled` defaults to False in code (`config.py:298`, env `AI_VALUE_REJECT_ENABLED`) and is `true` in the running environment of all three product containers | `docker inspect <container>` env filtered to the one key, 2026-10-05T11:26Z: booksmart-booksmart-1, -es-1, -nq-1 all `AI_VALUE_REJECT_ENABLED=true` | measured |
| What it does when on: VAH and VAL become tracked "ephemeral value edges" in the level-reaction monitor and terminal as `VALUE_REJECT_CONFIRMED` or `VALUE_BREAK`; a value reject populates `last_confirmation` and arms the `VALUE_REJECT` trigger | `indicators/liquidity/level_reaction.py:59-67, 249-278, 340-349`; `signals/bias_tracker.py:608-640, 724-728`; `signals/construction.py:547` | mechanism |
| `booksmart_data.level_reactions` holds no `VALUE_*` and no `NAKED_*` scenario: `select scenario, count(*) ... group by 1` returns six labels only (`S5_WATCH` 12,727; `S2_CONFIRMED` 440; `S3_CONFIRMED` 41; `S1_CONFIRMED` 20; `S6_PHANTOM` 6; `S4_BALANCE` 2). Healthy case for this query: the same group-by returns the S-labels, which it does, so the query works. The persistence docstring lists S1 to S4 and S6 as the persisted terminals, so the absence of `VALUE_*` rows is not by itself evidence that none occurred | psql 2026-10-05T11:26Z; `signals/level_reactions.py:1-14` | measured (absence in the table), mechanism (what the writer is documented to persist); WHY there are none is not determined, see OPEN |

### Not found

Anything in `docs/market-dynamics-ledger.md` measuring what price does AFTER leaving a point of control or a volume node (as opposed to a value-area edge or a session reference). Greps run over the ledger: headings for `POC|point of control|HVN|LVN|volume node|value area|value-area|failed auction|VALUE_REJECT` (one heading hit, 8.71) and body text for `\bPOC\b|point of control|high-volume node|volume node|\bHVN\b|\bLVN\b` (seven body hits, lines 3506, 4397, 4420, 4500, 4537, 4554, 6926; read in context: 3506 coverage warning, 4397 the unmeasured retest claim of 7.1, 4420 the grid, 4500 shelf definition, 4537 thin-bin note, 4554 a normalisation by POC, 6926 inside entry 8.45, which is listed in the table above and reports price reaching named key levels in sample). What the same greps return where a result exists: they return the entry heading, as 8.71 does for the failed auction. So no ledger entry scores price motion from a POC or a node.

## Q9. Anything already built that is close

All **mechanism** (read at HEAD) unless marked. Greps were run with Grep over `src/booksmart`,
case-insensitive, and every hit set was read in context.

### Hits and what each does

| Hit | What it does | What it does NOT do | Cite |
| --- | --- | --- | --- |
| `compute_hvns`, `compute_lvns`, `compute_naked_pocs` | Describe the CURRENT session histogram's peaks, thin spots between peaks, and unvisited prior POCs | Record when a node formed, nor price's later behaviour at it; nothing persists them | `indicators/volume_profile/analytics.py:85-232` |
| `ValueAreaAcceptanceTracker` plus `ValueAreaExcursionEvent` and `ValueAreaAcceptanceEvent` | Counts minute closes beyond the settled value-area edge; publishes STARTED, REJECTED (run ended before the prior was met) and ACCEPTED | Measure motion after the event. An accepted run that comes back inside "belongs to the ledger" per its own docstring | `indicators/volume_profile/acceptance.py:32-243`, `:121-131` |
| `BreakAcceptDetector` (episode type `BREAK_ACCEPT`) | Consumes the tracker's events and files an episode row (`level_price` = the edge the run anchored to, verdict PROMOTED, INVALIDATED or EXPIRED) | Own any geometry; "the detector owns none of that geometry" | `episodes/detectors/break_accept.py:1-29`; row counts today PROMOTED 1,370, INVALIDATED 964, EXPIRED 2 (measured, 2026-10-05T11:30Z) |
| `FailedAuctionDetector` (episode type `FAILED_AUCTION`) | Tracks named session references (prior cash high and low, pit window, overnight, prior full day, prior week; each read from ONE contract's stored minute bars) and files an episode when price probes through one and closes back inside within the reclaim window; the first failed probe retires the reference for its day | Use the value area or the POC as a reference: `references()` builds only the `prior_rth`, `pit`, `overnight`, `prior_day`, `prior_week` high and low pairs | `episodes/detectors/failed_auction.py:1-110`; `indicators/liquidity/session_references.py:175-227`; installed by `main.py:271-292`, `:6119-6121` |
| `StopRunReclaimDetector` and `LevelResolutionDetector` (the `flow_absorption.py` and `loading.py` detectors were listed, not read) | Episodes keyed to tracked book levels (break then reclaim with a defender; a trend arriving at a heavy resting level and the level's answer) | Reference traded-volume areas in the two read; they follow the book monitor | `episodes/detectors/stop_run_reclaim.py:1-22`, `level_resolution.py:1-18`; `episodes/base.py:3` ("generalizes `LevelReactionMonitor`") |
| `LevelReactionMonitor` and `signals/level_reactions.py` | The book-driven state machine: TRACKING, APPROACH, TEST, then terminal S1 rejection, S2 break, S3 trap, S4 balance, S5 grind, S6 phantom; naked and value-edge variants under flags; rows persisted to `booksmart_data.level_reactions` (Q5) | Use traded volume: its docstring says "there is no Volume Profile dependency". It reads resting orders, prints at the level, displayed-size changes and absorption events. A profile price enters only as a TAG on a book level (`vah`, `val`, `poc`, `hvn`) | `indicators/liquidity/level_reaction.py:1-24, 59-67`; `signals/level_reactions.py:1-14` |
| `clustering.py` profile tags | Tags the book's resting levels `poc`, `vah`, `val`, `hvn`, prior-day levels, session extremes, `naked_poc` from the tracker state | Compute any response | `indicators/liquidity/clustering.py:708-777` |
| `acceptance_max_beyond_ticks` (30) and `acceptance_min_volume` (150) | The monitor's own S2 acceptance gate (contracts traded beyond a book level, within 30 ticks) which VP.1 borrowed for the profile tracker | -- | `indicators/liquidity/config.py:50-51`; `level_reaction.py:725-776, 952` |
| `indicators/absorption/detector.py` | Absorption at a level (a rejection is "a level pushing" back) | Reference value areas or nodes as the unit | `indicators/absorption/detector.py:125, 313` |
| `research/acceptance_replay.py`, `research/acceptance_scoring.py`, `research/episode_outcomes.py` (`first_touch_race`, `forward_window`, `local_rate`, `t3_distance`) and `scripts/replay_value_area_acceptance.py` | The project's measurement instruments: replay stored tape through the live tracker; segment runs of minute closes outside an edge for five kinds (`session`, `pvah`, `pval`, `pdh`, `pdl`); score each event by a 60-minute first-touch race against a per-hour base rate. Read-only, not imported by the live path | Cover POC, HVN, LVN, naked POC or any area that is not a value-area or prior-day-extreme edge: `KINDS = ("session", "pvah", "pval", "pdh", "pdl")` | `research/acceptance_replay.py:40-41`; `research/acceptance_scoring.py:19-23`; `research/episode_outcomes.py:3-7, 210-278`; `scripts/replay_value_area_acceptance.py:1-14` |
| `scripts/failed_auction_census.py` | Counts failed-auction events on stored minute bars at session references | Score a trade | ledger 8.71 source line (`ledger:8180-8185`) |
| `research/episode_outcomes.py` `score_episode` and `scripts/score_episode_outcomes.py` | Score a resolved episode's maximum favourable excursion against a T3-scale yardstick and a +/-60 minute local control | Handle value-area areas other than as the episode's `level_price` | `research/episode_outcomes.py:1-40` |
| `signals/construction.py` | Registers every profile level (POC, developing POC, VAH, VAL, developing VAH/VAL, session high and low, every HVN, prior-day levels, naked POCs) as a Tier-C magnet for target selection, and uses LVN prices to bound a "void" between peaks | Score how often price reached them | `signals/construction.py:981-1015, 1201-1229` |
| Directive R6 and R8 | Rules on where price sits relative to POC and VA width | Use any history of reactions | `ai/mech_directive.py:654-696` |
| `classify_volume_profile` and `fusion._DIM_OF_KEY` | `classify_volume_profile` returns an always-degraded `volume_profile` Finding: with all developing-VA fields None it defers `developing_va_disabled`, otherwise `developing_va_unimplemented`. `_DIM_OF_KEY` holds `liquidity`, `options`, `large_trades`, `candles`, and its own comment says `volume_profile` "is deliberately NOT here (A4): its classifier has no non-degraded return path" | Vote | `ai/mech_dimensions.py:950-980`; `ai/specialists/fusion.py:33-41` (re-checked here; this replaces the "observed" label Q4 gave these two rows) |
| Frontend `computeClientVp`, `historyLevels.ts` | Recompute POC/VAH/VAL from minute bars client-side; draw per-session POC/VAH/VAL history segments | Draw any response quantity (Q6) | `frontend/src/features/chart/overlays/vpProfile.ts`; `historyLevels.ts:74` |

### Every "nothing does X", with the greps run and a control

Control for all of them: the same greps DO hit where the thing exists. `\bhvn|\blvn|\bnode` hits
`analytics.py` (`compute_hvns`, `compute_lvns`, 18 hits) and `clustering.py:735-777`;
`naked_poc|naked_prior|naked.*poc` hits 11 files (35 hits); `reaction` hits 29 files (208 hits).
So a zero below is the pattern failing to find a thing, not a pattern that cannot find.

| Claim | Greps run (over `src/booksmart/**/*.py`, case-insensitive) | Result |
| --- | --- | --- |
| Nothing computes price's motion away from or back to a traded-volume area (POC, VA edge, HVN, LVN) after the area is formed | (1) `response\|departure\|excess\|rejection` over `indicators/`: 7 hits, all comments or docstrings (`absorption/detector.py:125,313`; `acceptance.py:113,124,158`; `level_reaction.py:8,956`); (2) `response\|departure\|excess\|rejection\|\bhvn\|\blvn\|\bnode` over `indicators/liquidity/` (9 hits in 2 files) and, with `reaction` added, over `indicators/volume_profile/` (36 hits in 4 files): all are node detection, node tagging or the monitor's S1 label; (3) the same list plus `reaction` over `episodes/`: 6 hits, 4 are prose ("departure" in `loading.py:11,264`, "rejection" in `break_accept.py:89` and `runner.py:264`) and `base.py:3`, `runner.py:117` name the monitor; (4) `reaction` over all of `src`: 208 hits, 29 files, the book monitor, its persistence, its wire, prompts, and bias logic | none found |
| Nothing computes time-at-price, single prints, poor or excess extremes, first or last visit per price, or an initial balance on the traded-volume profile | `revisit\|retest\|time_at_price\|tpo\|time-at-price\|first_visit\|poor_high\|poor_low\|single_print\|single print\|excess_high\|rotation_factor` over `src`: 8 hits in 6 files; read in context: `retest_grace_windows` in the book monitor (`liquidity/config.py:53`, `level_reaction.py:746-747`), a comment in `stop_run_reclaim.py:185`, a large-trade "single print" comment (`prompt_builder.py:2183`), `greeks.py` and `calendar.py` (unrelated) | none found (consistent with doctrine 10.5, `docs/vp-doctrine-2026-09.md:469-473`) |
| No table stores a node, a reference area, or a period profile | catalog query Q5 on `table_name ilike '%profile%' or '%volume%' or '%level%' or '%reference%'` returned three tables only; plus the full public/booksmart_data/research list in Q7 | none found (healthy case: the same query returns `volume_profile_snapshots`, `level_reactions`, `liquidity_key_levels`, so it sees what exists) |
| The terminal and the WebSocket frame carry no LVN, naked POC, or developing VA | `lvn\|low_volume_nodes\|naked_prior_pocs\|nakedPoc\|naked_poc` over `frontend/src`: no match; `low_volume_nodes\|naked_prior_pocs\|developing_` over `src/booksmart/websocket`: no match (control: the same names hit `tracker.py`, `telegram/formatters.py` and `ai/prompt_builder.py`, Q4) | none found |
| R3 (reference store) and R4 (period profile) of the upgrade design are not built | Q5 catalog query; `docs/vp-upgrade-design-2026-09.md:299-339` read, and `tasks/vp-go-live-2026-10-04.md:243` ("not designed anywhere") | not built; the design names no table, column or field list (greps run on the design file in Q2) |
| The `FAILED_AUCTION` detector does not use value-area or POC references | read of `session_references.py:175-227` (the five reference pairs built) | confirmed |

### The nearest instruments, stated as fact

1. **For "price against a value-area edge, scored forward"**: `scripts/replay_value_area_acceptance.py` with `research/acceptance_scoring.py` and `research/episode_outcomes.py` is built, tested (`tests/research/test_acceptance_scoring.py`, `test_acceptance_replay.py`, `tests/scripts/test_replay_value_area_acceptance.py`) and was the instrument for D633.
2. **For "price at a session reference, counted"**: `scripts/failed_auction_census.py` and the live `FailedAuctionDetector`.
3. **For "reaction at a book level tagged with a profile name"**: `booksmart_data.level_reactions` (Q8 table).
4. **For "where the volume was traded"**: the persisted per-bin buy and sell histogram per session (Q5) and, in memory, the tracker's `_bins` (Q4).
5. No instrument measures price after leaving a POC or a volume node.

## Summary: the five facts that change the design most

Facts only; no design and no recommendation.

| # | Fact | Where | Label |
| --- | --- | --- | --- |
| 1 | The per-bin buy and sell histogram is persisted once per CME session per contract (173 rows, bucket volumes sum to `total_volume` on all), with no time axis, so any "how price moved away from an area" has to come from a separate price series. | Q5 | measured |
| 2 | A stored session profile is not always the session's volume: snapshot `total_volume` over `minute_bars` volume for the same window ran 0.797 to 0.999 on ESZ6, 0.889 to 1.000 on GCZ6 and 0.524 to 0.991 on NQZ6 (8 of 10 NQ sessions under 0.95), 2026-09-21 to 10-02. The cause was not measured. | Q7 caveat 1 | measured (ratio) |
| 3 | HVNs, LVNs and naked POCs exist only in the live tracker for the current session; they are not stored, and the 30-second frame and both terminal surfaces carry POC, VAH, VAL, session high and low, prior-day levels and the HVN list, with no LVN, no naked POC, and no departure or response field. | Q4, Q5, Q6 | measured and mechanism |
| 4 | The design's only forward measure (R3's "return-response screen") is two sentences with no table, fields or definition of "respond"; the operator's only words on it are one parenthetical (2026-09-28), and the repo's own go-live file says it is "not designed anywhere". | Q1, Q2 | measured (text) |
| 5 | A scored-forward instrument already exists (replay through the live tracker, then a 60-minute first-touch race over `public.trades` and `minute_bars`), but its five kinds are the session VA edge, prior-day VA edges and prior-day high and low, not the POC or a node; at the session VA the accepted break continued less often (0.494 to 0.583) than the rejected one (0.614 to 0.625) against a base of about 0.51, and doctrine 10.2 and ledger 7.1 each say price response at a reference or a node was never measured. | Q8, Q9 | measured (quoted) |

Also bearing on a tape choice (Q7): `minute_bars` is complete by row count (99.6 to 100.1% over the last week) but carries no per-price volume; `public.trades` has per-print prices but recurring live-row regular-hours holes (2026-08 figures), a second writer of synthetic `backfill_vp` rows, and one front-month contract at a time, so a roll (ES and NQ on 2026-09-18, GC on 2026-08-03) is a break in every series.

## OPEN

1. **Needs `opus-diagnoser`: why stored profiles hold less volume than their session's bars** (Q7 caveat 1). Competing explanations visible, none tested: a process restart truncating the in-memory histogram (ledger 3.23's mechanism; the seeder at `backfill/seeder.py:322` now exists); feed queue overflow drops (`system_metrics` `queue_overflow_drops`, the screen `scripts/replay_value_area_acceptance.py:119-128` uses); lost ticks with the bars healed from history afterwards (`minute_bars.source` is `history` on 98% of last week's rows, so bar volume may be the plant's tally and not the live tape); a window or session-boundary mismatch in my own query (21:00Z edge assumed). I did not run controls to choose between them.
2. **Needs `opus-diagnoser` only if it matters: why `booksmart_data.level_reactions` has zero `VALUE_*` rows** while `AI_VALUE_REJECT_ENABLED=true` on all three products (Q8). Competing explanations visible: no VAH or VAL tracked as a value edge or never touched; the writer persists only the labels its docstring lists (`signals/level_reactions.py:1-14` names S1 to S4 and S6, yet 12,727 `S5_WATCH` rows exist, so the docstring is already out of line with the table); value terminals not reached. Not tested.
3. The `level_reactions` counts by profile tag (Q8) are scenario counts only. No rate of reaction per profile level was computed, and a tagged level is a BOOK level that also carries a profile name.
4. `docs/trader-manual/findings/prereg-fade-long-2h.md` fixes a pre-registered test; whether it was run was not read. The `research.*` tables were listed by catalog only; whether they hold current rows was not read.
5. The trades-table hole figures are the 2026-08 measurements quoted from `tasks/tape-hole-diagnosis-2026-08-20.md`, not re-measured: `tape_coverage.py` reads `minute_bars` only, and a scan of `public.trades` was out of bounds.
6. Noticed, outside the question: `public.daily_bars` is empty (0 rows), so no daily series exists in the database. This report file is untracked and uncommitted.
