# BookSmart — Component Visual Specifications (Spec Transcription)

---

## 1. Date / Time / Killzone (Header Left)

**Display layout:**
```
Monday, 23 March 2026         14:27:03 UTC+2
● London Session Active       London: 12:27
```

- Date: full format `dddd, DD MMMM YYYY` — `--text-primary`
- Time: local user clock, updates every second, monospace — `--text-secondary`
- UTC offset appended to time (e.g. "UTC+2")
- When killzone active: colored pulsing dot + session label + city clock in that session's timezone
- When no killzone active: "No Active Session" in `--text-tertiary`, no dot

**Killzone color and city clock mapping:**

| Session | Killzone names | Dot/label color | City shown |
|---------|---------------|-----------------|------------|
| ASIA | ASIA | `#A78BFA` | Tokyo (JST) |
| LONDON | LON1, LON2, LON3, LON4 | `#60A5FA` | London (GMT/BST) |
| NEW_YORK | NY1, NY2, NY3 | `#34D399` | New York (EST/EDT) |
| NEW_YORK | NY4, NY5, NY6 | `#FBBF24` | New York (EST/EDT) |
| OFF_HOURS | — | — | — |

- Dot pulse animation: opacity 0.6 → 1.0, 2s cycle (active killzone only)
- Hover tooltip on dot/label: killzone name, UTC time range, significance multiplier

---

## 2. Options Hedging Pressure (Header Right)

**Display layout:**
```
Hedging Pressure  0.82  ▲ BULLISH
━━━━━━━━━━━━━━━━━━━━━━━━░░░░░░░░░░░░░
⚠ Strong Hedging Pressure
Γ: 0.87  Put Wall: 3,240  Call Wall: 3,310  Updated: 14:25
```

- Width: ~350px
- Progress bar: horizontal, fills left-to-right to `score` (0.0–1.0)
- Bar color thresholds (solid — not gradient):
  - 0.0–0.4: `--text-tertiary`
  - 0.4–0.7: `--warning`
  - 0.7–1.0: `--critical`
- Direction badge right of score: `▲ BULLISH` (`--bullish`), `▼ BEARISH` (`--bearish`), `— NEUTRAL` (`--text-secondary`)
- Alert text when `score > 0.7`: TriangleAlert icon + "Strong Hedging Pressure" in `--warning`
- Details row: `Γ:` + `Put Wall:` + `Call Wall:` + `Updated:` — all `--text-secondary`, numeric values monospace
- Hover tooltip: full `narrative` string from event

---

## 3. Main Price Chart (Central, top ~75%)

- Continuous line chart plotting price over time from `TradeEvent` stream
- Line: 2px width, color `--text-primary`
- No area fill below the line
- Y-axis right: price levels, monospace, `--text-secondary`, gridlines `--border-subtle`
- X-axis bottom: time labels, `--text-tertiary`
- Crosshair and hover interactions: see §15

**Chart legend strip (top-right corner of chart):**
```
◆ Spoof   ▽ Pulling   △ Stacking   ● Large Buy   ● Large Sell
```
Background `var(--bg-secondary)`, border `1px solid var(--border-subtle)`, `border-radius: 6px`, 11px text.

**Overlay rendering order (bottom to top):**
1. Liquidity heatmap
2. Key level lines
3. Economic calendar vertical lines
4. Absorption bubbles
5. Spoof/Pull/Stack dots
6. Large trade markers

---

## 4. Liquidity Heatmap (Chart Overlay)

- Gradient heatmap rendered behind the price line
- Each band height: 6px (same as Large Trade Marker size)
- Adjacent price levels (within cluster range) are grouped into a single taller band using the cluster's average price as anchor
- Color ramp by intensity: transparent → `rgba(255,140,66,0.15)` → `rgba(255,140,66,0.5)` → `#FF8C42` → `#FFD6A0` → `#FFFFFF`
- High liquidity = warm/bright; low liquidity = transparent

**Key Level Lines:**
- Support: dashed, `--bullish`, 1px
- Resistance: dashed, `--bearish`, 1px
- Contested: dashed, `--warning`, 1px
- Right-edge label: `"3,284.20 (1,240) | persist: 87%"` — 11px monospace, matching line color
- Hover tooltip: `avg_volume`, `persistence_pct`, `zone_width_ticks`, `distance_ticks`
- Lines added/removed dynamically on `NEW_LEVEL` / `LEVEL_REMOVED` events

---

## 5. Absorption Bubbles (Chart Overlay)

- Circular markers at exact `(timestamp, price_level)` coordinates
- Size: sqrt scale, minimum 12px diameter, maximum 40px
- Ask absorption (side=SELL): ring stroke `--bullish`, fill `--bullish` at 15% opacity
- Bid absorption (side=BUY): ring stroke `--bearish`, fill `--bearish` at 15% opacity
- Ring width: 2px
- Hover tooltip: `Volume | Side | Trades | Window ms | Method | Impact`

---

## 6. Spoof / Pull / Stack Dots (Chart Overlay)

- Shape markers at exact `(timestamp, price_level)` coordinates, above all other overlays

| Event type | Shape | Color | Size |
|-----------|-------|-------|------|
| SPOOF | Diamond ◆ | `#F472B6` | 8px |
| PULLING | Down triangle ▽ | `#FB923C` | 8px |
| STACKING | Up triangle △ | `#818CF8` | 8px |

- `at_key_level=true`: add 1px white outline
- Hover tooltip: `TYPE | Side | ΔVol | Before → After | At Key Level: yes/no`

---

## 7. Large Trade Markers (Chart Overlay)

- Circular filled markers placed exactly **on the price line** at `(exchange_timestamp, current_price)` — markers land directly on the price line, not above or below the bar
- **Scaled diameter** proportional to `volume` within the visible window: the min and max trade volumes in view map to a configurable min/max pixel range. Defaults: **10px minimum diameter**, **30px maximum diameter** (both adjustable in Chart Settings, see §15). Use a `sqrt` scale to prevent extreme outliers from dominating.
- **Markers are permanent and immutable** — once placed, a marker NEVER disappears or repaints. Do not remove markers from accumulated state when data updates. Events that have occurred are fixed in history.
- BUY: `--bullish` solid fill; SELL: `--bearish` solid fill
- Opacity: 85%
- Hover tooltip: `BUY/SELL | Size: [volume] | Price: [price] | Time: HH:MM:SS`
- **Shares the same volume threshold as the Large Trade Tracker — always in sync**

---

## 8. Economic Calendar Lines (Chart Overlay)

- Vertical dashed lines at each event's `event_time` x-position

| Impact | Line color | Stroke | Icon at x-axis |
|--------|------------|--------|----------------|
| 3 (high) | `--critical` | 1.5px | Red circle 6px |
| 2 (medium) | `--warning` | 1px | Yellow circle 5px |
| 1 (low) | `--text-tertiary` | 1px | Grey circle 4px |

- Past events: 50% opacity; if `actual` populated, icon gets small checkmark overlay
- Hover tooltip on line or icon:
  ```
  ● Non-Farm Payrolls
  US · 14:30 UTC
  Forecast: 180K   Prev: 151K
  Actual: 195K
  ⏱ in 01:23:45     ← future events only, --warning color, live countdown
  ```

---

## 8b. Holiday Lines (Chart Overlay)

- Vertical dashed lines at each holiday's date x-position (midnight UTC)

| Property | Value |
|----------|-------|
| Line style | Dashed, 1px |
| Line color | `var(--holiday)` |
| Icon | `Pause` (Lucide), 6px diameter |
| Icon position | Centered at x-axis |
| Past holidays | 50% opacity |
| localStorage key | `booksmart:chart:show:holidays` |

**Color token:**

| Token | Dark Mode | Light Mode |
|-------|-----------|------------|
| `--holiday` | `#94A3B8` (slate-400) | `#6B7280` (gray-500) |

**Tooltip format:**

| Line | Content | Style |
|------|---------|-------|
| 1 | `⏸ [Holiday Name]` | `--text-primary`, 13px bold |
| 2 | Type description | `--text-secondary`, 12px |
| 3 | Reason | `--text-tertiary`, 11px |

**Type descriptions:**

| Holiday Type | Tooltip Text |
|--------------|--------------|
| CLOSED | "Markets Closed" |
| EARLY_CLOSE | "Early Close — 13:00 ET" |
| LOW_LIQUIDITY | "Low Liquidity" |

---

## 9. CVD Bar Chart (Sub-chart, below main chart)

- Shares the same time x-axis as the main price chart — pan/zoom must stay synchronized
- Height: ~25% of central view height

**Per timeframe (5m, 10m, 15m, 30m, 1h, 4h): two side-by-side bars**
```
  ┌───┐┌───┐
  │ D ││ R │   D = Delta bar (left), R = Returns bar (right)
  │   ││   │
──┴───┴┴───┴── zero line
   5m
```
- 1px gap between D and R bars within a pair
- 4px gap between timeframe groups
- `border-radius: 2px` on the outer end of each bar (away from zero line)
- Timeframe label centered below both bars, 10px `--text-tertiary`

**Delta bar colors:**
| Condition | Color | Direction |
|-----------|-------|-----------|
| Buy dominant >60% | `--bullish` full opacity | Up |
| Buy dominant 50–60% | `--bullish` 50% opacity | Up |
| Sell dominant >60% | `--bearish` full opacity | Down |
| Sell dominant 50–60% | `--bearish` 50% opacity | Down |

**Returns bar colors:**
| Condition | Dark mode | Light mode | Direction |
|-----------|-----------|------------|-----------|
| returns >+0.05% | `#A78BFA` full | `#7C3AED` full | Up |
| returns 0–+0.05% | `#A78BFA` 50% | `#7C3AED` 50% | Up |
| returns <−0.05% | `#F59E0B` full | `#D97706` full | Down |
| returns −0.05%–0% | `#F59E0B` 50% | `#D97706` 50% | Down |

**Y-axes (dual scale):**
- Left (delta): fixed −100% to +100%, zero at center. Gridlines at ±25%, ±50%, ±75% in `--border-subtle`.
- Right (returns): auto-scales to max(|returns_pct|) across visible timeframes, minimum range ±0.05%
- Zero line: 1px solid `--text-tertiary`, shared

**Percent labels on each bar:**
- Delta bar: shows `dominant_pct` (e.g. "68%"), 10px monospace
- Returns bar: shows `returns_pct` (e.g. "+0.12%"), 10px monospace
- If bar is tall enough to contain the label: label inside bar, `--text-primary`
- If bar is too short: label just outside the bar's outer end, bar's own color

**Top-left corner text:**
`Session CVD: [value]` — monospace, `--bullish` if positive, `--bearish` if negative
`Alignment: [value]` — colored dot (green=ALIGNED_BULLISH, red=ALIGNED_BEARISH, grey=MIXED) + `alignment_score` in parentheses

**Legend (top-right corner):**
`■ Delta (buy/sell)   ■ Returns (violet/amber)`
Split-color swatches. Same style as main chart legend.

**Tooltips:**
- Delta bar hover: `Timeframe | Buy Vol | Sell Vol | Delta | Rate | Bias`
- Returns bar hover: `Timeframe | Returns % | Delta | Bias`

---

## 10. Large Trade Tracker (Sub-panel)

- Fixed at **7 visible rows** at all times
- Row height: ~28px each → body height ~196px
- Newest trade at top
- Keeps last ~50 entries in memory

**Row format:**
```
BUY    48   14:27:03
SELL   35   14:26:58
```
- Side: "BUY" `--bullish` bold 13px, or "SELL" `--bearish` bold 13px
- Volume: monospace `--text-primary` 13px. If volume > 3× threshold: bold 15px
- Time: `HH:MM:SS` monospace `--text-secondary`

**New row behaviour:**
- Slides in from the top, 150ms ease-out
- Brief background highlight: side color at 10% opacity, fades over 1 second

**Auto-scroll:**
- Always scrolls to keep newest trade visible
- If user manually scrolls up: pause auto-scroll + show "↑ New trades" badge at top in `--accent-primary`
- Clicking badge resumes auto-scroll

**Settings (gear icon in panel header):**
- Opens a small popover
- Volume threshold presets: 10, 20, 50, 100 + custom number input
- Changing threshold: updates both this panel's rows AND the Large Trade Markers on the chart simultaneously
- Panel header label updates in real time e.g. "Large Trades (≥20)"

---

## 11. Regime Monitor (Sidebar Panel 1)

Two orthogonal per-timeframe regime axes read straight off the price stream — **Price** (displacement / direction) and **Vol** (range / travel). Replaces the retired Buy/Sell Program gauge. Data: `RegimeUpdate` (data-contracts.md).

**Display layout:**
```
Regime Monitor              5m · DRIFT_UP · ELEVATED
TF     Price             Vol
5m     ▲ DRIFT_UP        ● ELEVATED
10m    — BALANCED        ○ QUIET
15m    ▲ TRENDING_UP     ◆ EXPANDED
30m    ▼ DRIFT_DOWN      ○ QUIET
1h     — BALANCED        ● ELEVATED
4h     ▼ TRENDING_DOWN   ◆ EXPANDED
8h     — BALANCED        ○ QUIET
12h    ▲ DRIFT_UP        ● ELEVATED
24h    — BALANCED        ◆ EXPANDED
```

- One row per timeframe rung, fixed order `5m 10m 15m 30m 1h 4h 8h 12h 24h`
- Three columns: TF label (`--text-tertiary`, monospace 11px) · Price cell · Vol cell
- Compact grid, ~22px row height, all values monospace 12px

**Price cell (displacement axis — signed):**

| Label | Glyph | Color |
|-------|-------|-------|
| `TRENDING_UP` | ▲ | `--bullish` full |
| `DRIFT_UP` | ▲ | `--bullish` 55% opacity |
| `BALANCED` | — | `--text-tertiary` |
| `DRIFT_DOWN` | ▼ | `--bearish` 55% opacity |
| `TRENDING_DOWN` | ▼ | `--bearish` full |
| `null` | · | `--text-tertiary` 40% (window unfilled / off-ladder) |

- Glyph left of the label; render the label verbatim (`TRENDING_UP`) — do not abbreviate the direction.

**Vol cell (range axis — unsigned, independent of Price):**

| Label | Glyph | Color |
|-------|-------|-------|
| `QUIET` | ○ | `--text-tertiary` |
| `ELEVATED` | ● | `--warning` |
| `EXPANDED` | ◆ | `--critical` |
| `null` | · | `--text-tertiary` 40% |

- The two axes are independent — a row can read `BALANCED / EXPANDED` (chopping inside a wide range) or `TRENDING_UP / QUIET` (a quiet grind higher).

**Header summary line:**
- Panel header "Regime Monitor" uses `.panel-header` (title left, chevron far right).
- Right of the title: the **shortest non-null** rung's `price_regime · vol_regime` (e.g. `5m · DRIFT_UP · ELEVATED`) in `--text-secondary` — the current fast read. "warming up" before the first update.

**Live updates:**
- On `RegimeUpdate`: re-render the grid in place. Any **cell whose label changed** gets a brief background highlight (Price → active side color; Vol → `--warning`/`--critical`) at 10% opacity, fading over 1 second — identical treatment to the Large Trade Tracker new-row highlight, and likewise a one-shot transition, not a looping animation (§design-system "exactly two animations" still holds).

**Empty state:** before the first `RegimeUpdate`, every row shows `·` placeholders in `--text-tertiary` 40% and the summary reads "warming up".

---

## 12. SVI Monitor (Sidebar Panel 2)

```
SVI Monitor        DRIFT_LONG
Short +0.31  Long +0.18
Persist +0.27  Run 4
Bucket +0.22  Dur 42s  #127
```

- Regime badge uses `--bullish` for LONG regimes, `--bearish` for SHORT regimes, `--warning` for ABSORBING/CHOPPY, and `--info` for NEUTRAL/WARMING_UP.
- Signed pressures are prominent monospace values.
- Positive values use `--bullish`; negative values use `--bearish`.

**Alert badge:**
- Regime transition alert shows `previous_regime → flow_regime`.
- ABSORBING alert uses `--warning`.
- TRENDING_LONG / TRENDING_SHORT alert uses directional color.

**Bucket details:**
- `Bucket: [signed_imbalance]` — `--bullish`/`--bearish`
- `Dur: [X]s` — monospace
- `#[buckets_completed]`

- Hover tooltip (when SVIAlert active): full `message` string

---

## 13. AI Trading Signals (Sidebar Panel 3)

Vertical stack of signal cards, newest at top, panel body scrollable.

**Card layout:**
```
● ACTIVE        LON2
LONG GCM5
Entry: 3,284.20    SL: 3,278.50
TP1: 3,290.00  TP2: 3,296.00
▸ View reasoning
```

- Card style: `var(--bg-elevated)` background, `var(--border-subtle)` border, **`border-radius: 0`**

**Status pill (top-left):**
- ACTIVE: `--bullish` background, white text
- WAITING: `--warning` background, dark text
- INVALIDATED: `--text-tertiary` background, entry price struck through

**Signal type:** "LONG" `--bullish` bold 15px or "SHORT" `--bearish` bold 15px

**Killzone tag:** small pill, `--text-secondary`

**Prices:** monospace `--text-primary`

**Expandable reasoning:** "▸ View reasoning" expands to show `bias_reasoning` in `--text-secondary` italic + `ai_provider` and `ai_model` as small tags below.

**Live updates:**
- On `SignalUpdated` event: brief colored flash on card border
- TARGET_HIT: `Check` icon (Lucide, green) marks the hit target
- STOP_HIT: `X` icon (Lucide, `--bearish`) marks the stop loss
- Do NOT use emoji for these icons

---

## 14. Market Brief (Sidebar Panel 4)

```
Market Brief           12:30 UTC
─────────────────────────────────
Gold holding above 3,284 with
strong bid absorption at 3,278.
NFP in 2h — positioning...
▸ Show more
```

- Panel style: `var(--bg-secondary)` background, **`border-radius: 0`**
- Zero gap between this panel and AI Trading Signals above it
- Header: "Market Brief" bold 14px `--text-primary`, timestamp right-aligned monospace `--text-secondary`
- Body: first 3 lines of brief text, `line-clamp: 3`, 13px `--text-primary`
- Expand toggle: "▸ Show more" / "▾ Show less" in `--accent-primary` 12px
- On new brief: fade old content out and new in over 200ms
- **Render markdown** — use `react-markdown` to render the `content` field. Apply design-system text styles via className props (paragraphs: `--text-primary` 13px, bold: `--text-primary`, inline code: JetBrains Mono). Do not use `rehype-raw`.

---

## 15. Crosshair, Hover Interactions & Chart Settings

### Crosshair

The Lightweight Charts native crosshair is enabled on the main price chart. Both axes use dashed lines.

| Property | Value |
|---|---|
| Vertical line color | `--border-subtle` |
| Horizontal line color | `--border-subtle` |
| Line width | 1px |
| Line style | Dashed (`LWC LineStyle.Dashed`) |
| Price axis label background | `--accent-primary` |
| Price axis label text | `--bg-primary` (white on blue) |
| Time axis label background | `--accent-primary` |
| Time axis label text | `--bg-primary` |
| Crosshair marker on price line | **Hidden** — no data-point dots on the line itself. The crosshair lines are sufficient; showing data-point markers clutters the view. |

Price axis label: cursor y-position price to 2 decimal places, monospace.
Time axis label: `HH:MM:SS`.

### Generic Price/Time Tooltip Card

A floating DOM div (z-index: 8) follows the cursor across the chart area, showing the nearest price snapped to cursor x-position.

**Position:** 12px right + 8px above cursor. Auto-flips left when within 200px of right edge; auto-flips below when within 80px of top edge.

**Style:** Standard elevated surface style (from `design-system.md`): `var(--bg-elevated)` background, `1px solid var(--border-subtle)` border, `border-radius: 8px`, `padding: 8px 12px`, standard shadow.

**Content:**
```
┌──────────────────────────┐
│  2,689.40                │  ← price, --text-primary, monospace 14px bold
│  14:27:03                │  ← time, --text-secondary, monospace 11px
└──────────────────────────┘
```

Hidden when cursor is outside the chart pane. Hidden during pan/zoom drag (subscribe to `subscribeVisibleLogicalRangeChange` to detect drag).

### Overlay Tooltip Priority

When the cursor is over an overlay element, the overlay-specific tooltip replaces the generic price/time card. Priority (highest first):

| Priority | Element | Hit area |
|---|---|---|
| 1 | Large Trade Markers | 14×14px circle |
| 2 | Absorption Bubbles | bubble diameter + 6px |
| 3 | Spoof/Pull/Stack Dots | 18×18px square |
| 4 | Economic Calendar lines | 10px-wide vertical strip |
| 5 | Key Level lines | 8px horizontal hover band |
| 6 | (none) | Generic price/time card |

### Canvas Tooltip Manager

All canvas overlay components register their hit areas with a shared `CanvasTooltipManager`. On `mousemove` over the chart, the manager hit-tests in priority order and shows the first match. On `mouseleave`, it falls back to the generic card.

Registrations are cleared and rebuilt when overlay data changes (do not accumulate stale hit areas).

### Canvas Overlay Coordinate Tracking

**Critical requirement:** All canvas overlays must recompute pixel coordinates on EVERY pan/zoom event. Use `chart.timeScale().subscribeVisibleLogicalRangeChange()` and `chart.subscribeCrosshairMove()` to trigger redraws. Batch redraws with `requestAnimationFrame` to prevent duplicate calls within a single frame.

Coordinate transform:
```ts
const x = chart.timeScale().timeToCoordinate(timestamp)  // → Coordinate | null
const y = series.priceToCoordinate(price)                 // → Coordinate | null
```
Both must be called at render time (not stored from a previous render). If either returns `null`, skip drawing that element.

### Chart Settings

A settings gear icon (`[icon-settings]`) is positioned in the top-right corner of the chart area (adjacent to the legend strip). Clicking opens a popover.

**Large Trade Marker Size:**
- Two number inputs: Minimum diameter (px) and Maximum diameter (px)
- Defaults: **min = 10px**, **max = 30px**
- Changes update all existing and future markers immediately
- Persisted: `booksmart:chart:marker:ltm-min` and `booksmart:chart:marker:ltm-max`

**Marker Visibility Toggles:**

| Marker Type | localStorage key | Default |
|---|---|---|
| Absorption Bubbles | `booksmart:chart:show:absorption` | On |
| Spoof/Pull/Stack Dots | `booksmart:chart:show:dynamics` | On |
| Large Trade Markers | `booksmart:chart:show:ltm` | On |
| Economic Calendar Lines | `booksmart:chart:show:calendar` | On |
| Key Level Lines | `booksmart:chart:show:keylevels` | On |

Toggle switches: `--accent-primary` when on, `--bg-elevated` when off. Settings persist immediately on change.
