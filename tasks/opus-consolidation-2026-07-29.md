# Opus consolidation leg — council on #121 / D149

Both prior legs have run. **You are the consolidation leg.** Do NOT dispatch Codex — it already ran,
its full output is below. **The Bash tool is non-functional on this machine** (PATH resolves `bash`
to the WSL interop shim, which hangs; there is no other `bash.exe` on PATH). Do not call it. Verify
with `Read` / `Grep` / `Glob` only. Anything that genuinely needs a command, name it and I will run it.

**Read-only. Findings, not edits.**

**Never open `.env.prod` / `.env.staging`.** Live credentials. Name-only greps if you must.

## Your job

Codex's findings are below. For each, decide **CONFIRMED / PARTLY / REFUTED** against the actual
source, and say what the correct statement is. Codex could not run pytest (no Python on its PATH) and
did not read the live DB or containers, so several of its claims are source-inference — treat them
with the same scepticism it applied to mine. It was also given my framing of the change, so check it
did not inherit an error from me.

The three claims I most want adjudicated, because they change what I do next:

- **C2's `signal_wake` claim.** Codex says `signal_wake` is `.set()` at `src/booksmart/main.py:4367`
  but that nothing waits on, clears, or reads it, and that the specialist loop is fixed-slot at
  `main.py:5005` — i.e. the whole "specialist wake" blast radius I described is dead code. If true
  this is a **new defect in its own right** and matters far beyond this change. Trace every reference
  to the object, not just the name. Say plainly whether it is dead.
- **C1's arithmetic.** Windows were 568 / 291 / 951 / 239 against a threshold of 500. Codex says my
  record claims 500 exceeded the whole-window gross, when two of the four windows exceed 500. Read
  `docs/work-inventory.md` (D149) and `docs/es-calibration-plan.md` and quote what they actually say.
  Note the underlying diagnosis is untouched by this: 406/406 individual accumulators were below 500,
  and firing tests ONE accumulator. I want to know exactly which sentences are wrong.
- **C5's Docker claim.** Codex says D151 is wrong that an `.env.prod` edit needs only a restart —
  that `docker compose restart` does not re-read env, and the services must be recreated. Check what
  D151 actually claims, and keep the two mechanisms separate: `./config` is a **bind mount** (yaml is
  live on restart) whereas env is fixed at container-create time. Is D151 conflating them?

Then, independently: is there anything **both** legs missed? You have the advantage of seeing my
change, my reasoning, and a hostile read of both.

## Verified by me, use as fact (I ran these; Codex could not)

- Full suite at this working tree: **4624 passed, 27 skipped**, 451s.
- Real HEAD is `271cbba`, not `cfee48a` — my brief to Codex named the wrong base. Codex spotted this
  itself and compensated with `git diff HEAD`, so its scope was right despite my error.

## Scope — uncommitted working-tree changes

`config/templates/es-draft.yaml`, `config/templates/es-default.yaml` (marker_threshold 500 -> 90);
`tests/test_es_nq_products.py` (helper + 2 guards + 1 widened test);
`src/booksmart/indicators/liquidity/dynamics.py` (+ `max_abs_impact` census field);
`tests/test_liquidity_indicator.py` (1 assertion);
`src/booksmart/monitoring/consumer_stall.py` (startup log line in `watch()`);
`tests/test_feed_consumer_watchdog.py` (1 test class);
`docs/work-inventory.md` (D149/D150/D151), `docs/es-calibration-plan.md`.

Everything else in `git status` belongs to other concurrent sessions. Ignore it.

---

# CODEX LEG OUTPUT (verbatim)

Verdict: the `500 -> 90` runtime edit is mechanically correct and low-risk for flooding, but I would
not approve the change as currently recorded. The audit trail contains incorrect arithmetic, the
guards do not pin either `90` or marker behavior, and the claimed specialist-wake blast radius is
false in current code.

## Ranked findings

1. **High — D149's central record is arithmetically wrong.**

   `docs/work-inventory.md:186` says 500 exceeded the whole-window gross and that a one-level window
   could clear 500 in "only one of four." The totals were 568, 291, 951, 239: two windows exceed 500.

   The underlying diagnosis remains valid — 406/406 individual accumulators were below 500 — but the
   stronger whole-window statement is false.

   The `< 239` guard is also off by one: `dynamics.py:263` emits on equality, so 239 is arithmetically
   possible. More importantly, requiring the threshold below the smallest gross makes every observed
   window potentially fire; that is not necessary to avoid overall silence. The test's statement that
   more samples "loosen" the minimum is backwards: adding samples can only preserve or lower the
   minimum, tightening the guard.

   Finally, `docs/es-calibration-plan.md:166` calls 90 "soak-measured." It was inferred from NQ
   scaling and operator-ruled. The census measured that 500 was suppressive, not that 90 was correct
   or that the error factor was exactly `500/90 = 5.5x`.

2. **High — Opus's off-cycle specialist-wake consequence is refuted.**

   The structural prerequisite is real: `restack_inside` is only incremented by a stacking marker, and
   S3 requires it above zero (`level_reaction.py:778`, `level_reaction.py:879`). Zero markers therefore
   makes S3 unreachable.

   But:
   - `both_sides_stacking` feeds S4, not S3.
   - `signal_wake` is constructed and `.set()` at `main.py:4367`, but nothing anywhere waits on,
     clears, or reads it.
   - The specialist loop remains fixed-slot at `main.py:5005`.

   Therefore lowering the threshold cannot currently cause the claimed off-cycle specialist wake.
   Tier-A and debounce gate a dead write.

   The actual blast radius is periodic: marker dynamics and S3 state enter context, trigger, bias,
   persistence, and later fixed-slot AI cycles. Observe mode genuinely suppresses Telegram delivery;
   `emission_decision: shadow` explicitly changes no behavior, so it is not a mitigation.

3. **Medium — the tests are horizontal configuration slices, not behavioral guards.**

   Both new numeric guards pass if both ES files move from 90 to 69 or 60. They also remain green if
   marker emission stops consulting the threshold. The `[2.0, 4.5]` range is explicitly chosen to
   admit 69 and 90; it is not derived evidence.

   The profile -> template -> `load_heatmap_config` route is correct (`main.py:1597`, `config.py:561`),
   but the tests never feed that resolved configuration into `LiquidityMarker`.

   Environment scrubbing is the right unit-test boundary and does not hollow the guard out. However,
   deleting `os.environ` keys does not prevent Pydantic from reading a working-directory `.env`,
   because `HeatmapSettings` declares `env_file=".env"`. No `.env` exists in this checkout currently,
   but the claimed determinism is incomplete.

   `239` is a legitimate external measurement, not invented to fit, but it is only a four-window
   necessary bound and is unreproducible from repository fixtures.

4. **Medium — 90 is probably conservative; equal-rate calibration is not identifiable from these
   aggregates.**

   `gross_impact`, `max_abs_impact`, and the firing loop traverse exactly the same accumulator
   dictionary, so the population arithmetic is sound (`dynamics.py:251`).

   A transparent sensitivity estimate:
   - Mean ES pool: `406/4 = 101.5`
   - Approximate NQ pool midpoint: `(300+892)/2 = 596`
   - Pooled per-level scale: `(2049/406)/2.2 = 2.294`
   - Fit a local Pareto tail from NQ's conditional median: `alpha = ln(2)/ln(43/30) = 1.925`
   - Equal expected marker count gives: `T_ES = 2.294 x 30 / (596/101.5)^(1/1.925) ~= 27`

   NQ pool endpoints produce roughly 22-39; using its p95 tail gives about 13, while ignoring pool size
   gives 69. My honest estimate is therefore approximately **30, with a very uncertain 15-70 range**.
   This assumes comparable, stationary per-level tail shapes and extrapolates below NQ's observed
   threshold.

   The smaller-pool argument is directionally sound, but "firing depends on the max" is incomplete:
   the code emits every exceedance. Expected count is `n x P(|impact| >= T)`; dependence matters when
   estimating the probability of any marker.

   Flooding at 90 looks unlikely:
   - The four gross totals bound marker counts at 90 to at most `6 / 3 / 10 / 2` per window.
   - Supplied seven-day averages are approximately ES 0.018, NQ 0.185, GC 0.562 markers/minute.
   - Telegram allows 20/minute, and ES observe mode returns before the limiter.

   There is no marker cooldown or cross-window dedup. EventBus sender tasks are unbounded, so an
   unexpectedly large future burst could queue tasks, but the measured scale is nowhere near that risk
   today.

5. **Medium — D151 is correct for distance clipping, not established for HILO.**

   The safe name-only check confirmed: `HEATMAP_DISTANCE_CLIP_DOLLARS=<redacted>`,
   `HEATMAP_HILO_ENABLED=<redacted>`, no `HEATMAP_MARKER_THRESHOLD`.

   All three product services consume the shared env file, while `_pick` gives env precedence over
   templates. Because distance clips deliberately differ — GC 200, ES 175, NQ 1250 — the shared
   override defeats per-product ownership. Removing that override is better than deleting the
   calibrated template values; service-specific overrides are another valid remedy.

   The HILO conclusion is unsupported: every template and the dataclass currently says `true`. Without
   reading the forbidden value or knowing operator intent, the env key may be a no-op or an intentional
   global kill switch.

   D151 also says an env-file edit needs only a restart. Docker states that `docker compose restart`
   does not update environment changes; the services must be recreated with `docker compose up -d` or
   `--force-recreate`.

6. **Low — both additive observability changes are correct, but mutation coverage is incomplete.**

   `max_abs_impact` is correct and cheap: one additional O(n) pass per 60-second flush, under 1,000
   absolute-value operations even at the supplied NQ maximum. Missing mutations:
   - Remove `abs()` — the current `+120/-80` fixture still returns 120.
   - Change empty default from `0` — the empty test does not assert the field.
   - Compute max only over suppressed entries — the threshold-500 assertion still passes.

   The watchdog line executes once before the loop and production creates one watcher task, so it
   cannot poll-spam or realistically affect cadence. Its test strongly pins pre-loop, unconditional,
   exactly-once logging. Missing mutation: swap the stall and poll logger arguments; both strings still
   appear, so the test passes while labels lie.

## Existing mutation judgment

- Both YAMLs back to 500: relevant basic regression, but does not establish 90.
- Default copy alone to 500: strong proof of the runtime-file versus generated-copy distinction.
- NQ to 60: proves the chosen coupling, not correctness.
- ES to 238: proves interaction between the two envelopes, not sufficiency.
- Max -> gross: useful, but too narrow.
- Watchdog default poll value: meaningful after the test correction.

Additional mutations that should have run:
- Both ES copies `90 -> 69` or `60`.
- ES `90 -> 239`.
- Marker comparison `< threshold -> <= threshold`, or bypass the threshold gate.
- Replace the helper's `load_heatmap_config` result with direct template access.
- Negative-dominant and empty `max_abs_impact` mutations.
- Swap watchdog logger arguments.

## Scope audit

I found no material unasked-for behavioral change. Every scoped code/config line traces to D149,
census observability, D150 watchdog observability, or the record-only D151 finding. Widening the
existing draft/default sync test to include the heatmap section is defensible. The issues are evidence
accuracy and test strength, not adjacent refactoring.

Review basis: actual HEAD is `271cbba`. I used `git diff HEAD` to isolate the exact uncommitted scope.
No files were changed. `git diff --check` passed. I could not run targeted pytest: no Python
interpreter was available on PATH. I did not inspect production env values, production containers, or
the live DB; the supplied live measurements and the NQ 2.2 figure remain externally asserted rather
than independently reproduced.
