# Heatmap continuity plan, blind second-leg review (Fable)

STATUS: in progress
LAST UPDATED: 2026-09-07, all findings verified and written; flipping status is the last edit
TOOLS: Bash accepts commands and executes side effects (a probe file was written) but returns NO stdout, so any Bash gate would read as empty; every load-bearing command below ran in PowerShell. Read, Grep and Glob work. Python 3 with PIL is available on the host and was used to reproduce and extend the plan's M1 pixel counts. No test, build or deploy was run.
CHECKED: the plan at `3df755fc` (working copy identical for the cited implementation paths), the brief, AGENTS.md, D500 and D529 rows, `tasks/heatmap-zoom-bins-2026-09-04.md`, `HeatmapEngine.ts`, `renderState.ts`, `priceBins.ts`, `priceWindow.ts`, `ring.ts`, `uploadRange.ts`, `palettes.ts`, `useChartHeatmap.ts`, `ChartEngine.ts:1205-1250`, `tokens.ts`, `tokens.css`, `columnBudget.ts`, `engineBins/engineBandWidth/engineRingRef.test.ts` fixtures, `headless-heatmap.mjs`, `heatFixture.mjs`, `sampler.py`, `column.py`, `repository.py`, `SubscriptionManager.cs`, both tsconfigs, `docker-compose.caddy.yml`, `deploy.ps1`, `.gitignore`, and the screenshot itself. Premises P01-P44 audited row by row (all 44 citations resolve; see "What I verified").
CONFIRMED: 1 blocker, 5 major, 6 minor (below). 7 of my own candidate findings refuted and listed.
OUTSTANDING: nothing. Contamination statement below.

## Verdict

**ACCEPT WITH FIXES** for HC2 (C3-C5, C8-C9). **HC1 stays held** (the plan already says so in O6), and its C1 gate needs the rows and outcomes in B1 before any measurement runs. Driving findings: B1 (the screenshot attributes the bands to the one renderer branch C1's table omits, measured here at 58% of interior columns), M1 (P05's zero is an artefact of a chart-layer overlay, so the plan's refutation of the brief rests on P06/P07 alone), M2 (CPU/GPU parity is required with no mechanism), M4 (C2 makes HC2 wait on HC1's attribution despite line 354).

## Contamination statement

The caller asked for a blind leg. Two things reached me that summarise the first leg, and I name them so the adjudication can discount overlap:

- The plan's own STATUS block (lines 1 and 21, O6) names "a fifth hypothesis ... the `unconfirmed` dim at `HeatmapEngine.ts:158-160`" and cites the gate report. That text is part of the subject and could not be avoided.
- `docs/work-inventory.md:557` (D529), which I read to check C2's allocation instruction, carries a summary of the gate's G1-G5.

I did not open `tasks/heatmap-continuity-gate-2026-09-07.md`. Findings formed before the D529 read, from my own branch enumeration of `HeatmapEngine.ts` and the pixel measurement: B1's missing branches including the unconfirmed dim and the missing outcome for hypothesis 3, M2, M3, M4, M5 and the minors. The pixel measurement in B1 was run before D529 was read. Overlap with what D529 summarises: G1 (unconfirmed dim), G2 (hypothesis 3 has no blocking outcome), G3 (no acceptance device). Not raised by me: G4 (P39 two claims in one row) and G5 (Vale).

## Cull

19 raw, 12 verified (1 blocker, 5 major, 6 minor), 7 refuted. Refuted ones are listed with their reasons at the end.

## Findings

### B1 [blocker] Plan §C1 ranked hypotheses (lines 320-325) and §"What this run changes" (lines 111-113): the table omits the branch that produced the screenshot's bands, and the screenshot can attribute them once the chart overlay is modelled

**What the table lacks.** Enumerating every path in `HeatmapEngine.ts` that can paint a full-height vertical region gives more than the four rows:

| Branch | Where | Silhouette | In C1 table? |
|---|---|---|---|
| out-of-ring time, `uUnseeded` | `HeatmapEngine.ts:100-102` | flat grey | row 1 |
| `empty` (UNSEEDED or NO_MID), `uUnseeded` | `:123-125` | flat grey | row 2 |
| `scar`, `uScar` | `:119-121` | flat maroon | control only |
| between regions, transparent | `:749-753`, `:789-803` | page background | row 3 |
| **`unconfirmed` dim** `colour = mix(uGround, colour, 0.45)` | **`:158-160`**, routed by `renderState.ts:44-48` (`UNCONFIRMED \| SUSPECT \| DIVERGED`) | column keeps its structure at 45% above ground, hue unchanged | **no** (O6 adds it after the gate) |
| column whose band does not cover the visible rows, so every fetched texel is 0 and `size == 0.0` gives `uGround` | `:157`, band placement in `uploadRange.ts:93-101` | flat ground, no structure | no |
| server-side partial bucket: sizes divided by the EXPECTED sample count | `sampler.py:453-454` (A-D5), flag at `:456-457` | dimmer column, but hue SHIFTS along the ramp because `t` falls | no |
| `MAX_DRAW_REGIONS` cap drops every run, `console.warn` | `:789-796` | whole pane transparent | no (whole-pane, not a band) |

Hypothesis 3 (seam) has a discriminator and no blocking outcome, and none of HC1's edits touches a seam, so the plan has no branch for the case where hypothesis 3 wins.

**What the screenshot says, measured.** The chart draws a session shade over the whole plot (`ChartEngine.ts:1224-1235`: `fillStyle = mix(C.mid, 0.045)`, `fillRect(ax, 0, bx - ax, H - padB)`, one band per session, and the `LONDON` label at the top left shows one band spans the visible window). `C.mid` is `--ink-mid` `#9BA3AD` (`tokens.css:20`, `lib/colors.ts:57`), so every plot pixel is `0.955 * shader + 0.045 * (155,163,173)`. Removing that shade and testing each of the 60 commonest interior colours for a partner equal to `over(0.45 * decomp(c) + 0.55 * ground)` finds 12 exact bright-to-dim pairs, every one within 1.7 units per channel:

| bright (count) | observed dim partner (count) | predicted partner |
|---|---|---|
| (55,73,138) 119,686 | (30,40,69) 170,307 | (31.2,39.5,70.6) |
| (40,48,107) 102,199 | (23,28,57) 175,057 | (24.5,28.3,56.6) |
| (72,106,159) 96,569 | (38,55,79) 104,184 | (38.9,54.4,80.0) |
| (89,137,180) 55,094 | (45,68,88) 50,679 | (46.5,68.3,89.5) |
| (104,164,169) 23,871 | (51,80,84) 24,875 | (53.3,80.5,84.5) |
| (119,190,159) 11,454 | (59,92,79) 11,185 | (60.0,92.2,80.0) |
| (159,209,131) 7,617 | (78,100,66) 8,078 | (78.0,100.7,67.4) |
| (214,226,107) 4,336 | (103,108,55) 6,458 | (102.8,108.4,56.6) |
| (216,190,82) 2,433 | (104,93,43) 3,514 | (103.7,92.2,45.4) |
| (208,105,53) 2,024 | (100,53,30) 1,965 | (100.1,53.9,32.3) |
| (198,59,49) on the wall row y=876 | (94,32,28) beside it | (92,29,26) before shade |

The two commonest interior colours are the DIM members. Classifying every interior pixel as bright or dim by those pairs: **874 of 1,508 columns (58.0%) are more than 80% dim, in 57 runs**, and the run widths quantise at 3 px (26 runs of exactly 3, then 6, 9, 12, 15, 18, 21, 22, 27, 33, 49, 61, 64, 67 and one of 231). A constant 0.45 ratio across twelve different hues is produced by one shader path only: `ramp(t)` at a lower `t` changes hue (the thermal stops at `palettes.ts:27-35` run blue to cyan to yellow to red), the filter mix at `:154-157` is per level with a level-dependent `pass`, and a partial bucket (A-D5) changes `t`. So the bands are the `unconfirmed` treatment at `:158-160`, at branch level, from the operator's own screenshot. What the screenshot cannot say is which bit (0x08, 0x10 or 0x20) and whether it arrived by rollup; that half of O1 still needs decoded headers.

Analytic, from `columnBudget.ts:40-48` and `repository.py:64-74`: a 1,508 px plot at DPR 1 over about 7,200 s takes tier 2 (16 s), 450 columns at 3.35 px each, which is the 3 px quantum measured above. C1's line 329 is right to demand the tier from the response rather than from "1m"; the arithmetic just says the measured widths are consistent with it.

**Why this is a blocker and not a restatement of O6.** O6 adds one row; the table still lacks the zero-band ground column and the A-D5 partial bucket, hypothesis 3 still has no outcome, and lines 111-113 still say the screenshot "is not sufficient to identify the screenshot's cause", which is false once the overlay is modelled. HC1 as specified (`k` out of range and `empty` to `uGround`) changes none of these branches, so if C1 is run against the current table an implementer can close O1 as "hypothesis 4, valid book" and still ship HC1 against a complaint it does not address.

**Fix.** Add the three rows with discriminators and blocking outcomes: unconfirmed dim (discriminator: column-wide, hue-preserving 0.45 ratio; header carries one of 0x08/0x10/0x20; outcome: stop HC1, the fix is a rollup or treatment policy in another package), A-D5 partial (discriminator: `FLAG_PARTIAL` set and the ratio equals `source_count / expected` with hue shift; outcome: designed behaviour, stop), zero-band ground (discriminator: flat ground with no structure and `size == 0` across the visible rows; outcome: band placement, not HC1). Give hypothesis 3 an outcome. Record that C1's screenshot half is closed at branch level by this measurement and that what remains is the flag-level cause from decoded headers.

### M1 [major] Premises P05-P07 and lines 111-113: P05's measurement is guaranteed by an overlay the plan does not know about, so the refutation of the brief rests on P06/P07 alone, whose control colour the plan never identified

Measured: the interior crop holds **0** pixels of the raw ground triple (5,5,8) and **116,577** of (12,12,15); the shade predicts ground at (11.8,12.1,15.4). No raw shader triple can appear anywhere under the shade, so P05's "zero pixels of RGB(33,33,41)" licenses nothing (axis 2: a correct number that does not support the sentence beside it). P06/P07 do the work, and they work because (39,38,46) is `uUnseeded` under the same shade: predicted (38.5,38.8,46.9), observed at every sampled row of the right crop from y=106 to y=916. The plan labels it only "the dominant right-edge grey". D529's reproduction of M1 inherits the same vacuous half.

Fix: add a premise row for the session shade (`ChartEngine.ts:1224-1235`, `tokens.css:20`) labelled mechanism, drop P05 from the argument or relabel it as vacuous, and restate the refutation on P06/P07 with the identification above. Any future pixel test on a composited screenshot must first strip the shade.

### M2 [major] §Rendering and hover contract, lines 220-234: parity at exact interval boundaries is a required test with no mechanism that can make it pass

Three things combine. (1) The hover path recovers the pixel from a price: `useChartHeatmap.ts:391` computes `price = hi - (y / plotH) * (hi - lo)` from the pointer's CSS `y`, and step 3 then maps price to row to device pixel, a lossy float64 round trip whose `floor` flips at exact boundaries. (2) The shader computes `a = bottom + y * span / H` in float32 (`highp` is 24-bit mantissa, and GLSL ES permits fma contraction), so CPU float64 and GPU float32 disagree exactly at the boundaries the plan says must be tested. (3) "Pointer bounds ... top-inclusive" puts `price == hi` at `y == H`, outside `[0, H)`, so a literal implementation returns no readout on the top row.

Fix: pass the pointer's device row to `sampleAt` (derive it from the CSS `y` with the same rounding the draw uses) instead of a price, and choose one of two parity designs and write it down: compute `first/end` per device row once per frame on the CPU and upload them as an `H`-entry integer texture or UBO that both the shader and `sampleAt` read (parity by construction, no float agreement needed), or mirror float32 with `Math.fround` step by step and state the tolerance the parity test accepts. State the `1e-9` nudge convention once.

### M3 [major] §C5 performance budgets, lines 454-458, and O4: "the acceptance device" and "the target browser/GPU" are never named, and 5% has no noise floor

Playwright's headless Chromium (`headless-heatmap.mjs:145`, `chromium.launch()`) commonly lands on SwiftShader; line 458 forbids reporting a fallback backend but does not say which backend is accepted, so the gate is not binary on this single-operator deployment. A "median of three p95" at a 5% threshold has no stated noise floor; two baseline runs against each other would give one.

Fix: name the device (this host's GPU, backend recorded from `chrome://gpu`, launch flags fixed), record the baseline-versus-baseline spread first and set the threshold above it. Note for the implementer that the common case gets cheaper (about 3-5 fetches per fragment against 13 today at bin 13), so the gate exists for the stress geometry. `#chartwrap { min-height: 0 }` (`chart.css:58`) means the layout does not floor `plotH`, so the four-pixel pane is reachable in principle and P36 stands.

### M4 [major] §C2, lines 358-383: the single decision record couples HC2 to HC1's attribution, contradicting line 354, and D529 already records HC2's acceptance

C2's completion criterion requires "the verified branch attribution and ruled-out hypotheses", which is O1, which is HC1's gate; C3-C5 (HC2) follow C2. So HC2 waits on HC1 through the sequencing while line 354 says it may proceed. `docs/work-inventory.md:557` (D529) already records HC2's acceptance and the D500 partial supersession, so C2's "allocate the next decision number" would re-record it.

Fix: split C2. C2a before C3 records the HC2 implementation against D529 (cite, do not re-allocate for the acceptance). C2b after C1 closes O1/O2 records HC1's attribution or its replanning.

### M5 [major] §Blast radius, lines 236-250, and §C1 line 345 "Preserve the existing baseline assertions": HC1 flips three GPU-gate arms the plan does not name, and one `sampleAt` consumer is unlisted

`headless-heatmap.mjs:354-356` (left half must be `UNSEEDED`, not stretched book), `:451` (future must be `UNSEEDED`) and `:719-722` (second region `UNSEEDED` where its window has no data) all assert the colour HC1 changes. An implementer following "preserve the existing baseline assertions" cannot make C7 green; and after the flip the gate's own comment at `:365` applies to ground ("a shader drawing UNSEEDED everywhere would satisfy it perfectly"), so C6's seeded-unavailable-seeded fixture is what keeps them meaningful. `engineRingRef.test.ts` carries 11 `sampleAt(..., 3400.7)` assertions (`:106` to `:286`) and is absent from the table; its fixture (`engineOn(400)` over a 100-tick window, 4 px per tick) should survive unchanged, but it is a consumer to list and re-run.

Fix: name the three arms in C7 as policy flips, keep C6's two-sided fixture as the guard against the everywhere-ground mutant, and add `engineRingRef.test.ts` to the table as "re-run, expected unchanged".

### m1 [minor] Mutation matrix line 565: `hover_matches_pixels_after_dpr_or_resize` asserts a mechanism

"The first resulting draw and readout use the rounded physical height" is not an observation. Restate as: after `devicePixelRatio` changes and one draw, the hover at price P names the level the pixel at P shows; a pointer at a half-CSS-pixel boundary returns the interval the formula predicts at DPR 1 and at DPR 2.

### m2 [minor] `priceBins.test.ts:30` names "which bounds the shader loop", false after C5

The blast-radius row for `priceBins.ts` says comments only; the test name is a consumer of the claim and should be renamed in C5.

### m3 [minor] Unrowed true claims

Line 316 "the ring does not retain every original header field" is true (`ring.ts:50-61`: `RingSlot` has `flags` and `scaleRef`, no `tier` or `source_count`) and load-bearing for C1's capture instruction; it needs a row. O6's 1.8% / 38.1% figures are carried from `tasks/chart-marker-and-column-diagnosis-2026-08-27.md` (D529 says so); when folded into C1 they need a command or an OPEN marker, not a citation.

### m4 [minor] §C1 line 303: the capture route is unnamed

"A debugger breakpoint in `HeatmapEngine.draw`" against the served bundle means a minified production build. The route that works is the dev server against the production socket, documented in `tasks/heatmap-zoom-bins-2026-09-04.md` (`VITE_WS_URL`). Name it, and record the served bundle identity separately as line 303 asks.

### m5 [minor] C4 to C5 and C6 to C7 leave `npx vitest run` and the GPU gate red on the shared tree

`deploy.ps1` does not run either (grep: only `npm run build -- --outDir dist.next` at `:334`), so the other session's deploy is not blocked, but its frontend verification is. Say the window is expected red and keep it to one commit.

### m6 [minor] P37 wording

"The six-tick fixture" names two fixtures: M3 at bin 2 (the candidate) and M4 at bin 6 (the current code). Cosmetic, but the row reads as if M4 tested the candidate.

## Refuted, my own

| Candidate | Why refuted |
|---|---|
| jsdom `clientHeight` is 0, so the shared height helper gives `H = 1` and every existing `sampleAt` test collapses to one pixel | All engine tests define it: `engineRingRef.test.ts:55`, `engineBandWidth.test.ts:50`, `engineBins.test.ts:65` (`Object.defineProperty(canvas, 'clientHeight', ...)`). |
| P39 cites the bridge, but the D524 reseed lever is something else | `tasks/heatmap-range-colour-2026-09-05.md:655-656`: `send_reseed.py` publishes `{"action": "reseed"}` on `rithmic.command`, which is `ReseedMarketData` at `SubscriptionManager.cs:248`. The citation is the lever's mechanism. |
| The bands are A-D5 partial buckets (sizes divided by the expected count) | A size division lowers `t` and moves the colour along the ramp; the observed dark pixels keep hue at a constant 0.45 across twelve hues. Stays in the table as a mechanism for other sessions. |
| (39,38,46) is page furniture, so P06/P07's control measures nothing | It is `uUnseeded` under the session shade, predicted (38.5,38.8,46.9). The control is valid; M1 is about it being unexplained, not wrong. |
| The four-pixel stress pane is not product-reachable, so P36 overstates | `chart.css:58` `#chartwrap { min-height: 0 }`; nothing floors `plotH`. Reachable. |
| C2 creates a second row for a decision D529 holds | D529 is the ruling row and C2 is the implementation record; two rows are this repo's normal shape. The defect is the coupling (M4), not the count. |
| `engineBandWidth.test.ts:99` queries `3460` outside the 3400-3410 pane and breaks silently | Plan line 243 names exactly this arrangement and keeps its band-width assertions. |

## What the plan gets right

- HC2's mechanism. P32-P35 hold arithmetically (1362 of 4096 point-sampled; the 1703-pixel fixed bin of 3 covers 4095; pixel `y=2` in the six-tick fixture takes 900 from cell 2 under fixed bins and 0 under the interval), and the rejection of the one-device-pixel floor rests on those rows rather than on prose.
- The loop-bound argument, including refusing to keep the 64 cap silently and refusing to truncate on a failed performance gate.
- Red committed alone before green, twice; the prefactor at C3 touching no assertion with a binary before/after comparison; mutations placed at the seam (hover return, rendered pixel) rather than at the named line; sizes declared on all 14 rows.
- Blast radius names the headless gate's mirrored `binFor` oracle (`headless-heatmap.mjs:873-883`), `useChartHeatmap.ts:79`'s readout, and both `MIN_ROW_PX` consumers correctly (`profileBand.ts:80,:374`; `restingBand.ts:38,:226`).
- Safety: C9 forbids building into the mounted `dist`; `Dnnn` allocated in `docs/work-inventory.md` immediately before the edit; no `.env` write; forward-only prose gates.
- The hedge at line 113 ("the screenshot is composited output") was right, and line 329's tier warnings are right.
- P01-P44 citations all resolve (below).

## Open questions

- Which flag bit(s) drive the dim in the screenshot's session (0x08 SUSPECT, 0x10 DIVERGED, 0x20 UNCONFIRMED) and whether they arrive by rollup or in the source samples. Needs decoded headers from the retained 4 September history, which is O1's remaining half.
- Whether the 58% dim share is tier-dependent in the way D529 carries (1.8% at tier 0 against 38.1% at tier 4). The run-width quantum says the screenshot is tier 2; nothing here measures another tier.
- The operator's display DPR. The screenshot size and the 3 px quantum suggest 1; O3 measures it.

## What I verified

Commands ran in PowerShell unless stated. Line numbers are against the working copy, which is identical to `32a6b839` for the cited implementation paths.

- `git merge-base --is-ancestor 3df755fc HEAD` exit 0; `git log --oneline 3df755fc..HEAD` returned only `f03aab71`; `git diff --stat 32a6b839..HEAD -- frontend/src/features/heatmap frontend/src/features/chart/engine frontend/scripts src/booksmart/heatmap` empty. P01, P02 hold.
- P03: `System.Drawing` and PIL both report 1726 x 947. P04: viewed; the bottom axis reads `4 Sept 11:56` to `4 Sept 13:55`.
- P05-P07: M1 reproduced exactly (interior `right_grey 0 unseeded 0`; right crop `right_grey 58887 unseeded 156`). Extended as in B1 and M1 (script in the report body; counts quoted verbatim from its output).
- P08 `:100-102`, P09 `:112-115`, P10 `renderState.ts:62-70` and `:119-121`, P12 `:123-125` and `:142`, P13 `:749-753` and `:789-803`, P14 `palettes.ts:65-70` (`unseeded: [0.13, 0.13, 0.16]`), P15 `sampler.py:48`, `:420-421`, `:459-466`, P16 `:452-457`, P17 `column.py:118-122`, P18 `ring.ts:37-47` and `HeatmapEngine.ts:384`, P19 `sampler.py:43` and `repository.py:64-74`, P20 `useChartHeatmap.ts:216`, P21 `priceWindow.ts:53-60`, P22 `:577-580`, P23 `:741-747`, P24 `profileBand.ts:80,:374` and `priceBins.ts:9`, P25 `priceBins.ts:12` and `restingBand.ts:38,:226`, P26 `:135` and `:585-588`, P27 `:135-144`, P28 `priceBins.ts:15-21`, `:137`, `:770`, P29 `:618-638` and `:655-660`, P30 `useChartHeatmap.ts:79` and `:392`, P31 `TEX_ROWS 4096`, `BAND_ROWS 2048` via the fixtures' `row_count: BAND_ROWS`, P38 `:286-288` and `:142`, P39 `SubscriptionManager.cs:248-275`, P42 `headless-heatmap.mjs:110-115`, `:143-146`, `:183`, P43 both tsconfigs line 3 (`tsBuildInfoFile` under `node_modules/.tmp`), P44 `docker-compose.caddy.yml:54`. All resolve to the claimed content. P11, P32-P37 are the plan's own probes; P32-P35 re-derived by hand (see "What the plan gets right"); P11 and P37 not re-run (no node execution in this review). P40, P41 describe the planner's sandbox and are not checkable here.
- Consumers: `Grep MIN_ROW_PX|binTicksFor|REST_MIN_ROW_PX` over `frontend/` returned `priceBins.ts`, `profileBand.ts:80,:374`, `restingBand.ts:38,:226`, `HeatmapEngine.ts:27,:580`, `priceBins.test.ts`, `profileBand.test.ts:677`, `headless-heatmap.mjs:873-883`. `Grep sampleAt` over `frontend/src` returned `engineBins.test.ts`, `engineBandWidth.test.ts`, `engineRingRef.test.ts`, `useChartHeatmap.ts:392`, `useChartHeatmap.test.tsx:75,:1154,:1205`, `HeatmapEngine.ts`.
- `Grep unseeded|UNSEEDED` over `frontend/scripts`: the arms at `:354-356`, `:451`, `:603-607`, `:719-722` and the constant at `heatFixture.mjs:57`.
- `.gitignore:440` carries `!docs/heatmap-continuity-plan-fable.md`, so this report is tracked once added.
- Not checked: node execution of M2-M4 (deliberately, no builds or scripts on the shared tree beyond a read-only PIL pass over a PNG); the retained history for 4 September; any GPU timing.
