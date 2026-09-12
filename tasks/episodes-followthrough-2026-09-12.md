# Episodes: do they precede action? (follow-up to ledger 8.60)

## STATUS

- **STATUS**: all four delegated calls are taken (ruling 2026-09-12, "the four episode calls are
  delegated to me"). 1 files BREAK_ACCEPT's PROMOTED rows on the opposite side, which is a ledger
  code change and needs a plan; 2, 3, and 4 change nothing
- **LAST UPDATED**: 2026-09-13
- **DONE**:
  - 8.60 census and outcome scoring, `e9e0d761`
  - `scripts/score_episode_followthrough.py` written and run at 15 and 60 min; ledger 8.61 appended,
    `e3a161b8`
  - `scripts/score_ledger_output.py` written and run, the five pre-registered regimes then eight;
    OPEN 1 and 2 taken; ledger 8.62 appended and 8.61's population sentence corrected (sha on the
    next update)
- **NEXT**: write `tasks/ba-fade-plan-2026-09-13.md`, the plan for OPEN 1's code change, with a
  Premises table over `src/booksmart/episodes/ledger.py` (`observe`, `_describe`,
  `EvidenceContribution.side` and every reader of it), `EpisodesTemplate` and
  `load_episodes_config`, the guard test for the template half, and the locked decisions the
  ledger docstrings cite. The plan decides whether the fade is a `LedgerConfig` default or a
  template key; a template key is a `config/` edit that must not reach the mount ahead of the
  image. It carries the `src/` hold question as a premise (OPEN 1 below).
- **DECIDED** (mine, on the measurement in 8.61):
  - OPEN 3: FLOW_ABSORPTION stays as it is. 23 rows precede quiet; a lead for the ledger, not a
    product surface.
  - OPEN 4: the chart EXPIRED layer is deferred until a detector measurably precedes action. A
    reason for not doing work; evidence is the Premises row on the 60 min range table.
  - OPEN 1 and 2 are decided on the ledger's OUTPUT, not on the detector rows: the gate is
    `scripts/score_ledger_output.py` (real ledger, shipped templates), pre-registered with five
    regimes: `shipped`, `ba_off`, `ba_flip`, `la_off` and `ba_flip_la_off`. The regime whose emits
    carry the most with-side excursion wins; a tie keeps shipped. The first run carried exactly
    those five. `ba_flip_promoted`, `la_half` and `ba_flip_la_half` were added after I had read it,
    so they are post hoc, and the gate's answer is read off the five.
  - A minimum inter-burst gap for LOADING_AGGRESSIVE is NOT built: campaigns >= 900 s carry no
    direction at either horizon (93 rows), and the short flurry is the only cell with a range lift.
  - A 3-to-5-close acceptance for BREAK_ACCEPT is NOT built on the stored evidence: rows that took
    longer to promote fade the same as fast ones. A replay could still test it, but the duration
    proxy gives no reason to expect a different sign.
  - Multi-slot passive tracking stays worth building for SAMPLE SIZE only (13 scored rows), not as
    an edge claim.
  - **OPEN 1, BREAK_ACCEPT: its PROMOTED rows are filed on the OPPOSITE side.** Its INVALIDATED
    rows keep their meaning, evidence against the side the detector assigned. Gate run 2026-09-12,
    `python scripts/score_ledger_output.py --horizons 15,60`. At 60 min shipped
    emits carry -0.41 T3 with-side (z -5.1, 453 emits). `ba_flip_promoted` carries -0.00 (z -0.0,
    464), and its BREAK_ACCEPT-confirmed emits +0.41 (z +2.9, 103) against shipped's -0.50 (z
    -3.4, 106). It removes the fade. It does not create an edge on all emits, and the +0.41 is
    largely the same excursion read from the other side (8.62).
  - **How the gate reads.** Over the five, the rule as written picks `ba_flip_la_off`, +0.47 at 60
    min (z +1.9, 43). It is not available: it leaves ES 5 or 6 of its 46 emits, a disarm the
    2026-09-01 ruling "NO product is disarmed" had closed before the rule was written, so the rule
    should have been stated over regimes that keep every product emitting. Its 43 rows are also 39
    BREAK_ACCEPT-confirmed emits, the flipped break again on a tenth of the emits. Of the five,
    only `shipped` and `ba_flip` keep every product emitting (`ba_off` leaves GC at most 5 of the
    emits scored at 15 min, against 38), and between those two the rule picks `ba_flip`: -0.03 at
    60 min (z -0.4, 435) against -0.41, and +0.08 at 15 min (z +1.8, 471) against -0.04. That is
    not a tie, so shipped is not kept. `ba_off` scores below `ba_flip` at both horizons in any case.
  - **`ba_flip_promoted` is taken over `ba_flip`, on reasons the gate does not score.** The two
    tie: -0.00 against -0.03 at 60 min, +0.07 against +0.08 at 15, BREAK_ACCEPT-confirmed +0.41 (z
    +2.9, 103) against +0.47 (z +2.7, 76). The variant moves only the rows 8.61 measured, which
    scored PROMOTED rows alone, so nothing measured says a failed break means the opposite of what
    the detector was built to mean; and it emits 514 against 483, the direction of the 2026-09-01
    ruling's under-emission question.
  - **OPEN 2, LOADING_AGGRESSIVE: it keeps filing a side.** The activity-flag re-type is `la_off`,
    which leaves ES 3 or 4 of 46 emits. A halved weight is worse than shipped at 60 min (-0.51, z
    -4.8, 220) and, on top of `ba_flip`, cuts the emits from 483 to 200 at the same statistic
    (-0.00 against -0.03). The side stays as the conviction ES emits on, not as a direction: under
    `ba_flip_promoted` its confirmed emits are d_mfe -0.11, d_mae +0.00 on 343 at 60 min. Its
    weight is step 4's question.
- **OPEN**:
  1. `src/` hold. `tasks/bar-source-label-flip-2026-09-10.md:243-245` records an orphaned hold from
     `bias-ledger-accumulator` with no release condition, and the mech-calendar branch is still held
     behind it (`tasks/deploy-2026-09-12-live-gap.md:7-8`). Against it: peers landed 25 `src/`
     commits on 09-10 and 09-11, a deploy ran from `main` on 09-12 (`4bff57c6`), and the protocol
     it came from is a deploy-capture freeze (`tasks/todo.md:1615-1621`). Blocks landing the flip,
     not planning it; the plan settles it with `ListAgents` and the register.
  2. Whether the fade holds forward. It was chosen on the rows whose fade suggested it; re-run the
     scorer with `--since` set to the deploy once a week of rows has resolved.

## Premises

| claim | label | evidence | date |
|---|---|---|---|
| At 60 min no PROMOTED type's realised range differs from its +/-60 min neighbourhood by more than 0.05 T3 | measured | `python scripts/score_episode_followthrough.py --horizons 15,60`, "by type" table at 60 min | 2026-09-12 |
| BREAK_ACCEPT MFE -0.21 / MAE +0.20 T3 at 60 min on 586 rows, same sign on every product, regime and session with 20 rows | measured | same run, the three 60 min split tables | 2026-09-12 |
| LOADING_AGGRESSIVE rows with duration >= 900 s show no side at 15 or 60 min (93 to 100 rows) | measured | same run, "open-to-promote duration" tables | 2026-09-12 |
| Therefore a minimum inter-burst gap would not add direction | inference from the row above | duration is a proxy for gap; the replay would be the direct test | 2026-09-12 |
| BREAK_ACCEPT rows promoted in < 60 s and in < 300 s fade equally (-0.18/+0.18, -0.23/+0.21) | measured | same run | 2026-09-12 |
| Therefore a slower acceptance is not supported by stored rows | inference from the row above | duration is not a close count; a replay is the direct test | 2026-09-12 |
| STOP_RUN_RECLAIM range +0.50, MFE +0.39 at 15 min | measured, 16 rows | same run | 2026-09-12 |
| The scorer's control drops incomplete windows on both sides symmetrically | mechanism | `scripts/score_episode_followthrough.py`, `control_samples` and `score_all` both test `_window_complete` | 2026-09-12 |
| A ledger evaluation with nothing newly filed cannot emit, so evaluating a dropped event's side keeps the anchor cadence without inflating the emit set | mechanism | `src/booksmart/episodes/ledger.py` `emission_check` (`emit` needs `conviction_met` and `fresh.at > spent`); conviction only rises in `observe`, and `_fresh_confirmation` returns the newest positive, which was spent at its own evaluation if the threshold was met then | 2026-09-12 |
| A zero ledger weight is refused by config, so "zero" has to be modelled as never filed | mechanism | `ledger.py` `LedgerConfig.__post_init__` raises on a weight <= 0; `_fresh_confirmation` keeps `c.weight > 0` as positives and `c.weight < 0` as against | 2026-09-12 |
| Shipped ledger config per product is the template's `episodes:` block over the dataclass defaults: thresholds GC 0.36, ES 0.40, NQ 0.32, half-life 3600 s, no weight overrides | measured | `config/templates/{gc-default,es-draft,nq-draft}.yaml` `episodes:` blocks; `booksmart.config.load_episodes_config` | 2026-09-12 |
| Shipped ledger emits carry -0.41 T3 with-side at 60 min (z -5.1, 453 of 496 scored) and -0.04 at 15 min (z -0.8, 484) | measured | `python scripts/score_ledger_output.py --horizons 15,60`, "with-side, all emits" lines | 2026-09-12 |
| `ba_flip_promoted` emits carry -0.00 at 60 min (z -0.0, 464 of 514) and +0.07 at 15 min (z +1.6, 501); its BREAK_ACCEPT-confirmed emits +0.41 (z +2.9, 103) and +0.11 (z +1.5, 111) | measured | same run | 2026-09-12 |
| `ba_flip`, `ba_flip_promoted` and `ba_flip_la_half` are within 0.06 T3 and 0.7 z of each other on both with-side statistics at both horizons | measured | same run | 2026-09-12 |
| Under `la_off`, 42 of the 45 emits scored at 15 min sit in GC and NQ cells, so ES has 3 or 4 of 46; shipped scores 388 ES emits at 15 min | measured | same run, "by product and side" at 15 min for `la_off` and `shipped` | 2026-09-12 |
| `la_half` carries -0.51 at 60 min (z -4.8, 220); `ba_flip_la_half` -0.00 (z -0.0, 191 of 200) | measured | same run | 2026-09-12 |
| Under `ba_flip_promoted`, LOADING_AGGRESSIVE-confirmed emits are d_mfe -0.11, d_mae +0.00 on 343 at 60 min | measured | same run, "by confirming type" | 2026-09-12 |
| A regime that takes a product to near-zero emits is not an available choice | observed, a ruling | `tasks/operator-rulings.md:3568-3590` | 2026-09-13 |
| With-side excursion on the opposite side at the same instant is exactly the negative of the original's, so a flipped emit set scores as the mirror of the same instants | mechanism | `scripts/score_episode_followthrough.py` `excursions` (MAE is the favourable excursion of the other side) and `control_samples` (both sides scored at every minute) | 2026-09-13 |
| No `LedgerConfig` field files a contribution on a side other than the event's, so the fade is a code change | mechanism | `ledger.py` `observe` keys `_prune`, `_case` and `_unreported` on `event.side`; `LedgerConfig` fields are the five priors, six weights, the session cap, and two breakers | 2026-09-13 |
| Peers landed `src/` commits after the orphaned hold was recorded, and a deploy ran from `main` since | measured | `git log --since=2026-09-10 -- src/` (25 commits to `b0fe5b41`, 09-11 06:31); `tasks/deploy-2026-09-12-live-gap.md:5` | 2026-09-13 |
| The first scorer run carried exactly the five pre-registered regimes; the other three first appear in the second run, three minutes later | observed | scratchpad captures `ledger_output.md` (five regime lines) and `ledger_output2.md` (eight), written 21:22 and 21:25 host time | 2026-09-13 |
| Under `ba_flip_la_off` the four GC and NQ cells hold 40 of the 45 emits scored at 15 min and 39 of 43 at 60 min, so ES has 5 or 6 of 46 | measured | same run, "by product and side" for `ba_flip_la_off` (`ledger_output3.md:192-197`, `:412-417`) | 2026-09-13 |
| Under `ba_off` the shown cells hold 287 of the 292 emits scored at 15 min (ES 280, NQ SHORT 7), so GC has at most 5, against 38 under `shipped` | measured | same run (`ledger_output3.md:54-58`, `:25-32`) | 2026-09-13 |
| `ba_flip` carries -0.03 at 60 min (z -0.4, 435) and +0.08 at 15 min (z +1.8, 471); `ba_off` -0.28 (z -2.7, 273) and +0.04 (z +0.7, 292) | measured | same run | 2026-09-13 |
| 8.61's follow-through scored PROMOTED rows only, out of 3,674 rows of every verdict | mechanism | `scripts/score_episode_followthrough.py:133` skips every other verdict; the run's header line reads `episodes: 3674, PROMOTED only are scored` | 2026-09-13 |
| Shipped and `ba_flip_promoted` emits both precede 0.11 T3 less range than their neighbourhood at 60 min (z -2.7 on 453 and 464) | measured | same run, "all emits" tables at 60 min | 2026-09-13 |

## Steps as originally proposed (2026-09-11) and their state

1. Follow-through metric. DONE, refutes 3.1 and 3.2 below.
2. Replay harness over `public.trades` through the real detectors, shaped like
   `scripts/replay_absorption_offline.py`. Not started. Still the instrument for STOP_RUN_RECLAIM's
   sample and for any acceptance sweep the operator still wants.
3. Definition changes: 3.1 inter-burst gap REFUTED; 3.2 longer acceptance NOT SUPPORTED; 3.3
   multi-slot passive still justified for sample size.
4. Ledger weight sweep with `scripts/replay_ledger.py`. Runs after OPEN 1 and 2 are decided.
