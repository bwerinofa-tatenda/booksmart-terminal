# HC1b stage 2 - adversarial phase review

```
STATUS: in progress
LAST UPDATED: all six findings recorded with their evidence; two candidates refuted;
              prefactor resilience check done; ruff gate run with a control; working
              tree confirmed clean. Awaiting one clean-baseline full-suite run.
TOOLS: PowerShell WORKS (probe `probe-ps-9f3c2a`, re-probed three times since; `git
       rev-parse HEAD` -> 91bab5f632f1a1d4ea71c3ae7fc291c045adea9f). Bash is DEAD on this
       host in the nothing-ran mode: a uniquely named side-effect probe
       (`bashprobe-k7m2q9.txt`, token `probe-bash-k7m2q9`) left NO file (PowerShell
       `Test-Path` -> False) and `wc -l` on an existing file returned empty stdout. Both
       halves of the D484 three-part probe failed. All gates, mutants and git reads here
       run through PowerShell; files are read with `Read`.
       (An auto-mode system reminder asked for Bash-first working; overridden by the
       operator's brief and by the measured dead tool.)
       MUTATION HARNESS: `src/` copied to `<scratchpad>/mutsrc/src` (218 .py files), with
       `config/` and `skills/` junctioned beside it so `PROJECT_ROOT`
       (`products/profiles.py:41`) resolves. Mutants applied THERE, never in the shared
       working tree; `$env:PYTHONPATH=<scratchpad>\mutsrc\src` proven to be what resolves
       (`booksmart.heatmap.sampler.__file__` prints the scratch path). Final SHA-256 of the
       scratch `sampler.py` equals the repo's, and `git status --porcelain` shows no dirty
       path under `src/`, `tests/` or `scripts/`. NO TRACKED FILE WAS MODIFIED.
CHECKED: both commits' full diffs and numstats; tasks/hc1b-stage2-brief.md @ d881114a;
       the plan's S2-E1..S2-E10 (tasks/heatmap-continuity-2026-09-07.md:1360-1516);
       column.py and sampler.py at 14a5c624 in full; every encode_column call site
       including scripts/probe_column_stream.py's _Timer wrapper; the store write path
       (main.py `_heatmap_emit`, `_start_column_sampler`) and read path
       (heatmap/repository.py); frontend/src/features/heatmap/bkh2.ts;
       scripts/heatmap_flag_survey.sql in full; D532/D537/D538 in docs/work-inventory.md;
       scripts/comment_budget.py over the range with a control; the plan STATUS block at
       91bab5f6; branch topology and the base commit.
CONFIRMED: F1 major; F2, F3, F4, F5, F6 minor. Details below, each labelled with how it
       was established.
REFUTED: R1 the 255-to-256 off-by-one candidate; R2 the "verification record exists only
       in a context window" candidate. Both died to a command.
OUTSTANDING: one clean-baseline full-suite run (background job bpqx3nxxg) to corroborate
       the 7788 figure the survival claims are read against. Nothing else.
```

Subject: the two-commit range `770e7953..14a5c624` on `main`, plus the brief at `d881114a`.
Line numbers cite those revisions (`git show 14a5c624:<path>`).

**Verdict: ACCEPT WITH FIXES.** One major (F1), five minors. No blocker. Not an
escalation candidate: observation only, no flag rule change, no rendered pixel moves, not
the live trading or emission path, not a whole-plan close, and nothing here is
irreversible.

**Cull: 9 raw candidates -> 6 verified, 2 refuted, 1 folded into another.**

---

## Findings

### F1 [major] `src/booksmart/heatmap/sampler.py:485` - the denominator decision is pinned by nothing

`diverged_fraction = max(1, round(255 * tier_state.diverged_sources / tier_state.sources))`

**Problem.** Replacing `tier_state.sources` with `expected` (the local three lines above,
`sampler.py:470`) leaves the **entire suite green**:

```
mutant: / tier_state.sources  ->  / expected
PYTHONPATH=<scratch>\mutsrc\src python -m pytest tests -q
7788 passed, 1 skipped, 26 deselected, 242 warnings in 250.34s (0:04:10)
```

Byte for byte the clean baseline count. Not one of 7788 tests, the four new ones included,
can tell the two denominators apart.

**Not an equivalent mutant.** All four new tests happen to run at `sources == expected`, so
the distinction is invisible to them by construction: T1, T2 and T4 use tier 1 at
`interval_ms=1000` with four consecutive samples (`sources = expected = 4`); T3 uses tier 0
at `interval_ms=1` with 1000 samples (`sources = expected = 1000`). The denominators differ
exactly on a **short** bucket, which is what `FLAG_PARTIAL` marks. Measured with a probe
built from the suite's own `_StubBook`, `_BBO` and `_sampler` helpers - one sample at epoch
second 3, so tier-1 bucket 0 closes with one source of an expected four, and that source
diverged:

| | `source_count` | `FLAG_PARTIAL` | `FLAG_DIVERGED` | **byte 37** |
|---|---|---|---|---|
| clean `14a5c624` | 1 | True | True | **255** |
| mutant (`/ expected`) | 1 | True | True | **64** |

**Why this matters more than an ordinary missing case.** The denominator is the whole
semantic content of the byte. The commit message argues it in a paragraph, the plan makes
it a recorded decision, and stage 3 picks threshold `f` off the distribution it produces.
And short buckets are not a corner: `scripts/heatmap_flag_survey.sql` has four queries
(Q2, Q4, Q10, Q11) that split the population on `src < expected`, and Q8/Q9 exist purely to
characterise short-bucket runs on NQ. So the unpinned case is the one the calibration is
most about. This is the same shape as stage 1's unpinned seam: the behaviour can be
inverted in production and the green suite says nothing.

**Suggested fix.** One arm, from helpers already imported in the file, no new fixture:

```python
def test_the_fraction_divides_by_observed_sources_not_expected_ones() -> None:
    book = _StubBook([(100.0, "BUY", 4)], bbo=_BBO(100.0, 100.0))
    sampler = _sampler(book, extra_flags=lambda: FLAG_DIVERGED)
    out: list[tuple[bytes, int, int]] = []
    sampler.sample(3000, emit=lambda f, ts, k: out.append((f, ts, k)))

    frame = [f for f, _, k in out if k == 1][0]
    decoded = decode_column(frame)
    assert decoded.source_count == 1 and decoded.flags & FLAG_PARTIAL
    assert frame[37] == 255, "1 of 1 OBSERVED, not 1 of 4 expected"
```

Reads 255 clean and 64 under the mutant, so it kills it.
**VERIFIED BY RUNNING A MUTANT.**

### F2 [minor] `src/booksmart/heatmap/sampler.py:190` - the deliberate live-frame prohibition is pinned by nothing

The brief's own STOP condition and the plan both forbid passing `diverged_fraction` to the
live `encode_column` call, and the brief says outright that "it will look like an obvious
place to pass the new parameter through". Nothing mechanical enforces that.

Mutant: insert `diverged_fraction=255 if flags & FLAG_DIVERGED else 0,` after `tier=0,`
in the live call.

```
PYTHONPATH=<scratch>\mutsrc\src python -m pytest tests -q
7788 passed, 1 skipped, 26 deselected, 242 warnings in 226.67s (0:03:46)
```

**Survives the whole suite.** So the exact edit the brief spent a paragraph forbidding can
be made with no test objecting.

**Why minor rather than major, stated rather than hidden.** The blast radius is small
today. `run()` keeps the two sinks separate (`emit` vs `live`, D345), so a live frame never
reaches `heatmap_columns` and D538's stored-row discriminator is safe either way; and
`bkh2.ts:84` never reads offset 37, so no client decode changes. The damage would be a
silent wire-format change with no `VERSION` bump.

**But it is a live forward hazard for stage 3, and that is the part worth acting on.**
Stage 3 greys in the renderer, and the renderer consumes both live columns (WebSocket) and
stored columns (history action) through the same decode. As it stands, a live column always
reads byte 37 == 0 while the same second reloaded from history reads the real fraction, so
a greying rule written off byte 37 would grey the two differently. Nothing in the repo
records that constraint. **Brief question: "does anything downstream assume the live and
stored frames agree on this byte?" - nothing does today, and stage 3 must not.**

**Fix, two lines.** A test asserting the live frame's byte 37 is zero even when the sample
diverged (`sampler.sample(...)`'s return value, no `emit` needed), plus one sentence in the
plan's stage-3 section naming the asymmetry. **VERIFIED BY RUNNING A MUTANT.**

### F3 [minor] `src/booksmart/heatmap/sampler.py:435` - which flag is counted is pinned by nothing

`if flags & FLAG_DIVERGED:` -> `if flags & _MONOTONE_FLAGS:` leaves
`tests/heatmap/test_sampler.py` green (71 passed) and `tests/heatmap tests/websocket`
green (487 passed). Non-equivalent at the API: one `FLAG_SATURATED` source of four reads
**64** under the mutant and **0** clean, measured.

**Minor because it is unreachable through the current production wiring**, and that is
worth saying plainly: `extra_flags` is bound once, at `main.py:1998`, to
`BboDivergenceMonitor.check`, which returns `FLAG_DIVERGED` or `0` and nothing else
(`divergence.py:74-110`). `FLAG_RESYNC`, `FLAG_SATURATED` and `FLAG_SUSPECT` are imported
into `sampler.py` only to build `_MONOTONE_FLAGS` and never reach `_accumulate`'s `flags`.
So today the mutant is behaviourally equivalent in production. It becomes live the moment
anything else feeds `extra_flags`, which is a public constructor parameter.

**Fix is free.** `test_coarse_flag_aggregation_ors_the_monotone_bits`
(`test_sampler.py:606-622`) already parametrizes over exactly the four monotone bits with
the identical driving loop and already builds the discriminating state; it asserts only
`column.flags & bit`. One added line there kills the mutant:

```python
assert frame[37] == (64 if bit == FLAG_DIVERGED else 0)
```

**VERIFIED BY RUNNING A MUTANT.**

### F4 [minor] `src/booksmart/heatmap/sampler.py:482` - the comment points at the wrong decision

The new block ends `... makes an unset byte an exact legacy discriminator. D532 stage 2.`

**D532 is not that decision.** `docs/work-inventory.md:559` D532 is *"THE ROOT CAUSE OF THE
OPERATOR'S BANDS IS IN `src/booksmart/heatmap/divergence.py`, NOT IN `sampler.py`"* - the
HC1b root-cause diagnosis, about `BboDivergenceMonitor.check()`'s cadence-dependent dwell.
It says nothing about the byte, the floor or the legacy cohort. The decision that rules
exactly the sentence the comment makes is **D538** (`work-inventory.md:566`): *"Stage 2
does NOT bump the frame `VERSION`, and the legacy cohort is identified in-band instead."*
The parameter grant is **D537** (`:565`).

This is precisely what the project's comment rule exists to get right - "the record goes to
the record ... the comment cites the identifier and stops". A reader following the pointer
lands on a `divergence.py` root-cause row and finds nothing about the claim above it.

**Not the implementer's error.** The string was transcribed verbatim from the plan's S2-E5
replacement text (`tasks/heatmap-continuity-2026-09-07.md:1446`), written before D537 and
D538 were allocated, and the brief forbade adapting quoted text. **Fix both sites**, or a
later re-application restores it.

**Established by reading, corroborated by commands** (`Select-String` over
`docs/work-inventory.md` for D532/D537/D538, then reading D532's row in full). No mutant
applies to a comment; this is an ANALYTIC finding on the code and a MEASURED one on the
register.

### F5 [minor] `src/booksmart/heatmap/sampler.py:476-488` - the A-D25 comment is orphaned from its code

Before the change, `# A-D25: bit1 only when EVERY source was unseeded ...` sat directly
above `seen = tier_state.seen_states` and the seed-bit branch it explains. S2-E5 inserted
the new five-line comment plus a five-line statement **between** them, so A-D25's comment
now reads as a preamble to `diverged_fraction` and its own code is ten lines below.

The two paragraphs are also one contiguous block by `scripts/comment_budget.py`'s own rule
("only a line of CODE ends a block; blank lines do not"), which is part of why the region
needed a `# budget:` pragma. The gate passes because it scores added lines only, so the
mechanical half is satisfied and the readability half is not.

**Fix:** move the new comment and its statement above the `if tier_state.sources <
expected:` PARTIAL branch, or below the seed-bit branch, so each comment sits on the code
it describes. Behaviour-neutral either way: `diverged_fraction` reads nothing those
branches write.

**ANALYTIC**, established by reading the diff hunk, which shows the insertion point
directly. No mutant applies.

### F6 [minor] `src/booksmart/heatmap/sampler.py:484-488` - a one-line form of the same statistic exists, using an already-imported module

Five lines plus a four-line justification comment compute what
`math.ceil(255 * d / s)` computes in one, and `math` is already imported at
`sampler.py:19`. Ceiling gives the floor property structurally rather than by a special
case: it is 0 exactly when `d == 0`, at least 1 whenever `d >= 1`, and exactly 255 when
`d == s`, which is the whole of what the `max(1, ...)`, the `if ... else 0` and most of the
comment are there to secure.

**Measured as a drop-in.** Substituted into the scratch tree it produces an identical
emission table for T1's scenario (`tier0 0/0/255/0`, `tier1 64`) and
`tests/heatmap/test_sampler.py` returns **71 passed**.

**The tradeoff, stated rather than buried.** The two disagree on inexact cases, always in
the up direction: `(d=1, s=6)` gives 42 now and 43 under ceil; `(d=7, s=20)` gives 89 and
90. So ceil biases every bucket up by under half a level, where the present form biases
only at the floor. For a threshold `f` chosen off the distribution that is a sub-level
shift, but it is a real difference and the choice is the implementer's under the project's
autonomy rule, not mine to impose. I raise it because the current form's complexity is
what the four-line comment exists to explain, and one line would need no explanation.

**VERIFIED BY RUNNING THE SUBSTITUTION**, including the disagreement set.

---

## Refuted

Each of these I raised against the code and each died to a command, not an argument.

### R1 - "the `255` scale constant is an unpinned off-by-one" - REFUTED

Hypothesis: `round(255 * d / s)` -> `round(256 * d / s)` would survive, since
`256 * 1 / 4 == 64.0` and `255 * 1 / 4 == 63.75` both round to 64, and `256/1000` still
floors to 1, so all four new tests would agree. Had it survived, the top of the range would
be unpinned and the mutant would crash `struct.pack` on a fully diverged bucket, losing a
whole sample slot through `_accumulate`'s re-raise.

**Refuted by running it.** `4 failed, 67 passed`. The mutant dies with
`struct.error: 'B' format requires 0 <= number <= 255` at `column.py:143` and `:120`,
killed by T1, T2, T4 **and** the pre-existing
`test_coarse_flag_aggregation_ors_the_monotone_bits[16-DIVERGED]`. My hypothesis was wrong
because each of those tests also closes **tier-0** buckets of one source, and the one
carrying `FLAG_DIVERGED` is a 100%-diverged bucket, so `d == s` is exercised incidentally.

Measured clean, T1's scenario, every emission:

```
tier=0 ts=1000 source_count=1 byte37=0
tier=0 ts=2000 source_count=1 byte37=0
tier=0 ts=3000 source_count=1 byte37=255   <- the saturation case
tier=0 ts=4000 source_count=1 byte37=0
tier=1 ts=4000 source_count=4 byte37=64
```

That answers the brief's rounding question directly: **a 100%-diverged bucket reads exactly
255, never less.** Banker's rounding is a non-issue too: the only tie realistic `(d, s)`
pairs produce is `d/s == 1/2` (`127.5`), which goes to 128 under both banker's and half-up,
so the two rules never disagree here.

### R2 - "the stage-2 verification record exists only in a context window" - REFUTED

The brief's section 1 made `tasks/hc1b-stage2-report.md` non-negotiable and the first
action. That file does not exist on disk and has never existed in git
(`git log --all -- tasks/hc1b-stage2-report.md` returns nothing), which under the project's
2026-08-14 ruling would be an incident rather than a schedule item.

**Refuted.** The substance is committed at `91bab5f6`, in the plan's own STATUS block,
which is the home that ruling prescribes: the three shas (`d881114a`, `770e7953`,
`14a5c624`), the gate figures (7788 passed / 1 skipped / 26 deselected, ruff clean at exit
0), the baseline arithmetic (7784 + 4), and the mutation result including its
discriminating property - *"all five mutants killed, and mutants 2, 3 and 4 each killed
exactly one test and no other"*. What is absent is only verbatim console output, which is
not what the ruling protects. The brief's report file was addressed to a dispatched
implementer, and `91bab5f6` also records why no leg was dispatched.

### R3 (folded) - "the four tests are change detectors on the header layout"

Folded into the resilience result below rather than kept as a finding: it did not survive
the prefactor.

---

## Areas attacked and found clean

- **Test resilience, D497 axis 2, measured with a prefactor.** I moved the fraction
  computation off `_pack_tier` and onto `_TierState` as a `diverged_fraction()` method -
  a behaviour-preserving restructuring that relocates the private-state access, which is
  where a change detector bites. Behaviour preservation shown FIRST, not assumed: the
  emission table for T1's scenario and the short-bucket probe are byte-identical before and
  after. Then `tests/heatmap tests/websocket` returns **487 passed with no test file
  touched**. **Zero forced assert edits, zero forced arrange edits.** The four tests are
  resilient as well as sensitive.
  The raw `frame[37]` index is not a hidden change detector either: the header layout is
  the on-wire contract, it is already asserted by offset in `tests/heatmap/test_column.py`
  and in the TypeScript `bkh2.test.ts`, and `scripts/heatmap_flag_survey.sql:83-84` reads
  production rows through the identical `get_byte(frame,37)`. Asserting on the byte the
  production query reads is the seam, not a workaround.
- **Zero forced edits to existing tests, as the brief predicted.** `git show 770e7953
  --numstat` is `66 0 tests/heatmap/test_sampler.py` - additions only - and
  `14a5c624 --numstat` touches no test path at all.
- **Red-before-green is in git history.** `770e7953` touches no `src/` path; `14a5c624`
  touches no test path. The red state is recoverable from the repository.
- **Every `encode_column` call site.** Only two are production. The rest are tests plus
  `scripts/probe_column_stream.py`, whose `_Timer.__call__(self, *args, **kwargs)`
  (`:126`) forwards keywords, so the new keyword-only parameter does not break the probe.
  **Brief question 3: clean.**
- **The store write path preserves byte 37 and is pinned.** `main.py:1924-1940`
  `_heatmap_emit` writes `"frame": frame` verbatim, and
  `tests/heatmap/test_store_wiring.py:1248` pins `row["frame"] == frame` byte-for-byte.
  The read path (`heatmap/repository.py:128,206`) base64-encodes the bytes without
  re-packing. **Brief question 1: YES**, in two halves meeting at the
  `emit(frame, ts, tier)` signature. No arm composes them end to end, but each half is
  pinned and the interface carries the frame unchanged.
- **Brief question 2, the keyword-only default-0 degradation.** Reachable in principle,
  but the one production caller that must pass it is `_pack_tier`, and deleting
  `diverged_fraction=diverged_fraction` there fails all four new tests immediately (they
  would read 0 against 64, 64/0, 1 and 64). The degradation that is NOT caught is the
  opposite direction, and that is F2.
- **`diverged_fraction` cannot overflow the `B` slot.** `diverged_sources` increments only
  inside the block that increments `sources` (`sampler.py:434-436`), so `d <= s` always.
  Measured: the saturation case packs exactly 255.
- **D538's discriminator holds under attack.** I looked for a post-deploy row with
  `FLAG_DIVERGED` set and byte 37 == 0 and there is none, structurally rather than
  incidentally: `FLAG_DIVERGED` reaches the emitted frame only through
  `tier_state.flags |= flags & _MONOTONE_FLAGS` at `sampler.py:437`, one line below the
  increment and off the same `flags` local; nothing else in `_pack_tier` (`FLAG_PARTIAL`
  0x40, `FLAG_UNSEEDED` 0x02, `FLAG_UNCONFIRMED` 0x20) or in `encode_column`
  (`FLAG_NO_MID` 0x80, `FLAG_SATURATED` 0x04) sets bit 0x10; `reset()` clears both
  counters together; and the rollover emit at `:424-429` packs the state it is about to
  reset. So post-deploy `byte 37 > 0` and `FLAG_DIVERGED` are exactly equivalent, and
  `heatmap_flag_survey.sql:81-85` Q5 is the right query for the legacy cohort.
- **The `FLAG_PARTIAL` / `source_count` redundancy question.** The byte is not a
  restatement of anything already in the header. `source_count` is the denominator and
  `FLAG_PARTIAL` is `sources < expected`; the numerator `d` appears nowhere else, and a u8
  count would not do, because at `interval_ms=50` a tier-4 bucket expects 5,120 sources.
  A fraction is the right encoding for a u8.
- **Scope and drift.** Exactly the three files the brief allows. No `VERSION` bump, no
  `decode_header`/`decode_column`/`DecodedHeader`/`DecodedColumn` edit, no
  `docs/work-inventory.md` touch, no `_by_tier` change, no import added (S2-E10 honoured),
  `# budget:` pragma transcribed. S2-E1 to S2-E9 match the plan's quoted replacements
  character for character.
- **The helpers the tests bypass.** Filtering `[f for f, _, k in out if k == 1]` inline
  rather than through `_by_tier` is correct: `_by_tier` decodes and discards the raw bytes,
  and 31 other call sites depend on its shape. The four-fold repetition is DAMP and reads
  fine; a `_raw_by_tier` helper would be defensible but buys little. **Not a finding.**
- **The comment-budget gate passes the range.** `scripts/comment_budget.py --range
  770e7953~1..14a5c624` exits 0, and the instrument is proven live by a control (a bogus
  range exits 2 with a real git error), so exit 0 is a pass and not a silent no-op.

---

## Open questions

1. **Stage 3 needs a distribution query the survey does not have.** `heatmap_flag_survey.sql`
   Q5 counts byte 37 as zero vs nonzero, which is the D538 legacy discriminator, but
   nothing in the file histograms `get_byte(frame,37)`. That is exactly the artifact stage
   2 exists to produce, and adding it was outside this brief's file grant. Whether it
   belongs in the survey now or in stage 3's own calibration script is the operator's call.
2. **Q5 has no `ts` boundary.** Legacy rows persist forever, so a bare Q5 will report a
   permanent `flagged_byte37_zero` count. That is correct and harmless for identifying the
   cohort, but stage 3's calibration population should be scoped by the deploy timestamp or
   by `byte37 > 0`, not by row count. Worth one sentence in the stage-3 section.
3. **The change is committed to `main`, while the brief said `Branch: hc1b-stage2 ... do
   not touch main`.** `91bab5f6` records why (the work was implemented in-session rather
   than dispatched, on a memory-margin argument), and the resulting history is linear with
   the red commit intact, so the property the instruction protects survived. Flagging it
   only so the deviation is not silent; I do not think it needs action.

---

## What I verified

| Check | Result |
|---|---|
| `tests/heatmap/test_sampler.py` @ 14a5c624, scratch src | 71 passed in 0.78 s |
| Full suite under mutant M-A (`/ expected`) | **7788 passed, 1 skipped, 26 deselected in 250.34 s - SURVIVES** |
| M-A non-equivalence probe (short tier-1 bucket) | clean 255, mutant 64 |
| Full suite under mutant M-E (live frame carries the fraction) | **7788 passed, 1 skipped, 26 deselected in 226.67 s - SURVIVES** |
| Mutant M-B (`FLAG_DIVERGED` -> `_MONOTONE_FLAGS`), sampler file | 71 passed - SURVIVES |
| Mutant M-B, `tests/heatmap tests/websocket` | 487 passed - SURVIVES |
| M-B non-equivalence probe (one SATURATED source of four) | clean 0, mutant 64 |
| Mutant M-C (`255` -> `256`) | 4 failed, 67 passed - KILLED, incl. a pre-existing test |
| Saturation value, clean tree | tier-0 100%-diverged bucket packs **255** |
| Prefactor (fraction moved onto `_TierState`), behaviour preservation | emission table and short-bucket probe byte-identical |
| Prefactor, forced test edits | **none** - 487 passed with no test file touched |
| `math.ceil` one-line substitution | 71 passed, identical values on T1's scenario |
| `python -m ruff check --no-cache src scripts tests` (real tree) | `All checks passed!`, exit 0 (control: bogus path exits 1) |
| `scripts/comment_budget.py --range 770e7953~1..14a5c624` | exit 0 (control: bogus range exits 2) |
| Red-before-green ordering | `770e7953` no `src/` path; `14a5c624` no test path |
| Forced edits to existing tests | zero (`66 0` additions only) |
| Scratch `sampler.py` SHA-256 vs repo | identical - all mutants reverted |
| `git status --porcelain` for `src/`, `tests/`, `scripts/` | empty - working tree untouched |

**Could not check:** nothing material. The Bash tool was dead so every command ran through
PowerShell; no gate was skipped for it. I did not run the `.NET` bridge suite or the
frontend suites, because this diff touches neither and the TypeScript decoder was read
directly instead. I did not query production, which is out of a read-only review's scope
and unnecessary: byte 37 is zero in every stored row until this deploys.
