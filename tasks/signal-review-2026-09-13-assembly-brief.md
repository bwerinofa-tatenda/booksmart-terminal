# Phase 2 assembly brief, 2026-09-13 signal review

This is the brief for the three phase 2 legs logged in `tasks/signal-review-2026-09-13.md` §6. It
is the 09-05 rev 2 brief (`tasks/signal-review-2026-09-05.md` §6) with this week's ids, sources and
caveats. Each leg reads this file whole, then the sources in the order given, and writes only its
own report files. No leg commits; the dispatching session does.

## 1. What you're building

The written record behind criteria C2 and C3 of `tasks/signal-review-2026-09-13.md` §4:

- **C2.** Every constructed signal gets one block answering four questions.
- **C3.** Every `EP` emission gets one table row, plus the cohort score.

**You report measurements; you don't diagnose.** Every sentence states something a named source
shows. Don't assign a failure class, don't name a cause the sources don't print, and don't
recommend a change. Classes, causes and options are the Opus synthesis leg's work (C4 and C5), and
it reads your blocks as its evidence, so a guess written here becomes a false premise there. Where
a question has no measured answer, write "nothing measured" and say what is missing.

## 2. Legs and ids

| leg | writes | ids |
| --- | --- | --- |
| NQ | `docs/signal-review/2026-09-13/per-signal-nq.md` | 20 constructed: 490, 491, 492, 493, 500, 501, 507, 509, 513, 514, 515, 516, 517, 518, 519, 526, 527, 528, 529, 532 |
| ES and GC | `docs/signal-review/2026-09-13/per-signal-es.md`, `docs/signal-review/2026-09-13/per-signal-gc.md` | ES 11 constructed: 494, 495, 496, 502, 503, 504, 505, 520, 521, 523, 525. GC 3 constructed: 506, 508, 522 |
| EP | `docs/signal-review/2026-09-13/per-emission.md` | 15 emissions: 497, 498, 499, 510, 511, 512, 524, 530, 531, 533, 534, 535, 536, 537, 538 |

Blocks and rows go in `generated_at` order, the order `scores.md` uses.

## 3. Sources, in reading order

All under `docs/signal-review/2026-09-13/`. The three pages were committed at `780af280` (scores,
capture) and `9d464c0d` (index); they're unchanged since.

1. `dossier-index.md`: read it whole. One row per signal with the components (E1 to TA), net,
   gates that failed or were skipped, the recipe, target and stop status, trigger, regime, bias,
   conviction, `primary_p`, `rules_n`, `dims_aligned`, `dominant_side`, `flow_vote`, and the
   findings as `key:bias/state`.
2. `scores.md`: read it whole. §1 has each constructed signal's T1, T2, T3 verdicts, `stop_at`,
   `t1_at`, MFE and MAE in R at 60, 240, and 1440 minutes, and the live cross-check. §3 has the `EP`
   rows and the emission cohort. §4 lists the tape and live disagreements and the signals resolved
   inside their own generation minute. §5 has the conventions.
3. `capture.md` (constructed legs only): read it whole. §1 has the last target reached, `MFE_R to
   stop`, `beyond R`, `MFE_R day`, candidate counts, and candidates past T3. §6 lists the reachable
   targets past T3, §7 the targets the clamp moved.
4. `dossiers/<id>.json`, **never read whole**. A constructed dossier is 25 to 32 KB; an `EP`
   dossier can carry an `episodes` array over 1,000 lines long (512's runs about 1,200). The 09-05 GC leg died of autocompact
   thrash reading whole dossiers, so take what you need through a script:
   - Write one extraction script to the session scratchpad under a name only your leg uses
     (`extract_nq.py`, `extract_es_gc.py`, `extract_ep.py`), because every leg of this session
     shares one scratchpad directory. Run it once from the repo root in PowerShell with
     `$env:PYTHONIOENCODING='utf-8'`, and read its printed digest instead of the JSON.
   - Use `.get()` for every key and print `absent` for a missing one; don't assume every dossier
     has every block.
   - If a field still needs checking by eye, `Read` the dossier with `limit: 190`, which covers
     the `signal` block of a constructed dossier, or `limit: 26` for an `EP` dossier.

   What a constructed digest needs, per id: from `signal.payload`, `entry_price`, `stop_loss`,
   `stop_source`, `risk_ticks`, `stop_floor_ticks`, `stop_cap_ticks`, `stop_cap_exceeded`,
   `atr_points`, each target's `label`, `price`, `source` and `hit`, and the lines of the
   `## KEY LEVELS & TRIGGERS` section of `macro_brief` only (stop at the next `## ` heading); from
   `signal.payload.emission_decision`, `net`, `emit`, `mode`, `final_tier`, `primary_reason`,
   `counterfactual_net`, `counterfactual_tier`, `construction_primary_reason`, and from its
   `construction`, `menu_status`, `t1_status` and `low_stop_too_wide`; from `findings`, the
   `specialist_key` and `failure_class` of every entry with `degraded` true; from `events`, each
   `update_type`, `target_index` and `ts`.

   What an `EP` digest needs, per id: from `signal`, `signal_code` and `generated_at`; from
   `signal.payload`, `signal_type`, `level_price`, `conviction`, `conviction_threshold`,
   `episode_type`, `confirming_at`.

Don't open anything else. You don't need the source code: the code facts this review uses are in
`docs/signal-review/2026-09-05/pipeline-reference.md` and this week's
`pipeline-reference-delta.md`, and the synthesis leg reads both.

## 4. Caveats every leg must carry

These are known properties of this week's pages. Carry them into the block or row they touch,
worded as below in substance, and don't re-diagnose them.

1. **`complete = no` is a scorer artifact, not missing tape.** Every constructed row reads
   `complete = no`, and `EP` 512's 60-minute race reads UNSCORABLE, because the completeness check
   counts wall-clock minutes and so reads the scheduled daily break and the equity halt as holes
   (`tasks/signal-review-2026-09-13.md` §7.1). Tape coverage is 99.9% to 100.1%. A touch stands
   regardless, so no constructed verdict is affected. A fix is in progress and `scores.md` is
   regenerated after it lands. Don't write "incomplete tape" or "missing bars" anywhere.
2. **The page titles say 2026-09-05.** Both generated pages carry a hardcoded date in their H1
   (§7.2); their second line names the true `--since`. They are this week's pages.
3. **Five signals were resolved live inside their own generation minute**: 490, 493, 506, 528,
   529 (`scores.md` §4). The tape window starts at the next minute, so the tape can neither
   confirm nor refute that resolution. Say so in those blocks' Outcome.
4. **Seven tape and live disagreements**: 503 T1, T2, T3; 506 T1, T2, T3; 507 T3 (`scores.md` §4,
   with the printed reason for each). Quote the reason in the block; for 507 it is printed as
   unexplained, so write that.
5. **Stops of a few ticks inflate every R figure**: R is 0.30 points on 506, 1.25 on 503 and 1.50
   on 493. When you quote an R figure on those rows, give the points distance beside it.
6. **Entry never reached forward on 492, 495, 500 and 516** (`scores.md` §5): the assumed fill is
   doubtful there. Say so in the Outcome.
7. **`MFE_R to stop` reads `n/a` on 490, 492, 493, 495, 496, 500 and 528** because no bar came
   before the stop (`capture.md` header). That's not a missing measurement; say "no bar before
   the stop".
8. **Two MFE figures mean different things.** `scores.md` MFE_R is the unconditional excursion at
   each horizon; `capture.md` `MFE_R to stop` stops at the first bar touching the stop. Name which
   one you quote.

## 5. The constructed block

Match the 09-05 format in `docs/signal-review/2026-09-05/per-signal-gc.md`, with one change: the
heading carries no `classes` field, because classes are the synthesis leg's.

File header: an H1 (`# NQ per-signal assembly, 2026-09-13 review`, and the same with ES or GC), a
line naming the product, the count, the ids, and the commits the sources came from (`780af280`,
`9d464c0d`), then these two lines before the first block:

```
<!-- vale Google.Headings = NO -->
<!-- The headings below are structured identifiers (id, code, side, tier, time), not prose. -->
```

Block heading: `### <id> · <signal_code> · <PROD> <SIDE> · <tier> · <MM-DD HH:MM>Z`, for example
`### 501 · 080926NY2 · NQ SHORT · LOW · 09-08 17:40Z`.

Then six bullets, in this order. Each answers from the sources named for it.

- **Outcome.** T1, T2, T3 verdicts; `stop_at` and `t1_at`; MFE and MAE in R at 60, 240, and 1440
  minutes (`scores.md` §1); the live status and events and whether the tape agrees, with the §4
  reason where it doesn't. Caveats 1, 3, 4, 5, and 6 where they apply.
- **Went wrong or right.** The order of events on the tape: which of stop and T1 came first and in
  which minute, the last target reached and `beyond R` (`capture.md` §1), and the whole-day
  `MFE_R day`. A sequence, not a cause.
- **Overestimated.** Where a quantity the pipeline priced exceeded what the tape did. Two
  comparisons, both numbers: the components and net against the verdict (for example net 2.25 and
  tier LOW against STOP_FIRST on T1), and the stop distance against the adverse excursion (R in
  points against MAE_R at 60 minutes; an MAE_R of 1.00 or more inside the first hour means the
  stop was reached). Where the tape did better than priced, write "nothing measured". Nothing
  else.
- **Underestimated.** Where the tape exceeded what the pipeline priced: the furthest target against
  the favourable excursion (T3's R against `MFE_R day`), and the candidates past T3 the tape
  reached before the stop (`capture.md` §1 `past T3 hit`, §6 by name and price, §7 if a clamp
  moved a rung). Name each KEY LEVELS line from the dossier that sat beyond T3: its price and its
  label.
- **Considered.** The trigger; regime, bias, conviction, `primary_p`, `rules_n`,
  `dims_aligned`, `dominant_side`, `flow_vote`; the six findings as the index prints them, naming
  the degraded ones and their `failure_class` from the digest; gates failed and skipped; recipe,
  target and stop status (`dossier-index.md` and the digest).
- **Confident because.** The non-zero components and the net they sum to, the final tier,
  and from the digest `mode`, `emit`, `primary_reason`, `counterfactual_net` and
  `counterfactual_tier`, `construction_primary_reason`, `stop_cap_exceeded` and
  `low_stop_too_wide`, printed as they are. Don't interpret `mode` or `emit`; the synthesis
  leg reads what they mean against the code.

Check the arithmetic you state: components you list must sum to the net you print, or say they
don't and by how much.

## 6. The emission page

`per-emission.md`. An H1 `# Per-emission review, all products, 2026-09-13`, a line listing the 15
ids and the source commits, then one table in `generated_at` order with these columns:

| column | source |
| --- | --- |
| id | index |
| code | `signal_code` |
| product side | for example `ES SHORT` |
| sent (UTC) | `generated_at`, as `MM-DD HH:MM` |
| level | `level_price` |
| conviction / threshold | `conviction` / `conviction_threshold`, as printed |
| episode type | `episode_type` |
| lag (min) | `generated_at` minus `confirming_at`, rounded to the nearest minute, computed by your script |
| 60-min race | `scores.md` §3 `race 60`; for 512 write `UNSCORABLE (caveat 1)` |
| 240-min race | `scores.md` §3 `race 240` |
| side first at 240 | `yes` when the 240 race moved the named side's way (LONG and UP, SHORT and DOWN), `no` when it moved the other way, `NEITHER` otherwise |
| MFE / MAE at 240 (T3 units) | `scores.md` §3 `MFE T3 240` / `MAE T3 240` |
| burst | the other ids on the same product whose `generated_at` is within 15 minutes of this row's, either side; `none` if there are none. Computed by your script. This is this review's rule; don't claim it matches 09-05's |

After the table:

- The emission cohort table from `scores.md` §3, copied, with its source named.
- Counts computed by your script, each with its denominator: rows by product and side; `side
  first at 240` yes, no and NEITHER, by product; and lag in minutes as minimum, median, and maximum.
- Caveat 1 as one sentence under the table.

## 7. Rules

- **Tools.** Read files with `Read`, search with `Grep`. Run commands in PowerShell: the Bash
  tool has silently run nothing on this host before. PowerShell 5.1 strips double quotes inside
  `python -c`, so write every script to a file and run the file.
- **Nothing but reading and your scratchpad script.** No `docker`, no database, no test suite, no
  edit to any file except your own report files and your scratchpad script. Never open
  `.env.prod` or `.env.staging`.
- **Prose.** Plain technical English for a reader whose English may be a third language. No en
  dash, and no double hyphen standing in for a dash. Then run
  `python scripts\vale_changed.py <your report files>` and fix what it flags in your prose;
  leave the heading identifiers alone.
- **Write the report before you return.** Write each file as soon as its blocks are done, not at
  the end, so a session limit leaves something on disk.
- **Return** in under 150 words: the files written, the block or row count in each, and every id
  where a source was missing, two sources disagreed, or a sum didn't add up.
