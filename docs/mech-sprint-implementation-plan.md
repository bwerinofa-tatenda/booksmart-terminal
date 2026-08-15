# Mechanization sprint — implementation plan

**Status:** LOCKED. Written 2026-08-04. Supersedes the M-series scoping in `docs/work-inventory.md`
CRITICAL PATH §504+ where the two disagree.

**Goal, unchanged:** signals emit with **no LLM call in the decision path**.

**Authorship note:** the `opus-planner` dispatch for this plan terminated on a session usage limit before
writing anything. This plan was written directly from the same verified inputs. Every load-bearing claim
below was produced by a command run this session; where something is *not* verified it is labelled
**UNVERIFIED** and turned into an explicit investigation task rather than a design assumption.

---

## 1. The problem, stated honestly

### 1.1 The contradiction at the centre of the sprint

**The "mechanical" directive is mechanical only in its RULES. Its INPUTS are LLM output.**

Verified chain, every link read in `src/`:

```
ai/specialists/runtime.py:244,299   _generate_text_with_fallback(...)      <- an LLM call
        -> text
ai/specialists/runtime.py:333       parse_finding(key, text)
ai/specialists/contract.py:171-211  -> Finding(state=...) only if STATE in STATE_ENUMS[key]
ai/mech_directive.py                inputs.findings[key]
ai/mech_directive.py:362            _fstate(f) -> None if f is None or f.degraded
ai/mech_directive.py  R1..R8        _fstate(svi)=="ABSORBING", _fstate(delta)=="DIVERGENT",
                                    _fstate(large) in {"ABSORBED","CLIMAX"},
                                    _fstate(liq)=="ABSORPTION_WALL", _fstate(svi)=="CHOPPY",
                                    _fstate(liq)=="BREAKOUT", _fstate(vp)!="CONTINUATION", ...
        -> regime -> bias -> n = _dims_for_side(bias) (:671) -> conviction
```

Every rule is a predicate over an LLM-assigned state label. Remove the specialists and every `_fstate()`
returns `None`, **no rule can fire**, and `BALANCE / NEUTRAL / WAIT` is not a bug — it is the only
reachable output.

Measured: **586 of 614** `staging_mech_directives` rows are `BALANCE/NEUTRAL/WAIT` (95.4%).

**Consequence: M1's root cause and M4's goal are in direct opposition.** M1 was root-caused as "repair
specialist degradation so all five dimensions report". M4's goal is "remove the specialists". You cannot
do both. This is why `51ce0ab` produced silence instead of mechanical signals, and it is the thing this
sprint actually has to solve. Resolution is Decision B and Phase 2.

### 1.2 The four LLM dependencies in the decision path

M4 is not one switch. There are four distinct dependencies, and all four must be replaced:

| # | dependency | where | replaced by |
|---|---|---|---|
| D1 | **Senses** — dimension STATEs feeding every rule | `specialists/runtime.py` → `mech_directive` inputs | Phase 2 (mechanical classifiers) |
| D2 | **Candidate creation** — micro *creates* the signal, mech only gates it | `orchestrator.py:1331` → `:1348` → `:1352` `_parse_signal_response` | Phase 4 |
| D3 | **Price geometry** — stop/targets exist only as regex over LLM prose | `_extract_trade_plan`; `signal["stop_loss"]` has exactly ONE writer, `stop_match.group(1)` | Phase 3 |
| D4 | **The live-loop gate** — the loop requires a *specialist* bias to run at all | `main.py:5031-5046`, before `build_context` at `:5049` | Phase 5 |

D2 is why "just emit anyway when the LLM fails" was refuted twice and M0 was deleted: the mechanical
layer gates a micro-produced candidate, it never produces one. The veto is already total
(`orchestrator.py:3107` ends `except Exception: … return None`), so there was never a veto to harden.

### 1.3 Current production state — measured, not assumed

Verified inside the running containers via `load_ai_config()`:

```
brief_mode           = 'mech_shadow'   <- env-set in ALL THREE containers, overrides the new default
specialist_enabled   = False           <- env UNSET, so it takes 51ce0ab's new False default
value_reject_enabled = False
```

> **Only half of `51ce0ab` ever took effect.** It flipped the `brief_mode` *default* `shadow` → `mech`,
> but all three containers set `AI_BRIEF_MODE=mech_shadow` explicitly, so that change is **inert in
> production**. Prod was on `mech_shadow` before the commit and is on `mech_shadow` now. The entire
> 5-day outage is attributable to **one variable**: `AI_SPECIALIST_ENABLED` defaulting to `False`.
> Any statement that "we switched to mech mode and it broke" is wrong.

**Nothing has emitted since 2026-07-30 14:50Z.** Last directional signal 07-30 13:02 — *before* the
cutover. 0 `EMITTED` in 884 post-cutover attempts. 269 directional signals ever.

### 1.4 What `51ce0ab` actually left behind

- `brief_mode` default flip — **inert** (see above).
- `AI_SPECIALIST_ENABLED=False` default — **the outage**.
- `_fill_mechanical_trade_plan` ATR placeholder — **has never executed in production, not once**, because
  nothing reaches it. Stop = 1.5× the live 15m range from `ladder["15m"]["range_points"]`
  (`indicators/delta/tracker.py:414`) — a single window's travel, **not** an averaged ATR. Targets
  1.5/3.0/4.5× (1R/2R/3R). Two context keys inside it are guesses.
- Tests, mutation checks and the full suite **explicitly waived**.

### 1.5 M5 baseline (DONE — `docs/mech-m5-error-baseline.md`)

- True pre-cutover `PIPELINE_ERROR` rate, bias-gate skip excluded: **1,821 / 8,152 = 22.3%**.
- Of the 58 rows that carry a message (M0b landed 07-25; ~97% of history predates it and is
  undiagnosable), **every single one is an LLM failure** — 51 model-chain exhaustions, 7 slot-budget
  exhaustions (two already ~132s over budget). **Roughly a fifth of all signal attempts were lost to the
  LLM dependency itself.** This is the strongest evidence for the sprint.
- Emission rate to match: **300 EMITTED / 8,199 = 3.7%**.
- **Defect:** all 881 post-cutover "errors" are `NO_CURRENT_SPECIALIST_BIAS` with NULL `error_message` —
  a deliberate `continue` recorded as `outcome='PIPELINE_ERROR'`. Idling reports as crashing. Fixed in
  Phase 0.

### 1.6 LLM chain health (probed live 2026-08-04)

| leg | model | verdict |
|---|---|---|
| specialist primary | `deepseek-v4-flash` | **OK** — the HTTP 402 in the record is RESOLVED |
| micro/brief primary | `deepseek-v4-pro` | OK |
| veto primary **and** fallback[0] | `qwen3.7-plus@alibaba` | **FAIL — 403 "Access to model denied"** |
| specialist / veto fallback | `nvidia/nemotron-3-super-120b-a12b:free` | OK |
| brief fallback | `nvidia/nemotron-3-ultra-550b-a55b:free` | OK |

The veto's primary *and* first fallback are the same 403-denied model, so two of three legs are dead and
it serves on the free OpenRouter leg alone. Context for sequencing, not work to schedule — Phase 6 retires
the veto rather than repairing it.

> **Probe method matters.** Two earlier passes reported the entire fleet down; both were probe artifacts —
> `max_tokens=8` starves a reasoning model, and the response field is **`AIResponse.text`**, not
> `.content` (`ai/providers.py:162-172`), which silently yields `""`. Any health check this plan
> prescribes must read `.text` and give reasoning models real token headroom.

---

### 1.7 The mechanical stop ALREADY EXISTS, and is blocked behind an unreachable checkpoint (found 2026-08-04)

Phase 3 was scoped as "build mechanical price geometry" on the assumption that none existed. That is
wrong. `signals/construction.py` already computes a fully mechanical, per-product, doctrine-compliant
structural stop: `stop_reference` (recipe anchor / break extreme) → `_away(direction, stop_reference,
params.stop_buffer_ticks, params.tick)` (`:780`), with `risk_ticks` and the `low_risk_cap_ticks` check
already enforced (`:1465-1475`). It is wired into the orchestrator at `:2088` (`build_construction_menu`)
and `:2091` (`assess_construction`).

**It runs on every cycle and is never applied.** All three product profiles ship
`features.archetype_construction: shadow` (`config/profiles/{gc,es-draft,nq-draft}.yaml`), so the
structural stop is computed purely as a counterfactual.

Promotion is refused at config load by a guard that is explicitly temporary:

```python
# profiles.py:217-224 — "Temporary pre-checkpoint guard (Commits 2/3, §1.3): enforce is never
# runnable until the operator soak checkpoint approves it (Commit 4 removes this line)."
if archetype_construction == "enforce":
    raise ProfileError("Plan4 enforce unavailable before operator checkpoint …")
```

That checkpoint is the one recorded as **structurally unreachable** — it was gated on shadow divergence
evidence that could not accumulate (`construction.divergence` fired twice in ten days).

**⚠ But removing the guard would NOT unlock the structural stop, and it is important not to plan as if it
would.** The menu is empty *upstream* of the mode flag. Measured by replay of 2,688 stored ctx slots
(2026-07-30): one missing ctx input → 18,073 of 18,081 `last_scenario` NULL → all 141 confirmations land
tier B → every recipe except `VP_EDGE` requires tier A → 100% rejected, **0 candidates**. And `VP_EDGE`,
the one tier-free recipe, cannot fire either because `value_reject_enabled=False` makes `VALUE_REJECT`
unproducible. So there are **two locks in series**, and the profile guard is the second one.

**Correct sequencing, therefore:** restore the missing ctx input (making the menu non-empty) *before* the
mode flag is worth touching at all. Flipping the guard first would change live trading behaviour on GC —
and, via the cross-mode matrix (`profiles.py:226`), force `emission_decision` shadow→enforce on ES/NQ —
in exchange for nothing.

**STATUS: OPEN, and lower priority than it first appeared.** Phase 3 is scoped to work entirely without
the construction path, and must not touch `config/profiles/*` or the guard.

---

## 2. Decisions

The operator delegated these ("where extra decisions are needed I'll go with your recommendations").
Each is ruled, with reasoning and reversibility. **None is deferred back.**

### Decision A — Restore emission now, by re-enabling specialists. ✅ RULED: YES

Set `AI_SPECIALIST_ENABLED=true` on all three services and recreate.

**Reasoning.** Four independent arguments converge:
1. The system has been dark 5 days and emission is the operator's felt problem.
2. The cost is **one environment variable and a recreate** — no code change, and prod never left
   `mech_shadow`, so it undoes no mechanization work.
3. It is now evidence-backed rather than a gamble: `deepseek-v4-flash`, the specialist primary, is
   **healthy today** (§1.6). The 402 that killed it in July is resolved.
4. **The decisive one:** Phase 2 has to validate mechanical STATE classifiers against *something*. Live
   specialist Findings are the only available ground truth. Restoring specialists does not merely restore
   service — it **generates the parity corpus the sprint's central phase depends on**. Leaving prod dark
   would force us to build the classifiers blind and validate them after cutover, which is exactly the
   shape that produced `51ce0ab`.

**Reversibility:** high. Remove the variable, recreate. No migration, no data change.

**Cost accepted:** temporarily re-introduces the LLM we are removing. That is correct — it is removed for
good at Phase 6, on evidence, rather than by a flag flip that was never validated.

### Decision B — M1 is subsumed into M4, not fixed separately. ✅ RULED

M1's prescribed fix ("repair specialist degradation") is **obsoleted** by mechanization: repairing the
LLM specialists is work on a component being deleted.

But M1's *finding* survives and becomes a **design constraint**: a directional regime is effectively
unreachable below 5 evidence lines, because 5 is a **complete panel** (the six specialists fold to five
dimensions — `svi`+`cumulative_delta` collapse in `fusion.py`; the evidence list caps at 5). One degraded
dimension forces BALANCE.

**This is precisely why mechanization fixes M1 by construction.** Mechanical classifiers are
deterministic and locally computed: no timeouts, no 402s, no warm-up-dependent LLM prose. Panel
completeness goes from the measured degradation profile (`svi` 80% degraded, `options` 50%, `liquidity`
40%) to ~100% whenever the underlying ctx data exists. M1 is therefore an **outcome** of Phase 2, not a
blocker in front of it.

**Record:** M1 closes as *"subsumed into M4; root cause resolved by construction, not by repair."*
Work-inventory must stop calling it a hard blocker.

> ### ⚠ CORRECTION 2026-08-04 — Decision B's stated mechanism was WRONG (Phase 1 audit)
>
> **"One degraded dimension forces BALANCE" is not in the code.** A degraded dimension simply drops `n`
> by one on the conviction ladder (`mech_directive.py:670-679`). I inherited that framing from the M1
> write-up and did not verify it. The truth is more favourable — and it relocates the risk:
>
> **The real single point of failure is `svi`.** `_select_regime` requires
> `svi_state ∈ {TRENDING_LONG, DRIFT_LONG}` before any `CONTINUATION_*` regime can be selected
> (`mech_directive.py:822-835`). No `svi`, no continuation regime, regardless of what the other five say.
>
> **Consequence for Phase 2: build `svi` FIRST.** It is both the single point of failure and — per the
> audit — the most computable dimension of the six. The plan's original "order by tractability" is
> superseded by "order by `svi` first, then tractability".
>
> The Phase 1 hard-stop check (below) **did not fire**: all five folded dimensions produce a non-degraded
> `Finding`, because every enum's DEFER member is computable. `_fstate()` therefore never returns `None`
> and the "permanently BALANCE" failure mode does not occur. Only `volume_profile` cannot cast a vote.

### Decision C — Replace the ATR placeholder with a real averaged ATR. ✅ RULED

**Not** keep-and-verify. Reasons: it has never executed, so "verify" has nothing to observe; it uses one
window's high-low travel, which is noise, not an ATR; and Phase 3 must build mechanical price geometry
anyway (D3). Shipping a never-run placeholder as the sole stop source on the live emission path is not
acceptable.

Build a genuine averaged true range from `minute_bars` (populated, and already the basis of the ladder),
and make mechanical geometry the **sole writer** of `stop_loss` and `targets`, retiring the regex.

**Reversibility:** medium — it is a live-emission behaviour change. ~~Ships shadow-first with a parity
record (Phase 3), enforced only after the shadow diff is read.~~ **Superseded 2026-08-04 by the operator's
no-shadow ruling: straight to live, verification concurrent with live rather than a gate before it.**

---

#### 🔴 CORRECTION 2026-08-04 — "ATR as the stop" is OVERRULED

The ATR half of this decision stands. **"Make the ATR the sole writer of `stop_loss`" does not.**

Measured, not argued:

| product | `low_risk_cap_ticks` | = points | avg 1-MINUTE (H−L) | ratio |
|---|---|---|---|---|
| GC | 5 | 0.50 | 1.40 | 2.8× over cap |
| ES | 2 | 0.50 | 2.23 | 4.5× over cap |
| NQ | 12 | 3.00 | 17.0 | 5.7× over cap |

A *single minute bar's* average range already exceeds the LOW-tier cap. A 1.5×ATR(14) stop is one to two
orders of magnitude wider, so every LOW signal would trip `low_stop_too_wide` (`construction.py:1468`).
**LOW is 36.7% of all emissions (110 of 300)** — this would have broken more than a third of the product.

The system's own doctrine already says so, at `orchestrator.py:3424`: a LOW-tier stop must be "a
structural level OR the trigger's own reversal — SVI/delta flip — capped at `<={cap_ticks}` ticks;
**never a wide/ATR stop**".

**Ruling — stop source in strict priority order:** (1) structural level + `stop_buffer_ticks` via
`construction._away`, (2) trigger-invalidation (SVI/delta flip), (3) ATR fallback, always clamped.
The tier cap is a hard invariant regardless of source: if it cannot be met, emit **no directional signal**
rather than a wide stop or a NULL one. ATR's real jobs are the fallback basis, target placement
(R-multiples of the *actual* stop, respecting `min_t1_ticks`) and volatility context.

`daily_bars` is **empty (0 rows)** — the ATR must come from `public.minute_bars` (schema `public`, not
`booksmart_data`; instrument key `GCZ6`, no exchange suffix).

### Decision D — Repay the waived test debt inside the sprint, at the phase that touches each surface. ✅ RULED

Not a separate cleanup phase (which never gets done), and not skipped. Each phase repays the debt for the
surface it touches, and no phase may close with the debt outstanding:
- Phase 0 → `AI_SPECIALIST_ENABLED` / `brief_mode` default + precedence pins.
- Phase 3 → `_fill_mechanical_trade_plan` tests (the entire waived surface).
- Every phase → mutation check per the `pin-the-defect` skill: prove each new guard is load-bearing, and
  pin that a constant is not the value under test.

### Decision E — Mechanize the dimensions incrementally, in shadow, per dimension. ✅ RULED

Not a single cutover. Reasons: the six dimensions have materially different data availability; a cutover
is all-or-nothing on the live emission path; and Decision A gives us live Findings to diff against, which
only pays off if we diff **per dimension**.

Order by tractability (fixed at Phase 1 by the audit, not guessed now). Each dimension ships:
compute mechanically alongside the LLM → persist both → measure agreement → promote that dimension only
when its agreement is understood. `mech_directive` reads mechanical inputs only when **all** dimensions
in the panel have been promoted (Decision B: a partial panel forces BALANCE, so a partial cutover would
look exactly like the current bug).

### Decision F — Retire the veto rather than repair its 403. ✅ RULED

The veto is an LLM call in the decision path; it is D-adjacent and dies at Phase 6. Repairing its
provider chain now would be work on a component being deleted. Until Phase 6 it continues to serve on its
free OpenRouter leg, which is measured working. **No action, deliberately.**

---

## 3. Phases

Each phase is independently committable, path-scoped, and has verification that is a **command with an
expected outcome**. Review tier per routing: implementation Opus 5 `high`, escalating to `xhigh` on the
live emission path (Phases 3–6 all qualify); per-phase review `opus-phase-reviewer` `xhigh`; final gate
`opus-reviewer` council at the whole-plan close.

---

### ⭐ Phase 0 — Restore emission + honest instrumentation

**This is the restore-emission milestone. After this phase, signals emit again.**

> **EXECUTION STATUS 2026-08-04**
> - **0b — ✅ DONE**, committed `4ce2773`. Suite **4663 passed / 27 skipped** (baseline 4661 + 2 net new).
>   Both new guards mutation-checked. No migration needed (`outcome` is `Column(Text)`, unconstrained).
> - **0a — ⛔ BLOCKED, needs the operator.** Two blockers, in order:
>   1. **The Docker engine is wedged** — every call, including `docker version`, returns HTTP 500. This is
>      the known recurring host failure (Windows-side memory pressure). Recovery is `wsl --shutdown`;
>      containers auto-resume. Afterwards caddy's host port-proxy goes stale — `docker restart
>      booksmart-caddy-1` — and use `localhost` (v6), not `127.0.0.1`.
>   2. **The recreate itself is classifier-blocked** from the assistant side. The compose edit is already
>      applied and validated (`AI_SPECIALIST_ENABLED: "true"` on all three services, YAML parses, values
>      confirmed). `docker-compose.yml` is deliberately **left uncommitted** — it carries the pre-existing
>      GCZ6 contract pin.
>
>   Run, after the engine is back:
>   ```
>   docker compose -p booksmart --env-file .env.prod up -d --no-deps booksmart booksmart-es booksmart-nq
>   ```
>   Then the Phase 0 verification commands below. **Until this runs, the system stays dark and every
>   later phase is blocked** — Phase 2 cannot be validated without live specialist Findings (Decision A).

**0a. Re-enable specialists** (Decision A).
- Add `AI_SPECIALIST_ENABLED: "true"` to the `environment:` block of all three product services in
  `docker-compose.yml`.
- Recreate: `docker compose -p booksmart --env-file .env.prod up -d --no-deps <service>` per service.
  **`-p booksmart` is mandatory** — a default-project run creates a parallel stack and silently rebuilds
  the image from the working tree. `--env-file .env.prod` is required because `env_file:` feeds the
  container, not compose `${}` interpolation.
- ⚠ Recreates apply the *current* `.env.prod`. GC currently runs without the two `HEATMAP_` overrides
  (#139) while ES/NQ still have them; recreating ES/NQ will drop theirs too. Expected, note it.

**0b. Stop recording a deliberate skip as an error** (§1.5 defect).
- `NO_CURRENT_SPECIALIST_BIAS` (and `SPECIALIST_LIVE_SLOT_UNSERVED`) must get their own outcome value —
  add `SKIPPED` — instead of `outcome='PIPELINE_ERROR'`. Write site: `_record_specialist_live_pipeline_skip`.
- Requires a migration if `outcome` is constrained; check before writing (**UNVERIFIED**: whether the
  column is an enum or free text).
- Historical rows: **do not rewrite them.** Exclude the skip class in analysis instead — the M5 baseline
  already does. Rewriting history would destroy the only record of the outage.

**Verify:**
```bash
# specialists are on
docker exec booksmart-booksmart-1 python -c "from booksmart.config import load_ai_config; print(load_ai_config().specialist_enabled)"
# expect: True

# emission returns — run ~30-60 min after recreate
docker exec booksmart-booksmart-1 python -c "
import os, sqlalchemy as sa
e=sa.create_engine(os.environ['DATABASE_URL'].replace('+asyncpg',''))
with e.connect() as c:
    for r in c.execute(sa.text(\"SELECT outcome, count(*) FROM booksmart_data.signal_attempts WHERE created_at > now() - interval '1 hour' GROUP BY 1 ORDER BY 2 DESC\")): print(r)"
# expect: NO_SIGNAL dominant, PIPELINE_ERROR far below 100%, and NOT NO_CURRENT_SPECIALIST_BIAS as the sole class
```
**Exit criteria:** a non-zero count of `NO_SIGNAL` (proving the loop now reaches `build_context`), and at
least one `EMITTED` within 24h. If `EMITTED` stays 0 for 24h with `NO_SIGNAL` flowing, the blocker is
downstream of the bias gate — diagnose before proceeding; do **not** start Phase 1 on a dark system.

**Unblocks:** everything. Phase 2 cannot be validated without live Findings.
**Review:** `high` + phase review (config/compose only, but it is a live deploy).

---

### Phase 1 — Feasibility audit: can each dimension's STATE be computed from ctx?

**No code. This is the gate that decides whether Phase 2 is possible as designed.**

The full closed vocabulary is only **26 states across 6 dimensions** (`specialists/contract.py:96-108`):

| key | STATE enum |
|---|---|
| `svi` | TRENDING_LONG, TRENDING_SHORT, DRIFT_LONG, DRIFT_SHORT, ABSORBING, CHOPPY, NEUTRAL |
| `cumulative_delta` | TRENDING, DIVERGENT, UNREWARDED, BALANCED |
| `liquidity` | CONTINUATION, ABSORPTION_WALL, BREAKOUT, TWO_SIDED |
| `volume_profile` | CONTINUATION, REVERSAL, BALANCE |
| `large_trades` | CONTINUATION, ABSORBED, CLIMAX, TWO_SIDED, NEUTRAL |
| `options` | CONTINUATION, REVERSAL, BALANCE |

That is small, closed, and per-key — which is what makes mechanization tractable. Each specialist's real
contribution is **picking one label from a closed set** plus a `primary_level`, from data the prompt was
already handed.

> ### ✅ PHASE 1 COMPLETE 2026-08-04 — `docs/mech-dimension-feasibility.md`
>
> **Hard stop did NOT fire. Proceed to Phase 2.**
>
> | key | states computable | verdict |
> |---|---|---|
> | `svi` | 7/7 | **computable** — the enum *is* `ctx["svi"]["flow_regime"]`; the classifier already exists at `indicators/svi/tracker.py:471-537`. An identity map, not a re-derivation. |
> | `cumulative_delta` | 4/4 | **computable** — `PromptBuilder._format_reward_check` (`prompt_builder.py:2011-2063`) already emits REWARDED/UNREWARDED/DIVERGENT per timeframe. The per-TF → single-state *collapse* rule is new design. |
> | `liquidity` | 4/4 | **computable** — `absorption_at_levels.level_outcome` (`heatmap.py:604-610`), sweeps, `heatmap_dynamics.regime`. |
> | `volume_profile` | 1/3 | **NOT computable** — `developing_va_enabled = False` (`indicators/volume_profile/config.py:22`) leaves the doctrine-mandated fields all-None. Only BALANCE survives. |
> | `large_trades` | 4/5 | partial — CLIMAX needs a session print-size distribution absent from ctx. |
> | `options` | 2/3 | partial — REVERSAL and BALANCE share one spec condition (`options.md:68-69`); no discriminator exists and none was invented. |
>
> Uncomputable states in full: `volume_profile` CONTINUATION + REVERSAL (remediable by enabling
> `VOLUME_PROFILE_DEVELOPING_VA_ENABLED`, **unproven in prod — do not enable blind**), and `large_trades`
> CLIMAX (a conservative loss; verified to cost nothing extra in `_squeeze_watch`).
>
> ⚠ **`svi` warm-up:** the hardcoded literal has drifted to **`context_engine.py:543`** (this plan
> previously said `:455`). A mechanical classifier **partially** escapes it — it clears the runtime gate
> (`runtime.py:489-493`) but inherits the tracker's config tiering (`tracker.py:477-480`), so recovery is
> bounded to `buckets ∈ [5,20)`. **Do not book mechanization as an `svi` availability fix.**
>
> All DB-dependent claims are marked UNVERIFIED in §12 of the deliverable — the Docker engine was wedged
> throughout. **Those must be checked once the engine is back, before Phase 2 relies on them.**

**Task:** for each of the six keys, read its prompt builder and determine exactly which ctx fields it is
given, then rule per key: **computable / partially computable / not computable** from ctx alone, and state
the discriminator for each STATE.

**Deliverable:** `docs/mech-dimension-feasibility.md` — a per-key table of STATE → mechanical
discriminator → the ctx field(s) it reads, plus an explicit list of any STATE that **cannot** be
determined and what that costs.

**Report honestly.** If a dimension is not computable, say so — do not invent a proxy. A wrong mechanical
STATE is worse than a missing one, because `_fstate` at least treats missing as `None`, whereas a wrong
label silently drives a live directional call.

**Known risk to check first:** `svi` was 80% degraded, dominated by `warmup ×353`. The warm-up gate is a
**hardcoded literal** — `context_engine.py:455` decides `warmup_complete = buckets >= 20` while
`seeder.py:463` and `tracker.py:480` read `config.warm_up_buckets`. Changing the yaml moves the seeder
but **not** the gate that actually defers the specialist. Verify the current line number; it has drifted.

**Exit criteria:** every one of the 26 states is either assigned a discriminator or explicitly declared
uncomputable. **If ≥2 of the 5 folded dimensions are uncomputable, STOP and escalate** — Decision B's
panel-completeness constraint means the mechanical directive would be permanently BALANCE, and the sprint
needs re-scoping rather than a workaround.

**Review:** `xhigh` — this gate decides the sprint's feasibility.

---

### Phase 2 — Mechanical dimension classifiers (the heart of the sprint) — replaces **D1**

New module `src/booksmart/ai/mech_dimensions.py`. Pure functions, no I/O, no LLM:

```
classify_<key>(ctx, ladder, now) -> Finding | None
```

returning the **existing** `Finding` dataclass so nothing downstream changes shape — `state` drawn from
`STATE_ENUMS[key]`, `primary_level` where the key emits one, `degraded=False`, and `one_line` left unset.

> ### 🔴 CORRECTION 2026-08-04 — this signature was under-specified and WOULD HAVE SHIPPED BROKEN
>
> **The dimension's vote comes from `finding.bias`, NOT `finding.state`** (`ai/specialists/fusion.py:88-96,363`).
> The original spec above named only `state`. A classifier that sets a correct STATE but leaves
> `bias=None` contributes **no vote**, so `n == 0`, so **conviction is WAIT on every single cycle**
> (`mech_directive.py:670-673`) — the exact symptom this sprint exists to remove, reproduced by the fix.
>
> **Every classifier MUST emit both `state` and `bias`.** `docs/mech-dimension-feasibility.md` now
> carries a `bias` discriminator for each of the six keys; use it. This is the highest-value catch of
> the Phase 1 audit and the reason Phase 1 was made a gate rather than folded into Phase 2.

**Why `one_line` can be empty — the M3 ordering constraint is already satisfied.** The old constraint was
"M3 templates → then remove specialists", because specialists were the only source of `## KEY EVIDENCE`.
M3 is built: `_evidence_sentence(key, f)` (`mech_directive.py:179`) renders from a template table keyed on
`(specialist_key, STATE)`, not from LLM prose. So a mechanical `Finding` with a valid STATE produces
evidence lines automatically. **Verify this holds** before relying on it — it is the reason Phase 6 can
remove specialists without collapsing briefs to the operator-rejected "insufficient evidence × 5".

**Shadow-first, per Decision E.** Compute mechanical Findings alongside the live LLM Findings, persist
both, change no behaviour. Add a parity record (new staging table or columns) capturing, per slot and key:
LLM state, mechanical state, agreement.

**Verify:** agreement rate per dimension over ≥5 sessions, reported per product (⚠ `staging_specialist_findings`
has **no instrument column** — bug-register S12 — so blended figures silently average three products, and
SVI usability ranged 2.2% ES to 57.9% GC. Scope per product or the number is meaningless).

**Exit criteria:** every dimension has a measured agreement rate with a stated interpretation. Note
explicitly: **agreement is not correctness.** The LLM is not ground truth — it was 80% degraded on `svi`.
Disagreement where the mechanical classifier is demonstrably right is a *success*. Judge each dimension on
its discriminator's defensibility, not on matching the LLM.

**Review:** `xhigh` + phase review.

---

### Phase 3 — Mechanical price geometry — replaces **D3** (Decision C)

- Build a real averaged true range from `minute_bars` (**no averaged ATR exists anywhere in `src/`** —
  the `[ATR x0.836]` tags in the product templates are the author's arithmetic in *comments*, not code).
- Compute `stop_loss` and `targets` mechanically from it; make that the **sole writer**, retiring
  `stop_match.group(1)`.
- **Delete** the `_fill_mechanical_trade_plan` placeholder rather than extending it. It has never run and
  two of its context keys are guesses; keeping it would preserve unexercised code on the live path.
- Repay the full waived test debt for this surface (Decision D).

**Verify:** shadow-record mechanical vs LLM-extracted geometry over ≥5 sessions; a directional row must
never carry a NULL stop. Pin that the ATR period constant is **not** the value under test, and mutate to
prove the guard is load-bearing.

**Review:** `xhigh` + phase review. Live emission path.

---

### Phase 4 — The directive produces the candidate — replaces **D2**

The hard one. Today `orchestrator.py:1331` (micro, LLM) → `:1348` `_strip_analysis_block` → `:1352`
`_parse_signal_response` is the **only** source of a candidate; the mechanical layer merely gates it.

Invert it: the mech directive, now fed by mechanical dimensions (Phase 2) and mechanical geometry
(Phase 3), constructs the signal object directly. Micro stops being the producer.

**Sequenced after Phases 2 and 3 because it depends on both** — a candidate needs a directional verdict
(Phase 2) and a tradeable plan (Phase 3). Attempting this first is what made M0 unimplementable.

**Verify:** with the LLM chain *deliberately* disabled in a controlled run, a candidate is still produced
end to end. This is the first point at which the sprint's goal is demonstrably met.

**Review:** `xhigh` + phase review.

---

### Phase 5 — Make the live-loop gate mech-aware — replaces **D4**

`main.py:5031-5046` requires a *specialist* bias before `build_context` at `:5049`. Once the directive is
mechanical, that precondition is wrong: the gate must accept a mechanical bias.

**Verify:** with specialists disabled, the loop reaches `build_context` and records `NO_SIGNAL`/`EMITTED`
rather than a skip. **This is the check that would have caught `51ce0ab` before it shipped.**

**Review:** `xhigh` + phase review.

---

### Phase 6 — Retire the LLM (M4 complete) + M6 labels

Only now, with Phases 2–5 measured:
- Set `AI_SPECIALIST_ENABLED=false` permanently and remove the specialist runtime from the decision path.
- Retire the veto (Decision F) and the micro call.
- **M6:** update the UI's "DeepSeek / AI model" labels, which are only truthful to change at this point.
- Move prod from `mech_shadow` to `mech` — **explicitly**, since §1.3 shows the env var overrides the
  default and the earlier "switch to mech" never actually happened.

⚠ Do **not** gate this on "soak in shadow until the diff is quiet". Construction shadow diffs against an
effectively empty menu — `construction.divergence` fired twice in ten days — so a quiet diff is not
evidence. Gate on the Phase 2/3 parity measurements and the Phase 4 no-LLM run instead.

**Review:** `opus-reviewer` council (`max` + Codex `xhigh`). Highest blast radius in the sprint.

---

### Phase 7 — Close against the M5 baseline

Re-run the M5 queries and compare:

1. **`RuntimeError` and `SlotBudgetExhausted` → 0.** Definitionally unreachable with no LLM in the path.
   **If either survives, an LLM call survived with it** — a clean, falsifiable check.
2. **`PIPELINE_ERROR` (skip class excluded) materially below 22.3%**, and any residual must have a
   non-LLM cause with a persisted `error_message` (M0b).
3. **Emission rate compared against 3.7%** (300/8,199) — the emission figure, not the error rate.

**Deliverable:** update `docs/mech-m5-error-baseline.md` with the post-sprint column.

---

## 4. Risks

| # | risk | detection |
|---|---|---|
| R1 | A dimension's STATE is not computable from ctx → permanent BALANCE (Decision B) | Phase 1 audit, before any code. Hard stop at ≥2 uncomputable folded dimensions. |
| R2 | Mechanical classifier is confidently **wrong** — worse than absent, since a wrong label drives a live directional call | Phase 2 parity, per product. Judge the discriminator, not LLM agreement. |
| R3 | Phase 2 promoted with a partial panel → looks exactly like the current bug | Promote mechanical inputs only when **all** panel dimensions are promoted. |
| R4 | Another inert edit at a call site the runtime never reaches — the `51ce0ab` failure mode, and `svi`'s hardcoded warm-up gate is the same shape | Every phase verifies via a **DB/runtime observation**, never by reading the diff. |
| R5 | Restoring specialists (Decision A) fails to restore emission | Phase 0 exit criteria: `EMITTED ≥ 1` within 24h, else diagnose before continuing. |
| R6 | Recreates silently drop env (the `HEATMAP_` divergence) or spawn a parallel stack | Always `-p booksmart --env-file .env.prod`; diff container env after each recreate. |
| R7 | Wall-clock test flake misread as a regression | `tests/test_economic_calendar.py::TestCalendarPersistsHeadlines` fails only in the first ~45 min of a UTC day (`news/calendar.py:1485` drops stories whose `published_at.date() != now_utc.date()`). **Not ours.** Deserves its own ticket; do not fix it here. |

---

## 5. Out of scope

- **Repairing the veto's 403** (Decision F) — component being deleted.
- **`AI_VALUE_REJECT_ENABLED` / `RECIPE_VP_EDGE`** — `value_reject_enabled=False` in all three containers
  makes `VALUE_REJECT` unproducible, so `RECIPE_VP_EDGE` can never fire. Do not build any verification
  that depends on that recipe firing.
- **Rewriting historical `PIPELINE_ERROR` rows** — destroys the outage record.
- **The economic-calendar flake** (R7) — real, out of scope, own ticket.
- **#149, the stale `delta.last_price` live reference** — real live defect, operator-scheduled, sequenced
  after this sprint.
- **The value-area fade trigger sprint (S1)** — parked by the operator's priority ruling; committed safe
  at `0368ae7` with its Q1 divergence recorded in the commit message.

---

## 6. Sequencing summary

```
Phase 0a Recreate w/ specialists on          ✅ DONE  specialists back on 2026-08-04 06:00Z;
                                                     3 EMITTED on ESU6 — R5 exit criterion MET
Phase 0b Honest skip instrumentation         ✅ DONE  4ce2773, suite 4663 green
Phase 1  Feasibility audit (no code)         ✅ DONE  docs/mech-dimension-feasibility.md — GATE PASSED
Phase 2  Mechanical dimension classifiers [D1]  ✅ BUILT   ai/mech_dimensions.py — all 6
Phase 3  Mechanical price geometry / ATR  [D3]  ✅ BUILT
Phase 4a Classifiers feed the synthesizer [D1]  ✅ DONE  305dc6e, 5094 green
Phase 4b Directive produces the candidate [D2]  ✅ DONE  7140633, 5107 green — goal met in test
Phase 5  Mech-aware live-loop gate        [D4]  ✅ DONE  f01074f, 5112 green
Phase 6  Retire the LLM (M4) + M6 labels        ⚠ PARTIAL 6172343, 5115 green — veto retired
                                                     under the mech producer; LLM code NOT
                                                     deleted (Decision log D15) and the env
                                                     half is operator-timed
Phase 7  Close against the M5 baseline          ⛔ BLOCKED — needs mechanical rows; queries and
                                                     both baselines prepared, m5 doc §§5-8
```

⛔ **REFUTED IN FULL, 2026-08-15. Everything above IS running, and has been since 2026-07-19.** Every
clause of the struck paragraph below was false by the time anyone read it, and the two it got wrong
sent the reader to fix things that were already done.

**Measured, all three product containers:**

- `AI_MECH_DIMENSIONS_ENABLED = true` and `AI_MECH_CANDIDATE_ENABLED = true` on GC, ES and NQ. They
  are **not unset**. Read out of the running process with
  `docker exec <c> python -c "import os; print(os.environ.get(...))"`, not from the env file.
- The image is from **2026-08-14T22:21:35Z**, not 2026-07-31.
- `booksmart_data.staging_mech_directives` holds **1,282 rows** from `2026-07-19 23:11Z` to
  `2026-08-14 20:00Z`, **53 per product in the last 48 trading hours**, every one
  `brief_mode = 'mech'`. Per product: ESU6 436, NQU6 437, GCZ6 223, GCQ6 186.

**So Phase 7 is not blocked on "mechanical rows existing". The rows exist. It is blocked on something
else, and this is the correction that matters:**

🔴 **`brain_bias` is NULL on all 397 rows of the last 7 days**, and that is by design rather than by
defect. All three containers run `AI_BRIEF_MODE = mech`, and this file's own config contract at
`src/booksmart/config.py:373-382` says what that means: `mech` takes the brain off the canonical path
**entirely, with no shadow reference call either, unlike `mech_shadow`**. `mech_shadow` is the mode
that keeps the synthesizer canonical *and* runs the brain as a shadowed reference feeding the diff.

**Phase 6's parity condition therefore cannot be met in the mode the system is running in.** There
are mechanical verdicts and there is nothing to compare them against; the system reports this about
itself in the specialist digest as `brain-compared: bias 0` and `reference-health (mech_shadow 0)`.
This is the third time this repo has recorded shadow evidence that structurally cannot accumulate,
and it is the first time the mechanism is pinned to a single config value.

**The remaining gate is one operator decision: set `AI_BRIEF_MODE=mech_shadow`.** It is not a code
change and not a rebuild. It leaves the synthesizer canonical, so what the system emits does not
change; it adds a reference LLM call per brief cycle, so it costs API budget. Flagged rather than
taken, because it makes the system more active. Filed as **D243**.

~~⚠ **Nothing above is running.** Every ✅ means "committed and mutation-checked", not "live". The
image is from 2026-07-31 and carries none of it; `AI_MECH_DIMENSIONS_ENABLED` /
`AI_MECH_CANDIDATE_ENABLED` are unset. An operator rebuild + those two flags is the remaining gate on
Phase 6's parity condition and on all of Phase 7.~~ Decisions taken without the operator:
`docs/mech-sprint-decision-log.md`.

**What Phase 0a blocks, precisely:** Phase 2 classifiers can be *built* and unit-tested without it (the
`svi` discriminator is a source-level identity map). What needs it is **parity validation** — measuring
mechanical vs live LLM Findings requires live Findings, which requires specialists running. So Phase 2
may proceed to "built and unit-tested"; it may **not** proceed to "promoted" until 0a lands.

M0 deleted (folded into M4). M0b shipped. M1 subsumed (Decision B). M2 done. M3 built. **M5 done.**
