# Mech sprint — decision log

Every decision taken **without** the operator in the loop, under the standing ruling of
2026-08-04: *"continue to the end of this sprint, where decisions are needed you can go with the
recommendation (make a note of it somewhere)."*

Each entry states what was chosen, what was rejected, and — where it matters — what would have to
be true for the choice to be wrong. Reversibility is noted because every one of these is a code
decision, not a live one: **nothing in this sprint is running.** See §4.

Companion documents: `docs/mech-sprint-implementation-plan.md` (the plan and Decisions A–F, which
the operator ruled) and `docs/mech-m5-error-baseline.md` (the numbers Phase 7 closes against).

---

## 1. Phase 4a — mechanical dimension classification (`305dc6e`)

**D1. The `CLASSIFIERS` map lives in `mech_dimensions`, not in `mech_inputs`.**
Two callers need the same six-way map (the directive's synthesizer inputs and, from Phase 5, the
panel). Putting it beside the classifiers means neither caller can silently drift from the set of
dimensions that actually exists.
*Rejected:* a private map in `mech_inputs`, which would have made Phase 5 copy it.
*Reversible:* trivially.

**D2. The findings swap is all-or-nothing.**
When `mech_findings` is on, every key comes from the classifiers; when off, every key comes from
the panel. No per-key merge, no "mechanical where available".
*Why:* R3 in the plan — "Phase 2 promoted with a partial panel → looks exactly like the current
bug." A mixed panel is unattributable: a divergence cannot be traced to either producer.
*Wrong if:* one classifier turns out to be strictly better than its LLM counterpart while another
is strictly worse, and the operator would rather run the good half. That is a measurement the
parity line will answer, not something to guess now.

**D3. Parity is logged on **every** cycle, regardless of which side is voting.**
The log line is the evidence Phase 6 gates on, so it cannot be conditional on the switch it is
meant to justify.

**D4. Parity scores `(state, degraded)` as a PAIR, never `state` alone.**
Every key's DEFER state is *also* a legitimate computed state (`contract.py:113-120` — svi
NEUTRAL, cumulative_delta BALANCED, liquidity TWO_SIDED, volume_profile BALANCE, large_trades
NEUTRAL, options BALANCE). Scoring `state` alone cannot distinguish "couldn't answer" from
"answered: balanced", and would **manufacture agreement** — the two producers would appear to
concur precisely where both had failed.

**D5. A classifier that raises is dropped, not propagated.**
One broken dimension degrades the panel by one key instead of killing the cycle. Logged at
`warning` with a traceback, so it cannot be silent.

---

## 2. Phase 4b — the directive produces the candidate (`7140633`)

**D6. Conviction → tier is 1:1: STRONG→HIGH, MODERATE→MEDIUM, WEAK→LOW.**
*Rejected:* a conservative shift (STRONG→MEDIUM etc.) to hedge the new producer.
*Why:* a shift would make the mechanical path quieter for reasons unrelated to what it measured,
and Phase 7 compares emission rate against the 3.7% baseline — an arbitrary tier haircut would
corrupt exactly that comparison. If the mechanical tiers are miscalibrated, that is a calibration
finding to be *measured*, not a fudge factor to be hidden in the map.

**D7. A mechanical WEAK sets `confidence_explicit = True`.**
The LLM parser defaults an *absent* confidence line to LOW with `confidence_explicit=False`, so
that omission is not silently broadcast. A mechanical WEAK is the opposite case — stated and
deliberate — and the LOW-broadcast gate must be able to tell them apart.

**D8. Three distinct decline gates, not one.**
`MECH_NO_DIRECTIVE` (absent or malformed directive), `MECH_WAIT` (non-directional bias or WAIT
conviction), `NO_MECHANICAL_STOP` (geometry found no placeable stop — the existing gate, reused).
*Why:* folding a broken synthesizer into the same bucket as "no setup" is how a silent production
failure reads as an honestly quiet market. That misreading is already in this system's history.

**D9. No new plumbing for the directive.**
The live loop already passes `macro_brief_override=(snapshot.brief_text, snapshot.parsed_brief)`
(`main.py:5100`), so in `mech` mode `parsed_brief` inside `generate_signal` **is** the mechanical
directive. Discovered, not assumed — and it removed the whole plumbing step the plan anticipated.

**D10. The golden config fixture was hand-edited, not regenerated.**
The fixture is marked WRITE-ONCE ("STOP and reconcile; do NOT regenerate"). Each of the two new
flags was verified through the pytest diff to be exactly one `+` line with zero `-` lines, and
git history confirms the fixture is *updated* when new config lands (`c27a0ce`). Two lines were
inserted in sorted position; nothing was regenerated.

---

## 3. Phase 5 — the bias cycle without specialists (`f01074f`)

**D11. Fix the PRODUCER, not the consumer.**
The live loop skips a slot when no specialist bias snapshot is current (`main.py:5031-5046`). That
freshness gate is **correct** and was deliberately left alone. The defect was upstream:
`_build_specialist_bias_cycle` returned None outright whenever `AI_SPECIALIST_ENABLED` was false,
so no snapshot was ever produced and every slot skipped — 970 of 1,200 recent attempts.
*Rejected:* loosening the freshness gate, which would have made the loop act on stale bias. That
is the failure mode the gate exists to prevent; it would have traded a visible outage for an
invisible one.
The 2026-07-30 ruling behind the early return said *"there is no mechanical specialist to fall
back to."* Phase 4a made that false, so the ruling's premise — not the operator's judgement — is
what was repealed.

**D12. The LLM-vs-LLM shadow-compare lane keeps its guard.**
`generate_specialist_shadow_cycle` still returns None when specialists are off. It compares one
LLM panel against another; with specialists off there is nothing to compare, and running it on
mechanical findings would compare a thing against itself.

**D13. Two functions, not one: `classify_all` and `classify_panel_findings`.**
The directive wants keys with no input **omitted**; the panel contract requires **all six keys
always present** (a no-call key is a typed DEFER, never absent) because fusion and persistence
both count over `findings`, so a short dict is a miscount rather than an absence.
*Rejected:* one function with a flag — subtly wrong in whichever caller lost the argument.

**D14. Call accounting is reported honestly, not forged.**
The mechanical panel reports `invoked_keys == ()`, `cache_hit_keys == ()`, and all six keys in
`no_call_keys`. Stamping anything non-empty would fabricate the very measurement Phase 7 closes
against. Provider/model are stamped `mech` / `mech-dimensions-v1`.

---

## 4. Phase 6 — retiring the LLM (`6172343`)

**D15. Retire by SWITCH; do not delete the LLM code.** ⚠ *The most consequential choice here.*
Phase 6's own gate is the live parity measurement from Phases 4a/4b/5. **No image carries those
phases** — verified `grep -c "mech_findings"` → 0 against an image built 2026-08-04T06:25:11Z — so
the gate has never been opened, and no measurement exists to justify a deletion. Deleting the LLM
chain now would satisfy the plan's *wording* while voiding its *condition*, and would leave no way
back if the parity turns out badly. Both paths therefore stay side by side, selected by flags that
are **off by default**.
*This is the one decision most likely to be overruled*, and it should be: once a rebuild lands and
parity is measured, deletion becomes the correct close. Until then it would be a flag flip that was
never validated — the exact failure the plan warns against.

**D16. The veto is retired under the mechanical producer only, not globally.**
`_veto_active = self._signal_veto_enabled and not self._mech_candidate_enabled`. The veto steelmans
a *narrative*; a mechanical candidate has none to read (its `raw_response` is a rendering of the
directive, not an argument). The operator switch keeps its existing meaning on the LLM path.

*Consequence to know when reading rows later:* a retired veto writes `veto_reason = NULL`, which is
byte-identical to a clean PASS — the same state `signal_veto_enabled=False` already produces, so no
new ambiguity is introduced, but it does mean `veto_reason IS NULL` stops being informative after the
cutover. Disambiguate on `ai_provider = 'mech'`, not on the veto column. This is deliberately *not*
the S09 hazard: S09 was a veto that ran, failed, and was swallowed into silence. A retired veto is
absent by design, and a fabricated marker would charge the P1 penalty for a check nobody skipped.

**D17. One `_veto_active` property, read by both the gate and the slot reserve.**
`_veto_reserve_seconds` holds back a quarter of the slot for the veto chain. Two independent
conditions would eventually disagree, and a reserve held for a call that is never made just
shortens whatever else runs in the slot.

**D18. ⚠ FLAGGED: this makes the system MORE active where it applies.**
Per the operator's standing rule that anything increasing activity gets flagged before it ships.
The veto is downgrade-only, but `VETO_UNAVAILABLE` **hard-blocks** in enforce mode, and 2 of its 3
provider legs are dead (`qwen3.7-plus@alibaba` is 403 as both primary and fallback[0]) — so its
dominant *live* effect today is fail-closed blocking, not downgrading. Retiring it removes that
block. Bounded small — 9 directional signals of 1,528 attempts ever reached the veto at all — but
not zero, and it is a real loosening rather than a no-op.

**D19. M6 turned out to be verification, not edits.**
No UI surface hardcodes an LLM name: `ai_provider` / `ai_model` are pass-through from the signal
(`serializers.py:382-383`, `SignalBoard.tsx:174-175`), and the mechanical path already stamps
`mech` / `mech-directive-v1`. The single untruthful surface was the frontend **mock**, which could
only ever render LLM tags; it now carries the mechanical pair. Picked as a *pair* rather than two
independent picks, because the old code could produce impossible combinations like
`anthropic / gpt-5.5`.

---

## 5. Deliberately NOT done

**D20. No offline whole-directive replay was built.**
It was considered as a way to get parity evidence without a rebuild. `signal_attempts` has no
`cycle_id`, so it would need a time-join plus stubbed `fusion` and `ladder` — producing *weaker*
evidence than the live parity line the switch already emits, at meaningfully more cost and with a
new class of join error to defend. The honest answer is that this evidence requires a rebuild.

**D21. Env and compose changes were left to the operator.**
`AI_SPECIALIST_ENABLED=false` permanently, prod `mech_shadow` → `mech`, and the two new flags
(`AI_MECH_DIMENSIONS_ENABLED`, `AI_MECH_CANDIDATE_ENABLED`) are all env-level and operator-timed,
as is the container rebuild itself. Compose recreates need `-p booksmart --env-file .env.prod`.

**D22. Out-of-scope items stayed out.** Per plan §5: the veto's 403 (component being retired),
`AI_VALUE_REJECT_ENABLED` / `RECIPE_VP_EDGE`, rewriting historical `PIPELINE_ERROR` rows, the
economic-calendar flake (R7), #149's stale `delta.last_price`, and the parked value-area fade
trigger sprint.

---

## 6. The standing blocker

**Nothing in this sprint is live.** The running `booksmart-booksmart` image was built
**2026-07-31T01:34:07Z** and predates `305dc6e`, `7140633`, `f01074f` and `6172343`. Verified inside
the running container rather than from the diff — `grep -c` for `mech_findings`, `_veto_active` and
`_build_mech_panel` all return **0**. `AI_MECH_DIMENSIONS_ENABLED` / `AI_MECH_CANDIDATE_ENABLED` are
unset in all three containers, so even after a rebuild the mechanical path stays dark until they are
set. Until that rebuild plus those flags:

- no parity data accrues, so **Phase 6's gate (D15) cannot be met**;
- **Phase 7 cannot be closed** — all three of its checks read rows the mechanical path has not
  produced. What *could* be done was done: the query set and both comparison baselines are prepared
  in `docs/mech-m5-error-baseline.md` §§5–8.

**Correction to what this log said an hour ago.** It stated that emission was at zero. That was true
when measured and is no longer: `AI_SPECIALIST_ENABLED=true` in all three containers and the pipeline
resumed at **2026-08-04 06:00Z**, emitting 3 signals on `ESU6:CME` at 12:13/12:22/12:41Z. Plan R5 /
Phase 0's exit criterion — `EMITTED ≥ 1` within 24h of restoring specialists — is therefore **met**.
The sprint now has a live LLM control window it did not have while the system was dark (§6 of the
baseline doc), which is a better comparison than the two-month-old pre-cutover corpus.

That control is not flattering to either side, and should be read before the rebuild: the restored
LLM emits at **1.5%** against its own 3.7% history, and **50.3% of its panel findings are degraded**
— half its answers are already "couldn't answer". Beating this baseline is a low bar. **The parity
line is the measurement that decides the sprint, not the rates.**

The code is complete, tested and mutation-checked to the end of Phase 6. The measurement is not, and
no amount of further code will make it so.

---

## 7. Council review (2026-08-05) — `44bfda9` … `621416b`

The two-model council reviewed the whole sprint at close. Its central diagnosis:

> *Each phase removed one LLM dependency and left the guarantee it was carrying attached to the
> flag rather than to the artefact.*

D15 (retire by switch, not deletion) was upheld. The switch itself was not sound. Five commits
followed; every fix below is mutation-checked, and the numbered findings are the council's.

**D23. Provenance is a property of the directive, not of the flag** (B3, `44bfda9`).
`mech_candidate_enabled` says the mechanical producer is switched ON. It says nothing about who
wrote the `<brief_directive>` in hand — the brain emits the same schema through the same parser. So
`SpecialistBiasSnapshot` now carries a `producer` stamp (defaulting to `"llm"`, the safe value) and
`generate_signal` builds a mechanical candidate only when the directive it holds was actually
produced mechanically. The stamp is `provider == "mech" and not directive_repaired`, because
`_reprompt` calls `generate_brief_result` *without* `mech_override` — a brain call — and overwrites
`.content` and `.parsed_brief` but not `.provider`. Without the second conjunct a repaired LLM
directive reports as mechanical.

⚠️ **With no override the stamp is `None` and the gate reads "not mechanical". That is not merely
the safe default, it is the FACT.** Both `mech_override` call sites pass `cache=False`, so
`_latest_canonical_brief`, the only thing `_ensure_canonical_brief` can return, never holds a
mech-produced brief. **Do not "fix" that by threading a `producer` through the cache without first
making the cache able to hold one.** The fall-through is also the honest outcome: an LLM-authored
directive IS an LLM signal and should be vetted like one, which is why a miss falls back to the
micro rather than emitting. The micro call is skipped rather than ignored under `mech`, because it
is the one LLM call left on the signal path and leaving it running would keep every LLM failure
class alive in the M5 close. Phase 7 checks exactly that.

**D24. The combination is refused at construction, not at the use site** (B8, `44bfda9`).
The three flags are set independently by env and nothing at their use sites can see the others.
`mech_candidate_enabled` without `mech_dimensions_enabled`, or with `brief_mode` still `llm`, yields
signals an LLM decided, stamped `provider='mech'`, with the micro skipped and the veto retired — and
it fails silently. `AIConfig` now refuses those combinations, which is the last point before a
container boots into one.

**D25. D17 is REVISED: the veto's slot reserve is keyed on the switch alone** (B6, `44bfda9`).
D17 folded the gate and the reserve into one `_veto_active` property. That is wrong for the reserve:
whether *this* cycle's directive turns out to be mechanical is not known when the budget is split, so
a reserve keyed on it is released for a veto that then runs. The property is gone; the gate reads
`self._signal_veto_enabled and not mech_produced`, the reserve reads the switch.

**D26. The swap is gated on who is CANONICAL, not on the flag** (`94385ea`) — *a regression this
review introduced and then caught.* Council #4 moved the findings swap out of `build_synth_inputs`
and into the cycle body, so it would reach `fuse_panel` and not just `findings`. That was right, but
it silently widened the swap's scope: `build_synth_inputs` was only ever reached in non-`llm` modes,
while the cycle body runs in all of them. `llm`/`shadow` + dimensions — a combination D24's own
validator permits deliberately (Phase 4a's dark wiring) — began handing the BRAIN a panel block built
from findings it did not produce. Measured, not reasoned: the prompt bytes differ, and the cycle then
returns None outright, because the brain's `dimensions_aligned` disagrees with the code count from
the mechanical fusion, the repair fires and fails. No snapshot — the exact defect Phase 5 exists to
fix. Measuring and putting in force are separate questions and the flag only answers the first: the
comparison now runs whenever the classifiers are on, the swap only where `brief_mode` is `mech` or
`mech_shadow`.

**D27. Parity is persisted, not only logged** (F9, `94385ea`, migration **0028**).
`log_findings_parity` computed the diff *behind* its own `isEnabledFor(INFO)`, so `LOG_LEVEL=WARNING`
deleted the sprint's headline measurement — and since the line was the only copy, nothing downstream
could tell "they agreed" from "no one looked". Split into a pure `compare_findings` and a print, and
stored on `staging_fusion_panels` (`findings_agree`, `findings_parity`, `findings_in_force`). That
table rather than `staging_mech_directives`, which is the closer semantic fit but writes no row in
`llm` mode — precisely the dark mode the measurement serves. NULL means *not measured* and is kept
distinct from 0, *measured, agreed on nothing*.

**Council #5. `MECH_BIAS_INVALID` needs its OWN gate** (`44bfda9`). The premise a directive was
written on can stop holding: its invalidation trigger fires, or the bias flips under it. Emission
already has branches for that, E3 FLIPPED and INVALIDATED_AMBIGUOUS, and for a mechanical signal
they are structurally unreachable: the mechanical candidate sets `signal_type = parsed_brief.bias`,
which makes `brief_bias == sig` a tautology. Against the 4500 s freshness TTL at `main.py:649` that
is up to 75 minutes of emitting a bias the tracker has explicitly invalidated. So the check moves
into the producer, under its own gate name, where the tautology cannot swallow it.

**Council #2. `MECH_POSITION_OPEN` needs its own gate for the same reason** (`44bfda9`). The
mechanical candidate is a pure function of a directive that is regenerated hourly and valid for 75
minutes, so every slot inside its life reproduces the identical candidate. The dedup cooldown cannot
catch that: `signal_dedup_window_minutes` is 10 against a `signal_interval_seconds` of 600, so which
side of the threshold a repeat lands on is decided by sub-second latency jitter, and with the LLM out
of the loop that jitter is all that is left. A live same-direction position is therefore checked
directly rather than inferred from the cooldown.

---

## 8. What the council found that code cannot fix

These are recorded rather than repaired. Each is pinned by a test where a test can express it, so
the next person meets the fact instead of rediscovering it.

**D28. F6 / F14 / F15 — the mechanical producer writes a DIRECTIVE; every downstream measurement
layer parses the MICRO's trade plan.** One root cause, three dark surfaces:

- **F14, construction `enforce`.** `_select_recipe` demands a literal `Construction Recipe: <ID> @
  <price>` line in `raw_response`; `emission.py` interleaves H5 into `_ENFORCE_GATE_ORDER`, so a
  missing declaration becomes the primary reason. The mechanical candidate's `raw_response` IS the
  `<brief_directive>` and has no recipe vocabulary. **Under enforce, 100% blocked** — not a tuning
  problem. Pinned in `test_mech_candidate.py` with both controls: the SAME candidate against the
  SAME menu returns PASS with `require_declaration=False` and even selects `S1_DEFENDED_REVERSAL`;
  prepend the declaration by hand and enforce passes too. The recipe choice is the whole of the
  missing work.
- **F15, the §1.11 placement observer.** `_init_placement_path` re-parses the raw `Entry Zone`
  bounds; there is no entry line, so `bounds is None` and no `placement_path` is ever attached. The
  telemetry reads empty for 100% of mechanical emissions, which looks identical to "nothing was
  emitted".
- **F6, the cause.** No entry-timing layer replaced the micro. The micro chose an entry zone, a
  recipe and an anchor; the synthesizer chooses a direction and a conviction. Building that layer is
  the fix for all three, and it is real design work — out of scope for a fix pass.

*Latent, not live:* all three profiles ship `archetype_construction: shadow` and
`products/profiles.py:219` startup-rejects `enforce` until the operator checkpoint (pinned by
`test_pre_checkpoint_enforce_rejection`). **This corrects the standing "GC enforce" note** — GC is
not in enforce and cannot be. Whoever lifts that guard has to satisfy the F14 test first.

**D29. F7 — the emission floor is uncalibrated for a one-degree-of-freedom producer.**
`params.floor`, `tier_high`/`tier_medium` and the clamp caps were cut against a producer whose score
varied across many inputs. The mechanical candidate's tier is a lookup —
`{"STRONG": "HIGH", "MODERATE": "MEDIUM", "WEAK": "LOW"}` — so the distribution those thresholds were
cut against no longer exists. Nothing here is wrong in code; the numbers simply no longer mean what
they meant. **This needs live data to re-cut and cannot be settled before the rebuild.** It is the
strongest argument for holding at `mech_shadow` until parity accrues.

**D30. F11 — "specialists off" does not mean "no LLM" in `mech_shadow`.** Phase 5's tests only ever
ran `mech`. `mech_shadow` fires one extra reference call (`cache=False`, no `mech_override`) purely
to fill the `brain_*` diff columns. Now pinned as a pair — `mech` makes 0 brain calls, `mech_shadow`
makes exactly 1 — so the cost is stated rather than assumed. Prod is `mech_shadow`; moving it to
`mech` is the operator env change in D21.

**D31. F16 — D18's bound is stated against the wrong denominator, and the right one is
unmeasurable today.** D18 bounds the veto's retirement at "9 directional signals of 1,528 attempts".
The veto only ever audits DIRECTIONAL signals, so dividing by all attempts understates its reach:
the correct denominator is the directional count, which is far smaller. The direction of the error
is known — **the loosening is larger than D18 claims** — but the magnitude is not. The query needs
`staging_signal_attempts`, and **the Docker engine returned a 500 on `docker ps` when I tried** (the
recurring wedge; `wsl --shutdown` is the operator's call, not mine). D18's flag stands, with its
magnitude now explicitly unquantified rather than quietly wrong.

**D32. F20's finding text could not be recovered, and that is a process failure.**
The council review ran in-session and its report was never written to a file. F20 survives only as a
label in a task list; its content went with the compacted context. F17 was in the same position and
could only be partly reconstructed — the one verifiable instance is `flow_quality`, distilled from
`fusion.flow_vote.quality` and read by no rule R1–R8 (now marked `CARRIED, UNREAD` in `KEYMAP`,
beside `value_reject_active`, which was already documented as inert). **A review whose findings live
only in a transcript is a review you can lose.** Future council reports get written to `tasks/`
before any fix is started.

---

## 9. What is still owed

Unchanged by this review, and none of it is code:

1. **The operator rebuild.** Nothing in this sprint is running (§6). Six commits now, not four.
2. **The env changes** (D21): `AI_MECH_DIMENSIONS_ENABLED`, `AI_MECH_CANDIDATE_ENABLED`,
   `AI_SPECIALIST_ENABLED=false` permanently, and `mech_shadow` → `mech`. D24's validator refuses the
   bad combinations at boot, so set them together.
3. **Migration 0028 must be applied WITH the rebuild — this one is not optional.** The model
   declares the three columns, so every INSERT names them. Against an unmigrated table Postgres
   rejects the row, `save_staging_fusion_panel` returns -1, and the orchestrator treats that as
   fatal (`"fusion-panel persistence failed — aborting cycle"`) and returns None. That is *every*
   bias cycle: no snapshot, `NO_CURRENT_SPECIALIST_BIAS` at the live gate, **no signals at all** on
   any product. Deploying the image without the migration is a full outage, not a lost measurement.
4. **The parity measurement itself** — still Phase 6's gate (D15), still the thing that decides the
   sprint, and still not begun.

---

## 10. D33: item 2 above is now EXECUTED (2026-08-05)

The operator granted one-time, scoped access to the env files for the D21 changes only. All four
flags are set. Item 2 of section 9 is done; items 1, 3 and 4 are untouched and still operator-owned.

| Flag | Where it lives | Before | After |
| --- | --- | --- | --- |
| `AI_BRIEF_MODE` | `.env.prod:96` | `mech_shadow` | `mech` |
| `AI_MECH_DIMENSIONS_ENABLED` | `.env.prod` (appended) | absent, so default `False` | `true` |
| `AI_MECH_CANDIDATE_ENABLED` | `.env.prod` (appended) | absent, so default `False` | `true` |
| `AI_SPECIALIST_ENABLED` | `docker-compose.yml:18,63,100` | `"true"` on all three services | `"false"` |

Two findings worth keeping from doing it:

- **`AI_SPECIALIST_ENABLED` was never in `.env.prod`.** It is a per-service `environment:` entry in
  `docker-compose.yml`, which overrides `env_file:`. Section 9 item 2 called all four "env changes",
  which would have sent someone to the wrong file for the one flag that can cause an outage. The
  committed default in `config.py:278` is already `False`; the compose lines were the override that
  kept specialists alive after the 07-30 incident.
- **Method:** `.env.prod` was changed with an anchored in-place `sed` plus an appended block. It was
  never read, copied or echoed. Verified structurally instead: 198 lines to 212, 82 keys to 84, and
  only the three mech keys displayed (all non-secret enums or booleans).

Verified, not assumed: the exact four-flag combination constructs `AIConfig` cleanly, so D24's
validator will not refuse the container at boot. The guard was also mutated in both directions and
refused each bad combination, so it is load-bearing rather than decorative. Separately confirmed that
the council finding about this configuration is fixed: `main.py:2815` skips the otherwise-fatal
specialist startup probe when specialists are off and the mechanical dimensions are serving, and it
is gated on the panel producer rather than on the flag alone.

**The armed hazard.** These take effect only on a container recreate. A recreate before the rebuild
and migration 0028 reproduces the measured 07-30 to 08-04 outage: zero signals on all three products,
by either of two independent routes (the specialist probe path, and the fusion INSERT path). The
precondition is written into both files at the point of change so a recreate cannot be done without
reading it.

---

## 11. D34: the LLM is retired on OUTCOME evidence, not findings agreement (operator ruling 2026-08-05)

Operator chose **Option C**. The system stays exactly as deployed (`133ead7-dirty`, specialists off,
mechanical in force) and the evidence that justifies the retirement is emission and outcome quality
measured against the existing baselines, not per-key agreement between the LLM and the classifiers.

**This supersedes D15's gate.** D15 said retire by switch and validate with a live parity reading.
That reading is structurally unobtainable in the shipped configuration and the operator has ruled we
will not buy it back.

**Why the parity reading cannot be taken here.** `orchestrator.py:2859` returns no parity when the
panel carries no `invoked_keys`. With `AI_SPECIALIST_ENABLED=false` the panel IS the mechanical
findings, so a comparison would score it against itself. Verified live: the first post-deploy cycles
(2026-08-05 07:24:26, all three products) wrote `findings_agree`, `findings_parity` and
`findings_in_force` as NULL.

> **NULL in these three columns is CORRECT in this configuration. Do not file it as a defect.**
> NULL means "not measured", which is exactly true. Migration 0028 is not wasted: the columns start
> populating the moment specialists are ever re-enabled, with no further code change.

**What was rejected and why.** Turning specialists back on to harvest parity (Option B) was declined
on two grounds, both worth keeping. First, `main.py:2815` skips the specialist startup probe *only*
while specialists are off, so re-enabling them re-arms a FATAL boot gate against provider legs that
have been unreliable. Second, findings agreement without a chance-agreement baseline is close to
uninterpretable: both sides default to the same modal state often enough that a high score can
reflect the base rate rather than skill. That is the same failure shape as the conditioner sweep,
where the deciding margin was smaller than the harness error.

**What must be measured instead.** Emission rate, error rate and signal outcomes, compared against
BOTH baselines rather than only the flattering one: the stale pre-cutover numbers, and the 2026-08-04
restored-LLM control window. Proposed exit criterion, reusing the standard already set for the
emission checkpoints: **at least 40 outcome-bearing signals per symbol and at least 5 sessions.**
That number is a proposal, not a ruling, and it is the one thing here still owed an operator decision.

**The honest cost of this choice.** Emission is rare, so outcome evidence accumulates slowly and the
retirement stays formally unvalidated for longer than a parity read would have taken. The operator
accepted that trade explicitly, consistent with the standing "signals must work with no LLM" and
no-shadow-launch rulings.

**Still unverified at the time of this ruling:** the mechanical ATR trade-plan filler has never
executed. No signal of any type has emitted since the deploy. A live directional signal carrying a
NULL `stop_loss` remains the worst available outcome and its documented response is
`AI_BRIEF_MODE=shadow` plus a recreate.

---

## 12. D35: D34's exit criterion is ratified as written, and the item is blocked rather than pending (2026-08-12)

D34 left one thing open: whether **at least 40 outcome-bearing signals per symbol over at least 5
sessions** is the right bar. The operator delegated the call. **The threshold is ratified unchanged,
and the item is re-labelled `blocked` rather than `awaiting-ruling`,** because it was never a
decision problem. The bar is not what is holding it up.

**Prediction, stated before measuring:** well under 40 per symbol. Confirmed.

**Measured 2026-08-12 against `booksmart_data`.** Distinct outcome-bearing signals, all time:

| instrument | outcome-bearing signals | sessions | first | last |
|---|---|---|---|---|
| GCQ6 | 17 | 7 | 2026-07-08 | 2026-07-30 |
| ESU6 | 16 | 10 | 2026-07-20 | 2026-08-05 |
| NQU6 | 3 | 2 | 2026-07-29 | 2026-07-30 |

Only two outcome kinds exist at all: `TARGET_HIT` 54 and `STOP_HIT` 28. The last outcome of any kind
on any product is **2026-08-05**, and no signal has been emitted since: last emission is ESU6
2026-08-04, GCQ6 and NQU6 both 2026-07-30.

**The pipeline is not dark. It declines every attempt.** Over the three days to 2026-08-12 18:20 UTC
it ran 778 attempts across the three products and emitted nothing:

| failed gate | bias status | attempts |
|---|---|---|
| `MECH_WAIT` | HOLDS | 748 |
| `MECH_BIAS_INVALID` | FLIPPED | 30 |

That is a 100% decline rate, against the 96% recorded earlier in the sprint, so the veto rate has not
improved; it has closed the remaining gap.

**Why the threshold is not lowered.** Making the bar reachable by moving it is how the two earlier
mech checkpoints came to read as quietly passed when what actually happened is that they starved.
Lowering 40 to a number the current data can reach would buy a retirement decision backed by three
signals on NQ. The bar is a statistical bar and it stays; the numerator is the problem.

**Removal trigger.** This unblocks when emission resumes, not when a number is renegotiated. At the
best historical rate on record (ESU6, 16 signals over 10 sessions, about 1.6 per session) 40 signals
is roughly 25 sessions per product, so about five trading weeks *after* emission restarts. That is
the honest cost of D34's choice and it should be stated whenever this item is quoted as pending.

**The lever is the decline rate, and it is the same lever T11 sits on.** `MECH_WAIT` is the
directive's designed veto path, and the directive's inputs are the specialist findings, so the
degrade rate on those findings is what moves it. This item should not be re-opened as a threshold
question again.

⚠ **GC's outcome history is on a contract that no longer trades.** All 17 GC rows are `GCQ6`; the
live GC instrument is `GCZ6`. A criterion keyed on instrument restarts GC's count at zero, which
neither D34 nor the register entry anticipated.

**Re-measure rather than re-argue.** Two commands, both read-only:

```bash
docker exec -i booksmart-timescaledb-1 psql -U booksmart -d booksmart -c \
  "SELECT split_part(s.instrument,':',1) AS instr, count(DISTINCT s.signal_id) AS outcome_bearing, \
          count(DISTINCT s.generated_at::date) AS sessions, max(e.created_at) AS last_outcome \
     FROM booksmart_data.signals s \
     JOIN booksmart_data.signal_events e ON e.signal_id = s.signal_id \
    WHERE e.update_type IN ('TARGET_HIT','STOP_HIT') GROUP BY 1 ORDER BY 1;"

docker exec -i booksmart-timescaledb-1 psql -U booksmart -d booksmart -c \
  "SELECT coalesce(failed_gate,'(null)') AS failed_gate, count(*) AS n \
     FROM booksmart_data.signal_attempts \
    WHERE created_at >= now() - interval '3 days' AND outcome='NO_SIGNAL' \
    GROUP BY 1 ORDER BY 2 DESC;"
```

**Ruled out while measuring this.** The zero was not a recording break and not a schema artefact:
`signal_attempts` is writing continuously, latest row 2026-08-12 18:20 UTC on all three products, so
the runtime, the scheduler and the persistence path are all healthy. The `SKIPPED` rows (about 40 per
product, all stamped 13:40:00) and the 14 `PIPELINE_ERROR` rows per product on 2026-08-11 03:40 are
separate and are not what suppresses emission.
