# `live-directive`. The directive signal, by its lead reading

**Status:** live. **Track:** review. **Prior:** none; the index gives a live row no prior.
**Products:** ES, GC, and NQ. **Data, from:** findings, since 09-01 (index section 3). **Timeframes:**
one decision each signal cycle; the directive reads 30-minute and 1-hour trend labels.
**Written:** 2026-09-27, from sources at `bba31395`.

## The idea

Each signal cycle, the mechanical directive reads every dimension (svi, cumulative delta, large
trades, liquidity, options) and names a regime, a side, and a conviction. While that side still
holds, the platform emits a trade on it at the current price. The trade carries a mechanical stop,
and its targets sit at 1, 2, and 3 R. The signal's `trigger` is a label written in the same cycle: up to three readings the
context showed at that moment. The index groups directive signals by the first of them, so "led by
`LARGE_TRADE`" means a large-trade alert was the first reading in the label, not that a large trade
fired the signal (*mechanism*, index section 3; `trigger.py`). Tower puts it this way: "today only
EP signals name their trigger" (Tower 2.2).

## Why it should work

- The directive's premise is that each dimension's present state forecasts the next hour, and that
  more dimensions agreeing mean more conviction (*mechanism*, ledger 8.63; `mech_directive.py`).
- Against it: no mechanical dimension's bias predicts the side at 60 or 240 minutes, and combining
  them recovers nothing (*measured*, ledger 8.63, 8.69). The catalog makes this rule M1: an idea
  can't rest on a state being a forecast, only on order, location, or a trapped side. N6 rules out
  a direction from one specialist state.

## Definition

The shared part, as the code fixes it (every item *mechanism*):

- **Setup:** `synthesize_directive` picks a regime: a reversal (the dominant side against the
  1-hour trend label, or the 30-minute one when that is missing, with at least one reversal reading
  such as svi `ABSORBING` or delta `DIVERGENT`), a continuation (coherent flow, svi trending or
  drifting on the side, the trend not opposing), coiling, or balance. Only a reversal or a
  continuation has a side. Eight WAIT rules (R1 to R8) can refuse one. Conviction counts the aligned dimensions: three or more STRONG, two
  MODERATE, one WEAK. R5 lowers it one step and R7 caps it at WEAK.
- **Holding:** the bias tracker needs a trigger to persist for some cycles after its edge; a bias
  that no longer HOLDS declines the signal.
- **Side:** the directive's bias: LONG, or SHORT. **Entry:** the current price.
- **Stop:** from a recipe, a structural level, or ATR (`signals/geometry.py`). A stop over the
  tier's cap is recorded on the signal, not declined. **Targets:** 1, 2, and 3 times the stop
  distance, with T1 floored at a minimum number of ticks. **Tier:** STRONG is HIGH, MODERATE is
  MEDIUM, WEAK is LOW.
- **Cancels:** a live position on the same side declines it; one on the opposite side does not.
  **Time limit:** none in the sources read.
- **Delivery:** since 09-23 the first emit after a directive flip is withheld from Telegram (O4),
  and LOW signals are broadcast (*measured*, Tower, container environment).

**Which route set the side is open.** With `AI_MECH_CANDIDATE_ENABLED` on and a mech-produced
directive, the directive builds the candidate with no LLM; otherwise the micro LLM parses one, and
the same mechanical geometry writes its stop and targets. The flag defaults to off; Tower measured
`AI_BRIEF_MODE=mech` in all three containers but not this flag.

**The label.** `extract_trigger` appends readings in a fixed order: the svi regime, an absorption
broken within 300 seconds, a level reaction within 300 seconds, the newest large-trade alert, then
stacking at a key level, and last pulling at one. An armed squeeze watch is inserted after the last level or
absorption token, or first when there is none. The first three are joined. So a lead also says
which readings were absent.

### Led by LARGE_TRADE (ES 33, GC 48, NQ 63)

The newest entry in `large_trades.recent_alerts`, written as `LARGE_TRADE:{side}:{size}`, with no
age check in the labeller. A lead means no svi trending or absorbing regime, no recent broken
absorption or level reaction, and no armed squeeze watch. The alert's side and the signal's side
come from different code, so they can differ.

### Led by SVI_REGIME (ES 0, GC 1, NQ 9)

The standing svi `flow_regime` when it is `TRENDING_LONG`, `TRENDING_SHORT`, or `ABSORBING`. The
labeller's docstring says it prefers "a recent threshold-crossing event", with "SVI regime flip" as
its first example; the code reads the standing regime and checks no flip. Both are cited. It leads when no squeeze watch
is armed, or when one is armed beside a level or absorption token. On GC, `flow_regime` is trending
on about 1% of 30 days of svi rows (*measured* 2026-08-25, `level_resolution.py` docstring), which
fits GC's single row.

### Led by SQUEEZE_SETUP (ES 2, GC 3, NQ 0), with DIR-2 folded in

The directive's `_squeeze_watch` names LONG when the trend label is down and an exhaustion reading
is present (large trades `ABSORBED` or `CLIMAX`, or svi `ABSORBING`), SHORT in the mirror case, and
otherwise the carry direction. The bias tracker arms the watch, keeps it for up to 180 minutes, and
disarms it on a confirmed flip against it; a NONE reading doesn't disarm it. The token leads when
the watch is armed and no level or absorption token is present.

DIR-2 is the corpus trader's squeeze: "a squeeze has a trapped side, a level, and a time (often the
open or the close)", for example "The M-period formed a poor high, leading to a closing liquidation
of trapped late longs" (2025-05-13). `_squeeze_watch` has no time, no level, and no trapped side
(*observed*, Flags DIR-2). D-SQZ has 128 captures and 486 posts, D-SQZTIME 7 captures and 42 posts.
The register ranks DIR-2 sixth together with FLOW-4. Their shared screen records the trapped side
and its level at each failed break. The HuntDirective (P2) that primes the micro toward an armed watch is off in
production (*measured*, Tower).

### Led by STACKING_AT_LEVEL (ES 0, GC 0, NQ 1)

The first recent stacking marker (resting size added in the book) flagged `at_key_level`, from the
liquidity dynamics. A lead means none of the readings above was present.

### Parameters a screen must still fix

- The lead's meaning as a condition: which absent readings a screen would require.
- The age window of `recent_alerts`, which the labeller doesn't check.
- The number of cycles the bias tracker needs, which these sources don't state.

## How it would be measured

- **Track, review:** the weekly signal review judges live signals (D506; index section 1).
- **Control:** none named for a live family. Ledger 8.63 used the sign of the close-to-close move
  and T1 before the stop against a random-walk null.
- **Data:** signals since 09-01; 259 rows across all families to 09-25 (index section 12, query 2).
- **Test count:** no source places the live families in a screen's family (catalog X3).

## Evidence so far

- Sign accuracy at 60 minutes: liquidity 50.2% (n 239), delta 51.9% (n 79), options 46.2% (n 210),
  svi 44.0% (n 150); the fusion's dominant side 46.6% (n 367); the emitted side 44.1% (n 136), and
  40.9% at 240 minutes (*measured*, ledger 8.63, 09-01 to 09-18).
- Of 125 constructed signals, T1 came before the stop 29% of the time against the prior hour's move
  (n 41, z -2.63), 39% in the middle, and 53% with it (n 43). NQ fired against the move on 64% of
  59 signals; GC fired with it on 64% of 42 (*measured*, ledger 8.63).
- With a 1-sigma stop, T1 came first 36% of the time against a 50% null (z -3.1, n 118); the first
  emit after a directive flip was right 32.5% (25 of 77), and repeats 55.2% (53 of 96) (*measured*,
  Tower 2.1, D517).
- Bracket trades on the states show no edge out of sample: momentum +0.15 R, then -0.04 (*measured*,
  ledger 8.70).
- No source scores the four leads separately (*not measured and it matters*).

## Related entries

- **Catalog M1, N1, N6:** the rules this family's evidence produced.
- **DIR-2** (idea, rank 6), folded in above; **FLOW-4**, the trapped-trader flag, is B1t.
- **B1 and B1t:** where a trapped side and a level would come from.
- **Tower "Large trades":** dropped as a standalone trigger, posed at a level (A2, FLOW-4).

## What would move it

- A weekly review that finds a lead, or a regime, whose emitted side beats the move's sign on
  sessions it wasn't chosen on.
- For the squeeze lead: a recorded trapped side and level (DIR-2, FLOW-4) scored against the
  plain watch.

## Sources

- `src/booksmart/signals/trigger.py:1-11`, `:21-47`, `:50-92`, `:98-118`, `:206-219`, `:223-245`,
  `:248-283`.
- `src/booksmart/ai/orchestrator.py:1316-1320`, `:1339-1346`, `:1376-1386`, `:1398-1424`,
  `:3620-3740`, `:3774-3777`, `:3883-3964`; `src/booksmart/config.py:308`.
- `src/booksmart/ai/mech_directive.py:425-506`, `:516-754`, `:859-915`, `:1007-1028`.
- `src/booksmart/signals/bias_tracker.py:67`, `:1022-1062`; `src/booksmart/signals/geometry.py:49`,
  `:442-451`.
- `src/booksmart/indicators/liquidity/dynamics.py:3-8`, `:867`;
  `src/booksmart/episodes/detectors/level_resolution.py:1-44`.
- `docs/strategy-library.md:48`, `:146-157`, `:379`, `:485-507`.
- `tasks/tower-autodesk-2026-09-23.md:99-105`, `:219-221`, `:258-260`, `:302`.
- `tasks/combination-ideas-2026-09-24.md:80`, `:704`, `:709`.
- `docs/trader-corpus-specialist-flags-2026-09.md:104-119`, `:413-428` (FLOW-4), `:764-774`
  (DIR-2), `:979-996`.
- `docs/market-dynamics-ledger.md`: 8.63 at `:7839`, 8.69 at `:8088`, 8.70 at `:8137`.
