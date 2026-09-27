# Strategy write-ups: one file per strategy in the library

```
STATUS: complete (operator request 2026-09-27; register entry "every strategy in the library gets a write-up"). 95 files under `docs/strategy-library/`, all committed; the push waits on the other sessions' unpushed commits (ruling 2026-09-23).
LAST UPDATED: 2026-09-27, W6b committed; task closed
DONE: `359d65bb` this spec and the register entry. `07953fcd` W1 (A1 to A8, A1r; 90 to 123 lines each) and the `.gitignore` line; dispatched about 05:58Z, reviewed by me (A4, A5 and A8 read in full, A4's and A5's result tables checked against `tasks/first-screen-results.md:46-104`), Vale 0 alerts across the nine. `5b527975` W3 (11 files; B1's census numbers checked against `tasks/book1-screen-2026-09-24.md:437-441`), plus the index's stale BOOK-1 row (the census had finished). `5a0add03` W7 (9 files), plus FOMC in the Vale vocabulary. `aca7eb28` W4 and W5 (19 files), plus the index's BREAK_ACCEPT figure: it paired -0.41 with z -5.8, which ledger 8.67 gives as -0.41 at z -5.1 (453) and -0.42 at z -5.8 (506); the index, B1 and C1 now carry the matched pair, and VWAP joins the vocabulary. `30f9e836` W9 (9 files; candidate rows 2 and 5 checked against `tasks/state-expectancy-results.md:173-175`). `08bb3d61` W2, `1a042509` W8 and `863dc73e` W10 (27 files): W2 and W10 sent no report, so I read `live-directive.md`, `live-break-accept.md`, `VIX-1.md` and `CROSS-2.md` in full, checked the emission thresholds against the templates, the lead counts against the index and D602's row, and every file for the eight template sections; `live-break-accept.md` now attributes the mixed -0.41 (z -5.8) pairing to the catalog only. Deliverable 3, committed with this line: every Id in the index's sections 3 to 8 links to its write-up (G3, G4, G5, G3f and G3g ahead of W6b's files); the two paragraphs are rewritten; two stale lines fixed, "Nothing here is built or run" (the first screen ran on 2026-09-27) and section 7's "not built (ruling 2026-09-24)" (the hold was lifted on 2026-09-25, `tasks/edge-confirmation-2026-09-23.md:151-167`); Vale 0. W6b (F1 to F4, G1 to G5, G3f, G3g), committed with this line: F4's results table, time cells, permutation p values, runs and costs checked row by row against `tasks/first-screen-results.md:12-170`; G5's Friday 1.20 checked against `docs/mech-calendar/2026-09-07/tape-calendar-effects.md:593`, `:1233`, and corrected from "against the all-week level" to Fridays against the other weekdays (17 against 72); G3g's *Dropped* definition and R-C E7 and R4 checked against the catalog `:252`, `:761`, `:794` and research-timing `:357`; W6b's G2 fix separates R-A 5's caution from catalog M3. F1 (154) and F4 (145) run over the 130-line band, kept for their results tables. Vale 0 across the eleven; count 95.
NEXT: none. Closed.
HISTORY: W6b ran (dispatched 2026-09-27 after the usage limit reset, returned the same day): one fresh general-purpose agent on Opus, scope the W6 row, reading sources at `635d46fd`. Six W6 files (F1 to F4, G1, G2) were on disk, unreviewed and with 15 Vale alerts; W6b checks and finishes them and writes G3, G4, G5, G3f and G3g. No commit. What it left shows with `git status --porcelain -- docs/strategy-library`. On its return: review F1 to F4 against `tasks/first-screen-results.md` and ledger 8.72, then the G files; Vale; commit path-scoped; check the count is 95; close. History: W2, W6, W8 and W10 were stopped by the account's usage limit (HTTP 429). W8 had already sent its report; W2 and W10 had written every file and were mid-way through Vale fixes, with no report; W6 had written six of eleven. The batches were (dispatched 2026-09-27), nine general-purpose agents on Opus in parallel, one per batch row under this file's brief, reading sources at `bba31395`, each writing only its row's files and making no commit. Their reports come back to this session, not to files; what they left shows with `(Get-ChildItem docs/strategy-library).Count` (9 now, 95 when all are back). On each return: review, commit path-scoped. After all nine: link the Ids in `docs/strategy-library.md` sections 3 to 8 and update its two paragraphs (deliverable 3).
DECIDED: scope, location and depth are the operator's answers (register, 2026-09-27; my recommendations, D298). The four live directive families (led by LARGE_TRADE, SVI_REGIME, SQUEEZE_SETUP and STACKING_AT_LEVEL) share one mechanism, so they get ONE write-up, `live-directive.md`, with a section per lead, rather than four files that repeat each other; the "no trigger recorded" row is not a strategy and gets none. The index links each Id to its write-up rather than gaining a new column, because the tables are already wide. Writers are Opus agents, not the DeepSeek implementer route: a write-up is judgment over many sources with evidence labels, and the routing's implementer route is for code (global CLAUDE.md section 5). The writers create files only; I review and commit each batch path-scoped. A pilot batch runs first, and the other nine are dispatched only after its files are reviewed (grow in layers).
From the pilot: the length band rises from 40 to 90 lines to about 60 to 130, because eight of nine pilot files exceeded 90 on substance (every source conflict shown both ways), not on padding; A4 and A8 become the worked examples in the brief.
OPEN: none. The pilot answered the old (1): `vale_changed.py` lints an untracked file whole but skipped the pilot's files while `docs/*` ignored them; the `.gitignore` line in `07953fcd` fixed that, and a re-run read `0 on changed lines ... across 9 file(s)`.
```

## Request

Operator, 2026-09-27: *"for every strategy - detail it, do a write up on it and save that to the
library"*. Answers to my three questions, each my recommendation taken (D298):

1. Every tradeable entry: the live families, catalog ideas A to J, the variants, the management
   rules, one grouped write-up for the 15 confirmation candidates, and a write-up for each corpus
   flag that maps to no entry. A flag that maps to an entry folds into that entry's write-up. The
   ruled-out cells stay as rows.
2. One file per strategy, `docs/strategy-library/<id>.md`, linked from the index. The write-up
   becomes the definition's home; the catalog, plans and registers become history.
3. Trader-level definitions with no invented numbers. Full precision only where a plan or the code
   already fixed it; elsewhere the parameters a screen must still fix are listed, not chosen.

## Deliverables and checks

1. 95 files under `docs/strategy-library/`, one per row of the batch table below, each following
   the template.
2. `.gitignore` un-ignores `docs/strategy-library/`.
3. `docs/strategy-library.md`: each Id in sections 3 to 8 links to its write-up; the "What this file
   owns" paragraph says the write-up owns the definition; "How to change it" says a status change
   edits the index row and the write-up's header line.
4. Checks: every batch file exists (`Get-ChildItem docs/strategy-library | Measure-Object` counts
   95 at the end); `python scripts/vale_changed.py` reports no alert on the new lines; each batch
   is reviewed against its sources by me before its commit.

**Anti-goals.** No status changes (they are the operator's). No new thresholds or parameter values.
No recommendation about what to screen next. No edit to any source document (the catalog, plans,
registers, ledger). No product code.

## Premises

| # | Claim | Label | Established by | Date |
|---|---|---|---|---|
| 1 | The library index has 9 live families plus an empty-trigger row, 59 catalog ideas, 8 variants, 8 management rules, 15 confirmation candidates and 35 flags | measured | `docs/strategy-library.md` sections 3 to 8 at `1e0ab4ce`, read in full | 2026-09-27 |
| 2 | The catalog holds a structured sketch (Why, Reads, Context, Trigger and trade, Record, Prior) for each original idea, and one table row for each research-new idea | measured | `tasks/combination-ideas-2026-09-24.md` sections 3.2 to 3.13 (lines 307 to 710) and 4.3 (lines 815 to 864) | 2026-09-27 |
| 3 | Only F1, F4, A4 and A5 have a test-ready definition | measured | P7 and P8 of `tasks/first-screen-2026-09-25.md` define exactly those four | 2026-09-27 |
| 4 | `docs/market-dynamics-ledger.md` is too large to Read whole | measured | Read returned "File content (531.5KB) exceeds maximum allowed size (256KB)" | 2026-09-27 |
| 5 | `.gitignore` ignores `docs/*`, so a directory negation re-includes `docs/strategy-library/` | measured | `.gitignore:93` reads `docs/*` | 2026-09-27 |
| 6 | The five live episode types are implemented in `src/booksmart/episodes/detectors/` and the directive triggers in `src/booksmart/signals/trigger.py` | measured | Grep for the episode and trigger names over `src/` | 2026-09-27 |

## Brief for writers

You write the files of ONE batch, named in the batch table, and nothing else.

**What a write-up is.** The home of one strategy's definition, for a trader and for the engineer who
will later screen it. It gathers what the sources say about the strategy into one place, in one
voice, and cites each source. It invents nothing.

**Sources, in the order to read them.**

- The library index `docs/strategy-library.md`: the strategy's row (status, track, prior, data,
  timeframes, overlaps), section 2 (revisions to F1 and F4, the recommendation), section 8 (which
  corpus flags map to the strategy), section 9 (which Tower triggers map to it), section 11.
- The catalog `tasks/combination-ideas-2026-09-24.md`: section 2 (the frame: the M rules in 2.1,
  grouping 2.2, conviction 2.3, the phases P1 to P5 in 2.4, the triggers T1 to T7 in 2.5, the
  common geometry and clock buckets in 2.6); the idea's sketch in section 3; its verdict in 4.2; a
  research-new idea's row in 4.3; the cross-cutting rules X1 to X6 in 4.4; the options findings in
  4.5.
- The three research reports under `tasks/combination-ideas-2026-09-24/`: `research-orderflow.md`
  (R-A), `research-options.md` (R-B), `research-timing.md` (R-C). Cite a research item by its id
  (R-A 17) and keep its grade.
- The flag register `docs/trader-corpus-specialist-flags-2026-09.md`, for every flag that maps to
  your strategy (library section 8). Fold the flag's content into your write-up and name the flag.
- `docs/market-dynamics-ledger.md`, for every ledger entry your sources cite. It is too large to
  read whole: Grep for the entry's heading (for example `^## 8.69 `) and Read from that line with a
  `limit` of about 60.
- Where they apply: `tasks/first-screen-2026-09-25.md` (P3, P7 and P8 give the test-ready
  definitions of F1, F4, A4 and A5) and `tasks/first-screen-results.md` with ledger 8.72 (their
  result); `tasks/book1-screen-2026-09-24.md`, `tasks/book1-census-results.md` and ledger 8.71 (B1
  and its splits); `tasks/tower-autodesk-2026-09-23.md` (Tower's trigger list and its read);
  `tasks/edge-confirmation-2026-09-23.md`, `tasks/edge-screen-round-two-2026-09-23.md` and
  `tasks/state-expectancy-results.md` (the confirmation candidates); `tasks/options-reversal-2026-09-24.md`
  (I3); `tasks/candlestick-specialist-plan.md` (H12 and the candle shapes).
- For the live families: the code under `src/booksmart/episodes/detectors/` and
  `src/booksmart/signals/trigger.py`, read at the commit named in your dispatch. Describe what the
  code does in trader terms, and cite `file:line` at that commit in Sources only.

**The template.** Use these headings in this order. Omit "Parameters a screen must still fix" only
when the definition is test-ready.

```markdown
# <Id>. <Name>

**Status:** <as the index row>. **Track:** <as the index row>. **Prior:** <as the index row>.
**Products:** <products>. **Data, from:** <as the index row>. **Timeframes:** <as the index row>.
**Written:** 2026-09-27, from sources at `<commit>`.

## The idea

One paragraph, in a trader's terms: what happens on the chart and what the trade is.

## Why it should work

The mechanism the sources give, with an evidence label on each claim.

## Definition

Setup, trigger, side, entry, stop, target, time limit, and what cancels it. Each item says which
document fixed it. A test-ready definition gives every number; otherwise give only the numbers a
source already fixed.

### Parameters a screen must still fix

A list: each parameter, and what the sources say about it without choosing a value.

## How it would be measured

The control, the track (edge, flag, review or confirmation) and what that track means here, the
data window, and what the strategy adds to a screen's test count (catalog X3).

## Evidence so far

Every measurement that bears on it, each with its evidence label and source. Say plainly when there
is none.

## Related entries

Other library ids, the corpus flags folded in, and Tower triggers, each with one line on the
relation.

## What would move it

What evidence would change its status, stated as evidence, not as a recommendation.

## Sources

The documents used, with section numbers or `file:line` at the commit above.
```

**Evidence labels.** Use the ledger's vocabulary, in italics, on every claim of fact: *measured* (a
command or query produced it), *mechanism* (follows from how the market or the system works),
*convention* (a practitioner or industry convention), *observed* (seen, not tested), *not measured
and it matters*. A number always carries its source. A research claim keeps its grade (A, B, C).

**Rules.**

1. Invent nothing. No threshold, window or parameter value that no source fixed. If sources
   disagree, give both and cite both.
2. Write only your batch's files, under `docs/strategy-library/`, named `<id>.md` exactly as the
   batch table spells them. Edit no other file. Make no git commit; the dispatching session commits.
3. Read files with Read and search with Grep. Never open `.env.prod` or `.env.staging`.
4. Write ordinary, careful technical English for a reader whose English is a third language: the
   plain word, the direct sentence. The standard is Google's developer style guide. Em dashes only
   where nothing else works, with no spaces; never an en dash or a double hyphen. Semicolons are
   fine. No emoji.
5. Length follows substance: about 60 to 130 lines. A thin idea gets a short write-up, not padding.
6. Check your prose from PowerShell, all your files in one call:
   `$env:Path = "$env:APPDATA\npm;$env:Path"; python scripts/vale_changed.py docs/strategy-library/<id>.md ...`
   and fix every alert it reports. Use this script, not bare `vale`.
7. Read two committed write-ups before you start, as worked examples: `docs/strategy-library/A4.md`
   (a test-ready definition with a measured result) and `docs/strategy-library/A8.md` (an idea with
   its open parameters listed and a source conflict shown both ways). Where a test form narrows the
   catalog's sketch, say so in a short paragraph under Definition, as A5 does. Other batches are
   being written at the same time, so cite another strategy by its library id, not by its file.
8. Return, as the last thing you do: the files written, each with its line count; any conflict between sources and how you
   presented it; anything a source left undefined that the write-up had to leave open; and the Vale
   result line.

## Batches

| Batch | Files (`docs/strategy-library/<name>.md`) | Notes |
|---|---|---|
| W1 (pilot) | A1, A2, A3, A4, A5, A6, A7, A8, A1r | A4 and A5 are test-ready (first-screen P7, P8) with ledger 8.72's result; A2 folds FLOW-1; A4 folds CAND-2 and CAND-5; A8 folds CON-4 |
| W2 | live-directive, live-loading-aggressive, live-break-accept, live-flow-absorption, live-level-resolution, live-stop-run-reclaim | From the code; `live-directive` has a section per lead (LARGE_TRADE, SVI_REGIME, SQUEEZE_SETUP, STACKING_AT_LEVEL) and folds DIR-2 |
| W3 | B1, B2, B3, B4, B5, B6, B7, B1t, B1d, B1o, B5i | B1 folds BOOK-1, DIR-4, CON-5 and OPS-2 (with K5), from the census; B1t folds FLOW-4; B1d folds FLOW-3; B6 folds CAL-1 |
| W4 | C1, C2, C3, C4, C5, C6, C7, C8 | C1 is the Tower replay's other direction |
| W5 | D1, D2, D3, D4, E1, E2, E3, E4, E5, E6, E2g | E3 folds CON-1; E2 and E2g fold CAL-4's expiry half |
| W6 | F1, F2, F3, F4, G1, G2, G3, G4, G5, G3f, G3g | F1 and F4 are test-ready (first-screen P7, P8, library section 2) with ledger 8.72's result; F1 folds FLOW-2; G3 folds CON-3 |
| W7 | G6, G7, G8, G9, G10, G11, H1, H2, H3 | G6 folds CAL-4's month-end half; G8 folds CROSS-3; H1 and H2 fold CROSS-1; G9 folds CAL-1's release half |
| W8 | I1, I2, I3, I4, I5, J1, J2, J3 | J1 and J2 fold CAND-3; J3 folds CAND-1 and CAND-5 |
| W9 | K1, K2, K3, K4, K5, K6, K7, H12, confirmation-candidates | K1 to K5 fold OPS-1; K4 folds DIR-1; K5 folds OPS-2; `confirmation-candidates` is one write-up for library section 7's fifteen |
| W10 | VIX-1, DIR-3, CAL-2, CAL-3, CAL-5, CAL-6, BOOK-2, CON-2, CON-6, CAND-4, CROSS-2, FLOW-5, OPS-3 | Flags with no library entry; the header's Track is "flag" and the Status is the flag row's |

Count: 9 + 6 + 11 + 8 + 11 + 11 + 9 + 8 + 9 + 13 = 95.
