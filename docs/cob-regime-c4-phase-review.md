# C4 phase review - `51e5f6ee` feat(cob): ship the regime shift, its basis, and the dwell

```
STATUS: in progress
LAST UPDATED: python-side trace done (basis table, dwell, reset, get_summary, every
              heatmap_dynamics consumer in src/). Frontend trace not started.
TOOLS: Bash WORKS (side-effect probe: bash wrote scratchpad/bashprobe.txt, PowerShell
       Test-Path -> True). PowerShell WORKS. Mechanical gates are runnable; none run yet.
CHECKED: git show 51e5f6ee (all 10 files); plan sections 3, 4, 5, 6.1-6.4, 7, 8, 9;
         dynamics.py@51e5f6ee _detect_regime / reset_session / get_summary / __init__ /
         on_frame / _regime_scalar; heatmap.py on_book_update + get_heatmap_summary +
         get_dynamics_summary; every `heatmap_dynamics` reader in src/ (context_engine
         :151-154, :201, :334; mech_dimensions:595; prompt_builder:1540; bias_tracker:678;
         trigger:228; registry OWN_PAYLOAD_KEYS:265-282; runtime _own_payload /
         _state_digest / _render_evolution_block); BBO timestamp provenance
         (nats_feed:1241 tz-aware UTC, synthetic_feed:121 tz-aware).
CONFIRMED: F1 (below).
OUTSTANDING: frontend consumers of CobRegime/CobView.regime; persistence writers;
             scripts/; contract + snapshot fixtures; test load-bearingness; the mock
             builder coherence; the four gates. Next: grep frontend/src for CobRegime.
```

## Subject

Commit `51e5f6ee`, C4 of the COB regime badge batch (D490, plan
`tasks/cob-regime-badge-2026-09-01.md`). Claimed additive-only: three new fields on
`LiquidityDynamics.get_summary()` (`regime_shift_ticks`, `regime_shift_basis`,
`regime_since`), lifted onto the WS `COB_SNAPSHOT` `regime` block, client types widened
nullable.

## Clean so far (checked, nothing found)

- **The basis/sign contract, §3.2, all seven branches.** Verified line by line against the
  plan's table at `tasks/cob-regime-badge-2026-09-01.md:450-457`.
  `dynamics.py@51e5f6ee:677-704`: RANGE(first)→`max_shift,"max"`; UPTREND→`avg_shift,"avg"`;
  DOWNTREND→`avg_shift,"avg"`; BREAKOUT_IMMINENT→`max_shift,"max"`;
  TRANSITIONAL(+)→`avg_shift,"avg"`; TRANSITIONAL(-)→`avg_shift,"avg"`;
  else-RANGE→`max_shift,"max"`. Each matches the statistic its own `confidence` expression
  consumes on the line above it. No branch publishes the other statistic.
- **Write scoping.** `_regime_shift_ticks` / `_regime_shift_basis` at `:713-714`, outside the
  `if new_regime != self._current_regime` block. `_regime_since = timestamp` at `:720`,
  inside it. That is exactly §6.1(e).
- **`reset_session()`** `:781-783` clears all three, per §6.1(g).
- **`get_summary()`** `:816-818` guards the `None` before `.timestamp()`.
- **Every Python reader of the `heatmap_dynamics` dict selects named keys** and none
  iterates or length-checks it, so three new keys break none of them:
  `context_engine.py:201` (`active_stacking`), `mech_dimensions.py:595`,
  `prompt_builder.py:1540-1545` (`active_stacking`/`active_pulling`/two ratios),
  `bias_tracker.py:678`, `trigger.py:228`, `heatmap.py:706-709`.
- **Timezone.** `_regime_since.timestamp()` on a naive datetime would be wrong by the host's
  UTC+2 offset. It is not naive on any live path: `nats_feed.py:1241` builds `ts` as
  `datetime.fromtimestamp(..., tz=timezone.utc)`, `synthetic_feed.py:121` uses
  `datetime.now(timezone.utc)`, and the chain BBOEvent → `order_book.update_bbo` →
  `bbo.timestamp` → `heatmap.on_book_update:211` → `marker.on_frame` preserves it. Refuted
  as a finding; see the refuted list.

## Findings

### [MAJOR] F1 — C4 changes the live liquidity-specialist prompt and its cache digest, which is the routing criterion the plan used to send C2 to a council

`src/booksmart/indicators/liquidity/dynamics.py@51e5f6ee:814-818` (the three new
`get_summary()` keys) reaches the model, not only the WebSocket.

The path, all present at this revision:

- `heatmap.py:696-712` `get_heatmap_summary()` returns `get_summary()` **whole** under
  `"dynamics"`.
- `ai/context_engine.py:154` `context["heatmap_dynamics"] = heatmap_data.get("dynamics", {})`.
- `ai/specialists/registry.py:265-276` lists `"heatmap_dynamics"` in
  `OWN_PAYLOAD_KEYS["liquidity"]`.
- `ai/specialists/runtime.py:632-633` `_own_payload` takes the whole value, and
  `_render_evolution_block` (`:698-706`) emits
  `<field name="heatmap_dynamics">{value!r}</field>` into the liquidity specialist's prompt.
  `_state_digest` (`:655-659`) hashes the same `repr`.

So after this commit the liquidity specialist is shown
`'regime_shift_ticks': 3.8, 'regime_shift_basis': 'avg', 'regime_since': 1756795200.0`
inside a repr'd dict. `regime_since` in particular is a **bare Unix epoch float with no unit
and no label** in prompt text — the one representation the plan's own §3.3 argues is for the
client to subtract from `Date.now()`, not for a reader.

Why this is a finding and not a nit: §9 routes C2 to a two-model council **because** it
"changes what `prompt_builder.py:1455-1458` renders into the macro and specialist prompts.
That is the live signal path", and routes C4 to a phase review as "additive wire fields and
display". C4 also changes live prompt text, through a second path §9 does not mention, and
the plan's own §6.4 already knows about that path (`context_engine.py:154` /
`runtime.py:686-696`). The routing decision was made against an incomplete blast radius.

Failure scenario: the liquidity specialist reads a raw epoch it cannot interpret, in a
prompt whose other numbers are all in trader units (ticks, ratios, seconds-of-window). The
plausible harm is a hallucinated reading of `1756795200` as a size or a price, or wasted
attention. This is not hypothetical for this repo — the memory entry
`get-summary-reaches-the-specialist-prompt.md` records exactly this dict reaching the prompt
and a wrong constant being shown to the model.

Fix, cheapest first: either (a) publish the dwell to the model in the unit the model can use
— add nothing to `get_summary()` for the model and have the serializer alone compute
`since`, which is impossible here because the serializer reads the summary, so instead
(b) accept it and get it reviewed at the tier the plan reserves for prompt changes, or
(c) narrow what the specialist sees. Concretely, the smallest correct action is to
**escalate this commit to the C2-style council** rather than closing it on a phase review,
and to state in the D490 row that C4 also moved prompt text.

## Refuted

- **Naive-datetime epoch conversion.** `_regime_since.timestamp()` would be off by the host's
  +2h offset on a naive datetime, which on the chip reads as a 2-hour-old regime the instant
  a label fires. Refuted: every live producer of `BBOEvent.timestamp` is tz-aware UTC
  (`nats_feed.py:1241`, `synthetic_feed.py:121`), and nothing between there and
  `_detect_regime` strips the tzinfo.
