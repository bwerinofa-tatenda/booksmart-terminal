# Episode instrumentation EI-5 - council leg B (trace-to-request + deploy readiness)

```
STATUS: complete
LAST UPDATED: all four axes closed; full pytest 7266 passed / 27 skipped exit 0; ruff --no-cache
              clean; running image probed from inside the container
TOOLS: Bash is a SILENT NO-OP on this host - two probes returned no output and created no file;
       PowerShell Test-Path returned False for both. Every command below ran through the
       PowerShell tool, so an empty return was never read as a pass. Files read with Read/Grep.
       Nothing here is analytic-only: each finding names the command or file that produced it.
LEGS: leg B (this file) = trace-to-request + deploy readiness. Leg A ran concurrently on the
      defect axis; I did not read it and this file is one leg's blind output by construction.
      The dispatching session merges into
      docs/episode-instrumentation-ei5-council-2026-09-01.md.
CONFIRMED: B-M1 B-M2 B-M3 | B-m1 B-m2 B-m3 B-m4 | B-D1 | B-DR1 B-DR2 B-DR3
REFUTED:   R1 R2 R3 R4 R5 R6 (listed in full below with the evidence that killed each)
OUTSTANDING: nothing.
```

**VERDICT: NEEDS-FIXES.**

Cull: 16 raw candidates -> 11 verified, 6 refuted (one candidate split into a verified half and a
refuted half). Three majors, three deploy-readiness majors, five minors.

**None of the majors is a defect in the code under review.** The five deployable commits are sound on
my axis and the suite and linter are green. Every major is something the request asked for that this
range does not deliver, or a property of the deploy window that the plan does not describe. That
distinction matters here because the batch deploys once: a defect can be fixed in the next window
and these cannot.

**The single most important thing in this report is B-DR3, and it is not in the range.** Measured
inside the running container: the deployed image has no `fan_out`, so episode emissions are
currently saved to the database and **delivered nowhere**. This deploy is the moment they first
reach a trader's phone, and step 9 multiplies their rate in the same window. That reframes B-M3 from
a documentation gap into the one item that genuinely cannot be deferred.

---

## Toolset preflight

| Probe | Command | Result |
|---|---|---|
| 1 | Bash `echo probe-legB-7f3a > /tmp/legB.txt; echo "wrote"` | no output at all |
| 2 | PowerShell `Test-Path /tmp/legB.txt` / `C:\tmp\legB.txt` | `False`, `False` |
| 3 | Bash `echo probe2 > <scratchpad>/legB2.txt; pwd; whoami` | no output at all |
| 4 | PowerShell `git log --oneline 8daf94d9~1..adf4efaa` | 18 commits returned |

Bash accepts calls and executes nothing - the fifth-member blocked-probe class in AGENTS.md,
measured again today. Everything below ran through PowerShell, which is why `ruff` returning
`All checks passed!` is a real pass and not the empty return a dead shell produces.

---

## MISSING

### B-M1 (MAJOR) - `observed` is captured on 2 of 5 detectors, the plan's fallback deliverable was not written either, and the uninstrumented majority is 69% of the tape

`tasks/episode-instrumentation-2026-09-01.md:691` (@ `adf4efaa`), EI-5a committed scope:

> The other three detectors only where the restated criterion is satisfiable; **where it is not,
> note it in this file and leave the detector alone.**

Two things were owed - the capture where satisfiable, or a written note where not. Neither was
delivered for the other three.

- Captured: `src/booksmart/episodes/detectors/break_accept.py:149`,
  `src/booksmart/episodes/detectors/stop_run_reclaim.py:194`.
- Not captured: `loading.py` (both arms), `flow_absorption.py`, `level_resolution.py`.
- **No note exists.** `Select-String` over the plan and the work order for
  `flow_absorption|loading|level_resolution` returns four hits, all unrelated (a docstring cited as a
  defect class, the emission trigger list, `flow_absorption_events` in EI-4).

**Measured on production, 10 days of `public.pattern_episodes`:**

| detector | ES | GC | NQ | total | `observed` |
|---|---|---|---|---|---|
| `LOADING_AGGRESSIVE` | 683 | 93 | 177 | **953** | **no** |
| `BREAK_ACCEPT` | 148 | 191 | 159 | 498 | yes |
| `FLOW_ABSORPTION` | 18 | 77 | 25 | 120 | **no** |
| `LOADING_PASSIVE` | 24 | 30 | 20 | 74 | **no** |
| `STOP_RUN_RECLAIM` | 3 | 21 | 0 | 24 | yes |
| `LEVEL_RESOLUTION` | 9 | 1 | 3 | 13 | **no** |

**522 of 1,682 rows (31%) will carry `observed`; 1,160 (69%) will write `{}` from the deploy
onward.** The single largest producer is uninstrumented.

**And for that largest one the plan's own criterion is satisfiable with no hook widening.** The
criterion (plan `:684`) is "widening a detector hook to carry values already on the event that fires
it is in scope; adding new inputs to a detector is not". `loading.py:226` opens the candidate with
`priors={... "large_print_min_contracts": LARGE_PRINT_MIN_CONTRACTS ...}` while the actual print
`volume` is already a parameter of that same hook and in scope at the call site. That is the
identical shape as the one-liner already shipped at `stop_run_reclaim.py:194`.

**Why this is a deploy-once problem rather than a tidiness one.** `observed` starts accumulating at
the deploy. ES is 683 of 885 episodes `LOADING_AGGRESSIVE` (77%), and step 9 cuts ES's gate from
0.88 to 0.40, so post-deploy ES emissions will be driven overwhelmingly by the one detector whose
measurement is not recorded. Work-order row **W8** is gated on "`observed` has tape", and
`docs/emission-threshold-recommendation-2026-09-01.md:380-384` already says a conviction built from
one repeated evidence type is "a detector firing repeatedly, not a case" - which is the question W8
exists to answer. Discovering this at the 300-hour gate costs a second collection window.

**Recommendation.** Add `observed={"burst_print_contracts": volume}` at `loading.py:226` and the
equivalent at the passive arm, then check `flow_absorption` and `level_resolution` against the same
criterion and **write the note the plan promised for whichever fail it**. If the operator prefers not
to touch detectors this late, the note alone discharges the plan - but silence discharges nothing,
and a future reader cannot tell an omission from a decision.

### B-M2 (MAJOR) - completion criterion 7's post-deploy config read-back is on no list

`tasks/episode-instrumentation-2026-09-01.md:826-827`:

> the four section 9 values applied in their own commit, **with the running containers' resolved
> values read back after the deploy rather than assumed from the file**.

That read-back is a post-deploy action, so under the ruling it belongs on
`tasks/post-deploy-measurements-2026-09-01.md`. It is not there. **W1** checks rows landing and
`observed` populating; **W5** is the 300-hour re-fit. Neither reads back a resolved value.

This is the one check that catches the failure mode this repo's own architecture notes warn about:
`config/` is read once and cached per process, so a product whose container does not recreate
cleanly keeps `conviction_threshold: 0.88` and **stays dark** - the outcome the operator's standing
instruction ("I am not disarming nq, or any other product... live") forbids. Assuming from the file
is exactly what criterion 7 says not to do, and with the criterion unrouted that is the default.

**Recommendation.** Add a **W0** row ahead of W1, run within the first active hour:

```sql
SELECT instrument, min(threshold), max(threshold),
       min(decay_half_life_s), max(decay_half_life_s), count(*)
FROM public.ledger_gate_decisions
WHERE at > '<DEPLOY STAMP>' GROUP BY 1;
```

Expect ES 0.40, GC 0.36, NQ 0.32, and 3600 everywhere. This is a pleasing closure: the table EI-5b
ships is what turns the read-back into a single query rather than a log grep, so W0 costs nothing
and is strictly better evidence than reading the YAML back.

### B-M3 (MAJOR, and the sharpest item here) - the emission-message framing decision is routed nowhere, it is IMAGE-RESIDENT, and this deploy makes the message trader-visible for the first time

`docs/emission-threshold-recommendation-2026-09-01.md:485-488`, recommendation item 5:

> The framing question from 7.3 still stands and is still the operator's, and it now matters more
> rather than less: steps 1 and 2 take a message that names a direction from 11 a week to about 59,
> and section 4 says the direction is not supported by the score. **Going live is the ruling and it
> is not in question; what the message claims while it is live is the open decision.**

That decision appears in **no** plan step, **no** plan OPEN entry, and **no** work-order row. The
plan's "NOT owned" line (`:306`) disclaims "any change to what a human-facing emission says" and
routes it nowhere.

**Three facts make this un-deferrable rather than merely unrecorded.**

1. **The message text is image-resident.** `EpisodeEmission.reasoning`
   (`src/booksmart/signals/episode_emission.py:72-84`) composes the narrative and
   `telegram/formatters.py:534-564` renders the header. Both are under `src/`, so changing the
   wording later needs **another deploy** - the one thing the governing ruling forbids.
2. **The work order's own rule already classifies it, in the operator's favour.** Its closing
   section says: "Anything that could have shipped in the batch. If it belongs in the image or the
   schema and it is not in the batch, that is a **miss to report, not a row to defer**." The message
   wording belongs in the image and is not in the batch. By the work order's own test it is a miss.
3. **B-DR3: the deploy is what makes the message visible at all.** Until now these emissions have
   been written to the database and sent nowhere.

It is correctly operator-owned - text a human reads is not the implementer's call - so the fix is
not to decide it here. The fix is that it must survive in the hand-off as *finished but unapplied*,
with §7.3's two options and the one-line tradeoff put in front of the operator **inside this
window**, rather than riding out inside a 496-line document the plan itself flags as already misread
once (`:224-225`).

---

## UNASKED-FOR

Nothing material crept in. Four notes, only one of which asks for a change.

### B-m1 (MINOR, no action) - `ledger_gate_decisions` ships four columns past the plan's spec

Plan `:707-714` specifies the DDL. The shipped table adds `confirmation_is_new`, `fresh_age_s` and
`freshness_window_s`, renames `half_life_s` to `decay_half_life_s` (matching `LedgerConfig`), and
promotes `reason` from nullable to `NOT NULL`. All defensible, and a deploy-once schema is the one
place an extra column is cheaper now than later. Recorded so a reader diffing plan against DDL knows
the divergence was checked. The `NOT NULL` promotion is safe - see R6.

### B-m2 (MINOR) - the review range is not a clean EI-5 range

`8daf94d9~1..adf4efaa` is 18 commits, of which 6 belong to another session's workstreams (five
`docs(cob)`, one `tasks(options)`). Verified by walking every commit for files under
`src/|alembic/|config/|skills/|scripts/|deploy/|Dockerfile|pyproject`: the deployable footprint is
exactly **5** commits - `4cae1ba8`, `c5b21979`, `003c746f`, `75a04787`, `adf4efaa`. Not scope creep
by this implementer. Recorded because a deploy manifest built off "the range" would misstate the
batch in both directions; see B-DR3 for the direction that actually matters.

### B-m3 (MINOR) - the plan's STATUS says "Nothing is pushed yet" and half the range is pushed

`tasks/episode-instrumentation-2026-09-01.md:78`. `origin/main` is at `97d8142e`, so EI-5a and EI-5b
(`4cae1ba8`, `c5b21979`, both migrations, the `observed` column and the gate-decisions table) are
**already on the remote**; only steps 6 and 7 plus the log commits are unpushed. A resume that trusts
that line will mis-plan its recovery, which is the one job the line has.

### B-m4 (MINOR) - work-order W7 item 1 is still written as an unresolved condition

`tasks/post-deploy-measurements-2026-09-01.md:107`: "`signal_code` collides across products.
**Fixed in this batch if its blast radius allowed**; otherwise key every query on (signal_code,
instrument)." ED-14 resolved that condition - it was **not** fixed, deliberately, and the readers
were scoped instead. A future session inherits the conditional and cannot tell which branch
happened, which defeats criterion 8's "the next session inherits a list rather than a memory".
Rewrite as the resolved fact plus the ED-14 pointer.

---

## DIFFERENT-READING

### B-D1 (MINOR, no action, but the operator should know) - `qualified_instrument` changes the Telegram header too, not only the stored label

The request is stated three times as being about the **stored** label and the joins it splits (plan
OPEN `:212-217`, criterion 7, EI-4 finding 4). `qualified_instrument()` is applied inside
`to_signal()` (`src/booksmart/signals/episode_emission.py:95`), and that payload is used for **both**
`save_signal(payload)` and `self._deliver(payload)` (`:294-295`, `:317`). So the trader's Telegram
header for an episode emission moves from `GCZ6` to `GCZ6:COMEX`
(`src/booksmart/telegram/formatters.py:534`, `:562`).

**I tried to refute this and it half-survives.** It is not a regression: `_resolve_instrument_label`
falls back to the active-instrument singleton, which returns the qualified form
(`src/booksmart/core/active_instrument.py:271`), and every non-episode signal row already carries the
qualified form. So the change makes the episode emission's header **consistent** with every other
signal rather than inconsistent. No action. Recorded because it is a change to human-facing text
that no request named, and B-M3 plus B-DR3 are about to put that text in front of a trader for the
first time.

### The step 7 / ED-14 move is legitimate and dropped nothing

The caller asked specifically whether ED-14's refutation quietly dropped something the plan asked
for. It did not, and I checked the two ways it could have.

- **The machine half is genuinely closed.** The user-reachable by-code lookup,
  `src/booksmart/signals/repository.py:339` `get_signal_by_code`, already carries `*product_scope(...)`
  at `:356` and says why in its own docstring. Its WebSocket caller at
  `src/booksmart/websocket/server.py:1476` passes no instrument, which under `product_scope`'s
  deliberate semantics means "the active product", not "unscoped"
  (`src/booksmart/signals/product_scope.py:36-38`). No by-code path spans products.
- **The wording half is routed**, via the plan's OPEN block `:238-244` and work-order W7 item 1 -
  subject only to B-m4's stale conditional.

ED-14's argument that a unique constraint cannot coexist with a per-product sequence is correct, and
its conclusion that the collision is a recorded decision rather than a defect holds.

---

## DEPLOY-READINESS

### B-DR3 (MAJOR) - the deploy is 35 commits, not 5, and it turns on trader-visible emission delivery for the first time

The council was scoped to 5 deployable commits. The deploy carries 35. Recomputed with the
Dockerfile-derived path list rather than a transcribed one, per AGENTS.md:

```
derived paths: alembic alembic.ini config Dockerfile pyproject.toml scripts skills src
image:  2026-08-27T22:24:48Z
commits a rebuild would ship: 35     (all commits since the image: 630)
```

**Measured from INSIDE the running container** rather than inferred from dates
(`docker compose -p booksmart exec -T booksmart python -c ...`):

| probe of `/app` in `booksmart-booksmart-1` | result |
|---|---|
| `fan_out` present in `main.py` | **False** |
| `deliver=fan_out` present in `main.py` | **False** |
| `qualified_instrument` on `signals.episode_emission` | **False** |
| D457 coupling floor in `episodes.ledger` | **False** |

So `8b21ba2c feat(bias): send an emission to the board and to Telegram` (committed
2026-08-28 18:04, about 20 hours after the image was built) is **not deployed**. In production right
now `EpisodeEmissionService` is constructed with no `deliver`, so **episode emissions are persisted
to `booksmart_data.signals` and sent to neither Telegram nor the board.** The six emissions of
2026-08-28 reached the database and no human.

**The combined change to the live trading path in this one window is therefore three multiplicative
steps, not one:**

1. Emissions become deliverable at all - 0 to delivered (`8b21ba2c`).
2. The half-life change takes the platform from 14.5 to 39.1 emissions a week
   (`docs/emission-threshold-recommendation-2026-09-01.md:466`).
3. ES goes from effectively never (0.0/wk at 0.88 and 1800s) to 24.6/wk, taking the combined figure
   to about 59 (`:462-463`).

That is a step from **zero trader-visible episode signals to roughly 59 a week**, on a message whose
directional claim the same document's section 4 says the score does not support, and whose wording
is an unresolved operator decision that is image-resident. This is the mechanism behind B-M3 and it
is why I would not let B-M3 ride out.

**Nothing here argues against deploying.** Going live is the ruling and the ruling is right; the
running image is four days and 35 commits stale and every hour it runs is the contamination the
operator named. The recommendation is only that the operator sees the size of the behavioural step
in one line before it is taken, and settles the wording in the same window.

### B-DR1 (MAJOR) - "last and alone" is right about commit order and silent about the window that matters: `config/` is live at EDIT time, and the three products auto-restart

**Measured on the live host:**

| fact | value |
|---|---|
| running image `booksmart-booksmart` built | `2026-08-27T22:24:48Z` |
| GC / ES / NQ `RestartPolicy` | `unless-stopped` on all three |
| GC / NQ `RestartCount` | **1** each - auto-restart is demonstrated, not theoretical |
| `BookSmartDockerAutoHeal` scheduled task | `State: Ready`, repetition trigger enabled |
| live `alembic_version` | `0041` |
| `pattern_episodes.observed` / `ledger_gate_decisions` | both absent |

`config/` is a bind mount from this working tree, so a step 9 `Edit` is on the mount **the instant
the tool returns** - not at commit, not at push. From that instant until `deploy.ps1` recreates, any
crash-restart, watchdog action, or `wsl --shutdown` from the five-minutely autoheal task starts a
product process that reads ES at 0.40 and a 3600s half-life **against the shipped image**.

**What that would do, and it is not benign.** The shipped image was measured reaching 0.445/0.448
max conviction on ES, so ES would begin arming. Every resulting row is written with a **bare
instrument**, because `qualified_instrument()` lives in `003c746f`, which the probe above confirms is
absent from the running image. So the window enlarges precisely the defect set this batch exists to
close, with pre-deploy rows from the generating process the operator says contaminates the data.

**Yes, something in commits 1-7 needs to be live first: `003c746f`.** The gate-decisions table
(`c5b21979`) is desirable in the same window but is not load-bearing for this hazard.

**Recommendation - two shapes; I recommend (a) with both guards:**

- **(a) Edit step 9, then run `deploy.ps1` as the very next action.** Preserves the single process
  start the recommendation doc's own rule asks for (`:493-496`, "the values must be in place before,
  not after, the recreate they ride on"). Window = build + migrate duration. Guards: disable
  `BookSmartDockerAutoHeal` for the window and re-enable in a `finally` (the AGENTS.md precedent for
  touching that task), and record `RestartCount` and `StartedAt` for all three products before and
  after, so a restart that did land is identifiable rather than invisible. If one lands, its rows are
  the bare-instrument pre-stamp ones and are excludable.
- **(b) Deploy first, then edit step 9, then `docker compose -p booksmart restart booksmart
  booksmart-es booksmart-nq`.** Window = zero. Cost: one extra ledger-amnesia horizon (the ledger
  starts empty at every process start - plan M1/ED-10 - about 4.3h at 3600s). Still one deploy
  window, so it does not violate the ruling.

Do **not** solve this by taking `deploy.ps1` apart to inject between build and migrate; that ordering
is the script's own.

### B-DR2 (MAJOR) - step 9 is not a trailing item; without it the batch ships no behaviour change and ES stays dark

Worth stating plainly because the plan lists step 9 after the council, which reads as optional
polish. It is the half of the batch that delivers the operator's stated objective. If the deploy runs
and step 9 does not, the platform ships instrumentation and delivery wiring and no threshold change:
ES remains at 0.88, measured at **0.0/wk** at the shipped half-life and 4.5/wk even at 3600s
(`:463`), and the platform stays near 14.5 a week. Changing it afterwards is a second window, which
is the one thing the governing ruling forbids. **Step 9 must be inside this window.**

### B-DR4 (VERIFIED CLEAN) - the four `config/` commits inside the 35 are ALREADY IN FORCE; do not write them up as firing at the recreate

This is the exact error AGENTS.md records from the 2026-09-01 deploy manifest, so I measured it
rather than assumed it. Each product reads only its own template, so the comparison is per product:

| template | mtime | product | `StartedAt` | in force? |
|---|---|---|---|---|
| `gc-default.yaml` | `2026-08-28T09:09:41Z` | GC | `2026-08-31T07:20:54Z` | **yes** |
| `es-draft.yaml` | `2026-08-31T07:58:04Z` | ES | `2026-08-31T08:36:40Z` | **yes** |
| `nq-draft.yaml` | `2026-08-28T12:27:21Z` | NQ | `2026-08-31T07:20:55Z` | **yes** |

Every product started after its own template's last write, so `3f89faba`, `a9214d83`, `ec9481f5` and
`fef9060c` are all live now. The deploy does not introduce them, and the risk of the window must not
be written as though it does.

### B-DR5 (VERIFIED CLEAN) - all three templates boot under the new D457 validator, which is not in the running image

`f6b77ef3 fix(ledger): refuse an epsilon outrunning the fresh window` is in the 35 and the container
probe confirms it is absent from the running image. It validates at construction, so it fires at
**boot**: a template combination that fails it crash-loops all three products at the recreate, with a
watchdog in front. I loaded the three live templates through the real loader with the new code:

```
BOOTS gc-default: enabled=True thr=0.36 half_life=1800.0 eps=0.005 inv=0.5
BOOTS es-draft:   enabled=True thr=0.88 half_life=1800.0 eps=0.005 inv=0.5
BOOTS nq-draft:   enabled=True thr=0.32 half_life=1800.0 eps=0.005 inv=0.5
```

All three construct. No crash-loop risk from the current values.

### Step 9's values would actually construct - VERIFIED CLEAN, mechanically

Rather than trusting arithmetic on the D457 coupling floor:

```
OK   ES step9: half_life=3600.0 thr=0.4
OK   GC step9: half_life=3600.0 thr=0.36
OK   NQ step9: half_life=3600.0 thr=0.32
OK   ES thr-only, old half-life: half_life=1800.0 thr=0.4
invalidated_fraction floor at 1800.0s = 0.1414
invalidated_fraction floor at 3600.0s = 0.1189
```

All four construct, and the floor figures reproduce the work order's stated 0.141 / 0.119 to four
decimals, so W2's crash-loop trap is correctly numbered. Both keys step 9 needs are recognised
template fields (`src/booksmart/products/templates.py:243` `decay_half_life_s`, `:245`
`conviction_threshold`) and `src/booksmart/config.py:711-715` splats **every** dataclass field, so a
value set in a template is genuinely threaded rather than silently inert. Note that
`decay_half_life_s` is currently in **no** template, so step 9 adds a key to three files rather than
editing one.

### Migration chain and schema readiness - VERIFIED CLEAN

- Chain is linear and single-headed: 0040 -> 0041 -> 0042 -> 0043, verified by reading every
  `revision`/`down_revision` pair. No second head from the parallel session sharing this tree.
- Live DB at `0041`; both new objects absent, so `alembic upgrade head` applies exactly 0042 and
  0043. Both additive, both `IF NOT EXISTS`, both with real `downgrade()` bodies. ED-12's two
  independent downgrade paths are real.
- `deploy.ps1` builds, migrates from the fresh image, then recreates, so the table exists before any
  writer starts. Writer-first is not reachable through the script.

---

## Refuted - candidates I raised against myself and killed

| id | candidate | why it dies |
|---|---|---|
| R1 | `qualified_instrument` regresses the Telegram header | Every non-episode signal already renders the qualified form via `_resolve_instrument_label`'s active-instrument fallback (`core/active_instrument.py:271`). The change makes the header consistent. Survives only as the B-D1 note |
| R2 | `/signal_stats` silently narrows to one product | `signal_attempts.summarize()` (`signals/attempts.py:235-243`) already had the identical `instrument: str \| None = None` signature and was already product-scoped, feeding the SAME reply. Before this change the reply mixed a scoped attempts block with an unscoped lifecycle block; after it, both are scoped. This is the fix, not a different reading |
| R3 | ED-14 dropped the user-facing by-code lookup | `get_signal_by_code` is scoped at `signals/repository.py:356`, and its WS caller's `None` means "active product" by `product_scope`'s deliberate semantics. No by-code path spans products. Survives only as B-m4, a wording fix |
| R4 | `observed` leaks onto the WebSocket wire | The EPISODE wire shape is an explicit dict literal carrying neither `priors` nor `observed`, and the signal field list at `websocket/serializers.py:387-394` is an allowlist. Plan step 2's claim holds |
| R5 | A failed `ledger_gate_decisions` write poisons the batch | `recorder/batch_writer.py:285-298` iterates per table_key with its own `try/except`; failure isolation is per-table. Queues are created lazily with `maxlen=50000`, so the new key needs no config entry |
| R6 | `reason TEXT NOT NULL` can be violated | `EmissionDecision.reason` is an `@property` (`episodes/ledger.py:255`) returning a `str` on every branch. It cannot be None |
| R7 | `qualified_instrument` adds a new raise path that could kill an emission | `on_armed` already calls `get_product_for_symbol(event.instrument)` at `signals/episode_emission.py:284`, before `to_signal()`, on the same value. No new failure mode |

---

## Plan-review folds - sampled and verified in the CODE, not the prose

The caller asked for a sample of the Fable review's 6 majors / 7 minors to be checked in code rather
than in plan prose. Eight sampled, eight landed.

| finding | claim | landed? |
|---|---|---|
| **M3** capture path underspecified; `on_acceptance` must widen | `break_accept.py:124-152` widens to `consecutive_closes`/`volume_outside` and sets `candidate.observed`; `runner.py:474-480` forwards both off the event | yes |
| **M3** `observed` rides the candidate, copied not aliased | `base.py:61-64` `self.observed = dict(observed or {})` with the shared-default reason stated; `base.py:166` copies again at close | yes |
| **M6** the decided-under config must be on the row | `core/models.py:347` `decay_half_life_s NOT NULL`, plus `freshness_window_s`; written from `ledger.config` at `runner.py:799` | yes |
| **m7** `break_accept`'s docstring will read as forbidding the capture | `break_accept.py:81-88` rewritten to "deliberately not taken HERE... `on_acceptance` takes it", in the same commit | yes |
| **m1** the seeding guard is defence-in-depth, keep it anyway | `store.py:52-53` keeps the `SEEDING_ACTIVE or batch_writer is None` return | yes |
| **m2** name the failure containment | `runner.py:783-806` `_store_gate_decision` has its OWN `try/except` logging `episodes.gate_record_failed`, so ED-11 holds: nothing reaches the outer `episodes.ledger_failed` handler and `_arm` still runs | yes |
| **m3** EI-6 compares at 1e-9 | work order W1 item 3 | yes |
| **M4** the D457 floor lane and its crash-loop warning | work order W2 paragraph; numbers verified above | yes |

---

## What I checked and found clean

- **`python -m pytest tests -q`**: **7266 passed, 27 skipped**, exit code 0, 685s. Run through
  PowerShell, so this is a real pass.
- **`python -m ruff check --no-cache src scripts tests`**: `All checks passed!`
- Targeted slice (`tests/episodes tests/signals tests/test_signal_outcomes.py
  tests/test_core_postgres_migration.py tests/scripts`): 1090 passed.
- Alembic chain linear and single-headed; live DB at 0041; both new objects absent; both migrations
  additive and reversible.
- All three live templates boot under the undeployed D457 validator; step 9's four value
  combinations construct; the floor reproduces the work order's numbers.
- Deployable footprint of the reviewed range is 5 commits over `src/`, `alembic/`, `scripts/` only -
  no live-mount path is touched by anything under review, so all six no-rebuild clocks are
  irrelevant to it. Step 9 is the batch's only live-mount component.
- Failure isolation of the new batch-writer table is per-table; the queue is created lazily.
- `observed` reaches neither WebSocket wire shape.
- Both `product_scope` call sites in `summarize_signal_events` are on the correct sides of the join.
- The two replay scripts normalise with `split_part(instrument, ':', 1)` on **both** sides, which is
  robust to exactly the bare/qualified split `qualified_instrument` introduces between
  `pattern_episodes` (bare) and `booksmart_data.signals` (qualified). That is a good choice and it
  should not be "simplified" to an equality later.
- `ledger_gate_decisions.instrument` and `pattern_episodes.instrument` both stay bare, so the
  episode subsystem remains internally consistent and W1's join key is unaffected.
- **Nothing in the reviewed range leaves any product darker than it is today.** The only darkness
  risk in this window is B-DR2 - step 9 not happening.
- All three council report paths already carry their `!docs/` exceptions at `.gitignore:345-347`, so
  this file is tracked.

## Open questions

- Whether `flow_absorption` and `level_resolution` satisfy the plan's restated capture criterion. I
  established it for `loading` (the print `volume` is in scope at the `open_candidate` call) and did
  not chase the other two, because B-M1's remedy is the same either way: capture it, or write the
  note.
- Whether the operator wants B-M3's framing settled inside this window or the message shipped as-is.
  That is text a human reads and is not mine to take. My recommendation is that it be put in front of
  them before the deploy, because the wording is image-resident and there is no second window.
- The other 30 commits in the deploy were outside my scope. Several touch the live signal and
  delivery path (`8b21ba2c`, `66831801`, `64b04b51`, `d4ee1380`, `f9344157`, `95e23ff1`). Whether
  they have had equivalent review is a question for the dispatching session, not a finding.
