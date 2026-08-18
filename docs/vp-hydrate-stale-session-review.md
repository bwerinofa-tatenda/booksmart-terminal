# Review: VP hydrate stale-session fix (f49a8a9, e2386d3, c5bbc4f)

```
STATUS: complete
LAST UPDATED: all findings verified and culled; verdict written.
CHECKED: hydrate.ts (whole file), useOverlayData.ts (hydrate call site, the live
  VOLUME_PROFILE handler, the client-VP window selector, the probe), tradingDay.ts
  (whole file), overlays/data.ts (shape + reset), overlays/vpProfile.ts
  (deriveBinWidth / parseVpBins / computeClientVp), lib/historyRow.ts,
  ChartController.oldestRawEpoch/newestRawEpoch, the whole of
  useOverlayData.hydrate.test.tsx, history_api.py (get_history, _resolve_key,
  _before_since_values, _load_rows, _dedup_date_rows, _apply_byte_budget, DOMAINS,
  normalize_volume_profile_history, _date_epoch, _session_trade_date),
  core/models.py VolumeProfileSnapshotModel, volume_profile/repository.py,
  volume_profile/tracker.py (snapshot / get_state / set_bin_size / _price_buckets),
  main.py:2436-2489 (roll) and :4355-4404 (daily reset), heatmap.set_cluster_ticks,
  telegram/bot.py:484-497, config/templates min_occupied_bins, .gitignore,
  docs/work-inventory.md D264.
CONFIRMED: 1 major, 4 minor. Cull: 15 raw -> 5 verified -> 9 refuted -> 1 open.
OUTSTANDING: nothing unreviewed. Unrun (tool failure, see below): the vitest suite,
  tsc, ruff, pytest, git show/diff, and any production DB probe.
```

## Verdict

**fix-first.** The change is correctly diagnosed, minimal, red-before-green, and it does
remove the reported symptom on every ordinary day. One major survives: the gate closes
the *date* half of "the row belongs to the session the chart is drawing" and leaves the
*instrument* half open, so on a roll day the same symptom returns from the same code
path. That is a one-token fix (`limit: 1` -> `limit: 4`) using machinery already written
for exactly this case.

Not an escalation. This is frontend rendering only; it touches no irreversible
operation, no live trading or emission path, and it is a single bug fix rather than a
plan close.

## Environment limitation, recorded first because it bounds everything below

The `Bash` tool returns empty output for **every** command in this session, including
`echo hello`, `pwd` and `ls`. Verified four times, with and without the sandbox flag,
and with an output redirect to the scratchpad (the file was never created). So I could
not run `git show`, `git diff`, `vitest`, `tsc`, `ruff`, `pytest`, or any DB probe.

Everything below is established by **reading code**. Each finding says whether it is
read-confirmed or reasoned. The largest thing I could not do is run the frontend suite,
and one of my refutations (item R7) is a hand-computation that a single `vitest` run
would have settled in seconds.

## Cull

**15 raw -> 5 verified -> 9 refuted -> 1 open question.**

## Findings

### [major] `frontend/src/features/chart/overlays/hydrate.ts:279` + `useOverlayData.ts:535` - the gate checks the row's DATE and never its INSTRUMENT, so a mid-session contract roll reproduces the exact reported symptom

Read-confirmed, three links, all in code:

1. `history_api.py:1296-1299` resolves a date-keyed futures domain to a root PREFIX
   (`GC%`) on purpose - "Date-keyed tables span contract rolls; match the root prefix
   and dedup per date instead of pinning one contract". So rows for **both** contracts
   match one request.
2. `main.py:2436` `_on_instrument_change` fires whenever the bridge pushes a front-month
   change. It is not gated to a session boundary. At `:2472-2476` it writes a snapshot
   for the **old** symbol with `date=datetime.now(timezone.utc).date()` and the tracker's
   **current, partial, intraday** bins (`tracker.snapshot` only returns None on empty
   bins / zero volume, so mid-session it always writes).
3. The request is `limit: 1`, so the server's `ORDER BY date DESC LIMIT 1`
   (`history_api.py:1399`) truncates **before** `_dedup_date_rows` (`:1108-1109`,
   `:1419-1435`) can pick the higher-volume contract for the date. Dedup over one row is
   a no-op.

Concrete failure. A GC roll lands at 10:00 UTC on trade date D (10:00 UTC = 06:00 ET,
so `hour < 18` and the house trade date is D). The only row dated D is `GCZ6`'s partial
profile at the superseded contract's prices. `Math.floor(rowTs/86400)*86400` is D;
`sessionTradeDate` is D; **the gate passes**; `data.vp` is set to a foreign contract's
partial profile, tens of dollars off the drawn range on gold. That is the operator's
"vp is out of range then it corrects after some seconds", verbatim, and it persists from
the roll until the 21:00 UTC daily snapshot. The bad window is any roll between 00:00 and
21:00 UTC, which is the whole cash session.

Second instance of the same root cause, smaller: on a roll day between 21:00 and 22:00
UTC both contracts have a row dated D (the roll's and the daily reset's), the `ORDER BY
date DESC LIMIT 1` tie is resolved arbitrarily by Postgres, and dedup again cannot run.

This is **not a regression** - pre-fix that row was drawn too. It is reported as major
anyway for three reasons: it is the reported symptom, recurring; the fix's own stated
contract in D264 is "no check that the row belonged to the session the chart is drawing",
and instrument is half of that; and D264 explicitly examined the instrument axis (it
refuted a `GCQ6`-stale-row hypothesis) and closed it on a case that does not cover this
one. D264's refutation - "`GCZ6` has a row for every session back to 08-04, so
`order_by(date desc) limit 1` never reaches `GCQ6`" - is correct for rows on *older*
dates and says nothing about a row written on *today's* date.

Suggested fix, minimal: change `hydrate.ts:62` to `limit: 4`. `_dedup_date_rows` then
gets the rows it was written for and returns the higher-volume contract per date;
`applyVolumeProfile` already takes `rows[rows.length - 1]` (ascending -> newest), and
`_apply_byte_budget` always keeps at least the newest row (`history_api.py:1027-1036`),
so nothing else moves. Comparing `newest.instrument` client-side is *not* a working
alternative on its own: the reply's top-level `instrument` is `key.rstrip("%")`, i.e.
the bare root `GC`, not the contract.

### [minor] `frontend/src/features/chart/overlays/hydrate.ts:270-273` - the comment asserts an invariant the code can violate: the grid step DOES change between sessions

The comment reads "a grid step is not a profile and does not change between sessions".
Read-confirmed chain that breaks it: `telegram/bot.py:488-491` (Key Levels thread inbound)
-> `main.py:3309` `on_key_level_bucket_ticks_update=heatmap.set_cluster_ticks` ->
`indicators/liquidity/heatmap.py:350-357`, which calls
`self._volume_profile.set_bin_size(new_ticks * self.config.tick_size)`. The VP grid step
is exactly `cluster_ticks x tick_size`, and it is operator-mutable at runtime from
Telegram, which AGENTS.md lists as one of the three inbound threads.

After such a retune, yesterday's snapshot carries the OLD step, `deriveBinWidth`
(`vpProfile.ts:85-100`, minimum positive consecutive bucket delta) recovers the OLD step
from it, and it is now kept for a row the same function has just refused. It feeds
`computeClientVp` (`useOverlayData.ts:147`) and the history-segment memo key (`:192`)
until the first live `VOLUME_PROFILE` frame overwrites it at `:359-360`.

Refuted as a *regression* - pre-fix the binWidth came from the same row, so the
behaviour is byte-identical on this axis. What is new is the written claim. Impact is a
few seconds of wrong row height, not wrong prices, hence minor. The honest form of the
comment is "the grid step is stale only until the first live frame, which carries its
own", which the code at `:359-360` already guarantees.

### [minor] `frontend/src/features/chart/useOverlayData.hydrate.test.tsx:180` - three pre-existing VP assertions now silently depend on an undocumented coincidence about `T0`

The new gate makes every `expect(probe()?.vp).toBe(true)` in this file depend on
`currentSessionAnchor(T0 + 3540 seconds).tradeDateEpoch === T0`. Hand-computed: `T0` is
2024-01-01 00:00 UTC, the 60-bar window ends 00:59 UTC, which is 19:59 EST on 2023-12-31,
so `et.hour >= 18` -> open day 2023-12-31 -> trade date 2024-01-01 -> `tradeDateEpoch`
is exactly `T0`; and the staged rows at `ISO(T0 + 600)` truncate to `T0`. They match, so
lines 240, 601 and 668 still pass.

But nothing says so. Change `minuteBars(T0, 60)` to `minuteBars(T0, 1500)` (the window
then crosses 23:00 UTC = 18:00 EST) and the derived trade date moves to 2024-01-02 while
the staged row stays on 2024-01-01, and three unrelated assertions fail with no hint
that a bar count caused it. Read-confirmed by computation; **I could not run vitest to
confirm the current suite is green**, and that is the single most valuable check I was
unable to perform.

Suggested fix: one comment at the `T0` declaration naming the constraint, or stage the
VP fixture off `currentSessionAnchor(T0 + (count-1)*60 seconds).tradeDateEpoch` the way
`liveBarWindow()` already does for the two new tests.

### [minor] `frontend/src/features/chart/overlays/hydrate.ts:279` - `Math.floor(rowTs / 86400) * 86400` is the identity function for every shape the server emits, and no mutation can kill it

`core/models.py:290` is `date = Column(Date, primary_key=True)`, so
`normalize_volume_profile_history` (`history_api.py:421`) emits `"YYYY-MM-DD"` and
`normalizeHistoryRows` (`lib/historyRow.ts:41-44`) parses it to exactly midnight UTC.
For every such value `Math.floor(v/86400)*86400 === v`. Replacing the whole expression
with a bare `rowTs` passes both new tests and the three legacy ones. Under
`pin-the-defect` that is a surviving mutant: the truncation is a guard nothing can kill.

It is defensible as defence in depth (it is also correct if the column ever became a
`DateTime`, because both the 21:00 UTC and 22:00 UTC write times truncate to the same
day the row is stamped with). Reported as minor because the diff carries an unpinned
branch and a two-line comment justifying it, where `rowTs !== sessionTradeDate` would
be one clause with the same behaviour today and a louder failure if the column shape
ever moved.

### [minor] second, untouched source of the same symptom: a tab left open across a session rollover keeps drawing the previous session's profile

Not the reported defect (the operator said "when you first load the page"), and not
introduced here, but it is the same surface and the same picture. Read-confirmed:
`tracker.get_state` (`:267-271`) nulls `poc`/`val`/`vah` below `min_occupied_bins`; the
frontend live handler (`useOverlayData.ts:337-343`) requires all five levels and
`return`s otherwise, leaving `data.vp` untouched; nothing clears `data.vp` except
`resetOverlayData` on product switch (`overlays/data.ts:176-181`). So from the 21:00 UTC
`volume_profile.reset_session()` (`main.py:4387`) until the new session accumulates
`min_occupied_bins` bins (GC 8, ES 5, NQ 6 - `config/templates/*.yaml`), an open tab
renders the *previous* session's band. The hydrate cannot repair it: it only fires on a
reconnect or a bars change, and the gate would refuse the row anyway.

Window is short during an active open (8 GC bins is a $16 range at `cluster_ticks 20 x
0.1`), so minor. Worth naming because the fix's rationale ("a snapshot from another
session is not the profile") applies here identically and the live path was left as it
was.

## Refuted (9), with the reason each did not survive

1. **`before: sessionTradeDate + 86400` overshoots and could reach a later snapshot.**
   Refuted by reading. `history_api.py:1074` keeps the supplied value (never falsy);
   `:1326-1327` `datetime.fromtimestamp(...).date()` of midnight-UTC D+1 is exactly
   `D+1`; `:1359` filters `ts_col < D+1`. Date D is included, D+1 and later excluded.
   Exactly right, no off-by-one.
2. **The reply is consumed as a page somewhere.** Refuted. `applyOverlayHistory` has one
   production caller (`useOverlayData.ts:549`); the VP request is one-shot, carries no
   `since`, and takes no part in the `hydratedOldest` span accounting.
3. **`applyOverlayHistory`'s new fifth parameter breaks a caller or a test.** Refuted. A
   repo-wide grep returns the definition, that one call, and prose. No test constructs it.
4. **Negative epoch / non-numeric `ts` / a full timestamp instead of a date breaks the
   gate.** All three refuted. `Math.floor` truncates toward -inf, which is the correct
   direction for pre-1970; `finiteNumber(newest.ts)` catches a non-numeric and the row is
   refused; a full timestamp would still truncate to the stored date under both the 21:00
   (EDT) and 22:00 (EST) write times.
5. **The two new tests are wall-clock flaky.** Refuted. `liveBarWindow()` takes one
   `Date.now()` snapshot, seeds the bars from it AND dates the fixture row off
   `currentSessionAnchor` of the same value; the hydrate then derives `sessionTradeDate`
   from `controller.newestRawEpoch()`, which is that same bar. An 18:00 ET boundary or a
   DST cutover crossed mid-run moves both sides together. TZ-independent: every
   conversion is `Date.UTC` or `Intl` with an explicit `America/New_York`. The mock's
   `Date.now()` default for `before` is never reached on this domain because the request
   always names `before`.
6. **The mock's `before` correction pins nothing, since the hook now always sends
   `before`.** Refuted - it is load-bearing under mutation, which is the bar that
   matters. Revert `useOverlayData.ts:535` to omit `before` and the mock substitutes now;
   I worked the arithmetic at each hour of the day (inside the session on calendar day D,
   in the 22:00-24:00 UTC opening stretch on D-1, and in the 21:00-22:00 UTC break) and
   the fixture row is excluded in **all three**, so the F2 test's `waitFor` times out.
   Kill at every clock position.
7. **The gate breaks the legacy `T0`-based VP tests.** Refuted by hand-computation, see
   the minor above. Not confirmed by running the suite.
8. **`_apply_byte_budget` could drop the single oversized VP row** (a full session's
   `price_buckets` is large). Refuted by reading `history_api.py:1027-1036`: `cut` starts
   at `len(pairs)` and the budget test is skipped on the first iteration, so the newest
   row is always kept.
9. **Scope drift against the plan / the decision that authorised it.** Refuted. D264's
   probe was run before the theory (production DB at 21:17 UTC, GC hydrated POC 4430
   against live 4422-4486), the control was run and answered the operator's "check this
   won't happen with other products" with numbers for all three, and a competing
   hypothesis (the retired `GCQ6` row) was raised and refuted. `diagnose` Phase 1 is
   satisfied. Every line in the diff traces to the defect: the gate, the bound, the
   parameter that ties them together, the mock correction that explains why it shipped
   green, the probe field the new assertion needs, and the `Dnnn` row the autonomous-fix
   rule requires. Nothing speculative, no adjacent code touched.

## Open question

**Does a bar ever land at or after 18:00 ET on a Friday?** `currentSessionAnchor` switches
on `et.hour >= 18` (`tradingDay.ts:136`), so one such bar moves the derived trade date to
Saturday. No snapshot is ever written for a Saturday (`tracker.snapshot` returns None on
empty bins), so the gate would refuse every row and the band would stay dark for the whole
weekend, with no live frame coming to correct it - the one window where nothing else
repairs it. I could not query `minute_bars` to find out (Bash dead). The
17:00-18:00 ET maintenance break is safe either way, since break bars are at most 17:59
ET; the question is only about bars stamped at or past the boundary itself.

## What I verified, and how

Read-confirmed, no execution:

- The `before` bound is exactly right (chain in Refuted #1).
- The row-epoch truncation is sound for the only shape the server emits (chain in
  Refuted #4).
- The stored `date` **is** the house trade date on the daily path: `main.py:4364` only
  proceeds at UTC hour 21 (DST) / 22 (EST), which is 17:00 ET either way, and `:4380`
  passes `now.date()`; 17:00 ET is `hour < 18`, so `_session_trade_date` gives the same
  calendar day. Frontend anchor and stored key therefore agree by construction.
- The product question the operator asked is closed: `currentSessionAnchor`,
  `_session_trade_date` and the daily-reset hour are all product-agnostic 18:00 ET / 17:00
  ET, and the frontend already uses the same anchor everywhere (`compose.ts:44`,
  `aggregate.ts:132`, `ChartController.ts:559`). GC, ES and NQ behave identically.
- Anchoring on the newest bar rather than the wall clock is the right call and I tried to
  break it: a closed weekend resolves to Friday's trade date, whose snapshot exists and is
  drawn; a chart whose newest bar is a past session resolves to that session and draws
  that session's snapshot; a scroll-back run excludes the VP domain entirely
  (`useOverlayData.ts:524`) so the value is unused there; with no bars the hydrate returns
  early (`:498`).
- `.gitignore:144` already carries `!docs/*-review.md`, so this file is tracked from
  creation. No `.gitignore` edit was needed and none was made.

Could not check: the vitest suite, `tsc`, `ruff`, `pytest`, `git show` / `git diff` (so
the pre-fix state of the two changed files was never read - regression-versus-pre-existing
is judged from the working tree plus the task description), and any production DB probe,
including the one that would settle the open question above.
