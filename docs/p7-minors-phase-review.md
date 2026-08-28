# P7 accepted minors (F4, F5, F2) - adversarial phase review

```
STATUS: complete
LAST UPDATED: all seven attack items settled; D457 and D458 read and checked against the code;
              .gitignore question resolved (no edit needed, reason below); cull finalised at
              14 raw -> 5 verified -> 9 refuted
CHECKED: src/booksmart/episodes/ledger.py (whole file), src/booksmart/signals/signal_code.py,
         src/booksmart/signals/repository.py (1-450), src/booksmart/signals/episode_emission.py,
         src/booksmart/signals/outcomes.py (join block), src/booksmart/ai/orchestrator.py
         (_rehydrate_directional_cooldown, _should_suppress_directional_signal, _CONFIDENCE_RANK,
         all three _last_directional_emission sites), src/booksmart/main.py (EpisodeEmissionService
         wiring), src/booksmart/config.py (load_episodes_config), src/booksmart/products/templates.py
         (EpisodesTemplate), src/booksmart/core/booksmart_data_models.py (BdSignalModel + indexes),
         src/booksmart/killzones/scheduler.py, scripts/replay_signal_construction.py,
         scripts/replay_emission_decision.py, tests/test_signal_code.py, tests/test_history_helpers.py,
         tests/episodes/test_ledger_config.py, tests/signals/test_episode_emission.py,
         tests/scripts/test_replay_signal_construction.py (session arm), every LedgerConfig(...)
         construction site in src and tests, docs/work-inventory.md D457 and D458,
         docs/signal-redesign-p7-council-consolidated.md:142-154,
         tasks/signal-redesign-implementation-plan-2026-08-22.md:7730-8010, .gitignore
CONFIRMED: 1 major, 4 minors. Cleared: F5 arithmetic, F5 ordering, F2 SQL, F2 live path,
           F4 derivation, scope drift against the council.
OUTSTANDING: nothing in the review. NOT DONE and it is a real gap: no test, ruff or mutation run
             was executed, because the Bash tool is dead in this session (see below).
```

## Verdict

**ACCEPT-WITH-FIXES.**

All three fixes are correct where they touch. F5's closed form is exact against the decay the ledger
actually applies, its boundary direction is right and `<=` would have been wrong, its ordering is
sound on every path. F2's three-valued predicate admits and excludes exactly the right rows on both
dialects, and it is fixed in the right place. F4 closes the drift it was raised for, in both copies.

One major gap survives verification. F2 wrote its premise into a shared constant's docstring - *"no
reader keyed on a real signal may take it"* (`src/booksmart/signals/signal_code.py:21-23`) - and then
enforced it in one of the three readers that will take an emission for an AI signal. The other two
are the offline replay harnesses, one of which is the same P5 calibration input F4 exists to protect.
Nothing is live today because `emission_enabled` defaults False and no EP row exists, which is why it
is a major and not a blocker; it fires silently on the first armed emission, which is precisely what
the plan's own NEXT item 3 is waiting for.

**No escalation to `opus-reviewer` at max.** The range touches no irreversible operation, writes
nothing under `config/`, `skills/`, `.env.prod` or `frontend/dist`, recreates no container, and does
not change the live emission path - it changes a boot-time read and two regexes. It reaches
production only through an image rebuild, which both decision rows state and which I confirmed
against the file set.

## Cull

**14 raw -> 5 verified (1 major, 4 minor) -> 9 refuted.** The refuted set is enumerated at the end
with the reason each one died, because most of them are the obvious attacks and a later reader should
not pay for them twice.

## Environment constraint, stated first because it bounds everything below

**The Bash tool is dead in this session.** Every invocation returns empty output at what the harness
reports as success, including a bare `echo test123`, `git --version`, `git log`, and
`git check-ignore -v`. Re-tested four times across the run, including once late. That is the
"broken toolset presents as a flake, so change route" case rather than something to retry.

Three consequences, and they are limits on this review rather than caveats:

1. **I could not read at `cbae7b2f`.** No `git show`, no `git diff a9157069..cbae7b2f`. The review is
   against the **working copy**, so every citation below carries an identifier as well as a line, and
   line numbers are working-copy numbers.
2. **I ran nothing.** No pytest, no ruff, no mutation pass, no boot smoke. Every claim here is a
   reading claim. Where I state arithmetic (F5's 4.64x margin, the
   `weight_loading_passive=0.008` counter-example) it was computed by hand and should be re-derived
   by whoever acts on it. **This is the single largest weakness of this review** and it is exactly
   the axis the reviewer brief says outranks my judgement.
3. **The concurrent-change hazard was resolved positively, not assumed away.** The plan's OPEN block
   (`tasks/signal-redesign-implementation-plan-2026-08-22.md:7956-7958`) quotes the two lines the
   Signal Lab change will touch **as they stand before it**: `repository.py:251`
   `^(\d{6}(?:ASIA|SYD|LON|NY|OFF))\d+$`, and `serializers.py:554`/`:529`
   `payload.get("status") or "ACTIVE"`. The working copy still carries the pre-change form of the
   regex - no optional `(?:EP)?` group inside the capture - so the Signal Lab edit had not landed
   when I read it, and the `repository.py` text I reviewed is F4's. That is a positive discriminator,
   which is the best available without git.

## The `.gitignore` line: no edit made, and that is the correct outcome

The dispatch asked for `!docs/p7-minors-phase-review.md` to be added. **It is already un-ignored and
the line would be dead weight.** `.gitignore:84` is `docs/*` - contents-excluded, not the directory
itself, which is the exclude-then-negate shape AGENTS.md says is the one that works - and
`.gitignore:148` is `!docs/*-review.md`. A gitignore `*` does not cross `/`, so that glob matches
`docs/p7-minors-phase-review.md` exactly. The precedent is on disk and is the same kind of document:
`docs/p5-outcome-scorer-phase-review.md` has no explicit negation and is tracked by this glob alone.

I also have no `Edit` tool in this dispatch, so adding the line would mean a whole-file `Write` of a
300-plus-line `.gitignore` on a tree two other sessions are committing to, for zero benefit, against
a repo memory that records `write_text` flipping every line ending into the object store. Confirm
with `git status --short docs/p7-minors-phase-review.md` when Bash is alive; it should show `??`.

---

## Findings

### [major] scripts/replay_signal_construction.py:622-630 (`run_db`) and scripts/replay_emission_decision.py:90-145 (`_FETCH_SQL`): two more readers take an episode emission for an AI signal, and one of them is the P5 calibration input F4 exists to protect

**Site 1**, `scripts/replay_signal_construction.py:622-630`:

```sql
SELECT signal_code, instrument, payload, generated_at
FROM booksmart_data.signals
WHERE generated_at >= :since AND signal_type IN ('LONG','SHORT')
ORDER BY generated_at
```

An emission matches that filter. `EpisodeEmission.to_signal`
(`src/booksmart/signals/episode_emission.py:86`) sets `"signal_type": self.side`, and
`BiasLedger.SIDES` (`src/booksmart/episodes/ledger.py:293`) is exactly `("LONG", "SHORT")`, so the
only predicate in the query cannot exclude one.

What then happens to it, each step verified in the file:

1. `_record_from_db_row` (`:527-564`) is called unconditionally at `:701` and hardcodes
   `"decision_kind": "emitted"` and `"eligible": True` (`:553-554`). Its own docstring at `:535-538`
   states the assumption in as many words: *"Every row here is an EMITTED LONG/SHORT signal ... a
   pathless one (no `placement_path`) is a genuine coverage gap that stays in the §3.5 #3
   denominator, counted uncovered."*
2. The emission payload carries **no** `placement_path`, `entry_price`, `stop_loss` or `targets`,
   deliberately - `EpisodeEmission`'s class docstring (`episode_emission.py:44-46`) says why:
   *"Carries no entry, no stop and no targets ... inventing the rest would put a trade instruction on
   a phone that no measurement supports."*
3. `replay_one` (`:175`) therefore computes `covered = isinstance(payload, dict)` = **False** while
   `eligible` (`:181`) stays **True**.
4. `build_report` (`:384-388`) computes `coverage_pct = 100 * len(covered) / len(eligible)`.

**Concrete failure.** GC's `emission_enabled` is armed. Over a week the ledger issues its budgeted 3
emissions per killzone against, say, 40 real AI signals. The next construction-replay run reports
coverage as `36/43 = 83.7%` where the true figure over signals that *can* carry a path is
`36/40 = 90.0%`. Nothing in the report separates the two populations, because `_session_of`
(`:130-135`) buckets every emission as `"UNKNOWN"` - the same silent `UNKNOWN` bucketing F4 was
raised to remove. F4 removed it for SYD signals; this reintroduces it for a whole second producer, in
the same file, three commits later.

**Site 2**, `scripts/replay_emission_decision.py:90-145`. `_FETCH_SQL` has **no `WHERE` clause at
all**; it reads every row of `booksmart_data.signals` and rebuilds `EmissionInputs` per row. An
emission has `confidence='LOW'`, no bias payload, and no `signal_attempts` row to join, so it enters
the Plan-1 emission-decision replay as a signal whose inputs come from the panel-None fallback.

**Why major and not blocker.** `LedgerConfig.emission_enabled` defaults `False`
(`episodes/ledger.py:91`) and the plan records zero emissions so far
(`tasks/signal-redesign-implementation-plan-2026-08-22.md:7929-7930`). No EP row exists, so neither
harness is contaminated today. It is latent and fires on the first armed emission.

**Change I would make.** One predicate in each query, built from the constant F2 already created
rather than a fourth hand copy of `'EP'`:

- `replay_signal_construction.py:626`: append
  `AND (signal_code IS NULL OR signal_code NOT LIKE :ep_prefix)` with the parameter bound from
  `EPISODE_CODE_PREFIX + '%'`.
- `replay_emission_decision.py`: the same predicate as the query's first `WHERE`.

Both need the `IS NULL` limb for exactly D458's reason: `NOT (NULL LIKE 'EP%')` is NULL, and these
tables carry pre-code rows. **That the same three-valued trap recurs at two more sites is itself the
argument for the predicate being a small helper in `signals/repository.py` rather than typed out
three times** - which is, precisely, the drift F4 was.

**Scope note, so this is not read as an unasked-for widening.** The council scoped F2 to the cooldown
anchor and the implementation honoured that. This is the answer to attack item 4, which asked whether
any other reader has the same bug and was missed. Two do. It is also strictly narrower than the OPEN
item the plan already carries (EP visibility in the Signal Lab), which is correctly parked as a
product-surface decision for the operator; this one has no user-visible surface and is a coding call.

### [minor] src/booksmart/episodes/ledger.py:165 (`LedgerConfig.__post_init__`): the boundary direction is correct but unpinned, and D457 claims otherwise

`survival_s < self.freshness_window_s` is right - I verified both halves of the inclusivity in item 1
below - but no arm sits **on** the boundary, so mutating `<` to `<=` survives the suite.
`tests/episodes/test_ledger_config.py:223-225` straddles at `boundary * 0.99` and `boundary * 1.01`,
and the mutation table at `tasks/signal-redesign-implementation-plan-2026-08-22.md:7797-7805` carries
M1 (invert) and M7 (wrong operand) but no operator-relaxation mutant.

**D457 asserts the opposite in `docs/work-inventory.md:486`:** *"both test arms sit ON it at 0.99x and
1.01x rather than at round numbers, because a statistic asserted only away from its boundary does not
pin where the boundary is."* Arms at 0.99x and 1.01x do not sit on the boundary; they straddle it,
which is the distinction that sentence's own second clause draws. The repo's standing lesson says the
same thing (`a-statistic-asserted-only-at-saturation`: *only an arm ON a boundary pins where it IS*),
and this very test file says it about `epsilon` at `:178-183`. So this is both an unkilled mutant and
a claim in the decision record the code does not support.

I am holding it at minor because `<` -> `<=` is close to an equivalent mutant: a config whose
`survival_s` equals `freshness_window_s` to float equality is not reachable from any realistic
template.

**Change I would make:** add `LedgerConfig(epsilon=boundary)` as an accepted config, which kills
`<=` directly and makes D457's sentence true; or, if it is judged equivalent, record it in the table
as a knowingly equivalent mutant with that reasoning, per the repo's "an equivalent mutant is a
prompt, not a pass" rule. Either way the D457 sentence needs correcting.

### [minor] tests/episodes/test_ledger_config.py:205-230 (`test_a_contribution_pruned_before_the_window_closes_is_refused`): every arm varies only `epsilon`, so a hardcoded `smallest` survives

The guard's whole justification is that the defect is a **relation between fields**, and both D457 and
the plan state it that way. But all three arms hold `LedgerConfig()` defaults and move `epsilon`
alone. Replace `ledger.py:160-163`

```python
smallest = min(getattr(self, f) for f in _WEIGHT_FIELDS.values()) * self.invalidated_fraction
```

with `smallest = 0.05 * self.invalidated_fraction` - a hand-copied constant, which is the
lowest-numbered defect shape in this very commit range - and **every arm still passes**, because
`weight_loading_passive` *is* 0.05 by default. M3 in the table (`min` -> `max`) does not reach it:
`max` still reads the fields, so it is a mutant on a different axis.

**What the hardcode would then allow.** A template setting `weight_loading_passive: 0.008` gives a
true `smallest` of `0.004`, below the shipped `epsilon` of `0.005`, so its smallest invalidation is
below the prune floor the instant it is filed and can never veto - the exact hazard the guard exists
for. With the hardcode the guard computes `0.025 / 0.005`, reports `survival_s = 4179s`, and accepts.

**Change I would make:** one arm that moves a *weight* rather than epsilon, which kills the hardcode
and exercises the relation from a second direction:

```python
with pytest.raises(ValueError, match="freshness_window_s"):
    LedgerConfig(weight_loading_passive=0.008)
```

Arithmetic by hand: `smallest = 0.004`, `log2(0.004 / 0.005) = -0.3219`,
`survival_s = -579.5s < 900`, so it raises; and `0.008 > 0` clears the per-field weight check at
`:151` first, so the message is `freshness_window_s` and not a weight name.

### [minor] tests/test_history_helpers.py:91-104 (`test_list_signal_sessions_groups_every_abbreviation_the_codes_can_carry`): the docstring claims more than the test does

The docstring at `:97` says "a sixth session added to the scheduler fails this test". It does not, in
one of the two ways a sixth session gets added.

Add `"TOKYO": 3` to `_SESSION_START_HOUR_UTC` (`src/booksmart/killzones/scheduler.py:124`) and a
TOKYO branch to `get_current_session`, but forget the `session_abbrev` branch. `labels` then contains
`TOKYO`; `session_abbrev("TOKYO")` falls through to `"OFF"` (`signal_code.py:41`); the inserted code
is `200626OFF1`, colliding with the one `OFF_HOURS` already produces; and because **both sides of the
assertion at `:104` are sets**, the duplicate collapses identically on both sides. Green, while every
TOKYO signal files under `OFF`. `tests/scripts/test_replay_signal_construction.py:322-325` has the
same shape and the same hole.

The system is covered - `tests/test_signal_code.py:37-59`
(`test_every_session_the_scheduler_emits_survives_into_a_valid_code`) asserts both
`sessions == {"SYDNEY", "ASIA", "LONDON", "NEW_YORK"}` and `abbrev != "OFF"`, and does fail on that
scenario. So this is docstring accuracy, not a coverage hole. The two F4 tests correctly catch the
*other* mode, a new abbrev reaching `session_abbrev` but not the regex copies, which is the mode F4
exists for.

**Change I would make:** correct the docstring to name what it pins, and add
`assert len(keys) == len(labels)` beside the set equality, which closes the collapse for free.

### [minor] docs/work-inventory.md:487 (D458, reversibility column): "one literal replaced at its single use site" understates it, and contradicts the plan on the same decision

D458's reversibility column reads *"One `where` clause, one new module constant, one literal replaced
at its single use site, plus tests."* The literal occupied **two** sites, both in
`src/booksmart/signals/episode_emission.py`: `session_prefix` at `:133`
(`f"{EPISODE_CODE_PREFIX}{...}"`) and `build` at `:174` (`EPISODE_CODE_PREFIX + build_signal_code(...)`).

The plan says so explicitly and in the opposite direction - DECIDED item 4 at
`tasks/signal-redesign-implementation-plan-2026-08-22.md:7871`: *"It replaces the literal at BOTH
sites, `session_prefix` as well as `build`."* So two records of the same decision disagree about the
size of the change, and the authoritative one - `docs/work-inventory.md` is the allocator and the
home for a `Dnnn` - is the one that is wrong.

Small, and `git revert` does not care. It matters because the reversibility column is what a future
reader consults to size a rollback, and because "how many places does this literal live in" is
exactly the question F4, one item earlier in the same range, was raised over.

**Change I would make:** amend D458's reversibility column to "one literal replaced at both its use
sites (`episode_emission.py` `session_prefix` and `build`)".

---

## Attack items: what I cleared, and how

### Item 1 - F5's closed form against the runtime decay: CLEARED

The dispatch and the plan both describe the ledger's decay as `exp(-dt/tau)`
(`tasks/signal-redesign-implementation-plan-2026-08-22.md:7917`). **It is not.**
`EvidenceContribution.decayed` (`src/booksmart/episodes/ledger.py:211-224`) is

```python
dt = max((at - self.at).total_seconds(), 0.0)
return self.weight * 0.5 ** (dt / half_life_s)
```

base-0.5 on the half-life, with no `tau` anywhere in the module. So the mismatch the dispatch was
hunting cannot exist: solving `|w| * 0.5**(t/H) = eps` gives `t = H * log2(|w|/eps)` **exactly**,
which is what `:164` computes. No approximation and no stray factor of `ln 2`.

`smallest` (`:160-163`) is genuinely the minimum possible contribution magnitude. `_signed_weight`
(`:514-527`) files `+base` for PROMOTED, `-base * invalidated_fraction` for INVALIDATED, and nothing
for EXPIRED; `invalidated_fraction` is clamped to `(0, 1]` at `:119`; so the invalidated form is
always the smaller of the two, for every episode type.

**Boundary direction, and `<=` would have been wrong.** `_prune` (`:558`) keeps on
`abs(decayed) >= epsilon` and `_fresh_confirmation` (`:466`) admits on
`(at - c.at).total_seconds() <= window`. **Both are inclusive**, so a contribution at exactly
`survival_s == freshness_window_s` is still held *and* still in-window - that config is fine and must
not be rejected. The guard raises only on strict `<`. Correct, and this is the one place where the
shipped operator is right and the intuitive fix would have been a regression.

**Can the guard reject a config that is in fact fine?** Three shapes tried, none a false positive:
- `epsilon` above the boundary: the smallest invalidation is genuinely pruned before the window
  closes. Correct rejection.
- `invalidated_fraction` small (0.05): `smallest = 0.0025 < epsilon`, `log2` negative, `survival_s`
  negative, rejected - correctly, since such a contribution is under the prune floor when filed.
- Shipped defaults: `min(weights) = 0.05`, `smallest = 0.025`, `log2(5) = 2.3219`,
  `survival_s = 4179.5s` against 900s. **4.64x**, reproducing D457's corrected figure exactly, and
  refuting the council's 3.5x. D457's companion figure also checks: the un-invalidated case at 0.05
  survives 5979.5s, **6.64x**, and the two differ by exactly 1800s because halving is exactly one
  half-life. Its stated boundary `0.025 * 2**(-900/1800) = 0.0176777` checks too.

The only over-strictness is deliberate conservatism: the guard bounds the *smallest possible*
invalidation even on a product whose tape never produces one. That is the right direction for a
guard whose failure mode is a silently disabled veto.

**One operational consequence worth naming, and it is a consequence of the change being right rather
than a defect.** `EpisodesTemplate` (`src/booksmart/products/templates.py:232-250`) carries
`epsilon`, `invalidated_fraction`, `freshness_window_s` and every weight, and
`load_episodes_config` (`src/booksmart/config.py:709-716`) passes all of them straight into
`LedgerConfig`. So the first `episodes:` block anyone writes is a `config/` live-bind-mount edit that
can now **crash the boot** rather than run wrong. D457 chose that deliberately and rejected the silent
clamp with reasoning I agree with. But whoever writes that block must validate it through
`LedgerConfig` from inside the container before the file lands on the mount, which is the 2026-08-14
incident shape and is not called out in either record.

### Item 2 - F5's ordering: CLEARED

`__post_init__` (`:94-173`) contains **no `return` statement on any path** - every check either raises
or falls through - so there is exactly one route to the guard and no early exit can skip a
prerequisite. The four fields it reads are each cleared above it: `decay_half_life_s` and
`freshness_window_s` positive at `:111-116`, `epsilon` non-negative at `:117-118`,
`invalidated_fraction` in `(0, 1]` at `:119-126`, every weight positive at `:149-156`.

The comment at `:157-158` gives two reasons and **both are real**, which I checked rather than took.
The second is the load-bearing one: `test_a_prior_outside_its_range_is_refused`
(`tests/episodes/test_ledger_config.py:352-366`) matches on the **field name**, and the F5 guard's
message names `freshness_window_s`. Had it run first, the `epsilon=-0.001` and
`invalidated_fraction=0.0` cases would have raised a message naming the wrong field and failed that
arm. Ordering is correctness here, not tidiness.

### Item 3 - F2's SQL: CLEARED, on both dialects

`or_(SignalModel.signal_code.is_(None), ~SignalModel.signal_code.startswith(EPISODE_CODE_PREFIX))` at
`src/booksmart/signals/repository.py:142-145`. `signal_code` is `Column(Text, nullable=True)`
(`src/booksmart/core/booksmart_data_models.py:67`), so the NULL case is real and not hypothetical.

Truth table, identical on SQLite and Postgres because both give `NULL LIKE x` -> NULL and
`NOT NULL` -> NULL, and a WHERE clause admits only TRUE:

| row | `code IS NULL` | `NOT (code LIKE 'EP%')` | `OR` | kept |
|---|---|---|---|---|
| `signal_code = NULL` | TRUE | NULL | TRUE | yes |
| `signal_code = 'EP250826NY1'` | FALSE | FALSE | FALSE | no |
| `signal_code = '250826LON3'` | FALSE | TRUE | TRUE | yes |

The `IS NULL` limb restores **exactly** the rows a bare negation drops and no others: its only TRUE
case is `code IS NULL`, which is precisely the case where the other limb evaluates to NULL rather
than FALSE. No over-restoration is possible.

**`startswith` escaping.** SQLAlchemy renders it as `LIKE <param> || '%'` and does not escape the
operand without `autoescape=True`. `EPISODE_CODE_PREFIX = "EP"` (`signal_code.py:24`) contains
neither `%` nor `_`. Stored codes sit on the **value** side of `LIKE`, not the pattern side, so a `%`
in a stored code cannot change the match - I checked that direction specifically because it is the
intuitive place to look and it is a dead end. The residual is only that a future prefix constant
containing `_` would silently become a wildcard; I am not raising it, because no such constant exists
and the design rules here forbid speculative hardening.

**SQLite-versus-Postgres, plainly: the gap does not matter here.** The one real divergence is that
SQLite's `LIKE` is ASCII case-insensitive by default while Postgres's is case-sensitive, so
`'ep250826NY1'` would be excluded on SQLite and kept on Postgres. No path can produce that state:
`build_signal_code` (`signal_code.py:49-51`) emits six digits first, `session_abbrev` (`:27-41`)
returns only uppercase literals, and the prefix is a module constant. No arm asserts on a
lowercase-prefixed row, so there is no test that would pass on SQLite and fail on Postgres.

### Item 4 - F2's completeness across the other readers

Three of the five the dispatch named are correctly untouched, **and one of them must not be touched**,
which is the part worth carrying:

| reader | should F2 have touched it | why |
|---|---|---|
| `count_signals_for_session` (`repository.py:209-248`) | **No - and filtering it would break the emitter** | It is the EP sequence allocator. `EpisodeEmissionService.on_armed` (`episode_emission.py:225-234`) calls it with `emitter.session_prefix(...)`, which is `EP` + DDMMYY + abbrev (`:129-134`), so the count of EP rows is what issues the next EP code. Excluding EP here would reset the emission sequence to 1 on every restart and reissue codes already sent to a trader. The two producers are already separated by the prefix in both directions: `LIKE '250826NY%'` cannot reach `EP250826NY1`, and vice versa. |
| `list_signal_sessions` (`:254-300`) | No, genuinely out of scope - **confirmed, not agreed with** | `_SESSION_PREFIX_RE` is anchored `^(\d{6}...)`, so an EP code fails on its first character and is `continue`d at `:288-289`. The exclusion is structural and predates F2 rather than being something F2 relied on. That EP rows are therefore invisible in the Signal Lab is real, and it is already carried as the plan's OPEN item at `:7945-8009` with both readings costed - correctly parked, since it is a product surface. |
| `list_signals` (`:303-331`) | No - **confirmed** | `LIKE '{session}%'`, where `session` can only come from `list_signal_sessions`, which never emits an `EP…` key. Under the plan's recommended reading A this site is already correct and must not change, which the plan states at `:7975-7978`. |
| `get_signal_by_code` (`:334-359`) | No | Exact match on a code the UI can only have obtained from the two listers above, neither of which surfaces one. |
| `load_active_signals` (`:158-206`) | No, though the immunity is at the payload layer | The SQL admits an emission (`signal_type IN ('LONG','SHORT')` matches the side); only the Python filter at `:203` (`payload.get("status") != "ACTIVE"`) drops it. That is deliberate and documented at `episode_emission.py:79-82`, and pinned from **both** sides by `tests/signals/test_episode_emission.py:150-165`, which shows the same payload *with* a status IS rehydrated. Correct as it stands. |
| `outcomes.py` (`:87-104`) | No | Joins `signal_events.signal_id == signals.signal_code` and filters `update_type == 'TARGET_HIT'`. An emission has no lifecycle and therefore no events, so it cannot join. |
| `update_signal_payload` (`:70-115`) | No | Keyed on an in-memory signal id from the lifecycle, which an emission never enters. |
| **the two replay harnesses** | **Yes - the major above** | |

**And the live path is clean, checked rather than assumed.** The only write to
`_last_directional_emission` besides the rehydrate is `orchestrator.py:1801-1805`, on the AI emit
path. The emission service is wired `deliver=bot.broadcast_signal` (`src/booksmart/main.py:3430`),
straight to Telegram, so a live emission never reaches the orchestrator's anchor at all. The boot
rehydrate was genuinely the only contamination route and F2 closes it.

**D458's bidirectional blast-radius claim holds**, and I re-derived it rather than inheriting it.
`_should_suppress_directional_signal` (`orchestrator.py:2073-2092`) returns
`_CONFIDENCE_RANK.get(confidence, 0) <= _CONFIDENCE_RANK.get(previous_confidence, 0)` with
`_CONFIDENCE_RANK = {"LOW": 0, "MEDIUM": 1, "HIGH": 2}` (`:169`) and the emission at
`"confidence": "LOW"` (`episode_emission.py:87`). Same side: only a subsequent LOW is over-suppressed,
since MEDIUM and HIGH escalate past rank 0 - bounded, as D458 says. Opposite side:
`signal_type != previous_type` short-circuits at `:2087`, nothing is suppressed, and the genuine
anchor has been displaced. DECIDED item 3's conclusion that the fix belongs in the query is right for
the reason given: a caller-side skip would leave the anchor unset whenever an EP row is newest,
reopening the defect the rehydrate exists to close.

### Item 5 - the two mutation arms

**F5's M4 arm** (`tests/episodes/test_ledger_config.py:230`,
`assert LedgerConfig(epsilon=0.0).epsilon == 0.0`): **genuine, not mutant-specific.** `epsilon == 0`
is a legal config by `:117`, the guard must skip it because a zero epsilon prunes nothing (`_prune` at
`:558` keeps everything on `abs(x) >= 0`), and the arm asserts exactly that construction succeeds. It
also kills the neighbouring relaxations I tried on paper: `> 0` -> `>= 0` dies the same way, on
`ZeroDivisionError`; `> 0` -> any higher threshold dies on the `pytest.raises` arm two lines above.
The assertion body `== 0.0` is trivially true once construction succeeds, so the arm's real content is
"does not raise" - which is the behaviour, so that is fine rather than weak.

**F2's N4 arm** (`tests/signals/test_episode_emission.py:260-279`,
`test_a_legacy_row_carrying_no_code_is_still_eligible`): **genuine.** It inserts a real
`signal_code IS NULL` AI row via `_insert_ai_signal(..., coded=False)` (`:171-193`), saves a newer EP
row, and asserts the NULL row comes back. Replacing the `is_(None)` limb with a false one empties the
result set and the arm dies on `assert latest is not None`. The neighbouring mutant `is_(None)` ->
`isnot(None)` dies too, but on the *first* arm rather than this one: it short-circuits the OR to TRUE
for the EP row, which then wins on recency.

The paired control `test_the_same_payload_without_the_prefix_would_be_the_anchor` (`:240-257`) earns
its place and is not decoration: it pins the discriminator to the **prefix** specifically, so an
implementation keyed on `confidence == "LOW"` or on the `episode_emission` payload key - both of
which the emission also carries, and both of which would pass the primary arm - fails. That is the
"positive control can be the defect" trap handled properly.

The precondition at `:233` (`assert await _newest_code(bd_session) == emission.code`) is the other
thing worth crediting: it converts the host's coarse clock (DECIDED item 6, D458's tie measurement)
from a flake into a loud precondition failure.

**Mutants the tables should have included and did not:** the two written up as minors above - `<` ->
`<=` on `ledger.py:165`, and a hardcoded `smallest` on `:160-163`. For F2 I could not construct a
surviving mutant that the five in the table plus the two new arms fail to kill; N1/N3/N5 plus the
prefix control cover the predicate densely.

### Item 6 - F4's derivation: CLEARED, with the docstring minor above

Both copies now carry `SYD`: `src/booksmart/signals/repository.py:251`
(`^(\d{6}(?:ASIA|SYD|LON|NY|OFF))\d+$`, capturing date+abbrev) and
`scripts/replay_signal_construction.py:59` (`^\d{6}(ASIA|SYD|LON|NY|OFF)\d+$`, capturing the abbrev
alone). Both alternations now match `SIGNAL_CODE_RE` (`signal_code.py:19`). The differing capture
groups are correct for their callers - `list_signal_sessions` wants the session key, `_session_of`
wants the bucket label - and each test asserts against its own caller's shape rather than against a
shared assumption.

`session_abbrev` is closed as the sole producer: `build_signal_code` (`:49-51`) takes an
already-abbreviated string, and both mint sites route through it - the orchestrator's, pinned by
`tests/ai/test_orchestrator_attempts.py:29`, and the emitter's at `episode_emission.py:131` and
`:176`.

### Item 7 - breakage, orphans, unsupported claims, and scope drift

**Nothing in the range breaks an existing construction.** I enumerated every `LedgerConfig(...)` call
site in `src` and `tests`. The non-default ones vary `conviction_threshold`
(`tests/episodes/test_episode_runner.py:2801`, `:2900`, `:3056`, `:3114`) and one varies
`weight_stop_run_reclaim=0.25` (`tests/episodes/test_ledger.py:410`). None lowers the *minimum*
weight, so `min(...)` stays 0.05 and the guard passes on all of them. `src/booksmart/config.py:709-716`
and `src/booksmart/episodes/ledger.py:305` build defaults. `src/booksmart/signals/episode_emission.py:37`
reads a field off a default instance.

**No orphans.** F2's constant replaced the literal at both its sites; no import, symbol or branch was
left behind by any of the three changes.

**No silent scope drift against the council** - and each of the three departures is declared:
- F4: the council named one regex (`docs/signal-redesign-p7-council-consolidated.md:148`,
  `signals/repository.py:238`); the fix touched two. Declared at plan `:7772-7777`. Correct widening,
  same defect, found by looking for the copy.
- F5: the council said 3.5x margin (`:151`); the implementation recomputed 4.64x and D457 flags the
  correction as its own number. I reproduced 4.64x independently.
- F2: the council located the fix in the caller (`:144`, `ai/orchestrator.py:4161-4191`); the
  implementation put it in the query. Declared as DECIDED item 3 and as a rejected alternative in
  D458, with reasoning I verified is correct.

**Claims in D457 and D458 the code does not support:** two, both minor and both written up above -
D457's "both test arms sit ON it", and D458's "one literal replaced at its single use site". A third,
sub-minor and not worth its own entry: D457 says the defect is *"a relation between four of them"*.
It is five - `min(weights)`, `invalidated_fraction`, `epsilon`, `decay_half_life_s` and
`freshness_window_s` - since rearranging the predicate to `smallest / epsilon < 2**(W/H)` leaves both
`W` and `H` in it. The conclusion ("no per-field bound could catch it") holds either way.

**One rejection reasoning is inapplicable rather than wrong.** D458 rejects keying on
`payload["episode_emission"]` partly because *"it is a JSONB field with no index, while
`ix_bd_signals_signal_code` already exists"*. The index does exist
(`src/booksmart/core/booksmart_data_models.py:73`), but a `NOT LIKE 'EP%'` predicate cannot use a
btree index anyway, so it does not help this query. The decision is still right on its other stated
ground - the code prefix is what the emitter itself guarantees, where the payload key belongs to P7's
shape - so this is a note, not a finding.

**Out of scope, noticed, not acted on** (repo rule: mention, do not delete):
`scripts/backfill_signal_codes.py:86` and `:90` call `session_abbrev(row.killzone, None)` and
`session_abbrev(None, _session_for(generated_at))` - two positional arguments against a one-argument
signature (`signal_code.py:27`). That script raises `TypeError` on any run. It is a one-time backfill
that has already run, the signature change is recorded at `docs/work-inventory.md:1077`, and it long
predates this range. It is not F4's, and nothing here made it worse.

---

## Refuted (9)

Each was raised against the code and did not survive. Recorded so a later run does not re-pay for
them.

1. **"F5's `log2` disagrees with an `exp(-dt/tau)` runtime decay."** The dispatch's own premise. There
   is no `exp` and no `tau`; `decayed` (`ledger.py:224`) is literally `0.5 ** (dt / half_life_s)`, so
   the closed form is exact. Refuted by reading the decay.
2. **"`<` should have been `<=`."** Inverted. `_prune` and `_fresh_confirmation` are both inclusive at
   the boundary, so `<=` would reject a config that is fine. The shipped operator is right. (What
   survives is that nothing *pins* it - a different claim, and the minor above.)
3. **"The guard reads a field an early return can skip."** There is no `return` in `__post_init__` at
   all, on any path.
4. **"`startswith` could be defeated by a `%` or `_` in a stored `signal_code`."** LIKE wildcards act
   on the pattern side, and the pattern is a two-letter module constant.
5. **"The SQLite-versus-Postgres gap makes F2's tests unrepresentative."** The only divergence is
   `LIKE` case sensitivity, and no code path can produce a lowercase `ep` prefix.
6. **"`load_active_signals` has F2's bug and was missed."** Its SQL does admit an emission, but the
   payload-status filter at `:203` drops it, deliberately, documented, and pinned by a two-sided test.
7. **"`count_signals_for_session` should have been filtered too."** The opposite: filtering it would
   break the emission sequence allocator, which counts EP rows on purpose, and would reissue codes
   already sent to a trader. Worth recording as refuted rather than merely absent, because it is the
   change a reader who takes F2's rule literally would make first.
8. **"A NaN `epsilon` slips the F5 guard."** True in mechanism - `nan < 0` is False so `:117` passes,
   `nan > 0` is False so the guard skips, and `_prune`'s `abs(x) >= nan` then drops everything, giving
   a silently dead ledger. Refuted as a finding on three grounds: it is reachable only by writing the
   YAML 1.1 float literal `.nan` (a plain `nan` resolves to the *string* and dies on the comparison
   instead), it is pre-existing rather than introduced by F5, and the identical hole exists for every
   other numeric field in the dataclass, so it is not a property of this change.
9. **"F5's guard breaks an existing `LedgerConfig` construction."** Enumerated all six non-default
   sites in `src` and `tests`; none lowers the minimum weight, so all six still pass.

---

## What I verified, and what I could not

**Verified by reading, with the file and identifier cited at each claim:** the decay form and the
closed form; the inclusivity of both boundary comparisons; the absence of any early return in
`__post_init__`; the three-valued truth table; the `signal_code` nullability and its index; every
`LedgerConfig` construction site; every reader of the `signals` table in `src` and `scripts`; the
single consumer of `load_latest_signal`; both writers of `_last_directional_emission`; the emission
service's delivery wiring; both regex copies against `SIGNAL_CODE_RE`; the derivation closure of
`session_abbrev`; D457's four arithmetic figures (4.64x, 6.64x, the 1800s gap, the 0.0176777
boundary), each reproduced independently.

**Could not check, and this is the honest limit of this review:**

- **No test run, no ruff run, no mutation pass, no boot smoke.** The Bash tool returns empty output on
  every invocation in this session. The plan reports `7079 passed, 27 skipped` at `f6b77ef3` and
  `7081 passed, 27 skipped` at `64b04b51`; I could not confirm either, nor the ruff `--no-cache`
  gate, nor re-run a single mutant. **Every mutation judgement above is analytic, not executed.**
- **Could not read at `cbae7b2f`.** Citations resolve against the working copy. The one line the
  dispatch warned was moving (`repository.py:251`) was confirmed to still hold its pre-Signal-Lab
  form by matching it against the plan's own quotation of that text.
- **Could not run `git check-ignore`** to confirm the report path is tracked; the conclusion that
  `.gitignore:84` plus `:148` already un-ignore it is structural, and has `docs/p5-outcome-scorer-phase-review.md`
  as a working precedent on disk.
- **No production data.** Whether any `EP`-prefixed row already exists in `booksmart_data.signals` is
  stated from the plan's own log observation (zero emissions as of 22:58Z) and from
  `emission_enabled` defaulting False, not from a query.
