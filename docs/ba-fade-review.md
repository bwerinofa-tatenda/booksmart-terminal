```
STATUS: complete (flipped by the dispatcher, not the leg). The leg wrote checkpoint 4 at 11:05:32Z
        (file mtime) and then died on the account's session limit (HTTP 429) before its last
        edit. Its OUTSTANDING items were checked by the dispatcher at 15:03Z: `git status
        --porcelain` in the worktree shows only this report, and `git worktree list` shows no
        `rev-mut`. Nothing below was changed.
LAST UPDATED: 2026-09-14T11:03Z (stamp pasted from a command run just before this write),
              checkpoint 4: N11 executed (SURVIVED, now F1), N1 and N16 executed (killed),
              throwaway worktree rev-mut removed, trace-to-request, adjudications C1-C13,
              open questions Q1-Q2, cull, what I verified.
              Correction: checkpoint 3 carried the stamp "10:47Z", which was typed rather
              than pasted and is wrong; that write landed between 10:38:16Z and 10:44:34Z.
TOOLS: Bash DEAD (echo probe-q7k3ba returned empty; its side-effect file bashprobe-q7k3ba.txt
       is ABSENT, so nothing executed). PowerShell WORKS (echo token returned, git rev-parse
       HEAD returned a sha, a check whose empty output is impossible). Read/Grep/Glob/Write
       available. Every command in this review runs through PowerShell.
       Branch head moved during the review, plan-log commits only: last seen 668db153 at
       10:52Z, and `git diff --stat 7770a8fc HEAD -- src scripts tests config alembic skills`
       is EMPTY, so working-copy line numbers equal 7770a8fc.
LEGS: opus: blind review written (single leg by design, see below)
      codex: not run. Codex access retired 2026-09-12; plan decision D15 fixes one
      opus-reviewer leg at max, which D252 makes a valid single-leg shape.
CONFIRMED: F1 (minor)
OUTSTANDING: re-confirm `git status --porcelain` shows only this report and the throwaway
             worktree is gone, then flip STATUS to complete as the last edit.
```

# Break-accept fade: close-out review (single leg, opus-reviewer at max)

- Subject: `tasks/ba-fade-plan-2026-09-13.md`, branch `ba-fade-promoted`
- Range: `87e7950a..7770a8fc`, lines cited against `7770a8fc`
- Worktree: `C:\Users\Tatenda Bwerinofa\Projects\booksmart-ba-fade`
- Council shape: ONE leg. Codex access retired 2026-09-12; D15 fixes a single opus-reviewer leg
  at max, and D252 makes that a valid shape. No finding here was cross-checked by a second model.

Every claim below is labelled **executed** (a command ran and its output is quoted or summarised)
or **analytic** (established by reading code, not by running it).

## Result

**Verdict: ship.** No blocker and no major. One minor finding, F1: the fade's production default
is not pinned through the path production takes. The fix is one test and no source change, and I
recommend landing it in this close. Single leg only: Codex retired 2026-09-12 (D15, D252).

**Cull:** 16 raw candidates from this single leg. 1 verified finding (F1), 13 refuted or
adjudicated as not a finding (C1 to C13), 2 open questions (Q1, Q2). Mutants applied by this
leg: 3, of which N1 and N16 were killed and N11 survived and became F1.

**Disagreements:** none are possible with one leg. The nearest thing is a disagreement with the
plan's own mutation table, adjudicated under F1: M25 mutates the line `test_the_fade_defaults_on`
names, while N11 mutates the seam production uses, and only N11 finds the gap.

## Findings

### F1 [minor] `src/booksmart/products/templates.py:256`, `tests/episodes/test_ledger_config.py:172-173`: the fade's production default is unpinned

Source: opus. Status: verified, executed.

**Problem.** Production builds the ledger config with `load_episodes_config(analysis_template)`
(`main.py:2605`). None of the three shipped templates carries a fade key in its `episodes:` block.
So the flag resolves to True only because `EpisodesTemplate.fade_promoted_break_accept` defaults
to `None` (`templates.py:256`), `_section` builds the section with `cls(**data)`
(`templates.py:311`), and `_pick` (`config.py:574-583`) falls through to the `LedgerConfig`
default on `None`. No test pins that seam:

- `test_the_fade_defaults_on` (`test_ledger_config.py:172-173`) calls `load_episodes_config(None)`,
  which never builds an `EpisodesTemplate`.
- `test_the_template_can_turn_the_fade_off` (`:176-184`) writes an explicit `false`, so the default
  never matters to it.
- `test_template_section_overrides_the_default` (`:407-413`) omits the key but asserts only the
  threshold and the half-life.

**Evidence (executed).** Mutant N11, `fade_promoted_break_accept: bool | None = False` at
`templates.py:256`, applied in a throwaway worktree detached at `7770a8fc`:

- A probe in that tree resolved the fade to **False** for ES (`es-draft.yaml`), GC
  (`gc-default.yaml`) and NQ (`nq-draft.yaml`), while `load_episodes_config(None)` still returned
  True. So the mutant was live, and production would run with the fade off on all three products.
- 13 test files: `tests/episodes/test_ledger_config.py`, `test_ledger.py`,
  `test_episode_runner.py`, `test_gate_decision_persistence.py`,
  `tests/scripts/test_replay_ledger.py`, `test_score_ledger_output.py`,
  `tests/signals/test_episode_emission.py`, `tests/test_analysis_template.py`,
  `test_config_golden_snapshot.py`, `test_session_profile.py`, `test_es_nq_products.py`,
  `tests/websocket/test_signal_bias_keys.py`, `tests/test_telegram_formatters.py`. Result:
  **`494 passed in 14.11s`, exit 0. Survived.**
- The plan's M25 flips the `LedgerConfig` default, which is the line `test_the_fade_defaults_on`
  names, and M21 deletes the template field. Neither reaches this seam.

**Why it matters.** Deliverable 2 and risk K1 (the fade is live on the first deploy) rest on this
default. A one-token edit turns the fade off on every product while every test stays green.
The one report that prints the flag, the `replay_ledger` header, would still print `True` (analytic,
not run under the mutant): it builds `LedgerConfig(**overrides)` and never reads the template's
flag (`replay_ledger.py:433`, `:445`). The code is correct today (E2, executed).

**Why minor rather than major.** The code is correct on all three templates today. The failure
would be a silent revert to the filing that production ran until now, not a new kind of signal.
And the regression needs someone to change a `None` default that all 14 sibling fields share.

**Fix.** Test only, no source change. Add this beside `test_the_template_can_turn_the_fade_off`.
Both imports are already used by that test.

```python
def test_a_template_that_omits_the_fade_key_keeps_the_fade_on(tmp_path):
    path = tmp_path / "fade-unset.yaml"
    path.write_text("episodes:\n  conviction_threshold: 0.75\n", encoding="utf-8")
    config = load_episodes_config(load_template(path))
    assert config.fade_promoted_break_accept is True
    assert config.conviction_threshold == 0.75
```

Verified in the throwaway tree (executed):

- Under N11 it fails with `assert False is True`.
- On the clean tree it passes: `44 passed` together with `test_ledger_config.py`.
- `ruff check --no-cache` is clean on it.

The second assert is the positive control: it shows the template section was actually read, so
the first assert cannot pass through the `load_episodes_config(None)` path.

## Open questions

- **Q1. The positive arm of the ARMS_SQL OR is untested, and stored rows cannot test it.** The OR
  is `AND (p.side = g.side OR p.episode_type = 'BREAK_ACCEPT')` (`replay_episode_dedup.py:62`,
  `:69`). Appendix B shows it changes nothing on historic rows. That is necessary, but it cannot
  show that a faded arm joins its BREAK_ACCEPT row, because no faded arm exists until the image is
  live. The check to run once one exists: take a window holding a Telegram header with `FADE`, run
  `replay_episode_dedup.py` over it, and confirm `level_n = 1` for that arm. This is a research
  script, not the live path.
- **Q2. How often a trader sees a FADE message followed by an opposite-side message, once the
  per-session budget applies.** E6 counts arms with no 3-per-session cap and with emission treated
  as enabled, so it bounds nothing about delivered messages. Not measured. Whether the fade holds
  up in forward data belongs to DE-70 and is outside this review.

## Trace to request (separate axis from the defect review)

Source of the request: the frozen `## CONTRACT` in `tasks/ba-fade-plan-2026-09-13.md:51-83`, with
D1 to D17 treated as settled.

### Deliverables

| # | Asked | Where it is at `7770a8fc` | Evidence |
|---|---|---|---|
| 1 | D566: `replay_ledger` thresholds via `template_path_by_product()`, an override keeps unnamed products; the scorer reads the same way and its hand-typed map is deleted | `replay_ledger.py:389-399`; `score_ledger_output.py:92-100`; `SHIPPED_THRESHOLDS` and `TEMPLATES` are removed in the range diff | diff read (executed `git diff`); M13, M14 and M19 recorded killed by the plan |
| 2 | `LedgerConfig.fade_promoted_break_accept: bool = True`, bool-validated with the two breakers; optional `EpisodesTemplate` field; no YAML | `ledger.py:94-95`, bool loop `:137`; `templates.py:256`; no `config/` path in the range | E2 (executed); M20, M21 and M25 recorded; **F1**: the production default seam is unpinned |
| 3 | `filing_side` is the single definition; `observe` prunes, files and queues on it; the contribution keeps its own side; an unknown side passes through; changelog marker | `ledger.py:337-345`, `:352-373` (contribution `side=event.side` at `:359`), `_describe` `:503-511` | E3, E4 and E5 (executed). D1 call sites by grep: `ledger.py:352`, `runner.py:713`, `replay_ledger.py:186` and `:345`, `score_ledger_output.py:128`; there are no others in `src` or `scripts` |
| 4 | The runner marks the `filing_side` case; `episodes.ledger_failed` keeps the episode's own side | `runner.py:711-724`; the except logs `side=event.side` at `:719` and returns at `:721` | read; M4 recorded killed |
| 5 | Required `confirming_side` set from the fresh confirmation; narrative marker; payload key; ` FADE` header; a payload without the key renders as today | `episode_emission.py:68` (no default), `:199`, `:83-84`, `:111`; `formatters.py:559-561` | E4 (executed: faded, historic and own-side payloads); N1 and N16 executed and killed; M8 to M10 and M22 to M24 recorded |
| 6 | `replay` evaluates the `filing_side` case; the race bets through `bet_side`; the header prints the flag; the scorer pins the fade off in every regime and evaluates `filing_side(seen)`; ARMS_SQL joins a BREAK_ACCEPT on either side | `replay_ledger.py:186`, `:343-348`, `:445`; `score_ledger_output.py:92-100`, `:128`; `replay_episode_dedup.py:62`, `:69` | read; M5, M11 and M12 recorded; Q1 |

Nothing is missing. Checked for work nobody asked for: the rewritten `EpisodesTemplate` docstring,
the generalised bool-flag error text in `LedgerConfig.__post_init__`, the scorer's
`the D565 fade is off in every regime` print line, and the ARMS_SQL comment. All four appear
verbatim in the plan's G2 section (grep, executed), so they were asked for. The old docstring said no
template carries an `episodes:` block, which E2 shows is false, so the rewrite corrects a stale
claim.

### Checks

| # | Check | State as this leg found it |
|---|---|---|
| 1 | R1 and R2 committed alone, before their green; 3 and 22 failures | `291d4811` touches two test files and the plan; `bdb48d9d` touches seven test files and nothing else (executed `git show --stat`). The failure counts are the dispatcher's, recorded in the plan's DONE list; this leg did not re-run the reds |
| 2 | Full suite has no failure on G2 | Recorded as `8159 passed, 1 skipped, 26 deselected`; not re-run (budget rule). E1: 397 passed on the eight changed test files (executed) |
| 3 | `ruff check --no-cache src scripts tests` | This leg ran `ruff check --no-cache` over the 16 code and test files the range changes: `All checks passed!`, exit 0, ruff 0.15.10 (executed 10:58Z). The whole-tree run is recorded by the dispatcher |
| 4 | Appendix A `differing anchors: 0 length delta: 0`; smoke exits 0 | Recorded; not re-run. E6 is a related but different measurement |
| 5 | Appendix B identical to `dedup_before.txt` | Recorded; not re-run. See Q1 for what it cannot show |
| 6 | Every §Mutation table mutant killed; porcelain empty | Recorded 25 of 25; not re-applied. This leg's own mutants are below |
| 7 | This report, every blocker fixed, two rounds | This file. There is no blocker |
| 8 | `vale_changed.py` alerts dealt with | Recorded (2 alerts, heading fixed); not re-run |

### Anti-goals

| Anti-goal | State |
|---|---|
| No YAML edit, migration, deploy, restart or `.env` change | The range touches no `config/`, `alembic/` or env file (executed `git diff --name-status 87e7950a 7770a8fc`: 16 code and test files plus the plan). Deploy and restart are process facts that the tree cannot show |
| WebSocket passthrough keys, gate row and frontend unchanged; formatter changes only by FADE | No `websocket/`, `core/models.py` or `frontend/` path is in the range; the formatter diff is the three FADE lines (diff read, executed) |
| INVALIDATED and EXPIRED semantics, weights, thresholds, half-life and REGIMES unchanged; no new CLI flag; no `config.py` edit | The `ledger.py` diff adds the field, the bool-loop entry, `filing_side`, the `observe` re-keying and the `_describe` marker; `_signed_weight`, `_fresh_confirmation` and every numeric default are untouched. The scorer diff has no `REGIMES` hunk; the `replay_ledger` argparse block is untouched; `config.py` is not in the range (diffs read, executed) |
| The implementer never edits an assert the leg section does not quote | G2's test edits are two spy `filing_side` methods and two constructor fields, all arrange edits, as D14 planned (executed `git show 7770a8fc -- tests`). Who ran `git commit` is not visible from the tree |
| No trader-manual edit | No `docs/trader-manual` path is in the range |
| No merge while a freeze is announced | A future step; nothing here can check it |

## Mutants applied by this leg (checkpoint 4, executed)

All three were applied in a throwaway worktree detached at `7770a8fc` under the session scratchpad
(`rev-mut`), with `rev_mut_apply.py` refusing any edit that did not match exactly once. Each was
reverted, and the worktree was removed at 10:53Z with `git worktree remove --force`; `git worktree
list` no longer shows it.

| # | Mutant, at the seam a user observes | Test files | Result |
|---|---|---|---|
| N1 | `confirming_side=decision.side` in `EpisodeEmitter.build` (`episode_emission.py:199`) | `test_episode_emission.py`, `test_telegram_formatters.py`, `test_signal_bias_keys.py` | **Killed**: `2 failed, 135 passed`, by `test_a_faded_confirmation_is_named_in_the_narrative` and `test_the_payload_names_the_side_that_confirmed` |
| N16 | `"confirming_side": self.side` in `to_signal` (`episode_emission.py:111`) | same three | **Killed**: `1 failed, 136 passed`, by `test_the_payload_names_the_side_that_confirmed` |
| N11 | `EpisodesTemplate.fade_promoted_break_accept: bool \| None = False` (`templates.py:256`) | the 13 listed under F1 | **Survived**: `494 passed`. Became F1; the candidate test kills it |

Harness note: N16's first attempt did **not** apply. PowerShell 5.1 stripped the embedded double
quotes from the native argument, the apply script found 0 matches and refused, and the `exit 0`
that followed came from the clean tree. It was not read as a survivor. The retry used the
quote-free substring `": self.confirming_side,"`, the diff showed the change at `:111`, and the
mutant was killed.

## Adjudicated candidates, refuted or not a finding

- **C1, refuted as a new finding.** `replay_episode_dedup.py` ARMS_SQL joins a BREAK_ACCEPT on
  either side regardless of era (`:56-78`). This is recorded risk K4 in the plan, with its handling:
  `level_n` counts ties and `main` prints the ambiguous `level_n>1` count (`:512-514`), and the
  plan's Appendix B reports 0 diffs. The script surfaces the ambiguity rather than hiding it.
- **C2, design-inherent, not a code defect.** Simultaneous opposite arms are possible: a LONG
  SRR can arm LONG in the same batch in which a LONG BREAK_ACCEPT fades into SHORT (E3, S4). The
  fade is live by operator approval (K1), and `ba_flip_promoted` replicates exactly this filing,
  with Appendix A reporting 0 differing anchors against it. *Updated at checkpoint 3:* measured in
  E6, same-cycle opposite arms are 0 in both regimes on the stored tape, and opposite arms within
  15 minutes are 35% of arms before the fade and 38% after. The property predates this change.
- **C3, required by the request.** The narrative carries the marker twice when a changelog line is
  present, once in the changelog term and once in the confirmation line (E4). Deliverable 3 asks
  for the changelog marker and deliverable 5 for the narrative marker.
- **C4, not a change detector.** The changelog test asserts the substring
  `(LONG, counted for SHORT)`. That text is the D5 operator ruling, so it is the contract; the
  surrounding term format is pinned separately by the worked-example test (M7).
- **C5, not a defect of this change.** `replay_ledger` always replays with the fade on and would
  ignore a D4 revert written into a template, because it builds `LedgerConfig(**overrides)` from
  CLI knobs and reads only thresholds from templates (`replay_ledger.py:389-399`, `:424-433`).
  Every other templated ledger knob (weights, epsilon, emission cap) already has that property,
  D566 scoped the template read to thresholds, the anti-goals forbid a CLI flag, and the header
  prints the flag the replay used (D10). Operator note, not a finding: after a D4 revert the replay
  no longer reproduces production, and its header will say `True`.
- **C6, consistent with the thesis.** The contradiction veto is per case, so the fade moves it
  by direction (E3, S1 and S2): a failed LONG setup no longer vetoes a faded LONG break, and a
  failed SHORT setup now does.
- **C7, equivalent except for a pre-existing property.** Not evaluating the episode's own case
  for a faded BREAK_ACCEPT cannot change an emit, with one exception: the 2 s future floor in
  `_fresh_confirmation` (`ledger.py:490-494`). That exception applies identically to every episode
  type and predates the fade. See the checkpoint 2 refinement.
- **C8, refuted: contained seam between the payload and the header.** The formatter tests use a
  hand-built payload (`_episode_signal()`, `tests/test_telegram_formatters.py:306-324`), and no
  test renders `format_signal(build(...).to_signal())`. Each half is still pinned on the literal
  key. A rename in `to_signal` alone fails `test_the_payload_names_the_side_that_confirmed`, which
  indexes `payload["confirming_side"]` (`test_episode_emission.py:1030`; M10 and N16). A rename in
  the formatter alone stops the FADE header on the hand-built dict, which still carries the old
  key (M22). A survivor needs the source and a test assert edited together. E4 executed the real
  composition. The helper's docstring, "what `EpisodeEmission.to_signal` actually hands the
  formatter", is now inexact because the helper lacks `confirming_side` (and, before this change,
  already lacked `confirming_at`). But that absence is what makes the base helper the
  historic-payload arm pinned by M24, so this is not a finding.
- **C9, refuted.** The `_flush_ledger` failure line logs the case side (`runner.py:782`), not the
  episode's side. D6 concerns the `_feed_ledger` line; the flush line has always been per case,
  and no single episode is in scope there.
- **C10, refuted for this branch's callers (analytic, outside the range).** Peer 7b, now on
  `origin/main` `81f79d43`, changes `research/episode_outcomes.py`, which three of this branch's
  scripts import. `forward_window` gains only a keyword-only `hours: MarketHoursSpec | None = None`
  that leaves the old path unchanged when omitted, and `score_ledger_output.score_anchors` calls it
  positionally without `hours` (`:162-164`). None of 7b's three `score_week_*.py` scripts names
  `confirming_side`, `confirming_at`, `episode_emission` or `pattern_episodes` (grep over the
  three files, which exist), so none joins an emission back to its episode by side. Whether the
  new `products.base` import is cycle-free is for the combined suite the dispatcher is running,
  not for this leg.
- **C11, refuted.** EXPIRED and INVALIDATED semantics are unchanged: the fade condition requires
  PROMOTED (M1); `observe` returns before `filing_side` when `_signed_weight` is None (E3, S6
  executed); `bet_side` flips INVALIDATED after `filing_side`, which returns the episode's own side
  for any non-PROMOTED verdict, so the race bet is what it was.
- **C12, refuted.** An unknown side is not coerced into a case: E5 executed.
- **C13, refuted.** `reversal_against_position`, which takes precedence over the episode header
  (`formatters.py:553`), is set only at `ai/orchestrator.py:1798` (grep), never on an episode
  payload, so it cannot hide a FADE.

## What I verified

Executed:

- File-scoped pytest on the eight changed test files: 397 passed (E1).
- Template resolution of the fade, threshold and breaker for ES, GC and NQ (E2).
- Veto composition S1 to S6 on a real ledger (E3).
- A faded emission end to end through the real `BiasLedger`, `EpisodeEmitter.build`, `to_signal`
  and `format_signal`, plus historic and own-side payloads (E4).
- Unknown-side refusal (E5).
- Opposite-side arm rates over 3800 stored episodes, read-only (E6).
- Mutants N1, N16 and N11 in a throwaway worktree, and the F1 candidate test against N11 and
  against the clean tree.
- `ruff check --no-cache` over the 16 changed code and test files.
- `git diff` and `git show` for the range file list, the source diffs, G2's test edits, the
  commit shapes of R1 and R2, and 7b's `episode_outcomes.py` diff.
- That the review worktree's code equals `7770a8fc` after the head moved.

Analytic (read, not run):

- The consumer enumeration for `EvidenceContribution.side`, the payload and the formatter.
- The runner's pending map and flush.
- The equivalence argument C7.
- Persistence, WebSocket and frontend unchanged.
- The scorer and replay plumbing.
- C5, C8, C9, C10 and C11, and the `replay_ledger` header claim inside F1.

Not checked by this leg:

- The full suite, whole-tree ruff, Appendices A and B, the 25 plan mutants, vale, and the red
  failure counts of R1 and R2. All are recorded by the dispatcher.
- The combined suite with 7b.
- Delivered-message behaviour under the session budget (Q2).

---

The sections below are the running record from checkpoints 1 to 3, kept as written except for
the N11 section, which now carries its executed result.

## Working notes (checkpoint 1, analysis by reading)

### Consumers of `EvidenceContribution.side` in `src/` (analytic)

Enumerated by grep and reading. Only three readers:

1. `BiasLedger._describe` (`ledger.py:503-511`), the changelog marker ` (LONG, counted for SHORT)`.
2. `EpisodeEmission.build` (`episode_emission.py:152-203`), `confirming_side=fresh.side`.
3. `EpisodeEmission.reasoning` (`episode_emission.py:73-89`), the narrative marker when
   `confirming_side != side`.

Readers of the fresh contribution that do NOT read `.side`: the gate row
(`core/models.py:846-879`, `fresh_type` only), the `episodes.emission_check` log line
(`runner.py:726-784`, `fresh_type` only), the gate `reason`. The WebSocket serializer's
`_PASSTHROUGH_KEYS` (`websocket/serializers.py:386-399`) omits `confirming_side` by design (D8, P19).

### Formatter condition (analytic)

`signal.get("confirming_side") not in (None, signal_type)` (`telegram/formatters.py`, `format_signal`).
For episode payloads `signal_type` is always the decision side and `confirming_side` is always
LONG/SHORT, so FADE renders only for a faded BREAK_ACCEPT. A historic payload with no key yields
None and renders unchanged.

### Runner (analytic)

`_feed_ledger` (`runner.py:694-724`) calls `filing_side` inside the same try as `observe`. EXPIRED
files nothing but still marks `filing_side(event)` pending, which for an EXPIRED event is
`event.side` (the fade applies to PROMOTED only). An unknown side raises in `observe` before
`filing_side` runs, so `episodes.ledger_failed` fires with `event.side`, unchanged from before.

### Scripts (analytic)

- `score_ledger_output.shipped_configs` pins the fade OFF in every regime, and `ba_flip_promoted`
  reproduces it through `_flip_promoted_break_accept`. `replace` is imported at `:21`.
- `replay_ledger.main` builds `LedgerConfig(**overrides)`, so the fade is ON by default there, and
  `_report_verdict_races` prints the fade line and races PROMOTED BREAK_ACCEPT on the filing side.

## Composition results by reading (checkpoint 2, analytic unless marked)

- **Startup with no YAML change.** `load_episodes_config` builds over every `LedgerConfig` field
  (`config.py:702-721`), and `_pick` (`config.py:574-583`) maps a template value of None to the
  dataclass default. All three templates carry an `episodes:` block with no fade key, so the flag
  resolves to True and nothing raises at boot. Now executed, see E2.
- **One production ledger.** `main.py:2604-2617` builds a real `BiasLedger` and hands the same
  object to `EpisodeRunner`; no fake or spy ledger reaches production.
- **Persistence.** `save_signal` (`signals/repository.py:41-67`) writes `payload=signal` as JSON
  with no schema, so the new `confirming_side` key needs no migration.
- **Frontend.** `signalCard.ts:58` prints `bias_reasoning` verbatim, `markerCardContent.ts:172-177`
  prints it without recomposing, and `overlays/data.ts:143` uses the confirming level only for the
  tether. Nothing parses the narrative or the changelog marker.
- **Other scripts.** `score_episode_outcomes.py:282-375` scores detector episodes on their own
  side, which measures detector quality rather than ledger bets, and stays correct.
  `signal_review_dossiers.py` dumps raw columns. No other script rebuilds ledger state.
- **`replay_episode_dedup.py` keys.** `load_actual` keys on `(bar_key, signal_type,
  confirming_at)` and `replay_key` on `(bar_key, arm.side, arm.at)`; for a faded row both carry the
  decision side, so the join stays consistent.
- **Equivalence (analytic).** Not evaluating the episode's own side for a faded BREAK_ACCEPT
  cannot change emits: the faded contribution lands in the opposite case, so the own case gained
  nothing that could newly satisfy its conviction.
  *Refined at checkpoint 3 (analytic):* with one half-life for every contribution, a case's total
  is a fixed constant times `2^(-t/h)`, so its sign never changes and its magnitude only shrinks;
  `_prune` runs only on the case being filed (`ledger.py:559-582`, called from `observe:353`), so
  the own case cannot jump either; `_spent` is per case. The one exception is the confirming-side
  floor in `_fresh_confirmation` (`ledger.py:490-494`, `_FUTURE_TOLERANCE_S = 2.0` at `:51`): a
  positive stamped more than 2 s ahead of an earlier evaluation can become eligible later without a
  new filing. That is a pre-existing property of "evaluate only the cases that moved", identical
  for every episode type, and the fade does not change it. Not a finding.

## Executed results (checkpoint 3)

All Python ran from the worktree with `$env:PYTHONPATH="src"` and `PYTHONDONTWRITEBYTECODE=1`,
output captured to UTF-8 files in the session scratchpad. HEAD `934ece12`, whose `src`, `scripts`,
`tests` and `config` trees equal `7770a8fc`.

### E1. File-scoped pytest on the eight changed test files (executed)

`python -m pytest tests/episodes/test_episode_runner.py tests/episodes/test_ledger.py
tests/episodes/test_ledger_config.py tests/scripts/test_replay_ledger.py
tests/scripts/test_score_ledger_output.py tests/signals/test_episode_emission.py
tests/test_telegram_formatters.py tests/websocket/test_signal_bias_keys.py -q`:
**397 passed in 8.28 s, exit 0.** The full suite was not re-run (budget rule); the plan records
8159 passed, 1 skipped, 26 deselected on `7770a8fc`.

### E2. Template load probe (executed)

`load_episodes_config(load_template(path))` over `template_path_by_product()`:

| Product | Template | `fade_promoted_break_accept` | `conviction_threshold` | `emission_enabled` |
|---|---|---|---|---|
| ES | `es-draft.yaml` | True | 0.40 | True |
| GC | `gc-default.yaml` | True | 0.36 | True |
| NQ | `nq-draft.yaml` | True | 0.32 | True |

So with no YAML edit the fade is live, and emission is armed, on all three products at the first
process start after a deploy that carries this image. That matches K1 and P16.

### E3. Veto composition (executed)

A real `BiasLedger` (`conviction_threshold=0.01`), both episodes resolved at the same instant T0,
each case evaluated at T0. P = PROMOTED, I = INVALIDATED, E = EXPIRED.

| Scenario | Fade | LONG | SHORT |
|---|---|---|---|
| S1 BA LONG P + SRR LONG I | on | no emit, conviction 0.00 | **emit**, fresh BA LONG P |
| S1 | off | no emit (vetoed), 0.05 | no emit, 0.00 |
| S2 BA LONG P + SRR SHORT I | on | no emit, 0.00 | no emit (vetoed), 0.05 |
| S2 | off | **emit**, fresh BA LONG P | no emit, 0.00 |
| S3 BA LONG P + BA LONG I | on | no emit, 0.00 | **emit**, fresh BA LONG P |
| S4 BA LONG P + SRR LONG P | on | **emit**, fresh SRR LONG P | **emit**, fresh BA LONG P |
| S5 BA SHORT P alone | on | **emit**, fresh BA SHORT P | no emit |
| S6 BA LONG E alone | on | no emit | no emit |

Reading: the contradiction veto is per case, so the fade moves it by direction. A failed LONG
setup (S1) no longer vetoes a faded LONG break, because both now point SHORT; a failed SHORT setup
(S2) now vetoes it, because they disagree. That is consistent with the thesis D565 approved, and
the plan does not discuss it anywhere, so it is recorded here rather than as a finding. S4 is C2
below: two opposite arms from one cycle. S6 confirms EXPIRED files nothing.

### E4. Payload, narrative and Telegram header of a faded emission (executed)

One PROMOTED BREAK_ACCEPT LONG at 3400 through a real ledger, `changelog("SHORT")`, then
`emission_check("SHORT")`, `EpisodeEmitter.build`, `to_signal`, `format_signal`:

- `reasoning`: `short case 0.10, up from 0.00: BREAK_ACCEPT PROMOTED (LONG, counted for SHORT) at
  3400 (+0.10)` then a newline and `Confirmed by BREAK_ACCEPT PROMOTED (LONG, counted for SHORT) at
  3400, 0s old.`
- payload: `signal_type` SHORT, `confirming_side` LONG, `episode_type` BREAK_ACCEPT,
  `level_price` 3400.0.
- header, faded payload: `EPISODE BREAK ACCEPT FADE EP250826NY1 - SHORT GCZ6` (after the side
  glyph).
- header, same payload with `confirming_side` removed (a historic row): `EPISODE BREAK ACCEPT
  EP250826NY1 - SHORT GCZ6`.
- header, same payload with `confirming_side` equal to `signal_type`: `EPISODE BREAK ACCEPT
  EP250826NY1 - SHORT GCZ6`.

So a historic payload renders exactly as before, and FADE appears only on a faded one.

### E5. Unknown side (executed)

A PROMOTED BREAK_ACCEPT with side `BUY`: `observe` raises `KeyError: "unknown ledger side 'BUY';
the cases are ['LONG', 'SHORT'] ..."`, and `filing_side` returns `BUY` unchanged. D3 holds.

### E6. Opposite-side arms on the stored tape (executed, read-only DB)

`score_ledger_output.replay_regime` over 3800 rows of `public.pattern_episodes`
(2026-08-25T18:20Z to 2026-09-14T09:22Z), shipped thresholds (ES 0.40, GC 0.36, NQ 0.32,
freshness 900 s), with the fade pinned off (`shipped_configs()`) and with it on (`replace(...,
fade_promoted_break_accept=True)`). For each arm, is there an arm on the OTHER side on the same
instrument within the window?

| Regime | Arms | BA-confirmed arms | Opposite arm within 300 s | 900 s | 1800 s | Same cycle |
|---|---|---|---|---|---|---|
| fade off | 496 | 111 | 109 | 172 | 219 | 0 |
| fade on | 518 | 115 | 125 | 198 | 233 | 0 |

Caveat: the replay has no per-session emission budget (production caps at 3 per session) and
treats emission as enabled, so these are arms, not delivered messages. What it does show: an
opposite arm within 15 minutes is a pre-existing property of the ledger (172 of 496 with the fade
off, 35%), and the fade raises it modestly (198 of 518, 38%). No two opposite arms landed in one
cycle in either regime over this tape.

## Seam mutant N11 (analysed at checkpoint 3, executed at checkpoint 4)

**N11.** `EpisodesTemplate.fade_promoted_break_accept: bool | None = False` instead of `None`
(`products/templates.py:256`). `_section` builds the section with `cls(**data)`
(`templates.py:311`), so every shipped template, whose `episodes:` block has no fade key, would
hand `_pick` a False, and `_pick` returns any non-None value (`config.py:574-583`). Production
would run with the fade OFF on all three products.

Why the existing tests looked blind to it (analytic at checkpoint 3, confirmed by execution at
checkpoint 4):

- `test_the_fade_defaults_on` (`test_ledger_config.py:172-173`) calls `load_episodes_config(None)`,
  which never builds an `EpisodesTemplate`. Production never takes that path: `main.py:2605` passes
  the product's loaded template.
- `test_the_template_can_turn_the_fade_off` (`:176-184`) writes an explicit `false`, which the
  mutant does not change.
- `test_template_section_overrides_the_default` (`:407-413`) omits the key but asserts only
  `conviction_threshold` and `decay_half_life_s`.
- `shipped_configs()` pins the fade off, and `_parse_thresholds` reads the threshold only, so the
  scorer and replay tests cannot see it. Grep finds no episodes coverage in
  `test_config_golden_snapshot.py`, `test_analysis_template.py` or `test_wp8_boot_smoke.py`.

**Executed result:** survived 494 tests in 13 files; the probe showed all three shipped templates
resolving the fade to False under the mutant. Recorded as **F1** above, with the killing test.
