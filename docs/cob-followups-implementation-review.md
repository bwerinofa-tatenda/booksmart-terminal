# COB follow-ups (D499/D501) - implementation phase review

```
STATUS: in progress
LAST UPDATED: findings 1 and 2 verified and written (the re-render premise, and
              regime_since still reaching the model)
TOOLS: Bash WORKS (side-effect probe: Bash wrote scratchpad/bashprobe.txt,
       PowerShell Test-Path found it and read back `probe-r7k2m9`). PowerShell
       WORKS. Read/Grep/Glob work. Python runs under PYTHONPATH=src. So every
       claim here is measured unless it says "analytic".
CHECKED: all five commits read with `git show`; dynamics.py get_summary /
         on_frame / _detect_regime / reset_session at db67eae1; heatmap.py
         on_book_update + get_dynamics_summary + get_heatmap_summary;
         main.py ws loop cadences; serializers.py cob block; CobModule.tsx,
         FlowPage.tsx, useFlowLive.ts, guards.ts, events.ts; runtime.py
         _render_evolution_block + registry.py OWN_PAYLOAD_KEYS; core/models.py
         LiquidityRegimeModel; D501 row; docs/cob-followups-council.md head.
CONFIRMED: F1 (major, the "no ticker so no resolution cost" premise is false),
           F2 (major, regime_since is still repr'd into the specialist prompt
           as a bare epoch, so D499 item 1's original defect is not closed, and
           the commit message's stated reason for keeping it is false).
OUTSTANDING: negative/stale dwell reachability (replay loop, out-of-order
             frames, roll); clamp layer; test quality under D497; the two
             mutation matrices; the test_replay.py F10 docstring claim; the
             two deploy-window arms.
```

Subject: the implementation half of the D499/D501 COB regime follow-up batch.
Five commits, reviewed against `tasks/cob-regime-followups-2026-09-02.md` and
`docs/cob-followups-council.md`.

- `a2dabda7` backend red
- `c71a3cce` backend green
- `6edf576b` frontend red
- `5ec76aaf` frontend green (wire + guard + chip)
- `db67eae1` the arm the mutation pass bought

## Findings

### [major] F1 - the premise that justifies the whole design is false: `CobModule` re-renders every 5s, not every 10s

`docs/work-inventory.md:527` (D501), `5ec76aaf` commit body, and
`tasks/cob-regime-followups-2026-09-02.md` all rest the "a duration costs zero
resolution" conclusion on one claim:

> `setInterval` appears once in the flow feature, at `RegimeModule.tsx:129`, and
> not in `CobModule`, so the chip re-renders only on the ten-second broadcast and
> the epoch NEVER animated.

The inference does not hold, and the conclusion is refutable by reading the
parent. Measured chain, at `db67eae1`:

- `frontend/src/features/flow/FlowPage.tsx:116` renders
  `<CobModule cob={live.cob} markers={live.markers} decimals={decimals} />`.
  `CobModule` is a plain `export function` (`CobModule.tsx:102`) with no
  `React.memo`, so it re-renders whenever `FlowPage` does.
- `FlowPage.tsx:95` is `const live = useFlowLive(product, true)`. That one hook
  owns eleven `useState` cells and sets them from **six** subscriptions
  (`useFlowLive.ts:198-254`): `DELTA`, `SVI`, `REGIME_UPDATE`, `COB_SNAPSHOT`,
  `LIQUIDITY_MARKER`, `KILLZONE_UPDATE`. Any of them re-renders `FlowPage`, and
  therefore `CobModule`.
- `src/booksmart/main.py:5574-5599` is `regime_ws_loop`, `await asyncio.sleep(5)`.
  Its handler calls `setRegime(parseRegimeTimeframes(...))` and
  `setRegimeAnchors(parseRegimeAnchors(...))`, both of which return **fresh
  objects**, so React's `Object.is` bail-out never fires and the re-render is
  guaranteed. `volume_profile_ws_loop` and `killzone_ws_loop` add 30s ticks.

So the epoch **did** animate, at a 5s floor rather than never, and the change is
a resolution trade rather than the strict improvement it is recorded as: below
60s `fmtDwell` prints whole seconds, and the displayed dwell now goes from at
most 5s stale to at most 10s stale.

`RegimeModule.tsx:129`'s `setInterval` really is local (it drives a
`setNowMs` `useState` inside `RegimeModule`), so that half of the claim is
right; it is the "therefore" that is wrong.

**Why it still matters even though the decision survives.** The trade is a good
one: D499 already measured the sub-60s band at ~3.2% of wall time on GCZ6, and
5s-vs-10s staleness there is nothing beside a feed-lag error the same council
measured at 1,440-2,791s. But D501 is the durable record, it is written as a
measured fact, and it is the sentence that will be quoted the next time somebody
asks whether the chip can carry a live-ticking number. Per this repo's own "no
claim without a command", a false premise in a `Dnnn` row is the finding.

*Suggested fix:* correct D501's item-4 clause to say the chip re-renders on
every `useFlowLive` subscription (5s floor from `REGIME_UPDATE`), and restate the
disposition as "10s staleness in the sub-60s band is accepted, against a
cross-clock error three orders larger". No code change.

### [major] F2 - `regime_since` still reaches the model as a bare unitless epoch, so D499 item 1 is not closed; and the stated reason for keeping it is false

`5ec76aaf`'s commit body: *"regime_since stays in the summary because the
research column is written from it."* There is no such column.

Measured:

- `git grep regime_since db67eae1 -- src/ scripts/ alembic/` returns
  `dynamics.py:135,744,802,839,840,843,844` and nothing else. Line 840 is the
  emission itself; 843-844 read `_regime_since`, the attribute, not the summary
  key. So inside `src/` the summary key has **zero** readers.
- `core/models.py:353-368` `LiquidityRegimeModel` has columns `timestamp`,
  `instrument`, `regime`, `previous_regime`, `bid_imbalance_ratio`,
  `near_imbalance_ratio`, `confidence`, `signal_horizon`, `window_seconds`,
  `sample_count`, `window_fill_pct`. No `regime_since`. That table is written by
  `recorder/batch_writer.py:99` from `LiquidityRegimeEvent`, which the marker
  builds inline at the transition - not from `get_summary()`.
- `docs/cob-followups-council.md:51` gives a *different* reason - "`regime_since`
  stays for the chip" - and council finding #4 on line 66 is what removed the
  chip's reader. The two collide, and nothing re-derived #1's reason after #4
  landed. The commit message then supplies a third reason that is not true of
  the tree.

**The consequence is worse than a dead field, and it is the batch's own subject.**
`context_engine.py:151-154` puts the whole `get_summary()` dict into
`ctx["heatmap_dynamics"]`; `registry.py:268` lists `heatmap_dynamics` in
`OWN_PAYLOAD_KEYS["liquidity"]`; `runtime.py:701-706` renders each owned field as
`f'<field name="{field}">{value!r}</field>'`. Measured by running it:

```
PYTHONPATH=src python -c "from booksmart.ai.specialists.runtime import SpecialistRuntime; ..."
<evolution key="liquidity" ts="2026-09-04T00:00:00+00:00">...<field name="heatmap_dynamics">{'regime': 'UPTREND', 'regime_confidence': 0.7, 'regime_shift_ticks': 3.8, 'regime_shift_basis': 'avg', 'regime_since': 1756795200.0, 'regime_dwell_seconds': 742.5, 'signal_horizon': 'SESSION', 'regime_window_seconds': 3540.0}</field>...
```

`'regime_since': 1756795200.0` is still in front of the model, which is verbatim
the defect D499 item 1 was raised on (`tasks/cob-regime-badge-2026-09-01.md:1742`
quotes that same repr).

And it lands the shipped design on the exact property the council rejected the
alternative for. D501: *"REJECTED: leg A's proposal to ADD the ISO beside the
epoch... It supplies the unit and leaves the wrong subtraction available to
anything downstream; a second representation of a fact whose first
representation is the hazard is not a fix."* Keeping `regime_since` leaves that
same wrong subtraction available: `ts` (server wall clock, `runtime.py:700`)
minus `regime_since` (exchange clock) is two fields of one prompt apart, and it
is the feed-lag-inflated answer the batch exists to remove. The batch removed
the hazard from the browser and left it in the payload it was actually reported
against.

*Suggested fix:* either drop `regime_since` from `get_summary()` in the same
change (design rule "replace, do not accumulate"; the epoch now has no reader at
all), or keep it and give it the treatment council #11 gave `signal_horizon` -
an honest recorded exception plus a correction to the commit message's false
"research column" reason. Dropping is the smaller change and closes item 1.

## Refuted

(none yet)

## Open questions

(none yet)

## What I verified

- Toolset probe: Bash executes (side effect confirmed from PowerShell).
- `PYTHONPATH=src python` renders the liquidity evolution block (F2's evidence).
