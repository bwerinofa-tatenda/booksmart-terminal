# P7 episode-emission — council leg A (Fable), final gate

```
STATUS: complete
LAST UPDATED: verdict written; prior-gate comparison done (both gate files read AFTER this
  leg's findings were on disk, per dispatch); F2 demoted MAJOR -> MINOR during adversarial
  self-verification, refutation chain recorded in the finding and the cull.
LEGS: fable (this file): complete. codex: dispatched by the caller, not by this leg (per the
  plan's dispatch table it runs concurrently to docs/signal-redesign-p7-council-codex.md;
  this leg has not read it and will not).
CONFIRMED: F1 (deploy-ordering, PRIOR and gated by the runbook), F2 (cooldown anchor
  displacement, NEW, MINOR after demotion), F3-minor (opposite-side pair, NEW observation),
  F4 (SYD regex, NEW), F5 (epsilon-prune veto bypass, NEW, unreachable at defaults),
  F6 (negative age render, NEW).
REFUTED: 12 arms, listed in the cull section (11 candidates plus F2's original MAJOR arm).
OUTSTANDING: nothing. This leg is done; consolidation with the Codex leg is the caller's job.
```

## Verdict

**APPROVE-WITH-FIXES** (this is ONE LEG of a two-model council; the caller consolidates with
Codex). Both prior gates — the phase REJECT and the Codex fix-first — are verified closed and
holding at the pinned revision, item by item; no blocker and no major remains; five minors, each
with a smallest fix, none of which gates tonight's arming **provided the arming goes through the
runbook's deploy-first sequence (steps 6-10), not through the one-line "append and restart"
description** (F1).

Reviewed revision: `11b634c987cdae7377c1ac90fb6d7be4923f227a`. Resolve every citation with
`git show 11b634c987cdae7377c1ac90fb6d7be4923f227a:<path>`; the working tree moves under three
sessions.
Arming event under review: tonight 21:00Z, per the plan's own runbook (implementation plan
"THE 21:00Z RUNBOOK"): deploy in the CME break, THEN `episodes:\n  emission_enabled: true`
appended to `config/templates/gc-default.yaml` (live bind mount), THEN GC restart (never a
recreate). `conviction_threshold` stays 0.60.

## Harness state for this leg (limits a reader must know)

- The Bash tool was dead for this entire session: `echo hello` returned no output and produced no
  side effects, with sandbox on and off, and a file-redirect probe created no file. Re-probed
  before the final checkpoint: still dead. Therefore this leg ran NO commands: no `git show`, no
  pytest, no docker. Everything below is static review.
- Drift check done without git, twice. At review start `.git/refs/heads/main` = `45e79060`, one
  tasks/-only commit past the pin. Mid-review the tree advanced to `1b860bf5`: six further commits
  (reflog lines 2798-2803), five of them tasks/ or docs/ or test(chart); the one source commit,
  `c3ae8d9f` "refactor(comments): trim five wave-3 lane-a docstrings", touched five Lane A files
  (per tasks/comment-budget-2026-08-26.md:874) none of which is in this scope. By the final write
  the ref read `eadb01ac`; the additional commits were not re-enumerated (no git available), so
  citations remain against the pinned revision throughout. All source and test scope files were
  read before, or verified unaffected by, `c3ae8d9f`.
- Tests reviewed statically only. Nothing below claims a test was RUN. The plan's P7 PROGRESS block
  records the full suite green at 7056 passed / 27 skipped on 2026-08-27, which is the tree state
  this review leans on for "the suite passes"; this leg could not re-run it.

## Scope actually covered

Read in full at the working copy (== pinned for scope files, see above):
`src/booksmart/signals/episode_emission.py`, `src/booksmart/episodes/ledger.py`,
`src/booksmart/episodes/runner.py`, `src/booksmart/signals/repository.py`,
`src/booksmart/signals/signal_code.py`, `src/booksmart/killzones/scheduler.py`,
`src/booksmart/products/templates.py` (EpisodesTemplate + loader), `src/booksmart/signals/product_scope.py`,
`src/booksmart/core/event_bus.py`, `telegram/formatters.py` episode branch, `telegram/bot.py`
broadcast_signal, `main.py` wiring (ledger/runner construction, emission service subscribe),
`ai/orchestrator.py` directional cooldown (2073-2092, 4161-4191, plus the live anchor write at
1801 and the emit-path key assignment at 1685), `core/booksmart_data.py` bd_ready,
`products/registry.py`, `config.py` load_episodes_config.

Tests, all read in full: `tests/signals/test_episode_emission.py` (630 lines),
`tests/episodes/test_ledger.py` (709), `tests/episodes/test_ledger_config.py` (488),
`tests/episodes/test_episode_runner.py` (emission/arming regions read whole: 2360-2510 and
2780-2908, remainder surveyed by test name), `tests/test_signals_product_scope.py` (469),
`tests/test_telegram_formatters.py` episode arms (236-320).

Design authority read: `tasks/signal-redesign-implementation-plan-2026-08-22.md` — the P7 section
(6334-6521), the 21:00Z runbook (5658-6060), the P7 PROGRESS block (4566-4755).

Scope note: **`src/booksmart/episodes/emission.py` and `tests/episodes/test_emission.py` do not
exist** at this revision (Glob confirms). The dispatch listed them; their named responsibilities
live in `episodes/ledger.py` (EmissionDecision, emission_check, decay, changelog; tested in
test_ledger.py) and `signals/episode_emission.py`. Reviewed those instead.

## Findings

### F1 — was drafted BLOCKER, resolves to PRIOR-AND-GATED: the deployed image cannot parse the arming block; arming is safe only through the runbook's deploy-first sequence

The mechanism is real and is not hypothetical: the runbook itself ran the negative control
(step 8b, run 2026-08-27 ~07:40Z against the current `2026-08-26T06:24:58Z` image) and the running
image REFUSED the candidate YAML with `TemplateError: unknown key(s) ['emission_enabled']` — the
image carries P4's `episodes:` section but not P7's three new fields (`emission_enabled`,
`log_enabled`, `max_emissions_per_session`; step 8a measured all three missing, image older than
`324af324`). `config/` is a live bind mount, so writing the block before the deploy crash-loops
every GC process started afterwards (templates.py's own docstring; D386; the 2026-08-14 incident),
with autoheal re-bouncing it into the same wall.

Why this is NOT a blocker against tonight: the plan already owns it. The runbook sequences deploy
(step 6) → artifact hash + new image Created (step 7) → parser-liveness gate with a proven
discriminator (steps 8a/8b, negative AND positive control on record) → only then the YAML edit
(step 9), which also parses the real file through the running image before any restart, and the
restart (step 10) verifies the RUNNING PROCESS via the `episodes.ledger_priors` log stamp rather
than the file (P7-5's correction). ES/NQ: recreated by the deploy with no `episodes:` block;
`emission_enabled` defaults False (step 11) — unchanged.

Residual, and it is the one sentence to keep: **the dispatch's own summary of tonight ("append the
block and restart") is incomplete without the deploy, and a cold executor acting on that sentence
alone reproduces the 2026-08-14 incident.** Any hand that arms GC tonight must come through runbook
steps 6-10, not through the one-line description. Marked PRIOR (the phase gate and the runbook both
carry it; this leg confirms the gate discriminates).

Also verified LOUD (good) for the two plausible YAML mistakes: a quoted `"true"` fails
`LedgerConfig.__post_init__`'s bool type check at boot (pinned by
`test_a_breaker_value_that_is_not_a_bool_is_refused`), and a non-mapping `episodes:` fails
`_section`. And the arming commit is specified to delete
`test_no_shipped_template_carries_an_episodes_block` in the same change (runbook step 9), so the
suite does not go red across the two sessions sharing this tree.

### F2 — MINOR (new; DEMOTED from MAJOR during adversarial self-verification): an episode row can displace the AI cooldown anchor at a restart — a duplicate, not a suppression

This finding was drafted as MAJOR ("episode rows anchor the AI directional cooldown after a
restart and silently suppress the next same-direction AI signal"). The suppression arm is
**refuted by a key mismatch**, found while trying to break the finding itself; the demotion and
the chain are recorded here because the refuted version is the more alarming one and a reader
must not resurrect it.

**The refutation.** The cooldown anchor `_last_directional_emission` is a dict keyed by
instrument string, and the two sides never use the same string:

- Episode rows store the BARE contract. `main.py:2377` sets
  `active_symbol = active_instrument.split(":", 1)[0]` and the ledger is built on it (the roll
  handler rebinds bare too, `main.py:2668`), so `EpisodeArmed.instrument` →
  `EpisodeEmission.to_signal()["instrument"]` = `"GCZ6"`.
- The orchestrator keys the QUALIFIED contract end to end: `generate_signal(active_instrument)`
  (`main.py:5732-5733`), `signal["instrument"] = instrument` (`orchestrator.py:1685`), the live
  anchor write (`:1801-1805`), and the suppression lookup
  `self._last_directional_emission.get(str(signal.get("instrument", "")))` (`:2082-2083`) — all
  `"GCZ6:COMEX"`.
- `_rehydrate_directional_cooldown` keys the restored anchor on the ROW's own instrument
  (`:4175`, `:4187`). An episode row therefore anchors under `"GCZ6"`, every lookup asks for
  `"GCZ6:COMEX"`, the `.get()` misses, and **no AI signal can ever be suppressed by an episode
  row**. The bare-key entry is fully inert: the dict's only touch points are `:1801` (live
  write), `:2083` (lookup), `:4187` (rehydrate write).

**What survives, and it errs in the LOUD direction.** The rehydration loader is
`signal_repository.get_latest_signal` (bound at `orchestrator.py:151`), which returns exactly ONE
row — the newest — with no episode filter, even though the row's payload carries the
discriminator (`"episode_emission": True`, `episode_emission.py:85`). When the newest directional
row at restart is an episode emission, the AI path's own cooldown anchor is NOT restored; before
P7 the newest directional row was necessarily an AI row, so this is a restart-window regression.
Concrete scenario: AI LOW LONG at 20:56Z → episode LONG persisted 20:58Z → GC restarts 21:00Z →
AI LOW LONG at 21:04Z is NOT suppressed, and the trader receives a duplicate the cooldown exists
to remove. Bounded by `signal_dedup_window_minutes` (default 10) after the pre-restart AI signal;
needs a restart between two adjacent same-direction emissions; the failure is an extra message,
not a withheld one. Tonight the incidence is near nil: D433 measured zero emissions at 0.60, and
the arming restart lands in the CME break when the AI loop is quiet.

Smallest fix: make the rehydration read skip episode rows rather than give up on them — either
`get_latest_signal` grows an exclude-episodes variant (skip rows whose payload carries
`episode_emission`) or the rehydration walks past them, so the newest AI row anchors instead of
nothing.

### F3 — REFUTED as a defect; kept as one MINOR observation about opposite sides

Drafted concern: one qualifying cluster can spend the whole session budget (3) re-announcing
itself, since `emission_check` has no memory and every same-side resolution re-arms while
conviction holds. The design authority answers it: the budget "bounds a burst rather than a day,
and it is fitted to nothing: D433 measured zero emissions at the shipped threshold"
(test_episode_emission.py:8-9; same wording in test_ledger_config.py:186-189, "a sustained fault
is what the breaker is for"). A cluster spending the budget is the designed behavior, not a
defeat. REFUTED.

What survives as F3-MINOR (NEW, observation): LONG and SHORT episode emissions minutes apart are
both possible (the cases are independent by design; the freshness veto is same-side only,
ledger.py:399-440) and nothing in either message names the other. A trader can receive "EPISODE
... LONG" and "EPISODE ... SHORT" on the same instrument inside one session, each internally
truthful, jointly incoherent, bounded only by the shared budget of 3. At 0.60 with D433's measured
zero incidence this is theoretical for now; it becomes real exactly when P5 lowers the threshold.
Smallest fix (later, with P5): either a cross-side line in `reasoning` when the opposite case is
also above threshold, or a note in the runbook's step-12 watch list.

### F4 — MINOR (new): `_SESSION_PREFIX_RE` does not know SYD, so SYDNEY-session AI signals vanish from the Signal Lab session listing

`repository.py:238`: `^(\d{6}(?:ASIA|LON|NY|OFF))\d+$`. The four-session model returns SYDNEY
21:00-00:00Z (`scheduler.py:157-159`) and `session_abbrev` maps it to `SYD` (signal_code.py:30-31;
`SIGNAL_CODE_RE` at :19 DOES include SYD). An AI signal emitted in that window gets
`DDMMYYSYD<n>`, which `list_signal_sessions` silently drops, so the Signal Lab selector shows no
session for it. Episode codes (`EP...`) also never match this regex — defensible (episodes have no
lifecycle) but stated nowhere. `OFF` in the alternation is dead (the current model has no OFF
band). Not tonight's path (emission uses `count_signals_for_session`, which takes the prefix
straight and is SYD-correct — pinned by the literal `EP270826SYD` arms), but it is a signals-layer
regex that lags the session model it serves. Smallest fix: add `SYD` to the alternation and a
one-line comment stating EP exclusion is deliberate.

### F5 — MINOR (new; unreachable at shipped defaults): a template-tuned epsilon can prune a fresh invalidation out of the freshness veto

`_fresh_confirmation` (ledger.py:424-440) vetoes confirmation when a negative contribution is at
or newer than the newest positive. But it reads the case AFTER `_prune` (:495-518), which drops
any contribution whose |decayed| < epsilon. At shipped values a window-fresh negative cannot prune
(smallest |negative| = 0.05 * 0.5 = 0.025; at 900 s it reads 0.0177, 3.5x the 0.005 floor). With a
template-set `epsilon: 0.02` — every current validation admits it, epsilon >= 0 being the only
bound — an invalidation 580-900 s old prunes out of existence while an older in-window promotion
still confirms: the exact outcome the veto's docstring forbids, reachable by configuration alone.
The config suite pins epsilon's VALUE (test_ledger_config.py:184) but no arm pins the RELATION.
Smallest fix: one more `__post_init__` inequality,
`epsilon < min(weights) * invalidated_fraction * 0.5 ** (freshness_window_s / decay_half_life_s)`,
stated as "no in-window negative can decay below the prune floor".

### F6 — MINOR (new; cosmetic, trader-facing): a stamp-ordered confirmation renders as negative age on the phone

`_fresh_confirmation` deliberately admits a contribution stamped just past `at` (documented,
ledger.py:415-422 — correct, minute-close skew). `build` then computes
`confirming_age_s=(decision.at - fresh.at).total_seconds()` (episode_emission.py:176), negative in
that case, and `reasoning` renders "Confirmed by FLOW_ABSORPTION PROMOTED at 3400, -12s old."
(:62-63) in the message a trader acts on. No formatter or emission test renders the age line at
all, so nothing pins it either way. Smallest fix: `max(0.0, ...)` at :176, matching `decayed`'s
own dt floor.

## Q7 — test quality: what is pinned, what a mutation would survive

The suites are unusually strong, and several of this leg's candidate findings were pre-empted by
arms that carry their own mutation record:

- The conviction `>=` boundary: this leg independently spotted that the emission fixture's
  "exactly 0.60" is `sum([0.1]*6)` = 0.6000000000000001, slightly ABOVE threshold, so `>` vs `>=`
  agree on it. test_ledger.py:393-410 documents exactly that trap, records that the mutation pass
  caught `conviction > threshold` surviving, and pins the boundary with binary-exact 0.25*2
  against 0.5, asserted with exact equality. Pinned where the predicate lives.
- Decay: pinned ON one half-life (0.05) and ON two (0.025), not merely "it fell"
  (test_ledger.py:60-69); the file docstring names the saturation lesson.
- Freshness: ON the window and one second past (test_ledger.py:419-430); the same-instant
  contradiction pins the veto's `>=` (test_a_contradiction_at_the_same_instant_does_not_confirm).
- The cap: both sides of the boundary (emission suite: refused at issued==cap, admitted at
  cap-1), with literal expected codes throughout ("EP250826NY1"), so off-by-ones in date, session
  or sequence all fail on literals rather than recomputation.
- The seams: store-before-send pinned by a spy reading the store from INSIDE delivery; the
  degraded store pinned to send nothing; strict-count failure pinned loud with an ERROR log
  assertion; two-arms-in-flight pinned via asyncio.gather getting sequential codes; restart pinned
  via a fresh service against the same store; SYDNEY budget pinned across the 22:00Z source-tz
  roll at +15m/+1h/+2h.
- The contained-seam lesson is applied: `test_a_stub_ledger_is_not_silently_taking_the_failure_path`
  asserts the absence of `episodes.ledger_failed`, and
  `test_a_runner_that_was_never_subscribed_arms_nothing_and_does_not_fault` asserts the failure
  path did not run — both docstrings record the mutation that motivated them.

Mutations that would SURVIVE today (the honest remainder):

1. Removing the negative-age clamp that does not exist (F6): no arm renders the age string.
2. Any change to `_rehydrate_directional_cooldown`'s treatment of episode rows (F2): no arm
   exists — neither for the bare-vs-qualified key mismatch (which is currently what makes the
   anchor inert) nor for the displacement of the AI anchor.
3. `_SESSION_PREFIX_RE` gaining or losing SYD (F4): `list_signal_sessions` has product-scope arms
   but none in a SYDNEY window.
4. F5's relation: `epsilon: 0.02` in a template constructs fine; no arm pins the inequality.

## Checked and found correct

- `session_start` (scheduler.py:169-186): correct at every boundary; no session crosses midnight
  UTC, so `replace(hour=...)` is safe at 21/00/07/13.
- `_session_date` (episode_emission.py:116-122): dates the OCCURRENCE at its start; SYDNEY at
  21:00Z has source date = same UTC day, so the 22:00Z UTC+2 rollover one hour in splits neither
  the budget nor the prefix — pinned by literal-code arms. KILLZONE_SOURCE_TZ is a FIXED UTC+2
  (scheduler.py:18): no DST transitions exist in it, so the dispatch's DST question is vacuous by
  construction; the sessions are UTC-stable on purpose.
- Count prefix and stored code derive from the same `decision.at` through the same functions
  (episode_emission.py:124-127 vs :167-170): they cannot disagree.
- Prefix hygiene: `EP`+DDMMYY+{SYD,ASIA,LON,NY,OFF}+seq is disjoint from AI codes; no session
  abbrev prefixes another; no LIKE metacharacters can occur (roots pinned wildcard-free by
  test_registered_roots_are_prefix_free_and_wildcard_free).
- Q2 cap integrity: count+insert under one asyncio.Lock in the only process writing this
  product's EP rows; restart re-reads the persisted count (P7-1); `strict=True` re-raises query
  errors (repository.py:231-233) and the bus contains the raise → fail-closed, no code reuse.
  `bd_ready()` False returns 0 even under strict (:214-216) — harmless: `save_signal` is degraded
  under the same init-once flag, so no row and no send either; pinned by the degraded-store arm.
- Q3 predicate: `emit = enabled and conviction_met and fresh is not None` (ledger.py:389);
  conviction cannot rise on quiet tape (decay strictly shrinks on positive dt); the gate is
  evaluated at every moment it could newly become true (every same-side resolution); `enabled` is
  read per evaluation through the lambda (pinned); flag off still evaluates and logs both limbs
  (the shadow record, pinned with counterfactual fields and a JSONRenderer round-trip of the join
  key).
- Q4 decay: `weight * 0.5 ** (dt / half_life)` with dt floored at 0 (ledger.py:200-201).
- Rehydration into the ACTIVE-signal lifecycle: `to_signal` carries no `status`;
  `load_active_signals` requires ACTIVE; pinned with a control arm. Episode rows cannot enter the
  target/stop lifecycle. (The cooldown-anchor read is the separate, weaker seam — F2.)
- Persist-before-send with fail-closed on save and warn-and-keep on delivery
  (episode_emission.py:233-265); EventBus contains handler exceptions; a poisoned arm cannot
  kill the subscription.
- Seeding: `_record` returns early under SEEDING_ACTIVE (runner.py:604) — replayed tape cannot
  page a trader; pinned in the runner suite.
- Q5 formatter: EPISODE + pattern name lead the header; Conviction replaces the stored LOW (a
  storage decision, not a grade — comment and arms agree); Level printed; NEWLY LIVE rider
  replaces the LOW rider whose stop instruction the payload cannot support; no geometry can
  render. Pinned by five arms including negative assertions ("EXPLORATORY" not in text).
- Q6 ES/NQ: recreated by tonight's deploy with templates carrying no `episodes:` block;
  emission_enabled defaults False; log_enabled True keeps their shadow logging. Unchanged.
- `log_enabled` gates `runner.subscribe` in main.py, so it sits upstream of emission too. Judged
  correct-and-documented (the runner test's docstring states it; the off branch warns at boot),
  with one naming footnote: the field name undersells that it is the layer's master breaker.
- The wiring itself is pinned by AST arms (ledger built from the product template; the breaker
  lambda; the service subscribed), so the three silent-wiring failures the config suite names
  cannot regress unnoticed.

## Cull (this leg)

17 candidate findings raised during review → 6 survived verification (F1 PRIOR-gated, F2 after
demotion, F3-minor observation, F4, F5, F6) → 12 refuted arms:

1. bd_ready count/save flap race → same init-once flag on both paths, boot order fixed; harmless.
2. Count-prefix vs code-prefix mismatch → same functions, same instant.
3. LIKE metacharacter injection via prefix → impossible characters; also pinned by a test.
4. EP vs AI code collision → disjoint prefixes.
5. session_start midnight wrap → no session crosses midnight UTC.
6. SYDNEY budget split at the 22:00Z source-tz roll → dated at session start; pinned by tests.
7. Rehydration of episode payloads into the lifecycle → no status key; pinned with a control.
8. Duplicate codes from concurrent arms → allocation lock; pinned by the gather arm.
9. `id()` reuse in `_unreported` membership → strong refs in `_cases` keep ids alive.
10. Conviction drift upward on quiet tape → decay only shrinks; gate evaluated on every
    same-side resolution.
11. The emission fixture sitting 1e-16 above threshold leaving `>=` unpinned → pinned in
    test_ledger.py with binary-exact weights, with the mutation recorded in its docstring.
12. F2's original MAJOR arm (an episode row silently suppresses the next same-direction AI
    signal after a restart) → refuted by the bare-vs-qualified instrument key mismatch; the
    anchor an episode row writes is unreadable by every lookup. Full chain in F2. What survives
    is the MINOR displacement finding.

## Prior-gate comparison (NEW / PRIOR)

Both gate files were opened only AFTER every finding above was written to this file (the
pre-comparison checkpoint is in this file's history at the `in progress` STATUS).

**Phase gate (`docs/signal-redesign-p7-phase.md`, REJECT at `fccee6d9`, 4 major + 4 minor): all
eight verified FIXED at the pinned revision, each against source plus its pinning arm.**

- P7-1 (restart refills the budget and reissues codes) → fixed: the issued count is re-derived
  from the store via `count_signals_for_session(prefix, root_symbol=..., strict=True)`; pinned by
  the fresh-service-same-store arm.
- P7-2 (`save_signal` return discarded) → fixed: `saved = await save_signal(payload)`; falsy →
  ERROR log, no send; pinned by the degraded-store and strict-count arms.
- P7-3 (no structured join to the confirming episode) → fixed: `"confirming_at":
  fresh.at.isoformat()` in the payload; pinned by the JSONRenderer join-key round-trip and the
  microsecond round-trip arms.
- P7-4 (plan promised a no-restart kill switch) → fixed in the record: the plan and runbook now
  state the restart requirement (runbook step 10).
- P7-5 (runbook verified the file, not the process) → fixed: step 10 verifies the RUNNING process
  via the `episodes.ledger_priors` log stamp.
- P7-6 (a failed persist spends a budget slot) → fixed by the same store-derived count as P7-1:
  only saved rows count.
- P7-7 (`log_enabled` off silently disarms emission) → fixed: the boot warning at
  `main.py:2527-2533` now says "It also silences emission, whatever episodes.emission_enabled
  says: an unsubscribed runner sees no episodes, so nothing can ever arm."
- P7-8 (header drops tier/type) → adjudicated by D450 and implemented: header carries EPISODE +
  type; the Conviction line replaces Confidence; verified in the formatter arms.

**Codex gate (`docs/signal-redesign-p7-codex-gate.md`, fix-first at `46b434da`, 1 blocker + 3
major + 4 surviving mutants: all eight verified FIXED at the pinned revision.**

- Blocker (concurrent arms → duplicate `EP270826NY1`) → fixed: one asyncio.Lock across
  count → build → save; pinned by the gather arm asserting sequential codes.
- Major 1 (contract-narrowed count refills on a roll) → fixed: the count scopes on the product
  root, not the contract; pinned by the cross-contract arms.
- Major 2 (count error → 0 → duplicate code 1) → fixed: `strict=True` re-raises and the arm
  aborts loud; pinned by the ERROR-log arm.
- Major 3 (SYDNEY takes two prefixes across 22:00Z) → fixed: `_session_date =
  source_date_for(session_start(at))`; pinned by the literal `EP...SYD` arms at +15m/+1h/+2h.
- Mutant 1 (double-save survives) → killed by the one-arm-one-row arm.
- Mutant 2 (`like(f"{prefix[:8]}%")` survives) → killed by the two-sessions-one-date arm
  (test_episode_emission.py:366-367 asserts `EP250826NY1` AND `EP250826LON1`).
- Mutant 3 (`confirming_at` microsecond truncation survives) → killed by the microsecond
  round-trip arm.
- Mutant 4 (`"episode_type": self.side` survives) → killed by the episode_type-not-side arm.

**No prior finding stands unfixed.** Per the dispatch's weighting ("a finding a prior gate raised
that was NOT fixed is worth more than a new one"), the highest-value class is empty.

**Marking:** F1 PRIOR (the phase gate's deploy-ordering question and the runbook both own it; this
leg adds confirmation that the 8a/8b gate genuinely discriminates). F2, F3-minor, F4, F5, F6 NEW —
none appears in either prior gate.
