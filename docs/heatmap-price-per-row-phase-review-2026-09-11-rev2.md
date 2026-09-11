# W6 step 2 phase review, rev 2 - per-product price quantum for the heatmap row

Subject: commit `08b287ec`, code range `155e9de8` (A1 prefactor) through `7098fbae`, plus
`a2e98533` (flake fix). Scope is W6 step 2 only: the BKH2 `price_per_row` header field,
`band_origin`, the two `encode_column` call sites, the store write and envelope (DQ6), and the
client's `binRows` rename plus the shader.

```
STATUS: complete
LAST UPDATED: all four gates run and green, including the full pytest suite
       (7985 passed, 1 skipped, 26 deselected, exit 0). F1-F4, the two operator answers,
       eight clean subjects and seven refutations are all on disk.
TOOLS: Bash is DEAD on this session. Three-part probe run at start:
       (1) side-effect file `probe-k7q3-9f2x.txt`, token minted this turn, written through Bash
           into the scratchpad; PowerShell `Test-Path` returned ABSENT, so nothing ran;
       (2) `git rev-parse HEAD` through Bash returned EMPTY, impossible for a valid repo;
       (3) the same command through PowerShell returned f7525517602539d853580fb8e32612bcc25a231e.
       Every gate in this review ran through PowerShell and says so at the gate. Each gate was
       paired with an impossible-to-be-empty line (`"ruff exit: $LASTEXITCODE"` and the like) so
       a silent no-op could not read as a pass.
       Read/Grep used for all file reading per the standing project rule.
       The `Edit` tool is DISABLED this session, so this file was rewritten whole on each update.
       NOTE on citations: `git diff --stat 08b287ec f7525517 -- src/booksmart/heatmap
       frontend/src/features/heatmap tests/heatmap tests/fixtures/heatmap src/booksmart/main.py`
       is EMPTY, so the working copy of every heatmap file equals the review revision and line
       numbers cited from the working copy resolve against 08b287ec. `src/booksmart/products/*.py`
       is the exception: it carries uncommitted peer edits, so those were read from the blob.
CHECKED: producer codec `src/booksmart/heatmap/column.py` in full; `sampler.py` `__init__`,
       `sample`, `_resolve_mid`, `_to_ticks`, `_recompute_scale_ref`, `_pack_tier`; `main.py`
       `_heatmap_emit` and `_start_column_sampler`; `repository.py` envelope; quantum-1 byte
       identity; `band_origin` sign behaviour; the full client threading (bkh2.ts, mapColumn,
       reDerive, widenColumn, priceWindow, HeatmapEngine ingest/position/anchorUnion/binPhase/
       sampleAt/clear, the GLSL rename); `useChartHeatmap.ts` fetch and rAF paths for the DQ4
       transition; every reader of `band_ticks` and of `level_count` in src, scripts and frontend;
       every `decode_column`/`decode_header` call site in the repo; every `CREATE TABLE` in
       `alembic/versions/`; the shared golden fixture and its regeneration commit; the C1 test
       arms and `engineQuantum.test.ts`/`bkh2.test.ts` against both D497 axes; the commit
       ordering behind DQ5.
CONFIRMED: F1 (major) - the task's "no production consumer" premise is false and two scripts
       break at a quantum above 1, proved by probe. F2 (minor) - false exactness comment at
       priceWindow.ts:62. F3 (minor) - the DQ4 history hole is permanent, not transitional.
       F4 (minor) - DQ2's "the colour calibration does not move" is false in two mechanisms,
       both in the same direction. Q1 answered NO defect. Q2 answered the reasoning is too broad.
OUTSTANDING: nothing.
```

## The two questions you asked

### Q1. Is `dropped` counting levels while `level_count` counts rows a defect? - NO, it is correct, but one thing about it is recorded nowhere

I attacked this and could not break it. The reasoning that survives:

- **`dropped` is unit-stable across the change and `level_count` is not, and that asymmetry is
  forced rather than chosen.** `dropped` (`column.py:160`) counts INPUT levels, and both callers
  pass a dict keyed on `(side_bit, tick)` (`sampler.py:196`, `:507`), so it is always a count of
  distinct TICKS outside the band, at any quantum. `level_count` is `len(entries)`
  (`column.py:173`, `:177`), and its structural job is to tell `decode_column` (`:216`) and
  `bkh2.ts` how many `(addr, size)` pairs follow the header. That job requires it to be the payload
  entry count and nothing else. There is no alternative definition available: after DQ2 collapses
  with MAX the frame does not know how many ticks went into a row, so a "true level count" could
  not be written even if the field were free.
- **The partition is still well defined, which is the thing that would have broken.** A row is
  entirely in band or entirely out, because membership is tested on `row_offset` and every tick in
  one row shares that value. So no tick is both counted in `dropped` and represented in `entries`,
  and none is counted twice.
- **No consumer is broken.** The readers are `decode_column` (`column.py:216`), the client decoder,
  `main.py:2026`, and `probe_column_stream.py:285`. The first two use it as a payload length, which
  is exactly right.
- **The instrument the task prescribes is sound.** `dropped` per column, split on `band_ticks`, is
  a tick count in both regimes over the identical input level set, so it is directly comparable.
  That is `:435-443`'s advice and it holds up.

**One thing is worth recording and is not, and it is why I would not close this silently.**
`main.py:2026` writes `header.level_count` into `public.heatmap_columns.level_count`, a stored
column whose meaning therefore changes mid-column at the deploy boundary, for NQ only - the same
shape as the `sample_count` incident in this project's memory. It is *recoverable*, because
`band_ticks` sits on the same row and discriminates (2048 before, 8192 after). But that instruction
lives in a task file rather than beside the column, and
`alembic/versions/0035_heatmap_columns.py:8` describes `level_count` only as "a counter always
known at encode time", which stays true and says nothing.

**Suggested fix, one line of prose, no code.** Note in the task file's DQ6 entry that `level_count`
also changes denominator at a quantum above 1 and that `band_ticks` is the discriminator for it as
well as for the ratio.

### Q2. Can criterion 4's "after" half be taken without a deploy? - YES, and the route is better than the deploy would be

Your reasoning is **right about the half it actually covers, and too broad as stated**.

**The half that is airtight, and I verified it rather than took it.** A dropped level is `continue`d
at `column.py:160` before it can reach `sizes`, so it never enters the payload. And there is no
stored raw-depth table to go back to: I read every `CREATE TABLE` and `create_table()` in
`alembic/versions/` and nothing stores order-book depth except `public.heatmap_columns`, which
stores the band only. So **the after figure cannot be recovered from anything stored**, exactly as
`tasks/heatmap-price-per-row-2026-09-10.md:458-462` says.

**The reading you missed.** Criterion 4 does not require a stored-history route; it requires the
figure measured before and after. `scripts/probe_column_stream.py` already drives a **production
`ColumnSampler` off a real `OrderBook` rebuilt from the live NATS tape**, read-only and passive, in
a throwaway `docker run --rm` container on the compose network - its own docstring, `:8-14`. It
constructs the sampler at `:205-210` with the default `row_count` and the default
`price_per_row=1`, and both are ordinary constructor arguments (`sampler.py:87`, `:90`).

`sample()` (`sampler.py:168-210`) reads the book and mutates nothing in it, and a frame's `dropped`
depends only on `mid_tick`, `row_count`, `price_per_row` and the level set - not on `scale_ref`,
not on any tier state. So the counterfactual is available as a **paired** measurement on one book
snapshot:

```python
keyed  = sampler._to_ticks(book.get_resting_levels())     # one snapshot, one instant
levels = [(side, tick, size) for (side, tick), size in keyed.items()]
before = decode_header(encode_column(..., levels=levels, row_count=2048, price_per_row=1)).dropped
after  = decode_header(encode_column(..., levels=levels, row_count=2048, price_per_row=4)).dropped
```

**And this is a better instrument than the deploy, not a worse one.** The O-A before figure is a
four-day historical window (56.69%, mean 849.1 over 290,420 tier-0 columns) and an after figure
taken from a deploy would be a different four days of a different market - a before/after with no
concurrent control, which is a pattern this project has already been burned by. The paired form
measures both arms **on the identical book state at the identical instant**, so the only difference
between the two numbers is the quantum. It also answers the question the deploy cannot: how much of
the fall is the quantum and how much is the market.

**The honest caveats, all of which belong in the task file beside whatever figure comes back.**

1. The probe is PASSIVE with no snapshot, so absolute depth is a lower bound (its docstring,
   `:8-9`). That biases the absolute `dropped` in both arms. It does **not** bias the comparison,
   because both arms read the same book, which is the whole point of pairing.
2. The deployed image predates this codec, so the run needs the current `src` mounted on top of the
   documented form: `-v "<repo>/src:/app/src:ro" -e PYTHONPATH=/app/src`. That is still a throwaway
   container. It touches no running service, no image, and none of the six live-from-tree paths, so
   it is not a deploy under any reading of criterion 5.
3. It measures the CODEC on the live tape, not the deployed pipeline. It does not discharge
   criterion 5 and is no substitute for post-deploy validation. It discharges criterion 4, which is
   a question about `dropped` and the quantum.
4. It needs the market open.
5. **Fix F1(c) before running it**, or the same run will misreport its out-of-band size.

**So the step closing at BUILT is defensible, but it is a choice rather than a structural
necessity**, and `:1017-1020` ("Criteria 4 and 5 cannot both complete in one step, and that is
structural rather than a mistake in either") overstates it. If you want criterion 4 closed, the
route above needs no deploy. If you would rather not spend the time, the accurate wording is that
the after half was deferred, not that it was impossible.

## Findings

### [major] F1 - the package rests on a falsified premise, and two scripts break because of it

`tasks/heatmap-price-per-row-2026-09-10.md:577-581` states:

> **`decode_column` must re-key levels to `base_tick + row * price_per_row`** ... The keys have no
> production consumer to break: every `decode_column` and `decode_header` call site in the repo is
> under `tests/`, measured by `Grep` over `**/*.py` on 2026-09-10.

That is false as measured today, against the same pattern over the same glob. `Grep` for
`decode_column|decode_header` over `**/*.py` returns five non-test call sites:

| site | function | affected |
| --- | --- | --- |
| `src/booksmart/main.py:2012,2015` | `decode_header` | no - reads `row_count` and `price_per_row` together, and correctly (DQ6) |
| `scripts/probe_heatmap_weekend.py:30,172` | `decode_header` | no - reads `epoch_ms`, no band arithmetic |
| `scripts/probe_column_stream.py:32,275` | `decode_header` | **yes**, at `:293-294` |
| `scripts/heatmap_band_distance.py:18,45` | `decode_column` | **yes**, at `:64` and `:114` |

The premise is what licensed the decision not to thread the quantum anywhere but the codec and the
client, so its being wrong is the finding. Three breakages follow, all latent until an NQ quantum-4
frame exists, which is why the suite is green.

**(a) `scripts/heatmap_band_distance.py:64` adds a ROW COUNT to a TICK base.**

```python
lo, hi = col.base_tick, col.base_tick + col.row_count
```

This is the identical unit error DQ6 fixed at `band_ticks`; the correct span is
`col.row_count * col.price_per_row`. Measured through PowerShell,
`<scratchpad>/band_distance_probe.py`, a 1024-row quantum-4 frame at `mid_tick=24000` with one
level in row 1000:

```
base_tick          : 21952
true band top tick : 26048
script's `hi`      : 22976   <- episodes() line 64
top level inside script's band? False
top level inside the REAL band?  True
```

`episodes()` treats a level outside `[lo, hi)` as out of band and `continue`s, so at quantum 4
three quarters of the band becomes permanently unclosable. Every resting episode above
`base_tick + row_count` runs to `len(cols)` as its `gone_at`, inflating the carry histogram and the
`>= 1 h` persistent count with no error printed.

**(b) `scripts/heatmap_band_distance.py:114` produces a degenerate residue histogram, and that
histogram is the instrument D514/O-B cites.** `decode_column` re-keys every level to its row's low
edge, and `base_tick` is an exact multiple of the quantum by construction (`band_origin`), so every
key is a multiple of the quantum. With `MODULI = (4, 10)` at quantum 4, measured over 4,000 random
in-band levels, `<scratchpad>/band_distance_probe2.py`:

```
quantum 1, mod 4 : [25.8, 24.9, 23.9, 25.4]                                    (0/4 cells empty)
quantum 1, mod 10: [10.0, 9.8, 9.6, 9.8, 10.0, 10.2, 9.9, 9.3, 10.3, 11.0]     (0/10 cells empty)
quantum 4, mod 4 : [100.0, 0.0, 0.0, 0.0]                                      (3/4 cells empty)
quantum 4, mod 10: [20.4, 0.0, 19.8, 0.0, 20.2, 0.0, 20.3, 0.0, 19.2, 0.0]     (5/10 cells empty)
```

The script prints this under the heading *"persistent size by tick residue (what row binning would
merge)"*. At quantum 4 it answers its own question with its own input: the frame has already merged
the rows, so the histogram reports the encoder's grid rather than the market's. It prints a clean,
plausible `mod 4: 0:100.0%` and no warning.

**(c) `scripts/probe_column_stream.py:293-294` is the same unit error on the live stream.**

```python
low = header.base_tick
high = header.base_tick + header.row_count
```

Its own comment two lines above (`:290-292`) reasons carefully about *which* band this is, which is
what makes it worth flagging: the author was thinking about exactly this and the quantum did not
exist yet. At quantum 4 every level between `base_tick + row_count` and the real band top is
counted into `oob_size_total` and can set `oob_max_distance`, so the probe over-reports out-of-band
size on a band four times wider than it thinks. It fires whenever `header.dropped` is nonzero,
which on NQ is most columns (O-A: 56.69%).

**This one has a second edge, because of Q2 above.** `probe_column_stream.py` is exactly the script
the criterion-4 after measurement should run through. If that route is taken without fixing `:294`,
the run that closes criterion 4 will report its out-of-band size off a quarter-width band.

**Failure scenario, end to end.** Deploy W6 step 2. NQ writes quantum-4 frames. Somebody re-runs
the D514 band-distance measurement on a fresh export to check whether the quantum helped, which is
the natural next step after O-A. The script imports and runs without error, prints a capture table
computed off a band a quarter of the real width, and prints `mod 4: 0:100.0%` - which reads as
*"row binning at 4 merges nothing, every level is already on the grid"*, the exact opposite of the
truth, and it is the number O-B's GC decision is meant to turn on.

**Suggested fix.** Mark the premise refuted in the task file. Then either thread the quantum through
both scripts (`hi = base_tick + row_count * price_per_row`, and skip or relabel the residue block
when `price_per_row > 1`), or make both refuse a frame whose `price_per_row != 1` with a message
saying the instrument is quantum-1 only. The refusal is the smaller change and is honest; the
silent wrong answer is what must not survive.

*Scope note.* The O-B consequence is recorded here as the reason this matters, not reviewed as O-B
work. GC's quantum remains the operator's call and is out of scope. Both scripts are measurement
instruments rather than the emission path, which is why this is major and not a blocker.

### [minor] F2 - `frontend/src/features/heatmap/engine/priceWindow.ts:57-65`, the exactness comment is false for one of the two terms

```ts
// ... and it is exact because DQ3 snaps both terms to the row grid.
rowAtBottom: (loPrice / tickSize - viewportBaseTick) / pricePerRow,
rowSpan: (hiPrice - loPrice) / tickSize / pricePerRow,
```

`viewportBaseTick` is snapped by DQ3, but `loPrice / tickSize` is an arbitrary float off the
viewport's price scale and is snapped to nothing. The comment claims a property the first term does
not have. **The code is correct**: both results are deliberately fractional and are consumed as
floats by the vertex shader, so nothing divides wrong. This is a comment defect only, and the cost
is that the next reader trusts an exactness claim that does not hold and may "simplify" the
expression on the strength of it.

**Suggested fix.** Say what is true: the quotient is intentionally fractional because `loPrice` is a
continuous viewport bound, and DQ3's exactness matters at the integer `baseTick` difference sites
(`mapColumn.ts:51-52`, `widenColumn.ts:48`, `HeatmapEngine.binPhase`) rather than here.

### [minor] F3 - the DQ4 history hole is permanent for NQ, not a deploy transition

`HeatmapEngine.ingest` (`:384-394`) takes the quantum from the **newest** column of the batch and
drops every column at a different one. The comment at `:378-383` frames this as covering "the
deploy transition, a product switch and a mixed history page as one case".

The deploy transition is indeed transient. The mixed history page is **not**. Pre-D557 NQ frames at
quantum 1 stay in `public.heatmap_columns` for the whole 7-day retention, and
`useChartHeatmap.fetchOnce` (`:222`) ingests `joinColumns(reply.columns, live, newestTs)`, so any
page whose newest column is live (quantum 4) silently discards every pre-deploy column in it. For a
week after the deploy, an NQ scroll-back straddling the boundary draws a hole with nothing in the
UI saying why.

I checked for a retry storm and there is none: `cov` is set to the window asked for (`:223-233`),
and `scheduleFetch`'s repeat guard (`:275-291`) warns once and returns. So this is a rendering hole,
not a request loop.

**Severity is minor and the reason is timing.** The retention is 7 days, the hole closes on its own,
and DQ4 is a recorded decision rather than an oversight. It is a finding because the comment reads
as though the case were transient in all three of its forms, and one of the three is not.

**Suggested fix.** Either extend the `:378-383` comment to say the history hole persists for one
retention window, or accept it explicitly in the task file as a known deploy-week artifact. No code
change is warranted - padding across a quantum change is exactly what DQ4 correctly refuses.

### [minor] F4 - DQ2's "the colour calibration does not move" is false, in two mechanisms that push the same way

`tasks/heatmap-price-per-row-2026-09-10.md:810-812`:

> MAX keeps a row's value in the same distribution as a tick's value. `scale_ref` stays valid
> unchanged, the colour calibration does not move, and the producer agrees with the shader about
> what combining rows means.

The first sentence is the error and the second follows from it. The MAX of k draws is the k-th
**order statistic**, not a draw from the same distribution. It stays inside the same *range*, which
is what makes MAX far better than SUM and leaves DQ2's decision correct, but "does not move" is not
what it does. Two mechanisms, both in the same direction, and the second is a line this package
wrote.

**Mechanism 1, distribution-free, no model needed.** `scale_ref` is the p99 over per-tick sizes
(P16, and `sampler.py:379-390` keeps the pool one entry per tick - its own comment at `:382-383`
says so). A row's value is the max of the k occupied ticks in it, so
`P(row value > per-tick p99) = 1 - 0.99**k` exactly. Computed:

```
k=1: 1.00%    k=2: 1.99%    k=3: 2.97%    k=4: 3.94%
```

A row with four occupied ticks is about four times as likely to paint at full intensity as the tick
it replaced.

**Mechanism 2, and it is the one nobody looked at.** `_recompute_scale_ref` now widens its own
window with the band: `span = self._row_count * self._price_per_row` (`sampler.py:385`). For NQ that
takes the pool from 2,048 ticks to 8,192. The ticks the wider band admits are further from the mid
and carry smaller resting size, so a fixed-RANK quantile over the enlarged pool falls. The comment
at `:381-383` notices that the pool's granularity is unchanged and does not notice that its
*composition* is not.

**Magnitude, and this half is a MODEL rather than a measurement - I am labelling it as such.**
`<scratchpad>/scale_ref_shift.py`, a depth profile with occupancy and size both decaying with
distance from the mid and lognormal noise:

```
occupied ticks in the 2048-tick band : 973
occupied ticks in the 8192-tick band : 1192
scale_ref p99 over the narrow pool   : 2186
scale_ref p99 over the wide pool     : 1976        reference moves -9.6%

share of occupied cells at or above full intensity
  before, per tick over the narrow band : 1.03%
  after,  per row  over the wide band   : 1.92%
```

So under that model the map reads about **twice** as hot rather than four times, because most rows
carry one occupied tick rather than four. That is a modest effect, and it is why this is minor
rather than major: the decision DQ2 took is still the right one and nothing here argues for SUM.

**Why it is a finding anyway.** The false sentence is what licensed shipping with no calibration
check on the one product this step is for, next door to D555, which is a *legibility* defect - the
exact axis this moves on. If NQ's map reads hot after the deploy, this is the mechanism, and
without this note the diagnosis starts from "MAX cannot move the calibration".

**Suggested fix.** Correct the claim to what is true: MAX keeps a row's value inside a tick's
RANGE, which is the property that matters and is why SUM is wrong, but the calibration does shift
upward by the order-statistic effect and again by the wider `scale_ref` pool. Then measure it, which
is nearly free once the Q2 probe exists: the same paired snapshot gives `scale_ref` and the
value/reference distribution at q=1 and q=4 off one book.

## Checked and clean

### Quantum-1 byte identity - CLEAN, mechanically verified

Criterion 2 says a quantum-1 frame must be byte-identical to the pre-change encoder except for the
quantum bytes. I reconstructed the pre-change encoder verbatim from
`git show 155e9de8~1:src/booksmart/heatmap/column.py` and differential-tested it against the new
one. Script `<scratchpad>/q1_identity.py`, run through PowerShell
(`$env:PYTHONPATH="src"; python ...`):

```
unique+nomid trials: 6000, failures: 0
duplicate-address trials: 5826, length disagreements: 2775
```

6,000 randomized trials over `row_count` in {3, 4, 7, 512, 1024, 2048, 32767}, `mid_tick` in
[-50,000, 200,000] (so **negative ticks are covered**), sizes including 0, 1, `MAX_U16` and values
above it, and every header field randomized. In every trial the old and new frames differ at
**exactly one offset, byte 8, 0 -> 1**, and nowhere else - including `base_tick`, which is the
evidence that DQ3's snapping really is the identity at quantum 1 rather than believed to be. The
header-only (`mid_tick=None`) frame was compared on the same trials with the same result.

The duplicate-address column is expected and is **not** a defect; see Refuted.

### `band_origin` sign behaviour - CLEAN

`band_origin` is `(mid_tick // price_per_row - row_count // 2) * price_per_row` (`column.py:112`)
and the row lookup is `abs_tick // price_per_row - base_row` (`:156`) with
`base_row = base_tick // price_per_row` (`:152`). Both divisions are Python floor division, and
`base_tick` is an exact multiple of the quantum by construction, so `base_tick // ppr` recovers
`base_row` exactly for any sign. The two sides of the subtraction therefore share one floor
convention and there is no sign-dependent off-by-one. Covered empirically by the negative-mid trials
above at quantum 1; re-checked by reading at quantum > 1.

### The `scale_ref` WINDOW matches the frame's band exactly - CLEAN

(Separate from F4, which is about the pool's composition, not its bounds.)
`_recompute_scale_ref` (`sampler.py:384-390`) filters on `base <= tick < base + span` with
`base = band_origin(mid_tick, row_count, price_per_row)` and `span = row_count * price_per_row`.
The encoder's in-band test is `0 <= abs_tick // ppr - base_row < row_count`, which for integer
`abs_tick` is exactly `base_row * ppr <= abs_tick < (base_row + row_count) * ppr` - the same
half-open interval. There is no window the reference sees and the frame does not, or the reverse.
This is the site the D555 defect lived at, and it moved correctly. `band_origin` being shared rather
than inlined is what makes that checkable, and its docstring says so.

### Header format and backward compatibility - CLEAN

`_HEADER` went from `<4sBBHIQiHHiHHBBH` to `<4sBBHHHQiHHiHHBBH`: the u32 `reserved0` at bytes 8-11
split into a u16 `price_per_row` at 8-9 and a u16 `reserved0` at 10-11. Still exactly 40 bytes, so
`HEADER_SIZE`, the entry offset and every payload stride are unmoved - confirmed mechanically by the
byte-identity gate rather than by inspection.

DQ1's compatibility argument holds in both directions:

- **Old frame, new decoder.** Byte 8 is 0 on every pre-D557 frame, so `price_per_row or 1` yields 1,
  the correct legacy meaning, and stored history decodes identically.
  `tests/heatmap/test_column.py:390-407` pins this with a hand-zeroed byte and asserts the decoded
  `levels` dict equals the current encoder's; `bkh2.test.ts:235-237` pins the same on the client.
- **New frame, old decoder.** An old Python decoder reads bytes 8-11 as a u32 it discards, so a
  quantum-4 frame decodes with every tick key wrong by a factor of four - a plausible wrong answer
  rather than an error. Not a live risk, and DQ5 is why: the client half shipped first
  (`e0ff1357`, `59e74fda`), the producer codec after (`ff1ae65c`), and nothing is deployed
  (criterion 5). It is, however, the exact mechanism behind F1 one layer down: the old *readers* in
  this repo are not decoders, they are the two scripts.
- **Version and magic unchanged, and correctly so.** The frame is the same length with the same
  layout for every field an old reader understands, and compatibility is carried by the
  zero-means-one discriminator instead. Precedent P5b (`diverged_fraction`, D538) is the same shape.

### Cross-language agreement, Python encoder to TypeScript client - CLEAN, mechanically verified

This is the strongest part of the package and it is worth naming. There is **one** shared binary
artifact, `tests/fixtures/heatmap/bkh2_golden.bin`, written by the Python codec's golden test and
read directly by `bkh2.test.ts:30-36` - no second hand-maintained copy of the bytes, by explicit
design (`bkh2.test.ts:12-16`). On disk at `08b287ec`:

```
len=56   (40-byte header + 4 entries)
bytes 0-11: 66,75,72,50, 2, 0, 0,0, 1,0, 0,0
            B  K  H  2  ver fl sym  ppr=1 reserved0=0
```

Regenerated in `ff1ae65c`, the producer-codec commit, and in no other commit in the range
(`git log --oneline 155e9de8~1..7098fbae -- tests/fixtures/heatmap`).

Three independent things pin the offset, and I checked that each can actually fail:

1. `bkh2.test.ts:171` `expect(packFrame(GOLDEN_SPEC)).toEqual(GOLDEN)` licenses the TS builder
   against the Python artifact byte for byte.
2. `bkh2.test.ts:242-244` packs `pricePerRow: 4` at offset 8 with offset 10 still zero, and asserts
   the decoder returns 4. A decoder reading offset 10 instead would return 0, fall through `|| 1`,
   and fail. So the *decoder's* offset is pinned, not only the packer's.
3. `tests/heatmap/test_column.py:367` and `test_header_field_offsets` pin the same offset from the
   Python side at the raw `struct.unpack_from` level.

I went looking for the gap I expected here - an unpinned `|| 1` on the client - and it is pinned at
`bkh2.test.ts:235-237`. See Refuted.

### The two `encode_column` call sites - CLEAN

`sample()` (`sampler.py:193-203`) and `_pack_tier()` (`:504-515`) both pass
`price_per_row=self._price_per_row`, set once in `__init__` as a keyword-only argument defaulting
to 1 (`:90`). There is no third call site in `src`. `main.py:2086-2087` threads
`product_spec.heatmap_price_per_row` in at construction. `heatmap_price_per_row` is a Python field
default on `ProductSpec` (`base.py:682`), not a config or YAML key, so no deployment can set it to 0
and reach `ZeroDivisionError` in `band_origin`. NQ sets 4 (`nq.py:140`); GC and ES take 1.

### DQ6 store write and envelope, and every reader of `band_ticks` - CLEAN

`band_ticks` becomes `row_count * price_per_row` at `main.py:2025` (off the decoded header, so it
reports what the frame actually carries rather than what the spec says) and
`spec.heatmap_band_rows * spec.heatmap_price_per_row` at `repository.py:179`. Census:

- `src`: `main.py:2025`, `repository.py:179`, and the column definition `core/models.py:566`, which
  is already `Integer` so no migration is needed. Every other hit is `break_band_ticks` or
  `hold_band_ticks`, absorption config names, unrelated.
- `scripts`: only `replay_absorption_offline.py`, and only for `break_band_ticks`. Unrelated.
- `frontend/src`: parsed at `fetchHeatmapHistory.ts:126`, carried at `:178`, and **used in no
  arithmetic anywhere**. So DQ6's meaning change is inert on the client and cannot mis-scale a
  history page.

No stored-history reader mis-scales, because the only two writers are the two sites changed together
and the one reader does not compute with the value.

### Client threading of the quantum - CLEAN

All read at `08b287ec` (heatmap files are byte-identical between `08b287ec` and HEAD).

- `bkh2.ts:82` `price_per_row: view.getUint16(8, true) || 1` mirrors the Python `price_per_row or 1`
  exactly, including the legacy-zero reading. The field is **required** on `Bkh2Header`, so a decode
  path that forgot it is a compile error rather than an `undefined` reaching a division. The
  existing guards (`row_count <= 0`, a row `>= header.row_count`) are unaffected and still correct,
  because both are row-space tests.
- `mapColumn.ts:51-52` and `widenColumn.ts:48` divide and multiply a *difference of two base ticks*
  by the quantum. Both terms are DQ3-snapped multiples of the quantum, so both quotients are exact
  integers for any sign, which is what the memcpy offsets require.
  `widenColumn.ts:48` (`base_tick - offset * price_per_row`) preserves both invariants it must: no
  level changes price, and the widened base stays on the row grid.
- `reDerive.ts` `needsReDerive` and `viewportBaseFor` divide every tick-space term into row space
  and multiply back out. `TEX_ROWS = 4096`, `BAND_ROWS = 2048`, `DRIFT_BUDGET = 2048`,
  `MIN_HEADROOM = 512` stay in ROWS, which is the correct space now that a row is not a tick.
- `HeatmapEngine.ingest` (`:384-394`) reads the quantum off the newest column, clears the ring on a
  change (DQ4), and filters the batch to columns matching that quantum before widening. That filter
  is the part that matters: without it a mixed page reaches a ring whose stride guard cannot see the
  difference (P28, P29). See F3 for the one consequence worth recording.
- `position` (`:522-534`), `anchorUnion` (`:568`) and `binPhase` (`:613-617`) use
  `BAND_ROWS * this.pricePerRow` where a tick span is needed and plain rows where rows are needed.
  `binPhase` returns `((baseRow % bin) + bin) % bin` with `baseRow = viewportBaseTick / pricePerRow`,
  which is exactly what the shader's `binStart = row - ((row + uBinPhase) % uBinRows)` needs for
  absolute-row alignment (P13's precedent, one level up).
- `sampleAt` (`:647-699`) reduces to the pre-change expressions at q=1, including
  `binHi: ((first + bin) * q - 1) * tickSize`, which at q=1 is the old `(first + bin - 1) * tickSize`.
- The GLSL rename is complete and consistent: `uniform int uBinRows` (`:66`), used at `:135-137`,
  set at `:809-810`, and the lookup string at `:939-940` is `'uBinRows'`. A mismatch here would be a
  silent no-op uniform rather than an error, so the literal was worth checking.

One deliberate omission I looked for and accept: `clear()` (`:720-730`) resets `viewportBaseTick` to
null but does **not** reset `pricePerRow`. That is correct - `ingest` assigns the new quantum
*before* calling `clear()`, and resetting it inside `clear()` would discard the value just adopted.

### `MAX_BIN_TICKS` untouched (DQ7) - CLEAN

At a quantum above 1 the display bin is computed from pixels per ROW, so `binTicksFor` returns a
smaller number and the existing bound becomes less binding rather than more. Nothing can now exceed
it that could not before.

### Test strength on both D497 axes - CLEAN

`tests/heatmap/test_column.py:351-510` (seven new arms plus one changed assertion),
`frontend/src/features/heatmap/engine/engineQuantum.test.ts` (nine arms), `bkh2.test.ts:235-244`.

- **Sensitivity.** Every arm asserts through a seam a viewer or an operator can observe: raw
  `struct.unpack_from` at a byte offset, `decode_*` results, and on the client `priceView.rowSpan`,
  `priceView.rowAtBottom`, `binRows`, `binPhase`, `sampleAt(...).price/bid/binLo/binHi`, `rebuilds`
  and `columnCount` - all public. Nothing asserts private state and nothing asserts a module
  signature, which `engineQuantum.test.ts:15-17` says was deliberate.
- **Red-first is visible in the file rather than only in git.** Each arm's comment states the
  *tick-space* answer the code returned before the change ("which is the number this arm currently
  returns", `:112`; "the collapsed union answers 3,024", `:233`). A test derived from the
  implementation cannot state the wrong answer, because it never saw one.
- **Two arms defend against a vacuous pass, which is the thing I look for hardest.**
  `engineQuantum.test.ts:141-148` adds a second level at row 200 specifically so that the tick-space
  reading finds *something* rather than nothing, "and a null cannot tell a wrong row apart from an
  empty book". `:283-287` asserts *which* column survived the DQ4 clear, because "a count of one is
  also what keeping the one-tick frame and dropping the arriving one would report".
- **Resilience.** No arm mirrors the implementation's control flow; constants are stated
  (`Q_BASE_TICK = 21_952`, `BASE_ROW = MID_TICK / Q - BAND_ROWS / 2`) rather than recomputed through
  the function under test, so an arm cannot agree with a mutated implementation by construction.
  `test_header_field_offsets` changing from `unpack_from("<I", frame, 8) == 0` to
  `unpack_from("<H", frame, 8) == 1` plus `unpack_from("<H", frame, 10) == 0` is a *behaviour*
  change correctly objected to, not a change-detector edit: the wire format is the contract and the
  bytes moved.

I found no arm whose guard no mutation would kill. Note the limit: this is an assessment by reading
against the D497 criteria - **analytic, not a mutation pass of my own** - and the package's own
ten-for-ten result is evidence about the same tests it was derived from. The two vacuous-pass
defences above are what make me willing to sign it anyway.

## Refuted

### The duplicate-address divergence between the old list encoder and the new MAX dict - REFUTED

Raised by the byte-identity gate: 2,775 of 5,826 trials disagreed on frame length when the same
`(side, tick)` appeared twice in `levels`. Refuted because no production call site can produce a
duplicate - both `encode_column` callers pass `dict.items()` keyed on `(side_bit, tick)`
(`sampler.py:196`, `:507`) - and P19 already classifies a duplicate address as a producer defect, so
collapsing with MAX is strictly better than emitting two entries.

### An unpinned `|| 1` on the client decoder - REFUTED

Suspected because a mutant dropping `|| 1` from `bkh2.ts:82` would give `price_per_row = 0` on every
legacy frame and propagate `Infinity`/`NaN` through `mapColumn`, `reDerive` and `binPhase` - a guard
worth having and easy to leave unpinned. Refuted: `bkh2.test.ts:235-237` packs a frame with zero at
bytes 8-11, asserts those four bytes really are zero, and asserts the decoder returns 1.

### The cross-language golden unpinned on offset 8 - REFUTED

Suspected because `packFrame` is the TS test's own builder, so `packFrame(GOLDEN_SPEC)` equalling
the Python artifact could be true with both sides agreeing on a *wrong* offset for the new field.
Refuted by the quantum-4 arm (`bkh2.test.ts:242-244`), which writes 4 at byte 8 and zero at byte 10
and asserts the decoder returns 4: a decoder reading the wrong half of the old u32 returns 0, falls
through `|| 1`, and the arm fails. The golden equality pins the packer, the quantum-4 arm pins the
decoder, and the Python `test_header_field_offsets` pins the same offset from the other language.

### A red frontend suite across the DQ5 client-first window - REFUTED

Suspected because the shared golden fixture changed only in `ff1ae65c` (the producer commit) while
the client half landed ten commits earlier, which would have left
`expect(packFrame(GOLDEN_SPEC)).toEqual(GOLDEN)` failing for days on a tree two sessions share -
and AGENTS.md's STOP conditions make somebody else's red suite expensive. Refuted by reading the
diff of `e0ff1357`: `GOLDEN_SPEC` did **not** carry `pricePerRow` at that commit, so `?? 0` wrote
the same zero the old fixture held and the byte-equality arm stayed green. Only the new arm was red,
and `59e74fda` (the next heatmap commit) turned it green. That is red-first done correctly, and the
fixture regeneration correctly waited for the producer.

### `level_count` overflowing its u16 at a wide band - REFUTED

`column.py:177` packs `len(entries)` with no `min(..., MAX_U16)` clamp, unlike `dropped` beside it,
so a frame with more than 65,535 entries would raise `struct.error`. Unreachable: `addr` uses bit 15
as the side bit, so `row_offset` must stay under 32,768 for addresses not to collide, which caps
distinct addresses at 65,534. Also pre-existing and untouched by this package.

### A `ZeroDivisionError` through `band_origin` from a misconfigured quantum - REFUTED

`heatmap_price_per_row` is a `ProductSpec` field default (`base.py:682`), not a settings or YAML
key, so there is no deployment path that sets it to 0. Confirmed by grep: the only writers are
`nq.py:140` (4) and the default (1).

### A refetch storm at the DQ4 quantum boundary - REFUTED

Suspected because `ingest` calls `clear()` on a quantum change while `useChartHeatmap` refetches off
coverage. Refuted by reading `useChartHeatmap.ts:223-233` and `:275-291`: `cov` is set to the window
**asked for** rather than to what came back, and the repeat guard compares `lastRequest` to the new
request and returns after one warning. What survives is F3, a rendering hole, not a request loop.

### A tick straddling the in-band / out-of-band boundary being double-counted - REFUTED

Suspected because `dropped` counts ticks and `entries` counts rows, so a row partly in band would
break the partition. Refuted: band membership is tested on `row_offset` (`column.py:156-157`), which
is identical for every tick in a row, so a row is entirely in or entirely out.

## Gates

All run through PowerShell, each paired with a line whose output cannot be empty so a silent no-op
could not read as a pass.

| gate | command | result |
| --- | --- | --- |
| ruff | `python -m ruff check --no-cache src scripts tests` | `All checks passed!`, `ruff exit: 0` |
| frontend types | `npx tsc -b` in `frontend/` | `tsc exit: 0` |
| frontend tests | `npx vitest run src/features/heatmap` | **33 files, 407 tests, all passed**, 30.35 s, `vitest exit: 0` |
| python tests | `$env:PYTHONPATH="src"; python -m pytest tests -q` | **7985 passed, 1 skipped, 26 deselected**, 286.49 s, exit 0 |

I did **not** run `npm run build`: `frontend/dist` is a live bind mount to the public TLS edge.

## Verdict

**fix-first**, on F1 alone. Everything in the emission path, the codec, the store write and the
client is correct and is verified mechanically. F1 is in two measurement scripts, and it is
fix-first rather than ship because one of those scripts is the instrument the very next decision in
this work - criterion 4, and then O-B's GC call - is supposed to read.

**Not escalating to the final gate.** Nothing here is irreversible, nothing is deployed (criterion 5
holds), and the scope is one step rather than a whole plan. If the operator decides to close
criterion 4 through the `probe_column_stream.py` route in Q2, that run is still not a deploy, but it
does touch the live compose network, so it is worth a separate look before it goes.

**Cull: 11 raw findings -> 4 verified -> 7 refuted.**
