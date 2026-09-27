# From the Tower session, 2026-09-23

Session 2d38f8b0 wrote the Tower design. Uncommitted, as asked.

**Labels.** A `file:line` was measured today. `design` is `tasks/tower-design-2026-09-11.md`,
`rulings` is `tasks/operator-rulings.md`, and `intel` is `tasks/intel-app-design-2026-09-01.md`.
**CONTEXT-ONLY** means no file holds it. The source is this session's transcript,
`~/.claude/projects/C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal/2d38f8b0-ed42-4fce-9575-fdd459d52d73.jsonl`,
lines 5154 and 5393 (grep `TD9 backend additions` or `| TO1 |`).

## 1. State of the design

- **On disk:** untracked, sections 1.1 to 1.4 only. It has no `## CONTRACT` and was never reviewed
  or frozen. The Codex plan leg never launched (`design:5-6`). There's no `tasks/tower-plan.md`,
  worktree, or artifact (`design:25`).
- **TD1** exists only as the notice at `design:27-32`: no npm workspace, with `apps/tower` and
  `packages/kit` under `frontend/`, resolved by path aliases. Its reasons are CONTEXT-ONLY.
- **Decided, never written (CONTEXT-ONLY):**
  - TD2 to TD8: the kit's contents; one vitest config; copy, deploy, verify, then remove; a Caddy
    `/tower/*` route to a new read-only mount; a deploy that keeps both rollbacks; sign-in
    unchanged; hand-drawn SVG charts and no chart library.
  - TD9, backend, none of it built: (1) a `_WIRE_COLUMNS["mech_directives"]` entry that keeps
    `inputs_json` off the wire (none at `src/booksmart/websocket/history_api.py:1007`); (2) a LEDGER
    domain and topic over the existing `ledger_gate_decisions` (`src/booksmart/core/models.py:322`);
    (3) a migration persisting what `broadcast_monitoring` sends
    (`src/booksmart/telegram/bot.py:679`), with its domain and topic, plus a `system_metrics`
    domain; (4) `get_signal_performance` implementing P1 to P10 (absent from `src/`).
  - TD10 to TD14: design system, the removal's scope, browser checks, test resilience, integration.
  - Phases P0 to P7, which aren't the P1 to P10 definitions: P0 kit prefactor; P1 copy CASE and
    SPECIALISTS; P2 hosting and deploy; P3 Intel removal; P4 TD9 items 1 and 2; P5 CASE and
    SPECIALISTS redesign, after P4; P6 MONITOR, needing item 3; P7 PERFORMANCE, needing item 4.
  - Premises F1 to F44, measured 2026-09-11, and an 18-item contract.

### Whose the TO questions are

All eleven are the operator's. `design:92` sends product, visual and wording calls there, and
TO11's Fable option needed a yes. The recommendations are mine. Only TO1, TO4, and TO11 are on disk
(`design:62-64`, `:88`).

| TO | Question | My recommendation |
| --- | --- | --- |
| 1 | The mockup read | None |
| 2 | Mockup sizes off the type scale | None |
| 3 | Green and red beyond direction | Direction only, and every coloured state also carries a word or shape |
| 4 | NO T2 handling in P1 to P10; gates phase 7 | None, doctrine |
| 5 | `DESIGN.md` Do's and Don'ts wording | None |
| 6 | `/{gc,es,nq}/intel` after the removal | Caddy 308 to `/tower/<product>/case` |
| 7 | Rail labels, design against mockup | None |
| 8 | The CSP blocks Google Fonts, so fonts ship as files | None, follows TO1 |
| 9 | Separate-tab passphrase | Accept; sign-in stays as is |
| 10 | Links between the apps | A same-tab link in each rail |
| 11 | The second plan leg | Closed at `design:22`, then overtaken by routing |

## 2. Operator statements not in a file

- CONTEXT-ONLY, verbatim, today: *"noted. bringing this session back online the todo list is about
  to change"*.
- No other statement on Tower (observed). One on disk is unmet: *"you will show me an artefact of
  it"* (`rulings:5836`).

## 3. Stale in the design and its sources

- **`design:5-24`:** NEXT's three questions (`:13-14`) were answered by `rulings:5947`. `design:73`
  and `:90` name Muse and `:87` Codex, and both routes are gone. Nothing rules whether the
  2026-09-12 split, with Opus building what no gate catches (`rulings:5960-5963`), survives the
  09-23 routing: no line after `rulings:7783` says "split".
- **Review cadence** (CONTEXT-ONLY): a review per phase, naming `opus-phase-reviewer`.
  `rulings:7853` replaces both.
- **`design:74`:** a plan now needs a `## CONTRACT` (D564).
- **`design:79`:** 0047 is taken (`alembic/versions/0047_narrative_shadow_envelope.py`); 0048 is
  free on main and in all eight worktrees. Allocate at freeze, not in a design. `design:79-80` cite
  a section 2 that was never written.
- ⚠️ **`intel` doesn't say its sections 1 to 3 are superseded.** The line is parked at
  `design:17-21`, so a leg reads them as current. Still valid: the section 3 rulings and P1 to P10
  (`intel:263-287`). Dead: the routing from `intel:289`, migration 0042 (`:156`), the uPlot
  fallback (`:208-210`).
- **`docs/tower-mockup.html`** (`563760be`, 2026-09-06) predates candles, both desks, and chat. Its
  SETUP tab (`:301`) is `data-page="settings"`, not trade setups.

## 4. Work that changes what Tower shows

- **candles**, worktree held (`rulings:7616`): a seventh specialist with no terminal card by ruling,
  so SPECIALISTS needs one (`tasks/tower-inputs.md:18-23`).
- **D596**, live 08:24Z: `deepseek-flash` writes the briefs the Intel reader renders
  (`frontend/src/features/intel/BriefsReader.tsx:85`). `parseBrief.ts` finds sections by header, so
  the new model's formatting decides what parses (mechanism).
- **D587:** nothing shown changes. `narrative_envelope` is absent from `frontend/src`, and the
  wire's `narrative` is hedging pressure's (`history_api.py:464`).
- **The edge screen:** round one is D595 and round two scores expectancy (`rulings:8009-8013`).
  PERF's P1 to P10 have no cost term (`intel:278-287`).
- **Break-accept** (D581, in your OPEN): its live arm changes which signals PERF counts
  (mechanism). I haven't read the other five worktrees for Tower impact.

## 5. Two desks: my read

1. **One performance definition first.** The objective is expectancy after costs
   (`rulings:8009-8010`), while P4 and P5 are cost-free modelled R (`intel:281-282`). Keep both and
   one signal shows two expectancies. It's doctrine, so it's the operator's call. I'd move P4 and P5
   to the edge screen's after-cost figure and keep P3's three buckets and P6.
2. **Sample.** P6 greys a rate below n = 20 and expectancy below 30 (`intel:283`). Split by the
   nine listed triggers (`rulings:8122-8125`) and each cell needs its own n (mechanism), so the
   automated desk opens grey. That backs `rulings:8134-8136`: persist the type on the pipeline now
   and let n build.
3. **One performance RPC.** P9 already breaks down by recipe (`intel:286`) and
   `get_signal_performance` is unbuilt, so it takes trigger type as a dimension from the start.
4. **No interim per-type view in the terminal's Intel**, which is being removed. Candles set that
   precedent (`tasks/tower-inputs.md:18-19`).
5. **AI chat** puts a per-request LLM cost behind one passphrase on the public edge (mechanism).
   The provider, what data it may send, and a cost cap are the operator's. It gets its own module,
   not a branch in `history_api.py`.
6. **Tabs.** The discretionary desk is "Case, Specs, Perf" (`rulings:8115`), while the mockup puts
   MONITOR third (`docs/tower-mockup.html:298`). "Monitor is the last tab" is a lean
   (`rulings:8116-8117`), and SETUP is last in the mockup.

Unaffected: TD1 to TD8, TD10 to TD14, and the Intel removal.

**Decide first:** the definition, the trigger taxonomy and where the type persists, v1's scope,
then chat's provider, data, and cost.

**My recommendation, a design call for the operator:** v1 is the discretionary desk and the kit as
drafted. The automated desk is layer 2, once the pipeline has n, and chat is its own later layer.

**Coordination:** agreed. The Tower plan stays paused until the operator restarts it, and your
delta lands in its files then.
