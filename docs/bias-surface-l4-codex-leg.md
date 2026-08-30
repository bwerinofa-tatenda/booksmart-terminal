# Bias surface gate, the codex leg raw

Leg B of the two-model council over L3 and L4 of `tasks/bias-surface-plan-2026-08-28.md`.
The consolidated gate is `docs/bias-surface-l4-review.md`; this file exists only to hold this
leg's output verbatim.

**Why it is a separate file.** The contract in `.claude/agents/opus-reviewer.md` requires the
second leg's raw output to be on disk before the first finding is verified, and it names the
loss it is guarding against: a leg saved to a scratch path, an agent killed before it appended,
and a recovery that consolidated a different run. The Opus leg was still running when this
returned and it rewrites `docs/bias-surface-l4-review.md` whole on every checkpoint, so
appending there would have been clobbered. This file discharges the durability requirement
without touching a file another agent owns.

| field | value |
|---|---|
| model | `gpt-5.6-sol` |
| effort | xhigh, via `-c model_reasoning_effort="xhigh"` |
| transport | `codex exec`, prompt on stdin, `-s read-only`, no `--write` |
| brief | `scratchpad/council-prompt.md`, 20,163 characters |
| revision | `3552048a` |
| exit | 0 |
| scratch paths | `scratchpad/codex-leg-raw.txt` (5,035 bytes, the last message), `scratchpad/codex-leg-stream.txt` (2,189,868 bytes, the event stream) |
| runs | one. There was no re-run, so there is no second capture to reconcile. |

**Its Bash worked and the Opus leg's did not.** This leg reports
`echo council-bash-probe-9c4d` returning the string, and it ran an executed timezone control.
The Opus leg probed twice, got empty both times, and declared itself static in its first line.
So the two legs are not symmetric in what they could check, and that asymmetry is itself a
reason the council was worth running: the executed half landed on the leg that had a shell.

Nothing below is edited, reordered or summarised. Vale is fenced off for the capture because it
is another program's output, not this repository's prose.

---

<!-- vale off -->

```text
fix-first

11 raw -> 4 verified, 7 refuted

## Findings

[blocker] frontend/src/features/chart/hoveredMark.ts:9: hovered emission state is module-global and survives chart teardown -> `useMarkerInfo.ts:91` detaches the sink without clearing the singleton, so a new chart can draw an extended tether without a current hover or card -> hover an emission, navigate away before pointer-leave, then remount the same product while that emission remains visible -> make hovered state controller/engine-instance state; at minimum clear it during hook cleanup and add hover→unmount→remount and two-instance arms.

[blocker] frontend/src/features/chart/useMarkerInfo.ts:43: N13 is not equivalent for the mutation stated in the brief -> `ChartEngine.ts:764` sets `markerShown=false` before publishing `show(null)`, so the proposed later `clearMarkerInfo()` repair is blocked by `ChartEngine.ts:805`; removing line 44 therefore leaves the tether state stale -> pointer moves from an emission capsule to empty chart space -> reconcile and rerun N13 against the exact line: the repository plan says the survivor removed the separate armed-tool clear at line 55, while the brief says it removed the load-bearing hit-null clear at line 44; retain the existing bias→null test as the required kill.

[major] frontend/src/features/chart/markerCardContent.ts:148: bias-card timestamps use the browser-local `fmtTs` while the chart axis and signal board explicitly use `Africa/Harare` -> the card can state a different emission time from the mark and list representing the same event -> with `TZ=UTC`, `2026-08-29T09:14:30Z` renders as `09:14:30` in the card path but `11:14:30` in the chart timezone -> use an explicit shared chart-timezone formatter and test under a non-Harare process timezone.

[minor] frontend/src/features/chart/overlays/draw.test.ts:59: the canvas spy's save/restore model omits `lineWidth` -> a real canvas restores the pre-save width, but the spy leaves the tether's internal `1` behind, hiding removal of the terminus width restatement at `pins.ts:245` -> signals draw at `1.5`, then the first bias tether saves, changes to `1`, restores, and draws its terminus -> stack and restore `lineWidth` in the spy and add an arm that begins with a non-1 width and kills removal of line 245.

## Open questions

- `pins.ts:301` sorts only by descending timestamp. JavaScript's stable sort preserves input order for equal timestamps, but no secondary key makes hydrate/live lead selection deterministic unless equal emission timestamps are impossible or upstream ordering is guaranteed. I did not prove either guarantee.
- Newest-first is implemented consistently across capsule conviction, card lead, and tether level. Whether highest conviction should instead lead is a trading-doctrine decision that the code cannot settle.

## What I actually verified and how

- The required first command ran successfully: `echo council-bash-probe-9c4d` returned `council-bash-probe-9c4d`.
- `git diff --stat 3552048a -- frontend/src/features/chart` was empty, confirming the inspected chart working copy matches the pinned revision.
- I traced the hover cycle through `useMarkerInfo`, `hoveredMark`, `ChartEngine.resolveMarkerHover`, `clearMarkerInfo`, teardown, and the bias draw pass.
- M1 was refuted as a blocker: the parser keeps `entry_price` and `level_price` distinct, routing branches on `episodeEmission` before reading `entryPrice`, and the routing fixture already supplies a finite `entryPrice`. The proposed parser mutation changes no chart route. M3's reasoning path exists through serializer, parser, overlay derivation, and card data.
- The unbounded-loop candidate was refuted: identical codes stop invalidation; stable overlapping hits remain deterministic; actual group-lead changes cause one additional redraw and then settle. Empty-string codes remain distinct from `null`.
- Group display disagreement was refuted for non-tied timestamps: conviction height, card lead, side, and tether level all use the same newest member.
- Tether geometry was refuted: finite parsing excludes NaN/Infinity, bounds are inclusive, `px2y` handles the inverted screen coordinate, and the engine's DPR transform keeps constants in CSS pixels.
- Scale, null-handling, theme, persisted-default, and switch-off candidates were refuted. Conviction and threshold remain on the same 0-1 scale; price uses product decimals; legacy gears hydrate `bias:false`; changed CSS uses theme variables; the same `pinsGear.bias` key suppresses both surfaces, and the chart's additional master-pins prerequisite is explicitly recorded as intentional.
- An executed timezone control produced `fmtTs-local=09:14:30` and `chart-zone=11:14:30`.
- I attempted the four targeted Vitest files, but Vitest did not start because esbuild was denied access while resolving `frontend/vitest.config.ts` (`Cannot read directory "../../..": Access is denied`). I therefore do not claim a fresh test run.
- I made no repository changes and wrote no report file.
```

<!-- vale on -->

---

## Caller's note on what still has to be checked

Nothing above is accepted yet. Every one of the four findings and both refutations go through
§8.1 stage 3 verification against the code, and two of them carry a specific reason to be
careful:

1. **The N13 finding names a contradiction in this repository's own record**, not only in the
   code: it says the plan's mutation table and the brief I wrote from it disagree about which
   line the surviving mutant removed. That is a claim about my record, so it is checkable
   exactly, and it has to be settled before the finding underneath it can be judged.
2. **The M1 refutation is the one that matters most if it holds**, because the plan predicted
   M1 as a false green before any code existed. A refutation is as much a finding as a defect
   is, and it gets the same verification.

One thing is already known to be weaker than it looks: this leg could not start Vitest
(`esbuild` denied access resolving `frontend/vitest.config.ts`), so it claims no test run. The
caller measured the suite green before dispatch, but that is the pre-existing state, not a check
of anything this leg proposes.
