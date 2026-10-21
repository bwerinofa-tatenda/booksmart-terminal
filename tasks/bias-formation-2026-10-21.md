# Bias formation: the 2026-10-19 Asia shorts, and why the 30m bias goes wrong

**STATUS:** diagnosis complete; no product change made. Every change is waiting on the operator.
**LAST UPDATED:** 2026-10-21
**DONE:** this file and `tasks/bias-formation-2026-10-21/slice.py` (774b5b03).
**NEXT:** the operator picks from "Options" below. A pick that touches `src/` goes to a plan, then
needs a go in words.
**DECIDED:** the absorbed-delta lean fix isn't applied on my own authority. The fact sheet is a
copy of the half-hour chime application "as it is" (decision K2,
`tasks/intel-redesign-part2-plan-2026-10-05.md`), and `tests/outlook/test_outlook_facts.py` pins
that parity against the application's rendered sheets.
**OPEN:** none of my own; the choice of option is the operator's.

Request, operator, 2026-10-21: "there was a wrong bias that corrupted my backtest in the syd/asia
session 19/10/2026 ... I also want to know if there is a way we can improve the bias generally,
confidence isnt a big issue (for now)".

## Phase 0

I grepped `tasks/` and `docs/` for the 10-19 Asia session and found nothing. `outlook_runs` turned up
`tasks/outlook-transport-error-brief-2026-10-20.md`, a different defect (`RemoteDisconnected`): it
caused no failed runs in this window, where all 73 runs are `answered`.

## The 10-19 Asia runs (measured, `booksmart_data.outlook_runs`, as_of 2026-10-18 21:00Z to 2026-10-19 08:00Z)

| Run | Bias | Price at the call | What price did next (stored 30m bars) |
|---|---|---|---|
| GC id 1315, 00:59Z | SHORT MEDIUM | about 4194 | low 4185.6 by 01:30, then back to 4205.5 by 02:30 |
| GC id 1318, 01:29Z | **SHORT HIGH**, the only HIGH in the window | 4187.4 | 4196.7 within 30 min, 4205.5 within 60, then ranged 4189 to 4211 |
| NQ id 1314, 00:59Z | SHORT MEDIUM | 29617.25 | 29790 by 03:30, with the session already +390 points (6.96 T3) since the open |

The GC session range at 01:29Z was 4176.0 to 4208.4, with price 1.27 T3 above the low. NQ had been
rallying since the open (29227 to 29670).

## What the model was given (measured, the stored `facts` and `attempts` of run 1318)

1. **One 30-minute down move is counted six times.** C2 (last 30m, 20:30-21:00 NY), C3 (previous
   30m, 20:00-20:30) and C4 (last 1h, 20:00-21:00) cover the same hour. F2, F3 and F4 (60, 30
   and 15 minutes) are nested windows of the same move. All six lean DOWN, B8 leans DOWN, and
   nothing leans UP, so the HIGH rule ("the main candle and the recent delta both agree, and
   nothing leaning the other way within one T3") is met by a single push.
2. **Location never leans.** `_level_facts` and `_prior_day_level` tag every L fact NONE
   (`src/booksmart/outlook/facts.py`), so being near the bottom of the session range, or 7 T3
   into a rally, never counts against a side.
3. **An absorbed delta is tagged as support for the aggressor.** `_flow_lean` signs a flow fact
   by its delta alone, whatever price did. In 1318, F1 was -7.2% session delta with price +2.4
   points, which the prompt calls absorption: "a warning for the aggressive side". But F1 is
   tagged DOWN. The model's first attempt cited F1 as an AGAINST reason, and the validator
   (`validate.py:136`, an AGAINST reason may not cite only facts leaning the permission's way)
   rejected it: "AGAINST reason 'Session cumulative delta is negative whi' cites only facts
   leaning DOWN." The second attempt dropped the warning and raised confidence to HIGH.

## The general screen (measured, the 2026-10-19 replay, 1,646 directional runs with a 60-min outcome)

Command: `$env:PYTHONPATH="src;scripts"; python tasks/bias-formation-2026-10-21/slice.py`. The
outcome is Part A's: the 60-minute move signed by the bias, in ATR. Discovery is the sessions from
09-21 to 10-02 and the holdout runs to 10-19; t is clustered by session. This is a descriptive
screen of 17 cells, not an edge test, and no cell passes the bar of t >= 2 with both halves
positive.

| question | group | n | mean ATR | t | discovery | holdout | right % |
|---|---|---|---|---|---|---|---|
| ALL | all directional | 1646 | -0.108 | -1.251 | -0.030 (778) | -0.177 (868) | 50 |
| last 30 min price move | bias WITH it | 1556 | -0.125 | -1.423 | -0.042 (737) | -0.199 (819) | 49 |
| last 30 min price move | bias AGAINST it | 84 | +0.227 | +0.735 | +0.141 (40) | +0.304 (44) | 54 |
| DOWN/UP facts behind the call | 6+ with, 0-1 against | 434 | +0.049 | +0.288 | +0.225 (195) | -0.094 (239) | 53 |
| DOWN/UP facts behind the call | other | 1212 | -0.164 | -1.738 | -0.115 (583) | -0.208 (629) | 48 |
| session move since 18:00 | bias WITH, >1 T3 | 801 | -0.029 | -0.229 | -0.008 (370) | -0.046 (431) | 51 |
| session move since 18:00 | bias AGAINST, >1 T3 | 423 | -0.066 | -0.343 | +0.096 (213) | -0.230 (210) | 48 |
| session move since 18:00 | within 1 T3 | 422 | -0.299 | -1.398 | -0.210 (195) | -0.376 (227) | 48 |
| place in session range | buys top / sells bottom third | 909 | -0.057 | -0.512 | -0.018 (408) | -0.088 (501) | 51 |
| place in session range | middle third | 417 | -0.156 | -0.857 | +0.070 (218) | -0.403 (199) | 47 |
| place in session range | buys bottom / sells top third | 320 | -0.189 | -0.830 | -0.206 (152) | -0.174 (168) | 48 |
| session delta absorbed | bias follows the delta | 206 | -0.227 | -0.872 | +0.079 (107) | -0.558 (99) | 50 |
| session delta absorbed | bias follows price | 276 | -0.367 | -2.106 | -0.671 (126) | -0.111 (150) | 46 |
| phase | overnight session | 1078 | -0.129 | -1.167 | -0.029 (500) | -0.216 (578) | 50 |
| phase | cash session | 502 | -0.041 | -0.322 | +0.003 (248) | -0.083 (254) | 50 |
| phase | after the cash close | 66 | -0.263 | -1.727 | -0.320 (30) | -0.216 (36) | 47 |

Absorbed-delta tagging, also measured on the replay: 937 of 2,852 answered runs carry a flow fact
that says "price moved against the delta" but is tagged UP or DOWN. In 75 runs an attempt was
rejected for an AGAINST reason that cited only same-side facts, and 55 of those runs had such a
fact.

## Reading

- **Measured:** 1,556 of 1,640 directional calls (95%) take the side of the last 30 minutes'
  price move. In practice the bias is the last half hour, restated.
- **Measured elsewhere:** the last bar's direction carries no information about the next hour
  (ledger 8.78 and 8.79, and the one-bar replay in `tasks/candle-replay-results.md`), so a bias
  built on it inherits no edge. Part A is that result: 50% right, -0.108 ATR.
- **Mechanism:** the prompt names the last closed 30m candle as "the main input", and the fact
  sheet repeats that one move across six overlapping facts, while location never leans. So the
  last push wins nearly every call, and a push into the edge of a range reads as the strongest
  case.
- **Measured:** no re-weighting of the facts already on the sheet rescues it. Session trend, place
  in range and absorption each fail in one half or both. The 84 calls that went against the last
  30 minutes are positive in both halves (+0.141, +0.304), but at t +0.74 on 84 calls that's
  noise until a new holdout says otherwise.
- **Not measured, and it matters:** whether removing the double counting and fixing the absorption
  tag makes calls right more often. They remove confident wrong calls like 1318, but no data yet
  says they create an edge.

## Options (the operator's choice; any `src/` change needs a plan and a go in words)

1. **Fix the fact sheet's defects** (code): one fact per distinct window instead of three views of
   the same hour; tag a flow fact NONE when price moved against its delta, in `_flow_windows`,
   `_day_flow` and `_span_flow`. That ends the clash with the validator. Both changes break the
   K2 parity with the chime application, so K2 changes first and the golden sheets are
   regenerated. Effect: fewer one-push HIGH calls and no suppressed absorption warnings. No edge
   is claimed.
2. **Change the prompt** (prose): the last closed 30m candle stops being "the main input"; a
   bias needs agreement beyond the last half hour, such as the session move or the 4h, and
   NONE is the default when the only support is the last 30 to 60 minutes. None of the three
   10-19 calls above had support beyond the last hour (GC session move +2.4 points; NQ's session
   move +390 against the short; the 4h tagged NONE in all three), so the rule points to NONE.
   Whether the model would follow it is untested. The cost is more NONE; since every input
   measured so far has no direction, a NONE costs nothing measurable.
3. **Measure before changing:** replay the same 21 sessions through the changed sheet and prompt
   and score them against these numbers, with a fresh holdout of sessions after 10-19 as the
   real test.

**My recommendation (2026-10-21), offered to the operator, not yet taken:** option 3 as the way to
run options 1 and 2. Build the sheet fix and the prompt change in a replay-only path, replay the 21
sessions and the forward sessions, and ship to live only what beats today's bias on the forward
block. The forward replay of today's bias, already approved in the cases go, is the comparison
it needs. The prompt's new wording is the operator's to write or approve.
