# The bias frames' print facts say which side is in profit (2026-10-07)

STATUS: implemented and pushed; waiting for the operator. Every gate in the CONTRACT passes.
Nothing is deployed and the go names no deploy.
LAST UPDATED: 2026-10-07T14:52Z
DONE:
- `e10b0b25` the ruling, in `tasks/operator-rulings.md`, and this plan.
- `cb1a5bd6` the red tests in `tests/outlook/test_outlook_horizon_facts.py`; they fail for the
  missing sentence and the old share.
- `3363eb68` the green code in `src/booksmart/outlook/facts.py` and the three fixtures' two net
  lines each; no prompt file is in the diff.
- The full suite, quiet host at `0644ee16` whose Python is `3363eb68`: 9,675 passed, 1 skipped,
  26 deselected, exit 0; ruff clean. An earlier run at `3363eb68`, with two sessions active, took
  851 s against 363 s and showed 4 failures that did not reproduce; the two its tail names pass in
  isolation.
- `D644` in `docs/work-inventory.md`.
- The writing session was cut off by an access revocation after the run reported; the row, this
  status and the push were finished by the next session.
NEXT: none. Waiting for the operator on the OPEN wording and on any deploy.
DECIDED:
- The operator went with a recommendation I made (option A of item 7,
  `tasks/intel-session-day-bias-2026-10-07.md`, plus the lean share); it stays mine (D298).
- The position goes into the existing net fact of each window, after the net, as one sentence per
  side that has prints. No new fact, so no fact id moves. The fact's lean stays the net's lean:
  the position gives no lean of its own.
- A side is in profit as the study has it (`indicators/large_trades/study.py`, `read_study`):
  buyers when the last price is at or above their volume-weighted average price, sellers when it
  is at or below theirs. The rule is written again in `facts.py` in two lines; the study's
  function takes `LargeTradeAlert` objects and a tracker's window, and the sheet has loader rows.
- `PRINTS_MIN_NET_SHARE` goes from 0.20 to 0.33, the study's `study_lean_share`.
- No prompt changes. The sentence "Several large prints on one side near price back that side"
  stays; softening it is the operator's wording call and is asked in the reply.
- The three captured fixtures keep every recorded row. Their recorded sheets get the new sentence
  on the two net lines each, and no other line moves; the script that rewrites them refuses any
  other difference. No recorded lean changes (the six recorded shares are 0.45, 1.0, 0.04, 0.45,
  0.47 and 0.62).
- Review need check: no separate review. It is one function, and the frames' pre-deploy review
  reads `outlook/` up to this change.
- No mutation routine: the outlook isn't on the signal, risk or data-integrity path.
OPEN:
- The sentence's wording is my draft: "Large buys average 4010.0, out of profit at the last
  price." The operator may change it.

## CONTRACT

Deliverables:

1. On all four frames, each net fact of the large prints says, for each side that has prints, that
   side's volume-weighted average price and whether it is in profit at the last price.
2. A net fact leans only at a net share of 0.33 or more (and three prints, as before).
3. No system prompt changes. No fact id changes.
4. The records: the ruling, this plan, one `Dnnn` row.

Checks that decide done:

- The new tests fail at the red commit for the missing sentence and the old share, and pass after.
- `PYTHONPATH=src python -m pytest tests -q` and `python -m ruff check --no-cache src scripts tests`.
- The four system prompts' SHA-256 values are the ones before (30m `8b54d9e1...22fe20`, 4h
  `de7d2787...1eac7`, session `843a4427...f37dd6`, day `703c2086...31a8d3`).

Anti-goals: no change to the cluster facts, no new fact family, no prompt wording, no call from
the outlook into the tracker, no deploy.

## Premises

| Claim | Label | Evidence | Date |
|---|---|---|---|
| All four frames build their net fact through `_prints_net`. | measured | `grep -n "_prints_net" src/booksmart/outlook/facts.py` | 2026-10-07 |
| No recorded lean moves at 0.33. | measured | the six `Large prints` lines of the three fixtures, printed and their shares computed | 2026-10-07 |
| The study's lean share is 0.33 and its profit rule is at-or-better than the side's average. | measured | `study.py` `read_study`; D642 | 2026-10-07 |
| On the synthetic London sheet the last price is 4000.1, the Asia buys average 4010.0 and the London sell is at 4000.5. | measured | the sheet printed from `tests/outlook/test_outlook_horizon_facts.py`'s inputs | 2026-10-07 |
| The day's prints on that sheet net +35 of 115, a 0.30 share, so they lean UP at 0.20 and not at 0.33. | measured | the same print | 2026-10-07 |
