# BREAK_ACCEPT stops voting in the bias ledger

## STATUS

- **STATUS:** 🔴 **D581 IS LIVE, AND NOBODY DECIDED IT.** It went out at 2026-09-23T09:48:25Z,
  when the narrative task deployed from `7d3fe6ae` (`tasks/narrative-guidance-2026-09-23.md:87`),
  and `git merge-base --is-ancestor d138f098 7d3fe6ae` exits 0. That is the hazard OPEN names
  below: the next deploy for any unrelated reason ships (b). Measured 2026-09-23T20:12:44Z inside
  all three product containers, each created 09:48:25Z: `LedgerConfig()` reads
  `file_break_accept False`, `fade_promoted_break_accept True` and `weight_break_accept 0.1`. No
  file under `config/` names either key, and `EpisodesTemplate.file_break_accept` is `None`
  (`products/templates.py:257`), so the dataclass default governs (mechanism). Production
  therefore runs arm (b), which scored -0.30 T3 (z -3.0) against (a)'s -0.01.
  **C1 and Q1 were answered on 2026-09-25: the operator went with my recommendations (D298), C1
  (a) and Q1 no** (`tasks/operator-rulings.md`, 2026-09-25). (a) is a code change rather than a
  hold: `file_break_accept` defaults back to `True` in `ledger.py`, C4's shipped-default arm
  inverts in the same commit, and a rebuild ships it. That is `src/`, so it waits for a go in
  words, after the replay in NEXT. **The go came on 2026-09-26** (`tasks/operator-rulings.md`),
  and the work now runs from `tasks/ledger-filing-2026-09-26.md`. 🟠 **The ledger filing-direction fix ships with (a) if one
  replay scores the pair at or above (a) alone, and otherwise comes back to the operator.** The
  defect was found 2026-09-23: `BiasLedger.filing_side` files a confirmed FLOW_ABSORPTION for the absorbed side and
  a RESOLVED_HOLD for the trend it held against, so every replay figure in this file was measured
  with that defect in place. The fix is written and not applied
  (`tasks/tower-autodesk-2026-09-23.md` 2.11 row 19), and one replay can score both (2.10 row 0).
  **Until 2026-09-23 this line read:** merged at `d138f098` with all five contract checks met; the
  close council returned BLOCK on two findings that are defects in the evidence rather than in the
  code (C1, C3); C3, C4, C6 and C7 applied; C5 deferred with a trigger; C1 and Q1 the operator's,
  with the deploy held until they answered (D589); and, once the options were scored, my
  recommendation (a), which reverses the one the operator took at the top of this task.
- **LAST UPDATED:** 2026-09-26, the go given and row 1's plan dispatched; before that 2026-09-25, C1
  and Q1 answered with my recommendations (D298).
- **DONE:**
  - Operator ruling recorded, `b02521e5` (`tasks/operator-rulings.md`).
  - D581 and D582 allocated and recorded, `5fe0709f` (`docs/work-inventory.md`).
  - This plan written and its contract frozen, `c6b91cb8`.
  - Worktree `C:/Users/Tatenda Bwerinofa/Projects/booksmart-ba-vote` created on branch
    `ba-vote-off` at `c6b91cb8`. Baseline there is 113 passed in 2.35 s over the two test files,
    7 s wall, so the implementer's verification command fits Cline's 30 s kill.
  - D585 allocated and recorded, `05f0f72c`; the contract amended to release one line of
    `scripts/score_ledger_output.py`, `0af69252`.
  - **Leg R1 returned, exit 0, and its red was verified here rather than taken on report.**
    `PYTHONPATH=src python -m pytest tests/episodes/test_ledger.py
    tests/episodes/test_ledger_config.py -q` gives **17 failed, 109 passed in 3.21 s**. All ten
    rows of the Expected red table matched, including the two controls passing. The arithmetic
    closes: 113 baseline plus 13 new ids is 126, and 126 minus 17 is 109. The diff was read before
    committing and every edit to an existing test is a constructor call, so nothing under D497
    counts as change-detector evidence. Ruff clean on both files with `--no-cache`.
  - **The red commit, alone: `bf91242f`.** Contract check 1 is met for the red half.
  - **The baseline replay, the before-side of contract check 5.** Run on the UNCHANGED tree so the
    parity check is a before-and-after over the same data rather than a comparison against ledger
    8.62's ten-day-old rows: `PYTHONPATH=src python scripts/score_ledger_output.py --since
    2026-08-25 --horizons 15,60`, from the main tree at `0af69252`, output at
    `<scratchpad>/parity-before.txt` with stderr beside it. Exit 0. The four numbers the green
    tree must reproduce, and they are the whole of check 5:

    | regime | anchors | conviction met | emit | 60 min, with-side, all emits |
    |---|---|---|---|---|
    | `shipped` | 4971 | 848 | 560 | -0.42 T3 (z -5.8) on 506 scored |
    | `ba_off` | 4971 | 544 | 324 | -0.30 T3 (z -3.0) on 288 scored |

    Two things fall out of it for free. **The 8.62 finding replicates on a wider window**: that
    section read `shipped` -0.41 (z -5.1) and `ba_off` -0.28 (z -2.7) on 2026-09-12, against
    -0.42 and -0.30 here over ten more days, so premises 1 to 3 are not resting on one run. And
    **M7 stops being an argument and becomes a number**: without D585's line the green tree's
    `shipped` row reads `emit 324` and `-0.30`, which is `ba_off`'s row exactly, so the mutant is
    checked by running the script rather than by reasoning about it. `ba_flip` at 4969 anchors
    against 4971 is the cadence difference premise 10 predicts, measured here rather than
    asserted.
  - **Leg G1 returned, and its source diff was read here before the report was trusted.** It was
    GLM 5.3 Flash through Cline at xhigh, dispatched as
  `cline -c "C:/Users/Tatenda Bwerinofa/Projects/booksmart-ba-vote" -m z-ai/glm-5.3-flash
  --thinking xhigh --auto-approve true "Read BRIEF-G1.md ..."`. The four facts a resume cannot
  re-derive:
  - **Brief and report path:** `C:/Users/Tatenda Bwerinofa/Projects/booksmart-ba-vote/BRIEF-G1.md`.
    The leg returns its report to the dispatcher's context, not to a file.
  - **Commit it is reading:** `bf91242f`, the red, checked out in that worktree. Any line number
    it cites resolves with `git show bf91242f:<path>`, not against this tree, and the two test
    files have moved since `c6b91cb8`.
  - **Scope it was given:** `src/booksmart/episodes/ledger.py`,
    `src/booksmart/products/templates.py` and `scripts/score_ledger_output.py`, five edits, source
    only, no test file, no `git`.
  - **The command that shows whether it left anything behind:**
    `git -C "C:/Users/Tatenda Bwerinofa/Projects/booksmart-ba-vote" status --porcelain`.
  - **The green, committed alone: `76bbc7f6`.** Three source files, 19 insertions, 4 deletions,
    exactly the scope the brief gave and no test file touched. `PYTHONPATH=src python -m pytest
    tests/episodes tests/scripts/test_score_ledger_output.py -q` gives **456 passed in 4.95 s**,
    which is contract check 2. `python -m ruff check --no-cache src scripts tests` passes.
  - **The mutation matrix, run mechanically rather than by hand**, driver at
    `<scratchpad>/mutate.py`. It refuses to mutate unless the exact pre-image appears exactly once,
    restores with `git checkout --` after each mutant and asserts the tree is clean, so a torn read
    cannot be mutated silently. **Six killed: M1, M2, M3, M5, M6, M7.**
  - ⚠️ **M3 SURVIVED its first pass, and the plan predicted it killed.** The guard returning `0.0`
    instead of `None` moves no score, so every assertion written against conviction or emission
    passes either way; `observe` still appends the contribution to the case and to the pending
    list, and `changelog` prints the pending list. The mutant therefore ships a human-readable
    line naming an episode the ledger was told to ignore, and with the D565 fade on it names it
    under the opposite side. Killed by a new test asserting through the changelog,
    `test_a_silenced_break_accept_never_reaches_the_changelog`, committed alone at `64e04ded`.
    It asserts the absence plus the line's presence and its decay term, so a `None` cannot pass
    the absence check vacuously. M1 fails it too, which is its red evidence: the mutant restores
    the pre-guard behaviour. Scoped suite is now **457 passed**.
  - **M4 is equivalent, re-derived rather than waved off.** Moving the guard below the EXPIRED
    check is unobservable: both are pure predicates over the same immutable event, both branches
    return the identical `None` with no side effect, and the full product of
    {BREAK_ACCEPT, other} x {EXPIRED, other} x {filing on, off} returns the same value under both
    orders. Unkillable by construction, and correctly so.
  - **Contract check 3, both halves, on the branch at `74bc6e3f`.** Full suite **8262 passed, 1
    skipped, 26 deselected in 273.16 s, zero failures**, against the main-tree baseline of 4 failed,
    8242 passed, whose four failures are the other session's in-flight candlestick work in
    `tests/ai/` and are absent from the branch because it predates them.
    `python -m ruff check --no-cache src scripts tests` returns `All checks passed!`, exit 0, on a
    tree `git status` reports clean over `src tests scripts`.
  - **The vacuity audit, measured rather than grepped.** `<scratchpad>/flagsweep.py` runs the whole
    suite twice, green and with M2 applied, so any test whose outcome depends on the flag shows up
    as a difference. **Exactly 7 of 8,262 are flag-dependent and all 7 are this task's own guard
    arms** (five in `test_ledger.py`, two in `test_ledger_config.py`). Nothing elsewhere in the
    suite was quietly using BREAK_ACCEPT as a fixture and has stopped exercising what it names.
    The driver restores in a `finally` and the tree came back clean.
  - **Merged to main, `d138f098`**, 8 files, 189 insertions, 18 deletions, no conflicts. Checked
    both directions before merging: main had moved **39 commits** since the `c6b91cb8` base and
    **none of them touches any of the 8 files**, and the working tree was clean over those 8.
  - **Contract check 5 is MET, from the main tree after the merge.** `PYTHONPATH=src python
    scripts/score_ledger_output.py --since 2026-08-25 --horizons 15,60`, exit 0, output at
    `<scratchpad>/parity-after.txt`.

    | regime | anchors | conviction met | emit | 60 min, with-side, all emits |
    |---|---|---|---|---|
    | `shipped` before | 4971 | 848 | 560 | -0.42 T3 (z -5.8) on 506 |
    | `shipped` after | 5007 | **848** | **560** | **-0.42 T3 (z -5.8) on 506** |
    | `ba_off` before | 4971 | 544 | 324 | -0.30 T3 (z -3.0) on 288 |
    | `ba_off` after | 5007 | **544** | **324** | **-0.30 T3 (z -3.0) on 288** |

    Every scored figure reproduces to the digit, including the whole `ALL` row of the 60-minute
    table (506, 2.75, 2.86, -0.11, z -3.0, 37%, -0.27, +0.16, flat). ⚠️ **The anchor count is NOT a
    miss and the reason is measured, not assumed.** `--since` takes no `--until`, so the window
    grows with the tape, and the two runs are 4 h 49 m apart: the script read **4983 episodes
    before and 5019 after**, and **every one of the eight arms moved by exactly +36**, both the
    4971 group and the 4969 group. A constant shift across all eight arms is the signature of new
    input rows. A code change on the shipped path would have moved `conviction met` or `emit`, and
    `ba_off` cannot be touched by the guard at all because `score_ledger_output.py:82` drops the
    event upstream of the ledger. 🔑 **The arms that DID move are all and only the `ba_flip*` ones**
    (`ba_flip` 532 to 535, `ba_flip_promoted` 592 to 595, `ba_flip_la_half` 208 to 209), which is
    where fresh BREAK_ACCEPT rows land when the fade is off; the non-flip arms `la_off` and
    `la_half` are unchanged. ⚠️ **A raw `diff` of the two files is the wrong instrument and was
    tried first**: the priors line prints a timestamp and now prints `file_break_accept`, so it
    differs by construction. Check 5 is the four numbers.
  - **The post-merge gates on main, both green.** `PYTHONPATH=src python -m pytest tests -q` gives
    **8262 passed, 1 skipped, 26 deselected in 264.58 s, zero failures**, and
    `python -m ruff check --no-cache src scripts tests` returns `All checks passed!`, exit 0. The
    merge is a sanity check rather than a contract check, which the branch run already met.
    ⚠️ **It started from `7ea0e6ed`, not from `d138f098`, because the other session committed twice
    between the merge and the launch.** Both are `tasks/candlestick-specialist-plan.md` only, and
    `7ea0e6ed` contains `d138f098`, so the run tested the merged source. That was checked rather
    than assumed, with `git merge-base --is-ancestor` and a `--stat` of both commits; on a working
    tree two sessions share, the HEAD a background job captured is the only record of what it
    actually ran. 🔑 **And the 4-failure main baseline is gone: main is now at the same 8262 as the
    branch**, so the other session's in-flight `tests/ai/` edits have been resolved. Their test ids
    are already counted in both figures, which is why the two numbers match.
- **NEXT:** 🚦 **The plan for (1) and (2) below is DISPATCHED** (2026-09-26, about 19:50Z) to
  `opus-planner` at high, in the background. Report: `tasks/ledger-filing-2026-09-26.md`, committed
  by the planner, plus its return. It reads `main` at the commit that records this line. Scope: three
  phases for the Cline implementer (the replay arm with C5, then (a), then the filing fix), with
  the pair-against-(a) decision measured at planning time if the replay can run from a scratch
  copy. Check: `git log --oneline -3 -- tasks/ledger-filing-2026-09-26.md`. Then the legs, run from
  that plan's STATUS, which owns the workflow from here.
  (1) The replay: `tasks/tower-autodesk-2026-09-23.md` 2.10 row 0, with the row-19 fix
  from 2.11. It is a `REGIMES` arm in `scripts/score_ledger_output.py` that flips the
  FLOW_ABSORPTION and RESOLVED_HOLD filing, crossed with (a) and (b). It is read-only investigation
  code, so it needs no go (the 2026-09-23 narrowing) and runs on the `AGENTS.md` implementer route.
  It is an edit to that file, so it fires C5's trigger (D589), and C5's text lands with it.
  (2) On a go in words: (a) in `ledger.py`, red first, carrying the row-19 fix if the pair scored
  at or above (a) alone, then a rebuild. (a) takes the gate's emits from 324 back to 595 over the
  C1 window: GC from 3 to 49 and NQ from 10 to 87.
  Until 2026-09-25 this line read: the operator answers C1 and Q1, below under COUNCIL, and the
  deploy they held went out anyway on 2026-09-23 at 09:48:25Z, see STATUS.
  - The council returned and its report is tracked at `docs/ba-vote-off-review-2026-09-22.md`,
    committed `d6fbd158`. Verdict **BLOCK**, both legs independently, no substantive disagreement.
    The raw codex transcript is on disk at
    `docs/ba-vote-off-review-2026-09-22-codex-leg-transcript.txt` and is deliberately untracked,
    D588; `check_encoding` refuses it and the codex leg is quoted verbatim inside the report.
  - Applied: C7 `d6fbd158`, C4 `648bba23`, C3 red `86b5e269` then green `50a3efb3`, C6 `2e4f7ff0`.
  - Deferred with a trigger, not dropped: **C5**. It is outside this contract, whose anti-goal
    releases exactly the one line of `scripts/score_ledger_output.py` that D585 names. The edit was
    written, then reverted for that reason; **D589** carries it with its trigger, which is the next
    edit to that file for any reason or R6 (D582) landing, whichever comes first. The text to apply
    is in this session's reverted diff and under C5 in the report.
  - Held for the operator: **C1** and **Q1**.
  - **The whole round is recorded as D589** in `docs/work-inventory.md`: the two blockers with
    C1's three options, the four applied fixes with their measurements, and C5's deferral. It
    carries the calls taken on the operator's behalf, and it is the row a cold reader should open
    first, because this file is the workflow and that row is the decision.

  🚦 **AND A CLOSE REVIEW IS DISPATCHED AND RUNNING, which is the one piece of state a resume
  cannot rebuild, so it is recorded here with the four facts.** `opus-reviewer`, Opus 5 at max.
  - **Report path:** `docs/ba-vote-off-review-2026-09-22.md`. It does not exist yet.
  - **The commits it is reading:** base `c6b91cb8`, merge `d138f098`, main `ce11bef1`, and the
    five task commits `bf91242f`, `68a5717b`, `76bbc7f6`, `64e04ded`, `74bc6e3f`. Any line number
    in a finding resolves with `git show <sha>:<path>`, not against the working copy.
  - **Scope:** the eight changed files, read-only, findings not edits. Six named attack surfaces,
    the veto first, then M4's equivalence, the changelog-seam test's resilience under D497's
    second axis, the three fade-fixture repairs, D585's scorer line, and whatever the mutation
    matrix structurally could not see.
  - **The command that shows whether it got far enough to leave anything behind:**
    `ls docs/ba-vote-off-review-2026-09-22.md`.
  - ⚠️ **ONE LEG, NOT A COUNCIL, and that is a known reduction rather than an oversight.**
    `opus-reviewer` is defined as a two-model council; the Codex leg is gone since 2026-09-12, and
    the standing routing memory requires asking the operator before any `fable-*` leg. So the
    second leg is not run, and the blindness property a council buys is not bought here.

  Then the operator report. Superseded, kept because the reasoning is the record:
  ⚠️ **contract check 5 has to move AFTER the merge, and the plan's committed order is impossible
  as written.** `scripts/replay_ledger.py:41` passes a relative `.env.prod` to `docker compose`
  with `cwd=ROOT` pinned at `:74` to the script's own repo root, and there is no override flag.
  A worktree never has `.env.prod`, because it is gitignored, and the secrets rule names a
  worktree as somewhere it must not be copied to. Measured: the run returned `psql failed (1):
  couldn't find env file: ...booksmart-ba-vote\.env.prod`. Running main's copy of the script
  instead does not help either, because `score_ledger_output.py:28` puts main's `src` on the path
  ahead of `PYTHONPATH`, so it would score main's ledger rather than the green one.
  **So: merge first, then run check 5 from the main tree.** That inversion is safe and the reason
  is worth keeping - a merge to main deploys nothing here, because `src/` reaches production only
  through an image rebuild and this task's anti-goals forbid a deploy from this session, so the
  merge is reversible and changes no running process. If check 5 misses the baseline, fix on main.
  Order: read the suite, delete `BRIEF-R1.md` and `BRIEF-G1.md` from the worktree, merge
  `ba-vote-off` to main, then `PYTHONPATH=src python scripts/score_ledger_output.py --since
  2026-08-25 --horizons 15,60` from the main tree against the four baseline numbers above.
  That order was followed and check 5 passed on it.
- **DECIDED:** see the DECIDED section. A resume does not re-argue them.
- **OPEN:** ✅ **Both answered 2026-09-25 with my recommendations (D298): C1 (a), Q1 no.** What
  they were follows.

  **C1. The change was sized against a before-state production does not run, and at the gate it ADDS
  signals.** Re-measured here over 5,035 episodes since 08-25, driving `replay_regime` directly with
  each config rather than reading a regime name: the scorer's `shipped` is 560 gate emits with the
  fade OFF, production today is **595** with the fade ON, and after the rebuild it is **324**. The
  sets are not nested: 294 shared, 301 stop firing, **30 start firing that do not fire today**,
  because freeing gate slots under a per-session cap lets other signals take the budget. So the
  standing flag on anything that makes the system more active is tripped, and the plan's premise
  that it was not is refuted in place above.
  🔑 **The council took this further than I have replicated, and the difference is the whole
  decision.** Applying the real 3-per-session budget it reports 146 delivered today against 60
  after, a net **+31 delivered** (ES 25, NQ 4, GC 2), and the 60-minute with-side statistic changing
  SIGN at the delivered level: **+0.21 T3 (z +1.4, n=138) today against -0.58 (z -1.7, n=50)
  after**, with the 25 scoreable added signals the worst in the set at -1.18 (z -2.5). **Those
  delivered figures are the council's and I have confirmed only the gate level.** Labelled that way
  on purpose: the gate result alone is enough to hold the deploy, the delivered result is what would
  argue for not moving at all, and the two carry different evidence.
  ⚖️ **The options, and this is the operator's call because its product is what reaches a trader.**
  (a) **Do nothing**, and let BREAK_ACCEPT keep voting, on the ground that delivered follow-through
  is positive today. Neither the plan nor either leg proposed this before the measurement existed.
  (b) **Ship it anyway**, accepting the +30 gate emits as the cost of removing a subjective input.
  (c) **The narrower guard**: keep INVALIDATED as a veto, suppress only PROMOTED filing, and
  re-measure. This is the codex leg's remedy and the plan REJECTED it as unmeasured behaviour;
  that rejection was correct against the evidence then available and is now the live option.
  ⚠️ **Whichever is chosen, the code as merged is correct and its tests pass.** Nothing here is a
  defect in the implementation.

  🔴 **ANSWERED 2026-09-22, 15:47Z, when the operator asked for a recommendation: the three options
  were scored on the real configs and (b) removes the only group in the ledger that works. My
  recommendation is (a), and it REVERSES the recommendation the operator took at the top of this
  task.** Same instrument as contract check 5, same window, 5,051 episodes and 5,039 anchors,
  driving `replay_regime` with each `LedgerConfig` rather than reading a regime name. Probes at
  `<scratchpad>/c1_score.py`, `c1_delta.py` and `c1_split.py`.

  | arm | gate emits | GC / ES / NQ | 60 min with-side, all emits |
  |---|---|---|---|
  | (a) production today, fade ON filing ON | 595 | 49 / 459 / 87 | **-0.01 T3 (z -0.1)** on 530 |
  | (b) D581 as merged, fade ON filing OFF | 324 | 3 / 311 / 10 | **-0.30 T3 (z -3.0)** on 288 |
  | (c) narrow guard, PROMOTED never files | 275 | - | -0.28 T3 (z -2.6) on 243 |
  | ref, the plan's before-state, fade OFF | 560 | - | -0.42 T3 (z -5.8) on 506 |

  🔑 **The decomposition is the finding, and it is exact, because a shared emit is the same instant
  and the same side in both arms and therefore scores identically.** Of (a)'s 595: the **294 that
  survive score -0.32 (z -3.0)**, the **301 that D581 removes score +0.30 (z +3.2) on 270**, and the
  **30 it adds score -0.12 (z -0.4) on 28**, all of them LOADING_AGGRESSIVE. So the rebuild deletes
  the good group, keeps the bad one, and the aggregate move from -0.01 to -0.30 is entirely that.
  The removed group is **not only BREAK_ACCEPT**: 132 are BREAK_ACCEPT-confirmed (+0.41, z +3.4) and
  **127 are LOADING_AGGRESSIVE** (+0.20, z +1.5), which is the faded BREAK_ACCEPT acting as a
  conviction multiplier that carries other episodes over the threshold. Every product points the
  same way on it - GC +0.29 (z +1.0, n=44), ES +0.38 (z +3.1, n=153), NQ +0.14 (z +1.0, n=73) - so
  the sign is consistent and the significance is ES's. ⚠️ **GC's gate output falls 49 to 3 and NQ's
  87 to 10**, which is not a trim, it is those two products going quiet.
  🔑 **(c) is a strict SUBSET of (a)**: 275 shared, 320 removed, **0 added**. It does not trip the
  activity flag at all, and it still scores -0.28. It buys nothing, so it is rejected here.
  ⏰ **AND "do nothing" IS AN ACTION, not inaction.** `ledger.py:99` is
  `file_break_accept: bool = False` on main and no template sets the key, so the dataclass default
  governs; the running images have **no such field at all**, measured directly rather than taken
  from the council (`docker exec <c> python -c "...fields(LedgerConfig)..."` returns
  `[('fade_promoted_break_accept', True), ('weight_break_accept', 0.1)]` on all three). A deploy
  already happened today at 11:41:37Z. **So the next deploy from main for any unrelated reason
  ships (b) with nobody deciding it.** Holding (a) means flipping that default back to `True` in the
  same commit as inverting the shipped-default arm added by C4, keeping the flag so R6 (D582) can
  still turn filing off per product.
  ⚠️ **Three limits, stated rather than buried.** This is the gate, and the 3-per-session cap is
  downstream, where only the council has measured. It is one instrument over one four-week window.
  And it sits awkwardly beside the standing finding that the signal SIDE has no edge; that statistic
  is delivered direction and this one is excursion against a local control at the gate, so they are
  not the same claim, but they are not comfortable together either.
  ✅ **Answered 2026-09-25: (a).** The operator went with my recommendation (D298); the order of
  work is in NEXT.

  **Q1. Does D581 mean to reverse the 2026-09-12 gate result?** `tasks/operator-rulings.md:6033-6059`
  delegated the call and fixed the rule as most with-side excursion, under which `ba_flip_promoted`
  wins and `ba_off` loses. D581 picks the loser of that ruled comparison. Nothing in the plan, the
  D-rows or the register records whether the comparison was put in front of the operator. C1 turns
  on the answer and it is not a coding decision.
  🔑 **The measurement above answers the factual half, and it agrees with the ruling.** The ruled
  rule picks `ba_flip_promoted`, which is the D565 fade, which is what all three images run; scored
  on the real config that arm is -0.01 (z -0.1) against `ba_off`'s -0.30 (z -3.0). So the ruling and
  the tape say the same thing and D581 contradicts both. What is left for the operator is narrower
  than it was: whether they want the type gone for a reason the follow-through does not capture.
  ✅ **Answered 2026-09-25: no.** The operator went with my recommendation (D298).

  ⛔ **SUPERSEDED 2026-09-23: the guard IS in production, since the 09:48:25Z recreate; see STATUS.
  The paragraph below is the 2026-09-22 record.**
  ⏰ **THE GUARD IS NOT IN PRODUCTION AND WILL NOT BE UNTIL SOMEBODY REBUILDS.** It is an `src/`
  change, so it reaches the running containers only through `scripts/deploy.ps1`, and this task's
  anti-goals forbid a deploy from this session. Measured 2026-09-22 against the deployed images,
  which another session rebuilt at 11:36:47Z: each reports `guard=False fade=True w=0.1`. **So
  BREAK_ACCEPT is voting right now, under D565's fade, on all three products.**
  ⚠️ **PROBE ALL THREE IMAGES, NOT ONE.** ES and NQ do not run `booksmart-booksmart`; they run
  `booksmart-booksmart-es` and `booksmart-booksmart-nq`, which is visible in
  `docker ps --format '{{.Names}}|{{.Image}}'` and invisible from the container names alone. The
  first pass of this probe named only `booksmart-booksmart` and therefore measured GC while the
  sentence it supported claimed all three. All three were then probed and all three agree, and
  they share one creation stamp because one build tags all three, but that is a fact to measure
  rather than to assume: `foreach ($img in @('booksmart-booksmart','booksmart-booksmart-es',
  'booksmart-booksmart-nq')) { docker run --rm --entrypoint python $img -c "..." }`. Nothing else is needed for the deploy: the default is `False` in code and no
  product template sets the key, so `config/` is untouched and there is no live-bind-mount
  ordering hazard, no schema, and no migration. ⛔ **REFUTED 2026-09-22 by the close council's C1 and
  re-measured here. The sentence that stood here read "The expected effect is the `ba_off` column
  above, which is FEWER emits (324 against 560), so it does not trip the standing flag on anything
  that makes the system more active." Both halves are wrong and the second one inverts.** 560 is the
  scorer's `shipped` regime, which runs the fade OFF; production runs it ON, so the before-state is
  **595**, not 560. And "fewer" is a NET. Measured over 5,035 episodes since 08-25, comparing
  fade-on-filing-on against fade-on-filing-off at the gate: 294 emits are shared, 301 stop firing
  and **30 start firing that do not fire today**. Freeing gate slots under a per-session cap lets
  other signals occupy the budget, so the change is not monotone and `ba_off` is not a subset of
  what ships. **The standing flag IS tripped**, and the deploy is held on it. ⚠️ **D582's pointer
  into sections 14.4 and 15.4 of
  `tasks/vp-specialist-upgrade-2026-09-21.md` is NOT this task's**: that file has uncommitted
  edits from another session, and whoever owns it adds the pointer.

## CONTRACT

**FROZEN:** 2026-09-22.

**AMENDED:** D585 the change silently re-points the replay instrument, so anti-goal 4 and check 5 both move. `score_ledger_output.shipped_configs` sets `fade_promoted_break_accept=False` and nothing else, so on the green tree the new default would reach every regime and five of the eight would stop filing the type they exist to vary, with `shipped` becoming byte-identical to `ba_off`. The anti-goal as written froze the instrument's TEXT while letting its MEANING move, which is the opposite of what it was for.

**Deliverables**

1. `LedgerConfig.file_break_accept`, a bool defaulting to `False`, validated as a bool alongside
   the other three flags.
2. `EpisodesTemplate.file_break_accept: bool | None = None`, so a product can turn filing back on
   without a code change when R6 (D582) earns it.
3. A guard in `BiasLedger._signed_weight` that returns `None` for every BREAK_ACCEPT verdict while
   the flag is off, so the type contributes neither conviction nor confirmation.
4. Guard tests, red before green, plus the arrange edits the D565 block needs.

**Checks that decide done**

1. The red commit stands alone and its named tests fail for the reasons the Expected red table
   gives.
2. `PYTHONPATH=src python -m pytest tests/episodes -q` passes on the green commit.
3. Full suite and `python -m ruff check --no-cache src scripts tests`, both run by the dispatcher,
   output shown.
4. Six mutants applied and killed by the named tests, M3 among them.
5. Replay parity, run by the dispatcher on the green tree with D585's one-line fix in place: the
   `shipped` regime still reproduces ledger 8.62's `shipped` row and `ba_off` still reproduces its
   `ba_off` row (300 emits of 507 conviction met, with-side -0.28 at 60 min), within the drift the
   episode table has grown since 2026-09-12. This checks that the INSTRUMENT did not move. What
   proves the product change is deliverable 4's tests, not this.

**Anti-goals**

- No edit to `config/templates/*.yaml`. The default is off in code, so the live bind mount is not
  touched and nothing goes live ahead of its image.
- No change to the detector, to the `public.pattern_episodes` write path, to the orderflow tape, or
  to `telegram/formatters.py`. The state stays; only the vote goes.
- No removal of `fade_promoted_break_accept`, its `filing_side` branch, or its tests. D565 is
  conditioned, not superseded, and DE-70 keeps its instrument.
- No edit to `scripts/replay_ledger.py` or `scripts/replay_episode_dedup.py`. They are measuring
  instruments and must not move with the thing they measure. `scripts/score_ledger_output.py`
  takes the single line D585 names, and takes it for that same reason.
- No deploy from this session.

## Premises

| # | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| 1 | BREAK_ACCEPT is a uniform fade at 60 min, `d_mfe` -0.21 and `d_mae` +0.20 on 586 rows, the sign holding on every product, regime and session with 20 rows | measured | `docs/market-dynamics-ledger.md` section 8.61, from `scripts/score_episode_followthrough.py --horizons 15,60` | 2026-09-12 |
| 2 | Not filing the type leaves 300 emits of 507 conviction met, and those still fade at -0.28 (z -2.7) at 60 min | measured | Same ledger, section 8.62, the `ba_off` regime | 2026-09-12 |
| 3 | So this change does not fix the ledger's fade; it removes one contributor to it | mechanism | Premise 2's remaining fade is measured on exactly the emits that survive `ba_off` | 2026-09-22 |
| 4 | D565's fade is live on all three products today | measured | `docker compose exec` into `booksmart-booksmart-1` returns `fade_promoted_break_accept` True; `emission_enabled: true` in all three `config/templates/*.yaml`; image created `2026-09-14T16:34:44Z` against D565's landing commit `0afe7886` at `2026-09-14T16:12:12Z` | 2026-09-22 |
| 5 | A zero weight does NOT reproduce the `ba_off` arm: `_signed_weight` returns `base`, not `None`, so the contribution is still filed and can still be the fresh confirmation an emit requires | mechanism | `src/booksmart/episodes/ledger.py:544-547`, `:349-365`, `:442-458`; the scorer's arm is `_drop("BREAK_ACCEPT")` at `scripts/score_ledger_output.py:82` | 2026-09-22 |
| 6 | A zero weight is not even reachable: `LedgerConfig.__post_init__` raises on any non-positive weight | measured | `src/booksmart/episodes/ledger.py:152-159`, whose message already names this exact failure mode | 2026-09-22 |
| 7 | A new field on `LedgerConfig` plus a matching one on `EpisodesTemplate` is threaded automatically; `config.py` needs no edit | mechanism | `load_episodes_config` iterates `defaults.__dataclass_fields__`, `src/booksmart/config.py:714-721` | 2026-09-22 |
| 8 | EIGHT existing tests in the D565 block need `LedgerConfig(file_break_accept=True)`, and a ninth, `test_no_other_promoted_episode_is_faded`, must not be touched | measured | `tests/episodes/test_ledger.py:920-1007`, read whole | 2026-09-22 |
| 8a | One of those eight, `test_a_fade_does_not_coerce_an_unknown_side_into_a_case`, would stop raising rather than merely change its score, because `observe` calls `_signed_weight` before it resolves the side | mechanism | `src/booksmart/episodes/ledger.py:349-354`, the early return at `:350-351` preceding `_case` at `:354` | 2026-09-22 |
| 9 | That arrange edit is not change-detector evidence | mechanism | Operator ruling of 2026-09-02 (D497): an ARRANGE edit is explicitly not evidence; only an ASSERT edit is | 2026-09-02 |
| 10 | `shipped_configs` sets one field, so the new default would reach every replay regime and five of the eight would stop filing the type they exist to vary | mechanism | `scripts/score_ledger_output.py:95-99` is the `replace(...)`; `:122` passes it to `BiasLedger`; `grep -rn "fade_promoted_break_accept\|file_break_accept" config/templates/` returns nothing | 2026-09-22 |
| 10a | An existing test already fails on that, so the suite catches it even if leg G1 omits the fix | measured | `tests/scripts/test_score_ledger_output.py:54-59` asserts `anchor.conviction == weight_for("BREAK_ACCEPT")` under the `shipped` regime, which is zero once nothing is filed | 2026-09-22 |
| 10b | The suite catching it is NOT a reason to skip D585, because the failure names the wrong subject | mechanism | That test's message reads as the ledger dropping a contribution, so the cheap repair is to edit the test, which locks the instrument into the collapsed meaning | 2026-09-22 |

## DECIDED

1. **A template key, not a deletion.** R6 (D582) is a live candidate to re-fit the acceptance
   threshold and re-enable the type per product. A key R6 can turn back on is smaller than deleting
   the filing path and re-adding it.
2. **The guard sits in `_signed_weight`, not in `observe`.** That function is already documented as
   "the signed contribution, or None for an episode that files nothing", and returning `None` there
   reuses the path EXPIRED already takes, which covers conviction and confirmation in one place.
3. **All verdicts, not only PROMOTED.** The measured `ba_off` arm drops every row of the type, so
   INVALIDATED stops filing too. The guard therefore runs before the EXPIRED check.
4. **The default is off in code and set in no template**, so nothing reaches the `config/` bind
   mount and there is no read-once-and-cached hazard.
5. **D565 is conditioned, not superseded.** The fade still applies whenever filing is on.
6. ⚠️ **The VETO goes with the vote, and that was not foreseen when this plan was written.**
   Found as five unexpected failures in `tests/episodes/test_episode_runner.py`, a file neither leg
   was scoped to, and root-caused before any theory: `observe` returns early on a `None` weight at
   `ledger.py:359-360`, so no negative contribution ever reaches the case, and
   `_fresh_confirmation` reads that same case for its contradiction test at `:507-509`. **So
   turning filing off also removes BREAK_ACCEPT's ability to BLOCK an emission**, not only its
   ability to support one. Both directions are now pinned, by
   `test_an_invalidated_break_accept_no_longer_vetoes_by_default` and
   `test_an_invalidated_break_accept_still_vetoes_when_filing_is_on`.

   **Judged in scope, and the reasoning has to survive because the alternative looks safer than it
   is.** The replay's `ba_off` regime drops the event before the ledger sees it, which is the same
   semantics, and ledger 8.62 and 8.67's `ba_off` numbers are the entire evidence base for the
   operator's ruling. A narrower guard that kept the veto while removing the vote would ship
   behaviour **nobody has measured** and would fail contract check 5 by construction. ⛔ **The last
   sentence here read "The arm also emits fewer, 324 against 560, so it does not trip the standing
   flag on anything that makes the system more active", and it is REFUTED; see the correction at the
   deploy bullet above.** The before-state is 595, not 560, and the change adds 30 gate emits while
   removing 301, so the flag is tripped.

   ⛔ **"The same semantics" is refuted too, as a MECHANISM, by the council's C2 and re-measured
   here.** It is an observation that held on this window and it is not an identity. `ba_off` drops
   the event, so the scorer evaluates the event's own side; the guard silences inside
   `_signed_weight`, so `filing_side` still runs and with the fade on routes to the opposite case.
   Over 5,034 episodes the two agree on the emit set exactly, 324 either way with the side included,
   and disagree on `conviction_met` 544 against 519 and on 875 anchor keys each way. The field that
   agrees is the field the ruling was read off, which is why this looked like an identity. Contract
   check 5 is unaffected, because it compares the scorer against itself; what is affected is any
   reading of `ba_off` as a forecast of production. Recorded in `docs/market-dynamics-ledger.md`
   section 8.67.

   🔑 **It is still doctrine the operator was never told about, so it belongs in the report rather
   than only here.** The ruling was taken on "BREAK_ACCEPT stops contributing a side to the bias
   ledger"; losing a brake is not what that sentence describes.

## Leg R1, red, tests only

New in `tests/episodes/test_ledger.py`, after the D565 block:

- `test_break_accept_files_nothing_by_default`: observe a PROMOTED BREAK_ACCEPT on LONG; both
  `score("LONG", T0)` and `score("SHORT", T0)` are `0.0`.
- `test_break_accept_cannot_confirm_an_emission_by_default`: `_stack(ledger, 6, side="SHORT")`,
  then a PROMOTED BREAK_ACCEPT on LONG 60 s later; `emission_check("SHORT", later, enabled=True)`
  has `emit` false. This is the arm that kills M3 and it is the reason the test exists.
- `test_an_invalidated_break_accept_files_nothing_by_default`.
- `test_no_other_episode_type_is_silenced`, parametrized over the other five types; each still
  scores its own weight on its own side. A control: it passes in red as well as green.
- `test_filing_switched_on_restores_the_faded_break`: with
  `LedgerConfig(file_break_accept=True)` the break files 0.10 on the opposite case, which is D565
  unchanged.

New in `tests/episodes/test_ledger_config.py`, after the fade tests:

- `test_break_accept_filing_defaults_off`.
- `test_the_template_can_turn_break_accept_filing_on`, through
  `load_episodes_config(load_template(path))`, the path production takes.
- `test_a_template_that_omits_the_filing_key_keeps_filing_off`, same path. This is the D565 F1
  lesson.

The bool check is NOT a new test. `test_a_flag_value_that_is_not_a_bool_is_refused` at
`tests/episodes/test_ledger_config.py:156-169` is already parametrized over the three flags, and
`file_break_accept` becomes the fourth entry in that list. A separate test would be a second place
to say which keys are bools, and the existing one already carries the reasoning. This supersedes
the `test_file_break_accept_must_be_a_bool` the first draft of this section named.

Arrange edits, eight tests inside `tests/episodes/test_ledger.py:920-1007`: every
`BiasLedger("GCZ6")` in the D565 block becomes
`BiasLedger("GCZ6", LedgerConfig(file_break_accept=True))`, except
`test_the_fade_switched_off_files_on_the_episodes_own_side`, which becomes
`LedgerConfig(fade_promoted_break_accept=False, file_break_accept=True)`, and
`test_no_other_promoted_episode_is_faded`, which is untouched because it names no BREAK_ACCEPT and
is therefore the control on the guard's type string.

**Expected red**

| Test | Fails with |
|---|---|
| `test_break_accept_files_nothing_by_default` | `score("SHORT")` is 0.10, not 0.0 |
| `test_break_accept_cannot_confirm_an_emission_by_default` | `decision.emit` is True |
| `test_an_invalidated_break_accept_files_nothing_by_default` | `score("LONG")` is 0.05, not 0.10 |
| `test_no_other_episode_type_is_silenced` | passes; it is the control |
| `test_filing_switched_on_restores_the_faded_break` | `TypeError`, unexpected keyword `file_break_accept` |
| `test_break_accept_filing_defaults_off` | `AttributeError`, no attribute `file_break_accept` |
| `test_the_template_can_turn_break_accept_filing_on` | `TemplateError` on the unknown `episodes:` key |
| `test_a_template_that_omits_the_filing_key_keeps_filing_off` | `AttributeError`, no attribute `file_break_accept` |
| `test_a_flag_value_that_is_not_a_bool_is_refused[file_break_accept]` | `TypeError`, unexpected keyword `file_break_accept` |
| the eight arrange edits | `TypeError`, unexpected keyword `file_break_accept` |

## Leg G1, green, source only

1. `src/booksmart/episodes/ledger.py`, in `LedgerConfig`, immediately after
   `fade_promoted_break_accept: bool = True`, a three-line comment and the field:
   `file_break_accept: bool = False`. The comment says that BREAK_ACCEPT files nothing while this
   is off (D581), neither conviction nor confirmation, and that R6 turns it back on per product if
   its screen passes (D582).
2. Same file, line 137: `file_break_accept` joins the bool tuple. One line will not hold it,
   since ruff's limit is 100 and the current line is already 90, so it breaks across lines with
   one name per line.
3. Same file, in `_signed_weight`, as the first statement of the body, before the EXPIRED check:
   `if event.episode_type == "BREAK_ACCEPT" and not self.config.file_break_accept: return None`,
   written over two lines.
4. `src/booksmart/products/templates.py`, in `EpisodesTemplate`, after
   `fade_promoted_break_accept: bool | None = None`, add
   `file_break_accept: bool | None = None`.

5. `scripts/score_ledger_output.py`, in `shipped_configs`, the `replace(...)` call gains
   `file_break_accept=True` beside the `fade_promoted_break_accept=False` already there, so every
   regime keeps the definition it was scored under. D585, and the amendment above is why this one
   instrument moves.

Nothing else. `config.py` is untouched, by premise 7.

**Verification the implementer runs**, each well under 30 s:
`PYTHONPATH=src python -m pytest tests/episodes/test_ledger.py tests/episodes/test_ledger_config.py -q`,
then `python -m ruff check --no-cache src/booksmart/episodes/ledger.py src/booksmart/products/templates.py`.

## Mutants, applied by the dispatcher on the green commit

| # | Mutant | Killed by |
|---|---|---|
| M1 | the guard deleted | the three default tests |
| M2 | the default flipped to `True` | the default tests and the config default test |
| M3 | the guard returns `0.0` instead of `None` | ⚠️ **predicted wrong, see below.** Measured: it SURVIVED the whole scoped suite, and needed a new test, `test_a_silenced_break_accept_never_reaches_the_changelog` |
| M4 | the guard moved below the EXPIRED check | nothing: equivalent, and recorded as such rather than waved off |
| M5 | `file_break_accept` dropped from the bool tuple | `test_a_flag_value_that_is_not_a_bool_is_refused[file_break_accept]` |
| M6 | the guard's type string changed to `LOADING_AGGRESSIVE` | `test_no_other_episode_type_is_silenced` |
| M7 | D585's `file_break_accept=True` deleted from `shipped_configs` | `tests/scripts/test_score_ledger_output.py::test_the_shipped_regime_files_a_promoted_break_accept_on_its_own_side`, which exists already and needs no new arm |

M3 is the mutant this plan exists to kill. A guard that files a zero-weight contribution reads as
correct on every conviction assertion and still lets a type with no measured direction unlock an
emission.

⚠️ **That last clause is FALSE, and it is what made the prediction wrong. Measured 2026-09-22.**
A zero weight is not greater than zero, so `_fresh_confirmation`'s `positives` filter at
`ledger.py:502` excludes it and M3 cannot unlock anything; it is not less than zero either, so the
`against` list at `:507` excludes it and it cannot veto anything. The paragraph contradicted itself
in two sentences: it correctly said every conviction assertion still passes, then named a
conviction assertion as the killer. The row was written from the guard's line rather than from the
seam, which is the exact circularity D497 warns about - aiming a mutant at the line the test names
lets the test choose its own mutant.

**The real seam is `changelog`.** `observe` appends the zero-weight contribution to the case and to
`_unreported` at `ledger.py:372-374`, and `changelog` prints `_unreported` at `:407`, so the line a
human reads names an episode the ledger was told to ignore, printed `(+0.00)`, and with the D565
fade on a PROMOTED one is printed under the opposite side. The score is invariant under M3; the
log is not. `_prune` at `:589` drops it on the next write to that side, which is why the killing
test has to file nothing else on that side before calling `changelog`.
