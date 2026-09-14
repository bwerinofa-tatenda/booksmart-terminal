# W6 step 2: a per-product price quantum for the heatmap row

**STATUS** — BUILT, and everything reachable without a deploy is done. A, B1 to
B5, C1, C1b, C2, C3, and C4 committed; NQ emits four ticks per row; the mutation
pass is closed at ten mutants and ten killed; O-A's before figure is measured at
**56.69% of NQ levels dropped**. Two things are left and neither is code. O-A's
after figure needs a deploy this step forbids, so BUILT is where it closes. **The
package-close review is IN** (`f10a728f`), and its findings are closed: D561 at
`12a7b4b9` fixes the band-width unit error the two measurement scripts carried,
`3c922b97` corrects two client comments, and three false claims in this file are
corrected in place with the wrong versions kept visible. No migration. ~~Nothing
deployed.~~ ✅ **DEPLOYED 2026-09-12 in `4bff57c6`** (image
`2026-09-12T19:14:21Z`), measured 2026-09-13: `6ba76b96`, `12a7b4b9`, `f9c5f7e3`,
`46520b6e` and `3c922b97` are ancestors of it, the running NQ container carries
`heatmap_price_per_row=4` at `products/nq.py:140`, and stored tier-0 columns flip
to `band_ticks` 8192 for NQ at 19:15:05Z and 2048 for ES at 19:15:06Z. That deploy
was not this step's; it carried the whole of `main`. O-A's after half now needs
open-market tape, not a deploy (O-A). Its probe is written and checked, and runs
at tonight's 22:00Z reopen (NEXT). ⛔ **It did not run on 2026-09-13**: the session
that owned it sat on the account usage limit until 00:00Z on 09-14, past the
21:50Z start. ~~tonight's 22:00Z reopen~~ **Next window: Monday 2026-09-14,
started at 21:50Z for the 22:00Z daily reopen** (NEXT). A self-timed container
already waits for it, so only the recording is left, from about 23:05Z (NEXT).
**LAST UPDATED** — 2026-09-14 10:13:54Z (pasted), the self-timed probe container.
**DECISION** — D557, and D560 for one flake found on the way.

## STATUS block

**STATUS**: both halves are complete, committed, and measured. Section A, B1 to
B5, C1, C1b, C2, C3, and C4 are all in. The stored format carries the quantum at
offset 8, and it is no longer inert: `ProductSpec.heatmap_price_per_row` feeds
both `encode_column` call sites, NQ asks for 4, and GC and ES stay at the default
1 without either file being touched. So NQ's band is now 2,048 rows of four
ticks, 8,192 ticks, which is four times the reach W6 step 1 left it with. C4 is
closed at ten mutants and ten killed. **O-A's before figure is measured**: NQ
discards 56.69% of the levels it is offered, mean 849.1 per column over 290,420
tier-0 columns, so the number this step exists to move is a majority of the book.
Its after figure only exists once quantum-4 frames are being written, which needs
a deploy, so **the step closes at BUILT and criterion 4 stays half-taken by
construction**. ~~Nothing is deployed and nothing in this document has been
deployed.~~ True on 2026-09-11 and false since the deploy of 2026-09-12 carried
all of it (top STATUS). ✅ **The package-close review is IN and its findings are closed.** The
first leg died on a session limit having written no findings (`31f555b4` is that
loss, kept as a record); the fresh leg dispatched at 02:07Z reported to
`docs/heatmap-price-per-row-phase-review-2026-09-11-rev2.md`, saved at
`f10a728f`, with a fix-first verdict on F1 alone: 11 raw findings, 4 verified, 7
refuted. F1 is **D561**, red `3302f53f`, green `12a7b4b9`, allocation
`18fc70f3`. F2 and F3 are client comments, `3c922b97`. F4 and two more false
claims are corrected in place below, with the wrong versions kept visible.

**LAST UPDATED**: 2026-09-13.

**DONE**:
- W6 step 1, the ES band widening, is live in the repo and pushed: red
  `08edf594`, green `f9c5f7e3`, log `129f807b`. All three products now ship
  `heatmap_band_rows=2048`. That step is closed and this one does not revisit it.
- This spec, its `docs/work-inventory.md` D557 row, and the two corrections it
  forced in `tasks/heatmap-range-colour-2026-09-05.md`, committed path-scoped as
  `489908f2`. The premises below are measured against the working tree today.
  Gates on that commit: the pre-commit hook passed, and
  `python -m ruff check --no-cache src scripts tests` returned `All checks
  passed!` at exit 0. The D557 row was verified in the committed blob rather
  than the working tree, at `git show 489908f2:docs/work-inventory.md` line 585,
  four columns, sitting between D556 and D473.
- The suite gate on that commit needed attribution before this step could
  proceed, and it is now settled as GREEN. The first run returned `117 failed,
  7791 passed` and the STOP condition on a pre-existing red held the build. All
  117 were transient: a peer's mutation pass was live in this shared working
  tree, M10 of a 20-mutant set, each mutant alive about 25 seconds behind a
  `finally` that restores it. Three independent full-suite samples reconcile at
  exactly 7908 non-skipped tests, so all three ran the same collection, and the
  third one, captured at the OS level with no filter in front of it, returned
  `7908 passed, 1 skipped, 26 deselected in 232.11s` at exit 0. Ruled out along
  the way and recorded so nobody re-derives it: `cmd`'s
  `set PYTHONPATH=src && ...` really does set the variable to `'src '` with a
  trailing space, and Windows resolves it anyway, so the suite was never
  measuring the sibling repo that the editable install would otherwise point at.
- **A1, the prefactor, `155e9de8`.** `binTicks` to `binRows` on `HeatmapEngine`
  and `uBinTicks` to `uBinRows` in the GLSL, nine sites across three files.
  Gates: `npx tsc -b` exit 0, `npx vitest run` 196 files and 2649 tests passed,
  exit 0. **Resilience finding: no assert moved.** Six assertions in
  `engineBins.test.ts` follow the renamed symbol and every asserted value is
  unchanged at 1, 10, 64, 41, 1 and the phase modulo, so nothing was coupled to
  the old structure. The GLSL declaration and the `getUniformLocation` string
  were compared directly as well, because jsdom has no WebGL2 and no unit test
  executes a line of the shader, so a disagreement between those two would leave
  `uniform1i` writing to `null` and pass every gate silently.
- **B1, the red, `e0ff1357`.** One file, 20 insertions. Verified red for the
  stated reason: `1 failed | 14 passed`, `AssertionError: expected undefined to
  be 1` at line 234. The golden-fixture licensing test in the same file still
  passed, which proves the `setUint32(8, 0)` to two-`setUint16` split in
  `packFrame` is byte-identical on a frame whose quantum is zero.
- **B2, the green, `59e74fda`.** 11 files, 23 insertions, 7 deletions. Gates:
  `npx tsc -b` exit 0, `npx vitest run` 196 files and **2650** tests passed,
  exit 0, which is one more than A1 measured and is B1's. Two things worth
  carrying forward. The field is **required** on `Bkh2Header` rather than
  optional, because a threading site reading `undefined` would do NaN arithmetic
  and draw a plausible wrong band, and required turns that into a compile error
  instead: `tsc` named ten test files before any of them ran. Those ten edits
  are arranges, each adding `price_per_row: 1`, and no assertion or fixture
  value moved, so they are not the change-detector signal a prefactor looks for.
- **B3, the red, `e7a3e26e`.** One new file,
  `frontend/src/features/heatmap/engine/engineQuantum.test.ts`, 233 lines, eight
  arms, every one at the engine seam rather than at a module's own signature.
  Constants: `TICK` 0.25, `Q` 4, `MID_TICK` 80,000, `BASE_ROW` 18,976,
  `BASE_TICK` 75,904, `VIEWPORT_BASE_ROW` 17,952. Its fixture keys levels by
  ROW, not by tick, which is what makes an arm fail on a site that read a tick.
- **B4, the green, `94dec8df`.** 10 files, 192 insertions, 97 deletions. Six
  production modules and the four test files whose arranges follow the
  signatures. Gates: `npx tsc -b` exit 0; the B3 file green at **8 of 8**; and
  the whole of `src/features/heatmap`, 33 files and 401 tests, passed on a quiet
  host. Three things worth carrying forward.
  - **Five of the seven sites take the quantum as a parameter; two take it off
    an engine field, and the spec's own clause is what admits them.** B4 says
    "no engine-wide field that a stale column could read". `binPhase` reads no
    column at all and `sampleAt` reads a `RingSlot`, which carries no header
    (`ring.ts`), so a field is the only source available at those two. DQ4's
    clear-on-change is precisely what makes a stale column impossible there, so
    the qualifying clause is satisfied rather than waived.
  - **The parameters are required, not defaulted, and that was the deliberate
    trade.** A `pricePerRow = 1` default costs zero arrange edits; it also hands
    a forgetting caller a silent 1, which is an invisible 4x over-restage from
    `needsReDerive` and, from `viewportBaseFor`, a base that is not a multiple
    of the quantum, which breaks `mapColumn`'s single-memcpy alignment. Both are
    the confident-wrong-answer class this whole step exists to prevent.
    Required turns them into compile errors. Same defence B2 made for the header
    field, and §12 is explicit that an ARRANGE edit is not the change-detector
    signal.
  - **`clear()` deliberately does not reset `pricePerRow`.** The quantum is a
    product property, `viewportBaseTick` goes null on a clear so `viewForPrices`
    returns the whole-texture default anyway, and resetting it would make the
    next ingest see a spurious change and clear a second time. Verified there is
    no observable difference.
- **Five full-suite failures on this commit are the host, not the change, and
  the control is quantitative rather than a judgement.** `npx vitest run` over
  all 197 files returned `5 failed | 2645 passed` twice, every failure a
  `Test timed out in 5000ms` in a React wiring test and not one an assertion.
  All five live under `src/features/heatmap`, and that directory alone returned
  `33 passed (33)`, `401 passed (401)` on a quiet host, the two named files
  among them. The numbers: heatmap-suite environment time is 195.65 s quiet
  against 1302.21 s loaded, a factor of 6.7, and the marginal test passes in
  780 ms quiet, so 780 ms x 6.7 is 5.2 s against a 5,000 ms default and it tips
  by about 4%. A loaded run also produced an `lstat` errno -4094 inside
  `node_modules/jsdom`, which is not a test failure at all. Recorded as O-C.
- **B5, the mutation pass, `f4cb8082`.** 4 files, 137 insertions, 5 deletions.
  **22 mutants, 16 killed by the eight B3 arms, 6 survived**, every mutant
  reverted. All six survivors were re-derived rather than accepted as
  equivalent, and all six turned out to change behaviour at quantum 4: each was
  unkillable only because no arm drove its path there. Six new arms close them,
  and each was verified by re-applying its own mutant and confirming that arm is
  the ONLY failing test, six separate runs of `1 failed | 219 passed`.
  - ⚠️ **Enumerating mutable EXPRESSIONS rather than sites is what turned up
    four of the six, and a pass planned off the site list would have missed
    them.** B4's seven sites hold **20 quantum-bearing expressions**:
    `viewportBaseFor` alone carries three divides, two multiplies and a default
    argument, and each is a separate way for rows and ticks to be confused. A
    per-site pass mutates one expression each, reports seven kills, and reads as
    a clean sheet.
  - **Killed, mutant to the arms that caught it.** M1 arm 1; M2 arm 7; M3 arm 6;
    M4 arm 3; M5 arms 1, 2, 3, 5; M6 arms 1, 3; M9 arms 4, 5, 6; M10 arms 1, 3,
    7; M13 arms 4, 5, 6; M14 arms 4, 6; M15 arm 5; M16 arm 5; M17 arms 1, 3, 7;
    M19 arm 8; M21 17 arms across four files; M22 7 of the 8. **M21 is the
    reassuring one**: the most widely-read expression in the change is also the
    most heavily pinned, which is the answer to whether F3's shape bites here,
    and it does not.
  - **Survived, why no existing arm could reach it, and the arm now written.**

    | Mutant | Expression | Why unreachable | New arm |
    | --- | --- | --- | --- |
    | M8 | `mapColumn.ts` `srcStart` divide | arms 1 to 5 run at quantum 1, where the divide is identity | `mapColumn` arm 6 |
    | M7 | `mapColumn.ts` `dstStart` divide | same, and only one of the two clips can be nonzero, so arm 6 cannot reach this one | `mapColumn` arm 7 |
    | M11 | `reDerive.ts` early-return `* pricePerRow` | the engine never produces `lowest > highest`; it needs the ring holding 11,024 rows of distinct bands, 16,384 ticks past the texture at this quantum | `reDerive` arm 13 |
    | M12 | `reDerive.ts` `unionHi` default | the engine's only call passes all four arguments, and arm 9 exercises the default at quantum 1, where a band in rows and a band in ticks are the same 2,048 | `reDerive` arm 14 |
    | M18 | `HeatmapEngine.ts` `anchorUnion` `hi` | the band round-trip cancels exactly, so the multiply is observable only as a disagreement between two formulas. Recorded as O-E | `engineQuantum`, "unions the band the RING holds" |
    | M20 | `HeatmapEngine.ts` mixed-page filter | B3's quantum-change arm changes quantum BETWEEN two ingests, where DQ4's clear alone is sufficient; only one batch carrying both quanta reaches the filter | `engineQuantum`, "drops the other quantum from a MIXED page" |

  - **The M20 arm needs a positive control and that is not padding.**
    `columnCount === 1` is also what keeping the stale one-tick frame and
    dropping the arriving one would report, so the arm samples the survivor and
    asserts WHICH one it is.
  - **`anchorUnion`'s docstring was false and is corrected in the same commit.**
    It claimed the arriving column reaches the ring before the rebuild is
    decided; C1c's batch pre-pass made that false, because `position` runs once
    up front, so the union spans the PREVIOUS ingests only and it is the
    `lastAbsIdx` guard at the call site that makes it non-empty. A true property
    resting on a false reason, and it is the exact fact the M18 arm turns on,
    which is why it was fixed here rather than noted.
  - Gates: `npx tsc -b` exit 0; `npx vitest run src/features/heatmap/engine`
    **20 files and 220 tests** passed, against 214 before. **No production logic
    changed**: the 12 changed lines in `HeatmapEngine.ts` are all comment, and
    the other three files are tests.
- **C1, the red, `294d13fc`.** One file, 152 insertions, six arms, all six
  failing. Five fail on `encode_column() got an unexpected keyword argument
  'price_per_row'`; the sixth, which is the one that pins DQ1's discriminator,
  fails on `assert 0 == 1` at offset 8, so the current encoder is measured
  writing the legacy zero rather than assumed to. Gates on the commit: the
  pre-commit hook passed, `python -m ruff check --no-cache` on the file returned
  `All checks passed!` at exit 0, and `scripts/comment_budget.py` exit 0. The
  eleven pre-existing arms in the file all still pass, which is what says the
  new arms are additive. Three arms pin DECISIONS and not plumbing: DQ3 as the
  divisibility property three client sites depend on rather than as one snapped
  number, DQ2 as MAX with an explicit assertion that the row is not the SUM, and
  the band spanning `row_count` ROWS, which is the arm an encoder that kept a
  tick offset as its row index fails and is the reach the whole step buys.
- **C1b, the red, `f6941e54`.** One file, 22 insertions, one arm. C1 pinned the
  ENCODER never writing a zero and left the DECODER's reading of one unpinned,
  which is behaviour rather than plumbing, so it went in as its own red instead
  of riding into the green. Verified red for the stated reason: `AttributeError`,
  `DecodedHeader` has no attribute `price_per_row`. The arm builds its legacy
  frame by zeroing bytes 8 and 9 of a freshly encoded one rather than by reading
  the golden fixture, because C2 regenerates that fixture with a 1 there and it
  stops being a legacy frame; and it asserts the decoded levels equal the same
  frame read normally, which is what says the legacy path is the IDENTITY rather
  than merely non-empty. Read as a bare zero the failure is not an off-by-one:
  a row index multiplies out to nothing and every level in the stored archive
  decodes onto `base_tick`.
- **C2, the green, `ff1ae65c`.** 5 files, 49 insertions, 19 deletions.
  `_HEADER` is `<4sBBHHHQiHHiHHBBH`, still **40 bytes**, so no version bump and
  no migration. All seven new arms pass and the eleven pre-existing ones in the
  file still do. Gates: `tests/heatmap` **162 passed**; the whole Python suite
  **7957 passed, 1 skipped, 26 deselected** in 208.95 s at exit 0;
  `python -m ruff check --no-cache src scripts tests` `All checks passed!` at
  exit 0; `npx tsc -b` exit 0; `npx vitest run src/features/heatmap` **33 files
  and 407 tests** passed. Four things worth carrying forward.
  - 🔑 **The fixtures moved by exactly ONE byte, byte 8, and that was measured
    rather than assumed.** Success criterion 2 predicted bytes 8-11; bytes 9,
    10 and 11 were zero before and are zero after, because the u16 quantum's
    high byte and the surviving u16 `reserved0` are both zero. **`base_tick` is
    untouched in both frames, which is the evidence that DQ3's snapping is the
    IDENTITY at quantum 1** and not merely believed to be. The regenerator
    refused to write unless the diff was confined to 8-11, so a moved
    `base_tick` would have failed closed instead of being committed as fallout.
  - **The comment budget refused the first attempt at 51%, 22 of 43 added
    lines, and the fix was the rule rather than the pragma.** Two comments
    carried the *consequence* as well as the why, and both consequences are
    already in the record: DQ1's is in `f6941e54`'s message, DQ2's is in DQ2
    below. Cutting them to the non-derivable why alone took the change to 20 of
    41. No `# budget:` line was written, because none was earned.
  - **`decode_column`'s re-keying is a lossy contract now and says so.** A
    level's key is the absolute tick of its ROW's low edge, so above quantum 1
    the row covers `[tick, tick + price_per_row)` and the tick a contributing
    order sat on is not recoverable. Safe because every `decode_column` and
    `decode_header` call site in the repo is under `tests/`.
  - **The header-only frame carries the quantum too**, and A-D10 does not
    exempt it: a no-mid bucket packing 0 while live frames pack 4 would trip
    DQ4 and clear the client ring on every quiet bucket.
- **C3 red, `c628ba3d`.** 4 files, 176 insertions, 3 deletions. Nine new arms
  across `test_band_width.py`, `test_sampler.py`, `test_store_wiring.py` and
  `test_heatmap_history_action.py`. Measured **13 failed, 125 passed**, and every
  failure was verified against its stated reason with `--tb=line`: six
  `AttributeError: 'ProductSpec' object has no attribute
  'heatmap_price_per_row'`, four `TypeError: ColumnSampler.__init__() got an
  unexpected keyword argument 'price_per_row'`, and two value failures naming
  their own subjects, "the sampler was built at quantum 1, the product asks for
  3" at `test_store_wiring.py:319` and "band_ticks is row_count times the frame's
  own quantum, got [1024, 1024]" at `:1340`, plus the websocket arm. Ruff clean,
  comment budget exit 0.
  - **Four of the 13 are PRE-EXISTING arms in `test_band_width.py`, and that was
    predicted rather than fallout.** That file's `_column` helper claims to pack
    "at the product's own band", and once the band is rows times ticks the helper
    cannot pass rows alone, so all four of its callers go red on the missing
    field. The red commit message carries the split, 9 new and 4 pre-existing, so
    the count is legible from git and not only from here.
  - **The C2 arm set was read BEFORE this red was written**, which is what held
    C3's claim to one sentence. `test_column.py:336-510` already carries eight
    quantum arms over the codec, `test_base_tick_snaps_to_the_row_grid` among
    them, so C3's arms are about WIRING only and re-pin no byte. Four or five
    duplicate codec arms went unwritten because of that read.
  - `NQ_FAR_TICK` is `MID_TICK + 3001` and not +3000 on purpose, so a row's low
    edge is not also the level's own tick, and D557's lossy re-keying shows up in
    the expectation instead of being true by arithmetic accident. The file's
    existing `FAR_TICK = 500_900` is divisible by 4, so the pre-existing NQ arm
    passes for a structural reason rather than a lucky one.
- **C3 prefactor, `b7ba140a`.** One file, 12 insertions, 2 deletions.
  `band_origin(mid_tick, row_count, price_per_row)` in `column.py`, called by
  `encode_column` and then by the sampler's `scale_ref` window, so DQ3's formula
  has one home rather than two copies free to drift. **Resilience finding: no
  test moved.** `tests/heatmap/test_column.py` 18 passed and
  `git status --porcelain -- tests/` empty, which is both the measurement and the
  evidence that nothing was coupled to the inlined form. Behaviour preservation
  is shown FIRST, per D497, because a test edit here would otherwise have two
  possible causes and the edit alone cannot separate them.
- **C3 green, `6ba76b96`.** 6 files, 24 insertions, 5 deletions. Gates: the whole
  Python suite **7964 passed, 1 skipped, 26 deselected** in 201.30 s at exit 0;
  `tests/heatmap tests/websocket` **507 passed**;
  `python -m ruff check --no-cache src scripts tests` `All checks passed!` at
  exit 0; comment budget exit 0. No frontend gate, because C3 touches no
  `frontend/` file. Three things worth carrying forward.
  - ⚠️ **The green could not land in pieces, and the reason is a `try/except`.**
    `main.py`'s `ColumnSampler` construction sits inside a
    `try/except Exception` that logs `heatmap_sampler.startup_failed` and returns
    `None`, so committing `main.py` before `base.py` declares the field would
    have DISABLED the heatmap sampler on all three products with nothing raising.
    A file-by-file sequence had already been offered to the peer session holding
    `products/`; it was withdrawn rather than shipped.
  - ⚠️ **A SECOND test double needed the keyword and no grep could find it.**
    `_DyingSampler` at `test_store_wiring.py:715` replaces `ColumnSampler`
    through `monkeypatch.setattr`, so a grep for `ColumnSampler(` does not return
    it, and `test_started_sampler_attaches_the_callback_it_is_given` failed on
    `TypeError: _DyingSampler.__init__() got an unexpected keyword argument
    'price_per_row'` after the sampler was already green. Per D497 that ARRANGE
    edit is not a change-detector signal.
  - `price_per_row` is **keyword-only** on `ColumnSampler`, first after the `*`.
    A positional-or-keyword insertion after `row_count` would reinterpret a
    fourth positional argument as the quantum instead of `interval_ms`. No call
    site passes four positionals today, so the keyword buys nothing except
    closing a silent-corruption failure mode for free.

- **C4, the mutation pass. Ten mutants, ten killed, and the whole set was run
  TWICE.** The driver, the arm it forced and the flake it turned up are below.
  Gates on the arm commit `7098fbae`: `tests/heatmap/test_sampler.py` 78 passed,
  comment budget exit 0, test hygiene exit 0. Gates re-run at the close:
  `tests/heatmap tests/websocket` **508 passed**, the whole suite **7965 passed,
  1 skipped, 26 deselected in 208.94 s** at exit 0, and
  `python -m ruff check --no-cache src scripts tests` `All checks passed!`.
  - **The pass ran in a DETACHED WORKTREE and not in this tree, and the reason
    was measured earlier in this same task.** A peer's live mutants produced the
    117 transient failures recorded above and cost a full re-derivation, so
    doing that to a peer would repeat a failure already paid for.
    `git worktree add --detach` at `7098fbae`, baselined at **507 passed** to
    prove the worktree matched the main tree before any verdict from it was
    trusted.
  - **The driver is LINE-NUMBER based rather than string based, and that is
    forced rather than stylistic.** `sampler.py:202` and `:514` are
    byte-identical lines, so a string replace cannot target them separately and
    would mutate both at once, which would report one mutant while applying
    two. Each mutant asserts the pristine line before replacing it, restores in
    a `finally`, and reads and writes with `newline=""` so a CRLF file is not
    silently reflowed.
  - ⚠️ **M7 SURVIVED the first pass, and it is a real gap rather than an
    equivalent mutant.** Replacing `band_origin` in `_recompute_scale_ref` with
    the pre-D557 `mid_tick - row_count // 2` left all 507 tests green, so the
    window's STARTING tick was carried by nothing. At mid 20,000 with 512 rows
    of 4 ticks the snapped origin is 18,976 and the unsnapped one 19,744, so the
    mutant's window is the same 2,048 ticks shifted 768 up the band and the old
    arm's levels at 20,000 and 20,500 sit inside either one. The shifted window
    drops the band's bottom 192 rows and reads its p99 over 768 ticks the frame
    does not carry.
  - **The arm that closes it, `7098fbae`, was derived to a NUMBER before it was
    written.** `_recompute_scale_ref`'s p99 is `ceil(0.99 * len) - 1`, so a
    900-lot at 19,000, inside the snapped window only, gives a pool of
    `{10, 900}` and 900 with the correct origin against `{10}` and 10 under the
    mutant. It discriminates on a COMPUTED p99 rather than an attribute read.
  - 🔑 **Both scale_ref arms are kept, and the whole set was re-run to prove the
    new one did not unpin the old.** M6 narrows the span to 512 ticks, which
    still contains 19,000, so it survives the new arm and dies on the width arm;
    the two are complementary. On the re-run all ten died, each by its predicted
    arm.
  - ⛔ **The pass turned up ONE unpredicted observation and it was a
    pre-existing FLAKE, now fixed: D560, `a2e98533`.** Two clock arms
    hand-advanced the fake monotonic while `run()` anchored its grid to the real
    wall clock, which is the incoherent pair `_Clock`'s own docstring warns
    about. Drift at slot k is `-((1000 - T mod 1000) + k * 1000)` and both arms
    stop after slot 1, so the 2,000 ms re-anchor needs
    `int(time.time() * 1000) % 1000 == 0`, about 1 run in 1,000. A plugin
    snapping `time.time()` down to whole seconds pins that phase and made it a
    deterministic red at `2 failed, 76 passed`, naming exactly the two arms the
    grep had predicted; `78 passed` after the fix under the same plugin, and
    `78 passed` on the control with no plugin. **It is independent of D557**:
    the arm reads no quantum and the red reproduces with no mutant applied, so
    M3 was the bystander that surfaced it. The twelve arms freezing an
    `epoch_ms` literal were deliberately NOT swept, because at
    `interval_ms=50` drift is `-50*(k+1)`, 2,000 ms first arrives at slot 40,
    and the longest of them stops at 20 sleeps.

**NEXT**: **the build is DONE, C4 is closed, O-A's BEFORE half is measured, and
the package-close review has REPORTED and is closed out. Nothing is running.**
What remains of criterion 4 is the AFTER half. It cannot be taken here, but the
reason has narrowed: it needs either a deploy, which criterion 5 forbids, or a
paired counterfactual through `probe_column_stream.py` whose three preconditions
are not met. So the step stays **BUILT**; the two criteria are in tension by
construction rather than by oversight. Both routes and their traps are in O-A.
🔀 **2026-09-13: the deploy has happened, and not by this step** (top STATUS).
~~NEXT is now `scripts/probe_column_stream.py` after the 22:00Z reopen, quantum 1
against quantum 4 on the same snapshot, per O-A's second route.~~ **Wrong
instrument, corrected 2026-09-13 14:40Z.** That script runs ONE sampler at its
default `row_count` of 1024 and quantum 1, so it can't pair and doesn't measure
the shipped band. Do not read the post-deploy rows in `public.heatmap_columns`
as the after figure: until the reopen they are closed-market zeros (O-A step 1).

**The paired probe is `tasks/heatmap-oa-paired-probe-2026-09-13.py`.** Two
production `ColumnSampler`s share one `OrderBook`, take the band and the quantum
from `products/nq.py`, and are sampled back to back on every 50 ms slot with no
await between them. It reports live and tier-0 `dropped` at quantum 1 and 4, a
mid-mismatch count that must be 0, and the production-twin SQL for its own
window. It lives under `tasks/` so that committing it before the redeploy leaves
the suite-coverage diff at zero. Checked two ways on 2026-09-13:

- host smoke test, three levels per side at 0, 2,000 and 5,000 ticks from mid:
  predicted `dropped` 4 at quantum 1 and 2 at quantum 4, `level_count` 2 and 4,
  and all four read exactly that, live and tier-0
- dry run in `booksmart-booksmart-nq` at 14:36Z: it connected, read band 2048 and
  quanta 1 and 4 off the spec, and exited 1 on 0 MBP messages, as a closed
  market should

⛔ **Missed on 2026-09-13, rescheduled to Monday 2026-09-14 at 21:50Z.** The
session that owned the run was on the account usage limit until 00:00Z, and
running it now, mid-session, would get no snapshot image and measure only a
LOWER BOUND. The 21:50Z start exists so the 1,800 s seed wait spans a reopen,
and a daily reopen works as well as Sunday's: the re-seed evidence in step 2 is
from Thursday 2026-09-10 22:00Z, a daily reopen. c5 released its host hold by
message shortly after 00:19Z on 09-14 (it named 00:3xZ, which is ahead of the
clock at the time and is not quoted as a stamp), so no known hold blocks a
`docker run` then; re-check `ListAgents` and any peer claim before starting. Step 1's "tonight's
deploy" is done (`4063a247`, FREEZE OFF sent 2026-09-13 19:22Z), and the
running `booksmart-booksmart-nq` image carries the quantum and D561.

✅ **Steps 1 and 2 are DONE, and the run needs no session at 21:50Z.** Parked under the
usage close-out (`tasks/usage-close-2026-09-14.md`), so it can't depend on a session still having
usage tonight. 7b launched the container at 10:08:20Z on 2026-09-14 with a shell loop in front of
the probe, so it sleeps in 30 s steps until 21:50:00Z (epoch 1789422600) and then runs the step 2
command unchanged:

```powershell
$target = [DateTimeOffset]::Parse('2026-09-14T21:50:00Z').ToUnixTimeSeconds()
$sh = 'while [ $(date +%s) -lt ' + $target + ' ]; do sleep 30; done; exec python /probe/heatmap-oa-paired-probe-2026-09-13.py NQU6 CME 3600 1800'
docker run -d --name booksmart-probe-oa --network booksmart_default -v "C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\tasks:/probe:ro" -e NATS_URL=nats://nats:4222 booksmart-booksmart-nq sh -c $sh
```

Checked after launch: status `running`, image `sha256:b4cc7480…`, the command as above,
`/probe/heatmap-oa-paired-probe-2026-09-13.py` visible inside, and the container clock on UTC. The
front symbol `NQU6` is step 1's reading on 2026-09-13 and was not re-read. The probe runs production's
image: `docker inspect` gives `sha256:b4cc748050779b3f…` for both `booksmart-probe-oa` and
`booksmart-booksmart-nq-1`, the latter created 2026-09-13T19:19:50Z by the `4063a247` deploy (the
permission classifier refused the first attempt at this check and allowed the second). **What is
left is steps 3 to 5**, from about 23:05Z, by any
session, within 7 days, because `public.heatmap_columns` keeps 7 days and step 4's statement reads
it. If the container is gone or exited before 21:50Z, the run did not happen; re-run step 2 at the
next daily reopen.

**Run it like this, from host PowerShell, and not before 21:50Z:**

1. Only after tonight's deploy is done (FREEZE OFF) or ruled out. Confirm the
   front symbol first; it read `NQU6` at 14:31Z:
   `select distinct instrument from public.heatmap_columns where tier = 0 and instrument like 'NQ%' and ts > now() - interval '1 day';`
2. Start it detached, so it is subscribed before the reopen:
   `docker run -d --name booksmart-probe-oa --network booksmart_default -v "C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\tasks:/probe:ro" -e NATS_URL=nats://nats:4222 booksmart-booksmart-nq python /probe/heatmap-oa-paired-probe-2026-09-13.py NQU6 CME 3600 1800`
   The arguments are symbol, exchange, 3,600 s measured, and up to 1,800 s of
   waiting for a seeded book. Starting early is the point. Production's NQ book
   re-seeded inside the first minute of the 2026-09-10 22:00Z reopen: 0 of 300
   tier-0 columns were seeded in 21:55-22:00Z and 288 of 300 in 22:00-22:05Z.
   A listener that is already subscribed gets the same image, and the probe
   prints `snapshot image received` when it does. Without one it prints a
   LOWER BOUND warning and measures anyway.
3. Once `docker inspect booksmart-probe-oa --format '{{.State.Status}} {{.State.ExitCode}}'`
   reads `exited`, run `docker logs --tail 200 booksmart-probe-oa`. That is about
   23:05Z, or 23:25Z if no image seeded the book and it measured after the full
   wait. Exit 0 is a measurement and exit 1 names why there isn't one. The report
   is under 40 lines, and its second-to-last line is a SQL statement.
4. Run that statement through
   `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "<sql>"`.
   It returns production's stored quantum-4 figure for the identical window,
   which is also the deploy route's after figure, and its gap to the probe's
   quantum-4 arm is how far the probe's book sits from production's.
5. Record both figures with their denominators in O-A, then
   `docker rm booksmart-probe-oa`.

✅ **REPORTED 2026-09-11.** The fresh `opus-phase-reviewer` leg finished and its
report is `docs/heatmap-price-per-row-phase-review-2026-09-11-rev2.md`, saved at
`f10a728f` before anything was acted on. **Fix-first verdict on F1 alone: 11 raw
findings, 4 verified, 7 refuted.** All four verified findings are now closed.

- **F1, the only defect in code**: a frame's band is `row_count * price_per_row`
  TICKS and two offline scripts had it as `row_count`, which is a ROW count.
  **D561**, allocation `18fc70f3`, red `3302f53f`, green `12a7b4b9`. Ten mutants
  applied, ten killed. Full suite `8001 passed, 1 skipped, 26 deselected` at exit
  0, ruff `--no-cache` clean. Two of the ten needed re-derivation rather than
  acceptance as equivalent, and both turned out to be reachable.
- **F2 and F3, client comments**: `3c922b97`. `priceWindow` claimed the divide is
  exact because DQ3 snaps both terms to the row grid, and only one term is on
  that grid; `HeatmapEngine`'s DQ4 comment framed a mixed history page as
  transient when retention is 7 days.
- **F4, and two more false claims the review surfaced**, corrected in this file
  with the wrong versions kept visible: DQ2's "the colour calibration does not
  move", §B6's "every call site is under `tests/`", and the answer I gave Q2
  about the after half needing a deploy.
- **Q1's gap is recorded in two places now**: the stored
  `public.heatmap_columns.level_count` changes denominator mid-column for NQ and
  is recoverable only from the co-stored `band_ticks`. O-A step 2 and D561's row.

⛔ **DIED 2026-09-11: the dispatched `opus-phase-reviewer` hit a session limit
and left NO findings. The review is still owed, and the push stays blocked.**
The leg terminated on HTTP 429, `You've hit your session limit · resets 4am
(Africa/Harare)`, which on this host is 02:00Z. Its last emitted line was "Now
the client side. Let me extract the key frontend files at the review revision",
so it had gone through the backend pass in its own context and was moving to the
client.

⚠️ **That last line is the trap in this record, so read it carefully: the backend
pass reached the leg's CONTEXT and never reached the DISK.** The `ls` below
returns a file, and the file holds a skeleton: `CHECKED: nothing yet`,
`CONFIRMED: nothing yet`, `(none recorded yet)` under both headings. The brief
told it to write findings as it found them, for exactly this outcome, and it
wrote the skeleton and then nothing. So **none of the backend pass is banked**,
and a resume would be recovering nothing that exists. This is the loss the
standing rule names as an incident rather than a schedule item.

- **The replacement is a FRESH dispatch, not a resume**, per
  `resume-a-dead-agent-or-dispatch-fresh.md`: a resume replays the context that
  hit the limit, so the retry is *less* likely to survive than the first attempt
  was. **Same scope, not a narrowed one**, since nothing is banked to exclude.
  It gets its **own report path**, so this record is not overwritten by the
  thing that replaces it.
- ✅ **RE-DISPATCHED 2026-09-11 at 02:07Z**, six minutes after the limit reset,
  to `docs/heatmap-price-per-row-phase-review-2026-09-11-rev2.md` with its own
  `!docs/` negation. **That path is the live one; the path below is the dead
  leg's record and must not be written to.** Everything else in this block still
  describes the fresh leg unchanged: same commit under review, same code range,
  same scope, same reason it is due.
- **Logged before the dispatch rather than after it**, deliberately. This file is
  one of the leg's inputs, and a brief is not edited under a running leg, so the
  record goes in first and the agent id is not carried here.
- **One thing the dead leg did leave** is worth keeping: its toolset probe is a
  fresh sighting of the intermittent Bash no-op (D484) on 2026-09-11, and the
  standing preflight caught it unprompted and routed the leg to PowerShell. That
  is the second recorded instance of that mitigation firing on its own.

⚠️ **DISPATCHED 2026-09-11: `opus-phase-reviewer` on the package close.** Logged
here in the turn it happened, because a running agent is the one piece of state a
resume cannot rebuild from the tree. **The four facts below are unchanged and are
what the fresh dispatch is built from; only the report path moves.**

- **Report path**: `docs/heatmap-price-per-row-phase-review-2026-09-11.md`, with
  its `!docs/` negation added to `.gitignore`, since `docs/*` is ignored.
- **Commit under review**: `08b287ec`. Findings cite lines against that
  revision, so resolve a citation with `git show 08b287ec:<path>` rather than by
  opening the working copy, which will have moved.
- **Code range**: `155e9de8` (A1, the prefactor) through `7098fbae`, plus
  `a2e98533` for the flake fix. The task, inventory, and ledger commits after
  that carry no code.
- **Scope**: W6 step 2 only. The BKH2 header quantum, `band_origin`, the two
  `encode_column` call sites, the store write and envelope per DQ6, and the
  client's `binRows` rename and shader. NOT the W6 step 1 ES widening, NOT GC's
  quantum (O-B, the operator's), NOT the D549 texture ceiling.
- **Did it leave anything behind**:
  `ls docs/heatmap-price-per-row-phase-review-2026-09-11.md`
- **Why it is due even though every gate is green**: the operator's ruling of
  2026-08-28 is that a review fires on the package being finished rather than on
  something feeling wrong, and that a clean inner loop is exactly the condition
  under which nobody asks. Ten mutants at ten killed proves properties of code I
  wrote against tests I wrote; it cannot see a misread requirement or a seam
  never thought of.

**O-A, measured 2026-09-11.** NQ discards **56.69%** of the book levels it is
offered. Frozen window `2026-09-07 06:29:34+00` to `2026-09-10 22:41:00+00`,
`public.heatmap_columns`, tier 0, `band_ticks` 2048: **290,420 columns**,
mean **849.1** dropped per column, p50 **1,294**, p95 **1,409**, and
246,589,475 dropped against 188,391,278 kept. That is the number the step
exists to move, and it is a majority of the book, so criterion 4 has something
real to act on.

⚠️ **`dropped` should fall, and "to near zero" was MY claim rather than D557's.**
This block said D557 claimed near zero; criterion 4 says only that the count
*falls*, and nothing in the spec says zero. The measurement makes near zero
implausible anyway: the concurrent control below puts one doubling of the band at
about 7.5 points recovered, so a 4x reach lands nowhere near 0% unless the level
distribution's tail is far thinner past 2,048 ticks than inside it, which is
**not measured**.

⚠️ **The instrument CHANGES MEANING at the deploy, so do not reuse this
percentage as the after figure.** `level_count` is `len(entries)`
(`column.py:173-177`), the count of distinct `(side, row_offset)` addresses
kept, and at quantum 1 that equals the in-band level count because each tick is
its own row. At quantum 4 it counts ROWS, with up to four ticks collapsed into
one by DQ2's MAX, so `dropped / (dropped + level_count)` silently switches
denominators and the two sides are not comparable. The comparable instrument is
**`dropped` per column**, and the split is on `band_ticks` (2048 before,
`2048 * 4 = 8192` after, by DQ6).

⚠️ **And `dropped` per column needs a CONCURRENT control, because it drifts on
its own.** ES held 1,024 rows across this whole window and changed nothing, and
its mean dropped still rose from 187.9 to 203.2, up 8.2%, purely with book
activity. So an after reading that only compares NQ to NQ measures the tape as
much as the change. ES is the control that was available here and it is the one
to re-use.

✅ **The widening's own effect, control-adjusted, and it is why this is worth
recording rather than just noting a number.** At the `2026-09-07 06:29:34+00`
widening NQ went 66.655% to 56.690% dropped, a fall of 9.97 points, while ES,
unwidened at 1,024 in the same two windows, went 27.474% to 25.039%, a fall of
2.44 points. Subtracting the secular drift leaves about **7.5 points per
doubling** of the band. Two doublings is what quantum 4 buys.
⚠️ Read that as one measured doubling and an extrapolation, not two measurements:
the shape past 2,048 ticks is unmeasured, and **the store cannot answer it**,
because a dropped level is discarded at encode time (`column.py:160` `continue`)
and never reaches the frame. Its position is not recoverable from anything
stored, which is precisely why the after figure needs the deploy.

✅ **The store is enabled and current, checked before the rate was read**, since
an empty result would have meant a dark sampler rather than a clean band:
`HEATMAP_STORE_ENABLED=true` in the running `booksmart-booksmart-nq-1`, and
`now()` 22:41:39Z against a newest NQ column at 22:41:40Z, an age of zero. The
denominator is reported above beside the rate for the same reason.
⚠️ The table is `public.heatmap_columns`, NOT `booksmart_data` (asked of
`information_schema.tables`, per the standing rule that the owning schema is not
derivable from the table's subject), and it is LIVE at about one tier-0 row per
second per product, so an unbounded query returns a different count each run.
That is why the window above is frozen at both ends.

The nine seam sites C4 mutated, kept for the record:

1. `products/base.py`'s default `heatmap_price_per_row: int = 1` to `4`. Kills
   `test_the_quantum_is_per_product_like_the_width` (`test_band_width.py:105`),
   the control arm, and it is the only one separating a product ASKING for four
   from a producer quantising the lot.
2. `products/nq.py`'s `heatmap_price_per_row=4` to `1`. Kills
   `test_the_nasdaq_row_spans_four_ticks` (`test_band_width.py:91`).
3. `sampler.py`'s `self._price_per_row = price_per_row` to `= 1`. Kills
   `test_the_price_quantum_reaches_the_live_frame` (`test_sampler.py:967`).
4. `sampler.py`'s `sample()` argument `price_per_row=self._price_per_row`,
   dropped. Same arm, plus
   `test_the_header_only_frame_carries_the_quantum_too` (`:1010`) for the no-mid
   path through the same call.
5. `sampler.py`'s `_pack_tier` argument, dropped. Kills
   `test_rolled_up_frames_carry_the_quantum_too` (`:993`).
6. `sampler.py`'s `_recompute_scale_ref` `span`, back to `self._row_count`.
   Kills `test_the_scale_ref_window_covers_the_row_space_band` (`:1025`), which
   discriminates on a COMPUTED p99 rather than an attribute read: the pool is
   `[10, 900]` with the fix and `[10]` without it.
7. The same window's `base`, back to `mid_tick - self._row_count // 2`.
   ⚠️ **This read "same arm" and it was WRONG: M7 SURVIVED the first pass.** The
   width arm cannot see where the window BEGINS, and
   `test_the_scale_ref_window_starts_at_the_snapped_band_origin` (`7098fbae`) is
   what kills it. The prediction is corrected in place and not quietly replaced,
   because a prediction a mutation pass refutes is the pass earning its keep.
8. `main.py`'s constructor argument, dropped. Kills
   `test_started_sampler_runs_and_carries_both_of_its_live_arguments`
   (`test_store_wiring.py:282`), which is asserted on the constructor rather
   than only through a frame precisely because the `encode_column` grep that
   found section C's sites cannot see that call.
9. `main.py:2025` and `repository.py:179`, each `band_ticks` back to the row
   count alone. They kill different arms:
   `test_the_stored_band_counts_ticks_and_not_rows`
   (`test_store_wiring.py:1313`) for the live header, and the NQ pair inside
   `test_tick_size_and_row_count_are_in_the_reply`
   (`test_heatmap_history_action.py:405`) for the archive envelope. That file's
   pre-existing GC assertion pins neither, since it stays numerically true
   whichever field feeds `band_ticks`.

⚠️ **Mutate at the SEAM and not at the line an arm names** (D497), and re-run
the WHOLE set after each revert: a guard sitting in front of another can revive
a mutant an earlier pass killed.
✅ **Both were done.** Every mutant above sits at a production seam rather than
at an arm's own line, and the whole set was re-run after `7098fbae` landed, where
M6 still died on the width arm. That re-run is the evidence the new guard did not
unpin the old one, and without it the two scale_ref arms would be one arm and one
assumption.

The seven sites C3 was planned around, kept for the record:

1. `products/base.py:674` gains `heatmap_price_per_row: int = 1` beside
   `heatmap_band_rows`. The default is what keeps GC and ES at one tick without
   either file being touched.
2. `products/nq.py:135` sets it to 4, beside that file's `heatmap_band_rows`.
   That one line is D1 and it is the step's only behaviour change on a product.
3. ⚠️ **`main.py:2086` is the third site and §C does not name it.** It is
   `ColumnSampler(...)`'s constructor, taking `row_count=product_spec.
   heatmap_band_rows`, so it is where the value ENTERS the sampler and no
   `encode_column` change can substitute for it. Measured 2026-09-10; the
   `encode_column` grep does not return it, which is why §C missed it.
4. `sampler.py` accepts and stores the quantum, then passes it at the two
   `encode_column` calls, `:190` and `:496`.
5. ⚠️ **`sampler.py:377-382` is A-D11's `scale_ref` window and carries its own
   copy of the band formula in TICK space**: `base = mid_tick - self._row_count
   // 2`, then `base <= tick < base + self._row_count`. Both bounds move to
   `base_row * ppr` and `base + self._row_count * ppr`. **Change the BOUNDS and
   not the population**: `keyed` is keyed by tick and the p99 stays a p99 over
   PER-TICK sizes, because that is exactly the premise DQ2's MAX rests on. A
   per-row pre-aggregation here would quietly invalidate DQ2.
6. `repository.py:179` and `main.py:2025` set `band_ticks` per DQ6, to
   `spec.heatmap_band_rows * spec.heatmap_price_per_row` and
   `header.row_count * header.price_per_row`. No migration: the column is
   already `Integer` (`core/models.py:566`).
7. Then **C4**, the mutation pass. The control arm that carries the whole claim:
   a product left at the `ProductSpec` default still emits quantum 1 with an
   unsnapped-equivalent base, which is what says the quantum is PER PRODUCT
   rather than global.

⚠️ **`reserved1` at byte 37 is NOT free**: it carries `diverged_fraction`
(`column.py`).

⚠️ **WHAT C2 TOUCHED THAT §C DID NOT NAME: three predicted, one not.** Items 1
to 3 were found while writing C1 and written here BEFORE the green, so the
fallout is legible as predicted rather than as breakage. Item 4 was not
predicted and is recorded as missed.

1. **Both golden fixtures change, and the frontend reads the same two files.**
   Success criterion 2 already says a quantum-1 frame differs at bytes 8-11, so
   `tests/fixtures/heatmap/bkh2_golden.bin` and `bkh2_golden_flagged.bin` must be
   regenerated with 1 at offset 8. `frontend/src/features/heatmap/bkh2.test.ts`
   reads both by design ("one artifact, two codecs"), and its `packFrame` already
   writes `spec.pricePerRow ?? 0` at offset 8, so `GOLDEN_SPEC` and
   `FLAGGED_SPEC` each need `pricePerRow: 1` and nothing else moves. That the
   licensing test fires here is the cross-check working, not a problem with it.
2. **`test_header_field_offsets` asserts `<I` at offset 8 is 0** and becomes `<H`
   at 8 equal to 1 plus `<H` at 10 equal to 0. That is an edit to an ASSERT,
   which D497 treats as the change-detector signal, and it is NOT one here: the
   signal only reads that way once the change is shown to be behaviour
   preserving, and C2 deliberately changes the emitted bytes. The assert is
   correctly objecting, which is what it is for.
3. **`decode_column` must re-key levels to `base_tick + row * price_per_row`**,
   the absolute tick of the row's low edge. §C says only to carry the field
   through, and today `column.py:185` adds a bare row offset to a tick base,
   which is exact at quantum 1 and wrong above it. ⚠️ **This item then claimed
   "the keys have no production consumer to break: every `decode_column` and
   `decode_header` call site in the repo is under `tests/`, measured by `Grep`
   over `**/*.py` on 2026-09-10". THAT CLAIM IS FALSE, the package-close review
   found it, and it is kept visible here rather than overwritten.** Re-measured
   2026-09-11 by the same grep over the same glob: there are **four call sites
   outside `tests/`**, at `scripts/probe_heatmap_weekend.py:172`,
   `scripts/probe_column_stream.py:291`, `scripts/heatmap_band_distance.py:45`
   and `src/booksmart/main.py:2015`, plus one internal at `column.py:228` where
   `decode_column` calls `decode_header`. 🔑 **Two of the four did carry the unit
   error, so the conclusion was right and its reason was not.** `main.py:2025`
   already multiplies `row_count` by `price_per_row` when it writes `band_ticks`,
   and `probe_heatmap_weekend.py` reads only `level_count` and `dropped`, which
   need no band bound; the two that bounded the band by hand were wrong from the
   moment NQ shipped at 4, and D561 fixes them. 🔑 **The grep was right and the
   reading of it was wrong. A `scripts/` path is production here**, being inside
   the Dockerfile-derived path set, so "not under `tests/`" was the question and
   "no production consumer" was an inference laid on top of it. One row, one
   claim, one label.
4. ⚠️ **NOT PREDICTED, and it is the same defect I had already reasoned about in
   the other language.** Setting `pricePerRow: 1` on `GOLDEN_SPEC` broke the
   client's own legacy-zero arm at `bkh2.test.ts:230`, because that arm built its
   frame from `packFrame(GOLDEN_SPEC)` and relied on `spec.pricePerRow ?? 0` to
   supply the zero. Once the spec states 1, the arm asserts a legacy reading on
   a frame that is not legacy, and it failed on `expected [1,0,0,0] to equal
   [0,0,0,0]` after every Python gate was already green. The fix is one word:
   `packFrame({ ...GOLDEN_SPEC, pricePerRow: 0 })`, so the zero is STATED and
   cannot be moved by a default again.
   🔑 **The lesson is not "check the frontend too".** C1b's own commit message
   says a legacy frame must be built by zeroing the bytes rather than by reading
   the golden fixture, *because the green regenerates that fixture*. That is
   exactly this defect, written down an hour earlier, and it was not carried
   across the language boundary. **A reason recorded for a Python arm applies to
   the TypeScript arm that pins the same byte**, and the two-codec cross-check
   this file keeps praising is what caught it, one gate later than it should
   have been caught.

⚠️ **Client-first is mandatory and inverting it FAILS SILENTLY**, which is why
this is the ordering clause and not a preference: a producer packing 4 to a
client that reads the field as a row count draws a plausible wrong band with no
error anywhere. The client half is committed and inert, so a producer packing 4
is safe from this moment on and not before. DQ5, P28 and P29 say it again.
✅ **The ordering is SATISFIED and it is satisfied in git, not by anyone's
acknowledgement**: the client half is committed at `155e9de8` through
`f4cb8082` and the producer's codec at `ff1ae65c`, in that order. ~~Announce to
the peer session before the producer commit; that is their gate 4.~~ **That
attribution was wrong.** `booksmart-terminal-bf` was told, and replied that it
runs no heatmap work, holds no gate 4, and owns neither the uncommitted
`frontend/src/types/events.ts` edit nor the root scratch files. Three other
peers are live and none was identified as the owner. Nothing is blocked by it,
because the hazard the clause guards is a DEPLOYED old client against a new
producer, and nothing is deployed.
✅ **The ten engine-seam arms are read**, at the working-tree copy, confirmed
identical to the stable citation by hash: `git rev-parse
f4cb8082:frontend/src/features/heatmap/engine/engineQuantum.test.ts` and
`git hash-object` on the working copy both answer
`998ab13482c090f34a385eaf4d16d3f69eaf5d13`. What they pin that C4 must not
duplicate: `columnAt` derives `BASE_ROW`/`BASE_TICK` by DQ3's own formula and
every arm passes a quantum-multiple base, so the client arms CONSUME the
producer's snapping and `test_base_tick_snaps_to_the_row_grid` is what makes
them describe reality. The property is pinned on both sides of the seam.

**DECIDED**: DQ1 through DQ7 below. A resume does not re-argue them.

**OPEN**: O-A, O-B, O-C, O-D and O-E at the foot of this file. None blocks the
build.

---

## What this step does, in one paragraph

One heatmap row is one tick today, hardcoded everywhere. This step makes the
number of ticks a row spans a per-product fact, `price_per_row`, distinct from
`tick_size`, and sets it to 4 on NQ while leaving GC and ES at 1. The band NQ
covers goes from 2,048 ticks to 8,192 ticks at the same 2,048 rows, at no
memory cost and no wire cost, paid for in resolution. GC's quantum is step 3 and
returns to the operator after this ships; `TEX_ROWS` stays 4,096 throughout.

**This is D553's chosen lever.** Reach is `±(row_count / 2) × price_per_row /
mid`. Of its two free variables, `row_count` is device- and memory-bound and
`price_per_row` is free in memory. D553 chose the second.

---

## Premises

Every row was established against the working tree on **2026-09-10** by the tool
named in the evidence column. One row, one claim, one label.

### The frame has room, and the field is free on both sides

| # | Claim | Label | Evidence |
|---|---|---|---|
| P1 | The BKH2 header is exactly 40 bytes and its layout is `<4sBBHIQiHHiHHBBH`. | measured | Format read at `src/booksmart/heatmap/column.py:43` against `HEADER_SIZE = 40` at `:20`; `struct.calcsize` on it returned **40**. |
| P2 | The `I` in that format is `reserved0` and occupies bytes 8-11. | measured | `struct.calcsize` accumulated per field: magic 0, version 4, flags 5, symbol_id 6, **reserved0 8 (size 4)**, epoch_ms 12, base_tick 20, row_count 24, scale_ref 26, mid_tick 28, level_count 32, dropped 34, tier 36, reserved1 37, source_count 38, total 40. Every offset equals the one `bkh2.ts:73-86` reads for the same field. |
| P2b | Replacing that `I` with `HH` keeps the header at exactly 40 bytes. | measured | `struct.calcsize("<4sBBHHHQiHHiHHBBH")` returned **40**, against 40 for the current format in the same run. |
| P3 | Python packs `reserved0` as a literal `0` on both encode paths and discards it on decode. | mechanism | `column.py:121` and `:144` pack `0` in that position; `column.py:154` unpacks it into `_reserved0` and never uses it. |
| P4 | The TypeScript decoder never reads bytes 8-11. | mechanism | `frontend/src/features/heatmap/bkh2.ts:73-86` reads offsets 4, 5, 6, 12, 20, 24, 26, 28, 32, 34, 36, 38 and no others. |
| P5 | `reserved1` (byte 37) is NOT free: it carries `diverged_fraction`. | mechanism | `column.py:146` passes `diverged_fraction` in that position. It is named `_reserved1` on decode at `column.py:156`, which is why it reads as free and is not. |
| P5b | This format already uses "an unset byte is an exact legacy discriminator" as a deliberate encoding convention. | mechanism | `sampler.py:478-479`, D538, for `diverged_fraction`: the value is floored at 1 whenever there is any divergence, so zero is unambiguous. |
| P5c | `encode_column` has exactly two call sites, the live frame and the stored tier roll-up, and both pass `row_count=self._row_count`. | measured | `Grep` for `encode_column` over `src/booksmart`: `sampler.py:190` (`:198`) and `sampler.py:496` (`:505`). |

P3 and P4 together are what make this a zero-growth change: the field already
exists, is already transmitted, and is already ignored by every reader.

### Where the one-row-is-one-tick identity is baked in

| # | Claim | Label | Evidence |
|---|---|---|---|
| P6 | `base_tick = mid_tick - row_count // 2` has exactly two production sites. | measured | `Grep` for `row_count // 2\|rowCount / 2\|row_count / 2\|BAND_ROWS / 2\|mid_tick -` over `*.py,*.ts,*.tsx`: `column.py:125` and `sampler.py:377`. Every other hit is a test or a docstring. |
| P7 | `needsReDerive` compares a tick difference against `DRIFT_BUDGET`, which is a row count. | mechanism | `reDerive.ts:48-49` computes `baseTick - viewportBaseTick` and compares to `DRIFT_BUDGET`, defined at `:37` as `TEX_ROWS - BAND_ROWS`. |
| P8 | `mapColumnIntoScratch` uses `viewportBaseTick - frameBase` directly as a row index into the source and destination. | mechanism | `mapColumn.ts:43-44`, and the module docstring at `:4-8` states the assumption in words: "A column covers `row_count` ticks starting at its own `base_tick`, and the texture covers `texRows` ticks starting at `viewportBaseTick`." |
| P9 | `widenColumn` subtracts a row offset from a tick value. | mechanism | `widenColumn.ts:38` computes `offset` in rows, `:44` writes `base_tick: column.header.base_tick - offset`. |
| P10 | `viewForPrices` converts price to a tick and returns it as a texture row. | mechanism | `priceWindow.ts:58-59`: `rowAtBottom: loPrice / tickSize - viewportBaseTick` and `rowSpan: (hiPrice - loPrice) / tickSize`. |
| P11 | `binPhase` takes `viewportBaseTick` modulo the bin, mixing a tick and a row count. | mechanism | `HeatmapEngine.ts:585-588`. |
| P12 | `HeatmapEngine.binTicks` divides pane height by `priceView.rowSpan`, so its input is pixels per tick only because P10 makes rowSpan a tick count. | mechanism | `HeatmapEngine.ts:577-581` against `priceWindow.ts:59`. |

P7 through P12 are the six client sites the change threads. P6 is the two
producer sites. There are eight in total and this list is the whole of it.

### The alignment rule already exists in this codebase

| # | Claim | Label | Evidence |
|---|---|---|---|
| P13 | Display bins are aligned on absolute tick index precisely so they do not move under a pan or a texture re-derive. | mechanism | `frontend/src/features/chart/engine/priceBins.ts:23-24`, in those words, and `binIndex` at `:25-27` implements it as `floor(tick / binTicks)`. |
| P14 | `uBinPhase` exists to carry that absolute alignment into a shader whose `row` is texture-relative. | mechanism | `HeatmapEngine.ts:583-584` docstring, consumed at `:135`. |

P13 is the in-repo precedent for DQ3. The producer quantum is not inventing an
alignment rule; it is the same rule one stage earlier.

### Aggregation: what a row's value means when it holds four ticks

| # | Claim | Label | Evidence |
|---|---|---|---|
| P15 | The shader aggregates a display bin with MAX, not SUM, and D500's recorded reason is that `t` normalises by the column's own p99 so a SUM flattens the map. | mechanism | `HeatmapEngine.ts:132-134` states the reason; `:143` is `size = max(size, float(book.r) + float(book.g))`. |
| P16 | `scale_ref` is a p99 over per-level, per-tick sizes inside the band. | mechanism | `sampler.py:368-380`, and the p99 window is bounded in seconds at `:371-374`. |
| P17 | `_to_ticks` SUMS when two distinct prices round to the same tick. | mechanism | `sampler.py:332`: `keyed[(side_bit, tick)] = keyed.get((side_bit, tick), 0) + size`. |
| P18 | `decode_column` keys levels into a dict, so two entries at one address are last-write-wins with no error. | mechanism | `column.py:181-185` builds `levels[(side, base_tick + row)] = size` in a loop. |
| P19 | The encoder's own comment treats a duplicate address as a producer defect, detectable as a sort violation. | mechanism | `column.py:140-142`. |
| P20 | The TypeScript decoder likewise writes `dense[row * 2 + side] = size` with no accumulation, so it is last-write-wins too. | mechanism | `bkh2.ts:114`. |

P18, P19 and P20 are why aggregation is **mandatory at the producer** rather
than optional: at a quantum above 1 the encoder would otherwise emit duplicate
addresses, which both decoders resolve silently and differently from each other's
intent, and which P19 says the format does not permit.

### Store and envelope

| # | Claim | Label | Evidence |
|---|---|---|---|
| P21 | `band_ticks` is a persisted per-row column in `heatmap_columns`. | mechanism | `src/booksmart/core/models.py:566`, created by `alembic/versions/0035_heatmap_columns.py:61`. |
| P22 | It is written from `header.row_count`, deliberately off the frame rather than off a constant. | mechanism | `src/booksmart/main.py:2022-2025`, whose comment reads "the row is the index for the bytes beside it, so a width change must not leave the two describing different bands". |
| P23 | The history envelope sets `row_count` and `band_ticks` from the same field, `spec.heatmap_band_rows`. | mechanism | `src/booksmart/heatmap/repository.py:178-179`. |
| P24 | The envelope's own comment already establishes that per-frame header fields, not envelope fields, are what client consumers read across a width change. | mechanism | `repository.py:175-177`. |
| P25 | The client refuses a history reply whose `tick_size` disagrees with the product facts, and backs off rather than retrying. | mechanism | `useChartHeatmap.ts:201-212`, with the reason at `:198-200`: "rows are in product ticks, so a reply in other units draws the band off the texture and the pane goes blank". |

P21 through P23 are a latent unit bug this step must fix rather than inherit:
`band_ticks` is a count of **ticks** and `row_count` a count of **rows**, and
they are equal today only because the quantum is 1. P22's own stated reason
requires them to diverge once it is not.

P24 is the second half of DQ1's argument, alongside P4.

### Ring and deploy ordering

| # | Claim | Label | Evidence |
|---|---|---|---|
| P26 | The ring stores one `baseTick` per slot in an `Int32Array` and holds no quantum. | mechanism | `ring.ts:70` declares `baseTicks`, `:140` writes `column.header.base_tick`. |
| P27 | `rebase` already exists as the discard-everything primitive for a grid change, on the reasoning that the same index addresses a different instant at a different period. | mechanism | `ring.ts:101-117`. |
| P28 | At an unchanged `row_count`, a quantum change does NOT trip `ring.write`'s stride guard. | mechanism | `ring.ts:120-124` throws only on `column.dense.length !== this.stride`; at 2,048 rows the length is unchanged whatever the quantum. |
| P29 | `widenColumn` returns a column unchanged when it already has at least `rows` rows. | mechanism | `widenColumn.ts:34-36`. |

⚠️ **P28 and P29 together are the most important premise in this document, and
they correct what W6 step 1's log said about ordering.** Step 1 was a *width*
change, where a producer running ahead of the client is caught loudly:
`widenColumn` passes an over-wide column through and `ring.write` throws by name.
A *quantum* change at unchanged width is caught by **nothing**. An old client
accepts the frame, reads `base_tick` as a per-tick origin, and draws 2,048 ticks
of price where 8,192 ticks are meant — silently, at a quarter of the true span,
with the heatmap misaligned against the candles and no error anywhere. The
ordering requirement is therefore stricter here than in step 1, not the same, and
the failure it prevents is a wrong picture rather than an absent one.

### The arithmetic this buys

| # | Claim | Label | Evidence |
|---|---|---|---|
| P30 | NQ's `tick_size` is 0.25 index points. | mechanism | `src/booksmart/products/nq.py:61`. |
| P31 | All three products ship `heatmap_band_rows = 2048`. | measured | `Grep` for `heatmap_band_rows`: `gc.py:106`, `nq.py:135`, `es.py:137`, against the `ProductSpec` default of 1024 at `base.py:674`. |
| P32 | At quantum 1 an NQ band spans 512 index points; at quantum 4 it spans 2,048. | mechanism | P30 × P31: 2048 × 0.25 = 512, and 2048 × 4 × 0.25 = 2048. Pure arithmetic, no measurement. |
| P33 | The engine constants are `TEX_ROWS` 4096, `BAND_ROWS` 2048, `DRIFT_BUDGET` 2048, `MIN_HEADROOM` 512. | mechanism | `reDerive.ts:22`, `:34`, `:37`, `:44`. |
| P34 | A row address is 15 bits, so `row_count` cannot exceed 32,768. | mechanism | `column.py:38-39` (`_SIDE_BIT 0x8000`, `_ROW_MASK 0x7FFF`); `bkh2.ts:33-34` and the refusal at `:111-113`. |

P32 is stated in **points rather than percent** on purpose. A percentage needs a
mid, the mid moves, and a percentage written into a spec goes stale silently. The
band in points is exact and permanent; divide by whatever the mid is on the day.
Against a mid near 29,760 the quantum-1 band is about 1.72% and the quantum-4
band about 6.88%.

---

## Decisions

### DQ1 — The quantum travels in the frame header, at `reserved0`

`price_per_row` becomes a `u16` at byte offset 8. Bytes 10-11 stay reserved.
The struct format changes from `<4sBBHIQiHHiHHBBH` to `<4sBBHHHQiHHiHHBBH`,
which is the same 40 bytes because `H + H` replaces `I` exactly (P1, P2).

**A value of 0 means 1.** Every frame in the archive and every frame from a
producer that has not shipped yet carries a literal zero there (P3), so zero has
to be the legacy reading, and the client applies `price_per_row || 1`. P5b is
the precedent: this format already treats an unset byte as an exact legacy
discriminator, deliberately, under D538, and does it by making the live path
never write zero.

**Why the header and not the envelope, or a client-side product fact.** The
archive holds frames written at the old quantum and never rewrites them. P24 is
the same argument already made in this repo for `row_count`, in the envelope's
own comment: per-frame header fields are what client consumers read, "this pair
is metadata about the product, not about the page". A quantum carried only as a
product fact would misread every stored frame written before the flip, which is
the entire archive at the moment of the flip.

The envelope still gains a `price_per_row` alongside `tick_size`, on the same
footing as `row_count` at P23: advisory product metadata, never authoritative.

### DQ2 — The producer aggregates with MAX

**Rejected: SUM.** Recording the reason because a reason for not doing work is a
load-bearing claim (operator instruction 2026-09-06).

SUM has a local precedent: `_to_ticks` sums when two prices round to one tick
(P17). That precedent does not carry, because it answers a different question.
Two prices landing on one tick are genuinely two orders at that price and their
sum is the true resting size there. Four *ticks* folded into one row is a
display aggregation, which is the operation D500 already ruled on (P15), and its
recorded reason applies verbatim one stage earlier: `t` normalises by the
column's own p99, so a sum flattens the map.

Concretely, `scale_ref` is a p99 over per-tick sizes (P16). Summing four ticks
into a row multiplies row values by roughly four against an unchanged
`scale_ref`, so NQ saturates to a solid block — which is the D555
candle-legibility defect, made worse, on the one product this step is for.
Recovering from that would mean recomputing `scale_ref` on post-quantum rows,
which moves the colour calibration of GC and ES too, and neither is in scope.

MAX keeps a row's value in the same distribution as a tick's value. `scale_ref`
stays valid unchanged, and the producer agrees with the shader about what
combining rows means.

⚠️ **This paragraph also said "the colour calibration does not move", and that
is FALSE. The package-close review found it, and the wrong claim is kept above
rather than deleted.** A row's value is the MAX of `k` tick values, so its
position in the tick distribution is `1 - (1 - p)^k` and not `p`: at `k = 4` the
exact figure is `1 - 0.99^4 = 3.94%` of rows at or above the old p99, not 1%.
The reviewer's modelled knock-on is a `scale_ref` pool shift of **-9.6%** and
full-intensity cells moving from **1.03% to 1.92%**, so NQ does get brighter, by
roughly a factor of two on the saturated fraction. 🔑 **What survives unchanged
is the RANKING that picked MAX over SUM, which is what DQ2 actually decides.**
The SUM arm multiplies row values by roughly four against an unchanged
`scale_ref`, an order of magnitude past this, so the decision stands with an
honest number under it instead of a false one. ⚠️ **NOT MEASURED: 1.92% is
MODELLED and nothing has read it off a rendered NQ chart**, which is the same
gap O-A's after half carries and is one more reason the two want the same
instrument.

### DQ3 — `base_tick` is snapped to the row grid

The producer computes:

```
base_row  = mid_tick // price_per_row - row_count // 2
base_tick = base_row * price_per_row
```

so `base_tick` is always an exact multiple of `price_per_row`. `mid_tick` is a
separate header field and stays exact; only the band origin snaps.

**Why it is mandatory rather than tidy.** Three client sites divide a difference
of two base ticks by the quantum and use the result as an array index: P8's
memcpy offsets, P9's pad offset, P11's bin phase. If two base ticks are not
congruent modulo the quantum, that division is not exact, the memcpy is
misaligned by a fraction of a row, and `mapColumn.ts:6-8`'s "one memcpy, not a
gather" property — which is what lets a re-derive upload the ring in a single
call — stops holding. Snapping makes every such difference divisible by
construction.

P13 is the precedent: display bins already align on absolute tick index for the
same reason, in the same words, so this rule is inherited rather than invented.

### DQ4 — A quantum change clears the ring

`widenColumn` pads a narrower column at the *same* quantum; it cannot bridge two
quanta, because that is a resample and not a pad. So the client tracks the
quantum of what the ring holds and clears on a change, exactly as
`rebase(periodMs)` does for the grid (P27). The reasoning transfers one for one:
a generation is an absolute index and the same index addresses a different
instant at a different period; a `baseTick` is a row origin and the same origin
addresses a different price span at a different quantum.

This covers the deploy transition, a product switch, and a mixed history page,
as three instances of one case rather than three cases — which is the property
`widenColumn.ts:6-9` says the width normalisation was built to have.

### DQ5 — Client first, and the reason is stronger than in step 1

The client ships reading the field, with 0 meaning 1 (DQ1). While the producer
still emits zero there, the client computes a quantum of 1 and behaves exactly
as it does today, so the client change is inert on arrival and observable only
by its tests. Then the producer sets NQ to 4.

P28 and P29 say what the reverse order costs, and it is not what step 1 cost: no
guard fires, and NQ renders a plausible, wrong picture rather than nothing.

### DQ6 — `band_ticks` becomes `row_count * price_per_row`

At the store write (P22) and in the envelope (P23). The column's name is a count
of ticks and P22's stated reason — the row must not describe a different band
from the bytes beside it — requires the two to diverge once the quantum is not 1.
No migration: the column is an `Integer` already and only its value changes.

### DQ7 — `MAX_BIN_TICKS` needs no change

`priceBins.ts:14-15` bounds the shader loop at 64 and claims it is never binding
on a 4,096-row texture. At a quantum above 1 the display bin is computed from
pixels per **row**, which is `price_per_row` times larger than pixels per tick,
so `binTicksFor` returns a *smaller* number (P12, `priceBins.ts:20`). The bound
becomes less binding, not more. Nothing to change, and the claim in that comment
survives.

---

## Naming

`binTicks` on the engine becomes `binRows`, and the shader uniforms `uBinTicks`
and `uBinPhase` become `uBinRows` and `uBinPhase` unchanged in meaning. The
shader's loop already walks texture rows (P15's `:135-143` indexes `r` into the
texture), so this is a rename to what the code already does, not a behaviour
change. Ticks per drawn row, where a caller wants it, is `binRows *
price_per_row`.

**This rename is the prefactor**, and it goes first, alone, touching no test
assertion. If it forces an edit to an `assert`, that is a change-detector test
and the edit is the evidence (D497). Following the rename in an import or a call
is not evidence.

---

## Build order

Three commits per behaviour step, in the order prefactor, red, green.

### A — Prefactor (client, no behaviour)

**A1.** ✅ DONE, `155e9de8`. Rename `binTicks` to `binRows` on `HeatmapEngine`
and the uniform `uBinTicks` to `uBinRows`. Touch no test assertion. Run
`npx tsc -b` and `npx vitest run`. Record whether any assert had to move. No
assert moved; the DONE block above carries the finding and the gate results.

### B — Client reads the quantum (inert while the producer emits 0)

**B1 (red).** ✅ DONE, `e0ff1357`. In `frontend/src/features/heatmap/bkh2.test.ts`,
assert `decodeBkh2` returns `price_per_row: 1` for a frame with zero bytes at
8-11, and `4` for a frame carrying 4 there. Commit red, alone.

**B2 (green).** ✅ DONE, `59e74fda`. Add `price_per_row` to `Bkh2Header` and read
`view.getUint16(8, true) || 1` in `decodeBkh2`.

While in that interface: `bkh2.ts:44` documents `row_count` as "1024 on every
frame" and `:88-93` repeats it. Both were falsified by W5 and again by D553, and
every shipped product now emits 2,048 (P31). They sit on the exact lines B2
edits, so correct them in this commit rather than leaving a false statement about
the format in the implementer's path. This is not a licence to sweep the file.

**Three were corrected, not two.** The module docstring at `bkh2.ts:14` opened on
"a 1024-row column", which is the same falsified claim about the same field, in
the file's own first statement of the format. It was taken on the rule above
rather than on the line numbers, since a reader who opens this module reads that
sentence before either of the two named sites. The `4096-row texture` in the same
sentence is still true and was left alone (step 4).

**B3 (red).** Assert the **seven** threading sites carry the quantum. One arm
each:
- `viewForPrices` divides by the quantum after subtracting the base (P10). The
  order matters and `priceWindow.ts:55-57` says why: both terms are absolute tick
  indices in the tens of thousands and their difference is in the hundreds.
- `mapColumnIntoScratch` divides both offsets by the quantum (P8).
- `widenColumn` moves `base_tick` by `offset * price_per_row` (P9).
- `needsReDerive` and `viewportBaseFor` compare in rows, not ticks (P7).
- `binPhase` takes the modulo on the row index (P11).
- The ring clears when the arriving quantum differs from the held one (DQ4).
- **`HeatmapEngine.sampleAt` converts price to a row before binning.**

⚠️ **The seventh was missing from this list until 2026-09-10 and was found by
reading `HeatmapEngine.ts` during A1, not by any gate.** `sampleAt` at
`:618-627` does `binIndex(Math.floor(price / prices.tickSize + 1e-9), bin) * bin`
and then `for (let tick = first; tick < first + bin; tick += 1)`, so it treats
its bin as a span of TICKS. After A1 that variable is `binRows`, which is what
makes the defect visible: the value is rows and the loop steps ticks, and the two
coincide only under the identity this step removes. On NQ at four ticks per row
it would read the depth of the wrong row and print the wrong price in the hover
readout, silently and only on one product.

🔑 **It is worth naming why the list was short, because the same hole would swallow
an eighth.** The other six were found by grepping the arithmetic that converts
between price and row. `sampleAt` does that conversion too, but its output is a
number shown to a person rather than a number handed to the renderer, so it sits
outside the render path the survey walked. **Grep the conversion, not the render
path**: any site dividing by `tickSize` or multiplying a row index is a candidate,
whoever consumes the answer.

**B4 (green).** Thread it. Every site takes the quantum as a parameter; no
module-level constant and no engine-wide field that a stale column could read.

**B5.** Mutation pass on all seven, per `pin-the-defect`: mutate at the seam the
viewer observes — the rendered row a price lands on, and for `sampleAt` the price
string the hover readout prints — not at the line each test names. Revert each
mutant.

### C — Producer emits the quantum, still at 1

**C1 (red).** In `tests/heatmap/test_column.py`, assert `encode_column` writes
`price_per_row` at bytes 8-11 and `decode_column` returns it; assert a default
of 1 round-trips as 1; assert `base_tick` snaps to a multiple of the quantum
(DQ3); assert two levels inside one row collapse to one entry at MAX (DQ2).

**C2 (green).** Add the `price_per_row` parameter to `encode_column`, change the
struct format per DQ1, snap `base_tick` per DQ3, aggregate per DQ2, and carry
the field through `DecodedHeader` and `DecodedColumn`.

**C3.** `sampler.py:377`'s copy of the base formula (P6) moves with it. Add
`heatmap_price_per_row: int = 1` to `ProductSpec` beside `heatmap_band_rows`
(`base.py:674`), thread it to the sampler and to both `encode_column` sites
(`sampler.py:190`, `:496`), and set `band_ticks` per DQ6 at `main.py:2025` and
`repository.py:179`.

**C4.** Mutation pass. The control arm that matters: a product left at the
`ProductSpec` default must still emit quantum 1 with an unsnapped-equivalent
base, which is what says the quantum is per product rather than global. This is
the same shape as the control W6 step 1 needed, and for the same reason — once
NQ is at 4 and GC and ES are at 1, the three product arms no longer separate a
per-product implementation from a global one on their own.

### D — Flip NQ to 4

**D1 (red).** Assert `NQ.heatmap_price_per_row == 4` and that GC and ES are 1.

**D2 (green).** One line in `nq.py`.

**D3.** Full gates: `$env:PYTHONPATH="src"; python -m pytest tests -q` and
`python -m ruff check --no-cache src scripts tests`, both with output shown.
Frontend: `npx tsc -b` and `npx vitest run`. Never a bare `npm run build`.

---

## Success criteria, stated before starting

1. `npx tsc -b` and `npx vitest run` clean; `pytest` and `ruff --no-cache` clean.
2. A quantum-1 frame is byte-identical to what the current encoder produces,
   except for bytes 8-11 carrying 1 instead of 0. GC and ES render unchanged.
3. Every mutant in B5 and C4 is killed and reverted, with the surviving-mutant
   rule applied: a survivor is re-derived before it is accepted as equivalent.
4. NQ's `dropped` count over a live session falls, measured before and after on
   the same window. This is the number the whole step exists to move. **The
   BEFORE half is measured: 56.69% of levels dropped, mean 849.1 per column over
   290,420 columns** (O-A). The AFTER half needs a deploy, so it is out of reach
   of criterion 5 and this step closes at BUILT.
5. Nothing is deployed.

⚠️ **Criteria 4 and 5 cannot both complete in one step, and that is structural
rather than a mistake in either.** The after reading only exists once quantum-4
frames are being written, and nothing is deployed. Whoever takes the deploy owns
the second half; it is the first item of O-A below rather than a loose end here.

⚠️ **CORRECTION, 2026-09-11, and it NARROWS the paragraph above rather than
reversing it.** That paragraph, and the answer I gave the review's Q2, both read
as though a DEPLOY were the only instrument that can produce the after figure.
Too broad. It holds for STORED history: `column.py:160` `continue`s before the
payload and no `CREATE TABLE` in `alembic/versions/` stores raw depth, so
nothing on disk can be re-run at a different quantum. It does NOT hold for the
live tape. `scripts/probe_column_stream.py` drives a production `ColumnSampler`
off the live tape inside a throwaway container, and `dropped` depends only on
the mid, the row count, the quantum and the levels offered, so a **paired
counterfactual over one book snapshot returns both arms at the identical
instant**. 🔑 **That is a BETTER instrument than a deploy rather than a
substitute for one**, because a deploy has no concurrent control and the feed
moves far enough between two sequential windows to swamp the effect this step
exists to show. Three preconditions, all cheap, none met yet: `src` mounted into
the container, the market open, and D561's band fix present in the image the
probe runs. **So BUILT is a defensible CHOICE, which is what this paragraph
should have said, and not a structural necessity.**

---

## OPEN

**O-A: the BEFORE figure is MEASURED, and what is left is the AFTER figure,
which belongs to the deploy.** Measured 2026-09-11: NQ drops **56.69%** of the
levels it is offered, mean **849.1** per column over **290,420** tier-0 columns
in the frozen window `2026-09-07 06:29:34+00` to `2026-09-10 22:41:00+00`. The
full numbers, the ES control, the store-liveness check and the schema are in the
NEXT block above; this entry carries only what the next reader has to DO.

**The recipe for the after half, and each line of it is a trap this session
already hit:**

1. Split on **`band_ticks`**, 2048 before and 8192 after (DQ6). Do not assume
   the before value: read it with
   `select distinct band_ticks from public.heatmap_columns where instrument like 'NQ%'`.
   ✅ Checked here, and it mattered: NQ's row widening `46520b6e` (W5, D514) IS
   deployed, flipping `band_ticks` 1024 to 2048 at `2026-09-07 06:29:34+00`, so
   the before population is the 2048 one and not the whole table.
   ⚠️ **ES's widening `f9c5f7e3` is NOT deployed**: every stored ESU6 row still
   carries `band_ticks` 1024, so step 1 of the sequence is committed and not yet
   live. That is a fact about the deploy, not a defect in step 1.
   🔀 **Stale since 2026-09-12 19:15Z, measured 2026-09-13**: the same deploy
   shipped both, so ES went 1024 to 2048 one second after NQ went 2048 to 8192.
   ⛔ **And the post-deploy rows are a trap of their own.** The sampler writes
   about one tier-0 row per second whether or not the market trades: between
   Friday's close and 09:00Z Sunday, 35,243 NQ rows before the deploy and 49,495
   after carry `dropped` 0 with a single `level_count` value, and ES is the same.
   A before/after that starts the after window at the deploy averages in about
   50,000 zeros and reports a collapse the quantum did not cause. The after window
   starts at the 2026-09-13 22:00Z reopen, and the before window ends at the
   2026-09-11 21:00Z close.
2. Compare **`dropped` per column**, never `dropped / (dropped + level_count)`.
   `level_count` counts kept ADDRESSES, so at quantum 4 it becomes a row count
   and the ratio changes denominators mid-comparison. ⚠️ **That applies to the
   STORED column as much as to the live one, and the stored one is the trap**:
   `public.heatmap_columns.level_count` silently changes meaning part-way down
   the NQ rows, and the only thing in the table that says which meaning a row
   carries is the co-stored `band_ticks` beside it. Divide `band_ticks` by
   `row_count` to recover the quantum. The review flagged that this instruction
   lived nowhere but here, so it is also in D561's row in
   `docs/work-inventory.md`.
3. Carry **ESU6 as the concurrent control** in the same query and the same
   windows. Its mean dropped moved 8.2% with nothing changed at all, so an
   NQ-only before/after measures the tape as much as the quantum.
   ⛔ **ES stopped being a control on 2026-09-12**: its band doubled in the same
   deploy, so its own `dropped` moves by the widening as well as by the tape, and
   it corrects NQ for nothing. GC is the only product whose band did not move
   (`band_ticks` 2048 on all 248,044 tier-0 rows from 2026-09-10 to 09:27Z on
   09-13), and its book is a different market, so it is a weak control at best.
   **The paired route below is the one to take.**
4. Freeze both ends of the window. The table takes about one tier-0 row per
   second per product, so an unbounded query returns a different denominator
   every run; three runs here disagreed by up to 76 rows.
5. Report the denominator beside the rate. ⚠️ An absence is not a finding: no
   rows means the sampler was dark, not that nothing was dropped, so the
   refuting query is whether the window holds any NQ rows at all, and the
   store-enabled check comes before the rate rather than after it.

⚠️ **There is a SECOND route to the after figure and it does not need the
deploy, added 2026-09-11 after the review's Q2 showed my answer there was too
broad.** `scripts/probe_column_stream.py` runs a production `ColumnSampler`
against the live tape in a throwaway container, and `dropped` is a function of
the mid, the row count, the quantum and the levels offered and of nothing else.
So one book snapshot can be sampled twice, at quantum 1 and at quantum 4, and
the two arms come from the **identical instant**. 🔑 **That beats the deploy on
the one axis the recipe above spends five of its six steps defending, which is
the concurrent control**: the ES arm exists to correct for a tape that moved
between two sequential windows, and a paired counterfactual has no gap to
correct for. Three preconditions, all cheap and none met yet: `src` mounted into
the container, the market open, and D561's band fix in the image the probe runs.
🔀 **2026-09-13: the third is met** (`12a7b4b9` is in `4bff57c6`, which is
running), the second arrives at the 22:00Z reopen, and the first is part of the
probe's own setup. So this route runs on Monday's tape, and it is now the
primary route rather than the second, because the deploy route lost its control.
🔀 **And the first precondition no longer applies, 2026-09-13 14:40Z.** The
running image carries the quantum and D561, so the probe runs on the image's
code. Mounting `src` would run the working tree instead, which other sessions
edit. Only `tasks/` is mounted. The probe and its commands are in NEXT.
⚠️ **It answers `dropped` only.** What a 4-tick NQ heatmap LOOKS like still
needs a rendered chart, and so does DQ2's corrected `scale_ref` figure, so the
deploy is not retired by this.

**O-B — GC's quantum is step 3 and returns to the operator**, by looking at a
rendered 2-tick gold heatmap once this ships. §B6.8's residue decomposition is
the reason it is not decided here: gold's mod-2 residues split 21.1/21.2 across
the eight non-dominant classes, which is dead even, so GC does not combine the
way NQ's mod-4 concentration says NQ does. That is an argument against a gold
quantum, not a decision, and the decision is the operator's.

**O-C — five React wiring tests fail on a loaded host and it is the default
`testTimeout`, not this step.** `heatToggleWiring.test.tsx` and
`liveHeatWiring.test.tsx` are the named files; the measurement is in B4's DONE
entry above. The marginal test needs 780 ms quiet against a 5,000 ms budget and
the host runs 6.7x slow under a concurrent build, so it tips by about 4%. This
is a pre-existing fragility rather than a defect introduced here, and the fix is
a config decision that belongs to whoever owns the vitest config rather than to
W6: either raise `testTimeout` for the wiring tests or stop rendering the whole
app in them. ⚠️ **Do not read a green full suite as evidence that it is gone**,
and do not read these five as a red baseline that blocks a STOP condition: the
discriminator is to run `src/features/heatmap` alone and compare the reported
environment time against 195.65 s.

**O-D — Option R, the row-space refactor, was considered and DEFERRED, and this
row exists so nobody re-argues it from scratch.** B4 leaves the quantum
appearing at seven conversion sites. Option R holds the viewport in ROW space
instead, so the engine's field becomes `viewportBaseRow` and the ring stores
`baseRow`, which collapses the quantum to **two** conversion points: once where
a column's `base_tick` arrives from the producer, and once where a price is
turned into a row. That is the better long-term shape and it is why this is an
OPEN rather than a rejected idea.

Why not now, and the reason is measured rather than an estimate. The refactor's
blast radius is **104 occurrences of `viewportBaseTick|baseTick|base_tick`
across 25 files**, so it is a change an order of magnitude larger than the step
it would be smuggled inside, and §"Grow in layers" says not to trade a working
product for unfinished complexity. The narrow form of it was tested separately
and refuted: moving only the engine's own field to `viewportBaseRow` saves
exactly one site, `binPhase`, and ADDS tick-to-row conversions at four others,
because a column's base tick is the producer's wire format and arrives as a tick
whatever the engine calls its own field. So the cheap version is worse than what
B4 shipped, and only the full version pays.

**The removal trigger**, per the stopgap rule: Option R becomes the right call
when a THIRD quantum-bearing concern arrives, because seven conversion sites
that each have to agree is already the shape that produces a silent
disagreement, and the next one added by hand is the one that gets it wrong.
Until then B4's seven parameterised sites are load-bearing and correct, and B5
is what demonstrates that.

**O-E — `anchorUnion` and `position` add and subtract the same band, so the pair
is a no-op and the round-trip can only express a disagreement between two
formulas.** `anchorUnion` returns `hi` as `maxBase + BAND_ROWS * pricePerRow`,
and `position` immediately takes `held.hi - band` with `band` computed the same
way, then hands `maxBase + band` to `viewportBaseFor`. The band cancels exactly,
which is why M18 survived the eight B3 arms: deleting the multiply is invisible
until the two formulas are read in different units, and the new arm pins the
agreement rather than the value. The simpler shape is for `anchorUnion` to
return the base and let `position` add the band once, at which point there is
one formula and nothing to disagree with.

Why it is recorded and not done: it is a prefactor, so it belongs in its own
commit ahead of a behaviour change rather than inside B5's mutation pass, and C1
to C4 are producer-side and read this function not at all, so nothing upcoming
forces it. **The removal trigger** is the next change that touches `position`.

---

## What this step does NOT do

- It does not change `TEX_ROWS`, which stays 4,096 (D553).
- It does not change `BAND_ROWS` or any product's `heatmap_band_rows`.
- It does not touch the candle-legibility defect, which is D555. That line said
  D555 was awaiting a pick between options A, B and C, and it was stale:
  **option A is closed, in code, and not deployed**, on a recommendation the
  operator went with. What is left of D555 lives in its own file,
  `tasks/candle-legibility-d555-2026-09-10.md`, not here.
- It does not migrate the archive. Stored frames keep their zero at bytes 8-11
  and are read as quantum 1, which is what they were written at.
