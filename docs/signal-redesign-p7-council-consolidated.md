# P7 escalation council: consolidated adjudication

Adjudicated 2026-08-27 16:57Z against pinned `11b634c987cdae7377c1ac90fb6d7be4923f227a`.
Legs: `docs/signal-redesign-p7-council-fable.md` (A, Fable) and
`docs/signal-redesign-p7-council-codex.md` (B, Codex `gpt-5.6-sol` xhigh). Both ran concurrently
and blind. Convened by operator ruling of 2026-08-27 afternoon, over my recommendation that a
second reviewer would buy little. Recorded as **D454**.

## Verdict: REJECT for tonight's arming as the code stands

Three defects on the live emission path must be fixed before GC is armed, and the deploy must
precede the template edit. The council's own split is the reason this is a REJECT rather than
leg A's APPROVE-WITH-FIXES, and the reason is not a tie-break.

| | leg A (Fable) | leg B (Codex) |
|---|---|---|
| verdict | APPROVE-WITH-FIXES | REJECT |
| blockers | 0 | 1, plus 1 operational |
| majors | 0 (one demoted mid-review) | 3 |
| minors | 5 | 1 |
| **commands run** | **none: Bash dead, probed twice** | **probes, with numbers** |

## Why leg A's negative is the weaker one, stated as a rule rather than as a preference

Leg A ran **no commands at all**. The Bash tool returns empty output in this session, which killed
leg B's first dispatch outright and silently degraded leg A to static reading. So leg A's "no
blocker" is the absence of a finding from a review that could not execute anything, while leg B's
blocker is a probe that printed two different answers either side of one event.

**That asymmetry does not make leg A wrong by default.** It settles exactly one class of
disagreement: where one leg reasoned to a conclusion and the other measured the opposite, the
measurement wins. Every finding below was re-verified by me against source at the pinned sha before
being accepted, so no item here rests on either leg's authority.

## Adjudicated findings

### C1: blocker, a same-timestamp contradiction can arrive after an irreversible arm

**Leg B finding 1. Leg A examined this seam and judged it correct.** Accepted against leg A.

- `episodes/runner.py:546-567`: `_close_minute` calls `_record` five times with one identical
  `closed_at`, once per detector.
- `episodes/runner.py:657-694`: `_observe_ledger` runs `observe`, then `emission_check`, then
  `_arm`, per event.
- `episodes/ledger.py:437-439`: the ledger *does* refuse a confirmation when a same-or-newer
  contradiction is present.

The guard at `ledger.py:437-439` is correct and is unreachable from this seam, because the
contradicting episode is not in the ledger yet when the promotion is evaluated. Leg B's probe:
seven older positives, then `PROMOTED` and `INVALIDATED` both at `T1`. After the promotion,
conviction `0.784`, `emit=True`. After the invalidation, `0.734`, `emit=False`. Production arms in
the first state.

🔑 **The two legs saw the same fact.** Leg A's "checked and found correct" reads *"the gate is
evaluated at every moment it could newly become true (every same-side resolution)"*. That sentence
is the defect stated as a virtue: evaluating on every resolution is precisely what evaluates before
the contradicting resolution at the same stamp arrives. A property is not safe because it is
intentional.

**Fix:** coalesce resolutions sharing an effective timestamp into one ledger evaluation, and publish
only that aggregate decision. Pin with a runner-seam arm feeding promotion then invalidation at one
stamp and asserting no `EpisodeArmed`.

### C2: blocker, operational, the deployed image cannot parse the arming block

**Leg B finding 2, leg A finding F1, and my own measurement. Unanimous.**

Measured from inside the running container, which neither leg could do (leg B's sandbox denied
Docker; leg A ran nothing):

```
DEPLOYED EpisodesTemplate fields: [conviction_threshold, decay_half_life_s, epsilon,
  freshness_window_s, invalidated_fraction, weight_break_accept, weight_flow_absorption,
  weight_level_resolution, weight_loading_aggressive, weight_loading_passive,
  weight_stop_run_reclaim]
emission_enabled present: False
PARSE REJECTED -> TemplateError: unknown key(s) ['emission_enabled'] in section 'episodes'
```

Image `2026-08-26T06:24:58Z`; the commits adding `emission_enabled` and `log_enabled` are
`4334992e` and `324af324`, both 2026-08-27. `log_enabled` is equally absent, so the log breaker is
undeployed too.

**Already closed, at `6b416b65`.** The runbook was correct throughout: the deploy is its step 6. The
defect was in the STATUS block written on top of it, which compressed tonight to "steps 8 to 11" and
dropped the deploy while keeping the edit and the restart. Both legs flagged the one-line
description rather than the runbook, which is the artifact a cold reader follows. Leg A named the
residual exactly: *"any executor working from the one-line description reproduces the 2026-08-14
incident."*

### C3: major, future-dated evidence is admitted as fresh, and the two legs prescribe opposite fixes

**Leg B finding 3 and leg A finding F6, found independently at the same site. This is the council's
highest-value output.**

`episodes/ledger.py:426` bounds contribution age only from above, so any future stamp has negative
age and passes. `signals/episode_emission.py:176` then renders that as a negative
`confirming_episode_age_seconds`.

- Leg A: MINOR, cosmetic, fix with `max(0.0, ...)` on the rendered age.
- Leg B: MAJOR, fix by requiring `0 <= (decision_at - contribution_at) <= window`, and explicitly:
  *"Do not silently clamp a future contribution's age to zero."*

**Leg B is right and leg A's fix is actively harmful.** Clamping the display removes the only
visible symptom while leaving the admission in place, which converts a loud wrong number into a
silent wrong signal. That is the wrong direction on this path's whole ranking. Leg B's probe:
conviction `0.600`, `emit=True`, `confirming_episode_age_seconds=-3600`.

The docstring at `ledger.py:415-422` reasons a floor is unnecessary because a negative age is below
any window. That reasoning is sound for the arrival-skew case it names and does not bound the
exception to it.

**Fix:** an explicit skew tolerance as a floor on eligibility. Boundary arms at one second future,
at the tolerance, and beyond it.

### C4: major, one confirmation can be reused until the session cap is spent

**Leg B finding 4. Leg A neither raised nor culled it.** Verified by absence: no consumed-confirmation
state exists anywhere in the episode layer.

Leg B's probe emitted three decisions at `0.800`, `0.713` and `0.635`, all citing one confirmation at
`T0`, persisting as ordinals 1, 2 and 3 with identical `confirming_episode_at`.

**Fix:** track the last emitted confirmation stamp per side and require a strictly newer confirmation
to arm again. Process-local is sufficient; the ledger already loses all evidence on restart.

### C5: major, deferred, and this one is not mine to take

**Leg B finding 5.** Persistence precedes Telegram delivery and a delivery exception is only logged.
The persisted row counts against `max_per_session` immediately, so a transient Telegram outage
silently spends the cap with no retry and no recovery.

Leg A judged the same ordering correct and is right that persist-before-send is the correct order;
the gap is the missing recovery after a *later* delivery failure, which is a different claim.

**Deferred, with a reason rather than as an omission.** The fix leg B names is an outbox or a
delivery-status record: a new durable mechanism, a migration, and a retry path. That is a design
decision on product behaviour, it is well outside tonight's change, and growing it into an arming
window is the trade the layered-growth rule forbids. Goes to the deferred register with its gate,
not into tonight.

### C6: accepted minors from leg A

- **F2**, `ai/orchestrator.py:4161-4191`: an episode row that is the newest signals row at restart
  displaces the AI cooldown anchor. Leg A demoted this itself after refuting its own suppression
  arm on a bare-versus-qualified instrument key mismatch, which is the self-correction this council
  was convened to get.
- **F4**, `signals/repository.py:238`: `_SESSION_PREFIX_RE` lacks `SYD`, so SYDNEY AI signals vanish
  from the Signal Lab listing. Independent of emission; real.
- **F5**, `episodes/ledger.py:424-440` vs `:495-518`: a template-set `epsilon` can prune a fresh
  invalidation out of the freshness veto. Unreachable at shipped defaults with 3.5x margin; pin the
  relation in `__post_init__`.
- **F3**: opposite-side emissions minutes apart are each truthful and jointly incoherent.
  Theoretical at 0.60, real when P5 lowers the threshold. Recorded, not fixed.

### C7: minor, the reachability fixtures are not a live canary

**Leg B finding 6.** The armed fixture crosses `0.60` by inserting six identical maximum-weight
promotions at one stamp; the live run saw zero crossings with maximum conviction `0.467` across 292
evaluations. The fixtures prove arithmetic constructed to equal the threshold emits, not that a
realizable detector stream reaches it.

Accepted as a real limit on what the suite evidences. It does not gate tonight, because the failure
direction is no signal rather than a wrong one, but it means **a quiet night is not evidence the
seam works**, and nothing should later read it as such.

## What both legs verified as correct, and it is worth as much as the findings

Leg A's list is the fuller one and leg B agrees on every item where they overlap: session prefixes
correct at every boundary (`KILLZONE_SOURCE_TZ` is a fixed UTC+2, so the DST question is vacuous by
construction), decay exact at and either side of one half-life, the cap not defeatable by restart or
by concurrent allocation in the reviewed one-writer-per-product topology, `strict=True` re-raising,
persist-before-send failing closed, seeding unable to page a trader, and the header carrying the
pattern name while suppressing the storage-only `LOW`. Every prior-gate finding is fixed and holding.
The highest-value class, a prior finding not fixed, is empty in leg A and is C5 in leg B.

## What I got wrong

I recommended against this escalation, arguing a second agent inherits the same dead shell and
cannot run the mechanical gates. The operator overrode it. The council returned one blocker, two
majors and a production-order defect in the record, all on the live path, hours before arming. The
missing gates were never the question, and D298 binds: this stays recorded as my recommendation,
refused, not as a decision the operator made.
