# Trades display floor—separating the chart's drawing floor from the alert gate

**STATUS:** COMPLETE. Both layers are **done, green, and pinned**, and every gate is green.
Backend: eight mutants, eight killed. Frontend: red state committed first at `76da3a4c`, green
at `0fff18ef`, then eleven mutants of which nine were killed outright, one was equivalent and
one exposed a genuinely unpinned invariant that is now a single factory. The gates are run and
the peer is told.

⛔ **Pushing is suspended** (operator, 2026-08-25, `tasks/operator-rulings.md`): no GitHub
login, so this work is committed to `main` and stays local until the operator says otherwise.

**LAST UPDATED:** 2026-08-25

**DONE:**
- `c896c728`—D383 allocated and the design call recorded in `docs/work-inventory.md`.
- `cb8de026`—ledger 3.24, the 3.14 correction and ledger 7.14 in
  `docs/market-dynamics-ledger.md`. Staged as three of the file's four working-tree
  hunks: the fourth is section 8.14 and belongs to the other session on this tree.
- `1ea09d94`—the stale `ES 100` print floor in `frontend/src/store/overlayFloors.ts:11`
  corrected to `ES 25` (D162 moved it and the docstring was never updated; the file's own
  comment predicts exactly this failure one paragraph above).
- `323eadab`—this spec.
- `46e39027`—the §6 red state: `tests/websocket/test_history_trades.py` (9 arms), the
  registry scaffolding in `history_api.py` (`TradeModel` import, `_TRADE_SIDE_WIRE`,
  `normalize_trade_history`, the `DOMAINS` and `_WIRE_COLUMNS` entries), the
  `history.trades` line in `frontend/contract/ws_contract.json` and the `trades` fixture in
  `tests/websocket/test_frontend_contract.py`. Measured red: **5 failed, 66 passed**, and
  each of the five for its own reason rather than for `unknown_domain`—arms 1 and 2 `DID
  NOT RAISE`, arm 3 `[30, 4330, 45] == [30]`, arm 4 `[9, 10, 11] == [10, 11]`, arm 5
  `6 == 3`. Two touch points this spec had missed and which are now covered: the
  `ws_contract.json` parity gate at `test_frontend_contract.py:350`, and the aggressor-code
  translation (§6 arm 7).

- `74e11450`—the green half. `_trades_min_volume` (one definition of what counts as a
  floor, called by both the rejection and the SQL filter so they cannot disagree), the two
  `BadRequestError` raises in `get_history`, and the `volume >= floor` / `source == 'live'`
  pair appended to `filters` in `_load_rows`. **`tests/websocket` 286 passed, full suite
  6574 passed / 27 skipped, ruff clean.**
- `fab121d7`—**the mutation pass: eight applied, eight killed, each by the arm that had
  to be the one to die.** No code changed; the runner reverts through
  `git checkout -- <path>` and `git diff HEAD -- src` is empty afterwards.
  1. `since_required` deleted → arm 2.
  2. `min_volume_required` deleted → arm 1.
  3. floor weakened `>=` to `>` → arm 4, which is the arm sitting **on** the boundary.
  4. `source == "live"` deleted → arms 3 **and** 5, correctly, since arm 5 asserts the
     aggregate is absent from the completed group as well.
  5. the boundary re-fetch stripped of the two trades filters (`*filters[:-2]`) → arm 5,
     alone. This is the mutant worth keeping: it is the shape a future reader reaches for
     as a simplification, and arm 5 is the only thing in the suite that catches it.
  6. aggressor `2` mistranslated as `BUY` → arm 7.
  7. a `threshold` key added to the normalizer's output → arm 6.
  8. the registry pointed at the `bd` store instead of `pg` → arm 8.
  ⚠️ **Arms 6, 7, 8 and 9 were all GREEN in the red commit**, because the scaffolding that
  makes the other five fail for the right reason also satisfies them. That makes them the
  arms with the weakest evidence, which is why mutants 6 to 8 exist at all. **Arm 9 has no
  mutant and is not pinning anything trades-specific**: it asserts ascending order and the
  page byte budget, both of which live in `_load_rows` and `_apply_byte_budget` and are
  shared by every domain on this API, so any mutant strong enough to kill it kills a hundred
  other tests first. Recorded as a known-weak arm rather than dressed up with a mutant that
  would only be measuring someone else's guard.
- `3dc31443`—the client-side contract registration: `'trades'` into
  `CONTRACT_HISTORY_DOMAINS`, a mock row generator emitting the six wire keys and no
  `threshold`, its `CURSOR_FIELD` and `ISO_CURSOR_DOMAINS` entries, and the domain-count
  assertion moved 28 to 29. **`npx vitest run` 145 files / 1608 tests passed, `npx tsc -b`
  clean.**
  ⚠️ **This closes a red I introduced and had to report to the peer session.** `46e39027`
  added `"trades"` to `frontend/contract/ws_contract.json` without the matching client entry,
  so `contract.test.ts:33`—which asserts set parity between the JSON and the TS
  constant—failed, and the frontend suite sat red across two commits. It cannot reach a
  deploy (`deploy.ps1:331-334` runs `npm ci` then `npm run build`, and `package.json:8` is
  `tsc -b && vite build` with no `prebuild` hook, so vitest is nowhere in that path), which
  the peer verified independently rather than taking from me.
  🔑 **The lesson is about the report, not the code, and it is worth keeping: I said "green"
  having run the Python suite and ruff, which I named explicitly, and it was still read as
  green across the board.** The statement was accurate and incomplete at the same time, which
  is the failure mode a shared tree makes expensive. **Name the suite, not the colour.**
- `76da3a4c`—the chart layer's **red state**, plus the scaffolding that makes each
  failure an assertion rather than a missing import: the `trades` ring in `data.ts`, the
  `trades` and `tradesNewestTs` fields on `__overlayProbe`, and `overlays/tradeMarks.ts`
  carrying `partitionMarks` with its pre-D383 body (returns the alert ring, ignores the
  tape). **Measured red: 11 failed, 53 passed across the three files**, and each of the
  eleven for its own reason: the three partition arms on `[40] != [19, 40]`,
  `[] != [5, 500]` and `[300, 100] != [50, 100, 200, 300]`; five hook arms on an empty
  ring; one on the gear-raise refetch; and the two popover arms on the floor line still
  being rendered under MIN PRINT SIZE.
  ⚠️ **Six arms are GREEN in the red commit and are the weak set**, named here so the
  mutation pass covers them rather than skipping them: `asks for no tape at all while the
  gear is 0` (it pins that the default chart is unchanged, which is already true), and
  three partition arms (`returns every alert`, `hands back the alert objects themselves`,
  `returns the alert array itself`) that the stub satisfies by construction. This is the
  same shape as the backend's arms 6 to 9.
  🔑 **`OverlayPopover.test.tsx` is a rewrite, not an addition, and that is a behaviour
  change worth reading twice.** D383 makes the #144 warning FALSE for MIN PRINT SIZE: a
  value below `threshold_contracts` now fetches and draws the tape between the two
  numbers, so "No effect below the 20 feed floor" would tell the trader the control is
  dead at exactly the values it was built for. The field therefore carries no floor line
  at all. **No assertion is lost**: all six original arms are kept verbatim against MIN
  BLOCK SIZE, where `cob.py`'s `block_min_size` is still a hard floor with no history
  domain behind it, and two new arms pin the print field's silence above and below the
  gate. The change to `OverlayPopover.tsx` itself is the deletion of one prop, so no new
  user-facing wording is invented here—see OPEN.
- `0fff18ef`—the chart layer **green**, all 64 arms of the three files passing and the
  whole frontend suite at **1,623 tests**. Five edits, exactly the five the previous NEXT
  listed, plus one it did not foresee:
  - `overlays/tradeMarks.ts` gets the partition body. `hydrate.ts` gets the `trades` entry in
    `OVERLAY_DOMAINS`, the `case`, and `applyTrades` (which sets `threshold: Infinity` and
    dedups the ring on `trade_id`, a **primary-key** column on `public.trades`, so it is a
    real identity **within** that ring while remaining none **across** the two).
  - `useOverlayData.ts` gets the `TRADE` subscription with `toEpochSeconds`, the partition in
    `ltState`, and `params: { min_volume }` on the one gear-floored domain.
  - `OverlayPopover.tsx` loses `floor={floors?.largeTrades}` from the print field.
  🔑 **Two things were only findable by running it, and both are worth reading before touching
  this again.**
  - **Effect ORDER decided whether the gear works at all.** The gear-change refetch was
    written as its own effect and placed before the settings effect, which is the one that
    refreshes `settingsRef`. So the refetch it fired carried the PREVIOUS gear, and from the
    default that is 0, which skips the domain outright: raising the gear did nothing until the
    next bar load. The arm that caught it is `fetches the tape as soon as the gear is raised`,
    which failed `expected +0 to be 2` with every other arm green. The effect now sits last in
    the hook, with the reason written above it.
  - **`chartPerf.test.tsx:160` asserted exactly ONE live `TRADE` listener and now sees two.**
    That is not a leak, it is a second legitimate consumer: `useChartData` builds the bars and
    `useOverlayData` holds the tape ring. Widened to 2. **The StrictMode guard it carried is
    not lost**, because a leaked double-mount doubles every subscription and `PRICE_TICK` on
    the very next line still has one consumer, so it catches that case unambiguously. The perf
    assertions either side of it are untouched and still pass: 500 TRADEs, **0** re-renders,
    **1** scheduled frame, **1** draw. At the default gear the new handler returns on its first
    line, so it costs nothing.

- (this commit)—the frontend **mutation pass**, eleven mutants applied one at a time and
  each reverted before the next. **Nine were killed by the arm the previous NEXT named.** The
  two survivors were both real, and neither was a code defect: the code was right and the
  tests were agreeing with it rather than pinning it, which is the whole reason this step is
  separate from writing them.
  - **Survivor 1, `tradeMarks.ts`, filter the ALERT ring on the composing path.** The arm
    *returns every alert, including one below the current floor* passed `[]` as the tape, so
    `if (tape.length === 0) return alerts` fired before the mutated line could run: the claim
    was being tested against a branch that never touches an alert. Fixed by giving the arm a
    non-empty tape (`[tape(150, 5)]`, expecting `[12, 5, 40]`), which then failed under the
    mutant with `expected [5, 40] to deeply equal [12, 5, 40]`. This is the operator's
    recorded *a statistic asserted only at saturation* pattern, one shape along.
  - **Survivor 2, `hydrate.ts`, `threshold: Infinity` to `threshold: vol`.** It survived, and
    re-deriving why changed the fix. That mutant is **equivalent**: `vol >= 3 * vol` is false
    for any positive volume, and `observeLargeTradeFloor` reads only `data.largeTrades` and
    never the tape ring, so it has no observable effect and **no test can kill it**. The
    realistic defect on that line is not `vol` at all, it is copying `applyLargeTrades`' own
    `finiteNumber(r.threshold) ?? 0`, which yields **0**—and `volume >= 3 * 0` is always true,
    so it labels the entire tape. Nothing covered that. Item 3 of the previous NEXT named the
    wrong mutant, so the arm it pointed at was never going to fire.
  🔑 **Closing survivor 2 found a second copy of the invariant and that is the real finding.**
  `threshold: Infinity` was written out twice, once per producer—the history apply and the
  live `TRADE` subscribe—and a test could reach only the first. So it is a factory now:
  `tapeMark()` in `tradeMarks.ts`, the module whose docstring already owns the rule, called
  by both. **One definition, and mutating it fails two arms in two files** (measured:
  `expected +0 to be Infinity` and `expected [+0, +0] to deeply equal [Infinity, Infinity]`).
  Three arms were added, and the middle one is the one that needed a new seam:
  - `overlays/draw.test.ts`—*never labels a D383 tape row, whatever its volume*, asserting
    `s.texts` is exactly `['100']` with an alert and a tape row both in view. Exact rather
    than "does not contain 90", so it pins how many labels were drawn as well as which.
  - `overlays/hydrate.test.ts`, **new file**. `hydrate.ts` was the one module here with no
    sibling unit test, because it was reached only through the hook, and
    `__overlayProbe` exposes the ring's length and newest `ts` and nothing else—so the field
    the partition depends on was unobservable from the only test that touched it. The file
    calls `applyOverlayHistory` directly and reads the row it built. Its second fixture row
    carries a `threshold` the real domain never sends (`normalize_trade_history` projects the
    `TradeModel` columns only), because the copy-paste defect is invisible against rows that
    lack the field.
  - `overlays/tradeMarks.test.ts`—a direct arm on `tapeMark`, and its `tape()` fixture helper
    now builds through the factory so the fixtures cannot drift from what the producers mint.
  ⚠️ **`sideBS` is duplicated across `hydrate.ts` and `useOverlayData.ts` too, with different
  signatures (`unknown` against `string`). That duplication is pre-existing and is NOT
  touched**—noted, not cleaned, per the minimal-blast-radius rule.

- `7b162070`—the mutation pass above, the `tapeMark` factory and the three new arms.
- `681959db`—the push suspension in `tasks/operator-rulings.md`. Separate commit: it is an
  operator ruling that binds every session here, not part of this task.
- **The closing gates, all green**, run in the order the previous NEXT set them:
  `npx vitest run` **147 files / 1,626 tests**, up by exactly one file and three arms;
  `npx tsc -b` 0; `npm run check:no-legacy-client` CLEAN; `PYTHONPATH=src python -m pytest
  tests -q` **6,589 passed, 27 skipped**; `python -m ruff check src scripts tests` clean;
  `python scripts/vale_changed.py` **0 on changed lines**.
  🔑 **Vale needed two fixes and the second is worth carrying**, because nothing about the
  message says it: a heading containing `booksmart-terminal` fails `Google.Headings` as a
  capitalization error, since the vocabulary holds `BookSmart` and the lowercase form reads
  as wrong casing. Confirmed by removing the word, which cleared the alert with nothing else
  changed. The first was an Oxford comma. ⛔ **Never `npm run build`**: `frontend/dist` is
  bind-mounted into the live caddy container and served to the public TLS edge, and only
  `deploy.ps1`'s `dist.next` indirection is allowed to write it.

**NEXT:** Nothing. The task is closed and the peer was told in the same turn, which is what
releases it into their pending deploy. ⛔ **The commits are LOCAL**: pushing is suspended, so
`main` here is ahead of the remote until the operator restores the GitHub login.

**The one thing left that is not ours to do** is the deploy itself, which is the peer's
pending one and is blocked on host memory. Nothing in this task adds an ordering constraint
to it: no migration, and nothing under `config/` or `skills/`.

✅ **The deploy hold on the peer session is RELEASED** as of `74e11450`, confirmed to them
explicitly rather than by their inference from the log. A bisect landing on `46e39027` finds
a registered but unfiltered domain, which is the one state in this task that must not be
deployed; it is inert as long as no client asks for `domain:"trades"`, and the first client
able to ask is the chart layer above, which is not written yet.

**DECIDED:** (do not re-litigate on resume)
1. `threshold_contracts` is not moved. GC 20 / ES 25 / NQ 15 stand. D380, re-confirmed.
2. New history domain `trades`, not a widening of `large_trades`.
3. `min_volume` **and** a bounded window are both **mandatory** request parameters.
4. Server-side `source = 'live'` filter, not optional, not a parameter.
5. The client does **not** merge `trades` into the `large_trades` ring. See §5—the two
   tables mint `trade_id` from two independent counters, so there is no shared identity.
6. ⚠️ **SUPERSEDED 2026-08-25, before any client code was written.** It read: *when the
   `trades` layer is on, the `large_trades` layer is suppressed rather than deduped, because
   `trades` is a measured superset (§2.5).* The superset measurement stands and is what the
   replacement rests on. What was wrong is the assumption that suppression is free. Reading
   `overlays/largeTrades.ts` shows the alert layer keys two features on data a tape row
   cannot carry: the enlarged label fires on `m.volume >= 3 * m.threshold`, and a tape row has
   no threshold at all, so every one of them would take the small label; and the
   follow-through star fires on `ftIds.has(m.tradeId)`, and §5 measured **0** shared
   `trade_id` across 2,130 alerts, so no tape row can ever be starred. Suppressing the alert
   layer therefore deletes the size label and the FT star from the chart for exactly as long
   as the floor is down, which is a real loss and not a cosmetic one.
   **Replacement: a volume partition, which is neither a merge nor a suppression.** Draw the
   whole `large_trades` ring untouched, plus only those `trades` rows whose `volume` is
   **below** the observed backend floor. The 100.00 per cent superset at
   `(instrument, ts, volume)` is what makes the two halves disjoint and jointly complete, so
   every print is drawn exactly once; and because the partition is on a **number** rather
   than on an identity, it needs no shared `trade_id` and is immune to the 6.036 per cent ES
   `(ts, price, volume, side)` collision that killed the merge. The alert layer is not
   touched at all, so its labels and its stars survive.
7. The partition boundary is the **observed backend floor**, meaning `threshold_contracts` as
   the running backend applies it, not the gear value and not a constant compiled into the
   client. `useOverlayFloorsStore` already holds exactly this number and already refuses to
   invent one: `observeLargeTradeFloor` (`useOverlayData.ts:303-309`) reads it off the newest
   alert row's own `threshold` on **both** the live path (`:467`) and the hydrate path
   (`:603`), and `overlayFloors.ts:42` drops any non-finite value. So the invariant the
   partition rests on is already enforced: **if the alert ring holds a row, the floor is
   known.**
   **When it is unknown the cut is `Infinity`, so every tape row is drawn.** That reads
   backwards and is the safe branch, because unknown means no alert row has ever carried a
   finite threshold, which in practice means the ring is empty—so there is nothing to
   double-draw, and this is precisely the Asian-session case the whole task exists for. It
   self-corrects on the first alert: the floor becomes known in the same parse that adds the
   row, so the cut tightens before that row can be drawn twice. The one degenerate case it
   does not cover is a backend that emits large trades with no `threshold` at all, which
   parses to `Infinity` and would double-draw; that backend predates `serializers.py:641` and
   its alert layer is already degraded. Both branches get an arm.

**OPEN:**
- The page-boundary group re-fetch (`history_api.py:1403-1411`) is unbounded by design and
  `trades` is the highest-cardinality-per-timestamp domain on this API. §6 arm 5 covers it;
  the behaviour under a sweep has not been measured, only bounded by a test.
- `RING_CAP = 250` (`overlays/data.ts:120`) binds hard on ES at a low floor (§5.3). Whether
  the ring grows, the layer paginates, or ES simply shows a shorter window is a **product**
  decision and therefore the operator's, not mine. Nothing below assumes an answer.

---

## 1. What this is, and what it is not

The operator's motivation, in their words: *"it could be useful to visualise larger than
usual trades in the asian session"*. The chart currently draws a print only when it cleared
`large_trades.threshold_contracts`, and the frontend's own `minPrintSize` gear can only
filter **up** from there, never down (`overlayFloors.ts` documents this as defect #144).

The framing that decides the work: **one number gates a phone alert and a chart mark, and
only the phone was ever calibrated.** D162 set `threshold_contracts` by notional parity for
alert rate and AI context; D380 re-measured it and found it correct *for those jobs*. It was
never asked whether it is the right number to draw at, and it is not the same question.

This is **not** a re-opening of D380 and **not** a change to any alerting behaviour.

## 2. What was measured

All measurements on the ledger's own ASIA cut (22:00-07:00 UTC, session-day shifted +2 h)
and the profile's own price grid ($1.00 GC / 1.00 pt ES / 5 pts NQ), because using my own
cut and my own grid produced two wrong findings first (§7.3).

### 2.1 A lower floor buys structure, on the sessions the operator asked about

GC ASIA, the 10 sessions with >=90 % tape coverage:

| floor | marks / session | price bins / session | novel bins vs `>=20` |
|---|---|---|---|
| `>=20` (today) | 10.4 | 8.2 |—|
| `>=10` | 50.7 | 26.4 | 18.2 |

### 2.2 Control—are the extra marks just the volume profile redrawn?

Share of top-5 size bins that are also top-5 by total volume, 30 days:

| product | at `>=10` | at `>=20` | cost of the lower floor |
|---|---|---|---|
| ES | 50.0 % | 43.2 % | 6.8 pts |
| GC | 35.8 % | 29.0 % | 6.8 pts |
| NQ | 33.3 % | 27.1 % | 6.2 pts |

The majority is novel at **both** floors, and the cost of dropping the floor is a consistent
6-7 points on all three. So the added marks are the same *kind* of information, not a
dilution into volume. This is the control that decides the case.

### 2.3 Control—is 20 a boundary the data actually has?

GC correlation between size-filtered marks and total volume, by floor:

| floor | `>=5` | `>=10` | `>=15` | `>=20` | `>=30` |
|---|---|---|---|---|---|
| r | 0.666 | 0.473 | 0.357 | 0.298 | 0.186 |

Smooth, monotone, **no break at 20**. Per-lot marginal decay halves by 10-15 lots and is
flat after. 20 is a calibration choice, not a discovered edge—which is exactly why it can
be right for alerting and wrong for drawing at the same time.

### 2.4 `backfill_vp` must be excluded from a display surface

Ledger 3.24. `backfill_vp` is 5.06 % of rows but dominates the far tail:

| tail | synthetic share |
|---|---|
| `>=10` | 74.0 % |
| `>=20` | 84.1 % |
| `>=50` | 94.5 % |
| `>=200` | 97.5 % |

Maximum 4,330 lots against live's 1,500. Those rows are **minute aggregates**
(`orchestrator.py:1257`, `trade_id = "vp:{minute}:{price}:B"`), and an aggregate drawn as a
print is a lie to the trader. The seeder (`seeder.py:38 _TRADE_SOURCES`) and the coverage
orchestrator (`orchestrator.py:735-743`) include them and are **right** to, because their
question is coverage. Only the display surface must exclude them.

### 2.5 `trades` is a superset of `large_trade_alerts`—measured, not assumed

Prediction before running: given the "permanent RTH holes" finding, meaningfully less than
100 %. **Measured: 100.00 % on all three products.**

| instrument | alerts (7 d) | tape row at same ts and volume | pct |
|---|---|---|---|
| ESU6 | 1,272 | 1,272 | 100.00 |
| GCZ6 | 194 | 194 | 100.00 |
| NQU6 | 664 | 664 | 100.00 |

The holes are real and are not contradicted: they are minutes where the capture process was
down, and the alert path lives in that same process (both ids are minted at
`recorder/capture.py:365`), so both go dark together. **Stated plainly so nobody expects
otherwise: the chart at a lower floor is dark in exactly the same minutes it is dark today.
Lowering the floor neither fixes coverage nor worsens it.**

### 2.6 Cost

| query | latency |
|---|---|
| unbounded `min_volume` scan | 1,433 ms |
| bounded to 36 h, GC | 52.8 ms |
| bounded to 36 h, ES | 95.9 ms |

This is why the window is a **mandatory** parameter rather than a default.
`options_strikes` (`history_api.py:1079-1080`) is the precedent for a domain that requires
one.

### 2.7 The aggressor column carries exactly two values

`public.trades` stores Rithmic's aggressor code where `large_trade_alerts` stores the
`Side` enum's value, so the history domain has to translate between them. **Measured over
1.6M rows across three days: only `1` and `2` occur.** That is what lets
`_TRADE_SIDE_WIRE` be a two-entry dict, and anything outside it yields `None` rather than
a confidently wrong side. The client reads side with a `/sell/i` test, so an untranslated
integer renders as a BUY; arm 7 of the test plan pins that mistranslation.

Recorded here on 2026-08-27 because the figure was living only in a comment in
`websocket/history_api.py`, which D429 rule 4 sends to the record instead.

## 3. Rejected alternatives

**Option B—lower `threshold_contracts`.** One line, and it moves four consumers at once:
the Telegram alert rate, the large-trade block the AI specialists read, the
`large_trade_alerts` table and therefore every historical study keyed on it, and the
alert-derived signal inputs. Changing an alerting product to fix a drawing problem.

**Option A—client-side filter on the live stream.** Right shape, wrong surface, and it
fails on its own terms: the live stream carries only what already cleared the threshold, so
a client-side floor can filter **up** and never down. The stated use case is reviewing last
night's Asian session, which is a history surface a live-only path cannot serve at all.

## 4. Backend change

`src/booksmart/websocket/history_api.py`, about 20 lines. No migration, no config, no
new model—`TradeModel` (`core/models.py:470-480`) already exists and `public.trades` is
already a hypertable with `ix_trades_instrument_ts (instrument, ts DESC)`.

1. **`normalize_trade_history(row)`**—mirror `normalize_large_trade_history`
   (`:304-314`) minus the field that does not exist here:
   ```python
   return {
       "ts": _iso(row.ts), "instrument": row.instrument, "price": _f(row.price),
       "volume": _i(row.volume), "side": row.side, "trade_id": row.trade_id,
   }
   ```
   **No `threshold` key.** There is no threshold on a `trades` row; the floor is the
   request parameter. Emitting `min_volume` under the name `threshold` would feed
   `overlayFloors.observe` a number that is not a backend floor, which is the precise
   defect that store exists to prevent.

2. **`DOMAINS["trades"]`**—`_DomainSpec(TradeModel, "ts", "pg", normalize_trade_history,
   cap=MAX_LIMIT)`. Default keying (`futures` / `instrument`) is correct: `public.trades`
   holds bare roots (`GCZ6`), the same format `large_trade_alerts` uses, so `_resolve_key`
   needs no change. Verified, not assumed—`instrument = 'GCZ6:COMEX'` returns zero rows.

3. **Two filter lines in `_load_rows`**, in the same per-domain `params` block that already
   carries the `delta`, `coverage` and `signal_attempts` branches (`:1369-1384`). No
   dedicated loader:
   ```python
   if domain_name == "trades":
       filters.append(model.source == "live")
       filters.append(model.volume >= min_volume)   # required; reject if absent
   ```
   Reject the request when `min_volume` is missing or `since` is absent, rather than
   defaulting either. A defaulted floor silently answers a different question than the one
   asked, and a defaulted window is the 1,433 ms scan.

4. **`_WIRE_COLUMNS["trades"]`**—`("ts", "instrument", "price", "volume", "side",
   "trade_id")`. The row is only 8 columns wide so the saving is small, but the projection
   is what `tests/websocket/test_history_specialists.py` guards, and being absent from it
   is the kind of inconsistency that reads as an oversight later.

## 5. Frontend change

### 5.1 The dedup finding, and it changes the shape

**`large_trade_alerts.trade_id` and `trades.trade_id` are minted by two independent
counters and never match.** Measured over 7 days, 2,130 alerts, all three products:

| instrument | alerts | blank id | exact id match | same ts, id differs |
|---|---|---|---|---|
| ESU6 | 1,272 | 0 | **0** | 1,272 |
| GCZ6 | 194 | 0 | **0** | 194 |
| NQU6 | 664 | 0 | **0** | 664 |

Both have the identical shape `{symbol}:{epoch}:{seq}` from `recorder/capture.py:365`, and
the sequence offset is a constant ~221,085—the count one instance had already reached when
the other started. **That offset is an accident of process start order and is not stable
across a restart. Nothing may be built on it.**

The consequence: `applyLargeTrades` dedups on `a.tradeId === b.tradeId`
(`overlays/hydrate.ts:158`), so merging `trades` rows into `data.largeTrades` would render
every above-threshold print **twice**.

The obvious repair—dedup on `(ts, price, volume, side)`—was measured and rejected:

| instrument | rows `>=10` (7 d) | sharing that identity | pct | worst group |
|---|---|---|---|---|
| ESU6 | 10,917 | 659 | **6.036 %** | 5 |
| GCZ6 | 753 | 4 | 0.531 % | 2 |
| NQU6 | 1,551 | 24 | 1.547 % | 2 |

On ES, 6 % of drawable prints share that tuple with a genuinely different print. Deduping on
it would silently delete real prints, and it would do so hardest in the busiest moments,
which are the ones worth drawing.

### 5.2 So: separate layer, no dedup

`trades` gets its own ring and its own draw pass. When the layer is active the
`large_trades` layer is suppressed, because `trades` at floor F is a strict superset of
`large_trades` whenever `F <= threshold_contracts` (§2.5 measures the superset). One source
on screen at a time, no identity invented, no dedup needed.

### 5.3 Touch points, all verified

| file | change |
|---|---|
| `types/history.ts:28-44` | add `'trades'` to `CONTRACT_HISTORY_DOMAINS`. `HistoryRequest` already carries `since` and `params`, so no other type change. |
| `overlays/hydrate.ts:54-68` | **not** a ninth entry in `OVERLAY_DOMAINS`—that list is fetched unconditionally at a fixed per-domain limit on every hydrate. `trades` is conditional on the gear and far larger, so it needs its own fetch. |
| `overlays/data.ts:120` | `RING_CAP = 250`. Binding on ES: NY alone runs ~1,391 prints/day at `>=10`, so the ring holds a fraction of a session. GC (~136/day across all three sessions) and NQ fit. See OPEN. |
| `store/overlaySettings.ts:135` | `largeTradesGear.minPrintSize` already exists, defaults to `0` (the OFF sentinel), and is already validated non-negative at `:230`. Reuse it as the floor; no new setting. |
| `store/overlayFloors.ts:64` | `isInertFloor` stops applying to `largeTrades` once the floor can go below the backend threshold. Its `cobBlock` use is unaffected. This is the #144 defect closing, not new machinery. |

## 6. Red-first test plan

Each arm is a committed failing test before the code that passes it, per the project rule
that the red state must exist in git history. Mutation per `pin-the-defect` after each.

| # | arm | what it pins | mutation that must kill it |
|---|---|---|---|
| 1 | `min_volume` absent -> request rejected | the floor is never defaulted | make it default to `threshold_contracts` |
| 2 | `since` absent -> request rejected | the window is never unbounded | drop the check; the 1,433 ms scan returns |
| 3 | a `backfill_vp` row at 4,330 lots is **not** returned | the display excludes synthetic aggregates | remove the `source` filter |
| 4 | `min_volume=10` returns a 10-lot row and excludes a 9-lot row | the boundary is `>=`, not `>` | flip to `>` |
| 5 | a page boundary with N rows sharing one exact `ts` returns all N | the unbounded group re-fetch survives the highest-cardinality domain | cap the re-fetch |
| 6 | the normalizer emits no `threshold` key | `overlayFloors` is never fed a non-floor | add `"threshold": min_volume` |

Arm 4 is the one §5's own lesson demands: a threshold asserted only away from its boundary
does not pin where the boundary is (memory: *a statistic asserted only at saturation*). One
arm sits **on** the boundary for that reason.

Frontend: `overlays/hydrate.test.ts` arm that a `trades` batch and a `large_trades` batch
covering the same print render **once**, via suppression rather than dedup—which fails if
anyone later reintroduces the merge.

## 7. Risks and what is not measured

1. **The page-boundary re-fetch.** Bounded by a test (arm 5), not by a measurement of real
   sweep behaviour. Carried in OPEN.
2. **`RING_CAP` on ES.** A product decision, carried in OPEN. Nothing in this spec assumes
   an answer.
3. **My own probe was the defect twice**, both corrected in the ledger rather than only
   here, and both would have been prevented by reading the ledger section that owns the
   definition first:
   - the session cut was 00:00-09:00 UTC instead of 22:00-07:00 with the +2 h day shift,
     which put two London hours inside Asia and manufactured an "11.7x time clustering"
     that is really **2.1x**;
   - the NQ price grid was 1 point instead of the profile's **5**, which manufactured a
     cross-product difference that does not exist (243 bins -> **50**, 24.5 % -> **33.3 %**
     overlap, r 0.335 -> **0.458**).

## 8. Explicitly out of scope

- Any change to `threshold_contracts`, to the Telegram alert path, to the AI large-trade
  context, or to `large_trade_alerts`.
- Any change to the live WebSocket stream. This is a history domain only.
- Reconciling the two `trade_id` counters. They are pre-existing and nothing here depends on
  them matching; §5.2 routes around them rather than changing them.
- The `public.trades` RTH coverage holes. Real, known, and untouched by this work (§2.5).
