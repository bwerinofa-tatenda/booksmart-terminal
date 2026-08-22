# Signal redesign: implementation plan (2026-08-22)

## Status

STATUS: PLAN WRITTEN, IMPLEMENTATION NOT STARTED. Operator ordered the plan ahead
of the paused explanation document; implementation itself waits for the deploy
handoff (`tasks/deploy-handoff-2026-08-22.md`) to clear, because migration 0038
and 57 commits ride that image and this sprint's first migration is 0039.
LAST UPDATED: 2026-08-22. Routing settled, then amended. **The operator has set
implementation for 2026-08-23.**
DONE:
- Plan authored and committed (this file; sha in the log).
- Routing settled: Fable withdrawn on measurement, Codex added as a second
  blind reviewer on P2 and P4 (§2 and §2.1).
NEXT: Phase 0 step 1, the DE-9 percentile query (section 4, P0). Runnable
before the deploy; touches nothing.
DECIDED: everything under "Locked decisions" (section 3), plus the whole of
section 2. Do not re-argue them at implementation; reopen only through the
operator.
OPEN: the arming gate (P7) is an operator decision by construction. The
explanation document stays paused behind an explicit go-ahead.

---

## 1. Authorities, and what this file is

This plan turns decided design into an execution order. It decides nothing new.

- **Design authority:** `tasks/signal-redesign-workspace-plan-2026-08-21.md`,
  Part five (5.1-5.6, the three layers and the worked example) and §8 (the
  loading family, its own spec with its own §8.6 verification).
- **Decisions:** `docs/work-inventory.md` **D372** (the 25 answers, as amended
  same-day: the threshold hybrid is dead, the static 20 stays, no 600 s clock,
  no per-session buckets) and the **DEFERRED EVALUATIONS** table (D373).
- **Doctrine:** `docs/market-dynamics-ledger.md` section 8 (eleven rulings) and
  7.11 (the measured print-size distribution).
- Where this plan and the workspace plan disagree, the workspace plan wins and
  the disagreement is a defect in this file.

**Out of scope, deliberately, each with its reason:**

- Arming emission. The whole build runs log-only; going live is P7's operator
  gate and nothing before it makes the system more active.
- Any Telegram surface for episodes (LOAD.2: dashboard tape only) and the
  refill surface pick (D371, gated on `refill_episodes` filling).
- The threshold hybrid, the 600 s clock, per-session SVI buckets: all killed by
  measurement (ledger 7.11) and ratified dead. Do not resurrect.
- A vote for value (VP.3: voteless by design) and a momentum mirror for R5
  (OPT.1: fade-only).
- The questions-and-answers explanation document: PAUSED by the operator.

## 2. Model routing

Operator instruction: implement with **Opus 5 at high effort**; use Sonnet and
Haiku where token-efficient. Standing memory agrees (plan max, implement
high-xhigh, Sonnet mechanical-only). Concretely:

| work | model | why |
|---|---|---|
| All production code, tests, migrations | Opus 5 high | correctness and design judgment |
| P2 framework and P4 ledger (hardest design surface) | Opus 5 xhigh | decay/emission logic is where subtle wrongness hides |
| Per-phase review | `opus-phase-reviewer` (xhigh) | standing default |
| **P2 core and P4 ledger, SECOND independent review** | **Codex `gpt-5.6-sol` at xhigh** | **operator ruling 2026-08-22: these two are crucial, so they get a reviewer from another family, blind to the first** |
| Final close | `opus-reviewer` council | whole-plan close, high blast radius |
| DB query execution, fixture extraction from stored tape, grep sweeps, contract plumbing after the shape exists, running suites | Sonnet | mechanical, verifiable by inspection |
| Bulk triage only if a sweep needs it | Haiku | do not force a use; none is planned |

Rule of thumb from §5 of the global instructions: when unsure whether a step is
simple enough for Sonnet, it is not.

**Fable 5 is not in this table, and the reason is measured rather than assumed.**
On 2026-08-22 I recommended Fable 5 high over Opus 5 xhigh for exactly the two
phases the row above now doubles up on, arguing from tier positioning with the
price unknown. Artificial Analysis scores Opus 5 xhigh at **63** against Fable 5
at **62**, costing **$1.80** against **$3.14** to run their index: parity in
capability at 74 percent more spend. The recommendation is withdrawn and the
lesson is in `tasks/lessons.md`. Do not reopen this without new numbers.

### 2.1 The two crucial-phase Codex reviews

Operator ruling, 2026-08-22. P2's framework and STOP_RUN_RECLAIM core, and P4's
decay, emission predicate and weight plumbing, each get a **second review by
Codex `gpt-5.6-sol` at xhigh**, independent of `opus-phase-reviewer`.

- **Independent means blind and concurrent.** Launch both reviewers on the same
  phase diff before either has reported, and never hand one the other's
  findings. Blindness is a property of the harness, not of a promise, which is
  the same reason the final council is composed by its caller.
- **Both report before any fix.** The two finding sets are consolidated after
  both land, so an agreement between them is real corroboration. A finding only
  Codex raises is not outranked by the phase reviewer's silence, and the reverse
  holds too; disagreement is adjudicated on the code, by me, and recorded.
- **Reports are tracked files, written before the next action** (the standing
  gate-report rule): `docs/signal-redesign-p2-codex.md` and
  `docs/signal-redesign-p2-phase.md`, and the same pair with `p4`. Add the
  matching `!docs/…` lines, because `docs/*` is ignored.
- **Scope handed to Codex is the phase diff plus the design authority**, meaning
  this plan's locked decisions and the workspace plan's Part five. Name the
  commit it is reading in the report header: findings cite lines against that
  revision, so a citation resolves with `git show <sha>:<path>`.
- ⚠️ **Invocation gotcha. It was burned once already; it fails silently.** The
  companion parses `--model` and `--effort` from **ARGV tokens**, so flags
  inside the quoted prompt string are ignored and the run quietly uses the
  default model at the default effort while still returning a plausible review.
  Correct shape, flags as separate tokens before the positional prompt:
  `node codex-companion.mjs task --model gpt-5.6-sol --effort xhigh "<prompt>"`.
  Read-only is right for a review, so no `--write`. Bare `gpt-5.6` is
  400-blocked on the ChatGPT tier; the model name is `gpt-5.6-sol`. **Record the
  invocation line in the report header**, because a routing claim is not
  checkable afterwards from the findings alone.
- **Billing note:** Codex runs on the ChatGPT account, not the Claude quota, so
  this addition costs nothing against the budget the rest of the table spends.

## 3. Locked decisions (the plan phase's output)

1. **Module layout.** New package `src/booksmart/episodes/` with `events.py`
   (promotions), `detectors/` (one file per pattern), `ledger.py`, `scorer.py`,
   `store.py`. A new concern gets its own module; nothing new is grafted into
   `indicators/` or `ai/`. The name `BiasLedger` is free
   (`signals/bias_tracker.py` is brief-parsing, unrelated; leave it alone).
2. **The episode framework generalizes `LevelReactionMonitor`**
   (`indicators/liquidity/level_reaction.py`, S1-S6), per LIQ.4: same shape
   (tracked state per level, phase transitions, terminal verdicts), more
   patterns. The monitor itself is NOT modified; it keeps producing S1-S6 and
   its 120 s / 150-contract acceptance gate (VP.1 ruling). Episodes consume its
   outputs as events where useful.
3. **Persistence follows the `refill_episodes` precedent exactly:** plain
   additive table in `public`, migration **0039** (`CREATE TABLE IF NOT
   EXISTS` + indexes, symmetric downgrade, not a hypertable), writes through
   the existing batch-writer path. Schema design rule, and it is the
   load-bearing one: **every fit named in a DE row (DE-2, DE-5, DE-7, DE-8)
   must be computable from the episode log alone.** So rows carry: episode
   type, instrument, side, level price, phase timestamps, session bucket,
   instant AND confirmed regime at open (SVI.2), the prior parameters in force
   (jsonb), magnitude components, follow-through at 60 s and 300 s where the
   pattern samples it, and the terminal verdict. Queryable fields are named
   columns, not jsonb.
4. **Ledger v1 is in-memory, reset on restart** (workspace plan 5.4, already
   locked there). Postgres snapshots only once it earns them. The ledger's
   changelog IS the narrative (5.3); no LLM in the live path.
5. **Evidence weights live in `config/templates/<product>-*.yaml`** under a new
   `episodes:` block, because per-product weighting is decided (OPT.3) and the
   template is the existing per-product mechanism. ⚠️ Deploy hazard by
   construction: `config/` is a live bind mount, read-once-cached. Every
   template edit follows the AGENTS.md ordering check (does the DEPLOYED image
   work against the new file), and new keys are added only in the same change
   as the code that reads them, defaulted so an old image ignoring them stays
   correct.
6. **Priors ship as stated constants and are logged with every episode** so the
   later fits have something to move away from (the five-questions-one-shape
   observation in D372). The priors: ABS.1 reclaim (penetration as a fraction
   of median half-hour travel, plus a close-back deadline), VP.1 acceptance
   (consecutive closes outside plus volume built), LOAD.1 arming (two or more
   same-side bursts in a window).
7. **Weights implement the ratified ordering, not invented numbers:** REJECTED
   about 2x HELD (ABS.2); marker states ABSORPTION heaviest,
   DEFENDED_LEVEL / PULL_UNFILLED mid, far states location-only (LIQ.1);
   high-HHI burst > single large print > low-HHI crowd (LGT.2); options
   dimension weighted per product, GC lowest (OPT.3). Exact values are operator
   priors seeded per 5.5 and calibrated by the scorer, never hand-tuned in
   place.
8. **Large-trade threshold stays the static 20** (DE-4 outcome, ratified).
   Follow-through sampled at 60 s and 300 s only.
9. **Anchors are identifiers, not line numbers.** Every step below names the
   identifier to grep; the implementer re-verifies before editing (AGENTS.md
   drift warning).

## 4. Phases

Each phase ends with the suite green (`PYTHONPATH=src python -m pytest tests
-q`), ruff clean, a path-scoped commit per red/green pair, and a phase review.
Red before green is binding: failing test committed alone, then the code;
mutations per `pin-the-defect` on every guard.

### P0. Measurements that set shipped constants (before the deploy; Sonnet runs, Opus 5 high sets)

1. **DE-9:** re-express the delta divergence floors (5m/200 through 1h/800) as
   session-bucket percentiles from stored delta history, and confirm 15m/30m
   are the horizons worth acting on. Output: the constants P4 ships, recorded
   in the ledger with the query.
2. **DE-6 first look:** the episode near-cut, from the persisted F16
   primitives. If the query is decisive, P2 ships the fitted cut; if not, P2
   ships the marker's own cut as the prior and DE-6 stays open.
3. **Anchor verification sweep:** every identifier this plan names returns at
   least one hit in `src/` (`LevelReactionMonitor`, `MetaOrderClusterer`,
   `full_session_cvd`, `heatmap_targets_ranked`, the S1-S6 constants). Report
   drift, change nothing.

Verify: ledger entries exist for 1 and 2; sweep output attached to the phase
commit. No production code changes in P0.

### P1. Event completion and the shared level grid (Opus 5 high)

1. Promote the two pollable-only states to events (workspace plan 5.2):
   value-area acceptance (using the VP.1 prior) and dynamics transitions.
   Events are typed in `core/types.py` alongside the existing event family.
2. **Fizzle base rate (ABS.3):** carry the absorption detector's existing
   fizzle counts (`indicators/absorption/detector.py`) into the AI context as
   one field ("N bursts died at this level before this one held").
3. **Level grid unification:** far stacks join `heatmap_targets_ranked`
   (LIQ.3) and the gamma walls join the same grid (OPT.2), so a defended level
   AT the put wall is distinguishable from one in open space. Grid entries
   carry their source.
4. **Session CVD seat (DLT.2):** wire the existing day-anchored
   `full_session_cvd` (already computed in `indicators/delta/tracker.py`,
   deliberately not killzone-reset) into the context the classifier reads.
   **Firmness (DLT.3):** delta-per-point over the same window the divergence
   read uses, one added field on the existing card row.

Verify: each addition has its red commit; goldens updated only where a prompt
field is new; no existing consumer changes behaviour (P1 adds, never rewires).

### P2. Episode framework plus one detector end to end (Opus 5 xhigh)

The smallest version that works end to end, per the design principles:

1. Framework: episode base class with phase transitions, the replay harness
   (**the load-bearing asset**, 5.4: every detector ships with a replayed
   fixture from real stored tape), and `store.py` writing through the batch
   writer.
2. Migration **0039** for the episode log (schema per locked decision 3).
   Deploy ordering inherits the 0038 rule verbatim: **with or ahead of the
   image, never after**, because a missing table fails the batch flush as a
   silent logged `recorder.batch_write_failed`.
3. **STOP_RUN_RECLAIM** (worked example 5.6), with the ABS.1 prior, consuming:
   the key level, the sweep/BROKEN event, the marker character at the break
   (PULL_UNFILLED makes the reclaim MORE meaningful), the reclaim close, the
   confirming absorption or DEFENDED_LEVEL stack. Instant regime stamps the
   episode; confirmed regime is what the ledger will read (SVI.2). The
   SVI-flip doctrine (8.1: event, not clock) means the detector carries no
   timeout that declares a trap on its own.
4. Log-only: the detector emits to the episode log and nowhere else.

Verify: the replayed fixture is the red test (captured from stored tape,
committed failing first); mutations on every phase-transition guard; the
episode row round-trips through the store on in-memory SQLite (`bd_session`
fixture); suite green. **Then the dual review of §2.1.** `opus-phase-reviewer`
and Codex `gpt-5.6-sol` xhigh both run against the framework plus the
STOP_RUN_RECLAIM core; launch them blind and concurrent; file both reports
before any fix is applied.

### P3. The remaining detectors (Opus 5 high; fixtures extracted by Sonnet)

1. **BREAK_ACCEPT** (VP.1 prior; the reaction machine keeps its own gate for
   S-patterns; session-anchored profile weighted per VP.2).
2. **The loading family**, implementing §8 of the workspace plan as written
   (its 5.7 spec, its §8.6 verification), with LOAD.1's two-burst arming.
   `MetaOrderClusterer` (`indicators/concentration/clusterer.py`) is the live
   loading primitive.
3. **Flow-absorption fold-in (ABS.4):** the delta-vs-returns detector joins the
   episode layer log-only. Its existing Telegram feed is left untouched until
   DE-3 rules retire-or-keep; nothing is deleted in this sprint.

Verify: one replayed fixture per detector, red first; §8.6's grep list green;
DE-8's both-definitions logging confirmed by a query against the episode log.

### P4. The bias ledger (Opus 5 xhigh)

1. `ledger.py`: per-product long case and short case as evidence scores;
   episodes add or subtract the template weights; exponential decay on a time
   constant; the changelog line generated by arithmetic (5.3).
2. Wire the P1 inputs as evidence: session CVD, firmness, fizzle-adjusted
   absorption, marker-state weights with far-states-location-only, HHI
   ordering, per-product options weight. R5 stays fade-only; value contributes
   geometry, never a vote.
3. **Emission rule implemented but NOT armed:** conviction high AND fresh
   confirming episode. Behind a default-off flag whose only consumer in this
   sprint is the log line.

Verify: decay and the emission predicate are property-tested (a statistic
asserted only at saturation is the known trap: assert exact mid-range values,
not only inequalities); the flag default is pinned by a test; suite green.
**Then the dual review of §2.1**, `opus-phase-reviewer` and Codex `gpt-5.6-sol`
xhigh, launched blind and concurrent on the decay, the emission predicate and
the weight plumbing, both reports filed before any fix is applied.

### P5. The outcome scorer (5.5) (Opus 5 high; Sonnet runs the replays)

Step zero of the probability matrix: over stored tape, per episode type, by
regime, session and position in value: did the move reach T3-scale targets.
Operator priors seed cells; measurement replaces where the sample allows; every
cell carries its evidence label (measured / mechanism / convention / not
measured and it matters). Output is a table the ledger weights can be
calibrated against, recorded in the ledger document, not a live component.

### P6. The dashboard tape surface (Opus 5 high)

Episodes render on the dashboard tape while log-only (LOAD.2): WS event type,
serializer entry, `frontend/contract/ws_contract.json` addition (nullable
fields for old rows, the D370 precedent), history route, tape rendering.
Frontend checks are `npm run typecheck` and `npx vitest run`; **never a bare
`npm run build`** (live caddy mount); the deploy's `dist.next` swap is the only
build.

### P7. Fits, evaluations, and the arming gate

1. Once the log has sessions in it: DE-2 (reclaim boundary), DE-5 (clock fit),
   DE-7 (acceptance), DE-8 (arming definition), DE-3 (flow-absorption
   retire-or-keep). Each strike updates its row per D373.
2. **The arming decision goes to the operator** with the scorer table and the
   ledger's shadow record in hand. Emission is the one thing this plan never
   turns on.

## 5. Cross-cutting rules the implementer re-reads

- Shared tree, three sessions, no branches: path-scoped `git commit --
  <paths>`; commit and push per completed step; the STATUS block here updates
  with every state-changing step, dispatches included.
- Migrations ride the 0038 rule; `config/` and `skills/` are live bind mounts
  with the ordering check; `.env.prod` is never opened, and no step here needs
  it.
- New `Dnnn` rows only in `docs/work-inventory.md`, allocated at the Edit.
- Anything learned about the tape during fixtures or scoring goes to
  `docs/market-dynamics-ledger.md` in the turn it is learned.
- A phase is closed by its stated verification, run and shown, then
  `opus-phase-reviewer`; findings written to a tracked file before the next
  action. **P2 and P4 close on the dual review of §2.1 instead**, which is the
  same gate with a second, blind, out-of-family reviewer beside it.

## 6. Completion criteria (binary, checked at close)

1. All six P1-P6 surfaces merged, each with red-first history and killed
   mutations.
2. Migration 0039 applied-with-image on whatever deploy carries P2.
3. Episode log filling in production for every detector, log-only.
4. Ledger shadow-running with the changelog visible in logs; emission flag
   default-off, pinned by a test.
5. Scorer table exists with evidence labels; DE rows updated.
6. **Four review reports exist for the two crucial phases** (§2.1): a phase
   report and a Codex report for P2, the same pair for P4, each carrying its
   reviewed commit and, for the Codex pair, its verbatim invocation line.
7. Council review on the whole close; findings filed; arming decision handed
   to the operator with the evidence attached.
