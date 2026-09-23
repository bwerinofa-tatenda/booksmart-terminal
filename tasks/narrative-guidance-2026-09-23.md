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

- **STATUS:** in progress. Scan done, red test next.
- **LAST UPDATED:** 2026-09-23T09:13Z
- **DONE:**
  - Plan, `7cbf7ee6`.
  - Scan of all 375 stored narratives (V4-Pro, 2026-09-14 to 09-22), in
    `tasks/narrative-guidance-2026-09-23/` (`prose.sql`, `flags.py`, `scan.py`, `scan.out.txt`).
    Rows flagged: value word beside its placeholder 54, a pair sharing one value 24, a NONE value
    written in 18, "next read" timing 16, wrong side 0, rule leak 0. Under the D586 validator 373
    of 375 pass the value checks; all 289 `numeral` rejections were D586's bug.
  - Replay garble rows: 2937 ES, 2970 ES, 2996 GC, 3025 NQ, 3045 GC.
- **NEXT:** red test in `tests/ai/test_narrative_prompt.py`: `build_prompt`'s table line reads
  `[[vah]] = 7624 (below price)`, `(above price)`, `(at price)`, and no annotation without a price.
  Commit it alone, show it failing.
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
- **OPEN:** none.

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
