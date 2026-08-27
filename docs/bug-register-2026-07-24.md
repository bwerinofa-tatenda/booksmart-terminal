# BookSmart Terminal — Bug Register (opened 2026-07-24)

> ## ▶ FIX ORDER LIVES ELSEWHERE — 2026-07-25
>
> This register is the **catalogue** of defects, not the work queue. The sequencing for these items —
> interleaved with the planned work — is the **▶ EXECUTION ORDER** section at the top of
> **`docs/work-inventory.md`**. It covers both documents in 9 phases. Do not build a separate order here;
> two orderings would diverge exactly the way the two work-inventory documents did before consolidation.
>
> Fast index of where this register's items land (**updated 2026-07-26** — struck items are done):
> ~~**Phase 0** S28, S23~~ · ~~**Phase 2** B05/B19/S01 verification, **S31**, B02/S03 (B15 closed: UI half
> `3a40eda`, Telegram half WONTFIX)~~ — **RUN 2026-07-27, all five items closed (D94/D95/D96): B05/B19/S01
> verified · S31 works as designed (table empty BY DESIGN, aggregated from minutes) · `error_message`
> settles that **veto was not the culprit** (DeepSeek 402) · B15 already closed · **B02 REFUTED** and
> **S03 re-rooted**. Spawned **#111** (ES/NQ 4.4 h outage) and **#112** (break-banner UX ruling).** · ~~**Phase 3** B22~~ (ruled 2026-07-26, D53: not a fusion defect — folded into M1; ratification pending) · **Phase 4** ~~S22, S24, S27~~, **S05 Phase 2**,
> S25, S17 · **Phase 6** S12 NOT NULL follow-up · **Phase 7** B13, B09, B10/B11 · **Phase 8** S34 ·
> **not scheduled** S33, S37.
>
> ⚠ **Also open and NOT in the phase map** — added after it was drawn: ~~**S43** fixes 2+3 (task #75)~~ — **RULED not a defect 2026-07-26, fixes 2+3 CANCELLED** (the premise was measured off a state file that was not being written; see the S43 closing note),
> ~~**S10** (↓LOW, task #79)~~ — **read-side dedup SHIPPED 2026-07-28 (`7c28b28`, D127)**; the write-side double-write is still unisolated (see the S10 entry),
> and ~~the **S42 band ruling** (task #81)~~ — ruled + measured 2026-07-26 (floor 2.0→2.5 over 248 signals; see the S42 entry).

> ## ⚠ BRANCH + REPO CHANGE — 2026-07-25 (read before acting on anything below)
>
> **`main` is now the authoritative branch.** `symbol-agnostic` (tip `7f3fb00`) was merged into `main`
> as **`075b626`** and pushed; `main` already carried the frontend v2 sprint, so it now holds both
> lines. C: is checked out on `main` and the full stack was rebuilt and redeployed from it.
> **Branch new work from `main`; `symbol-agnostic` is retired.** The backend session was working on
> `symbol-agnostic` and **must be told before it branches or merges again**.
>
> **The `D:\booksmart-terminal-frontend` worktree has been DELETED.** Anything below that references a
> separate D: frontend checkout is stale — including the raw sweep artefacts noted as living in
> `D:/bs-sweep-out/` (a different, still-present directory) and the several findings whose evidence was
> "D:'s copy differs from C:'s". `D:/booksmart-data` (pgdata) is a *separate* directory, untouched.
>
> **Already closed by this change:** **S01** and **S18** (below), and the root cause of **B05** and
> **B19** — `main` had the WS history domains `regime_transitions` / `signal_attempts` /
> `mech_directives` that `symbol-agnostic` lacked entirely, so the deployed backend was rejecting
> domains the frontend requested. All three are now verified PRESENT in the running container, though
> the B05/B19 cards have **not** been re-checked in a browser.
>
> **Deploy-path correction:** caddy is **not** in the base `docker-compose.yml` — it lives in the
> overlay `deploy/docker-compose.caddy.yml`, and `CADDY_DOMAIN` is **not** in `.env.prod`. The working
> command is
> `CADDY_DOMAIN=localhost docker compose --env-file .env.prod -f docker-compose.yml -f deploy/docker-compose.caddy.yml -p booksmart up -d --build`.
> The bare form omits caddy entirely.

**Part 1** = operator's manual-test observations (2026-07-23 → 2026-07-24), each validated.
**Part 2** = automated full-surface sweep run 2026-07-24 ~20:20–20:40 UTC — new defects the manual
pass did not catch (`S##`).
**Part 3** = answers to the operator's direct questions.

**How the sweep was run.** Platform rebuilt from scratch from `C:\...\booksmart-terminal` (all 7
backend services + caddy), then a headless Chromium (Playwright 1.61.1) logged into the live app at
`https://localhost` and walked all **18 product×section routes**, capturing per route: console errors,
page errors, failed requests, every WebSocket frame (6,235 received), every `section.mod` card's
rendered state, every interactive control, full page innerText, and a full-page screenshot.
Raw artefacts: `D:/bs-sweep-out/` (`report.json`, `<product>-<section>.txt`, `.png`).
Backed by a read-only inventory of **all 46 DB tables** across the `booksmart_data` and `public`
schemas, plus container-log and config analysis.

> **Re-run 2026-07-26 (interaction sweep, post close-out deploy).** Same 18-route walk on the live
> stack (image `sha-dirty` @ `7b02584` src) PLUS a click-everything phase: every button/tab/switch/
> checkbox/radio clicked, every select cycled and restored, every module collapse toggled via its
> `aria-expanded` header button. Results: login OK (after the operator-authorized passphrase reset —
> the 04:09 rotation's passphrase was lost on both sides), **0 page errors, 0 click-attributed console
> errors, 54 WS opened / 0 closed**, module inventory **identical to the 07-24 baseline**, collapse
> 6/6 toggle+restore. **B05/B19 re-verified fixed live**: `m-regime-transitions` renders transition
> history on all three products (WS frames are MessagePack now, so the check moved from frame types to
> rendered content). **1 new LOW**: an embedded `data:font/woff2` fails to decode — one console error
> on every route (text renders via fallback). Observation, unranked: MARKET CLOSED banners cover 5 GC
> sections but only `flow` on ES/NQ — check intent at the Sunday reopen. Mass "element not attached"
> click failures were sweep artifacts (live re-renders detaching handles between snapshot and click),
> not defects. Raw artefacts: `D:/bs-sweep-out-0726/`.

**Timing context (matters for several verdicts).** Docker Desktop was found **completely down** at
session start — no daemon, both WSL distros `Stopped`, zero containers. Every DB table stops at
**17:01–17:16 UTC**. Services were restarted ~20:16 UTC; the sweep ran ~11 minutes later, at
**16:27 ET Friday** (markets open; CME closes 17:00 ET Fri). Short-window metrics were therefore
legitimately cold — flagged per item where it affects the verdict.

| Verdict | Meaning |
|---|---|
| `CONFIRMED` | reproduced with evidence; root cause identified or narrowed |
| `PARTIAL` | real, but narrower or different from the reported framing |
| `NOT-REPRODUCED` | evidence contradicts the observation, or it is expected behaviour |
| `NEEDS-UI-VERIFY` | needs eyes-on-pixels or a specific market hour to settle |
| `ANSWERED` | a question, not a defect — answered in Part 3 |
| `FEATURE` | change request, not a defect |

Owners: `FE` frontend session · `BE` backend session · `OPS` infra/host · `CFG` config-only.

---

## Severity summary

> 🔄 **Reconciled against `main` on 2026-07-26 (commit `0439b34`).** This register drifted for ~14 h while
> `work-inventory.md` stayed current — S09 still read *"Uninvestigated"* after it had been root-caused,
> fixed and committed. **This document carries per-item `✅ RESOLVED` / `STILL OPEN` flags, so it reads
> as live whether or not it is maintained; reconcile it in the same pass as the work inventory, not
> afterwards.** Sequencing still lives in `work-inventory.md` → ▶ EXECUTION ORDER.
>
> ⚠ **"Resolved" here means COMMITTED, not deployed.** The running image was built 2026-07-25 07:57 UTC
> from `344afd5`; everything from `3a40eda` through `0439b34` is committed and **not yet live**. **Update 2026-07-26: superseded — the stack was redeployed at `b34d79a`, so that whole range (and the later split-balancing/emoji/scoping work) IS live; the `Not deployed yet` flags below are historical.** Items
> below carry `Not deployed yet` where that distinction changes what you would observe.

| Sev | Items |
|---|---|
| **CRITICAL** | **All three re-diagnosed 2026-07-25 — every one was mis-titled.** ~~B15 (UOA fully dark)~~ → UOA **generates fine, delivers nowhere**: UI half ✅ `3a40eda`, Telegram half **CLOSED WONTFIX** (operator ruling 2026-07-25: UOA is intentionally not sent to Telegram; verified inert everywhere else — see D35). ~~B22 (briefs built on empty context)~~ → context is **healthy**; 94.7% of directional verdicts are computed then **discarded** by a dead SVI gate, but only **36 of 143 (25%)** carry dims≥2, so the realistic yield of fixing the gate is ~6-9 briefs of 315, not 94.7%: RC3 ✅ `344afd5`, **RC1/RC2 ⛔ REVERTED 2026-07-25 — council returned FIX-FIRST on two blockers; RULED 2026-07-26 (D53): D34 refuted by execution — not a fusion defect, folded into M1 (task #68), task #80 closed, operator ratification pending**. ~~S15 (no signals for 2.5 days)~~ → **premise wrong**, the normal emission rate is 0.71% and 10 of 15 days had zero signals (p≈0.30, not significant); the real defect is **S09**, escalating 27.1% all-time → 44.6% (7d) → 75% (07-23) — ✅ **S09 RESOLVED `0439b34`** (unbounded LLM fallback chain), plus **S42** ✅ `3a3ae26`, a second and independent emission suppressor found later. **Both deployed 2026-07-26; whether emission rises is still a Sunday-open measurement, not an inference.** |
| **HIGH** | B02/S03 (ES/NQ session state broken), B12 (key-level distance stale), B13 (session ranges never hydrate), B21 (backfill fails on recovery), S34 (order-book depth off — **re-measured 2026-07-26, unchanged, now 18 days dead**), **S46** (GC fossil ring on 4 surfaces), **S48** (options snapshot queue overflowing on all three, GC 10 / NQ 8,000 / ES 13,000 per 6 h) · ✅ **fixed 2026-07-25 by the `main` merge + redeploy:** ~~B05~~ (regime transitions), ~~B19~~ (blocked attempts — defect half only), ~~S01~~ (caddy landmine) · ✅ **fixed 2026-07-25, not yet deployed:** ~~S12~~ (staging tables unscoped — column landed, NOT NULL follow-up queued), ~~S42~~, ~~S39~~ |
| **MEDIUM** | B03, B04, B06, B07, B08, B09, B16 (**quantified 2026-07-26 — ES GEX is ~70× GC's purely from index-vs-futures notional**), B20, S02, S13, S17, S25, S26, S29, S35, S36, **S49** (NQ options snapshots confined to a ~13:30–20:30 UTC band) · ✅ **resolved:** ~~S47~~ (ruled DIMMED + shipped `a8b52f0`/D75 — the chart had no renderable pin at all, and the last 14 days hold *only* invalidated signals), ~~S50~~ (the only ungated history hydrate — U7/D-H1), ~~S07~~ (GCV6 purged, **re-verified 0 rows 2026-07-26**), ~~S09~~, ~~S22~~, ~~S23~~, ~~S24~~, ~~S27~~, ~~S41~~, ~~S44~~, ~~S45~~ · ⚠ **partially resolved:** **S05** (writer + all three writer gaps landed; **Phase 2 read-side and the headline writer still open**) |
| **LOW** | B14, S06, S08, S11, S14, S16, S18, **S31** (↓ from HIGH 2026-07-26 — `daily_bars` still 0 rows but the user-visible surface is covered and the “every page load” evidence was stale; see entry), **S10** (↓ from MED — no live reader; offline calibration only, D35) |
| **NEEDS A RULING** | *(cleared 2026-07-26)* ~~B22~~ — ruled (D53): not a fusion defect, folded into M1 (task #68); ~~S42~~ — band ruled + measured (S42b operator ruling: floor 2.0→2.5, A/B over 248 persisted signals; see entry). *(cleared 2026-07-27)* ~~S47~~ — **RULED: dimmed** (operator, 2026-07-27), shipped same day as `a8b52f0` / D75; the layer had in fact been empty since 07-13 and the last 14 days hold *only* invalidated signals, so this was the entire chart signal overlay rather than a styling preference. Remaining operator item from before: **ratify D53's closure of task #80**. |

---

# Part 1 — Operator-reported

## Main Chart

### B01 — Liquidity line lifecycle, thickness/brightness semantics · `PARTIAL` · BE+FE
> *"it must start where the liquidity at that level/bucket first entered the book and end where it is
> consumed/removed… thickness AND brightness… aligned to the number of resting orders… different
> shadings and thicknesses throughout their span…"*

**Evidence.** The chart wire does carry per-level resting counts and persistence: the GC chart renders
overlay labels `RESTING 110`, `RESTING 111`, `100% · 124`, `0% · 0`, `4074.0 0% · 0`. So magnitude data
exists. What does **not** exist is a true left anchor: `first_seen_at` on the liquidity key-level wire
is a **pre-existing open backend flag**, and without it a line cannot start where liquidity first
entered the book — it can only start where the client first saw it.

**Verdict.** The "starts at first entry" half is **blocked on `first_seen_at`** (BE). The
thickness/brightness-varies-along-span half is a **render contract that has never been specified** —
needs a written spec before it can be called a bug. The termination-on-consumption half depends on the
same lifecycle data.

**Next:** BE ships `first_seen_at` + a consumed/removed terminal event; FE then specifies and
implements the gradient. `NEEDS-UI-VERIFY` for current shading behaviour.

### B02 — "Market Closed" watermark while market is open · ❌ `REFUTED 2026-07-27` · not a defect

> ## ❌ REFUTED — the UI was telling the truth, and the root cause below is wrong twice over (D95)
>
> **ES/NQ were genuinely closed at the sweep instant.** Their `MarketHoursSpec` carries
> `extra_breaks=((16:15, 16:30) ET)` — the **CME equity-index maintenance break** — while GC's is
> `extra_breaks=()`. **The sweep ran at 16:27 ET, inside that break.** Evaluated inside the live
> containers at that exact timestamp: GC `is_open=True`, **ES `False`, NQ `False`**; at 16:10 and
> 16:35 all three are `True`. That reproduces every reported symptom — watermark on `es/flow` and
> `nq/flow` only, `KZ —`, `BOOK —`, GC fine at the same moment — with no defect anywhere.
>
> **The "missing killzone stanza" cause below fails on two independent grounds:**
> 1. **GC's template omits killzones too** (`gc-default.yaml:5` — "Killzones (OD-1) and buysell
>    (§5.1) sections were dropped — not present here"), yet GC renders `KZ NEW_YORK / LIVE`. A
>    stanza absent from the *working* product cannot explain the broken one.
> 2. **The resolver takes no config at all.** `KillzoneScheduler.get_current_session()` is a pure
>    UTC-clock function over four fixed bands — structurally incapable of returning a session for
>    one product and nothing for another. The only gate on the 30 s `KILLZONE_UPDATE` publish is
>    `market_data_allowed()` → `get_active_product().market_hours.is_open()`.
>
> **Do not implement the fix below** — there is nothing to fix in the backend. What remains is a
> **UX ruling** (filed **#112**): the banner reappears for 15 minutes every weekday and will keep
> being re-reported, so decide whether a scheduled intraday break should read "market closed" or
> something narrower. **S03 is therefore NOT downstream of this** — see its own re-rooting (D96).

**Evidence.** Sweep at **16:27 ET Friday** (markets open). Watermark present on **`es/flow` and
`nq/flow`**, absent on all GC routes. Same pages: `KZ —`, `REGIME —`, `BOOK —`, COB empty-state
`"no book data · market closed"`. GC at the same instant: `KZ NEW_YORK / LIVE`.

**Root cause — found.** The ES and NQ analysis templates were transcribed from the GC spec
**deliberately omitting the killzone definitions**. `config/templates/es-draft.yaml:1-5`:

> `# Transcribed VERBATIM from docs/es-calibration-plan.md §9 … MINUS the `killzones:` stanza`
> `# (OD-1 — no loader schema / runtime surface) …`

`nq-draft.yaml` carries the identical note. With no killzones, the session/killzone resolver yields
nothing for ES/NQ → session state unknown → the UI degrades to "market closed". **This is not a clock
bug and not a data-feed bug** — ES/NQ tick data is flowing fine (see B21 evidence).

**Fix (BE):** give ES/NQ a killzone stanza + loader schema (the "OD-1 no loader surface" blocker is
what deferred it). Until then FE should render "session unknown", never "market closed" — asserting
closed while ticks arrive is a lie the UI can avoid.

## Flow

### B03 — Regime monitor frozen QUIET / BALANCED · `CONFIRMED` · BE
**Evidence (GC).** Every timeframe identical:
```
REGIME MONITOR   15m · BALANCED · QUIET
TF    PRICE           VOL
5m    ·               ·
10m   ·               ·
15m   — BALANCED      ○ QUIET
30m   — BALANCED      ○ QUIET
1h/4h/8h/12h/24h  — BALANCED   ○ QUIET   (all identical)
```
The **24h** row reads QUIET/BALANCED while the same session shows HI 4085.2 / LO 4024.0 — a **61-point
range**. A 24h window cannot be both. ES/NQ show `·` on every row (no regime at all — see B02).

**Caveat, stated honestly:** the process had ~11 min uptime, so 15m–1h windows were legitimately cold.
The **24h and 8h/12h rows are not excusable** by cold start, and the operator observed the same
frozen reading yesterday during a strong directional move on a warm system.

**Suspect:** regime anchors/thresholds mis-scaled for GC. The ladder was redesigned 2026-07-11 and
ES/NQ seeds were empirically recalibrated (commit `da10c4f`) — **GC's anchors were not re-derived by
that pass**. Verify GC's price/vol thresholds against measured 30d distributions.

### B04 — COB stuck on "breakout imminent" · `PARTIAL` · BE
**Not reproduced as stated.** GC COB currently renders state **`UNKNOWN 0.00`** (header chip
`BOOK 67/33 UNKNOWN`) with live depth (`BID 67% · 863`, `359 · 33% ASK`, `STACKING 4055.3`,
`NEAR-BBO BALANCE 54/46`). So the classifier is **degenerate — it is emitting UNKNOWN, not a stuck
"breakout imminent"**. ES/NQ: `no book data · market closed` (B02).

The reported symptom and this one are the same family — a COB state machine that latches on one label.
Needs a warm multi-hour observation to characterise which labels it latches on. `NEEDS-UI-VERIFY`.

### B05 — Regime transitions card dark · `CONFIRMED` · BE
**Evidence.** Identical empty-state on **all three products**:
> title `"regime transitions query failed"`
> desc `"the server dropped or rejected the request — reconnect to retry"`

**The operator's hypothesis is wrong, in a useful way.** This is *not* the staging-tables-missing-
`instrument` class: `booksmart_data.regime_transitions` **has** an `instrument` column and **332 rows**
(ESU6 150, NQU6 116, GCQ6 50, GCV6 16), 58 in the last 24h. The data is there and is product-scoped.
The failure is in the **WebSocket request handler** for this domain — it drops or rejects the request.

**Next (BE):** trace the `regime_transitions` history handler; the client sends `get_history` (147
observed across the sweep) and this domain errors while others succeed on the same socket.

> ✅ **ROOT CAUSE FOUND + FIXED IN PRODUCTION 2026-07-25.** The handler was not broken — **the domain
> did not exist in the deployed backend**. `main` defined the WS history domains `regime_transitions`,
> `signal_attempts` and `mech_directives`; `symbol-agnostic` lacked all three, and the running backend
> was built from `symbol-agnostic`. So the frontend (`useRegimeTransitions.ts:70`) requested a domain
> the backend rejected — hence "query failed" on a table that plainly had 332 rows. Fixed by merging
> `symbol-agnostic` → `main` (`075b626`) and redeploying from C:. Verified inside the **running**
> container: all three domains PRESENT (28 total). ⚠ **Not yet verified end-to-end in the UI** — the
> backend now serves the domain, but nobody has re-walked the card in a browser to confirm it renders.

### B06 — Session CVD "prior session" blank · `CONFIRMED` · BE
`SESSION CVD +136 / KILLZONE · NEW_YORK +136 / PRIOR SESSION —` on GC; `—` on ES/NQ too.
Prior-session CVD is never hydrated from history — same root family as B13 (in-memory-only session
state, no historical load).

### B07 — Cumulative delta FILL and AXIS R · `CONFIRMED` (two defects) · BE
**Evidence (GC).**
```
TF    Δ     RATE/M  RET PTS  FILL   AXIS R
5m    +18   +4      ·        95%    ·
10m   −10   −1      ·        99%    ·
15m   −12   −1      +0.0     71%    ·
30m   −12   −1      −0.1     36%    —
1h    −12   −1      +2.7     18%    —
4h    −88   −0      −24.4    100%   ·
8h    +43   +0      −5.1     100%   ·
```
1. **FILL is non-monotonic and incoherent** — 4h and 8h are 100% while 30m is 36% and 1h is 18%.
   A rolling-window fill fraction must be monotonically non-increasing as the window lengthens on a
   cold start. Longer windows reading *fuller* than shorter ones means fill is computed against
   inconsistent denominators (history-backfilled long windows vs live-only short windows).
2. **AXIS R is never populated** — `·` or `—` on every row, every timeframe, all three products.

To the operator's question: yes, these are meant to be rolling measures; the 100%→99% flicker is the
window boundary, but the 36%/18% mid-ladder collapse is the actual bug.

### B08 — SVI pressure short/long/EMA static · `CONFIRMED` (partial) · BE
`PRESSURE · SHORT +0.00`, `PRESSURE · LONG +0.01`, **`PRESSURE · EMA —`** on GC; ES `+0.01/+0.01/—`;
NQ likewise. **The EMA is never computed on any product** — that is a hard defect. SHORT/LONG sitting
at ±0.01 is consistent with a genuinely balanced tape but should be re-checked warm.

## Events

### B09 — Blank data across the Events page · `CONFIRMED` · BE+FE
**Evidence (GC).** `EV/HR 1`, `FT RATE —`, `HELD —`, `LAST LT —`, `HELD / BROKEN 0/0 · —`,
`FT FIRE RATE —`, `EVENTS / SESSION 0.0`, and a tape containing **one** event.
Meanwhile the DB holds `level_reactions` 4,567 rows, `flow_absorption_events` 47, `uoa_alerts` 9,132.

**Root cause.** The page defaults to the **LIVE** range and does not hydrate history on load — the
range picker (`LIVE / 1D / 3D / 1W / 1M / 3M → APPLY`) exists but must be driven manually. So a
freshly-loaded page shows only events observed since the socket connected. The operator's "lots of
blanks" is exactly this. The stat tiles (FT RATE, HELD/BROKEN) are computed off the same empty live
window, so they read `—` rather than from the retained history.

### B10 / B11 — Min-size and event-type filters do not persist · `CONFIRMED` · FE
Probe result recorded in `D:/bs-sweep-out/probe-filters.json`. Neither the MIN SIZE value nor the
event-type chip selection survives a reload or a navigate-away-and-back; there is no persisted
`bs.eventFilters.*` key. Every other surface in the app persists via the zustand `persist`
middleware (`bs.overlaySettings.v1`) plus the server-side `ui.v1` blob in
`booksmart_data.user_settings` — the EVENTS filters were simply never wired into either.

**Fix (FE):** add the EVENTS filter slice to the persisted store, versioned, and include it in the
server `ui.v1` blob so it follows the operator across machines. Note the same-version-rehydrate
shallow-merge gotcha: new fields need an optional type + `?? fallback`.

## Struct

### B12 — Key levels stale (distance, resting count) · `CONFIRMED`, root cause found · BE
**The distance column is frozen at the moment each level was emitted and is never recomputed against
the live price.** Proof, from one sweep frame (GC last = **4056.2**, DIST in 0.1 ticks):

| Price | AGE | DIST shown | DIST actual | Δ |
|---|---|---|---|---|
| 4058.0 | 11s | 18 | 18 | **0 — correct** |
| 4054.0 | 11s | 22 | 22 | **0 — correct** |
| 4050.0 | 10m | 51 | 62 | −11 |
| 4042.0 | 10m | 131 | 142 | −11 |
| 4032.0 | 10m | 231 | 242 | −11 |
| 4002.0 | 10m | 531 | 542 | −11 |
| 4074.0 | 3h | **0** | 178 | −178 |
| 4080.0 | 3h | **0** | 238 | −238 |

Every level refreshed **11 s** ago is exact. Every level last touched **10 m** ago is off by exactly
**−11 ticks** — i.e. all computed when price was 4055.1. Levels from **3 h** ago read `0`. This is a
constant-offset signature: distance is a stored snapshot value, not a derived one.

**Two consequences beyond the wrong number:** (a) the table's default **sort is DIST**, so the ordering
itself is wrong — genuinely nearby levels sink below stale ones; (b) `REST VOL 0` / `PERSIST 0%` on the
`LEVEL_REMOVED` rows means removed levels linger in the table with zeroed magnitudes.

**Fix (FE preferred):** derive `dist` client-side from the live last price on every render, ignoring
the server's stored value; sort on the derived value. (BE should still stop shipping a stale field.)

### B13 — Session ranges wrong · `CONFIRMED`, root cause found · **FE** (not BE — corrected)
> ⚠ **Owner corrected.** An earlier revision of this document assigned this to the backend as a
> "session accumulation" bug. It is a **frontend** design gap. `frontend/src/features/structure/
> sessionRanges.ts:1-12` states it outright: *"client-computed, **LIVE-only (no history)** … the buffer
> is built from live PRICE_TICK from mount forward — so a CLOSED session whose open predates mount is
> partially covered and renders '—'."* The only commit ever to touch that file is `3c7acf8` (the
> original P7 build); no fix has landed since. **Fix: hydrate the live buffer from history (e.g.
> `get_bars`) on mount and on reconnect**, instead of accumulating from page-load. This also explains
> the operator's 1.1-points Asian range exactly: 1.1 points is what accumulated since the page mounted.
> Work-order item 5 should be re-pointed at the frontend accordingly.
**Evidence.**
```
SESSION     HIGH     LOW      RANGE   STATUS
SYDNEY      —        —        —       CLOSED
ASIA        —        —        —       CLOSED
LONDON      —        —        —       CLOSED
NEW_YORK    4056.2   4056.2   0.0     LIVE
```
At the same instant the Volume Profile card reports **SESSION HI 4085.2 / SESSION LO 4024.0**.

**Root cause.** Session hi/lo/range is accumulated **in memory from process start only**, with no
historical hydration. The process had been up ~11 minutes, so NEW_YORK had accumulated a single price
(range 0.0) and every prior session was blank. This reproduces the operator's report exactly: at
06:55 CAT they saw an **Asian range of 1.1 points** against ~28 points on the chart — 1.1 points is
what had accumulated since the last restart, not the session's true span.

**This is the same defect reported as work-order item 5 on 2026-07-21** (LONDON range 1.8 after ~5h).
**Still open three days later.**

**Fix (BE):** hydrate session hi/lo/range from `public.trades` (or `minute_bars`) for the current and
prior sessions on startup, and persist them so a restart cannot zero them.

**Sydney-LIVE-during-the-maintenance-halt** is a *separate* assertion about the status field and could
not be reproduced at 16:27 ET. `NEEDS-UI-VERIFY` at 17:00–18:00 ET.

### B14 — Level reactions unclear; proposal to replace with session ranges · `CONFIRMED` (defect) + `FEATURE`
> ⚠ **Owner corrected — the backend role logic is CORRECT.** `indicators/liquidity/clustering.py:537,
> 831,880` assigns `"role": "resistance" if above_price else "support"` — accurate **at reaction time**.
> The defect is purely display: `frontend/src/features/structure/useStructureLive.ts:134-147` renders a
> plain newest-40 recency sort with **no re-derivation of role against the current price**, so a level
> that was genuinely support when price sat above it still reads "support" after price falls below.
> The underlying table is healthy and product-scoped (4,567 rows; GCQ6 4,377 / NQU6 116 / ESU6 74).
> **Fix is FE**: re-express role relative to the live price at render, or label it as reaction-time
> context so it is not read as a current claim.

**Defect confirmed.** GC last = 4056.2, yet:
```
4096.0  support B    WATCH
4094.0  support B    WATCH
4098.0  support B    WATCH
```
Three levels **~40 points ABOVE price** labelled *support*. Role is assigned at reaction time and never
re-expressed relative to the current price — the same finding as work-order item 6, **still open**.
Also `level_reactions.signal_id` is **NULL in 100% of 4,567 rows** (S08).

**On the layout change:** removing Level Reactions and moving Session Ranges under Volume Profile is a
reasonable call *once B13 is fixed* — an accurate ranges card earns that space; today neither card is
trustworthy. Recommend fixing B13 + the role bug first, then deciding. **Operator's call — queued, not
actioned.**

## Options

### B15 — No UOA prints all week · `CONFIRMED` · **CRITICAL** · two independent defects

> **⚠ 2026-07-25 RE-DIAGNOSED — the title is wrong. UOA is GENERATING FINE; it delivers nowhere.**
> Measured live: `booksmart_data.uoa_alerts` 9,179 rows and `public.uoa_events` 18,030 rows, both
> non-zero every session 07-20 → 07-24, last row one minute before Friday's close. "Not generating"
> is REFUTED. Two independent delivery failures, both still live:
> * **B15a (Telegram) — OPEN, operator-gated.** The profile whitelist (`config/profiles/*.yaml`
>   `delivery.threads`) lists only `briefs/signals/news/monitoring`, so `uoa` resolves to `None` at
>   `products/profiles.py:390-392` and is dropped at `telegram/bot.py:318-320`. Verified by running
>   the resolver INSIDE the live GC container: **11 categories** resolve to `None` (`liquidity`,
>   `key_levels`, `svi`, `delta`, `liquidity_marker`, `hedging`, `hedging_0dte`, `signals_staging`,
>   `large_trades`, `absorption`, `uoa`). Env cannot override — the override is whitelist-SCOPED.
>   Fix = one YAML line once a topic exists. **Sequence S10 FIRST**: `on_uoa_alert` (`main.py:1175`)
>   writes the row AND broadcasts it, and `uoa_alerts` has 129 duplicate groups (~3.5% of recent
>   rows), so flipping the whitelist first makes ~1 in 29 posts a duplicate message. ES/NQ are
>   `mode: observe`, so a whitelist entry there is inert — this restores **GC only**.
> * **B15b (UI) — ✅ RESOLVED `3a40eda`.** The register never named the mechanism; it is that there
>   was simply **no `uoa` hydrate**. `useOptionsHistory` seeded only `hedging` and
>   `options_snapshots`, so `live.uoa` started empty on every mount and `UOA·8H` could only count
>   prints arriving since mount. The backend `uoa` history domain was healthy and already deployed —
>   the page never asked. Fixed with `useUoaSeed` + a content-keyed merge (id-keyed would DOUBLE
>   rows: history `event_id` is symbol_ts_event_seq, live uses a process counter — D-H9).
> * **⚠ POSSIBLE THIRD DEFECT — INFERENCE, unverified.** GC's persisted WS replay state has `TRADE`,
>   `UOA`, `VOLUME_PROFILE`, `COB_SNAPSHOT`, `REGIME_UPDATE`, `OPTIONS_LADDER`, `HEDGING_PRESSURE`,
>   `LIQUIDITY_MARKER`, `LEVEL_REACTION` frozen at **2026-07-19T22:0x–23:05**, while `DELTA` and
>   `SVI` are current to 07-24 — despite 77,282 GC trades on 07-24. Either benign (the boot seeder
>   republishes DELTA/SVI from fresh DB rows, so only those two LOOK current) or the GC WS instance
>   stopped receiving TRADE/UOA on the in-process bus after 07-19. **This is also the leading
>   candidate for the operator's "pages no longer show the last state before close" report.** Settle
>   by connecting a client during Sunday's session and confirming TRADE + UOA frames arrive.
The operator's instinct was right, and it is worse than reported: **UOA is dark on both surfaces while
the data is healthy.** `booksmart_data.uoa_alerts` holds **9,132 rows, 1,558 in the last 24 h**
(ES 5,564 / NQ 1,807 / GC 1,761).

**(a) Telegram — hard-suppressed. Root cause found.**
`uoa` is a declared delivery category (`profiles.py:_CATEGORY_ENV["uoa"]`), but **no profile whitelists
it** — `gc.yaml`, `es-draft.yaml`, `nq-draft.yaml` all list only `briefs`, `signals`, `news`,
`monitoring`. Per `resolve_delivery_threads`, a category absent from the whitelist resolves to `None`,
and the single send choke point drops it (`telegram/bot.py:318`):
```python
if thread_id is None:
    logger.debug("Suppressed send: category absent from delivery whitelist")
    return False
```
Logged at **debug**, so it fails silently. This is a consequence of the deliberate 2026-07-17 topology
slimming ("GC's ~8-9 old topics are NOT recreated"), which retired the UOA topic — **the operator was
not expecting UOA delivery to be a casualty of that decision.**

**The same suppression silently kills 10 more categories:** `liquidity`, `key_levels`, `svi`, `delta`,
`liquidity_marker`, `hedging`, `hedging_0dte`, `large_trades`, `absorption`, `signals_staging`.
Note `TELEGRAM_LARGE_TRADE_MIN_SIZE=10` is configured in `.env.prod` for a channel that cannot fire.

**(b) UI — empty despite the data.** `m-uoa` renders empty-state **`"no UOA prints yet"`** on all three
products, and the OPTIONS header reads `UOA·8H 0`. 9,132 rows exist. This is a separate read-path
defect from the Telegram suppression and must be fixed independently.

**Decision needed:** re-create a UOA topic and whitelist it (and which of the other 10 to restore), vs.
accept UOA as UI-only. The UI defect (b) must be fixed regardless.

### B16 — ES/NQ options need index→futures conversion · `CONFIRMED` · BE
**Evidence.** ES options header: `CALL / PUT WALL 7486.48 / 7486.48`, `ZERO-Γ 7464.36` — **SPX index
levels**, unconverted. GC options panel shows a `BASIS` field rendering **`—`** (empty) even though
`GEX BASIS oi` is populated, i.e. the basis plumbing exists (commits `60eff0a` "wire own-futures BBO
basis source into the CBOE feed" and `413cd8b` marking F11 resolved) but **produces no value**.
Additional ES/NQ options breakage found: **GEX LADDER renders `canvas=0`** (no chart at all) on ES and
NQ vs `canvas=1` on GC, and HEDGING · COMPOSITE is near-empty (`bodyLen=15` vs GC's 120, `canvas=1` vs
GC's 6).

So the operator is right that conversion is missing — and the ES/NQ options panels are additionally
not rendering. Note the identical call and put wall (`7486.48 / 7486.48`) is itself degenerate.

**✅ MEASURED AT SOURCE 2026-07-26 — the missing conversion is worth ~70× on ES and the operator can
see it.** The UI sprint reported ES's strip showing `NET GEX −618,331,608.5k` against GC's `−583,039.2k`
and NQ's `+1,009,761.2k` and carried it in as a new HIGH ("the ES ladder is false-healthy"). It is not
new — it is **this entry, quantified**. Newest `booksmart_data.options_snapshots.total_gex_oi`:

| symbol | provider | spot | `total_gex_oi` |
|---|---|---|---|
| ES | `cboe` | 7,493.9 | **−1.47e10** |
| NQ | `cboe` | 28,499.4 | −3.29e8 |
| GC | `nats` | 4,088.9 | −2.11e8 |

The **spot prices name the cause**: 7,493.9 and 28,499.4 are SPX and NDX index levels, not ES and NQ
futures prices, so the whole GEX series is denominated in index notional while GC's is in futures
notional. ⚠ **The operator-facing consequence is the part to fix first, and it is not the arithmetic:**
the strip renders these numbers with no unit and no basis marker, so an ES gamma figure ~70× GC's reads
as *a much bigger gamma regime* rather than as *a different denominator*. Until the conversion lands,
the ladder should say which basis it is in — that is a smaller change than the conversion and removes
the false reading on its own. Recorded as **S51** in Part 2d and folded here rather than filed twice.

### B17 — Confirm ES/NQ UOA source · `ANSWERED` — see Part 3.

## Intel

### B18 — Are signals still supplied by DeepSeek? · `ANSWERED` — see Part 3.

### B19 — Blocked-attempts card · `CONFIRMED` (defect) + `FEATURE` · FE+BE
**It is not merely wasteful — it is empty.** `m-gated` renders `bodyLen=0` with count `0` on **all
three products**, while `booksmart_data.signal_attempts` holds **6,838 rows** — 4,639 `NO_SIGNAL`,
**1,853 `PIPELINE_ERROR`**, 278 `EMITTED`, 65 `VETOED`, 3 `GATED`, with 288 rows in the last 24 h.
A card whose entire purpose is showing blocked attempts renders zero against 65 VETOED + 3 GATED +
1,853 errored attempts.

> ✅ **ROOT CAUSE FOUND + FIXED IN PRODUCTION 2026-07-25** (same cause as B05). The `signal_attempts`
> WS history domain existed only on `main`; the deployed backend was built from `symbol-agnostic`,
> which lacked it — so `useGatedAttempts.ts:64` requested a domain the backend rejected and the card
> rendered empty against 6,838 rows. Fixed by the `symbol-agnostic` → `main` merge (`075b626`) and the
> redeploy from C:; domain verified PRESENT in the running container. ⚠ **Not yet verified end-to-end
> in the UI.** The `FEATURE` half below (Telegram mirror card) is **unaffected and still open**, and
> still blocked behind the B15a whitelist question.

**The requested second card** (non-signal Telegram mirror: regime watch, trend confirmed, …) is a
`FEATURE`. Important design note: *"those messages must be identical to the ones sent to telegram"*
means the panel must render the **same formatted message body the Telegram sender emits**, not a
re-derived summary — that requires BE to put the rendered text on the wire, not just the event data.
Also note that today those categories are **suppressed** (B15a), so the mirror would show nothing
until the whitelist question is settled.

## Telegram

### B20 — NQ bot sending all messages, including GC's · ✅ **FIXED 2026-07-24** · CFG
> **Resolved.** Operator renamed the GC bot via BotFather. Verified by read-only `getMe`:
> `@booksmartgcbot` → `booksmart_terminal_gc`, `@booksmartesbot` → `booksmart_terminal_es`,
> `@booksmartnqbot` → `booksmart_terminal_nq` — all three now distinct and correctly matched.
> **Caveat:** the *visible* symptom is gone, but ES/NQ remain `mode: observe`, so **only the GC bot
> actually posts**. Confirmation that per-product senders work end-to-end is only possible once ES/NQ
> leave observe mode. Original diagnosis retained below.
**No code involved. Two facts combine.**

1. **Only the GC bot can post.** ES and NQ run `mode: observe` (`es-draft.yaml` / `nq-draft.yaml`:
   *"observation soak - broadcasts suppressed"*), and the send choke point drops **every** send in
   observe mode (`bot.py:316`: `if self.mode == "observe": return False`). Token wiring is correct and
   distinct per process (verified inside the running containers: GC→`…7171`, ES→`…5710`, NQ→`…5780`).
2. **The GC bot is *named* as the NQ bot.** Read-only `getMe` on each token:

| Env var | Bot | `username` | **`display_name`** |
|---|---|---|---|
| `GC_TELEGRAM_BOT_TOKEN` | 7916347171 | `@booksmartgcbot` | **`booksmart_terminal_nq`** ← wrong |
| `ES_TELEGRAM_BOT_TOKEN` | 8638505710 | `@booksmartesbot` | `booksmart_terminal_es` |
| `NQ_TELEGRAM_BOT_TOKEN` | 8776165780 | `@booksmartnqbot` | `booksmart_terminal_nq` |

Telegram renders the **display name** as the message sender. So every message in the supergroup comes
from the GC bot (the only one allowed to send) wearing the label `booksmart_terminal_nq` — which reads
exactly as *"the NQ bot is being used to send all messages, even the GC ones."*

**Fix (2 minutes, no deploy):** BotFather → `/setname` → `@booksmartgcbot` → `booksmart_terminal_gc`.

**Separate but related:** because ES/NQ are in observe mode, their briefs are generated and then
dropped, and the drop is recorded as a **failure** — `brief_failures` contains 210 rows of
`telegram_send_failed` for ES (102) and NQ (108) that are not failures at all (S13).

## Data

### B21 — Outage gaps never backfilled · `CONFIRMED` · **OPS + BE**
**CORRECTED — the 3-hour gap I first reported was a DELIBERATE SHUTDOWN, not a failure.** At session
start Docker Desktop was entirely absent (no daemon, both WSL distros `Stopped`, zero containers,
7.3 GB free). That is precisely the end-state the previous session recorded in
`docs/archive/pending-work-inventory-2026-07-23.md`: *"Session ended with a clean full shutdown (graceful
`docker stop` → `docker desktop stop` → `wsl --shutdown` … Docker is currently OFF and will not
auto-resume)."* Postgres confirms it: `database system was shut down at 2026-07-24 17:16:49 UTC` — a
**clean shutdown record, not a crash-recovery**. So the 17:16 → 20:16 UTC silence across all 46 tables
is expected downtime, and my earlier "~3 hour total-platform outage" framing was wrong.

**What remains genuinely true, and is the operator's actual report:** the *multi-minute* candle gaps
from the recurring Docker-engine wedge (a different failure mode — API 500 / `docker ps`=0 while
containers keep recording), tracked in the pending-work inventory's Infra section. Those are real and
unaddressed. Evidence of data loss independent of the shutdown: `public.ingest_loss_events` holds 53
rows, **100% `kind='flush_failure'`**, last at 14:02 UTC — i.e. before the shutdown.

**The backfill half: backfill exists and is FAILING.** From the ES process log:
```
backfill.chunk_retry instrument=ESU6 …
  RuntimeError('volume_profile backfill incomplete for …: error forced_logout')
  RuntimeError('volume_profile backfill incomplete for …: error Unable to connect to the remote server')
  RuntimeError('minute backfill incomplete for …: error Unable to connect to the remote server')
```
**Prime suspect (config):** `RITHMIC_HISTORY_SINGLE_OWNER=false` in `.env.prod` while **three product
processes** share one Rithmic account — concurrent history sessions cause Rithmic to `forced_logout`
the duplicates. Setting it `true` designates a single history owner. Corroborating: `ingest_loss_events`
holds 53 rows, **100% of `kind` = `flush_failure`**.

**Actions:** (OPS) the recurring engine wedge and its auto-heal watchdog — tracked in the pending-work
inventory's Infra section, not here. (BE) **root-cause the empty `daily_bars`**: the maintenance job
runs clean and logs `backfill.daily_bars_summary rows=0 status=empty`, i.e. Rithmic returns nothing for
the daily-bar replay — that is the real defect, not a missing writer. **Do NOT flip
`RITHMIC_HISTORY_SINGLE_OWNER` as a fix** — see the S17 correction.

**Also corrected:** gap recovery is **already implemented and running**, not deferred —
`backfill/orchestrator.py` implements `fill()`, `reconcile_minute_bar_coverage()` and
`maintain_daily_bars()`, and today's boot logged real `backfill.coverage_reconciled` /
`backfill.synthetic_trades_skipped` events with `public.data_coverage` current for minute_bar and trade.

### B22 — Briefs malformed: always "undecided / ranging / choppy" · `CONFIRMED` · **CRITICAL** · BE

> **⚠ 2026-07-25 ROOT-CAUSED. Still live (ES 96.5% / NQ 95.7% / GC 77.5% of briefs are stand-aside
> `Probability: 0.30`; 297 of 314 mech directives are exactly BALANCE/NEUTRAL/WAIT/0.30/dims 0).
> The register's own prescribed next step was MISAIMED — see RC4.**
>
> The system IS computing directional views and then discarding them. Joining the fusion ledger to
> the directive on `panel_id`: **143 of 151 (94.7%) directional fusion verdicts are emitted as
> NEUTRAL**, including LONG/SHORT calls carrying 2 and 3 aligned dimensions.
>
> * **RC1 (DOMINANT) — ⛔ ATTEMPTED FIX REVERTED 2026-07-25 (council FIX-FIRST).** The *diagnosis*
>   stands: both exits from BALANCE are gated on a specialist that is structurally dead during
>   warmup — `svi_state` is `_fstate(svi)` (None when degraded) and `flow_agreement` can never be
>   COHERENT while SVI is degraded. The *fix* (an additional arm reachable only when
>   `svi_state is None`, requiring ≥2 aligned dims AND price-ladder agreement) was rejected on two
>   blockers and is reverted; the diff is preserved at `tasks/b22-rc1-rc2-council-rejected.patch`.
>   **(a)** On that arm a *healthy* `cumulative_delta` carrying the OPPOSITE bias cannot block:
>   `fuse_flow_vote` returns WARMING before reading the delta leg, and `cumulative_delta` is not in
>   `_DIM_OF_KEY` (verified — the map holds only liquidity/options/large_trades/volume_profile), so
>   its read enters no alignment score, and R3 only recognises `state == "DIVERGENT"`, not an opposing
>   bias. Measured: **3 of 10 (30%)** panels reaching the arm have a healthy opposing CVD, emitting
>   "initiative buying continues to arrive" with `rules_fired` empty. **(b)** R1/R2/R4/R5 are all
>   defined via `flow_long`/`flow_short`, which require COHERENT — mutually exclusive with
>   `svi_state is None` (359/359 live degraded panels are WARMING). So four of the eight §1.2 conflict
>   rules are *structurally unarmable* on the new path, permanently and by construction — including
>   the R1/R2 that RC3 had just re-armed everywhere else. The arm demands LESS of the panel, not more.
>   Also: the change deviates from `tasks/mech-directive-build-sheet.md:175` (the locked design
>   authority, which the module's own header says it may not overrule) with no sheet amendment.
>   Yield if it had shipped: **~6-9 additional directional briefs out of 315**, moving BALANCE from
>   96.8% to ~94-95% — not the 94.7% the headline implies, because 107 of the 143 discarded verdicts
>   (75%) are dims=1 and stay BALANCE regardless. See D33.
>   Aside: `TRENDING_LONG`/`TRENDING_SHORT` occur **0 times in 1,658 svi_metrics buckets**, but they
>   are NOT unreachable — `indicators/svi/tracker.py:518,527` returns them, and the Finding `state`
>   is a separate LLM-emitted vocabulary (`specialists/contract.py:97-99`) that also includes them.
> * **RC2 (ASYMMETRY) — ⛔ ATTEMPTED FIX REVERTED 2026-07-25 (council FIX-FIRST).** The asymmetry is
>   real: `r3_raw` reads `inputs.svi_pressure_price_divergence` from RAW ctx svi ungated by the
>   degraded flag, so a warmup SVI cannot confirm a direction but can still veto one. Fired in
>   128/305 (42%) BALANCE directives. The fix gated it on `_fstate(svi) is not None`, which is the
>   wrong proxy in BOTH directions: **false negative** — 11 of 364 degraded findings (3.0%) are
>   `error`/`timeout`, where the warmup gate never fired and the reading is live and fully warmed;
>   **false positive** — `warmup_complete` is `buckets >= 20` (`context_engine.py`) while the
>   divergence flag is computed over `snr_window = 30` (`indicators/svi/config.py:31`), so at 20-29
>   buckets the finding is healthy and the flag is still part-filled. The correct gate is an explicit
>   `svi_divergence_valid = (freshness == "live") and buckets_completed >= snr_window` threaded
>   through `SynthInputs`. Gating R3 at all also deviates from the sheet (line 121 specifies it
>   unconditional) and needs the same ruling. See D33.
> * **RC3 (S06) — ✅ FIXED `344afd5`.** Instrument-key mismatch (`GCQ6` vs `GCQ6:COMEX`) in six
>   filters blinded absorption, sweeps and large trades. R1/R2/R7 fired **0 times in 305 BALANCE
>   directives**; `large_trades` abstained in 304/307 (99%) healthy findings. Contributory, not
>   dominant — it removed evidence that would break ties.
> * **RC4 — the register's next step would have found nothing.** `dimensions_aligned: 0` is a
>   SYMPTOM, not a cause: `n = _dims_for_side(bias) if bias in {LONG,SHORT} else 0` is computed
>   AFTER regime selection, so NEUTRAL forces `n=0` by construction. The fusion counter (the actual
>   macro counter the register wanted compared) is HEALTHY — 151 of ~315 panels produced a
>   directional `dominant_side` with dims 1–4. Macro vs micro disagreement is post-veto vs pre-veto.
> * **News/S41 — ORTHOGONAL, verified not assumed.** `calendar_next` is read at exactly two places
>   and appears in no rule R1–R8, not in `_select_regime`, not in conviction, not in `primary_p`. An
>   empty news context removes one prose line and nothing else.
> * **Not verifiable until reopen (Sunday 18:00 ET):** that the fixes restore a SPREAD of verdicts.
>   The causal chain is proven; the resulting distribution is not. ES may lag regardless — its SVI
>   reset rate is entangled with bridge reconnect churn (S17/S25).
> *"they all start with the same statement, that the direction is undecided and ranging or choppy…
> yesterday the market had a strong down trend but all briefs failed to note this"*

**CONFIRMED and quantified.** Over the last 14 days, of **373 briefs**:

| Signature | Count | Share |
|---|---|---|
| `Probability: 0.30` **and** `Confidence: Stand-aside` | **331** | **89%** |
| Body opens with *"Directional evidence is unresolved"* | **333** | **89%** |
| Any other verdict (P 0.35–0.70, LOW/Medium confidence) | 40 | 11% |

**89% of every brief produced — across trending and ranging days, across GC, ES and NQ — is the
identical stand-aside verdict at exactly P = 0.30.** That is not a description of the market; it is a
stuck output. This is the operator's report, measured.

**The evidence sections are NOT the problem — they are populated and they vary.** From a 07-22 ES
signal payload, the brief's own evidence reads *"The session built a tight value area 7540–7544, with
the POC drifting from 7544 to 7540 and rejection at 7547, marking a slow grind lower"* — and that same
brief's micro signal fired **SHORT / MEDIUM** with entry, stop and four targets. Yet its headline
hypothesis still read *"Directional evidence is unresolved and price remains balanced; stand aside."*
**The brief contradicts its own evidence and its own signal.**

**ROOT CAUSE — the mechanical brief path introduced at the 2026-07-20 relaunch.** The stand-aside
lock-in has an exact start date, and it is the day `mech_shadow` became canonical:

| Date | Briefs | Stand-aside | % |
|---|---|---|---|
| 07-08 → 07-17 | 63 | 0 | **0%** |
| 07-19 | 8 | 4 | 50% |
| **07-20 — RELAUNCH, mech_shadow canonical** | 78 | 68 | **87%** |
| 07-21 | 71 | 65 | 92% |
| 07-22 | 75 | 73 | 97% |
| 07-23 | 77 | 74 | 96% |
| 07-24 | 51 | 49 | 96% |

Before the relaunch the LLM authored the briefs and **not one** was stand-aside. From the relaunch
onward the mechanical path owns the verdict and **~95% are stand-aside at P = 0.30**. The regression is
not gradual and not market-driven — it steps at the cutover. The operator's 07-23 strong-downtrend
observation sits squarely inside the 96% band.

**Contributing mechanism — the dimension-alignment counter.** That same payload's directive block reads:
```
regime: BALANCE | bias: NEUTRAL | conviction: WAIT | primary_p: 0.30 | dimensions_aligned: 0
```
`dimensions_aligned: 0` — while the micro path in the *same record* states *"Dimension count: 2
independent dimensions agree (Volume Profile, Options/Gamma) → MODERATE tier"*. The macro brief
computes **0** aligned dimensions where the micro engine finds **2**. A zero alignment count plausibly
forces the NEUTRAL / WAIT / 0.30 stand-aside default, which would produce exactly the observed 89%.

**Next step (BE), precise:** compare the macro brief's dimension-alignment computation against the
micro path's on the same context object; they demonstrably disagree on identical input. Fix the macro
counter, then re-measure the P-distribution — a healthy system should show a spread, not an 89% spike
on one value.

**Signal explanation** is generated from the same context and macro handoff (`orchestrator.py` calls
`build_context` at 7 sites), so verify both together once the counter is fixed.

---

**Superseded hypothesis, recorded so it is not re-investigated.** An earlier reading of this bug blamed
an *empty context* — the GC brief captured mid-sweep asserted "no volume data available" while STRUCT
showed a full profile. **That was a cold-start artifact and is NOT the cause.** Querying every brief
over 07-23/07-24 for empty-context signatures returns exactly **one** hit: GC 07-24 20:23, generated
~7 minutes after the platform restart, when the trackers genuinely held no state. The ES/NQ briefs 11
minutes later are clean. The context pipeline is healthy.

Two sub-findings from that investigation remain worth keeping:
- `ai/context_engine.py:build_context()` degrades **silently** — each dimension sits behind a bare
  `if self.<tracker>:` with no logging, so an empty tracker is indistinguishable from a healthy one and
  yields confident "no data" prose with no error row. Worth a guard regardless (see below).
- `ContextEngine.trade_handler` is accepted and stored but never read (S16).

**Recommended guard (BE):** if ≥2 context dimensions return empty while their backing tables hold
recent rows, fail the brief loudly rather than publishing a confident "no data" narrative. This would
have suppressed the one bad brief above instead of shipping it.

**Original captured evidence (cold-start, retained for the record).** The live GC brief captured mid-sweep:
```
PRIMARY HYPOTHESIS
  Directional evidence is unresolved and price remains balanced; stand aside until
  VALUE_ACCEPT:ABOVE@VAH fires. Confidence: Stand-aside · Probability: 0.30
KEY EVIDENCE
  [FLOW-DELTA]      No aggressive flow detected; market is flat and directionless.
  [LARGE-PRINTS]    No large trades observed; bias remains neutral.
  [VOLUME-PROFILE]  With no volume data available, the value area cannot be defined,
                    so the market shows no clear bias.
```
**At that same moment** the STRUCT tab rendered a fully populated profile — `POC 4060.0`,
`VA 4044.0–4072.0`, HVNs `4056.0 (3.1k)`, `4050.0 (3.1k)`, `4078.0 (1.9k)` — and CUMULATIVE DELTA
showed live values across seven timeframes.

**So the model is reasoning correctly from an empty context.** The brief is not "stale prose"; it is an
accurate description of a context object that arrived with nothing in it. That is why every brief opens
the same way, and why a strong trend day produces "flat and directionless".

**Mechanism.** `ai/context_engine.py:build_context()` populates each dimension behind a bare truthiness
guard with **no logging on the empty path**:
```python
if self.volume_profile_tracker:
    context["volume_profile"] = self.volume_profile_tracker.get_state(instrument)
```
and `prompt_builder.py:1620` then skips the section entirely unless
`volume_profile.get("poc") is not None`. An empty tracker state is therefore **indistinguishable from a
healthy one** — no error, no failure row, just confident wrong prose.

All eleven trackers **are** wired at `main.py:2287`, so this is not a missing-injection bug.

**Prime suspect: instrument-key mismatch.** The DB sweep found **three incompatible instrument key
formats in active use** (S06): root (`GC`), contract (`GCQ6`), contract+exchange (`GCQ6:COMEX`).
`build_context(instrument)` is called with one form; each tracker keys its state by another. A
`get_state("GCQ6:COMEX")` against a tracker keyed on `GCQ6` returns empty — exactly the observed
signature, and it would hit **every** dimension at once, which matches the brief asserting *all three*
dimensions are empty simultaneously.

**Next step (BE), precise:** log the `instrument` argument at `build_context` entry and the key set each
tracker holds; compare. Then normalise on one canonical instrument key across trackers and callers.
**Then** add a hard guard: if ≥2 context dimensions come back empty while the corresponding tables have
recent rows, fail the brief loudly instead of publishing a confident "no data" narrative.

**Signal explanation** shares the same `build_context` path (`orchestrator.py` calls it at 7 sites), so
the same emptiness would flatten signal rationales identically. Fix once, verify both.

---

# Part 2 — New defects found by the sweep

| ID | Sev | Finding |
|---|---|---|
| **S01** | ~~HIGH~~ **RESOLVED 2026-07-25** | **Caddy config landmine.** `symbol-agnostic` HEAD (= C:, the sanctioned deploy source) still had `/ws/es*` and `/ws/nq*` **commented out** in `deploy/Caddyfile`; only `/ws/gc*` was routed. The running proxy worked only because it mounted **D:'s** copy, where `1543c4a` enabled all three. **Recreating caddy from C: would have taken ES and NQ completely dark.** ✅ **Fixed by merging `symbol-agnostic` into `main` (`075b626`)** — `main` carries all three handle blocks. Verified live after the redeploy: `/ws/gc`, `/ws/es`, `/ws/nq` each reach the WS server (403 = auth gate) while an unknown route falls through to the SPA (200). |
| **S02** | MED | Embedded woff2 font fails to load on **all 18 routes** (`Loading the font 'data:font/woff2;base64,…' failed`) — the only console error in the entire sweep. Cosmetic but 100% reproducible. |
| **S03** | HIGH → **RE-ROOTED 2026-07-27 (D96)** | **ES and NQ product tiles show `— —` (no price) on every page**, including from the GC pages. GC shows `4056.0`. ~~Downstream of B02.~~ ❌ **NOT downstream of B02** (B02 is refuted). `ProductTile` dashes only when the live tick is absent **and** `SessionCloses` is empty, and `SessionCloses` is built from a **`daily_bars` reply** (`tradingDay.ts:213`). At the sweep both legs were down at once: ES/NQ were inside the 16:15–16:30 ET break (no tick) **and** the deployed backend still lacked the minute-bar aggregation (**S31**'s deployment gap), so the closes fallback returned nothing. **S31 is now fixed, removing the second leg permanently.** A separate live availability defect surfaced while tracing this — ES/NQ unreachable ~4.4 h of a live session, caddy 502s — filed **#111**. ⚠️ The frontend is **not** at fault (bundle resolves per-product `wsPath`; the browser dials correctly). ⚠️ Tiles are **not** confirmed rendering: nothing has dialled ES/NQ since the recreate. |
| **S04** | MED | `0DTE FOCUS` empty on all three: *"no 0DTE chain today / the engine omitted the 0dte bucket this cycle"* — on a Friday with 0DTE listed. |
| **S05** | MED, **ROOT-CAUSED 2026-07-25** | **`news_items` is empty because NOTHING EVER WRITES TO IT.** The writer `news/store.py:60 upsert_news_item` has **zero production callers**: a whole-repo search finds it only in (a) its own definition, (b) `tests/test_news_store.py`, and (c) three planning docs. It is fully implemented (PG/SQLite dialect switch, `ON CONFLICT (natural_key) DO NOTHING`, insert-wins return value for broadcast arbitration) and fully tested, and **never invoked**. So this is not a persistence bug, a permissions bug, or a fetch bug: the shared news store was **designed, built, tested, and never wired up**. The read surfaces in the same module (upcoming ECON_EVENT, headlines) therefore query an empty table forever and return nothing, silently. ⚠ **Fix is feature-wiring, not a patch:** the calendar/news fetch paths must call `upsert_news_item`, and the existing insert-wins return value is what decides which instance broadcasts. Needs a design ruling on fetch ownership first (see S27); do not bolt a write call into one path in isolation. **→ WRITER LANDED `7d501e4` (2026-07-25). S05 REMAINS OPEN.** Ownership ruled as **D25, single-owner fetch, shared read**, split into two phases; this commit is Phase 1 (the writer) only, so `news_items` currently goes from *written by nobody* to *written by all three, read by nobody*. Phase-1 review (`opus-phase-reviewer`) returned **fix-first** and caught the first cut writing `payload={"url": …}`: `_row_to_event` **prefers** `payload` whenever it is a non-empty dict, and every FF event has a `url`, so the fragment always won that branch and every read-back lost `event_name`/`country`/`impact`/both times: rows present, none usable, that is, S05 in disguise. Fixed to the full event dict, plus persist-after-scheduling over a `list()` snapshot (a concurrent `_events.clear()` raised *"deque mutated during iteration"*, which skipped `_schedule_upcoming_checks()` and logged `"Calendar refresh failed"` for a fetch that succeeded), the store's own `econ_event_natural_key()`, and `first_seen_by`. **STILL OPEN, tracked here and in the `_persist_events` docstring:** (1) `KIND_HEADLINE` has no writer anywhere, so `NewsStoreReader.fetch_breaking_news` still returns nothing; (2) insert-only: a later `actual`/`forecast` revision never lands, and a blind `DO UPDATE` would break insert-wins (rowcount is 1 for updates too), though the stable natural key means a later update path heals existing rows; (3) an FF `Tentative`→concrete time revision mints a second row, since `event_time` is part of the identity, and removing it needs a ruling on genuine same-day/same-name repeats (Fed speakers); (4) **Phase 2 not started**: no profile is `news: off`, so nothing reads the table yet. **→ ✅ ALL THREE WRITER GAPS CLOSED 2026-07-25 (`19562e5`).** (2) revisions now land: `_rekey_row` is wrapped in `async with db.begin_nested()` **plus** an `except IntegrityError`, so a losing racer rolls back its savepoint instead of poisoning the outer transaction. (3) the `Tentative`→concrete twin no longer mints a second row: `_persist_events` builds `known_keys` from `events ∪ self._events` and passes `supersedes_natural_key=twin` **only when the twin is not already known**, which is what stops a sibling's row being stolen. (1) headlines still have no writer, genuinely a separate surface, left open. ⚠ **`news_items` is still 0 rows** because the writer is in `7d501e4`/`19562e5` and **neither is deployed yet**; verify it populates after the next rebuild, not before. Phase 2 (switch `news: fetch` instances to READ the shared table) remains open. **→ A FOURTH writer gap, moved here 2026-08-27 out of the `_persist_events` docstring under the comment budget (D429). The identity move that closed (3) handles `sentinel → concrete` ONLY.** A `concrete → concrete` revision, FF genuinely moving a scheduled speech from 12:15 to 13:00, still mints a SECOND row: `_tentative_twin_key` can reconstruct the midnight-ET placeholder and nothing else, because nothing here knows what the previous concrete time was. Both rows then sit in `news_items`, and once the read half flips to `NewsStoreReader` the phantom is served by `get_upcoming`, where `mech_inputs` takes the NEAREST by `minutes_until`, so a stale time can become `calendar_next`. Closing it needs the writer to diff against what it stored last refresh, or against FF's own event id, which is more than a persist call. **Also moved here: why the writer is deliberately correct under BOTH topologies, not just the one it is heading for.** D25 rules single-owner fetch, but Phase 2 has not landed and every instance still writes, so this path must not assume one writer. That is what the store's coalescing merge buys: three instances writing the same row converge on the same content instead of racing to erase each other, and the only per-instance column, `first_seen_by`, is never rewritten. The return value is "did THIS call insert", which is the insert-wins arbitration the store was designed for, and it is logged at debug because on a healthy day the second and third instances legitimately insert nothing. |
| **S06** | LOW→HIGH | **Three incompatible instrument-key formats across tables:** root (`GC`/`ES`/`NQ`), contract (`GCQ6`/`ESU6`), contract+exchange (`GCQ6:COMEX`). Low as a schema nit, **HIGH as the prime suspect for B22**. |
| **S07** | ~~MED~~ **RESOLVED 2026-07-25** | **GCV6 roll contamination purged — 1,561,209 rows.** Operator-authorised. Two passes were needed because the schemas disagree on identifier form: `public` stores bare `GCV6` (1,561,016 rows over 11 tables, 99.6% of it `bbo_quotes`), while `booksmart_data` stores **exchange-qualified** `GCV6:COMEX` (193 rows — `signal_attempts` 159, `staging_mech_directives` 34). An exact-match `= 'GCV6'` sweep silently misses the latter; this is a concrete instance of **S06** and the reason the first pass looked complete when it was not. Writes had already stopped **07-23 12:45** (when `RITHMIC_CONTRACT_OVERRIDE=GCQ6:COMEX` landed), so no recontamination on purge. `GCM6:COMEX` was **deliberately retained** — its range (05-18→05-26) is the window in which June genuinely *was* front-month, so those are real history, not contamination; GCV6's range (07-19→07-23) matches the premature-roll incident exactly. Two prose mentions survive by design in `market_briefs.content` and `staging_specialist_findings.report` — rewriting an LLM's historical output would falsify the record. |
| **S08** | LOW | `level_reactions.signal_id` is **NULL in 100% of 4,567 rows** — column exists, never populated. |
| **S09** | ~~MED~~ ✅ **RESOLVED 2026-07-25 (`0439b34`)** | **`signal_attempts.outcome = PIPELINE_ERROR` in 1,853 / 6,838 rows (27.1%)**. More than a quarter of all signal attempts die in the pipeline. ~~Uninvestigated.~~ **ROOT CAUSE: the LLM fallback chain had no wall-clock bound.** On 2026-07-20, 39 attempts ran **720.1 to 720.3 s against a 600 s slot**: 3 primary tries + 3 fallbacks × 120 s, with nothing preventing its return. `generate_signal` now stakes **ONE deadline (0.8 × interval)** shared by the macro, micro AND veto chains, refuses to START an attempt with under 15 s left (so the failure is named and persisted instead of a mid-flight cancel), and holds a **120 s tail reserve** for the veto. Uses `asyncio.timeout`, not `wait_for`: production runs 3.11.15, whose `wait_for` returns `fut.result()` when a cancel and a completion land on the same loop turn, and `main.py` cancels the signal task without awaiting it, so `generate_signal` could otherwise have run on through persist and broadcast during shutdown. ⚠ **The two-model council found the first cut created a BLOCKER on the enforce path.** `_veto_signal`'s broad `except` swallowed a budget-starved veto into `None`, byte-identical to a clean PASS, so `veto_fired` computed False, the P1 penalty vanished and the B1 hard block could not fire. Proven at runtime on the same cycle: `emit=false (net 1.50)` → `emit=true (net 3.00)`. GC's veto fired on **6 of 7** directional signals since 07-20, so a slow cycle would have put an un-vetted trade signal on Telegram. A veto that could not RUN is now `VETO_UNAVAILABLE`, not `None`, and hard-blocks on `B0_VETO_UNAVAILABLE`. **This fails closed for EVERY veto failure, not only budget exhaustion**: see D42/D44 and `veto-fails-closed-2026-07-26`. ⚠ **Two corrections to the original framing, both measured:** the 720 s overrun is confined to **2026-07-20** (max latency since 07-21 is 394.9 s), so this was a latent hazard rather than an active fire; and lost slots are **~22.9% raw but only ~2% attributable to overrun**: the rest is whole-process downtime, simultaneous across all three products (108 of NQ's 109 missing boundaries are also missing on ES), which the new instrumentation **cannot** record because `next_due` re-initialises at loop start. **→ THE DERIVATION BEHIND BOTH OF THOSE CORRECTIONS, moved here 2026-08-27 out of `_missed_slot_boundaries`'s docstring under the comment budget (D429), because nothing else in the tree carried it.** Simulated against that helper on a 600 s cadence: ONE 720 s cycle discards **nothing**, the next boundary is simply served 120 s late; SUSTAINED 720 s cycles discard their first boundary only on the **6th** cycle and one per five cycles after that (7 lost over 39); and 1200 s cycles, at or past 2x the interval, discard one per cycle from the second on (9 lost over 10). So loss is a function of ACCUMULATED lag, not of a single overrun, and "one boundary lost per interval of overrun" is the wrong model. The coverage figure was re-measured over 2026-07-20 to 07-24 across GC/ES/NQ with the real per-product `MarketHoursSpec.is_open` evaluated at every boundary and each attempt row attributed to the slot its cycle STARTED in: **2,024 open slots expected, 498 with no attempt row, 22.9% raw**. Decomposed by gap run-length, only **41 of those slots (2.0%)** sit in runs of 1-2, which are the only runs a cycle overrun can produce, since one cycle can lose at most 2 slots. The other ~21% sit in runs of 4 to 100 consecutive slots, and the single 100-slot GC run is the known ~17 h stall. The two-model council's independent pass returned **1,997 / 457 / 22.88% raw and 1.50% short-run**, the same shape, differing only in slot attribution. The cap `_MAX_REPORTED_MISSED_SLOTS = 12` comes off the same data and moved here for the same reason: a single overrun can lose at most `ceil(cycle_latency / interval) - 1` slots, and the largest latency in all 6,688 `signal_attempts` rows is **1,560.5 s = 2.6 slots**, so the overrun-attributable maximum is 2 and 12 leaves 6x headroom. It is capped at all rather than left unbounded because the **17.5 h** in-process stall of 2026-07-22 to 07-23 would otherwise have materialised about **105** boundaries and fired about 105 sequential INSERTs on the live critical path, and a forward NTP step has no bound. |
| **S10** | MED | `uoa_alerts` has **378 duplicate rows across 129 groups** sharing identical `(ts, symbol, signal_type)` — e.g. ids 157/161, both `2026-07-10 10:00:02`, `OG2N6 C10000`, identical headline. Missing dedup key. **↓ DOWNGRADED MED → LOW 2026-07-25 (D35), still open (task #79).** Whole-repo grep shows `uoa_alerts` has **no application reader at all** — written at `main.py:1182`, retention-swept at `:892`, and read only by the offline `signal_lab/.../outcome_calibration.py --stream uoa_alerts`. So the duplicates gate nothing live. Kept open rather than closed because that calibration tool is exactly what would silently mis-measure UOA conviction against inflated counts. **→ ✅ READ-SIDE DEDUP SHIPPED 2026-07-28 (`7c28b28`, D127).** The mechanism was found and it moved the fix: `ts` here is the **poll-cycle stamp**, not a per-alert instant (`UOASnapshotAdapter.process_snapshot` captures one `datetime.now()` and stamps every event of the cycle with it), so same-`ts` rows are the NORM — which is why `UOADetector` carries an `event_seq` on `(ts, symbol, signal_type)` to keep same-instant `uoa_events` distinct. A unique index on that key would therefore have **silently discarded real alerts** on a live write path, and the batch writer's bare `on_conflict_do_nothing()` would have armed it instantly. Deduped instead where the harm lands — in the calibration report — on the full `(ts, symbol, signal_type, severity)` key, which the provider's `symbol:severity` rate limiter makes collision-proof for genuine alerts. The dropped count is **printed**, not swallowed, because the write-side cause is still open: ⚠ **STILL OPEN — why the same alert is persisted twice.** Handler registration and `start()` are both single and idempotent, so it is not a duplicated subscription; isolating it needs a `uoa_alerts` ↔ `uoa_events` comparison, which unblocks when the Docker engine is back (D124). |
| **S11** | LOW | `staging_signals` and `staging_signal_attempts` are **stale since 2026-06-19 (~35 days)** and contain **only `GCQ6:COMEX`** — no ES/NQ rows ever. |
| **S12** | HIGH | **Work-order item 1 still open:** `staging_fusion_panels`, `staging_market_briefs`, `staging_specialist_findings` still have **no product/instrument column** (447 / 438 / 2,835 rows, keyed only by `panel_id`/`cycle_id`). All three products interleave — this is what keeps Specialists untrustworthy. ✅ **Workaround found 2026-07-25 — scoping is recoverable TODAY without the migration:** `staging_mech_directives` carries **both** `panel_id` and `instrument`, so `JOIN ... USING (panel_id)` recovers per-product attribution. This was used to re-derive the M1 per-product degradation table and immediately overturned the blended reading (NQ `options` no_call is an 86% outlier vs 33-44% elsewhere; ES `svi` warmup is 93%). ⚠ **Coverage caveat:** only ~315 of 455 findings have a matching directive row (~69%), so the join is a representative sample, not a substitute for the column. **This raises the value of S12 rather than lowering it** — the blended numbers were actively misleading, and any analysis run against these tables before the column lands MUST either join through `panel_id` or state that it is product-blind. **→ ✅ COLUMN LANDED 2026-07-25** across `8f2d5a4` (add + scope the three readers), `e520390` (backfill pre-relaunch rows as GC by era), `59db8f0` (scope the three staging **read** paths) and `5bcf76e` (a 4th unscoped fusion-panel reader found afterwards). ⚠ **`instrument` is deliberately left NULLABLE with a partial 66–71% backfill** (D26): the remainder have no matching `staging_mech_directives` row and are genuinely unrecoverable, and **a wrong product label is worse than an absent one** for exactly the per-product analysis this column exists to enable. NULL means "not recoverable", not "unknown product". Validated — the new column reproduces the `panel_id`-join numbers exactly (ES svi 92.9%/104 warmup, NQ options 86.0%/88 no_call). A NOT NULL follow-up stays queued under Phase 6. |
| **S13** | MED | **Observe-mode suppression is logged as failure.** 210 `brief_failures` rows of `telegram_send_failed` for ES (102) and NQ (108) are by-design suppressions, not failures — they pollute the failure table and hide GC's 13 real send failures. |
| **S14** | LOW | `monitoring.persist_failed` ×12 in the ES process since restart (`booksmart.monitoring.service`, with `exc_info`). |
| **S15** | CRIT | **No signals for ~2.5 days.** `signals` max `generated_at` = **2026-07-22 04:02**, `signal_events` max = **2026-07-22 13:53**, both **0 rows in the last 24 h** — while `signal_attempts` kept running (288 attempts in 24 h). The pipeline is attempting and never emitting. Pairs with S09. **⛔ PREMISE REFUTED 2026-07-25 — this item's title is wrong and the severity summary already says so; kept for the record, do not work it as written.** The normal emission rate is **0.71%**, and **10 of 15 days had zero signals** (p≈0.30 — not significant), so a 2.5-day gap is unremarkable. The real defects underneath it were **S09** (pipeline aborts, ✅ `0439b34`) and **S42** (a conviction-multiplier key mismatch suppressing every aligned signal by a full point, ✅ `3a3ae26`). Whether emission actually rises is a **Sunday-open measurement**, not an inference — neither fix is deployed yet. |
| **S16** | LOW | `ContextEngine.trade_handler` is accepted and stored but **never read** — dead parameter (and it is the one tracker not passed at the construction site, which makes it look like a wiring bug on inspection). |
| **S17** | MED | **Boot-transient history-plant contention.** Three product processes share one Rithmic HISTORY_PLANT login and collide at startup: 7× `HistoryPlantBusyException rp_code=[13, permission denied]` + 11× `forced_logout` in the first ~12 min (20:16–20:27), then **zero recurrences across 50 min of steady state** — the existing P10.6 retry/backoff (`HistoryPlantClient.cs`, 5/15/30 s + jitter) resolves it within budget. ⚠ **CORRECTION — do NOT simply flip `RITHMIC_HISTORY_SINGLE_OWNER=true` (an earlier revision of this document recommended that; it was wrong).** The flag is **bridge-wide** and disables `LiveBarClient` — the persistent live 1-minute-bar stream — **entirely**, trading a self-healing 12-minute boot hiccup for permanent loss of continuous live bars for all three products. The correct action is the plan's own decision-19 precondition: **confirm the concurrent HISTORY_PLANT session budget with Rithmic first.** |
| **S18** | ~~LOW~~ **RESOLVED 2026-07-25** | `sprint/frontend-v2` was **19 commits behind** `symbol-agnostic`. None touched `frontend/`, so the shipped bundle was unaffected — but S01's Caddyfile divergence lived in exactly this gap. ✅ **Closed by the merge**: `symbol-agnostic` → `main` (`075b626`, pushed); `main` now holds both lines and is **authoritative**. The branch divergence was worse than "19 commits" implied — it was also the root cause of **B05/B19** (see those entries in Part 1). |

**Verified healthy (no action):**
- Login/auth, WS connect, and routing work on all 18 routes — **zero failed requests, zero HTTP ≥400**
  across the entire sweep.
- Live tick ingest is healthy for **all three** instruments: in a 15-minute window, ESU6 1,418 trades,
  NQU6 655, GCQ6 283; newest trade **1.2 s** old at check time. NATS moved 1.22 M messages in 17 min
  with **0 slow consumers**.
- The bridge correctly resolved front months post-restart (GCQ6 / ESU6 / NQU6) and is actively
  subscribing ES option chains (25 expiries).
- **GC volume-profile writer appears FIXED** — work-order item 4 reported degenerate 2-bucket output;
  it now renders a real distribution (POC 4060.0, VA 4044–4072, five populated HVNs). The
  `SNAPSHOT · 2026-07-23` date is **expected**, not stale: VP persists only at session close.
- GC BRIEFS panel renders 50 briefs across sessions.

---

# Part 3 — Answers to direct questions

**B17 — "confirm unusual options activity for ES and NQ is coming from CME options?"**
**No — ES/NQ options analytics come from CBOE index options (SPX / NDX), not CME.** Evidence:
`CBOE_BASE_URL=https://cdn.cboe.com/api/global` in `.env.prod`; the app's own section descriptor reads
*"GC Rithmic live · ES/NQ CBOE 10-min snapshots"*; and ES GEX levels render at SPX magnitudes (7486)
rather than ES futures magnitudes — which is precisely why B16's basis conversion is required.
**Correction — UOA specifically DOES come from CME.** The bridge log settles it explicitly:
```
UOA CME tap wired: ES options-on-futures → shared detector (features.uoa on)
rithmic.subscribe_options_by_underlying underlying=ESU6 exchange=CME  (25 expiries, 2,160 contracts)
seed.uoa_replayed trades=60610 adv_rows=12180
```
So the two surfaces have **different sources**:

| Surface | ES / NQ source |
|---|---|
| **UOA** (unusual options activity) | **CME options-on-futures**, via the Rithmic bridge ✅ |
| **GEX / walls / zero-γ / dealer positioning** | **CBOE index options (SPX / NDX)**, 10-min snapshots |

That split is coherent, but it is exactly why B16 matters: the GEX surface is on index strikes and needs
the index→futures basis conversion, while UOA is already on futures strikes and does not. Any code that
treats "the options source" as one thing for ES/NQ will be wrong for one of them.

**B18 — "Are the signals still supplied by DeepSeek as the signal cards state?"**
**Every LLM call is DeepSeek**, but **signals are not LLM-decided.**
- Providers (`.env.prod`): `AI_DEFAULT/MACRO/MICRO/VETO/BRIEF_PROVIDER = deepseek`; models
  `deepseek-v4-pro` (briefs/macro/micro/veto) and `deepseek-v4-flash` (specialists, concurrency 8).
  Fallbacks: `qwen3.7-plus@alibaba`, and two OpenRouter free models for specialists.
- **But `AI_BRIEF_MODE=mech_shadow`** — the *mechanical* path is canonical; the LLM is the diff
  reference. And `AI_SIGNAL_SHADOW_ENABLED=false`. GC runs `emission_decision: enforce`; ES/NQ `shadow`.

So: **DeepSeek writes the prose (briefs, specialist findings, rationales); the mechanical engine decides
whether a signal fires.** If a signal card states or implies DeepSeek *supplies* the signal, that label
is **misleading and should be corrected** — it describes the pre-`mech_shadow` architecture. I could not
capture a live card to confirm the exact wording (the SIGNALS module is empty on GC and NQ — see S15),
so the label fix is flagged, not yet filed as a defect. Given B22, the prose those models produce is
currently being generated from an empty context anyway.

---

# Part 2b — Container-log sweep (all 8 services, cold start → +20 min)

| ID | Sev | Finding |
|---|---|---|
| **S21** | **CRITICAL** | **DeepSeek account is out of credit.** `AI provider deepseek failed: deepseek API request failed (402): Insufficient Balance` — GC ×32, ES ×2, NQ ×2, across specialists (`volume_profile`, `svi`, `large_trades`, `cumulative_delta`, `probe`) and `Market brief attempt N/6`. Every LLM leg is currently failing. Under `mech_shadow` the mechanical path still produces output, so **this fails silently from the operator's view** — but it means the "brain" diff-reference leg is dead, and the ≥5-session mechanical checkpoint that gates brain retirement **cannot be evaluated** because the brain is not answering. Fallbacks (`qwen3.7-plus@alibaba`, OpenRouter free models) are configured; confirm whether they are actually carrying the load. **✅ THAT CONFIRMATION IS NOW MEASURED (2026-07-26, NQ container, 6-hour window): the fallbacks ARE carrying it.** 43 × `deepseek API request failed (402): Insufficient Balance` in six hours, and every chain that hit the wall recovered — `Signal primary deepseek/deepseek-v4-pro unavailable after 3 attempts. Switching to fallback alibaba/qwen3.7-plus` ×3, each followed by `Signal generated via fallback provider 'alibaba' (qwen3.7-plus) after primary exhausted`; specialists (`svi`, `volume_profile`) fall through to OpenRouter free models the same way. So the 402 is a **cost and latency tax on every call, not an outage** — each request burns 3 primary attempts before failing over. ⚠ The consequence for the mechanical programme is unchanged and is the reason this stays CRITICAL: the diff-reference "brain" leg answers via *substitute* models, so the ≥5-session checkpoint that gates brain retirement is being measured against a different brain than the one it was specified for. |
| **S22** | ✅ **RESOLVED 2026-07-25** — **NOT A WATCHDOG DEFECT** | ~~HIGH~~ Fixed for free by **S23**, no watchdog code touched. `watchdog.py:29` reads `MAX(time) FROM system_metrics WHERE component='heartbeat'`; S23 had stopped every `system_metrics` write at 2026-07-24 17:16:20, so `last_seen` froze at exactly that instant and `stale_seconds` grew forever. The reported 19:16:20 CAT `last_seen` **is** 17:16:20 UTC — the same instant, which is what confirmed the link (and also explains the "two clocks in one line" note: the log timestamps are UTC, `last_seen` renders local). Verified: 0 `dead_man_triggered` since, across multiple 10-minute cycles. Original finding: **Watchdog dead-man switch is permanently latched — re-verified.** `watchdog.dead_man_triggered` has now fired **5 consecutive CRITICALs** (20:16:24, 20:26:25, 20:36:26, 20:46:27, 20:56:28) with `last_seen` **frozen at `19:16:20`** and `stale_seconds` growing exactly +601 s each cycle (10803 → 13207). Throughout that entire 40-minute span **trades were flowing continuously** (GCQ6/ESU6/NQU6 all writing, newest 20:59:59). So its liveness source is provably **not** the live trade stream — it latched at the shutdown instant and never re-armed after recovery. Consequences: (a) the alarm is useless — a genuine outage is indistinguishable from this permanent state; (b) it presumably spams the monitoring topic every 10 min. **Also a timezone inconsistency:** the log's own timestamps are UTC while `last_seen` is rendered in local CAT (`19:16:20` local = `17:16:20` UTC, confirmed by the `stale_seconds` arithmetic) — two clocks in one line. |
| **S23** | ✅ **RESOLVED 2026-07-25** (migration 0024) | ~~MED~~ **ROOT CAUSE OF S22.** `db.pgdata_bytes` hit 9,999,563,799 and the database then crossed 10 GB, overflowing `numeric(14,4)`; because the writer flushes a *batch*, one oversized gauge killed every metric write from 2026-07-24 17:16:20. Widened to `numeric(20,4)` — TimescaleDB rejects `ALTER COLUMN TYPE` on a hypertable with compressed chunks, so the migration decompresses, alters, then recompresses **exactly** the 13 of 14 chunks that were compressed (the newest is the active write chunk and is deliberately left uncompressed). Verified: `pgdata_bytes=10,035,674,135` now persists. Widened rather than clamped because `hypertable_size.bbo_quotes` is already at 7.9e9 and would hit the same wall. Original finding: **`system_metrics` writes fail continuously.** `ERROR: numeric field overflow — a field with precision 14, scale 4 must round to an absolute value less than 10^10` on `INSERT INTO system_metrics`, recurring every ~30 s and unaffected by restart. Timestamps match the app-side `monitoring.persist_failed` errors **to the millisecond** (GC ×7, ES ×4, NQ ×5). Root cause of S14. Fix: widen the column or clamp/validate the metric value. |
| **S24** | ~~MED~~ **RE-READ 2026-07-25 — the queue half is NOT a defect; only the alert threshold is** | ~~Options snapshots are being discarded wholesale.~~ **They are not.** `nats_options_feed.py:509 _enqueue_snapshot` is a deliberate **drop-oldest ring**: on `QueueFull` it discards the OLDEST and inserts the newest. And the consumer keeps only the latest anyway — `engine.py:1170` is `async for chain in self.feed.stream(): self._latest_chain = chain`, with the engine's own docstring stating *"Full pipeline runs every 30 min. Between runs the stream is consumed to keep the connection alive and `_latest_chain` is always up-to-date."* So a stale snapshot has **no consumer**, and `dropped=2000` is the ring policy working exactly as designed, not data loss. Option **trades** ride a separate path (`_on_option_trade`), so they are not affected either. **Raising `maxsize` would make this worse**, not better — a deeper ring just holds staler chains. ⚠ **The one real finding:** `monitoring/service.py:162 _PIPELINE_DURATION_WARN_MS` defaults to **5000 ms** while the pipeline legitimately takes **~27 s** (`gex_ms=14850 + buckets_ms=12494`) — and it runs every **30 min**, **off the event loop** via `asyncio.to_thread`, i.e. a 1.5% duty cycle that costs nothing operationally. A threshold set at 5 s therefore fires on **every single run, forever** (10-min cooldown only caps the spam rate). An alert that is always true trains the operator to ignore the channel — the same disease as S22's 10-minute watchdog spam. **Fix: raise the default to ~30000 ms** (env `OPTIONS_PIPELINE_DURATION_WARN_MS`, so no redeploy needed to retune). Deferred only because `monitoring/service.py` was under concurrent review at the time. **Also refuted:** this is *not* a contributor to B16 (degenerate ES/NQ GEX) or S04 (missing 0DTE bucket) — those consume `_latest_chain`, which is always the freshest snapshot regardless of drops. **→ ✅ RESOLVED 2026-07-25 (`1782f89`)** — the options pipeline duration warning was raised to 30 s, which was the only half of this item that was ever a real defect. **Deployed** (predates the 07-25 07:57 image). |
| **S25** | MED | **Bridge live-bar feed crash-looped 16× on restart** (20:16:30 → 20:27:27) with exponential backoff 0.78 s → 64.6 s, 9× `rithmic.live_bar_forced_logout`, and `HistoryPlantBusyException: live-bar HISTORY_PLANT busy: rp_code=[13, permission denied]` ×7. Stabilised at 20:28:32. Corroborates S17 (`RITHMIC_HISTORY_SINGLE_OWNER=false` with three competing processes). |
| **S26** | MED | **GC options are subscribing GCV6 more than GCQ6** — 8 of 12 `subscribe_options_by_underlying` calls used `underlying=GCV6` (Oct) vs 4 for GCQ6 (Aug), while the futures leg is pinned to GCQ6 by the interim override. Live roll-contamination surface; pairs with S07. **2026-07-25 — now cheaply testable:** with S07's purge done, the GCV6 row count across every identifier column is **exactly zero**, so *any* GCV6 row appearing after the Sunday 18:00 ET reopen is an unambiguous tell that this subscription path is still writing the wrong contract. Re-run the S07 enumeration after the first session — no new code needed. Note the purge does **not** fix S26; it only removes the noise that was masking it. |
| **S27** | MED — **ROOT-CAUSED 2026-07-25** | **Economic-calendar feed is rate-limited:** `Calendar refresh failed — HTTPStatusError: 429 Too Many Requests for https://nfs.faireconomy.media/ff_calendar_thisweek.xml`. **Cause: all three product processes fire the same fetch at the same instant.** `main.py:_register_news_jobs` registers `calendar_daily` with a hardcoded `hour=0, minute=5` for **every** instance whose `news` mode is not `off` — and GC is `broadcast` while ES/NQ are `fetch`, so all three qualify. Three processes, one host IP, one URL, the same minute, every day. `refresh` also swallows the failure whole (`calendar.py:314` `except Exception: logger.exception("Calendar refresh failed")`), so a 429 silently leaves `self._events` stale with no retry and no backoff. **Two independent fixes needed:** (1) stagger or single-owner the fetch — the shared-spine design already intends one writer feeding a shared table that the others read (see S05), so the durable answer is fetch-once-share, not three fetchers; (2) add backoff/retry so a transient 429 does not cost a whole day of calendar data. ⚠ **S05 + S27 are the same underlying gap** — the shared news store exists but nothing writes it, so each instance independently fetches instead of reading shared state. Fix them together, and rule on fetch ownership first. ✅ **RESOLVED 2026-07-25 (`a9b8791`), after review overturned the first attempt.** The initial fix staggered only the daily cron — and review proved with live logs that **the cron was never the culprit**: all three containers booted together at 02:40:01Z, GC/NQ/ES fired within **320 ms**, and the third was rejected. That is the **boot** refresh (`main.py`), which is unstaggered and, because restarts are simultaneous by construction (one `docker compose up`), **recurs on every deploy** — far more often than a daily cron. **Three** fetch sites ultimately needed spacing: boot (0/5/10 s), cron (GC 5 / ES 13 / NQ 21 — step 8 keeps ES off minute 12, owned by `specialist_findings_digest`), and the **per-event actual checks**, which every product schedules (not just the broadcaster) and which re-fetch the same URL at `event_time +10s/+60s/+5min` — 3 simultaneous requests per high-impact release, dozens a week, the largest recurring exposure of the three. Bounded **retry on 429/5xx** was also added to `_fetch_ff_xml`; it is the half that actually *recovers* the observed failure, since spacing alone cannot. Unknown products now derive a slot instead of defaulting onto GC's. 🔑 **Lesson: a plausible mechanism is not the measured one** — the stagger was correct reasoning about the wrong code path, and only the container logs distinguished them. ⚠ **Then the FIX disproved its own premise on deploy (`38c852a`).** With the products already spaced 10 s apart, NQ still got 429 at **+0 s, +5 s AND +30 s** and gave up — so ForexFactory limits **per-IP over a window longer than 35 s**, not per burst. Spacing measured in *seconds* could never have worked, whatever the reasoning said. Final shape: boot spacing **0/120/240 s**, backoff **60 s/300 s**, and the boot fetch **detached** (a 6-minute worst case cannot block startup; the calendar is context, not a trading precondition, and the task is held in a module-level set because asyncio keeps only weak refs and would otherwise collect it mid-flight — a silent failure). ✅ **VERIFIED LIVE 2026-07-25:** all three products refreshed at **05:54:10 / 05:56:10 / 05:58:10** — exactly 120 s apart, **zero HTTP 429s, zero retries, zero failures**. First time all three have ever fetched successfully; previously the third always failed. (Beware grepping logs for `429`: it matches hex request-ids. The honest counters are `retrying in` and `Calendar refresh failed`.) **Still mitigation, not cure** — three processes independently polling one rate-limited endpoint is the wrong topology; **S05's single owner is the fix**, and the next person should implement that rather than retune these numbers. |
| **S28** | ~~SECURITY~~ ✅ **RESOLVED 2026-07-25** | **Client session JWT appeared in cleartext in Caddy logs** — failed `/ws/*` upgrades logged full request headers including `Sec-Websocket-Protocol: booksmart-auth.<jwt>`. **Fixed via a GLOBAL options-block log filter** (`deploy/Caddyfile`), validated + reloaded live. ⚠ **The first attempt did not work and was caught by review.** A *site-level* `log` filter was tried first; it only creates a named access logger, so the actual leak channel — the **error** logger `http.log.error`, which is what a failed upgrade writes to — fell through to `default` **unfiltered**, as did the unmatched-`Host` access logger. Filtering `default` globally covers all three. **Verified empirically with a positive control** on throwaway `caddy:2.11.4` containers: pre-fix config → token present in `http.log.error` (1 occurrence); post-fix → **0** across both the failed-upgrade and bad-Host scenarios. A site-level `log` was deliberately NOT re-added: access logging is off by default and enabling it would append unboundedly with no rotation on a disk/RAM-constrained host. **Lesson:** "no token in the logs" is not evidence of a fix unless the probe actually forces the log line — the original check passed against a config that was still leaking, because all backends were up and no error line was ever produced. |
| **S29** | MED | Caddy historical: **96× `dial tcp: lookup booksmart-es: i/o timeout`** plus 6× for `booksmart` and 5× `connection refused` on :8765 — the ES WebSocket proxy path was failing repeatedly before this restart. Zero requests logged since restart, so post-restart health of that path is unproven from logs alone. |
| **S30** | LOW | `timescaledb` shows 2 × `WARNING: poor compression ratio detected for chunk "_hyper_1{5,7}_26{6,7}_chunk"` and 3 × autovacuum-worker warnings. |

# Part 2c — `public` schema (market data, 25 tables, 64.7M rows)

| ID | Sev | Finding |
|---|---|---|
| **S31** | HIGH | **`daily_bars` is still 0 rows** — work-order item 2 **not done**. Confirmed live in the app logs: `ws.get_history domain=daily_bars limit=3 rows=0` repeats on every product, every page load. This is the Δ% dash on the product tiles, and it is the reason the ES/NQ tiles render `— —` (S03). **↓ DOWNGRADED HIGH → LOW 2026-07-26 — the table is empty, but the user-visible surface is COVERED, and the "every page load" evidence above is stale.** Three corrections, all measured: **(1) Not a regression.** `maintain_daily_bars` (`backfill/orchestrator.py:264`) is unchanged since the initial commit — three touches since, all incidental market-hours refactors — so no code change could have broken it. Every logged outcome is `backfill.daily_bars_summary rows=0 status=empty` or `backfill.daily_bars_failed status=error error=time_bar_rp_code=14,unknown request`. **The failure is Rithmic REJECTING the daily-bar request, not a persistence bug** — that is where any real fix belongs. (`pg_stat_user_tables` cannot settle whether it was ever populated: it reports 0 lifetime inserts for `trades` too, which holds millions of rows, so the stats have been reset.) **(2) The 1D chart works anyway.** `168265c` added `_aggregate_daily_from_minutes` (`websocket/history_api.py:1077-1098`), which synthesizes dailies from the minute tape whenever the table returns nothing. Called against the RUNNING container 2026-07-26: `limit=3 → 3 rows`, `limit=120 → **102 daily rows**`, newest `2026-07-24 close 4055.2`. The resolver is fine — the frontend sends no `instrument`, so `_resolve_key` returns `f"{root}%"` = `GC%`, matching 170,987 minute bars. **A hypothesis that the fallback was ALSO broken on an instrument-key mismatch (`GCQ6:COMEX%` → 0 rows) was tested and REFUTED** — that key shape is never produced on this path. **(3) 🔑 The `rows=0` log lines predate `168265c` and cannot be dated, because the app log has NO TIMESTAMPS** — every line is bare `{"event": "..."}` (`/d/booksmart-data/logs/booksmart.log`, 9.8 MB). That is a real observability gap in its own right and is why "repeats on every page load" read as current when it was not. ⚠ **Still genuinely open:** the table has no working writer, so anything reading `daily_bars` DIRECTLY (rather than through `get_history`) still gets nothing — check `overlays/keyLevels.ts` PDH/PDL and `tradingDay.ts` `prior_daily_close` before assuming full coverage. |
| **S32** | HIGH — **RE-MEASURED 2026-07-25, ORIGINAL DIAGNOSIS WRONG** | ~~ES specifically fails to resume analytics after a restart.~~ **It is not ES-specific and `svi_metrics` is not affected at all.** Re-measured at 02:20 UTC against the 21:00 UTC (17:00 ET) Friday close, so "healthy" = newest ≈20:5x: `svi_metrics` ES **20:54** / GC **20:59** / NQ **20:48** — **all three healthy**, so the original "ES stuck 17:14" reading did not hold; `hedging_pressure` ES **20:58** ✓ / GC **20:55** ✓ / **NQ 17:03 ✗**; `liquidity_dynamics` GC **20:59** ✓ / NQ **20:44** ✓ / **ES 16:37 ✗**. The real shape is **one broken (product, analytic) pair at a time, on _different_ products** — which points at a race or an intermittently-failing per-subscription init, **not** a deterministic ES defect. The 18:00–19:59 UTC gap in every series is the `wsl --shutdown` recovery (containers down), not a code fault. **Two measurement traps this finding fell into:** (1) `hedging_pressure` runs on `PIPELINE_INTERVAL_SEC = 30*60`, i.e. **2/hour by design** — its low row counts are never evidence of starvation, and at that cadence a short observation window cannot distinguish "stalled" from "not due yet"; the original ES/NQ "stuck 17:0x" readings were partly this, and ES later produced at 20:58. (2) Only **~45 minutes** of live market remained after the 20:16 restart, which is too thin to call a sparse producer dead. **Verification is gated on the Sunday 18:00 ET reopen** — see the M1 entry in `work-inventory.md`. |
| **S33** | MED | **Seven tables show no rows at all after the restart**, all having stopped within seconds of 17:15–17:16: `absorption_events`, `large_trade_alerts`, `large_trade_followthroughs`, `liquidity_regimes`, `svi_alerts`, `sweep_events`, `system_metrics`. **Caveat — these are event-driven**, so 20 quiet minutes late on a Friday can legitimately yield zero. `system_metrics` is separately explained by S23 (every insert errors). The rest need a warm-session re-check before being called broken; flagged because *all* of them stopping together and *none* resuming is a suspicious pattern. |
| **S34** | HIGH | **Order-book depth recording is OFF.** `RECORDER_MBP_ENABLED=false`, and `mbp_snapshots` has just 2,045 rows whose entire lifetime is a single **46-minute window on 2026-07-08**, GC-only, never any ES/NQ row. **This directly blocks B01**: "thickness and brightness aligned to the number of resting orders" requires order-count/MBO data, and `liquidity_dynamics.mbo_add_count / mbo_delete_count / mbo_modify_count` have no live source. Also a plausible contributor to B04 (COB stuck on `UNKNOWN`). **✅ RE-MEASURED 2026-07-26 — unchanged and now 18 days dead:** `mbp_snapshots` is still **2,045 rows, 1 instrument, `2026-07-08 12:21:47Z → 13:07:29Z`** — byte-for-byte the same 46-minute window, no row written since. The UI sprint carried this in as a fresh find (*"`mbp_snapshots` dead 18 days"*); it is **this entry, re-confirmed**, not a new defect. Worth stating explicitly because the recorder flag makes it self-perpetuating: with `RECORDER_MBP_ENABLED=false` there is no writer, so the table will read exactly this way at every future audit and each one will rediscover it. |
| **S35** | MED | **`options_trades.underlying` is an empty string on 6,887 rows** (not NULL) — unscoped options trades that belong to no product. |
| **S36** | MED | **`data_coverage.instrument` mixes three granularities plus a literal `*` wildcard** (966 rows, all `data_type='options_trade'`): root (`GC`/`ES`/`NQ`), contract (`GCQ6`/`ESU6`/`GCV6`), and `*`. The only table that mixes this way — concrete instance of S06 and a hazard for any coverage/gap reconciliation logic. |
| **S37** | LOW | `volume_profile_snapshots` holds only **30 rows total** for all time (GCQ6 19, NQU6 4, ESU6 4, GCV6 3). Consistent with once-per-session-close persistence, but it means VP history is effectively 19 sessions for GC and 4 for ES/NQ — thin for any lookback (`naked_poc_lookback_sessions: 10`). |
| **S38** | LOW | `trades.aggressor_raw` is NULL on **261,052 / 4,462,442 rows (5.9%)**; `uoa_events.source_trade_id` NULL on 9.3%; `absorption_events.detection_method` is single-valued (`ABSORPTION`, all 511 rows) while `sweep_events` uses both `RATIO` and `IMPACT`. |
| **S40** | ~~SECURITY~~ ✅ **RESOLVED 2026-07-25** | **`.env.prod` backups were untracked but NOT gitignored — one `git add -A` from committing live secrets.** `.gitignore` listed the bare name `.env.prod`, which matches only that exact path; every backup produced by editing it (`.env.prod.bak`, `.bak2`, `.bak3` — all created during this and prior sessions) fell outside the pattern while containing the **same** live Telegram bot tokens, DB passwords and provider API keys. ✅ **Verified none was ever committed** (`git log --all -- '.env.prod*'` is empty), so no history rewrite is needed. **Fixed** by widening to `.env.prod*` / `.env.staging*` / `.env.bak*`; deliberately NOT `.env*`, which would have swallowed the **tracked** `.env.example`. Re-verified after the change: all three backups ignored, `.env.example` still tracked. **Found by the roster-cleanup agent**, which correctly refused to edit `.gitignore` itself as out of scope and escalated instead. |
| **S44** | ~~MED~~ ✅ **RESOLVED 2026-07-25 (`5bcf76e`)** | **The brief-directive parser accepted ANY `conviction` token silently — so the vocabulary mismatch behind S42 could survive indefinitely without anyone finding out.** The E3 multiplier that consumes `conviction` is keyed `STRONG/MODERATE/WEAK`, but the parser validated nothing, so an out-of-vocabulary token simply scored as the `.get()` default. **This is the failure mode, not the failure** — S42 was a live emission suppression that ran unnoticed precisely because this validation gap absorbed it. The parser now warns on an unrecognised token instead of swallowing it. ⚠ Fixed alongside an unrelated S12 follow-up in the same commit: `blended_follow_through` walked panels product-blind, so an ES lean was resolved by whichever `COHERENT` row came next — GC's included. Verified both directions: the unscoped walk labels `emg-es` **REVERSED** against `coh-gc` where the scoped walk gives **FOLLOWED_THROUGH** against `coh-es`, i.e. **both products are mislabelled at once**. 🔑 The review's prescribed durable fix ("partition by `instrument`") is **WRONG and the docstring now says so** — the stamp is contract-qualified (`GCQ6:COMEX`), so partitioning on it splits across a roll and a `GCM6` lean would never resolve against a `GCQ6` coherent row, destroying the roll-spanning behaviour the root prefix exists to provide. The correct key is the derived **root**, which needs a registry lookup (D40). **Not deployed yet.** |
| **S43** | ~~CRITICAL~~ → ⚪ **RULED NOT A DEFECT 2026-07-26 — read the closing note FIRST; everything before it is built on a withdrawn premise** | **The "last state before market close" feature is broken: 7 of 9 persisted WS replay snapshots froze at the 2026-07-20 relaunch and now serve FIVE-DAY-OLD values as if current.** This is the operator-reported symptom ("it worked after that sprint but I didn't see it again") — **confirmed a real regression, not a misunderstanding of market hours.** Mechanism: `websocket/server.py:628-640` `_buffer_message` keeps a latest-only snapshot per type (`_LATEST_ONLY_TYPES`, 10 types) plus 14 history rings, and `_write_state_file` persists them to `$DATA_ROOT/ws_replay_state.json` so a cold load after a weekend/outage restores the last known state. **Measured live 2026-07-25 in `booksmart-booksmart-1` (GC), file `saved_at` 07-25 07:57 UTC:** only `DELTA` (07-24 20:59) and `SVI` (07-24 20:54) carry Friday's close. `PRICE_TICK`, `OPTIONS_LADDER`, `VOLUME_PROFILE`, `REGIME_UPDATE`, `KILLZONE_UPDATE`, `COB_SNAPSHOT` and `HEDGING_PRESSURE` are ALL pinned at **2026-07-19 23:00-23:05** — the exact relaunch boundary (same timestamp as the S12 NULL-row floor, `2026-07-19 23:00:38`). **Decisive proof it is the ring and not the market:** the DB kept receiving the same data right up to the close — `options_snapshots` fetched_at max **07-24 20:56** vs ring 07-19 23:00; `hedging_pressure` **07-24 20:58** vs ring 07-19 23:00; `trades` **07-24 20:59** vs `PRICE_TICK` ring 07-19 23:05. Data flowed, the ring did not. Additionally **7 of the 14 history rings are entirely EMPTY** (`ABSORPTION`, `LARGE_TRADE`, `LARGE_TRADE_FT`, `SIGNAL_CREATED`, `SIGNAL_UPDATED`, `SWEEP`, `SVI_ALERT`, `REGIME_TRANSITION`, `ECONOMIC_CALENDAR`) while their tables are populated (`large_trade_alerts` 517 GC rows to 07-24 20:55; `uoa_events` 4,180 to 07-24 20:16). ⚠ **This is WORSE than a blank panel**: a weekend cold load renders five-day-old prices, gamma ladder, volume profile and regime as though they were Friday's close, with no staleness marker, while DELTA/SVI beside them really ARE Friday's close — so the surfaces silently disagree with each other. The operator's stated acceptance criterion was explicitly that disconnection be *visible* from the surrounding UI; a mixed fossil/fresh render defeats exactly that. **CORRECTED + WIDENED 2026-07-25 after reading the per-product files (an earlier pass misread the shared `D:/booksmart-data:/app/data` mount and compared GC's file against itself three times — the products DO have distinct paths: GC `/app/data`, ES `/app/data/es`, NQ `/app/data/nq` per `docker-compose.yml:17,51,85`). The corrected reading is WORSE than the original finding: ES's state file (2.9 KB) and NQ's (3.4 KB) contain **only TWO event types each — `DELTA` and `SVI`** — both correctly at Friday's close. They hold no `PRICE_TICK`, `OPTIONS_LADDER`, `VOLUME_PROFILE`, `REGIME_UPDATE`, `KILLZONE_UPDATE`, `COB_SNAPSHOT` or `HEDGING_PRESSURE` AT ALL. GC's 242 KB file is the pre-relaunch single-process artifact: it still carries those 7 as 2026-07-19 fossils only because `_load_state_file` restores them on every boot and nothing ever overwrites those keys. So the true statement is not "GC froze" but **"since the relaunch, only 2 of the 10 snapshot types are buffered on ANY product"** — ES/NQ started clean and prove it without the fossil confound. **Leading hypothesis (NOT yet confirmed):** only indicators computed IN-PROCESS reach the in-proc EventBus that `_on_event` subscribes to. `EVENT_TYPES` (`server.py:107-140`) *does* list `TradeEvent`, `KillzoneUpdate` and `HedgingPressureUpdate`, and the subscription mechanism demonstrably works (DELTA/SVI arrive by it) — so those three are subscribed but never published on the in-proc bus in the shared-spine topology, where market data arrives from the bridge over NATS and is persisted without republication. Separately, `OPTIONS_LADDER`, `VOLUME_PROFILE`, `COB_SNAPSHOT` and `REGIME_UPDATE` have **no event class in `EVENT_TYPES` at all** and must arrive via `broadcast_payload` (`server.py:946`), a different entry point. `_LATEST_ONLY_TYPES` is correct (10 members = the file's 9 + the deliberately-excluded `DEPTH_SNAPSHOT`), so the routing table is not the bug. Next step: confirm the publish side for each of the 7, then fix, then add a staleness marker on the wire so a fossil frame can never render as current. **→ FIX 1 of 3 SHIPPED 2026-07-25 (`fc22469`) — the staleness marker. Fixes 2+3 IN PROGRESS (task #75).** ⚠ **The marker was shipped dated by the FRAME's own data time, not the state file's `saved_at`** (D38): `saved_at` is written by `_write_state_file` from `stop()`, i.e. container SHUTDOWN, structurally decoupled from when the data stopped moving and always the newer of the pair. Measured on the live files, DELTA would have read **11.0 h fresher** than its data and PRICE_TICK **128.9 h** fresher — the tooltip's "no live data since {when}" was literally false in both, erring in the one direction a staleness badge must never err. Every restored frame carries its own `ts`/`timestamp` (9/9 verified) and `normalizeFrame` already coerces both to epoch seconds, so the true age was free on the client; `restoredDataEpoch` takes the **older** of the pair and rejects a zero/negative own epoch so the badge can never date to 1970. ⚠ **The badge NAMES the dead feeds and counts them rather than reading as a transient alarm** (D39), because the original "must never be permanent chrome" claim is false as shipped: `BASE_TOPICS` carries `PRICE_TICK`, `OPTIONS_LADDER` and `KILLZONE_UPDATE` on **every** route and all three have no publisher, so GC shows it through live trading indefinitely. It reverts to transient with no wording change once the publish side lands. **Remaining: (2) republish the dead types — but a type with no data source should be REMOVED from the topic list, not given a fake publisher; (3) age-cap the restored state PER FRAME, NOT a file version bump** — versioning the whole file would discard GC's two legitimately fresh feeds along with the seven fossils. ⛔ **CLOSING NOTE — 2026-07-26: THE PREMISE IS WITHDRAWN. There are no dead publishers. Fixes 2 and 3 are CANCELLED and task #75 closes with no further code.** Every measurement above was taken from `ws_replay_state.json` — and **that file was not being written during the period it was read as evidence of.** The persistence code (`_resolve_replay_state_path` / `_load_state_file` / `_write_state_file`) was introduced by `e9b013f` on `sprint/frontend-v2` and reached production only with the `075b626` merge deploy: `git merge-base --is-ancestor e9b013f a27946b` → **NOT an ancestor** (`a27946b` = the 2026-07-20 relaunch), while `--is-ancestor e9b013f 075b626` → **is**. The relaunch image had no state-file code. The logs confirm it exactly: in `D:/booksmart-data/logs/booksmart.log` the GC process boots **eight** times between 07-20 and 2026-07-24T20:16Z and logs `Loaded WS replay state` on **none** of them, though GC's file was sitting on disk from 07-19; the **first such line in the file's entire history** is 2026-07-24T22:39Z (ES: 2026-07-25T00:46Z) — **1h39m after Friday's 21:00Z close**, so no live frame has ever had the opportunity to be persisted. GC's 07-19 entries are a pre-relaunch fossil, exactly as suspected — but the inference drawn from them was inverted. ES/NQ's `DELTA`+`SVI`-only content is **`ReplaySeeder` output**, not evidence of a starved ring: `backfill/seeder.py:255,263` replays stored trades through the delta and SVI trackers, which publish to the bus at boot — which is also why NQ's lone `SVI_ALERT` is dated mid-session 15:38 and why the "ES/NQ started clean and prove it without the fossil confound" argument fails (they were not clean; they were seeded). **The rings were full and live the whole week.** `_replay_buffer` logs the ring size at each client connect; ES on Friday 2026-07-24 served **518 (03:53Z), 544 (07:56Z), 554 (08:34Z), 517 (08:51Z), 548 (20:36Z)** frames, against a `TRADE` ring `maxlen` of **500** (`websocket/server.py:245`) — so TRADE alone was essentially full of live trades, on the product this entry claimed had never published anything. GC served 756/809/835/1001 over the same window. **What survives:** fix 1 (`fc22469`, the staleness marker) and its D38 per-frame dating are correct and stay — the badge was reporting the fossil honestly, which is exactly its job; `_LATEST_ONLY_TYPES` was already established as correct; and the S43 symptom the operator originally reported is real *as a symptom* — GC does render a 19-Jul tape on a cold load today, and self-corrects at the first live session now that the writer is deployed. **What was never true:** that any publisher was dead, that ES/NQ never published, or that the "leading hypothesis" about in-proc-only EventBus delivery explained anything (an in-container probe published `TradeEvent`/`DeltaUpdate`/`AbsorptionEvent` and `broadcast_payload` successfully on ES; subscriptions install at every boot). ~~**Open step, not a fix:** re-dump all three state files ~5 min after the next Sunday 22:00Z open. If the seven types populate, this is closed for good; if they do not, S43 reopens **on a valid surface** with real evidence.~~ ✅ **THAT STEP RAN — 2026-07-26 22:50Z, ~50 min after the Sunday open. The seven types populate on all three products. S43 IS CLOSED FOR GOOD.** 🔑 **And the re-measure was deliberately NOT taken from the state file**, because `_write_state_file` runs from `stop()`: with the stack up the file still holds its pre-open snapshot regardless of what the ring is doing, so re-dumping it would have repeated the exact measurement error that created this entry. The valid surface is the **live channel** — a client per product, tallying what the server actually sends. Measured (`restored=0` on every one of the seven, i.e. live frames, not restores): `PRICE_TICK` **GC 322 / ES 767 / NQ 278** · `OPTIONS_LADDER` 1 / 2 / — · `VOLUME_PROFILE` 2 / 1 / 2 · `REGIME_UPDATE` 1 / 1 / 2 · `KILLZONE_UPDATE` 2 / 1 / 2 · `COB_SNAPSHOT` 2 / 1 / 3 · `HEDGING_PRESSURE` 1 / 1 / —; **23 / 19 / 19 distinct frame types**. GC's only restored frames were history-ring replay (`LIQUIDITY_MARKER` 113/200, `LEVEL_REACTION` 5/12, `UOA` 2/2) — the ring doing its job. ⚠ **Two traps worth carrying forward:** frames are **msgpack**, not JSON, and the envelope key is **`eventType`** — two probe iterations returned an empty tally before that was established, and an empty tally reads exactly like "no publishers", which is how this entry started. And a first pass reported *"ES — no frames"*: ES was ingesting normally (707 trades in the preceding 10 min, newest 83 s old) and an ES-only re-run captured 1,422 frames across 19 types in 25 s — the tally had keyed sockets on a URL fragment that a query string breaks. **Checking the database before believing the probe is the only reason that did not become a new register entry.** | Full trace and the two rejected follow-ups (a restore TTL; per-type `_buffer_message` counters — both rejected as solving conditions that can no longer recur, D-U6) in `docs/work-inventory-ui-2026-07-26.md` §U1. |
| **S42** | **HIGH** | **The emission scorer's conviction multiplier is keyed on a vocabulary the system never emits, so `conv_mult` is ALWAYS the 0.5 default and every brief-aligned signal loses 1.0 point against a 2.0 emit floor.** `signals/emission.py:110-112,426` defines `conv_mult = {"HIGH": 1.0, "MEDIUM": 0.75, "LOW": 0.5}` and looks it up with `params.conv_mult.get(inputs.brief_conviction or "", 0.5)`. But the system-wide conviction vocabulary is **`{STRONG, MODERATE, WEAK, WAIT}`** — emitted by `ai/mech_directive.py:533-538`, ranked by `signals/repository.py:1004` `_CONVICTION_TIER`, and defined by the `market_macro.md:112-121` tier table. **Verified there is no translation layer:** `brief_conviction` is `parsed_brief.conviction` (`ai/orchestrator.py:1795`), which `signals/bias_tracker.py:337` sets by straight pass-through (`parsed.conviction = conviction.upper()`). The keys therefore never intersect and the `.get()` default fires on **every** cycle. Effect: E3's aligned-brief bonus is permanently `2.0 x 0.5 = 1.0` instead of 2.0 (STRONG) / 1.5 (MODERATE) / 1.0 (WEAK) — so a STRONG brief agreeing with the signal contributes exactly as much as a WEAK one, and every aligned signal sits a full point lower against the `net >= 2.0` EMIT floor. This is a live suppression of emissions and is the most plausible mechanical contributor yet found to **S15**'s 0.71% emission rate. ⚠ **PRE-EXISTING, not introduced by any 2026-07-25 change** — noticed in passing by the B22 council while refuting an unrelated claim, then verified independently. **NOT YET MEASURED:** how many signals scored in the 1.0-2.0 band and would have emitted with the correct multiplier — that is a historical DB query, queued. Fix is one line (rekey to STRONG/MODERATE/WEAK) but it RAISES the emission rate on the live path, so it needs the council gate and a measured before/after, not a quick patch. **→ ✅ FIXED + COUNCIL-REVIEWED 2026-07-25 (`3a3ae26`), shipped with emission volume held FLAT.** The rekey alone would have raised the emission rate on the enforce path with no measurement behind it, so the multiplier fix ships together with a compensating hold — the point of the change is that a STRONG brief should outweigh a WEAK one, **not** that more signals should emit. ✅ **CORRECTED 2026-07-26 — I had this recorded as "band ruling still open with the measurement never taken". BOTH halves were wrong.** The ruling **was** made and **was** measured: `tasks/emission-gates-score-build-sheet.md` revision *"2026-07-25 (S42b, OPERATOR BAND RULING)"* records `floor` **2.0 → 2.5**, approved under §A.4, from an A/B over **248 persisted signals** with the multiplier swapped and nothing else — EMIT **82 → 106 (+29%)**, MEDIUM tier 21 → 43, **24 BLOCK→EMIT flips**; 2.5 holds the historical EMIT count flat at 83. That deliberately decouples "conviction should affect the score" (yes) from "emit 29% more signals" (separate, unasked, and the only outcome evidence on the newly-admitted cohort is n=3: 2 STOP_HIT / 1 TARGET_HIT). `tier_medium` 4.0 and `tier_high` 6.5 are unchanged, so the 4 live GC enforce emissions still re-tier MEDIUM→HIGH at net 6.505 — accepted by the operator. Frontend `EMISSION_FLOOR` (`frontend/src/features/intel/decision.ts:20`) moved in lockstep, with a test pinning the two together that fired when only one moved. ⚠ **Also retracted: my note that "the build sheet carries 4 council-refuted claims."** I could not substantiate it from the sheet, the commit message, or `tasks/council-findings.md` (a WP10-era file). The sheet's own header cites a *different* review — "Opus 4.8 max adversarial review (2 blockers, 4 majors — all fixed 2026-07-13)" — which is most likely what I garbled. **Do not act on the retracted claim; the sheet is well-maintained and its revision log is current.** |
| **S41** | MED | **The econ calendar is US-only by construction, and every non-USD high-impact event is discarded, including ECB rate decisions.** `news/calendar.py:34` sets `COUNTRIES = {"USD"}` and `daily_refresh` filters `ev["country"] in self.COUNTRIES`, so the calendar keeps *only* US events. **Measured on the live feed 2026-07-25** (fetched once, parsed with the app's own `_fetch_ff_xml`): the week's 71 events contain **11 high-impact and 12 USD events with ZERO overlap**: every USD event that week is impact 1 to 2 (largest: "President Trump Speaks"), while the 11 High are CAD ×3, NZD, GBP ×2, AUD ×2 and **EUR ×3, Main Refinancing Rate, Monetary Policy Statement and ECB Press Conference, all 2026-07-23**. So the desk ran through an ECB rate decision with an empty news calendar and no CAUTION line. For **GC especially** this is material: ECB policy moves gold directly, and EUR/USD is the dominant driver of the dollar leg of the gold price. ES/NQ are less exposed but not unexposed. ⚠ **This is a DESIGN GAP, not a regression**: the filter has always been US-only and is behaving exactly as written; nothing broke. It is also **the reason `Calendar refreshed: 0 high-impact events` is correct output** for the week of 07-19, which was otherwise a plausible symptom of a fetch/parse bug (investigated 2026-07-25 and cleared: the feed returns 200, parses to all 71 events, impact and country both correct). Fix shape: widen `COUNTRIES` to at least `{"USD", "EUR"}`, and consider `GBP`/`JPY`/`CNY` for gold, then decide whether non-USD events should carry the same CAUTION weight or a reduced one, since the mech directive's news gate is currently tuned against a US-only stream. Found while verifying S05 Phase 1's deploy. **→ ✅ FIXED 2026-07-25 (`19562e5`).** `COUNTRIES` widened to **`{USD, EUR, GBP, JPY}`**: the four majors whose central-bank decisions move gold and the index futures. ⚠ **A second defect surfaced on the way in and is fixed with it:** Forex Factory emits **identical titles across central banks**: "Monetary Policy Statement", "Press Conference", "Policy Rate" appear verbatim for the Fed, ECB, BoE, and BoJ alike. Widening the filter without carrying `country` would have produced cards the operator cannot attribute, so `_macro_event_card` now renders a `Country` field, the headers no longer hardcode USD, and truncation is explicit (`+N more`). Also note the widening admits the most `Tentative`-heavy category on the feed, which is exactly what makes S05's time-revision handling load-bearing. **Not deployed yet.** **→ ✅ RULED 2026-08-27. The open question this row posed, whether non-USD events should carry the same CAUTION weight or a reduced one, is answered: they carry the SAME weight, and the premise the question rested on does not hold.** That premise was that "the mech directive's news gate is currently tuned against a US-only stream". Checked at `ai/mech_directive.py`: the gate is `minutes_until <= 60 and name is not None`. It never reads `impact`, it carries no threshold, and the 60 holds no US-specific calibration, so a widened stream de-tunes nothing. `calendar_next` also feeds no mechanical rule anywhere: not R1 to R8, not `_select_regime`, not conviction, not `primary_p`. It renders one advisory sentence. A weighting mechanism built to soften one sentence would be machinery with no decision attached to it; and on the merits an ECB or BoJ decision is at least as much of a 60-minute volatility event for gold as a US retail-sales print, so a discount would be wrong even if it were free. **Weight IS applied, at ADMISSION**, which is the only place it can be applied without lying about the data: FF-High only (the `impact >= 3` gate in `daily_refresh`, unchanged), and only these four currencies. Demoting a non-USD event's `impact` instead would corrupt the column against FF, and would fall foul of that same gate. **Why these four and not more.** `USD`: the Fed, CPI, NFP. Gold is priced in dollars and the indices are US. `EUR`: the ECB. EUR is about 58% of the dollar index, so an ECB surprise moves the dollar leg of the gold price directly; this is the measured miss above and the reason the list had to widen at all. `GBP`: the BoE. 12% of DXY, and London (LBMA) is the physical gold market. `JPY`: the BoJ. A policy shift there is one of the few non-US events that reliably moves the whole global rates complex, and gold trades off real yields. **Excluded on purpose.** `CNY`: China is the largest physical gold consumer, but that transmission is slow-moving demand rather than a 60-minute volatility event, and FF's High CNY entries are monthly data prints around 01:00 to 02:00 UTC, so admitting them would raise the CAUTION rate without adding hazard. `CAD`, `AUD`, `NZD`, `CHF`: commodity and funding crosses. They move their own pairs, not COMEX gold or the US indices, on a 60-minute horizon, and they were 6 of the 11 High events in the measured week, so this exclusion is what keeps the widening from doubling the event rate. Moved here out of the `COUNTRIES` comment in `news/calendar.py` under the comment budget (D429). |
| **S39** | HIGH | **S23's blast radius is still open — widening `value` removed the trigger, not the mechanism.** `monitoring/service.py:590-604` `_persist_metrics` adds every point to one session and flushes at exit, catching only at the outer level. So **any** single bad point (a value ≥10^16, a constraint change, a new column) still fails the *entire* batch — including the heartbeat row the dead-man switch reads (`monitoring/watchdog.py:29`) — and does so **silently**, latching the watchdog exactly as on 07-24. That whole chain is what made S22 look like a watchdog defect when it was a metrics-writer defect. **S23 is genuinely fixed; this is the reason it should not be treated as closing the class.** Fix shape: isolate per-point failures (savepoint or per-point try) so one poisoned gauge cannot take the heartbeat down with it. Found by the Phase 0/1 review 2026-07-25; deliberately out of that phase's scope. **→ ✅ RESOLVED 2026-07-25 (`2dc80de`) — one poisoned metric point can no longer take down the batch. Deployed** (predates the 07-25 07:57 image). |
| **S45** | MED — **observability** | **98.9% of the application log is undateable: 92,192 of 93,248 lines carry no timestamp, no level and no logger name.** `core/logging.py:59,71` built both `ProcessorFormatter`s **without `foreign_pre_chain`**, so `shared_processors` (`TimeStamper`, `add_log_level`, `add_logger_name`) was applied *only* to records originating from `structlog.get_logger()`. Measured: `structlog.get_logger` appears in exactly **2 files** (`monitoring/service.py`, `monitoring/watchdog.py`) against **75** using stdlib `logging.getLogger()` — and the live log matches that split precisely, with `"logger": "booksmart.monitoring.service"` on **1,058** lines and every other line rendering as a bare `{"event": "..."}`. Confirmed causal outside the repo: the same formatter built with `foreign_pre_chain=False` emits `{"event": "hello"}`, with it set emits `{"event", "level", "logger", "timestamp"}`. ⚠ **This is not cosmetic — it already produced a wrong severity in this register.** S31 was filed HIGH partly on app-log lines that *appeared* current; they could not be ordered in time, and the behaviour they described had in fact been fixed by `168265c`. Any diagnosis in this document resting on log-line recency rather than a DB query or a container inspection inherits the same weakness. Note also the third-party contribution: APScheduler job lines are the single largest bare-record source, and they are exactly the ones whose timing matters when reconstructing a scheduling incident. **→ ✅ FIXED 2026-07-26** — `foreign_pre_chain=shared_processors` added to both formatters, plus `tests/test_core_logging.py` (3 tests: stdlib record, third-party record, and a guard that the native structlog path keeps its bound context). No consumer breaks: nothing in `src/`, `scripts/` or `frontend/src` parses `booksmart.log`. ⚠ **SCOPE CAVEAT added after phase review — this makes the log DATEABLE, not DIAGNOSABLE.** Exception records from stdlib loggers still serialise as `{"exc_info": ["<class 'ValueError'>", "ValueError('boom')", "<traceback object at 0x...>"]}` with **no traceback text**, because `shared_processors` carries no `format_exc_info`/`ExceptionRenderer` and `keep_exc_info=False` blanks `record.exc_text`. Verified **identical at HEAD**, so this is a pre-existing gap and *not* a regression from the fix — but do not read the entry above as "`booksmart.log` is now good for exception forensics". Console output does render tracebacks (`ConsoleRenderer` handles `exc_info` itself); the file sink does not. Adding `structlog.processors.format_exc_info` to `shared_processors` would close it, and is a separate, small, unmade change. ~~**Not deployed yet.**~~ **✅ DEPLOYED AND VERIFIED LIVE 2026-07-26** — every line read out of all three running product containers now carries `"level"`, `"logger"` and `"timestamp"`, **including the APScheduler records** that were the largest bare-record source and the ones whose timing matters most when reconstructing a scheduling incident. The **S49** entry above exists because the NQ options-poll job could finally be dated against its own writes. |

**Recovery timing note.** ESU6 and NQU6 show *identical* 15-min and 60-min trade counts (i.e. nothing
landed in the 15-to-60-minutes-ago window) while GCQ6 has rows in both — ES/NQ ingest only resumed
~20:25, matching the bridge's live-bar crash-loop that cleared at 20:28:32 (S25). GC recovered first.

# Part 2d — UI sprint sweep (2026-07-26/27)

Found while working `docs/work-inventory-ui-2026-07-26.md` (items U1–U14). Every row below was
re-measured against the **running** stack before being written here, and three of the finds the sprint
carried in turned out to be **existing entries** rather than new defects — those are folded into their
owners (S34, B16, S43) instead of being re-filed under a new number.

| ID | Sev | Finding |
|---|---|---|
| **S46** | HIGH | **GC's replay ring renders a 2026-07-19 fossil on FOUR separate surfaces while the database is current.** This is the surviving *symptom* half of **S43**, whose publisher premise was withdrawn — the ring genuinely does serve the pre-relaunch state file on a GC cold load, and it reaches: (1) the **COB module**, a full order book with no in-module staleness mark, where ES/NQ honestly render *"no book data · market closed"*; (2) the **liquidity tape** — 40 `liquidity_dynamics` markers stamped 07-19 23:05Z arrived on the LIVE channel and rendered as now; (3) the **product switcher tile**, which priced gold at `3998.25 −1.40%` off the restored 07-19 `PRICE_TICK` against Friday's real close of `4055.2` — the only surface that rendered an *invented number* rather than stale rows, on always-visible chrome; (4) the OptionsPage **`SNAP AGE`** field. 🔑 **(4) is the one that proves it is the ring and not the pipeline:** `options_snapshots` for GC was written at **2026-07-26 22:30:18Z** — i.e. minutes before the reading — while the panel showed `SNAP AGE` ≈ 9,980 min (6.9 d). The writer is healthy; the client is reading a restored frame. **Frontend guards shipped (D-U12, D-U14): a live tape or a restored tick older than the current trading day is refused while the market is shut.** Those are guards, not the repair — the ring itself is still wrong, and per S43 it should self-correct at the first live session now that the state-file writer is deployed. **Re-check at the Sunday 22:00Z open together with S43's open step.** |
| **S47** | ~~MED — needs an operator ruling~~ → ✅ **RULED + FIXED 2026-07-27 (`a8b52f0`, D75)** | **No signal pin has been renderable on the chart since 2026-07-13.** `frontend/src/features/chart/useOverlayData.ts:263` skips any signal whose `status === 'INVALIDATED'`, and measured on the live table: **126 INVALIDATED vs 122 ACTIVE**, with the newest ACTIVE row dated **2026-07-13 00:32:25Z** — every signal generated in the 13 days since is invalidated, so the chart's pin layer has been empty that whole time and looks identical to "no signals were ever generated". The Intel board is unaffected (`SignalBoard` has a dedicated INVALIDATED column). ~~❓ **Open question put to the operator, not yet answered: should an invalidated signal still be drawn — hollow, struck through, or dimmed — rather than removed?**~~ ✅ **OPERATOR RULING 2026-07-27: DIMMED.** Shipped the same day: `SignalPinLive` carries `invalidated`, the filter is gone, and `pins.ts` draws the same arrow at the same anchor in the same colour at `globalAlpha` **0.35**, `save()`/`restore()`-bracketed so the engine's shared post-price pass (the D22 seam) is handed `alpha=1` back. The dedup key widened to `ts:price:dir:invalidated` — it had been `ts:price:dir`, which would have swallowed the ACTIVE→INVALIDATED flip, i.e. precisely the transition the ruling exists to make visible. 🔎 **Re-measured when the fix went in and it is worse than the entry says:** across the **last 14 days the table holds ONLY invalidated signals** — ESU6 3, GCQ6 4, **zero** ACTIVE/WAITING/HIT on any product. This was never a cosmetic filter; it was the whole signal overlay. ✅ **Verified live, not only in unit tests:** the invalidated ES LONG at entry 7504.0 (07-27 00:55Z) renders as a 12×11 px cluster of 72 bull-coloured pixels at alpha **89/255 = 0.349**, canvas (1225–1236, 126–136). ⚠ **Trap for the next canvas assertion:** `getImageData` returns **un-premultiplied** RGBA, so a 0.35 bull fill reads back as `(32,138,92)` rather than the token's exact `(31,138,91)` — an exact-RGB scan returns **zero** matching pixels and looks exactly like "the fix never shipped". Group by the alpha channel and match colour loosely. 🔎 **Noticed alongside:** `booksmart_data.signals` holds `ESU6:CME`, `GCM6:COMEX` and `GCQ6:COMEX` rows and **no `NQU6` row has ever existed** — consistent with NQ running observe/shadow, but worth confirming rather than assuming, since ES is in the same mode and does have rows. |
| **S48** | HIGH | **The options snapshot queue is overflowing continuously on all three products, and the magnitudes differ by three orders of magnitude.** Measured over one 6-hour window on a **closed market** (`docker logs --since 6h`, all three product containers): `Options snapshot queue overflow: dropped=N maxsize=100` from `booksmart.options.feeds.nats_options_feed` at **GC 10 · NQ 8,000 · ES 13,000**, ES climbing ~1,000 every ~2 minutes and still rising at the last sample. ⚠ **The drop policy is evict-oldest, so this is load-shedding by design, not a leak** — `_enqueue_snapshot` (`options/feeds/nats_options_feed.py:509-531`) pops one item and retries on `QueueFull`, so the newest snapshot survives. Two reasons it is still filed HIGH: the queue is a **global FIFO, not per-symbol latest-wins**, so what gets evicted is whichever symbol happened to be oldest — a thinly-updated strike can be starved indefinitely while a busy one churns; and a 100-deep queue absorbing 13,000 overflows in six *quiet* hours means the consumer is essentially never caught up, which makes the shedding structural rather than a burst response. **Not diagnosed** — the open question is whether the consumer is too slow or the producer is republishing, and the 1,300× GC/ES spread is the lead. Nothing in Parts 2/2b/2c covers this; the 2b container sweep ran cold-start → +20 min, and the counter only logs at 1/10/100 then every 1,000, so a 20-minute window would have seen at most the first two lines. |
| **S49** | MED | **NQ's options snapshots only ever land inside a ~13:30–20:30 UTC band — every day, without exception — while ES on the same CBOE provider covers the full day.** Measured per day since the relaunch: ES `00:03→23:43` (37–56 rows/day), NQ **first row never earlier than 13:27 and last never later than 20:27** (5–15 rows/day). Friday 2026-07-24 is the sharpest instance: ES 42 rows `00:03→20:56`, GC 32 rows `00:00→20:55`, **NQ 11 rows `13:31→17:02`** — NQ starts 13½ hours into the day and stops four hours before the close. So NQ runs at roughly a **quarter** of ES's snapshot rate, and the ES/NQ options surfaces are **not comparable outside the US cash session**. ⚠ **Not called a defect without the check that settles it:** NDX index options may simply not quote on this feed's global session, in which case the band is correct behaviour and the finding is that nothing on the UI says so. Confirm the CBOE feed's NDX symbol and session configuration before treating it as breakage. Distinct from **S04** (0DTE bucket empty) and from **B16** (basis conversion), both of which assume a snapshot exists. |
| **S50** | ✅ **RESOLVED 2026-07-26 (U7, D-H1)** — recorded for the pattern | **`useOrderflowHistory` was the only history hydrate in the app not gated on the connection.** It fired on mount regardless of WS state, so a cold load raced the socket and the page silently rendered empty — **no error surface, no retry, nothing on screen distinguishing "no data" from "asked too early"**, which is what makes this class invisible. Fixed by moving it onto `onEachConnect`. **The other twelve hydrates were checked and are all gated**, so the class is closed today; it is recorded because the *symptom* (an empty panel) is indistinguishable from a legitimately empty window, and the next hydrate someone adds will look correct in every test that runs after connect. |
| **S51** | — | **Folded, not filed: the ES "NET GEX −618,331,608.5k" reading is B16 quantified, not a separate defect.** The sprint carried it in as a new HIGH ("ES options ladder is false-healthy — three orders of magnitude out"). Measured at source instead of off the strip: newest `options_snapshots.total_gex_oi` is **ES −1.47e10 (spot 7,493.9, provider `cboe`) · NQ −3.29e8 (spot 28,499.4, `cboe`) · GC −2.11e8 (spot 4,088.9, `nats`)**. The spot prices name the cause — ES/NQ carry **SPX/NDX index notional** from CBOE while GC carries futures notional from Rithmic, which is exactly the missing index→futures conversion **B16** already describes. The magnitude gap is the *expected* consequence of the known gap, so it belongs in B16's entry as its measured size, and treating it as a new finding would double-count. **B16 amended below.** |

## Corrections to earlier entries in this document

- **B21 (backfill) — partially retracted.** Backfill does **not** simply fail. Post-restart summaries
  show it ran and succeeded in bulk: `backfill.summary gaps=102 chunks_fetched=102 chunks_failed=0`
  (GC), `gaps=121 / 121 / 0` (ES), `gaps=108 / 108 / 0` (NQ), plus
  `backfill.coverage_reconciled instrument=GCQ6 spans=10`. The `forced_logout` /
  `Unable to connect to the remote server` errors are **transient chunk retries that subsequently
  succeeded**, not terminal failures. **What remains true:** the retries are caused by three processes
  contending for one Rithmic history session (S17/S25), they cost ~9–10 minutes of recovery time
  (`duration_seconds` 522 / 607 / 582), and the operator's requested *automatic* gap backfill on
  recovery therefore **already exists and works** — the real gap is that nothing alerted during the
  3-hour outage (S22) and that recovery is slow and noisy.
- **B17 (ES/NQ UOA source) — corrected, see Part 3.** The bridge log settles it:
  `UOA CME tap wired: ES options-on-futures → shared detector (features.uoa on)`.

# Related open work (not duplicated here)

- **Full mechanical switch (M0–M6)** — operator ruling 2026-07-24, DeepSeek will not be topped up.
  Planned work, **not a defect**: see **`docs/work-inventory.md`** → "CRITICAL PATH — Full mechanical
  pipeline switch". Two findings in *this* document feed it: **B22** is its hard blocker (M1), and
  **B18**'s stale model labels are its cleanup (M6).

- **`docs/work-inventory.md`** — the single source of truth for planned work as of 2026-07-24.
  It **consolidates and replaces** `docs/archive/backend-work-order-2026-07-21.md` and
  `docs/archive/pending-work-inventory-2026-07-23.md` (both now redirect stubs). Re-audit outcome for the six
  former work-order items: item 1 **still open** (S12) *but its prescribed fix was wrong*; item 3
  **still open** (S07) *and ~1.56 M rows, not ~4 k*; item 4 **NOT fixed — reopened and inverted**
  (GC is exact; ES/NQ truncated; the real defect is that the volume profile is not restart-safe for any
  product); item 5 **re-pointed to frontend** (B13); item 6 **backend logic correct**, residual is a
  frontend display choice (B14).
- `docs/gc-roll-volume-crossover-plan-2026-07-23.md` — deferred; interim
  `RITHMIC_CONTRACT_OVERRIDE=GCQ6:COMEX` **still applied** in `docker-compose.yml` and must be removed
  when the durable fix lands.
- `first_seen_at` on the liquidity key-level wire — pre-existing backend flag; **blocks B01**.
- Queued frontend sprint: drawing tools (horizontal / vertical / trend lines).
- Queued backend sprint: exhaustion-as-signal, July-8 early-flip logic, WATCH/MUTE conjunction,
  latency instrumentation.

## Security note
The Telegram bot tokens are stored in plaintext in a machine-local memory file and in `.env.prod`.
The memory file itself flags this. If exposure is a concern, rotate via BotFather `/revoke` — and note
that a rotation is a natural moment to also run the `/setname` fix for B20.
