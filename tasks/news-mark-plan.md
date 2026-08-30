# News mark on the time axis + news feed repair — implementation plan

Written 2026-08-30 on Fable 5 (max), for implementation on **Opus 5 at high effort**. The design
was approved in the artifact "The News Mark"
(https://claude.ai/code/artifact/6b1b4c6c-81cd-4590-9b8a-ffba2f1316af); the operator ruled on its
four open decisions and said "ill go with the recommendations". This file is the sole authority for
implementation; where it and the artifact differ, this file wins (the deltas are recorded in
DECIDED below — the artifact's under-candle tether, its dual-time row, and its `slate`/new-CardTone
proposal are all superseded here).

Two parts. **Part A** (primary): the chart mark. **Part B** (severable): repair of the
Cloudflare-403-dead actuals/headlines feed diagnosed in
`docs/news-cloudflare-403-2026-08-30.md`. They are independent; A ships value with B still dark
(marks age to no-print, which is the honest state of the store).

---

## STATUS

- **STATUS:** IN PROGRESS — operator released implementation 2026-08-30, Opus 5 at high.
- **LAST UPDATED:** 2026-08-30, step 0 (planning artifacts committed).
- **DONE:**
  - Diagnosis on disk: `docs/news-cloudflare-403-2026-08-30.md`.
  - Design artifact published and approved (URL above).
  - This plan; operator rulings indexed in `tasks/operator-rulings.md` (destination = this
    file's DECIDED section).
  - `.gitignore:320` negation for the diagnosis doc — already in HEAD before step 0; the peer
    session's path-scoped commit swept it up, so step 0 committed three files, not four.
  - Step 0 commit: **(sha below, filled on commit)**.
- **NEXT:** Phase 0 (section A.2) — nine seam verifications, answers recorded back into this
  block. No file edits in that phase; it is grep and read only.
- **DECIDED:** see the DECIDED section at the bottom (operator rulings + ratified
  recommendations, with attribution per D298).
- **OPEN:** see OPEN at the bottom (3 items; only O1 blocks a *late* phase, nothing blocks the
  start).

Update this block after every step that changes state on disk, and log any subagent dispatch
(report path, commit under review, scope, `ls` of the report path) in NEXT the turn it happens.

---

## Completion criteria and verification (stated before starting, per AGENTS.md)

Part A is complete when every box below is checked with output shown:

- [ ] `PYTHONPATH=src python -m pytest tests -q` green (the editable install points at the
      sibling repo; bare pytest tests the wrong tree).
- [ ] `python -m ruff check --no-cache src scripts tests` clean (`--no-cache` is load-bearing).
- [ ] `cd frontend; npx tsc -b` clean and `npx vitest run` green. **Never `npm run build`** —
      `frontend/dist` is a live caddy bind mount; only `deploy.ps1` may produce a dist.
- [ ] Every behaviour change has a red-first test: failing test committed on its own, then the
      code. Mutation checks listed per phase run, killed, reverted, reported.
- [ ] `opus-phase-reviewer` gate on the whole change set, report written to
      `docs/news-mark-phase-review.md` **before** acting on it, with a `!docs/…` line in
      `.gitignore`. (Phase reviewer, not the council: chart UI + one WS message type is routine
      blast radius.)
- [ ] Manual check on the dev chart (`cd frontend; npm run dev`): marks render in the axis band,
      hover shows card + full-height rule, News toggle in the pins gear hides them.
- [ ] Close: `trace-to-request` pass; `Dnnn` row(s) allocated in `docs/work-inventory.md` (next
      free number, allocated immediately before the edit); this STATUS block final.

Part B has its own criteria in its section (measurement-gated).

Deploy is a separate, operator-gated step: backend changes need the image rebuild
(`scripts/deploy.ps1`, which also ships the frontend via `dist.next`). A classifier refusal of
`deploy.ps1` is a retryable event, not a fact about the command (D288); record attempt counts.

---

## Part A — the news mark

### A.0 Design lock (what to build)

A **tablet** mark (rounded rect, taller than wide) in the time-axis band of the main chart, one
per bar that has news, carrying a currency glyph. It shares the bias mark's interaction grammar:
rest tether ticks up from the mark; on hover the tether extends as a full-height dashed rule and
the marker info card shows the release.

**Geometry** (constants in `frontend/src/features/chart/overlays/pins.ts`, beside the `BIAS_*`
set):

| Const | Value | Meaning |
|---|---|---|
| `NEWS_W` | 11 | tablet width, px |
| `NEWS_H` | 15 | tablet height, px |
| `NEWS_RISE` | 2 | tablet top sits 2 px above the pad boundary; bottom edge aligns with the bias capsule's bottom (news is 2 px taller and protrudes 2 px into the plot — the "pinned to the axis" cue) |
| `NEWS_RADIUS` | 2 | corner radius |
| `NEWS_GLYPH_PX` | 9 | glyph font size |
| `NEWS_HOVER_RULE_ALPHA` | 0.35 | full-height hover rule alpha (same value as `INVALID_ALPHA`, different meaning — keep a separate const) |
| `NEWS_NOPRINT_GRACE_MIN` | 30 | minutes after `ts` before a missing actual renders as no-print (the scrape retry gives up at 20; 30 covers it plus FF lag) |

Bias band placement for reference: bias draws at `top = H - padB + 1`; the tablet's top is
`H - padB + 1 - NEWS_RISE`. When a bias mark and a news mark share a bar, **news draws first,
bias draws over it** (bias is positional/actionable; news is context). Tether reuses the existing
`BIAS_TETHER` (18), `BIAS_DASH` ([1,2]) and `BIAS_TERMINUS` (9) constants by direct reference —
do not duplicate them under news names.

**Color:** everything in `C.mid` (`ChartTokens.mid`, `engine/types.ts` — already present, maps to
the ink-mid token). Never gold (`C.acc` = actionable, ruled for bias and it binds here too). No
per-impact or per-direction color (operator rulings 1–2).

**Three states**, derived on the frontend per draw pass from one `Date.now()` read per frame:

| State | When | Render |
|---|---|---|
| `scheduled` | econ event, no `actual`, `now < ts + grace` | hollow: stroke `C.mid`, fill `C.mid` at 0.25 (the `BIAS_GROUND_ALPHA` value), glyph stroked in `C.mid` |
| `released` | `actual != null` (econ) or any headline | solid: fill `C.mid` at full alpha, glyph knocked out in `C.bg` |
| `noprint` | econ event, no `actual`, past grace | hollow at `globalAlpha = INVALID_ALPHA` (0.35) — "we never saw a print" |

Derivation is a pure exported function so it tests in isolation:

```ts
export type NewsState = 'scheduled' | 'released' | 'noprint';
export function newsStateAt(p: NewsPinLive, nowS: number): NewsState {
  if (p.kind === 'headline' || p.actual != null) return 'released';
  return nowS < p.ts + NEWS_NOPRINT_GRACE_MIN * 60 ? 'scheduled' : 'noprint';
}
```

**Glyphs:** `$` USD, `€` EUR, `£` GBP, `¥` JPY, `!` headline — one named const map. Font per the
overlay precedent (`rollMarker.ts`): `` `${NEWS_GLYPH_PX}px ui-monospace, monospace` ``. These
glyph literals are product output drawn to the canvas — the no-emoji-in-code ruling does not bar
them (same class as the Telegram formatter glyphs), and none of them is an emoji anyway. Keep
them in the one map.

**Time placement:** an event maps to its bar via the same ts→bar-index helper `biasGroups` uses.
A **future** `ts` (payload carries up to +24 h) clamps to the **live (rightmost) bar** and renders
`scheduled` — that is the "CPI in 5 m" cue at the right edge. Past events sit on their own bar.

**Clustering** (unified, mirrors `biasGroups`): all news pins on one visible bar form one
`NewsGroup`; one tablet renders per group. Deterministic lead order: econ before headline, then
earliest `ts`, then `name` lexicographic. The tablet renders the **lead's** state and glyph; a
group of >1 gets a small `×N` count badge at the tablet's top-right (8 px monospace, the
`largeTrades.ts` text precedent).

**Hover:** identity is the group lead's natural `key` through the existing
`hoveredMark.ts` module ref (string; no collision with bias signal codes — different shapes).
While hovered, the tether extends as a full-plot-height dashed rule in `C.mid` at
`NEWS_HOVER_RULE_ALPHA`, drawn **over** the candles — the engine has exactly one post-price draw
pass (D22 seam; a second synced canvas is forbidden), so the artifact mock's under-candle rule is
not buildable and the reduced alpha is the substitute. Same dash/terminus handling as the bias
hover branch — reuse its code shape.

**Hit:** push per group:
`{ x: barX, y: tabletTop + NEWS_H / 2, r: 7.5, hitR: Math.hypot(NEWS_W / 2, NEWS_H / 2) }`
(≈ 9.30 — the 11×15 rect's circumradius; MH9 C7/D468 split: `r` is the drawn/placement radius
`placeCard` gaps off, `hitR` is pick radius). Add `'tablet'` to `MarkShape`
(`overlays/hitIndex.ts`) — the union addition is a deliberate compile error at `CIRCUMRADIUS`
until the entry `tablet: Math.hypot(5.5, 7.5) / 7.5` states what its corners do (the `capsule`
entry is the aspect-dependent precedent). `MarkHit` (`engine/types.ts`) gains
`| { kind: 'news'; mark: NewsGroup }`.

**Card** (`markerCardContent.ts` new `'news'` case; existing `'neutral'` CardTone — no new tone,
no `chart.css` change, no meter, ruled):

- Econ lead: label = event name; rows: `[country] · High`; `Actual X · Fc Y · Prev Z`
  (present-only fields); a surprise row when `parseRelease` can compare actual to forecast
  (wording is OPEN O1 — build behind the recommended arithmetic form, e.g. `above fc +0.1pp`);
  time via `fmtTs` (single time row, same formatter as every other card — the artifact's dual
  `UTC · ET` row is dropped for surface consistency); `scheduled` adds a due line, `noprint`
  adds `no print recorded`.
- Headline lead: title as label; `FF breaking news`; `fmtTs`.
- Group extras: `+N more this bar` plus the other members' names, the bias card's
  `earlier()` pattern.

`parseRelease(actual, forecast)`: parses sign + number + suffix (`%`, `K`, `M`, `B`, `T`, bare);
returns a delta only when both parse **and suffixes match** (`pp` wording for `%`); any parse
failure ⇒ omit the row entirely. This is where "0.2%", "227K", "-0.1%" live; a rate corridor like
"0.50|0.75" must fail closed (no row).

**Gear:** `PinsGear.news: boolean`, default **true** (under the existing `pins` master, itself
default-off — one flip shows news with the rest). `withOverlayDefaults` fills the new key by the
existing `{ ...d.pinsGear, ...partial.pinsGear }` spread (`overlaySettings.ts` — verified), so
**no `OVERLAY_DEFAULTS_REV` bump** and no `OVERLAY_STORE_VERSION` change (D461 coupling
untouched). Popover: one `<Check id="ping-nws" label="News">` row after Bias in the `pinsGear`
case of `OverlayPopover.tsx`. No per-currency filter in v1 (DECIDED 4). News has no list surface,
so no bias-style two-surface coupling comment applies.

### A.1 Data path

**Store → WS → chart.** The mark reads the durable store, not the calendar's in-memory deque, so
any product instance answers identically whether its `features.news` is `broadcast` or `off`,
and a GC chart shows the same marks as NQ's.

**Backend readers** — two module-level async functions in `src/booksmart/news/store.py` beside
the existing reader machinery (reuse `_row_to_event` where it fits):

```python
async def fetch_econ_events_between(start: datetime, end: datetime) -> list[dict]:
    """KIND_ECON_EVENT rows with event_time in [start, end), shaped for the WS payload."""

async def fetch_headlines_between(start: datetime, end: datetime, limit: int = 100) -> list[dict]:
    """KIND_HEADLINE rows, newest first, capped."""
```

**WS message** — one new type, `NEWS_STATE`, an **authoritative snapshot** (replaces wholesale
frontend-side; no incremental merge, no ring dedup, idempotent on reconnect):

```json
{"type": "NEWS_STATE",
 "events":    [{"key": "...", "name": "...", "country": "USD", "ts": 1756226600,
                "actual": "0.2%", "forecast": "0.1%", "previous": "0.1%"}],
 "headlines": [{"key": "https://...", "title": "...", "ts": 1756226000}]}
```

`ts` is epoch seconds UTC (the pins convention). `key` is the store's natural key
(`date|time|COUNTRY|name` econ, URL headline). No `impact` field: the store holds high-impact
only (measured: 9 events for a full 4-currency week) — adding it later is additive.

**Server side** (`src/booksmart/websocket/server.py`):

- `"NEWS_STATE"` into `EVENT_TYPES` and into the **latest-only** handling
  (`_LATEST_ONLY_TYPES` / a `_HISTORY_TYPES` cap of 1 — Phase 0 verifies which mechanism gives
  "ring holds exactly the newest snapshot"). The on-connect replay of the ring then delivers the
  current snapshot to every new client with zero new on-connect code — the sequential-emit
  comment near `_replay_buffer` (`server.py:951` area) covers ordering. If recon shows
  latest-only types are excluded from connect-replay, fall back to an explicit
  `_send_news_on_connect` sibling of `_send_holidays_on_connect` (`server.py:1122`) — same
  gating shape.
- Constructor injection, matching the `calendar:` parameter precedent (`server.py:295`):
  `news_fetch: Callable[[], Awaitable[dict]] | None = None` — a zero-arg callable the server
  polls; `main.py` builds it as a closure over the two store readers with the window
  `[now - 14 d, now + 24 h]` (events) / `[now - 14 d, now]` (headlines), recomputed per call.
- `_news_poll_loop`, started in `start()` and cancelled in `stop()`: every 60 s call
  `news_fetch`, compute a fingerprint = hash of the sorted `(key, ts, actual)` tuples plus
  headline keys, and `broadcast_payload` **only when the fingerprint changed — except the first
  tick, which always broadcasts** (it seeds the ring for connect-replay). 60 s is the accepted
  worst-case mark latency; Telegram remains the fast surface. Polling, not NATS: the store write
  happens in whichever product container runs `broadcast`, the WS servers live in all three, and
  a poll is the smallest cross-container mechanism that is correct. Skip the tick quietly when
  `news_fetch` is None (tests, minimal instances).
- Topic gating: mirror whatever `_topics_allow(websocket, ...)` needs so the frontend actually
  receives the type (Phase 0 item — the frontend may subscribe to an explicit topic list).

**Frontend side:**

- `overlays/data.ts`: `NewsPinLive`, `NewsGroup` (shapes as in A.0/A.1), `news: NewsPinLive[]`
  on `OverlayLiveData` + its create/reset. Not a ring — snapshot replace.
- The WS message switch that `useOverlayData` feeds (Phase 0 locates it — grep
  `MARKET_HOLIDAY|ECONOMIC_CALENDAR` in `frontend/src` for the dispatch seam): on `NEWS_STATE`,
  map events (`kind: 'econ'`) + headlines (`kind: 'headline'`) into `dataRef.current.news`,
  request a redraw. **Deliberately not** in `OVERLAY_DOMAINS` / `applyOverlayHistory` (D383
  rehydrate) — the ring replay re-delivers on reconnect, and persisting a snapshot that the
  server re-sends anyway would only serve stale marks.
- `PinsState` (pins.ts) gains `news: readonly NewsPinLive[]`; `useOverlayData`'s pins-state
  assembly passes `dataRef.current.news`; `gear.news` gates rendering inside `drawNewsPins`.
- `useMarkerInfo.ts:59`:
  `hover(hit.kind === 'bias' ? hit.mark[0].code : hit.kind === 'news' ? hit.mark[0].key : null)`.
  One-line touch to the `hoveredMark.ts` docstring ("bias or news group lead").

**Interim honesty note:** until Part B lands, no econ event ever gets an `actual`, so every econ
mark ages to `noprint` — visually announcing the feed defect. That is correct behaviour, not a
bug to paper over. Recommendation: land B1 close behind Part A if Monday's measurement is green.

### A.2 Phase 0 — verify the seams (cheap, before any edit)

Each is one grep/read; record answers in this STATUS block. Line numbers in this plan are hints —
anchor on identifiers (AGENTS.md drift warning).

1. `ChartTokens.mid` → confirm the token source maps it to the ink-mid CSS var (grep the
   ChartTokens construction site; `mid` exists at `engine/types.ts:68`).
2. Latest-only WS types: how `_LATEST_ONLY_TYPES` interacts with the connect replay ring — does a
   latest-only type replay its newest payload on connect? Decides ring-seed vs explicit
   `_send_news_on_connect` (both shapes specified above).
3. Frontend topic subscription: what the client sends the server for `_topics_allow`, and where
   the WS message-type dispatch that reaches `useOverlayData` lives (grep
   `MARKET_HOLIDAY\|ECONOMIC_CALENDAR\|topics` in `frontend/src`).
4. What already publishes/consumes `ECONOMIC_CALENDAR` (`EVENT_TYPES:162`, history cap 50) — do
   not duplicate an existing snapshot mechanism if one exists; the NEWS_STATE decision stands
   unless recon finds an equivalent snapshot already broadcast.
5. `news_items` columns for the readers (`store.py` model): confirm field names for
   actual/forecast/previous/event_time/payload; confirm `_row_to_event(row, *, now)` reuse fits.
6. `fmtTs` timezone convention (`products/format`) — the card copies it as-is.
7. `pushHit` / `CIRCUMRADIUS` seam: whether draw code passes `hitR` explicitly or the shape map
   computes it — wire `'tablet'` accordingly.
8. Confirm no pre-price draw seam exists (D22): `drawNewsPins` joins the single post-price pass
   like every overlay; nothing new is created.
9. `bd_session` fixture (`tests/conftest.py`) creates every `booksmart_data` table — the store
   reader tests build on it.

### A.3 Phases (each: red test committed first, then code; path-scoped `git commit --only`)

**Phase 1 — store readers** (`src/booksmart/news/store.py`, `tests/` on `bd_session`).
Red: window filtering (in/out boundary rows), kind separation, headline cap + newest-first,
payload shape (key/name/country/ts/actual/forecast/previous). Then implement.
*Mutation checks:* flip a window boundary to inclusive/exclusive — the boundary test must fail;
swap forecast/previous column reads — the shape test must fail.

**Phase 2 — WS NEWS_STATE** (`server.py`, `main.py` wiring, server tests).
Red: first tick broadcasts unconditionally; identical second tick broadcasts nothing (assert
exactly one send); changed `actual` re-broadcasts; new client receives the snapshot on connect
(ring or explicit push per Phase 0.2); `news_fetch=None` server runs clean.
*Mutation checks:* remove the fingerprint gate → the unchanged-tick test fails; remove the
first-tick unconditional → the connect/seed test fails; drop `actual` from the fingerprint tuple
→ the changed-actual test fails.

**Phase 3 — frontend data + gear** (`overlays/data.ts`, message dispatch, `overlaySettings.ts`,
`OverlayPopover.tsx`, their tests).
Red: NEWS_STATE handler replaces `news` wholesale (second snapshot removes vanished keys);
`withOverlayDefaults` fills `news: true` for a stored blob without the key (no rev bump);
popover renders the News row and toggles the store. Then implement. `npx tsc -b` gates the type
additions.
*Mutation check:* make the handler append instead of replace → the vanished-keys test fails.

**Phase 4 — draw pass** (pins.ts: `newsGroups`, `newsStateAt`, `drawNewsPins`, glyph map;
`hitIndex.ts` `'tablet'`; `draw.test.ts` with its existing mock-ctx pattern).
Red: released econ draws solid + bg-knockout glyph; scheduled hollow at 0.25; noprint at
`INVALID_ALPHA`; headline always solid `!`; `gear.news=false` (and pins master off) draws
nothing and pushes no hit; hit pushed with `r: 7.5`, `hitR ≈ 9.30`, `kind: 'news'`, group as
`mark`; two pins one bar → one tablet + `×2` badge + lead per the sort (econ beats headline,
then ts, then name); future ts clamps to the live bar as scheduled; hovered lead key → one
full-height rule at 0.35, non-hovered → rest tether only; state boundary at exactly
`ts + 30*60` (one second either side flips scheduled/noprint).
*Mutation checks:* `NEWS_NOPRINT_GRACE_MIN` 30→20 → boundary test fails; flip the group sort →
lead test fails; swap scheduled/noprint alphas → state-render tests fail; change the `tablet`
circumradius factor → hit-geometry test fails; draw bias before news → the overdraw-order test
fails (assert call order on the mock).

**Phase 5 — hover card** (`engine/types.ts` MarkHit, `useMarkerInfo.ts`, `markerCardContent.ts`,
`parseRelease`, tests).
Red: card content for released econ (rows incl. surprise), scheduled (due line), noprint
(`no print recorded`), headline, group `+N more`; `parseRelease` table: `%`→pp delta, `K/M/B/T`
same-suffix delta, suffix mismatch → no row, unparseable (`0.50|0.75`) → no row, sign handling;
hover identity: news hit sets the lead key, non-bias/non-news hit still clears it.
*Mutation checks:* make `parseRelease` return a delta on suffix mismatch → its test fails;
invert the delta sign → the pp test fails.

**Phase 6 — gate.** Dispatch `opus-phase-reviewer` over the full diff; report to
`docs/news-mark-phase-review.md` (+ `.gitignore` negation) **before** acting on findings. Log
the dispatch in this STATUS block the same turn (report path, reviewed sha, scope, `ls` check).
Fix findings, re-verify the full command set above.

**Phase 7 — deploy (operator-gated).** Backend needs the image rebuild; `scripts/deploy.ps1`
ships backend + frontend together (`dist.next` swap). Nothing here touches `config/`, `skills/`
or `.env.prod`; no live-mount ordering check applies. Classifier refusal = retry and record the
count.

---

## Part B — feed repair (severable; measurement-gated)

Root cause on disk: `docs/news-cloudflare-403-2026-08-30.md`. `www.forexfactory.com` 403s both
HTML paths (`_scrape_event_page` actuals, `fetch_breaking_news` headlines) from the production
container; the XML host `nfs.faireconomy.media` is unaffected.

**B0 — Monday measurement (2026-09-01, ~10 min, before any fix).** Two probes, outputs pasted
into this file:

1. **Does the weekly XML carry `<actual>` for already-released events mid-week?** Fetch
   `FF_XML_URL` after Monday's first releases and dump the raw child nodes of a released event.
   The current parser stores `"actual": None` unconditionally (reads no actual node), and D46
   retired the pre-scrape XML re-fetch as "unconditionally dead… do not re-add without a parser
   change in that method first" — that parser change is exactly Branch A's hook, so the node's
   presence decides everything.
2. **Does TLS-fingerprint impersonation clear the 403?** From inside the container, one
   `curl_cffi` (`impersonate="chrome"`) GET against a calendar event page and `/news`.
   Distinguishes fingerprint-blocking (Branch B viable) from IP-blocking (it is not).

**B1 — Branch A (XML carries actuals; strongly preferred: no new dependency, one host, no
scraping).** Red-first against a captured XML fixture with a populated actual node:
- Parser change in `_fetch_ff_xml` to read actual (and revision, if the node carries it) —
  satisfying D46's clause.
- `_check_single_actual` re-fetches the XML (existing S27 retry semantics) and reads the event's
  actual instead of scraping; retry/give-up cadence (60 s / 5 min / 20 min) unchanged.
- **Delete `_scrape_event_page`** in the same change — superseded path, replace-don't-accumulate;
  nothing else calls it.
- *Mutation check:* parser reading the forecast node into `actual` → a field-discrimination test
  fails.

**B1′ — Branch B (XML lacks actuals, fingerprint-block confirmed).** `curl_cffi` replaces httpx
for the event-page fetch only. New dependency ⇒ `pyproject.toml` + image rebuild (planned, not
discovered at deploy). Keep the scrape parse minimal and delete nothing that still runs.

**B2 — unconditional log fix (either branch).** `_scrape_event_page` (or its successor) stops
swallowing the status (`return None` at `!= 200` logs nothing today), and the
`Actual check timed out … release likely postponed` line stops asserting a cause it cannot see —
it names the last failure (`HTTP 403 from host X`) instead. This is the misattribution trap the
diagnosis documents; a red test pins the log event key/fields.

**B3 — headlines.** If B1′ brought `curl_cffi`, `fetch_breaking_news` rides it and the digest
revives. Under Branch A there is no working headline path — that is OPEN O2 (operator: add
`curl_cffi` for headlines alone, drop the digest, or a different source). Headline chart marks
(Part A) light up whenever this lands; they are structurally complete either way.

**Sequencing recommendation (mine):** Part A now; B0 Monday regardless; B1 immediately after if
green. Independent code paths — no ordering constraint between A and B.

---

## Traps for the implementer (repo-specific, all measured — see AGENTS.md for the full records)

- **Never `npm run build`** — live dist mount. `npx tsc -b` / `npx vitest run` only;
  `deploy.ps1` owns the build.
- **Two sessions, one tree.** Path-scoped staging and `git commit --only -- <paths>` everywhere;
  never `git stash`. A red suite naming files you didn't touch is usually the peer session's
  mutation pass — re-run the named files before reacting.
- **Red-first evidence is the commit.** Failing test committed alone, then the fix;
  `pin-the-defect` mutations after (apply, observe the kill, revert, report).
- **Comment budget** (pre-commit gate): blocks ≤ 3 lines, docstrings ≤ 15, added-diff comment
  share ≤ 50%. Calibrated constants get one line + a pointer to this plan, e.g.
  `# 30min: covers the 20min scrape retry window (tasks/news-mark-plan.md)`.
- **No emoji in code** — the canvas glyph map is product output (allowed; and `$€£¥!` are not
  emoji). Nothing else non-ASCII decorative in `.py`/`.ts`.
- **Commit style:** Chris Beams via the hook — subject ≤ 72, ≤ 50 after the `type(scope):`
  prefix, lowercase after the prefix, no em dash, body wrapped at 72. Prefixes here:
  `feat(news-mark):`, `feat(ws):`, `fix(news):`, `tasks(news-mark):`.
- **`docs/` is gitignored** — every new report there needs its `!docs/…` line.
- **`Dnnn` only in `docs/work-inventory.md`**, allocated immediately before the append.
- **Ruff with `--no-cache`; pytest with `PYTHONPATH=src`.** Both halves are load-bearing.
- **Line numbers in this plan are hints** — grep the identifier.

---

## DECIDED (operator rulings 2026-08-30 + ratified recommendations; attribution per D298 —
a recommendation the operator ratified is still mine)

| # | Decision | Whose |
|---|---|---|
| 1 | No impact/direction colour on news items ("I can see their impact on the chart") | Operator ruling |
| 2 | Neutral colour for all events (all stored events are high-impact, so no severity scale) → `C.mid` everywhere | Operator ruling, ratifying my ink-mid recommendation |
| 3 | No meter row in the card, for now | Operator ruling |
| 4 | Marks = high-impact econ events + breaking news affecting GC/ES/NQ. The operator added "if im not mistaken its just USD" — **that half is mistaken and is corrected, not followed**: S41 has the feed storing USD/EUR/GBP/JPY high-impact, ruled to move gold and the index futures with the same weight, and the store holds exactly that set. Ratified recommendation (mine): all four currencies, one `News` gear toggle, no per-currency filter in v1 | Operator ruling as corrected; scope recommendation mine, ratified |
| 5 | The artifact's design package as specified in A.0 (tablet 11×15, three states, 30-min grace, glyph map, unified clustering, bias tether grammar reuse, default-on gear under the pins master) — "ill go with the recommendations" | Recommendations mine, operator ratified |
| 6 | Hover rule draws **over** candles at 0.35 α — the engine's single post-price pass (D22) makes the artifact's under-candle rule unbuildable without the forbidden second canvas | Mine (coding call, autonomy rule) |
| 7 | Data path = `NEWS_STATE` store-snapshot over WS: latest-only ring + 60 s fingerprint-gated poll; no NATS subject, no incremental events, not in the D383 rehydrate domains | Mine |
| 8 | Payload window `[now−14 d, now+24 h]`; future events clamp to the live bar as `scheduled` | Mine |
| 9 | Card shows one `fmtTs` time row (artifact's dual UTC·ET row dropped for surface consistency) | Mine |
| 10 | Headlines are always `released`; grace applies to econ only | Mine |
| 11 | No `OVERLAY_DEFAULTS_REV` bump — `withOverlayDefaults` gear spread fills the new key | Mine |
| 12 | Plan written on Fable max; implementation on Opus high; no implementation or housekeeping in the planning turn | Operator ruling |

## OPEN

- **O1 — surprise-row wording** (product text a human reads → operator). Recommendation:
  arithmetic form `above fc +0.1pp` / `below fc −0.1pp` / `at fc` — "beat/miss" inverts on
  bad-is-up series (unemployment, claims). Also covers the scheduled due-line copy. Needed
  before Phase 5 closes; the parser and row plumbing build behind it regardless.
- **O2 — headline source under Branch A** (B3): `curl_cffi` for headlines alone, drop the
  digest, or another source. Blocks nothing in Part A.
- **O3 — sequencing** is the operator's call; recommendation in Part B (A now, B0 Monday,
  B1 right after if green).
