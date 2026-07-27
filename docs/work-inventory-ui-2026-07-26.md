# Work Inventory — UI / last-session surfaces (2026-07-26)

**Source:** operator observation list + 4 screenshots, 2026-07-26, with dispositions given the same
day. Every item below is **operator-approved**; nothing here is speculative scope.

**Relationship to the other documents.** This does **not** supersede `docs/work-inventory.md` — that
remains the single source of truth for the backend/emission/infra programme. This is a *sprint
inventory* for one bounded surface: the terminal UI and the "what do we show when the market is
closed" contract. Defects discovered while measuring it are cross-referenced into
`docs/bug-register-2026-07-24.md` rather than duplicated.

**Branch:** `main`. **Working tree is shared with a second session** — commit path-scoped, never
`git add -A`, never stage `docker-compose.yml` (it carries the temporary `RITHMIC_CONTRACT_OVERRIDE`)
or `docs/frontend-v2-sprint-state.md` (the other session's in-flight file).

---

## 🔴 ~~The single root cause~~ — WITHDRAWN 2026-07-26, read this before picking up any item

> **This section originally claimed seven of GC's nine WebSocket feeds had been frozen since the
> 2026-07-20 relaunch, and that ES/NQ had never published anything. That is FALSE.** The claim was
> measured off `ws_replay_state.json`, a file that **was not being written** during the period in
> question. The publish path was healthy the whole time. The corrected finding is below; the
> superseded table is kept in the git history of this file, not here, so nobody re-reads it as fact.

**What was actually happening.** The replay-state persistence code (`_resolve_replay_state_path` /
`_load_state_file` / `_write_state_file`) landed in `e9b013f` on `sprint/frontend-v2`, and reached
production only with the `075b626` merge deploy. Verified:

```
git merge-base --is-ancestor e9b013f a27946b  → NOT an ancestor   (a27946b = the 07-20 relaunch)
git merge-base --is-ancestor e9b013f 075b626  → IS an ancestor    (075b626 = merge, 2026-07-25)
```

**The relaunch image had no state-file code at all.** The logs agree exactly — in
`D:/booksmart-data/logs/booksmart.log` the GC process boots eight times between 07-20 and
2026-07-24T20:16Z and logs `Loaded WS replay state` on **none** of them, although GC's file existed
on disk from 07-19. The first such line in the file's entire history is:

| | |
|---|---|
| GC, first-ever `Loaded WS replay state` | **2026-07-24T22:39Z** (adjacent `monitoring.started` 22:39:46Z) |
| the boot immediately before it | 2026-07-24T20:16Z — no load line |
| ES, first-ever load | 2026-07-25T00:46Z |

Friday's close was 21:00Z. **Persistence went live 1h39m after the last session of the week ended**,
so no live frame has ever had the opportunity to be written to those files. GC's 19-Jul entries are
a pre-relaunch fossil from the frontend-v2 container; ES/NQ's `DELTA`+`SVI`-only content is
`ReplaySeeder` output (`backfill/seeder.py:255,263` → the delta/svi trackers → `event_bus.publish`),
produced at boot, which is why they are stamped at the last *stored* trade.

**The rings themselves were full and live all week.** `_replay_buffer` logs the ring size at every
client connect. ES, Friday 2026-07-24:

| time | frames served |
|---|---|
| 03:53Z | 518 |
| 07:56Z | 544 |
| 08:34Z | 554 |
| 08:51Z | 517 |
| 20:36Z | 548 |

The `TRADE` ring's `maxlen` is 500 (`websocket/server.py:245`), so a 548-frame serve means TRADE
alone was essentially full of live trades — on the product the withdrawn section claimed had *never
published anything*. GC served 756 / 809 / 835 / 1001 over the same period.

**The engines are healthy and so is the publish side.** Friday row counts in the production DB —
`trades` 857,224 · `delta_metrics` 556,094 · `options_trades` 204,205 · `svi_metrics` 401 ·
`hedging_pressure` 113 · `volume_profile_snapshots` 6 — are consistent with a working pipeline end to
end, not with a live compute path feeding a dead publisher.

**Consequences for this sprint:** items 2, 4, 5, 6, 7 and 9 are **not** symptoms of a shared backend
defect. Each is a UI-side question about what to render when the market is closed and the only frames
available are restored ones — which is exactly the "market closed → last session" contract in phase C.
They are now independent items with no phase-A dependency.

**Separate, genuinely dead:** `mbp_snapshots` has `max(ts) = 2026-07-08 13:07` — order-book
persistence has been down 18 days. That is a *different* gap and is logged as U14 below. It was
found on a valid surface (the DB) and survives this withdrawal.

---

## ▶ EXECUTION ORDER

Priority delegated to me by the operator and confirmed ("I'll go with your recommendation"). The
original ordering principle was *fix the source before the symptoms*. **U1 turned out not to be a
defect** (see the withdrawn section above), so phase A collapses to a verification step and phase C
loses its dependency — the ordering below is otherwise unchanged, and B was already running in
parallel.

> ✅ **SPRINT COMPLETE — all 14 items closed.** Commits, in the order they landed:
> `5524f82` U2 · `0ad9f6d` U3 · `5f19da3` U4 · `b91543c` U1 (ruled) · `472fab0` U5 · `21a4fe1` U6 ·
> `3dfe213` U7 · `15b9d16` U8 · `4d8e88a` U9 · `00102ab` U10 · `4f57d35` U5 amended (D-U22) ·
> `bbc7c05` U11 · `3c1d647` U12 · `46af53d` U13 (D74) · `0a27146` U14.
> ✅ **U1's verify step RAN — the Sunday open landed during the close-out and the result is
> conclusive** (see below). ✅ **S47 RULED AND FIXED 2026-07-27 (`a8b52f0`, D75): dimmed, not hidden.**
> The re-measure taken while shipping it says the entry understated the problem — across the last
> **14 days the signals table holds ONLY invalidated rows** (ES 3, GC 4, zero in any other status),
> so the chart's signal layer had been drawing nothing at all rather than merely hiding some pins.
> **Nothing from the first batch is left open.**
> 🔄 **REOPENED 2026-07-27 with a second batch — see Phase H, now also CLOSED.** Six operator
> observations off the deployed build: two were questions (drawing tools, SVI staleness) and are
> answered there; four were work and all four shipped — **U15** `f86bdbb` (D77), **U16** `54669c8`,
> **U17** `17412e3` (D78), **U18** `5535d9f` (D79). Nothing from either batch is left open.

#### ✅ U1 VERIFIED — 2026-07-26 22:50Z, ~50 min after the Sunday 22:00Z open

**The re-measure was NOT taken from the state file, and that is the point.** `_write_state_file` runs
from `stop()`, i.e. container shutdown, so with the stack up the file still holds its pre-open
snapshot no matter what the ring is doing — re-dumping it would have re-run the exact measurement
error that produced S43. The valid surface is the **live channel**: connect a client per product and
tally what the server actually sends. (Frames are **msgpack**, not JSON, and the envelope key is
**`eventType`** — two takes returned an empty tally before that was established.)

**All seven types S43 called dead publishers arrive live on all three products, `restored=0`:**

| type | GC | ES | NQ |
|---|---|---|---|
| `PRICE_TICK` | 322 | 767 | 278 |
| `OPTIONS_LADDER` | 1 | 2 | — |
| `VOLUME_PROFILE` | 2 | 1 | 2 |
| `REGIME_UPDATE` | 1 | 1 | 2 |
| `KILLZONE_UPDATE` | 2 | 1 | 2 |
| `COB_SNAPSHOT` | 2 | 1 | 3 |
| `HEDGING_PRESSURE` | 1 | 1 | — |
| **total distinct types** | **23** | **19** | **19** |

GC's only restored frames were history-ring replay (`LIQUIDITY_MARKER` 113/200, `LEVEL_REACTION` 5/12,
`UOA` 2/2) — the ring doing its job, not a fossil on the live channel. **This closes S43 on its own
stated terms** (*"if the seven types populate, this is closed for good"*) and confirms **D-U5**.

⚠ **One probe artifact worth recording so it is not read as a finding:** a first pass reported
*"ES — no frames"*. ES was ingesting normally throughout (707 trades in the preceding 10 minutes,
newest 83 s old), and an ES-only re-run captured **1,422 frames across 19 types in 25 s**. The tally
keyed sockets on `ws.url().split('/ws/')[1]`, which does not survive a query string — the frames were
captured and filed under a key nobody read. Checking the DB before believing the probe is what
stopped it becoming S52.

🔎 **S46's first surface has already self-corrected:** GC's product tile now reads `4094.1 +0.96%`
against the `3998.25 −1.40%` fossil the sprint found. The other three fossil surfaces need a cold
load to re-check.

| phase | items | status | why here |
|---|---|---|---|
| **A — source** | U1 | ✅ **RULED not a defect, and CONFIRMED at the 2026-07-26 22:00Z open** — all 7 disputed types live on all 3 products, `restored=0`. | The premise was measured off a file that was not being written. Nothing to fix. |
| **B — chrome** | U2, U3, U4, U5 | ✅ U2 ✅ U3 ✅ U4 ✅ U5 (amended — D-U22) | No data dependency, cheap, immediately visible. |
| **C — the contract** | U6, U7, U8 | ✅ U6 ✅ U7 ✅ U8 | The "market closed → last session" principle, applied app-wide. **No longer blocked on A** — these were always UI-side decisions. |
| **D — structure** | U9 | ✅ U9 | Self-contained page surgery + two real bugs. |
| **E — options** | U10, U11 | ✅ U10 ✅ U11 | 0DTE last-session + UOA truncation + the new bias-split analytic. |
| **F — intel** | U12 | ✅ U12 | Specialists tab cache. |
| **G — record** | U13, U14 | ✅ U13, ✅ U14 | Rulings and newly-found defects into the register. |
| **H — second batch** | U15–U18 (+ 2 questions) | ✅ U15 · U16 U17 U18 queued | Operator observations off the deployed build, 2026-07-27. Same surface, same contract. |

**Model routing** (per the standing policy): plan at `max` (`opus-planner`) → implement at `high` →
per-phase review at `xhigh` (`opus-phase-reviewer`) → **two-model council** (`opus-reviewer`) at the
whole-sprint close. The `xhigh`-implement + council carve-out existed for U1 because it touched the
live publish path; with U1 ruled out, **no item in this sprint touches backend code** and everything
remaining is UI-only, so phase review is the gate throughout.

---

## Phase A — the source

### U1 · ~~Revive the seven dead publishers~~ — **RULED: not a defect** (2026-07-26)

**Operator items formerly covered:** 2, 4, 5, 6, 7, 9. They are now independent UI items; see phase C.

**Original claim.** Seven WS publishers dead on GC since the 07-20 relaunch, all nine dead on ES/NQ.

**Why it was wrong.** The evidence was `ws_replay_state.json`, and the persistence code that writes
that file was not in the deployed image until `075b626` (2026-07-24T22:39Z) — 1h39m *after* the last
market session of the week closed. Every file I measured was either a pre-relaunch fossil (GC,
frozen at 07-19T23:05 because that is genuinely the last time the then-current code wrote it) or
boot-time `ReplaySeeder` output (ES/NQ, hence `DELTA`+`SVI` only). The rings were full of live data
throughout: ES served 517–554-frame replays to clients across Friday against a 500-frame `TRADE`
`maxlen`. Full evidence in the withdrawn section at the top of this file.

**Code changed: none.** No fix is warranted. Two consequences were recorded instead:

1. `frontend/src/shell/StaleBadge.tsx` carried the false measurement in its docstring (landed in
   `0ad9f6d` before the trace completed) — **corrected in the same commit as this ruling.**
2. The S43 badge is behaving correctly. On GC it currently stands during trading because the
   restored frames really are from 07-19 — a *self-correcting* artifact of the frozen file, not a
   badge defect. The first live session after `075b626` overwrites them.

**Considered and rejected — a max-age TTL on restore** (drop restored frames older than N hours in
`_load_state_file`). GC today replays a 500-frame 19-Jul tape to every connecting client, which
argues for it. Rejected because the pathology *is* the frozen file, and the frozen file is already
fixed: from now on the newest restore can only ever be "since the last close", which is precisely
what the weekend surface is supposed to show. A TTL would blank the weekend screen — deleting
information the operator uses — to solve a condition that cannot recur. Revisit only if a restore is
ever observed to be older than the previous session's close.

**Considered and rejected — per-type counters in `_buffer_message`.** The gap that made this
expensive to diagnose was that `_replay_buffer` logs only a ring *total*, so "which types are live"
was unanswerable from logs. But `ws_replay_state.json` now works, and it *is* a per-type census —
the observability already exists, it just was not being written when I looked.

**verify (the one open step):** after the next Sunday 22:00Z open, dump all three
`<DATA_ROOT>/ws_replay_state.json` ~5 minutes in. Expect `TRADE`, `PRICE_TICK`, `REGIME_UPDATE`,
`COB_SNAPSHOT`, `KILLZONE_UPDATE` &c. populated with frames stamped inside that window, on all three
products. **If they are not, that is a new finding on a valid surface** and U1 reopens with real
evidence behind it. Last feed activity on record: `Subscribing to active instrument via NATS:
ESU6:CME` 2026-07-24T20:30:44Z → `Market feeds disconnected: market_closed` 21:00:12Z.

**Not proven, and deliberately left so:** per-type liveness on Friday. `_replay_buffer` logs only the
total, so `TRADE` is proven full (548 > maxlen 500) but the other six are supported circumstantially
— on the ES boot at 20:27Z, before the feed connected at 20:30:44Z, the ring plateaued at exactly
5–6 frames (seeder `DELTA`+`SVI` plus the four latest-only gated loops), then jumped to 548 once
trades flowed. The re-measure above settles it directly, which is why no further tracing was done.

---

## Phase B — chrome (parallel with A)

### U2 · Header out of frame

**Operator item 1.** Product tiles overflow the 46px topbar by ↑13.9/↓12.9 at **every** width tested
(1680→1280); the hedging segment additionally overflows ↑3.5/↓2.5 at **≤1536px**. Cause: the price
line inside `.prod` wraps to two lines (34.8px), and the segments are allowed to shrink.

**Fix.** `frontend/src/shell/shell.css` — `white-space: nowrap` on `.prod .px`, and stop the products
and hedging segments from shrinking below their content. Do not grow the bar height; the 46px row is
part of the grid template (`.shell{grid-template:auto 1fr / 56px 1fr}`).

**verify:** re-run `headerprobe3.mjs`; every segment must report `↑0/↓0` at 1280, 1366, 1440, 1536,
1680. Zero overflow at all five, or the item is not done.

### U3 · Stale pill — drop the feed count

**Operator item 2, disposition: "I dont need to know the number of feeds you can remove that, the
rest of the pill is fine, it shows the last time we got data."**

`frontend/src/shell/StaleBadge.tsx` currently renders
`NOT LIVE · {label} · AS OF {when}` where `label` is the feed name when one feed is restored and
`${n} FEEDS` when several. Remove the count. Keep the per-feed breakdown in the `title` tooltip —
that is where the detail belongs, and it costs nothing.

**Semantics ruling (see D-U1 below): keep OLDEST.** After U1 lands, all restored feeds come from the
same shutdown, so oldest ≈ newest and the "Mon 20 Jul" complaint dissolves on its own.

**verify:** pill reads `NOT LIVE · AS OF <date>` with no count; tooltip still lists every restored
feed and its own date.

### U4 · Clock is missing the killzone

**Operator item 2b: "the info next to it (with the current date and time) is missing the killzone
name in short (this will apply when the market is open)."**

`frontend/src/shell/Clocks.tsx` renders time + date only. Add the short session name, shown only when
the market is open (`useMarketState().open === true`) — blank, not `—`, when closed, so the closed
board stays quiet.

Vocabulary from `src/booksmart/killzones/scheduler.py:125` (UTC): `SYDNEY` 21:00–00:00 → **SYD**,
`ASIA` 00:00–07:00 → **ASIA**, `LONDON` 07:00–13:00 → **LDN**, `NEW_YORK` 13:00–21:00 → **NY**.

**verify:** market open → clock shows the current session short form and it matches
`KillzoneChip`; market closed → no session text.

### U5 · Follow-through star

**Operator item 3, disposition: "star will be on the bubble centre… make it much darker than the
bubble in light mode and much lighter than the bubble in dark mode", static size.**

`frontend/src/features/chart/overlays/largeTrades.ts:61-66` currently draws the text `FT` below the
bubble in the accent colour. Replace with a filled star **at the bubble centre**, **fixed radius**
(independent of `gear.sizeMode` and of `gear.staticPx`), coloured from the bubble's own side colour
(`C.bull` / `C.bear`): substantially darkened in light theme, substantially lightened in dark theme.

**verify:** visual check on `/gc/chart` in both themes with `ftBadges` on; star sits at the bubble
centre, same size on every bubble, legible against both a bull and a bear bubble in both themes.

#### ✅ AMENDED — the star is PROPORTIONAL, not fixed (D-U22, commit `4f57d35`)

"Fixed radius / same size on every bubble" above is **superseded**. Operator, same day: the flat
4.2px star was unreadable on exactly the large prints that matter. It is now `0.7 × r`, and the
clamp that guarded the old constant is deleted — a ratio below 1 cannot exceed its bubble.

The verify line's "same size on every bubble" is retired with it; the two-size comparison moved
into the unit test, because **follow-throughs are too rare to compare two on one screen**: the whole
`large_trade_followthroughs` table holds 42 GC rows since 15 June, and the 3-day hydrate window the
chart requests contained exactly one (2026-07-24 05:09:06, `GCQ6:1784869746:651265`).

Verified by tracing the live canvas rather than by eye, since one mark cannot show a ratio:

| | measured on `https://localhost/gc/chart` |
|---|---|
| bubble radius | 12.25 |
| star outer / inner | 8.57 / 3.60 |
| **outer ÷ bubble** | **0.700** |
| inner ÷ outer | 0.420 |
| centre | coincident with the bubble's own `arc()` |

Same figures on the 1H and 4H views (the 5M view stops short of 24 July). 8.57px on a *mid-sized*
bubble already clears the 8px static-pin parity the operator originally asked for.

---

## Phase C — the "market closed → last session" contract

**Operator granted the general principle** ("yes") — when the market is closed, every surface falls
back to the last session it had data for, rather than rendering blanks.

### U6 · Flow page blanks — ✅ DONE

**Operator item 6.** ⚠ The original framing here (Flow renders empty because the ring is frozen) went
with U1. **Measured instead** by loading all three `/flow` pages against the live system: the page is
not blank. Delta, SVI, Session CVD and the Regime Transitions ribbon all render Friday's data on all
three products (GC Δ +23 · ES Δ +299 · NQ Δ −202, `AS OF FRI 20:59 UTC`). The fallback contract was
already being honoured everywhere a stored source exists.

What was actually empty, and why — each checked against the DB rather than assumed:

| surface | state | stored source? | verdict |
|---|---|---|---|
| **Regime Monitor** | 9 rungs of `·`, all three products | **no** — LIVE-only by §4.9; `regime_transitions` covers 3 of the 9 windows (15m/30m/1h) | ⬅ **the defect** |
| COB, ES/NQ | "no book data · market closed" | no — `mbp_snapshots` dead since 2026-07-08 | already honest |
| COB, GC | full book, no in-module staleness mark | it is a 2026-07-19 fossil | new find → U14 |
| `PRIOR SESSION —` | all three | no — client-side store, only fills by observing a session roll live | honest |
| `PRESSURE · EMA —` | all three | no — backend sends null during warm-up | honest |

**Root cause of the one real blank.** The ladder is LIVE-only *by design*, so with no live frame there
is nothing to fall back to — but it rendered nine `·`, which reads as "computed, and the answer is
nothing" rather than "no data". Confirmed at source: GC's restored `REGIME_UPDATE` carries
`price_regime: null` on **every** rung with `returns_points` populated — the engine had data but not
yet enough history to classify. The frontend was rendering exactly what it was sent.

**Fix.** `RegimeModule` now uses the `EmptyState` its neighbour `CobModule` already uses, keeping the
two causes apart: **no frame at all** → `no regime data · market closed`; **a frame that classifies
no rung** → `regime warming up`. The "market closed" wording is unreachable while a frame is
arriving, so it cannot appear during live trading. `hasRenderedRung` measures through the cell
mapping, not raw nulls, so an unrecognised backend label (which `priceCell` folds to `·`) also counts
as unfilled instead of producing a dotted ladder with no explanation.

**No hydrate was added** — see D-U8.

**verified:** re-probed all three live. GC → `regime warming up` (it has the restored frame); ES/NQ →
`no regime data · market closed` (no frame ever). 4 new tests; `src/features/flow` 83 green.

### U7 · Events page shows nothing — ✅ DONE

**Operator item 7.** Friday data exists and was counted. Measuring it properly (the whole trading
day, Thu 21:00Z → Fri 21:00Z, all six tape domains rather than three) gives:

| domain | ESU6 | GCQ6 | NQU6 |
|---|---|---|---|
| `absorption_events` | 7 | 12 | 12 |
| `sweep_events` | 18 | 11 | 17 |
| `large_trade_alerts` | 20 | 23 | 149 |
| `large_trade_followthroughs` | 1 | 1 | 3 |
| `liquidity_dynamics` | 41 | 1075 | 357 |
| `booksmart_data.level_reactions` | 16 | 11 | 61 |
| **total** | **103** | **1133** | **599** |

So the page was not empty because the tape was quiet. **Three separate causes, all real:**

1. **The pager was never gated on `connected` (D-H1) — the primary defect.**
   `useOrderflowHistory` fired its six-domain fetch from a bare `useEffect`, and
   `ConnectionManager.request` rejects INSTANTLY while connecting (`server`-side never sees it).
   The empty `catch` has no retry, so a cold load of `/{product}/orderflow` lost all six domains
   permanently and the page fell back to whatever the live/replay ring happened to hold. **It was
   the only history hydrate in the app without the gate** — chart, overlays, flow, regime
   transitions, specialists, briefs, signals, options and structure all use it.
   *Measured:* tapping the WS frames and the ES container log, **not one tape-domain
   `get_history` reached the server** on any product. Only `daily_bars` / `hedging` /
   `options_snapshots` (which are gated) got through.
2. **The LIVE window is the CURRENT trading day, which on a weekend is empty.**
   `rangeBounds` anchors `sinceS` to `tradingDayStartEpoch()` — on a Sunday afternoon that is
   SATURDAY 21:00Z, one boundary ABOVE Friday's session. Verified: zero rows in
   `[Sat 21:00Z, now]` across every domain and product.
3. **GC's replay ring is a fossil and counted as "live".** The ring still served the
   2026-07-19 state file, so 40 week-old liquidity markers arrived as live events, suppressed the
   fallback, and were rendered as if they were now (first row stamped 23:05Z on 07-19). Logged to
   U14 as a backend/ring defect in its own right.

**Built:** the gate (matching the other twelve hydrates, re-firing on reconnect so an outage
self-heals); `lastSession.ts` + a one-shot widened re-query pinned to the newest trading day it
finds; and a live-tape freshness rule — with the market shut, a tape whose newest event predates
the current trading day is the ring serving a fossil, not live data. Strip metrics run over the
fallback session against its own last event, so EV/HR and LAST LT are in-session rates rather than
`0` and `2880m`. The strip carries `AS OF FRI 20:59 UTC` (the Flow-page idiom) so the tape is never
read as today's, and a dry 7-day sweep says so instead of falling back to the generic empty state.

**verified live 2026-07-26 22:2xZ — all three reconcile exactly:**

| | GC | ES | NQ |
|---|---|---|---|
| `EVENTS / SESSION` × 4 sessions | 283.3 → **1133** | 25.8 → **103** | 149.8 → **599** |
| DB total (table above) | **1133** ✓ | **103** ✓ | **599** ✓ |
| `FT FIRE RATE` | 4% = 1/23 ✓ | 5% = 1/20 ✓ | 2% = 3/149 ✓ |
| `AS OF` | FRI 20:59 UTC ✓ | FRI 17:06 UTC ✓ | FRI 20:44 UTC ✓ |

988 frontend tests green (was 968); 19 new.

### U8 · ES/NQ daily-return `—`, and the MARKET CLOSED latency — ✅ DONE

**Operator item 5** ("the es and nq tabs still show `—` next to the symbols where daily return should
be — this was fixed for gc"), disposition **"yes we can use that as a fix"** for the daily-bar
fallback.

**One root cause under both halves, measured** — the persisted replay ring, dumped per container:

| `latest_events` in `<DATA_ROOT>/ws_replay_state.json` | GC | ES | NQ |
|---|---|---|---|
| types held | 9 | **2** | **2** |
| `PRICE_TICK` | `3998.25` @ 2026-07-19T23:05Z | **absent** | **absent** |
| `KILLZONE_UPDATE` | `SYDNEY` @ 2026-07-19T23:05Z | **absent** | **absent** |

ES/NQ hold only `DELTA` and `SVI`. That single fact produced both symptoms: no tick → the Δ%
dashed, and no killzone frame → `useMarketState` had to wait out its no-frame cap. **And GC was not
"working" — it was wrong in the other direction:** its tile priced gold at the week-old `3998.25`
against Friday's `4055.2`, inventing a −1.40% move and showing it as now.

So the operator's framing ("this was fixed for gc") does not survive measurement, and neither does
this section's own earlier claim that ES/NQ "have no `KILLZONE_UPDATE` frame ever" — see D-U15.

**What was built**

- `products/tradingDay.ts` — `priorDailyClose` → **`sessionCloses`**, returning three closes with
  three jobs: `prior` (newest strictly below the trading-day boundary — the live-tick denominator,
  and the only one right in a session's first minutes), and `last`/`prev` (the two newest closes
  whatever day they fall on — the pair that still means something when the market is shut, where
  `prior` collapses onto `last` and would render a false 0%).
- `products/quote.ts` (new) — **`tileQuote`**, one pure function behind both the switcher tiles and
  the peek dock: a live tick prices against `prior`; no usable tick falls back to `last` vs `prev`;
  a **restored** tick whose data predates the current trading day is dropped rather than rendered
  (the `restored_from` marker, via the existing `store/staleness`). Same fossil rule U7 applied to
  the tape's live ring, with a stronger discriminator than a timestamp heuristic.
- `productContext` — `priorClose` (a bare number per product) → `closes` (a `SessionCloses`).
- `shell/useMarketState.ts` — the no-frame wait split off `STALE_AFTER_S` into **`NO_FRAME_CAP_S =
  40`**, plus a one-shot timer that fires *at* the cap instead of deferring the verdict to the next
  coarse 30s tick.

**Verified live** (2026-07-26, market shut; DB values from `minute_bars` bucketed on the house
18:00 ET trade date):

| | GC | ES | NQ |
|---|---|---|---|
| tile | `4055.2 +0.08%` | `7445.25 −0.14%` | `28304.75 −1.51%` |
| Fri close / Thu close (DB) | 4055.20 / 4052.00 | 7445.25 / 7455.75 | 28304.75 / 28739.25 |
| computed | +0.079% ✓ | −0.141% ✓ | −1.512% ✓ |
| MARKET CLOSED after | 1.1s | **40.6s** (was 120s) | **41.7s** (was 120s) |

GC's tile no longer shows the fossil. GC's 1.1s is still the fossil frame answering instantly — see
D-U15 for why that is the accident and not the target.

1004 frontend tests green (was 988); 16 new.

---

## Phase D — Structure page

### U9 · Remove Level Reactions, stack Session Ranges, fix two bugs — ✅ DONE

**Operator item 8, disposition: "yes lets do that, and also I agree we should fix those bugs."**

Three separable changes in `frontend/src/features/structure/`:

1. **Remove `LevelReactionsModule`** from `StructurePage.tsx:89-94`. Delete the module and any
   imports/props it alone required; leave `booksmart_data.level_reactions` and its backend writer
   alone — this is a UI removal, not a data-path change.
2. **Layout.** Session Ranges moves under Volume Profile on the right column (the VP card's lower
   half is empty); Key Levels spans both rows on the left.
3. **Bug A — "New York is LIVE" while the market is closed.** `sessionRanges.ts` derives status from
   pure wall-clock (`nowS < startS → UPCOMING`, `nowS >= endS → CLOSED`, else `LIVE`). It never
   consults market state. Status must require **market-open AND clock**; when closed, no session is
   LIVE.
4. **Bug B — no hi/lo/range.** Hi/lo are accumulated from live `PRICE_TICK` **from component mount
   forward** — a known deviation documented in the module's own docstring. With no ticks there is
   nothing to accumulate. Source hi/lo from `minute_bars` history for the session window instead.

**verify:** market closed → no LIVE session; every completed session for the current trade date shows
hi, lo and range, reconciled against a `minute_bars` query for that window; Structure page renders
three modules in the agreed layout with no empty lower half on the VP card.

#### What was built

1. **Module removed.** `LevelReactionsModule.tsx` deleted along with its `.lr-*` CSS block (used by
   nothing else) and its two module tests. `LEVEL_REACTION` is still subscribed and still seeded from
   `get_history` — it is the KeyLevels **NAKED** cross-reference, so the data path is untouched, as
   the item required. `ReactionsDetail` (`/{product}/structure/reactions`) is left registered and
   tested but is now **unlinked** — see D-U17.
2. **Layout.** `#m-levels { grid-row: span 2 }` in `structure.css`; auto-placement then puts Session
   Ranges at row 2 / col 8, under Volume Profile. Reset to `auto` under the ≤1080px rule where every
   card is already forced to span 12. Measured live: `m-levels span 7 / row span 2`, `m-profile span
   5`, `m-ranges span 5`.
3. **Bug A.** `computeSessionRanges` takes `marketOpen: boolean | null`. Only `false` demotes a
   clock-live session to CLOSED; `null` (no killzone frame yet) is left alone so a cold boot does not
   flash CLOSED. `StructurePage` reads `useMarketState()` **before** the live hub and threads it in.
4. **Bug B.** The 1-min buffer is seeded from a connection-gated `get_bars {limit: 2000}` page and
   only then widened by live ticks (widen, not replace — both describe the same minute, which also
   makes the reconnect re-issue idempotent). 2000 > the 1440 minutes a trading day can hold, so
   coverage of the rendered day is true by construction. Retention was re-anchored from `now` to the
   **newest bar** — a now-anchored 24h cutoff deleted the entire weekend seed on the first tick.

Two consequences that fell out of the fix and are decided rather than assumed: **D-U16** (fall back
to the newest day that traded, and label it) and **D-U18** (the strip's RANGE chip needed a fallback
of its own once no session can be LIVE).

#### Live verification — Sunday 2026-07-26, market shut

Every rendered figure reconciled against `minute_bars` for the same window
(`timestamp >= start AND < end`, the client's own half-open rule). All three products, all four
sessions, **12 of 12 exact**:

| session (2026-07-24) | GC rendered | GC `minute_bars` | ES rendered | ES `minute_bars` | NQ rendered | NQ `minute_bars` |
|---|---|---|---|---|---|---|
| SYDNEY | 4053.8 / 4049.5 / 4.3 | 4053.8000 / 4049.5000 / 4.3000 | 7456.50 / 7442.75 / 13.75 | ✓ | 28747.00 / 28624.00 / 123.00 | ✓ |
| ASIA | 4054.1 / 4024.0 / 30.1 | 4054.1000 / 4024.0000 / 30.1000 | 7459.25 / 7433.75 / 25.50 | ✓ | 28724.00 / 28465.50 / 258.50 | ✓ |
| LONDON | 4067.0 / 4037.5 / 29.5 | 4067.0000 / 4037.5000 / 29.5000 | 7469.00 / 7442.00 / 27.00 | ✓ | 28706.25 / 28536.50 / 169.75 | ✓ |
| NEW_YORK | 4085.2 / 4046.9 / 38.3 | 4085.2000 / 4046.9000 / 38.3000 | 7496.50 / 7431.50 / 65.00 | ✓ | 28630.75 / 28212.50 / 418.25 | ✓ |

- **No session is LIVE on any product** — four CLOSED rows each (pre-fix: NEW_YORK read LIVE, its
  window containing Sunday's clock).
- Header badge reads **2026-07-24** on all three, so the fallback day is named rather than implied.
- RANGE chip: GC `38.3`, ES `65.00`, NQ `418.25` — the NEW_YORK range, i.e. the newest closed row.
- Front months resolved as expected (`GCQ6` under the temporary override, `ESU6`, `NQU6`).

Suite **1012 tests green** (was 1004; +8: 5 `computeSessionRanges`, 3 hook-level seed/merge/retention,
plus module + page assertions replacing the deleted ones). `npx tsc -b` clean, `npm run build` →
`index-oyNzWo_C.js`.

---

## Phase E — Options page

### U10 · 0DTE Focus from the last session, and UOA truncation

**Operator item 9, disposition: "yes lets fix that, and i also like the placement and agree with the
truncation."**

- **0DTE.** `ZeroDteModule.tsx:48` shows `no 0DTE chain today` because the restored ladder is from
  Sunday 19 Jul 23:00, whose buckets start at `1dte`. Once U1 restores a Friday ladder the bucket
  exists; the module must additionally label what session it is showing, consistent with the rest of
  the app's last-connected views.
- **UOA truncation.** `UoaFeed.tsx:107-113` renders `filtered` unbounded (module body 15,110 chars of
  rows in the screenshot). Cap the rendered list (~25 rows) with scroll, and link through to the
  ranged `/options/uoa` view for the full set.

**verify:** closed board shows a populated 0DTE panel labelled with Friday's date; UOA module renders
a bounded list with a working link to the full view.

#### ✅ DONE — commit `00102ab`

**The 0DTE half of the premise was stale.** It reads "Once U1 restores a Friday ladder the bucket
exists" — but U1 was ruled not-a-defect, so nothing is coming to restore it. Measured at HEAD: GC's
replay ring still serves the **2026-07-19T23:00:37Z** ladder with buckets `['1dte','all','monthly',
'weekly']`, and ES/NQ hold no `OPTIONS_LADDER` at all. A populated 0DTE panel was therefore not
buildable, and would not have been *honest* if it were — a 0DTE expiry is a property of the session
that built it, so a restored ladder can never carry a meaningful one.

What ships instead is the half the item actually asked for and the half that was reachable: **say
which session you are looking at**, and stop making a false claim about why the bucket is missing.
The old copy — "the engine omitted the 0dte bucket this cycle" — blames a pipeline for a bucket that
simply expired a week ago, on a cycle that never ran.

**What was built**

| surface | change |
|---|---|
| `products/tradingDay.ts` | `tradeDateLabel(epochS)` + `isPastSession(epochS)` — U9's structure-local helper generalised and moved here, so Options labels a past session without importing from Structure. |
| `ZeroDteModule.tsx` | Header badge naming the ladder's trade date when `ladder.ts` predates the current trading day (same idiom as SessionRanges' fallback badge). Empty state split three ways: no ladder / past session / current cycle. |
| `UoaFeed.tsx` | Optional `limit` + `moreTo`. Cap applied **after** filtering. Footer states "showing N of M" and links to the full view. |
| `UoaFeedModule.tsx` | Passes `limit={25}` + the detail route. |
| `options.css` | `.uoa-rows-capped` (300px scroll block) + `.uoa-more` footer. |
| `detail/UoaDetail.tsx` | LIVE pane seeded with `useUoaSeed` — see D-U21. |

**Live verification, market shut, Sunday 2026-07-26** — all three products:

| | GC | ES | NQ |
|---|---|---|---|
| 0DTE badge | `2026-07-20` | — | — |
| 0DTE body | "no 0DTE chain in the 2026-07-20 session" | "no options ladder yet" | "no options ladder yet" |
| UOA rows rendered | 25 | 25 | 25 |
| UOA footer | showing 25 of **248** | 25 of **252** | 25 of **246** |
| footer href | `/gc/options/uoa` | `/es/options/uoa` | `/nq/options/uoa` |
| module height | 424px (scroll block 300 of 668) | same | same |

GC's badge reads `2026-07-20`, not `07-19`: the ladder is stamped 19 Jul **23:00Z**, which is above
the 21:00Z boundary, so it belongs to the session booked as Monday 20 Jul — the same house convention
U9's badge uses.

Suite **1019 tests green** (was 1012; +7: 4 ZeroDte session/empty-state arms, 4 UOA cap arms, less
the two superseded). `npx tsc -b` clean, `npm run build` → `index-DiArWw6a.js`.

### U11 · UOA bias split — new analytic

**Operator item 9c: "an analytic that shows the split between bearish/bullish and neutral for the
last 100 events can be useful somewhere on the page (not sure where — I will need your help with
this)." Placement approved: the UOA module header.**

A 3-segment horizontal bar over the **last 100 UOA events**, bullish / bearish / neutral, with
counts. No new plumbing needed — `row.bias` already carries `BULLISH` / `BEARISH` / `NEUTRAL`.

**verify:** segment widths and counts reconcile against a manual tally of the 100 most recent rows in
the feed's own data.

#### ✅ DONE — commit `bbc7c05`

`biasSplit(rows, 100)` (pure, in `optionsLogic`) + `UoaBiasSplit` in the ModuleCard `badge` slot, so
it sits on the header line beside the title. Bucketed through `dirVariant` — the *same* mapping the
row's own bias Badge uses, so a print can never be counted one way and coloured another.

**It reads the RAW feed, not the filtered one** (D-U23). The chips filter severity, dte and
moneyness — never bias — so a header analytic that followed them would silently answer a different
question on every click while still claiming to describe "the last 100 events". The label names its
own window instead (`LAST 100`, or the true count while the feed is shallower), which is also what
makes it safe to sit above a 25-row list: it is visibly measuring something the visible rows cannot
show. An empty feed renders nothing at all — 0/0/0 is not a reading of the market.

Verified live against the detail route's own uncapped rows, market shut:

| | header | tally of the feed's newest 100 | |
|---|---|---|---|
| GC | `LAST 100` · 29/57/14 | 29 / 57 / 14 | **match** |
| ES | `LAST 100` · 42/17/41 | 42 / 17 / 41 | **match** |
| NQ | `LAST 100` · 13/17/70 | 13 / 17 / 70 | **match** |

Segment pixel widths track the counts (GC 32.4 / 59.9 / 17.7 px of 110). These differ from the raw
`uoa_alerts` tally taken while scoping the item (GC 60/31/9) because the client feed is the live
stream merged with the 250-row seed and source-local deduped — the criterion was the feed's own
data, which is what a reader of that header is looking at.

---

## Phase F — Intel

### U12 · Specialists tab reloads on every click

**Operator item 10, disposition: "yes lets fix that."**

`useSpecialistCycles.ts` holds its result in a local `useState` and, on every mount, serially
re-fetches four history domains (`specialist_findings` 300, `fusion_panels` 50,
`staging_market_briefs` 50, `mech_directives` 50) after blanking the view
(`if (!soft) setResult({ cycles: [], status: 'loading', … })`). `IntelTabs.tsx` uses `<Link>`, so
switching tabs is a route change → unmount → full cold reload.

**Fix.** Hoist the result into a store keyed by `product + window`, stale-while-revalidate: render
the cached cycles immediately, refresh in the background, never blank on remount.

**verify:** click away from Specialists and back — content is visible on the first frame, no loading
state, and the network panel shows the refresh happening behind the already-rendered list.

#### ✅ DONE — commit `3c1d647`

`specialistCache` (zustand, keyed `{product}|{window}`) replaces the hook's local `useState`. The
hydrate still runs on every mount and every reconnect — nothing was made lazier — it just no longer
blanks the view while it is in flight. One condition carries the whole change: a hard run blanks
**only when the cache is cold**, and that same flag now also decides whether a failure may repaint
the error state, so a refresh that fails over warm cycles leaves them on screen instead of replacing
a working panel with "specialist query failed".

Keyed on the window as well as the product: cached LIVE cycles must never satisfy a RANGE mount, or
the picker would look ignored. Not persisted — a reload should go to the server rather than paint
yesterday's panels.

**Live, market shut, two round trips INTEL → SPECIALISTS:**

| | round 1 | round 2 |
|---|---|---|
| loading state seen | never | never |
| panels at the first frame after navigating | 192 | 192 |
| `specialist_findings` requests in the round | 1 | 1 |

The refresh is still there — one request per return — it is simply behind the content now.

⚠ Both test files needed `useSpecialistCache.getState().clear()` in `beforeEach`: cycles now outlive
an unmount, so a warm entry from the previous test suppressed the very loading/error states three
existing tests assert. That is the cache working, not a regression, but it is a trap for anyone
adding a test here later.

---

## Phase G — record

### U13 · Ruling: FADE → opposite-ONSET is the reversal signature

**Operator item 11 ("I wanted to check if you wired in the logic we surfaced on 8 July… regime flip
as an entry signal"), disposition: "yes I approve."**

Plan 2 **is** live and has been since the 2026-07-20 relaunch: the detector, the
`booksmart_data.regime_transitions` table and the `TRANSITION_ALIGN` term in the emission score.
Row counts at 2026-07-26 22:30Z: GCQ6 50, ESU6 150, NQU6 **117** (was 116 — NQ's newest row is
2026-07-26 22:18Z, so the detector is still writing).

What was *deliberately* not wired is drift **onset** as a standalone entry trigger — 63–83% of fresh
onsets revert to BALANCED within 3 minutes, ~10 false onsets/day at 5m. The operator has now approved
the council's recommended alternative: **FADE followed by an opposite-direction ONSET** as the
reversal signature. Record the ruling in `docs/work-inventory.md`'s decision log and open the build
item there — it belongs to the emission programme, not this UI sprint.

#### ✅ DONE — ruling recorded as **D74**, build item opened, no code (commit `46af53d`)

Both landed in `docs/work-inventory.md`: **D74** in the decision log, and a `not-started` item under
`### Signal quality & regime`. Nothing was built — this is the live emission path.

The ruling was measured before it was written, and the measurement changed what the build item says:

| question | measured (live table, 2026-07-26 22:30Z) |
|---|---|
| PRICE-axis transition kinds | ONSET 120 · FLAP_RESOLVE 106 · FADE 22 · ESCALATION 20 (VOL_SHIFT 49 is the VOL axis) |
| is it a two-row sequence? | **No — three.** All 22 FADEs leave `TRENDING_*`; all 120 ONSETs enter from `BALANCED`. On the 16 FADEs landing on `DRIFT_*` the hop to BALANCED is a separate `FLAP_RESOLVE` row |
| how often does the signature fire? | **1 / 6 / 9 / 10** hits at a ≤30 / 60 / 90 / 120-minute confirmation window |
| how many market events is that? | **Two.** 07-23 13:18–15:49 (down→up) and 07-24 15:30–16:13 (up→down) — each on 15m/30m/1h *and* on both index products |

The third row is the one that matters for the build: un-deduped across ladder rungs and across ES↔NQ,
a single turn emits up to six signals. Two episodes in six days is also not a sample, so the build
item says shadow-and-count, not enforce.

### U14 · New defects found while measuring — log to the bug register

| find | evidence | severity |
|---|---|---|
| **`mbp_snapshots` dead 18 days** | `max(ts) = 2026-07-08 13:07`; every other table current to 2026-07-24 21:00. Separate cause from S43. | HIGH — order-book persistence |
| **ES options ladder is false-healthy** | ES strip reports `NET GEX −618,331,608.5k`; GC `−583,039.2k`, NQ `+1,009,761.2k`. Three orders of magnitude out. | HIGH — this is the parked "ES/NQ ladder false-healthy" risk, now visible |
| **S43 undercounted** | Register says 3 dead types; measured 7 on GC. ~~and ES/NQ have never published `KILLZONE_UPDATE` or `PRICE_TICK`~~ — **corrected 2026-07-26 (U8)**: what was measured is that ES/NQ's *persisted replay rings* hold neither (their `latest_events` carry only `DELTA` and `SVI`, 2–3 KB files against GC's 272 KB). That is a fact about the on-disk file, not about the publishers, and D-U5 already withdrew the "never published" premise. | amend S43 in place |
| **GC's product tile priced gold off the same 07-19 fossil** | Found while fixing U8. The switcher tile showed `3998.25 −1.40%` — the restored `PRICE_TICK` from 2026-07-19T23:05Z against Friday's real close of `4055.2`. A third surface of the frozen ring, and the only one that rendered an invented *number* rather than stale rows. The UI now drops a restored tick older than the current trading day (D-U14) — again a guard, not the repair. | HIGH — a fabricated daily return on the always-visible chrome |
| **GC's replay ring serves a week-old fossil as live data** | Found while fixing U7. GC's WS ring still delivers the 2026-07-19 state file: 40 `liquidity_dynamics` markers stamped 23:05Z on **07-19** arrived on the live channel and the tape rendered them as now (first row `01:05:18` local). Same root as the COB fossil book below — one frozen file, several surfaces. The frontend now refuses a live tape older than the current trading day, but that is a **guard, not a fix**: the ring itself is still wrong. | HIGH — anything reading the live channel on GC gets 07-19 data with no marker |
| **GC's COB module renders a 07-19 fossil book with no in-module staleness mark** | Found while measuring U6. ES/NQ honestly say "no book data · market closed"; GC shows a full book from the same frozen state file. | HIGH — a stale book reads as a live one |
| **`useOrderflowHistory` was the only ungated history hydrate in the app** | Fixed in U7 (`onEachConnect`, D-H1). Worth a register line because the class of bug is invisible: a cold-load race that silently empties a page with no error surface. Nothing else is currently missing the gate — the other twelve were checked. | resolved — record the pattern |

Also note for context, not as a defect: SNAP AGE reads GC 9794m (6.8d) vs ES 2720m / NQ 2956m
(~Friday) — GC's ladder is the *stalest*, not the freshest, which is the opposite of the assumption
that GC leads.

#### ✅ DONE — written into `docs/bug-register-2026-07-24.md` (commit `0a27146`)

Everything above was **re-measured against the running stack before it was written down**, and that
changed the filing: three of the eight finds are existing entries, not new defects, and were folded
into their owners rather than double-counted.

| find as carried in | disposition |
|---|---|
| GC fossil ring — COB book, liquidity tape, product tile, SNAP AGE | **new → S46** (HIGH). One entry, four surfaces |
| signal pins hidden while INVALIDATED | **new → S47** — ✅ ruled *dimmed* + shipped 07-27 (`a8b52f0`, D75) |
| `useOrderflowHistory` ungated hydrate | **new → S50**, filed already-resolved, for the pattern |
| `mbp_snapshots` dead 18 days | **folded into S34** — same 2,045 rows, same 46-minute window on 07-08, re-confirmed unchanged |
| ES `NET GEX` three orders out | **folded into B16** — measured at source, it *is* the missing index→futures conversion |
| S43 undercounted / ES-NQ premise | **already amended in place** — S43 carries the 7-type count and the 2026-07-26 withdrawal |

**Two finds nobody was looking for**, surfaced by the re-measurement rather than by the sprint:

- **S48 (HIGH)** — the options snapshot queue is overflowing on **all three** products and the
  magnitudes differ by three orders of magnitude: `dropped=` **GC 10 · NQ 8,000 · ES 13,000** in one
  6-hour window **on a closed market**, ES still climbing ~1,000 per 2 minutes. Evict-oldest, so it is
  load-shedding by design — but a global FIFO, so a thinly-updated strike can starve. Not diagnosed;
  the GC↔ES spread is the lead. The Part 2b sweep could not have caught it: it ran cold-start → +20 min,
  and the counter logs at 1/10/100 then every 1,000.
- **S49 (MED)** — NQ's options snapshots land **only** inside a ~13:30–20:30 UTC band, every day,
  while ES on the same CBOE provider covers 00:03–23:43. Friday: ES 42 rows `00:03→20:56`, GC 32 rows
  `00:00→20:55`, **NQ 11 rows `13:31→17:02`**. Flagged with the check that would settle it (NDX may
  simply not quote on the global session), not called a defect.

Two register entries also got their open questions **closed by measurement**: **S21** asked whether the
LLM fallbacks were carrying the load past DeepSeek's 402 — they are (43 × 402 in 6 h on NQ, every chain
recovered via `alibaba/qwen3.7-plus` or OpenRouter free); and **S45** was still flagged *"not deployed"*
— it is live, every container line now carries `level`/`logger`/`timestamp`, **including APScheduler's**,
which is the only reason S49 could be dated at all.

---

## Phase H — second batch, from the 2026-07-27 deployment

Six observations from the operator after the U1–U14 deploy went live. **Two were questions and are
answered here rather than built; four are work.** They are appended to this sprint rather than filed
as a new one because they are the same surface and the same contract.

| # | item | status |
|---|---|---|
| **U15** | Follow-through prints: achromatic star + drawn above the pins | ✅ **DONE** — `f86bdbb`, **D77** |
| **U16** | Session shading labels overlap — shorten `SYDNEY` to `SYD` | ✅ **DONE** — `54669c8`, `sessionBandLabel()` |
| **U17** | EVENTS and STRUCT refetch on every click | ✅ **DONE** — `17412e3`, **D78**, `lib/viewCache.ts` |
| **U18** | Session Ranges shows nothing for CLOSED sessions | ✅ **DONE** — `5535d9f`, **D79**; the guard could never pass for SYDNEY |
| **Q1** | "did the drawing tools work land properly?" | **answered — never built** |
| **Q2** | "did the svi work land properly? it still looks stale" | **answered — not stale; the leg is not voting** |

### U15 · Follow-through prints — achromatic, and above the pins ✅ DONE

**Operator: "since large trade with follow through will always be in a bubble we can make them all
white… white for dark theme and black for [light], in addition I want it to layer on top of other
markers (if possible) currently it sometimes overlapped by the events markers."**

Read as white-on-dark / black-on-light — the message says "black for dark", but "white for dark
theme" in the same clause already covers dark, and a literal reading makes the star invisible on one
theme. Shipped `f86bdbb`; reasoning in **D77** (`docs/work-inventory.md`). Two parts: the star drops
the side hue for one tone per theme, and the overlay now registers **twice** — `base` under the pins,
`ft` over them — because registration order is z-order (`ChartEngine.ts:921`) and large trades were
registered first, so an absorption square on the same price drew over the print it annotated.

### U16 · Session shading labels overlap ✅ DONE

**Operator: "Sydney and Asia labelling for session shading overlaps, shorten Sydney to SYD."**

Distinct surface from **U4**, which put the short form in the *clock*: this is the band label the
engine draws in its pre-price pass (`ChartEngine.ts:772`, `fillText(band.name, ax + 6, 12)` — the raw
wire name, no map). Shipped `sessionBandLabel()` in `engine/axes.ts`, which owns the session model
including the SYDNEY midnight wrap.

**Only SYDNEY is abbreviated, and that is the fix rather than a shortfall.** The four bands are
SYDNEY 3 h, ASIA 7 h, LONDON 6 h, NEW_YORK 8 h — SYDNEY is the one band routinely narrower than its
own 6-character label, which is why it was the one running into its neighbour. Shortening `LONDON` →
`LDN` as well would change a label that was not reported and that has room. **Deliberately not
reusing U4's `KZ_SHORT`** (`shell/Clocks.tsx`): the clock shortens all four because it has one small
fixed slot, and importing a shell constant into the chart engine inverts the dependency.

**verify:** ✅ 5/5 `axes.test.ts` (incl. an unknown-name passthrough — the gear gate keys on the wire
name, so the map must never invent one), 43/43 engine tests, `fillText(G(…))` confirmed in the
shipped bundle `index-D4SpYPKg.js`, served by caddy. Visual confirmation is the operator's, at the
zoom where the two bands are adjacent.

### U17 · EVENTS and STRUCT reload on every click ✅ DONE

**Operator: "events and struct load afresh every time they are clicked on."**

Same class as **U12** (specialists tab), and U12's fix is the reference implementation — hoist the
result out of the component so a remount is stale-while-revalidate. It was hand-rolled there; with a
third and fourth page showing the same defect it is now `lib/viewCache.ts` (`createViewCache<T>()`).

**The reads were never the problem and were not touched.** Every hydrate still fires on mount and on
every reconnect (D-H1); the 5-min refreshes still run. What changed is that the rail's `<Link>`
unmount no longer *throws the answer away*, so the return frame renders the last good rows instead of
an empty table with a spinner. Four hooks:

| hook | page | cache key |
|---|---|---|
| `useOrderflowHistory` | EVENTS | `{product}\|{since}-{before}` |
| `useKeyLevelHistory` | STRUCT | `{product}` |
| `useVolumeProfileSnapshot` | STRUCT | `{product}` |
| `useStructureLive` | STRUCT | `{product}` |

**The window is in the EVENTS key on purpose.** Cached LIVE rows must never satisfy a RANGE mount, or
the picker would look as though it had been ignored — pinned by a test.

**`useStructureLive` had to move its two accumulating buffers as well, not just its rendered
snapshot.** The reaction map and the 1-min session buffer were `useRef`s. Caching only the snapshot
would have shown the session ranges for exactly one frame and then let the 1s clock recompute them
from an empty buffer — a blank that arrives a second late is worse than the one it replaced. Both now
live in a module-level `Map<ProductId, Buffers>`. Falsified rather than assumed: re-clearing the
buffers on mount fails the remount test (`expected null to be 110`) and nothing else.

**A failed refresh over warm data must not repaint the error state**, and `isCold()` is read fresh via
`getState()` on every call — never off a closure, because the effect outlives many cache writes.

⚠ **U12's trap, fixed at the root this time.** A cached entry outlives an unmount, so a warm entry
from the previous test suppresses the loading/error state the next one asserts — three suites failed
the moment the hoist landed. U12 answered that with a per-file `beforeEach` clear, which is a trap for
whoever adds the next cache. Instead `createViewCache` registers its own reset and `src/test/setup.ts`
calls `resetAllViewCaches()` in the global `afterEach`, next to `cleanup()`. `registerViewCacheReset()`
is exported for state that is cached per app session but is not itself a cache — the structure
buffers use it. **`specialistCache` (U12) is deliberately left alone**: it works, and its key shape is
its own.

**verify:** ✅ 112/112 orderflow + structure (8 new: first-frame-not-loading on remount, refresh runs
behind the content, a different product/window does NOT read the cache, a failed refresh keeps the
rows, and the buffer-survives-the-tick case above), 1040/1040 full suite green before the new tests,
`tsc -b` clean, bundle `index-DC_xt93-.js` built and confirmed served by caddy. Lint **17 → 16**: the
EVENTS hydrate's synchronous `setResult(loading)` was a real `react-hooks/set-state-in-effect` error
and is now a store write, so the hoist retired it. Verified by linting the pre-change file out of
`git show HEAD:` — not inferred from the total. The remaining 16 are pre-existing and in untouched
files (`optionsHistory.test.tsx`, `TapePage.tsx`, `lastSession.test.ts`).

### U18 · Session Ranges is blank for closed sessions ✅ DONE

**Operator: "session ranges is not showing information for closed sessions, but the live session
info is now working as expected so that fix landed well."**

Confirms **U9** landed. This one was **measured before it was built**, and the measurement moved the
answer: it is a frontend defect, but not the one the phrasing suggests, and the rows were there all
along.

**The blank session is SYDNEY, and it is blank because SYDNEY opens into the CME daily maintenance
halt.** `computeSessionRanges` carried a coverage guard — a CLOSED session showed its extremes only
if the buffer's *earliest* bar was at or before the session start, otherwise `—`. SYDNEY starts
21:00 UTC, which is the first minute of the CME/COMEX break (17:00–18:00 ET); the repo's own
`killzones/scheduler.py:138` says the break "falls inside the NY→SYDNEY handoff". So SYDNEY's own
tape can never contain a 21:00 bar, and the guard could only ever be satisfied by the *previous*
day's tail still sitting in the buffer.

Measured on the live DB, 8 days of `public.minute_bars`, GCQ6:

| trading day | SYDNEY | ASIA | LONDON | NEW_YORK |
|---|---|---|---|---|
| 07-26 | **65.6 %** (first bar 22:01) | 97.9 % | — | — |
| 07-23 | **61.7 %** (22:01) | 99.3 % | 99.7 % | 99.8 % |
| 07-22 | **66.7 %** (21:00) | 99.8 % | 99.4 % | 99.6 % |
| 07-21 | **62.2 %** (21:00) | 100 % | 99.7 % | 100 % |
| 07-20 | **65.6 %** (21:00) | 99.5 % | 99.7 % | 99.8 % |
| 07-19 | **65.6 %** (22:01) | 99.5 % | 99.7 % | 99.4 % |

SYDNEY is 62–67 % covered **every single day** and the missing ~60 minutes are always its first hour;
the other three sit at 99–100 %. 180 − 60 = 120 minutes, and GC records 111–120 bars. **The hour is
not missing data — it is the halt.**

**Why it looked intermittent.** The guard passes when the previous day's NEW_YORK tail (…20:59) is
still in the 1-min buffer, which is the normal Tue–Fri case. The buffer's retention is 48 h from the
newest bar, so after a weekend or a holiday that tail is gone and the earliest surviving bar is the
new day's first, at 22:01. **The module therefore went blank every Monday**, on the one session whose
absent hour was never traded. Whether a 21:00 boundary-minute bar happens to exist (it did on 07-20 /
07-21 / 07-22, not on 07-19 / 07-23 / 07-26) made the guard a coin flip on top of that.

**Fix: the guard is removed, not re-tuned.** A row reports the extremes of whatever tape falls in its
window and asks for nothing more; a window with no bars at all still renders `—` (unchanged — that
path is the `hi === -Infinity` branch, not the guard). Re-tuning was considered and rejected: any
predicate anchored on "a bar at or before the session start" fails for SYDNEY by construction, and a
coverage-ratio threshold would have to be either ~90 % (SYDNEY always partial) or ~60 % (a genuinely
half-dark session slips through) — an invented number either way. **What the guard protected against
survives in practice**: the buffer's left edge sits ~48 h back while the rendered day starts at most
24 h back, so the left edge can only land inside a rendered session after a ≥1-day closure — exactly
the case where the head of the day is untraded anyway.

**verify:** ✅ reproduction written first from the measured shape (first bar +61 min) and confirmed
failing — `expected null to be 110` — before the guard came out; 51/51 structure, 1049/1049 full
suite, `tsc -b` clean (the guard's `earliestBar` was left orphaned and removed with it), lint 16
unchanged, bundle `index-DILuk1yB.js` confirmed served by caddy. Visual confirmation is the
operator's: SYDNEY should now carry a high/low/range on a Monday.

### Q1 · Drawing tools — never built

Not a regression: no drawing-tool code has ever existed. `ChartToolbar.tsx` carries bar-period,
chart-type, cursor, zoom ± and OVERLAYS, and nothing else. Correctly queued as `not-started` in
`docs/work-inventory.md:1034`, waiting on its own frontend sprint.

### Q2 · SVI is not stale — the leg is refusing to vote

The operator's read ("the one in flow looks like it works fine") is right, and so is the suspicion,
but the mechanism is not staleness. Specialist cycles run **hourly with no gaps** through 05:00Z, so
a 49-minute-old reading on the Specialists panel is the *correct* age for an hourly snapshot — Flow
looks live because it is a WS stream, not because SVI is broken.

What is actually wrong is that the SVI leg declines to produce a call. Over four days
`runtime.py:571-585` gated it as **`warmup`** on **ESU6 97.8 %** of cycles, NQU6 75.0 %, GCQ6 58.1 %.
A leg that never votes renders a never-changing NEUTRAL, which is indistinguishable from a frozen
one. That is **M1 / task #68** (specialist starvation), already open — not a new defect. Two adjacent
finds from the same query, worth their own look: `buysell_program` has produced nothing for **13
days** and `flow_analyst` for **25**.

---

## 📋 DECISION LOG — 2026-07-26 UI sprint

| # | Decision | Reasoning | Reversible? |
|---|---|---|---|
| **D-U1** | **The stale pill keeps OLDEST-feed semantics** after the count is removed, rather than switching to newest. | The operator's objection ("as of Monday 20 Jul isn't accurate, we got data long after that") is correct on the facts — `DELTA`/`SVI` ran to Fri 24 Jul 20:59 while the pill dates to `PRICE_TICK`'s 19 Jul 23:05Z (= Mon 20 Jul 01:05 SAST). But the pill's job is to state the **worst** thing on the board, and switching to newest would make a board with 7 dead feeds read as fresh — the exact direction D38 established a staleness badge must never err. The honest fix is U1, after which oldest ≈ newest and the complaint dissolves without changing the semantics. Per-feed detail stays in the tooltip. | Yes — one comparator. |
| **D-U2** | ~~**U1 sequenced before every UI item**~~ — **SUPERSEDED by D-U5.** | Six of eleven items were believed to be symptoms of the frozen publishers. That premise was withdrawn; the sequencing rationale went with it. Phase B had already started in parallel, so nothing was built against the bad premise. | — |
| **D-U5** | **U1 is ruled NOT A DEFECT and closed with zero code changes**, rather than kept open "to be safe" pending the next open. | The premise was measured off `ws_replay_state.json`; the code that writes that file was not in the deployed image until 1h39m after the week's last session closed, so the file could not have recorded live frames and its contents carry no information about publisher health. The publish path is affirmatively healthy on the surface that *was* live: ES served 517–554-frame replay rings to clients across Friday against a 500-frame `TRADE` maxlen, on the product the withdrawn claim said had never published. Holding a P0 open against disproven evidence would keep mis-sequencing the sprint. The one open item is a re-measure, not a fix. | Yes — the re-measure reopens it if the ring is genuinely empty after the next open. |
| **D-U6** | **Neither a restore TTL nor per-type buffer counters** are added, though the trace surfaced both as candidates. | Both solve conditions that no longer exist. The 19-Jul tape GC replays is an artifact of the file being frozen, and the file is no longer frozen — future restores can only be "since the last close", which is what the weekend surface is *for*; a TTL would blank it. And `ws_replay_state.json` already **is** the per-type census the counters would duplicate; it just was not being written when I looked. Adding either would be building for a past that cannot recur. | Yes. |
| **D-U8** | **The Regime Monitor gets an honest empty state, NOT a history hydrate**, even though the operator's phase-C principle is "fall back to the last session". | There is no last session to fall back to. The ladder is LIVE-only by §4.9, and the only stored source (`regime_transitions`) covers 3 of the 9 rungs — 15m/30m/1h, PRICE and VOL only. Filling three rungs from transition rows and leaving six as `·` would put *inferred* state next to *published* state with nothing on screen distinguishing them, on a module whose entire job is to state the current regime. A partial ladder that cannot be told apart from a real one is worse than an honest blank, and it would also overturn a locked spec decision to get there. | Yes — a hydrate can be added later if the ladder is ever persisted in full. |
| **D-U9** | **The empty state infers its cause from the FRAME, not from `useMarketState`.** | Mirrors `CobModule` on the same page, so the two read consistently, and avoids a second market-state dependency inside a module. It is also sound rather than merely convenient: the "market closed" wording is reachable **only** when no frame has ever arrived, which during live trading resolves as soon as the first one lands. A frame that classifies nothing says "warming up" and makes no claim about the market at all. | Yes. |
| **D-U7** | **The false measurement is corrected in `StaleBadge.tsx`'s docstring, not just in the doc.** | It shipped in `0ad9f6d` before the trace finished, and a source comment asserting "ES/NQ have never published any of them at all" is exactly the kind of confident-and-wrong artifact the next reader would trust over a doc they may never open. The badge's *behaviour* was correct and is unchanged — only the claim about why it stands. | Yes. |
| **D-U10** | **U7's closed-market fallback ships anyway, even though the connection gate alone would have made the page work during live trading.** | The gate is the primary defect and would have been enough to close "the page is broken". It would NOT have closed the operator's actual item: with the gate fixed and the market shut, the LIVE window is still the *current* trading day, which on a Sunday is Saturday 21:00Z→now — and I measured zero rows there on every product and every domain. Shipping only the gate would have looked like a fix on Monday and reverted to an empty page every weekend, which is precisely when the operator looks at it. | Yes — the fallback is one state variable and one derived window. |
| **D-U11** | **The widened window is frozen at the moment the fallback engages, and pinned to ONE trading day**, rather than tracking `now` or showing everything the 7-day sweep returns. | Two separate reasons. Frozen: the LIVE window's `beforeS` advances every 30s, and re-paging six domains over a week on every tick would be real load for data that cannot change while the market is shut. Pinned: `countSessionsInRange` denominates `EVENTS / SESSION` over the query window, so an unpinned week would divide by ~28 sessions instead of ~4 and quietly understate the tile by 7×. Verified after pinning: 283.3 / 25.8 / 149.8 × 4 reconcile exactly to the 1133 / 103 / 599 rows in the database. | Yes. |
| **D-U12** | **A live tape whose newest event predates the current trading day is treated as NOT live — but only while the market is shut.** | GC's ring is serving the 2026-07-19 state file, so 40 week-old markers came in on the live channel, suppressed the fallback, and rendered as now. Judging freshness off `live[0].ts` is the direct measure of exactly that. Restricting it to the closed market is what keeps it safe: while trading, live always wins, so a quiet session straddling the 21:00 roll is never discarded on a technicality. The alternative — special-casing GC, or waiting for the ring fix — leaves the operator looking at a fossil in the meantime. The ring itself is logged in U14; this is a guard, not the repair. | Yes — one comparator. |
| **D-U13** | **`fmtClockUtc` is lifted out of `FlowPage` into `lib/clock.ts` rather than copied.** | Second consumer, identical idiom, and the two strips sit one rail-click apart — a divergent "AS OF" stamp between them would be a real reading error, not a cosmetic one. This is the only edit to a file U7 did not otherwise need to touch. | Yes. |
| **D-U14** | **GC's fossil tick is dropped in the same change, not left for the ring fix**, even though the operator's item was only about ES/NQ. | The item was "ES/NQ show `—`". Fixing only that would have left the three tiles side by side with GC pricing gold at a week-old `3998.25` and a −1.40% move, next to two products showing Friday's real close — and it would have read as *the new fallback* being broken. The discriminator is already on the wire and already stored: the server stamps `restored_from`, `store/staleness` keeps the per-type data epoch, so the guard is a lookup, not a heuristic. Same rule as D-U12, stronger evidence. | Yes — one condition in `tileQuote`. |
| **D-U15** | **The MARKET CLOSED cap is cut to 40s for every product, rather than chasing GC's 5s or duplicating the backend's market-hours calendar in the client.** | The 5s-vs-120s asymmetry is **not** a publisher difference — the killzone loop is shared `main.py` code gated on `market_data_allowed()`, so while shut NO product publishes. GC answered in 5s only because its ring restores a 2026-07-19 `KILLZONE_UPDATE` that is already past `STALE_AFTER_S`; ES/NQ hold no killzone frame at all and had to wait out the cap. **GC's 5s is the accident** — once that fossil is cleared GC takes the same path, so "make ES/NQ match GC" was aiming at the wrong number, and the ≤10s target came from it. The only way to hit ≤10s honestly is a client-side session calendar, and `SessionSpec` is a killzone table with no weekday or holiday awareness — it would mean re-implementing `_market_data_broadcasts_allowed` in the frontend as a second source of truth that drifts every holiday. 40s is derived instead: the server replays its latest-only killzone within milliseconds of `subscribe`, so an empty cache already *is* the answer, and one broadcast cadence plus margin is all the evidence that can ever arrive. Known cost: with the socket down, MARKET CLOSED now appears at ~41s instead of ~91s — an existing wrongness made sooner, not a new one. | Yes — one constant. |
| **D-U16** | **When the current trading day holds no bars at all, Session Ranges describes the newest day that DID trade and names its trade date in the header** — rather than rendering four honest dashes. | Sourcing hi/lo from `minute_bars` (the item's own prescription) fixes nothing by itself on the day the operator actually looks: on a Sunday the current trading day is Saturday 21:00Z→Sunday 21:00Z, which contains zero bars on every product, so the page would still show exactly the four dashes that prompted the item. The fallback is the same principle phase C already locked for the product tiles — over a weekend `prior` collapses and `last`/`prev` is "the session that actually happened" — applied to the same question one page over. The risk it creates is misreading Friday's ranges as today's, so the day is **named**, not implied: a muted `2026-07-24` badge in the module header, present only while the fallback is engaged. A fallback day is additionally forced to CLOSED on every row, because a finished day has no live session however Sunday's clock lines up with its hours. | Yes — one branch in `computeSessionRanges` plus a header badge. |
| **D-U17** | **`/{product}/structure/reactions` is left registered, tested and reachable by URL, even though deleting the module leaves nothing linking to it.** | The operator asked for the live reaction *list* to go — the surface they called useless. The detail route is a different artifact: an aggregate S1–S6 × tier outcome matrix over persisted rows, which is analysis rather than a live feed, and nothing in the item speaks to it. Deleting it would be scope the request does not imply, on the same reasoning as D-U3 for the writer. Flagged rather than silently kept: it is now an orphan route, and if the operator wants it gone that is one more deletion, not a rework. | Yes. |
| **D-U18** | **The strip's RANGE chip falls back to the newest CLOSED session when no session is LIVE.** | Repairing my own change, not scope. The chip read `sessions.find(status === 'LIVE')`, so the moment Bug A's fix made "no session is LIVE while the market is shut" true, the chip would have rendered `—` permanently through every weekend — sitting directly above a table full of ranges, which reads as a broken chip rather than a closed market. Verified live: GC `38.3` / ES `65.00` / NQ `418.25`, each the NEW_YORK range. | Yes. |
| **D-U19** | **U10's 0DTE half ships as a session LABEL plus honest empty-state copy, not as a populated panel.** | The item's premise ("once U1 restores a Friday ladder the bucket exists") died with U1's ruling — nothing is going to restore it, and I measured what is actually there: GC's ring serves a 2026-07-19T23:00Z ladder whose buckets are `1dte/all/monthly/weekly`, and ES/NQ hold no ladder at all. Building toward a populated panel would have meant waiting on a fix that is not coming. The deeper point is that it could never be right anyway: a 0DTE expiry is a property of the session that built the ladder, so a restored snapshot cannot carry a meaningful one however it is plumbed. What was wrong and fixable was the *claim* — "the engine omitted the 0dte bucket this cycle" blames a pipeline for an expiry that lapsed a week ago on a cycle that never ran. | Yes — one badge, one three-arm copy function. |
| **D-U20** | **The UOA cap is applied AFTER filtering, and the dropped count is always stated.** | Capping first would silently change what the filter chips can reach: with 25 of 250 rows kept, clicking `CRITICAL` would search only the newest 25 and render "no prints" for a severity the feed demonstrably holds. Filtering first costs nothing (the filter already runs over every row) and keeps the chips meaning what they say. The stated count is the other half — a bounded list with no footer is indistinguishable from a feed that only has 25 rows, which is the same silent-truncation failure the module already had, just inverted. 25 is chosen against the seed: `useUoaSeed` hydrates 250, and the DB holds ES 5,596 / NQ 1,822 / GC 1,761 alerts, so "all of them" was never a coherent module-level target. | Yes. |
| **D-U21** | **`/{product}/options/uoa`'s LIVE pane is seeded in the same commit, though the item never mentions the detail route.** | Repairing my own change, on the D-U18 principle. The footer I added up-sells that route as "the full feed" — and I probed it: it rendered "no UOA prints yet". Its LIVE pane was a pure WS subscription with no hydrate, the exact defect B15b fixed on the dashboard module and never applied here, so with the market shut the page the operator is now being *sent to* was empty over a database holding thousands of rows. Adding a link to a broken page is worse than not linking. The fix is the same hook the dashboard already uses, gated on LIVE mode so RANGE does not fire a redundant hydrate, and left uncapped — reading them all is the reason to be on that page. | Yes — one hook call and a merge. |
| **D-U22** | **The follow-through star becomes PROPORTIONAL to its bubble at 0.7×, rather than the flat 8px the operator first asked for.** | Operator-approved 2026-07-26 after I put the tradeoff up. The original ask was parity with the static event pins (`STATIC_PX = 8`), but bubbles run `22·√(v/vmax)` clamped to [6, 22], so a flat 8 either overflows the smallest bubbles or gets clamped back — losing the "same size on every bubble" property U5 locked. 0.7 is derived, not taste: `0.7 × 6 = 4.2` is **exactly** today's star, so nothing regresses; it is the largest ratio that still leaves a gap inside the bubble's 2px stroke at the minimum radius; and it clears the requested 8px for every print at ≥27% of the in-view max, topping out at 15.4. This reverses U5's "static by design — sizing it would make it a second magnitude channel" note, correctly: a star sized by *the bubble* is redundant with the bubble, not a competing channel. The clamp is deleted — a ratio below 1 cannot exceed the bubble by construction. Known cost: in static size mode every bubble is `staticPx` (default 8) so the star is a uniform 5.6, short of 8; relative is the default mode and the operator accepted it. | Yes — one constant, one line, one inverted test. |
| **D-U23** | **The UOA bias split measures the RAW feed, not the filtered rows**, and names its own window in the label. | Placement is the module header, which sits outside `UoaFeed` and so cannot see the chip state anyway — but the reason to keep it that way is stronger than the plumbing. The chips filter severity, dte and moneyness and *never* bias, so a bar that followed them would answer a different question on every click while still reading as “the last 100 events”. Naming the window (`LAST 100`, or the true count on a shallower feed) removes the only real objection to a header analytic sitting over a 25-row list: a reader can see at a glance that it is not describing the rows beneath it. Rejected alternative: compute over `filtered`, which is defensible (“of the last 100 CRITICAL prints, 70% bearish”) but makes a header number that silently changes meaning. | Yes — one component, one pure function. |
| **D-U3** | **Level Reactions removed from the UI only**; the table and its writer are untouched. | The operator asked for the card to go, not for the data to stop. Removing the writer would be scope the request does not imply, and `level_reactions` is cheap to keep. | Yes. |
| **D-U4** | **Killzone short form is blank, not `—`, when the market is closed.** | The operator scoped it "this will apply when the market is open". A dash reads as "unknown session"; blank reads as "no session", which is the truth at 03:00 on a Sunday. | Yes. |

---

## Traps — read before touching anything here

- **`docker-compose.yml` must never be committed.** It carries the temporary
  `RITHMIC_CONTRACT_OVERRIDE: "GCQ6:COMEX"` on the GC service. Deploy uses `-Force` and tags
  `:sha-dirty`. Path-scoped `git add` only, verified with `git diff --cached --name-only`.
- **Never `git stash`** — the tree is shared with a second live session.
- **`docs/frontend-v2-sprint-state.md`** belongs to the other session. Do not stage it.
- **Playwright probes:** browsers at `D:/pw-browsers` (`PLAYWRIGHT_BROWSERS_PATH`), playwright
  resolved via `createRequire` off `frontend/package.json`, `https://localhost` with
  `ignoreHTTPSErrors`, login via `input.login-input` / `button.login-submit`. **Never pipe a
  backgrounded node run through `tail`** — output buffers until EOF and the task file stays empty.
- **Query `information_schema` before writing any DB check.** Timestamp columns are not uniform:
  `trade_date` (daily_bars), `timestamp` (minute_bars, absorption, sweeps, hedging, svi, delta),
  `ts` (large_trade_alerts, mbp_snapshots, options_trades, trades), `created_at`
  (volume_profile_snapshots), `triggered_at`/`created_at` (large_trade_followthroughs). Schemas split
  across `public.*` and `booksmart_data.*`.
- **`.env.prod` / `.env.staging`:** never Read, Edit, Write, copy or `cat`. Names only, via a
  redacting `grep`. Applies to subagents.
