# Range presets in market time (2026-09-21)

## STATUS

- **STATUS:** complete on branch `range-presets` (priority row 10); not in main and not deployed.
  The contract is frozen 2026-09-27, in the same commit that corrected its package B sentence:
  package B does share three files (see Anti-goals).
- **LAST UPDATED:** 2026-09-27T16:59Z, at S8. Before that, 16:40Z at the second leg's dispatch, and 2026-09-25: D-RP1 to D-RP3 decided (see DECIDED) and NEXT rewritten. Before
  that: every section is on disk: `## CONTRACT`, `## Read this first`, `## Premises`
  (41 rows), `## Decisions` (RP-D1 to RP-D13), `## Conventions`, `## Steps` (Gate 0 and S1 to S8),
  `## Instrument output`, `## Risks and escalation`, `## Working notes` (W1 to W13). The instrument
  `tasks/range-presets-find-count.py` was run against base `120f205d` and its output is recorded in
  `## Instrument output`: 23 FIND blocks, all resolving to exactly one occurrence, `not_resolved=0`.
- **TOOLS (leg 11, 2026-09-21):** PowerShell and Bash both answered the D484 three-part probe at
  leg start. Side-effect files read back by CONTENT against tokens minted that turn
  (`psprobe-leg11-*.txt` -> `psprobe-8310a71f21e1`, `bashprobe-leg11-*.txt` ->
  `bashprobe-1789981489887941`); the impossible-empty read-back `git rev-parse HEAD` returned
  `120f205d35b4f4d98c4e60d242821034a361fb38` on both shells; `git worktree list` counted **7**, and
  it must still count 7 at the end of any leg. Every count and measurement in this file was taken
  in **PowerShell**, because Bash has lost stdout on this host after passing its own probe.
  PowerShell 5.1 has no `&&`: chain with `;` and `if ($?) { }`.
- **DECIDED:** the eight rulings in `tasks/options-bugs-2026-09-18.md` "Adjudication of leg 10" are
  settled upstream and are not re-argued here. Ruling 4's open half, how the frontend gets the
  calendar, is decided in `## Decisions` as **HELLO carries the product's `MarketHoursSpec` and the
  picker reads it off `ProductContext`**; W9 to W11 in `## Working notes` carry the two rejected
  alternatives with their reasons. **2026-09-25: D-RP1 to D-RP3 stand as `## Read this first`
  writes them** (presets count sessions, `1M` is clamped on the two 30-day pickers, and the presets
  are greyed out before HELLO). The operator went with my recommendations (D298,
  `tasks/operator-rulings.md`). That isn't a go. **2026-09-27, mine:** the go is my reading of
  "continue down the list" (2026-09-27). The worktree is cut from main rather than from package B's
  branch, because package B's hunks in the three shared files are disjoint from this plan's, so this
  work doesn't wait on package B's deploy. Review need check: needed, because HELLO and the picker
  reach the running system; one review covers it at the merge into main, batched with the other rows.
  **2026-09-27, S8:** R2, the DST straddle, is closed as the elapsed-time reading the code
  implements, recorded in D613 beside ruling 7. It is worth one hour at the far edge of a range on
  two days a year, and a ruling for the ET wall-clock reading would change only `presetRange`.
- **DONE (branch `range-presets`, cut at `65cf4bda`):** Gate 0 (23 rows of 1); S1 `60706f82` red,
  S2 `334ae0f0`, S3 `db6aad7c` red, S4 `924e10d7`, S5 `36d65440` red, then `964cd18b` (the test
  calendar gets the nine 2026 holidays HELLO sends; the first leg's S6 failure was the test's
  Labor-Day-only calendar, refuted by this session against P22's real table, where the 63rd session
  before 2026-09-21 is 2026-06-22), S6 `b3d3919b`, and `974e9868` (this session's arrange fix, below).
  S8: D613 (`1456e1ed`) and the package B line (same commit). This session re-verified at
  `b3d3919b`: the three reds fail for their stated reasons, all 11 mutants are killed and restored,
  pytest 8,630 passed, ruff clean, `npx tsc -b` clean. The whole vitest run then failed 4 of 2,714,
  all passing at the control `65cf4bda`. Three were consumer tests that click a preset with no
  calendar in `ProductContext` (`RegimeTransitionsRibbon.test.tsx` twice, `SignalBoard.range.test.tsx`),
  which RP4 disables by design; the fourth, `TapePage.test.tsx`'s RANGE test, clicked 1D over a row
  two day boundaries back, which a one-trading-day 1D reaches on a weekend or a Monday (it failed on
  Sunday 2026-09-27). `974e9868` changes arranges only: the three helpers carry the mock GC facts,
  and the Tape test's row moves six days back. After it: vitest 2,714 passed, `npx tsc -b` clean,
  `range-presets-find-count.py` 23 rows, `not_resolved=0`. **The census gap:** P31 and P33 checked
  KitchenSink only, and P34 listed the nine picker call sites without asking which of their tests
  click a preset; that question would have found all four.
- **NEXT:** the batched review at the merge into main (`opus-code-reviewer`, range
  `65cf4bda..974e9868` with this plan and D613), then the merge, then the deploy on the operator's
  go in words. The deploy ships a HELLO change and a frontend change, so it needs the image rebuild
  and `scripts/deploy.ps1`'s frontend swap.
- **OPEN:** nothing.

## CONTRACT

**FROZEN:** 2026-09-27

### Deliverables

1. **RP1 - HELLO carries the product's exchange calendar.** `build_hello()` adds one
   `product.market_hours` block holding the four `MarketHoursSpec` fields the walk-back needs
   (`tz`, `open`, `close`, `holidays`), read straight off the active product's spec. No new
   constant, no second table, no change to any existing HELLO field.
2. **RP2 - the client parses that block and routes it to the picker.** `ProductFacts` gains
   `market_hours: MarketCalendar | null`, `parseProductFacts` parses it on the `roll_epoch`
   precedent (absent reads as `null` rather than rejecting the whole product block), the mock HELLO
   fixture carries it, and `RangePicker` reads the active product's copy off `ProductContext`.
3. **RP3 - a preset counts trading days and `end` clamps to the last close.** A new
   `frontend/src/products/tradingCalendar.ts` resolves `1D/3D/1W/1M/3M` as **1/3/5/21/63 sessions**,
   skipping weekends and the holidays HELLO sent; an `end` inside a weekend or a holiday clamps to
   the previous session close, an `end` inside an open session keeps its offset into that session,
   and the one-hour daily break is ignored. The resolved `start` is clamped to `maxDays` calendar
   days where a retention bound is set, exactly as `applyCustom` already clamps a custom range.
4. **RP4 - nothing silently falls back to calendar days.** With no calendar on the context the five
   preset buttons are **disabled** and carry the reason; LIVE and the custom from/to inputs are
   untouched in every case.

### Checks that decide done

Each one is file-scoped and returns in well under 20 s **on a warm frontend cache**, which
`## Conventions` makes the dispatching session's job.

| # | check | passing output |
|---|---|---|
| C1 | `PYTHONPATH=src python -m pytest tests/websocket/test_hello.py -q` | no failures |
| C2 | `PYTHONPATH=src python -m pytest tests/websocket/test_frontend_contract.py -q` | no failures |
| C3 | `cd frontend; npx vitest run src/types/guards.test.ts` | no failures |
| C4 | `cd frontend; npx vitest run src/components/RangePicker.test.tsx` | no failures |
| C5 | `cd frontend; npx vitest run src/products/tradingDay.test.ts src/components/KitchenSink.test.tsx` | no failures |
| C6 | `python -m ruff check --no-cache src scripts tests` | `All checks passed!` |
| C7 | `python tasks/range-presets-find-count.py` | every FIND row `1`, every `eol` column as recorded in Gate 0 |

`PYTHONPATH=src python -m pytest tests -q`, a whole-suite `npx vitest run` and `npx tsc -b` belong
to the session that dispatches the implementer, never to a step in this plan.

### Anti-goals

- **No second holiday table in the frontend.** The only dates the client holds are the ones HELLO
  sent it this connection. Ruling 4.
- **No change to `get_history`.** Ruling 5: rows do not exist in closed time, so only the bound
  moves. `history_api.py`'s `ts_col < before` / `ts_col >= since` comparison is untouched.
- **No change to the custom from/to range.** Ruling 3: what the operator picked is what they get,
  and closed time inside it is simply empty.
- **No change to LIVE mode**, including `TapePage`'s closed-market LIVE fallback.
- **No new round trip.** The preset resolves synchronously from data the client already has.
- **No multi-year holiday table.** `CME_HOLIDAYS_2026` covers 2026 only; ruling 7 makes that a
  `docs/work-inventory.md` row with a trigger, not work in this contract.
- **No change to which presets are disabled by retention.** The `days` field stays and stays the
  thing `maxDays` is compared against, so that set is provably identical (P20).
- **Nothing in `tasks/options-fixes-a-2026-09-18.md` or `tasks/options-fixes-b-2026-09-19.md`**
  beyond the single pointer line ruling 6 asks for. Package B also edits `guards.ts`,
  `guards.test.ts` and the mock events fixture, in hunks disjoint from this plan's (UOA and ladder
  buckets); every FIND block resolves at both `a1ccef5c` and package B's `bb08f13e`.
- **No Alembic migration, no `config/` or `skills/` edit, no deploy.**

## Read this first

One seam, four small edits and one new 90-line module. Three things are mine and are one word to
overrule.

**D-RP1 (operator-facing). A preset stops meaning what its label says in calendar terms.** `1W`
becomes 5 sessions rather than 7 days, `1M` 21 rather than 30, `3M` 63 rather than 90. On a
holiday-free stretch `1W` still spans exactly 7 calendar days, so the label stays honest there
(P17). Where it visibly moves is around a holiday and at `1M`: measured from Monday 2026-09-21,
`1M` reaches **32** calendar days back rather than 30, because 21 sessions cross five weekends and
Labor Day (P18). One word and the counts go back to calendar days.

**D-RP2 (operator-facing). On the two 30-day pickers, `1M` is clamped and therefore is NOT 21
sessions.** SVI detail and Delta detail declare `maxDays={30}`, and 21 sessions reach 32 days, so
the resolved start is pulled back to the retention edge. The alternative is a request for two days
of rows that were deleted, under a label on the same screen reading `max 30d retained`. The clamp is
the same one `applyCustom` already applies to a custom range. One word and the preset wins over the
retention bound instead.

**D-RP3 (operator-facing). Before HELLO lands, the five preset buttons are greyed out** with the
title `market calendar not loaded`, rather than quietly resolving in calendar days. In practice that
is the few hundred milliseconds between the socket opening and the `get_hello` reply, and on a dev
route with no server it is permanent. LIVE and the custom date inputs stay usable throughout. The
alternative, a hand-typed fallback calendar in the client, is what ruling 4 forbids. One word and it
falls back to calendar days instead of disabling.

**Ruling 8 is answered and it adds nothing to package B.** `options/uoa/snapshot_adapter.py` is not
on a running path: the only runtime construction of `OptionsEngine` passes no `uoa_adapter`, and the
import is under `TYPE_CHECKING` (P22). So `_calculate_dte` is dormant, exactly as review finding K7
said, and the census's recorded doubt resolves as "called inside a module nothing constructs".

## Premises

One claim per row, one label per row. **measured** is a command whose output is about the precise
quantity claimed; **mechanism** is a `file:line` read during this leg; **observed** is a pattern over
N samples.

| # | claim | label | evidence | when |
|---|---|---|---|---|
| P1 | Exactly 11 frontend files import the `RangePicker` component, and 9 of them are the census pickers R1 to R9; the other two are `KitchenSink.tsx` and the component's own test | measured | `Select-String` over `frontend/src/**/*.ts,tsx` for `import { RangePicker,` / `import { RangePicker }` -> 11 hits: `components/KitchenSink.tsx:10`, `components/RangePicker.test.tsx:4`, `features/flow/detail/DeltaDetail.tsx:15`, `features/flow/detail/SviDetail.tsx:13`, `features/flow/RegimeTransitionsRibbon.tsx:29`, `features/intel/specialists/SpecialistsPage.tsx:14`, `features/intel/SignalBoard.tsx:19`, `features/options/detail/HedgingDetail.tsx:19`, `features/options/detail/UoaDetail.tsx:25`, `features/orderflow/TapePage.tsx:21`, `features/structure/detail/ReactionsDetail.tsx:13` | 2026-09-21 |
| P2 | `subDays` occurs exactly twice in the whole frontend, both inside `RangePicker.tsx`, so there is no second preset table to find | measured | `Select-String -Pattern 'subDays\('` over `frontend/src/**/*.ts,tsx` -> `RangePicker.tsx:63` and `RangePicker.tsx:74` only | 2026-09-21 |
| P3 | A preset today is a plain calendar-day subtraction with no market awareness | mechanism | `frontend/src/components/RangePicker.tsx:63`, `onChange({ mode: 'RANGE', start: subDays(end, p.days), end })` | 2026-09-21 |
| P4 | `get_history` compares the bound as a plain column comparison, so moving the bound is the whole of the change | mechanism | `src/booksmart/websocket/history_api.py:1406-1408`: `filters = [ts_col < before_value]` then `filters.append(ts_col >= since_value)` | 2026-09-21 |
| P5 | `MarketHoursSpec` carries exactly the four fields the walk-back needs, and `is_open` is holiday, Saturday, Friday-after-close, Sunday-before-open, then the two break clauses | mechanism | `src/booksmart/products/base.py:30-43` (fields) and `:52-78` (`is_open`, the break clauses at `:70-76`) | 2026-09-21 |
| P6 | All three products carry identical `tz`/`open`/`close`/`holidays`, so the serialized calendar is the same value per product today | mechanism | `products/gc.py:55-64`, `products/es.py:72-81`, `products/nq.py:70-79`: all `America/New_York`, `18:00`, `17:00`, `CME_HOLIDAYS_2026` | 2026-09-21 |
| P7 | ES and NQ carry an extra break that GC does not, and ruling 2 discards it along with the daily break | mechanism | `products/es.py:77` and `products/nq.py:75`, `extra_breaks=((time(16, 15), time(16, 30)),)` | 2026-09-21 |
| P8 | The holiday table holds 9 dates and covers 2026 only | mechanism | `src/booksmart/products/cme_holidays.py:12-22`: 2026-01-01, 01-19, 02-16, 04-03, 05-25, 07-03, 09-07, 11-26, 12-25 | 2026-09-21 |
| P9 | HELLO already carries a per-product fact whose stated purpose is feeding this component's bounds | mechanism | `src/booksmart/websocket/hello.py:23-36`, `RETENTION_DAYS` with the comment "Feeds the client RangePicker bounds" | 2026-09-21 |
| P10 | `parseProductFacts` already has the "optional field, absent reads as null, never reject the block" precedent this needs | mechanism | `frontend/src/types/guards.ts:74-78` and `:80-92`, where `roll_epoch` is parsed but excluded from the required set | 2026-09-21 |
| P11 | `test_build_hello_shape` asserts the product key set EXACTLY, so adding a field makes it fail | mechanism | `tests/websocket/test_hello.py:37-48`, `assert set(product.keys()) == { ... }` | 2026-09-21 |
| P12 | The wire-contract test reads only `data`'s top-level keys and only as a subset, so a new key under `data.product` does not break it | mechanism | `tests/websocket/test_frontend_contract.py:209-216`: `actual = set(payload["data"].keys())`, then `missing = required - actual` | 2026-09-21 |
| P13 | The contract file's HELLO entry is `["product", "server"]`, so it needs no edit | measured | `(Get-Content frontend/contract/ws_contract.json -Raw \| ConvertFrom-Json).events.HELLO` -> `["product","server"]` | 2026-09-21 |
| P14 | No file under `frontend/src/components/` imports from `../products/` today, so RP2's context read is the first such import | measured | `Grep` for `from '../products/` and `from '../../products/` under `frontend/src/components` -> `No matches found` | 2026-09-21 |
| P15 | That import creates no cycle, because `app/sections.ts` (the only non-type import `productContext.ts` pulls in) imports nothing from the repo | measured | `Grep` for `^import\|from '` in `frontend/src/app/sections.ts` -> two hits, both the single `lucide-react` import at `:1-9` | 2026-09-21 |
| P16 | 1D from Monday 2026-09-21 08:00Z resolves to a start of 2026-09-18 08:00Z under the proposed rule | measured | Scratch simulation of the rule against the real `CME_HOLIDAYS_2026`, run outside the working tree: `now=2026-09-21T08:00:00Z start=2026-09-18T08:00:00Z end=2026-09-21T08:00:00Z` | 2026-09-21 |
| P17 | 1D from Saturday 2026-09-19 12:00Z resolves to `[2026-09-17 21:00Z, 2026-09-18 21:00Z]`, which contains Friday's whole session (Thu 22:00Z to Fri 21:00Z) | measured | Same simulation: `now=2026-09-19T12:00:00Z start=2026-09-17T21:00:00Z end=2026-09-18T21:00:00Z` | 2026-09-21 |
| P18 | 3D from Tuesday 2026-09-08 14:00Z resolves to a start of 2026-09-02 14:00Z when Labor Day is skipped | measured | Same simulation: `now=2026-09-08T14:00:00Z start=2026-09-02T14:00:00Z cal_days=6` | 2026-09-21 |
| P19 | The same walk with the holiday list emptied resolves to 2026-09-03 instead, so the holiday skip is what that arm discriminates | measured | Same simulation, control run with `HOL.clear()`: `now=2026-09-08T14:00:00Z start=2026-09-03T14:00:00Z cal_days=5` | 2026-09-21 |
| P20 | 1W (5 sessions) from Monday 2026-09-21 08:00Z is exactly 7 calendar days, so the existing 1W invariant survives on a holiday-free week | measured | Same simulation: `start=2026-09-14T08:00:00Z end=2026-09-21T08:00:00Z cal_days=7` | 2026-09-21 |
| P21 | 1M (21 sessions) from Monday 2026-09-21 08:00Z reaches 32 calendar days back, which is past a 30-day retention bound | measured | Same simulation: `start=2026-08-20T08:00:00Z end=2026-09-21T08:00:00Z cal_days=32` | 2026-09-21 |
| P22 | 3M (63 sessions) from the same instant reaches 91 calendar days, inside every retention bound that leaves 3M enabled | measured | Same simulation: `start=2026-06-22T08:00:00Z cal_days=91` | 2026-09-21 |
| P23 | Keeping the `days` field means the disabled-preset set cannot change: only `maxDays=30` disables anything today, and it disables 3M under both tables | mechanism | `RangePicker.tsx:43`, `const beyond = maxDays !== null && p.days > maxDays;`, which this plan leaves reading `p.days` | 2026-09-21 |
| P24 | `options/uoa/snapshot_adapter.py` reaches no running path, so ruling 8's gap does not exist | measured | `src` holds exactly one `OptionsEngine(` construction, `main.py:2913`, and it passes no `uoa_adapter`; the only `snapshot_adapter` mention in `src` is `engine.py:37`, inside `if TYPE_CHECKING:` at `:34`; a scan of 116 `.py` files under `scripts`, `services` and `signal_lab` returns one docstring mention and no call | 2026-09-21 |
| P25 | `tests/websocket/test_hello.py` is 7 passing tests in 3.1 s today | measured | `PYTHONPATH=src python -m pytest tests/websocket/test_hello.py -q` -> `7 passed, 2 warnings in 3.12s` | 2026-09-21 |
| P26 | `src/components/RangePicker.test.tsx` is 5 tests and `src/types/guards.test.ts` is 23 tests today, all passing | measured | `cd frontend; npx vitest run src/components/RangePicker.test.tsx src/types/guards.test.ts` -> `guards.test.ts (23 tests)`, `RangePicker.test.tsx (5 tests)`, `Tests 28 passed (28)` | 2026-09-21 |
| P27 | The first frontend command of a session costs 32.5 s, over the implementer's 30 s kill, and a warm one costs 7.1 s | measured | Same two files: cold `Duration 32.48s`, then `Measure-Command` around a second run -> `warm wall time: 7.1 s` | 2026-09-21 |
| P28 | `MOCK_PRODUCT_FACTS` is typed `Record<ProductId, ProductFacts>`, so a required field on `ProductFacts` forces all three mock entries to carry it | mechanism | `frontend/src/services/mock/fixtures/events.ts:38` | 2026-09-21 |
| P29 | `Seg` already renders `disabled` and `title` per option, so RP4 needs no new component behaviour | mechanism | `frontend/src/components/Seg.tsx:7-8` (the `SegOption` fields) and `:34-35` (where they are applied) | 2026-09-21 |
| P30 | `vi.useFakeTimers` plus `vi.setSystemTime` is an established idiom here, in 16 test files | measured | `Select-String` for `vi\.setSystemTime\|vi\.useFakeTimers` over `frontend/src/**/*.ts,tsx` -> 16 files, 15 `setSystemTime` call sites; the `beforeEach`/`afterEach` shape copied by this plan is `frontend/src/shell/KillzoneChip.test.tsx:30-35` | 2026-09-21 |
| P31 | `KitchenSink.test.tsx` renders the picker outside any `ProductContext` and asserts only that section titles render, so RP4's disabled state does not fail it | mechanism | `frontend/src/components/KitchenSink.test.tsx:14-32`: one `render` inside `MemoryRouter` + `ToastProvider` only, then a title loop including `'RANGE PICKER'` | 2026-09-21 |
| P32 | `KitchenSink` is routed inside `<App />`, so on the dev route it does sit under a real `ProductProvider` | mechanism | `frontend/src/app/router.tsx:69` opens `<Route element={<App />}>` and `:83-92` nests the kitchen-sink route inside it | 2026-09-21 |
| P33 | `ProductContext.Provider` is already the house test wrapper for product facts, in 8 test files | measured | `Grep` for `ProductContext\.Provider` under `frontend/src` -> 8 test files plus `ProductProvider.tsx:148`; the shape copied by this plan is `features/heatmap/heatmapDevRoute.test.tsx:72` | 2026-09-21 |

| P34 | The nine pickers pass exactly five distinct retention bounds - 730, 365 (x4, two of them via a named constant), 30 (x2) and `null` (x2) - so no picker passes 90 and 3M's 91 calendar days are never clamped in practice | measured | `Grep` for `maxDays=` under `frontend/src` -> 9 production call sites (`ReactionsDetail:83` 730, `TapePage:234` `MAX_RANGE_DAYS`, `RegimeTransitionsRibbon:92` `MAX_DAYS`, `SpecialistsPage:51` null, `UoaDetail:84` 365, `HedgingDetail:100` 365, `SviDetail:140` 30, `DeltaDetail:151` 30, `SignalBoard:385` null), plus `KitchenSink.tsx:275` 30; `const MAX_DAYS = 365` at `RegimeTransitionsRibbon.tsx:39` and `const MAX_RANGE_DAYS = 365` at `TapePage.tsx:43` | 2026-09-21 |
| P35 | `ProductContext` is exported directly and is `null` outside a provider, so the picker can read it without the throwing `useProduct()` helper | mechanism | `frontend/src/products/productContext.ts:21`, `createContext<ProductContextValue \| null>(null)`; the throw is in `useProduct()` at `:23-27` | 2026-09-21 |
| P36 | `guards.test.ts`'s `validProduct` is the mock HELLO payload, so adding the field to the fixture carries it into the existing degrade matrix at no cost | mechanism | `frontend/src/types/guards.test.ts:28-29`, `const hello = ev('HELLO')` then `const validProduct = hello.product` | 2026-09-21 |
| P37 | `etFields` and `etWallClockToMs` are module-private today, which is why S6 exports them rather than writing second copies | mechanism | `frontend/src/products/tradingDay.ts:98` and `:116`, both `function` with no `export` | 2026-09-21 |
| P38 | Every one of the nine pickers mounts inside `ProductProvider`, so none of them goes permanently dead under RP4 | mechanism | `frontend/src/app/router.tsx:69` wraps `/:product/:section` (`:71`) and `/:product/:section/:detail` (`:72`) in `<App />`, and `app/App.tsx:22-24` nests `<ProductProvider>` inside it; the only route outside `<App />` is `/dev/tape-perf` (`router.tsx:60-67`), which is `TapePerfPage` and is not among the 11 `RangePicker` importers in P1 | 2026-09-21 |
| P39 | An end at 23:00Z Sunday (19:00 ET, session already open) is kept as-is, and an end at 22:00Z Friday (18:00 ET, one hour after the close) clamps back to 21:00Z | measured | Same simulation: `now=2026-09-20T23:00:00Z start=2026-09-17T23:00:00Z end=2026-09-20T23:00:00Z` and `now=2026-09-18T22:00:00Z start=2026-09-17T21:00:00Z end=2026-09-18T21:00:00Z` | 2026-09-21 |
| P40 | `tests/websocket/test_frontend_contract.py` is 66 passing tests in 5.3 s wall, so S2's verification fits the implementer's 30 s kill | measured | `Measure-Command { python -m pytest tests/websocket/test_frontend_contract.py -q }` -> `66 passed, 2 warnings in 1.33s`, `wall: 5,3 s` | 2026-09-21 |
| P41 | The degrade matrix only mutates the one field named as `requiredKey`, so adding an optional field to the mock fixture cannot break it | mechanism | `frontend/src/types/guards.test.ts:45` passes `'tick_size'`, and `:52` is `nestedDegradeVariants(valid, requiredKey)` | 2026-09-21 |
| P42 | None of the nine files this plan edits changed between the instrument's base `120f205d` and HEAD `4fc08712`, so every FIND block matches the working tree as well as the base | measured | `git diff --stat 120f205d..HEAD -- <the nine targets>` -> empty; `git diff --name-only 120f205d..HEAD` -> `docs/work-inventory.md`, `tasks/candlestick-specialist-2026-09-21.md`, `tasks/operator-rulings.md`, `tasks/vp-specialist-upgrade-2026-09-21.md` | 2026-09-21 |
| P43 | `omitKey` copies every key except the named one, so calling it for a key the fixture does not yet carry is a no-op rather than a throw - which is what makes S3's absent-calendar arm fail on its assertion rather than on an error | mechanism | `frontend/src/services/mock/fixtures/degraded.ts:100-105`, `for (const k of Object.keys(obj)) if (k !== key) rest[k] = obj[k];` | 2026-09-21 |

## Decisions

**RP-D1. Ruling 4's transport: HELLO carries `product.market_hours`, and `RangePicker` reads it off
`ProductContext`.** One backend edit, one type, one guard, one mock, one context read. It reuses the
channel that already feeds this component's other server-supplied bound (P9), it needs no round trip
(the picker's `pick()` is synchronous, W10), and it leaves the client with no hand-typed dates. The
two alternatives are rejected in W9 and W10; the prop-drilled variant is rejected in W11 because
nine call sites each get a silent chance to omit it, and silent partial compliance is the one
failure the operator's ruling is about.

**RP-D2. Serialize four fields, not the whole spec: `tz`, `open`, `close`, `holidays`.** Ruling 2
discards the daily break, and `extra_breaks` is the same kind of intraday halt (P7), so neither
reaches the wire. `holiday_names` and `cash_session` are for other consumers. Sending only what the
walk-back reads keeps the payload honest about what the client is allowed to conclude from it.

**RP-D3. The field is optional on the client and parses to `null` when absent, on the `roll_epoch`
precedent (P10).** A client newer than the server must not black-hole the tick size and the sessions
over a calendar it can do without. Absent, malformed, or a timezone other than `America/New_York`
all read as `null`, and `null` disables the presets (RP4) rather than falling back to calendar days.

**RP-D4. Rejecting a non-ET timezone is deliberate, not defensive padding.** The whole walk-back is
built on `tradingDay.ts`'s ET arithmetic (P37). A product in another timezone would otherwise get
ET session boundaries applied to its calendar silently and produce ranges that look right. Today
all three products are ET (P6), so the branch is unreachable in production and exists to make a
fourth product fail loudly at the seam instead of quietly in the data.

**RP-D5. The arithmetic goes in a new `frontend/src/products/tradingCalendar.ts`, not inside
`RangePicker.tsx`.** It is a second concern (exchange calendar) in a file whose concern is a control,
it needs unit arms that do not render, and it sits next to the module it builds on.

**RP-D6. It builds on `tradingDay.ts` rather than repeating its timezone handling.** `etFields` and
`etWallClockToMs` gain `export` (P37); `currentSessionAnchor` and `sessionOpenForTradeDate` are used
as they stand. A second `Intl.DateTimeFormat` DST implementation in the same directory is the exact
thing "lean on what is already here" forbids, and the existing pair is already tested.

**RP-D7. `PRESETS` keeps `days` and gains `tradingDays`.** `days` stays the only thing compared
against `maxDays` (P23), so the disabled-preset set is provably unchanged by this work and the
retention semantics stay a statement about calendar retention, which is what retention is.

**RP-D8. The resolved start is clamped to `maxDays` with the same comparison `applyCustom` already
makes, `differenceInCalendarDays(end, start) > maxDays`, but without its `startOfDay`.** 1M reaches
32 calendar days (P21) against a 30-day bound on two pickers, and the component prints
`max 30d retained` on those same two (W13). `applyCustom` wraps its clamp in `startOfDay` because a
custom start already was one; a preset start carries a session offset, and `startOfDay` would both
discard it and reach up to a further day past the bound it exists to respect. Operator-facing as
D-RP2.

**RP-D9. The clock is a parameter.** `presetRange(cal, tradingDays, nowMs)`, with `Date.now()`
supplied at the one call site in `pick()`. That is what lets every arm assert an exact instant, and
it is why no test in this plan sleeps.

**RP-D10. Holidays travel as `YYYY-MM-DD` strings and are compared against the ET calendar date of
the instant.** That is exactly what `MarketHoursSpec.is_open` does with `instant.astimezone(tz).date()
in holidays` (P5), so the client and the server agree on what a holiday means by construction.

**RP-D11. Both walk loops carry an iteration bound and degrade rather than throw.** With a 2026-only
table (P8, ruling 7) a 2027 preset simply stops skipping holidays and keeps skipping weekends, which
is a wrong-by-one-or-two-days range rather than a hung control. The bound exists so a malformed
calendar cannot spin the render thread; it is unreachable with any real calendar.

**RP-D12. Ruling 6's pointer line goes in `tasks/options-fixes-b-2026-09-19.md`'s "Read this first",
as one line, and nothing else in package B is touched.** The two plans share no file.

**RP-D13. Ruling 7's row goes in `docs/work-inventory.md` with trigger 2026-12-01.** The `Dnnn` is
allocated at the moment of the edit by grepping that file for the highest existing number, per the
allocator rule; this plan does not reserve one, because a reserved number goes stale the moment
another session appends.

## Conventions

These bind every step below.

- **The implementer runs only the commands a step names.** Each is file-scoped and returns in well
  under 20 s warm. `PYTHONPATH=src python -m pytest tests -q`, a whole-suite `npx vitest run`,
  `npx tsc -b` and any deploy belong to the dispatching session.
- **The dispatching session warms the frontend cache before the leg starts**, by running
  `cd frontend; npx vitest run src/components/RangePicker.test.tsx` once itself. The first frontend
  command of a session costs 32.5 s against the implementer's 30 s kill; the second costs 7.1 s
  (P27). Skipping this hands the implementer a step that fails on the clock rather than on the code.
- **Red before green.** Every behaviour change is two commits: the failing test alone, then the
  code. Each red step names the assertion that must fail and the exact failure count to expect.
- **Tests assert through the seam.** For the picker that is the `TimeContext` handed to `onChange`
  and the `since`/`before` that leave `rangeBounds`; for the calendar module it is the returned
  `{start, end}`; for HELLO it is `build_hello()`'s dict. No test reads a private field, none sleeps,
  and the clock is always set with `vi.setSystemTime` inside `vi.useFakeTimers` (P30).
- **New frontend tests declare no size marker** (the project has none for vitest); new Python tests
  inherit `tests/` default small, which is correct for `test_hello.py`.
- **Comment budget.** Blocks of at most 3 consecutive comment lines, docstrings of at most 15. Every
  comment block written by this plan is inside that; none needs a `# budget:` pragma.
- **Line endings.** `python tasks/range-presets-find-count.py` prints the working-tree `eol` for each
  target. Match it: a CRLF file needs CRLF in the edit. Gate 0 records the expected table.
- **No file outside the step list is edited**, and nothing under `src/booksmart/products/`,
  `config/`, `skills/` or `frontend/dist` is touched at all.

## Steps

Eight steps in four red/green pairs plus a mutation pass and a close. Every FIND block below is
quoted from the file at base `120f205d` and counted by the instrument in Gate 0. Match the working
tree's line endings.

### Gate 0. Prove the anchors before editing anything

```
python tasks/range-presets-find-count.py
```

Every row must read `1` in the `base` column and `not_resolved=0` on the last line. The two lines
this leg recorded are in `## Instrument output` below. A row reading `0` means the file moved under
the plan: **stop and report it**, do not search for something that looks close.

### S1 (red). The HELLO block has no test yet

**File:** `tests/websocket/test_hello.py`

FIND:

```python
        "roll_epoch",
        "sessions",
    }
```

REPLACE:

```python
        "roll_epoch",
        "sessions",
        "market_hours",
    }
```

FIND:

```python
def test_roll_epoch_is_null_until_something_rolls() -> None:
```

REPLACE:

```python
def test_hello_carries_the_exchange_calendar() -> None:
    """The client resolves its range presets off this block and nothing else.

    Only the four fields a trading-day walk-back reads are sent. The daily
    maintenance break and ES/NQ's extra halt are deliberately absent: a break
    does not close a trading DAY, so it cannot move a preset boundary.
    """
    cal = build_hello()["data"]["product"]["market_hours"]
    assert set(cal.keys()) == {"tz", "open", "close", "holidays"}
    assert cal["tz"] == "America/New_York"
    assert cal["open"] == "18:00"
    assert cal["close"] == "17:00"
    assert cal["holidays"][0] == "2026-01-01"
    assert "2026-09-07" in cal["holidays"]
    assert len(cal["holidays"]) == 9


def test_roll_epoch_is_null_until_something_rolls() -> None:
```

**verify:** `PYTHONPATH=src python -m pytest tests/websocket/test_hello.py -q` prints
**`2 failed, 6 passed`**. `test_build_hello_shape` fails on the set comparison, missing
`'market_hours'`; `test_hello_carries_the_exchange_calendar` fails with
`KeyError: 'market_hours'`. Any other count means the edit landed somewhere unintended.

**Commit this alone**, so the red state is in history:
`git commit --only -- tests/websocket/test_hello.py`

### S2 (green). Serialize the four calendar fields

**File:** `src/booksmart/websocket/hello.py`

FIND:

```python
                "sessions": [dict(session) for session in SESSIONS],
            },
```

REPLACE:

```python
                "sessions": [dict(session) for session in SESSIONS],
                # Four fields only: the client resolves range presets in trading
                # DAYS, and an intraday break does not close a trading day.
                "market_hours": {
                    "tz": spec.market_hours.tz.key,
                    "open": spec.market_hours.open.strftime("%H:%M"),
                    "close": spec.market_hours.close.strftime("%H:%M"),
                    "holidays": [d.isoformat() for d in spec.market_hours.holidays],
                },
            },
```

`spec.market_hours` is the `MarketHoursSpec` on the active `ProductSpec` (P5, and
`products/gc.py:55`). `holidays` is typed `Sequence[date]`, so its order is the table's own and the
first entry is `2026-01-01` (P8). No sort, no new import, no change to the docstring.

**verify:**

```
PYTHONPATH=src python -m pytest tests/websocket/test_hello.py tests/websocket/test_frontend_contract.py -q
python -m ruff check --no-cache src scripts tests
```

First prints **`74 passed`** (8 + 66, P25 and P40) and second prints `All checks passed!`. The
contract test is in this command because it is the one that reads the HELLO payload's shape; it
needs no edit (P12, P13) and this proves it.

`git commit --only -- src/booksmart/websocket/hello.py`

### S3 (red). The client guard has no test yet

**File:** `frontend/src/types/guards.test.ts`

FIND:

```ts
describe('lenient balance/regime guards — nullable fields, never coerced to 0', () => {
```

REPLACE:

```ts
describe('parseProductFacts — market_hours is nullable, not required', () => {
  const cal = { tz: 'America/New_York', open: '18:00', close: '17:00', holidays: ['2026-01-01'] };

  it('keeps a well-formed calendar', () => {
    expect(parseProductFacts({ ...validProduct, market_hours: cal })?.market_hours).toEqual(cal);
  });

  it('answers null for an absent calendar and still parses the product', () => {
    const parsed = parseProductFacts(omitKey(validProduct, 'market_hours'));
    expect(parsed).not.toBeNull();
    expect(parsed?.market_hours).toBeNull();
  });

  it('answers null for a timezone this client cannot compute in', () => {
    // ET session arithmetic on a non-ET calendar yields ranges that look right
    // and are not; the presets disable instead of guessing.
    const other = { ...cal, tz: 'Europe/London' };
    expect(parseProductFacts({ ...validProduct, market_hours: other })?.market_hours).toBeNull();
  });

  it('answers null for a malformed holiday list', () => {
    const bad = { ...cal, holidays: [1, 2] };
    expect(parseProductFacts({ ...validProduct, market_hours: bad })?.market_hours).toBeNull();
  });
});

describe('lenient balance/regime guards — nullable fields, never coerced to 0', () => {
```

`omitKey` is already imported in this file (it is used for `roll_epoch` at `:77`).

**verify:** `cd frontend; npx vitest run src/types/guards.test.ts` prints
**`4 failed | 23 passed (27)`**. All four fail the same way: `market_hours` is not on the parsed
object, so the expression is `undefined` - the first against `toEqual(cal)`, the other three against
`toBeNull()`, which `undefined` does not satisfy.

⚠️ This commit leaves `npx tsc -b` failing, because `market_hours` is not yet on `ProductFacts`.
That is what a red commit in TypeScript looks like; vitest transpiles without typechecking, so the
arms still run. Do not run `tsc` between a red step and its green.

`git commit --only -- frontend/src/types/guards.test.ts`

### S4 (green). Type it, parse it, put it in the mock HELLO

**File 1:** `frontend/src/types/hello.ts`

FIND:

```ts
export interface ProductFacts {
```

REPLACE:

```ts
/** The four `MarketHoursSpec` fields a trading-day walk-back needs. Intraday
 *  breaks are deliberately absent: a break does not close a trading day. */
export interface MarketCalendar {
  /** IANA zone; this client computes only in `America/New_York`. */
  tz: string;
  /** Exchange-local `HH:MM` session open (18:00 ET). */
  open: string;
  /** Exchange-local `HH:MM` session close (17:00 ET). */
  close: string;
  /** Exchange holidays as `YYYY-MM-DD` in `tz`. */
  holidays: readonly string[];
}

export interface ProductFacts {
```

FIND:

```ts
  roll_epoch: number | null;
  sessions: readonly SessionSpec[];
}
```

REPLACE:

```ts
  roll_epoch: number | null;
  /** Exchange calendar for the range presets, or `null` when the server sent
   *  none or sent one this client cannot compute in. Absent from an older
   *  server's HELLO, which parses as `null` and disables the presets. */
  market_hours: MarketCalendar | null;
  sessions: readonly SessionSpec[];
}
```

**File 2:** `frontend/src/types/guards.ts`

FIND:

```ts
import type { ProductFacts, ServerFacts, SessionSpec } from './hello';
```

REPLACE:

```ts
import type { MarketCalendar, ProductFacts, ServerFacts, SessionSpec } from './hello';
```

FIND:

```ts
export function parseProductFacts(v: unknown): ProductFacts | null {
```

REPLACE:

```ts
const ET_TZ = 'America/New_York';
const HM = /^\d{2}:\d{2}$/;
const YMD = /^\d{4}-\d{2}-\d{2}$/;

function parseMarketCalendar(v: unknown): MarketCalendar | null {
  if (!isObject(v)) return null;
  const tz = str(v.tz);
  const open = str(v.open);
  const close = str(v.close);
  if (tz !== ET_TZ || open === null || close === null) return null;
  if (!HM.test(open) || !HM.test(close)) return null;
  if (!isArray(v.holidays)) return null;
  const holidays: string[] = [];
  for (const raw of v.holidays) {
    const day = str(raw);
    if (day === null || !YMD.test(day)) return null;
    holidays.push(day);
  }
  return { tz, open, close, holidays };
}

export function parseProductFacts(v: unknown): ProductFacts | null {
```

FIND:

```ts
  const roll_epoch = finiteNumber(v.roll_epoch);
  const sessions = parseSessions(v.sessions);
```

REPLACE:

```ts
  const roll_epoch = finiteNumber(v.roll_epoch);
  // Same reasoning as roll_epoch: absent or unusable reads as "no calendar",
  // which disables the presets rather than taking the whole block down.
  const market_hours = parseMarketCalendar(v.market_hours);
  const sessions = parseSessions(v.sessions);
```

FIND:

```ts
    contract,
    roll_epoch,
    sessions,
  };
}
```

REPLACE:

```ts
    contract,
    roll_epoch,
    market_hours,
    sessions,
  };
}
```

**File 3:** `frontend/src/services/mock/fixtures/events.ts`

This is the mock **server**'s HELLO payload, so the dates here are a server's calendar, not a second
client-side table; the anti-goal is not breached.

FIND:

```ts
export const MOCK_PRODUCT_FACTS: Record<ProductId, ProductFacts> = {
```

REPLACE:

```ts
// The mock server's HELLO calendar, mirroring products/cme_holidays.py.
const MARKET_HOURS = {
  tz: 'America/New_York',
  open: '18:00',
  close: '17:00',
  holidays: [
    '2026-01-01',
    '2026-01-19',
    '2026-02-16',
    '2026-04-03',
    '2026-05-25',
    '2026-07-03',
    '2026-09-07',
    '2026-11-26',
    '2026-12-25',
  ],
} as const;

export const MOCK_PRODUCT_FACTS: Record<ProductId, ProductFacts> = {
```

FIND:

```ts
    contract: 'GCQ6',
    roll_epoch: null,
    sessions: SESSIONS,
```

REPLACE:

```ts
    contract: 'GCQ6',
    roll_epoch: null,
    market_hours: MARKET_HOURS,
    sessions: SESSIONS,
```

FIND:

```ts
    contract: 'ESU6',
    roll_epoch: null,
    sessions: SESSIONS,
```

REPLACE:

```ts
    contract: 'ESU6',
    roll_epoch: null,
    market_hours: MARKET_HOURS,
    sessions: SESSIONS,
```

FIND:

```ts
    contract: 'NQU6',
    roll_epoch: null,
    sessions: SESSIONS,
```

REPLACE:

```ts
    contract: 'NQU6',
    roll_epoch: null,
    market_hours: MARKET_HOURS,
    sessions: SESSIONS,
```

**verify:** `cd frontend; npx vitest run src/types/guards.test.ts` prints **`27 passed`**. The
existing degrade matrix still passes because it only mutates `tick_size` (P41).

`git commit --only -- frontend/src/types/hello.ts frontend/src/types/guards.ts frontend/src/services/mock/fixtures/events.ts`

### S5 (red). The trading-day arithmetic has no test yet

**File 1 (new):** `frontend/src/products/tradingCalendar.test.ts`

```ts
import { describe, expect, it } from 'vitest';
import type { MarketCalendar } from '../types/hello';
import { presetRange } from './tradingCalendar';

const CAL: MarketCalendar = {
  tz: 'America/New_York',
  open: '18:00',
  close: '17:00',
  holidays: ['2026-09-07'],
};

const at = (iso: string) => Date.parse(iso);
const range = (n: number, iso: string) => presetRange(CAL, n, at(iso));

describe('presetRange', () => {
  it('counts trading days, so Monday 1D reaches back to Friday', () => {
    const r = range(1, '2026-09-21T08:00:00Z');
    expect(r.end.toISOString()).toBe('2026-09-21T08:00:00.000Z');
    expect(r.start.toISOString()).toBe('2026-09-18T08:00:00.000Z');
  });

  it('clamps an end inside the closed weekend back to the last close', () => {
    const r = range(1, '2026-09-19T12:00:00Z');
    expect(r.end.toISOString()).toBe('2026-09-18T21:00:00.000Z');
    expect(r.start.toISOString()).toBe('2026-09-17T21:00:00.000Z');
  });

  it('clamps an end an hour after the Friday close back to the close', () => {
    const r = range(1, '2026-09-18T22:00:00Z');
    expect(r.end.toISOString()).toBe('2026-09-18T21:00:00.000Z');
  });

  it('keeps an end inside the open Sunday-evening session', () => {
    const r = range(1, '2026-09-20T23:00:00Z');
    expect(r.end.toISOString()).toBe('2026-09-20T23:00:00.000Z');
    expect(r.start.toISOString()).toBe('2026-09-17T23:00:00.000Z');
  });

  it('skips an exchange holiday inside the span', () => {
    const now = '2026-09-08T14:00:00Z';
    const withHoliday = range(3, now);
    const without = presetRange({ ...CAL, holidays: [] }, 3, at(now));
    expect(withHoliday.start.toISOString()).toBe('2026-09-02T14:00:00.000Z');
    expect(without.start.toISOString()).toBe('2026-09-03T14:00:00.000Z');
  });

  it('spans seven calendar days for five sessions on a clean week', () => {
    const r = range(5, '2026-09-21T08:00:00Z');
    expect(r.start.toISOString()).toBe('2026-09-14T08:00:00.000Z');
  });

  it('reaches 32 calendar days for a 21-session month', () => {
    const r = range(21, '2026-09-21T08:00:00Z');
    expect(r.start.toISOString()).toBe('2026-08-20T08:00:00.000Z');
  });

  it('reaches 91 calendar days for a 63-session quarter', () => {
    const r = range(63, '2026-09-21T08:00:00Z');
    expect(r.start.toISOString()).toBe('2026-06-22T08:00:00.000Z');
  });
});
```

Every instant in that file is measured (P16 to P22, P39), not derived from the implementation.

**File 2:** `frontend/src/components/RangePicker.test.tsx`

FIND:

```tsx
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { differenceInCalendarDays } from 'date-fns';
import { RangePicker, type TimeContext } from './RangePicker';

describe('RangePicker', () => {
  it('emits a RANGE of the preset span', () => {
    const onChange = vi.fn();
    render(<RangePicker value={{ mode: 'LIVE' }} onChange={onChange} />);
    fireEvent.click(screen.getByRole('button', { name: '1W' }));
    const v = onChange.mock.calls[0][0] as TimeContext;
    expect(v.mode).toBe('RANGE');
    if (v.mode === 'RANGE') {
      expect(differenceInCalendarDays(v.end, v.start)).toBe(7);
    }
  });
```

REPLACE:

```tsx
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { differenceInCalendarDays } from 'date-fns';
import type { ReactElement } from 'react';
import { ProductContext } from '../products/productContext';
import { MOCK_PRODUCT_FACTS } from '../services/mock/fixtures/events';
import { RangePicker, type TimeContext } from './RangePicker';

function withProduct(ui: ReactElement) {
  return (
    <ProductContext.Provider
      value={{ active: 'gc', section: undefined, facts: { gc: MOCK_PRODUCT_FACTS.gc }, closes: {} }}
    >
      {ui}
    </ProductContext.Provider>
  );
}

function emitted(onChange: ReturnType<typeof vi.fn>): { start: Date; end: Date } {
  const v = onChange.mock.calls[0][0] as TimeContext;
  if (v.mode !== 'RANGE') throw new Error(`expected a RANGE, got ${v.mode}`);
  return { start: v.start, end: v.end };
}

describe('RangePicker', () => {
  beforeEach(() => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date('2026-09-21T08:00:00Z'));
  });
  afterEach(() => {
    vi.useRealTimers();
  });

  it('emits a RANGE one TRADING day back, so Monday 1D starts on Friday', () => {
    const onChange = vi.fn();
    render(withProduct(<RangePicker value={{ mode: 'LIVE' }} onChange={onChange} />));
    fireEvent.click(screen.getByRole('button', { name: '1D' }));
    const v = emitted(onChange);
    expect(v.end.toISOString()).toBe('2026-09-21T08:00:00.000Z');
    expect(v.start.toISOString()).toBe('2026-09-18T08:00:00.000Z');
  });

  it('emits five sessions for 1W, which is seven calendar days on a clean week', () => {
    const onChange = vi.fn();
    render(withProduct(<RangePicker value={{ mode: 'LIVE' }} onChange={onChange} />));
    fireEvent.click(screen.getByRole('button', { name: '1W' }));
    const v = emitted(onChange);
    expect(v.start.toISOString()).toBe('2026-09-14T08:00:00.000Z');
    expect(differenceInCalendarDays(v.end, v.start)).toBe(7);
  });

  it('clamps a Saturday end back to the whole Friday session', () => {
    vi.setSystemTime(new Date('2026-09-19T12:00:00Z'));
    const onChange = vi.fn();
    render(withProduct(<RangePicker value={{ mode: 'LIVE' }} onChange={onChange} />));
    fireEvent.click(screen.getByRole('button', { name: '1D' }));
    const v = emitted(onChange);
    expect(v.end.toISOString()).toBe('2026-09-18T21:00:00.000Z');
    expect(v.start.toISOString()).toBe('2026-09-17T21:00:00.000Z');
  });

  it('skips Labor Day inside a 3D span', () => {
    vi.setSystemTime(new Date('2026-09-08T14:00:00Z'));
    const onChange = vi.fn();
    render(withProduct(<RangePicker value={{ mode: 'LIVE' }} onChange={onChange} />));
    fireEvent.click(screen.getByRole('button', { name: '3D' }));
    expect(emitted(onChange).start.toISOString()).toBe('2026-09-02T14:00:00.000Z');
  });

  it('clamps a preset that overruns the retention bound', () => {
    const onChange = vi.fn();
    render(withProduct(<RangePicker value={{ mode: 'LIVE' }} onChange={onChange} maxDays={30} />));
    fireEvent.click(screen.getByRole('button', { name: '1M' }));
    const v = emitted(onChange);
    // 21 sessions is 32 calendar days, and this picker prints "max 30d retained".
    expect(differenceInCalendarDays(v.end, v.start)).toBe(30);
  });

  it('disables the presets with no calendar, and leaves LIVE and custom usable', () => {
    render(<RangePicker value={{ mode: 'LIVE' }} onChange={() => undefined} />);
    for (const label of ['1D', '3D', '1W', '1M', '3M']) {
      expect(screen.getByRole('button', { name: label })).toBeDisabled();
    }
    expect(screen.getByRole('button', { name: 'LIVE' })).toBeEnabled();
    expect(screen.getByLabelText('Range start')).toBeEnabled();
  });
```

FIND:

```tsx
  it('disables presets beyond retention and shows the honest bound', () => {
    render(<RangePicker value={{ mode: 'LIVE' }} onChange={() => undefined} maxDays={30} />);
```

REPLACE:

```tsx
  it('disables presets beyond retention and shows the honest bound', () => {
    render(withProduct(<RangePicker value={{ mode: 'LIVE' }} onChange={() => undefined} maxDays={30} />));
```

The three remaining tests (`returns to LIVE`, `applies a custom range and clamps it to retention`,
`ignores an invalid custom range`) keep their bare render on purpose: they prove LIVE and the custom
inputs still work with no calendar, which is half of RP4.

**verify:** `cd frontend; npx vitest run src/products/tradingCalendar.test.ts src/components/RangePicker.test.tsx`
fails in two distinguishable ways:

- `tradingCalendar.test.ts` does not collect at all:
  `Error: Failed to load url ./tradingCalendar`. A brand-new module has no assertion to fail yet,
  and that is the honest red for one.
- `RangePicker.test.tsx` prints **`4 failed | 6 passed (10)`**. The four failures are
  `emits a RANGE one TRADING day back` (gets 2026-09-20, a Sunday), `clamps a Saturday end` (gets
  an end of 2026-09-19T12:00Z, which is closed time), `skips Labor Day inside a 3D span` (gets
  2026-09-05), and `disables the presets with no calendar` (finds `1D` enabled).

⚠️ **Two of the six new arms pass in the red state, and that is correct rather than a mistake to
fix.** `emits five sessions for 1W` passes because 5 sessions and 7 calendar days are the same span
on a clean week (P20) - it is the regression arm for the label staying honest, not a sensitivity
arm. `clamps a preset that overruns the retention bound` passes because the old 1M is 30 calendar
days and needs no clamp, so 30 equals 30 either way. **Both are load-bearing anyway, and S7 is where
that is proven**: M6 kills the first and M8 kills the second, once 1M actually reaches 32 days. Do
not strengthen either arm to force a red here; an arm that only fails before the change and an arm
that only fails after it are both doing work.

`git commit --only -- frontend/src/products/tradingCalendar.test.ts frontend/src/components/RangePicker.test.tsx`

### S6 (green). The calendar module, its two borrowed helpers, and the picker

**File 1 (new):** `frontend/src/products/tradingCalendar.ts`

```ts
/**
 * Range presets in market time. A preset spans N TRADING days off the product's
 * HELLO calendar: weekends and exchange holidays are skipped, and an `end` in
 * closed time clamps back to the last close. Intraday breaks are ignored, since
 * a break does not close a trading day.
 */
import type { MarketCalendar } from '../types/hello';
import {
  currentSessionAnchor,
  etFields,
  etWallClockToMs,
  sessionOpenForTradeDate,
} from './tradingDay';

const DAY_S = 86_400;

/** `HH:MM` as minutes since exchange-local midnight. */
function minutes(hm: string): number {
  return Number(hm.slice(0, 2)) * 60 + Number(hm.slice(3, 5));
}

/** `YYYY-MM-DD` of a UTC-midnight trade-date stamp (epoch SECONDS). */
function tradeDateKey(tradeDateEpoch: number): string {
  return new Date(tradeDateEpoch * 1000).toISOString().slice(0, 10);
}

/** A trade date the exchange trades: Monday to Friday and not a holiday. */
function isTradingDate(cal: MarketCalendar, tradeDateEpoch: number): boolean {
  const weekday = new Date(tradeDateEpoch * 1000).getUTCDay();
  if (weekday === 0 || weekday === 6) return false;
  return !cal.holidays.includes(tradeDateKey(tradeDateEpoch));
}

/**
 * `MarketHoursSpec.is_open` MINUS its two break clauses: holiday, Saturday,
 * Friday at/after close, Sunday before open. Ported clause for clause so the
 * client and the server agree on what a closed DAY is.
 */
export function isOpenIgnoringBreaks(cal: MarketCalendar, ms: number): boolean {
  const f = etFields(ms);
  const pad = (n: number) => String(n).padStart(2, '0');
  if (cal.holidays.includes(`${f.year}-${pad(f.month)}-${pad(f.day)}`)) return false;
  const weekday = new Date(Date.UTC(f.year, f.month - 1, f.day)).getUTCDay();
  const now = f.hour * 60 + f.minute;
  if (weekday === 6) return false;
  if (weekday === 5 && now >= minutes(cal.close)) return false;
  if (weekday === 0 && now < minutes(cal.open)) return false;
  return true;
}

/** The newest session close at or before `ms`; `ms` itself if the walk runs out. */
export function lastCloseMs(cal: MarketCalendar, ms: number): number {
  const f = etFields(ms);
  const close = minutes(cal.close);
  let date = Date.UTC(f.year, f.month - 1, f.day) / 1000;
  for (let i = 0; i < 40; i += 1) {
    if (isTradingDate(cal, date)) {
      const d = new Date(date * 1000);
      // Adding the minutes to the exact hour is safe: the ET DST cutover is at
      // 02:00, which no session close is within an hour of.
      const at =
        etWallClockToMs(
          d.getUTCFullYear(),
          d.getUTCMonth() + 1,
          d.getUTCDate(),
          Math.floor(close / 60),
        ) +
        (close % 60) * 60_000;
      if (at <= ms) return at;
    }
    date -= DAY_S;
  }
  return ms;
}

/** The trade date `n` trading days before `tradeDateEpoch` (epoch SECONDS). */
export function stepBackTradingDates(
  cal: MarketCalendar,
  tradeDateEpoch: number,
  n: number,
): number {
  let date = tradeDateEpoch;
  for (let i = 0; i < n; i += 1) {
    date -= DAY_S;
    for (let guard = 0; guard < 30 && !isTradingDate(cal, date); guard += 1) date -= DAY_S;
  }
  return date;
}

/**
 * The `[start, end]` a preset of `tradingDays` sessions resolves to at `nowMs`.
 * `end` keeps its offset into the open session or clamps to the last close, and
 * `start` carries that same offset into the session `tradingDays` back.
 */
export function presetRange(
  cal: MarketCalendar,
  tradingDays: number,
  nowMs: number,
): { start: Date; end: Date } {
  const endMs = isOpenIgnoringBreaks(cal, nowMs) ? nowMs : lastCloseMs(cal, nowMs);
  const { openEpoch, tradeDateEpoch } = currentSessionAnchor(endMs);
  const offsetMs = endMs - openEpoch * 1000;
  const from = sessionOpenForTradeDate(stepBackTradingDates(cal, tradeDateEpoch, tradingDays));
  return { start: new Date(from * 1000 + offsetMs), end: new Date(endMs) };
}
```

**File 2:** `frontend/src/products/tradingDay.ts` - two keywords, nothing else.

FIND:

```ts
function etFields(ms: number): { year: number; month: number; day: number; hour: number; minute: number; second: number } {
```

REPLACE:

```ts
export function etFields(ms: number): { year: number; month: number; day: number; hour: number; minute: number; second: number } {
```

FIND:

```ts
function etWallClockToMs(year: number, month: number, day: number, hour: number): number {
```

REPLACE:

```ts
export function etWallClockToMs(year: number, month: number, day: number, hour: number): number {
```

**File 3:** `frontend/src/components/RangePicker.tsx`

FIND:

```tsx
import { useState } from 'react';
import { differenceInCalendarDays, endOfDay, isValid, parseISO, startOfDay, subDays } from 'date-fns';
import { Chip } from './Chip';
```

REPLACE:

```tsx
import { useContext, useState } from 'react';
import { differenceInCalendarDays, endOfDay, isValid, parseISO, startOfDay, subDays } from 'date-fns';
import { ProductContext } from '../products/productContext';
import { presetRange } from '../products/tradingCalendar';
import { Chip } from './Chip';
```

FIND:

```tsx
const PRESETS = [
  { label: '1D', days: 1 },
  { label: '3D', days: 3 },
  { label: '1W', days: 7 },
  { label: '1M', days: 30 },
  { label: '3M', days: 90 },
] as const;
```

REPLACE:

```tsx
// `days` is the CALENDAR span the retention bound is judged against; the range
// itself is `tradingDays` sessions back, weekends and holidays skipped.
const PRESETS = [
  { label: '1D', days: 1, tradingDays: 1 },
  { label: '3D', days: 3, tradingDays: 3 },
  { label: '1W', days: 7, tradingDays: 5 },
  { label: '1M', days: 30, tradingDays: 21 },
  { label: '3M', days: 90, tradingDays: 63 },
] as const;
```

FIND:

```tsx
/** Time-context picker (D13): LIVE + presets 1D/3D/1W/1M/3M + custom range.
 *  Presets beyond the domain's retention are disabled, and the bound is shown. */
export function RangePicker({ value, onChange, maxDays = null }: RangePickerProps) {
  const [preset, setPreset] = useState<string | null>(null);
```

REPLACE:

```tsx
/** Time-context picker (D13): LIVE + presets 1D/3D/1W/1M/3M + custom range.
 *  Presets beyond the domain's retention are disabled, and the bound is shown.
 *  A preset spans TRADING days off the product's HELLO calendar; with no
 *  calendar on the context they are disabled rather than counting weekends. */
export function RangePicker({ value, onChange, maxDays = null }: RangePickerProps) {
  const ctx = useContext(ProductContext);
  const cal = ctx ? (ctx.facts[ctx.active]?.market_hours ?? null) : null;
  const [preset, setPreset] = useState<string | null>(null);
```

FIND:

```tsx
      const beyond = maxDays !== null && p.days > maxDays;
      return {
        value: p.label,
        label: p.label,
        disabled: beyond,
        title: beyond ? `beyond retention (${maxDays}d)` : undefined,
      };
```

REPLACE:

```tsx
      const beyond = maxDays !== null && p.days > maxDays;
      return {
        value: p.label,
        label: p.label,
        disabled: beyond || cal === null,
        title: beyond
          ? `beyond retention (${maxDays}d)`
          : cal === null
            ? 'market calendar not loaded'
            : undefined,
      };
```

FIND:

```tsx
    const p = PRESETS.find((x) => x.label === v);
    if (!p) return;
    const end = new Date();
    setPreset(p.label);
    onChange({ mode: 'RANGE', start: subDays(end, p.days), end });
  };
```

REPLACE:

```tsx
    const p = PRESETS.find((x) => x.label === v);
    if (!p || cal === null) return;
    const { start: from, end } = presetRange(cal, p.tradingDays, Date.now());
    // A preset can overrun the honest retention bound this component prints:
    // 1M is 21 sessions, which is 32 calendar days against a 30-day store.
    const start =
      maxDays !== null && differenceInCalendarDays(end, from) > maxDays
        ? subDays(end, maxDays)
        : from;
    setPreset(p.label);
    onChange({ mode: 'RANGE', start, end });
  };
```

`useContext(ProductContext)` and not `useProduct()`, deliberately: `useProduct()` throws outside a
provider (P35) and three tests plus `KitchenSink` render this component bare.

**verify:**

```
cd frontend; npx vitest run src/products/tradingCalendar.test.ts src/components/RangePicker.test.tsx src/products/tradingDay.test.ts src/components/KitchenSink.test.tsx
```

All four files pass: **8 + 10 + (tradingDay's existing count) + (KitchenSink's existing count)**, no
failures. `tradingDay.test.ts` is in the command because S6 edits that file; `KitchenSink.test.tsx`
because it is the one place the component renders with no provider in a full page (P31).

`git commit --only -- frontend/src/products/tradingCalendar.ts frontend/src/products/tradingDay.ts frontend/src/components/RangePicker.tsx`

### S7. Mutation pass

Apply each mutant, run the named command, confirm the named test is what fails, then **revert the
mutant before the next one**. Report the table filled in. A survivor is a finding, not a formality:
re-derive it rather than adding an assertion that only kills that one mutant.

| # | file | mutation | test that must fail |
|---|---|---|---|
| M1 | `products/tradingCalendar.ts` | `isTradingDate`: `return !cal.holidays.includes(...)` -> `return true` | `tradingCalendar.test.ts` **skips an exchange holiday inside the span** |
| M2 | `products/tradingCalendar.ts` | `presetRange`: `isOpenIgnoringBreaks(cal, nowMs) ? nowMs : lastCloseMs(cal, nowMs)` -> `nowMs` | **clamps an end inside the closed weekend back to the last close** |
| M3 | `products/tradingCalendar.ts` | `presetRange`: `from * 1000 + offsetMs` -> `from * 1000` | **counts trading days, so Monday 1D reaches back to Friday** |
| M4 | `products/tradingCalendar.ts` | `isOpenIgnoringBreaks`: delete the `weekday === 5 && now >= minutes(cal.close)` line | **clamps an end an hour after the Friday close back to the close** |
| M5 | `products/tradingCalendar.ts` | `isOpenIgnoringBreaks`: `weekday === 0 && now < minutes(cal.open)` -> `weekday === 0` | **keeps an end inside the open Sunday-evening session** |
| M6 | `components/RangePicker.tsx` | `PRESETS`: 1W `tradingDays: 5` -> `tradingDays: 7` | `RangePicker.test.tsx` **emits five sessions for 1W** |
| M7 | `components/RangePicker.tsx` | `disabled: beyond \|\| cal === null` -> `disabled: beyond` | **disables the presets with no calendar** |
| M8 | `components/RangePicker.tsx` | the clamp ternary -> `const start = from;` | **clamps a preset that overruns the retention bound** |
| M9 | `types/guards.ts` | `parseMarketCalendar`: `tz !== ET_TZ` -> `false` | `guards.test.ts` **answers null for a timezone this client cannot compute in** |
| M10 | `types/guards.ts` | `parseMarketCalendar`: first line `if (!isObject(v)) return null;` -> `if (false) return null;` | **answers null for an absent calendar and still parses the product** |
| M11 | `websocket/hello.py` | drop the `"holidays"` line from the `market_hours` dict | `test_hello.py` **test_hello_carries_the_exchange_calendar** |

Commands, one per group, all warm:

```
cd frontend; npx vitest run src/products/tradingCalendar.test.ts src/components/RangePicker.test.tsx
cd frontend; npx vitest run src/types/guards.test.ts
PYTHONPATH=src python -m pytest tests/websocket/test_hello.py -q
```

M10 is the one worth watching. `parseMarketCalendar` is a **new guard in front of** an existing one,
and a guard added in front can revive a mutant the old guard used to kill. If M10 survives, the
absent-calendar arm is passing for the wrong reason and needs re-deriving.

Nothing is committed in S7; the tree must be identical to the end of S6 when it closes. Confirm with
`git status --porcelain`, which must print nothing.

### S8. Record the two out-of-contract items and close

**File 1:** `docs/work-inventory.md`. Allocate the next `Dnnn` by grepping that file for the highest
existing `**Dnnn**` immediately before the edit, and append a row recording ruling 7: the client's
range presets skip holidays from a table that covers 2026 only, so from 2027-01-01 a preset spanning
a holiday is one session short. **Trigger: 2026-12-01.** The row also records that the same table is
the backend's own (`products/cme_holidays.py`), so extending it fixes both sides at once.

**File 2:** `tasks/options-fixes-b-2026-09-19.md`, "Read this first" - **one line**, per ruling 6:

```
The closed-time range-preset work is a separate plan: `tasks/range-presets-market-time-2026-09-21.md`. It shares no file with this package.
```

**File 3:** this plan. Flip `STATUS:` to `complete`, set `LAST UPDATED`, and move everything that was
in `OPEN` into `DECIDED` or into the work-inventory row.

**verify:** `git status --porcelain` lists only the three files above, and
`python tasks/range-presets-find-count.py` still exits 0.

`git commit --only -- docs/work-inventory.md tasks/options-fixes-b-2026-09-19.md tasks/range-presets-market-time-2026-09-21.md`

## Instrument output

Recorded by the planning leg against base `120f205d`, by running
`python tasks/range-presets-find-count.py` with every anchor block above in place. Its last two
lines, and note that this paragraph deliberately avoids the token the instrument scans for, because
a paragraph carrying it directly above a fence makes the instrument count its own output:

```
rows=23
not_resolved=0
```

All 23 FIND blocks resolve to **exactly one** occurrence at base, and **every one of the nine target
files is CRLF**. That is the whole of what the instrument certifies: it does not check the REPLACE
side, and it cannot tell a correct edit from a wrong one. Its 23 rows cover S1 (2), S2 (1), S3 (1),
S4 (10), S5 (2) and S6 (6); the new files in S5 and S6, and the three files in S8, have no FIND block
because nothing is being found in them.

⚠️ **Re-run it before starting and treat a changed row as a stop.** The counts are taken at
`120f205d`, not at HEAD, and two sessions share this tree.

⚠️ **HEAD moved from `120f205d` to `4fc08712` during the planning leg**, which is the shared-tree
hazard doing exactly what it does. It cost nothing here: `git diff --name-only 120f205d..HEAD`
returns four files and all four are under `docs/` or `tasks/`, and the same diff restricted to the
nine target files returns **empty** (P42). So every FIND block matches the working tree as well as
the base. Re-run that second command if HEAD has moved again before the leg starts; if it returns
anything, the plan's FIND blocks need re-counting against the new revision before Gate 0 is trusted.

⚠️ **The instrument was edited during the planning leg**, so it is not a straight copy of
`tasks/options-fixes-b-find-count.py`: its step regex accepts a level-3 heading (`### S1 (red).`)
as well as a level-4 one, and a FIND block appearing before the first step heading is labelled `-`
rather than crashing. Both changes are in the version on disk.

## Risks and escalation

**This plan does not touch a high-risk surface.** No live trading or emission path, no schema
migration, no concurrency, and no irreversible data operation: there is no migration, no `config/`
or `skills/` edit, no `.env` write, and nothing under `src/booksmart/products/`. `get_history` is
explicitly unchanged (ruling 5), so no stored row is read differently and none is written at all.

**R1. Deploy ordering, and it is why RP-D3 exists.** HELLO is served by the Python container, which
changes only on a recreate, while `frontend/dist` is a bind mount caddy reads per request. So a
deploy that swaps `dist` before the Python container restarts gives a new client an old server, with
no `market_hours` on the HELLO. That parses to `null` and the presets grey out with
`market calendar not loaded` until the restart. Degraded rather than wrong, and it is the whole
reason the field is optional rather than required. Do **not** make it required to "catch" this.

**R2. The DST straddle is unproven in both directions.** `presetRange` carries the elapsed offset
from the current session's open into the session N back. Where the two sessions sit on opposite
sides of a US DST change (2026-11-01 and 2027-03-14), the start's ET wall clock differs from the
end's by an hour. Ruling 2 says `end` "keeps its offset into the trading day", and offset-into-the
-session is the literal reading, so this is arguably correct rather than a defect. **I could not
prove it either way**: no arm in this plan lands on a straddle, and deciding it is a doctrinal call
about what "the same time of day" means across a clock change, which is a decision whose product is
text a human reads. Escalate rather than guess if it comes up; the cost of being wrong is one hour
at the far edge of a range, on two days a year.

**R3. The 2026-only holiday table.** Ruling 7, recorded in S8 with trigger 2026-12-01. From
2027-01-01 the walk-back still skips weekends and stops skipping holidays, so a span crossing one
is short by a session. It degrades; it does not break, and no loop can run away, because the
weekend clause always terminates the inner walk (RP-D11).

**R4. The implementer's 30 s command kill against a cold frontend cache.** 32.5 s cold, 7.1 s warm
(P27). The dispatching session warms it before the leg (`## Conventions`). If a frontend step comes
back as `Command timed out after 30000ms`, that is the cache and not the code: warm it from the
dispatching session and re-run the same command.

**R5. A red commit leaves `npx tsc -b` failing.** S3 and S5 reference a type and a module that S4
and S6 create. Do not run `tsc` between a red and its green, and do not "fix" a red by adding the
production code to it.

**R6. Two sessions share this working tree.** Every commit in this plan is path-scoped with
`git commit --only -- <paths>`. Never `git stash`, never `git add -A`, and never
`git worktree prune`: `git worktree list` reads 7 and must still read 7 at the end.

**R7. `frontend/dist` is live.** No bare `npm run build` at any point. `npx vitest run <file>` and
`npx tsc -b` write nothing into it.

**Hard-stop and hand back if any of these fire:**

- A Gate 0 row reads `0` or `NOFILE`. The file moved under the plan; do not search for a near match.
- `test_build_hello_shape` fails after S2 for any reason other than the key set, or
  `test_frontend_contract.py` fails at all. That would mean the HELLO wire contract is stricter than
  P12 and P13 measured, and the transport decision (RP-D1) needs re-opening.
- A mutant in S7 survives. Report which, with the command and its output.
- The step list turns out to need an edit to `src/booksmart/products/`, `config/`, `skills/`,
  `frontend/dist`, or any Alembic migration. None of those is in this contract.

## Working notes

Everything below was read or run during the planning leg. A rejected option keeps its reason.

**W1. The seam is one component and one function.** `frontend/src/components/RangePicker.tsx:9-15`
holds `PRESETS = [{label:'1D',days:1},{'3D',3},{'1W',7},{'1M',30},{'3M',90}]`, and `:61-63` is the
whole defect: `const end = new Date(); onChange({ mode:'RANGE', start: subDays(end, p.days), end })`.
`rangeBounds` at `:20-23` turns the two `Date`s into epoch-second `since`/`before`. Nine pickers
(census R1-R9) are this one component.

**W2. `get_history` needs no change and must not get one (ruling 5).** Census section 2a records the
dispatch: `websocket/server.py:1565-1571` -> `history_api.py:1122-1124` -> `_load_rows` filters
`ts_col < before` and `ts_col >= since` at `:1404-1408`, which I re-read at `:1406-1408` (P4). Plain
epoch comparison, no market-hours filter. Rows do not exist in closed time, so only the bound moves.

**W3. `MarketHoursSpec` is a frozen dataclass with exactly the four fields the walk-back needs**
(`src/booksmart/products/base.py:20-44`): `tz`, `open`, `close`, `holidays`. `is_open` at `:52-78`
is: holiday on the exchange-local date -> shut; Saturday -> shut; Friday at/after `close` -> shut;
Sunday before `open` -> shut; `daily_break` and `extra_breaks` -> shut. Ruling 2 says the daily break
is ignored, so the preset predicate is `is_open` MINUS its last two clauses, which is exactly the
first four.

**W4. All three products carry the same four values today, and the plan must not depend on that.**
`products/gc.py:55-64`, `products/es.py:72-81`, `products/nq.py:70-79`: all
`tz=America/New_York, open=18:00, close=17:00, holidays=CME_HOLIDAYS_2026`. ES and NQ additionally
carry `extra_breaks=((16:15,16:30),)`, the equity-futures halt, which ruling 2 discards along with
the daily break. So the serialized calendar is per-product by construction and identical in value.

**W5. The holiday table, in full** (`products/cme_holidays.py:12-22`, 2026 only, ruling 7):
2026-01-01, 01-19, 02-16, 04-03, 05-25, 07-03, 09-07, 11-26, 12-25.

**W6. The frontend already owns DST-correct ET session arithmetic, exported and tested.**
`frontend/src/products/tradingDay.ts:130` `currentSessionAnchor(nowMs)` returns
`{openEpoch, tradeDateEpoch}` - the most recent 18:00 ET session open and the midnight-UTC stamp of
its trade date. `:180` `sessionOpenForTradeDate(tradeDateEpoch)` is the inverse. Both are DST-correct
through `etWallClockToMs`/`etOffsetMs` (`:109-119`), both are exported, and `tradingDay.test.ts`
exists. **This is the single biggest cost saving available: the walk-back needs no new timezone code,
only a trade-date step.** `etFields` and `etWallClockToMs` are module-private today and the plan
exports them rather than writing a second copy.

**W7. HELLO is the per-product fact channel and already feeds this very component.**
`src/booksmart/websocket/hello.py:39-80` `build_hello()` reads `get_active_product()` and emits
`product` + `server`. `RETENTION_DAYS` at `:25-36` carries the comment "Feeds the client RangePicker
bounds; kept as a literal server constant". So a RangePicker-facing per-product fact on HELLO is an
established pattern, not a new one.

**W8. The client-side HELLO path is `parseProductFacts` and it already has the right precedent for a
new optional field.** `frontend/src/types/guards.ts:64-105`; `roll_epoch` at `:74-78` carries the
comment that an older server omits it and that rejecting the whole product block over one field would
"take the tick size and the sessions down with it". `frontend/src/types/hello.ts:18-33` is the type.
`ProductProvider.tsx:86-97` applies it (`get_hello` request plus a `HELLO` push subscription) into
`ProductContext.facts[product]`, and `productContext.ts:30-32` exposes `useProductFacts(product)`.

**W9. REJECTED - the backend resolves the preset inside `get_history`.** Not viable: the client needs
the two `Date`s, not only the bounds it sends. `useRangeHistory.ts:45-46` reads `ctx.start`/`ctx.end`
to drive its pager, `TapePage.tsx:67-75` has its own `rangeBounds`, and `GatedAttempts.tsx:77`
RENDERS `dayLabel(ctx.start) -> dayLabel(ctx.end)`. Resolving server-side leaves all three with
nothing to read, and it would also change `get_history`, which ruling 5 forbids.

**W10. REJECTED - a `resolve_range` WS action.** `pick()` at `RangePicker.tsx:53-64` is synchronous
and calls `onChange` in the same tick. Making it a round trip adds a pending state, a failure state
and a re-entrancy question to a component nine pages mount, to compute something the client can do
with data it already receives. Largest change of the three, not the smallest.

**W11. REJECTED - a `calendar` prop passed by each page.** It is the shape `maxDays` already uses,
and it keeps `components/` free of a `products/` import (P14). It loses on the failure mode: nine
call sites must each remember to pass it, and forgetting one is SILENT, leaving that page on
calendar days with nothing failing. The operator's ruling is that EVERY date-range filter excludes
closed time, so a design with nine chances at silent partial compliance is wrong even at a similar
diff size. The context read has one call site and no such hole, and the cycle risk it raises is
measured away in P15.

**W12. Ruling 8 is measured and the answer is NO, the snapshot adapter is not on a running path.**
See P24. `_calculate_dte` at `snapshot_adapter.py:321` is dormant, K7's "dormant fourth definition"
stands, and the census's recorded discrepancy resolves as "called inside a module nothing
constructs". Nothing to add to package B.

**W13. The retention clamp is not optional bookkeeping, it is what keeps a printed promise true.**
`RangePicker.tsx:108` renders `max {maxDays}d retained` on the two 30-day pickers, and P21 measures
1M reaching 32 days. Without the clamp those two pickers would ask for two days of deleted rows under
a label saying they are not there. `applyCustom` at `:73-75` already clamps for exactly this reason,
so the clamp is the existing behaviour rather than a new rule.
