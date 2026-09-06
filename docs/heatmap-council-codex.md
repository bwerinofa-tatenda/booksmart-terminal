# Heatmap package council: Codex leg

Model `gpt-6-astra` at xhigh, `codex exec --sandbox read-only`. Dispatched
2026-09-06 10:59 local against revision `dc5dab7e`, scope `2c0de33e~1..dc5dab7e`.
Exit 0, 272,697 tokens. This is the leg's final message, extracted verbatim from an
18,082-line streamed transcript; the raw capture is not tracked.

NOT YET ADJUDICATED. A finding here is a hypothesis until confirmed against the
code by the adjudicator.

---

**Confirmed findings — revision `dc5dab7e`**

1. **MAJOR — The headroom clamp clips retained liquidity and causes repeated rebuilds even when the complete band union fits the texture.**

   Two 2,048-row columns at bases `33488` and `35488` occupy 4,048 rows, but placement selects base `33952`, clipping the older column’s bottom 464 rows. A bid at tick `33500` disappears from staging while hover still reports it.

   Separately, fill the ring at mid `34512`, then alternate mids `36049` and `34512`: the viewport alternates between `33489` and `32976`, rebuilding on every arrival despite a union of only 3,585 rows. Each full-ring rebuild uploads **39,321,600 book bytes**; the previous revision stabilises after the first move.

   **Citations:** `frontend/src/features/heatmap/engine/reDerive.ts:72`, `frontend/src/features/heatmap/engine/HeatmapEngine.ts:506`, `frontend/src/features/heatmap/engine/HeatmapEngine.ts:627`.

   **Change:** Preserve the entire union whenever it fits, relaxing headroom as necessary, and test retained levels and alternating extremes through the rendering path.

2. **MAJOR — Empty no-mid frames contaminate the colour reference with synthetic values, saturating resumed liquidity and defeating percent filtering.**

   Feed 32 `NO_MID` frames followed by eight normal frames with `scale_ref=1000` and a bid of 10. At a 20% filter, hover incorrectly returns that bid: the empty frames’ synthetic reference of 1 dominates the median, so the shader also saturates the level. Replacing those empty frames with missing slots correctly hides it. Actual empty-book sampler output produces these frames.

   **Citations:** `src/booksmart/heatmap/column.py:121`, `frontend/src/features/heatmap/engine/ring.ts:175`, `frontend/src/features/heatmap/engine/HeatmapEngine.ts:459`.

   **Change:** Exclude empty treatments from reference collection while retaining normal and unconfirmed book columns; add a no-mid-to-normal recovery test.

3. **MINOR — The width tests fail to detect loss of the widened band’s upper half.**

   An in-memory mutation changing `sampleAt`’s limit from `BAND_ROWS` to `1024` leaves **38 existing test bodies passing** across the widening, band-width, binning and reference tests. Nevertheless, an ask of 47 at row 1600 changes from a correct sample to `null`. The supposed end-of-band test still exercises the former 1,024-row boundary.

   **Citations:** `frontend/src/features/heatmap/engine/engineBandWidth.test.ts:69`, `frontend/src/features/heatmap/engine/engineBins.test.ts:421`, `frontend/src/features/heatmap/engine/HeatmapEngine.ts:629`.

   **Change:** Assert prices and sizes in both newly supported extremes and across the actual 2,048-row boundary.

4. **MINOR — Producer width tests bypass startup and archive wiring, leaving two consequential mutations undetected.**

   Removing the startup width argument leaves the existing startup test green while GC emits 1,024 rows and drops a level 900 ticks from mid. Independently, removing the width argument from `_pack_tier` leaves both new non-default sampler tests green: live frames remain wide, but every stored tier becomes narrow and drops that level. Both mutations were reproduced independently in memory.

   **Citations:** `tests/heatmap/test_band_width.py:24`, `tests/heatmap/test_store_wiring.py:70`, `tests/heatmap/test_sampler.py:813`, `src/booksmart/heatmap/sampler.py:476`.

   **Change:** Exercise actual GC/NQ startup and stored-tier emission with far levels, retaining ES as the narrow control.

5. **MINOR — Reference tests do not enforce the 20-column refresh interval.**

   Changing `REF_EVERY_COLUMNS` from 20 to 1 leaves all six reference tests passing. After 20 initial ref-20 columns, feed 21 individual ref-100 columns with bid 10 and a 30% filter: the intended cadence still reports the bid, while the mutant hides it early and permits collection/sorting on every column.

   **Citations:** `frontend/src/features/heatmap/engine/HeatmapEngine.ts:416`, `frontend/src/features/heatmap/engine/engineRingRef.test.ts:152`.

   **Change:** Add singleton-arrival tests immediately before and at the refresh boundary.

**Checked and clean**

- Mixed-width price preservation, bid/ask endpoints, equal-width identity, no-mid positioning exclusion, and explicit rejection of oversized columns.
- Product-switch isolation, backwards-arrival filtering, and viewport reset on clear/period changes.
- Unmutated GC/NQ and ES producer widths, all stored tiers, dropped accounting, and header-derived storage metadata.
- Seven-stop shader indexing, exposure/clamp order, gamma, filter boundaries, settings migration and uniform plumbing.
- The steady ring increase is correctly **9,830,400 bytes**. Separately, a full legacy/ES page allocates **19,660,800 temporary padding bytes**.
- The 8 MiB raw reply cap still holds; it does not bound database materialisation, which reached **33,718,272 frame bytes** in the widened-frame probe.

The original dataset’s **1.2 rebuilds/day** result was not remeasured; it does not bound the reproduced oscillation. Drawing findings were verified through pinned placement code and shader conditions, without a GPU pixel run.
