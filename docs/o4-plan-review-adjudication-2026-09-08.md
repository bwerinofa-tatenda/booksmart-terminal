# O4 re-emission split plan - council adjudication

Adjudicating two blind plan-review legs against `tasks/o4-reemission-split-plan.md` at `fc68947d`.

- Codex `gpt-6-astra` at xhigh: `docs/o4-plan-review-codex-2026-09-08.md`, committed `3d4d6e90`.
  Verdict REJECT, 5 blockers, 7 majors, 2 minors.
- Fable 5.1 at xhigh: `docs/o4-plan-review-fable-2026-09-08.md`, committed `18b1a76c`.
  Verdict REJECT, 2 blockers, 5 majors, 7 minors.

Both legs got the same brief and neither read the other. The Fable leg confirms in its own report
that it did not open the Codex file. The Codex leg finished before the Fable leg was dispatched, so
it could not have seen anything.

**Adjudicated verdict: REJECT, and the plan needs one revision pass before an implementer touches
it. The architecture survives; the premises, one constant and the test plan do not.**

## 1. Agreed, and independently confirmed by me at the line

These two are found by both legs and verified by me before either report was adjudicated. They are
not in dispute.

| | Finding | Codex | Fable | My check |
|---|---|---|---|---|
| **A1** | The dashboard receives a withheld signal. The wire event is `SIGNAL_CREATED`, not `SignalGenerated`; `frontend/src/features/intel/useSignalFeed.ts:121` subscribes and `frontend/src/services/ws/topics.ts:27` puts it in the base topic set for every route. P16 is false, and O4-11 and P57 rest on it. | B1 | B1 | Confirmed |
| **A2** | The plan contradicts itself. T5 asserts `orchestrator.py` contains the substring `reemission` nowhere; step 3 requires `reemission_suppressed` at three publish sites in that file. No implementation satisfies both. | B5 | B2 | Confirmed |

**A1's second half comes from Fable alone and makes it worse than I had it.** The pool path is also
unmarked: `normalize_signal_full` and `normalize_signal_summary` build the wire object from a fixed
key list plus `_PASSTHROUGH_KEYS` (`serializers.py:386-396`), which does not carry the `reemission_*`
keys. So O4-5's "readable by the dashboard pool" and O4-6's "appears in the dashboard pool marked"
are both false at the point the trader reads, not just the live frame.

⚠️ **CORRECTION, 2026-09-08, and the wrong sentence is left standing above so the error is legible.
`normalize_signal_summary` reads `_PASSTHROUGH_KEYS` nowhere.** The rev 2 planner caught it and I
confirmed it at the line. `normalize_signal_full` does apply the tuple (`serializers.py:555-557`),
and so does `serialize_signal_generated` (`:429-431`), but `normalize_signal_summary`
(`:561-577`) builds a fixed six-key dict and hand-adds exactly one passthrough,
`if "episode_emission" in payload:` at `:575-576`. Fable's B1 states the same thing I did, so this
corrects both of us.

**It changes the fix, not the finding.** Adding the `reemission_*` keys to the tuple marks the live
`SIGNAL_CREATED` frame and the detail path, and does **not** reach the summary list; a list-level
marker needs its own hand-added branch beside `episode_emission`. A1's conclusion that the pool is
unmarked today still holds. Carried into the plan as premises P36 to P40.

## 2. Disagreement, resolved: O4-3 and the agreement probe

**This is the one the council was worth running for, and it goes against the leg I had backed.**

Codex B3 attacks the probe behind O4-3's "0 straddlers". It is right about the query. I read
`agree.sql` myself and confirmed the defect: line 10 attaches the directive at `s.pts`, and then both
line 22 and line 24 subtract that same `script.run_start`, so the column labelled as the old script's
classification is not the old script's classification. That query cannot detect a flip landing
between `pts` and `generated_at`, which is the only straddler worth counting. Codex's synthetic
counterexample is valid arithmetic.

**Codex's conclusion does not follow, because the Fable leg measured the thing properly and
independently.** Fable did not use the plan's scratchpad SQL at all. Its N3 says so in terms, and it
re-derived all five affected premises with its own queries. Probe D is exactly the measurement Codex
demanded:

- Attaching on `payload->>'timestamp'` versus `signals.generated_at` moves `run_start` on **0 of 179
  rows**.
- **0 rows** have a directive row inside their save gap, and the maximum save gap is **25.448 s**.

The second number is the mechanism, not just the count: a straddler requires a directive flip landing
inside the save gap, and that gap is bounded at about 25 seconds against a directive cadence of
roughly seventeen writes per instrument per day.

**Adjudication.** O4-3's verdict of *acceptable, not a blocker* **stands**, on Fable's evidence rather
than on the plan's. Codex B3 is downgraded from blocker to a **documentation defect**: the plan cites
the wrong query for a true claim. The revision replaces the `agree.sql` citation with Fable's probe B
and probe D, and per Fable N3 the SQL moves out of a session scratchpad into `scripts/sql/` where a
reader can re-run it.

⚠️ **I reported B3 to the operator as undermining the plan's foundation and as evidence that the
measured edge might not transfer. That was wrong, and the error is mine rather than the leg's.** I
verified the criticism of `agree.sql`, which was sound, and then carried it to a conclusion about the
world that a second measurement refutes. **Confirming that an instrument is broken is not the same as
confirming that the quantity it measured is unknown**, and the distinction is exactly the one this
repo's own rule about absences already draws. The correct reading of Codex B3 was always the narrow
one: this query cannot see it, so measure it another way. Fable did.

## 3. Disagreement, resolved: fail-open

Codex M3 recommends failing **closed** on the delivery leg when classification is unavailable, on the
argument that unknown signals include the negative-edge cohort O4 exists to withhold.

Fable M5 argues fail-**open** is right and supplies a reason the plan itself does not carry: under a
real store outage `save_signal` returns 0 silently (`repository.py:41-67`, `if not bd_ready(): return
0`), so a fail-closed rule produces a signal that is neither sent nor persisted. That is the
unscorable state the entire plan is built to avoid, and it is strictly worse than delivering at the
pre-rule baseline mix.

**Adjudication: fail-open stands, Fable's reasoning is adopted, and Codex's real point survives
inside it.** Codex M3's second half is not about direction at all and both legs reach it
independently: a fail-open whose audit record depends on the same store that failed cannot certify
itself. Fable M5 names the harder version, which is a **structural** fail-open rather than an outage.
An instrument-string mismatch, a `bd_ready()` false for the life of a process, or a renamed column
classifies **every** signal `unknown`, delivers everything, logs one warning per emission, and passes
step 12's criterion vacuously. The rule would then have never been on, and the first instrument that
notices is the weekly review a week later.

**Required:** step 12 gains an `unknown`-count criterion and a log grep, per Fable M5.

## 4. Findings only one leg had, both adopted

**Fable M1, and this is the most actionable finding in either report.** Measured: the largest `first`
row sits at **602.403 s** and the smallest `repeat` row at **792.286 s**, with an empty band between
them. So `603.0` carries **0.6 seconds of margin**, and it is not a measured property of the data at
all: it is `ROUND(x/60, 1) <= 10.0` re-expressed, which puts the cut at 10.05 minutes by rounding
accident. Every bound in (602.4, 792.3) selects exactly the same 71 rows.

The failure mode is the dangerous kind. About one second of added latency moves the modal rows across
the bound, the rule silently stops withholding, and **rule and SQL fail together**, so the re-check
reports zero disagreements, every test stays green, and step 12's criterion passes vacuously because
there are no `first` rows left to check. The plan's own P34 already shows a directive-to-snapshot gap
ranging to 17.67 s.

Adopted, including Fable's fix: move the bound deliberately into the empty gap (660 s reproduces
D517's 71 rows exactly, so it changes nothing that was measured), and add a cohort-share check to
step 13 so a collapse surfaces in days.

**Fable M2.** `_signal_update_broadcast_suppressed` (`main.py:822-832`) returns `False` first when
`broadcast_low` is set, and `AI_BROADCAST_LOW_SIGNALS=true` on all three product containers,
verified by `docker inspect`. Every existing arm in `tests/test_broadcast_gates.py` passes
`broadcast_low=False`. So an implementation that appends the `delivery_suppressed` check after the
existing early return passes every test, kills the M11 mutant, and **is inert in production**.
Lifecycle pings for withheld signals reach the thread with a green suite. Adopted; T4 must arrange the
production value.

**Codex M4.** The weekly check's `signal_directive_lag.sql` uses an inner `JOIN LATERAL` and an inner
runs join, so an emitted mech row with no qualifying directive, which is exactly the `unknown` case,
vanishes from the audit output. Adopted, and it compounds Fable M5: the two together mean a
structural fail-open is invisible to both the deploy check and the weekly review.

**Codex M5 and Fable N1** reach the same defect in mutant M1 from different directions: the mutant is
killed, but not through the `MECH_POSITION_OPEN` seam that success criterion 2 names. Adopted in
Fable's form, which is the more precise fix.

## 5. Where a leg was wrong

- **Codex B3's conclusion.** Section 2. The criticism of the query is correct; the inference that the
  divergence is unmeasured is refuted by an independent measurement.
- **Codex M1's framing of the read cost, and my own report of it to the operator.** Codex is right
  that P38 was measured on `'GC'`, a literal matching zero rows. Fable re-ran it on the real
  `'GCZ6:COMEX'`: **2.586 ms execution, 0.283 ms planning, warm**. The cold figure of about 19 ms is
  also real. Both are real and the plan should carry both; the no-index decision holds at either.
  Fable N2 adds that the table is not a hypertable and grows about 50 rows per instrument-day, so the
  scan grows about sevenfold in a year and is still tens of milliseconds once per 600 s. **I told the
  operator the plan left these two figures unreconciled. It does reconcile them, at Working notes
  `:734-743`.**
- **Codex's premise-table audit is the stronger of the two** and is adopted wholesale (its B4), with
  Fable N3, N4, N5 and N6 folded in as specific rows. Fable N5 is worth naming because it corrects a
  premise in the plan's favour: the largest same-instrument directive gap since 08-14 is about 3.33
  days and there are none over 7 days, so P56's rejection reason should cite the measured gap rather
  than assert a hazard the data does not show. The decision it supports is still right.

## 6. What the revision must do

Ordered by what blocks an implementer.

1. Rewrite P16 from the measured truth and re-derive P57, O4-6 and O4-11's WebSocket bullet (A1).
2. Narrow T5 to the rule's symbols so step 3 can pass its own gate (A2).
3. Add the `reemission_*` keys to `_PASSTHROUGH_KEYS` so the pool is genuinely marked, with the
   key-dropped mutant (Fable B1 fix 2).
4. Decide the bound: 660 s inside the measured empty gap, or 603.0 with the 0.6 s margin argued
   (Fable M1).
5. Replace the `agree.sql` citations with the independent probes, and move the SQL to `scripts/sql/`
   (section 2, Fable N3).
6. Step 12 gains the `unknown` criterion and the log grep; the weekly SQL moves to left joins
   (Fable M5, Codex M4).
7. T4 arranges `broadcast_low=True`; T1 and T3 insert directive rows directly rather than through the
   real store; sizes are declared honestly, since anything touching `bd_session` or the wall clock is
   not small (Fable M2, M3, Codex N1).
8. Rebuild the premises table one claim to a row, splitting every inference off its measurement, with
   commands rather than document citations (Codex B4, Fable N4).
9. Move the O4-7 operator checkpoint ahead of step 2, or split O4-7 into its own red/green pair after
   it (Fable M4).
10. Step 1's prefactor verify names a check that can actually see the move, since the loop is
    instantiated in no test and a green suite is equal evidence for a broken prefactor and a good one
    (Fable N7).

## 7. Operator decisions, and there are now three

None of these are mine. All produce text a human reads.

1. **O4-8.** Is the trader told anything about a withheld signal? Three options in the plan, no copy
   written.
2. **O4-7.** Do lifecycle pings still fire for a withheld signal? Both legs found plumbing defects
   around it that need fixing whichever way this goes: Codex B2's race, where an event can capture
   "not suppressed" before the classifier has run, and Fable M2's inert-in-production ordering.
3. **New, from A1.** If the dashboard keeps showing these signals, "withheld" means "not on Telegram"
   only. Either the live frame is closed too, or that is a deliberate scope exemption that gets
   recorded. Fable recommends accepting the live card and putting the question in OPEN; I agree, on
   the grounds that the alternatives are either moving classification into the region O4-1
   deliberately keeps clear, or building a frontend feature. What is not acceptable is the current
   text, which records the path as closed.

## 8. Process notes worth keeping

- **The Codex leg exited 1 with "Turn failed" and a complete report**, having hit an OpenAI usage
  limit after `Applying 1 file change(s)` landed. Judging it by the file rather than by stdout is
  what saved a full review; the quota it would have needed for a re-run was gone.
- **The Fable leg's Bash tool was dead on both halves of the D484 preflight** and it routed everything
  through PowerShell on its own and said so. That is the standing mitigation firing unprompted for
  the second recorded time, and the first where both halves failed together.
- **Both legs independently found A1 and A2**, which is the strongest available evidence that they
  are real, and neither is a finding I would have reached alone: I had cleared the WebSocket path
  myself off a grep for the wrong name.
