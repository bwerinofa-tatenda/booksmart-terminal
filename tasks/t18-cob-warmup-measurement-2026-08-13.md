# T18: time-in-UNKNOWN measured directly, 2026-08-13

Handoff note for the session working T18. Written in `tasks/` rather than on the T18 row because
`docs/tape-svi-sprint-2026-08-06.md`, `dynamics.py` and `heatmap.py` are all under your active edit,
and because D-numbers are colliding (see the last section). Nothing here has been applied. No code
was changed and no row was edited.

Everything below comes from container logs on the running stack. No database read was needed.

## What the label actually means

`book_regime_unknown` (`ai/mech_dimensions.py:742`) does **not** alias two states in the live path.
I expected it to fire both for "regime key absent" and for "regime == UNKNOWN"; the first branch is
unreachable in production:

- `dynamics.py:717` `get_summary()` always emits `"regime"`.
- `heatmap.py:479` `get_dynamics_summary()` is unguarded and returns that dict directly.
- `heatmap.py:659` `get_heatmap_summary()` always emits `"dynamics"`.
- `context_engine.py:151-155` sets `heatmap_dynamics` from it whenever `liquidity_heatmap` is set.

So `not isinstance(regime, str)` cannot fire unless the heatmap itself is absent, and the DEFER
reduces to exactly `regime == "UNKNOWN"`.

`_current_regime` has only three assignment sites: `dynamics.py:116` (init), `:627` (detection) and
`:688` (`reset_session`). Past the gate at `:560` every branch of `:600-620` assigns a real regime,
so detection never writes UNKNOWN. The label therefore means precisely:

> fewer than 3000 frames have been appended since construction or the last `reset_session()`.

## Measured warm-up, n=4

Wall clock from "depth streaming available" to the `Liquidity regime change: UNKNOWN -> X` line.
Boot 1 is the 06:17:29Z start of all three containers; boot 2 is GC's in-place restart at 09:10:10Z.

| run | depth up | left UNKNOWN | warm-up | effective frames/sec |
|---|---|---|---|---|
| NQ boot 1 | 06:17:48 | 06:30:20 | 12m32s | 3.99 |
| GC boot 1 | 06:18:02 | 06:31:23 | 13m21s | 3.75 |
| ES boot 1 | 06:18:04 | 06:33:16 | 15m12s | 3.29 |
| GC boot 2 | 09:10:28 | 09:28:24 | **17m56s** | 2.79 |

Two things follow.

**The 34% spread within GC is real.** Same container, same day, depth flowing normally in both cases
(the 09:24:36 window flush carries 625 MBO adds, 644 deletes and 583 modifies over 60.8s). I
predicted 09:22:58 for boot 2 from boot 1's rate and the prediction failed by five minutes. A frame
count cannot encode a time budget when the frames-to-wall-clock mapping moves this much.

**GC's 2.79 to 3.75 frames/sec brackets the 2.95 f/s the T18 row already quotes.** That is an
independent corroboration of the row's cadence figure, arrived at from the warm-up rather than from
the feed.

The rate sits well under the ceiling. `heatmap.py:175-177` throttles to one frame per 100ms, so
10/sec is available, and `on_book_update` is called on every MBO event and every MBP snapshot
(`main.py:5993`, `:6004`) at roughly 26 MBO/sec. Candidate explanations, none of them tested:
`heatmap.py:180` (no valid BBO) and `:197` (distance clip empties both sides) skip the append
entirely, and burst arrival would collapse many events into one 100ms window. Worth a probe if the
rate matters to you; it does not change anything below.

## The gap-analysis figure is measuring something else

This is the part that bears on D208. `LiquidityRegimeEvent` is published at `dynamics.py:646`,
which sits **inside** the `if new_regime != self._current_regime:` block opened at `:625`. A row
reaches `liquidity_regimes` only on a **change**. A gap between rows is therefore time between
regime changes, which cannot be distinguished from time in UNKNOWN by the gap alone.

GC's healthy inter-change gaps on boot 1 were 37.7, 27.0, 17.2 and 13.3 minutes, with a known
regime throughout. Those are the same magnitude as the figure the gap method reports as
time-in-UNKNOWN.

Worked end to end on the one restart observed completely:

| quantity | value |
|---|---|
| last row before the restart | 08:06:34 |
| next row | 09:28:24 |
| gap the table reports | 81m50s |
| actual time in UNKNOWN (from process start 09:10:10) | 18m14s |
| **inflation** | **4.5x** |

81m50s falls inside the D208 band for GC (63.3 minutes minimum, 109.2 mean). The 34% run-to-run
variability measured above does not come close to closing a 3x to 7x discrepancy, so the band is
best read as inter-change gap plus process downtime rather than as refill time.

That also dissolves the anomaly the row flags. "A refill that takes the same time on a product with
3.5x the frame cadence is not rate-limited by cadence" is correct about the number being
product-independent, but gap plus downtime is product-independent by construction, because it is set
by restart timing rather than by the tape.

## What this does to the next step

It does not overturn "instrument the reset". It makes it more urgent.

Real time-in-UNKNOWN is 12.5 to 18 minutes, not 40 to 109. To sustain the observed
`book_regime_unknown` rate you therefore need **more** unexplained resets than a longer window would
require, not fewer. The unexplained-clears line on the row is the whole of the problem, and shrinking
the per-reset window shrinks the part of it that is already explained.

It also settles the other sub-item from the opposite side: "decide whether 3000 is right" stays the
wrong question, and now for a second reason. Beyond the cadence argument already on the row, the
frames-to-wall-clock mapping is not stable enough between boots for any frame count to mean a
duration.

## One structural observation, surfaced not patched

`main.py:5429` calls `heatmap.reset_session()` **unconditionally** inside
`reset_market_runtime_state`. Its three immediate neighbours do not:

- `:5416` `svi.on_feed_gap()`, with `:5404-5415` recording that wiping the warm-up on a reconnect
  was measured as harmful and kept ES/NQ svi-gated
- `:5425-5428` `delta`, branching on `feed_gap` for the same reason (#117)
- `:5437-5440` `flow_absorption`, branching on `feed_gap` (#123, D111)

The heatmap never received the same treatment, so it takes the full wipe on both paths.

Two further facts that bound how much this matters:

- `heatmap.reset_session()` has exactly one caller, `main.py:5429`. The two genuine session-boundary
  blocks at `:2190-2212` and `:4013-4073` reset svi, delta, volume_profile, absorption,
  flow_absorption and large_trades, and never the heatmap.
- `reset_market_runtime_state` has two callers: `main.py:4665` on feed reconnect (`feed_gap=True`)
  and `:5548` on market-feed disconnect (`reason=None`), which is the routine daily CME break.

So heatmap clears come only from reconnects, market-close teardowns and process starts.

## The unsourced clears look like your own D220

D208 records "at least 2.0 clears/day on GC and 2.6 on NQ have no identified source". D220, on the
T6 row, records **22 auto-heal recoveries in 8 days**, which is **2.75/day**. Those are the same
number, and a `wsl --shutdown` recovery restarts the product containers, which constructs a fresh
`HeatmapDynamics` with an empty deque and therefore reads UNKNOWN with no `reset_session()` call
involved at all.

The direct confirmation is that D220 names the **09:10:10Z** event as one of those recoveries, and
09:10:10Z is exactly the restart whose 17m56s warm-up is measured in the table above. So one of the
unsourced clears has now been observed end to end, and its cost is 18m14s of UNKNOWN.

That is why "no reset writes a row" was the wrong place to look: these clears are not resets. They
are process starts, and they leave no reset to instrument. Counting them wants the process-start
path, not `reset_session()`.

One caveat, stated because it does not fully close: 2.75 clears/day at 12 to 18 minutes each is
about 41 minutes/day, and that alone does not obviously reach the `book_regime_unknown` share T16
reports. Whether it does depends on what that percentage is a share **of** (cycles, or degraded
liquidity findings), which I did not chase. If it is the latter the arithmetic is comfortable.

## Incidental

`config.py:81` reads `trend_shift_lookback_frames: int = 12000  # 20 minutes at 100ms cadence`. The
comment implies the `// 4` gate is 5 minutes. Measured, it is 12.5 to 18. The comment is describing
the throttle ceiling rather than the observed rate, so anyone sizing the gate from it will be out by
a factor of 3.

## D-number collision, needs your input

`D217` now exists twice with different content: mine in `tape-svi-sprint-2026-08-06.md:728`
(committed `b5f29a3`, 09:50:33) and yours in `work-inventory.md:1739` (committed `f25746e`,
10:05:44). `git log -S D217` confirms the AGENTS.md citation entered in `f25746e`, so it did not
predate mine.

That is the third instance after D193 and D194. `8a918be` added a rule to AGENTS.md saying to grep
all three files immediately before allocating, and this pair shows that rule cannot fix it alone: a
session that drafts earlier and commits later never sees the grep result.

I have not renumbered anything; renumbering a shipped decision breaks every reference to it. A
disjoint range or a per-file prefix going forward would, and that is an operator call.
