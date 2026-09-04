# Remove the follow-through star from the chart (2026-09-04)

**STATUS:** COMPLETE
**LAST UPDATED:** 2026-09-04, after the mutation pass

**DONE:**
- Measurement that motivated this: ledger 2.41, committed `409a9385`.
- Step 1, red: `0279b97a`. `draws NO star on a follow-through print` fails with
  `expected [ { x: 9.4e-16 } ] to have a length of +0 but got 1`. The bubble assertion in the
  same test already passes, so the failure is the star path alone.
- Step 2, green: `28047f0c`, every file in the list below in one commit, 81 insertions and 367
  deletions. `npx tsc -b` clean, `npx vitest run` 193 files / 2588 tests passed. `npm run lint`
  cannot start in this tree and it is not mine:
  `@eslint-community/eslint-utils/index.js` is missing from `node_modules` and
  `frontend/package-lock.json` is uncommitted from the other session, so a reinstall would
  collide with their work. `noUnusedLocals` and `noUnusedParameters` are on in both tsconfigs,
  which is the class eslint would have caught here.
- Step 3, mutation: the star draw restored by hand in `largeTrades.ts` as a five-point
  `moveTo`/`lineTo` path at `0.7 * r`, unconditional now that `ftIds` is gone. Result:
  **1 failed, 147 passed** in `draw.test.ts`, and the one failure is
  `draws NO star on any print - the bubble is the whole mark (operator 2026-09-04)` on
  `expected [ { x: 9.42978035343462e-16 } ] to have a length of +0 but got 1`. So the new test
  is the sole pin; no deleted test was doing the work. Reverted with `git checkout --`, which
  restores rather than deletes because the fix is committed. Clean tree confirmed.

**NEXT:** package-close review DISPATCHED 2026-09-04 to `opus-phase-reviewer`.
- Report path: `docs/ft-star-removal-review.md` (needs the `!docs/ft-star-removal-review.md`
  line in `.gitignore`, since `docs/*` is ignored).
- Commit under review: `28047f0c`. Its findings cite lines against that revision, so resolve a
  citation with `git show 28047f0c:<path>`, not by opening the working copy.
- Scope given: the removal commit alone. Did anything survive that only fed the star; did
  anything die that fed something else; is the z-order change the only visible consequence.
- Whether it got far enough to leave anything behind: `ls docs/ft-star-removal-review.md`.

**DECIDED:**
- **Scope is the chart star and the plumbing that exists only to feed it.** The operator ruled
  on 2026-09-04: *"yes removing the star display only was what I had in mind everything else
  stays the same"*, answering a recommendation of mine. "Everything else" is the other three
  things that reply raised, which all stay: the backend follow-through computation, the bubble
  sizing complaint, and the proposed level-break conjunction marker.
- **The backend is untouched.** `indicators/large_trades/tracker.py` keeps emitting
  `LARGE_TRADE_FT`. Two consumers depend on it and neither is a chart: `FlowAbsorptionDetector`
  resolves the 5m alert against the bar return, and `mech_dimensions._followthrough_fired`
  gates the `CONTINUATION` state on it.
- **The orderflow page is untouched.** `useOrderflowHistory.ts:52` fetches `large_trade_fts`
  for the tape surface, which is a different surface from the chart overlay. The
  `large_trade_fts` history domain, its type, and its mock generator all stay for that reason.
- **The D77 layer split goes with the star, which is a visible z-order change.** The split
  registers the overlay twice so a follow-through bubble draws over the pins and a plain one
  under them. Its entire stated purpose is that a star must not be buried by an absorption
  square. With no star, an FT print is pixel-identical to any other print, so the split sorts
  bubbles by a property nothing renders. After this, every large-trade bubble draws under the
  pins, uniformly. Flag it in the report; it is the one consequence the operator has not
  already seen.
- **`ftBadges` goes rather than staying as an inert toggle.** A checkbox controlling nothing is
  worse than no checkbox. Removing a gear FIELD needs no `defaultsRev` bump: the re-base path
  only forces the `cob`/`lqm` master toggles, and `withOverlayDefaults` simply stops reading
  the key, so a persisted blob still carrying it validates fine.

**OPEN:** none.

---

## Why

Ledger 2.41, measured 2026-09-04. Anchored at the moment the star can first be seen, follow-through
carries no forward edge on any product: every mean return sits within about two standard errors of
zero over 346 events. It also marks the wrong print, because the tracker holds one window per
`(instrument, side, stage)` and the event's back-reference names the first qualifying print after
the last window expired rather than the largest in the burst. It was not the largest in 20 of 20 S&P
five-minute windows.

## Steps

1. **Red.** One test in `draw.test.ts`: an FT print draws no star path. Fails today on the star's
   `moveTo`. Committed alone, so the red state is in history.
   → verify: the new test fails, and only it.
2. **Green.** Remove, in one commit because the tree does not compile part-way:
   - `overlays/largeTrades.ts` - the star block, `FT_RATIO`, `FT_INNER_RATIO`, `isLightSurface`,
     `LargeTradeLayer`, the `layer` parameter, `ftIds` on `LargeTradesState`.
   - `overlays/data.ts` - the `ftIds` field, its init, its reset, `addFtId`, `FT_ID_CAP`.
   - `overlays/hydrate.ts` - the `large_trade_fts` domain spec, its switch arm,
     `applyLargeTradeFts`.
   - `useOverlayData.ts` - the `LARGE_TRADE_FT` subscribe, `ftIds` on `ltState`, the second
     `registerOverlay`.
   - `store/overlaySettings.ts` + `OverlayPopover.tsx` - the `ftBadges` gear field, its default,
     its validation, its checkbox.
   - The docstrings my change falsifies: the FT clause in `tradeMarks.ts`, "nine domains" in
     `hydrate.ts`, the z-order comment in `useOverlayData.ts`.
   - The tests that pinned the star, and the `large_trade_fts` seed in
     `useOverlayData.hydrate.test.tsx`.
   → verify: `cd frontend && npx tsc -b && npx vitest run`.
3. **Mutation.** Restore the star draw by hand, confirm the step-1 test is what fails, revert.
   → verify: the mutant is killed by the new test and not only by a deleted one.

**Never `npm run build` on this tree.** `frontend/dist` is bind-mounted into the running caddy
container and served to the public edge; `npx tsc -b` and `npx vitest run` touch nothing.
