# News mark (Part A) — phase review

**Reviewed range:** `33c7a489..7cfff080` (`git diff 33c7a489..7cfff080 -- src tests frontend/src`)
**Plan:** `tasks/news-mark-plan.md` (Part A only; Part B out of scope)
**Verdict:** **NEEDS-FIXES** — one blocker (the Python suite has been red since Phase 3, so the
plan's own completion criterion 1 is unmet), four majors, four minors. The design holds and every
fix is small and local; nothing here argues for reverting a phase.

**Cull:** 20 raw candidates → **9 verified** → **11 refuted**.

```
STATUS: complete
LAST UPDATED: verdict, cull count, DECIDED 1-14 pass, mutation summary and the refuted list.
       All nine findings are below; nothing is held only in a context window.
TOOLS: Bash works. Read/Grep/Glob work. `Edit` is DISABLED for this session, so this report is
       written whole with `Write` (and no source file was touched, per the read-only rule).
       pytest, ruff, npx vitest and npx tsc all run. Postgres is reachable with
       `docker exec booksmart-timescaledb-1 psql -U booksmart -d booksmart` — the AGENTS.md form
       carrying `--env-file .env.prod` is refused by the classifier, the bare form is not.
       Mutation was done in COPIES outside the repo, never in the tree: scratchpad/fe (frontend
       copy plus a node_modules junction) and scratchpad/py (src+tests copy). Every mutant below
       was APPLIED and RUN, not reasoned about; each one is reverted.
CHECKED: plan in full; store.py readers; server.py NEWS_STATE poll, fingerprint, start and stop;
       main.py _news_window and its construction site; overlays/pins.ts (newsStateAt, newsGroups,
       drawNewsPins, tabletPath, newsGlyph); overlays/format.ts visibleIndexForTs; engine/view.ts
       (MIN_VISIBLE, isAtLive, followLive); engine/types.ts DrawContext; overlays/data.ts;
       useOverlayData.ts applyNewsState and filled(); markerCardContent.ts parseRelease and the
       news case; useMarkerInfo.ts hover branch; hitIndex.ts tablet; ChartController tick-to-bar
       path; NewsItemModel column types; calendar.py value shapes; services/ws/topics.ts;
       store/overlaySettings.ts defaults; tests/test_news_store_readers.py;
       tests/websocket/test_news_state.py; draw.test.ts news arms (all 20 read by name);
       markerCardContent.test.ts; useMarkerInfo.test.tsx; useOverlayData.test.ts news arms.
CONFIRMED: F1 blocker; F2, F3, F4, F6 major; F5, F7, F8, F9 minor.
OUTSTANDING: nothing. The one thing I could not run is the plan's manual dev-chart check
       (completion criterion 5), which needs a browser against a live feed.
```

---

## Findings

### F1 [blocker] `frontend/contract/ws_contract.json` (added at `518f936d`) breaks two Python contract gates; the suite has been RED since Phase 3

`tests/websocket/test_frontend_contract.py:189` and `:205` (at `7cfff080`) read the frontend
contract JSON and assert that **every** contract event has a matching backend serializer fixture.
Phase 3 added `NEWS_STATE` to `frontend/contract/ws_contract.json` (DECIDED 14) with no backend
serializer, because `NEWS_STATE` is built by hand in `_poll_news_once` rather than by a serializer.

Measured on the working tree at `2617086d`:

```
$ PYTHONPATH=src python -m pytest tests -q
FAILED tests/websocket/test_frontend_contract.py::test_every_event_serializer_emits_contract_fields[NEWS_STATE]
FAILED tests/websocket/test_frontend_contract.py::test_every_contract_event_has_a_fixture
2 failed, 7152 passed, 27 skipped, 14620 warnings in 613.52s
```

`git show 33c7a489:frontend/contract/ws_contract.json | grep -c NEWS_STATE` returns 0 and
`git show 518f936d:...` returns 1, so the red starts exactly at the Phase 3 green commit and has
stood through Phases 4 and 5.

**Why it was missed, and it is the more important half.** The plan's Phase 0 contract-cost note
(`tasks/news-mark-plan.md:469-475`) enumerated five touchpoints and named
`services/mock/fixtures/contract.test.ts` as *the* gate on the contract's set equality. There is a
**sixth** touchpoint and it is on the Python side. The STATUS block then repeats, at Phases 3, 4
and 5, that "ruff and pytest are unchanged by a frontend-only phase" — that premise is false for
any phase touching `frontend/contract/`, and it is what kept the gate from being run for three
phases. The plan's own completion criterion 1 (`PYTHONPATH=src python -m pytest tests -q` green) is
therefore unmet.

**Failure scenario:** none at runtime. The cost is that the project's stated verification gate has
been reporting a state nobody checked, across three phase closes.

**Fix:** decide which side the exception belongs on and state it. Either add a `NEWS_STATE` entry to
`_serializer_event_payloads()` built from the same dict shape `_poll_news_once` broadcasts (which
also pins the wire keys backend-side, something no test does today), or — if a hand-built payload is
a principled exception the way `HEAT_COLUMN`'s binary frame is — add it to an explicit exception set
in that test with the reason, so the next hand-built payload is still caught.

### F2 [major] `markerCardContent.ts` news case: nothing pins that the card describes the group LEAD

`frontend/src/features/chart/markerCardContent.ts:197-233` at `7cfff080`, the `case 'news':` block:
`const m = group[0];` supplies the card's `label`, its `time`, and every row.

**Mutation applied and SURVIVED** (in a sandbox copy, not the tree):
`const m = group[0]` -> `const m = group[group.length - 1]`.
`npx vitest run src/features/chart/markerCardContent.test.ts` -> **80 passed**; full sandbox run ->
**2340 passed** (the only 3 failing files are sandbox path artifacts: `bkh2.test.ts`,
`fetchHeatmapHistory.test.ts`, `cobParity.test.ts`, all of which read across the repo root).

Every arm in the `news marks` describe that reads `label`, `accent`, `time` or row 0 uses a
**single-member** group (`card(econ())`, `card(headline())`). The one multi-member arm, `counts the
rest of the bar and names them`, asserts only `+N more this bar` and the tail lines, and the tail is
`group.slice(1)` either way, so it passes under the mutant too.

**Failure scenario:** a 13:30 bar carrying the Core CPI print and the FF headline about it. The
tablet draws the econ lead (`newsGroups` sorts econ first, so `drawNewsPins` and `useMarkerInfo` both
key on the print). The card would be titled *"Fed speaker crosses the wires"*, carry the row
*"FF breaking news"* and no Actual/Fc/Prev, then list the CPI print underneath as one of the "+1
more" extras — while the hovered tablet's own full-height rule is keyed to the CPI. Card and mark
disagree about what is being pointed at, which is the exact defect the plan's Phase 5 note says the
shared `newsStateAt` import exists to prevent.

**Fix:** strengthen the label arm to a multi-member group whose members differ in name and kind,
e.g. assert `markerCardContent(card(econ(), headline()), 1).label === 'Core CPI m/m'` and that row 0
is `'USD · High'` rather than `'FF breaking news'`. One arm kills the mutant.

### F3 [major] `tests/websocket/test_news_state.py:135` — the row-order guard is vacuous

```python
async def test_a_reordered_snapshot_does_not_rebroadcast() -> None:
    base = _snapshot()
    second = {"events": list(base["events"]), "headlines": list(base["headlines"])}
    second["events"] = second["events"][::-1]
```

`_snapshot()` (`:32-46`) returns **one** event and **one** headline. Reversing a one-element list is
the identity, so the two snapshots are element-wise identical and this test asserts exactly what
`test_identical_second_poll_sends_nothing` (`:95`) already asserts. It cannot fail for the reason its
name and its comment give.

**Mutation applied and SURVIVED:** `sorted(...)` -> `list(...)` in the event leg of the fingerprint
(`server.py:1164-1172`). The whole file stays green.

**Failure scenario:** a future edit drops the `sorted` (or the reader's `order_by` changes, or
Postgres returns a different plan order for equal `event_time` values). The fingerprint then moves on
every poll, `broadcast_payload` fires every 60 s to every chart client, and the frontend re-runs
`applyNewsState` + `redraw` on each one. The gate the docstring calls "what makes polling affordable"
is gone with no test noticing.

**Fix:** put two events in the fixture and reverse them, or build `second` explicitly with the two
dicts swapped. One extra event in `_snapshot` makes the existing body do what it says.

### F4 [major] `pins.ts` `newsGroups` — the live-edge test is a wall-clock test, so every future-dated mark disappears whenever the tape has a gap

`frontend/src/features/chart/overlays/pins.ts:504-516` at `7cfff080`:

```ts
const spacing = n >= 2 ? vb[n - 1].time - vb[n - 2].time : 0;
const live = n > 0 && spacing > 0 && nowS >= vb[n - 1].time && nowS < vb[n - 1].time + spacing;
...
if (idx < 0) { if (!live || p.ts <= vb[n - 1].time) continue; idx = n - 1; }
```

The comment above it says the guard exists so a scrolled-back view does not date a future release to
hours ago. That is the right requirement and this is not a test of it. `live` asks *is the clock
inside the last visible bar's own minute*, which is false in two different situations: the view is
scrolled back (intended), **and the newest bar is simply older than one bar-spacing** (not intended).
The second is the tape having a gap, and it needs no user action at all.

**Measured**, `public.minute_bars` for `GCZ6`, the last 5 days, gap between consecutive bars:

| gap bucket | count | hours |
|---|---|---|
| exactly 60 s | 4130 | 68.83 |
| <= 5 min | 2 | 0.07 |
| <= 65 min (the daily CME break) | 2 | 2.03 |
| > 65 min (the weekend) | 1 | 49.02 |

Dead time is `sum(max(0, g_i - g_(i-1)))`, because inside the interval after bar `i` the spacing in
scope is the previous gap. That is about **51.1 of 119.95 hours, 42.6% of wall-clock time**, and
about **60 minutes of every trading day** even with the weekend excluded.

**Probe (executed, sandbox copy, never in the tree).** `vb = [100, 200, 300]`, one econ pin at
`ts = 100000`, gear on:

- `Date.now() = 350`, inside the last bar's window: 4 tablet corner arcs drawn, the pin is clamped.
- `Date.now() = 400`, **the same view, unmoved, one second past that window**: 0 arcs. The mark is
  not drawn and no hit is pushed.

**Failure scenario:** it is 21:15 UTC, inside the daily CME break, so the newest bar is 21:00 and no
trade has printed for fifteen minutes. Tomorrow's 12:30 UTC CPI is 15 h out, inside the `+24 h`
payload window, and the trader is looking at exactly the cue this feature was built for. The chart
shows nothing: no tablet, no tether, no hit, and no way to tell "no event scheduled" from "the tape
paused". Every already-released mark stays, because those map to their own bars, so the layer looks
alive while only the scheduled marks have gone. The same thing happens for 49 hours across a
weekend, and for one minute after any single missed print.

This is a drift from DECIDED 8 (`tasks/news-mark-plan.md:636`, "future events clamp to the live bar
as `scheduled`"), which carries no tape condition.

**Fix:** ask the question the comment asks. The engine already has the predicate — `isAtLive(view, n)`
at `frontend/src/features/chart/engine/view.ts:42`. `DrawContext` does not carry the buffer's newest
bar, but it already carries `lastPx` for exactly this reason ("the newest close in the WHOLE buffer,
which is not `vb`'s last bar once the view is scrolled back", `engine/types.ts:339-342`), so a
sibling `lastTs` and `const live = n > 0 && vb[n - 1].time === lastTs;` is the same one-field pattern
and is immune to gaps. The existing scroll-back arm keeps passing; add one arm that holds the view
still and moves the clock past the window.

### F5 [minor] `pins.ts` `newsGroups` — on a one-bar buffer the clamp guard does not run at all

Same function. With `n === 1`, `spacing` is 0, so `live` is false and the guard should cull. It never
gets the chance: `visibleIndexForTs(vb, p.ts)` is called with the default `fallbackSpacing = 0`
(`overlays/format.ts:51-62`), so that function's own `barSpacing > 0` cull is skipped and
`tsEpoch >= last` returns `n - 1`. `idx` is 0, not -1, and the branch is never entered.

**Probe (executed):** `vb = [bar(100)]`, one econ pin at `ts = 100000`, `Date.now() = 150` — the
tablet draws (4 corner arcs). An event 27 hours in the future is painted on a bar from two minutes
ago, which is the precise outcome the guard's comment says it prevents.

Reachability is narrow: `MIN_VISIBLE` is 30 (`engine/view.ts:11`) and `clampView` only goes under it
when the whole buffer is shorter, so this is a cold-start transient before the second bar exists and
not a zoom state. Minor for that reason alone.

**Fix:** falls out of F4's fix (`vb[n-1].time === lastTs` is true on a one-bar buffer only when that
bar really is the newest, and the pin then clamps deliberately rather than by accident). If F4 is not
taken, hoist the guard: `if (idx < 0 || (idx === n - 1 && p.ts > vb[n - 1].time))`.

### F6 [major] Nothing pins that the poll is ever started — a mutant that kills the whole feature in production passes the suite

`src/booksmart/websocket/server.py:506-507` at `7cfff080`, inside `start()`:

```python
if self._news_fetch is not None:
    self._news_task = asyncio.create_task(self._news_poll_loop())
```

**Mutation applied and SURVIVED** (sandbox copy): the `create_task` line -> `pass`.
`PYTHONPATH=<sandbox>/src python -m pytest <sandbox>/tests/websocket <sandbox>/tests/test_news_store_readers.py -q`
-> **2 failed, 338 passed**, and those two are F1's pre-existing contract failures, identical with
and without the mutant.

The mutant is not merely unkilled, it is unreachable by the suite: `tests/websocket/test_news_state.py`
has twelve arms and every one calls `server._poll_news_once()` directly. The only
`await server.start()` under `tests/websocket/` is `test_outbound_queue.py:232`, which constructs no
`news_fetch`. So the four things that turn a tested method into a running feature — the `start()`
create-task, the `stop()` cancel, the `_news_poll_loop` cadence, and `main.py:3050`'s
`news_fetch=_news_window` — are covered by nothing. `_news_window` itself (`main.py:3026-3040`),
including both window constants DECIDED 8 rules on, is named in no test, and
`_NEWS_POLL_INTERVAL_S` (`server.py:238`) appears in no test either, so a 60 -> 600 mutant survives
by construction.

**Failure scenario:** any edit that reorders or guards `start()` — the kind of edit this file gets
often, it is 6000-plus lines of wiring — silently ships a chart with no news layer. The frontend
degrades quietly by design (`applyNewsState` never runs and `data.news` stays empty), so there is no
exception, no log line and no failing test: the mark simply does not appear. The same hole covers a
typo in the `main.py` keyword, since `news_fetch` is an optional kwarg.

**Fix:** one arm that drives the real loop. `_NEWS_POLL_INTERVAL_S` is a class attribute, so
monkeypatch it near zero, `await server.start()`, await until the fetch counter moves, assert
`broadcast_payload` fired, then `await server.stop()` and assert the task is gone. That kills this
mutant, a `stop()`-leak mutant and the cadence mutant at once. A second small arm asserting
`_news_window()`'s two window edges against a frozen clock closes the DECIDED 8 constants.

### F7 [minor] `pins.ts` `drawNewsPins` — the hover rule on a no-print mark composites to 0.12 alpha

`drawNewsPins` opens `x.save(); x.globalAlpha = INVALID_ALPHA;` for the `noprint` state **before**
the tether/hover-rule block, so the rule is stroked with `mix(C.mid, NEWS_HOVER_RULE_ALPHA)` under a
0.35 global alpha.

**Probe (executed):** hovering a no-print econ mark gives `strokeStyle = 'rgba(#999999,0.35)'` with
`globalAlpha = 0.35`, an effective **0.1225**. The same mark while still scheduled gives the same
stroke style at `globalAlpha = 1`, i.e. 0.35.

Dimming the tablet and its stub is the point of the no-print state and is right. The hover rule is
not part of the mark, it is the affordance answering "which one am I pointing at", and at 12% over
candles it is close to invisible on the state where a user is most likely to be hovering to find out
what happened.

The plan's Phase 4 red list (`tasks/news-mark-plan.md:521`) says "hovered lead key -> one full-height
rule at 0.35" with no state qualifier, and the arm that pins it (`draw.test.ts:1079-1087`) asserts
the stroke *style* only, on a mark that is scheduled at that arm's `NOW_S`. So the composite is a
deviation that no test sees.

**Fix:** stroke the hover rule outside the dimmed region (close the `save`/`restore` around the
tablet and glyph only), or assert the intended effective alpha in a no-print hover arm and keep it
deliberately. This is a visual-design call, so it is the operator's rather than the implementer's.

### F8 [minor] `server.py` `_poll_news_once` — the fingerprint is blind to a forecast or previous revision

The fingerprint is `(key, ts, actual)` per event plus headline `key` only. `forecast` and `previous`
are broadcast in the payload and printed on the card, and neither is in the fingerprint, so a
revision to either never reaches an open chart.

This matches the plan's own A.2 wording (`tasks/news-mark-plan.md:400-401`), so it is a spec gap
rather than an implementation deviation, and it is minor because the value is a card row rather than
a mark state. It is worth naming because "previous revised" is routine on this calendar and the
scrape does update those columns, so a card can sit on a superseded number for as long as the tab
stays open.

**Fix:** add `e.get("forecast")` and `e.get("previous")` to the event tuple. The cost is one extra
broadcast on the polls where a revision lands, far below the 60 s cadence the gate protects.

### F9 [minor] A degraded store broadcasts an empty snapshot, which wipes the layer rather than holding it

Both readers return `[]` when `bd_ready()` is false (`news/store.py`, the `bd_degraded(label)`
branch). `_poll_news_once` then sees a changed fingerprint, broadcasts
`{"events": [], "headlines": []}`, and `applyNewsState` replaces `data.news` wholesale, so every news
mark leaves the chart for as long as the store is unavailable and returns on the next good poll.

Self-healing within 60 s, so minor, but on screen it is indistinguishable from "no events today",
and this repo has documented multi-hour store outages during which every other signal stayed green.

**Fix:** skip the broadcast when the fetch reports a degraded read (return `None` from `_news_window`
when `not bd_ready()` and treat `None` as "no news this tick"), so the last good snapshot stands.
One arm pins it.

---

## Mutation summary (all applied and run, in sandbox copies)

| mutant | result | where it lands |
|---|---|---|
| `const m = group[0]` -> `group[group.length - 1]` (card) | **SURVIVED** | F2 |
| `sorted(...)` -> `list(...)` in the event fingerprint | **SURVIVED** | F3 |
| `start()` create-task -> `pass` | **SURVIVED** | F6 |
| `filled()` -> `str()` (blank string no longer nulled) | killed | by the empty-key arm, `useOverlayData.test.ts:334` |

Mutants that would survive and were **not** tried by the implementer, named per the request:
`_NEWS_POLL_INTERVAL_S` 60 -> 600 (no test reads it); the `main.py` `news_fetch=` keyword removed
(optional kwarg, no test constructs the server through `main`); `_news_window`'s `timedelta(days=14)`
or `hours=24` moved (no test asserts either edge). All three are the same hole as F6 and one loop-arm
closes the first two.

Two mutants I judged **equivalent** rather than surviving, so they are not findings: dropping the
`nowS >= vb[n - 1].time` lower bound in `newsGroups` (the last visible bar cannot be in the future,
so the clause never decides anything), and reordering the `newsStateAt` disjuncts.

---

## Plan check — DECIDED 1 to 14

Implemented as ruled: 1 and 2 (`accent: 'neutral'`, `C.mid` throughout, and `draw.test.ts` pins that
the accent colour is never used), 3 (no meter row), 4 (four glyph currencies, no per-currency filter,
one `news` gear key; the store reader filters on kind only, so a fifth currency in the store would
draw a tablet with no glyph, which has its own arm), 5 (11x15 tablet, three states, 30-min grace,
glyph map, unified clustering, bias tether grammar, gear default-on under the pins master), 6
(rule over candles at 0.35 — but see F7 for the no-print composite), 7 (latest-only ring plus 60 s
fingerprint-gated poll, no NATS subject), 9 (exactly one time row, `time: cardTs(m.ts)`), 10
(headlines bypass the grace in `newsStateAt`), 11 (`OVERLAY_DEFAULTS_REV` stays 3, `news: true` in
the defaults, `bool(pn.news, d.pinsGear.news)` fills it), 13 (`NEWS_STATE` under `SECTION_TOPICS.chart`,
`topics.ts:44`, not in `BASE_TOPICS`), 14 (declared properly in the contract — which is what F1 then
trips over).

Drifted: **8**, in the second half only. The window `[now-14d, now+24h]` is exactly as ruled
(`main.py:3035-3040`); "future events clamp to the live bar as scheduled" holds only while the tape
is inside the last bar's window (F4).

Not checkable by me: 12 (which model ran which turn).

---

## Refuted

- **`main.py` `_news_window` raises `NameError` when `features.news == "off"`.** The closure is
  defined at function scope (`main.py:3026`), outside the `if news_fetch_enabled:` branch at `:2989`,
  and is store-backed on purpose so an `off` product charts the same marks.
- **A one-bar view is reachable by zooming in.** `MIN_VISIBLE = 30` (`engine/view.ts:11`) and
  `zoomView` floors `cnt` at it, so only a buffer shorter than 30 bars gets there. This is what sizes
  F5 at minor.
- **An empty-string `actual` on the wire reaches `newsStateAt` and reads as released.** Refuted
  twice over: `filled()` maps `''` to `null` in `applyNewsState`, and the scrape cannot emit it
  (`calendar.py:740-741` writes `... .strip() or None`, `:837-839` uses `get_text(strip=True)` and
  assigns only when truthy).
- **`filled()`'s blank-string guard is unpinned.** Mutation applied: `filled` -> `str`. **Killed** by
  `useOverlayData.test.ts:334` (the empty-`key` arm shares the helper). The guard is load-bearing.
- **`sorted()` in the fingerprint can raise `TypeError` on `None` vs `str`.** `natural_key` is UNIQUE
  (`booksmart_data_models.py:677`), so tuple element 0 always decides the comparison.
- **Naive/aware datetime mismatch against Postgres.** Both columns are `DateTime(timezone=True)`;
  `_epoch`'s naive fallback covers the SQLite test backend only.
- **DB session leak or event-loop block in the poll.** `get_bd_session` is an async context manager
  in both readers, the fetch is awaited, and the `json.dumps` runs over at most ~100 headlines plus
  the event list.
- **`stop()` swallows the cancel or leaks the task.** It cancels, awaits, catches `CancelledError`
  and clears the handle; the `await asyncio.sleep` sits outside the loop's `try`, so a cancel during
  the sleep propagates. (Correct by reading — but pinned by no test, which is F6.)
- **`parseRelease` rounding can print a misleading number.** `dp = max(decimalsOf(a), decimalsOf(f))`
  bounds the true difference's decimal width, so `toFixed(dp)` never truncates a real digit and never
  rounds a non-zero difference into "in line with fc"; float noise (`0.2-0.1`, `2.9-3.0`) is absorbed
  by the same call. The suffix-mismatch, `0.50|0.75`, `< 0.1%` and empty-string cases all fail closed
  through the anchored regex, and a suffix present on one side only is caught by `(a[2] ?? '') !==
  (f[2] ?? '')`.
- **The three Phase-4 arms the commit body calls vacuous in the red state are still vacuous.** All
  three are load-bearing now: the gear/cull arm, the scroll-back clamp arm and the gear-off hit arm
  each fail under the matching mutant.
- **The card and the draw pass can disagree about a mark's state.** They read the clock separately
  (`markerCardContent.ts:220` takes its own `Date.now()`), so they can differ for one frame at the
  30-minute boundary — but they share `newsStateAt`, the boundary is a fixed function of the event's
  own `ts`, and the disagreement window is sub-frame. Not worth a finding.

## Checked and clean

- `newsStateAt`: the grace is applied to `p.ts`, the event's own scheduled instant, not to the poll
  or the frame, so the boundary is stable across redraws and across the two call sites. A released
  econ row leaves on `actual !== null` before the clock is read at all, and headlines never reach the
  timed branch (DECIDED 10).
- The half-open window is consistent end to end: both readers use `stamp >= start` and `stamp < end`,
  and `_news_window` passes `[now-14d, now+24h)` for events and `[now-14d, now)` for headlines. A row
  landing exactly on `now` simply arrives on the next poll.
- The headline reader's `order_by(stamp.desc()).limit(100)` takes the newest 100, and the fingerprint
  sorts keys, so the cap cannot cause a rebroadcast by itself.
- The hover seam is pinned on the lead's `key` specifically: `useMarkerInfo.test.tsx:360` asserts
  `getHoveredMark() === 'NEW'` for a two-member group whose lead key differs from its name, so both
  a last-member mutant and a `.key` -> `.name` mutant die there.
- Draw order: news draws before bias, pinned by `draws under the bias capsule when both land on one
  bar`.
- `python -m ruff check --no-cache src scripts tests` -> **All checks passed!**
- `cd frontend && npx tsc -b` -> exit 0, no output.
- All seven news-relevant frontend suites pass at `7cfff080` (361 tests); both news pytest files pass
  (25 tests).
- The working tree has moved past `7cfff080` (bias-pin stage 5, `655d8fe2` and neighbours) and none
  of it touches a news path, so every citation above resolves with `git show 7cfff080:<path>`.
