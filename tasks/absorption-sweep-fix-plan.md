# Absorption / sweep emission-quality fix plan

```
STATUS: 🔴 SOAKING. DE-26'S EARLY ANSWER OF 2026-08-26T06:35Z IS
  REFUTED BY MEASUREMENT AND THE SWEEP CHANNEL IS NOT DARK. That answer
  said D392's bands exceed what the tape achieves, that NQ "cannot emit
  a sweep at all", that ES and GC are near-dark, and that criterion 3
  fails by construction. An offline replay of stored trades and quotes
  through the REAL detector refutes all four
  (tasks/absorption-replay-harness.md). Over 2026-08-24 to 08-26, NQ's
  peak excursion reaches 147.5 ticks with p99 at 101.5 against its
  95-tick band, and every product emits: GC 86 events, NQ 64, ES 34.
  🔑 WHY THE EARLIER ANSWER WAS WRONG, because the shape of the error
  is reusable: its maximum was taken from `absorption_events` unioned
  with `sweep_events`, and NEITHER TABLE HOLDS A FIZZLE. The fizzle
  population is where the high non-emitting excursions live, and it is
  the majority of resolved candidates. Worse, `absorption_events` is
  censored from ABOVE at exactly the break band, because the only
  outcome it stores is HELD and HELD requires
  `peak <= break_band_ticks` (detector.py:492). So that section's
  "robust claim" - that a gate censors from below and cannot
  manufacture an excursion that was never observed - had the censoring
  the wrong way round, and its 62-tick NQ maximum was an artefact of
  the band it was being compared against. A 10-day replay across all
  three products is running; GC is in and holds (p90 40.5 against a
  band of 40). The band question is a CALIBRATION question, not a
  darkness one, and it stays the operator's. Criterion 3 does not fail
  by construction. Criterion 2's tautology point is unaffected and
  still stands. The absorption channel is unaffected and still soaking
  normally. Full record and the correction in place under "DE-26
  ANSWERED EARLY" below.
PRIOR STATUS: DEPLOYED and SOAKING, day 1 pre-RTH. Every council finding O1 to
  O16 and all four scope-review findings are closed, and 60fcb32a is live
  as of 2026-08-25T18:14Z with all gates green. Soak checkpoint 1 taken
  2026-08-26T05:25Z: deploy holding, new code has emitted 18 absorption
  events, feed at normal overnight rate by hour-matched control, and
  DE-29 is NOT yet testable (zero sweep denominator). The only remaining
  work is the measurement tranche, which needs 3 to 5 RTH days of tape
  and cannot be hurried. See NEXT (c). A full-stack rebuild from another
  session lands before 09:00Z and the soak SURVIVES it: the 18 commits
  it ships touch none of the emission path, checked file by file under
  SOAK EVENT 3, so emission either side of the image change is poolable.
LAST UPDATED: 2026-08-26T07:15Z
DONE:
  - Audit committed: docs/absorption-sweep-audit-2026-08-25.md + ledger 8.15 (05992566)
  - This plan written and committed (920ff50a)
  - Phase 0 measurements run; results and revised decisions below (6736dced)
  - Phase 1 red test committed alone (4c7aff2d), then the _eval_sweep
    one_sided filter in src/booksmart/signals/bias_tracker.py (63fc017c)
  - Phase 2 red tests committed alone (d17d7918), then the detector
    implementation 2a/2b/2c/2e (e805452c). 7 mutants, all 7 killed, each by
    a distinct named test. Full suite 6638 passed / 27 skipped; ruff
    --no-cache clean.
  - Phase 3 bands recalibrated + both byte-equivalence gates restructured
    (9d3315c4); ledger 8.18/8.19 (db5783a6); Vale clean on changed lines
    (b4c9c652)
  - D391-D396 allocated for the six calls taken, and DE-25 to DE-29 opened
    for the five evaluations they depend on (0cbfdcb4). Allocated AFTER the
    dispatch rather than in the turn each call was taken, which is late by
    D373; recorded here rather than backdated.
DONE (Phase 4, continued):
  - Deploy safety check run 2026-08-25T12:19Z; verdict NOT SAFE on two
    counts, recorded at 9c33d6e1. Count (1) is now CLOSED, see below.
  - ✅ BOTH BLOCKERS CLOSED. Red tests committed alone at 84b9b315 (four
    tests; the red reasons were `assert 60 == 70` for the starvation and
    a RATIO SweepEvent at displacement_ticks=4.0 for the in-band sweep).
    Fix at d549e780. Four mutations applied, all four killed, each by a
    named test, including the positive control that proves the cooldown
    still blocks NEW candidates. Full suite 6665 passed / 27 skipped /
    0 failed (9m11s); ruff --no-cache clean on src scripts tests.
    Recorded as D397 and D398 at 302eddcb.
    ⚠️ D398 has a consequence to carry forward rather than rediscover:
    RATIO is now UNREACHABLE through on_trade, because _scan_impact
    claims every qualifying input first. The path is kept and documented,
    not deleted (deleting it is a STOP condition). DE-29 decides.
    ⚠️ Method note that cost a rebuild of the fix: mutation-testing an
    UNCOMMITTED fix and reverting with `git checkout -- <file>` reverts
    to HEAD, which deleted it. Back the file up to the scratchpad and
    restore with `cp` instead.
  - ✅ CHEAP TRANCHE CLOSED — O5, O7 and all four Codex MINORs. Red test
    alone at cc107cc0 (`assert (5.0, 3.0) == (40, 6)`), the O7 source
    move at d77b2849, the test hardening at 3cb718ef, D399 allocated
    path-scoped ahead of both at 533bc07d.
    O7 took the council's option (a): the dataclass moves onto GC's
    shipped 40 / 6 and D396's fixture exclusion is DELETED rather than
    extended, which closes Codex MINOR 4 with it. Both byte-equivalence
    gates are back on exact dictionary equality.
    O5's two survivors are dead: the band boundary now has arms ON it
    (exactly hold_band_ticks cooled, +1 free) rather than straddling it
    at 2 and 6, and the never-shorten guard is driven through
    out-of-order exchange timestamps, which is its only reachable path.
    Codex MINOR 2's positive arm was going through `_finalize`; both
    arms now retire below trigger_volume on the exact 4-out / 5-in
    boundary. MINOR 3's second half is a parameterization across
    IMPACT / REJECTED / HELD. MINOR 1 pins ES 13/2, GC 40/6, NQ 95/13.
    🧪 6 mutations, 6 killed. The template mutation ran against a COPY
    in the scratchpad, never against the live config/ bind mount.
    ✅ Full suite 6704 passed / 27 skipped / 0 failed, run in two
    foreground halves at f584f32c (5m53s + 3m45s); ruff --no-cache
    clean; Vale 0 on changed lines across the tranche.
    ⚠️ The FIRST full-suite run of this tranche is DISCARDED and its
    6696 figure must not be cited. It was launched in the background
    and the M1-M6 mutations were then applied to detector.py and
    config.py while it was still collecting, so it read the tree
    mid-edit. It reported 0 failures, which is exactly why it is worth
    naming: a green from a tree being mutated underneath proves
    nothing in either direction. Two later background re-runs were
    killed by the harness at 90% and 3%, hence the foreground split.
    ⚠️ The suite includes the peer session's uncommitted episodes/
    work, since the tree is shared; the count drift from 6696 to 6704
    is theirs. My paths are green within it, theirs are not mine to
    vouch for.

  - ✅ SCOPE REVIEW LANDED, and its own verdict was "fix-first on the
    record, not on the code". Unasked 0, and it is a VERIFIED zero rather
    than an unexamined one: every hunk in the twelve touched paths is
    attributed. Missing 4 — M2, M3, M4, M5 — all four now closed below.
    Report at docs/absorption-sweep-scope-review-unasked.md.
  - ✅ SECOND COUNCIL TRANCHE CLOSED — O9 to O16, which the review found
    dispositioned nowhere (its M2). Every one now has a home:
      O9  double count in _volume_history          FIXED, c51bbbcc
      O10 refill-fail absorbed peak excursions     FIXED, c51bbbcc
      O11 _emit_sweep's dead one_sided parameter   FIXED, c51bbbcc
      O12 int() truncating a rounded band          FIXED, c51bbbcc
      O13 two documented behaviours untested       FIXED, c51bbbcc
      O14 life-cumulative one-sidedness            RECORDED, DE-30
      O15 two sweep consumers disagreed            FIXED, 9650b037
      O16 this progress log contradicted itself    FIXED, 27299839
    Red tests committed alone first: 7c7d662f for O9/O10/O12, 88f4d5e0
    for O15. D406 allocated path-scoped at f9c03c70.
    🧪 7 mutations, 7 killed, each by a distinct named test.
    ⚠️ M5 first read as SURVIVED and was a harness defect, the second
    this sprint. Its anchor `resolved["tick_size"] = tick_size` occurs
    twice in the tree, so `assert t.count(old) == 1` never applied the
    mutation and the 60-passed run was a NON-mutation, not a survivor.
    Re-anchored on `return AbsorptionConfig(**resolved)`, it died.
    🔬 Ruled out and worth carrying: the refill anchor does NOT drift.
    O3 alleged a recaptured anchor moves the denominator to the
    finalise-time depth; the new test measures exactly 0.5 where the
    drift would not, so O3's bias is elsewhere. It stays in the
    measurement tranche.
  - ✅ M4 and M5 closed as text: the O1 `not cooling` decision is now
    stated in DECIDED below, and both records D398 falsified are
    corrected in place — this file's RATIO bullet and D395's reasoning
    column. Corrected rather than rewritten, so the reversal stays
    legible.
  - ✅ GATES GREEN on the closed sprint, 2026-08-25T16:2xZ. Full suite in
    two halves, 3945 + 2799 = 6744 passed, 27 skipped, 0 failed
    (11m08s + 3m33s). ruff --no-cache clean on src scripts tests. Vale
    9 on changed lines, all accepted: 8 are an ellipsis or a dash inside
    a verbatim quotation in the review report, where removing them would
    misquote the source, and the 9th is Google.Headings reading a
    finding identifier as a capital.
    ⚠️ Both halves ran in the BACKGROUND, which memory warns against.
    It is sound here and the reason is worth stating: nothing was edited
    while either collected, so neither read a mid-edit tree. That is the
    condition the discarded 6696 run failed, not the fact of being
    backgrounded. The 6744 figure still includes the peer session's
    episodes work, since the tree is shared; my paths are green within
    it and theirs are not mine to vouch for.

  - ✅ DEPLOYED 2026-08-25T18:14Z, exit 0, `60fcb32a`, clean tree so no
    -dirty tag and no -Force. Image built 18:13:21Z. Recorded as D408.
    Peer canvass first, both sessions cleared: myspan-93 is not on this
    tree at all, implement-episode-detectors gave a measured GO.
    ⚠️ FIRST ATTEMPT ABORTED on `CADDY_DOMAIN is not set in this shell`,
    before touching anything. It is deliberately not in .env.prod. The
    live value is localhost, read from the running edge. The classifier
    then denied attempt 2 and permitted attempt 3, which is the
    documented instability: a refusal here is retryable, not a fact.
    Preflights run before the build, all green: DNS 4/4 (an intermittent
    resolver on this host reads exactly like a memory failure), and both
    infra config hashes MATCHED so timescaledb and nats were left
    Running rather than recreated. That is the check that saves tape.
    Migration gate a no-op at 0041.
    ✅ Verified after, not just the script's own gates: the image
    carries all four changes (O15 filter, O12 round, O10 peak-excursion
    bucket, O11 signature), 5 containers healthy, ZERO error-or-critical
    log lines across the three products and the bridge, bridge
    heartbeating at rtt_ms 222 with history replay finished for GCZ6,
    ESU6 and NQU6, and the detector's own fizzle path executing.
    ⚠️ 44 `absorption candidate dropped: BBO unavailable` lines at
    18:15:06Z are SEED-TIME, not a defect: the seeder replays trades
    with no book, so they land in the no_mid bucket by construction.
    ⚠️ Zero absorption lines after seed is NOT evidence of a problem.
    It is a 3-minute window past the 17:30Z pit close on a quiet tape,
    and the detector only logs on a fizzle drop. The soak answers it.

  - ✅ FIZZLE OBSERVABILITY IN THE TREE, 96c6d106. This is the one piece
    of instrumentation DE-26's answer needs to stop resting on an
    assumption. `_record_fizzle` logged at DEBUG and `_fizzle_counts` is
    read by nothing in src/, so in production the entire population of
    candidates that travelled and emitted nothing left no trace at all.
    That population is exactly what a break band has to be calibrated
    against: the emitted half is censored by the very threshold under
    calibration, so calibrating on it alone is circular. The line is now
    INFO and carries `peak=` beside `disp=`, because the PEAK excursion
    is what the break-band gate is a threshold on and the final
    displacement is not.
    Red test alone at 619706d7; red reason `no INFO fizzle record for
    the candidate: []`. Fix and test hardening at 96c6d106.
    🧪 3 mutations, 3 killed, each confirmed collected: info to debug,
    peak to final_disp, and dropping the peak field.
    ⚠️ The hardening was load-bearing, not tidying. In the first draft
    peak and final_disp were BOTH 4.0, so the peak-to-final_disp mutant
    would have survived on a tautology and the test could not tell apart
    the two quantities that are the whole point of the change. The
    scenario now settles the mid to +3.5t against a +4.0t peak.
    ⚠️ NOT DEPLOYED, deliberately. Shipping it alone costs a container
    recreate mid-soak for telemetry only, which breaks the pooling
    established under SOAK EVENT 3. It rides the next deploy instead.
    🔬 The assumption it exists to TEST rather than assert: the fizzle
    buckets omitted from DE-26's percentiles are predominantly
    low-excursion, so their absence biases those percentiles HIGH, which
    is conservative against my own conclusion. A fat high-peak fizzle
    tail in the shipped logs refutes that and moves DE-26's numbers.

NEXT (a): NOTHING RUNNING. The scope review returned and is committed;
  the deploy is done; no subagent, background job or suite is
  outstanding on this sprint.

NEXT (d): ⚠️ THE PREMISE THIS STEP WAS WRITTEN ON IS DEAD, corrected
  2026-08-26T07:15Z. It said 96c6d106 "rides the next deploy". There is
  no deploy coming: booksmart-terminal-a4 states they have no further
  deploy planned and the running image is sha256:23808a60 from 98c2488c
  at 06:24:58Z, so everything committed after that is out. Left alone,
  the instrumentation would have sat unshipped while DE-26's numbers
  kept resting on an untested assumption, and nothing would have said so.

  🔑 IT NO LONGER MATTERS, because the measurement does not need the
  deploy at all. `public.bbo_quotes` is a PER-TICK BBO capture, and the
  peak excursion the break-band gate thresholds on is computed from the
  mid alone. Measured 2026-08-26T07:10Z:
    approximate_row_count            260,600,064
    30-min overnight window, quotes  NQU6 71,056 (~39/s)
                                     GCZ6 38,839 (~22/s)
                                     ESU6 37,742 (~21/s)
  That is two to three orders of magnitude denser than a confirmation
  window needs, so a candidate's whole mid trajectory is reconstructable
  from stored history over the full 14 days rather than waiting 3 to 5
  RTH days for live logs.
  ⚠️ Prediction was stated before the probe ran, per the diagnose
  measurement branch: per-tick capture would show millions of rows and a
  periodic snapshot thousands. Millions is what came back, so the read
  is a verdict rather than a confirmation of what I already wanted.

  THREE LIMITS on the offline route, none fatal to DE-26 and all worth
  stating before anyone builds it:
    - `public.trades` has permanent RTH holes and its backfill writes
      SYNTHETIC rows, so candidate FORMATION is incomplete and the
      replay needs `source='live'`. The excursion DISTRIBUTION survives
      an incomplete sample; a candidate COUNT would not.
    - `bbo_quotes` carries top-of-book `bid_size`/`ask_size` only, not
      depth at the candidate's price, so the refill-ratio bucket cannot
      be reconstructed. Peak excursion does not need it.
    - It reconstructs what the detector WOULD have seen, not what it
      did. Same class of approximation as
      scripts/replay_emission_decision.py, whose own docstring says the
      authoritative calibration is the live soak.
  ⚠️ scripts/replay_emission_decision.py is the WRONG instrument here
  and reads like the right one. It replays stored `signals` rows, and
  the fizzle population is by definition what never became a signal.

  STILL TRUE whenever 96c6d106 does ship: measure the fizzle log volume
  in the first hour and revert it to DEBUG if it floods. In PowerShell:
    docker compose --env-file .env.prod -p booksmart logs --tail 200 booksmart |
      Select-String "candidate fizzled"

  ⚠️ Do NOT re-run the unbounded form of the coverage probe. The first
  attempt was an ungrouped aggregate over all 39 chunks of a 260M-row
  hypertable, on the PRODUCTION database, during the soak. It returned
  nothing in 120s and was killed. Bound it by instrument and by a short
  `ts` window, and use `approximate_row_count()` for size.

NEXT (c): THE SOAK, which is now the only live work. 3 to 5 RTH days
  from 2026-08-26, then the measurement tranche (O3, O4, Codex's MAJOR,
  O6, O8) and the deferred evaluations DE-25 to DE-30 can be answered.
  Two things to check on the FIRST RTH session and not later:
    - DE-29 forces a RATIO count. D398 predicts ZERO. A non-zero count
      refutes it and is the more interesting result.
    - The episode session's coupling warning. Their detectors consume
      AbsorptionEvent outcome/absorbing_side, SweepEvent
      outcome/price_level and FlowAbsorptionEvent, and their fixtures
      are replays captured BEFORE this sprint. So odd episode counts
      are a D406 semantics question first, not a defect in theirs.
      Their table is `public.pattern_episodes`, NOT
      `booksmart_data.pattern_episodes`. 0 rows and 0
      `recorder.batch_write_failed` at deploy time is the baseline.
      🔑 The two failure modes have OPPOSITE signatures and that is
      what separates them, so do not collapse them the way both this
      file and the P4 session first did. Wrong schema is a LOUD error
      (`relation does not exist`; measured twice, and the
      `booksmart_data` schema exists while holding no such relation,
      so there is no empty shadow table to find silently). A dropped
      batch from the fail-open recorder is a QUIET zero. Reading the
      error as "maybe the recorder dropped it" sends you to the
      wrong half, and reading a real zero as "probably my schema
      again" re-checks the query instead of the incident.

  SOAK CHECKPOINT 1, 2026-08-26T05:25Z, T+11h, PRE-RTH. The soak has
  started and the new code has emitted, but nothing decision-grade has
  accumulated yet, and the reason is the clock rather than a fault.
    - Deploy holding: 60fcb32a up 11h, RestartCount 0, infra untouched
      (timescaledb and nats both at 7 days, so no tape went in a hole).
    - NEW CODE HAS EMITTED: 18 absorption events post-18:13:58Z across
      all three products (ES 12, NQ 5, GC 1), 18:35:36Z to 20:02:25Z.
      All 18 are HELD and one_sided=t, with zero REJECTED. Do NOT read
      that as a HELD-rate finding: n=18, and the whole window is past
      the 17:30Z pit close. It is a thing to re-read at RTH, not a
      result.
    - ⚠️ DE-29 IS NOT YET TESTABLE, AND THIS IS THE TRAP TO AVOID.
      Post-deploy RATIO count is 0, which LOOKS like D398 confirmed.
      It is not: post-deploy sweeps of ANY method are also 0, so the
      denominator is zero and the count carries no information. The
      one RATIO row on 08-25 is at 15:38:24Z, which is PRE-deploy and
      therefore old code. D398 needs a session with IMPACT sweeps
      firing before its zero means anything.
    - The absorption/sweep quiet is NORMAL for the hour, established
      by control rather than assumed. Hour-matched refill_episodes for
      hours 0-5 UTC: today GC 18 / ES 400 / NQ 16, against 08-25's
      52 / 340 / 10 and 08-24's 18 / 438 / 8. So the book machinery is
      running at its usual overnight rate and the feed is fine.
      Absorption and sweep for hours 0-5 run 0-14 and 0-15 on prior
      days, and 08-20 was a zero across hours 0-12 in both tables, so
      today's zero is inside the observed range. A fresh 2000-line ES
      capture spanning 23:24:07Z to 05:24:59Z holds zero absorption or
      sweep lines, which agrees with the DB.
      🔑 The comparison that misleads here, because I made it first:
      NQ's 16 overnight refills against its ~2775/day total reads as a
      collapse. It is not. NQ's daily total is almost entirely RTH.
      Hour-match before alarming.
    - Errors are 10 across the three product containers (GC 6, ES 3,
      NQ 3), ALL of them telegram.ext.Updater network-polling
      exceptions clustered 01:12-02:16Z, plus one "Giving up sending
      to topic thread 1" on ES. None touch the absorption path. This
      is the host's known intermittent DNS resolver, already written
      up in the deploy notes register; it is not this sprint's and not
      a soak fault.
    - Episode coupling baseline has MOVED: public.pattern_episodes is
      104 rows post-deploy, last write 03:47:01Z, against the 0 rows
      recorded above at deploy time. 0 recorder.batch_write_failed.
      Their detectors are producing against the new semantics.
    - First RTH open is 12:20Z today. Hour 13 UTC alone carries 41-60
      sweeps on recent days, so it is the first hour that will produce
      a testable sample. Re-read DE-29 and the HELD rate after it.

  ⛔ EVERYTHING IN THIS BLOCK IS SUPERSEDED. It is kept in full, not
  rewritten, because the shape of the error is worth more than the
  conclusion was. READ THE CORRECTION IMMEDIATELY BELOW IT FIRST.

  🔴 DE-26 ANSWERED EARLY AND THE ANSWER IS THAT D392'S BANDS ARE
  DERIVED FROM THE WRONG DISTRIBUTION. Measured 2026-08-26T06:35Z from
  stored history, which is why it did not need the soak's 3 to 5 days.
  This is THIS SPRINT'S OWN defect, not an inherited one.
    - THE DEFECT. D392's rule, as DE-26 states it at
      work-inventory.md:614, is "break at p90 of active-RTH-minute
      excursion". That is the AMBIENT 1-MINUTE BAR RANGE, and audit
      Probe 3 measured its median at ES 8, GC 22, NQ 50 ticks; p90 of
      it times 0.87 reproduces the shipped 13 / 40 / 95 exactly, so
      the derivation is confirmed rather than guessed at.
      But the gate those bands feed, detector.py:321, compares against
      `(current_mid - candidate.anchor_mid) / tick_size`, which is ONE
      LEVEL'S MID DISPLACEMENT FROM ITS ANCHOR over that candidate's
      life. How far the whole market ranges in a minute and how far a
      single level's mid travels before it resolves are different
      quantities, and here they differ by 3 to 6 times.
    - THE MEASUREMENT, over 14 days, on the quantity the gate actually
      sees. Both tables unioned so swept candidates are not dropped:
      absorption_events.peak_displacement_ticks for the ones that did
      not sweep, abs(sweep_events.displacement_ticks) for the ones
      that did.
        prod    n   p50   p90    max   shipped break band
        ES    529   4.0   4.0   15.0   13
        GC    480   6.0   8.5   41.0   40
        NQ    343  13.0  15.5   62.0   95
    - 🔑 THE ROBUST CLAIM, AND IT SURVIVES THE CIRCULARITY BELOW: NQ's
      break band of 95 ticks EXCEEDS NQ'S HIGHEST OBSERVED EXCURSION OF
      62 IN FOURTEEN DAYS. No NQ candidate can reach the gate, so NQ's
      sweep channel is DARK BY CONSTRUCTION, not quiet. ES clears its
      band once in 529 and GC four times in 480, so both are near-dark
      at roughly 0.07 and 0.29 events per day. Across all three
      products, 5 of 1,352 resolved candidates would emit.
      The tape agrees: ZERO sweeps in the 12 hours since deploy, on any
      product, which checkpoint 1 attributed to the hour. The hour was
      a real and sufficient explanation for an overnight window; it is
      not sufficient for what RTH is about to show.
    - ⚠️ CRITERION 3 THEREFORE FAILS BY CONSTRUCTION, and the soak as
      designed would spend 3 to 5 RTH days rediscovering that. Its
      criterion 3 is "no product's sweep channel goes fully dark for 3
      consecutive RTH days". ES and NQ cannot pass it.
    - ⚠️ AND CRITERION 2 IS NEAR-VACUOUS, which is the second thing
      hiding here. detector.py:321 gates emission on the SAME
      inequality criterion 2 tests, so for IMPACT sweeps the criterion
      is a tautology and cannot fail. Its only real content is whether
      D398 closed the RATIO leak, and RATIO ran 4 events in 14 days,
      about 0.36 a day. A post-fix zero on that channel needs roughly
      600 sweeps before it carries information, which at the pre-fix
      rate of 89 sweeps a day is 7 trading days, not 3 to 5.
    - ⚠️ WHAT IS NOT ESTABLISHED, stated so the next session does not
      over-read the table. THE CORRECTED BAND VALUES ARE CIRCULAR. The
      population above was shaped by the OLD gate: sweeps exist in it
      because they crossed the old band, and non-sweeping candidates
      are in absorption_events because they did not. So p90 of that
      union is not a clean estimate of the true excursion
      distribution, and "p90 x 0.87 gives ES 3.5, GC 7.4, NQ 13.5"
      should NOT be shipped as a number merely because it lands near
      the pre-recalibration 3 / 5 / 12. The MAXIMA are what the claim
      above rests on, because a gate censors from below and cannot
      manufacture an excursion that was never observed.
    - STATUS: FINISHED BUT UNAPPLIED, deliberately, and it is bin 2
      rather than bin 1. Lowering a break band makes the system MORE
      ACTIVE, which carries the operator's standing flag, and it would
      edit config/templates/*.yaml, a live bind mount, while a peer
      session's build is running. Root cause, measurement and the
      exact shape of the fix are all above so the decision is one word.
      NOT ALLOCATED a Dnnn yet: the number belongs to the change when
      it ships, and this supersedes part of D392 rather than adding to
      it.

  ✅ CORRECTION, 2026-08-26. THE BLOCK ABOVE IS REFUTED ON ITS CENTRAL
  CLAIM. The instrument is scripts/replay_absorption_offline.py, which
  drives the REAL AbsorptionDetector over stored trades and quotes
  rather than querying the tables the detector wrote. Spec, limits and
  full numbers: tasks/absorption-replay-harness.md.
    - REFUTED: "NQ's break band of 95 ticks exceeds NQ's highest
      observed excursion of 62 in fourteen days". Replayed over
      2026-08-24 to 08-26, NQ's peak excursion has p99 101.5 and max
      147.5, in TWO days. NQ emitted 5 IMPACT and 8 REJECTED.
    - REFUTED: "ES and GC are near-dark at roughly 0.07 and 0.29
      events per day". Over the same two days GC produced 86 events
      and ES 34.
    - REFUTED: "criterion 3 therefore fails by construction".
    - 🔑 THE ERROR, and it is the reusable part. The 14-day table was
      built from `absorption_events.peak_displacement_ticks` unioned
      with `abs(sweep_events.displacement_ticks)`, on the reasoning
      that "a gate censors from below and cannot manufacture an
      excursion that was never observed". Two things are wrong with
      that, and the second is decisive.
      (a) A FIZZLE WRITES NO ROW IN EITHER TABLE, and fizzles are the
      majority of resolved candidates - 344 of 466 on NQ over ten days
      in the replay - so the whole high-excursion non-emitting
      population was simply absent from the sample.
      (b) 🔑 THE SAMPLE WAS GENERATED UNDER THE OLD BANDS, AND A BAND
      DOES NOT MERELY FILTER, IT ENDS THE OBSERVATION. `9d3315c4`
      moved the bands NQ 12 to 95, GC 5 to 40 and ES 3 to 13; it was
      committed 2026-08-25T07:20Z and reached a running process only
      at the 18:14Z deploy, so essentially the entire 14-day window
      predates it. Under a band of 12 a candidate resolves and is
      popped as soon as its mid crosses 12, so its recorded peak can
      never grow much past 12. MEASURED over 2026-08-16 to 08-26, the
      maximum stored `peak_displacement_ticks` is NQ 22.5, GC 28.5 and
      ES 9.0, against old bands of 12, 5 and 3. A sample whose ceiling
      is set by a band of 12 carries no information about whether the
      tape reaches 95. That is what "the MAXIMA are what the claim
      rests on" missed.
      ⚠️ CORRECTION TO THIS CORRECTION, made the same day and left
      visible: the first version of this paragraph said "the only
      outcome `absorption_events` stores is HELD". It is not.
      `_emit_rejected` publishes an AbsorptionEvent with
      `outcome="REJECTED"` (detector.py:667), and the table holds both
      - measured over the same window, NQ 38 HELD against 48
      REJECTED. The claim was written from the HELD path alone without
      reading the REJECTED one, which is the same defect this block
      exists to correct, one level down. Commit 7c3a688b's message
      carries the wrong version; it is not rewritten, because three
      sessions share this tree.
      THE FIZZLE POPULATION IS THE MEASUREMENT, which is why
      96c6d106's INFO line exists and why the replay had to drive the
      detector rather than read its output.
    - ⚠️ SECOND CORRECTION, to the statistic's NAME. This block calls
      D392's input "the AMBIENT 1-MINUTE BAR RANGE". D392's own row
      states the rule as p90 of `greatest(high-open, open-low)` over
      active RTH minutes, scaled by `sqrt(45/60)`. That is an
      EXCURSION FROM THE BAR'S OPEN, not the bar's range, and D392
      records that the two were conflated once already and differ by
      about 0.78x. The 0.87 in every template comment is that
      `sqrt(45/60)` = 0.866, i.e. a 60-second-to-45-second time
      conversion, NOT a safety haircut.
    - ⚠️ THIRD CORRECTION, and it is to MY OWN recommendation of
      2026-08-26, which applied that 0.87 a second time. The replay's
      peak is already measured over the detector's 45-second window
      (`deadline = ts + confirmation_window_ms`, detector.py:249,
      45000 ms in all three templates), so multiplying it by 0.87
      converts a 45-second statistic to 45 seconds again. The band
      compares against the replay p90 DIRECTLY. What that changes:
        product  replay p90  band   band vs p90   what I said
        ES         15.0      13     13% TIGHT     "exact"
        GC         41.0      40      2% tight     "+12% wide"
        NQ         76.0      95     25% WIDE      "+44% wide"
      The direction on NQ survives and the magnitude nearly halves;
      GC is essentially on target rather than wide; ES inverts from
      correct to slightly tight. GC's 10-day replay puts p90 at 40.5
      against its band of 40, which is the same verdict on five times
      the tape.
    - STILL TRUE from the block above: criterion 2 is a tautology for
      IMPACT sweeps, since detector.py:321 gates on the same
      inequality the criterion tests. Nothing here touches that.
    - STILL UNAPPLIED and still bin 2. The band decision is the
      operator's, unchanged, and the case for it is now a calibration
      argument rather than a darkness one.

  SOAK EVENT 1, 2026-08-26T05:32:00Z: ES AND NQ WERE RECREATED. Not by
  me, and not a deploy. Recorded because it is a discontinuity in the
  window being measured and would otherwise be invisible later.
    - What: new container ids, Created 05:32:00Z, StartedAt 05:32:12Z,
      on the SAME image 60fcb32a. GC untouched, still on its
      2026-08-25T18:13:40Z create. Both recovered clean and were
      writing refill episodes again within minutes.
    - Ruled out, each by a command rather than by inference: not a
      rebuild or deploy (all three images still 60fcb32a, created
      18:13:21Z), not autoheal (its runs at 05:29:47Z and 05:34:44Z
      straddle the event and log no heal action, lastHealthyUtc
      advancing normally), not the watchdog (last line 2026-08-25
      19:26:22Z). Asked booksmart-terminal-a4, the session busy on this
      tree.
    - ✅ ENVIRONMENT-NEUTRAL, checked BEFORE anything else because a
      recreate is precisely the event that fires a staged .env.prod
      edit. D340's cheap discriminator: .env.prod LastWriteTimeUtc is
      2026-08-20T12:09:59Z, which predates all three creates, so ES and
      NQ came up on the same environment GC already holds. Nothing was
      staged and there is no divergence.
    - CONSEQUENCE FOR THE SOAK, and it is small but real: the ES and NQ
      detectors lost their in-memory candidate state at 05:32Z while
      GC's has run continuously since 18:13:58Z. Day 1 therefore has an
      asymmetry, and any cross-product comparison of day-1 counts
      should carry it. Pre-RTH, so the cost is close to nothing; the
      same event inside 12:20-17:30Z would not be.
    ⚠️ TWO INSTRUMENT TRAPS THIS COST ME, both worth knowing:
      `docker ps` "Up 11 hours" was TRUE when read at 05:23Z and stale
      by 05:32Z, so a uptime read taken early in a session is not
      evidence later in it. And `RestartCount=0` does NOT mean the
      container never went down: it counts Docker's restart POLICY
      firing, and a recreate produces a fresh container that starts its
      own count at zero. The thing that actually caught this was the
      existing "Session profile loaded" log line at main.py:2290, whose
      timestamp is the process's own start. Compare Created against
      StartedAt to separate a recreate from a restart.
    - ATTRIBUTED, 2026-08-26T06:05Z: it was booksmart-terminal-a4,
      flipping HEATMAP_STORE_ENABLED false to true on ES and NQ for row
      9b of the book-persistence plan (their commit 2caa96c9). GC was
      left alone deliberately. They have ONE more recreate coming, a
      full-stack deploy including GC, targeted before 09:00Z and held
      until after 17:30Z if it slips past 11:30Z, so it will not land
      inside the RTH window I am measuring. They will message first.

  SOAK EVENT 2, THE HOST SUSPENDED FOR 11m14s INSIDE THE SOAK WINDOW,
  and this sprint is NOT exposed to it. Raised by booksmart-terminal-a4
  on 2026-08-26, measured from GC's pid 1: 40,388.74s monotonic elapsed
  against 41,063.30s wall-clock elapsed since the container started, a
  divergence of 674.56s. CLOCK_MONOTONIC does not tick while the
  machine sleeps and CLOCK_REALTIME is corrected on resume, so any
  process that reads the wall clock ONCE and then advances it by
  monotonic sleeps is now that far behind, silently and permanently,
  until it restarts. It left no gap in the data to notice, only a
  uniform shift, which is what makes it worth writing down.
    ✅ THE ABSORPTION DETECTOR IS IMMUNE, and this was checked
    positively rather than resting on a grep zero. `time.monotonic`,
    `time.time`, `datetime.now`, `utcnow`, `loop.time` and
    `perf_counter` all return NO matches in
    indicators/absorption/detector.py. Positively, it runs on tape
    time: `trade.exchange_timestamp` at :165 and :264, with BOTH
    cooldowns computed from it rather than from any host clock -
    `exchange_ts + timedelta(milliseconds=cooldown_ms)` at :612 and
    `event.timestamp + timedelta(...)` at :685. The confirmation window
    and the cooldown therefore advance in tape time, so a suspend
    cannot age or expire a candidate.
    ✅ `created_at` IS ALSO SAFE, and the reason generalises. It is
    app-side (core/models.py:75,
    `default=lambda: datetime.now(timezone.utc)`) but the lambda is
    evaluated PER ROW, so it re-reads CLOCK_REALTIME on every insert
    instead of anchoring once. Read-once-then-advance is the defective
    shape; a per-row re-read is immune to both the sleep and the
    correction.
    ✅ AND THE O4 MEASUREMENT ABOVE IS UNAFFECTED TWICE OVER, because
    it cuts same-scan pairs on created_at EQUALITY, which is invariant
    under any uniform shift whatever its size.
    ✅ EXTENDED TO THE WHOLE SPRINT SURFACE, 2026-08-26T06:20Z, after
    a4 registered the defect as D419. Clearing the detector alone was
    not enough: this sprint also changed two CONSUMERS of the sweep
    stream, and a skewed consumer would corrupt the same measurement.
      - ai/mech_dimensions.py: no time source of any kind, no matches.
      - signals/bias_tracker.py: three `datetime.now(timezone.utc)`
        calls, at :762, :942 and :1137, and NONE is the defective
        shape. Two are `now = now or datetime.now(...)` defaulted
        parameters and the third is an age helper, so all three read
        fresh at call time. The file contains no `asyncio.sleep` at
        all, and the defect REQUIRES a loop: read once, then advance
        by monotonic sleeps. With no loop the shape cannot form.
    🔑 The general test, worth keeping because a grep for `datetime.now`
    alone flags all the safe cases too: the defect is not "uses the wall
    clock", it is "reads the wall clock ONCE and then advances it".
    A per-call or per-row re-read is immune, because CLOCK_REALTIME is
    corrected on resume. Look for the pairing of a single hoisted read
    with a sleep-driven loop, not for the clock call on its own.
    ✅ CLASS CLOSED between two sessions, 2026-08-26T06:15Z. a4 swept
    src/ using the pairing test above, grepping the ADVANCE rather than
    the clock: `base + k * interval` returns two hits, both inside
    heatmap/sampler.py itself, and `base += interval` returns three,
    all options strike ladders with no clock in them. Every other
    monotonic/perf_counter site in src/ is a duration or a timeout with
    the same clock on both sides, which is the correct use. So the
    sampler was the ONLY instance and D419 is not a latent class.

  SOAK EVENT 3, 2026-08-26T06:20Z: A FULL-STACK REBUILD IS COMING,
  INCLUDING GC, and the soak survives it. a4 is deploying before 09:00Z
  from HEAD 9275a68b. Checked BEFORE it lands rather than after, so the
  emission counts stay attributable.
    - WHAT IT SHIPS: 18 commits against the code paths, all of them
      P4/P5 episode and bias-ledger work plus 96e81429, the D419
      sampler fix. None of mine; my sprint's code has been in the image
      since 60fcb32a and I have touched nothing but tasks/ since.
    - ✅ MY EMISSION PATH IS UNTOUCHED, and this is the fact the soak
      turns on. The changed-file list holds no
      indicators/absorption/detector.py, no signals/bias_tracker.py, no
      ai/mech_dimensions.py and no config/templates/*.yaml. Three
      shared files DO change and were checked individually rather than
      waved through, because each can reach the detector:
        - config.py owns load_absorption_config: its only
          absorption-flavoured diff lines are an import and a hunk
          header, both for load_FLOW_absorption_config, a different
          loader.
        - main.py constructs the detector at :2542: both hits are
          context lines in an import block.
        - products/templates.py adds ONE line, and it is the only
          genuine addition in the three: `weight_flow_absorption` at
          :250. Traced rather than assumed from the name: its sole
          consumer is episodes/ledger.py:41, which maps the case string
          "FLOW_ABSORPTION" onto it, defaulting 0.08 at :69. It is a
          bias-ledger WEIGHT, so it is inert twice over, since the
          ledger itself is log-only on this deploy.
      🔑 ABSORPTION AND FLOW ABSORPTION ARE TWO SEPARATE PATHS THAT
      SHARE A PACKAGE AND HALF A NAME, and telling them apart is the
      whole of this check. They diverge at every level: class
      AbsorptionDetector (detector.py:106) against FlowAbsorption
      (flow_absorption.py:75); AbsorptionConfig against
      FlowAbsorptionConfig (config.py:51); load_absorption_config
      (config.py:778) against load_flow_absorption_config (:797);
      constructed at main.py:2542 against :2598; and they write
      public.absorption_events against
      booksmart_data.flow_absorption_events. THIS SPRINT OWNS THE
      FIRST OF EACH PAIR. A grep for "absorption" over a diff matches
      both, so read the identifier to the end before reading a hit as
      a hit on this sprint.
    - CONSEQUENCE, and it is favourable: a full-stack recreate lands
      pre-RTH and resets all three products together, which REMOVES the
      day-1 asymmetry recorded under SOAK EVENT 1, where GC had run
      continuously since 18:13:58Z while ES and NQ restarted at 05:32Z.
      After this, day 1 starts clean and symmetric on all three.
      Emission before and after the image change is poolable BECAUSE
      the path is unchanged; that is what licenses pooling, not the
      fact that both sides are called day 1.
    - EXPECT NEW LOG NOISE, not a fault: the rebuild puts P4's bias
      ledger into production for the first time, log-only. Constructed
      unconditionally at main.py:2644, fed only behind the
      EPISODE_LOG_ENABLED subscribe gate at :2664, with
      episode_emission_enabled defaulting False, so the emission check
      is evaluated and logged and its answer goes nowhere. New INFO
      changelog lines on all three products when a case moves.
    - RUN AFTER IT LANDS, and do not skip it on the strength of the
      diff above: confirm the four emission-path artefacts are
      byte-identical in the new image to 60fcb32a, the same way the
      P4 non-shipment was proved rather than assumed. For each of
      detector.py, bias_tracker.py and mech_dimensions.py, compare
      `docker compose exec` sha1 of the in-image file against
      `git show 60fcb32a:<path> | sed 's/$/\r/' | sha1sum`. The CRLF
      translation is required or every hash mismatches on line endings
      alone.

NEXT (b): the deploy question, and it is the OPERATOR'S, not mine.
  RE-MEASURED A THIRD TIME 2026-08-25T16:20Z. Still NOT SAFE, and BOTH
  blocking counts moved the WRONG WAY again. Deltas against 15:03Z:
    (2) lag 37 -> 40 code-path commits, 19 of them src/booksmart/episodes
    (3) Available MB 844 -> 446, now BELOW the 741 MB at which the peer's
        own deploy aborted earlier today
    (1) and (4) still clear: dirty gate returns empty, disk head 0041
        equals the DB's alembic_version.
  Part of the 446 MB is this session's own suite, but not the 398 MB gap.
  The 15:03Z detail below stands as written; only the numbers moved.

  ✅ CLEARED — dirty tree. deploy.ps1:466 gates on
     `git status --porcelain --untracked-files=no`, so untracked files do
     not count. The peer committed their episodes work, and that command
     now returns empty. -Force is NOT needed and must not be used.
  ✅ CLEARED — migrations. DB `alembic_version` = 0041, disk head = 0041
     (41 files). Nothing pending; the migrate step is a no-op.

  ⛔ Count (2), WORSE THAN AT 12:19Z:

      A DEPLOY IS NOT PATH-SELECTIVE AND WOULD SHIP THE OTHER SESSION'S
      WORK. Against the running image (2026-08-24T11:17:13Z) the lag is
      now 37 code-path commits, up from 28. Only 5 are this sprint's
      (63fc017c, e805452c, 9d3315c4, d549e780, d77b2849).
      ⚠️ The sharp end is no longer the count, it is WHAT THE PEER IS
      MID-WAY THROUGH. Their newest commit is 50 minutes old and wires a
      brand-new detector into the live runner:
        0ec50592 16:13 feat(absorption): hand the detector the last print
        8caf7dc1 16:01 feat(absorption): judge the flow the tape refused
        6f6dfc99 15:54 test(absorption): red the six windows
        79bf06e6 15:44 tasks(absorption): judge the fixture first
      `FlowAbsorptionEpisodeDetector` is constructed at
      episodes/runner.py:128, sits in the detector list at :140 and is
      subscribed at :259. It is gated ONLY by `episode_log_enabled`,
      which is `bool = True` at config.py:576 and is read at
      main.py:2650. Measured: no `EPISODE*` env var is set in any of the
      three product containers, so nothing overrides that default.
      🔑 So a deploy today runs a 50-minute-old, mid-sprint detector LIVE
      on GC, ES and NQ, default-on. That is exactly the outcome the
      operator's own constraint excluded, so deploying would break the
      instruction rather than carry it out.

  ⛔ Count (3), NEW, and it is physical rather than procedural:

      THE HOST IS TOO STARVED TO RUN A BUILD, AND IT IS MID-RTH.
      Available MB sampled 1059 → 1017 → 995 → 844 across four minutes,
      i.e. low AND falling. Commit charge 31.3 GB against a 39.17 GB
      limit (80%). Total visible RAM 16,075 MB.
      Two precedents on this same host, both in AGENTS.md: the peer's
      deploy ABORTED at 741 MB earlier today, and a build BOUNCED THE
      DOCKER ENGINE mid-RTH on 2026-08-18. 844 MB is 103 MB above the
      figure that already aborted a deploy today.
      Clock: 15:03Z, inside the COMEX GC pit session (12:20-17:30Z), so
      the failure mode is a live-tape outage, not a wasted build.
      🔑 This one is time-dependent, not a decision: it clears on its own
      once the host frees memory and the session closes. Re-read
      `Memory\Available MBytes` before any retry rather than trusting
      this figure.

  ⚠️ AND THE CURRENT STATE IS ITSELF THE HAZARD X1 NAMED, so "do nothing"
  is not a safe resting place either: the new bands are live on the
  config/ bind mount against an image carrying NONE of the new detector
  code, so any single product restart pairs break_band_ticks 40/13/95
  with legacy emission logic. Watchdog and the 5-minute autoheal task
  both run. Either revert 9d3315c4's three template hunks until the
  deploy is imminent, or accept the window in writing with the exposure
  named. Holding pending the operator's answer on (2), because the two
  resolutions are opposite and reverting-then-unreverting a live mount
  is its own risk.

  PRIOR STEP, kept for the citation trail — Phase 4 step 2 READ the three
  reports committed at e6143432:
    docs/absorption-sweep-council-2026-08-25.md        (33.5 KB, opus)
    docs/absorption-sweep-council-codex-2026-08-25.md  (10.6 KB, codex)
    docs/absorption-sweep-scope-review.md              (11.4 KB, scope)
  ⚠️ THE SCOPE REVIEW IS TRUNCATED: its `Unasked` heading reads
  "_(pending final sweep)_" and its counts/verdict read "_(pending)_",
  so that axis is NOT covered and its silence must not be read as clean.
  Re-dispatch it. The two council legs are complete (both NEEDS-FIXES).
  Codex's own full-suite figures (9 failed / 149 errors) are sandbox
  WinError 5 temp-path artifacts, not real; my run at the same tree gave
  6653 passed / 27 skipped / 0 failed.
  ⚠️ Both Claude-side
  agents died on a monthly spend limit immediately after writing, and
  each one's last words suggest it may have been mid-write: the opus
  leg's was "Now writing my blind leg in full" and the scope agent's
  was "Let me record the confirmed findings before continuing". A
  report that stops before its verdict line, or whose scope review is
  missing one of its three required headings (Missing / Unasked /
  Misread), is PARTIAL and its silence is not coverage. Re-dispatch
  the missing part rather than reading an absence as a clean axis.
  The codex leg is a separate process on separate billing and was
  unaffected by the limit.
  Full suite at that commit: 6653 passed, 27 skipped, 0 failed
  (8m54s, PYTHONPATH=src). Ruff --no-cache clean on the sprint paths.
  So completion criterion 4's mechanical half is GREEN; criteria 1-3
  still need the deploy and the soak.

  PRIOR DISPATCH RECORD, kept because the reports cite against it:
  Phase 4 step 1 — TWO COUNCIL AGENTS WERE RUNNING as of 2026-08-25.
  Dispatched concurrently and blind to each other; both return findings,
  not edits. A resume cannot rebuild this from the tree, so:
    - Opus leg  -> docs/absorption-sweep-council-2026-08-25.md
    - Codex leg -> docs/absorption-sweep-council-codex-2026-08-25.md
      (run through the codex-rescue agent; the direct `codex exec` with
      --dangerously-bypass-approvals-and-sandbox was refused by the
      classifier. Its tee'd stdout is in this session's scratchpad as
      codex_council_output.txt, so findings survive even if the report
      file is never written.)
  A THIRD AGENT IS ALSO RUNNING, dispatched later, on the OTHER axis:
    - trace-to-request (scope, not defects)
      -> docs/absorption-sweep-scope-review.md
      Already un-ignored by .gitignore's `!docs/*-review.md`, so no
      .gitignore edit is owed for it.
      COMMIT UNDER REVIEW: 29422c60 (HEAD at that dispatch), diffed
      path-scoped against base 0d7738df, which is 05992566^ and so the
      commit before this sprint's first. It was given the operator's
      four messages verbatim as tier 1, the plan as tier 2, the audit as
      tier 3, and told the docs/ledger/inventory hunks are in scope too.
      It was told explicitly NOT to do a defect review, since the two
      council legs below are already on that axis and the skill exists
      to keep the two apart.
      DID IT LEAVE ANYTHING BEHIND: ls docs/absorption-sweep-scope-review.md
  COMMIT UNDER REVIEW: 9d3315c4 (HEAD at dispatch). Findings cite line
  numbers against THAT revision, so resolve one with
  `git show 9d3315c4:<path>`, not by opening the working copy, which the
  other session is still moving.
  SCOPE GIVEN: detector.py, bias_tracker.py, the three config/templates
  YAMLs, and the five test files. Both legs were told explicitly that the
  parallel episode/volume-profile commits are NOT theirs to review.
  DID THEY LEAVE ANYTHING BEHIND:
    ls docs/absorption-sweep-council*.md
  Both report paths are already un-ignored in .gitignore, so a landed
  report is committable immediately. An EMPTY result is the alarm, not a
  nothing: re-dispatch rather than assuming the legs found no issues.
  AFTER the verdict: act on blockers, then deploy (scripts/deploy.ps1 is
  mine to run; a classifier refusal is retryable, record the attempt
  count), then soak 3-5 RTH days, then re-run audit Probe 2 for the
  label-truth criteria. The Dnnn rows and the ledger entries are DONE;
  what the soak still owes is DE-25 to DE-29, and criteria 1-3 below.
DECIDED:
  - Two Phase 2 mutants first reported as SURVIVED were both harness
    defects, not gaps: the fizzle-reason mutant was a syntax error and
    never ran, and the boundary test was not on the boundary (its 1-lot
    trigger print landed at the candidate price and moved 60/40 to
    61/101 = 0.604, which passes a strict ">"). Trigger print moved to an
    away price; both mutants then died. Re-verified all 7.
  - Fold calibration measurement into the plan as Phase 0 rather than a separate
    investigation round (operator ratified my recommendation, 2026-08-25)
  - Keep the RATIO path; do NOT reorder it ahead of IMPACT. STRENGTHENED by
    P0.2: the recalibrated hold-to-break gap is 2->13 / 6->40 / 13->95 ticks,
    so RATIO gets a real operating window for the first time.
    SUPERSEDED by D398, and it is the last clause that is now FALSE. O2
    moved RATIO's exit off the hold band onto the break band, which closes
    the window P0.2 had just opened. RATIO cannot fire through `on_trade`
    at all: `_scan_impact` runs first over every candidate, and a 0.70
    ratio implies a dominant share above 0.85, so any input satisfying
    RATIO has already satisfied IMPACT. The keep-and-do-not-reorder half
    still stands; the path is documented dead logic, not a detector with
    room to speak in. DE-29 forces the post-deploy count either way.
  - O4's spatial dedupe is MEASURED NOW but IMPLEMENTED AFTER THE SOAK.
    Same reasoning as O1's guard below, and it is the reason to state
    once rather than re-argue: shipping a dedupe mid-soak puts a second
    variable into the window that is supposed to be measuring the bands
    and the one-sidedness gate, and it would move the emission counts
    those criteria are read against. Measuring costs nothing and needed
    no new tape, so the measurement is taken now and the change is
    queued behind the soak. Criterion 3 (no channel dark 3 RTH days) is
    read on the CURRENT code, so a mid-soak dedupe would also
    contaminate it.
  - O1's `not cooling` guard on the RATIO call is KEPT where it is and not
    moved. Reason, stated once here because it is not obvious from the
    code: D398 already makes RATIO unreachable through `on_trade`, so
    moving the guard changes nothing observable and would be a second
    variable in the same soak. It costs nothing to leave, and if RATIO is
    ever revived on its own measured band the guard is the behaviour the
    revival should start from.
  - Mixed-flow breaks emit NOTHING (fizzle, counted reason "mixed-break").
    RATIONALE REPLACED, see P0.1: the original rationale was "mixed is the noise
    class and one-sided is the signal class". P0.1 refutes that framing — NO
    class predicts. The gate now stands on LABEL TRUTH: an event named SWEEP
    that was 55/45 two-way flow is false to its own name, and a channel that is
    81% mislabeled cannot be measured for conditional information later. The
    change is justified as measurement hygiene, not as edge capture.
  - Completion criterion 2 (forward-return yardstick) is DROPPED as
    unfalsifiable at available power; replaced by label-truth criteria below.
  - Band rule CORRECTED twice during Phase 0 (see P0.2). Final rule:
    break = p90 of anchor-relative excursion, hold = p25 of final displacement.
OPEN:
  - ✅ CLOSED 2026-08-25T18:14Z, kept for the reasoning. This read
    "⛔ OPERATOR'S CALL, blocking the deploy: a deploy ships the peer
    session's 25 code-path commits and their 52 uncommitted lines along
    with this sprint's 3. Either wait for their clean stopping point and
    deploy the whole tree, or hold and revert 9d3315c4's template hunks
    to close the X1 window meanwhile." The operator took the first
    branch. Both peer sessions were canvassed and cleared first, and the
    deploy ran at 60fcb32a. Recorded as D408.
  - One council tranche remains. The cheap half (O5, O7, all four Codex
    MINORs) is CLOSED — see DONE.
      NEEDS TAPE MEASUREMENT, same class as D392, do not guess a number —
      O3 (_retry_anchor re-reads the anchor AFTER the level refilled, so
      refill_ratio is biased to PASS: measured true refill 0.15 against a
      shipped ratio of 1.5, and it silently changes what the persisted
      column means), O4 and Codex's MAJOR (the cooldown still lets one
      scan publish at two adjacent levels — repro `published_prices
      [3350.0, 3350.2]`; needs a separately measured spatial dedupe
      radius, NOT hold_band_ticks), O6 (min_one_sided_ratio 0.60 is the
      only number in this sprint not derived from tape), O8 (three forces
      move the HELD rate at once and only the sweep channel has a
      darkness watch).
    ⚠️ D397 closed the STARVATION half of Codex's MAJOR only. The
    duplicate-publish half is untouched and still reproduces.
    ✅ O4's MISSING NUMBER IS NOW MEASURED, 2026-08-26T05:40Z, against
    30 days of stored history. It did NOT need the soak: a dedupe radius
    is a property of how the scanner publishes, not of the new bands, so
    pre-deploy rows measure it just as well. Implementation is still
    owed and is deliberately NOT being done mid-soak; see DECIDED.
      METHOD, and the discriminator is the whole of it: same-scan pairs
      are `created_at = lag(created_at)` (dt_written = 0), NOT a small
      gap in the exchange `timestamp`. Using the exchange timestamp
      contaminates the sample and I read it wrong on the first pass:
      NQ's 44-tick and 12-tick pairs sit 0.249s and 0.448s apart in
      exchange time, which looks same-scan, but they were WRITTEN 353.6s
      and 3.4s apart, so they are genuinely distinct levels rather than
      duplicates. Cut on the write time.
      RESULT, same-scan gaps in ticks (GC 0.10, ES/NQ 0.25):
        - ESU6: absorption 7 pairs, all 1-3t; sweep 4 pairs, 1-3t.
        - GCZ6: absorption 11 pairs, all 1-3t; sweep 2 pairs, 2-5t.
        - NQU6: absorption 8 pairs, 1-8t; sweep 5 pairs, 1-11t.
      So the radius that covers every observed duplicate is 3 ticks on
      ES, 5 on GC and 11 on NQ.
      ⚠️ The first version of this paragraph had ES and GC's ambient
      ranges SWAPPED, committed at 835bbb4a and corrected here. Probe 3
      measured the median RTH 1-minute range as ES 8t, GC 22t, NQ 50t,
      not ES 22 / GC 8.
      Corrected, the relationship is BETTER than the version that had
      the error, which is why it is worth restating rather than just
      striking. Radius tracks ambient range monotonically and in the
      same order: ES 8t->3t, GC 22t->5t, NQ 50t->11t, so the wider a
      product's ordinary vibration the further apart one scan's
      duplicates land. GC and NQ both sit at about 0.22 of the ambient
      range and ES at 0.375. That is suggestive, not a formula: 13 pairs
      per product cannot carry a fitted constant, and ES being the
      outlier is exactly what the thinnest sample would look like by
      chance. Re-read it once the soak adds days.
      RATE: same-scan duplicates are 2.2% of consecutive absorption
      pairs on ES, 3.8% on GC, 3.6% on NQ, and 0.5-1.4% on sweeps. That
      is the size of the over-emission this closes, and it is real but
      small next to the one-sidedness gate.
      🔑 DESIGN CONCLUSION, worth more than the number: the dedupe must
      be SCAN-SCOPED, not time-windowed. Genuine re-tests of a level
      1-3 ticks away recur at about 1.0-1.2s (ES 1.19s/1t, 1.03s/2t, GC
      1.07s/3t, all written >1s apart), so ANY time window of a second
      or more falsely suppresses real events. Scoped to the scan there
      is no false-suppression risk by construction.
      ⚠️ SAMPLE IS THIN: 11 same-scan pairs on ES, 13 on GC, 13 on NQ
      over 30 days. The ES and GC signature is unambiguous (every
      same-scan pair inside the radius, zero contamination); NQ's is
      not clean and its 11t should be re-read once the soak adds days.
      NO Dnnn ALLOCATED YET, on purpose: the number ships as config and
      may move when the soak adds data, so it gets its row when it
      ships rather than now. Recorded here so it is not re-derived.
  - ✅ CLOSED. This read "the scope review's `Unasked` axis was never
    swept (truncated), its silence is not coverage; re-dispatch
    trace-to-request for that axis alone." It WAS re-dispatched and it
    returned: docs/absorption-sweep-scope-review-unasked.md, committed
    at 13633981. Verdict Unasked 0, and that zero is a verified real
    zero rather than another truncation. Missing came back 4 (M2 to
    M5), all four since closed.
  - Why refill_ratio is NULL in 63-74% of HELD emissions. Cause found (the
    _retry_anchor `is None` checks were dead code against a book that
    returns 0), fix shipped in e805452c, and the HELD gate's pass-on-None
    was deliberately left alone so the two are separable. The residual
    rate is now DE-25 and needs the soak, so this is no longer open here.
  - ESCALATED, not in this sprint: does this channel carry information at all,
    and under what conditioning? P0.1 says no unconditional directional edge at
    any horizon on any product. Needs its own measurement design (conditional
    on level/regime, MFE/MAE rather than close-to-close, level-relative
    outcomes). Filed as a research item; do NOT fold into this fix sprint.
```

**Problem (measured, 2026-08-25; full audit `docs/absorption-sweep-audit-2026-08-25.md`):**
ES sweeps are 19% one-sided (median volume-delta ratio 0.10)—mostly ambient churn labelled
as sweeps. Break bands sit inside sub-minute noise on all three products (bands 3/5/12 ticks
vs median 1-min ranges 8/22/50), so BROKEN is the default outcome by construction. The RATIO
path emitted twice in 10 days. The adaptive trigger floor barely engages. 23-34% of ES/NQ
sweeps arrive within 5s of the prior one. `_eval_sweep` (mech directive) and the AI context
consume all of it unfiltered.

**Completion criteria (binary, checked in Phase 4). Criterion 2 was REPLACED after P0.1;
the original forward-return yardstick is unfalsifiable at available power.**
1. Post-fix sweeps are 100% one-sided on every product (gate property, not a statistic).
2. **(replaces the forward-return yardstick) Label truth:** every post-fix SWEEP has
   `|displacement_ticks| > break_band` with `break_band` at the P0.2-derived value, and
   every post-fix HELD has `|displacement_ticks| <= hold_band` at p25 of ambient. That is,
   each emitted label is a statement that ambient tape does not make on its own. Checked
   by re-running audit Probe 2 against the new band constants.
3. No product's sweep channel goes fully dark for 3 consecutive RTH days (bands not
   over-widened; rollback knob below).
4. `python -m pytest tests -q` and `python -m ruff check --no-cache src scripts tests` green;
   every behaviour change red-first-committed and mutation-checked per `pin-the-defect`.

**Blast radius / process constraints:**
- Detection semantics on the live emission path -> per-phase review (`opus-phase-reviewer`),
  final council (`opus-reviewer`) at close.
- `config/templates/*.yaml` is the live bind mount: an Edit is inside the running containers
  instantly, cached until each process restarts. Run the mount ordering check (does the
  CURRENTLY DEPLOYED image work against the new file) before any template edit. Values-only
  edits to existing keys are safe; new keys must exist in the deployed dataclass first, so
  Phase 3 lands AFTER the Phase 1-2 image deploys, or in the same deploy.
- Code changes need an image rebuild + `scripts/deploy.ps1` (mine to run; classifier refusal
  is retryable, record attempt count). No schema change, no migration.
- Two sessions, one tree: commit path-scoped (`git commit -- <paths>`), red test committed
  alone first.

---

## Phase 0: calibration measurements (no code changes)

### P0.1 Forward-return validation per event class

For each emitted event of the last 10 days, the signed forward displacement in the event's
direction at +1m / +5m / +15m, per product and class (sweep one_sided true/false, HELD,
REJECTED). BUY events score `close(t+k) - close(t)`, SELL events the negation, in ticks.

```sql
WITH ev AS (
  SELECT left(instrument,2) AS prod, "timestamp" AS ts, side,
         CASE WHEN one_sided THEN 'sweep_1s' ELSE 'sweep_mixed' END AS cls
  FROM public.sweep_events WHERE "timestamp" > now() - interval '10 days'
  UNION ALL
  SELECT left(instrument,2), "timestamp", side, outcome
  FROM public.absorption_events WHERE "timestamp" > now() - interval '10 days'
), scored AS (
  SELECT ev.prod, ev.cls, k.mins,
    (CASE WHEN ev.side='BUY' THEN 1 ELSE -1 END)
      * (b2.close - b1.close)
      / CASE WHEN ev.prod='GC' THEN 0.10 ELSE 0.25 END AS fwd_ticks
  FROM ev
  CROSS JOIN (VALUES (1),(5),(15)) AS k(mins)
  JOIN public.minute_bars b1
    ON left(b1.instrument,2)=ev.prod AND b1."timestamp"=date_trunc('minute', ev.ts)
  JOIN public.minute_bars b2
    ON left(b2.instrument,2)=ev.prod
   AND b2."timestamp"=date_trunc('minute', ev.ts) + make_interval(mins => k.mins)
)
SELECT prod, cls, mins, count(*) AS n,
  round(avg(fwd_ticks)::numeric,2) AS mean_fwd_t,
  percentile_cont(0.5) WITHIN GROUP (ORDER BY fwd_ticks) AS med_fwd_t,
  round(avg(CASE WHEN fwd_ticks > 0 THEN 1 ELSE 0 END)::numeric,2) AS pct_continuation
FROM scored GROUP BY 1,2,3 ORDER BY 1,2,3;
```

Predictions (stated before running): ES `sweep_mixed` mean ~0 with continuation ~0.50 at
every horizon; GC `sweep_1s` positive continuation. For HELD/REJECTED the trade-relevant
reading is the REVERSAL rate (an absorption HELD predicts the aggressor fails), so
`pct_continuation` well below 0.50 is the "signal" outcome for those classes.

Consumed by: DECIDED item on mixed-flow emission (confirm/refute), 2e's disposition of
REJECTED, and completion criterion 2's yardstick. Caveats: minute-close granularity, event
timestamps cluster (bursts share forward windows—effective n is below the row count), and
`minute_bars` mixes live and history sources (fine: OHLC provenance does not matter here).

**P0.1 results (run on the FULL 2.5-month history, 2026-06-08..2026-08-25, not the
10-day window the plan first specified—the tables hold 1,742 sweeps and 1,292
absorptions, ~4x the 10-day sample, so the deeper window was taken for power):**

`z_vs_coinflip` is the continuation rate against a 0.5 null. 24 cells tested.

| prod | class | n (5m) | pct_cont 5m | z 5m | pct_cont 15m | z 15m |
|---|---|---|---|---|---|---|
| ES | sweep_1s | 109 | 0.440 | -1.25 | 0.389 | **-2.31** |
| ES | sweep_mixed | 384 | 0.443 | **-2.25** | 0.459 | -1.59 |
| ES | HELD | 246 | 0.439 | -1.91 | 0.466 | -1.01 |
| ES | REJECTED | 71 | 0.437 | -1.07 | 0.586 | 1.43 |
| GC | sweep_1s | 792 | 0.472 | -1.56 | 0.494 | -0.32 |
| GC | sweep_mixed | 78 | 0.487 | -0.23 | 0.500 | 0.00 |
| GC | HELD | 239 | 0.485 | -0.45 | 0.438 | -1.89 |
| GC | REJECTED | 495 | 0.491 | -0.40 | 0.521 | 0.95 |
| NQ | sweep_1s | 250 | 0.548 | 1.52 | 0.492 | -0.25 |
| NQ | sweep_mixed | 126 | 0.532 | 0.71 | 0.492 | -0.18 |
| NQ | HELD | 87 | 0.517 | 0.32 | 0.500 | 0.00 |
| NQ | REJECTED | 145 | 0.483 | -0.42 | 0.444 | -1.33 |

**Reading. My prediction is REFUTED and so is the audit's framing.** I predicted GC
one-sided sweeps would show continuation; at n=792—the largest sample in the table
and the class with the best flow character—they read 0.472 / 0.494, flat. Across 24
cells only two exceed |z|=1.96, which is what 24 tests produce by chance (expected
~1.2); the Bonferroni threshold is |z|>2.87 and nothing approaches it. Events also
cluster in bursts, so effective n is below row n and the true z's are smaller still.
**No event class, on any product, at either horizon, shows forward directional edge
distinguishable from a coin flip.**

**What this does and does not license.** It does NOT license "the events are
worthless": close-to-close return at a fixed horizon is a crude instrument, and these
events are context fed to specialists alongside other dimensions, not standalone entry
signals. An absorption HELD asserts something about a LEVEL, not about the next five
minutes' close. What it does license is dropping criterion 2—a yardstick that cannot
discriminate cannot certify a fix—and it strengthens the label-truth rationale: you
cannot detect conditional information inside a class that is 81% mislabeled, so making
the labels true is a precondition for ever answering the question properly. The
question itself is escalated in OPEN above, not answered here.

**Caveats:** minute-close granularity; burst clustering deflates effective n; the
window spans config changes (ES/NQ band and trigger values were tuned inside it), so
the emitted population is not stationary; `minute_bars` mixes live and history sources,
which is immaterial for close-to-close.

### P0.2 Ambient 45s displacement distribution -> band values

The detector breaks on peak mid excursion from anchor within a 45s window; `minute_bars`
high-low on active minutes is the closest stored analog for peak, |close-open| for final.
Active minutes only, because candidates open where volume clusters:

```sql
WITH act AS (
  SELECT left(instrument,2) AS prod,
    (high-low)/CASE WHEN left(instrument,2)='GC' THEN 0.10 ELSE 0.25 END AS peak_t,
    abs(close-open)/CASE WHEN left(instrument,2)='GC' THEN 0.10 ELSE 0.25 END AS final_t,
    volume,
    percentile_cont(0.5) WITHIN GROUP (ORDER BY volume)
      OVER (PARTITION BY left(instrument,2)) AS med_vol  -- if unsupported, two-step CTE
  FROM public.minute_bars
  WHERE "timestamp" > now() - interval '14 days'
    AND ("timestamp" AT TIME ZONE 'America/New_York')::time BETWEEN '09:30' AND '16:00'
)
SELECT prod,
  percentile_cont(0.75) WITHIN GROUP (ORDER BY peak_t)  AS p75_peak,
  percentile_cont(0.90) WITHIN GROUP (ORDER BY peak_t)  AS p90_peak,
  percentile_cont(0.75) WITHIN GROUP (ORDER BY final_t) AS p75_final,
  percentile_cont(0.90) WITHIN GROUP (ORDER BY final_t) AS p90_final
FROM act WHERE volume >= med_vol GROUP BY prod;
```

Band rule (the knob, proposed): `break_band_ticks = p90_peak` on active minutes (ordinary
vibration crosses it ~10% of windows, so a break is a statement), `hold_band_ticks =
p75_final` capped below break. Round to whole ticks. Note 1-min slightly overstates a 45s
window (~sqrt(45/60) = 0.87 scaling if it matters); apply the scaling, note it in the
derivation comment. Rough expectation: GC break moves 5t -> ~30t, ES 3t -> ~10t, NQ 12t ->
~60t—an order-of-magnitude regime change in what "BROKEN" means, which is the point.

**TWO CORRECTIONS were made to the above rule during Phase 0. Both are recorded rather
than silently applied, because each would have shipped a wrong band.**

**Correction 1—the statistic was wrong for `hold`.** The rule said `hold = p75_final`.
That is backwards. A HELD absorption claims price did NOT move despite aggressive flow,
so the evidence is final displacement in the LOW tail of ambient: at p75, three quarters
of ordinary active minutes end within the band and "held" becomes the common case,
meaning nothing. `hold` must be a LOW percentile. Taken at **p25**. `break` stays a high
percentile (p90) for the symmetric reason: crossing it should be unusual.

**Correction 2—the measured quantity was wrong for `break`.** The first P0.2 run used
`high - low`, a RANGE. The detector measures peak `|mid - anchor_mid|`, an excursion from
a fixed start, which for a 1-minute bar is exactly `greatest(high - open, open - low)`.
Range overstates one-sided excursion, so the first run's p90 figures
(ES 18 / GC 52 / NQ 137.6) are discarded. Re-measured with the correct expression; no
fudge factor is needed.

⚠️ **This paragraph said "by roughly 2x" and that figure was wrong; corrected 2026-08-25
after measuring it.** On the same 14 days of RTH minutes the ratio of range to excursion is
**1.17 (ES) / 1.27 (GC) / 1.29 (NQ)**, not 2. The 2x came from a theoretical expectation and
was never measured against this tape. **It changed no band**, because the bands were computed
from the excursion expression directly rather than by deflating a range, so the discard above
stands on the statistic being wrong rather than on its magnitude. Full measurement, including
why active-minute excursion coincidentally reads the same as all-minute range, is ledger 8.18.

**P0.2 results (14 days, RTH, active minutes = volume at or above the product's own
median minute volume; n ~1,960 per product):**

| prod | p50 exc | p75 exc | p90 exc | **break** (p90 x 0.87) | p10 fin | p25 fin | **hold** (p25 x 0.87) |
|---|---|---|---|---|---|---|---|
| ES | 8 | 11 | 15 | **13** (from 3) | 1.0 | 2.0 | **2** (from 2) |
| GC | 23 | 33 | 46 | **40** (from 5) | 2.0 | 7.0 | **6** (from 3) |
| NQ | 52 | 76 | 109 | **95** (from 12) | 6.0 | 15.0 | **13** (from 8) |

**Reading. The hold bands were roughly right all along; the break bands are wrong by 4x
to 8x.** ES hold lands exactly on its current 2, GC 3 -> 6, NQ 8 -> 13. But break moves
ES 3 -> 13, GC 5 -> 40, NQ 12 -> 95. That asymmetry has a clean explanation: both bands
were derived from ATR fractions, which happens to approximate the low tail of final
displacement (so `hold` survived) but is the wrong statistic entirely for the high tail
of excursion (so `break` did not). The audit's "bands sit inside the noise" finding is
confirmed and is specifically a BREAK-band defect.

**Second-order consequence, and it is the one to watch in Phase 4.** Widening `break`
makes HELD *more* reachable, not less: HELD requires `peak <= break_band`, and transient
wobble that currently disqualifies a hold (and manufactures a sweep) will now be
tolerated. Combined with `hold` at p25 the mix should invert—materially more HELD,
materially fewer sweeps. That is the intended direction (a 6-tick wobble in a tape that
routinely excurses 23 ticks is not a break), but "sweeps collapse to near zero" is the
failure mode criterion 3 watches for.

---

## Phase 1: protect the mech path (`signals/bias_tracker.py`)

`_eval_sweep` additionally requires `sw.get("one_sided") is True`. Trigger tokens carry no
direction, so no side match is possible; one-sidedness is the available quality gate.

- Pre-step: verify `one_sided` survives the context adapter into `ctx['absorption_sweeps']`
  entries (producer `detector.get_recent_sweeps` includes it; confirm `registry.py:261` and
  the mech_inputs reconstruction pass it through—grep, then a test asserting the field is
  present in the dict the evaluator sees).
- Red first: a test where a mixed-flow sweep at the trigger price currently fires the
  trigger; commit red, then the filter, then mutate (drop the filter) and confirm the new
  test is the one that fails.
- Independent value: protects live signals even before the detector changes deploy.

## Phase 2: detector gates (`indicators/absorption/detector.py`)

Ordered within the phase; each item red-first, own commit pair.

- **2a One-sidedness gate on sweep emission.** In `_scan_impact` AND the `_finalize` safety
  net: a favourable break emits IMPACT only when the candidate meets
  `min_one_sided_ratio`; an adverse mixed break emits nothing—fizzle with new counted
  reason `"mixed-break"` in `_record_fizzle` (observability for what used to be the legacy
  branch). Favourable MIXED break likewise emits nothing (same reason). REJECTED unchanged
  (already one-sided-gated). Contingent on P0.1 not refuting the DECIDED item.
- **2b Tick-band cooldown.** On emission, cool every level within `hold_band_ticks` of the
  emitted level (no new config field: the hold band is already "same level" distance).
  Implementation: keep `_cooldowns` per level but write the band's levels, or store
  (price, until) spans and test membership—pick whichever stays simplest under test.
- **2c Volume-history hygiene.** Append stale-accumulator and retired-window totals only
  when `total >= 0.10 * trigger_volume` (manual floor, not effective). Promoted-candidate
  totals keep appending unconditionally (they inform the mean without the selection-bias
  ratchet that candidate-only history would cause). The 0.10 is a judgement knob—flag it
  to the phase reviewer.
- **2d RATIO path: keep, unchanged.** Currently dead because hold-to-break is 1-2 ticks and
  IMPACT preempts. Phase 3's wider bands open a real (hold, break] window in which
  `_check_ratio_exit` can finally speak. Re-measure in Phase 4; delete then if still <1% of
  emissions, as its own decision row.
- **2e Refill NULL diagnosis (mini-diagnose, Phase 1 probe before any theory).** Probe: in a
  replay or synthetic run, log `[DBG-rf25]` at anchor capture and finalize with the
  `get_level_volume` inputs/outputs; count NULL causes (level outside tracked book depth vs
  book not ready vs price no longer in book). Then decide: if NULLs are structural (depth
  window), keep pass-by-default but it is now measured; if they are a fixable read, fix it.
  Remove the tagged logs before close.

## Phase 3: band recalibration (`config/templates/*.yaml`, live bind mount)

- Apply P0.2-derived `break_band_ticks` / `hold_band_ticks` to `es-draft.yaml` and
  `nq-draft.yaml` (keys exist); ADD both keys to `gc-default.yaml` (currently code defaults
  5/3). Derivation comment on each line in the template's existing `[basis; label]` style,
  citing P0.2 and this plan.
- `tests/fixtures/golden_config_gc.json` pins gc-default: update the fixture in the same
  commit (this is the fixture doing its job, not a test being silenced).
- Ordering check before the Edit: keys already read by the deployed image's dataclass, so a
  values-only change is restart-safe for ES/NQ; the GC key ADDITION is also safe (loader
  reads known dataclass fields; unknown-key behaviour already tolerated by the profile
  loader—verify with one grep before editing, and run the mount inspect command).
- Timing: edit templates immediately before the Phase 2 deploy so one restart picks up code
  and bands together; live processes keep old values until that restart (expected, say so
  in the deploy note).

## Phase 4: deploy, soak, verify

- Deploy via `scripts/deploy.ps1` (record attempt count if refused). Confirm which side of
  the rebuild we are on: `docker image inspect booksmart-booksmart --format '{{.Created}}'`.
- Soak 3-5 RTH days, then re-run audit Probe 2 (quality stats) and P0.1 (same SQL, post-fix
  window) against the four completion criteria.
- Rollback knob: if a product's sweep channel is dark 3 consecutive RTH days, drop that
  product's band percentile p90 -> p80 (template edit, live on next restart)—one knob, not
  a redesign.
- Close: `trace-to-request`, council review (`opus-reviewer`, high blast radius close),
  `Dnnn` rows for the calls taken (mixed-flow drop, band rule + percentile, 2c knob, RATIO
  disposition), ledger entry if P0.1 yields a market fact (it will: continuation rates per
  event class are tape doctrine).
