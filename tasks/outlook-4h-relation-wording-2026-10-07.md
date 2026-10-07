# The 4H frame's relation sentences name the wrong candles (D641, 2026-10-07)

STATUS: in progress.
LAST UPDATED: 2026-10-07T13:26:38Z
DONE:
- The ruling, in `tasks/operator-rulings.md` (2026-10-07), in the commit that carries this file.
NEXT: write the red test and the corrected fixture line, commit them alone, then the code.
DECIDED:
- The nine sentences in `outlook/candles.py` `RELATION` carry `{big}` and `{small}` where they
  name a frame, and `facts._relation` fills them. The two text replaces go.
- `tests/fixtures/outlook/gc_4h.json.gz` keeps every recorded row and has one line of its recorded
  sheet corrected (fact C7). From then on that fixture's sheet is the application's render with one
  sentence corrected, since the application the capture came from has the same defect.
- No review: the change is one function and one table, the sheets are compared whole by the
  fixture tests, and it ships with the frames, whose pre-deploy review reads `outlook/`.
- No mutation routine: the outlook isn't on the signal, risk or data-integrity path. The committed
  red then green pair is the bar.
OPEN: nothing.

## CONTRACT

Deliverables:

1. On the 4H frame, the "Day and 4h" and "4h and 1h" relation facts name the day, 4h and 1h
   candles in all nine sentences.
2. The 30m frame's fact sheet and prompt are byte for byte what they were.
3. D641 says fixed, with the shas.

Checks that decide done:

- `PYTHONPATH=src python -m pytest tests/outlook -q` passes, and the new tests fail at the red
  commit for the wrong candle names.
- The 30m system prompt's SHA-256 is still `8b54d9e1...22fe20`.
- `PYTHONPATH=src python -m pytest tests -q` and `python -m ruff check --no-cache src scripts tests`.

Anti-goals: no change to any other sentence, to the states, to the session or day frames, or to a
prompt. No deploy.

## Premises

| Claim | Label | Evidence | Date |
|---|---|---|---|
| Four of the nine sentences hold no "the 4h" or "the 30m", so the replaces in `_relation` leave them naming the 30m and 4h candles. | measured | `src/booksmart/outlook/candles.py` `RELATION`; a 4H sheet built on `fakes.outlook_inputs` at 07:02 UTC prints "Day and 4h relation: CORRECTION_AGAINST_SELLERS, an up 30m candle inside a down 4h candle." | 2026-10-07 |
| The recorded `gc_4h` sheet carries the defect in fact C7: "the 4h candle paused inside an up 4h candle". | measured | a Python read of the fixture's `sheet`, printing lines with `relation:` | 2026-10-07 |
| The 30m frame's caller passes `4h` and `30m`, so its sentences are already right and don't move. | measured | `facts.py` `_candles_30m`; the `gc_30m` and `es_30m` fixture tests compare the whole sheet | 2026-10-07 |
| The words of `RELATION` are read only by `facts._relation`. | measured | `grep -rn "RELATION\b" src tests tasks scripts`: the other readers take index 0, the state | 2026-10-07 |
