# AI prompt refresh: is the prose the model reads still true, and what does it not know?

Operator, 2026-09-06: *"since the repo has changed quite a lot from the last time we had ai generated
briefs, I was wondering if it was necessary to change the prompts and skills and other relevant files
that influence the Ai, since we are bringing it back online ... we also have the market dynamics
ledger ... there may be some gaps we could find in there, so its more of an exploratory task."*

Exploratory. The deliverable is a findings report and a proposed change list, not edits: prompt
prose is doctrine the trader reads through the brief, so every change to it comes back to the
operator. Nothing under `skills/`, `config/` or `src/booksmart/ai/` is edited by this task.

## STATUS

**STATUS:** IN PROGRESS, four legs running.
**LAST UPDATED:** 2026-09-06, second pass, legs dispatched.
**DONE:**
- Premises measured (section 1), spec written.
- Dispatched, 2026-09-06, the four legs of section 3 in one turn, all Opus at high, each reading
  this file first. **Commit under review:** `76d6847e`; legs cite `file:line` against it, so
  resolve a citation with `git show 76d6847e:<path>`, not the working copy. **Report paths:**
  `docs/ai-prompt-refresh/2026-09-06/leg-a-macro.md`, `leg-a-trader.md`, `leg-a-specialists.md`,
  `leg-b-ledger-gaps.md`. **Did a leg leave anything behind:**
  `ls docs/ai-prompt-refresh/2026-09-06/`. Peers `ea` and `99` told the trees are being read.
  `ea` answered: no moves under `skills/`, `src/booksmart/ai/` or `config/templates/`; in-place
  edits to `orchestrator.py` are coming from its signal Q1/Q2 implementer (`d284cbac` base), so a
  working-copy line in that file may drift from `76d6847e`; and it is allocating **D519 and D520**,
  so any row this task takes is D521 or above, after the usual grep.
- **Leg B landed**, `leg-b-ledger-gaps.md`, 408 lines, not ignored (`git check-ignore` exit 1).
  Its own count: 29 of 46 entries prompt-relevant; taught 5, partly 8, gap 14, contradicted 2.
  Unread past the summary until the other three land.
- **Leg A-trader landed**, `leg-a-trader.md`, 212 lines, not ignored. Its own count: 14 stale,
  11 true, 3 unverifiable. Worst two by its ranking: the whole stop/target authoring contract in
  `trader_expert.md` is dead against `orchestrator.py:3641` and makes the model refuse to emit on
  geometry the runtime overwrites anyway; and `trader_expert.md:290` states a 20-bucket SVI defer
  against `directional_min_buckets: 5` in all three templates. Unread past the summary.
**NEXT:** wait for legs A-macro (its file is on disk but the leg has not returned; do not read or
commit it until it does) and A-specialists. A leg that returns without its file is re-dispatched,
not resumed. Then adjudicate into `findings.md` in the same directory, section 4, and bring the
change list to the operator.
**DECIDED:**
- Read-only. No prose is changed by this task (reason above).
- Four legs, all Opus at high: three staleness legs split by skill family, one gap leg over the
  ledger. Judging whether a claim is stale is reasoning, not extraction, so no Sonnet leg.
- Legs read the GC fork and diff to ES and NQ, rather than reading three near-copies (section 1,
  fork drift).
**OPEN:**
- **What "back online" means.** DE-59 (D515) measured the reference LLM's DIRECTIVE as worse than
  mech on held-out skill. If the LLM returns to write the narrative brief while mech keeps the
  directive, nothing here conflicts with D515. If it returns to write the directive, D515 says the
  measurement does not support that. The operator's call; this task only flags it. The refresh is
  needed either way, because the specialists (`AI_SPECIALIST_ENABLED=false` today) read the same
  prose.
- Whether the product skills are loaded at boot in `mech` mode (a crash-loop hazard on an unresolved
  token even when no LLM call fires). Leg A-macro measures it.

## 1. Premises

| claim | label | evidence | date |
|---|---|---|---|
| The LLM last authored the hourly brief canonically before 2026-07-19 | measured | `staging_mech_directives` by `brief_mode`: `mech_shadow` 680 rows 07-19 to 08-05, `shadow` 6 rows 07-20, `mech` 1,753 rows 08-05 to 09-04; no staging row exists for the `llm` era, so it precedes the table | 2026-09-06 |
| Today no LLM call fires for the brief and the specialists are off | measured | `docker inspect booksmart-booksmart-1` env: `AI_BRIEF_MODE=mech`, `AI_SPECIALIST_ENABLED=false`; `orchestrator.py:2697-2698` makes no reference call in `mech` | 2026-09-06 |
| The repo has moved substantially since the LLM era | measured | `git rev-list --count --since=2026-07-19` per path: `src` 465, `src/booksmart/ai` 89, `indicators` 75, `signals` 67, `heatmap` 28, `config/templates` 31, `skills` 21 | 2026-09-06 |
| The brief skill was last edited 2026-08-22 and the prompt builder 2026-08-28 | measured | `git log -- skills/*/market_macro.md` head `5e88a18d`; `-- src/booksmart/ai/prompt_builder.py` head `b582e884` | 2026-09-06 |
| The prose the model reads is about 7,200 lines | measured | `wc -l`: `trader_expert.md` 1,049 to 1,057 per fork, `market_macro.md` 860 to 870, `options_flow.md` 209 to 216, `skills/specialists/*.md` 1,227 total | 2026-09-06 |
| The three product forks are near-copies | measured | `diff` differing lines gc-es / gc-nq / es-nq: `market_macro` 193/196/149, `trader_expert` 93/96/67, `options_flow` 62/85/61, against 860 to 1,057 lines each | 2026-09-06 |
| The ledger holds 46 entries, 8.1 to 8.46 | measured | `grep -c "^## 8\." docs/market-dynamics-ledger.md` | 2026-09-06 |
| Prompt prose is pinned by a byte-identity gate, so a prose edit needs a re-pin with provenance | mechanism | `tests/ai/test_wp4_prompt_byte_identity.py:12-15,38`; procedure in `docs/prompt-hash-provenance.md` (579 lines) | 2026-09-06 |
| `skills/` and `config/` are live bind mounts, read once and cached | mechanism | `AGENTS.md` premise traps; an edit is a deploy at the next process start | standing |
| Absorption-at-level, volume profile and the four-dimension count are already aligned between prose and code | measured | `tests/ai/test_skill_dimension_ledger.py`, 24 passed 2026-09-06; `7a9cf830` | 2026-09-06 |

## 2. The two axes

**A. Staleness.** For every concrete claim the prose makes about the system (a field name, a section
tag, a threshold, a mechanism, a suite, a unit, a cadence), is it still true of the code at HEAD?
The join key is what the prompt actually renders: the `<section>` tags and field names produced by
`prompt_builder.py`, `context_engine.py`, `mech_inputs.py` and `specialists/adapters.py`. A claim
about data the model is no longer shown, or shown under a different name or unit, is stale. Known
churn to check against, not a complete list: VALUE_REJECT is ON (memory, reversed); SVI gates are
per-product tokens (D246) and SVI is signed, not VPIN; the iceberg suite is deleted and refill
detection lives in `indicators/liquidity/refill.py` (D358); `sample_count` changed meaning at the
F14 deploy; heatmap bands were re-based to a 2048-row band today (`46520b6e`, `edbe16b3`); the COB
regime block was taught to `skills/specialists/liquidity.md` on 2026-09-04 (`2006322e`); the
mech directive now owns the directive fields the prose may still tell the model to author.

**B. Gaps.** For each ledger entry 8.1 to 8.46: would its finding change what the model should
conclude from data it is shown? If yes, does any skill file teach it? Many entries are about
emission thresholds, persistence outages or ATR computation and do not bear on the prompt; the leg
says so per entry rather than skipping them. Ledger 8.8 ("value does not vote") is the worked
example of an entry that reached the prose; 8.16/8.30 (four in five absorption events resolve to
nothing) and 8.19 (no sweep class shows edge) are candidates that may not have.

## 3. The legs

All four read this file first, then work against `git rev-parse HEAD`. Read-only: no edits under
`skills/`, `config/`, `src/`. Each writes ONE report to its path, and the report is the deliverable;
the return message is a five-line summary. Every finding cites `file:line` and carries one of
**stale** / **true** / **unverifiable** (A) or **gap** / **taught** / **not prompt-relevant** (B),
with the grep or command that established it. No finding without a command.

| leg | scope | report |
|---|---|---|
| A-macro | `skills/gc/market_macro.md`, diffed to es/nq; the brief path in `prompt_builder.py` (`build_brief_prompt` and what it renders), `context_engine.py`; also answer OPEN 2 (are skills loaded at boot in mech mode) | `leg-a-macro.md` |
| A-trader | `skills/gc/trader_expert.md` and `options_flow.md`, diffed to es/nq; the signal path in `prompt_builder.py`, `mech_inputs.py`, `signals/` field names | `leg-a-trader.md` |
| A-specialists | `skills/specialists/*.md` (6 files) against `specialists/adapters.py`, `fusion.py`, `registry.py`, the `{{token}}` substitution table, and the indicator each one describes | `leg-a-specialists.md` |
| B-ledger | `docs/market-dynamics-ledger.md` 8.1 to 8.46 against all 15 skill files | `leg-b-ledger-gaps.md` |

**Token discipline for the legs.** Read the GC fork whole, then `diff` to ES and NQ and read only
the differing hunks. Grep the code for each claim rather than reading modules whole. Do not read
`orchestrator.py` (4,202 lines) top to bottom; grep it. Do not open `docs/work-inventory.md` except
by `Grep` for a `Dnnn`.

## 4. Adjudication

After the four reports land: one `findings.md` in the same directory, in three tables. (1) Stale
claims, ranked by how wrong the model's read would be if it believed them. (2) Gaps, ranked by how
much the ledger finding would change a read. (3) The proposed change list, each item naming the
file, the claim, the replacement, and the ledger or D-number that grounds it. Then to the operator,
because it is doctrine.
