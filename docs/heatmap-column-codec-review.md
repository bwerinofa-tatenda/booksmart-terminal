# Review: schedule row 3p / phase A1, the BKH2 column codec

REVIEW SHAPE: **single strong leg**, Opus 5 at xhigh, per A-D33 as amended by D252.
**This is NOT a council.** No second model leg was run. A-D33 as amended makes a
single strong leg a valid shape while no second model exists; do not later read
this document as two-leg agreement.

```
STATUS: complete
LAST UPDATED: all six findings, the refuted list, the open questions and the
              verification log are on disk; both scratch worktrees removed and the
              repository working tree confirmed untouched.
CHECKED (clean unless a finding says otherwise):
  - Spec read: "### A1. The codec, offline and pure" (plan :3278-3325), the frame
    table (:3074-3131), A-D8 (:2977), A-D9 (:2978), A-D10 (:2979), A-D11 (:2980),
    A-D25 (:2994), A-D29 (:2998), the nine success criteria (:2849-2930), the rev 1
    disposition rows for A1 (:1854-1855), A6 (:4140-4184).
  - All 8 tests the plan names by name are present, under the plan's exact names.
  - Golden hex in 8ce2ea8 hand-decoded field by field against the frozen frame
    table. All 15 header fields and all 4 payload entries correct.
  - tests/fixtures/heatmap/bkh2_golden.bin byte-identical to that literal (56 B).
  - Red verified by running it at 8ce2ea8 in a detached worktree.
  - 33 mutations applied and reverted in a scratchpad worktree.
  - ruff clean on src/booksmart/heatmap and tests/heatmap.
  - PYTHONPATH=src pytest tests/heatmap -q -> 10 passed.
  - PYTHONPATH=src pytest tests -q --collect-only -> 5,725 collected, no error.
  - Blast radius: exactly the 4 named paths. Nothing deleted, nothing orphaned,
    no other consumer of booksmart.heatmap anywhere in the tree.
CONFIRMED: 6 findings (0 blocker, 2 major, 4 minor). Cull 13 raw -> 6 verified,
           7 refuted.
OUTSTANDING: nothing.
```

Subject: commits `8ce2ea8` (red test) and `7986f67` (code), plus follow-on
`7294dae`, which is the same phase and touches the same test file.

Every line citation below resolves against `7294dae`. The main branch moved to
`c219afa` during this review (parallel session, C-D7 seed model), and
`git diff --stat 7294dae..c219afa -- src/booksmart/heatmap tests/heatmap
tests/fixtures/heatmap` is empty, so the citations also resolve against the
working tree.

Files in scope:
- `tests/heatmap/test_column.py`
- `src/booksmart/heatmap/__init__.py`
- `src/booksmart/heatmap/column.py`
- `tests/fixtures/heatmap/bkh2_golden.bin`

---

## Verdict

**FIX-FIRST.** 0 blockers, 2 majors, 4 minors. Under D252 a pass is defined as no
blocker and no major, so this does not pass as it stands. Nothing here is an
escalation case: A1 is pure, offline, touches no live path, no migration and no
irreversible operation, so `opus-reviewer` at max is not required.

**The shipped code is correct.** I could not break it against any clause of the
frozen spec. Every finding below is about what the tests do *not* pin, and every
one is demonstrated by a mutation that survives the green suite.

---

## Verified clean, with the evidence

### The golden fixture is hand-derived, not implementation-derived

This is the check that matters most, because a test derived from the
implementation is the defect this repo has shipped twice under a green suite.
The hex literal committed in `8ce2ea8`, *before* `column.py` existed, decodes as:

```
0..3   42 4b 48 32   "BKH2"      <I = 0x32484B42        ok
4      02            version 2                          ok
5      00            flags 0                            ok
6..7   00 00         symbol_id 0                        ok  (A-D9)
8..11  00 00 00 00   reserved0 0                        ok  (A-D9)
12..19 00 68 e5 cf 8b 01 00 00 = 1,700,000,000,000      ok
20..23 c0 5b 00 00   base_tick 23,488 = 24,000 - 512    ok  (A-D8)
24..25 00 04         row_count 1024                     ok
26..27 fa 00         scale_ref 250                      ok
28..31 c0 5d 00 00   mid_tick 24,000                    ok
32..33 04 00         level_count 4                      ok
34..35 02 00         dropped 2                          ok
36     00            tier 0                             ok
37     00            reserved1 0                        ok
38..39 01 00         source_count 1                     ok
40..43 00 00 05 00   addr 0      size 5    (bid row 0)
44..47 00 02 bc 02   addr 512    size 700  (bid row 512)
48..51 00 82 2a 00   addr 0x8200 size 42   (ask row 512)
52..55 01 82 84 03   addr 0x8201 size 900  (ask row 513)
```

`tests/fixtures/heatmap/bkh2_golden.bin` equals those 56 bytes exactly, verified
in Python. So the move from literal to file in `7986f67` was a transcription, not
a regeneration from the encoder's own output.

### Red before green

`git show --stat 8ce2ea8` is one file, `tests/heatmap/test_column.py`, +243, no
`src/` change and no stub. Run at that commit in a detached worktree:

```
8 failed, 16 warnings in 0.30s
FAILED tests/heatmap/test_column.py::test_encode_golden_bytes - ModuleNotFound...
... all 8, every one ModuleNotFoundError: No module named 'booksmart.heatmap'
```

That is the plan's stated red reason verbatim (`:3307`). Recorded rather than
hidden: a `ModuleNotFoundError` red proves the tests run and fail; it proves
nothing about whether the assertions are right. The hand-decode above carries
that half, and it holds.

### The nine reported mutations, re-derived independently

I re-derived and ran all nine in a scratchpad worktree at `7294dae`, applying and
reverting each. Every one is as reported, including the "and by that test alone"
claims:

| mutation | verdict | killers |
|---|---|---|
| M1 scale_ref big-endian | KILLED | golden, header_field_offsets, roundtrip, dropped_saturates |
| M2 clamp instead of drop | KILLED | out_of_band, golden, header_field_offsets, roundtrip, dropped_saturates |
| M3 omit FLAG_SATURATED | KILLED | saturation_sets_bit2, **alone** |
| M4 6-byte entry | KILLED | golden, addr_packs_side, sorted_ascending, out_of_band |
| M5 delete entries.sort() | KILLED | sorted_ascending, golden |
| M6 header-only row_count 0 | KILLED | header_only_frame, **alone** |
| M7 drop the `dropped` saturation | KILLED | dropped_saturates_and_scale_ref |
| M8 drop the scale_ref floor | KILLED | dropped_saturates_and_scale_ref |
| M9 delete the magic check | KILLED | decode_rejects_a_foreign_magic |

All six mutations the plan itself names at `:3308-3311` are in that set and all
six kill. The mutation report is honest.

### Other clean results

- All 8 plan-named tests present under the plan's exact names, and each asserts
  what its plan bullet says (checked one by one against `:3290-3306`).
- `_HEADER = "<4sBBHIQiHHiHHBBH"` computes to offsets 0,4,5,6,8,12,20,24,26,28,
  32,34,36,37,38 and length 40, matching the frame table exactly.
- Pure and offline as A1 requires: imports are `struct`, `dataclasses`,
  `collections.abc` and nothing else. No I/O, no clock, no live path.
- The fixture is at exactly the path gate 2 M5 mandated, and it is four levels up
  from `frontend/src/features/heatmap/` as A6 step 1 requires.
- Blast radius exactly the four named files across both commits. Nothing deleted,
  nothing orphaned, `grep` finds no other importer of `booksmart.heatmap`.
- `python -m ruff check src/booksmart/heatmap tests/heatmap` -> All checks passed.

---

## Findings

### [major] tests/heatmap/test_column.py: the whole flags surface is unpinned. Eight mutations survive the green suite.

Six of the eight flag constants are never asserted, and the `flags` **input**
parameter of `encode_column` is never passed by any test on either branch.
Applied and reverted, each alone, against `tests/heatmap -q`:

```
SURVIVED F_RESYNC_wrong_bit          FLAG_RESYNC      0x01 -> 0x08   10 passed
SURVIVED F_UNSEEDED_wrong_bit        FLAG_UNSEEDED    0x02 -> 0x04   10 passed
SURVIVED F_SUSPECT_wrong_bit         FLAG_SUSPECT     0x08 -> 0x02   10 passed
SURVIVED F_DIVERGED_wrong_bit        FLAG_DIVERGED    0x10 -> 0x20   10 passed
SURVIVED F_UNCONFIRMED_wrong_bit     FLAG_UNCONFIRMED 0x20 -> 0x10   10 passed
SURVIVED F_PARTIAL_wrong_bit         FLAG_PARTIAL     0x40 -> 0x01   10 passed
SURVIVED N24_full_frame_ignores_caller_flags   (flags = 0 before the pack)
SURVIVED N4_header_only_drops_caller_flags     (flags | FLAG_NO_MID -> FLAG_NO_MID)
```

Only `FLAG_SATURATED == 0x04` (`test_column.py:129`) and `FLAG_NO_MID == 0x80`
(`:206`) are asserted, and both only because A1's named test list happens to name
bit2 and bit7. The constants live at `src/booksmart/heatmap/column.py:28-35`; the
pass-throughs are at `:83` and `:106`.

**Why it is wrong.** The `FLAG_UNSEEDED -> 0x04` mutant is the sharpest case: it
makes UNSEEDED **collide with SATURATED**, so an unseeded column and a saturated
column become indistinguishable in the stored archive, and the suite stays green.
Those bits are not decoration. A-D19 (`:2988`) rules three seed states, one
persistence rule each, distinguished only by bit1 and bit5, and success criterion
8 (`:2890`) is *"All three seed states are represented and distinguishable"*.
A-D25 (`:2994`) rules the coarse-tier flag algebra entirely in terms of these bit
positions: bits 0/2/3/4 ORed, bit6 computed from `source_count < period`, bit1
only when every source was unseeded, bit5 for the middle state. Every one of
those rules is executed by A2 through this module's constants and through this
`flags` parameter, and today a wrong constant or a dropped pass-through is
silent, in bytes that are the archive.

The plan asks for this directly. The retained A1 step-1 requirement at `:1854`
reads *"pin every header field by literal offset with `struct.unpack_from`, magic
exactly `b"BKH2"`, header length, `len(payload) == 4 * level_count`, **each flag
bit at its assigned position**"*, disposition *"Keep, retargeted ... Everything
else is kept verbatim"*. Header length, magic and payload length are all pinned;
"each flag bit at its assigned position" is the one clause of that sentence that
is not. (Honest caveat, and it is why I did not call this a blocker: the same
disposition row also retains the stub technique, which the operative A1 step 1
explicitly overrides under gate 2 m5, so the row is not reliably operative. The
mutation evidence stands on its own regardless.)

**Suggested fix.** One test. Assert the eight constants against the frame table's
bit positions and that they are pairwise distinct; and pass a non-zero
`flags=FLAG_UNSEEDED | FLAG_PARTIAL` through `encode_column` on both the
full-frame and the header-only branch, asserting byte 5 carries it, and NO_MID
additionally on the header-only branch.

### [major] tests/fixtures/heatmap/bkh2_golden.bin: the golden column's discriminator fields are all 0 or 1, so `tier` and `source_count` are unpinned on the full-frame path, and A6 inherits the blind spot by construction.

```
SURVIVED N22_full_frame_tier_hardcoded_0          (tier -> literal 0)    10 passed
SURVIVED N23_full_frame_source_count_hardcoded_1  (source_count -> 1)    10 passed
```

The golden column is built with `tier=0` and `GOLDEN_SOURCE_COUNT=1`
(`test_column.py:20`, `:50-51`). `test_header_field_offsets` then asserts
`tier == 0` and `source_count == GOLDEN_SOURCE_COUNT == 1`, which is satisfied by
a codec that writes those two fields as constants. `test_header_only_frame` does
pass `tier=3, source_count=61` and does pin them, but that is a **separate**
`_HEADER.pack` call (`column.py:82-85`) on the header-only branch. Every real
coarse-tier column, which is where a wrong `tier` actually hurts, goes through
the full-frame branch at `column.py:105-109`, and there the two fields are
unpinned.

`tier` is not a minor field. It is the store's discriminator: A-D9 writes the row
column from the frame field, the primary key is `(ts, instrument, tier)`, and
A-D24's server-side tier selection filters on it. Success criterion 3 (`:2863`)
exists precisely to *"catch a tier that never emits, or emits at the wrong
period"*.

**And the propagation is the reason this is a major rather than a minor.** The
plan makes this one file *"the only mechanism that keeps two codecs in step"*
(A6 step 1, `:4148-4152`). 21 of the golden header's 40 bytes are zero, including
offsets 5, 6, 7, 8, 9, 10, 11, 36 and 37. So an A6 TypeScript decoder that reads
`flags` from offset 6, 7, 8, 9, 10 or 11, or reads `tier` from offset 37, gets the
right answer from the wrong offset and passes the shared golden check. The
fixture cannot do the job it was chosen for on those fields. This is cheap to fix
now and expensive later: A6 has not been written, so nothing yet reads the
fixture except this suite.

Lesser instances of the same shape, same batch, same method:

```
SURVIVED N25_header_only_ignores_epoch_ms   (epoch_ms -> 0 on the header-only pack)
SURVIVED N29_header_only_version_bump       (VERSION -> 3 on the header-only pack)
```

`test_header_only_frame` asserts only the fields A-D10 names explicitly, so the
header-only frame's `epoch_ms` (which is its whole address, A-D26) and its
`version` byte are unguarded on that branch.

**Suggested fix.** Rebuild the golden column with discriminating values:
`tier=2`, `source_count=4`, and a non-zero `flags`, and give the header-only test
`epoch_ms`, `version`, `symbol_id` and `reserved0` assertions. Regenerating the
fixture is free today and is not free after A6 lands.

### [minor] src/booksmart/heatmap/column.py:107: the `scale_ref` upper clamp is unpinned, and 7294dae's commit message states the mutation pass was complete when it was not.

```
SURVIVED N1_no_scale_ref_ceiling   min(max(scale_ref,1),MAX_U16) -> max(scale_ref,1)   10 passed
```

A-D11 (`:2980`) rules `scale_ref` *"clamped to `[1, 65535]`"*. Both halves are in
the code and both are load-bearing: without the ceiling, a `scale_ref` above
65,535 raises `struct.error` out of the encoder rather than clamping, which would
take the sampler down. That is reachable rather than theoretical, since
`scale_ref` is a p99 of level sizes and level sizes above 65,535 are exactly what
`FLAG_SATURATED` exists for. Probe: `encode_column(..., scale_ref=200000)`
returns 65535 today, so the guard works and nothing tests it.

The floor half *is* tested, by the test the implementer added in `7294dae` for
this very reason. That commit's message says *"The mutation pass found three
guards in column.py with no test on them"* and *"All three mutants now die"*. The
count is wrong on the same expression it was fixing, and this review found eight
more survivors besides. A mutation pass reported as complete is worse than one
reported as partial, because the next reader stops looking.

**Suggested fix.** Add `scale_ref=200_000 -> 65_535` to
`test_dropped_saturates_and_scale_ref_is_never_zero`, and correct the count in
the phase record rather than leaving the claim standing.

### [minor] src/booksmart/heatmap/column.py:97: the saturation boundary is unpinned.

```
SURVIVED N2_saturation_boundary_ge   `if size > MAX_U16` -> `if size >= MAX_U16`   10 passed
```

A size of exactly 65,535 is representable and is not a clamp, so it must not set
SATURATED. `test_saturation_sets_bit2` uses 70,000 only, so the boundary is free
to move by one in the direction that raises a false SATURATED on every
exactly-65,535 level. A-D25 ORs SATURATED across sources into every coarse frame,
so a false positive at tier 0 propagates up all four coarse tiers. Classic
off-by-one on a guard with a one-sided test.

**Suggested fix.** One extra arm in `test_saturation_sets_bit2`: a level of
exactly 65,535 round-trips at 65,535 with SATURATED **clear**.

### [minor] src/booksmart/heatmap/column.py:104 and :127: the plan's stated benefit of the ascending-addr invariant does not hold. A duplicate address is silently last-write-wins, which is the exact outcome the plan says the invariant prevents.

The frozen frame section says at `:3109-3112`: *"it means a producer bug that
emits duplicate addresses shows up as a sort violation rather than as a
last-write-wins overwrite nobody sees"*, and A-D9 restates it as *"A decoder that
assumes order against a producer that does not guarantee it is a silent
corruption"*. Probe against the shipped code:

```python
encode_column(epoch_ms=1, mid_tick=24000,
              levels=[(0, 24000, 700), (0, 24000, 42)], scale_ref=250)
# level_count = 2, addrs = [512, 512], sizes = [700, 42]
# sorted? True     strictly ascending? False
decode_column(frame).levels   # -> {(0, 24000): 42}      700 is gone, silently
```

`entries.sort()` produces a *non-decreasing* sequence, not a strictly increasing
one, and `decode_column` builds a dict, so a duplicate is exactly the
last-write-wins overwrite nobody sees. `test_entries_are_sorted_ascending_by_addr`
asserts strict ascent, but only over an input set with no duplicates, so it
cannot see this. Related, same root: `level_count` is written as `len(entries)`
with no saturation while `dropped` is clamped, so more than 65,535 entries (only
reachable through duplicates, since the non-crossed bound is 1,024 and the
crossed bound 2,048) raises `struct.error` out of the encoder.

Reachability is honestly low: `OrderBook` keys resting levels on `(price, side)`
(`feeds/rithmic/order_book.py:117`), so the live producer does not duplicate. But
"a producer bug" is the scenario the plan's sentence is about, so as built the
sentence is not true.

**Suggested fix.** Either raise in `decode_column` on a non-increasing `addr`
sequence, which makes the plan's sentence true and costs three lines, or feed a
duplicate into the sort test and pin whichever behaviour is wanted. Do not leave
the plan claiming a detection property the codec does not have.

### [minor] src/booksmart/heatmap/column.py:124: `decode_column` does not honour `level_count`, and nothing pins that it should.

```
SURVIVED N31_decode_ignores_level_count_reads_rest
         `for i in range(level_count)` -> range((len(frame)-HEADER_SIZE)//ENTRY_SIZE)
         10 passed
```

The two are equal on every frame this encoder produces, which is why the mutant
lives. It is listed at minor and not higher because A-D14 rules one base64 string
per column, so rev 1's concatenated multi-frame buffer no longer exists and no
caller hands `decode_column` trailing bytes. It is worth a line because A6 is
written against the same fixture, and a TS decoder that walks to the end of the
buffer instead of to `level_count` would also pass.

**Suggested fix.** Lowest cost is one assertion in `test_roundtrip` that a frame
with four bytes appended still decodes to exactly `level_count` levels.

---

## Refuted (7 of 13 raw findings did not survive)

1. **"7294dae adds tests after the implementation, so red-before-green was
   broken."** Refuted. The rule binds behaviour changes; `7294dae` changes no
   behaviour and adds guards a mutation pass identified, which is what
   `pin-the-defect` prescribes. I separately checked both new tests against the
   frozen frame table rather than against the code: `dropped` "saturating" and
   `scale_ref` "1 if NO_MID, never 0" are both in the table at `:3087-3092`, and
   the distinct-magic rationale is at `:3054-3058`. Requirement-backed, not
   implementation-derived.
2. **"The encoder hardcodes `(side << 15)` while the decoder uses `_SIDE_BIT`, so
   the two can desynchronise."** Refuted mechanically: `F_SIDE_BIT_desync`
   (`_SIDE_BIT 0x8000 -> 0x4000`) is KILLED by `test_addr_packs_side_in_bit15` and
   `test_roundtrip`. The desync is pinned. Style nit only, not reported.
3. **"`tests/heatmap/` is missing an `__init__.py` that 7 other test packages
   have."** Refuted. `tests/websocket/` and `tests/scripts/` also lack one, so it
   matches an existing pattern, there is no duplicate `test_column.py` basename
   anywhere in `tests/`, and whole-suite collection is clean at 5,725 tests.
4. **"`decode_column`'s magic check is unasked-for scope."** Refuted. The frame
   section justifies the distinct magic as making a divergence *"visible in the
   first four bytes rather than latent"* (`:3057-3058`), which requires a reader
   that looks. In-spirit, three lines, not drift.
5. **"`encode_column` raising `struct.error` on a negative size or a truncated
   frame is unhandled."** Refuted as a finding: the plan specifies no behaviour
   for either, no producer emits them, and inventing validation here would be the
   speculative error-handling that the design principles forbid.
6. **"`test_header_field_offsets` does not assert `len(payload) == 4 *
   level_count`, which `:1854` retains."** Refuted: `test_encode_golden_bytes`
   asserts `len(frame) == 40 + 4 * 4` and
   `test_out_of_band_levels_are_dropped_not_clamped` asserts `len(frame) == 40 + 4`
   against `level_count == 1`. Covered, just in a different test.
7. **"The `flags` input parameter is speculative scope for A1, which needs only
   the two bits it sets internally."** Refuted. A-D19 and A-D25 make it A2's only
   route to the seed and quality bits, and one keyword-only parameter is not an
   abstraction. What survives is not the parameter's existence but that no test
   exercises it, which is folded into the first major above.

---

## Open questions

- **The plan contradicts itself about the stub technique, and the implementer
  followed the operative text.** `:1854` retains rev 1's *"create the module with
  a stub `encode_bkh2()` returning a constructible but wrong buffer, so the
  assertions fail rather than the import"* and calls it *"what makes 'red for the
  stated reason, not a collection error' a checkable claim rather than a hope"*.
  The operative A1 step 1 (`:3285-3286`, `:3307`) rules the opposite under gate 2
  m5: import inside each body, no stub, red as `ModuleNotFoundError`. The
  implementer followed the operative text, which is the right call. The plan is
  the thing that needs a line, not this commit. Recorded here rather than as a
  finding because the plan is frozen and I do not edit it.
- **A criterion number is wrong in two places in the frozen plan.** A1 step 1
  calls `test_encode_golden_bytes` *"the Python half of success criterion 4"*
  (`:3291`) and A6 step 1 calls the shared fixture *"success criterion 4"*
  (`:4150`). Criterion 4 is the sampler's emission rate (`:2872`); the one they
  both mean is criterion 5, *"One frame, two decoders, identical output"*
  (`:2876`). Not the implementer's error and it changed nothing here.
- **Not checked:** the full Python suite was not run to completion. Three files
  outside this change are dirty in the shared working tree
  (`src/booksmart/feeds/nats_feed.py`, `src/booksmart/feeds/rithmic/order_book.py`,
  `src/booksmart/main.py`, +108 lines, no `heatmap` reference), which is the
  parallel session, and a 7m32s suite read mid-edit is the torn read this repo has
  been bitten by. Collection-only over all 5,725 tests is clean, `tests/heatmap`
  is 10/10 green, and nothing in the tree imports `booksmart.heatmap`, so the
  regression risk from this change specifically is nil.

---

## What I verified, and how

- `git show --stat` on both commits; `git show 8ce2ea8:tests/heatmap/test_column.py`.
- Hand-decode of the 56-byte golden literal against the frozen frame table.
- Byte-identity of the literal and `bkh2_golden.bin` in Python: `True`.
- Red state: `git worktree add ... 8ce2ea8 --detach`, then
  `PYTHONPATH=src python -m pytest tests/heatmap -q` -> `8 failed`, all
  `ModuleNotFoundError`.
- Green state: `PYTHONPATH=src python -m pytest tests/heatmap -q` -> `10 passed`.
- 33 mutations applied and reverted one at a time in a second detached worktree at
  `7294dae`, each followed by a full `tests/heatmap` run: 9 re-derived from the
  implementer's report (all KILLED, killer sets matching), 24 of my own (14
  KILLED, 10 SURVIVED). The survivors are the six findings above.
- `python -m ruff check src/booksmart/heatmap tests/heatmap` -> All checks passed.
- `PYTHONPATH=src python -m pytest tests -q --collect-only` -> 5,725 collected.
- Runtime probes of duplicate addresses, the `scale_ref` ceiling, oversize
  `level_count`, negative sizes, short frames and a lying `level_count`.
- `grep` for other importers of `booksmart.heatmap` and for `BKH2` across `src`,
  `frontend/src`, `tests`, `scripts`.

Both scratchpad worktrees were detached, outside the repository, and are now
removed. `git status` confirms the repository working tree carries no change from
this review other than this file.
