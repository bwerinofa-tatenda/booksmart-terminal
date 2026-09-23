# Narrative guidance: walls, sides and the other measured errors, 2026-09-23

## CONTRACT

**FROZEN:** 2026-09-23

Go in words, 2026-09-23: "yeah put the guidance in, and other guidance that may reduce errors from
the ai", answering the report that item 3 of `docs/narrative-flash-replay-2026-09-23.md` waits on
the wall guidance.

Deliverables:

1. The narrative system prompt (`narrative.SYSTEM_PROMPT`) carries the wall guidance and guidance
   for the other narrative errors measured on this layer: a level on the wrong side of price, a
   placeholder written beside its own value's word, two placeholders with one value named as a
   pair, the rules leaking into the prose, and a timing no placeholder carries.
2. `narrative.build_prompt` gives each bound level (VAH, VAL, POC, call wall, put wall) its side of
   price in the placeholder table, so the model reads the side instead of working it out. Red test
   first.
3. The narrative call's `max_tokens` has headroom over the largest completion the new prompt
   produced in the replay (item 3 of the replay doc). Red test first.
4. The three product containers run 1 to 3. `AI_NARRATIVE_ENABLED` stays `false`.

Checks that decide done:

- `PYTHONPATH=src python -m pytest tests -q` and `python -m ruff check --no-cache src scripts tests`
  pass, output shown.
- Removing the side annotation fails the new side test; putting the cap back to 1024 fails the cap
  test.
- A replay on `deepseek-flash` at `high` over the five flagged rows plus up to five garble rows,
  5 samples each, current prompt against new prompt, both at a 4096 cap: the new prompt's invented
  roles and wrong sides are fewer than the current prompt's, and no new-prompt completion exceeds
  the new cap.
- Inside `booksmart`, `booksmart-es` and `booksmart-nq`: `build_prompt` output carries the side
  annotation and the new rules, and `narrative_enabled` is `False`.

Anti-goals: no change to `AI_NARRATIVE_ENABLED`, the validator, the fallback list, the brief model
or its effort, or the market, daily and weekly brief prompts. No length rule, since length is not
an error. No role check in the validator: that is recommendation 3 of
`docs/narrative-brief-evaluation-2026-09-20.md` and a separate decision.

## STATUS

- **STATUS:** done. All four deliverables are committed, deployed and verified in the containers;
  the flag stays off and the prompt wording waits on the operator (OPEN).
- **LAST UPDATED:** 2026-09-23T09:52Z
- **DONE:**
  - Plan, `7cbf7ee6`.
  - Scan of all 375 stored narratives (V4-Pro, 2026-09-14 to 09-22), in
    `tasks/narrative-guidance-2026-09-23/` (`prose.sql`, `flags.py`, `scan.py`, `scan.out.txt`).
    Rows flagged: value word beside its placeholder 54, a pair sharing one value 24, a NONE value
    written in 18, "next read" timing 16, wrong side 0, rule leak 0. Under the D586 validator 373
    of 375 pass the value checks; all 289 `numeral` rejections were D586's bug.
  - Replay garble rows: 2937 ES, 2970 ES, 2996 GC, 3025 NQ, 3045 GC.
  - Side red test `617caea5`; side annotation and prompt rev 1 `a9bb5251`. Mutation 6 of 6
    killed: no annotation, sides swapped, every value annotated, level finiteness dropped, price
    finiteness dropped, `>=` folding "at" into "above".
  - Replay of rev 1 (`rows.sql`, `replay.py`, `grade.py`, `results.json`, `grade.out.txt`), 10 rows
    by 5 samples, 4096 cap, hand-graded. Current against rev 1: accepted 50/50 against 43/50 (7
    empty at `length` 4096); completion tokens median 498 against 1920; wrong sides 17 against 0;
    invented roles 2 against 0; pairs 15 against 0; NONE written 11 against 0; leaks 0 against 1.
  - Reasoning capture (`diag.py`, `reasoning.json`): 4 of 6 hit 4096. The traces spend the tokens
    auditing every placeholder against the shared-value, NONE and word-beside rules, and the
    shared-value rule contradicts itself where the call and put walls share one value (2970, 3045).
    The base rule "write no digit in any script" also sets off a loop over placeholder NAMES that
    carry a digit (`[[alt1_p]]`, `[[trend_1h]]`): 105 mentions of "digit" in 3045 s1.
  - Rev 2: red `55388f7f`, green `1e71e89f` (`NONE` leaves the table, a "same value as [[x]]"
    note, one readback rule, "outside a placeholder"). Replay kept as `results-rev2.json`,
    `grade-rev2.out.txt`, `replay-rev2.out.txt`: 45/50 accepted, 3 out of tokens at 4096, and
    22 flagged pairs, because the note handed the model a second placeholder to pair with the
    first. The `[[next_event_minutes]]` example in the placeholder-use rule primed that misuse
    (3025 s0).
  - Rev 3: red `ee9e07de`, green `c566cf01` (levels sharing a value fold into the first level's
    line, which names the others; the example is dropped). The rev 1 replay files are renamed
    `-rev1`. Replay, current against rev 3 concurrently (`results.json`, `grade.out.txt`,
    `replay.out.txt`): accepted 49/50 and 49/50 (1 unparseable; 1 numeral, the rule id "R5");
    out of tokens 0 and 0; completion tokens median 552 and 1,014, p90 of rev 3 1,670, max 907
    and 3,944; seconds median 3.1 and 4.9, max 5.1 and 16.8. Hand-graded: wrong sides about 16
    and 0, invented roles 1 to 2 and 0, `NONE` written in 11 and 0; pairs 13 and 1 (3064 s4,
    which wrote the folded `[[put_wall]]`); leaks 0 and 1 clear (2970 s4), 1 borderline (3045 s4).
  - Cap: red `bd086c58` (`assert 1024 > 3944`), D598 row `307363f0`, green `6d933cb8`
    (`_NARRATIVE_MAX_TOKENS = 8192`).
  - Mutation over the cap and the rev 3 table, 10 of 10 killed: cap 1024, cap 3944, call site
    back to 1024, `NONE` kept, no fold, first and others swapped, shared names dropped, side
    dropped, `>=` folding "at" into "above", every value treated as a level.
  - Full suite 8341 passed, 1 skipped, 26 deselected, exit 0; `ruff check --no-cache` exit 0.
  - Deploy: `$env:CADDY_DOMAIN='localhost'; .\scripts\deploy.ps1 -Force` from `7d3fe6ae`,
    09:47:03Z to 09:50:51Z, exit 0, image `2026-09-23T09:48:11Z`, health gate passed on all five
    containers, `timescaledb` and `nats` not recreated. Gates at 09:46Z: 4 image-path commits
    since the 08:24:13Z image, all this task's; no dirty image or mount path; commit charge 25.2 of
    39.3 GB; every `env_file` container created after the `.env.prod` write of 08:11:50Z; compose
    files unchanged since the 08:24Z deploy.
  - In `booksmart`, `booksmart-es` and `booksmart-nq`: `build_prompt` gives the side and fold
    lines, the rule lines are present, `_NARRATIVE_MAX_TOKENS` is 8192, and `narrative_enabled` is
    False on `deepseek-flash`. D598 records the deploy.
  - Tape after the recreate: `public.minute_bars` holds the 09:50Z bar for ESZ6, GCZ6 and NQZ6,
    each written at 09:52:00Z.
- **NEXT:** none in this task. The operator ratifies or changes the prompt wording, and decides the
  flag.
- **DECIDED:**
  - I write the prompt text, the side annotation and the cap directly rather than through an
    opencode leg: the brief would carry the exact text, so it would be as long as the change, as
    with D586 and D596.
  - The side goes in as data, not only as a rule. The model receives the value and works the side
    out, and got it wrong 7 of 25 times; a sentence asking it to be careful cut that to 2 of 22, not
    to 0.
  - The prompt wording is not pinned by a test. Its behaviour is what the replay measures, and a
    test on the words would be a change detector.
  - The replay adds a concurrent current-prompt arm, because the morning's run was a different
    sampling day and a before/after needs a concurrent control.
  - Deploy after the checks, so the running image and the tree agree on the narrative before the
    operator decides the flag. A flag flip by a bare recreate would otherwise run the old prompt.
  - The timing rule targets placeholder misuse only. The digest's ACTION WINDOW says "Next
    scheduled read in ~60 min.", so "the next read comes in about an hour" is faithful; the errors
    were `[[session]]` or `[[next_event_minutes]]` used as that time.
  - Deliverable 1 also gets a NONE clause, under the request's "other guidance": 18 stored rows
    render as "NONE is none" or "NONE controlling flow". It adds no check and changes no deliverable.
  - Sides and roles are graded by hand. On the morning replay the side flag caught 4 of the 7
    hand-graded wrong sides and raised 1 false positive, so it only points at candidates.
  - Rev 2, for the token run-out: rules the model has to audit placeholder by placeholder become
    data, as the side did. A `NONE` value leaves the prompt table (it stays in `bound`, so the
    validator is unchanged), and a level sharing an earlier level's value says so in its table
    line. The system prompt keeps one readback rule in place of the word-beside, NONE and
    shared-value rules, and "no digit" gains "outside a placeholder". That last edit touches the
    operator-ratified base wording, so the report names it.
  - The token cost stays a pass condition beside the contract's: no truncation at the new cap is
    the contract, and the operator's item 4 of 2026-09-23 ("we do need to lower that rejection rate") makes an
    empty reply a rejection in all but name.
  - Rev 3 folds shared levels rather than noting them, so the model has no second placeholder to
    pair; the example leaves the placeholder-use rule.
  - Cap 8192: 2.1 times the rev 3 maximum and the brief chain's own default (D598).
  - Review need check: not needed now. The deployed path runs only with the flag on, which it is
    not; the prompt's behaviour is what the replay measured, and the table and cap are pinned by
    10 killed mutants; a revert undoes it. A review of the narrative path belongs at the flag
    flip, where it first reaches a trader.
- **OPEN:** the prompt wording is the operator's to ratify (D598 gate).

## Premises

| Claim | Label | Evidence | Date |
|---|---|---|---|
| Flash at the current prompt invents a level role in 6 of 25 and puts a level on the wrong side in 7 of 25 | observed | hand grading of `tasks/narrative-flash-replay-2026-09-23/results.json`, printed by `summarize.py` | 2026-09-23 |
| The draft wall sentence cut invented roles to 0 of 22 and wrong sides to 2 of 22 | observed | same file, `flash+guidance` arm | 2026-09-23 |
| 9 of 22 guided replies told the trader about the rule | measured | scratch count over the accepted `flash+guidance` prose | 2026-09-23 |
| 3 of 25 guided calls hit the 1024 cap | measured | `summarize.py`, `finish_reason` `length` | 2026-09-23 |
| The model gets each level's value but not its side | mechanism | `narrative.py:131`, the table is `[[name]] = value` | 2026-09-23 |
| The narrative call's cap is 1024 | mechanism | `orchestrator.py:2405` | 2026-09-23 |
| The narrative timeout is 150 s, so a larger cap cannot trip it at Flash's measured speed | mechanism | `orchestrator.py:86` and `:90` | 2026-09-23 |
| `SYSTEM_PROMPT` is read only by `build_prompt`, which only `_narrate` calls | mechanism | Grep `SYSTEM_PROMPT` and `narrative.build_prompt` over `src` | 2026-09-23 |
| No test pins the `SYSTEM_PROMPT` text or the table format | measured | Grep `SYSTEM_PROMPT` and `build_prompt` over `tests`: no match | 2026-09-23 |
| The flag is off and the brief model is `deepseek-flash` at `high` in all three products | measured | `load_ai_config()` in `booksmart`, `booksmart-es`, `booksmart-nq`: `False deepseek-flash high` | 2026-09-23T09:07Z |
