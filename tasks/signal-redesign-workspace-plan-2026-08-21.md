# Signal redesign workspace: build the artifact into the shared design page

The operator is opening a redesign of signal generation (observation layer, episode
detectors, running bias/conviction state, decision matrix with calibrated
probabilities). Before any of that is designed in earnest, the shared workspace gets
built: the regime-cascade artifact is extended with per-indicator "what the system can
see" sections and the redesign concepts, so operator doctrine can be captured against
it indicator by indicator. This file is the plan and the progress log for that build.

## STATUS

STATUS: exploration in flight; plan body not yet written
LAST UPDATED: 2026-08-21, dispatch turn

DONE:
- (this file is the first committed artifact of the task)

NEXT:
- Three read-only Explore subagents are in flight ON SONNET (first dispatch inherited
  the expensive session model; operator asked for token-efficient routing mid-turn, so
  all three were stopped early and relaunched on Sonnet — extraction-grade work per
  the standing routing rule; the plan authoring stays on the strong model). Results
  return in-conversation; they write no report files. If this session dies before the
  plan body below is filled, re-dispatch on Sonnet with these scopes:
  1. **Doctrine hunter** — recover VERBATIM the pulling/stacking-vs-distance-from-price
     liquidity doctrine from a past session. Sweep `docs/market-dynamics-ledger.md`,
     `src/booksmart/indicators/liquidity/dynamics.py`, `docs/heatmap-poc-plan.md`,
     repo-wide greps (pulling / stacking / spoof / replenish / marker_state /
     heatmap_dynamics), `docs/archive/fable_sessions_export.jsonl`, `skills/`,
     `tasks/`, `frontend/contract/ws_contract.json`.
  2. **Flow-side vocabulary** — exact states, events, thresholds and ctx payloads of
     `svi`, `delta`, `absorption`, `large_trades` (producer wiring at
     `src/booksmart/ai/context_engine.py:126-188`).
  3. **Book-side and classifiers** — liquidity heatmap levels / targets /
     removed_levels / cob_blocks / level_reaction, `volume_profile`, options and
     `HedgingPressureModel`; plus the `classify_panel_findings` module per key,
     answering explicitly whether any mech classifier reads beyond its own payload
     (the cross-input question), what the `ladder` supplies, what parity logging
     records, and confirming the volume_profile classifier is degraded-only.
- Then: spot-verify the decisive citations with direct Reads, write the full plan into
  this file, and present it to the operator. No implementation until approved.

DECIDED:
- The artifact at https://claude.ai/code/artifact/1a95722d-6928-4b63-890f-b6751bb04f7d
  is the shared workspace. The build extends it in place: same URL, favicon stays, the
  title stays "The Regime Cascade". One page, with a small table of contents added.
- A weaker model implements. Consequence, set by the operator: every market-dynamics
  claim and every interpretive sentence appears VERBATIM in this plan, and
  precision-critical code facts appear as copy-blocks anchored on identifiers. The
  implementer transcribes and assembles; it never authors a market claim. A fact the
  plan does not carry is a stop-and-ask, not a gap to fill.
- Scope: all seven wired indicator sections (svi, cumulative delta, absorption,
  liquidity + dynamics, large trades, volume profile, options) plus a
  redesign-proposal part, in one build. The operator can trim at plan review.
- The pulling/stacking-vs-distance doctrine goes into the liquidity section and is
  reused as the worked episode-detector example in the redesign part.
- Chat-first: this task changes no repo code. The only repo write is this spec file.
  Doctrine agreed in later chat turns is recorded to `docs/market-dynamics-ledger.md`
  per the standing ledger rule, in the turn it is agreed.

OPEN:
- Where the pulling/stacking doctrine actually lives and its exact text (agent 1).
- Whether the mech classifiers consume the cross-input matrix (agent 3). The
  artifact's "more from specialists" framing depends on the answer.
- Whether the operator trims the redesign part out of the first build.

## Plan body

(Written after exploration returns. Planned shape, so a cold reader knows what this
file becomes:)

- **Part four of the artifact: what each indicator can see.** Seven sections, each
  carrying: a mechanism paragraph; a vocabulary table of states, events and fields,
  verbatim from code; what survives to the vote today (the funnel); a seeded "how I'd
  read it" interpretation; numbered questions to the operator so chat replies can
  reference them.
- **Part five: the redesign on the table.** Observation layer, episode detectors,
  bias ledger with decay and trigger-gated emission; the mechanical-vs-LLM position;
  compute and RAM cost numbers; calibration-first probabilities; the
  pulling/stacking worked example.
- **Process note near the masthead**: how the page is used, and that agreed doctrine
  is recorded to the ledger, not only the page.
- Implementer contract, publish mechanics (URL redeploy from a different session),
  and the verification checklist are written with the full plan.
