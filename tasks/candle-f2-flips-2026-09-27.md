# Candles F2: what the 30m vote does to the mech directive

Measured 2026-09-27 (21:12:33Z to 21:13:49Z) for finding F2 of
`docs/candles-specialist-code-review-2026-09-27.md`: the vote reaches the conviction ladder in
`mech_directive.synthesize_directive` through `long_dims` and `short_dims`, so it can move a
directive between WAIT and a tier. This file gives the operator the numbers to decide on.

## Method

- **Rows:** every `booksmart_data.staging_mech_directives` row with `brief_mode = 'mech'` and a
  stored `inputs_json`, created since 2026-09-01: 1,000 rows (ES 333, GC 334, NQ 333). They
  were all written by the live roster, which has no candles specialist.
- **Control:** each stored `SynthInputs` is re-synthesized by the branch's `synthesize_directive`
  at `96cfdf12` with no squeeze carry. It must reproduce the stored bias, conviction and
  `dimensions_aligned`. **It reproduced 1,000 of 1,000**, with no carry needed on any row, and
  fusion's `dominant_side` rule applied to the stored counts disagreed with the stored side on
  0 rows. Every fusion weight is 1.0, so the stored integer counts are the side scores.
- **Vote:** the candles finding for the directive's `generated_at`, from the payload the live
  reader would have held (`candle_replay.payload_at` and `classify_candles`, the same route as
  `tasks/candle-replay-results.md`). A LONG vote adds one to `long_dims`, a SHORT vote adds one
  to `short_dims`, and `dominant_side` is recomputed by fusion's rule. A degraded or NEUTRAL
  finding adds nothing.
- **Script:** `tasks/candle-f2-flips.py.txt`, run inside the `booksmart` container over the
  branch's `src` and `scripts` (SHA-256 of the script as run:
  `4753518BD1507E1ADAF602FBE8894B192473D0D86315B297F569E0D884176713`). Read-only:
  the session sets `transaction read only`.

## Result

| | ES | GC | NQ | Pooled |
|---|---|---|---|---|
| Directives | 333 | 334 | 333 | 1,000 |
| With a LONG or SHORT vote | 205 | 218 | 214 | 637 |
| Bias or conviction changed | 18 | 23 | 17 | **58** |
| WAIT to a tier (a directive that could now emit) | 4 | 4 | 1 | **9** |
| A tier to WAIT (a directive that no longer emits) | 4 | 6 | 7 | **17** |
| Bias changed | 8 | 10 | 8 | 26 |
| Same bias, one tier up | 10 | 13 | 9 | 32 |
| `primary_p` changed | 18 | 24 | 17 | 59 |

Pooled transitions:

| Transition | Vote relative to the old bias | n |
|---|---|---|
| SHORT WEAK to SHORT MODERATE | with | 11 |
| LONG WEAK to LONG MODERATE | with | 10 |
| LONG WEAK to NEUTRAL WAIT | against | 7 |
| LONG MODERATE to LONG STRONG | with | 6 |
| SHORT MODERATE to SHORT STRONG | with | 5 |
| SHORT WEAK to NEUTRAL WAIT | against | 4 |
| LONG MODERATE to NEUTRAL WAIT | against | 4 |
| NEUTRAL WAIT to LONG MODERATE | on a NEUTRAL | 3 |
| NEUTRAL WAIT to SHORT MODERATE | on a NEUTRAL | 3 |
| SHORT MODERATE to NEUTRAL WAIT | against | 2 |
| NEUTRAL WAIT to SHORT WEAK | on a NEUTRAL | 2 |
| NEUTRAL WAIT to LONG WEAK | on a NEUTRAL | 1 |

## Reading

- **measured:** the vote changes 58 of 1,000 directives (5.8%). It closes more than it opens:
  17 directives go from a tier to WAIT against 9 that go from WAIT to a tier, a net of 8 fewer
  directives that can emit. The other 32 keep their bias and move up one tier.
- **mechanism:** an against vote closes a directive by turning a one-count lead into a tie, so
  `dominant_side` becomes TIE, the regime BALANCE, and the bias NEUTRAL. A vote on a NEUTRAL
  WAIT opens one by breaking a tie.
- **mechanism:** of the 9 that open, 3 open at WEAK, the LOW tier, where the LOW risk cap
  declines most signals; 6 open at MODERATE.
- **not measured and it matters:** this counts directives, not signals. A directive stays in
  force for a cycle, and whether a changed directive would have produced a signal, and how that
  signal resolved, is not replayed here. The tier moves also reach the emission gates that read
  the counts (E1, P1, B1), which `tasks/candle-replay-results.md` states it does not replay.
