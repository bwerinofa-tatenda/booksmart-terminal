# Codex council leg — ES marker_threshold re-calibration (#121 / D149)

You are the **second leg of a two-model review council**. An Opus leg has already run. Your job is
(a) an **independent** review of the change, and (b) an **adversarial** attack on the Opus leg's
surviving claims, listed at the bottom. Do not simply agree with them — several of its supporting
numbers were already found wrong.

**Read-only. Report findings, not edits. Change no files.** Do not run `git add`/`commit`/`stash`.

## Hard constraint

**Never open, read, copy or `cat` `.env.prod` or `.env.staging`.** They hold live production
credentials. If you need to know whether a key exists, grep for the NAME only and redact
(`grep -c '^HEATMAP_' .env.prod`, or pipe through `sed 's/=.*/=<redacted>/'`). If a task seems to
require their contents, it does not — say so instead.

Also: **do not run the full pytest suite** — it is already running elsewhere. Targeted
`PYTHONPATH=src python -m pytest tests/<file> -k <expr>` runs are fine.

## Scope — uncommitted working-tree changes vs HEAD `cfee48a`

1. `config/templates/es-draft.yaml` — `heatmap.marker_threshold` 500 -> 90
2. `config/templates/es-default.yaml` — same value, generated copy
3. `tests/test_es_nq_products.py` — one helper + two new guards + one existing test widened/renamed
4. `src/booksmart/indicators/liquidity/dynamics.py` — new `max_abs_impact` census field
5. `tests/test_liquidity_indicator.py` — one new assertion on that field
6. `src/booksmart/monitoring/consumer_stall.py` — one additive startup log line in `watch()`
7. `tests/test_feed_consumer_watchdog.py` — one new test class
8. `docs/work-inventory.md` (rows D149/D150/D151) and `docs/es-calibration-plan.md` — record only

Everything else in `git status` belongs to other concurrent sessions or is pre-existing untracked
scratch. Ignore it. In particular `docker-compose.yml` carries a deliberate uncommitted override.

## Background — what the change is and why

The ES product emitted **zero** liquidity depth markers. A census (commit `c301bf1`) instrumented
`_flush_window` in `src/booksmart/indicators/liquidity/dynamics.py`. Its first four live 60s windows:
ES carried **29-161** price accumulators per window, `markers_emitted: 0`, **406 of 406 suppressed**.

A marker fires when a **single** price level's `|net_impact|` clears `marker_threshold`
(`dynamics.py`, the loop after the census block). Measured whole-window `gross_impact` — the sum of
`|net_impact|` over all accumulators — was **568 / 291 / 951 / 239** against a threshold of 500.

Seven days of markers that did fire (`liquidity_dynamics.volume_delta`; each product's min equals its
threshold exactly, proving a hard floor):

| product | threshold | n (7d) | min | p50 | p95 | max |
|---|---|---|---|---|---|---|
| ES | 500 | 185 | 500 | 876 | 1176 | 1538 |
| NQ | 30 | 1,864 | 30 | 43 | 505 | 1205 |
| GC | 10 | 5,661 | 10 | 12 | 53 | 301 |

Diagnosed cause: a **scaling-family mis-assignment**, legible in the config comments themselves — ES
was annotated `[depth family; L band 250-1000]` while NQ, a directly comparable CME index future, is
`[depth-ratio; L band 20-60]`. Per-level impact ES ~6.3 vs NQ ~2.2 gives ~3x, hence 30 x 3 = 90.
The operator ruled for the re-assignment.

Both template copies were edited because the ES **runtime** resolves
`config/profiles/es-draft.yaml` -> its `template:` key -> `config/templates/es-draft.yaml`, while
`es-default.yaml` is read only by `load_product_template` at `prompt_builder` import time.

## What I want

### Axis A — correctness and risk

Attack the substance. Some angles, not a limit:

- Verify the arithmetic claim against the real code: does `gross_impact` sum over the **same**
  population the marker comparison iterates? If not, the whole "239 bound" is wrong.
- Is 90 dangerous in either direction? Reason from the NQ/GC rates and from any downstream rate
  limit, dedup, cooldown, queue or deque on the marker path.
- Anything else in the tree that reads ES's `marker_threshold` or depends on its value.
- Is the new `max_abs_impact` census field correct, and does it cost anything on a hot path?
- The watchdog startup line: can it throw, spam, or affect the poll loop?

### Axis B — unasked-for change

For every changed line: does it trace to the operator's ruling (re-assign ES to depth-ratio ~90), or
to the observability fix, or to the review findings I acted on? Flag scope creep, speculative
abstraction, or "improvements" to adjacent code. The project standard forbids touching what was not
asked for.

### Test discipline

Judge the tests against these anti-patterns, and be hard about it:

- **tautological** — expected value recomputed the way the code computes it, or read from the same
  constant the implementation reads
- **resolved off the production path** — fixture/config reached by a route the runtime does not use
- **implementation-coupled** — mocks internals, reaches private state, verifies via a side channel
- **horizontal slicing** — pins config numbers while never exercising the behaviour they control

Specifically interrogate the two magic numbers: is `239` a legitimate independent measurement or a
number invented to fit? Is the `[2.0, 4.5]` ratio band derived, or reverse-engineered from 90/30?

Mutations already run, all killed by their intended test unless noted:
1. both yaml copies back to 500 -> both new guards red
2. `es-default.yaml` alone to 500 -> sync test fails, both guards **pass** (proves they read the
   production file, not the copy)
3. NQ to 60, ES untouched -> ratio guard red, message names the coupling
4. ES to 238, just inside the 239 bound -> passes that bound, caught by the ratio guard at 7.9x
5. census field reporting `gross_impact` instead of the max -> killed (200 != 120)
6. watchdog reporting the module-default poll interval -> killed (this one **survived** an earlier
   version of the test, which is why the test now pins both thresholds)

Tell me which of these is weak, and name any mutation that should have been run and was not.

## Adversarial target — the Opus leg's surviving claims

Try to **refute** each. Default to "refuted" if you cannot substantiate it.

1. **Blast radius**: `restack_inside` / `both_sides_stacking` are written only inside `_on_marker`
   (`src/booksmart/indicators/liquidity/level_reaction.py`), so with zero ES markers the
   `S3_CONFIRMED` scenario was structurally unreachable on ES; `S3_CONFIRMED` is in `_WAKE_SCENARIOS`
   and sets the specialist wake. Claimed mitigations: a wake also requires `tier == "A"` plus a
   debounce, and ES runs `mode: observe` with `emission_decision: shadow`. **Is this right, and is it
   actually mitigated?**
2. **90 may still be too high.** Two arguments: (a) the 6.3 per-level figure is ES's single busiest
   census window (951/151); pooled over all four it is 2049/406 = 5.05, implying ~69. (b) firing
   depends on the **max** over a window's accumulators, and ES carries 29-161 of them against NQ's
   300-892, so ES's max is drawn from a ~5x smaller pool and needs a lower threshold for the same
   emission rate. **Is (b) statistically sound, or is it hand-waving?** Give your own estimate of the
   equal-emission-rate threshold and show the reasoning.
3. **The guards needed to resolve through `load_heatmap_config`**, not `load_template`, because
   `_pick` in `src/booksmart/config.py` resolves env > template > dataclass default. The tests now
   scrub `HEATMAP_` for determinism, which means they still cannot detect an override living in the
   deployed `.env.prod`. **Is scrubbing the right call, or does it hollow the guard out?**
4. **A separate live defect was found**: `HEATMAP_DISTANCE_CLIP_DOLLARS` and `HEATMAP_HILO_ENABLED`
   exist in the shared `.env.prod` and override all three products' templates, whose
   `distance_clip_dollars` values deliberately differ (GC 200.0, ES 175.0, NQ 1250.0). All three
   services load the same env file. **Is the reasoning sound, and is deleting the env keys really the
   better remedy than deleting the template values?**

Rank findings most-severe first. If a finding rests on an assumption you did not verify, say so
explicitly rather than asserting it. State plainly anything you could not check.
