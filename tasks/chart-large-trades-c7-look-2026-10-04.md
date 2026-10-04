# Visual check of the chart's large-trade bubbles

The seventh acceptance check of `tasks/chart-large-trades-session-2026-10-04.md` (decision D623).

Model: claude-sonnet-5-5. Report time: 2026-10-04T14:00:04Z at the start of the run (pasted from PowerShell `[DateTime]::UtcNow`; the run took roughly 4 minutes).

## STATUS

- STATUS: DONE. The operator's existing tab (`https://localhost/`, logged in, no passphrase prompt) was used and nothing else was touched.
- DONE: steps 1 to 5 run. Only product (ES, GC), timeframe (1m), pan and zoom were changed. No settings, toggles, forms, or downloads. No file edited except this report; no commit.
- OPEN: step 2 shows one bubble at the reference bar, whose tooltip reads 56 contracts, not the 44, 111, and 26 expected. Described below, not explained.

## Results

| Step | Expected | Seen | Verdict | Evidence |
|---|---|---|---|---|
| 1. ES 1m, last session | Bubbles drawn through all of Friday, including left of 2026-10-02 15:40 UTC (17:40 on the chart axis) | Bubbles are drawn across the whole Friday session, from the Thursday halt gap at the left to the 23:00 close at the right. Left of 17:40 axis time there are many bubbles, scattered through the Asia and London hours (for example labelled 241, 331, 261, 100, 129) and dense through the New York hours. Nothing stops at 17:40 | PASS | `C:\Users\TATEND~1\AppData\Local\Temp\claude-chrome-screenshots-4mEqwy\screenshot-1791122478446-0.jpg` (whole session); also `...\screenshot-1791122637149-6.jpg` |
| 2. Reference prints at 2026-10-01 22:55 UTC, price 7729.75 | Three BUY bubbles at 7729.75 at 22:55:12 (sizes 44, 111, 26), the 111 labelled | At the bar 55 minutes after the halt gap (axis 00:55, which is 22:55 UTC) there is one green (buy) bubble at 7729.75. Hover tooltip, read at two different zoom levels with the same text both times: "LARGE BUY, 56 contracts @ 7729.75, 00:55:12" (axis time; 22:55:12 UTC). The label above the bubble is a few overlapping glyphs that I could not read, even at the largest zoom I could reach (the zoom images are small, 98x62 and 147x85 pixels). I could not separate three bubbles at this position, and no bubble with the tooltip sizes 44, 111 or 26 was found. A tooltip reads only one bubble, so the other two may be underneath, which I could not tell | FAIL on the sizes and count (bubble present at the right time, price and side) | `...\screenshot-1791122539431-1.png`, `...\screenshot-1791122548342-2.png` (tooltip), `...\screenshot-1791122567990-3.png` |
| 3. One earlier session | Bubbles continue before the Thursday halt gap | Yes. Thursday 2026-10-01 (axis 15:17 to 23:00) shows bubbles all the way through, dense through the New York hours, including labels 1000, 1100, 2000, 400, 800, and 452. They continue left of the halt gap right to the screen edge | PASS | `...\screenshot-1791122587005-4.jpg` |
| 4. GC 1m control | Bubbles drawn across GC's last session, looks normal | About 30 round bubbles across the session (Asia, London, New York), more in the New York drop; GC also shows square, diamond and triangle markers that are not large-trade bubbles. Looks normal. GC opened on the 5m timeframe and I switched it to 1m | PASS | `...\screenshot-1791122612646-5.jpg` |
| 5. Frame time while panning, zoomed out | (secondary) | Recorder ran on ES 1m with the tab visible (`document.visibilityState` was "visible", median not near 1000 ms). Result: 1487 frames, median 6.9 ms, 95th percentile 7.2 ms, maximum 118.0 ms, 4 frames over 33 ms. Caveat: the recorder also counted idle time between my actions, and the drags are synthetic (a start and an end point), so this is a light pan load, not a sustained one. The view had a whole session and more, with several hundred bubbles in view | PASS as a measurement (no stutter seen at this load; not a stress test) | `...\screenshot-1791122637156-8.jpg` (zoomed-out view) |

## The dispatching session's reading of step 2 (2026-10-04T14:04:50Z)

Step 2 is a pass, and the reference in the brief was wrong. `public.large_trade_alerts` holds five
ES BUY rows at 7729.75 in that second, not three: 44, 111, 26, 88, and 56, at 22:55:12.099 to
22:55:12.100 UTC. The brief listed the first three. The five bubbles sit on one point, the tooltip
reads the last one drawn, which is the 56 the leg saw, and the unreadable label is five labels on
top of each other. So the oldest alerts of the session are on the chart, which is what C7 asks.
Stacked labels at one point were there before D623 and are a question of how the chart looks, which
is the operator's.

## Axis timezone

The chart axis is UTC+2 (the label at the bottom left reads "CAT"). Evidence: the last bar's crosshair time at the right edge read 22:58 to 22:59, and the Friday close is 20:59 UTC, which is 22:59 at UTC+2. The one-hour halt gap on the chart is at 23:00 to 00:00 axis time, which is 21:00 to 22:00 UTC. The reference tooltip time 00:55:12 on the axis is 22:55:12 UTC, the expected print time to the second. So 15:40 UTC is 17:40 on the axis, and the Thursday halt gap sits at the 1 Oct 23:00 to 2 Oct 00:00 axis boundary.

## Other things noticed

- Step 2 only: the label above the 7729.75 bubble is unreadable, an overlapping stack of glyphs, and the tooltip number (56) does not match any of the expected sizes. Described only.
- At the 22:55 bar the chart showed one bubble where the reference lists three prints in the same second. At the zoom levels I used, bubbles at the same bar and price would overlap, so I cannot say whether the other two are drawn.
- Bubble labels are dense and overlap in the busy New York hours at the zoomed-out levels; this is only a readability remark.
- The browser zoom images from this tool come out small (about 100 to 370 pixels wide) whatever region is asked, so small digits could not be read from images; the tooltip text was the readable source for the sizes.
