# BookSmart — Design System (Spec Transcription)

## Dark Mode Color Tokens (default)
Applied via `data-theme="dark"` on `<html>`.

| Token | Hex | Usage |
|---|---|---|
| `--bg-primary` | `#1A1B1E` | App background |
| `--bg-secondary` | `#232427` | Panel/card backgrounds |
| `--bg-elevated` | `#2C2D31` | Tooltips, dropdowns, raised surfaces |
| `--border-subtle` | `#3A3B40` | Panel borders, dividers |
| `--accent-primary` | `#4A90E2` | Primary interactive elements, focus rings |
| `--accent-hover` | `#6AABFF` | Hover states |
| `--accent-muted` | `#2C5A9E` | Subtle accents, secondary buttons |
| `--text-primary` | `#ECECEC` | Headings, primary body text |
| `--text-secondary` | `#9B9B9B` | Labels, captions, muted text |
| `--text-tertiary` | `#5C5C5C` | Disabled, placeholder text |
| `--bullish` | `#34D399` | Buy side, bullish signals, support lines |
| `--bearish` | `#F87171` | Sell side, bearish signals, resistance lines |
| `--warning` | `#FBBF24` | Warnings, contested levels |
| `--critical` | `#EF4444` | SVI critical, high-impact events |
| `--info` | `#60A5FA` | Informational badges, neutral states |
| `--returns-positive` | `#A78BFA` | Positive returns bars (violet) |
| `--returns-negative` | `#F59E0B` | Negative returns bars (amber) |

## Light Mode Color Tokens
Applied via `data-theme="light"` on `<html>`.

| Token | Hex | Usage |
|---|---|---|
| `--bg-primary` | `#FAFAFA` | App background |
| `--bg-secondary` | `#FFFFFF` | Panel/card backgrounds |
| `--bg-elevated` | `#F0F0F0` | Tooltips, dropdowns, raised surfaces |
| `--border-subtle` | `#E0E0E0` | Panel borders, dividers |
| `--accent-primary` | `#3B7DD8` | Primary interactive elements |
| `--accent-hover` | `#5A9AEE` | Hover states |
| `--accent-muted` | `#A8CCF0` | Subtle accents |
| `--text-primary` | `#1A1A1A` | Headings, primary body text |
| `--text-secondary` | `#6B6B6B` | Labels, captions, muted text |
| `--text-tertiary` | `#A0A0A0` | Disabled, placeholder text |
| `--bullish` | `#16A34A` | Buy side (darker for light bg) |
| `--bearish` | `#DC2626` | Sell side (darker for light bg) |
| `--warning` | `#D97706` | Warnings |
| `--critical` | `#DC2626` | Critical |
| `--info` | `#3B82F6` | Informational |
| `--returns-positive` | `#7C3AED` | Positive returns bars (deeper violet) |
| `--returns-negative` | `#D97706` | Negative returns bars (deeper amber) |

## Colors Used Only in Canvas Rendering (not CSS variables, theme-independent)
- Heatmap color ramp: `rgba(255,140,66,0)` → `rgba(255,140,66,0.15)` → `rgba(255,140,66,0.5)` → `#FF8C42` → `#FFD6A0` → `#FFFFFF`
- Spoof dot: `#F472B6`
- Pulling dot: `#FB923C`
- Stacking dot: `#818CF8`
- Killzone: ASIA `#A78BFA`, LONDON `#60A5FA`, NY1–NY3 `#34D399`, NY4–NY6 `#FBBF24`

## Theme Toggle
- Sun/moon icon, 32×32px, far right of header bar
- Switching is instant — no page reload, no transition
- Mechanism: toggle `data-theme` attribute on `<html>`
- Persisted in `localStorage` key `booksmart:theme`
- Charts must re-render with updated colors on theme change

---

## Typography

### Font Families
- Primary: Inter, system sans-serif fallback
- Monospace: JetBrains Mono or SF Mono, with `font-variant-numeric: tabular-nums`

### Type Scale
| Use | Size | Weight | Tracking |
|-----|------|--------|---------|
| Labels, legends | 10–11px | 400 | normal |
| Body, data values | 13px | 400 | normal |
| Section titles | 15px | 600 | -0.01em |
| Panel headings | 18px | 600 | -0.01em |

---

## Visual Language

### Surface Rules
- All surfaces: flat, opaque, solid colors
- No glassmorphism, no backdrop-filter, no blur, no transparency layering

### Standard Panel Style
```
background: var(--bg-secondary)
border: 1px solid var(--border-subtle)
border-radius: 10px
padding: 16px
```

### Elevated Surface Style (tooltips, dropdowns only)
```
background: var(--bg-elevated)
border: 1px solid var(--border-subtle)
border-radius: 8px
shadow dark mode:  0 1px 3px rgba(0,0,0,0.4)
shadow light mode: 0 1px 3px rgba(0,0,0,0.08)
```
Shadows are ONLY applied to elevated surfaces. Never to flat panels.

### Universal Tooltip Style
```
background: var(--bg-elevated)
border: 1px solid var(--border-subtle)
border-radius: 8px
color: var(--text-primary)
font-size: 12px
padding: 8px 10px
pointer-events: none
```
All tooltips: 100ms hover delay before appearing.

### Transitions
- All interactive state changes (hover, focus, expand/collapse): `150ms ease-out`
- New Market Brief content fade: `200ms`
- Theme switch: instant

### Animations — Exactly Two in the Entire App

**Killzone dot pulse** — active session indicator only:
- Opacity oscillates 0.6 → 1.0, 2-second cycle

**SVI CRITICAL border pulse** — SVI panel border only, when `alert_level = CRITICAL`:
- Border color oscillates between `--critical` at full opacity and 30% opacity, 0.8-second interval

No other animations, pulses, or looping effects anywhere in the app.

---

## Spacing System
Base unit: 4px

| Value | Use |
|-------|-----|
| 8px | Small inner padding |
| 12px | Gap between panels |
| 16px | Standard panel padding |
| 20px | Large inner padding |
| 24px | Section gaps |

---

## Icon System
Use Lucide React for all icons. Never use emoji as UI icons.

Key icons:
- Theme: `Sun` / `Moon`
- Alert: `TriangleAlert`
- Settings: `Settings`
- Brief header: `Newspaper`
- Panel collapse/expand: `ChevronDown` / `ChevronUp`
- Calendar countdown: `Timer`
- Target hit: `Check` (green)
- Stop hit: `X` (bearish color)
- Mobile sidebar: `Menu`
