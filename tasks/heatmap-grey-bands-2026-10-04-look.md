# Heatmap grey bands: the look at the chart

Report started 2026-10-04T14:57:29Z (UTC, pasted from PowerShell).

## STATUS

- STATUS: all five steps done.
- SETTINGS LEFT AS (read twice at the end): Contrast 0.75, Exposure 1.00, Hover info off. NOTE: Contrast was 0.75 when I first opened the panel, not the 1.00 the brief gave as the base, so "put back" meant 0.75. It is not 1.00. I raised it to 1.25 for the contrast look and returned it to 0.75. Exposure and every other setting were not changed (Hover info was ticked for step 3 and unticked again).
- Browser left on: the BookSmart Terminal tab, https://localhost/es/chart, ES, 1M, at the latest bar, zoomed to about 10 hours (axis 12:27 to 22:57). The tab was not closed.
- OPEN: why the heatmap was blank for about 4 seconds after a pan; why coverage differs between 15M and 1M; what the OVERLAYS "Session shading" item (ticked) does to the picture; what the darker rectangle at ES 16:2x is. None was tested, since I was asked to describe, not explain.

Method notes that apply to every step:

- Axis times below are the axis labels (UTC+2, "CAT"). Where I give an hour and minute for an edge, it is the crosshair label shown at the bottom of the chart when I hovered the mouse at that x position.
- The x axis is not linear in clock time. In the ES 1M view, 15:30 to 16:30 took 116 px (about 1.9 px per minute), but 17:14 to 17:58 took only 69 px (about 1.6 px per minute), and 22:15 to 22:31 took 4 px. See the "thin dark line" row below.

## Step 1, the dimmed sections on the ES chart

Framing: ES, 1M, zoomed so the axis runs about 13:01 to 22:58 on 2 Oct (about 1.9 px per minute). Evidence screenshot (full scale): `C:\Users\TATEND~1\AppData\Local\Temp\claude-chrome-screenshots-4mEqwy\screenshot-1791125934762-95.jpg`. Wider first view of ES (axis about 08:23 to 22:58, 1M): `C:\Users\TATEND~1\AppData\Local\Temp\claude-chrome-screenshots-4mEqwy\screenshot-1791125875213-91.jpg`. Close-up crops: `...\screenshot-1791125887854-92.png` (axis about 14:30 to 18:10), `...\screenshot-1791125964133-96.png` (right edge around 22:15).

What the dimmed sections look like: a darker, muted version of the same picture. The coloured rows (red, yellow, green, teal bands) are still visible inside the section and line up with the same rows outside it; only brightness drops. I saw no flat single-colour column in ES Friday.

Vertical sections that are not normal, left to right (ES, Friday):

| Section | Start (hover label) | End (hover label) | Kind |
|---|---|---|---|
| A | 15:30 (x 399) | 16:30 (x 515) | DIMMED |
| B | 17:14 (x 600) | between 17:46 (x 660) and 17:58 (x 669); edge looked to be at about x 664 to 669 | DIMMED |
| C | thin dark vertical line, about 3 px wide, at x 1177 | the axis label jumps across it: 22:13 at x 1173, 22:15 at x 1177, 22:31 at x 1181, 22:36 at x 1190 | not dimmed and not a flat fill: a thin dark line |

Between A and B (axis 16:30 to 17:14, x 515 to 600) the picture is normal brightness. A thin pale-blue vertical line sits at about x 598 just left of B's dark edge.

Prediction table for ES:

| Predicted stretch (axis) | Seen | Kind | Observed start and end (axis) |
|---|---|---|---|
| 15:30 to 16:28 | yes | DIMMED | 15:30 to about 16:30 (A) |
| 17:14 to 17:50 | yes | DIMMED | 17:14 to about 17:50 to 17:58 (B); I could not pin the end to the minute |
| 22:15 to 22:30 | no wide section; a 3 px dark line sits exactly where the label jumps from 22:15 to about 22:30 | thin dark line (no dimmed region of measurable width) | line at 22:15; columns right of it (22:31 to 22:58) look normal |

Controls on ES:

- Axis 18:00 to 22:00 (x about 669 to 1150): normal brightness. No dark sections, and no flat ones. Seen.
- Overnight (axis 08:23 to 14:30, from the wider first view; and 13:01 to 14:30 in this framing): no dark vertical sections. The area left of 14:30 is cooler and bluer, with long horizontal stripes of identical colour spanning many columns (see "Other things that look wrong").

Not in the prediction:

- A visible vertical edge at axis 14:30 (x 285): to the left the picture is cool blue and sparse, to the right it is busier (more colours, more candles with large green and red markers). This is a change of content, not a dim.
- The thin pale-blue line at about x 598 (axis about 17:12).
- The chart's last column ends at about axis 22:58; to the right of it is an empty dark-grey strip about 25 px wide (the area between the last bar and the price scale).

Saved: yes (step 1 findings).

## Step 2, the dimmed sections on the NQ chart and the GC chart

### NQ (1M, axis about 08:20 to 22:58 on 2 Oct)

Evidence screenshot (full scale): `C:\Users\TATEND~1\AppData\Local\Temp\claude-chrome-screenshots-4mEqwy\screenshot-1791126035043-98.jpg`. Crops: `...\screenshot-1791126042604-99.png` (left half, axis 08:20 to about 15:00), `...\screenshot-1791126042605-100.png` (axis 14:00 to about 19:00), `...\screenshot-1791126094267-101.png` (left strip, axis 08:20 to 10:30).

Every dimmed section on NQ keeps the heat pattern: the same horizontal stripes show through, darker. No flat single-colour column was seen on NQ Friday.

| Predicted stretch (axis) | Seen | Kind | Observed start and end (hover label, x position) |
|---|---|---|---|
| 09:59 to 10:19 | yes | DIMMED (clearly dark) | 09:58 (x 186) to 10:21 (x 217) |
| 14:06 to 14:11 | yes | DIMMED, a narrow strip about 10 px wide | 14:06 (x 525) to 14:13 (x 535) |
| 14:30 to 18:00, nearly continuous | yes | DIMMED, one long dark section; I saw no normal-brightness gap inside it at this zoom | 14:30 (x 558) to 18:00 (x 845), sharp right edge at 18:00 |
| 22:15 to 22:30 | a 3 px dark vertical line, no wider section | thin dark line | at x 1191 to 1193; labels read 22:13 at x 1191 and 22:15 at x 1193 (same as ES) |

Inside the 14:30 to 18:00 section the darkness is not one level. Left to right: 14:30 to about 15:34 (x 558 to 645) medium dark; about 15:34 to 16:45 (x 645 to 742) medium dark with faint orange rows visible; 16:45 to 17:23 (x 742 to 794) the darkest, nearly black, with the rows barely visible; 17:23 to 18:00 (x 794 to 845) a muted dark again. A pale thin vertical line sits at about x 833 to 846 just left of the 18:00 edge.

Not in the prediction (NQ):

- A second, lighter dark band from about 09:00 (x 107) to 09:58 (x 186), directly left of the predicted 09:59 to 10:19 band. It has a sharp left edge at x 107 and is visibly darker than the columns left of it (crop `...-101.png`, zoom x 73 to 170).
- Thin blue vertical lines, 1 to 2 px wide, in the overnight stretch (for example at about x 56, 81, and 170 on screen), and a group of thin vertical streaks at about x 395 to 440 in the top quarter of the chart.

Outside the dimmed stretches (axis 08:20 to 14:06 on this view): uneven from column to column. The picture is long horizontal stripes of different lengths with black (empty) rows between them, so the colour in a given row changes abruptly at column boundaries. The 00:00 to 08:20 part is not in this view; see step 4.

### GC (1M, axis about 08:40 to 22:58 on 2 Oct)

Evidence screenshot (full scale): `C:\Users\TATEND~1\AppData\Local\Temp\claude-chrome-screenshots-4mEqwy\screenshot-1791126094269-103.jpg`. Crop of axis 14:30 to 18:00: `...\screenshot-1791126110493-104.png`.

Every dimmed section on GC keeps the heat pattern; none looked like a flat fill.

| Predicted stretch (axis) | Seen | Kind | Observed start and end (hover label, x position) |
|---|---|---|---|
| 14:31 to 14:59 | yes | DIMMED | x 533 (label read as 14:38, small text, so could be 14:31) to about x 577 (15:01 at x 576) |
| 15:02 to 15:09 | yes, as a narrow darker part at about x 580 to 588; the sliver between it and the section above is barely visible | DIMMED | about 15:02 to 15:09; could not tell the gap from the section above clearly |
| 15:32 to 16:41 | yes | DIMMED | 15:31 (x 618) to 16:41 (x 714) |
| 17:17 to 17:50 | yes | DIMMED | 17:16 (x 762) to 17:51 (x 810) |

Between 16:41 and 17:16 (x 714 to 762) the picture looks normal, a little less dark than the sections either side. Right of 17:51 to the end (22:58) normal. Left of 14:31 back to 08:40: no dark sections; the picture is long horizontal stripes with a bright stack of yellow and green bars at about x 173 to 373 in the top fifth (axis about 10:00 to 12:30) that has hard left and right ends.

Not in the prediction (GC):

- No dark line at 22:15 on GC (unlike ES and NQ).
- A short black vertical streak at the very top of the chart at about x 818 to 830 (y 85 to 115), and a thin dark vertical line at about x 241.
- An empty dark-grey strip about 25 px wide right of the last column (x 1233 to 1258). ES has the same strip, and so does NQ.

Saved: yes (step 2 findings).

## Step 3, up close

ES, 1M, zoomed with the "+" button until the axis ran 16:12 to 16:36 on 2 Oct (about 50 px per minute, candles about 35 px wide). Evidence screenshot at full scale: `C:\Users\TATEND~1\AppData\Local\Temp\claude-chrome-screenshots-4mEqwy\screenshot-1791126235165-112.jpg`. Crop of the edge region: `...\screenshot-1791126278607-117.png`. A medium zoom of the whole 14:48 to 18:05 stretch, with both ES dimmed sections and the thin lines between them: `...\screenshot-1791126202235-111.jpg`.

- The edge is sharp. At the 16:28 label (x about 843) the picture steps from dark to bright within one column, with no fade. The dim ends exactly on a column boundary.
- The heat pattern continues across the edge unchanged apart from brightness. The same rows sit at the same heights on both sides (for example the red-maroon block at y 420 to 435 to the left of the edge continues as a red-orange block to the right of it, and the yellow band at y 148 continues). Inside the dimmed part the colours are muted and shifted toward olive and brown, but the rows are the same. I did not see rows that differ inside the dimmed part.
- Inside the dimmed part there is a slightly darker rectangle-looking area with a straight left edge at screen x about 695 and a top edge at y about 372, running to the dim edge at x 843. I could not tell what causes it.
- At the medium zoom (`...-111.jpg`) the ES dimmed sections are 15:30 to 16:30 (x 424 to 732) and 17:14 to about 17:50 (x 975 to 1165), both with straight vertical edges; between them is normal brightness, with a thin dark vertical line at x 957 to 962 and a pale-blue strip at x 962 to 975 just left of the second section.
- The heatmap was missing for several seconds after I dragged the chart to older bars: the area showed a dark background with the "MARKET CLOSED" watermark and candles only, and the heatmap appeared about 4 seconds later with no action from me.

Hover info test (Hover info ticked, then unticked again; read back as unticked):

| Column | Axis time shown on the axis | Hover text, exactly |
|---|---|---|
| Inside the dimmed part (x 760, y 560) | 16:26 | `7793.75  bid 34` |
| Outside the dimmed part (x 1000, y 560) | 16:32 | `7793.75  bid 39` |

Both read the same price row, and the two texts have the same format. Neither says anything about dimming. Evidence: `...\screenshot-1791126269659-114.jpg` (inside) and `...\screenshot-1791126269660-115.jpg` (outside).

When I opened Heatmap settings the first time it read: Show heatmap on, THERMAL, Volume filter off, Hover info off, Contrast 0.75, Exposure 1.00, Light mode off, Hide candles off. Contrast was 0.75, not the 1.00 the brief gave. I did not touch it in this step.

Also seen: the OVERLAYS menu (top right) has "Session shading" ticked. I opened it and closed it with no change. Items listed: Key Levels, Resting orders, Large trades, Liquidity stack/pull markers, GEX walls + zero gamma, Session shading, Event + signal pins, Volume bars. Evidence: `...\screenshot-1791126235173-113.jpg`.

Saved: yes (step 3 findings).

## Step 4. Flat fills and zoom levels

Done on ES only (1M, then 15M), using the "-" button to zoom out. Evidence: ES 1M zoomed out, about 20 hours (1 Oct 16:00 to 2 Oct about 16:00): `C:\Users\TATEND~1\AppData\Local\Temp\claude-chrome-screenshots-4mEqwy\screenshot-1791126320229-119.jpg`, with a crop of its left part `...\screenshot-1791126334637-120.png`. ES 15M, about 22 hours: `...\screenshot-1791126354871-125.jpg`. ES 15M zoomed out to 28 Sep to 2 Oct: `...\screenshot-1791126371791-126.jpg`, with a crop of its heatmap part `...\screenshot-1791126383631-127.png`.

I did not see a flat dark blue-grey column, and I did not see a dark red-maroon flat column, anywhere on ES in any of these views.

| Place | There? | How wide | Colour |
|---|---|---|---|
| (a) Daily break, axis 23:00 to 00:00 | A thin dark vertical line only. At 1M it is about 2 px wide at x 447, and the hover label reads 00:00 there. At 15M it is also about 2 px wide, at x 446. | 2 px | dark, nearly black, with the heat pattern showing on both sides; not a flat fill as far as I could see |
| (a2) The 22:15 to 22:30 halt on ES, seen on the way | At 1M a 2 to 3 px dark line (x 422, label 22:14). At 15M a band about 12 px wide (x 408 to 420) that looks charcoal grey, close to the empty-chart background colour. | 2 to 3 px at 1M, about 12 px at 15M | charcoal grey at 15M; I could not tell whether this is a flat fill or simply nothing drawn |
| (b) Right of the last bar | Yes, in every product at the latest-bar view | about 25 px (x 1233 to 1258) | the empty-chart dark grey, not blue-grey |
| (c) Far left, zoomed out as far as the chart goes (15M, 28 Sep to 2 Oct) | The heatmap is not drawn at all left of x 1007. The area is the empty dark-grey background with faint lighter vertical session stripes, and the candles, signals, and "MARKET CLOSED" watermark are drawn on it. | the whole left four-fifths of the chart | dark grey, same as the background, not blue-grey |
| (d) Inside a session | Not seen | n/a | n/a |

The heatmap starts with a sharp vertical left edge at x 1007, where the hover label reads 14:45 (the date label to its left is 1 Oct). At that zoom the right edge of the view was about 2 Oct 16:00, not the latest bar. So on ES the heatmap exists from about 1 Oct 14:45 forward, and not before. I did not test whether panning back loads more.

Zoom levels, ES (the dimmed sections keep their edges):

- A few minutes (1M, about 50 px per minute, step 3): one sharp-edged section; edge on a column boundary.
- One session (1M, about 2 to 5 px per minute, step 1): two dimmed sections (15:30 to 16:30, and 17:14 to about 17:50) plus the thin lines; edges at the same clock times as at the closer zoom.
- Several days (1M, about 2.7 days, `...-131.jpg` and crop `...-132.png`): Friday's New York hours show as two to three dark vertical bands about 20 to 40 px wide in total (screen x about 1100 to 1160), with a lighter strip between them; the narrow sections and thin lines have merged into a few dark stripes, and I could not pick out each edge at that zoom. (At 15M zoomed to 22 hours the 15:30 section appears as one dark band, x 1197 to 1258, and the part of Friday's New York hours on screen was too short to say more.)
- Sections do not get wider with zoom in clock time; their width in pixels follows the zoom.

Thursday 1 Oct and Wednesday 30 Sep, ES:

- Thursday 1 Oct: yes. At 1M zoomed out to about 2.7 days (30 Sep 04:41 to 2 Oct 22:58; evidence `...\screenshot-1791126453098-131.jpg`, crop `...\screenshot-1791126476104-132.png`), Thursday's New York hours show dark vertical sections at about x 745 to 860 on screen, so yes, dimmed sections are there too. In the 20-hour 1M view (`...-119.jpg`) the same Thursday hours show as a cluster of about seven narrow dark strips (2 to 6 px each, at x 97 to 165) with the heat pattern visible between them. I did not read the exact clock times of each strip.
- Wednesday 30 Sep: in the 2.7-day 1M view, its New York hours (about x 375 to 490) show NO wide dark band. I saw only thin dark vertical lines at about x 375 and x 484 to 490 there (and at x 100 to 118 and x 280 elsewhere on Tuesday and Wednesday). So Wednesday's New York hours did not show dimmed sections that I could see; I did not zoom closer, so a narrow one could be missed.
- Note on (c) above: the 15M view only had a heatmap from 1 Oct 14:45, while the 1M view had one from 30 Sep 04:41 at least. Heatmap coverage on screen differed between 15M and 1M; I could not tell why.

Thin dark vertical lines at the several-day zoom:

- At 1M (about 20 hours), one at x 422 (hover 22:14, about 2 px) and one at x 447 (hover 00:00, about 2 px). At 15M there are two thin lines near x 1019 and x 1082 (hover 22:15 at x 1082, about 2 to 3 px), and a dark band about 20 px wide at x 1010 to 1030 at the left edge of the heatmap.
- They sit at the 22:15 pause, the 23:00 to 00:00 break, and Thursday's New York hours.
- A group of small black rectangles and dark-blue wedge shapes hangs from the top edge at x 160 to 290 in screenshot `...-119.jpg` (1 Oct, left part).

Saved: yes (step 4 findings).

## Step 5. Contrast, with a restore

IMPORTANT: Contrast was 0.75 when I first opened the panel (step 3), not the 1.00 the brief gave as the base. Putting it back meant returning it to what I found, so I restored it to 0.75, and it is NOT 1.00 now. The slider moves in steps of 0.05 (ten Right-arrow presses took it from 0.75 to 1.25), so 1.00 is five Right presses from where it is.

View: ES, 1M, latest bar, axis about 12:27 to 22:57 on 2 Oct (about 2 px per minute).

- At base (Contrast 0.75, Exposure 1.00, panel closed): evidence `C:\Users\TATEND~1\AppData\Local\Temp\claude-chrome-screenshots-4mEqwy\screenshot-1791126476105-133.jpg`. Estimated brightness: most of the heat band is blue, teal, and green (the cool and middle end); red and yellow together cover roughly 10 to 15 percent of it, mostly in the stretch from about 18:30 to 22:15 and in thin horizontal stripes. This is an eyeball estimate, not a count.
- Contrast raised to 1.25 (ten Right-arrow presses; read back as 1.25 in `...\screenshot-1791126488120-135.png`): evidence `...\screenshot-1791126488121-136.jpg` (panel open, covering the upper left). The blues are deeper, the warm colours cover more of the band (roughly 20 to 25 percent, eyeball estimate), and the dimmed sections at 15:30 to 16:30 and 17:14 to about 17:50 stand out MORE: they are a darker navy against brighter surroundings, and the sharp edges are easier to see.
- Restore: ten Left-arrow presses. Read back in the panel: Contrast 0.75, Exposure 1.00. I closed the panel with Escape, reopened it, read it again (0.75 and 1.00, Hover info unticked, Show heatmap on, THERMAL, Light mode off, Hide candles off), and closed it again. Exposure was never touched.

Saved: yes (step 5 findings).

## Other things that look wrong

- ES, axis 13:01 to about 14:30 and earlier: horizontal stripes of one colour that run unchanged across many columns, forming rectangle-like blocks (for example about x 114 to 245 in the step 1 screenshot). The blocks end hard on both sides. Described, not explained. Could not tell if this is the real book or a drawing effect.
- The x axis is bar-index spaced: pixels per minute change along the axis, and a missing stretch (22:15 to 22:30) collapses to a 3 px line.
- After dragging the chart to older bars, the heatmap vanished for about 4 seconds (the "MARKET CLOSED" watermark and candles only), then came back with no action from me.
- The 22:15 pause shows as a thin dark line on ES and NQ, but at 15M it is a charcoal-grey band about 12 px wide; I could not tell if that is a flat fill.
- NQ has a lighter dark band at about 09:00 to 09:58 that was not in the prediction.
- Inside ES's 15:30 to 16:30 section there is a darker rectangle-looking area with a straight left edge, which I could not explain.
- The OVERLAYS menu shows "Session shading" ticked. I did not change it.
- A short black streak at the top edge of GC (x 818 to 830), and black rectangles and dark-blue wedges hanging from the top edge of ES at 1 Oct (left part of the 20-hour 1M view).
- The Heatmap settings panel showed Contrast 0.75 although the brief said the base is 1.00.
