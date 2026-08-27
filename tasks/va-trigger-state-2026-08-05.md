# Value-area fade trigger, state at 2026-08-05

Supersedes the S1 rows of `tasks/resume-state-2026-08-03.md`, which is stale: it predates both
commits below and still describes S1-B as an in-flight workflow.

Every fact here was established with a command in the session that wrote it. Re-verify anyway.
Another session shares this working tree with no branches, so nothing warns you about a collision.

## Where the build actually is

**THE COUNCIL HAS RUN AND THE VERDICT IS FIX-FIRST. There is an open blocker. Read
"The width floor is a bin count" below before doing anything with this build.**

| | |
|---|---|
| HEAD of this build | `5b8bc58`, PUSHED to `origin/main` |
| Build range | `351aa4d..5b8bc58` |
| Phase 1 (implementation) | closed |
| Phase 2 (pins) | closed |
| Phase 3 (review) | per-phase reviews DONE, council DONE (FIX-FIRST), **council fix round landed in `5b8bc58`** |
| Phase 4 (deploy + measure) | **NOT DEPLOYED.** Three independent blockers, all outside this sprint, listed below |

Commits, newest first:

- `9fbf0a0` the fix round for the two per-phase reviews: the width floor, the orchestrator-seam pin,
  the harness corpus, and a set of record corrections.
- `14ecd44` the maturity gate (settled profile must span one `event_freshness_s` window).
- `b326a9c` the first council's corrections; deletes the `beyond` guard as subsumed.
- `c4d0148` `tasks/fuzz_eviction.py`, the measurement harness.
- `faac7ba` the retrace floor.
- `1221716` splits `entry_reference` from the Q1 anchor. Operator ruling 2, below.
- `fbdd334` phase-review fix round. A blocker plus two unpinned claims, all inside the owned files.
- `cb683fb` closes spec Q1: the fade anchors and stops on its excursion extreme.
- `0368ae7` (2026-08-04) Phase 1b/1c, which parked Q1 as a recorded divergence.
- `fe20cbf`, `a7f86e2` Phase 1a and its review fixes.

Suite at `9fbf0a0`: 5210 passed / 27 skipped / 0 failed. `ruff check` clean on every touched file.

**Everything below this line is a dated record, section by section, and some of it was written
before a later section corrected it.** Where two sections disagree, the later one and this table
win. That is not tidy, and it is deliberate: the corrections are the most useful thing in this
document, and folding them into the original claims would hide how each one was found.

## Deploy: attempted, not done, and why. 2026-08-06

The operator authorized push and deploy. **Push is done** (`351aa4d..5b8bc58`, 53 commits,
fast-forward, no `.env` file in any of them). **Deploy is not**, on three blockers that are each
sufficient on their own and none of which this sprint can clear.

**1. The Docker engine is wedged.** Every API route returns 500:

```
$ docker ps
request returned 500 Internal Server Error for API route and version
http://%2F%2F.%2Fpipe%2FdockerDesktopLinuxEngine/v1.55/containers/json
$ docker version / docker info      same 500; `docker version` hung past 120s
```

The recorded recovery is `wsl --shutdown` then `docker restart booksmart-caddy-1`. That kills every
running production container. Not done unilaterally while the operator is away from the desk: it is
an outward-facing action on a live trading system, and the reason for the wedge (Windows-side memory
pressure) is not something this session can confirm is gone.

**2. The tracked working tree is dirty, and `deploy.ps1` refuses.** The gate is
`scripts/deploy.ps1:437-441`: `git status --porcelain --untracked-files=no`, exit 1 without
`-Force`. Dirty right now: `AGENTS.md`, `docker-compose.yml`, `docs/frontend-v2-sprint-state.md`,
`docs/signal-lab-research-sprint.md`, `docs/work-inventory.md`. All five belong to the concurrent
session sharing this tree. Passing `-Force` is not the answer: it tags the image `<sha>-dirty`
precisely because the built image would not correspond to any commit.

**3. And the dirty compose file is the one that must not ship yet.** The uncommitted
`docker-compose.yml` adds `AI_SPECIALIST_ENABLED: "false"` to all three product services. Its own
comment says what that costs:

> SAFE ONLY in the same window as the image rebuild AND alembic migration 0028: on the 2026-07-31
> image this line reproduces that outage exactly.

The outage it names is the zero-signal window from 2026-07-30 14:50Z, all three products. A deploy
from this tree ships that line. **This is the mech sprint's change to sequence, not this one's.**

~~`scripts/deploy.ps1` is in any case refused by this session's permission layer, so the deploy
command itself belongs to the operator.~~ ❌ **Stale, corrected 2026-08-20.** The operator ruled on
2026-08-16 that `deploy.ps1` is ours to run when a task calls for it
(`tasks/operator-rulings.md:380`). The preconditions below are unaffected and every one of them still
has to be met first; what changes is only who types the command. What is needed before running it:

1. Recover Docker (`wsl --shutdown`, then restart Docker Desktop, then
   `docker restart booksmart-caddy-1` for the stale port proxy).
2. Decide the mech sprint's compose change: commit it together with the image rebuild and migration
   0028, or revert it out of the tree. Either way it must stop being uncommitted.
3. Then `scripts/deploy.ps1` on a clean tree at `5b8bc58` or later.

None of that is required for THIS build to be correct. Everything in `351aa4d..5b8bc58` strictly
REMOVES candidates from a trigger that already shipped ungated, so shipping late is the safe
direction of the error.

## The blocker: the width floor is a bin count, not a width

The council executed this against `9fbf0a0` and I reproduced it before acting.

`entry_anchor_max_ticks * tick` **is exactly one volume-profile bin**, and the identity is
structural, not a coincidence of magnitude:

- `construction_params_for_product` raises unless `level_grid_ticks == entry_anchor_max_ticks`
  (`construction.py:207`).
- `main.py:2576` passes `level_grid_ticks=heatmap_config.cluster_ticks`.
- `tracker.py:77` builds the profile with `bin_size = cluster_ticks * tick_size`.

So in every configuration that starts, `bin_size == floor`: ES 4.00, GC 2.00, NQ 15.00. The floor
says "the value area spans at least one bin", which means **at least two occupied bins**, and
nothing else. Measured through the real tracker, engine, menu and `AIOrchestrator._recipe_stops` at
the production ES bin:

```
[ES] bin_size 4.0  floor 4.0  identical=True
     VA [5300.0, 5304.0]  width 4.0  total_volume 3  prints 3  bins_in_va 2
     OFFERED conf=0.0625 dir=LONG required_stop=5299.0
     _recipe_stops LONG -> (5299.0,)
```

Three one-lot prints clear both floors and hand a live stop to `plan_trade_geometry`, where recipe
stops outrank every structural and ATR stop.

**And the stated rationale was false.** This document and the `9fbf0a0` commit message said the
width floor "catches a band that has had no participation". Width measures DISPERSION. Because
`compute_value_area` expands over the sorted bin LIST rather than over contiguous prices, a sparse
gappy profile is wide *because* it is sparse: two prints 195 points apart give NQ a 195-wide value
area on two contracts. Width is anti-correlated with participation in exactly the cases that matter.

What the floor does do, and it is worth keeping: it removes the single-bin case, which is the
zero-width band a session reset leaves behind. It is a pure `return`, so it only ever removes
candidates. That is why the council ruled FIX-FIRST rather than DO-NOT-SHIP: the parent commit
`5620805` carried this fade with NEITHER floor, so every commit here strictly reduces what reaches
the live seam.

The gap is pinned executably in `test_two_occupied_bins_reach_the_live_stop_seam`, which asserts the
defect still exists and is written to go RED when it is closed.

### The decision this needs, which is the operator's

Closing it needs a participation quantity **per value area**, and the producer publishes none.
Measured 2026-08-05 against the live plant, which was reachable this time. Method and controls are
in the next section.

| candidate | published today? | verdict |
|---|---|---|
| **`K_total`, occupied bins in the WHOLE profile** | no, but it is `len(self._bins)` | **RECOMMENDED.** Bounds the estimator directly and caught all four degenerates actually seen in production |
| occupied-bin count INSIDE the VA (`K_in_VA`) | no | **REJECTED, and this reverses my earlier recommendation.** It cannot discriminate: measured below |
| print count | no, and not producible | **REJECTED.** The tracker has no trade counter at all, and `seed_bar` says in its own docstring that it seeds "without distorting trade counts". A print floor reads zero through every startup recovery and fails closed for the whole warm-up |
| `total_volume` | yes | a sharper OUTAGE detector than `K_total`, but it does not bound the estimator: volume can be enormous with every contract at one price. Secondary at best, see below |
| elapsed span | yes, in use | already shipped as floor 1, and it WORKS: it mutes the first eleven minutes of live tape. It gates time, not bin count, so it caught none of the four production degenerates |
| value-area width | yes, in use | already shipped as floor 2; measures dispersion, not participation |

**Why the floor belongs on the SAMPLE, not on the ESTIMATE.** `K_in_VA` is small both for a
degenerate stub and for a genuine tight balance area, so it cannot separate them. The two extremes
in the stored snapshots are one apart:

```
ES 2026-07-21   K_total=18  K_in_VA=4  volume=236,149   genuine tight balance, worth fading
NQ 2026-07-24   K_total=3   K_in_VA=2  volume=3,276     degenerate stub, must not be faded
```

Four against two does not separate those. Eighteen against three does.

**Recommended values, per product, because the grid is per product.** The bin is
`cluster_ticks * tick`: ES 4.00, GC 2.00, NQ 15.00. All three resolve a normal day's range into a
different number of bins, so one constant cannot serve all three. Median settled `K_total` over the
stored snapshots is ES 19, GC 43, NQ 38.

| product | floor | cost, bars of tape to clear (p50 / p90) | share of currently-allowed minutes removed | as a share of median settled K |
|---|---|---|---|---|
| ES | `K_total >= 5` | 26 / 147 | 3.71% | 26% |
| GC | `K_total >= 8` | 22 / 132 | 3.21% | 19% |
| NQ | `K_total >= 6` | 17 / 71 | 2.14% | 16% |

The four degenerate settled profiles actually observed in production had `K_total` of 3, 3, 5 and 5.
All four are excluded by this set. The p50 cost is 17 to 26 minutes of tape, which is under half of
the classic 60 minute initial balance, so the floor is doctrinally cheap: Market Profile does not
consider value readable before the initial balance completes anyway, and this repo already encodes
half of that rule for the DEVELOPING band at `developing_min_coverage_minutes = 30`.

**Where to put it.** At the producer, in the same place `developing_min_coverage_minutes = 30`
already gates the DEVELOPING value area (`indicators/volume_profile/config.py:25`, enforced at
`tracker.py:410` by returning None). Doing it there makes the boundary publish `None`, which fails
closed for every consumer at once down a path already pinned by
`test_null_value_area_publishes_none_and_forgets_state`, and it also closes the separate leak below
where the degenerate boundary reaches the Tier-C magnets, the Telegram key-levels formatter and the
prompt builder. A floor in `construction.py` would close the fade and leave those three open.

**Why NOT a volume floor as well.** All four production degenerates were feed outages, not thin
markets: ES 2026-07-24 stored `K=3` volume 8,003 while the tape for that session holds `K=15` and
802,914 contracts over 277 bars. Volume detects that more sharply than `K_total` does, but the
outage is an upstream defect and belongs upstream; a second signal-side floor would double the
muting on healthy sessions while leaving the actual fault in place. `K_total` already excluded all
four. If the operator wants a belt-and-braces net anyway, `volume >= 5000` costs ES 23 bars, GC 134
and NQ 39, and GC is the one it punishes.

**What the outcome data can and cannot settle.** It cannot settle the number, and it says so
clearly. Segmenting the 408 fade trades with a healthy prior session by the size of the profile that
produced the band gives GC `K 16-30` at 17.8% (95% 9.3 to 31.3) against GC `K>30` at 44.6% (37.7 to
51.8), but ES runs the OTHER WAY, `K 16-30` at 45.8% against `K>30` at 20.0% on n=5. Directions
disagree across products, the arms are confounded with date and regime rather than with sample size,
and the fade has no measurable edge to preserve in the first place (`+5.4` points, 95% interval
`-3.8` to `+14.5`). Reading a threshold off that split would be the chance-survivor mistake. The
recommendation above rests on the estimator argument and the growth curves, not on outcomes.

## A defect I reported against floor 1, and the control that REFUTED it

Recorded because the refutation is the useful part, and because the wrong version was reported to
the operator before the control was run.

**The claim.** Floor 1 is `started - ended >= params.event_freshness_s`, 660 seconds of coverage
span, meaning "this profile has been accumulating for eleven minutes". CME breaks 17:00 to 18:00 ET
and `main.py:3889` resets the session at the START of that break. Replaying `minute_bars` showed the
first bar of most sessions sitting INSIDE the break (ES 15 of 21, GC 59 of 78, NQ 18 of 24), with
real volume and a 61 minute gap to the next bar. On that evidence `coverage_start` is set an hour
early, the 660 seconds is satisfied at the reopen, and floor 1 clears at bar 2 on a two-bin profile.

**The control, and it refutes the claim.** The tracker consumes `TradeEvent`s, not bars. Against the
`trades` table restricted to `source='live'`, trades per UTC hour around the break:

```
          h20          h21 (THE BREAK)          h22
ES     172,043                      0        62,089
GC      25,815                      3        28,070
NQ     117,313                      0        56,178
```

Zero, flanked by six-figure neighbours, so the persister was demonstrably running through the
window. The first trade of a session lands inside the break in **1 session of 67**. The live feed
delivers nothing during the break, `coverage_start` is set at the reopen, and floor 1 clears at bar
12, which is the eleven minutes it claims. **Floor 1 works. There is nothing to patch.**

**Why the replay said otherwise.** `minute_bars` is dominated by history-plant backfill (89,524
`source='history'` rows against 35,672 `source='live'` since 2026-06-20), and the history plant
carries the settlement print while the live tape does not. Seeding a replay from `minute_bars`
therefore feeds the tracker a bar production never sees. This is the same premise trap as the
recorded one about `minute_bar` backfill masking bridge outages: **a bar table is not a record of
what the live feed delivered.** Filter on `source` before any replay claims to reconstruct the live
path.

Unexplained and left alone: 20 break-hour rows in `minute_bars` carry `source='live'`, which cannot
be built from 3 live trades. The bar writer's stamping is a separate question and does not bear on
the tracker, which reads trades.

**What survives.** The K-floor recommendation above is unaffected: it was keyed on bars seeded, and
the spurious break bar is one bar contributing one bin. Its cost is now readable as marginal cost
beyond the eleven minutes floor 1 already mutes, which is 6 to 15 bars at the median (ES 26, GC 22,
NQ 17, less 11). Floor 1 also would not have caught the four production degenerates: those were
outage sessions with hours of elapsed span and 3 to 5 occupied bins. Time and bin count are
different quantities, and the fade needs both.

## How the above was measured, and the controls that make it readable

Three controls, because two earlier keyings of the same question were wrong and both looked fine.

1. **The recompute reproduces the producer.** Running the production `compute_value_area` over the
   stored `price_buckets` reproduces the VAH/VAL the producer itself stored, **50 of 50 snapshots,
   exactly**. Without this the shape analysis is unreadable.
2. **The replay reproduces the producer.** Replaying front-month minute bars through the real
   `VolumeProfileTracker.seed_bar` at the production bin size reproduces the producer's own
   end-of-session profile exactly on the 9 sessions where both sides have a complete tape. The
   reconstruction therefore resolves through production code, not an approximation of my own.
3. **The keying was wrong twice, and the tell was a constant.** Cost was first keyed on minutes
   since the 17:00 ET reset: every row read 61, which was the maintenance break, not the floor.
   Re-keying on `span_s` did not move it, which is what exposed the history-plant settlement print
   in the replay input. The readable key is **bars actually seeded**, which is outage-immune: a
   session missing half its tape reaches N bars late instead of pretending it arrived on time.
4. **The replay input was not the live path, and control 2 did not catch that.** Control 2 proves
   the replay reproduces the producer GIVEN the same bars; it says nothing about whether production
   ever receives those bars. `minute_bars` pools history backfill with live, and only the `source`
   column separates them. That gap produced a reported defect that the trade-level control then
   refuted, written up in the section above.

Sample: 186 sessions replayed, 123 of them healthy (>= 1,200 of the ~1,380 minute bars present),
being ES 21 of 40, GC 78 of 106, NQ 24 of 40. Healthy-only is load bearing for the outcome split,
since half of ES prior sessions are outages and an outage has a small K for a reason that has
nothing to do with thin value.

DB route, for whoever repeats this: ~~`docker compose exec` is refused by the permission layer~~
❌ **it is not, corrected 2026-08-20**, and this line was actively sending readers the long way round.
The short route runs and returns rows:
`docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "..."`.
Note the database is `booksmart`; naming `booksmart_data` as the *database* fails and reads like a
permission block, which is one of the ways this label kept surviving. ⚠️ **The second half is right
about the symptom and wrong about the cause, corrected 2026-08-20, D323.** `booksmart-timescaledb-1`
does have `PortBindings={}` and host 5432 is closed, verified today. But it was **not** "created
before the compose `ports:` line": that line dates from the initial commit `a8bfc43` on 2026-07-09
and this container was created 2026-08-14, five weeks later. The real cause is
`deploy/docker-compose.caddy.yml:32-33`, which clears the mapping with `ports: !reset []` as a
deliberate production security boundary. **The difference matters because the stale reason implies a
recreate would republish the port, and it would not**, on any deploy that includes the overlay. The
throwaway container below therefore remains the right answer for anything that needs a session the
running stack does not own, and it touches nothing running:
`docker run --rm --network booksmart_default -e PGPASSWORD=booksmart_dev timescale/timescaledb:2.26.1-pg16 psql -h timescaledb -U booksmart -d booksmart`

## The council's surviving mutation, run down: one refuted, one real and now pinned

The council reported one mutation surviving the full suite, at `construction.py:911` in `9fbf0a0`.
Two different lines were candidates for that citation and both were tested rather than reasoned
about.

**Refuted.** `entry_reference=live_reference` in the fade's own `_finalize_candidate` call. Mutated
to `entry_reference=anchor` and the whole suite run: `1 failed, 2736 passed`, killed by
`test_short_fade_is_not_offered_a_target_behind_its_entry`. That pin already existed. The line
number in `9fbf0a0` was 907, not 911.

**Confirmed.** `entry_ref = anchor if entry_reference is None else entry_reference`, which IS line
911 in `9fbf0a0`. It is the default every producer except the fade takes, and it was added by
`1221716` when this sprint split `entry_reference` off the anchor. Mutated to `stop_reference` it
survives 1,715 signals and ai tests.

It is not an equivalent mutant. `stop_reference` differs from the anchor in exactly one other place,
the S3 trap reversal, and the difference is observable:

```
S3 LONG, anchor 3999.0, break extreme 3997.0, Tier-C magnet at 3998.0
shipped   entry_ref 3999.0  target_suggestions (4010.0,)
mutated   entry_ref 3997.0  target_suggestions (3998.0, 4010.0)
```

3998.0 is BELOW a LONG entered at 3999.0. The mutant hands the trade a target it loses money
reaching. Pinned by `test_s3_entry_reference_is_the_anchor_not_the_break_extreme` in
`tests/signals/test_signal_construction.py`, next to the `stop_reference` pin it should always have
had a companion to. Shown green, mutated red, reverted green.

The lesson worth carrying: `test_s3_stop_reference_is_break_extreme_not_anchor` pinned the field
that MOVED and left the field it moved away from unpinned. A split creates two obligations.

## Minor, recorded not fixed: P4 scans the void from `entry_reference`, and the argument for it rests on a producer invariant

Moved out of a 22-line comment in `signals/construction.py` under the comment budget (D429). The
code is unchanged; only its justification lives here now.

Two families reach the P4 void scan with `entry_reference != stop_reference`: the Q1 fade (entry
live, stop the excursion extreme) and S3 (entry the anchor, stop `break_extreme_price`). Scanning
from `entry_reference` rather than from `stop_reference` lengthens the scanned segment, so the
question is whether the extra length can move `max`.

**It cannot whenever the stop is beyond its own reference, and the guard above the scan already
forces that.** The line is reached only with `stop_status == "PASS"`, since H6 FAIL returned -1.0
and SKIPPED returned None. PASS means `stop` is at least one buffer beyond `stop_reference`, so for
a SHORT every added interval has `upper < stop_reference` and therefore `upper + buffer <= required`
already. Mirrored for a LONG.

**That premise is the load-bearing one, and an earlier version of the comment argued from a
different one that is false.** It said "the added intervals sit inside the retrace", which does not
hold in general: an added interval can straddle below the live reference. It also claimed no test
could pin the choice, which is false. This review built an S3 context where the two scans diverge,
`-0.5` against `0.0`.

⚠️ **So the choice is unreachable in PRODUCTION only, and by a producer invariant this module does
not check.** `level_reaction` seeds `break_extreme_price` at the BREAK_TEST transition
(`level_reaction.py:1040`) and extends it monotonically outward (`:715-718`) while `role` is never
refreshed, and `construction.py`'s S3 normalization does not validate that side. **Break that
invariant and this argument goes silently wrong with no test failing**, which is why it is recorded
rather than left to be re-derived from the code.

## Minor, recorded not fixed: the floor is frozen at startup and the bin is not

The width floor is `entry_anchor_max_ticks * tick`, and the section above shows that equals the
volume-profile bin size. That identity is enforced ONCE, at startup:
`construction_params_for_product` raises unless `level_grid_ticks == entry_anchor_max_ticks`
(`construction.py:207`), and `main.py:2576` builds the params from
`heatmap_config.cluster_ticks` a single time.

The bin, however, is mutable at runtime. `main.py:2879` wires
`on_key_level_bucket_ticks_update=heatmap.set_cluster_ticks` into the Telegram bot, and an inbound
message on the Key Levels thread reaches it at `telegram/bot.py:490-491`.
`heatmap.set_cluster_ticks` (`heatmap.py:342-349`) then calls
`self._volume_profile.set_bin_size(new_ticks * tick_size)`. Nothing re-derives
`ConstructionParams`, and nothing can: they are frozen for the process.

So after one such message the floor and the bin are no longer the same number. Raising the bucket
makes the floor SMALLER than one bin, at which point the floor stops removing even the single-bin
case; lowering it makes the floor larger than one bin, which is the only configuration in which
the floor means more than "two occupied bins".

Not fixed here, and deliberately so. It is a consequence of the participation-quantity decision
above, not a separate defect: if the floor moves to the producer, where the bin lives, the two
cannot drift apart at all. Fixing it in `construction.py` first would mean plumbing a live bin
size through the params, which is the wrong shape and would have to be undone. Recorded so that a
key-levels bucket change is not later diagnosed as the fade behaving randomly.

## The fade's own edge study says it does not beat a coin flip

`docs/trader-manual/findings/value-area-fade-2026-08-05.md`, added by commits `9d31b3e` and
`d2ed905` which are INSIDE this build's range, measures the fade against a random entry taken on the
same product on the same day:

> **The value-area fade does not beat a coin-flip entry taken on the same day.**
> All: 62 product-days, 355 trades, excess **+5.4 points**, 95% interval **-3.8 to +14.5**.

Every per-product, per-side interval covers zero.

**This document previously asserted that the fuzz harness "is the only measurement that exists".
That was false, and the study is in this build's own commit range.** The council caught it as a
composition failure: each commit is individually defensible and the composition is not, which is
precisely what per-phase review cannot see.

It does not change the ship decision, because everything here strictly REMOVES candidates from a
trigger that already shipped ungated. It does change what the sprint is: geometry work on a trigger
whose measured edge is indistinguishable from zero. **The operator should read that study before
authorizing any work that makes this trigger fire more.**

Owned by this build and by nothing else: `src/booksmart/ai/context_engine.py`,
`src/booksmart/signals/construction.py`, `tests/ai/test_context_engine_excursion_onset.py`,
`tests/signals/test_value_area_fade_candidates.py`. `orchestrator.py`, `config.py` and
`mech_directive.py` belong to the mechanization sprint. A finding that reaches them is a STOP.

## What Q1's closure actually did

`context_engine` publishes three additive `volume_profile` keys: `excursion_started_at` (the D1
onset), `excursion_extreme` (the run's running extreme, high above VAH and low below VAL), and
`excursion_side`. Seeded at onset, moved only away from value, carried through a price-unknown
slot, cleared on re-entry, re-seeded on a side flip. `session_high` / `session_low` are NOT this
quantity: they are session-scoped and survive a re-entry, which is exactly what makes them wrong.

`construction._collect_value_edge_candidates` anchors and stops on that extreme, and fails closed
on absent, null, non-numeric, wrong-provenance or no-longer-beyond-its-boundary.

The blocker `fbdd334` fixed, worth carrying because the shape recurs: **a boundary test is not a
provenance test.** Asking "is this number outside the boundary" cannot answer "which side's run
produced it". Hold state through a dark tick slot (26 to 32% of ES/NQ slots) while the settled VA
jumps past the carried extreme, and an above-side poke high of 5310.0 is genuinely below a VAL of
5312.0, so a LONG anchored and stopped on the high of an unrelated short-side excursion, PASS on
both recipe and stop. The producer had the side and was not publishing it.

## Operator rulings, 2026-08-05

**Ruling 1, on item 1 below: accepted, and the waiver is retired.** Verbatim: "I'll go with your
recommendation, you're right that a 1 tick stop is nonsense." So the live-path change to emitted
stops and targets is accepted on its merits, and the build routes to the **two-model council at
`max` before any deploy**, replacing the build sheet's waived per-phase review. That council is also
the sprint-end council the operator asked for, so it is one gate, not two.

**Ruling 2, on item 3 below: fix it, route left to me.** Verbatim: "lets fix this, I need it to be
robust, investigate the best route to take and implement the recommended." Landed as `1221716`.

What the investigation found, since the answer decided the fix. Q1's ruling text reasons ONLY about
`_select_recipe`'s reach filter and the H5 topology rule, and §3.2 scopes `anchor_price` to exactly
those. It does not rule the two other jobs `anchor_price` was carrying by accident, because every
producer had `anchor == live` until Q1:

- **Targets.** §1.5 says `_usable_magnets` filters "strictly beyond entry", and `_assess_targets`
  already recomputes from the DECLARED entry post-parse. Only the menu-time suggestion list was
  sourced from the anchor. Measured on the ES fixture: a SHORT fade at 5302.0 with its poke high at
  5308.0 was offered `(5305.0, 5302.0, 5300.0, 5295.0, 5290.0)`, the first two at or behind entry.
- **The H7 / P3 void segment.** Moved with the anchor too, and this one is subtler: it is **inert
  wherever it matters.** Once the stop is behind the extreme (H6 PASS) it already clears every
  interval below it, so the wider segment only ever adds intervals the stop has cleared, changing
  neither H7's status nor P3's `required`. It is observable only when the stop is NOT behind its
  anchor, where H6 has already failed. Fixed anyway, because that inertness is a coincidence of H6
  and the anchor sharing a reference, and Q1 is precisely the kind of change that breaks such a
  coincidence silently.

The route chosen over the two alternatives: a third field, `entry_reference`, defaulting to the
anchor. Rejected reverting the anchor to live (re-opens a closed ruling) and the broad reading (the
operator's stated problem). The default is what makes it surgical: every other producer was already
passing its anchor into `_menu_suggestions`, so those candidates are byte-identical, and only the
fade names the field. Three pins, red first, all killed by the single mutation
`entry_reference=anchor`.

## Open, and NOT for an agent to decide

1. **The sheet's blast-radius premise is dead.** RULED, see ruling 1 above. Phase 3 waives council
   review because this is
   "a shadow-only candidate source plus one additive ctx key". `eec89f9` (2026-08-04) ended that:
   `_recipe_stops` reads `required_stop` off EVERY offered candidate, selected or not, ranked ahead
   of all structural and ATR stops, and `_apply_mechanical_geometry` is unconditional on every
   directional signal and not gated on construction mode. So this build changes live emitted stops
   and targets on all three products including GC, which the sheet excludes. Measured against the
   parent on one ES fixture: stop 5302.25 to 5308.25, `risk_ticks` 1.0 to 25.0, and LOW
   `stop_cap_exceeded` False to True. Consequence for the record: offered-but-unselectable is NOT
   inert, because an unselectable fade still injects its `required_stop` into live geometry.
2. **Q1 anchor-reach collision.** `_select_recipe` filters `|entry - anchor| <=
   entry_anchor_max_ticks * tick` (ES 16, GC 20, NQ 60) BEFORE the topology rule Q1 was reasoned
   from, so a fade retraced past that reach is offered and then filtered to `H5_NO_RECIPE`. Verified
   through the production path: entry 5302.0 against anchor 5308.0 is 24 ticks and yields
   `H5_NO_RECIPE`; at 5304.0 it PASSes. The state is absorbing, not transient: the extreme is
   monotone within a run, so once the retrace exceeds the reach the candidate stays unselectable
   until a new extreme or the 660s onset clock expires. Fixable only by a reach change (doctrine)
   or by splitting `anchor_price` from `stop_reference` (re-opens a closed ruling). Pinned as
   `test_retrace_beyond_the_anchor_reach_cannot_be_selected`, not worked around.
3. **Does Q1's anchor redefinition govern target sourcing and the H7 void segment?** RULED and
   CLOSED by ruling 2 above: no to both, and `1221716` names `entry_reference` apart from the
   anchor so neither can move with it again.
4. ~~**`context_payload` capture is dark** on all three products since the 2026-07-30 14:50Z mech
   cutover. Blocks A4 and any forward measurement.~~ ✅ **CLOSED 2026-08-20 by D320 and D321.** The
   outage was real and bounded, 2026-07-30 15:00Z to 2026-08-04 06:00Z, and it recovered on its own.
   Capture has been healthy for 15 days and A4 is unblocked. The last clause was correct throughout:
   not caused by this build.

## Resuming

Verify first, in this order: `git log --oneline -5`, `git status --porcelain src/ tests/`, then
`PYTHONPATH=src python -m pytest -q -p no:randomly` (PYTHONPATH is mandatory; an editable install
points at the sibling `booksmart` repo). ~~Do not deploy: container lifecycle and
`scripts/deploy.ps1` are refused by the permission layer and belong to the operator.~~ ❌ **The
refusal is stale, and this is the fifth copy of that label found on 2026-08-20.** The operator ruled
on 2026-08-16 that `deploy.ps1` is ours to run when a task calls for it. What has not changed is
everything the script's own ordering protects, so do not take it apart.

~~Item 2 (the reach collision) and item 4 (`context_payload` dark) stay open and are the operator's,
not findings~~ ⚠️ **Item 4 is closed, see above.** Item 2 stands exactly as written: it is pinned
deliberately and fixing it needs either a doctrine change or a re-opened ruling. Item 4's clause,
that it blocks A4's forward measurement whatever the council said, was true when written and is not
any more.

## Council verdict, 2026-08-05: FIX FIRST, DO NOT DEPLOY

Both legs ran (Opus blind first, then Codex `gpt-5.6-sol`). 22 raw findings, 8 verified. Full report
is in the agent output; the parts that change what happens next:

**BLOCKER, one defect with two reachability paths, live emission path, all three products
including GC in enforce.** The fade's `required_stop` collapses to one stop buffer of risk and wins
the live stop ladder.

- *Modal path.* `context_engine.py:443` seeds `excursion_extreme` to the reference price at onset
  and `:445` keeps it at `max(prior, price)`, so at the onset sample and at every sample that
  extends the run, `extreme == live` exactly. `stop_reference = anchor = extreme`, so
  `required_stop` is one buffer from entry. `geometry.py:341` sorts recipe stops nearest first and
  recipe outranks structure and ATR. Re-measured independently through
  `build_construction_menu` on the ES fixture: at `extreme == live` the stop is 5302.25, **risk 1.0
  tick**; at the shipped 24 tick retrace it is 5308.25, risk 25.0 ticks. `low_risk_cap_ticks` reads
  *satisfied* precisely when the stop is degenerate, and `emission._geometry_fails` returns False.
- *Sub-buffer path (Codex).* With `delta.last_price` and `large_trades.last_seen_trade_price` both
  dark, `context_engine.py:437` carries the prior extreme while `_resolve_live_reference` still
  resolves the heatmap leg, which can sit past the carried extreme. GC extreme 3400.1, heatmap live
  3400.2 gives 1.0 risk tick against a 2 tick buffer. I had filed this refuted after testing only a
  large gap; it does not fail closed at one tick.

**This inverts the premise of ruling 1.** The measurement that supported "a 1 tick stop is nonsense"
(stop 5302.25 to 5308.25, risk 1.0 to 25.0) was taken on a retraced fixture. At the price where the
fade actually originates the build produces the same 1 tick stop the ruling rejected, and the 660s
`event_freshness_s` clock runs from onset, not from the last extreme, so exposure concentrates on
the slots where retrace is smallest.

Fix routes: (a) the fade declines, or floors its `required_stop`, when the extreme is within a
product floor of the live reference (inside this build's boundary); (b) a minimum-risk floor in
`signals/geometry.py` (adjacent sprint, flag not edit); (c) gating `_recipe_stops` on construction
mode is a STOP (`orchestrator.py`). **Operator's call, not taken autonomously.**

Also verified, not blockers:
- MAJOR, selection. At onset `abs(entry - anchor) == 0` and `age == 0` are the leading sort keys, so
  the fade wins selection unconditionally and H6 passes trivially. 24,000 fuzzed assessments: 1,230
  selection changes, **all** to the fade, displacing `ABSORPTION_HELD` and `S1_CONFIRMED`. Shadow
  telemetry only, but it is the measurement basis for A1 to A6.
- MAJOR, premise. Adding the fade evicts a candidate from `menu.offered` under the three-per-
  direction cap, and `offered` is the only production consumer, so the evicted candidate's stop
  leaves the live ladder too. 72 offered-set changes across 12,000 contexts. No line of code is
  wrong (the cap behaves as specified); what is false is the build sheet's "additive" premise, which
  the phase reviews relied on.
- MAJOR, test. `test_stop_now_lands_beyond_the_poke_which_is_what_q1_is_for` pins the fixture, not
  the defect: rerun at `extreme == live` and H6 flips to PASS accepting the exact 1 tick stop its
  docstring names. Needs the `live == extreme` configuration added.
- MINOR. `target_suggestions` has no consumer outside its own test, and the H7 label moves both ways
  while P3 stays inert, so `1221716` is production-inert apart from the fade's own H7 label. The
  inertness argument in this doc is right in substance, wrong in the letter.
- PROCESS. `351aa4d..HEAD` is not this build alone: `eec89f9` (mech sprint) sits inside it and adds
  41 lines to `construction.py`. Two sprints interleave in one file inside one stated range, each
  review believing it owned the file. HEAD also advanced to `b04d549` during the review, from the
  concurrent session; the owned files are untouched by those commits.

Refuted, for the record: ctx mutation corrupting VP tracker state, the `float(age)` crash, future
skew on the onset stamp, and `_replace_origin`'s `__dict__` round trip (0 diffs over 27,222
candidates, which mechanically confirms byte-identity for every other producer).

---

## Blocker fixed, 2026-08-05: the fade declines while price is still at its extreme

Operator ruled route (a). `_collect_value_edge_candidates` now declines when the retrace off the
excursion extreme is shorter than `entry_live_tolerance_ticks` (ES 2, GC 5, NQ 12), the quantum H5
already uses for "these two prices are the same place", so no new number is invented and none needs
calibrating. The retrace is **signed**, so the dark-tick path (a carried extreme the live reference
has already passed) declines too rather than reading as a healthy retrace.

Selectable window after the fix, measured through the real `assess_construction`, not reasoned:
ES selectable 2 to 16 ticks (n=15), GC 5 to 20 (n=16), NQ 12 to 60 (n=49), each contiguous and
non-empty. The bounds are the two locked numbers themselves: the low bound is
`entry_live_tolerance_ticks` (this fix) and the high bound is `entry_anchor_max_ticks` (the reach
filter in `_select_recipe`). Nothing between them is invented.

**Correction, 2026-08-06.** An earlier revision of this line also gave an OFFERED range with an
upper bound: "ES offered 2 to 21 / GC 5 to 25 / NQ 12 to 65". Those upper numbers were artifacts of
a scan that stopped at 21/25/65 ticks. Re-measured with the scan ceiling pushed to 400 ticks, the
offered range hits the ceiling on all three products and is contiguous throughout:

```
ES: reach=16 tol=2   offered    2 to 400 (n=399, contiguous=True)
                     selectable 2 to 16  (n=15,  contiguous=True)
GC: reach=20 tol=5   offered    5 to 400 (n=396, contiguous=True)
                     selectable 5 to 20  (n=16,  contiguous=True)
NQ: reach=60 tol=12  offered   12 to 400 (n=389, contiguous=True)
                     selectable 12 to 60 (n=49,  contiguous=True)
```

**There is no upper bound on being offered.** That matters here and not merely for tidiness,
because offered-but-unselectable is not inert: `_recipe_stops` reads `required_stop` off every
OFFERED candidate, so a fade 400 ticks past its own extreme still injects a stop into live
geometry even though `_select_recipe` will never choose it. The row above this one already says
that; the bounded number contradicted it, and the bounded number was the wrong one.

Red first: three pins written and shown failing for the stated reason before the guard existed
(`assert 'PASS' == 'H5_NO_RECIPE'`, a fade offered with `required_stop=5302.25`, a fade offered with
the inverted stop `required_stop=5302.75` against a 5303.0 entry).

**Pre-fix, measured through `plan_trade_geometry` on a scratch copy with the guard removed, LOW tier,
`extreme == live`:** ES `stop=5302.25 src=recipe risk=1.0 cap_exceeded=False`; GC 2.0 ticks; NQ 4.0
ticks. The degenerate stop was not merely produced, it was *preferred*, because it was the only thing
that ever satisfied the LOW cap. The council was right.

### Consequences of the fix, stated not hidden

- A LOW-tier fade can no longer be stopped in-cap off its own invalidation geometry anywhere: in-cap
  needs retrace + buffer <= `low_risk_cap_ticks`, i.e. retrace <= ES 1 / GC 3 / NQ 8, and the floor
  is 2 / 5 / 12. Geometry prefers an in-cap structural stop where one exists and records
  `cap_exceeded` where none does. This is the already-open, operator-owned LOW risk-budget question
  (that constant is a proximity quantum, not a risk budget).
- `entry_live_tolerance_ticks` is now load-bearing for two unrelated rules, H5's same-place check and
  the fade's minimum retrace. Tuning one moves the other.
- Firing-rate cost is **unmeasured**: the fade is declined at onset and at every sample that extends
  the run, and with `signal_interval_seconds` 600 against a 660s onset ceiling an excursion gets
  roughly one usable slot. The production DB read that would size this is refused by the permission
  layer, so it is the operator's to run or to accept.

### Phase review (opus-phase-reviewer, xhigh), 2026-08-05

Verdict: nothing blocking, safe to commit, and it escalates to the max council before deploy because
it writes the emitted `stop_loss` on all three products including GC in enforce. That escalation is
the sprint-end gate already planned.

Acted on, in this same change:

- The signed retrace's **LONG leg was pinned by nothing**: the reviewer's `abs()` mutation on that
  leg survived all 64 tests. Added `test_the_carried_extreme_pin_has_a_long_mirror_below_val`;
  mutation applied, test red, reverted, suite green.
- The dark-tick test's docstring over-claimed: an inverted stop does NOT reach emission,
  `geometry.py:343` drops any recipe stop not `_beyond` the entry. That leg's cost is the candidate
  itself, which can still be selected, pass H6 and displace a sound recipe. Corrected.
- The collector docstring did not carry the new decline condition or its cost, against the module's
  own "Known consequence, measured not assumed" precedent. Added.
- The fixture default published an extreme outside `session_high`/`session_low`, a shape the producer
  cannot reach. The session range now contains the extreme.

Not acted on, deliberately:

- The ruling is recorded here and in the test file, not in `docs/value-area-trigger-spec.md`. `docs/`
  is being edited by the concurrent session; the spec update is owed and is not a code change.
- `orchestrator.py:4144` sets `entry_price` from the LLM's `Entry Zone:` line, so an LLM entry AT the
  anchor still yields a buffer-only stop. Pre-existing, general to every recipe (an S1 confirmed at
  the LLM's entry does the same), not the systematic mechanism the council blocked, and
  `orchestrator.py` belongs to the mech sprint. Flagged, not touched.

Suite at the fixed state: **5190 passed, 27 skipped** (baseline 5185 at `351aa4d`). `ruff check src
scripts tests` returns the 2 pre-existing I001 errors in `tests/ai/test_mech_candidate.py` and
`tests/ai/test_mech_directive_wiring.py`, mech-sprint files this change does not touch.

## Operator rulings, 2026-08-05 (second set): decisions 6 to 9

All four taken as recommended.

**Ruling 3, eviction (decision 6): ACCEPT, conditional.** A fade may evict a candidate from
`offered`. `construction.py:1531-1535` sorts each direction by
`(abs(anchor_price - live_reference), age_seconds, priority)` and keeps 3, so priority (VP_EDGE 3,
S1 1, ABSORPTION_HELD 4) is only a tie-break and does not protect an S-tier confirmation from a
nearer fade. The council measured 72 offered-set changes across 12,000 contexts and 1,230 selection
changes across 24,000, all to the fade, but that was pre-fix, when the fade's distance from live was
**zero** at onset and it sorted first by construction. Post-fix its distance is at least
`entry_live_tolerance_ticks`, so it competes on the menu's own stated doctrine. The condition on this
ruling: re-measure eviction and selection at the fixed state before the council. If eviction is
still material, the successor option is sorting `offered` by `(priority, distance, age)`, which is a
cross-cutting doctrine change owned jointly with the mech sprint, because `offered` is their consumer
through `_recipe_stops`.

**Ruling 4, the LOW risk budget (decision 7): LEAVE AS IS, and this fix is NOT an enforcement
trigger.** Correction to the earlier framing in this document: all three profiles read
`archetype_construction: shadow` (`config/profiles/gc.yaml:22`, `es-draft.yaml:25`,
`nq-draft.yaml:25`), and `low_stop_too_wide` becomes an H11 FAIL only under `enforce_construction`
(`emission.py:294`). So `cap_exceeded` is recorded telemetry today, not a decline, and the fade joins
the 52 of 54 LOW signals that already breach (`geometry.py:30-40`, measured over the full signals
history). Re-calibrating a real LOW risk budget stays queued and unowned by this sprint. Suppressing
LOW fades was rejected: it removes a signal class on an uncalibrated basis, the same units error the
cap itself already makes.

**Ruling 5, the anchor-reach collision (decision 8): LEAVE PINNED, successor designed and queued.**
The usable band after the floor is ES 2 to 16 ticks (0.5 to 4.0 points), GC 5 to 20 ($0.50 to
$2.00), NQ 12 to 60 (3.0 to 15.0 points), and the unselectable state past it is absorbing, not
transient. The designed successor is to split `anchor_price` from `stop_reference` for the fade:
anchor becomes the VA boundary being faded back into, stop stays the excursion extreme. It invents no
number, the boundary is already in the ctx, and it is arguably what Q1 was for, since Q1's purpose was
the stop. It is deliberately NOT in this sprint: it re-opens a closed ruling and is a second
behaviour change on the live stop path. Trigger to promote it: live telemetry showing fades that
reach `offered` and then take `H5_NO_RECIPE`.

**Ruling 6, sizing the firing-rate cost (decision 9): APPROVED, and then CORRECTED by the facts.**
The recommendation was a history query over `booksmart_data.signal_attempts.decision_json`. Checked
before writing it, and it cannot work:

- `decision_json` carries `EmissionDecision.to_json` with a nested `construction` block
  (`emission.py:199-217`), which holds `selected_recipe_id`, `selected_anchor`, `risk_ticks`,
  `stop_boundary`, but **not** the entry or live price, so the retrace is not recoverable from an
  attempt row alone.
- More decisive: the fade is a NEW producer of `RECIPE_VP_EDGE` and is **not deployed**. The only
  other producer is `VALUE_REJECT_CONFIRMED`, whose detector flag is unset in all three containers.
  So the production history contains no fade at all and the query returns zero rows by construction.
- `excursion_extreme` and `excursion_started_at` are likewise published only by this undeployed
  build, so no excursion history exists either.

What IS runnable pre-deploy: `volume_profile_snapshots` (migration 0009, written through
`indicators/volume_profile/repository.py:69`) persists one row per `(date, instrument)` with
`value_area_high`, `value_area_low`, `session_high`, `session_low`, and minute bars exist alongside
it. That supports a reconstruction: per day, take the settled VA, walk the bars, and count how many
slots sit within `entry_live_tolerance_ticks` of the running excursion extreme (declined by the new
floor) versus further (offered). The approximation is that the live system's VA evolves intraday
while the snapshot is settled and daily, so the number is directional, not exact. That is the only
pre-deploy sizing available, and it needs the operator to run it.

Consequence for item 4: `context_payload` capture being dark since 2026-07-30 14:50Z stops being
only "blocks A4". It is now the prerequisite for measuring the guard forward, since no history can
measure it backward.

✅ **The prerequisite is met, 2026-08-20. D320 and D321.** Capture recovered on 2026-08-04 06:00Z and
15 days of forward context now exist, so the guard can be measured forward on live rows. This
paragraph was the sharpest statement of why the item mattered, and it is the reason lifting the
blocker is worth more than closing a ticket: the measurement it was waiting for is now merely
unscheduled rather than impossible.


## Ruling 3's condition discharged: eviction and selection re-measured at the fixed state

Harness: `tasks/fuzz_eviction.py` (`python tasks/fuzz_eviction.py`), 12,000 generated ES contexts,
one corpus, two arms. The `prefix` arm loads a copy of `construction.py` with the two retrace-floor
lines removed; the `fixed` arm loads the committed module. Within each arm every context is built
twice, once with the fade source live and once with the three excursion keys stripped, so the
difference between those two menus is the fade's own effect. Contexts carry all three candidate
sources (level_reaction last_confirmation and tracked rows, absorption_at_levels rows, the fade)
plus ranked heatmap targets, and selection is resolved through the real `assess_construction`.

| | prefix (floor removed) | fixed (committed) | change |
|---|---|---|---|
| fade is a candidate | 6,806 (56.7%) | 4,872 (40.6%) | -28% |
| fade reaches `offered` | 6,767 (56.4%) | 4,833 (40.3%) | -29% |
| fade is SELECTED and PASSes | 2,239 (18.7%) | 1,232 (10.3%) | -45% |
| a candidate is EVICTED from `offered` | 174 (1.45%) | 112 (0.93%) | -36% |
| H5 selection CHANGES because of the fade | 4,323 (36.0%) | 2,441 (20.3%) | -44% |

Displaced from `offered` at the fixed state: ABSORPTION_HELD 36, ABSORPTION_BROKEN 32,
VALUE_REJECT 18, S1 10, S3 9, S2 7.

Selection changes at the fixed state, by what the fade replaced: NONE 1,491, ABSORPTION_BROKEN 240,
ABSORPTION_HELD 233, VALUE_REJECT_CONFIRMED 212, S1 115, S3 88, S2 62. All 2,441 changes are TO the
fade, none away from it.

**The first version of this table undercounted, and the correction is the council's.** Selection
identity was compared on `selected_recipe_id` alone. The fade and VALUE_REJECT_CONFIRMED both
resolve to `RECIPE_VP_EDGE`, so every swap between those two read as "no change": 212 of 2,441 at
the fixed state, 424 of 4,323 at the prefix arm. Identity is now
`(recipe_id, scenario, origin)`. The numbers above are the corrected run; the figures previously
recorded here (18.6% selection changes, 6.2% displacement) were wrong and are superseded.

**Reading, stated with its limits.** The absolute rates are corpus artifacts: the generator draws
retrace from a discrete set weighted toward the small values the floor removes, which both inflates
the fade's share and flatters the floor's effect. The **ratios between arms** are the trustworthy
part, since both arms see the identical corpus. Cross-check that the harness is measuring what it
claims: 28.6% of the retrace draws sit below the ES 2-tick floor, and 56.7% x (1 - 0.286) = 40.5%,
which is the observed 40.6% fade-candidate rate at the fixed state.

**Eviction is not material RELATIVE to the arm it is compared against.** The floor cuts eviction
contexts by 36%, and at the fixed state eviction touches 112 of the 4,833 contexts where the fade is
offered. The absolute 0.93% is a corpus artifact and is not the reason: the reason is that the
`offered` cap only binds when a direction already holds three candidates, which this corpus produces
rarely and the ratio shows the floor makes rarer still. The successor option, sorting `offered` by
`(priority, distance, age)`, is NOT promoted.

**Council MAJOR 2 is reduced, not retired, and this is the number the council should see.** The fade
still changes H5 selection in 20.3% of contexts, down from 36.0%, and every change is to the fade.
Sixty-one percent of those (1,491 of 2,441) replace NONE, which is genuinely additive: no recipe
would have been selected at all. The other 950 (7.9% of all contexts) displace a recipe that would
otherwise have been selected.

**7.9% is a loose ceiling, and quoting it alone hid the one class that strictly subtracts.** The
2026-08-05 review made that point and the harness now carries three tighter counters, measured on
the same corpus and the same seed:

| | fixed arm | of all contexts |
|---|---|---|
| selection changed at all | 2,441 | 20.34% |
| changed away from a real recipe (the loose ceiling) | 950 | 7.92% |
| ... and the fade itself reaches `recipe_status PASS` | 470 | 3.92% |
| ... and the displaced pick PASSed while the fade does NOT | 109 | 0.91% |
| ... and both PASS, so it is a straight swap | 123 | 1.02% |

3.9%, not 7.9%, is the rate at which a displaced recipe is replaced by a fade that actually reaches
PASS. The 0.91% row is the one the earlier wording buried: in 109 contexts a recipe that *would*
have PASSed is replaced by a fade that does not, which is the only class where the fade is strictly
subtractive. It is small, it is now named, and it is the number to watch first if displacement ever
has to be revisited.

The mechanism is not the onset degeneracy the floor removed. `_select_recipe`
(`construction.py:1771`) sorts on `abs(entry - c.anchor_price)` at `:1791-1797`, and the excursion
extreme is usually the nearest anchor on the outside-value side. Note that is distance from the
DECLARED ENTRY, not from live: they coincide here only because `fuzz_eviction._make_ctx` sets
`entry_price = live`, so this corpus cannot tell the two apart. (H5 checks entry against live
separately at `:1733-1735`.) An earlier version of this paragraph named `_h5_select` ranking "by
distance from live"; both halves of that were wrong and the review corrected them.

That is the same distance doctrine ruling 3 accepted for `offered`, so it is ruled, but it is ruled
on a measured 3.9% displacement rate with a 0.91% subtractive tail, rather than on the
"shadow-only, additive" premise the build sheet claimed.

**The harness measured nothing between `14ecd44` and 2026-08-05, and the table above is the re-run.**
`_make_ctx` published no `coverage_start` / `coverage_end`, so once the maturity gate landed it
failed closed on every context and both arms reported zero fades. The corpus now carries a settled
six-hour span, held CONSTANT so the maturity gates cannot confound what the harness is for, which is
the retrace floor. Every previously published figure reproduces exactly against the current module
(6,806 / 4,872 candidates, 2,239 / 1,232 selected, 174 / 112 evictions, 4,323 / 2,441 changes): the
width floor does not touch this corpus, whose value area is 10.0 wide against an ES floor of 4.00.

## The session-reset defect: what it actually was, and the fix

Operator authorized the fix on 2026-08-05 ("fix the session reset defect too"), and ruled the
remaining open items to my recommendation.

**My earlier statement of the mechanism was wrong and is corrected here.** I reported that
`main.py:3949` calls `volume_profile.reset_session()` out of band from the context engine's
`_excursion_onset`, "which nothing clears". `_excursion_onset` IS cleared: the reset empties the
bins, `compute_value_area({})` returns `(None, None)`, and `_update_excursion_onset`'s first branch
sets the state to None on a null boundary. That clearing is already pinned by
`test_null_value_area_publishes_none_and_forgets_state`.

**What the probe showed instead.** Real `VolumeProfileTracker`, real `ContextEngine`, real
`build_construction_menu`, walking the 22:00 UTC boundary:

```
settled VA after session 1: [5294.0, 5295.0]
1. poke high                 live=5298.0 side=above extreme=5298.0 fade=no
2. retraced, pre-reset       live=5297.0 side=above extreme=5298.0 fade=YES SHORT stop=5298.25
3. immediately after reset   VA=[None, None] side=None extreme=None fade=no
4. one bin in the new session VA=[5297.0, 5297.0] live=5297.0 side=None fade=no
5. retrace continues         VA=[5296.5, 5297.0] live=5296.5 side=None fade=no
6. retrace continues further VA=[5295.5, 5297.0] live=5295.5 side=None fade=no
7. price now below the new VA VA=[5295.5, 5297.0] live=5294.0 side=below extreme=5294.0 fade=no
```

Two faults, and they point opposite ways:

1. **Fails closed.** The excursion the trigger was tracking is destroyed, and the new session's
   value area is rebuilt UNDERNEATH the current price, so a poke that is genuinely still outside the
   previous session's value reads as inside the new one. Row 3 to row 6.
2. **Fails open.** The rebuilt value area is degenerate. Six prints produced a 1.00-wide band, and
   the next tick out of it opens a new excursion at confidence 1.0, because
   `confidence = 1.0 if width <= 0` and depth over a near-zero width otherwise. Row 7. A
   full-confidence fade anchored on a boundary drawn by three trades.

**Ruling (mine, under the operator's grant).** Fault 1 is CORRECT behaviour and is not fixed: after
a session boundary there is no settled value area, so the fade legitimately has nothing to fade to.
Carrying the old excursion across the boundary would anchor a trade on a value area that no longer
exists, and `_fresh` would suppress the carried stamp within eleven minutes anyway.

Fault 2 is the defect, and it is fixed in `_collect_value_edge_candidates`: the settled profile must
span at least one `event_freshness_s` window (660s), read from the `coverage_start` / `coverage_end`
pair the tracker already publishes and `reset_session` already clears. Fail closed on an absent,
null, unparseable or inverted span, per Q6. No new configuration: `event_freshness_s` is reused, the
same move the retrace floor makes with `entry_live_tolerance_ticks`.

The SPAN is gated, not the age of `coverage_end`. Gating on the end would dark the fade exactly when
the tick feed goes dark, which is 26 to 32% of ES/NQ slots and is the state this source deliberately
still serves through its heatmap leg. Pinned by
`test_the_maturity_gate_is_not_a_second_freshness_check_on_the_onset`.

### The elapsed floor alone did not close it. Second floor, on the WIDTH.

The `14ecd44` review probed the shipped gate and refuted it on its own terms: **three prints 700
seconds apart clear a 660-second span floor** and still draw a 0.50-wide value area, so the fade came
back OFFERED at `confidence 1.0` carrying a live `required_stop`. Reproduced here before acting:

```
menu.status = MENU_OK
  OFFERED conf=1.0 dir=SHORT anchor=5298.5 required_stop=5298.75
```

Elapsed wall clock is not accumulation, and the gate was written as though it were. Worse, this
document's own positive control was an instance of the defect: the mature arm of
`test_the_value_area_rebuilt_after_a_session_reset_proposes_nothing` fed exactly three prints over
700 seconds and asserted the fade IS proposed. The test that was supposed to stop the defect
asserted it as correct behaviour on its control arm.

So a second floor: the value area must be at least `entry_anchor_max_ticks * tick` wide (ES 4.00,
GC 2.00, NQ 15.00). That is the recipe's own working distance, the reach inside which
`_select_recipe` still treats an entry and its anchor as one excursion. A band narrower than a single
excursion is a point, not a region, and "outside value" against it is a statement about a handful of
prints. A locked product row, so no new number was calibrated, and it sits well under a normal
settled value area on all three products (an ES session of 25 evenly spread prints draws 8.5).

**CORRECTED BY THE COUNCIL, and the correction is at the top of this document.** The sentence that
stood here said "the span floor catches a band that has had no time; the width floor catches one
that has had no participation". The second half is false: the width floor is exactly one bin, so it
means "at least two occupied bins", and width is anti-correlated with participation on a gappy
profile. What is true is narrower: the span floor catches a band that has had no time, and the width
floor catches the single-bin band a reset leaves behind. Neither catches three prints in two bins.

**Known consequence, stated not discovered later:** the fade cannot fire in the first eleven minutes
of a session, nor until the new value area has opened to the product's anchor reach. That is a
deliberate cost, paid to stop full-confidence signals anchored on three prints.

**The paths that clear the profile, corrected.** The daily reset (`main.py:3949`), the contract roll
(`main.py:2081`), and a Telegram-triggered bin resize (`main.py:2879` into `heatmap.py:348-349` into
`tracker.set_bin_size`, which clears bins AND coverage mid-session). **A RECONNECT IS NOT ONE OF
THEM.** This document and the source docstring both said the fade would go dark for eleven minutes
after `reset_market_runtime_state` (`main.py:5264`); that function never touches `volume_profile`,
and `heatmap.reset_session()` is `self._marker.reset_session()` only. The claimed cost was
overstated and the citation was wrong. Both are now corrected.

One consequence of that correction is not yet ruled. Fault 1 was ruled correct on the grounds that
"after a boundary there is no settled value area to fade to". That holds for the daily reset and the
roll. It does NOT hold for the bin resize: the market's value area still exists there and only the
tracker forgot it. The review also sharpened fault 1 generally: `_update_excursion_onset` immediately
re-stamps a new onset against the new degenerate boundary, so the system re-arms rather than staying
quiet. Both floors still fail closed over it, so nothing emits, but the fault-1 ruling is narrower
than it was written. **Open, handed to the operator.**

**Blast radius, and what these floors do NOT fix.** The gates live inside the fade's own collector.
`RECIPE_VP_EDGE`'s other producer, `VALUE_REJECT_CONFIRMED`, is flag-dead in all three containers, so
the fade is the only live construction consumer of the settled boundaries. But the degenerate
boundary itself is still PUBLISHED: it becomes a Tier-C magnet in `_build_catalogue`
(`construction.py:1019-1020`), so it remains a target suggestion for every other recipe, and it reaches
the Telegram key-levels formatter (`main.py:301`), the prompt builder and the specialists.

The producer already answers this question for the DEVELOPING value area and not for the settled one:
`VolumeProfileConfig.developing_min_coverage_minutes = 30` (`indicators/volume_profile/config.py:25`)
is enforced at `tracker.py:410` by returning None. That is a 30-minute floor against my 11, on the
same physical quantity, in the place where publishing None would fail closed for every consumer at
once (a path already pinned by `test_null_value_area_publishes_none_and_forgets_state`).

**Not done here, and this is a recommendation, not a ruling.** Moving the floor to the producer
changes what every consumer sees, `tracker.py` belongs to no sprint I hold, and the 30-versus-11
magnitude is a calibration decision on live data I cannot read from this session. It is the correct
long-term shape and the consumer-side floors are the layer that works today, which is the growth
rule, not a stopgap. **Operator decision.**

**Pins.** Red before green throughout. Span: `test_a_value_area_younger_than_one_freshness_window_proposes_nothing`
(659s declines, 660s offered), `test_unusable_coverage_proposes_nothing_and_never_blanks_the_menu`
(six fail-closed shapes), the not-a-freshness-check control, and
`test_the_span_is_measured_end_to_start_not_from_coverage_start_alone`. Width:
`test_a_value_area_narrower_than_one_anchor_reach_proposes_nothing` across ES/GC/NQ, and
`test_three_prints_far_apart_clear_the_span_floor_and_still_propose_nothing`, which is the review's
probe kept as a regression pin. Both, through the real tracker and engine:
`test_the_value_area_rebuilt_after_a_session_reset_proposes_nothing`, now three arms, whose positive
control is a genuinely rebuilt 25-print session rather than the three prints it used to be.

`test_zero_width_value_area_does_not_blank_the_menu` changed meaning and it is worth saying why: it
used to assert the zero-width band produced a fade at `confidence == 1.0`. That is the defect written
down as expected behaviour. It now asserts the band produces nothing while the menu still comes back
MENU_OK, which was always the distinction the test was about.

**Mutation campaign, eight applied and eight killed** (`tests/signals` + `tests/ai`, baseline 84):
span floor removed (8 red), span measured from `coverage_start` alone (1 red), width floor removed
(7 red), width floor on the tolerance row instead of the reach row (6 red), width floor hardcoded to
the ES reach (2 red), hardcoded to the NQ reach (24 red), `_recipe_stops` yielding nothing (1 red),
`_recipe_stops` without its direction filter (1 red). The last three were all ALIVE when the reviews
ran and are the reason this round exists.

**Residuals from the review, recorded rather than acted on.**

- The `14ecd44` commit message says "a restart is unaffected, since `seed_bar` records coverage from
  the historical bar timestamps". `seed_bar` has **no production caller**, so that premise is false.
  The conclusion happens to survive: startup replays raw trades through `on_trade`
  (`tracker.py:88`), which records coverage the same way. Commit messages are immutable, so the
  correction lives here. `seed_bar` looks like dead code; per the design principles it is mentioned,
  not deleted, because it is not something this sprint put there.
- The coverage span is a min/max over observed timestamps (`tracker.py:469-473`), so ONE glitched
  future-dated print permanently opens the span floor for the session. The width floor is not
  affected. Speculative, no observed instance, not fixed.
- Under `FEED_MODE=synthetic` the fade is dark for the first eleven minutes because
  `feeds/simulator/synthetic_feed.py:188` stamps wall clock. Replay is unaffected: the span is
  `now`-independent, so clock skew and replay cancel exactly. Expected, not a defect.

### The seam the sprint's risk argument rests on was never traversed

The `b326a9c` review forced `orchestrator._recipe_stops` to iterate an empty sequence and the entire
suite stayed green at 5,195 passed. The link that makes a fade's `required_stop` become the emitted
stop of a live signal was argued in prose, measured in the harness, and tested nowhere;
`test_the_floor_reaches_the_emitted_stop_through_plan_trade_geometry` names the seam in its docstring
and then builds the stop list by hand.

`test_the_fades_required_stop_reaches_geometry_through_the_orchestrator_seam` now drives it: ctx in,
`build_construction_menu` inside the orchestrator, out to the tuple `_apply_mechanical_geometry`
hands `plan_trade_geometry`. It also pins the direction filter, which is what stops a SHORT fade's
stop landing on a LONG signal, and it confirms the width floor reaches that seam too.

Writing it surfaced a second fact worth recording: `_recipe_stops` calls
`datetime.now(timezone.utc)` itself, so a ctx built at the test module's frozen `NOW` arrives as a
stale excursion and yields `()` with the totality guard swallowing nothing. A version of this test
written the obvious way would have passed for no reason at all.

## Rulings 7 to 9: the items the operator delegated on 2026-08-05

"ill go with your recommendations for the open items." Taken as a grant to decide and record, per the
autonomy rule, not as a grant to widen the sprint.

### Ruling 7: blocker A, the emitted risk roughly doubles on affected signals. ACCEPTED.

The fade's stop moves from one `stop_buffer_ticks` off entry (1 ES / 2 GC / 4 NQ) to one buffer
beyond the excursion extreme. On the fixtures that is 3 ES ticks against 1, and in live geometry it
is however deep the poke ran.

Accepted, because the pre-fix number was not a risk budget that the fix inflates: it was an artifact.
`excursion_extreme` was seeded to the reference price at onset, so "one buffer beyond the extreme"
and "one buffer beyond the entry" were the same number. A stop one tick behind the entry is not an
invalidation level for a fade; it is a coin toss on the next print. The fix does not double the risk
of a correct trade, it stops emitting a trade whose stop was never the trade's own invalidation.

The cost is recorded and is not hidden: a LOW-tier fade can no longer be stopped inside
`low_risk_cap_ticks` off its own geometry, because the retrace floor sits above the deepest in-cap
retrace (ES 1 / GC 3 / NQ 8 ticks). `plan_trade_geometry` prefers an in-cap structural stop where one
exists and records `cap_exceeded` where none does. The only retraces at which the recipe stop ever
served that cap were the degenerate ones the floor removes, so nothing that was working is lost.

Reversible: revert the floor in `_collect_value_edge_candidates` and rebuild. No migration, no state.

### Ruling 8: item 2, the Q1 anchor-reach collision. LEAVE AS IS.

`_select_recipe` filters on `|entry - anchor| <= entry_anchor_max_ticks * tick` (ES 16, GC 20, NQ 60)
BEFORE the topology rule Q1 was reasoned from, so an excursion that has retraced further than that
reach from its own extreme is offered but unselectable and yields `H5_NO_RECIPE`.

Not fixed here. It is a collision between two rules that are each correct on their own, the successor
is already queued as its own item, and changing the reach is a calibration decision on a locked
product row, not a bug fix. It is pinned by `test_retrace_beyond_the_anchor_reach_cannot_be_selected`
and stated in `_collect_value_edge_candidates`'s docstring as a known consequence, so it cannot be
rediscovered as a surprise. Widening it inside this sprint would be exactly the stopgap the design
principles forbid.

### Ruling 9: item 4, `context_payload` capture dark since 2026-07-30 14:50Z. HANDED BACK, ELEVATED.

✅ **DISCHARGED 2026-08-20. The capture never broke, and the outage it describes ended 16 days ago.
D320.** Everything below stands as written and is left in place, because the reasoning was sound at
the time and only its premise turned out to be wrong. Two things refute it:

- **The probe was never blocked.** Production DB reads run, and have run since the `AGENTS.md`
  re-measurement of 2026-08-13. The label is corrected in
  `tasks/deploy-health-sweep-2026-08-05.md`, which is the copy that parked this item.
- **The prescribed test could not have answered the question in either direction.**
  `context_payload` is `bytea`, not `jsonb`, so `count(context_payload)` counts a 141-byte stub as
  healthy and only a NULL fails it. Payloads were never null. The predicate that works is
  `length(context_payload)`.

Measured with it, the outage is real, bounded and closed: daily mean length ran **5,518** on
2026-07-30, **141** for four days, then **5,631** on 08-04 and healthy every day since. Both edges pin
to the hour, onset **2026-07-30 15:00Z** and recovery **2026-08-04 06:00Z**, a span of 4 d 15 h.

🔑 **And the capture site is not the fault.** All 761 stub rows are `PIPELINE_ERROR` at
`NO_CURRENT_SPECIALIST_BIAS`, none `NO_SIGNAL`, none `EMITTED`; the same error class appears 239
times in the healthy era. The site faithfully recorded what it was handed. Payload length is a proxy
for that error class rather than an independent capture-health signal, which is why the "if the
payloads are null, the capture site is the fault" branch below never fires. `AI_SPECIALIST_ENABLED`
was my leading hypothesis and the control killed it: the flag is `false` in all three containers
right now, while capture is healthy.

Ruled a prerequisite, not a nice-to-have, and NOT attempted in this sprint.

Ruling 3's condition can only be discharged forward, because it cannot be discharged backward: there
is no fade history and no excursion history in production. The build is undeployed and the only other
`RECIPE_VP_EDGE` producer, `VALUE_REJECT_CONFIRMED`, is flag-dead in all three containers. So the
harness in `tasks/fuzz_eviction.py` is the only measurement that exists, and its own limits are
stated where its numbers are.

~~Restoring `context_payload` capture is a production diagnosis. Production DB reads via
`docker compose exec psql` are refused by the permission layer here, so the first command of that
diagnosis is one only the operator can run.~~ ❌ **The refusal is the part that was wrong.** The
command runs, in the documented form
`docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart
-c "..."`, and the whole diagnosis above was run from this session on 2026-08-20. The instinct in the
next sentence was right and is what makes the error legible now: attempting it by inference would be
exactly the substitution the no-claim-without-a-command rule exists to stop.

What the operator needs to know: until capture is restored, the retrace floor and the maturity gate
ship measured only against a synthetic corpus and their live effect cannot be observed. Both fail
closed, so the risk of shipping unmeasured is fewer signals, not worse ones.

✅ **That constraint is lifted.** Capture has been healthy since 2026-08-04 06:00Z, so the live
evidence this paragraph was waiting for exists and can be queried now. The floors are still
unreviewed on it, which is a measurement someone has to run rather than a blocker anyone is waiting
on.

## Rulings 10 to 12: the second delegated set, 2026-08-05

"for ruling 9, wp10 and runtime bin-resize hazard, Ill go with your recommendations." Same grant as
before: decide and record, do not widen the sprint.

### Ruling 10: the bin-resize path, the one consequence left open above. NARROWED, NOT FIXED.

Fault 1 was ruled correct because "after a boundary there is no settled value area to fade to". That
holds for the daily reset and the contract roll, where the session genuinely ended. It does not hold
for the Telegram-triggered bin resize (`main.py:2879` into `heatmap.py:348-349` into
`tracker.set_bin_size`), which clears the bins and the coverage mid-session: the market's value area
still exists there and only the tracker forgot it. `_update_excursion_onset` then re-stamps a new
onset against the new degenerate boundary, so the system re-arms rather than staying quiet.

Ruling: the fault-1 ruling stands but is narrower than it was written, and the narrowing is recorded
rather than fixed. Three reasons.

First, nothing emits over it. The span floor, the width floor and now the participation floor all
fail closed on a freshly cleared profile, so the re-arm is quiet until the profile rebuilds. The
participation floor added by this sprint makes that strictly more true: the resized profile has to
reach the product's occupied-bin count before it publishes anything at all.

Second, the correct fix is not in the fade. A resize that discards a session's accumulated profile is
losing information it could rebin instead, and rebinning is a `tracker.set_bin_size` change with its
own blast radius across every profile consumer. Patching the fade to special-case one of its three
clearing paths is exactly the stopgap the design principles forbid.

Third, the trigger is an operator action on a Telegram thread, not a market event. It happens when
someone asks for it, which makes the cost bounded and observable rather than silent.

Removal trigger, so this is a recorded decision and not a default: if a bin resize is ever automated,
or if the resize path acquires a second caller that is not an operator command, the rebin question
has to be answered before that lands.

### Ruling 11: WP10 items B, C and D. B1 to B4 ARE NOT INERT. HANDED BACK, NOT DEFERRED.

**This ruling was written wrong first and is corrected here. The correction is the ruling.** The
first version deferred B1 to B4 on the grounds that "every one of them is inert while `features.uoa`
is false". That premise is false, and it was quoted forward out of `tasks/wp10-council-report.md`
without a control. Two commands settle it:

    grep -n "uoa" config/profiles/es-draft.yaml config/profiles/nq-draft.yaml
    -> es-draft.yaml:21:      uoa: true
    -> nq-draft.yaml:21:      uoa: true

and, in the last three hours of the running ES and NQ containers:

    "UOA CME tap wired: ES options-on-futures -> shared detector (features.uoa on)"
    "UOA CME tap wired: NQ options-on-futures -> shared detector (features.uoa on)"

`features.uoa` was flipped true for ES and NQ on 2026-07-11 (`78f2a2c`), recorded in
`tasks/OPERATOR-TODO.md`. The stacks run `mode: observe`, so broadcasts are suppressed, but a
suppressed broadcast is not an unwired tap, and the WP10 B findings are about DISCOVERY and
SUBSCRIPTION, which sit upstream of the send.

Ruling:

- **B1 to B4 go to the operator as an open live question, not into the UOA-enablement bucket.** The
  UOA enablement they were to be folded into already happened, a month ago. B1's substance is that
  `_candidate_option_contracts` emits `"OG"+suffix` from `GC.calendar` and `_underlying_for_root`
  returns `"GC"+root[2:]`, so ES and NQ discovery would address gold. If that is what the tap is
  doing on a live ES or NQ process, it is not an inert future defect, it is a wrong-instrument
  subscription running now.
- **What is NOT established, stated as not established.** I grepped 3,874 lines of ES and NQ logs
  from the last three hours for `OG` and found zero. That does not clear B1: it means those logs do
  not carry the discovery output, not that discovery is correct. The check that would settle it is a
  read of what the ES and NQ processes actually subscribed to, which is a production probe. Under
  the no-autonomous-bug-fixes rule this is surfaced, not patched, and under the
  no-claim-without-a-command rule I am not asserting the tap is broken in production, only that the
  reason recorded for ignoring the possibility was wrong.
- **The §H carve-out the first version made is WITHDRAWN, because it was already done.** That
  version said `OPERATOR-TODO §H` still calls the seed codes the "SOLE remaining blocker" and that
  correcting it was the one B item worth touching. It does not: `grep -c "SOLE remaining blocker"
  tasks/OPERATOR-TODO.md` returns 0, and §H item 1 now reads "Discovery seed codes, RESOLVED
  (`78f2a2c`)". The phrase was removed on 2026-07-11 and `tasks/uoa-build-sheet.md` even carries a
  standing check that it stays gone. The stale claim came from `tasks/wp10-council-report.md:29`,
  written before the fix. Nothing to do.
- **Two unrelated live errors seen while checking, surfaced not fixed:**
  `recorder.batch_write_failed table=uoa_events rows=12` and `seed.uoa_failed`, both in the same
  three-hour window. Neither is in WP10 and neither is this sprint's. Operator decision.
- **C1, `load_dotenv()` in `monitoring/__main__.py`, and C2 / D1 to D3: opportunistic, unchanged.**
  Small, independent, zero blast radius, none of them blocks anything. A cleanup pass, not a sprint
  whose subject is the value area.

**The lesson, because this is the second time in this document.** The B1 deferral and the §H
carve-out were both reasoned from a council report's prose rather than from the repo, a month after
the repo moved. `diagnose` Phase 2's premise check exists for exactly this and was not run on my own
ruling. A quoted finding is a claim with an expiry date.

### Ruling 12: ruling 9 stands as written. HANDED BACK, and it is now the top of the queue.

✅ **DISCHARGED 2026-08-20 with ruling 9. D320.** This ruling re-affirmed ruling 9 on the same
premise, so it inherited the same two errors and elevated them: it re-stated the refusal that was not
a refusal, and it prescribed the `count(context_payload)` test that a `bytea` column cannot answer.
🔑 **The lesson worth keeping is the elevation itself.** Re-affirming an item without re-testing its
blocker is what moved a non-blocker to the top of the queue and held it there for a fortnight; the
re-affirmation read as a second opinion when it was the same opinion.

~~Nothing has changed the substance: restoring `context_payload` capture is a production diagnosis
whose first command is a production DB read, and those are refused by the permission layer in this
session. It is an operator action, not a deferral this session can discharge.~~ The read runs, and
this session discharged it.

What the delegation does change is its rank. Ruling 3's condition can only be discharged forward, so
every measurement this sprint's floors would need in order to be reviewed on live evidence is
waiting behind this one item. Everything shipped today, the span floor, the width floor, the retrace
floor, the maturity gate and now the participation floor, is measured against a synthetic corpus
only. All of them fail closed, so shipping unmeasured risks fewer signals rather than worse ones.
But "fewer" cannot be quantified until capture is back, and the participation floor's own cost
estimate (3.71% / 3.21% / 2.14% of allowed minutes removed on ES / GC / NQ) is a replay number that
has never been checked against production.

~~The first command of that diagnosis, for the operator to run, is a count of recent
`booksmart_data.signal_attempts` rows per product over the last seven days, and the same count
restricted to rows whose `context_payload` is not null. If rows exist and the payloads are null, the
capture site is the fault. If no rows exist, the attempts never reached the writer and the diagnosis
starts a layer earlier.~~ ❌ **Run 2026-08-20, and it returns ESU6 676/676, GCZ6 680/680, NQU6
677/677 non-null, most recent 20:50Z.** Both prescribed branches are false, which is the tell that
the test was wrong rather than the system healthy: `context_payload` is `bytea`, so a stub is
non-null and neither branch can see it. Replace the predicate with `length(context_payload)` and the
whole history resolves, as above.

The sentence that follows survives the correction and is worth keeping. What matters is that both
halves are run, because the null-payload count alone cannot tell the two cases apart. The same
argument one level down is what should have been applied to the predicate: a count that cannot
distinguish an empty payload from a full one cannot tell those two cases apart either.

---

## The two floors, as derived. Moved out of the docstring 2026-08-26

`_collect_value_edge_candidates` carried its whole derivation as a 125-line
docstring: both consumer-side floors, the producer-side participation gate, and
three separate corrections of what earlier versions of that same docstring
claimed. Under D429 the record comes here and the function keeps its contract.

⚠️ **Read the paragraph on the width floor before changing either floor.** Width
measures DISPERSION, so a sparse gappy profile is wide precisely because it is
sparse. The floor that closes participation is `min_occupied_bins` at the
producer, and it is the one to reason from.

⚠️ Moved word for word between `vale off` and `vale on`, so it is not swept.

<!-- vale off -->

Value-area excursion fade (value-area-trigger spec §1): price outside the
settled value area proposes the fade back into it: SHORT above VAH, LONG
below VAL, direction set directly (never via ``_direction_from_role``).

Settled fields only and fail closed on any null (Q6). The candidate timestamp
is the producer-side excursion onset stamp (``excursion_started_at``, D1), so
``_fresh`` still guards a *state*: absent / null / unparseable ⇒ no candidate,
which also covers every pre-deploy replay slot.

Q1: ``anchor_price`` and ``stop_reference`` are the excursion extreme, not
the live reference, so ``required_stop`` lands beyond the poke rather than a
tick beyond the entry. The extreme is the producer's ``excursion_extreme``
(D1's second key) and gets the onset's fail-closed treatment: absent or null
proposes nothing.

The extreme must ALSO be somewhere price has left. The producer stamps it at
the reference price itself on onset and on every sample that extends the run,
and there the Q1 stop collapses back to one ``stop_buffer_ticks`` off the
entry, so a retrace shorter than ``entry_live_tolerance_ticks`` (H5's
same-place quantum, ES 2 / GC 5 / NQ 12) proposes nothing. Signed, so a
carried extreme the live reference has already passed declines rather than
reading as a healthy retrace. That floor subsumes the separate "is the
extreme still beyond its own boundary" check this function used to carry: the
direction already requires the live reference to be outside value, so an
anchor a full tolerance further out cannot be inside it. A settled VA moving
underneath a carried extreme still proposes nothing, by the floor.

The BOUNDARY must also come from a profile that has been accumulating, and
that takes two floors, because there are two different ways to have no
boundary. The daily reset clears the volume profile's bins
(``main.py:3949``), so for the first minutes of every session VAH and VAL are
computed from a handful of prints and sit a few ticks apart around the
current price. Measured on the real tracker through the real engine: six
prints produced a 1.00-wide value area, and the price that had just traded
through it read as a below-side excursion at confidence 1.0.

Floor 1, elapsed. The settled profile must span at least one
``event_freshness_s`` window, reused rather than calibrated for the same
reason the retrace floor reuses ``entry_live_tolerance_ticks``. The SPAN is
the quantity, not the age of ``coverage_end``: a profile that stopped taking
prints ten minutes ago is a dark tick feed, which this source deliberately
still serves, not an unsettled boundary.

Floor 2, width, AND WHAT IT DOES NOT DO. Elapsed time is not accumulation:
the 2026-08-05 review probed three prints 700 seconds apart through this
function and got the same confidence-1.0 fade on a 0.50-wide value area, so
floor 1 alone does not close the defect it was written for. The value area
must therefore ALSO be at least ``entry_anchor_max_ticks * tick`` wide
(ES 4.00, GC 2.00, NQ 15.00).

That floor USED to be exactly one volume-profile bin, by a structural
identity rather than a coincidence of magnitude:
``construction_params_for_product`` raises unless
``level_grid_ticks == entry_anchor_max_ticks`` (``:207``), ``main.py:3006``
passes ``level_grid_ticks=heatmap_config.cluster_ticks``, and the profile was
built on that same count. D267 gave the profile its own count and D268 set
it, so the floor is now FOUR bins on ES, two on GC and three on NQ.

Read which side moved, because it decides whether anything loosened. The
floor's absolute value is unchanged: it derives from the construction grid,
which D268 left alone deliberately, since that same count is also the
key-level bucket width and the specialist co-location grid. The profile got
finer underneath a floor that stayed put, so a band that failed this floor
before still fails it. What is no longer true is the READING: "at least one
bin" is now "at least four bins" on ES, and the lower bound of TWO occupied
bins that the identity used to give for free is gone. The producer's
``min_occupied_bins`` gate is what supplies the participation bound now, and
it is the one to reason from.

It removes the single-bin case (the zero-width band a session reset leaves
behind) and NOT the general case. Measured at the ES bin of the day, 4.00:
three one-lot prints landing in two adjacent bins clear BOTH floors and
reach ``AIOrchestrator._recipe_stops`` with a live ``required_stop``. An
earlier version of this docstring said the width floor "catches a band that
has had no participation". That is false. Width measures DISPERSION, and
because ``compute_value_area`` expands over the sorted bin list rather than
over contiguous prices, a sparse gappy profile is WIDE precisely because it
is sparse: two prints 195 points apart give NQ a 195-wide value area on two
contracts.

The quantity that actually closes this is participation, per value area, and
it was decided as occupied-bin count in
``tasks/va-trigger-state-2026-08-05.md``. ``total_volume`` was rejected for
it because it does not separate the cases: a two-bin band can carry 8,000
contracts and be a genuinely tight balance area worth fading. It lives at the
PRODUCER as ``VolumeProfileConfig.min_occupied_bins`` (``tracker.py:282``),
which withholds ``poc``, ``vah`` and ``val`` below the floor while leaving
``session_high``, ``session_low`` and ``total_volume`` honest, so a sparse
band reaches this function as no band at all rather than as a band to
decline. Per product, and it has to be: ES 20, GC 16, NQ 18 after D268.

Both floors fail closed, and both are consumer-side. What reaches
``_build_catalogue``'s Tier-C magnets, the Telegram key-levels formatter and
the prompt builder is therefore whatever the producer published, and since
the participation gate landed that is nothing at all below the floor:
``developing_min_coverage_minutes`` (30) gates the developing value area at
``tracker.py:410`` and ``min_occupied_bins`` gates the settled one.

Known consequence: the fade cannot fire in the first eleven minutes of a
session, nor until the new value area has opened to the product's anchor
reach. The paths that clear the profile are the daily reset
(``main.py:3949``) and the contract roll (``main.py:2081``). The
Telegram-triggered bin resize is NO LONGER one of them for any shipped
product: since D267 ``heatmap.set_cluster_ticks`` skips a profile that owns
its bin width, and since D268 all three templates name one. It stays live for
a profile that borrows the heatmap grid, which no template now does. A
RECONNECT is not one of them either: ``reset_market_runtime_state`` never
touches the volume profile, and an earlier version of this docstring wrongly
said it did.

Known consequence, measured not assumed: that floor sits ABOVE the deepest
retrace whose recipe stop still fits ``low_risk_cap_ticks`` (retrace + buffer
<= cap, so ES 1 / GC 3 / NQ 8 ticks), so a LOW-tier fade can no longer be
stopped in-cap off its own invalidation geometry: ``plan_trade_geometry``
prefers an in-cap structural stop where one exists, and records
``cap_exceeded`` where none does. The only retraces at which the recipe stop
ever served that cap were the degenerate ones this floor removes.

Known consequence, measured not assumed: ``_select_recipe`` filters on
``|entry - anchor| <= entry_anchor_max_ticks * tick`` (ES 16, GC 20, NQ 60)
BEFORE the topology rule Q1 was reasoned from, so an excursion that has
retraced further than that reach from its own extreme yields
``H5_NO_RECIPE``: the fade is offered but unselectable. Pinned in
``test_retrace_beyond_the_anchor_reach_cannot_be_selected``.

<!-- vale on -->
