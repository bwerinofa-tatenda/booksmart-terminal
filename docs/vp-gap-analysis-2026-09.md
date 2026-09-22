# Volume profile gap analysis, draft 1 (2026-09-21)

Deliverable 4 of `tasks/vp-specialist-upgrade-2026-09-21.md`. It sets the doctrine,
`docs/vp-doctrine-2026-09.md`, against what BookSmart computes and decides today, names the
weaknesses of the current approach that this work could resolve, and ranks what gets upgraded.
It changes no code, prompt, or config, and it designs nothing. The design is the next deliverable.

## How to read this

- A claim about BookSmart carries one of three labels. *Measured* means a command or a query
  produced it, and the command is named. *Mechanism* means it was read in the source.
  *Observed* means it was seen once and not counted.
- A claim about the method is *convention*. It is what one practitioner does on ES. Nothing in
  the doctrine is an edge on our tape until our tape says so.
- The code facts come from `tasks/vp-code-map-2026-09-21.md`. Its last section lists the claims
  the main thread opened in the source, and only those carry weight here.
- The signal evidence comes from `docs/signal-review/2026-09-20/diagnosis.md` (the month, 125
  signals) and `past-week-diagnosis.md` (30 signals). Both stay live inputs by the operator's
  ruling of 2026-09-21.
- Sizes are S, M, and L. They are my judgement of relative effort, not estimates.

## 1. Summary

1. **The volume profile dimension has never reported a state.** It was degraded on 892 of 892
   panels in the month and 307 of 307 in the week (*measured*, the two diagnoses). The classifier
   has no return that is not a DEFER (*mechanism*, `ai/mech_dimensions.py:944-983`). The input it
   waits for is already on; the rule that reads it is unbuilt.
2. **The specialist prompt reaches nothing in production.** `AI_SPECIALIST_ENABLED=false` on all
   three containers (*measured*, `docker inspect`, filtered), and the prompt is loaded only on the
   path that flag gates. So rewriting the prompt first would change no brief and no signal.
3. **BookSmart computes the part of the method the author leans on least.** When the author types
   his pivot, the point of control, the value area edges, and the volume nodes supply 10.1% of 734
   pivots. Prior extremes, spike bases, distribution edges, balance edges, and the afternoon
   pullback level supply most of the rest. BookSmart has the first group and the prior day's
   extremes. It has no name for any of the others (*measured*, the absence greps in the code map).
4. **Three of the six things the doctrine asks of a system are missing, and three are half
   present.** Section 3.
5. **Two of the doctrine's tests answer a loss source that the signal review measured.** Eight of
   the week's 17 losses are two runs where the flow dimensions agreed and price went the other
   way for the whole run, and nothing tests a continuation call against price. The doctrine's
   acceptance test does exactly that, through value that follows price (A4) and effort against
   result (A9, F3, H4). The replay in section 8 measured it: value that follows price contradicts
   the call on 1 of the 8 signals, and the price response on 5 of 8 but never on the first signal
   of a run. The daily state (R1) was against all 8 from the first signal.
6. **Most of what is missing can be computed, and screened, from data already stored.** ES and NQ
   have about 185 days of one-minute bars, and GC has bars since 2026-03-04 across three contracts
   (*measured*, section 6). So a new input can be scored against the forward tape on history before it reaches
   a live signal. It does not need a shadow period that cannot accumulate.
7. **The answer to open item 1 of the plan.** New computed structure first (c), the mechanical
   classifier with it (b), the brief after there is typed structure to narrate (d), and the
   prompt last (a). Section 8 ranks the fourteen candidates inside that order.

One caution runs under all of it. The month's diagnosis found that no input beats a coin and that
nothing downstream discriminates. This work adds inputs. It does not remove the need to screen
every input for edge before it votes, which is the month's first work item and sits outside this
plan. A candidate below that fails its screen is dropped, however often the corpus uses it.

## 2. What exists today

The code map holds the detail. This is the part the rest of the document rests on.

| Layer | What it does with the profile | Label |
| --- | --- | --- |
| Tracker | One profile for each CME daily session: point of control, 70% value area, a developing value area over 120 minutes, high and low volume nodes, per-bin volume with buy and sell, session extremes, the prior day, and up to three untouched prior points of control | mechanism |
| Acceptance | Counts one-minute closes outside a value area edge, plus the volume printed there. Two closes and 150 contracts, the same numbers on GC, ES, and NQ, and both are stated priors and not fits | mechanism, `indicators/volume_profile/config.py:20-34` |
| Level reaction monitor | Tracks up to eight key levels a side through approach, test, reversal watch, and break, from the book, trades, absorption, sweeps, and SVI. Its state reaches the liquidity classifier. Rows persist in `booksmart_data.level_reactions` | mechanism, `indicators/liquidity/level_reaction.py` |
| Key levels | The profile's levels are folded into the key-level list with a `sources` tag for each origin. High and low levels exist for the session group, day, week, and month | mechanism |
| Mech dimension | Always DEFER | mechanism |
| Fusion | The profile does not vote | mechanism |
| Mech directive | Reads `vah`, `val`, and `poc` for the chop rule, the overextension rule, and the key-level digest | mechanism |
| Construction | Uses profile levels as magnets, void geometry, and one recipe (the value area excursion fade). Every candidate's stop is read, so the developing levels move live stops | mechanism |
| Brief | The narrative layer is on in all three containers (*measured*). It narrates the directive and sees `vah`, `val`, and `poc` from the profile, plus `trend_1h`, `trend_30m`, and a session label | mechanism, `ai/narrative.py:1-60` |
| Telegram | Shows low volume nodes and untouched prior points of control | mechanism |
| WebSocket and chart | Ships the settled profile and the prior day. Drops the developing fields, low volume nodes, untouched prior points of control, and the excursion fields | mechanism, `websocket/serializers.py:748` |
| Persistence | One row for each contract and day, with the whole histogram. No developing fields and no period data, and the regular and overnight sessions are not stored apart | measured, section 6 |
| Specialist prompt | About ten lines of doctrine. Reaches no model while the flag is off. States that the developing window is disabled, which stopped being true on 2026-08-21 | mechanism |

## 3. The doctrine's six demands against the code

| # | Demand (doctrine, section 9) | What BookSmart has | What is missing | Verdict |
| --- | --- | --- | --- | --- |
| 1 | Structure is remembered across sessions, with a flag for tested, filled, or negated | The prior day. Up to three untouched prior points of control over ten sessions. Day, week, and month extremes. The level reaction monitor resets daily | Everything else a session leaves behind: single prints, poor extremes, spike bases, gaps, distribution edges, balance edges, untested overnight extremes. No lifecycle beyond "untouched" on one level type | **Mostly missing** |
| 2 | Levels come with their origin | Key-level `sources` tags: `poc`, `vah`, `val`, `hvn`, the prior day's levels, `naked_poc`, and the high and low families | Tags exist only for the types we compute. The directive digest and the brief flatten them back to prices | **Half present** |
| 3 | Direction is conditional on a line: a pivot, two branches, what each side needs next | Nothing. Fusion produces one side, and the signal copies it unmodified on 125 of 125 rows (*measured*, the month) | The pivot, the ladder, and the two-sided statement | **Missing** |
| 4 | Order flow is read at a reference | The level reaction monitor reads the book, absorption, sweeps, and SVI at tracked key levels. Absorption events carry a price and an outcome | The tracked levels are book confluence levels, not the doctrine's structural references. Delta, SVI, and liquidity are classified away from any level, and those are the votes that set the side | **Half present** |
| 5 | Context sets the expectation: timeframe state and day type decide fade or follow, and how far a target is set | `trend_1h` and `trend_30m` reach the brief. A regime label exists in the directive | No daily, weekly, or monthly state. No balance range. No day type. Targets are not scaled by context | **Mostly missing** |
| 6 | No read is a valid output, and a conflict is reported as one | The directive can wait (`MECH_WAIT`), and fusion reports whether the flows agree | The brief always narrates a directive. A conflict between timeframes cannot be reported because timeframes have no state | **Half present** |

## 4. The register's families against the code

| Family | What it holds | Posts for its most used rule | Computable today | Needs first |
| --- | --- | --- | --- | --- |
| A: auction reading | Acceptance, rejection, value migration, effort against result | A3 1,003 | Partly. Value area acceptance exists for one level type. Value migration is computable from fields already in the context | The rule (F8b), and references to run it at |
| B: timeframe state | One-time framing and balance on daily, weekly, and monthly bars | B2 796 | Yes, from stored bars | A rule for joining contracts across a roll |
| C: balance rules | Fade the edges, failed breakouts, range projections | C3 597 | No | Family B, which supplies the balance |
| D: profile structure | Nodes, distributions, single prints, poor and excess extremes, spike base, composites | D6 710 | The nodes, the prior day, and untouched prior points of control only | A per-product session, a 30-minute period profile, a reference store, composites |
| E: gaps and the open | True gaps, overnight range and inventory, the open's location, initial balance | E6 748 | No | A per-product session |
| F: timing and trade location | No chasing, the afternoon correction, liquidation breaks, VWAP, event days, lettered periods | F7 1,010 | Partly. F7's "do not chase" overlaps the overextension rule. F10 reads a calendar whose stored times are four hours late (D575, deferred) | A per-product session, VWAP, and the D575 fix before F10 is built |
| G: the daily frame | Pivot, ladder, zones, confluence, model extremes, cross-market confirmation | G1 1,167 | Confluence only, through key-level clustering | A reference store. G4 is a model of our own. G8 is deferred by D577 |
| H: inference about participants | What each side failed to prevent, weak and strong hands, doing nothing | H2 658 | No | The reference store's event log (filled, lost, held) |

## 5. Weaknesses of the current approach that this work could resolve

Each row names the evidence, then the candidates from section 7 that answer it. The last column is
what this work does **not** fix, so that no row is read as a promise.

| # | Layer | Weakness | Evidence | Answered by | Limit |
| --- | --- | --- | --- | --- | --- |
| W1 | Mech dimension | The profile dimension never reports a state, so the panel runs on three of six dimensions | 892 of 892 and 307 of 307 degraded (*measured*) | R6 | The profile is a map and not a vote by design (A4), so a state informs the directive and does not add a fourth vote |
| W2 | Fusion and directive | A continuation call is never tested against price. Flow one way with price the other way is read as continuation and sent again until the flow changes | 8 of 17 losses in the week are two such runs (*measured*) | R1, then R7 | Replayed, section 8 (*measured*, in sample). R1's daily state was against both runs from the first signal. R7's price response flags 5 of the 8 signals and never the first of a run. R6's value migration flags 1 of 8, so it does not answer this row |
| W3 | Fusion and directive | The decision has no higher-timeframe context. The one variable with a measured spread is not an input | T1-first 29%, 39%, and 53% by tercile of the prior hour's move, in sample. NQ fired against the move on 64% of signals. The spread did not replicate in the week (*measured*) | R1 | R1 is the doctrine's version of the idea on daily bars, not the same variable. It needs its own screen |
| W4 | Signals, the side | The output is a side. The method's output is a line with two branches | 125 of 125 signals copy the panel's side (*measured*) | R8 | A change of form. It is not evidence of edge |
| W5 | Construction | Plans are too small to trade. The stop is the tightest any candidate offers, and targets are not set from structure | Median life 8 minutes. Median stop 0.49 of one hour's noise. ES and NQ stops at a tenth of it (*measured*) | R3, R8 | Stop width neither creates nor destroys edge: T1-first is a coin at one, two, and three sigma (*measured*). This makes a plan tradeable. It does not make it right |
| W6 | Construction | Geometry is printed after the market has passed it | 20 of 125 born decided (*measured*) | None directly | A construction validity defect, the month's item 4. F7 and G3 argue the same way, and R8 would not print a rung that price has passed, but the fix belongs to that item |
| W7 | Indicator | One profile for the whole CME day mixes the regular and the overnight session. Every consumer of `poc`, `vah`, and `val` reads the mixed one | *Mechanism*, the reset at `main.py:4620`. The corpus profiles the regular session alone | R2 | Whether a regular-session profile behaves better on our tape is *not measured and it matters*, most of all for GC |
| W8 | Indicator | The acceptance thresholds are one pair of numbers for three products whose volume differs by about ten times | 150 contracts on GC, ES, and NQ alike. Daily volume in the week of 09-08: ES 1.26M to 1.51M, NQ 470K to 543K, GC 116K to 178K (*measured*, the week's table) | R6 | The comment at `config.py:20-32` already calls them stated priors that a fit replaces |
| W9 | Key levels | Memory across sessions is one day deep, plus three points of control | *Mechanism*, the code map | R3, R5 | Stored profiles go back 26 to 43 days for each contract (*measured*), which caps a composite today |
| W10 | Brief | The brief sees three numbers from the profile and no structure, so it cannot say what made a level or what either side needs | *Mechanism*, `ai/narrative.py` | R8 | Brief wording is text the operator reads, so its design comes back to the operator |
| W11 | Specialist prompt | It is dead in production, it is thin, and one of its claims is stale | *Measured* and *mechanism*, section 2 | R13 | No effect while the flag is off |
| W12 | WebSocket and chart | The chart cannot draw the developing value area, low volume nodes, or untouched prior points of control, because the serializer drops them | *Mechanism* | R14 | What the chart shows is a design call for the operator |
| W13 | Persistence | Nothing the doctrine needs across sessions is stored except the daily histogram | *Measured*, section 6 | R3, R5 | Rows key on the contract, so every roll starts from nothing |

Weaknesses the signal review found that this work does **not** reach: no input is screened for
edge before it votes (the month's item 1), SVI going `stale_clock` on a thinning contract, the
missing roll mechanism, and the calendar offset (D575). The first of these gates every candidate
here. The others are separate work.

## 6. Data limits

All *measured* on 2026-09-21 by one grouped query over each table.

| Table | GC | ES | NQ | What it limits |
| --- | --- | --- | --- | --- |
| `public.minute_bars` | GCM6 78 days, GCQ6 130, GCZ6 44, the first on 2026-03-04 | ESU6 185 days, the first on 2026-02-12, ESZ6 4 | NQU6 183 days, the first on 2026-02-13, NQZ6 4 | Enough for an offline screen of anything built from bars. Rows key on the contract, and the bars pool history and live rows |
| `public.volume_profile_snapshots` | GCQ6 26 days, GCZ6 32 | ESU6 43, ESZ6 0 | NQU6 42, NQZ6 0 | A 5-day and a 20-day composite are possible. A 90-day one is not. ES and NQ restart from zero after the move to December on 2026-09-21 |
| `public.absorption_events` | 1,046 since 2026-06-08 | 538 since 2026-07-20 | 359 since 2026-07-20 | Enough to test absorption at a reference on history. Each row has a price, a side, and an outcome |
| `booksmart_data.level_reactions` | 6,329 | 2,362 | 1,629, last row 2026-09-15 | The same. The NQ rows stop three days before the others, which was not looked into here |

Carried from earlier diagnoses and not measured again: `public.trades` has permanent holes inside
the regular session, so a period profile is built from bars and not from stored trades. A
one-minute bar gives the exact time-at-price profile, because a 30-minute period's range is the
union of its bars. It gives only an approximate volume-at-price profile, because a bar's volume
has to be spread over its range. The exact daily histogram exists only where a snapshot does.

The instruments with stored bars are GC, ES, and NQ contracts and nothing else (*measured*, the
same query). That settles the cross-market question in section 9.

## 7. The candidates

| # | Candidate | Doctrine rows | Answers | Needs | Data today | Size |
| --- | --- | --- | --- | --- | --- | --- |
| R1 | Timeframe state: one-time framing or an N-bar balance on daily, weekly, and monthly bars, with the price that ends it | B1 to B7 | W3, demand 5 | A roll join rule | Yes | S |
| R2 | A session model for each product: regular and overnight session, initial balance, lettered 30-minute periods, and a regular-session profile | E6, E7, F5, and every rule in the doctrine's section 8 | W7 | A GC session definition, which is a study on stored bars | Yes | M |
| R3 | A reference store: each level with its origin type, the session that made it, and a lifecycle of untested, tested, filled, or negated | Demands 1 and 2, D3, D10, E3, F11, H2 | W5, W9, W13 | Nothing to start: it opens with the types we already compute | Yes | M |
| R4 | A 30-minute period profile: single prints, poor and excess extremes, separate distributions, profile shape, the spike base, and from those the day type | D5 to D12 | Demand 1, demand 5 | R2, R3 | Yes from bars, with the volume half approximate | L |
| R5 | Multi-day composites: 5-day and 20-day points of control, the weekly profile, and a profile over the current balance | D2, D13, D14, C8, C9 | W9 | R3, a roll join rule | 26 to 43 days, so not the 90-day one | M |
| R6 | The acceptance test as a rule, which is F8b: 30-minute closes and volume beyond a reference, reclaim as negation, and value that follows price or is left behind. Thresholds for each product | A3, A4, A10, G7 | W1, W2, W8 | Runs on prior-day references at once, and on R3's as they arrive | Yes | M |
| R7 | Order flow read at a reference: effort against result. Aggression that fails to move price, or is absorbed again and again at a level, is counted for the other side | A9, F3, H4, H7, and G8's role (section 9) | W2, demand 4 | The level reaction monitor exists. It needs R3's references and a test of the continuation call against price | Yes | M |
| R8 | The pivot and the ladder: one line chosen from ranked references, two or three rungs each way, zones with a width, and a two-sided statement. One half feeds signal geometry and the other feeds the brief | G1, G2, G3, G5, H3, C4, G10 | W4, W5, and W10; demands 3 and 6 | R3, and R4 for the full set of types | Yes | L |
| R9 | Gap, open, and overnight inventory rules | E1 to E5 | Demand 5 | R2 | Yes | M |
| R10 | Session VWAP and the afternoon correction level | F1, F9 | The afternoon pullback level is 7.1% of typed pivots | R2 | Yes | S |
| R11 | An expected-range model of our own for weekly and monthly extremes | G4 | None measured | A calibration study | Yes | L |
| R12 | The sibling index compared at matching references | G9 | None measured | R3 on both products. `ai/cross_context.py` already builds a sibling block for the brief | ES and NQ only | S |
| R13 | The specialist prompt rewritten from the doctrine | All | W11 | The doctrine read by the operator | Not applicable | S |
| R14 | The dropped profile fields sent to the chart | None | W12 | The operator's design call | Not applicable | S |

## 8. The ranking

The criteria, in the order they were applied:

1. It answers a weakness measured on our tape.
2. The corpus leans on it. Post counts and the pivot census are the measure.
3. It can be computed and screened offline from data stored today.
4. Something ranked above it does not need it first.
5. It can land without touching a live signal until its screen has passed.

| Rank | Candidate | Why it ranks here |
| --- | --- | --- |
| 1 | R1: timeframe state | ~~The cheapest item, screenable on six months of bars, with no dependency. It answers the one weakness that has a measured spread (W3)~~ **Its screen failed on 2026-09-22.** The state shows no out-of-sample spread on any product at any of four variants. By the rule two blocks below, R1 stays as context for the brief and does not become an input to the directive. Every later rule in the doctrine is still read against it, which is why it stays in the work at all |
| 2 | R2: the session model | ~~Its GC study is the one open measurement that blocks product-agnostic work~~ **The study ran on 2026-09-22 and no window earned its own session.** GC's 08:20 pit open produces an opening range that behaves worse than an ordinary gold half hour, so GC keeps the shared NYSE session and R2 is not built as a session model. What survives is the part the study could not see: twelve register rows (the doctrine's section 8) and three candidates (R4, R9, R10) still need a profile boundary, and that is now an R4 question |
| 3 | R6: the acceptance rule | It ends the dimension's permanent DEFER (W1), its input is already live, and it is where thresholds for each product get set (W8). It carries the corpus's most used concept outside the daily frame. The replay below took W2 out of this rationale. **Its screen passed on 2026-09-22 and corrected its own diagnosis**: the shared floor of 150 is not inert, it sits inside the dense part of the distribution it gates, and it is 63% of a typical gold acceptance against 32% of an ES one. On the criteria at the head of this section it is now the first-ranked candidate |
| 4 | R7: order flow at a reference | The week's diagnosis names this as its most credible lead (its item 2). The monitor, the absorption rows, and the reaction rows already exist, so this is a join and a test more than a build. **Option 2 failed its screen on 2026-09-22**: whether an absorption event sits near a prior-day reference does not change what follows it, consistently across products. Option 1, the price response at a reference, is untouched by that screen and keeps the partial answer the replay gave it |
| 5 | R3: the reference store | Demands 1 and 2. It makes R6 and R7 worth more with each type it gains, and R8 cannot exist without it. It ranks below them only because both run on existing levels first |
| 6 | R4: the period profile | The largest family in the register, and the source of the spike base and the distribution edge, which are 23.6% of typed pivots between them. It is the largest build and it needs R2 and R3 |
| 7 | R8: the pivot and the ladder | The corpus's most used concept (1,167 posts) and the answer to the output's form (W4, W5, W10). It ranks here by dependency and not by value: a ladder built from three numbers would be the present system with a new label |
| 8 | R9: gap and open rules | Seven well used rows that follow from R2 at moderate cost. For GC they wait on the session study |
| 9 | R10: VWAP and the afternoon level | Small, and it supplies a pivot type we lack. It needs R2 for the session anchor |
| 10 | R5: composites | Used in 373 posts, but the stored depth caps it at 20 days today and every roll resets it. It gains value as snapshots accumulate, so waiting costs nothing |
| 11 | R14: chart fields | A small change that waits on the operator's design call |
| 12 | R12: the sibling index | Cheap once R3 exists on both products. No measured weakness asks for it, and it does nothing for GC |
| 13 | R13: the prompt | It reaches no model in production. Rewrite it last, from the doctrine the operator has read, and correct its stale claim in the same change |
| 14 | R11: the range model | A build with no published method behind it and no measured weakness in front of it. Defer it, and reopen it if R8's final rungs prove to have no bound |

**Read as the plan's open item 1:** (c) new computed structure is ranks 1, 2, 5, 6, 8, 9, and 10.
(b) the mechanical classifier is ranks 3 and 4. (d) the brief is half of rank 7. (a) the prompt
is rank 13.

**How a candidate earns its place.** Ranks 1 to 4 can each be screened before they are wired in:
compute the state over the stored bars, score it against the forward tape in the same way the
signal review scored the existing dimensions, and keep only what shows a spread out of sample.
Two checks are specific enough to name now, and both belong at the start of the design:

- Replay the week's two loss runs (NQ longs on 09-14, GC shorts on 09-16) and ask whether value
  migration (R6) or effort against result (R7) contradicts the continuation call before the
  second signal of each run. If neither does, W2 is not answered by this work and the ranking of
  R6 and R7 falls.
- Score R1's daily state against T1-first on the month's 125 signals, beside the prior-hour
  tercile it stands in for. If it shows no spread, R1 stays as context for the brief and does not
  become an input to the directive.

**Both checks ran on 2026-09-21, and the order above stands.** The tables and the method are in
`tasks/vp-specialist-upgrade-2026-09-21.md` section 13. All of it is *measured*, in sample.

- **The loss runs.** Value migration over a 60-minute window contradicts the call on 1 of the 8
  signals. The 30-minute price response contradicts it on 5 of 8, and never on the first signal
  of a run. Bar delta flags nothing that the price response does not. So R7 keeps its rank as a
  partial answer to W2, its first version is the price response at a reference, and R6 keeps
  rank 3 on W1 and W8 alone.
- **The daily state.** Signals against the state reach T1 first on 8 of 33 (24.2%). The rest do
  on 43 of 92 (46.7%). Signals with the state are at the base rate (17 of 41), so the state works as a
  counter-state test and not as a booster. It was against both loss runs, and against a third
  run of eight NQ longs on 09-10, from the first signal. The 33 signals are 11 product-days, of
  which seven lose. The spread is a GC result more than an NQ one, and it fades by the
  1,440-minute horizon. R1 becomes a candidate input to the directive, and it still owes the
  out-of-sample screen.

**The four offline screens ran on 2026-09-22, and three of the four send their candidate back.**
The method, the tables, and the sample sizes are in `tasks/vp-specialist-upgrade-2026-09-21.md`
section 15. All of it is *measured*, out of sample except where a row says otherwise.

| Screen | Candidate | Result |
| --- | --- | --- |
| A | R1, the daily state | **Failed.** Over four variants the holdout products disagree in sign and none is more than 2.5 points from a null of 0.500, on 9,412, 5,872, and 6,493 trades per side. The September spread is in sample, and it is absent on GC, the product the in-sample observation came from |
| B | R7 option 2, absorption at a reference | **Failed.** GC, which carries more than half the 1,988 events, shows no near-against-away difference at the wider band; NQ moves the wrong way; ES alone moves as predicted, over two bands holding 26 events and 47 |
| C | R2, the session model | **Failed to justify a change.** Against a midday control of comparable activity the NYSE open leads by 5.2, 5.8, and 7.7 points and no product reaches two standard errors. GC's pit open sits *below* its own midday control |
| D | R6, the acceptance floor | **Passed, with its diagnosis corrected.** Over 1,510 stored break-accept episodes the floor binds rather than being inert, and one number is a different rule on each product |

**What this changes in the table above.** R6 moves to the head of it on the criteria already
stated, because it is the only candidate whose weakness is now measured rather than assumed. R1
falls out of the directive path and keeps only its brief-context role. R2 is not built. R7 keeps
option 1 and loses option 2. The remaining ten rows are untouched, and the full re-ranking is left
to the synthesis rather than done here, because the four results change dependencies that ranks 5
to 14 were ordered by.

**Two corrections of mine belong in this record, and the second corrects the first.** The first
pass at screen D compared the floor against total volume in 30-minute blocks and read it as inert.
That comparison was wrong, and the corrected screen reversed the conclusion, which is why the wrong
version is named here instead of being dropped.

The reason given for it here was also wrong. This paragraph said `acceptance_min_volume` "counts
contracts traded beyond the level inside a bounded window". Reading `acceptance.py` refuted that:
`:89` sums every contract printed in the minute with no price test, and `:153` adds that whole
minute's total once the minute closes beyond the edge, so contracts printed back inside the value
area are counted too. The quantity is the volume of the accepting minutes, not the volume beyond
the level. Screen D's first pass was still wrong, because a 30-minute block is not the run of
accepting minutes either, but it was wrong by a smaller margin than this paragraph claimed. Full
record and the consequences: sections 16.4 and 17.1 of
`tasks/vp-specialist-upgrade-2026-09-21.md`.

## 9. Cross-market confirmation: G9, and where the VIX role goes

- **G9 (217 posts)** compares related indices at matching references. ES and NQ can do this for
  each other, and `ai/cross_context.py` already builds a sibling block for their briefs from
  stored bars (*mechanism*; whether the narrative brief path renders it was not checked). GC has
  no counterpart on this
  platform, because no related market is subscribed (*measured*, section 6). A counterpart for
  gold would be a new feed, and nothing measured asks for one. So G9 is an ES and NQ feature, and
  the doctrine's product-agnostic core does not depend on it.
- **G8 (965 posts)** is the volatility index, deferred by D577. Its role in the corpus is
  confirmation of a level break, and non-cooperation as a fade setup. On our platform that role
  goes to R7: the traded instrument's own delta, absorption, and book response at the level
  confirm the break or fail to. This closes D577's gap-analysis trigger without reopening the
  row. No feed is needed.

## 10. What this analysis cannot say

- Whether any rule in the doctrine has an edge on GC, ES, or NQ. Every rule is *convention*.
- What the regular session is for GC. It is the first study of R2.
- How often the developing levels win candidate selection in construction, and so how much they
  move live stops today (plan premise 12d, still *not measured*).
- Whether the ranking survives register v2. The harvest stands at 3 of 15 batches, and the
  provisional rows (C10, G10, H6, H7) touch R4 and R8. They can change a statement. They are
  unlikely to change an order that rests on dependency and on measured weaknesses.
- Anything about cost in days. The sizes are relative.
