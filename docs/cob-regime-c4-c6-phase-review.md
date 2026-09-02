# COB regime badge — C4/C5/C6 adversarial phase review

```
STATUS: complete
LAST UPDATED: all five gates run and pasted; 20 raw findings culled to 11 verified and
              8 refuted; §11.3 assessed; verdict written
TOOLS: Bash EXECUTES (side-effect probe: Bash wrote rvprobe.txt, PowerShell Get-Content
       read it back as "probe-c4c6" — two different tools, so the write really happened).
       PowerShell works. Read/Grep/Glob work. All five mechanical gates ran and are
       reported with their exit codes, none off empty output alone.
CHECKED: plan §3/§6/§7/§9/§11; full diffs of 51e5f6ee, 6189774e, 1703dcd4;
         dynamics.py:128-134, :631-830; serializers.py:834-841; CobModule.tsx (whole);
         CobModule.test.tsx (whole); guards.ts:365-373 + lib/guard.ts; guards.test.ts;
         events.ts CobRegime; Badge.tsx + Badge.test.tsx + Chip.test.tsx;
         FlowModules.test.tsx CobModule block; FlowPage.tsx BookChip + FlowPage.test.tsx;
         useFlowLive.ts:236 + useFlowLive.test.tsx; useOverlayData.ts;
         mock fixtures/events.ts buildCobSnapshot; contract.test.ts; cobParity.test.ts;
         frontend/contract/ws_contract.json; every frontend consumer of CobRegime by
         grep; persistence writers (liquidity_regimes) by grep; scripts/ by grep;
         BBO timestamp provenance end to end across all five BBOEvent construction
         sites; specialist prompt path registry.py:272 -> runtime.py:686-696.
CONFIRMED: F1-F11 below, each with the line read or the command run.
OUTSTANDING: nothing. Mutations are labelled ANALYTIC where they were reasoned rather
         than applied — this reviewer is read-only and two sessions share this tree, so
         no mutant was written to disk. One float claim (F9) was settled by a PROBE, not
         by reasoning, and the probe output is pasted.
```

## Toolset preflight

| Tool | Result |
| --- | --- |
| `Bash` | **Executes.** `echo probe-c4c6 > .../rvprobe.txt` via Bash, then `Get-Content` via PowerShell returned `probe-c4c6`. Cross-tool confirmation, so this is not an output-capture artifact. |
| `PowerShell` | Works. Ran pytest, ruff, tsc, vitest and the legacy-client gate. |
| `Read` / `Grep` / `Glob` | Work. |

## Revisions read

Working-tree copies of every reviewed source file are byte-identical to `1703dcd4`:
`git diff --stat 1703dcd4 HEAD` touches only `.gitignore`,
`tasks/cob-regime-badge-2026-09-01.md` and `tests/fakes/test_contracts.py`. Citations are
`path:line@1703dcd4` and resolve against the working copy as well.

Note the actual HEAD is `f4df4755`, not the `8c2b3bbc` the dispatch names; two later
commits (`1da83e46`, `cf642c08`, plus two task-log commits) landed after it. None touches
a reviewed file.

## Verdict

**FIX-FIRST (NEEDS-FIXES).** The shipped code does what §3 and §6 specify, all five gates
are green, and I found no production correctness defect in the emitted path. What I did
find is that the guard layer, the mutation coverage and the offline fixture do not hold up
the wire the plan just built: three MAJORs, all of which let a real defect ship green.

**One escalation note the caller should weigh, not a blocker.** §9 routes C2 and C8 to the
max-tier council on the rule *"they change what the macro and specialist prompts read.
That is the live signal path"*, and routes C4/C6 here as *"additive wire fields and
display"*. C4 also changes what the liquidity specialist prompt reads: `get_summary()` is
`heatmap_dynamics` (`heatmap.py:520-521`, `context_engine.py:154`), `heatmap_dynamics` is
in `OWN_PAYLOAD_KEYS["liquidity"]` (`registry.py:272`), and `runtime.py:686-696` renders
the whole dict into the prompt body. So C4 meets §9's own escalation criterion and was
routed one tier below it — which is exactly how §11.3's MAJOR came to be found by a
phase reviewer rather than a council. **Recommend `opus-reviewer` at max for the §11.3
fix when it is taken**, since that one is a deliberate change to prompt text on the live
model path.

## Cull

**20 raw → 11 verified → 8 refuted → 1 reclassified as an out-of-scope design note.**

## Findings

### F1 [MAJOR] `frontend/src/types/guards.ts:369-372@1703dcd4` — the snake→camel mapping of all three new fields is pinned by nothing

`parseCobRegime` is the only place the wire names `shift_ticks` / `shift_basis` / `since`
become `shiftTicks` / `shiftBasis` / `since`. The only assertion touching those fields is
`frontend/src/types/guards.test.ts:99-105`, and it asserts the **all-null** case.

**Analytic mutant (reasoned, not applied):** return `shiftTicks: null, shiftBasis: null,
since: null` unconditionally, or misread the wire key as `v.shiftTicks`. Every arm that
could see it, enumerated by `grep -rn "parseCobRegime\|shiftTicks" frontend/src`:

| Arm | Under the mutant |
| --- | --- |
| `guards.test.ts:99-105` | passes — it expects null |
| `guards.test.ts:106` `.not.toBeNull()` | passes |
| `useFlowLive.test.tsx:109` | asserts `cob?.regime?.state` only |
| `mock/fixtures/contract.test.ts:173-179` | asserts `regime.state` only |
| `mock/cobParity.test.ts:36-37` | **explicitly excludes** the nested `regime` dict, by its own comment: *"the top-level payload fields, excluding nested `balance`/`regime`/element dicts"* |
| `CobModule.test.tsx:114-123` | builds `CobRegime` objects **by hand**; never goes through the guard |
| `FlowPage.test.tsx:78` | asserts `58/42 BALANCED`, state only |

The mutant survives the entire suite. The production symptom is that the chip degrades to
the bare label forever — which §3.5 deliberately made look like the normal older-backend
path, so it would not read as a fault. The serializer half of the same mapping *is* pinned
(`tests/websocket/test_new_events.py:221-244`); the client half is not, and
`cobParity.test.ts` is documented as not covering it.

**Smallest fix:** one line in the block that already exists in `guards.test.ts`:

```ts
expect(parseCobRegime({ state: 'UPTREND', confidence: 0.8, shift_ticks: 3.8, shift_basis: 'avg', since: 1756000000 }))
  .toEqual({ state: 'UPTREND', confidence: 0.8, shiftTicks: 3.8, shiftBasis: 'avg', since: 1756000000 });
```

### F2 [MAJOR] `frontend/src/services/mock/fixtures/events.ts:648-650@1703dcd4` — the mock pairs a random sign with the label, so the offline harness renders `UPTREND -4.2t`

```ts
shift_ticks: regimeState === 'UNKNOWN' ? null
  : usesMax ? shiftMagnitude : shiftMagnitude * pick(rng, [1, -1] as const),
```

The sign is drawn independently of `regimeState`. The live path cannot produce that
pairing: `dynamics.py:681-684@1703dcd4` gates `UPTREND` on `bid_shift > trend_shift and
ask_shift > trend_shift`, so `avg_shift` is strictly positive there; `:685-688` gates
`DOWNTREND` on both shifts below `-trend_shift`, so `avg_shift` is strictly negative. Only
`TRANSITIONAL` legitimately takes either sign. So the mock shows `UPTREND -4.2t` and
`DOWNTREND +4.2t` on roughly half of those frames.

This contradicts C4's own commit message: *"The mock event builder is widened with it so
the offline harness cannot show a basis and sign combination the live path never
produces."* The **basis** half is implemented (`usesMax` at `:646`); the **sign** half is
not, and the sign is the half §3.2's table calls out.

Nothing asserts the invariant either: `contract.test.ts:173-179` checks
`COB_REGIMES.has(regime.state)` and stops, and `cobParity.test.ts` skips the nested block
by construction.

**Blast radius, stated honestly:** mock-only. `providers.tsx:73` gates the MockDataSource
on the build-time `import.meta.env.VITE_USE_MOCK === 'true'`, so production is unaffected.
The cost is that the offline harness — the only place a human sees this chip before a
deploy — displays a state the design says is impossible, and the commit record says it
cannot.

**Smallest fix:** derive the sign from the label, e.g.
`state === 'DOWNTREND' ? -m : state === 'UPTREND' ? m : m * pick(rng, [1, -1])`, plus one
arm in `contract.test.ts` beside the existing state arm.

### F3 [MAJOR] `src/booksmart/indicators/liquidity/dynamics.py:693-704@1703dcd4` — 3 of the 7 branches of §3.2's locked table have no shift/basis arm

`TestRegimeShiftAndDwell` (`tests/test_liquidity_indicator.py:1457-1603@1703dcd4`) covers
`UPTREND`, `DOWNTREND`, `RANGE` and `BREAKOUT_IMMINENT`. Not covered:

- **`TRANSITIONAL`, both arms** (`:693-700`). Analytic mutant `shift_ticks, shift_basis =
  max_shift, "max"` on either arm survives. `TRANSITIONAL` is the only other **signed**
  label — its whole information is which of the two arms fired (`avg_shift > trend/2` vs
  `< -trend/2`) — and `max_shift` is unsigned by construction (`:668`), so the mutant turns
  a two-way label into a one-way magnitude on the chip and in the specialist prompt.
- **The `else:` `RANGE` branch** (`:701-704`). `test_range_reports_the_unsigned_max`
  (`:1513-1529`) uses `bid_shift 1.8, ask_shift 0.3`, so `max_shift = 1.8` and
  `regime_range_max_shift = 2.0` (`indicators/liquidity/config.py:83`) — it takes the
  **first** `RANGE` branch at `:677`. The `else` branch is reachable (e.g. `bid_shift 4.0,
  ask_shift -3.0` → `max 4.0`, `avg 0.5`) and its mutant to `avg_shift, "avg"` survives.

§7's matrix specifies M2 against `UPTREND` only, so the gap sits in the plan as much as in
the diff; M2 is satisfied literally while the property it exists to protect is not.

**Smallest fix:** two arms reusing `_inject_regime_frames` — one with skews between
`trend_shift/2` and `trend_shift` (TRANSITIONAL, both signs would be two arms), one with
opposed shifts that clear `range_max` without clearing `breakout_shift`.

### F4 [MINOR] `frontend/src/features/flow/modules/CobModule.tsx:48-57@1703dcd4` — the hover copy describes a number and a time that are not on the chip

`regimeHelp` fires on `regime.state !== null` alone; it never looks at `shiftTicks` or
`since`. So on the two states where those are null it emits copy about absent content:

- **Every session start and every `reset_session()`.** `dynamics.py:778-783@1703dcd4`
  clears the three fields and sets `_current_regime = "UNKNOWN"`, and `_detect_regime`
  returns early until the ring refills (`:635`). The wire then carries `state: "UNKNOWN",
  shift_ticks: null, since: null`, the chip reads `UNKNOWN`, and the title reads *"both
  sides of the resting book moved its volume-weighted centre of mass by this many ticks …
  The time is how long this label has held."*
- **The older-backend path §3.5 exists for**, same shape.

`stat` at `:50` also defaults to `'both sides'` when `shiftBasis` is null, asserting a
statistic that was never sent. §6.3(d) specifies exactly this code, so it is inherited
rather than invented, but §3.5's promise is "degraded, not broken", and a sentence about a
number that is not on screen does not meet it.

**Smallest fix:** gate on content, not on the label —
`if (!regime || regime.state === null || regime.shiftTicks === null) return undefined;`

### F5 [MINOR] `frontend/src/features/flow/modules/CobModule.tsx:23@1703dcd4` — the `Math.max(0, …)` clock-skew clamp has no arm

**Analytic mutant:** `const s = Math.floor(Date.now() / 1000) - sinceEpoch;`. Every arm in
the D490 block (`CobModule.test.tsx:145-155`) uses `since: NOW_S - <positive>`, so none
produces a negative `s` and the mutant survives; the render would be
`UPTREND +5.2t · -34s`.

Not hypothetical: §3.3 names client clock skew as the tolerance this design accepts and
this clamp as the whole mitigation. A client clock a minute behind the server puts every
fresh transition in the negative branch.

**Smallest fix:** one row in the existing `it.each` table, written as `since: NOW_S + 30`
expecting `0s`.

### F6 [MINOR] `src/booksmart/indicators/liquidity/dynamics.py:713@1703dcd4` — the 2-decimal rounding of `regime_shift_ticks` is unpinned, and the sibling field has a dedicated test for exactly this

**Settled by a probe, not by reasoning.** The UPTREND arm's arithmetic, replicated from
`_inject_regime_frames`:

```
bid_shift 3.0999999999994543
ask_shift 4.499999999998181
avg 3.7999999999988177 round2 3.8 equal False
max 4.499999999998181 round2 4.5 equal False
```

So `round(shift_ticks, 2)` is not an identity here. But
`tests/test_liquidity_indicator.py:1498` asserts `pytest.approx(3.8)` with the **default
relative** tolerance (1e-6), and `|3.7999999999988177 - 3.8| = 1.2e-12`. **Deleting the
`round()` leaves every arm green.**

The same file already argues why that matters, for the sibling field, at `:1396-1399`:
*"The write must sit BELOW the round(), or an unrounded float reaches the specialist
prompt."* That is literally true of `regime_shift_ticks` too — it lands in
`_render_evolution_block`'s `{value!r}` and in `_state_digest` — and there is no
`test_published_shift_is_rounded_to_two_decimals`.

Note the class docstring at `:1464-1466` correctly identifies the relative-tolerance trap
and fixes it for `regime_since` via `EPOCH_TOL`, and then leaves the same trap in place on
the ticks assertions one line below.

**Smallest fix:** `assert summary["regime_shift_ticks"] == 3.8` (exact) in one arm, or
`abs=1e-9`.

### F7 [MINOR] `frontend/src/features/flow/modules/CobModule.tsx:22@1703dcd4` — `fmtDwell`'s null branch is dead

`grep -rn "fmtDwell" frontend/src` returns the definition at `:21` and one call at `:44`,
and that call site is already inside `if (regime.since !== null)`. So
`if (sinceEpoch === null) return '—';` cannot run. It is copied from `fmtAge` at `:64`,
where the branch *is* reachable because `MarkerRow` passes a nullable `m.ts`. Harmless, but
it is an untestable branch and it makes `fmtDwell` look like it owns a case `headerBadge`
actually owns.

**Smallest fix:** take `sinceEpoch: number` and drop the branch.

### F8 [MINOR] `frontend/src/features/flow/modules/CobModule.tsx:34-35@1703dcd4` — an unknown `shift_basis` is silently treated as signed

`basis === 'max' ? … : …` makes `avg` the default for every other value, including `null`
and anything a newer backend adds. §3.2 locks the vocabulary at two values, so this is
forward-compatibility rather than a live defect, but the failure is silent and
directional: a future unsigned statistic would print a `+`/`-` that means nothing, and
`regimeHelp:50` would name the wrong statistic beside it.

**Smallest fix:** invert the default — treat `'avg'` as the signed case and everything else
as unsigned. Printing no sign on a signed number loses information; printing a sign on an
unsigned one asserts a fact.

### F9 [MINOR] `frontend/src/features/flow/modules/CobModule.tsx:127-129@1703dcd4` — the permanent caption renders under both empty states

The caption sits after the `DepthBar` / `EmptyState` conditional and is unconditional, so
a closed-market card reads `no book data · market closed` / `book drift · not price`, and
an empty live book reads `book empty` / `book drift · not price`. In both, the caption
explains a chip that at that moment reads `—`. Placement is exactly §6.3(d), so this is
inherited; it is still a card explaining a thing it is not showing.

**Smallest fix:** gate the caption on `bidPct !== null`, or move it inside the non-empty arm.

### F10 [MINOR] `src/booksmart/indicators/liquidity/dynamics.py:817@1703dcd4` — a naive `datetime` reaching `.timestamp()` fails silently, and only under `FEED_MODE=replay`

`self._regime_since.timestamp()` reads a naive datetime as **local** time. I traced every
`BBOEvent` construction site (`grep -rn "BBOEvent(" src/booksmart`) and four of five are
tz-aware UTC by construction: `nats_feed.py:1242` and `:1244`
(`datetime.fromtimestamp(..., tz=timezone.utc)` / `datetime.now(timezone.utc)`),
`mbo_handler.py:61` and `:158` (`tz=timezone.utc`), `synthetic_feed.py:121`
(`datetime.now(timezone.utc)`). **The fifth is not:** `replay_feed.py:198` is a bare
`datetime.fromisoformat(ts_str)`, which is naive whenever the recorded string carries no
offset.

Under replay on this host (UTC+2) that makes `regime_since` 7,200 s early, and the client
subtracting it from `Date.now()` shows a dwell two hours too long — with no error
anywhere, because `.timestamp()` does not raise on a naive value. This is a **new** silent
path: before C4 no code called `.timestamp()` on this datetime.

Production is `nats` mode, so the exposure today is replay only.

**Smallest fix:** either normalise at the boundary (`ts if ts.tzinfo else ts.replace(tzinfo=timezone.utc)`)
in `get_summary`, or assert tz-awareness once where the frame timestamp enters `on_frame`.

### F11 [MINOR] `frontend/src/features/flow/FlowModules.test.tsx:363@1703dcd4` — the fixture C6 edited still encodes an impossible regime state

`regime: { state: 'BALANCED', … }`. `BALANCED` is not a member of the LiquidityDynamics
regime axis; `mock/fixtures/contract.test.ts:162` enumerates it as
`UNKNOWN | RANGE | UPTREND | DOWNTREND | BREAKOUT_IMMINENT | TRANSITIONAL`, and the mock
builder's own comment at `events.ts:643-644` says these are *"NOT the book-balance labels
this once used"*. C6 rewrote this exact line and the assertion under it, and left the
impossible value.

Harmless to the assertion (`headerBadge` passes any string through), but the test now reads
as if `BALANCED` were a real wire value, which is the misconception the sibling file's
comment exists to prevent. `FlowPage.test.tsx:78` carries the same fixture value.

**Smallest fix:** `state: 'RANGE'` in both, no assertion change needed.

## §11.3 — is the recorded MAJOR's reasoning right?

**Yes, and it is understated in one respect and slightly generous in another.**

Mechanism, re-confirmed independently rather than taken on report:
`heatmap.py:520-521` returns `self._marker.get_summary()` whole; `context_engine.py:154`
makes it `ctx["heatmap_dynamics"]`; `registry.py:270-279` puts that key in
`OWN_PAYLOAD_KEYS["liquidity"]`; `runtime.py:634` (`_own_payload`) takes the whole dict and
`runtime.py:686-696` renders `f'<field name="{field}">{value!r}</field>'` into the prompt
body. So `'regime_since': 1756795200.0` is shown to the model verbatim. Confirmed.

Precedent, re-confirmed: `dynamics.py:481-482` builds a stacking entry with **both**
`"timestamp": timestamp.isoformat()` and `"timestamp_raw": timestamp`, and
`_filter_recent` at `:806` strips the raw form before publication. The settled convention
in this exact dict is that time travels as ISO and the machine form does not. Confirmed.

**Understated.** §11.3 says the epoch has "no unit and no label in a prompt whose every
other number is in a trader unit". It is worse than that: the reference clock the model
would subtract from is in the **same XML tag** and in a **different representation** —
`_render_evolution_block` stamps `ts="{ctx['timestamp']}"` and `context_engine.py:127`
sets that to `now.isoformat()`. So the model is handed an ISO instant and an epoch float
and asked to difference them. That strengthens the finding rather than weakening it.

**Are `regime_shift_ticks` and `regime_shift_basis` genuinely fine? Mostly yes, with one
caveat §11.3 does not name.**

- `regime_shift_ticks` carries its unit in its own key. There is no anchor to compute, no
  representation mismatch, and its magnitude reads as a quantity on sight. Fine.
- `regime_shift_basis` is a two-value enum, but its **semantics are documented nowhere the
  model can see.** `skills/specialists/liquidity.md:385` mentions `heatmap_dynamics` once,
  as *"(active stacking vs pulling)"*, and never enumerates the regime fields at all. So
  the model gets `'regime_shift_basis': 'avg'` with no statement that `avg` means the value
  beside it is **signed** and `max` means it is **unsigned**. That is a real, if small,
  interpretive gap — and it is the gap that decides whether a negative number is a
  direction or an artefact.

The difference in kind still holds: a mis-inferred enum degrades a nuance, an
uninterpretable epoch destroys the whole field. **§11.3's conclusion and its recommended
fix (`regime_since_iso` beside the epoch, following the file's own precedent) stand.** If
that change is taken, one sentence in `skills/specialists/liquidity.md` naming the two
bases costs nothing and closes the caveat above — and per §9 both belong to a max-tier
council, since they are edits to live prompt text.

## Refuted (8 raw findings that did not survive verification)

| # | Raw finding | Why it was refuted |
| --- | --- | --- |
| R1 | `chip()` locating the badge with `container.querySelectorAll('.badge')` is a change detector coupled to a CSS class | It is the established convention in this suite, not a novelty: `FlowModules.test.tsx:96`, `RegimeTransitionsRibbon.test.tsx:94,146`, `GatedAttempts.test.tsx:47`, `SignalBoard.bias.test.tsx:211,221`, `SignalBoard.test.tsx:137,143`, `OptionsModules.test.tsx:129-155`, `StructureModules.test.tsx:220`. DAMP-consistent with 10 sibling files. |
| R2 | `expect(chip(...).textContent).toBe('UPTREND +5.2t · 12m')` asserts a whole rendered string, which D497 forbids | D497 forbids asserting on **prose**, on the ground that formatting changes. Here the format *is* the contract: §3.1 and §3.7 lock `LABEL ±X.Xt · Nm` down to the separator. Asserting it is asserting the seam the user reads, not mirroring the implementation. Sensitivity confirmed by inspection: `toFixed(1)` → `toFixed(2)` fails every arm. |
| R3 | `expect(badges).toHaveLength(1)` couples 13 arms to the card's badge count | It is a genuine resilience cost, but it is also the only thing stopping the helper from silently grabbing a marker badge, and the arms would break loudly and at the right place. Not a defect; noted and not raised. |
| R4 | `frontend/contract/ws_contract.json` was not updated for the three new fields | The manifest lists **top-level** field names only. `COB_SNAPSHOT` is `['ts','instrument','mid','bins','blocks','balance','regime','block_min_size']`, `regime` is already there, and the three fields are nested inside it. `ws_contract: 2` correctly stays put for a purely additive nested change. |
| R5 | The three fields are not persisted, so a history replay cannot show them | Nothing regressed. `liquidity_regimes` is written from `LiquidityRegimeEvent` (`dynamics.py:737-750`), which C4 did not touch, and the contract's `history.liquidity_regimes` list is unchanged. COB itself is not persisted at all (`CobModule.tsx:97-99`). Old and new rows are therefore indistinguishable because they are identical, which is the correct outcome. Also checked: no UI surface renders `liquidity_regimes` — `grep -rn "liquidity_regimes" frontend/src` returns only the mock generator and the domain-name type — so the clamped confidence D490 removed from the chip does not survive on another screen. |
| R6 | `Badge`'s new `title` prop has no arm in `Badge.test.tsx` | It is killed indirectly and adequately: deleting `title={title}` from `Badge.tsx:16` makes `CobModule.test.tsx:180-181` (`getAttribute('title')` `toContain`) and `:185` (`toBeNull`) fail. `Chip.test.tsx` has no `title` arm either, so §6.3(c)'s "mirroring `Chip` exactly" holds for the tests too. |
| R7 | The dispatch's premise that C4's tests were written alongside its code, not red-first | False. `2ce7ef5b test(cob): red arms for the shift, its basis, and the dwell` is C3 and it is the commit directly under `51e5f6ee` in `git log --oneline -- tests/test_liquidity_indicator.py`. C4's own test edits are narrow: it adds `EPOCH_TOL` and three `abs=` arguments, and updates two pre-existing `CobView` fixtures to typecheck. Strengthening a red arm in the green commit is a fair call, and it is the opposite of writing the test from the implementation. |
| R8 | `FlowPage`'s BOOK chip is a second `CobRegime` consumer that C6 left inconsistent with the card | `FlowPage.tsx:76-88` reads `live.cob?.regime?.state` only and never showed the confidence, so D490 changes nothing about it. Not an inconsistency. |

## Verified clean, with the evidence

| Area | Evidence |
| --- | --- |
| **Gate: pytest** | `$env:PYTHONPATH="src"; python -m pytest tests -q` → `7407 passed, 2 skipped, 25 deselected, 242 warnings in 585.40s`, `EXITCODE=0`. |
| **Gate: ruff** | `python -m ruff check --no-cache src scripts tests` → `All checks passed!`, `RUFF_EXITCODE=0`. `--no-cache` passed, per the false-clean trap. |
| **Gate: tsc** | `npx tsc -b` → `TSC_EXITCODE=0`. Re-run as `npx tsc -b --force` because an incremental no-op and a pass are the same empty output → `TSCFORCE_EXITCODE=0`. |
| **Gate: vitest** | `npx vitest run` → `Test Files 188 passed (188)`, `Tests 2460 passed (2460)`, `VITEST_EXITCODE=0`. |
| **Gate: legacy client** | `npm run check:no-legacy-client` → `check-no-legacy-client: CLEAN — no residual client/ references.`, `LEGACY_EXITCODE=0`. No bare `npm run build` was run at any point. |
| **Every frontend `CobRegime` consumer found** | `grep -rn "CobRegime\|parseCobRegime" frontend/src`: `guards.ts:365` (producer), `useFlowLive.ts:236` (sole caller), `useFlowLive.ts:60` (view type), `CobModule.tsx:39,48` (sole renderer), plus tests. `useOverlayData.ts` reads `ev.blocks` and `ev.block_min_size` and never the regime, so the chart overlay is not a consumer. `FlowPage.tsx:78` reads `.state` only. |
| **`scripts/`** | `grep -rln "COB_SNAPSHOT\|get_dynamics_summary\|get_summary()" scripts/` → no matches. Nothing under `scripts/` consumes either surface. |
| **`headerBadge` null combinations** | Read at `CobModule.tsx:39-46`. All eight: state+shift+since → `UPTREND +5.2t · 12m`; state+shift → `UPTREND +5.2t`; state+since → `UPTREND · 12m`; state alone → `UPTREND`; `state === null` (any other combination) → `—`; `regime === null` → `—`. All readable; the `· ` prefix travels with the dwell part so no orphan separator is possible. Arms exist for rows 1, 4 and 6 (`CobModule.test.tsx:126,161,165`). |
| **`fmtShift` sign behaviour** | `avg`+positive → `+3.8t`; `avg`+negative → `-3.4t` (`toFixed` supplies the minus); `max`+either sign → `8.1t` unsigned. `"-0.0t"` is unreachable on the live path: every `avg`-basis branch requires `|avg_shift| > trend_shift/2` (`dynamics.py:693,697`), and `max_shift >= 0` by `:668`. Arms at `CobModule.test.tsx:126,133-136,138-143`. |
| **`fmtDwell` boundaries** | `it.each` at `CobModule.test.tsx:145-155` sits **on** both sides of all three: 59/60, 3599/3600, 86399/86400, with `vi.setSystemTime` freezing the clock so a real tick cannot move a 3599 arm. This is the strongest part of the test block. |
| **`fmtDwell` vs `fmtAge` duplication (§3.3)** | Justified. The only genuinely shared code is one line (`Math.max(0, Math.floor(Date.now()/1000) - ts)`); the branch tables differ in resolution *and* in form (`Nm SSs` vs `Nh`). Folding them needs a resolution parameter, which is more indirection than the six lines saved. Drift risk is bounded: both are private to one 150-line file. One asymmetry worth knowing — `fmtAge`'s output is asserted nowhere (`FlowModules.test.tsx:375` sets `ts: now-5` and never checks the string), so `fmtAge` is the unpinned one, and that is pre-existing rather than C6's. |
| **`Badge` call sites** | `title?: string` is optional and React omits an `undefined` attribute, so no existing call site changes. `MarkerRow` (`CobModule.tsx:75`) passes none; `Badge.test.tsx` (3 arms) and every `.badge` querySelector above pass unchanged, which the green vitest run demonstrates rather than asserts. `CobModule.test.tsx:185` pins the `undefined` case explicitly. |
| **The caption breaks no assertion** | Green vitest across 2460 tests, plus `grep -rn "'\.badge'\|querySelector" ` over the COB-adjacent test files: every COB assertion is `toContain`, never a whole-container `toBe`, and no snapshot file exists for these modules. |
| **Timezone provenance of `_regime_since`** | Traced end to end: `on_frame(… timestamp …)` ← `heatmap.py:256-259` ← `heatmap.py:211 timestamp = bbo.timestamp` ← `order_book.py:185-191` ← `BBOEvent.timestamp`. All five construction sites read; four are tz-aware UTC by construction. The fifth is F10. |
| **Wire optionality in both deploy directions** | Old backend → new frontend: `serializers.py:837-841` uses `dynamics.get(...)`, so absent keys emit `null`, pinned by `test_new_events.py:210-219`; `parseCobRegime` never coerces (`lib/guard.ts:17-23` returns `null` for a non-number / non-string), so the chip degrades to the bare label, pinned by `CobModule.test.tsx:157-162`. New backend → old frontend: extra nested keys are ignored by structural typing, and `guards.test.ts:106` pins that an unknown extra key does not null the block. |
| **The specialist on-change cache** | §11.2's corrected note is right and needed no re-litigating here: the three new keys join `_state_digest`'s substrate through `_own_payload`, and C2b's `test_regime_confidence_alone_invalidates_the_liquidity_digest` already pins that a lone field change invalidates. C4 adds no new class of invalidation. |
| **Private state ARRANGES, never ASSERTS (D497)** | `_inject_regime_frames` writes `dyn._regime_frames` directly and the tests call `dyn._detect_regime(...)` directly — both arrange. Every assertion goes through `get_summary()`, a real seam. Compliant. |
| **Report path is tracked** | `.gitignore:368` is `!docs/cob-regime-c4-c6-phase-review.md`, and `git status --porcelain` lists the file as `??` (untracked, i.e. *not* ignored) rather than omitting it. |

## Out of scope: one design observation, not a defect finding

§3 is locked and I am not reopening it. This is recorded only because it is a testable
claim in the plan that the implementation does not deliver, and someone will re-derive it
later.

**§3.3's stated reason for the absolute epoch is not realised by C6's code.** The argument
is that a server-computed `age_seconds` *"would visibly jump in 10 s steps"* while *"an
absolute epoch ticks smoothly on the client"*. `fmtDwell` reads `Date.now()` at **render
time only**, and `CobModule` has no timer — it re-renders when a new `COB_SNAPSHOT` lands,
which is the same 10-second cadence. So the displayed dwell also advances in 10-second
steps, and above 60 s `fmtDwell` quantises to whole minutes anyway, which makes the
difference invisible except in the sub-60 s branch.

The epoch is still the better wire choice for other reasons (it is the raw fact, it
survives a client that later adds a timer, it matches `MarkerRow`'s existing
`fmtAge(m.ts)`), so nothing should change. The *justification* in §3.3 is the part that
does not survive contact with the code, and a later reader treating it as measured would
be wrong. A one-second interval tick in `CobModule` would make it true; that is a new
capability, not a fix.
