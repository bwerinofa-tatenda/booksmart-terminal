# Volume profile gap analysis (2026-09-22)

Deliverable 4 of `tasks/vp-specialist-upgrade-2026-09-21.md`, final. It sets the doctrine,
`docs/vp-doctrine-2026-09.md`, against what BookSmart computes and decides today, names the
weaknesses of the current approach that this work could resolve, and ranks what gets upgraded.
It changes no code, prompt, or config, and it designs nothing. The design is the next deliverable.

Draft 1 was written on 2026-09-21. The four offline screens hadn't run yet, and the acceptance
rule hadn't been read in the code. This version carries both. Section 8 keeps draft 1's order beside the final
one, so what moved is visible. The final pass of 2026-09-23 carries the pivot census as read by
hand, 666 typed posts (plan section 23.1), in place of the first count of 734.

## How to read this

- A claim about BookSmart carries one of three labels. *Measured* means a command or a query
  produced it, and the command is named. *Mechanism* means it was read in the source.
  *Observed* means it was seen once and not counted.
- A claim about the method is *convention*. It is what one practitioner does on ES. Nothing in
  the doctrine is an edge on our tape until our tape says so, and the doctrine's section 10 is the
  only place it has spoken so far.
- The code facts come from `tasks/vp-code-map-2026-09-21.md` and from the plan's premises, which
  are cited by number. Every source anchor cited here was re-read on 2026-09-22.
- The signal evidence comes from `docs/signal-review/2026-09-20/diagnosis.md` (the month, 125
  signals) and `past-week-diagnosis.md` (30 signals). Both stay live inputs by the operator's
  ruling of 2026-09-21.
- Doctrine rules are cited by register id (A3, F8, and so on) and doctrine sections by number.
- Sizes are S, M, and L. They are my judgement of relative effort, not estimates.

## 1. Summary

1. **The volume profile dimension has never reported a state, and only its rule is missing.** It
   was degraded on 892 of 892 panels in the month and 307 of 307 in the week (*measured*, the two
   diagnoses). Its inputs reach the classifier on 96.0% of cycles, and the other 4.0% is the
   warm-up after the CME session opens (*measured*, plan premises 26 and 26a). The classifier has
   no return that isn't a DEFER (*mechanism*, `ai/mech_dimensions.py:953-983`), so the whole of
   the missing work is the rule F8b inside one function.
2. **A state would reach further than draft 1 said.** It adds no vote to fusion (decision A4), but
   the directive reads the profile finding in places that sit dormant while it defers. A
   CONTINUATION lifts the WAIT of the overextension rule R8, the profile level sets a reversal's
   invalidation, and the finding enters KEY EVIDENCE and KEY LEVELS (*mechanism*, plan premises
   18a to 18d). So building F8b makes the system more active, and it's gated as a change of that
   class.
3. **The specialist prompt reaches nothing in production.** `AI_SPECIALIST_ENABLED=false` on all
   three containers (*measured*, `docker inspect`, filtered), and the prompt is loaded only on the
   path that flag gates. So rewriting the prompt first would change no brief and no signal.
4. **BookSmart computes the part of the method the corpus leans on least.** Where a post types its
   pivot, the static profile levels (the point of control, the value area edges, and the high
   volume nodes) supply 9.9% of 666 pivots. Most of the rest comes from spike bases, prior
   extremes, distribution edges, the afternoon correction, and the initial balance with the period
   extremes. BookSmart has the static levels, the volume nodes, and the prior day's extremes, and
   no name for the others (*measured*, the pivot census, plan premises 62b and 63a, and the absence
   greps in the code map).
5. **Of the doctrine's six demands, three are missing or mostly missing and three are half
   present.** Section 3.
6. **Layer 0 sent three of its four candidates back** (*measured*, plan section 15). The daily
   timeframe state (R1) carries no directional information out of sample. A prior-day reference
   adds nothing consistent to absorption (R7 option 2). No session window earns its own opening
   range, so GC keeps the shared New York session and the session model (R2) isn't built. Only the
   acceptance rule (R6) passed, and its diagnosis changed on the way.
7. **The acceptance rule is the one candidate whose problem is measured.** The shared floor of 150
   contracts sits inside the dense part of the distribution it gates, and it's 63% of a typical
   gold acceptance against 32% of an ES one. The close count, also one number for three products,
   rejects more breaks than the floor does: 153 of 438 against 86. The volume it counts includes
   contracts printed back inside the value area, which the doctrine doesn't count as acceptance.
   And the 1,800 s deadline decided 2 of 1,510 episodes (*measured* and *mechanism*, plan sections
   15.4, 16, and 17).
8. **The loss runs are answered in part, and only by a test that reads no reference.**
   Eight of the week's 17 losses are two runs where the flow dimensions agreed and price went the
   other way for the whole run. In a replay, the 30-minute price response contradicted the call on
   5 of the 8 signals, though never on the first signal of a run, and value migration did on 1 of
   8 (*measured*, in sample, plan section 13). The daily state was against all 8 from the first
   signal, but its screen failed out of sample, so that stays a description of eight signals. The
   price response becomes R7 option 1, a test on repeat calls, and it hasn't been screened out of
   sample. The doctrine's own version, effort against result at a reference, hasn't been measured
   at all.
9. **Most of what is missing can be computed, and screened, from data already stored.** ES and NQ
   have about 185 days of one-minute bars, complete since 2026-07, and GC has bars since 2026-03-04
   across three contracts (*measured*, section 6). So a new input can be scored against the
   forward tape on history before it reaches a live signal, with no shadow period.
10. **The answer to open item 1 of the plan, revised.** The mechanical classifier first (b), because
    R6 is the one measured candidate and its input is live. New computed structure next (c), the
    brief once there is typed structure to narrate (d), and the prompt last (a). Draft 1 put (c)
    first on the strength of R1 and R2, and layer 0 removed both. Section 8 ranks the thirteen
    surviving candidates inside that order.

One caution runs under all of it. The month's diagnosis found that no input beats a coin and that
nothing downstream discriminates. This work adds inputs. It doesn't remove the need to screen
every input for edge before it votes, which is the month's first work item and sits outside this
plan. A candidate below that fails its screen is dropped, however often the corpus uses it, and
three already have been.

## 2. What exists today

The code map holds the detail. This is the part the rest of the document rests on.

| Layer | What it does with the profile | Label |
| --- | --- | --- |
| Tracker | One profile for each CME daily session: point of control, 70% value area, a developing value area over 120 minutes, high and low volume nodes, per-bin volume with buy and sell, session extremes, the prior day, and up to three untouched prior points of control | mechanism |
| Acceptance | Counts one-minute closes beyond an edge of the current session's own value area, which moves as the session trades, and the volume of those minutes. It never judges the prior day's value area, which the tracker holds and doesn't pass to it. The volume is every contract printed in a minute that closed beyond the edge, including the contracts printed back inside it. Two closes and 150 contracts, the same numbers on GC, ES, and NQ, and both are stated priors and not fits | mechanism, `indicators/volume_profile/acceptance.py:89`, `:153`, `:162-164`; `config.py:20-34`; `tracker.py:91-92`, `:261-278`, `:319-329` |
| Episode detector | Stores each acceptance run as a `BREAK_ACCEPT` episode in `public.pattern_episodes`. Each row carries the priors in force and what the run reached. A 1,800 s deadline ends a run that neither gate decides. 1,510 rows, of which 979 carry an observed payload, none dated before 2026-09-02 | measured, plan premise 31 |
| Level reaction monitor | Tracks up to eight key levels a side through approach, test, reversal watch, and break, from the book, trades, absorption, sweeps, and SVI. Its state reaches the liquidity classifier. Rows persist in `booksmart_data.level_reactions` | mechanism, `indicators/liquidity/level_reaction.py` |
| Key levels | The profile's levels are folded into the key-level list with a `sources` tag for each origin. High and low levels exist for the session group, day, week, and month | mechanism |
| Mech dimension | Always DEFER. The inputs are live, and the reason given is `developing_va_unimplemented` on 96.0% of cycles | measured, plan premise 26 |
| Fusion | The profile doesn't vote | mechanism |
| Mech directive | Reads `vah`, `val`, and `poc` for the chop rule, the overextension rule, and the key-level digest. Also reads the profile finding's state and level at sites that are dormant while it defers: the R8 escape, reversal invalidation, KEY EVIDENCE, and KEY LEVELS | mechanism, `ai/mech_directive.py:640-649`, `:777`, `:1081-1113` |
| Construction | Uses profile levels as magnets, void geometry, and one recipe (the value area excursion fade). Every candidate's stop is read, so the developing levels move live stops | mechanism |
| Brief | The narrative layer is on in all three containers (*measured*). It narrates the directive and sees `vah`, `val`, and `poc` from the profile, plus `trend_1h`, `trend_30m`, and a session label | mechanism, `ai/narrative.py:1-60` |
| Telegram | Shows low volume nodes and untouched prior points of control | mechanism |
| WebSocket and chart | Ships the settled profile and the prior day. Drops the developing fields, low volume nodes, untouched prior points of control, and the excursion fields | mechanism, `websocket/serializers.py:748` |
| Persistence | One row for each contract and day, with the whole histogram. No developing fields and no period data, and the regular and overnight sessions aren't stored apart | measured, section 6 |
| Specialist prompt | About ten lines of doctrine. Reaches no model while the flag is off. States that the developing window is disabled, which stopped being true on 2026-08-21 | mechanism |

## 3. The doctrine's six demands against the code

| # | Demand (doctrine, section 11) | What BookSmart has | What is missing | Verdict |
| --- | --- | --- | --- | --- |
| 1 | Structure is remembered across sessions, with a flag for tested, filled, or negated | The prior day. Up to three untouched prior points of control over ten sessions. Day, week, and month extremes. The level reaction monitor resets daily | Everything else a session leaves behind: single prints, poor extremes, spike bases, gaps, distribution edges, balance edges, the initial balance, untested overnight extremes, and open imbalance phases with their targets (A1). No lifecycle beyond "untouched" on one level type | **Mostly missing** |
| 2 | Levels come with their origin | Key-level `sources` tags: `poc`, `vah`, `val`, `hvn`, the prior day's levels, `naked_poc`, and the high and low families | Tags exist only for the types we compute. The directive digest and the brief flatten them back to prices | **Half present** |
| 3 | Direction is conditional on a line: a pivot, two branches, what each side needs next, and where each scenario is wrong | Nothing. Fusion produces one side, and the signal copies it unmodified on 125 of 125 rows (*measured*, the month) | The pivot, the ladder, and the two-sided statement | **Missing** |
| 4 | Order flow is read at a reference | The level reaction monitor reads the book, absorption, sweeps, and SVI at tracked key levels. Absorption events carry a price and an outcome | The tracked levels are book confluence levels, not the doctrine's structural references. Delta, SVI, and liquidity are classified away from any level, and those are the votes that set the side. On prior-day references, proximity added nothing consistent to absorption (*measured*, plan section 15.2). The price response at a reference is untested. An absorption price is stored but never carried to a later session as a reference, though 32 of 666 typed pivots are such a level (*measured*, plan premise 63); that belongs to the book-liquidity specialist as flag BOOK-2, not to this work | **Half present** |
| 5 | Context sets the expectation: timeframe state and day type decide fade or follow, how far a target is set, and whether a position is held | `trend_1h` and `trend_30m` reach the brief. A regime label exists in the directive | No daily, weekly, or monthly state. On our tape it would be context and not a vote (doctrine, section 10.1). No balance range. No day type. Targets aren't scaled by context | **Mostly missing** |
| 6 | No read is a valid output, and a conflict is reported as one | The directive can wait (`MECH_WAIT`), and fusion reports whether the flows agree | The brief always narrates a directive. A conflict between timeframes can't be reported because timeframes have no state | **Half present** |

## 4. The register's families against the code

| Family | What it holds | Posts for its most used rule | Computable today | Needs first |
| --- | --- | --- | --- | --- |
| A: auction reading | Acceptance, rejection, value migration, effort against result | A3 1,003 | Partly. Value area acceptance exists for one level type, the current session's value area, with a count that includes volume the doctrine excludes. Value migration is computable from fields already in the context | The rule (F8b), a price test on the volume it counts, and references to run it at |
| B: timeframe state | One-time framing and balance on daily, weekly, and monthly bars | B2 796 | Yes, from stored bars. Screened: no directional information out of sample, so it is context | A rule for joining contracts across a roll |
| C: balance rules | Fade the edges, failed breakouts, range projections | C3 597 | No | Family B, which supplies the balance |
| D: profile structure | Nodes, distributions, single prints, poor and excess extremes, spike base, composites | D6 710 | The nodes, the prior day, and untouched prior points of control only | A profile boundary per product, a 30-minute period profile, a reference store, composites |
| E: gaps and the open | True gaps, overnight range and inventory, the open's location, initial balance | E6 748 | No | A session anchor. For the open the measured default is the shared New York session (doctrine, section 10.3) |
| F: timing and trade location | No chasing, the afternoon correction, liquidation breaks, VWAP, event days, lettered periods | F7 1,010 | Partly. F7's "do not chase" overlaps the overextension rule. F10 reads a calendar whose stored times are four hours late (D575, deferred) | A session anchor, VWAP, and the D575 fix before F10 is built |
| G: the daily frame | Pivot, ladder, zones, confluence, model extremes, cross-market confirmation | G1 1,167 | Confluence only, through key-level clustering | A reference store. G4 is a model of our own. G8 is deferred by D577 |
| H: inference about participants | What each side failed to prevent, weak and strong hands, doing nothing | H2 658 | No | The reference store's event log (filled, lost, held) |

## 5. Weaknesses of the current approach that this work could resolve

Each row names the evidence, then the candidates from section 7 that answer it. The last column is
what this work does **not** fix, so that no row is read as a promise.

| # | Layer | Weakness | Evidence | Answered by | Limit |
| --- | --- | --- | --- | --- | --- |
| W1 | Mech dimension | The profile dimension never reports a state, so the panel runs on three of six dimensions | 892 of 892 and 307 of 307 degraded (*measured*). The inputs are live on 96.0% of cycles, so it is a missing rule and not a missing feed (*measured*, plan premise 26) | R6 | The profile is a map and not a vote by design (A4). A state still changes the directive, which is W16 |
| W2 | Fusion and directive | A continuation call is never tested against price. Flow one way with price the other way is read as continuation and sent again until the flow changes | 8 of 17 losses in the week are two such runs (*measured*) | R7 option 1, in part | Replayed in sample on the eight signals (plan section 13). The 30-minute price response flags 5 of 8 and never the first of a run, and it is unscreened out of sample. It reads no reference, so it's a run breaker and not the doctrine's effort against result. Value migration flags 1 of 8. The daily state was against all 8, but its screen failed (plan section 15.1), so it doesn't answer this row. Absorption near a prior-day reference failed its screen too (section 15.2) |
| W3 | Fusion and directive | The decision has no higher-timeframe context. The one variable with a measured spread is not an input | T1-first 29%, 39%, and 53% by tercile of the prior hour's move, in sample. NQ fired against the move on 64% of signals. The spread did not replicate in the week (*measured*) | Not answered by this work | R1 was the doctrine's version of the idea on daily bars, and its screen found no directional information out of sample. The row goes back to the signal review |
| W4 | Signals, the side | The output is a side. The method's output is a line with two branches | 125 of 125 signals copy the panel's side (*measured*) | R8 | A change of form. It is not evidence of edge |
| W5 | Construction | Plans are too small to trade. The stop is the tightest any candidate offers, and targets aren't set from structure | Median life 8 minutes. Median stop 0.49 of one hour's noise. ES and NQ stops at a tenth of it (*measured*) | R3, R8 | Stop width neither creates nor destroys edge: T1-first is a coin at one, two, and three sigma (*measured*). This makes a plan tradeable. It doesn't make it right |
| W6 | Construction | Geometry is printed after the market has passed it | 20 of 125 born decided (*measured*) | None directly | A construction validity defect, the month's item 4. F7 and G3 argue the same way, and R8 wouldn't print a rung that price has passed, but the fix belongs to that item |
| W7 | Indicator | One profile for the whole CME day mixes the regular and the overnight session. Every consumer of `poc`, `vah`, and `val` reads the mixed one | *Mechanism*, the reset at `main.py:4620`. The corpus profiles the regular session alone | R4, for the boundary | Not R2, which isn't built: screen C made the shared New York session the measured answer for opening-range rules only. Where each product's daily profile should start and end is *not measured and it matters*, most of all for GC |
| W8 | Indicator | The acceptance gates are one pair of numbers for three products whose volume differs by about ten times | 150 contracts and two closes on GC, ES, and NQ alike. The floor is 63% of a typical gold acceptance and 32% of an ES one, and sits inside the dense part of the distribution. The close count rejects 153 of 438 runs against the floor's 86 (*measured*, plan sections 15.4 and 16.2) | R6 | The corpus states no threshold for either number (plan section 17.2), so both come from our tape. They are fitted together or not at all, because the doctrine states them as one quantity |
| W9 | Key levels | Memory across sessions is one day deep, plus three points of control | *Mechanism*, the code map | R3, R5 | Stored profiles go back 26 to 43 days for each contract (*measured*), which caps a composite today |
| W10 | Brief | The brief sees three numbers from the profile and no structure, so it can't say what made a level or what either side needs | *Mechanism*, `ai/narrative.py` | R8, with R1 as context | Brief wording is text the operator reads, so its design comes back to the operator |
| W11 | Specialist prompt | It's dead in production, it's thin, and one of its claims is stale | *Measured* and *mechanism*, section 2 | R13 | No effect while the flag is off |
| W12 | WebSocket and chart | The chart can't draw the developing value area, low volume nodes, or untouched prior points of control, because the serializer drops them | *Mechanism* | R14 | What the chart shows is a design call for the operator |
| W13 | Persistence | Nothing the doctrine needs across sessions is stored except the daily histogram | *Measured*, section 6 | R3, R5 | Rows key on the contract, so every roll starts from nothing |
| W14 | Indicator | The acceptance volume counts contracts printed back inside the value area during a minute that closed beyond the edge. The error runs one way and grows with the minute's range | *Mechanism*, `acceptance.py:89` sums every trade with no price test and `:153` adds the whole minute (plan premises 30 and 30a). The doctrine's quantity is time and volume at the new prices (plan section 17.1) | R6 | The distribution in W8 is at or above the doctrine's quantity, so no number is fitted until the count is fixed |
| W15 | Episode detector | The deadline is carried as a parameter to fit and almost never decides anything. Its docstring justifies thirty minutes against three to five closes, while two ship | 2 of 1,510 episodes EXPIRED (*measured*, plan premise 29). `episodes/detectors/break_accept.py:59` (*mechanism*) | R6 | The corpus judges acceptance within about 5 to 10 minutes (*convention*, two sentences). Shortening the deadline is a separate decision with its own evidence, not a consequence of dropping it from the fit |
| W16 | Mech directive | Code that reads the profile state has been dormant for as long as the state has deferred, and it comes alive with F8b. One site lifts a WAIT | `mech_directive.py:647` lets a profile CONTINUATION suppress R8, and the comment at `:651` calls that escape dead (D332). The level feeds reversal invalidation at `:777`, and the finding enters KEY EVIDENCE and KEY LEVELS at `:1081-1113` (*mechanism*, plan premises 18a to 18f) | R6, gated | How often a CONTINUATION would coincide with an R8 excursion is *not measured*; the ceiling is R8's 15 WAITs in 1,045 cycles since 2026-09-01 (*measured*, plan premise 58). D332's trend escape already suspends R8 when the trend carries the excursion, so the two escapes overlap |

Weaknesses the signal review found that this work does **not** reach: no input is screened for
edge before it votes (the month's item 1), SVI going `stale_clock` on a thinning contract, the
missing roll mechanism, and the calendar offset (D575). The first of these gates every candidate
here. The others are separate work.

## 6. Data limits

All *measured* on 2026-09-21 by one grouped query over each table.

| Table | GC | ES | NQ | What it limits |
| --- | --- | --- | --- | --- |
| `public.minute_bars` | GCM6 78 days, GCQ6 130, GCZ6 44, the first on 2026-03-04 | ESU6 185 days, the first on 2026-02-12, ESZ6 4 | NQU6 183 days, the first on 2026-02-13, NQZ6 4 | Enough for an offline screen of anything built from bars. Rows key on the contract, and the bars pool history and live rows |
| `public.volume_profile_snapshots` | GCQ6 26 days, GCZ6 32 | ESU6 43, ESZ6 0 | NQU6 42, NQZ6 0 | A 5-day and a 20-day composite are possible. A 90-day one isn't. ES and NQ restart from zero after the move to December on 2026-09-21 |
| `public.absorption_events` | 1,046 since 2026-06-08 | 538 since 2026-07-20 | 359 since 2026-07-20 | Enough to test absorption at a reference on history. Each row has a price, a side, and an outcome |
| `booksmart_data.level_reactions` | 6,329 | 2,362 | 1,629, last row 2026-09-15 | The same. The NQ rows stop three days before the others, which wasn't looked into here |

Two limits the screens turned up on 2026-09-22 (*measured*, plan premises 25 and 31):

- ES and NQ minute bars are incomplete before 2026-07. ES has 878 of 887 thirty-minute blocks
  under 150 contracts in April and 0 of 947 in July, and NQ follows the same curve. A statistic
  taken over the whole window mixes a backfill era with a live one, so every screen that used bars
  was re-checked on July and August alone or says why it wasn't.
- `public.pattern_episodes` carries an observed payload only since 2026-09-02. The acceptance
  distribution is therefore 979 episodes over 16 trading days, not the 1,510 the row count
  suggests.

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
| R1 | Timeframe state: one-time framing or an N-bar balance on daily, weekly, and monthly bars, with the price that ends it. **Context for the brief and for R8, not an input to the directive** (screen A) | B1 to B7 | Demand 5, as context. Not W3 | A roll join rule | Yes | S |
| R2 | ~~A session model for each product~~ **Not built** (screen C). Its profile-boundary half moves to R4 | E6, E7, F5 | None | Not applicable | Not applicable | Not applicable |
| R3 | A reference store: each level with its origin type, the session that made it, and a lifecycle of untested, tested, filled, or negated | Demands 1 and 2, D3, D10, E3, F11, H2 | W5, W9, W13 | Nothing to start: it opens with the types we already compute | Yes | M |
| R4 | A 30-minute period profile: single prints, poor and excess extremes, separate distributions, profile shape, the spike base, the initial balance, and from those the day type. It also decides where each product's daily profile starts and ends | D5 to D12, and the session-dependent rows in the doctrine's section 9 | Demand 1, demand 5, W7 | R3, and a profile boundary for GC | Yes from bars, with the volume half approximate | L |
| R5 | Multi-day composites: 5-day and 20-day points of control, the weekly profile, and a profile over the current balance | D2, D13, D14, C8, C9 | W9 | R3, a roll join rule | 26 to 43 days, so not the 90-day one | M |
| R6 | The acceptance test as a rule. A price test so the count holds only volume beyond the edge; both gates fitted together per product on replayed episodes, with the deadline left out of the fit and its docstring corrected; then F8b: closes and volume beyond a reference, reclaim as negation, and value that follows price or is left behind, gated because a state reaches the directive | A3, A4, A10, G7, and G8's role (section 9) | W1, W8, W14, W15, W16 | Runs on prior-day references at once, and on R3's as they arrive | Yes | M |
| R7 | Effort against result. **Option 1**: a test on repeat calls. Before a second signal on the same side, the 30-minute price response must not be against that side. It reads no reference, so it's a run breaker rather than the doctrine's concept, and it makes the system less active. ~~**Option 2**: order flow read at a reference, first as absorption counted by its proximity to one~~, **not built** (screen B) | A9, F3, H4, H7 | W2 in part | Option 1 needs its out-of-sample screen and nothing else. A version at a reference would need R3, and a new screen, because the tested version failed | Yes | S |
| R8 | The pivot and the ladder: one line chosen from ranked references, two or three rungs each way, zones with a width, and a two-sided statement. One half feeds signal geometry and the other feeds the brief | G1, G2, G3, G5, G10, G11, H3, C4, F12 | W4, W5, and W10; demands 3 and 6 | R3, R4 for the full set of types, R1 for context | Yes | L |
| R9 | Gap, open, and overnight inventory rules | E1 to E5 | Demand 5 | A session anchor, the shared New York session by default | Yes | M |
| R10 | Session VWAP and the afternoon correction level | F1, F9 | The afternoon correction is 8.7% of typed pivots | A session anchor, as for R9 | Yes | S |
| R11 | An expected-range model of our own for weekly and monthly extremes | G4 | None measured | A calibration study | Yes | L |
| R12 | The sibling index compared at matching references | G9 | None measured | R3 on both products. `ai/cross_context.py` already builds a sibling block for the brief | ES and NQ only | S |
| R13 | The specialist prompt rewritten from the doctrine, correcting its stale line on the developing window | All | W11 | The doctrine read by the operator | Not applicable | S |
| R14 | The dropped profile fields sent to the chart | None | W12 | The operator's design call | Not applicable | S |

## 8. The ranking

The criteria, in the order they were applied:

1. It answers a weakness measured on our tape.
2. The corpus leans on it. Post counts and the pivot census are the measure.
3. It can be computed and screened offline from data stored today.
4. Something ranked above it doesn't need it first.
5. It can land without touching a live signal until its screen has passed.

| Rank | Candidate | Draft 1 | Why it ranks here |
| --- | --- | --- | --- |
| 1 | R6: the acceptance rule | 3 | The one candidate whose problem is measured (W1, W8, W14, W15), and its input is already live. Inside it the order is fixed by what each step reads: the price test first, because both numbers are fitted to the quantity it corrects; then the joint fit of the two gates for each product on replayed episodes; then F8b, gated for W16 |
| 2 | R7 option 1: the repeat-call price test | 4 | The only candidate with a measured answer to the loss runs (W2), in sample on eight signals. It needs no new data and no reference, and it only ever withholds a signal. It owes the out-of-sample screen before it gates anything. It overlaps the week's work order (its item 2) and reads nothing from the profile, so whether it belongs to this work or to the signal review is the operator's call |
| 3 | R3: the reference store | 5 | Demands 1 and 2. It makes R6 worth more with each type it gains, and R8 can't exist without it |
| 4 | R4: the period profile | 6 | The source of spike bases, distribution edges, the initial balance and period extremes, single prints, and excess: 242 of 666 typed pivots (36.3%), and 59 of 174 in 2026 (33.9%), so its share holds while the spike base's own share falls from 2024 to 2026 (*measured*, plan premise 74). It inherits the question screen C couldn't answer, where each product's daily profile starts and ends. The largest build, and it needs R3 |
| 5 | R1: timeframe state, as context | 1 | Its screen failed, so it isn't an input to the directive. It stays because the doctrine reads every later rule against it, R8's two-sided statement names it, and it's the smallest build here |
| 6 | R8: the pivot and the ladder | 7 | The corpus's most used concept (1,167 posts) and the answer to the output's form (W4, W5, W10). It ranks here by dependency and not by value: a ladder built from three numbers would be the present system with a new label |
| 7 | R10: VWAP and the afternoon correction | 9 | Small, and it supplies a pivot type we lack. With R2 dropped it anchors on the shared New York session, which for GC is a default and not a measurement |
| 8 | R9: gap and open rules | 8 | Well used rows at moderate cost on the same anchor. Whether they carry over to gold is not measured |
| 9 | R5: composites | 10 | Used in 373 posts, but the stored depth caps it at 20 days today and every roll resets it. It gains value as snapshots accumulate, so waiting costs nothing |
| 10 | R14: chart fields | 11 | A small change that waits on the operator's design call |
| 11 | R12: the sibling index | 12 | Cheap once R3 exists on both products. No measured weakness asks for it, and it does nothing for GC |
| 12 | R13: the prompt | 13 | It reaches no model in production. Rewrite it last, from the doctrine the operator has read, and correct its stale claim in the same change |
| 13 | R11: the range model | 14 | A build with no published method behind it and no measured weakness in front of it. Defer it, and reopen it if R8's final rungs prove to have no bound |
| Not built | R2, and R7 option 2 | 2, and half of 4 | Each failed its screen (section 8.1) |

**Read as the plan's open item 1:** (b) the mechanical path is ranks 1 and 2. (c) new
computed structure is ranks 3, 4, 5, 7, 8, and 9. (d) the brief is half of rank 6, with rank 5 as
its context. (a) the prompt is rank 12.

### 8.1 How layer 0 moved it

Draft 1 named two checks to run before the design, and both ran on 2026-09-21 (*measured*, in
sample, plan section 13):

- **The loss runs.** Value migration over a 60-minute window contradicts the call on 1 of the 8
  signals. The 30-minute price response contradicts it on 5 of 8, and never on the first signal of
  a run. Bar delta flags nothing that the price response doesn't.
- **The daily state.** Signals against the state reach T1 first on 8 of 33 (24.2%), the rest on 43
  of 92 (46.7%). It was against both loss runs, and a third run of eight NQ longs on 09-10, from
  the first signal. The 33 signals are 11 product-days.

Draft 1 read the second check as promoting R1 to a directive input, subject to an out-of-sample
screen. Four offline screens then ran on 2026-09-22 (*measured*, plan section 15, out of sample
except where a row says otherwise):

| Screen | Candidate | Result |
| --- | --- | --- |
| A | R1, the daily state | **Failed.** Over four variants the holdout products disagree in sign and none is more than 2.5 points from a null of 0.500, on 9,412, 5,872, and 6,493 trades per side. The September spread appears on ES and NQ only, and September is the in-sample period. GC, where the in-sample split was strongest, is flat |
| B | R7 option 2, absorption at a reference | **Failed.** GC, which carries more than half the 1,692 decided trades, shows no near-against-away difference at the wider band; NQ moves the wrong way; ES alone moves as predicted, over two bands holding 26 events and 47 |
| C | R2, the session model | **Failed to justify a change.** Against a midday control of comparable activity the NYSE open leads by 5.2, 5.8, and 7.7 points and no product reaches two standard errors. GC's pit open sits *below* its own midday control |
| D | R6, the acceptance floor | **Passed, with its diagnosis corrected.** Over 979 stored episodes the floor binds rather than being inert, and one number is a different rule on each product |

Reading the rule in the code then added four findings, and the corpus settled what they mean
(plan sections 16 and 17). The close count is the more binding gate. The counted volume includes
inside volume. The deadline is inert. And the corpus treats acceptance as time and volume
together while stating no threshold for either, so the two numbers are fitted together, from our
tape, after the count is corrected.

**Two corrections of mine belong in this record, and the second corrects the first.** The first
pass at screen D compared the floor against total volume in 30-minute blocks and read it as inert.
That comparison was wrong, and the corrected screen reversed the conclusion, which is why the wrong
version is named here instead of being dropped.

The reason draft 1 gave for the error was also wrong. It said `acceptance_min_volume` "counts
contracts traded beyond the level inside a bounded window". Reading `acceptance.py` refuted that:
`:89` sums every contract printed in the minute with no price test, and `:153` adds that whole
minute's total once the minute closes beyond the edge, so contracts printed back inside the value
area are counted too. That finding is W14. Full record: sections 16.4 and 17.1 of
`tasks/vp-specialist-upgrade-2026-09-21.md`.

## 9. Cross-market confirmation: G9, and where the VIX role goes

- **G9 (217 posts)** compares related indices at matching references. ES and NQ can do this for
  each other, and `ai/cross_context.py` already builds a sibling block for their briefs from
  stored bars (*mechanism*; whether the narrative brief path renders it wasn't checked). GC has no
  counterpart on this platform, because no related market is subscribed (*measured*, section 6).
  A counterpart for gold would be a new feed, and nothing measured asks for one. So G9 is an ES
  and NQ feature, and the doctrine's product-agnostic core doesn't depend on it.
- **G8 (965 posts)** is the volatility index, deferred by D577. Its role in the corpus is
  confirmation of a level break, and non-cooperation as a fade setup. On our platform that role
  goes to the traded instrument's own acceptance beyond the level, which is R6: time and volume
  beyond a reference confirm the break, and a quick return inside doubts it (A3, G7, A10). The
  other substitute draft 1 named, order flow read at the reference, failed screen B as absorption
  counted by proximity to a prior-day reference. So the role rests on R6, whose rule is convention
  and whose numbers are still to be fitted. That closes D577's gap-analysis trigger on this footing
  without reopening the row. No feed is needed.

## 10. What this analysis can't say

- Whether any rule in the doctrine has an edge on GC, ES, or NQ. Every rule is *convention*, and
  the only screens run so far are in the doctrine's section 10.
- Where each product's daily profile should start and end, and whether the gap and open rules
  carry over to gold. Screen C answered the opening range only.
- What the two acceptance numbers should be for each product. That needs the count corrected and
  a replay of stored episodes under candidate pairs.
- Whether the repeat-call price test holds out of sample. The eight-signal replay is all there is,
  and no version of effort against result that reads a reference has been measured.
- How often a profile CONTINUATION would coincide with an R8 excursion, and so how much more
  active F8b makes the directive (plan premise 18f, *not measured*). The ceiling is measured: R8's
  WAIT fired on 15 of 1,045 stored directive cycles since 2026-09-01, so F8b could have lifted at
  most 15 (plan premises 58 and 58a).
- How often the developing levels win candidate selection in construction, and so how much they
  move live stops today (plan premise 12d, *not measured*).
- Anything about cost in days. The sizes are relative.
