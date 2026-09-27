# Tower's two desks and the automated desk: design discovery, 2026-09-23

## STATUS

- **STATUS:** COMPLETE, design. Section 2 is written from legs 1 to 5, the peer answers, and the
  corpus register, and checked against those sources. It waits on the operator's decisions in
  2.11. The account usage limit stopped two earlier dispatch rounds, at about 10:39Z and between
  about 13:41Z and 14:08Z.
- **LAST UPDATED:** 2026-09-24T07:45:43Z. Two 2026-09-24 rulings applied: the edge timing
  component reaches 2.10 row 2, and the planner routing settles the Tower design's TO11 (2.10 row
  7). Nothing is running.
- **DONE:**
  - The operator's message recorded in `tasks/operator-rulings.md`, entry "2026-09-23, Tower gets
    two desks", `799ac32b`. The requests to the peer sessions logged, `1a67bb22`.
  - `cf56b9b4`: the logging instruction recorded as a ruling (entry "2026-09-23, every dispatched
    agent logs its own progress from its first step"); the briefs, resume procedure and re-dispatch
    addenda at `tasks/tower-autodesk-2026-09-23/briefs.md`; the diagnosis session's answer,
    `from-signal-diagnosis-session.md`; and what the first round's dead legs left.
  - `c166e03c`: the Tower session's answer, `from-tower-session.md`.
  - `edc5b392`: leg 5, `ai-chat-and-procedures.md`, COMPLETE at 13:37Z. Its section 10 holds
    findings F1 to F8 for the operator (F1 and F2 are `src/` fixes written but not applied, F7 is
    which sizing rule the desk uses, F8 is manual prose).
  - `1f868eb3`: what re-dispatch 2's legs 1 to 4 left when the limit stopped them, and the
    "Re-dispatch 3" section of `briefs.md`.
    - `tower-state-and-impacts.md` (leg 1): PART 1 written; PARTS 2 and 3 not.
    - `signals-and-edge.md` (leg 2): Part 1 written, Part 2 a draft, Part 3 not.
    - `feature-inventory.md` (leg 3): sections 1 to 7 written, 8 started, 9 to 13 not.
    - `data-and-references.md` (leg 4): its measurements recorded; Parts 1 and 2 not written.
  - `ca0e9c85`: the re-ask for the corpus register logged.
  - `4954f99e`:
    - Leg 1, `tower-state-and-impacts.md`, COMPLETE at 18:25:36Z: PARTS 1 to 3 and a summary, with
      21 impact rows (A to U) against `1f868eb3`.
    - Its row A, measured by this session at 18:26Z, because the leg had no database route. No
      signal has carried a `placement_path` since 2026-08-04T12:41:44Z. Since 2026-09-01 the count
      is 0 of 237, of which 147 are mech. The instrument can see one: 27 of 636 signals carried it
      between 2026-07-20 and that date, which was the LLM era, when the model wrote an `ENTRY ZONE:`
      line. The path rides `signals.payload` (`signals/path_metrics.py:13-14`), so
      `payload ? 'placement_path'` is the right test. The query was row A's own, with a per-product
      split. So leg 1's reading stands: PERF's outcome KPIs have no mech population today. This
      qualifies `signals-and-edge.md:289`.
  - `b847f131`: leg 4, `data-and-references.md`, COMPLETE at 18:34:27Z. Part 1 is the data
    inventory (29 tables in 22 rows, the six caveats with evidence), Part 2 the reference-doc
    evidence (2.3 one against three, 2.4 generated against hand-written).
    Three findings the design uses:
    - All 15,528 mech findings since 2026-08-05T07:24Z carry a null `trajectory`
      (`ai/mech_dimensions.py:94`, `:121`), and none of the 5,139 LLM findings do, so SPECS'
      trajectory field has had no data since the mech switch.
    - The 92 EP signals carry no stop, targets or events. Outcomes exist only for mech/AI signals:
      538 events on 294 of 538.
    - The weekly plain-table prune did not run at Sun 2026-09-20T02:15Z (no heartbeat for at
      least 14 hours around the slot; cause not diagnosed). Refuting check after Sun 09-27 02:15Z:
      `select count(*) from booksmart_data.staging_signals` returns 0.
  - `a9dd6ae0`: section 2 below, a DRAFT, written from legs 1, 4 and 5, the two peer answers and
    the corpus register, then checked claim by claim against those sources. The check corrected
    the FLOW-1, FLOW-3 and OPS-2 descriptions, the large trades and rewarded delta rows, 2.9's
    grouping (leg 1's own verdicts, and T's `monitoring_alerts` claim), and the D581 metric's
    label. It also measured the event tables by 19:09Z: `absorption_events` has NQ rows (400 from
    07-20), and `sweep_events` fell at the 2026-08-25 fix (ES 536 rows before 08-26 and 7 since,
    NQ 387 and 3, GC 907 and 64), which matches leg 2's own count.
  - `39b51055`: leg 2, `signals-and-edge.md`, COMPLETE at 19:11:12Z
    against `1f868eb3`. Part 1 is the signal system as it runs, Part 2 the edge evidence, Part 3
    each trigger idea mapped onto its module, stored rows and measured result. What changes the
    design:
    - UOA was tested and is null: `directional_bias` right 0.495 on 1,659 decided rows, p 0.851
      (its 8.35). The draft's "screenable" and "a trigger on GC only" were wrong.
    - BREAK_ACCEPT fades on every product, regime and session: d_mfe -0.21, d_mae +0.20 T3 at
      60 min (n 586, 8.61). STOP_RUN_RECLAIM is the only with-side episode cell: range +0.50 T3,
      z +2.2 at 15 min, on 16 rows.
    - The emitted side was right 42% at 60 min (n 122).
    - Two more findings for the operator, now in OPEN. The sweep channel went near-dark at the
      08-25 fix; this session's per-day count at 19:16Z shows it failing that fix's own soak
      criterion (DE-28) on all three products, and the count is recorded in the DE-28 row of
      `docs/work-inventory.md` (`3c323233`). And `AI_VALUE_REJECT_ENABLED` is True in all three
      containers while `level_reactions` holds no VALUE_* row.
  - `6de980b9`: leg 2 folded into section 2. 2.1 gains the 42% and T1
    rows, STOP_RUN_RECLAIM, and the inputs that forecast range as a fourth conclusion; 2.2's
    trigger rows and depth table are rewritten from leg 2 Part 3 (UOA and loading dropped as
    triggers, loading kept as the faded break's confirmation); 2.3 gains where each option attaches
    (`_build_mech_candidate`, `EpisodeEmissionService.on_armed`, and the §3.5 checkpoint on setup
    geometry); 2.4 notes the confirmation script waiting on the Go quota (since corrected: the
    operator's 2026-09-24 hold, `32376ae1`, is why it waits); 2.10 row 2 and 2.11 rows
    2 and 3 follow; 2.11 row 18 asks about the two OPEN defects.
  - `f74bd9fe`: leg 3, `feature-inventory.md`, COMPLETE at 19:34:53Z against `1f868eb3`: every
    computed feature by the layer it feeds, what reads it and what runs degraded, 21 name
    collisions, and the planned work by state (section 10).
  - `a9a1afc3`: leg 3 folded into section 2, and the DRAFT marker removed. 2.1 gains D517's row; 2.2 the doctrine's roles, the filing-direction defect and
    FLOW-1's own absorption source; 2.3 the directive's unusable `trigger` annotation; 2.4 what
    `signal_events` can't record; 2.5 the lifecycle facts on LIVE and the trajectory,
    regime-transition and vp facts on SPECS; 2.8 leg 3's split and a glossary; 2.9 the planned
    work and the four plans whose STATUS is behind production. 2.10 row 0 and 2.11 rows 1, 15 and
    19 follow. Measured by this session on 2026-09-23:
    - The filing direction, read in `episodes/ledger.py`, both detectors and
      `tests/episodes/test_ledger.py`, and counted in `public.pattern_episodes` since 09-01: 46
      promoted and 25 invalidated FLOW_ABSORPTION rows, and 8 RESOLVED_HOLD.
    - `booksmart_data.signal_events` by update type at 19:47:56Z: STOP_HIT 257 (first 07-08) and
      TARGET_HIT 283 (first 07-10), and nothing else. That's leg 3's P5 refuting query over a
      wider window, and it returns no REVERSED, CONFIRMATION or INVALIDATION row, so both of leg
      3's lifecycle findings stand.
    - The three product containers' environment at 19:51:38Z, all created 09:48:25Z:
      `AI_BRIEF_MODE=mech`, `AI_SPECIALIST_ENABLED=false`, `AI_REGIME_TRANSITION_ENABLED=true` and
      `AI_BROADCAST_LOW_SIGNALS=true` in each. `AI_ARMED_SETUP_ENABLED`,
      `AI_HUNT_DIRECTIVE_ENABLED`, `AI_REVERSAL_SURFACING_ENABLED` and
      `AI_SUPPRESS_FIRST_LOOP_DELIVERY` are set in none, where the set flags do print, so each takes
      its default (`config.py:222`, `:287`, `:293`, `:313`): P1, P2 and P5 off, O4 on. That closes
      leg 3's two OPEN items.
  - `2e937af3`: the four plans named in 2.9 brought up to production, on the operator's "fix the
    stale plans". D581's STATUS says it went live undecided, and D581 and D589 in
    `docs/work-inventory.md` stop saying the deploy is held. The freeze fix's says deliverable 1 is
    in production by D576's route and the rest isn't. The prompt refresh's says the list was ruled
    on 09-07 and none of it is applied. The divergence gate's NEXT names the opencode DeepSeek
    route. Each rests on a measurement taken that evening, and the ruling is registered in
    `tasks/operator-rulings.md`.
  - `55af14c9`: STATUS, DECIDED, and 2.9 follow the stale-plan fixes. Pushed with the chain.
  - `a04ce2c4`, on the operator's 2026-09-24 message moving the Tower
    design here (`tasks/operator-rulings.md`, entry "the Tower design moves to this session"):
    - `tasks/tower-design-2026-09-11.md` written in full: STATUS, the premises re-measured at
      `32376ae1`, TD1 to TD14, the phases, TO1 to TO14 and the plan contract, with 2.9's Tower
      delta folded into its sections 1.5 and 5. First tracked in this commit.
    - `tasks/intel-app-design-2026-09-01.md` marked superseded again, and the Codex plan brief
      marked superseded and kept as history.
    - 2.4's daylight time dependency struck: the diagnosis session refuted it in `925aa336`, and
      this session re-ran the check at 03:10Z (0 splits under the 2-hour key, 14 per product under
      a 1-hour key). 2.9's Tower line and 2.10 row 7 follow.
  - `b98adca7`: the push hold cleared from NEXT.
  - `ae4bb8f5` and `84315274`: the operator's edge timing ruling, with its 30-minute slots, in
    `tasks/operator-rulings.md` and `AGENTS.md`, relayed to sessions `-4a`, `-cd` and `-d6`.
  - In the commit that carries this block: 2.10 row 2's screens carry the timing split, and row 7
    names `opus-planner-xhigh` as the Tower plan's author, with the Tower design's TO11 marked
    settled.
- **NEXT:** stop. The design waits on the operator's decisions in 2.11, and the Tower design on its
  section 5. All five legs are complete and committed, and all three peers have answered.
  Push: nothing held. The edge session pushed its two commits, and `a04ce2c4` followed them to
  `origin/main` before 2026-09-24T03:18:51Z.
  Peers: all three have answered. `-4a` (diagnosis) and `-b6` (Tower) wrote the two `from-*.md`
  files, both committed. `-cd` (VP upgrade) built and committed the trader-corpus flag register,
  `docs/trader-corpus-specialist-flags-2026-09.md` at `908df105` (35 flags from 108 concepts over
  1,357 captures of one professional ES trader). Read for the design: sections 1 to 4, 7, 9 to 11,
  and the cards FLOW-1, BOOK-1, DIR-1 to DIR-4 and OPS-1 to OPS-3. Its section 11 maps the Tower
  trigger list onto BOOK-1, DIR-4, FLOW-1 and FLOW-3.
  No plan for code, no worktree, no reviewer: those wait for a go in words.
- **DECIDED:**
  - This is discovery and design only. A written plan ends the work (ruling 2026-09-22).
  - Product direction, tab names and wording come back to the operator; they are text a human
    reads (AGENTS.md, autonomous-fix bullet).
  - Every agent logs its own STATUS from its first step, the briefs live on disk, and a dead agent
    is re-dispatched fresh, never resumed (ruling 2026-09-23, "every dispatched agent logs its own
    progress").
  - Re-dispatched legs may not fork or start sub-agents. Ten concurrent agents met the usage limit,
    and the scope doesn't need them.
  - Re-dispatch 3 orders each leg's remaining parts by what the design needs first, and has the legs
    cite each other's recorded measurements instead of re-running them, since two rounds met the
    usage limit. Leg 4's own Part 1 keeps its measurement sections as evidence rather than
    rewriting them.
  - The D581 finding below is surfaced, not acted on. Its C1 and Q1 are the operator's (D589), and
    either fix is a deploy: a `config/` edit is live on the next process start, and an `src/` edit
    needs a go in words.
  - The filing-direction defect is surfaced finished and not applied (2.11 row 19), since the fix
    is `src/`. It's decided with D581 on one replay rather than alone, because D581's replay ran
    with the defect in place.
  - The four plans whose STATUS was behind production are corrected, on the operator's word *"fix
    the stale plans"*, which reverses this line's earlier "named in 2.9 and not edited; they belong
    to other workstreams". Only STATUS, NEXT and OPEN moved, and no frozen CONTRACT was touched.
- **OPEN:**
  - 🔴 **D581 went live with nobody deciding it.** Measured 2026-09-23 about 13:05Z: inside all three
    product containers, `load_episodes_config` over the profile's own template returns
    `file_break_accept False`, `fade_promoted_break_accept True`, `weight_break_accept 0.1` (GC off
    `gc-default.yaml`, ES `es-draft.yaml`, NQ `nq-draft.yaml`). The containers were created
    2026-09-23T09:48:25Z, and `git merge-base --is-ancestor d138f098 7d3fe6ae` is true, so the
    narrative task's deploy carried the merge. `tasks/ba-vote-off-2026-09-22.md` STATUS said "the
    deploy is held until they answer" until `2e937af3` corrected it, and its own replay (`:232-251`) puts the live arm, (b),
    at 324 gate emits against 595 (GC 49 to 3, NQ 87 to 10), scoring -0.30 T3 (z -3.0) against
    -0.01. The 301 emits it removes scored +0.30 (z +3.2, n 270). That plan recommends (a), restore
    filing. Refuting query: the same `load_episodes_config` probe returning `True` in any container.
    Also stale because of it: `docs/vp-upgrade-design-2026-09.md:233` ("on `main` and not deployed"),
    and every plan that holds its deploy on C1 and Q1. The VP session confirmed the finding in the
    message that announced `908df105` (committed 18:23:15Z) and corrected its design and both
    plans at `1225edb5` (18:36:52Z), so the `:233` line no longer stands there. C1 and Q1 are
    still unanswered.
  - 🔴 **The sweep channel fails its own soak criterion on all three products.** DE-28 in
    `docs/work-inventory.md` says no product's sweep channel may be dark for 3 consecutive RTH days.
    Measured 2026-09-23 about 19:16Z, `public.sweep_events` per UTC day: none on ES from 09-04, on
    NQ from 09-02, or on GC on 09-08 to 09-10, while `public.absorption_events` from the same
    detector wrote rows on each of those days. Totals from 08-26 to 09-23: ES 7, NQ 3, GC 64. The
    measurement is recorded in the DE-28 row. Cause not measured, and any fix is `src/` or
    `config/`, so it needs a go. The design uses none of it: STOP_RUN_RECLAIM is screened from
    what is stored, and BOOK-1 reads minute bars.
  - 🟠 **`AI_VALUE_REJECT_ENABLED` is True in all three containers and has produced no VALUE_*
    terminal.** `booksmart_data.level_reactions` holds none, before 08-27 or since (leg 2, Part 3),
    and `on_level_reaction` (`main.py:5147-5160`) persists every terminal before it filters VALUE_*
    out of the broadcast, so the absence is at the producer. Not diagnosed. The value area fade in
    2.2 sits behind the VP upgrade either way.
  - 🟠 **The bias ledger files two episode types for the wrong side** (2.2, 2.11 row 19).
    FLOW_ABSORPTION files a confirmed absorption for the side that was absorbed, and
    LEVEL_RESOLUTION files a hold for the trend it held against. Since 09-01 that's 46 promoted and
    25 invalidated FLOW_ABSORPTION rows and 8 holds, and every EP emit and D581's replay were
    measured with it in place. The effect on emits isn't measured; 2.10 row 0's replay measures
    it. The change and its pinning test are in row 19, not applied. Refuting check: a plan line or
    D-row that rules the aggressor's case, or the trend's on a hold, as the filing side; none was
    found.
  - Everything in the request below that the operator marked open.

## 1. The request

Recorded verbatim in summary in `tasks/operator-rulings.md`, the 2026-09-23 entry "Tower gets two
desks, and the automated desk's signal work can go first". Items 1 to 9 there are the scope.

## 2. Design proposal

Written from legs 1 to 5, the two peer answers and the corpus register, and checked claim by claim
against them; where this session re-ran a leg's measurement, the row says so. Every decision in 2.11
is the operator's. Every recommendation here is mine and stays mine if it's taken (D298). Labels:
**measured** (a command ran), **mechanism** (read from code, or arithmetic), **observed** (seen, not
counted). A leg's evidence is in its report, so I cite the report.

### 2.1 What the evidence allows today

| Finding | Figure | Label | Source |
|---|---|---|---|
| No mech dimension predicts the side | Sign right at 60 minutes: liquidity 50.2%, cumulative_delta 51.9%, options 46.2%, svi 44.0%; the fusion 46.6% | measured | D595; `from-signal-diagnosis-session.md` |
| What production emits does worse than chance at T1 | The emitted side is right 42% at 60 minutes (n 122). With the printed ladder replaced by a stop at 1 sigma, T1 comes first 36% of the time against a 50% null (z -3.1, n 118) | measured | leg 2 Part 2, from `docs/signal-review/2026-09-20/diagnosis.md:28` |
| Withholding a losing cohort adds no edge | The first emit after a directive flip was right 32.5% (25 of 77, p 0.0028 against a coin) and the repeats 55.2% (53 of 96, p 0.36). O4 has withheld the first from delivery since 09-23, which removes the losing half and leaves no winning one | measured | D517 (`docs/work-inventory.md:545`) |
| One episode type scores with its side, on 16 rows | STOP_RUN_RECLAIM: range +0.50 T3 at 15 minutes (z +2.2, n 16), and a 60-minute T3 hit rate 9.6 points over its control (n 14). BREAK_ACCEPT fades on every product, regime and session (d_mfe -0.21 T3 at 60 minutes, n 586), and LOADING_AGGRESSIVE is flat (n 977) | measured | leg 2 Part 3, from ledger 8.60 and 8.61 |
| Several inputs forecast range, not side | An ES loading flurry under 60 seconds: range +0.14 T3 at 15 minutes (z +5.0, n 561). Large trades NEUTRAL: +0.13 (z +4.3) on ES and NQ. The ledger's conviction orders volatility: GC's top band is 85.7% with the side and 85.7% against | measured | leg 2 Parts 2 and 3, from ledger 8.61, 8.69 and 8.31 |
| Panel states don't make setups | 15 candidates passed discovery (about +0.25 R needed) and 0 the holdout, against 1.05 expected by chance. Momentum made +0.148 R in discovery and -0.038 R in the holdout | measured | D597 |
| The earlier setup studies are null | Value area fade: null at every horizon. A large 10-minute imbalance: no better at any threshold. Absorption and sweep fade: null, the matched sample having fallen to 16 ES events | measured | `ai-chat-and-procedures.md` 8.1 |
| One group scores well | The 301 gate emits D581 removes: +0.30 T3 at 60 minutes (z +3.2, 270 scored). Inside it, the 132 emits confirmed by a faded BREAK_ACCEPT: +0.41 (z +3.4). The measure is with-side excursion at 60 minutes against a local control, in T3 units, not R after cost. It's taken at the gate, before the 3-per-session cap, over one four-week window with no holdout | measured | `tasks/ba-vote-off-2026-09-22.md:254-262` |
| Production stopped emitting it this morning | Arm (b) live since 09:48:25Z: 324 gate emits against 595 (GC 49 to 3, NQ 87 to 10), -0.30 T3 against -0.01 | measured | OPEN above |
| Live signals can't be scored the way PERF defines R | 0 of 237 signals since 09-01 carry `placement_path`, which P1 reads. The 92 EP signals carry no stop, targets or outcome events | measured | leg 1 row A; leg 4 D3 |
| The trader's own record has no edge | 18 GC trades, net -889.11, 4 of 18 won, profit factor 0.432. The platform said MECH_WAIT 67 times and wasn't in the loop | measured | `docs/trade-journal-review-2026-09-08.md`, via leg 5 8.4 |
| What the data can detect | Holdout SE 0.065 to 0.186 R over 6 to 8 sessions. At 16 sessions a pass is a coin flip for a true edge of 0.15 to 0.40 R; at 32, for 0.10 to 0.26 R. Sessions set the error, not trades | measured, mechanism | `from-signal-diagnosis-session.md:35-41` |
| Cost | 0.100 R a trade on ES, 0.033 on GC, 0.013 on NQ, at a 0.67 T3 stop | measured | `tasks/state-expectancy-results.md:46` |

Three things follow.

1. **Nothing the platform emits is a measured edge**, and the one promising group is a
   discovery-grade result that production stopped emitting today. So the automated desk is a
   measurement instrument before it's a scoreboard: it shows where each setup stands in a
   validation lifecycle, with its n and power, before it shows any win rate.
2. **The discretionary desk can't borrow an edge from the automated one.** Its procedures (2.7)
   are about process and risk, and its chat (2.6) checks facts rather than forecasting.
3. **The fastest route to an edge is a setup that can be screened on the deepest history** (2.2),
   because sessions set the error.
4. **What does forecast is range.** Three unrelated inputs lead volatility without a side, so they
   are candidates for the context layer and for stop width, not for triggers.

### 2.2 The shape of an automated trade

The request proposes context (bias), then positioning (bull case against bear case over a
lookback), then a trigger. I'd keep the three layers, change what two of them do, and add three
parts the shape leaves out.

The three layers already exist as doctrine (leg 3 section 1). The demand and supply doctrine of
2026-06-11 (`docs/Resources for the instruction manual/indicator-weighting-plan.md:50-82`) replaces
votes with roles: a Map locates levels and doesn't vote, a Confirmer costs one tier but never forces
a WAIT on its own, a Trigger is an event at a level, and a Validator, axis R, asks whether the
aggressors were rewarded. Context, positioning, and trigger are Map, Confirmer, and Trigger
restated.
Its central rule, that no count of confirmers substitutes for a missing trigger, is written only
into the LLM prompts, which are off (`AI_BRIEF_MODE=mech` and `AI_SPECIALIST_ENABLED=false` in all
three containers, measured 2026-09-23), and today only EP signals name their trigger.

| Part | As proposed | As I'd define it | Why |
|---|---|---|---|
| Context | A bias, meaning a direction | The regime: which setup families may trade now (fades in balance, continuation out of it), and when to stand aside (DIR-3, the calendar). The inputs that forecast range (2.1) are its first candidates | No dimension predicts the side (2.1), so a direction filter built from them can only cut n. A regime picks a family without claiming a side. Whether it helps is **untested**, so it enters as a screen arm, not a rule |
| Positioning | Bull case against bear case over a lookback | A condition a setup may name, kept only if it improves the trigger's after-cost result in a screen | Same evidence. The one positive group came through the ledger's cases, so this layer is tested, not dropped |
| Trigger | A named setup | A location, an event at it, and price's answer; the trigger owns the side | The one positive group (a faded accepted break) and the register's top flags (BOOK-1, FLOW-1, DIR-4) all have this shape |
| Geometry | Not in the shape | Entry, stop and targets, fixed in the definition; two or three variants at most, each counted in the correction | Expectancy belongs to a setup and its geometry together (ruling 2026-09-23). Searching geometry is how the placement grid died: 180 cells, 1 survivor, 2.81 expected by chance (`ai-chat-and-procedures.md` 8.3) |
| Management | Not in the shape | Exits and invalidation (OPS-1, OPS-2) | OPS-1 is testable on stored paths |
| Cost | Not in the shape | Per product, in R | ES costs three times what GC does per trade (2.1) |

**Why not stack the layers as proposed: they multiply cells.** Three context states, three
positioning states and nine triggers make 81 cells, each needing its own 30 trades over 5 sessions
and each counted in the correction. Each layer should be earned by a screen, not assumed.

**The positioning layer as it runs files two episode types for the wrong side.** Leg 3 found it
(section 8); this session read the code and counted the rows. The ledger files each episode's
weight into the case `filing_side` names, which is the episode's own side for every type except a
faded BREAK_ACCEPT (`episodes/ledger.py:346-354`, `:361`), and the EP confirmation reads the same
case (`:470-500`).

- FLOW_ABSORPTION's side is the aggressor's (`flow_absorption.py:48`, `:102`), and PROMOTED means
  price then moved against the aggressor by at least the floor (`:200-215`). So a confirmed
  absorption adds 0.08 to the case of the side that was absorbed. INVALIDATED, the aggressor paid
  after all, takes 0.04 off that same case, so it's inverted too.
- LEVEL_RESOLUTION's side is the trend's (`level_resolution.py:62`, `:137`). RESOLVED_HOLD, which its
  docstring calls reversal risk (`:5-7`), also resolves PROMOTED (`:281-283`), so a hold adds 0.08 to
  the trend it held against. RESOLVED_BREAK is filed correctly.

Since 09-01 that's 46 promoted and 25 invalidated FLOW_ABSORPTION rows and 8 holds (measured
2026-09-23, `public.pattern_episodes`). The tests pin the arithmetic on a generic LONG, not the
direction (`tests/episodes/test_ledger.py:72-80`, `:230-252`). D581's replay and every EP emit were
measured with this in place. The fix is 2.11 row 19.

**The trigger list, one by one.** The list is *"not exhaustive and not ruled as correct"*, so this
is where I push back.

| Trigger | Tested so far | Screenable now, on what | My read |
|---|---|---|---|
| Value area fade | A fade of a departure from the prior value area: null at every horizon from 30 minutes to 3 hours. On 127 sessions every value-area construction is null, and the one open cell (C-087) moves from +11.6 to -6.7 with the construction, against its own s.e. of about 6 | No. Every non-degraded `volume_profile` row predates the mech switch, and the live reaction route has never fired (OPEN) | Keep as a candidate behind the VP upgrade, registered on the upgrade's definition rather than the 08-05 one |
| Breakout or breakdown | D597, liquidity BREAKOUT (candidates 10 and 11): +0.200 and +0.231 R in discovery, then -0.120 and +0.065 in the holdout. BREAK_ACCEPT fades on every product, regime and session: d_mfe -0.21 and d_mae +0.20 T3 at 60 minutes (n 586) | Yes: minute bars (depth table below) and BREAK_ACCEPT episodes from 08-25 | Screen both directions, led by the failed break: the one positive group trades against a promoted break, which is close to the corpus's failed breakout (BOOK-1, DIR-4). The episode's acceptance (two closes outside a 70% value area) was never fitted, and a stricter one of 3 to 5 closes can't be replayed from stored rows, so the replay defines its own from minute bars |
| Loading or aggressive orders | LOADING_AGGRESSIVE: T3 hit rate 0.1 points under its control (n 949), range flat at 60 minutes (n 977). On ES a flurry under 60 seconds leads range with no side, and the "campaign" is one flurry split by the 5-second burst timeout | Yes, through an episode adapter: 2,969 closed since 08-25, 1,502 of them promoted (leg 4) | Drop as a standalone trigger: it has no side. Keep it as the confirmation inside the faded-break setup, where 127 emits scored +0.20 (z +1.5); with the break filed for its own side the same confirmation ran d_mfe -0.24 (n 332) |
| Large trades, as continuation or reversal | Follow-through at +15 minutes: no edge on any product (n 346). D597: no directional large_trades state cleared z0 2.0 in discovery, taken with or against its bias; TWO_SIDED passed discovery and failed the holdout (candidates 8 and 9). NEUTRAL leads range with no side | Partly: `public.trades` has RTH holes and synthetic rows, so a screen reads `source='live'` only | Drop as a standalone trigger. The corpus uses big prints only as absorption evidence (L-BIG: 2 captures, both FLOW-1). Continuation against reversal is better posed at a level: FLOW-1, and FLOW-4 (trapped traders), which builds on BOOK-1's failed breaks. The reversal on a weakening trend has no weakening input live |
| UOA | `directional_bias` right 0.495 on 1,659 decided rows (p 0.851), and none of 16 tests survives (ledger 8.35, 08-25 to 09-01). Options states, candidate 13: +0.330 R, then -0.267 | Yes: `uoa_alerts` on all three; real time on GC, delayed CBOE chains on ES and NQ, NQ's in RTH only | Drop as a trigger. The one lead, `conviction_weight` above its median (0.589 on 141, p 0.143), is never wired; screen it once as context, on GC, where the feed is real time |
| "Rewarded" 10m/15m delta | 10m and 15m delta correlate with the next equal window's return at 0.066 at most (ledger 6.8). D597: cumulative_delta TRENDING, taken with or against: no discovery pass; UNREWARDED faded +0.061 R (z0 0.45, n 45). A single 10m or 15m trigger is untested | Yes: `delta_metrics`, 7 timeframes, 120-day retention; `window_fill_pct` isn't stored | REWARDED means delta and return share a sign past a floor (`delta/reward.py:91-130`), which is momentum by construction, so it has to beat plain momentum at the same geometry. The 10m delta floors (GC 400, ES 953, NQ 469) sit far above the median absolute delta (60, 150, 97), so it's a rare tail. Expect it to fail; screen it with the other arm, effort without result, which is absorption. The panel's classifier hides it anyway: BALANCED on 369 of 426 panels |
| Absorption | Direction: HELD and REJECTED sit inside 24 cells whose largest z is 2.31 against a Bonferroni bar of 2.87; `absorbing_side` right 0.512 on 207 (p 0.134). FLOW_ABSORPTION precedes quiet (range -0.61 T3 at 60 minutes, n 23), and 320 of 396 expire. svi ABSORBING fired on 1 of 426 panels | Yes: `absorption_events` on all three products (depth table) | FLOW-1: absorption scored with and without the other side's initiation after it. Unconditioned absorption is null; conditioned on a level and the regime it's untested (ledger 8.19), and that is the arm FLOW-1 adds |
| Sweeps | Unconditioned: no class clears (GC one-sided 0.472 at 5 minutes, n 792). STOP_RUN_RECLAIM: the one with-side episode cell, 16 rows (2.1) | Poorly. The channel fails its own soak criterion on all three products since the 08-25 fix (OPEN) | Part of BOOK-1: a probe beyond a session reference that fails and reclaims is the stop-run reclaim, which the replay finds from minute bars without the sweep channel. The 16-row cell is its prior |
| Reactions | A census, not a score: 96.1% S5_WATCH over 81 days, and 125 of 235 S2 breaks never passed the volume test. LEVEL_RESOLUTION: 60-minute T3 hit rate 17.5 points under its control (n 7) | Barely: 15 S1 and S3 terminals in four weeks | A location input for BOOK-1 and FLOW-1, not a trigger on its own |

**Added from the trader corpus** (`docs/trader-corpus-specialist-flags-2026-09.md`; its section 11
maps the request's list onto BOOK-1, DIR-4, FLOW-1 and FLOW-3):

- **BOOK-1** (`:409-455`): a probe beyond a named reference that finds no continuation and closes
  back inside, faded to the other side of balance. The author's references are the prior RTH high
  and low, the overnight high and low, the prior day, the prior week and the edges of balance. None
  exists as an identifier in `src/` (the nearest are the prior CME session's extremes), so the
  replay computes them from `research.fm_bars`. DIR-4, FLOW-3 and OPS-2 are its splits, and it
  answers D577's first reopen trigger; the value-area half belongs to VP R6. Its nearest episode,
  STOP_RUN_RECLAIM, has 55 (20 promoted).
- **FLOW-1** (`:303-339`): absorption, then the other side initiates. It joins `absorption_events` to
  `public.trades` where `source='live'`, requires an opposite-side initiation within a fixed window,
  and scores the trade with and without it. It supplies the order the reversal gate lacks
  (`mech_directive.py:462-506` counts states present together). "Absorption" names seven different
  outputs here (leg 3 section 13), so the definition names its own: `public.absorption_events` holds
  `AbsorptionEvent`, passive size absorbing aggression at one price (`main.py:1665`), not
  `booksmart_data.flow_absorption_events`, which feeds the FLOW_ABSORPTION episode.
- **FLOW-3** (`:357-374`): a delta divergence at a failed extreme. The author fades it; the code's
  rule R3 turns it into WAIT unless the reversal gate passes. It's a split of BOOK-1's replay.
- **FLOW-4** (`:376-391`): trapped traders, the side a failed break leaves offside, recorded with
  its level from BOOK-1's events. With DIR-2.
- **DIR-1** (`:700-719`): a target ladder, a final target and a chase limit. Needs VP R8's pivot
  first.
- **CON-1** (`:765-779`): the first retest of an anchored VWAP (weekly, monthly, year to date, all
  time-high), scored against a random level at the same distance. There's no VWAP in `src/`, but
  it's computable from minute bars.
- **OPS-1** (`:852-866`): exits, testable on the stored excursion paths.
- **VIX-1** (`:641-659`) needs a VIX series first (D577). **CROSS-3** (`:683-698`): GC trades 25.2%
  of its volume between 18:00 and 03:00, and there's no overnight inventory measure yet. Both are
  context candidates.

The register ranks its own screens (`:924-946`): BOOK-1 with its splits first, then DIR-1, VIX-1,
CON-1, FLOW-1, and FLOW-4 with DIR-2.

**Depth decides the order.** The first two rows were measured at 18:50Z today and the event tables
by 19:09Z; the episode counts are from leg 2 Part 3 and the rest from leg 4 1.1.

| Source | ES | GC | NQ | Feeds |
|---|---|---|---|---|
| `research.fm_bars`, the clean front-month history view | 51 ET days, 06-15 to 08-20 | 121, 03-23 to 08-20 | 52, 06-15 to 08-20 | BOOK-1, breakout both ways, CON-1, OPS-1, the momentum control |
| `public.minute_bars`, history and live pooled, one contract per product | 191 days from 02-12 | 174 from 03-04 | 188 from 02-13 | The same, extended to today once the roll is handled |
| `delta_metrics` | from 07-19 | from 06-11 | from 07-19 | Rewarded and unrewarded delta |
| `absorption_events` | 571 rows from 07-20 | 1,073 from 06-08 | 400 from 07-20 | FLOW-1 |
| `sweep_events` | 543 from 07-20, 7 of them since 08-26 | 971 from 06-08, 64 since 08-26 | 390 from 07-20, 3 since 08-26 | Dark since the 08-25 fix (OPEN) |
| `uoa_alerts` | CBOE, delayed | from 07-08 | CBOE, delayed, RTH only | UOA as context on GC |
| `pattern_episodes`, from 08-25 | LOADING_AGGRESSIVE 2,143, BREAK_ACCEPT 484, STOP_RUN_RECLAIM 7 | 320, 636, 46 | 506, 491, 2 | The faded break and its confirmation, and BOOK-1's prior; about 21 sessions |

`fm_bars` stops at 08-20 because the view reads `minute_bars_pre0037` where `source = 'history'`, and
its ES coverage is 822 bars per ET day against about 1,380 minutes in a full Globex day, so a screen
checks its own coverage first. Even so, a minute-bar setup can split 50 to 120 sessions into
discovery and holdout instead of D597's 8 and 8, which should narrow the holdout interval about 1.8
times on ES and NQ and 2.7 times on GC (**mechanism**: the session-clustered SE falls with the
square root of the session count if trades per session hold). Price-only setups also don't depend on
the platform's detector versions, so they need no era split before 08-20.

### 2.3 Type and setup

Two different things, and keeping them apart is what lets the desk separate signals by their
mechanics now while claiming nothing it can't show.

- **Type** says what mechanically produced a signal, recorded at emission and never judged: the
  emitter (the mech directive's branch, or EP and its episode type), the trigger inputs that fired,
  the geometry path, the product and the era. EP signals already carry `trigger` and
  `payload.episode_type`, and a setup name rides the same way with no schema change, since
  `signals.trigger` is free text and `signals.payload` is JSONB. The mech directive's own `trigger`
  annotation isn't a usable type yet: nothing reads it, it writes 5 of 16 trigger types, and a
  fired invalidation always reads FLIPPED because it shares a token with alt1 (leg 3 sections 9 and
  11a). The inputs aren't persisted (`raw`
  is null on the cumulative_delta findings, and `window_fill_pct` isn't stored), so they ride in
  `payload` too. n only builds from the day type is recorded, so this is the piece of product
  work worth starting first. It's `src/`, so it needs a go.
- **Setup** is a frozen, versioned definition with the parts in 2.2, and a lifecycle: candidate,
  discovery, holdout, confirmation, live, retired. It attaches to signals only after it passes.
  Until then it's a registry row with pre-registered looks.
- **The registry** lives beside the research scripts in a tracked file while setups are screened,
  not under `config/`, which is live in every product container. A setup moves into the product
  only when it goes live, as a versioned template key per product.
- **The hypothesis budget.** Each cohort is pre-registered together, with its own correction bar,
  before its first look, and kept apart from the confirmation round frozen at `d31bbc98` (a bar
  over 15 candidates and 2 looks). A cohort of six at two looks is a bar over 12; nine triggers under
  three context states would be 54.

**Where setups emit from.** This is the part of the design that could change the project most.

| Option | What emits | For | Against |
|---|---|---|---|
| A. Label only | The fusion (mech directive and ledger) as today. A setup labels or filters its output where the candidate is built (`_build_mech_candidate`, `orchestrator.py:3625-3741`), after the panel (`:2566-2588`, the seam the diagnosis session names) and the directive's branch | No change to the emission path; n builds on today's population | The fusion has no measured edge, and a setup can only be as good as what the fusion lets through: the 301 emits D581 removed would be missing |
| B. Setups emit | Each live setup is its own detector with its own geometry. The panel and ledger become context shown to the trader, not a side vote | Matches the evidence. Each emitter is measured alone, and adding or retiring one touches one module | The biggest product change, and nothing replaces today's signals until a setup passes |
| C. Layered (my recommendation) | A now. Each setup that passes is added as its own emitter beside the fusion. The fusion's side vote retires when setups cover its ground, by a later decision | Grows in working layers (AGENTS.md design principles) with no gap in output. The 2026-08-04 ruling against shadow stages holds, because the fusion keeps delivering while setups are measured offline on history, and offline scoring concludes on a schedule | Two emission paths for a while, so the desk has to show which one produced each signal, which is what type is for |

**Where B and C attach** (leg 2 Part 3, mechanism). The smallest emitter is a setup evaluator on
the event bus beside `EpisodeEmissionService.on_armed`
(`signals/episode_emission.py:272-336`): it reads the latest directive, the ledger and a detector
event, and writes through the same `save_signal`. The hard part is geometry. The construction menu
already holds named setups with their own stops, assessed in shadow on every mech candidate, but
`archetype_construction: enforce` is refused at profile load until the operator's §3.5 checkpoint
(`products/profiles.py:218-225`). So a setup that brings its own geometry needs that checkpoint, or
a geometry path of its own.

A second question sits inside C: whether a setup goes live once it passes the holdout, labelled "in
confirmation", or only after its confirmation looks. The 2026-08-04 ruling favours the first; the
diagnosis session's *"attach a setup only after it clears the screen"* allows either. Mine is after
the holdout, because confirmation is scored offline from minute bars either way, so going live
doesn't delay it.

**Amended 2026-09-25: the library replaced the registry's lifecycle.** `docs/strategy-library.md`
(`1e27e6dd`, updated `11f415b8`) is now where every strategy's status lives, and under the ruling
`1e2a84dc` its vocabulary wins: its statuses (live, recommended, selected, assigned, queued,
candidate, idea, context, management, control, blocked, dropped, ruled out, operations) and its four
tracks (edge, flag, review, confirmation) replace the six-stage lifecycle above. A setup's frozen
definition and its pre-registered looks still belong to the registry file, which the library cites
per row once it exists.

### 2.4 One performance definition

The objective is ruled: expectancy per trade after costs (2026-09-23). The desk needs exactly one
definition of it, since two would show two expectancies for one signal. This is the diagnosis
session's seven-point design (`from-signal-diagnosis-session.md:43-54`) set against the locked P1
to P10 (`tasks/intel-app-design-2026-09-01.md:276-287`).

| Element | Proposed | Replaces |
|---|---|---|
| Unit | R from the setup's frozen geometry, entry to stop | P1's `placement_path.planned_risk_ticks`, which no signal has carried since 08-04 |
| Scoring | The offline minute-bar scorer from the emission minute; a minute touching both stop and target is a loss | P4's first-touch modelled R |
| Expectancy | Mean R after the product's cost, with session-clustered SE, n and session count | P5, which has no cost term |
| Controls | Random entries within 60 minutes either side, and plain momentum, both at the same geometry | New |
| Pass marks | None before a pre-registered look. Interim figures show n, sessions and the power to detect 0.10, 0.20 and 0.30 R | P6's colour thresholds (n 20 for a rate, 30 for expectancy) |
| Buckets, excursions, time to target | P3, P7 and P8 kept | |
| Breakdowns | P9 plus type, setup, era, and delivered against withheld | P9 |
| Eras | A split at every deploy that changes a setup's inputs: D548 (09-12), then D573, D581 and O4 (all 09-23) | New |
| Delivered against withheld | Both counts shown: EMITTED includes signals withheld from delivery (`main.py:906-919`, leg 1 row I) | New |
| Episodes | P10 kept. An EP signal is scored on a geometry frozen in the scorer, so it needs no product change to be measured | P10 only, today |

Against production as it stands, the designed PERF can show only Emitted, the funnel and P10 (leg 1
rows A and B).

**Timing, added 2026-09-25** under the operator's ruling "edge measurements carry a timing
component" (`tasks/operator-rulings.md`, 2026-09-24). PERF reports every row by time as well as
pooled, on the buckets named before any number exists: overnight, cash open, midday and close (the
cash session read from `MarketHoursSpec.cash_session`) and day of week, then the 46 thirty-minute
slots on the exchange clock in `MarketHoursSpec.tz`, never UTC, and the run of winning and losing
sessions. The slots are tested as one question first, by permuting outcomes across slots within
each session date; a single slot is read only if that passes, and below the minimum rows per slot it
is reported and not tested. A timing cell that looks good is a candidate for its own holdout, never
a verdict, and standard errors stay clustered by session date.

**The offline scorer is the instrument of record.** `signal_events` stays as the record of what the
trader was shown. The scorer applies one geometry to candidates, controls and live signals alike,
scores signals that were withheld or never emitted, and covers EP, which the live tracker doesn't.
Its cost: a minute bar can't order a stop and a target inside one minute, so counting that as a loss
biases expectancy down a little (mechanism). That's the safe direction. The live record can't serve
as the instrument anyway: `booksmart_data.signal_events` has only ever held STOP_HIT (257 rows,
first 07-08) and TARGET_HIT (283, first 07-10), measured 2026-09-23. A signal that touches neither
leaves no row, and the CONFIRMATION, INVALIDATION and REVERSED update types have no writer while P5
is off (leg 3 section 11a).

**Edge against worth.** Expectancy per trade decides whether a setup has an edge. What it's worth is
expectancy times how often it fires, inside the risk rules: +0.30 R once a month adds less than
+0.10 R five times a week. I'd rank live setups by R per session as well; the ruling names
expectancy per trade, so that's the operator's.

**One dependency, the diagnosis session's:** `research.front_month` has no Z6 row for ES or NQ. It
doesn't reach the confirmation round, whose ledger replay reads `minute_bars` by instrument
(`scripts/replay_ledger.py:56-63`, mechanism). ~~The scorer keys sessions on a fixed 2-hour shift
(`score_state_expectancy.py:62`), which is wrong once daylight time ends on 2026-11-01.~~ Refuted
2026-09-24: the shift puts the day boundary at 22:00 UTC, which is the Globex reopen under daylight
time and falls inside the 17:00 to 18:00 ET break under standard time. Walking every minute of the
window 2026-10-12 to 2026-11-21 through each product's `MarketHoursSpec.is_open` finds 0 open runs split by the 2-hour key, against
14 per product for a 1-hour key as the control (measured by the diagnosis session in `925aa336`,
and re-run by this session). That round is waiting too: its plan is frozen, and its script is held
at the plan by the operator's ruling of 2026-09-24, "no build: the edge confirmation round stops at
its plan" (`tasks/edge-confirmation-2026-09-23.md:151`, `32376ae1`). The Go quota was refusing as
well, but the hold is what decides when the script is built. The plan wants the script landed before
the review of 2026-10-03 (`:165`).

### 2.5 Tabs

| Desk | Tab | What it shows | Source |
|---|---|---|---|
| Automated | LIBRARY (was SETUPS; ruling `1e2a84dc`, 2026-09-25) | Every entry in `docs/strategy-library.md`, in its own vocabulary: 15 statuses, 4 tracks, the live signals, the confirmation candidates, the corpus flags and the ruled-out cells, each row carrying its own plan's tag. The registry's definition card, next pre-registered look and power are added per entry as the registry lands | `docs/strategy-library.md`, then the registry file, then the product |
| Automated | PERF | 2.4 for each setup and type: after-cost expectancy and its interval against both controls, P3's buckets, P7, P8, and P9's funnel from anchors through conviction, gate and emit to delivery (D581's table is the model), by product and era | `get_signal_performance` (TD9 item 4). It's unbuilt, so it takes type, setup, era and the after-cost definition from the start |
| Automated | SIGNALS (LIVE until the Tower design's TO7 renamed it, since LIVE already labels the open market) | Today's signals by type and setup with their definition cards. It absorbs the mockup's Live board, which sits on PERF (`docs/tower-mockup.html:633` in the 2026-09-06 mockup, `563760be`, against which this row's line numbers resolve), and takes its state from the signal record and `signal_events`, since the mockup's source, `placement_path`, is empty (leg 1 row A). CASE's Adjudication (`:336-350`) and Thesis under attack (`:412-427`) move here too, since both are about automated signals. Two lifecycle facts shape it (leg 3 sections 11 and 13): status INVALIDATED means stopped out, not that the directive's invalidation fired, and with P5 off (`AI_REVERSAL_SURFACING_ENABLED` unset, measured) nothing writes REVERSED, so two opposing live signals can stand on one product | The existing wire, `signal_events` and `ledger_gate_decisions` |
| Discretionary | CASE | As designed, minus those two panels. Its BREAK_ACCEPT line is wrong while filing is off (leg 1 row C) | As designed |
| Discretionary | SPECS | As designed, with four changes. The trajectory field has had no data since the mech switch (leg 4), and the digest renders a missing trajectory as "steady" (`ai/mech_directive.py:54-60`, `:162`), so every live "steady" means none; that slot is the operator's strengthening and fading states, and nothing produces it live (leg 3 section 1), so it's hidden until a producer writes it (decided 2026-09-25 with the Tower design's TO1). The nearest live reading is the regime-transition stream (`signals/regime_transitions.py:76-89`); its ribbon's empty live state says the detector is dark until `AI_REGIME_TRANSITION_ENABLED` is set, which it is in all three containers (measured; `RegimeTransitionsRibbon.tsx:112-115`), and FADE and FLAP_RESOLVE never reach Telegram (`main.py:717-726`). The vp card is void until the VP upgrade, since vp is degraded on every panel (2,573 of 2,573, leg 3 section 12). Candles needs a card, which the Tower design's TO14 decides | As designed |
| Discretionary | JOURNAL | What the discretionary PERF scores: the trader's own MT5 trades (D536), on 2.4's definition, joined to the pre-trade record (2.7). The mockup's PERF scores signals, so it moves to the automated desk | `journal_positions`, `journal_deals`, the pre-trade record |
| Discretionary | CHAT | 2.6, a later layer | |
| Shared | MONITOR | Last, as the operator leans, after both desks | As designed |
| Shared | Settings | Sits apart at the bottom, as in the mockup. It read SETUP in the 2026-09-06 mockup (`563760be`, `:301`, `data-page="settings"`), which collided with SETUPS, since rebuilt as LIBRARY (`1e2a84dc`); SETTINGS, decided in TO7 | |

Tabs I considered and don't recommend yet: RESEARCH (it's LIBRARY filtered by status), a separate
FUNNEL (it's P9 inside PERF) and REVIEW (the weekly review, D506, stays a document until the desk
exists). Each extra tab splits a population that's already too thin to show.

### 2.6 The AI chat

The request: a second opinion on a trade idea (entry, stop, target), on context and positioning, and
on the week or day ahead. Two rulings shape it. The AI interprets only the facts it's given
(2026-09-07). And the narrative layer waits on an edge, because *"better prose around a directive
with no edge makes a wrong call more persuasive rather than more useful"* (2026-09-22, D586). The
trader manual says the same about machine commentary (11.3). A chat opinion on a trade idea carries
the same risk.

So I'd build it as a **fact checker and checklist runner, not a forecaster**. For a trade idea it
returns the market state at the idea's time; the levels near the trader's prices, from the level
catalogue (`construction.py:932-1023`); what `plan_trade_geometry` (`geometry.py:462-486`) would
have placed; both stop floors (the ATR floor, which fails open at `geometry.py:498-500`, and the
manual's per-product stop floors from normal movement in 9.3, which aren't in code); the pre-trade
checklist, answered from data
where it can be; and a plain line that no setup has a measured edge until one does. It gives no
probability.

It's a read-side action in the booksmart backend, like `generate_brief`, which already holds the
model credentials, so it needs no second backend (leg 5 section 6 corrects `intel` `:143-145`). What
it needs (leg 5 section 7): a message-list provider call (`providers.py:175-191` sends one
prompt); a request-and-reply action keyed by reqId that replies "queued" at once and delivers the
answer as an event, since a reply can outlast the 15 s RPC timeout (F2); `build_context` with an as-of time (it's live
only, `context_engine.py:118-125`); the number guard plus a role check; a fact block
(`prompt_builder.py:2295-2338`); an exchange record; a cost cap, since the public edge reaches it
through Caddy and `generate_brief` has no guard; persisted token counts (F6); and, for the week
ahead, a calendar window longer than the 4 hours at `context_engine.py:243-244`, with F5 first.

**The exchange record doubles as the pre-trade record** (2.7). One table closes three of leg 5's
four gaps (`ai-chat-and-procedures.md:363-369`) and puts the platform in the loop the journal review
found it out of. Provider, what data may leave the host, the cost cap, and whether the chat writes
the pre-trade record are the operator's.

### 2.7 Procedures and checklists

**"Trade-validation checklist" has three readings, and I can't tell which is meant.**

1. *Is this trade valid to take now?* The setup's definition turned into ticks. On the automated
   desk that's the definition card; for the discretionary trader, the idea statement in 7.6.
2. *Has this setup earned the right to be traded?* The validation record: the seven points, the
   power before the first look, and the pre-registration. That's what SETUPS shows.
3. *Was the trade done as planned?* The post-trade review.

My proposal covers all three with one record per trade. Which reading the checklist's name carries
is wording, so it's the operator's.

**Pre-trade**, consolidated from what exists (leg 5 8.2). None of it is in any tool today.

- Before the session: risk 15.2's six checks (equity, daily limit, distance to the floor, noise
  floor per product, reset time, calendar), 11.5's routine, 13.5's six pre-commitments and 14.7's
  operational steps.
- Before each trade: 7.6's idea statement and the two lists, 7.7's "what changed in the last hour",
  9.11's eight questions, 10.8's four, risk 15.3's six account questions and its size, DIR-1's chase
  limit, DIR-3's stand-aside and OPS-2's invalidation by reclaim, with the journal review's *"No
  entry without a written pre-trade line"* (`docs/trade-journal-review-2026-09-08.md:274-277`).
- **One sizing rule.** Two are live: RM-036 in the risk manual, and R = min(headroom/30,
  equity/500) on the week-37 desk, which cites the RM-027 claim marked superseded (F7). That
  formula reached the desk on a recommendation of mine that the operator went with on 2026-09-14,
  from a question in which I offered only that formula as rule 1 (`tasks/operator-rulings.md:6575-6579`),
  not through a ruling on RM-036.

**Post-trade:** the pre-trade record joined to `journal_positions`. Of risk 15.6's 12 per-trade
fields, `journal_positions` gives four directly and a fifth by counting, and equity is derivable
from `journal_deals`. The other six need the stop, the account's floor or a written sentence, which
the pre-trade record supplies, and the worst point needs a `minute_bars` join. Then 15.7's weekly review, with D506's weekly signal review as the
pattern for the scoring.

**The tension with the manuals is the operator's** (leg 5 section 9). The trader manual's cards are
*"never as a menu"* (`docs/trader-manual/chapters/08-worked-scenarios.md:18-22`), and both practice
sheets leave the setup name out of the log on purpose, because such a column *"rewards finding
them"* (`docs/trader-manual/practice.md:141-143`). The manual's source on the operator's
own trading says the same of checklists, which sits against this request's call for them: *"The
operator does not run a checklist"* and *"The two-sided ledger replaces any checklist framing"*
(`docs/trader-manual/sources/operator-trade-journal-extract.md:66`, `:438`). The pre-trade list
above keeps 7.6's two lists for that reason. Against all of this, the corpus register suggests tagging MT5 trades by setup name so D506 can score them
(`docs/trader-corpus-specialist-flags-2026-09.md:959`), and that reverses the manuals. My proposal
avoids the reversal: the trader writes the 7.6 idea statement before the trade, in their
own words, and the measurement codes its parts afterwards (context, location, event, answer).
Nothing gets picked from a list, and the record can still be scored.

### 2.8 The reference

| Option | For | Against |
|---|---|---|
| Three documents: indicators, specialists, data | Matches the request's three subjects | One value spans all three: the SVI gate is a template key, a prompt token and a table column. Three documents copy it three times, which is how `docs/documentation/` went stale on 6 of 12 checks (leg 4 2.3) |
| One hand-written document | One place to look | Goes stale the same way. `docs/indicator-suites-reference.md` (untracked, last written 08-20) is the precedent |
| One generated reference in two parts, features and data, with a glossary, plus hand-written doctrine (my recommendation) | Facts come from the typed sources (templates, indicator configs, `STATE_ENUMS`, `DELIVERY_CATEGORIES`, the database catalog) under a drift test like `tests/test_config_golden_snapshot.py`. Each feature's parameters per product, states, tables, and prompt tokens sit together | A generator to write and keep. The why, the caveats and the evidence still need a person, so they stay in the manuals, the ledger and the registers, cited from the reference |

Leg 3 reached the same split from the other side (`feature-inventory.md:130-134`): one feature
inventory that merges indicators and specialists, because each live specialist is now a
deterministic classifier over indicators (`ai/mech_dimensions.py`) and the LLM prompts that kept the
two apart are off, plus a data reference, cross-linked by table name. Those are the generated
option's two parts, and leg 3's report is a first draft of the features half. The glossary comes
from its 21 name collisions (section 13): "absorption" names seven different outputs, status
INVALIDATED means stopped out, and "P5" names three unrelated things.

Only 31 of 81 ES template fields carry a derivation tag, 30 of 82 NQ and 3 of 61 GC (leg 4 2.4), so
most parameters' reasons are recorded nowhere a generator can read. `docs/documentation/` stays as
ruled on 2026-08-21. The generator touches no running system, but its output is text a human reads,
so its shape is the operator's.

### 2.9 What the Tower plan has to absorb

Request item 2. Leg 1's rows A to U (`tower-state-and-impacts.md:163-185`), grouped by its own
verdicts:

- **Wrong against production:** A (no mech signal carries `placement_path`, so P1, P2, P4, P5, P7
  and P8 have no mech population, and neither does the Live board's state) and C (CASE credits a
  BREAK_ACCEPT filing production can no longer make, `mockup:327`, and DE-70's "live definition"
  has been false since 09:48Z).
- **Obsolete:** E (P5 is the gross figure the ruled objective no longer uses, and P6 lacks the rule
  of no pass mark before a pre-registered look) and, when it ships, D (candles breaks the cascade's
  hard-coded counts, which should be built from the dimension list).
- **Needs an era split:** now, G (D548, 09-12), and H (D573), I (O4) and C (D581), all in the image
  running since 09-23 09:48Z. When they ship: F (geometry), J (divergence), D (candles) and M (feed
  lag, since the rows before it include born-decided signals).
- **Changes what a page shows:** B (EP signals were never counted; only P10 covers episodes), G (a
  new gate name in the funnel), I (EMITTED includes signals the trader never received), N (the
  digest's calendar lines, shipped 09-14 with 0047), O (D596's brief headers decide what
  `parseBrief.ts` parses), P (the CLOSED status, shipped, which the Live board's chip doesn't
  know), Q (ATR is blank for 3 h 45 min after the reopen), and T (D563's host page can never reach
  `monitoring_alerts`, so MONITOR isn't the whole alert surface).
- **Held or planned, additive:** K (`failure_class` counts), L (the VP upgrade, which also feeds the
  value area fade), R (MONITOR's contract-expiry metrics), S (range pickers in market time), and U
  (0048, which B8 also names, so it's allocated at freeze).

Leg 3 section 10 lists the planned work by state: shipped this week, frozen and unbuilt, written
and waiting, halted or held, and the measurements that decide features. Four plans' STATUS was
behind production when leg 3 read them, and `2e937af3` corrected all four on 2026-09-23: D581's
held a deploy that went live at 09:48Z (`ba-vote-off-2026-09-22.md`), the freeze fix's read "not
applied" with its phase A item 1 in the tree (`platform-freeze-fix-plan-2026-09-18.md`), the
prompt refresh's awaited decisions taken on 09-07 (`ai-prompt-refresh-2026-09-06.md`), and the
divergence gate's NEXT named the retired GLM route (`divergence-gate-2026-09-22.md`). One group changes what
an options card shows and leg 1 carries only its migration, as row U: options fixes A and B
(`options-fixes-a-2026-09-18.md`, `options-fixes-b-2026-09-19.md`, both waiting on the operator's
read) give `SHORT_DATED_OTM` its own wire value, "OTM", delete SKEW_SHIFT and ACCUMULATION, move DTE
to trading days, show P/C as absent at zero call volume, weight 0DTE by volume alone, and add the
NET GEX change. The placement-path plan is already row A's.

From the Tower session: the design has no `## CONTRACT` (D564); `intel` sections 1 to 3 are
superseded but not marked; the mockup (09-06) predates candles, both desks and chat; the routing
and review cadence it names are gone. TD9 item 4 takes type, setup, era and the after-cost
definition from the start. This delta landed in `tasks/tower-design-2026-09-11.md` on 2026-09-24,
in its sections 1.5 and 5, when the operator moved the Tower design to this session. The Tower plan
stays paused until a go in words.

### 2.10 Order of work

| # | Work | Kind | Go needed |
|---|---|---|---|
| 0 | The ledger's filing, decided on one replay: D581's (a), (b) or (c), and the filing direction (2.11 row 19). `scripts/score_ledger_output.py` replayed D581; the filing direction is one more `REGIMES` arm there, a transform like `ba_flip` that flips FLOW_ABSORPTION and RESOLVED_HOLD events, crossed with D581's arms | a template key, or `src/`; the arm is investigation code | The operator's (C1, Q1, row 19) |
| 1 | The setup registry and the first cohort's pre-registration | tracked document | No |
| 2 | Screens, deepest history first: BOOK-1 and its splits, breakout both ways, CON-1 and OPS-1 on minute bars; then rewarded and unrewarded delta, FLOW-1's two arms, the faded BREAK_ACCEPT with and without LOADING_AGGRESSIVE as its confirmation (through an episode adapter), and GC's UOA `conviction_weight` as context. Each screen reports by time as well as pooled, under the `AGENTS.md` bullet "Edge measurements carry a timing component" (ruling 2026-09-24) | investigation code | No, once its plan is written (2026-09-23) |
| 3 | The weekly review (D506) gains a per-type section from the offline scorer | report | No |
| 4 | Record type and trigger inputs on every signal and attempt | `src/` | Yes |
| 5 | EP signals carry a stop and targets, so what the trader sees is tradable | `src/` | Yes |
| 6 | A setup that passes goes live as its own emitter (option C) | `src/`, template | Yes, per setup |
| 7 | Tower v1: the discretionary desk and the kit (`tasks/tower-design-2026-09-11.md`). Its plan goes to `opus-planner-xhigh` (TO11, settled 2026-09-24) | frontend | Yes |
| 8 | The automated desk's pages, once n exists | frontend and TD9 | Yes |
| 9 | The chat | backend and frontend | Yes, after its provider, data and cost are ruled |

### 2.11 The operator's decisions

| # | Decision | My recommendation |
|---|---|---|
| 1 | D581 (D589's C1 and Q1): (a) restore filing, (b) keep today's live arm, (c) the narrow guard | (a), as the plan recommends. What this design adds: per-type measurement needs n on every product, and (b) cuts GC's gate output from 49 to 3 and NQ's from 87 to 10 (the plan's own replay). Decide it with row 19 on one replay (2.10 row 0), since that replay ran with the filing direction as it is |
| 2 | The trade shape (2.2): context as a regime rather than a direction, with the inputs that forecast range as its first candidates; the trigger owning the side; and geometry, management and cost in the definition | Yes |
| 3 | The trigger list (2.2): large trades and UOA dropped as triggers, large trades posed at a level through FLOW-1 and FLOW-4, and UOA's `conviction_weight` screened once as context on GC; loading kept only as the faded break's confirmation; breakout screened both ways, led by the failed break; rewarded delta tested against plain momentum, with the unrewarded arm; value area fade behind the VP upgrade; sweeps folded into BOOK-1; reactions a location input; BOOK-1, FLOW-1, CON-1 and OPS-1 added | Yes |
| 4 | Type and setup kept apart, and type recorded now | Yes; recording it needs a go |
| 5 | Where setups emit from: A, B or C | C |
| 6 | When a setup goes live: after the holdout, labelled, or after confirmation | After the holdout |
| 7 | One performance definition, with the offline scorer as the instrument of record | **Decided 2026-09-26**: the operator went with my recommendation, yes (`tasks/operator-rulings.md`, "the Tower plan's four open decisions go with my recommendations"). It binds the automated desk's plan, since row 16 moves PERF there |
| 8 | Ranking live setups by R per session as well as expectancy per trade | Yes, for ranking only |
| 9 | Tabs and names | **Decided 2026-09-25** under the operator's delegation, by the Tower design's TO7 (`tasks/tower-design-2026-09-11.md` 5.4): CASE, SPECS, JOURNAL, CHAT; SETUPS, PERF, SIGNALS; MONITOR last; TERMINAL and SETTINGS at the bottom. LIVE became SIGNALS, and SETUPS became LIBRARY under the ruling `1e2a84dc` |
| 10 | What the discretionary desk scores | The trader's MT5 trades, on the same definition |
| 11 | The chat: provider, data leaving the host, cost cap, and whether it writes the pre-trade record | A fact checker with no probability, which writes the record |
| 12 | Which reading "trade-validation checklist" carries, and the manuals' tension over setup names | All three readings on one record; the idea statement coded afterwards |
| 13 | One sizing rule (F7) and the practice-sheet prose (F8) | Yours; I have no recommendation on doctrine |
| 14 | F1 and F2 (leg 5 section 10), both `src/` changes written and not applied, on the path a chat action would use. F1: the WebSocket `generate_brief` runs the LLM brief path even in mech mode, broadcasts the result to Telegram and resets the bias tracker; today only a hand-crafted authenticated message fires it. F2: the action never replies, so a client's RPC would time out after 15 s; latent, no caller | Apply both |
| 15 | The reference's shape (2.8) | One generated reference in two parts (features, data) with a glossary |
| 16 | Tower v1's scope | **Decided 2026-09-26**: the operator went with my recommendation (same entry as row 7). The discretionary desk and the kit; the automated desk once n exists; chat after that |
| 17 | Whether every-agent logging becomes an AGENTS.md rule (asked earlier) | Yes |
| 18 | The two defects in OPEN: the sweep channel failing DE-28 on all three products, and VALUE_REJECT on with no VALUE_* terminal. Whether to open a diagnosis of each; a fix to either is `src/` or `config/` and needs a go | The sweep channel now: it feeds directive rules R2 and R7 and, through the episode runner, STOP_RUN_RECLAIM, LEVEL_RESOLUTION and LOADING_PASSIVE (leg 2 Part 3), so it changes what the directive does today as well as capping the one with-side cell. VALUE_REJECT with the VP upgrade, since its value edges come from the volume profile's state (`clustering.py:730-731`) |
| 19 | The ledger's filing direction (2.2): FLOW_ABSORPTION files a confirmed absorption for the side that was absorbed, and LEVEL_RESOLUTION files a hold for the trend it held against. The change, finished and not applied: `BiasLedger.filing_side` (`episodes/ledger.py:346-354`) returns the other side for every FLOW_ABSORPTION verdict and for a LEVEL_RESOLUTION whose last transition is RESOLVED_HOLD; `observe` and the EP confirmation both read the case it names. The test that pins it, through the public `score(side, at)`: a promoted FLOW_ABSORPTION with side LONG raises SHORT by 0.08 and leaves LONG at 0, a RESOLVED_HOLD does the same, and a RESOLVED_BREAK still raises LONG. Two existing tests' FLOW_ABSORPTION events become side SHORT (`tests/episodes/test_ledger.py:72-80`, `:230-252`), which keeps their arithmetic. It's `src/`, so it needs a go | Apply it, decided with D581 on one replay (2.10 row 0) |
