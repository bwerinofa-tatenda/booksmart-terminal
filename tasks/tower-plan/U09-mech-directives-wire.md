# U09: P4, the mech directive's hypotheses on the wire (two commits)

Read `tasks/tower-plan/U00-rules.md` first. This brief is
`tasks/tower-plan/U09-mech-directives-wire.md`.

**What and why.** The `mech_directives` history domain sends seven fields of each stored mech
directive, enough for the timeline's MECH row. Tower's SPECS page will also show the directive's
hypotheses, so this unit adds ten more: `conviction`, `primary_p`, the two alternatives
(`alt1_bias`, `alt1_p`, `alt1_activation`, `alt2_bias`, `alt2_p`, `alt2_activation`),
`rules_fired` and `digest_text`. The domain's query then selects exactly those seventeen columns,
so the large `inputs_json` and `narrative_envelope` columns are never loaded or sent. It makes two
commits:

1. **R (red):** the contract lists the seventeen fields; the history test stores values in the ten
   new columns and expects them back; the wire-column guard covers `mech_directives`. Three Python
   tests and one frontend contract test fail.
2. **G (green):** the normalizer sends the ten fields, the domain gets its `_WIRE_COLUMNS` entry,
   and the frontend mock builds the ten fields.

Every change is given below as exact text. Change no other line of these four files, and change no
other file: `frontend/contract/ws_contract.json`, `tests/websocket/test_history_specialists.py`,
`src/booksmart/websocket/history_api.py`, `frontend/packages/kit/src/services/mock/history.ts`.

---

## Step R (red): the contract and the tests expect the ten fields

#### R.1 EDIT `frontend/contract/ws_contract.json`

```find
    "mech_directives": ["generated_at", "cycle_id", "panel_id", "brief_mode", "bias", "brain_bias", "match_bias"],
```

```replace
    "mech_directives": ["generated_at", "cycle_id", "panel_id", "brief_mode", "bias", "brain_bias", "match_bias", "conviction", "primary_p", "alt1_bias", "alt1_p", "alt1_activation", "alt2_bias", "alt2_p", "alt2_activation", "rules_fired", "digest_text"],
```

#### R.2 EDIT `tests/websocket/test_history_specialists.py`

```find
# ── mech_directives (P12-1 Plan 3): keying="optional" + product_stamped, LEAN subset ──
```

```replace
# ── mech_directives (P12-1 Plan 3): keying="optional" + product_stamped ──
```

#### R.3 EDIT `tests/websocket/test_history_specialists.py`

```find
def _mech(generated_at, cycle_id, **overrides) -> StagingMechDirectiveModel:
    base = {
        "generated_at": generated_at,
        "created_at": generated_at,
        "cycle_id": cycle_id,
        "panel_id": f"pan-{cycle_id}" if cycle_id else None,
        "instrument": "GC",
        "brief_mode": "shadow",
        "bias": "LONG",
        "brain_bias": "LONG",
        "match_bias": True,
    }
```

```replace
_MECH_RULES = '["R5 options MEAN_REVERSION, flow fades nearer wall \\u2014 downgrade one tier"]'
_MECH_DIGEST = "## PRIMARY HYPOTHESIS\nLONG with moderate conviction."


def _mech(generated_at, cycle_id, **overrides) -> StagingMechDirectiveModel:
    base = {
        "generated_at": generated_at,
        "created_at": generated_at,
        "cycle_id": cycle_id,
        "panel_id": f"pan-{cycle_id}" if cycle_id else None,
        "instrument": "GC",
        "brief_mode": "shadow",
        "bias": "LONG",
        "brain_bias": "LONG",
        "match_bias": True,
        "conviction": "MODERATE",
        "primary_p": 0.6,
        "alt1_bias": "SHORT",
        "alt1_p": 0.2,
        "alt1_activation": "VALUE_ACCEPT:BELOW@VAL",
        "alt2_bias": "NEUTRAL",
        "alt2_p": 0.15,
        "alt2_activation": "SVI_REGIME:CHOPPY",
        "rules_fired": _MECH_RULES,
        "digest_text": _MECH_DIGEST,
        "inputs_json": '{"svi": {"regime": "TRENDING_LONG"}}',
    }
```

#### R.4 EDIT `tests/websocket/test_history_specialists.py`

```find
    # LEAN subset — EXACTLY the 7 contract fields, none of the heavy text columns.
    assert set(rows[0].keys()) == fields
    assert "rules_fired" not in rows[0]
    assert "digest_text" not in rows[0]
```

```replace
    # EXACTLY the contract fields; the audit columns never reach the wire (TD9 item 1).
    assert set(rows[0].keys()) == fields
    assert "inputs_json" not in rows[0]
    assert "narrative_envelope" not in rows[0]
    added = {
        "conviction": "MODERATE",
        "primary_p": 0.6,
        "alt1_bias": "SHORT",
        "alt1_p": 0.2,
        "alt1_activation": "VALUE_ACCEPT:BELOW@VAL",
        "alt2_bias": "NEUTRAL",
        "alt2_p": 0.15,
        "alt2_activation": "SVI_REGIME:CHOPPY",
        "rules_fired": _MECH_RULES,
        "digest_text": _MECH_DIGEST,
    }
    assert {key: rows[0].get(key) for key in added} == added, "a TD9 column lost its value"
```

#### R.5 EDIT `tests/websocket/test_history_specialists.py`

```find
def test_wire_columns_cover_every_normalized_field():
    """_WIRE_COLUMNS projection drift-guard (ultra-review 2026-07-20): every
    attribute normalize_specialist_finding_history reads must be selected, or
    projected Rows raise AttributeError at runtime."""
    from booksmart.websocket.history_api import (
        _WIRE_COLUMNS,
        normalize_specialist_finding_history,
    )

    class _Probe:
```

```replace
@pytest.mark.parametrize("domain", ["specialist_findings", "mech_directives"])
def test_wire_columns_cover_every_normalized_field(domain):
    """_WIRE_COLUMNS projection drift-guard (ultra-review 2026-07-20): every
    attribute the domain's normalizer reads must be selected, or projected Rows
    raise AttributeError at runtime."""
    from booksmart.websocket.history_api import _WIRE_COLUMNS

    assert domain in _WIRE_COLUMNS, (
        f"{domain} has no _WIRE_COLUMNS entry, so its query loads every column"
    )

    class _Probe:
```

#### R.6 EDIT `tests/websocket/test_history_specialists.py`

```find
                raise AssertionError(
                    f"normalizer reads {name!r} which _WIRE_COLUMNS does not select"
                )
            return

    probe = _Probe(_WIRE_COLUMNS["specialist_findings"])
    normalize_specialist_finding_history(probe)
    # And the projection lists nothing the normalizer never touches.
    unused = set(_WIRE_COLUMNS["specialist_findings"]) - probe.touched
    assert not unused, f"_WIRE_COLUMNS selects unread columns: {sorted(unused)}"
```

```replace
                raise AssertionError(
                    f"{domain} normalizer reads {name!r} which _WIRE_COLUMNS does not select"
                )
            return

    probe = _Probe(_WIRE_COLUMNS[domain])
    DOMAINS[domain].normalize(probe)
    # And the projection lists nothing the normalizer never touches.
    unused = set(_WIRE_COLUMNS[domain]) - probe.touched
    assert not unused, f"{domain} _WIRE_COLUMNS selects unread columns: {sorted(unused)}"
```

### Run step R

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U09-mech-directives-wire.md R`
   - Expect: `OP R.1 EDIT frontend/contract/ws_contract.json`, then `OP R.2 EDIT
     tests/websocket/test_history_specialists.py` and the same for `R.3` to `R.6`, then
     `APPLY R ok ops=6 files-written=2 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/websocket/test_history_specialists.py tests/websocket/test_frontend_contract.py --tb=line`
   - This is the red run. Expect exactly three `FAILED` lines:
     - `FAILED tests/websocket/test_history_specialists.py::test_mech_directives_fields_and_ascending`
     - `FAILED tests/websocket/test_history_specialists.py::test_wire_columns_cover_every_normalized_field[mech_directives]`
     - `FAILED tests/websocket/test_frontend_contract.py::test_every_history_normalizer_emits_contract_fields[mech_directives]`

     Then `3 failed, 85 passed, 2 warnings in <t>s` and `CHECK pytest exit=1`. Measured at 9,642
     ms. The three messages, in the `E` lines above the summary, are the proof that R is red for
     the stated reason:
     - the first: `assert {'bias', 'bra...ch_bias', ...} == {'alt1_activa...'alt2_p', ...}` with
       `Extra items in the right set:` (the normalizer sends seven fields, the contract lists
       seventeen);
     - the second: `mech_directives has no _WIRE_COLUMNS entry, so its query loads every column`;
     - the third: `mech_directives normalizer missing {` followed by the ten new field names.

     Any other failure, a different message, or an `error` is a STOP.
3. `node tasks/tower-plan/check.mjs vitest packages/kit/src/services/mock/fixtures/contract.test.ts`
   - Expect one failed test, `× every mock history domain matches the contract row keys (exact) >
     mech_directives`, whose diff lists the contract's fields the mock row lacks (`- "conviction"`,
     `- "digest_text"`, `- "primary_p"`, `- "rules_fired"` and the alternatives), then `Tests  1
     failed | 71 passed (72)` and `CHECK vitest exit=1`. Measured at 2,315 ms. Any other failure is
     a STOP.
4. `node tasks/tower-plan/check.mjs ruff tests/websocket/test_history_specialists.py`
   - Expect: `All checks passed!`, then `CHECK ruff exit=0`.
5. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U09-mech-directives-wire.md R`
   - Expect: `STAGED M	frontend/contract/ws_contract.json` and `STAGED M
     tests/websocket/test_history_specialists.py`; the commit hook's `All checks passed!`; git's own
     `[<branch> <sha>] test(history): ...` summary with `2 files changed, ...`; then
     `COMMIT R ok sha=<sha> files=2`.

#### R COMMIT

```message
test(history): pin the mech directive hypothesis columns

TD9 item 1 puts the directive's hypotheses on the mech_directives
wire: conviction, primary_p, both alternatives with their
probabilities and activations, rules_fired and digest_text. The
contract lists them, the history test stores a value in each and
expects it back, and the wire-column guard now covers mech_directives,
so its query must select exactly what the normalizer reads. Red: the
normalizer sends seven fields, the mock builds seven, and the domain
has no _WIRE_COLUMNS entry.

Step R of U09 in tasks/tower-plan.md.
```

---

## Step G (green): the normalizer, the wire columns and the mock

#### G.1 EDIT `src/booksmart/websocket/history_api.py`

```find
    """staging_mech_directives row → the per-cycle MECH timeline-row wire shape.

    LEAN subset (plan §5W2 P12): the timeline row is a heatmap cell + tooltip, so
    only the mech ``bias``, the brain-diff ``brain_bias``, and the ``match_bias``
    flag are serialized (plus ``brief_mode`` for the tooltip). The heavy text
    columns (rules_fired / digest_text / brain_text / invalidation / squeeze_watch)
    and the alt/conviction/primary_p fields are excluded for the page byte budget.
    ``match_bias`` is None whenever the brain reference is absent (mech mode / a
    mech_shadow reference failure) — the row renders the mech bias regardless.
    """
    return {
        "generated_at": _iso(row.generated_at),
        "cycle_id": row.cycle_id,
        "panel_id": row.panel_id,
        "brief_mode": row.brief_mode,
        "bias": row.bias,
        "brain_bias": row.brain_bias,
        "match_bias": row.match_bias,
    }
```

```replace
    """staging_mech_directives row → the per-cycle mech directive wire shape.

    The timeline's ``bias``, ``brain_bias``, ``match_bias`` and ``brief_mode``, then
    the directive's hypotheses: ``conviction`` and ``primary_p``, the two alternatives
    with their probabilities and activations, ``rules_fired`` (a JSON string, passed
    through) and ``digest_text``. ``inputs_json`` and ``narrative_envelope`` stay off
    the wire (TD9 item 1 of tasks/tower-design-2026-09-11.md). ``match_bias`` is None
    whenever the brain reference is absent (mech mode, or a mech_shadow reference
    failure); the row renders the mech bias regardless.
    """
    return {
        "generated_at": _iso(row.generated_at),
        "cycle_id": row.cycle_id,
        "panel_id": row.panel_id,
        "brief_mode": row.brief_mode,
        "bias": row.bias,
        "brain_bias": row.brain_bias,
        "match_bias": row.match_bias,
        "conviction": row.conviction,
        "primary_p": _f(row.primary_p),
        "alt1_bias": row.alt1_bias,
        "alt1_p": _f(row.alt1_p),
        "alt1_activation": row.alt1_activation,
        "alt2_bias": row.alt2_bias,
        "alt2_p": _f(row.alt2_p),
        "alt2_activation": row.alt2_activation,
        "rules_fired": row.rules_fired,
        "digest_text": row.digest_text,
    }
```

#### G.2 EDIT `src/booksmart/websocket/history_api.py`

```find
        "confirmed_regime",
        "transitions",
    ),
}
```

```replace
        "confirmed_regime",
        "transitions",
    ),
    # mech_directives never loads inputs_json or narrative_envelope (TD9 item 1).
    "mech_directives": (
        "generated_at",
        "cycle_id",
        "panel_id",
        "brief_mode",
        "bias",
        "brain_bias",
        "match_bias",
        "conviction",
        "primary_p",
        "alt1_bias",
        "alt1_p",
        "alt1_activation",
        "alt2_bias",
        "alt2_p",
        "alt2_activation",
        "rules_fired",
        "digest_text",
    ),
}
```

#### G.3 EDIT `frontend/packages/kit/src/services/mock/history.ts`

```find
const SPECIALIST_BIASES = ['LONG', 'SHORT', 'NEUTRAL'] as const;
```

```replace
const SPECIALIST_BIASES = ['LONG', 'SHORT', 'NEUTRAL'] as const;
// A mech alternative's activation by its bias: the most common one per bias in
// staging_mech_directives.
const MECH_ACTIVATIONS: Record<(typeof SPECIALIST_BIASES)[number], string> = {
  LONG: 'VALUE_ACCEPT:ABOVE@VAH',
  SHORT: 'VALUE_ACCEPT:BELOW@VAL',
  NEUTRAL: 'SVI_REGIME:CHOPPY',
};
```

#### G.4 EDIT `frontend/packages/kit/src/services/mock/history.ts`

```find
  // shared hourly cursor. Fields are EXACTLY the P12-1 mech_directives contract set.
```

```replace
  // shared hourly cursor. Fields are EXACTLY the mech_directives contract set.
```

#### G.5 EDIT `frontend/packages/kit/src/services/mock/history.ts`

```find
    return {
      generated_at: ts,
      cycle_id: mockCycleId(ts),
      panel_id: `PAN-${ts}`,
      brief_mode: pick(rng, ['shadow', 'mech_shadow'] as const),
      bias,
      brain_bias: brainBias,
      match_bias: matchBias,
    };
```

```replace
    // The hypothesis fields follow `bias` and draw nothing from rng: a draw here would
    // shift every later row of the seeded series, which the headless MECH checks read.
    const neutral = bias === 'NEUTRAL';
    const [alt1, alt2] = SPECIALIST_BIASES.filter((b) => b !== bias);
    const [p1, p2] = neutral ? [0.4, 0.25] : [0.2, 0.15];
    return {
      generated_at: ts,
      cycle_id: mockCycleId(ts),
      panel_id: `PAN-${ts}`,
      brief_mode: pick(rng, ['shadow', 'mech_shadow'] as const),
      bias,
      brain_bias: brainBias,
      match_bias: matchBias,
      conviction: neutral ? 'WAIT' : 'MODERATE',
      primary_p: neutral ? 0.3 : 0.6,
      alt1_bias: alt1,
      alt1_p: p1,
      alt1_activation: MECH_ACTIVATIONS[alt1],
      alt2_bias: alt2,
      alt2_p: p2,
      alt2_activation: MECH_ACTIVATIONS[alt2],
      rules_fired: neutral ? '["R6 chop / rotation inside value \\u2014 BALANCE, WAIT"]' : '[]',
      digest_text: [
        '## PRIMARY HYPOTHESIS',
        neutral ? 'Directional evidence is unresolved; stand aside.' : `${bias} with moderate conviction.`,
        '',
        '## ALTERNATIVE HYPOTHESES',
        `- ${alt1} (P ${p1.toFixed(2)}): ${MECH_ACTIVATIONS[alt1]}`,
        `- ${alt2} (P ${p2.toFixed(2)}): ${MECH_ACTIVATIONS[alt2]}`,
      ].join('\n'),
    };
```

### Run step G

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U09-mech-directives-wire.md G`
   - Expect five `OP` lines, in order: `OP G.1 EDIT src/booksmart/websocket/history_api.py`, `OP G.2
     EDIT src/booksmart/websocket/history_api.py`, then `OP G.3 EDIT
     frontend/packages/kit/src/services/mock/history.ts` through `OP G.5 EDIT
     frontend/packages/kit/src/services/mock/history.ts`. Then `APPLY G ok ops=5 files-written=2
     moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/websocket/test_history_specialists.py tests/websocket/test_frontend_contract.py --tb=line`
   - Expect no `FAILED` line, then `88 passed, 2 warnings in <t>s` and `CHECK pytest exit=0`.
     Measured at 5,892 ms.
3. `node tasks/tower-plan/check.mjs vitest packages/kit/src/services/mock/fixtures/contract.test.ts apps/tower/src/case/specialists/specialistCycle.test.ts`
   - Expect `Test Files  2 passed (2)` and `Tests  100 passed (100)`, then `CHECK vitest exit=0`.
     Measured at 2,508 ms. The second file is Tower's cycle join, which reads the mock's
     `mech_directives` rows and must not move.
4. `node tasks/tower-plan/check.mjs ruff src/booksmart/websocket/history_api.py`
   - Expect: `All checks passed!`, then `CHECK ruff exit=0`.
5. `node tasks/tower-plan/check.mjs eslint packages/kit/src/services/mock/history.ts`
   - Expect nothing but `CHECK eslint exit=0`.
6. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U09-mech-directives-wire.md G`
   - Expect: `STAGED M	frontend/packages/kit/src/services/mock/history.ts` and `STAGED M
     src/booksmart/websocket/history_api.py`; the commit hook's `All checks passed!`; git's own
     `[<branch> <sha>] feat(history): ...` summary with `2 files changed, ...`; then
     `COMMIT G ok sha=<sha> files=2`.

#### G COMMIT

```message
feat(history): send the mech directive hypotheses

The mech_directives domain now sends conviction, primary_p, the two
alternatives with their probabilities and activations, rules_fired
and digest_text beside the timeline's fields, and its query selects
those seventeen columns only, so inputs_json and narrative_envelope
are never loaded (TD9 item 1). The mock derives the new fields from
each row's bias without drawing from its seeded stream, so every
field it already built keeps its value.

Step G of U09 in tasks/tower-plan.md.
```

---

## Orchestrator gates

These are the orchestrator's, not the implementer's. `<path>` is U09's worktree and `<base>` the
sha it was cut from (U08's last commit on `tower/integration`). Times are the dry run's on scratch
(`tasks/tower-plan.md`, W131 and W132).

**Before dispatch:**

1. U09 has no gate of its own (unit map). It chains on U08, so `tower/integration` holds U08's
   three commits: `git log --oneline -3 tower/integration` prints `<H> test(frontend): move the
   intel browser checks to tower`, `<G> feat(shell): replace intel with a tower link in the rail`
   and `<R> test(shell): pin the rail without intel and the tower link`, in that order.
2. The protocol's steps 1 and 2 (worktree, `npm ci`, the warm-up). Python needs no warm-up: R's
   two-file pytest took 6,938 ms in a fresh worktree with no bytecode under `src/` or `tests/`.
3. The protocol's step 3, the dispatch.

**After the report** (protocol step 4 first):

4. `git -C <path> log --oneline <base>..HEAD` prints two lines: `<G> feat(history): send the mech
   directive hypotheses` and `<R> test(history): pin the mech directive hypothesis columns`.
5. **R holds the tests and the contract, G the code.** `git -C <path> show --name-only --format=
   <R>` prints exactly `frontend/contract/ws_contract.json` and
   `tests/websocket/test_history_specialists.py`; the same for `<G>` prints exactly
   `frontend/packages/kit/src/services/mock/history.ts` and
   `src/booksmart/websocket/history_api.py`.
6. **Four paths change, and none is Markdown.** These print `4`, then nothing, then one path (the
   control, which shows the pathspec reads the range):
   ```powershell
   @(git -C <path> diff --name-only <base>..HEAD).Count
   git -C <path> diff --name-only <base>..HEAD -- '*.md'
   git -C <path> diff --name-only <base>..HEAD -- '*.json'
   ```
   The third prints `frontend/contract/ws_contract.json`. So there is no Vale comparison for this
   unit (PD60).
7. **R was red for the stated reason**: the report's output for Run step R, command 2, shows the
   three `FAILED` lines and `3 failed, 85 passed` with the three messages that command names, and
   command 3 shows `Tests  1 failed | 71 passed (72)` with the `mech_directives` title. A different
   count or message goes back to the planner.
8. From `<path>`: `PYTHONPATH=src python -m pytest tests -q` ends `8424 passed, 2 skipped, 26
   deselected` (258,870 ms; U07's run was 8423, and U09 adds the guard's `mech_directives` case),
   and `python -m ruff check --no-cache src scripts tests` prints `All checks passed!` (347 ms).
   The count is scratch's. On `tower/integration` it is the plan's protocol step 5 (PD123): no
   `failed` or `error`, and `passed` the last recorded run's plus 1.
9. From `<path>/frontend`: `node node_modules/typescript/bin/tsc -b` exits 0 (12,512 ms).
10. **The title report.** `node node_modules/vitest/vitest.mjs run --project terminal --project kit
    --reporter=json --outputFile=<absolute path>\titles-u09-tk.json` exits 0 (91,426 ms). Then,
    from `<path>`, `node tasks/tower-plan/titles.mjs <absolute path>\titles-u08-tk.json <absolute
    path>\titles-u09-tk.json`, where the first file is the report U08's gate 9 wrote, exits 0 and
    prints `TITLES before=2482 after=2482 missing=0 added=0 duplicates-before=0 duplicates-after=0
    not-passed-before=0 not-passed-after=0 IDENTICAL` (132 ms). If U08's report is gone, compare
    with P0's report instead: the line is then U08's gate 9 line exactly (`before=2697 after=2482
    missing=219 added=4`), with the same four `ADDED` lines.
11. `node node_modules/vitest/vitest.mjs run --project tower` prints `Test Files  24 passed (24)`
    and `Tests  230 passed (230)` (23,521 ms).
12. `node node_modules/eslint/bin/eslint.js .` exits 1 with `8 problems (8 errors, 0 warnings)` at
    the eight places U08's gate 11 names (18,067 ms).
13. `node scripts/run-knip.mjs` exits 1 with W20's sets, its output equal line for line to U08's
    (4,177 ms warm).
14. `node scripts/headless-tower.mjs`: last line `TOWER HEADLESS passed=85 failed=0
    console-errors=0`, exit 0 (21,626 ms), with `ok    timeline rows run FUSION, DIRECTIVE, MECH` and
    `ok    timeline MECH row marks a disagreement` among the lines. These two read the mock's
    `mech_directives` rows, which G changed.

**At batch 2's deploy:**

15. After `scripts/deploy.ps1` has recreated the products, from the main tree in PowerShell:
    ```powershell
    docker compose --env-file .env.prod -p booksmart exec -T booksmart python -c "from booksmart.websocket.history_api import _WIRE_COLUMNS as w; print(len(w['mech_directives']), 'inputs_json' in w['mech_directives'])"
    ```
    prints `17 False`. Before the deploy the same import ends `KeyError: 'mech_directives'`, so
    the printed pair is the new image's. Both ends were measured without touching a running
    container: the import against the image built at 2026-09-25T16:34:55Z, in a throwaway `docker
    run --rm --entrypoint python booksmart-booksmart -c "..."`, printed the `KeyError` in 2,410 ms,
    and the same import on scratch at `321cb00` printed `17 False`.
16. Batch 2's `Dnnn` row for P4 (protocol, batch end) names U09's change: the `mech_directives`
    reply carries the ten hypothesis fields and its query no longer loads `inputs_json` or
    `narrative_envelope`.
