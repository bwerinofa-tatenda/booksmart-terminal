# HC1b stage 2 implementation brief

You are implementing **stage 2 only** of the heatmap divergence work. This brief is
self-contained for everything except the nine source edits, which are quoted at
character level in the plan file and must be read from there.

**Branch:** `hc1b-stage2`. **Base:** `fede6b87`. This is a throwaway worktree; do not
push, do not merge, do not touch `main`.

**Stage 1 is NOT in this tree and is not your concern.** Stage 2 depends on nothing in
stage 1. If you find yourself reading `divergence.py` or `main.py`, you have gone out of
scope.

---

## 1. Write your report as you go, before you verify anything

This is first because it is the rule most likely to be skipped, and because two earlier
`opencode` legs on this plan were killed by the harness for low memory, one of them
after doing real work that could not be recovered.

Create `tasks/hc1b-stage2-report.md` **as your first action**, before you read a source
file. Put a STATUS block at the top and update it after every step that changes state on
disk: `STATUS`, `LAST UPDATED`, `DONE` (each line with its sha), `NEXT` (the single next
command, written so a cold reader can run it), `DECIDED`, `OPEN`.

Then append to that file as you go: the red output when you have it, the green output
when you have it, each mutation row as you finish it, the gate outputs when they run.

**Treat your final message as a courtesy.** Everything that matters must already be on
disk when you send it. If you are killed halfway, the file is what survives.

---

## 2. What stage 2 is for, in one paragraph

Stage 1 stops the divergence flag firing on unobserved time. Stage 2 does not change any
flag and does not move a single rendered pixel. It records, in a header byte that is
currently always zero, **what share of a tier bucket's observed sources were diverged**.
Today the roll-up ORs the bit, so a bucket where 1 source of 4 diverged is
indistinguishable from one where all 4 did, and both grey the same. Stage 3 will set a
threshold `f` below which the bucket is not greyed at all, and `f` cannot be chosen
without first knowing that distribution. So stage 2 is the instrument: it makes the
distribution observable in production, queryable as `get_byte(frame, 37)`.

The bit's rule is unchanged. Nothing the renderer reads today changes value.

---

## 3. Rules that bind you and are not negotiable

1. **Red before green, and the red test is its own commit.** Commit the four failing
   tests alone, so the red state is in git history. Then the source edits that turn them
   green. Two commits, in that order.
2. **The decision record is already written.** The plan's commit sequence has a record
   commit ahead of these two; it is **D537 and D538, committed at `228213bd`, and it is
   not yours to write**. Do not touch `docs/work-inventory.md`.
3. **`src/booksmart/heatmap/column.py` is open for exactly three edits and nothing
   else.** D537 extends the grant to that file for the `diverged_fraction` parameter and
   the two `_HEADER.pack` writes that carry it, in those words. Do not touch `VERSION`,
   `decode_header`, `decode_column`, `DecodedHeader`, `DecodedColumn`, `_HEADER`,
   `_ENTRY`, the module docstring, or any other function in it.
4. **Two files, total:** `src/booksmart/heatmap/sampler.py` and
   `src/booksmart/heatmap/column.py`, plus `tests/heatmap/test_sampler.py` for the
   tests. Nothing else.
5. **Comment budget**, enforced by `scripts/comment_budget.py` on the pre-commit hook: 3
   consecutive comment lines, 15-line docstrings, and past 10 net added comment lines a
   diff caps at 50% comment share. S2-E5 exceeds the block cap deliberately and carries
   its own `# budget:` pragma in the quoted replacement text; **transcribe that pragma
   line, do not drop it**, or the hook refuses the commit.
6. **No emoji in any code file or any commit message.**
7. **Commit messages** follow Chris Beams: subject at 72 characters, the summary after
   the `type(scope):` prefix at 50, lowercase after the prefix, blank line before the
   body, no trailing period, body wrapped at 72, **no em dash**, no AI attribution
   footer. A `commit-msg` hook enforces the mechanical half.
8. **If any edit's quoted current text is not found exactly, STOP and report it.** Do not
   search for something similar and do not adapt. A near-match means the tree moved and
   this brief is stale, which is a fact I need rather than a problem for you to route
   around.

---

## 4. Environment

**Use PowerShell for everything. Do not use the Bash tool at all on this host.** It
silently no-ops intermittently here, in three separate modes, and its failure direction
is a false clean: an empty return from `ruff check` or `pytest -q` looks exactly like a
pass. Avoiding it entirely is cheaper than probing it.

```powershell
$env:PYTHONPATH="src"
python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
```

`PYTHONPATH=src` is **mandatory**: the editable install resolves `booksmart` to a sibling
repo, so without it you are testing another tree. `--no-cache` is **load-bearing**:
ruff's cache is keyed on mtime and without this flag it reports clean on a tree that is
not.

The baseline on `fede6b87` is **7784 passed, 1 skipped, 26 deselected**, measured
2026-09-09. Anything else failing at the start is not yours; stop and report it.

While iterating, the fast loop is:

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/heatmap/test_sampler.py -q
```

---

## 5. Commit 1: the red tests

Four tests, all in `tests/heatmap/test_sampler.py`. **Reuse the helpers that already
exist in that file. Do not write new fixtures, new clocks or new stub books.** Everything
you need is already imported at the top: `FLAG_DIVERGED` (`:24`), `FLAG_NO_MID` (`:25`),
`decode_column` (`:32`).

All four are **small** by the project taxonomy: one process, memory, no socket, no
subprocess, no sleep, no database, no wall clock. Do not add a size marker; the directory
default is small and that is correct here.

### The one fact that shapes all four

⚠️ **`decode_column` does not expose this byte.** `column.py:155` unpacks it into
`_reserved1` and discards it, and neither `DecodedHeader` nor `DecodedColumn` carries a
field for it. **Adding one is outside D537's grant.** So assert on the raw frame:
`frame[37]`. Measured 2026-09-09 against `_HEADER = "<4sBBHIQiHHiHHBBH"`: the header is
40 bytes, byte 36 is `tier`, **byte 37 is the field you are writing**, and bytes 38-39
are `source_count`.

That is also the better seam, not a workaround. `scripts/heatmap_flag_survey.sql` reads
production rows as `get_byte(frame, 37)`, so a test asserting on `frame[37]` asserts on
exactly the bytes stage 3's calibration will read.

Use `decode_column(frame).source_count` alongside it to prove the denominator, so each
test states both halves of the fraction it is checking.

### Reading the emissions

`_emitted(sampler, epoch_seconds)` and `_by_tier(emissions, tier)` already exist, but
`_by_tier` decodes and drops the raw bytes. **Do not change `_by_tier`**; every other
caller depends on its shape. Filter inline instead:

```python
tier1 = [f for f, ts, k in out if k == 1]
```

Model the driving loop on `test_coarse_flag_aggregation_ors_the_monotone_bits`
(`:611-622`), which already does exactly this shape: a mutable `flags` closed over by
`extra_flags=lambda: flags`, reassigned per iteration.

### T1 `test_an_emitted_tier_frame_carries_the_diverged_fraction`

The main red. Book `_StubBook([(100.0, "BUY", 4)], bbo=_BBO(100.0, 100.0))`, sampler
`_sampler(book, extra_flags=lambda: flags)` at the default `interval_ms=1000`. Four
samples at `t * 1000` for `t in range(4)`, with `flags = FLAG_DIVERGED if t == 2 else 0`,
so exactly one source of four diverged.

Take the single tier-1 frame. Assert `decode_column(frame).source_count == 4` and
**`frame[37] == 64`**, which is `round(255 * 1 / 4)`.

### T2 `test_the_diverged_count_resets_with_the_bucket`

Same book and sampler, eight samples for `t in range(8)`, `flags = FLAG_DIVERGED if t ==
2 else 0`. That puts the divergence in the first tier-1 bucket and leaves the second
clean.

Two tier-1 frames. Assert the first is `64` at byte 37 and the **second is `0`**, and
that the second decodes to `source_count == 4` so the emptiness is not an empty bucket.

### T3 `test_a_single_diverged_source_in_a_thousand_still_reads_nonzero`

The floor guard, and the reason the `max(1, ...)` exists. Build with `interval_ms=1`,
which is legal because `1000 % 1 == 0`, giving 1000 samples per second and a tier-0
bucket that expects 1000 sources. Drive `now_ms` from 0 to 999 inclusive, one call each,
with `flags = FLAG_DIVERGED if now_ms == 500 else 0`.

Tier 0 closes once, at `now_ms == 999`. Assert `decode_column(frame).source_count ==
1000` and **`frame[37] == 1`**. A bare `round` gives `round(0.255) == 0` here, so this is
the only test in the set that can tell the floor from its absence, and it is what makes
an unset byte an exact legacy discriminator for D538.

### T4 `test_the_header_only_frame_carries_the_diverged_fraction`

The coverage that S2-E9 alone does not give you. `encode_column` has **two** pack sites,
and the second is the `mid_tick is None` branch at `column.py:119-122`. Apply S2-E9 and
skip S2-E8 and T1 to T3 all still pass, because none of them reaches that branch.

Use a bare `_StubBook()`: no levels, no bbo, so `get_bbo()` returns `None`, no mid is
available, and the tier frame takes the header-only branch. Four samples as in T1, with
divergence on one.

Assert `len(frame) == 40`, `decode_column(frame).flags & FLAG_NO_MID`, and **`frame[37]
== 64`**.

### Confirm the red is red for the right reason

Before committing, run the four and paste the output. All four must fail on
**`frame[37]` being 0**, not on an exception. If any of them errors instead of asserting,
stop and report it: an error means the test is not reaching the seam it claims to test.

---

## 6. Commit 2: the source edits

Read `tasks/heatmap-continuity-2026-09-07.md`, section **`## Exact edits for the
implementer`**, subsection **`### Stage 2 edits`**, items **S2-E1 through S2-E10**. Every
one carries its current text and its replacement text verbatim. Apply exactly those.

**Do not apply the `S1-*` items.** Stage 1 is a separate package and is not in this
brief.

Anchor on the quoted text, not on the line numbers in the plan, which have drifted
before. Verified exact against `fede6b87` on 2026-09-09: S2-E4 at `sampler.py:429-430`,
S2-E5 at `:472-473`, S2-E6 at `:483-484`, S2-E7 at `column.py:103-104`, S2-E8 at `:121`,
S2-E9 at `:145`.

Three things the plan states and that are easy to get wrong:

- **S2-E10 is a NO-EDIT item.** `FLAG_DIVERGED` is already imported in `sampler.py` at
  `:27`, because `_MONOTONE_FLAGS` at `:48` uses it. Add no import.
- **Do not guard the division in S2-E5.** `tier_state.sources` is never zero on either
  emit path: the rollover emit is gated by `if tier_state.sources > 0` at `:419`, and the
  bucket-close emit at `:441` is reached only after `tier_state.sources += 1` earlier in
  the same call. A guard for an impossible case is what the project's simplicity rule
  forbids.
- **Do not renumber, reorder or reformat the pack calls.** The byte layout is the on-wire
  contract and the frame fixtures pin it.

⛔ **Do not touch the `encode_column` call at `sampler.py:185`.** That is the **live**
frame on the sample grid, and it is a different sink from the one you are changing.
`sampler.py:216-220` says so in its own docstring: `emit` takes the stored tier roll-up,
`live` takes the frame on the sample grid, and D345 puts the store and the wire behind
separate settings. It will look like an obvious place to pass the new parameter through.
It is not. Adding it there is outside the grant, changes the wire contract with no
`VERSION` bump, and destroys the legacy discriminator D538 rests on.

---

## 7. Mutation passes

`pin-the-defect` binds. After green, apply each mutant, confirm the named test is what
fails, then revert the mutant. Report the result as a table, appended to your report file
row by row as you go.

Run the one file for these, which takes about a second:

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/heatmap/test_sampler.py -q
```

The full suite runs once at the end, in section 8. Do not run it per mutant.

| # | Mutant | Must fail |
|---|---|---|
| 1 | Drop the `diverged_sources += 1` increment in S2-E4 | T1, T2, T3, T4 |
| 2 | Delete `self.diverged_sources = 0` from `_TierState.reset` only, leaving it in `__init__`, so the count accumulates across buckets | T2, and only T2 |
| 3 | Replace `max(1, round(...))` with a bare `round(...)` | T3, and only T3 |
| 4 | Revert S2-E8 alone, so the header-only pack writes a literal `0` again | T4, and only T4 |
| 5 | Make `_pack_tier` pass `diverged_fraction=255` unconditionally | T2, on the clean second bucket |

Mutants 2, 3 and 4 each name a single test **and only that test**, which is the property
worth checking: if mutant 4 also fails T1, then T1 is not reaching the branch it thinks
it is.

Mutant 5 is the anti-silence guard in the direction the others miss. Mutants 1 to 4 all
push the byte **down**, and every one of them is killed by a test asserting a non-zero
value. Nothing in rows 1 to 4 would catch an implementation that simply wrote a constant,
because T1 and T4 both expect 64 and T3 expects a floor. T2's clean bucket is the only
assertion in the set that a constant cannot satisfy.

If a mutant survives, that is a finding, not a nuisance. Report it rather than adding a
test to paper over it.

---

## 8. Gates and the report

Both gates, full output pasted into the report file:

```powershell
$env:PYTHONPATH="src"; python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
```

The suite must be **7784 + 4 = 7788 passed**, 1 skipped, 26 deselected. A different
number is a fact to report, not to reconcile silently.

The report must hold, in this order: the two commit shas, the red output before the fix,
the green output after, the mutation table, both gate outputs, and anything you deviated
from in this brief with the reason. All of it in the file, appended as you went, not
composed at the end.

---

## 9. Stop conditions

Stop and report rather than working around any of these:

- A quoted anchor is not found exactly.
- A test was already failing before you started.
- A mutant survives.
- A test errors during the red run instead of asserting on `frame[37]`.
- The change appears to need `decode_column`, `decode_header`, `DecodedHeader`,
  `DecodedColumn` or `VERSION`.
- The change appears to need a file other than `sampler.py`, `column.py` and
  `tests/heatmap/test_sampler.py`.
- The change appears to need the `encode_column` call at `sampler.py:185`.
- An existing test has to change. **Zero forced edits is the prediction**, because the new
  parameter defaults to 0 and `test_column.py:82` asserts on an encoder call with no
  divergence input. If you find one that does have to change, that is a finding and a
  stop, not a fix.
- Anything makes you want to touch `.env.prod`, `config/`, `skills/`, `frontend/dist`,
  `deploy/`, or run a deploy. None of those are in scope and several are live production
  paths.
- Do not commit `opencode.json` if one is present in the worktree root.
