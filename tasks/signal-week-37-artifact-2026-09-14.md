# Week 37 Signal Desk: the week's signal, brief and episode changes, the best 15 slots, and the risk rules

One published page for the operator. Part one shows what changed from 2026-09-07 to 2026-09-14 in
signal generation, market briefs and episodes: for each item, what it was before, what it is now,
whether it is brand new, and the decision behind it and why. Part two is the best 15 half-hour slots
per product (GC, ES, NQ), copied from Forty-Six Half Hours. Part three is the risk approach: three
steps in order, with a calculator that applies them to one trade.

The operator's words are in `tasks/operator-rulings.md`, entry of 2026-09-14 "Week 37 Signal Desk".
GLM 5.3 Flash builds the page tools (Step B). Research legs write the entry content (Step A). I merge,
build, check, publish and commit (Step C).

## STATUS

**STATUS:** CLOSED 2026-09-15, D572 follow-up done: fifteen slot rows per product with local time primary, all five checks green, the visual glance passed at both widths with no fix. Commits: `4b0ca2e2` (D572 ruling), `9ba36605` (plan), `38509d61` (red gates), `9be95288` (green tools), `04581a58` (green data and page). What follows first is the close of the ten-slot page, kept as the record.
**CLOSED** at 05:53Z on 2026-09-15, third session on this task, all eight deliverables and
all five checks done. The check 5 visual glance completed the same day, about 07:42Z, and PASSED at
both widths; the verdict is recorded in the NEXT block below. The three commits of the resumed sessions: `035468e9` (resume log),
`6967b402` (episodes part), `763c8834` (page tools copied), `b54e3d94` (page tools finished:
template parts 3 to 5 verified, `check.py` §6.3, `mutants.py` §6.4, the §6.5 run), `5e1c96eb`
(second-resume log). The final state of this task is the merge, the four checks, the published page
and the close. **Statuses were recomputed from A0 in Step C** as §5 says: every `live` entry has a
deploy after its last commit or a mount-time activation, and the `flag_off`, `not_deployed` and
`host_tool` entries each carry the reason. The last defect the checker caught, in this session: five
`kind: new` briefs entries carried the leg's `before` text, which the §3 rule for `new` forbids
(`before` null, the page renders "Did not exist before this week."). Each paragraph moved into that
entry's `evidence` as "Before this week: ...", `before` nulled, rebuilt. No content lost.
**LAST UPDATED:** 2026-09-15 (D572 follow-up closed; visual glance passed with no fix).
**DONE:**
- Step A1, the slot and risk data: `tasks/signal-week-37/slot_rows.py`, `parts/slots.json`,
  `parts/risk.json` and `sample-data.json`, committed with this plan. `python
  tasks/signal-week-37/slot_rows.py check tasks/signal-week-37/sample-data.json` printed `slot_rows:
  30 rows match the study and the ledger 8.56 controls`; `python -m ruff check --no-cache
  tasks/signal-week-37/slot_rows.py` printed `All checks passed!`.
- Step A0, read at 15:58Z after c5's deploy (D12). `docker inspect` on the three product containers:
  created `15:54:03Z`, started `15:54:20Z`, restart count 0. Images `booksmart-booksmart`,
  `-es:434905ec` and `-nq:434905ec`, all created `2026-09-14T15:53:45Z`. The deployed commit is
  **`434905ec`**: the ES and NQ tags name it, and `git log 434905ec..origin/main` over the image paths
  plus `config` and `skills` is empty. `load_ai_config().narrative_enabled` is **False** in `booksmart`,
  `booksmart-es` and `booksmart-nq`. Deploys in the window, by image creation time:
  `2026-09-07T06:28:59Z` `a9698f44` (D527, a dirty tree); `2026-09-12T19:14:21Z` `4bff57c6`
  (`tasks/deploy-2026-09-12-live-gap.md:192`); `2026-09-13T19:19:38Z` `4063a247`
  (`tasks/operator-rulings.md:6452`); `2026-09-14T15:53:45Z` `434905ec` (c5, calendar steps 0 to 12
  and migration 0047). No deploy between 09-07 and 09-12 (`tasks/d548-floor-rejection-2026-09-10.md:290`).
- `parts/briefs.json` saved to `main` after its leg exited 0: 9 entries, 4 decisions, 5 notes,
  parsed as JSON (`4513a784`). Statuses are still §7a placeholders.
- Episodes part written in this session instead of a leg (D15): `parts/episodes.json` with 4
  entries, 3 decisions, 5 notes, parsed as JSON. Statuses are final, not placeholders: the fade
  commits (bdb48d9d, 7770a8fc, 7fc74824) are **not** ancestors of the deployed `434905ec`, so the
  fade entry is `not_deployed`; the D566 and D567 script fixes are `host_tool` either way, and all
  five D567 commits are ancestors. D565, D566 and D567 rows were read whole from the inventory;
  `git show --stat` confirmed the file lists of 7770a8fc, 71212a7f and fc6ceb8f.
- Step C, the merge, the checks and the publish, this session: `data.json` (27 entries, 20
  decisions, 9 out-of-scope) merged from the parts with statuses recomputed from A0; the four §5
  checks green; `index.html` built and copied to `docs/week-37-signal-desk.html`; `.gitignore`
  gained `!docs/week-37-signal-desk.html`; worktrees and the branch removed. This commit.
- D572 recorded in this session: the ruling entry in `tasks/operator-rulings.md` and the D572 row in
  `docs/work-inventory.md`, committed path-scoped as `4b0ca2e2`.
- Follow-up closed in this session: the red, green-tools and green-data commits above, gates 1
  to 4 green, check 5 passed at both widths with no fix, page republished to `docs/`.
**NEXT:** none. The D572 sequence ran as written: red `38509d61`, green tools `9be95288`,
green data `04581a58`, and the visual glance passed at both widths with no fix.
**NEXT WAS:** none. All three items of the resume list are done. Step B finished in `b54e3d94`. Step C
ran in this session: statuses recomputed, `data.json` merged (27 entries, 20 decisions, 9
out-of-scope), the four checks green, `index.html` built (87,811 bytes) and copied to
`docs/week-37-signal-desk.html`, hash-identical; worktrees `..\bst-week37-research` and
`..\bst-signal-week-37` removed with `--force` after listing their untracked files (all copies of
tracked content or the `brief/` dispatch notes), branch `tasks/signal-week-37` deleted. The page
look (check 5) ran at structure level in the 05:53Z session: three part headings, the "Check a
trade" calculator, viewport and dark-mode rules present, zero external references, and every render
pass grep-verified against `data.json`. **The visual glance ran 2026-09-15 about 07:42Z in headless
Chrome and PASSED at both widths.** 29 captures over desktop 1366px and mobile 400px (full-page
slices, section-anchor shots, page end), each verified non-blank by pixel analysis (SD 19.9 to
41.0), judged from two contact sheets. Dark theme, card layout, headings, the slots table and the
risk calculator render correctly; no blank regions, overlapping text, clipped columns or horizontal
overflow; mobile stacks single-column with a clean page end (`ms_16`, `ms_17`). The one broken
capture of the first pass, `d_decisions.png` (5.6 KB, near-uniform), was an anchor shot landing
between sections; the `df_*` full-page slices show the decisions section renders fine. External
reference is the font stylesheet only, part of the operator-approved design; the anti-goal bans
external scripts, not stylesheets. Nothing to fix. No page commit: `index.html` and
`docs/week-37-signal-desk.html` are unchanged since `a2667d6e`; this log line is the only change. The `.gitignore` exception
`!docs/week-37-signal-desk.html` ships with this close.
Four GLM legs dispatched 15:18Z, all reading commit `377b0d18`:
- Step B in `..\bst-signal-week-37` (branch `tasks/signal-week-37`), scope §6. Left behind:
  `git -C ..\bst-signal-week-37 log --oneline -1 tasks/signal-week-37` and `ls
  ..\bst-signal-week-37\tasks\signal-week-37`. **Stopped at about 15:46Z and re-dispatched at about 15:47Z.**
  The first run wrote nothing in 29 minutes. Cline's `read_files` answered `[outdated]` for its
  earlier chunks of this plan once it read the same file again, so it could never hold all of §6 at
  once and kept re-reading it (scratchpad `leg-b.log`). The second run reads §6 split, verbatim, into
  seven files under the worktree's untracked `tasks/signal-week-37/brief/`: 1-rules (plan lines
  294-318 at `338518db`), 2-build-py (319-359), 3-template-head-css (360-535),
  4-template-skeleton-js (536-701), 5-template-js-rest (702-832), 6-check-py (833-940),
  7-mutants-and-verify (941-986). Each is read once, and each file is written right after its part.
  Log: scratchpad `leg-b2.log`.
- Step A signals, briefs, episodes in `..\bst-week37-research` (detached), scope §7a. Left behind:
  `ls ..\bst-week37-research\tasks\signal-week-37\parts`. Logs: scratchpad `leg-<area>.log`
  (session scratchpad, so lost with this session; the files in the worktrees are what count).
  Both worktrees removed and the branch deleted at close, 2026-09-15.
The dispatch record below is historical, from the parked state. The Muse fallback of D14 is not
needed while the work runs in-session (D15).
**DECIDED:** §2. D1 to D9 and D13 are calls I took; D10 is the operator's; D11 is my recommendation
the operator took; D12 and D14 are the operator's rulings of about 15:15Z and 15:47Z; D15 is the
operator's instruction of about 17:30Z. D16 is the operator's morning instruction of 2026-09-15
(D572: fifteen slot rows, local time primary).
**OPEN:**
- Journal stops of "about 12 points" cannot be re-derived: `booksmart_data.journal_positions` has no
  stop column. The page says "about 12" and cites the review (row 9).
- A noise floor as the lower bound for a stop (ledger 8.55: GC median adverse excursion 6.3 points,
  p75 10.1) is not in the rules. Adding it is the operator's call; nothing here assumes it.

## CONTRACT

**FROZEN:** 2026-09-14

**AMENDED:** D571 operator instruction 2026-09-14 at about 17:30Z: the built page is saved to
`docs/week-37-signal-desk.html` rather than published to a URL, which carves the one `docs/`
exception into the anti-goal below, and the remaining work runs in-session rather than through
Cline or opencode (DECIDED D15).
**AMENDED:** D572 operator instruction 2026-09-15, morning after the visual pass: the slot tables show fifteen rows per product, re-ranked from the unchanged Forty-Six Half Hours arrays, which amends the anti-goal on re-ranking for the 10-to-15 cut only; no figure is re-measured.
**AMENDED:** D572 same instruction: each Slot cell leads with the local time, and `mutants.py` gains a ninth mutant for the new local-primary page rule, so check 3 reads 9 of 9.

**Deliverables**

1. A published artifact titled "Week 37 Signal Desk" with three parts under one nav: "What changed
   this week", "Best 15 slots per product" and "Risk rules".
2. In part one, every entry is in exactly one area (signals, briefs, episodes) and shows its kind
   (new, changed, fixed, decision, finding), its status, what it was before and what it is now, or
   "Did not exist before this week." for a new item, the decision and why, and its commits and
   D numbers. Part one also lists the decisions behind the entries and what was left out and why.
3. Part two shows each product's fifteen slots, each Slot cell leading with the local time and UTC
   and MT5 time under it, the median move in the next hour, the multiple of the product's typical
   slot, and the share of 25bp days, re-ranked from Forty-Six Half Hours without re-measuring it.
4. Part three shows the three steps (pick a top-15 slot, the stop must be smaller than the slot's
   median move, R = min(headroom / 30, equity / 500)) and a "Check a trade" calculator that applies
   them and never shows a contract count.
5. `tasks/signal-week-37/data.json` holds every word and number on the page.
6. `tasks/signal-week-37/template.html`, `build.py`, `check.py` and `mutants.py`, written to §6.
7. `tasks/signal-week-37/index.html` built from `data.json`, committed, and saved to
   `docs/week-37-signal-desk.html`; the path is recorded in STATUS.
8. The ruling entry in `tasks/operator-rulings.md`.

**Checks that decide done**

1. `python tasks/signal-week-37/check.py tasks/signal-week-37/data.json
   tasks/signal-week-37/index.html` prints a line starting `check: ok,` and exits 0.
2. `python tasks/signal-week-37/slot_rows.py check tasks/signal-week-37/data.json` exits 0.
3. `python tasks/signal-week-37/mutants.py` prints `mutants: 9 of 9 killed` and exits 0.
4. `python -m ruff check --no-cache tasks/signal-week-37` prints `All checks passed!`.
5. The published page is looked at once, at desktop width and at about 400px, and gets at most one
   fix pass.

**Anti-goals**

- No change under `src/`, `scripts/`, `tests/`, `config/`, `skills/` or `frontend/`. Under `docs/`,
  the only change is the published page itself, `docs/week-37-signal-desk.html` (D571).
- No contract count and no value per point in the calculator.
- No slot figure re-measured, rounded differently or re-ranked.
- No `fetch`, no runtime capability, no browser storage, no external script. The data is inline.
- No entry for work outside the three areas; that goes to "Left out".
- The Forty-Six Half Hours artifact is not modified.

## Premises

| # | claim | label | evidence | date |
| --- | --- | --- | --- | --- |
| 1 | The top-10 rows recomputed from the arrays in `slot_rows.py` reproduce all 15 control cells of ledger 8.56 (GC, ES, NQ at 12:30, 13:00, 13:30, 14:00, 15:00) | measured | `python tasks/signal-week-37/slot_rows.py check tasks/signal-week-37/sample-data.json`: `slot_rows: 30 rows match the study and the ledger 8.56 controls`; controls at `docs/market-dynamics-ledger.md:7325-7329` | 2026-09-14 |
| 2 | The arrays in `slot_rows.py` are the SLOTS, VS, PTS and HIT arrays published in Forty-Six Half Hours | observed | copied from the artifact read this session; row 1 checks 15 of the 414 cells, the rest rest on the copy | 2026-09-14 |
| 3 | No product has a tie at rank 10 (GC 01:30, ES 17:00, NQ 16:30 are each the only slot at that value) | measured | ranks 10 and 11 from `slot_rows` arrays: GC `01:30 15.5`, `02:30 14.6`; ES `17:00 12.8`, `19:00 12.4`; NQ `16:30 84.5`, `23:30 81.3` | 2026-09-14 |
| 4 | `AIConfig.narrative_enabled` defaults to False and is read through `load_ai_config()` | measured | `src/booksmart/config.py:332`, `:557` | 2026-09-14 |
| 5 | The sizing rule is R = min(headroom / 30, equity / 500), and on a fresh 25,000 account with a 6% static limit both give 50.00 | measured | rule at `docs/risk-manual/claims-register.md:392-396`; `python -c "print(1500/30, 25000/500, 900/30, 24400/500, 25000*0.06)"`: `50.0 50.0 30.0 48.8 1500.0` | 2026-09-14 |
| 6 | 12 is 53% of 22.7 | measured | same one-liner: `round(12/22.7*100)` is `53` | 2026-09-14 |
| 7 | The journal holds 18 closed GC positions, 4 winners, net -889.11; 11 opened between 07:00 and 10:59 UTC, 1 winner, net -575.77 | measured | psql over `booksmart_data.journal_positions where not is_open group by product`: `GC\|18\|4\|-889.11\|11\|1\|-575.77` | 2026-09-14 |
| 8 | Gold's median move over the eight slots 07:00 to 10:30 UTC is 9.85 points | measured | `statistics.median([10.2,10.8,11.5,9.5,9.0,9.5,8.6,10.3])`: `9.85` | 2026-09-14 |
| 9 | The journal's stops were about 12 points | observed | `docs/trade-journal-review-2026-09-08.md:280`; not re-derivable, the table has no stop column | 2026-09-14 |
| 10 | D568 is the highest allocated D number, and D548, D561, D562 and D565 have rows | measured | `Select-String docs/work-inventory.md '^\| \*\*D5..\*\*'`: last is D568; the four at lines 576, 589, 590, 593 | 2026-09-14 |
| 11 | `docs/work-inventory.md` is tracked and `tasks/signal-week-37/` is not ignored | measured | `git ls-files docs/work-inventory.md` prints it; `git check-ignore -v tasks/signal-week-37/sample-data.json` exits 1 | 2026-09-14 |
| 12 | The sample commits have these dates and subjects: f0f24a5a 2026-09-10, 465f70f0, 8344f525, a2d014e6 and 4063a247 2026-09-13, 150d4dbc 2026-09-14 | measured | `git log --no-walk=unsorted --format='%h %cs %s' <shas>` | 2026-09-14 |
| 13 | The pre-commit hook runs ruff and the comment budget on staged `*.py` in any path, so the files under `tasks/signal-week-37/` are gated | measured | `scripts/hooks/pre-commit:65`, `:75`, `:85`; `scripts/comment_budget.py:215` diffs `-- "*.py"` | 2026-09-14 |
| 14 | Cline kills any command it runs at 30,000 ms | measured | recorded in the implementation bullet of `AGENTS.md`, measured 2026-09-12 | 2026-09-12 |
| 15 | Cline's GLM daily limit refused a leg at 06:16:40Z with "Try again in 3h 9m", so it resets about 09:25Z | observed | `tasks/signal-review-script-fixes-2026-09-14.md:23-24` | 2026-09-14 |
| 16 | The limit fallback is `opencode run --dir <worktree> -m opencode/muse-spark-1.3-contributor-free --variant xhigh`, and it ran at 06:13Z | observed | ruling `f00ed9e3`, `tasks/operator-rulings.md:6531-6553` | 2026-09-14 |
| 17 | Europe/Athens is UTC+3 on 2026-10-24 and UTC+2 from 2026-10-26; the NY 09:30 open is 13:30Z on 2026-10-30 and 14:30Z on 2026-11-02; Johannesburg is UTC+2 on all four dates | measured | zoneinfo one-liner over those four instants | 2026-09-14 |
| 18 | So the page changes nothing a running container reads: every file it adds is under `tasks/` | mechanism | the CONTRACT anti-goals; the live paths are `config/`, `skills/`, `frontend/dist`, `scripts/docker_autoheal.ps1`, `deploy/Caddyfile` and `.env.prod` (`AGENTS.md`) | 2026-09-14 |
| 19 | Node is on PATH, so `check.py` can run `node --check` | measured | `Get-Command node`: `C:\Program Files\nodejs\node.exe` | 2026-09-14 |
| 20 | The operator's morning instruction orders a 10 to 15 extension with local time primary, and no study redo when the source is gone | observed | verbatim quote in the 2026-09-15 register entry; D572 | 2026-09-15 |
| 21 | The study source is located: `slot_rows.py` carries all 46 slots with PTS, VS and HIT for three products, and the top-10 is a ranking cut | measured | `SLOTS` 46 entries and three 46-cell arrays at `tasks/signal-week-37/slot_rows.py:11-53`; the cut `ranked[:10]` at `:86` | 2026-09-15 |
| 22 | The top-15 per product from those arrays: GC adds 02:30, 23:30, 05:30, 11:30, 00:00; ES adds 19:00, 12:00, 17:30, 12:30, 18:30; NQ adds 23:30, 19:00, 00:30, 12:30, 19:30 | measured | ranking one-liner over the `slot_rows` PTS arrays, run 2026-09-15 | 2026-09-15 |
| 23 | No tie at any rank-15 cut | measured | ranks 14 to 17: GC 14.3, 14.1, 13.9, 13.7; ES 11.5, 11.0, 10.8, 10.5; NQ 78.5, 78.3, 77.3, 76.1 | 2026-09-15 |
| 24 | The 12:00 to 15:00 UTC band is complete in every top-15, and no 07:00 to 10:30 UTC slot enters any top-15 | measured | same one-liner: share-band-complete True on all three; 07:00-10:30 hits none | 2026-09-15 |
| 25 | `data.json` byte-serializes as `json.dumps(data, ensure_ascii=False, indent=2)` with no trailing newline | measured | round-trip diff: no interior difference, tail `}` with no newline | 2026-09-15 |
| 26 | GC's Shanghai top-15 cluster is 00:00, 00:30, 01:00, 01:30 and 02:30 UTC | measured | same one-liner: shanghai-in-top15 lists those five | 2026-09-15 |

## 1. The design (for the operator)

One page, three parts, one nav at the top with a count on each part.

**What changed this week.** A strip of eight days, 7 to 14 September, with a coloured dot per entry
on the day it started and a marker on each deploy. Below it, filters: area (All, Signals, Briefs,
Episodes) and kind (New, Changed, Fixed, Decision, Finding). Then three sections, "Signal
generation", "Market briefs" and "Episodes". Each entry is a card: kind pill, title, status (live,
behind a flag, not deployed, and so on), a one-line summary, then **Before** and **After** side by
side. A new item's Before reads "Did not exist before this week." A decision or finding with no code
says so. Under that, **Decision** and **Why**, and a folded list of commits and sources. The part ends
with a table of the decisions behind the entries and a short "Left out, and why" list.

**Best 15 slots per product.** Three tables side by side, stacked on a phone. Each row: rank, the local
time with UTC and MT5 time under it, the median move in the next hour with a bar scaled to that
product's busiest slot, the multiple of a typical slot, and the share of 25bp days. A box above the
tables names the shared window (12:00 to 15:00 UTC) and gold's second one (the Shanghai morning).
Caveats under the tables, including the clock changes on 25 October and 1 November.

**Risk rules.** Three numbered steps, because the order is the rule: 1, pick a slot from your
product's top 15; 2, the stop must be smaller than that slot's median move, or skip; 3, size with
R = min(headroom ÷ 30, equity ÷ 500). Each step has its reason and a worked example. Then a
"Check a trade" form: product, slot (from the table), stop in points, equity and MLL headroom. It
answers "Fits" or "Does not fit" against step 2, and only for a trade that fits, gives R and which
limit set it. It does not count contracts, because it does not know the value per point. It opens
filled in with gold at 13:30, a 12-point stop, 25,000 equity and 1,500 headroom, so the first look
shows a real answer ($50.00).

Visual identity: a cool grey ground with a brass accent, a condensed display face (Archivo Narrow)
for headings, Source Sans 3 for text and JetBrains Mono for times, numbers and shas. One colour per
kind, used for the pill, the dot and the After cell. Light and dark themes.

## 2. Decisions

1. **D1. The page is data plus a template.** Every word and number lives in `data.json`; the
   template renders it with DOM calls. The checker can then verify the content (shas, D numbers,
   kind rules, word limits) without parsing HTML, and the research legs write JSON, not markup.
2. **D2. Slot rows come from the published arrays, recomputed by `slot_rows.py`.** Hand-copying 45
   rows is where a transposed digit hides; the script ranks, converts the clocks, and is checked
   against the ledger's 15 control cells (row 1).
3. **D3. Rank by median points, not by the multiple.** The stop rule compares points to points, so
   the ranking has to be in points. Within one product the two orders differ only by the product's
   typical move, which is one number.
4. **D4. 20:30 UTC is excluded.** Its hour runs into the CME break, so it measures 30 minutes.
5. **D5. R is floored to the cent.** A risk cap must never display more than the limit.
6. **D6. The calculator shows no size for a trade that fails step 2.** It would otherwise read as
   permission.
7. **D7. An entry lives in one area; `touches` lists the others.** The area filter matches on
   `touches`, so a calendar change that feeds signals shows under Signals too, without appearing
   twice.
8. **D8. The decisions table lists every D number an entry cites, with its own date.** Some entries
   cite a decision taken before the week, so the heading is "Decisions behind these entries".
9. **D9. No plan review.** Nothing a running container reads changes (row 18). The checker, its
   mutants and one look at the page are the gates.
10. **D10. The operator asked for both extra parts in this artifact, and for my design suggestion.**
11. **D11. Both risk rules apply, in order.** The stop rule decides whether to trade and the sizing
    rule sets the size. This was my recommendation and the operator took it.
12. **D12. Container facts wait for c5's deploy (operator ruling 2026-09-14, about 15:15Z).** Step A0
    runs only after that deploy, so the page describes what runs after it. The design in §1 is
    approved as written.
13. **D13. The research legs run on GLM, and I set every entry's status.** Weekly usage is 93% and
    the deploy needs what is left, so Step A goes to `z-ai/glm-5.3-flash` through Cline, per §7a,
    in a worktree of its own. The legs cannot know the deployed commit, so they write a placeholder
    status and I recompute it in Step C from A0. Mine, not the operator's.
14. **D14. A failing leg goes to Muse and resumes (operator ruling 2026-09-14, about 15:47Z).** Any
    leg that fails is replaced by `opencode run --dir <its worktree> -m
    opencode/muse-spark-1.3-contributor-free --variant xhigh`, with a brief that lists the files the
    failed leg left behind and says to continue from them, not start over. For Step B the brief is
    the split one under `brief/`, and the files to keep are whichever of `build.py`,
    `template.html`, `check.py` and `mutants.py` exist. For a research leg it is `parts/<area>.json`
    if it exists, plus its log's last notes.
15. **D15. The remaining work runs in this session, not through Cline or opencode.** Operator
    instruction 2026-09-14 at about 17:30Z, scoped to future operations in this task; what the legs
    already wrote stands. D13's GLM routing and D14's Muse fallback are spent for this task. The
    session is also told to save the built html to `docs/`, which amends the CONTRACT anti-goal on
    `docs/` for the published page only (see the `**AMENDED:**` line there).
16. **D16. Fifteen slots per product, local time primary (operator instruction 2026-09-15, D572).**
    The slot tables are re-ranked from the unchanged study arrays in `slot_rows.py`; the study is
    not redone. The CONTRACT carries the `**AMENDED:** D572` lines.

## 3. `data.json` schema

Top-level keys, exactly: `meta`, `deploys`, `entries`, `decisions`, `out_of_scope`, `slots`, `risk`.

**`meta`**: `title`, `dateline`, `window_start_utc`, `window_end_utc`, `built_at_commit`,
`generated_utc`, `scope_note`, `changes_lede`. All non-empty strings. The three `_utc` fields are
`YYYY-MM-DDTHH:MM:SSZ`, and start is before end. `built_at_commit` resolves to a commit.

**`deploys[]`**: `{utc, commit, label}`. `utc` in the same format, inside the window; `commit`
resolves; `label` non-empty.

**`entries[]`**:

| field | rule |
| --- | --- |
| `id` | `^[a-z0-9]+(-[a-z0-9]+)*$`, at most 60 characters, unique |
| `area` | `signals`, `briefs` or `episodes` |
| `touches` | non-empty list of areas, no repeats, includes `area` |
| `kind` | `new`, `changed`, `fixed`, `decision` or `finding` |
| `status` | `live`, `flag_off`, `not_deployed`, `host_tool`, `deferred`, `open`, `ruled` or `recorded` |
| `title` | non-empty, at most 90 characters |
| `summary` | non-empty, at most 40 words |
| `before`, `after` | string of at most 70 words, or null |
| `decision` | string of at most 50 words, or null |
| `why` | non-empty, at most 90 words |
| `d_numbers` | list of `^D\d{3}$`, each with a row in `docs/work-inventory.md` |
| `commits` | list of `{sha, date, subject}`; `sha` resolves, `date` equals `git log -1 --format=%cs`, `subject` equals `%s` |
| `evidence` | list of non-empty strings |
| `first_date` | `YYYY-MM-DD`, inside the window's dates |

Kind rules: `new` has `before` null and `after` set. `changed` and `fixed` have both set. `decision`
and `finding` have both null or both set. `new`, `changed` and `fixed` take status `live`,
`flag_off`, `not_deployed` or `host_tool`, and need at least one commit. `decision` takes `deferred`,
`open` or `ruled`, and needs at least one D number. `finding` takes `recorded` or `open`.

Words are counted as `len(text.split())`. Text may hold `code` in backticks; the page renders it as
code.

**`decisions[]`**: `{d, date, gist, entry_ids}`. `d` matches `^D\d{3}$` and has an inventory row;
unique. `date` is `YYYY-MM-DD` on or before the window's end. `gist` at most 30 words. `entry_ids`
non-empty, each an entry id whose `d_numbers` holds `d`. Every D number in any entry has a decision
whose `entry_ids` holds that entry.

**`out_of_scope[]`**: `{topic, reason, d_numbers}`. `topic` non-empty; `reason` at most 40 words;
each D number has an inventory row and appears in no entry and no decision.

**`slots`**: `lede`, `method`, `window` (non-empty strings); `source` `{text, url}` with an `https://`
url; `caveats` non-empty list of strings; `products` exactly three, `GC`, `ES`, `NQ` in that order,
each `{product, name, rows}` with exactly fifteen rows. Row: `rank` 1 to 15 in order; `utc` `HH:MM` with
minutes `00` or `30`, never `20:30`; `local` is `utc` plus 2 hours and `platform` plus 3 hours,
modulo 24; `median_move_pts` a number above 0 and never above the previous row's; `multiple` above 0;
`hit_25bp_pct` an integer from 0 to 100.

**`risk`**: `intro`; `steps` exactly three, `n` 1, 2, 3 in order, each with non-empty `name`, `rule`
and `why`, and `formula` and `example` each a string or null; `limits` non-empty list of strings;
`sources` non-empty list of `{text, url}` with `url` null or `https://`; `calculator_defaults`
`{product, slot_utc, stop_pts, equity, headroom}` with `product` one of the three, `slot_utc` among
that product's rows, and three numbers above 0.

**Every string anywhere**: no en dash (U+2013) and no ` -- `.

## 4. Files and who writes them

All under `tasks/signal-week-37/`.

| file | writer | committed |
| --- | --- | --- |
| `slot_rows.py`, `parts/slots.json`, `parts/risk.json`, `sample-data.json` | me, Step A1 | yes, with this plan |
| `parts/signals.json`, `parts/briefs.json`, `parts/episodes.json` | the three Step A legs | yes, Step C |
| `template.html`, `build.py`, `check.py`, `mutants.py` | GLM, Step B | yes, by the leg |
| `data.json`, `index.html` | me, Step C | yes |
| `sample.html` | anyone running the tools | no |

## 5. Steps

### A0. Deploy facts and flags (me)

1. For each product container: `docker inspect booksmart-booksmart-1 booksmart-booksmart-es-1
   booksmart-booksmart-nq-1 --format '{{.Name}}|{{.Created}}|{{.State.StartedAt}}|{{.Image}}'`,
   and `docker image inspect booksmart-booksmart --format '{{.Created}}'`.
2. Deploy records in the window: `git log --since=2026-09-07T00:00:00Z --format='%h %cI %s' --
   tasks/` filtered for `deploy`, and the deploy task files they name.
3. The deployed commit is the one the deploy record names. Cross-check: `git rev-list -1
   --before=<image Created> main` should be that commit or an ancestor carrying the same image paths.
4. Flag: from PowerShell, for each of `booksmart`, `booksmart-es`, `booksmart-nq`, `docker compose
   --env-file .env.prod -p booksmart exec -T <service> python -c "from booksmart.config import
   load_ai_config; print(load_ai_config().narrative_enabled)"`.
5. Write the deploys list (utc, commit, label) and the three flag values into STATUS DONE, commit,
   and paste them into §7 before dispatch.

### A1. Slot and risk data (me). Done.

### A. Research legs (three, in parallel)

Three `general-purpose` agents on Opus, one per area, each with the §7 prompt and its area's row of
§8. Each writes `tasks/signal-week-37/parts/<area>.json` and nothing else. Log the dispatch in STATUS
NEXT: report path, `HEAD` sha, scope, and `ls tasks/signal-week-37/parts`.

### B. Page tools (GLM)

Worktree from the plan commit: `git worktree add ..\bst-signal-week-37 -b tasks/signal-week-37
<sha>`. Dispatch: `cline -c "..\bst-signal-week-37" -m z-ai/glm-5.3-flash --thinking xhigh
--auto-approve true "<§6 brief line>"`. If Cline answers `Daily free model limit reached`:
`opencode run --dir ..\bst-signal-week-37 -m opencode/muse-spark-1.3-contributor-free --variant
xhigh "<§6 brief line>"`. Log the dispatch in STATUS. Afterwards, on `main`: run the §6 checks
myself, cherry-pick or copy the four files, commit path-scoped, then `git worktree remove` and
`git branch -D tasks/signal-week-37`.

### C. Merge, build, check, publish (me)

1. Merge `parts/*.json` with `meta`, `deploys`, `slots` and `risk` into `data.json`. Write
   `out_of_scope` from §8's list, one row per topic, after reading each row's title in the inventory.
2. `python tasks/signal-week-37/slot_rows.py check tasks/signal-week-37/data.json`.
3. `python tasks/signal-week-37/build.py tasks/signal-week-37/data.json tasks/signal-week-37/index.html`.
4. `python tasks/signal-week-37/check.py tasks/signal-week-37/data.json tasks/signal-week-37/index.html`.
5. Publish `index.html` (favicon 📡, icon `timeline`). Look once at desktop and 400px; one fix pass,
   rebuild, re-check, republish.
6. Commit `data.json`, `index.html` and `parts/*.json` path-scoped; record the URL in STATUS.

## 6. GLM brief (Step B)

**The line to pass to Cline or opencode:** `Read tasks/signal-week-37-artifact-2026-09-14.md section
6 and do exactly what it says. Do not read or change anything outside tasks/signal-week-37/ except to
read that plan and docs/work-inventory.md.`

### 6.0 Rules for this leg

- You are in a git worktree. Work only in `tasks/signal-week-37/`. Create exactly four files:
  `template.html`, `build.py`, `check.py`, `mutants.py`. Do not edit `sample-data.json`,
  `slot_rows.py` or anything in `parts/`. If `sample-data.json` fails your checker, stop and report
  which rule and why; do not change the data and do not loosen the rule.
- Python: standard library only, Python 3.11. Run from the worktree root.
- Ruff rules apply (`E4 E7 E9 F I C4 RET PIE B LOG G A ISC`, line length 100). In particular: sort
  imports; no `else` after `return`; no mutable default arguments; do not name a variable `id`,
  `type`, `input`, `format`, `hash`, `filter`, `min`, `max`, `sum`, `list`, `dict` or `open`.
- Comments: at most 3 lines in a row; a docstring at most 15 lines; no emoji in `.py` files.
- No en dash (U+2013) and no ` -- ` in any file you write.
- Every command you run must finish in under 30 seconds. If one is killed for time, stop and report.
- Commit once at the end, only your four files:
  `git add tasks/signal-week-37/template.html tasks/signal-week-37/build.py
  tasks/signal-week-37/check.py tasks/signal-week-37/mutants.py`, then `git commit -m "tasks(week37):
  build and check the signal desk page"`. No other text in the message. If the hook refuses, fix
  the file and commit again; never use `--no-verify`.

### 6.1 `build.py`, exactly this

```python
"""Build the week page by putting the title and the data into the template."""

import html
import json
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent / "template.html"
TOKENS = ("__PAGE_TITLE__", "__WEEK_DATA__")


def payload(data: dict) -> str:
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return text.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: python build.py DATA_JSON OUT_HTML")
        return 2
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    page = TEMPLATE.read_text(encoding="utf-8")
    for token in TOKENS:
        if page.count(token) != 1:
            print(f"build: template must hold {token} exactly once, found {page.count(token)}")
            return 1
    page = page.replace("__PAGE_TITLE__", html.escape(data["meta"]["title"]))
    page = page.replace("__WEEK_DATA__", payload(data))
    out = Path(sys.argv[2])
    out.write_text(page, encoding="utf-8", newline="\n")
    print(f"build: wrote {out} ({len(page.encode('utf-8'))} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

### 6.2 `template.html`

The file has no `<!doctype>`, `<html>`, `<head>` or `<body>` tag: the publisher adds them. It is, in
order: the title and font links, one `<style>`, the page skeleton, the data script, one renderer
`<script>`. Use no other URL anywhere. Use no SVG. Never use `innerHTML`, `outerHTML`,
`insertAdjacentHTML` or `document.write`: build every element with the `h` helper below.

**6.2.1 Head part, exactly this**

```html
<title>__PAGE_TITLE__</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo+Narrow:wght@600;700&family=JetBrains+Mono:wght@400;500&family=Source+Sans+3:wght@400;600&display=swap">
```

**6.2.2 Style, exactly this, inside one `<style>` element**

```css
:root {
  --ground: #F2F4F7; --surface: #FFFFFF; --ink: #17202B; --muted: #586274; --rule: #D6DCE4;
  --accent: #9C7020; --before: #ECEFF3; --focus: #2B5797;
  --k-new: #1C6E53; --k-new-soft: #DCEFE7;
  --k-changed: #2B5797; --k-changed-soft: #DFE8F5;
  --k-fixed: #9E3D36; --k-fixed-soft: #F5E0DD;
  --k-decision: #5B5680; --k-decision-soft: #E7E5F0;
  --k-finding: #4F6470; --k-finding-soft: #E2E8EB;
  --font-display: "Archivo Narrow", "Arial Narrow", "Roboto Condensed", sans-serif;
  --font-body: "Source Sans 3", "Segoe UI", system-ui, sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, "Cascadia Mono", Consolas, monospace;
  --radius: 6px;
  color-scheme: light;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --ground: #0F131A; --surface: #161B23; --ink: #E3E7ED; --muted: #97A1B0; --rule: #29313C;
    --accent: #D4A447; --before: #1C222B; --focus: #7EA6E4;
    --k-new: #5BC19A; --k-new-soft: #16302A;
    --k-changed: #7EA6E4; --k-changed-soft: #1A2940;
    --k-fixed: #E58A80; --k-fixed-soft: #3A201D;
    --k-decision: #B2ADD2; --k-decision-soft: #282639;
    --k-finding: #9FB3BE; --k-finding-soft: #1F2A30;
    color-scheme: dark;
  }
}
:root[data-theme="dark"] {
  --ground: #0F131A; --surface: #161B23; --ink: #E3E7ED; --muted: #97A1B0; --rule: #29313C;
  --accent: #D4A447; --before: #1C222B; --focus: #7EA6E4;
  --k-new: #5BC19A; --k-new-soft: #16302A;
  --k-changed: #7EA6E4; --k-changed-soft: #1A2940;
  --k-fixed: #E58A80; --k-fixed-soft: #3A201D;
  --k-decision: #B2ADD2; --k-decision-soft: #282639;
  --k-finding: #9FB3BE; --k-finding-soft: #1F2A30;
  color-scheme: dark;
}
* { box-sizing: border-box; }
[hidden] { display: none !important; }
html { scroll-behavior: smooth; }
@media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } }
body { background: var(--ground); color: var(--ink); font: 400 1rem/1.55 var(--font-body); }
.page { max-width: 76rem; margin: 0 auto; padding-inline: max(16px, 4vw); padding-block: 2.5rem 4rem; }
h1, h2, h3, h4 { font-family: var(--font-display); font-weight: 700; line-height: 1.15; text-wrap: balance; margin: 0; }
h1 { font-size: clamp(2.2rem, 5vw, 3.4rem); letter-spacing: -0.01em; }
h2 { font-size: clamp(1.7rem, 3.5vw, 2.3rem); }
h3 { font-size: 1.3rem; }
h4 { font-size: 1.12rem; font-weight: 600; }
p { margin: 0; }
a { color: var(--k-changed); }
code { font-family: var(--font-mono); font-size: 0.88em; background: var(--before); padding: 0.05em 0.3em; border-radius: 3px; overflow-wrap: anywhere; }
:focus-visible { outline: 2px solid var(--focus); outline-offset: 2px; }
.kicker, .eyebrow, .filter-label { font: 600 0.78rem/1 var(--font-body); letter-spacing: 0.08em; text-transform: uppercase; color: var(--accent); }
.lede, .method, .scope, .dateline, .callout { max-width: 68ch; }
.masthead { display: grid; gap: 0.75rem; padding-block-end: 2rem; border-bottom: 1px solid var(--rule); }
.dateline { font-family: var(--font-mono); font-size: 0.85rem; color: var(--muted); }
.parts-nav { display: flex; flex-wrap: wrap; gap: 0.5rem; margin-top: 0.5rem; }
.parts-nav a { display: inline-flex; gap: 0.4rem; align-items: baseline; padding: 0.35rem 0.8rem; border: 1px solid var(--rule); border-radius: 999px; background: var(--surface); color: var(--ink); text-decoration: none; font-weight: 600; }
.count { font-family: var(--font-mono); font-size: 0.8em; color: var(--muted); font-weight: 500; }
main { display: grid; gap: 4rem; padding-block-start: 2.5rem; }
.part { display: grid; gap: 1.1rem; scroll-margin-top: 1rem; }
.sub { margin-top: 1.5rem; }
.k-new { --kind: var(--k-new); --kind-soft: var(--k-new-soft); }
.k-changed { --kind: var(--k-changed); --kind-soft: var(--k-changed-soft); }
.k-fixed { --kind: var(--k-fixed); --kind-soft: var(--k-fixed-soft); }
.k-decision { --kind: var(--k-decision); --kind-soft: var(--k-decision-soft); }
.k-finding { --kind: var(--k-finding); --kind-soft: var(--k-finding-soft); }
.strip { display: grid; grid-template-columns: repeat(8, minmax(0, 1fr)); gap: 1px; background: var(--rule); border: 1px solid var(--rule); border-radius: var(--radius); overflow: hidden; }
.day { background: var(--surface); padding: 0.6rem 0.5rem; display: grid; gap: 0.45rem; align-content: start; min-height: 5.5rem; }
.day-label { font: 500 0.75rem/1.2 var(--font-mono); color: var(--muted); }
.day-dots { display: flex; flex-wrap: wrap; gap: 0.3rem; }
.day-dots a { width: 0.85rem; height: 0.85rem; border-radius: 50%; background: var(--kind); display: block; }
.deploy { font: 500 0.7rem/1.2 var(--font-mono); color: var(--accent); border-top: 1px dashed var(--rule); padding-top: 0.3rem; }
@media (max-width: 640px) { .strip { grid-template-columns: repeat(4, minmax(0, 1fr)); } }
.filters { display: flex; flex-wrap: wrap; gap: 0.75rem 1.5rem; align-items: center; }
.filter-group { display: flex; flex-wrap: wrap; gap: 0.4rem; align-items: center; }
.chip { font: 600 0.9rem/1 var(--font-body); padding: 0.45rem 0.75rem; border-radius: 999px; border: 1px solid var(--rule); background: var(--surface); color: var(--ink); cursor: pointer; display: inline-flex; gap: 0.4rem; align-items: center; }
.chip[aria-pressed="true"] { background: var(--ink); color: var(--surface); border-color: var(--ink); }
.chip.kind[aria-pressed="true"] { background: var(--kind-soft); color: var(--ink); border-color: var(--kind); }
.chip.kind[aria-pressed="false"] { color: var(--muted); }
.chip-dot { width: 0.6rem; height: 0.6rem; border-radius: 50%; background: var(--kind); }
.chip:disabled { opacity: 0.5; cursor: default; }
#areas { display: grid; gap: 2.5rem; }
.area { display: grid; gap: 1rem; }
.area > h3 { display: flex; gap: 0.6rem; align-items: baseline; padding-bottom: 0.4rem; border-bottom: 2px solid var(--ink); }
.entry { background: var(--surface); border: 1px solid var(--rule); border-radius: var(--radius); padding: 1.1rem 1.25rem; display: grid; gap: 0.7rem; scroll-margin-top: 1rem; }
.entry:focus { outline: 2px solid var(--focus); outline-offset: 2px; }
.entry-head { display: flex; flex-wrap: wrap; gap: 0.5rem 0.75rem; align-items: center; }
.entry-title { flex: 1 1 20rem; }
.pill { font: 600 0.72rem/1 var(--font-body); letter-spacing: 0.06em; text-transform: uppercase; padding: 0.35rem 0.55rem; border-radius: 4px; background: var(--kind-soft); color: var(--kind); }
.status { display: inline-flex; gap: 0.4rem; align-items: center; font-size: 0.85rem; color: var(--muted); }
.status-dot { width: 0.55rem; height: 0.55rem; border-radius: 50%; background: var(--status); }
.s-live { --status: var(--k-new); }
.s-flag_off { --status: var(--accent); }
.s-not_deployed { --status: var(--muted); }
.s-host_tool { --status: var(--k-finding); }
.s-deferred { --status: var(--muted); }
.s-open { --status: var(--k-fixed); }
.s-ruled { --status: var(--k-decision); }
.s-recorded { --status: var(--k-finding); }
.entry-meta { font: 400 0.8rem/1.4 var(--font-mono); color: var(--muted); }
.entry-summary { max-width: 70ch; }
.ba { display: grid; grid-template-columns: 1fr 1fr; gap: 0.75rem; }
.ba-cell { border-radius: var(--radius); padding: 0.75rem 0.9rem; display: grid; gap: 0.35rem; align-content: start; }
.ba-cell h5 { margin: 0; font: 600 0.75rem/1 var(--font-body); letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); }
.ba-before { background: var(--before); }
.ba-after { background: var(--kind-soft); }
.ba-after h5 { color: var(--kind); }
.ba-empty { background: transparent; border: 1px dashed var(--rule); color: var(--muted); font-style: italic; }
.ba-none { color: var(--muted); font-style: italic; font-size: 0.92rem; }
@media (max-width: 720px) { .ba { grid-template-columns: 1fr; } }
.why { display: grid; grid-template-columns: max-content 1fr; gap: 0.35rem 1rem; margin: 0; }
.why dt { font-weight: 600; }
.why dd { margin: 0; max-width: 70ch; }
@media (max-width: 480px) { .why { grid-template-columns: 1fr; } .why dd { margin-bottom: 0.4rem; } }
details.sources summary { cursor: pointer; font-size: 0.9rem; color: var(--muted); }
details.sources ul { margin: 0.5rem 0 0; padding-left: 1.1rem; display: grid; gap: 0.3rem; font-size: 0.9rem; }
.empty { padding: 1rem; border: 1px dashed var(--rule); border-radius: var(--radius); color: var(--muted); }
.table-wrap { overflow-x: auto; }
table { border-collapse: collapse; width: 100%; font-variant-numeric: tabular-nums; }
th, td { text-align: left; padding: 0.5rem 0.6rem; border-bottom: 1px solid var(--rule); vertical-align: top; }
th { font: 600 0.75rem/1.2 var(--font-body); letter-spacing: 0.06em; text-transform: uppercase; color: var(--muted); }
.decisions td:first-child, .decisions td:nth-child(2) { font-family: var(--font-mono); white-space: nowrap; }
.decisions ul { margin: 0; padding-left: 1rem; }
.left-out, .caveats, .limits, .sources-list { display: grid; gap: 0.45rem; padding-left: 1.1rem; margin: 0; max-width: 75ch; }
.callout { background: var(--surface); border: 1px solid var(--rule); border-radius: var(--radius); padding: 0.8rem 1rem; display: grid; gap: 0.35rem; }
.products { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 21rem), 1fr)); gap: 1.25rem; }
.product { background: var(--surface); border: 1px solid var(--rule); border-radius: var(--radius); padding: 1rem; display: grid; gap: 0.6rem; align-content: start; }
.product h3 { display: flex; gap: 0.5rem; align-items: baseline; }
.product td, .product th { padding: 0.4rem; }
.rank { font-family: var(--font-mono); color: var(--muted); width: 1.5rem; }
.slot-main { display: block; font-family: var(--font-mono); font-weight: 500; }
.slot-alt { display: block; font-size: 0.78rem; color: var(--muted); white-space: nowrap; }
.move { min-width: 7rem; }
.bar { display: block; height: 0.4rem; width: var(--w); background: var(--accent); border-radius: 2px; margin-bottom: 0.25rem; }
.num { font-family: var(--font-mono); font-size: 0.9rem; white-space: nowrap; }
.source { font-size: 0.9rem; color: var(--muted); }
.steps { list-style: none; margin: 0; padding: 0; display: grid; gap: 1rem; }
.step { display: flex; gap: 1rem; background: var(--surface); border: 1px solid var(--rule); border-radius: var(--radius); padding: 1rem 1.25rem; }
.step-n { flex: none; width: 2.25rem; height: 2.25rem; border-radius: 50%; display: grid; place-items: center; font: 700 1.1rem/1 var(--font-display); background: var(--ink); color: var(--surface); }
.step-body { display: grid; gap: 0.5rem; min-width: 0; }
.step-rule { font-weight: 600; max-width: 70ch; }
.step-why, .step-example { max-width: 70ch; }
.formula { margin: 0; font: 500 0.95rem/1.4 var(--font-mono); background: var(--before); padding: 0.6rem 0.8rem; border-radius: 4px; overflow-x: auto; white-space: pre; }
.calc { background: var(--surface); border: 1px solid var(--ink); border-radius: var(--radius); padding: 1.25rem; display: grid; gap: 0.9rem; }
.calc-note, .hint { color: var(--muted); font-size: 0.85rem; }
.calc-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 11rem), 1fr)); gap: 0.8rem 1rem; }
.field { display: grid; gap: 0.3rem; align-content: start; }
.field label { font-weight: 600; font-size: 0.9rem; }
.field select, .field input { font: 400 1rem/1.3 var(--font-body); padding: 0.5rem 0.6rem; border: 1px solid var(--rule); border-radius: 4px; background: var(--ground); color: var(--ink); width: 100%; }
.calc-out { border-radius: var(--radius); padding: 0.9rem 1rem; display: grid; gap: 0.4rem; background: var(--before); }
.calc-out[data-state="fit"] { background: var(--k-new-soft); }
.calc-out[data-state="fit"] p:nth-child(2) { color: var(--k-new); font-weight: 600; }
.calc-out[data-state="nofit"] { background: var(--k-fixed-soft); }
.calc-out[data-state="nofit"] p:nth-child(2) { color: var(--k-fixed); font-weight: 600; }
.colophon { margin-top: 4rem; padding-top: 1.25rem; border-top: 1px solid var(--rule); font-size: 0.85rem; color: var(--muted); display: grid; gap: 0.3rem; }
```

**6.2.3 Skeleton, exactly this, after the style**

```html
<div class="page">
  <header id="masthead" class="masthead"></header>
  <main>
    <section id="changes" class="part" aria-labelledby="changes-h">
      <p class="kicker">The week</p>
      <h2 id="changes-h">What changed this week</h2>
      <p id="changes-lede" class="lede"></p>
      <div id="strip" class="strip" role="group" aria-label="Entries by day"></div>
      <div id="filters" class="filters"></div>
      <div id="areas"></div>
      <p id="empty" class="empty" hidden>No entries match these filters. Choose All, or turn a kind back on.</p>
      <h3 class="sub">Decisions behind these entries</h3>
      <div class="table-wrap">
        <table id="decisions" class="decisions">
          <thead><tr><th scope="col">D</th><th scope="col">Taken</th><th scope="col">What was decided</th><th scope="col">Entries</th></tr></thead>
          <tbody></tbody>
        </table>
      </div>
      <h3 class="sub">Left out, and why</h3>
      <ul id="left-out" class="left-out"></ul>
    </section>
    <section id="slots" class="part" aria-labelledby="slots-h">
      <p class="kicker">The clock</p>
      <h2 id="slots-h">Best 15 slots per product</h2>
      <p id="slots-lede" class="lede"></p>
      <p id="slots-method" class="method"></p>
      <div id="slots-window" class="callout"></div>
      <div id="products" class="products"></div>
      <h3 class="sub">Read these before you use the tables</h3>
      <ul id="slots-caveats" class="caveats"></ul>
      <p id="slots-source" class="source"></p>
    </section>
    <section id="risk" class="part" aria-labelledby="risk-h">
      <p class="kicker">The risk</p>
      <h2 id="risk-h">Risk rules</h2>
      <p id="risk-intro" class="lede"></p>
      <ol id="steps" class="steps"></ol>
      <form id="calc" class="calc" novalidate>
        <h3>Check a trade</h3>
        <p class="calc-note">Uses the slot tables above. Nothing you type leaves this page.</p>
        <div class="calc-grid">
          <div class="field"><label for="calc-product">Product</label><select id="calc-product"></select></div>
          <div class="field"><label for="calc-slot">Slot</label><select id="calc-slot"></select></div>
          <div class="field"><label for="calc-stop">Stop, in points</label><input id="calc-stop" type="number" inputmode="decimal" min="0" step="0.1"></div>
          <div class="field"><label for="calc-equity">Account equity, $</label><input id="calc-equity" type="number" inputmode="decimal" min="0" step="1"></div>
          <div class="field"><label for="calc-headroom">MLL headroom, $</label><input id="calc-headroom" type="number" inputmode="decimal" min="0" step="1" aria-describedby="calc-headroom-hint"><p id="calc-headroom-hint" class="hint">Distance to the maximum loss limit</p></div>
        </div>
        <div id="calc-out" class="calc-out" aria-live="polite" data-state="incomplete"></div>
      </form>
      <h3 class="sub">Where the rules stop</h3>
      <ul id="risk-limits" class="limits"></ul>
      <h3 class="sub">Sources</h3>
      <ul id="risk-sources" class="sources-list"></ul>
    </section>
  </main>
  <footer id="colophon" class="colophon"></footer>
</div>
<script type="application/json" id="week-data">__WEEK_DATA__</script>
```

**6.2.4 Renderer script.** One `<script>` element, last in the file. Start it with this code,
exactly:

```js
"use strict";
const DATA = JSON.parse(document.getElementById("week-data").textContent);
const AREA_LABEL = { signals: "Signal generation", briefs: "Market briefs", episodes: "Episodes" };
const AREA_CHIP = { signals: "Signals", briefs: "Briefs", episodes: "Episodes" };
const KIND_LABEL = { new: "New", changed: "Changed", fixed: "Fixed", decision: "Decision", finding: "Finding" };
const STATUS_LABEL = {
  live: "Live in production", flag_off: "Shipped behind a flag, off", not_deployed: "Committed, not deployed",
  host_tool: "Host tool, not deployed by design", deferred: "Deferred", open: "Open", ruled: "Ruled", recorded: "Recorded",
};
const filterState = { area: "all", kinds: new Set(Object.keys(KIND_LABEL)) };

function h(tag, attrs, ...children) {
  const el = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs || {})) {
    if (value === null || value === undefined || value === false) continue;
    if (key === "class") el.className = value;
    else if (key === "text") el.textContent = value;
    else if (key.startsWith("on")) el.addEventListener(key.slice(2), value);
    else el.setAttribute(key, value === true ? "" : String(value));
  }
  for (const child of children.flat(Infinity)) {
    if (child === null || child === undefined || child === false) continue;
    el.append(child instanceof Node ? child : document.createTextNode(String(child)));
  }
  return el;
}

function inline(text) {
  return String(text).split("`").map((part, i) => (i % 2 ? h("code", {}, part) : part));
}

const plain = (text) => String(text).replaceAll("`", "");
const fmtPts = (v) => (Number.isInteger(v) ? String(v) : v.toFixed(1));
const floorCents = (v) => Math.floor(v * 100 + 1e-9) / 100;
const fmtUsd = (v) => "$" + v.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

function sizeTrade({ product, slotUtc, stop, equity, headroom }) {
  const entry = DATA.slots.products.find((p) => p.product === product);
  const row = entry && entry.rows.find((r) => r.utc === slotUtc);
  if (!row) return { state: "incomplete", lines: ["Pick a product and a slot."] };
  const move = row.median_move_pts;
  const lines = [`${product} at ${row.utc} UTC (${row.local} local, ${row.platform} MT5): the median move in the next hour is ${fmtPts(move)} points.`];
  if (!(stop > 0)) return { state: "incomplete", lines: [...lines, "Enter your stop in points to check it against that move."] };
  const share = Math.round((stop / move) * 100);
  if (stop >= move) {
    return { state: "nofit", lines: [...lines,
      `Does not fit. A ${stop}-point stop is ${share}% of the move this slot usually offers.`,
      "Skip the trade, or take it in a slot whose median move is larger than your stop. No size is worked out for a trade that fails step 2."] };
  }
  lines.push(`Fits. A ${stop}-point stop is ${share}% of the move this slot usually offers.`);
  if (!(equity > 0) || !(headroom > 0)) return { state: "fit", lines: [...lines, "Enter equity and MLL headroom to size the trade."] };
  const byHeadroom = floorCents(headroom / 30);
  const byEquity = floorCents(equity / 500);
  const risk = Math.min(byHeadroom, byEquity);
  return { state: "fit", lines: [...lines,
    `Risk per trade: ${fmtUsd(risk)}, the smaller of headroom ÷ 30 (${fmtUsd(byHeadroom)}) and equity ÷ 500 (${fmtUsd(byEquity)}).`,
    `Size the position so that a stop-out at ${stop} points loses no more than ${fmtUsd(risk)}.`] };
}

function applyFilters() {
  let shown = 0;
  for (const section of document.querySelectorAll("#areas section.area")) {
    let inSection = 0;
    for (const article of section.querySelectorAll("article.entry")) {
      const touches = article.dataset.touches.split(" ");
      const visible = (filterState.area === "all" || touches.includes(filterState.area))
        && filterState.kinds.has(article.dataset.kind);
      article.hidden = !visible;
      if (visible) inSection += 1;
    }
    section.hidden = inSection === 0;
    shown += inSection;
  }
  for (const b of document.querySelectorAll("[data-filter-area]")) {
    b.setAttribute("aria-pressed", String(b.dataset.filterArea === filterState.area));
  }
  for (const b of document.querySelectorAll("[data-filter-kind]")) {
    b.setAttribute("aria-pressed", String(filterState.kinds.has(b.dataset.filterKind)));
  }
  document.getElementById("empty").hidden = shown !== 0;
}

function revealEntry(entryId) {
  const article = document.getElementById(`entry-${entryId}`);
  if (!article) return;
  if (article.hidden) {
    filterState.area = "all";
    filterState.kinds = new Set(Object.keys(KIND_LABEL));
    applyFilters();
  }
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  article.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "start" });
  article.focus({ preventScroll: true });
}

function entryLink(e) {
  return h("a", { href: `#entry-${e.id}`, onclick: (ev) => { ev.preventDefault(); revealEntry(e.id); } }, plain(e.title));
}
```

Then write these functions. For each, the markup is given with `{field}` meaning the data value;
`inline(x)` means pass the value through `inline`. Build every element with `h`. Append into the
skeleton element named.

1. `renderMasthead()` into `#masthead`:
   `p.eyebrow` "BookSmart"; `h1` `{meta.title}`; `p.dateline` `{meta.dateline}`; `p.scope`
   inline(`{meta.scope_note}`); `nav.parts-nav` with `aria-label="Parts of this page"` holding three
   links: `a[href=#changes]` "What changed " + `span.count` `{entries.length}`; `a[href=#slots]`
   "Best 15 slots " + `span.count` "3 products"; `a[href=#risk]` "Risk rules " + `span.count`
   "3 steps". Also set `#changes-lede` to inline(`{meta.changes_lede}`).
2. `renderStrip()` into `#strip`: one `div.day` per UTC date from the date part of
   `window_start_utc` to the date part of `window_end_utc`, inclusive. In each: `span.day-label`
   with the date formatted by `new Date(date + "T00:00:00Z").toLocaleDateString("en-GB", { weekday:
   "short", day: "numeric", month: "short", timeZone: "UTC" })`; `div.day-dots` holding, for each
   entry whose `first_date` is that date, an `a` with `class="k-{kind}"`, `href="#entry-{id}"`,
   `title="{KIND_LABEL}: {plain(title)}"`, `aria-label` the same, and an `onclick` that calls
   `preventDefault()` then `revealEntry(id)`; then for each deploy whose `utc` starts with that date,
   `span.deploy` with text `Deploy {utc characters 11 to 16}Z` and `title="{commit} {label}"`.
3. `renderFilters()` into `#filters`: first `div.filter-group` with `role="group"`,
   `aria-label="Area"`: `span.filter-label` "Area", then `button.chip` (type `button`) for `all`
   ("All") and each key of `AREA_CHIP`, with `data-filter-area` set to the key and an `onclick` that
   sets `filterState.area` and calls `applyFilters()`. Second group, `aria-label="Kind"`:
   `span.filter-label` "Kind", then for each key of `KIND_LABEL` a `button` with
   `class="chip kind k-{kind}"`, type `button`, `data-filter-kind`, children `span.chip-dot`, the
   label, and `span.count` with the number of entries of that kind; `disabled` when that number is
   0; `onclick` toggles the kind in `filterState.kinds` and calls `applyFilters()`.
4. `renderAreas()` into `#areas`: for each key of `AREA_LABEL` that has entries, a
   `section.area` with `id="area-{key}"` and `aria-labelledby="area-{key}-h"`, holding `h3` with
   `id="area-{key}-h"`, text `{AREA_LABEL}` and `span.count` `{n}`, then that area's entries sorted
   by `first_date` then `title`, each rendered by `renderEntry(e)`.
5. `renderEntry(e)` returns `article` with `class="entry k-{kind}"`, `id="entry-{id}"`,
   `data-area`, `data-touches="{touches joined by one space}"`, `data-kind`, `tabindex="-1"`,
   holding in order:
   - `header.entry-head`: `span.pill` `{KIND_LABEL}`; `h4.entry-title` inline(`{title}`);
     `span.status.s-{status}` holding `span.status-dot` and `{STATUS_LABEL}`.
   - `p.entry-meta`: the parts `{first_date}`, the D numbers joined by ", " (skip if none), and
     "1 commit" or "{n} commits" (skip if none), joined by " · ".
   - `p.entry-summary` inline(`{summary}`).
   - If `before` and `after` are both null: `p.ba-none` with "No code changed: this is a decision."
     for kind `decision` and "No code changed: this is a finding." for kind `finding`.
     Otherwise `div.ba` with two cells. Before: if `before` is null, `div.ba-cell.ba-before.ba-empty`
     holding `h5` "Before" and `p` "Did not exist before this week."; else `div.ba-cell.ba-before`
     with `h5` "Before" and `p` inline(`{before}`). After: `div.ba-cell.ba-after` with `h5` "After"
     and `p` inline(`{after}`).
   - `dl.why`: if `decision` is not null, `dt` "Decision" and `dd` inline(`{decision}`); always `dt`
     "Why" and `dd` inline(`{why}`).
   - `details.sources` holding `summary` "Commits and sources ({commits.length + evidence.length})"
     and `ul` with one `li` per commit (`code` `{sha}`, then " {date} {subject}") and one `li` per
     evidence string (inline). Skip the whole `details` when both lists are empty.
6. `renderDecisions()` into `#decisions tbody`: one `tr` per decision, sorted by `d`: `td` `{d}`,
   `td` `{date}`, `td` inline(`{gist}`), `td` holding `ul` with one `li` per entry id, each
   `entryLink(entry)`.
7. `renderLeftOut()` into `#left-out`: one `li` per item: `strong` inline(`{topic}`), ": ",
   inline(`{reason}`), " ", `span.count` "({d_numbers joined by ", "})" (skip the span if empty).
8. `renderSlots()`: `#slots-lede` inline(`{slots.lede}`); `#slots-method` inline(`{slots.method}`);
   `#slots-window` holds `span.kicker` "Where the busy hours are" and `p` inline(`{slots.window}`).
   Into `#products`, for each product a `section.product` with `aria-labelledby="p-{product}"`:
   `h3` with `id="p-{product}"`, text `{name}` and `span.count` `{product}`; then `div.table-wrap`
   holding a `table` with a `thead` row of `th scope=col`: "#", "Slot", "Median move, next hour",
   "× typical", "25bp days"; and a `tbody` with one `tr` per row: `td.rank` `{rank}`; `td` holding
   `span.slot-main` "{local} local" and `span.slot-alt` "{utc} UTC · {platform} MT5"; `td.move`
   holding `span.bar` (set `style.setProperty("--w", (move / largest move of this product * 100) +
   "%")`) and `span.num` "{fmtPts(move)} pts"; `td.num` "{multiple.toFixed(2)}×"; `td.num`
   "{hit_25bp_pct}%". Into `#slots-caveats`, one `li` per caveat, inline. Into `#slots-source`:
   "Source: ", then `a` with `href` `{source.url}` and text `{source.text}`.
9. `renderRisk()`: `#risk-intro` inline(`{risk.intro}`). Into `#steps`, one `li.step` per step:
   `span.step-n` with `aria-hidden="true"` and `{n}`; `div.step-body` holding `h3` `{name}`,
   `p.step-rule` inline(`{rule}`), `p.step-why` inline(`{why}`), `pre.formula` `{formula}` (skip if
   null), `p.step-example` holding `strong` "Example. " and inline(`{example}`) (skip if null). Into
   `#risk-limits`, one `li` per limit, inline. Into `#risk-sources`, one `li` per source: an `a`
   (`href` url, text `{text}` with backticks removed) when `url` is not null, else inline(`{text}`).
10. `setupCalculator()`, exactly this:

```js
function setupCalculator() {
  const product = document.getElementById("calc-product");
  const slot = document.getElementById("calc-slot");
  const stop = document.getElementById("calc-stop");
  const equity = document.getElementById("calc-equity");
  const headroom = document.getElementById("calc-headroom");
  const out = document.getElementById("calc-out");
  const d = DATA.risk.calculator_defaults;
  for (const p of DATA.slots.products) product.append(h("option", { value: p.product }, `${p.name} (${p.product})`));
  function fillSlots(keep) {
    const rows = DATA.slots.products.find((p) => p.product === product.value).rows;
    slot.replaceChildren(...rows.map((r) => h("option", { value: r.utc }, `${r.utc} UTC (${r.local} local), rank ${r.rank}`)));
    slot.value = rows.some((r) => r.utc === keep) ? keep : rows[0].utc;
  }
  function update() {
    const result = sizeTrade({
      product: product.value, slotUtc: slot.value, stop: parseFloat(stop.value),
      equity: parseFloat(equity.value), headroom: parseFloat(headroom.value),
    });
    out.dataset.state = result.state;
    out.replaceChildren(...result.lines.map((line) => h("p", {}, line)));
  }
  product.value = d.product;
  fillSlots(d.slot_utc);
  stop.value = d.stop_pts;
  equity.value = d.equity;
  headroom.value = d.headroom;
  product.addEventListener("change", () => { fillSlots(slot.value); update(); });
  slot.addEventListener("change", update);
  for (const field of [stop, equity, headroom]) field.addEventListener("input", update);
  document.getElementById("calc").addEventListener("submit", (ev) => ev.preventDefault());
  update();
}
```

11. `renderColophon()` into `#colophon`: `p` "Built from commit " + `code` `{built_at_commit}` +
    " at {generated_utc}."; `p` "Every commit and D number on this page resolved in the repository
    when the page was built."; `p` "Slot figures: " + `a` (`href` `{slots.source.url}`, text
    `{slots.source.text}`) + ".".

End the script with exactly:

```js
renderMasthead();
renderStrip();
renderFilters();
renderAreas();
renderDecisions();
renderLeftOut();
renderSlots();
renderRisk();
setupCalculator();
renderColophon();
applyFilters();
```

### 6.3 `check.py`

Usage: `python tasks/signal-week-37/check.py DATA_JSON [PAGE_HTML]`. Standard library only. Constants:
`REPO = Path(__file__).resolve().parents[2]`, `INVENTORY = REPO / "docs" / "work-inventory.md"`.

Every problem is one string `"{where}: {message}"`. `main` collects all problems from both checks,
prints each as `check: {problem}`, then `check: {k} problem(s)`, and exits 1. With no problems it
prints `check: ok, {n} entries, {m} decisions, page ok` (or `page not checked` when no page was
given) and exits 0. With the wrong number of arguments it prints `usage: python check.py DATA_JSON
[PAGE_HTML]` and exits 2. Where a rule needs a value that is missing or of the wrong type, report
`{where}: missing or wrong type: {field}` and skip that entry's remaining rules rather than raising.

Use these helpers, exactly:

```python
def git_commits(shas: set[str]) -> dict[str, tuple[str, str]]:
    """Map each sha that names a commit to (date %cs, subject %s)."""
    if not shas:
        return {}
    ordered = sorted(shas)
    batch = subprocess.run(
        ["git", "cat-file", "--batch-check"], cwd=REPO, capture_output=True, text=True,
        input="".join(f"{sha}^{{commit}}\n" for sha in ordered), encoding="utf-8", check=True,
    )
    full = {}
    for sha, line in zip(ordered, batch.stdout.splitlines(), strict=True):
        parts = line.split()
        if len(parts) == 3 and parts[1] == "commit":
            full[sha] = parts[0]
    if not full:
        return {}
    log = subprocess.run(
        ["git", "log", "--no-walk=unsorted", "--format=%H%x09%cs%x09%s", *full.values()],
        cwd=REPO, capture_output=True, text=True, encoding="utf-8", check=True,
    )
    by_full = {}
    for line in log.stdout.splitlines():
        long_sha, date, subject = line.split("\t", 2)
        by_full[long_sha] = (date, subject)
    return {sha: by_full[long_sha] for sha, long_sha in full.items()}


def inventory_ids() -> set[str]:
    text = INVENTORY.read_text(encoding="utf-8")
    return set(re.findall(r"^\| \*\*(D\d{3,})\*\* \|", text, flags=re.MULTILINE))


def words(text: str) -> int:
    return len(text.split())
```

**Data rules.** Implement every rule in §3. Collect all shas from `meta.built_at_commit`,
`deploys[].commit` and `entries[].commits[].sha` first, call `git_commits` once, then check. These
messages must appear exactly as written, because `mutants.py` looks for them (`{x}` is filled in):

| rule | where | message |
| --- | --- | --- |
| top-level keys | `data` | `top-level keys must be exactly meta, deploys, entries, decisions, out_of_scope, slots, risk` |
| a sha that is not a commit | the field path, for example `entries[0] sample-floor commits[0]` | `{sha} is not a commit` |
| commit date differs | same | `date {given} but git says {actual}` |
| commit subject differs | same | `subject differs from git: {actual}` |
| a D number with no row | the field path | `{d} is not in docs/work-inventory.md` |
| `new` with `before` set or `after` null | `entries[{i}] {id}` | `kind new needs before null and after set` |
| `changed` or `fixed` missing a side | same | `kind {kind} needs before and after set` |
| `decision` or `finding` with one side only | same | `kind {kind} needs before and after both null or both set` |
| wrong status for the kind | same | `status {status} is not allowed for kind {kind}` |
| code kind with no commit | same | `kind {kind} needs at least one commit` |
| decision with no D number | same | `kind decision needs at least one D number` |
| too many words | the field path | `{field} has {n} words, limit {limit}` |
| title too long | same | `title has {n} characters, limit 90` |
| entry D number with no decision row listing it | `entries[{i}] {id}` | `{d} has no decision row listing this entry` |
| decision lists an entry without that D | `decisions[{i}] {d}` | `entry {entry_id} does not cite {d}` |
| out-of-scope D number used elsewhere | `out_of_scope[{i}]` | `{d} also appears in an entry or decision` |
| slot at 20:30 | `slots.products[{p}] rows[{r}]` | `20:30 is excluded (CME break)` |
| local or platform wrong | same | `local must be utc+2 and platform utc+3` |
| moves not non-increasing | same | `median_move_pts rises from the previous row` |
| en dash in a string | the JSON path of the string | `en dash (U+2013)` |
| ` -- ` in a string | same | `double hyphen` |

Other rules use a short message of your own that names the field and what was expected.

**Page rules**, run only when a page path is given. Read it as UTF-8.

1. `<title>` appears within the first 8,192 characters; else `page: <title> must be in the first 8KB`.
2. None of `<!doctype`, `<html`, `<head`, `<body` (case-insensitive); else `page: must not contain {tag}`.
3. Exactly one `<script type="application/json" id="week-data">`; else
   `page: expected one week-data script, found {n}`. Extract its text up to the next `</script>` and
   `json.loads` it; if it differs from the data, `page: embedded data differs from {data path}`.
4. Remove that whole script element from the text, then on the rest: each of `fetch(`,
   `XMLHttpRequest`, `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`,
   `localStorage`, `sessionStorage` gives `page: must not use {name}`; `re.search(r"<script[^>]*\bsrc=",
   rest, re.IGNORECASE)` gives `page: no external scripts`; every match of
   `r"https?://[^\s\"'<>)]+"` must start with `https://fonts.googleapis.com` or
   `https://fonts.gstatic.com`, else `page: URL not allowed: {url}`.
5. Each of `@media (prefers-color-scheme: dark)`, `:root:not([data-theme="light"])` and
   `:root[data-theme="dark"]` is present; else `page: missing theme selector {s}`.
6. Each of these ids appears as `id="{name}"`: `masthead`, `changes`, `strip`, `filters`, `areas`,
   `empty`, `decisions`, `left-out`, `slots`, `products`, `risk`, `steps`, `calc-product`,
   `calc-slot`, `calc-stop`, `calc-equity`, `calc-headroom`, `calc-out`, `colophon`, `week-data`;
   else `page: missing id {name}`.
7. Neither `__PAGE_TITLE__` nor `__WEEK_DATA__` remains; else `page: placeholder left: {token}`.
8. No en dash anywhere in the page; else `page: en dash (U+2013)`.
9. If `shutil.which("node")` finds node: take the text of the last `<script>` element whose opening
   tag is exactly `<script>`, write it to a temporary `.js` file, run `node --check` on it with a
   20-second timeout, and on a non-zero exit report `page: renderer fails node --check: {first line
   of stderr}`. If node is missing, print `check: node not found, renderer syntax not checked` and
   carry on.
10. The slot table leads with the local time: the page contains `h("span", { class: "slot-main" },
    `${r.local} local`)`; else `page: slot table must lead with local time`.

### 6.4 `mutants.py`

Usage: `python tasks/signal-week-37/mutants.py`. Standard library only. It proves each rule above
fails for its own reason.

1. Make a temporary directory. Run `build.py sample-data.json <tmp>/sample.html` with
   `sys.executable`. Then run `check.py sample-data.json <tmp>/sample.html`. This is the baseline: it
   must exit 0 and its stdout must contain `check: ok,`. If not, print `mutants: baseline failed`,
   the checker's output, and exit 1.
2. Apply each mutant below to a fresh deep copy of the sample (for data mutants) or to the built
   page text (for page mutants). Find entries by `id`, never by position. Write a data mutant to
   `<tmp>/m.json` and run `check.py <tmp>/m.json` with no page. Write a page mutant to `<tmp>/m.html`
   and run `check.py sample-data.json <tmp>/m.html`. Every subprocess gets `timeout=25`,
   `capture_output=True`, `text=True`, `encoding="utf-8"`.
3. A mutant is killed when the exit code is 1 and the expected text is in stdout. Print
   `mutants: {name}: killed` or `mutants: {name}: SURVIVED (exit {code})` followed by the stdout.
4. Finish with `mutants: {k} of {n} killed`; exit 0 only when all are killed.

| name | kind | change | expected text |
| --- | --- | --- | --- |
| `bad-sha` | data | entry `sample-floor`: `commits[0].sha = "deadbeef"` | `deadbeef is not a commit` |
| `new-with-before` | data | entry `sample-narration`: `before = "Something existed."` | `kind new needs before null and after set` |
| `unknown-d` | data | entry `sample-cash-calendar`: `d_numbers = ["D999"]`; the decision with `d == "D562"` gets `d = "D999"` | `D999 is not in docs/work-inventory.md` |
| `decision-live` | data | entry `sample-cash-calendar`: `status = "live"` | `status live is not allowed for kind decision` |
| `en-dash` | data | entry `sample-floor`: `title = title + " \u2013 x"` | `en dash (U+2013)` |
| `slot-2030` | data | product `GC` row with `rank == 10`: `utc = "20:30"`, `local = "22:30"`, `platform = "23:30"` | `20:30 is excluded (CME break)` |
| `page-fetch` | page | replace the first `</style>` with `</style>\n<script>fetch("x")</script>` | `page: must not use fetch(` |
| `page-no-dark` | page | remove every `@media (prefers-color-scheme: dark)` | `page: missing theme selector @media (prefers-color-scheme: dark)` |
| `slot-utc-primary` | page | restore the UTC-primary Slot line (`span.slot-utc`) | `page: slot table must lead with local time` |

### 6.5 Verification, in this order, from the worktree root

Each of these runs in a few seconds. Run them one at a time and read the output.

1. `python tasks/signal-week-37/build.py tasks/signal-week-37/sample-data.json tasks/signal-week-37/sample.html`
   prints `build: wrote ...`.
2. `python tasks/signal-week-37/check.py tasks/signal-week-37/sample-data.json tasks/signal-week-37/sample.html`
   prints `check: ok, 5 entries, 3 decisions, page ok`.
3. `python tasks/signal-week-37/mutants.py` prints `mutants: 9 of 9 killed`.
4. `python -m ruff check --no-cache tasks/signal-week-37` prints `All checks passed!`.
5. `node --check` is already run by step 2. Do not open a browser.

If step 2 reports a problem in the sample data, re-read the rule in §3. If your code matches §3 and
the data still fails, stop and report the message; do not change either. Do not commit
`sample.html`. Then commit as §6.0 says and report: the four file sizes, the output of steps 2 to 4,
and the commit sha.

## 7. Research-leg prompt (Step A)

Pass this with `<AREA>`, `<AREA_LABEL>`, `<ITEMS>` and `<A0>` filled in.

> You are writing the <AREA_LABEL> part of a page that shows the operator of BookSmart, a trading
> platform, what changed from 2026-09-07 to 2026-09-14. Work in
> `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal` on `main`. Read `AGENTS.md` first. Other
> sessions share this tree: do not edit, stage or commit anything. Write exactly one file,
> `tasks/signal-week-37/parts/<AREA>.json`.
>
> The file is `{"entries": [...], "decisions": [...], "out_of_scope": [...], "notes": [...]}`. The
> entry, decision and out-of-scope shapes and every rule are in
> `tasks/signal-week-37-artifact-2026-09-14.md` §3; read it and follow it exactly. Every entry has
> `area` "<AREA>". `notes` is a list of strings for anything you could not place or verify.
>
> Your starting list is below. It is provisional: confirm each item's dates, commits and D numbers,
> drop what is not in the window or not in your area (say so in `notes`), and add anything in your
> area you find in the window (`git log --since=2026-09-07T00:00:00Z --format='%h %cs %s'` over the
> paths you identify). An item another area owns goes in `notes`, not in your entries.
>
> <ITEMS>
>
> How to write each entry:
> - Read the D row in `docs/work-inventory.md`: Grep for `^\| \*\*Dnnn\*\* \|` to get its line, then
>   Read with that offset and a limit of 1 to 3 lines. Rows are large; never read more than 3 at once.
> - Read each commit: `git show --stat <sha>`, then the hunks that matter. For **before**, read the
>   code at the parent (`git show <sha>^:<path>`); for **after**, at the commit. Describe behaviour a
>   trader would notice, not code structure.
> - Copy `date` and `subject` for each commit from `git log --no-walk=unsorted --format='%h %cs %s'
>   <sha>`, verbatim.
> - **decision** is what was chosen; **why** is the reason given in the D row or the task file,
>   in your words, with any hedge it carries. Do not invent a reason. If none is recorded, say so in
>   `why` ("No reason is recorded; the commit says ...") and add a note.
> - `evidence` lists the files you relied on, as `path:line` in backticks.
> - Status: use these deploy facts: <A0>. An entry is `live` when all its commits are ancestors of
>   the deployed commit (`git merge-base --is-ancestor <sha> <deployed>` exits 0) and the code runs in
>   the product containers; `flag_off` when it is live but behind a flag that is off; `not_deployed`
>   when a commit is not an ancestor; `host_tool` for a script run on the host rather than in a
>   container. Decisions: `deferred`, `open` or `ruled` as the D row says. Findings: `recorded` or
>   `open`.
> - Plain English for a reader whose English is a third language. No en dash and no ` -- `. Code
>   names in backticks. Respect the word limits in §3.
>
> Before you finish, run `python -c "import json; json.load(open('tasks/signal-week-37/parts/<AREA>.json', encoding='utf-8'))"`
> and fix any error. Reply with the number of entries, decisions and notes, and the notes themselves.

## 7a. Research legs on GLM (D13)

Worktree: `git worktree add --detach ..\bst-week37-research <sha of the commit adding this section>`.
Dispatch one leg per area, from PowerShell, in the background:
`cline -c "C:\Users\Tatenda Bwerinofa\Projects\bst-week37-research" -m z-ai/glm-5.3-flash --thinking
xhigh --auto-approve true "<line>"`, where `<line>` is:

`Read tasks/signal-week-37-artifact-2026-09-14.md sections 3, 7, 7a and 8, then do the section 7 task
for AREA=<area> with the section 7a changes. Write only tasks/signal-week-37/parts/<area>.json.`

Changes to the §7 prompt for these legs:

1. Your working directory is the worktree, not the main tree. Read files there. Some `docs/` files
   are not tracked and may be missing; if a file you need is missing, say so in `notes`.
2. Do not run `git add`, `git commit`, `git stash`, `git checkout` or `git reset`. Write one file.
3. `<ITEMS>` is your area's paragraph of §8.
4. **Status.** You cannot see the running containers. For `new`, `changed` and `fixed`, write
   `host_tool` if the change is a script run on the host, otherwise `not_deployed`. For each such
   entry that is not `host_tool`, add one note: `status <id>: runs in the product containers`, or
   `status <id>: behind flag <name>, default <value>`. For `decision` and `finding`, use the §7 rule.
5. Every command must finish in under 30 seconds. `git log` over a path, `git show` of one commit and
   one `Grep` are all fine; do not run the test suite.
6. When done, run the §7 JSON check and reply as §7 says.

The window end is 2026-09-14T23:59:59Z. Commits that land on `main` after the worktree's sha are
mine to add in Step C: `git log --format='%h %cs %s' <worktree sha>..main` over the areas' paths.

## 8. Provisional inventory

**Signals** (`signals`): the min-t1 floor, D548 (a7225054, 4db1a4e6, f0f24a5a, ca2d043d, 302f3fd0),
fixed; the rung multiple on the card (eccf763f), new; first-loop re-emission withheld, D517 and D556,
new; a complete ladder closed on rehydrate, D525 (be696087), fixed; the scorer learns CLOSED, D526,
fixed; the enforce divergence logger, D558, new; D544 and D545, deferred; D552, open; D541, open;
D543 and `oi_coverage` (a5d0318a); D528, ClaudeProvider; D547, deferred.

**Briefs** (`briefs`): holiday calendar closures and early closes (e450aa6c, 69bf6aec, 7aa48847;
D554); calendar facts in the mech inputs (27c43950, 8f3e1021), new; digest fact lines (b0fe5b41),
new; a midnight settle and a stale front withheld (8344f525), fixed; D562, decision; the narrative
validator (142d3c50, 6430b971), new; the narrated brief behind a flag (465f70f0, 3da49b45); D539,
deferred; D550.

**Episodes** (`episodes`): D565, D566, e9e0d761, e3a161b8, c9ec70be and eb219191, a2d014e6; D567
(schedule-aware completeness for the weekly scoring scripts): decide whether it belongs, as a
`host_tool` fix if it has landed on `main`, otherwise in `notes`.

**Left out** (written in Step C): heatmap and chart work, D524, D529, D531 to D535, D537, D538,
D540, D542, D546, D549, D553, D555, D557, D560, D561; D536 (trade journal zone); D530 (Vale line
numbers); D563 (autoheal alert); D564 (contract freeze); D559; D568 (scoring page title date).
