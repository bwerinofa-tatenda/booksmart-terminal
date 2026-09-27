# Candlestick specialist branch: code review, 2026-09-27

VERDICT: HOLD (1 blocker)

- STATUS: complete
- LAST UPDATED: 2026-09-27T21:04:26Z
- TOOLS: Bash dead (`git rev-parse HEAD` returned empty, exit 0). PowerShell live (printed `96cfdf1258e0223ca52323e866a02b2b394f3480`, re-checked at 21:03Z). Every command ran in PowerShell. The mutants were applied at runtime (the function was monkeypatched inside one `python -c` process), so no file was written.
- RANGE: `candles-specialist`, first-parent and no merges, `39aa4dbf..96cfdf12`, in worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-candles`. The worktree HEAD is `96cfdf12` with no tracked changes, so every citation is against `96cfdf12`.
- DONE: the H12 gate and its wiring; fusion and the consumers that count dimensions; the reader and the model; the live wiring in `main.py`; the replay script and its results; the tests, with three runtime mutants on the H12 staleness check.
- NEXT: none. The caller adjudicates.

## Findings, most severe first

### F1. BLOCKER: H12 denies nothing on ES or NQ, so CONTRACT item 7 holds on GC only, and the 32-of-168 cost overstates the live effect about 4.6 times

- **Where:**
  - `config/profiles/es-draft.yaml:25` and `config/profiles/nq-draft.yaml:25` set `emission_decision: shadow`. `config/profiles/gc.yaml:22` sets `enforce`. Main's live mount has the same values.
  - `src/booksmart/ai/orchestrator.py:1695-1719` is the only branch that blocks a signal, and only enforce mode reaches it.
  - In shadow mode `orchestrator.py:1735-1748` only logs `EMISSION-DIVERGENCE would_block=True`. The signal then goes on to "5. Store" (`:1750`) and to delivery.
- **What the contract says:** CONTRACT item 7 (`tasks/candlestick-specialist-plan.md:43`) says a LONG whose latest closed 15m candle is `SELLERS_IN_CONTROL` "is not emitted", with no product scope. The cost statement (`:71`) says "Emissions fall by the number of signals H12 denies". The plan never mentions that ES and NQ run in shadow mode; the only shadow hit in it is the counterfactual test arm for M3b (`:2753`).
- **Failure scenario:** an NQ LONG fires while the last closed 15m candle is `SELLERS_IN_CONTROL`. The decision records H12 FAIL, the log line says `would_block=True`, and the signal is stored and sent to Telegram. The replay (`tasks/candle-replay-results.md`) counts 32 denials pooled, but 25 of them are ES (8) and NQ (17). Live, the deploy denies 7 of 54, on GC only. The operator accepted "the fall" and the result table on the 32-signal figure, and that figure isn't what ships.
- **Evidence:** measured by reading the config and the code paths above. I did not run the orchestrator end to end in shadow mode (a database and the stack would be needed, and both are out of bounds).
- **Which side is wrong:** the plan. The code does what shadow mode is designed to do, and H1 to H4 and B1 behave the same way on ES and NQ.
- **Fix (operator decision, not a code edit):** do one of these before the deploy:
  1. Restate item 7 and the cost as GC-only, and re-quote the replay as 7 of 54 (1 right, 6 wrong).
  2. Or make an H12 FAIL block in shadow mode as well. That is a new code path, and it needs its own red test.

### F2. MAJOR, NON-BLOCKING: the fifth dimension reaches the mech synthesizer's absolute conviction thresholds, which the plan and the replay both miss

- **Where:**
  - `src/booksmart/ai/mech_directive.py:770-778`: `n = _dims_for_side(bias)`. `n == 0` gives WAIT, `n >= 3` gives STRONG, `n == 2` gives MODERATE, and anything else gives WEAK. `:800-801` adds 0.05 to p when `n >= 4`.
  - `n` is `inputs.long_dims` or `inputs.short_dims` (`:547-552`). Those are set from `fusion.long_dimensions_aligned` (`mech_inputs.py:519`), which now counts CANDLES through `_DIM_OF_KEY` (`fusion.py:36-41`).
  - Conviction maps to the declared tier through `_CONVICTION_TIER` (`orchestrator.py:3639`). A WAIT, having no tier, is declined as `MECH_WAIT` (`orchestrator.py:3710-3713`). The tier then feeds E3's multiplier and E4.
  - R4 (`mech_directive.py:625-628`, fires on `< 2`) and `lone_leg_carries_dominant` (`:531-538`) read the same counts.
- **Failure scenario:**
  - A directional regime is LONG and no other dimension is LONG. The directive said WAIT before this branch, and the candidate was declined `MECH_WAIT`. With a 30m candle leaning UP, `n` becomes 1, the conviction is WEAK, and the tier is LOW, so a **new candidate** reaches emission. The contract's "emissions fall by the number H12 denies" is therefore not a bound: the vote can also add emissions.
  - The thresholds were set for a four-dimension panel. With five, STRONG at 3 needs 60% of the panel where it needed 75%, and the `n >= 4` bump moves from "all four" to "four of five".
- **Evidence:** measured by reading the code above. Whether production runs `brief_mode: mech` is **not measured**. `config.py:328` defaults it to `"mech"` and no profile under `config/` overrides it (a grep for `brief_mode` under `config/` returned no match), so I expect it is live, but I did not check the running environment. The size of the effect is also **not measured**, and a LOW candidate probably hits the LOW cap most of the time, which would limit the new emissions.
- **Which side is wrong:** the plan. Its note on the cost (`plan:71`) names the score and the tier. `candle-replay-results.md` names E1, P1 and B1. Neither names the conviction ladder or candidate creation.
- **Fix:** add a conviction line to the replay (recompute the conviction with and without the vote from the stored directive inputs) and count the WAIT-to-WEAK flips before the deploy. Or decide explicitly to leave the vote out of `long_dims` and `short_dims` for the conviction rule, and pin that decision with a test.

### F3. MAJOR, NON-BLOCKING: the replay reads the 30m vote at the signal's time, but the live vote is read from an hourly panel up to 75 minutes old

- **Where:**
  - `scripts/candle_replay.py:94-99`: `vote_of` classifies the payload built at `generated_at`.
  - `main.py:5914`: live, the specialist loop passes `snapshot.fusion_panel`.
  - `main.py:590-610`: that panel counts as current for up to 4500 s.
  - The H12 half is aligned correctly: `live_ctx` is built fresh at `main.py:5888`, and `denies` reads the payload at the signal's time (`candle_replay.py:88-91`).
- **Failure scenario:** a signal fires at 14:50. The live panel was built at 13:40 and voted on the 13:00 to 13:30 candle. The replay votes on the 14:00 to 14:30 candle. The "30m vote with / against / none" rows and the tier-lift count are scored against a vote that live never saw.
- **Evidence:** measured by reading the code. How often the two votes disagree is not measured.
- **Fix:** in `score`, compute `vote_of` at the epoch of the panel the signal actually used. The stored `decision_json` or the panel's own timestamp gives it. Failing that, label the vote rows "vote at signal time, not the live panel's vote".

### F4. MINOR: `cap_raised` models a vote only as `aligned + 1`, which is wrong on a TIE and never counts a downgrade

- **Where:** `scripts/candle_replay.py:113-115`. The fusion rule is `fusion.py:199-206`, where `dimensions_for_bias` returns 0 on a TIE.
- **Failure scenario:**
  - The stored panel is a 2-2 TIE, so `panel_aligned` is 0. A with-vote gives 3 to 2, so aligned becomes 3 and the cap goes from LOW to MEDIUM. `cap_raised(0, "with")` compares `_clamp_cap(1)` with `_clamp_cap(0)`, both LOW, and returns False.
  - The stored panel is 2-1 for the signal's side. An against-vote makes it a 2-2 TIE, aligned drops from 2 to 0, and the cap falls from MEDIUM to LOW. Only with-votes are counted, so this is invisible.
  - The plan says the tier "can move in both directions" (`plan:71`), but the replay reports only one direction.
- **Evidence:** measured by reading the code. `tests/test_candle_replay.py` pins only the `aligned + 1` form.
- **Fix:** store both side counts, or recompute the panel, and apply the vote to the side counts. Then count raised and lowered caps separately.

### F5. MINOR: the replay's population is emitted signals only, so it can't see a signal the vote would add

- **Where:** `scripts/candle_replay.py:42-60` reads `booksmart_data.signals` joined to `EMITTED` attempts only.
- **Failure scenario:** a candidate that was declined as `MECH_WAIT` (F2), or gated on the score floor or B1, and that the vote would have lifted, isn't in the population. The replay can only show the vote removing or re-tiering signals.
- **Evidence:** measured by reading the SQL.
- **Fix:** add a second pass over `signal_attempts` with `outcome in ('GATED', ...)` and the `MECH_WAIT` decline, and report how many would have flipped to emit. Otherwise, state the limit in the results file.

### F6. MINOR: nothing pins the H12 staleness threshold (both mutants survived at runtime)

- **Where:** `orchestrator.py:311-323` (`now.timestamp() - as_of > _CANDLES_STALE_SECONDS`). The tests are `tests/signals/test_emission_wiring.py`, whose stale arm uses `as_of_epoch` 0 and whose fresh arm uses `_NEVER_STALE = 4_102_444_800`, and `tests/test_candle_replay.py`, whose ages are 1050 s or less.
- **Mutants, applied at runtime** (`_candles_15m_state` was replaced in both `booksmart.ai.orchestrator` and `scripts.candle_replay`, in one process, and the H12, replay and wiring tests were run with `-k "candle or stale or h12"`; the baseline was 22 passed):

  | mutant | result |
  |---|---|
  | threshold `> 3600` in place of `> 7200` | 22 passed: **survived** |
  | `>= 7200` in place of `> 7200` | 22 passed: **survived** |
  | staleness check removed (`False`) | 1 failed (`test_a_stale_candle_state_does_not_gate`): killed, which proves the patch reached the code under test |

- **Failure scenario:** someone hardcodes the gate's threshold, or points it at another constant, and the gate stops sharing the vote's 7200 s. Nothing fails. `tests/ai/test_mech_candles.py` pins 7200 and 7201 for the vote only.
- **Fix:** add a wiring arm at `as_of = now - 7200` (gates) and at `now - 7201` (passes).

### F7. MINOR: a missing 4h candle suppresses the 30m vote

- **Where:** `src/booksmart/ai/mech_dimensions.py`, `classify_candles`. The relation must be in `_CANDLES_LINE`, otherwise the finding defers as `candles_incomplete`.
- **Failure scenario:** early in a trading date, before the first 4h candle closes, or when a 4h candle has less than 50% coverage, the 30m candle can lean clearly and still cast no vote.
- **Evidence:** measured by reading the code. Whether this is intended is a design choice. The plan's relation table makes the 4h candle part of every state, so it may be intended, and I discount it accordingly.
- **Fix:** if it isn't intended, fall back to the 30m lean alone when the 4h cell is missing.

### F8. MINOR, theoretical: a malformed `timeframes` value skips every gate for that signal

- **Where:** `orchestrator.py:320`. `(payload.get("timeframes") or {}).get("15m")` raises `AttributeError` on a truthy value that isn't a dict. `_decide_emission_safely` (`:1952-2088`) catches the error and returns None, so no gate runs for that signal.
- **Why it doesn't happen today:** `build_payload` always writes a dict. The case would need a future writer or a changed reader.
- **Fix:** add `isinstance(..., dict)` on `timeframes`, the same guard the function already applies to `cell`.

## Checked and found sound

- **H12 pairs:** `_H12_OPPOSING` pairs LONG with `SELLERS_IN_CONTROL` and SHORT with `BUYERS_IN_CONTROL` (`emission.py:181`). Any other side passes.
- **H12 placement and evaluation:**
  - H12 comes after H4 in `_GATE_ORDER` and after H11 in `_ENFORCE_GATE_ORDER`, in both cases before B1 (`emission.py:177-178`).
  - It is evaluated whether or not H1 failed (`:416-422`).
  - `None` passes, so it fails open.
  - `candles_15m_state` is the last field (`:58`) and is in `_SNAPSHOT_FIELDS` (`:81`).
  - There is exactly one `EmissionInputs` call site (`orchestrator.py:2040-2075`), and it passes the field at `:2074`.
- **Shared staleness threshold:** the gate imports `_CANDLES_STALE_SECONDS` from `mech_dimensions`, so the value is shared today; F6 is about the missing pin, not a wrong value.
- **Every counter of dimensions:** `_DIM_OF_KEY`, `DIMENSION_COUNT = 5`, the ledger's CANDLES row and the prompt legend are all updated. The one consumer with fixed thresholds that the plan missed is F2.
- **No lookahead:**
  - Bars are keyed at the opening edge of their minute (`historical_levels.py:178-188`), and a day ends at `end_key + 60`.
  - `build_payload` keeps a candle only when `end_epoch <= now - 150`.
  - A 15m candle is therefore used only 150 s after it closes, and the replay applies the same cutoff (`candle_replay.py:78-81`).
- **Trading dates:**
  - A trading date runs from 18:00 ET the day before to 17:00 ET, and DST is handled through the `_trading_date_window_utc` prefactor (`historical_levels.py:486-508`).
  - `load_days` shifts by `24h - open`, so an evening bar belongs to the next trading date.
  - Candles are anchored at the session open.
- **Live wiring and degradation:**
  - `CandleReader.refresh` never raises; after a failure or an empty result it keeps the old payload.
  - `_refresh_candles` in `main.py:270-277` is wrapped in try/except.
  - `repoint` on a contract roll clears the payload.
  - The context engine injects the reader's state only when a reader exists.
  - H12 reads a fresh `live_ctx` in every slot (`main.py:5888`).
- **Replay scoring and isolation:**
  - `outcome_of` follows the right/wrong rule: right is a `TARGET_HIT` with `target_index >= 1`, wrong is a `STOP_HIT`.
  - The replay runs inside `set transaction read only` and writes nothing.
  - It imports the live `load_days`, `build_payload`, `_candles_15m_state`, `classify_candles` and `_clamp_cap`, so it reads the payload the way the live path does. F3 and F4 are about when the vote is read and how it is modelled, not about how the payload is read.
- **No unresolved outcomes (suspicion refuted):** right plus wrong equals the signal count in every row of `candle-replay-results.md`, which looked like an error. It is consistent with signals that resolve only by a target or a stop, and nothing in the table depends on an unresolved bucket.
- **Tests on both axes:**
  - The gate tests assert through `decide_emission`'s returned `gates`, `reasons` and `emit`, and the wiring arms assert on the stored attempt row, not on private state.
  - The Package A, B and PC mutants were already reported killed; I did not re-run them.
  - The one gap I found is F6.
- **Frontend (out of scope):** `frontend/src/features/intel/decision.ts:28` doesn't list H12, but unknown gate keys render generically after B1, so this is cosmetic only.
