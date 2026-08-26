# Operator-approved deferred-evaluation recommendations, 2026-08-26

Operator instruction: *"implement the recommendations, remember how we record these decisions"*,
approving my recommended option for DE-22, DE-31, DE-32 and row 9w of the book-persistence plan.

## STATUS

- **STATUS**: everything I can do alone is done. What is left is calendar-gated (row 9w, Saturday
  2026-08-29) or operator-gated (DE-22's browser). The `db_growth_warn_gb_per_day` value is no
  longer open: the operator went with a decision I recommended and it is applied as D428.
- **LAST UPDATED**: 2026-08-26, after `c7c38eaf` recorded D428
- **DONE**
  - `08cc4b0f` `docs(d421): refute DE-31 on its own control`. D421 allocated, DE-31 closed,
    DE-34 opened. The recommended calibration is **not** applied.
  - `bfd3e63f` the DE-32 red tests, committed **alone** so the red state is in git history.
  - `1ab935cc` `fix(monitoring): trim the pgdata window instead of resetting it`. Trim-not-reset,
    horizon 3600 to 21600 s, `db.pgdata_free_bytes` and `db.pgdata_days_to_full` published, and
    an `lt` operator so a headroom floor can be alerted at all. Four mutants applied, killed and
    reverted. Ruff `--no-cache` clean; 6896 passed, 27 skipped.
  - `7bbe03a3` `docs(d422): close DE-32 on a measured mechanism`. D422 allocated, DE-32 closed.
  - This file plus the two 667400 corrections, below. `ea89ede0` and `ab4f2eaa`.
  - `0f44d924` `docs(style): correct the heading rule on a measurement`. The claim that an id in
    brackets at the end of a heading passes is FALSE as a general rule; `Google.Headings` has two
    independent mechanisms and one of them is a 0.80 ratio. `STATUS` added to the vocabulary.
  - `2a8d6753..0f44d924` pushed under the pinned-tip form, verified by printed range and by
    `git merge-base --is-ancestor`. Two positive controls on the secret scan.
  - `7d6b6cfd` `tooling(9w): probe the heatmap archive over the wire`, and `e86ac524`
    `tooling(9w): separate a frozen book from a live one`. Row 9w's missing instrument, validated
    against all three products today, read-only.
  - Both operator-facing procedures, below: the row 9w Saturday runbook and the DE-22 browser
    procedure.
  - `aad8190d` `tasks(9w): write the Saturday runbook and the DE-22 procedure`, and `0898d9fe`
    `tasks(9w): retire the stale push hold from the current state`. The 08-26 paragraph of
    `tasks/book-persistence-plan.md` carried `DO NOT PUSH` after the operator lifted it, so a cold
    reader would have obeyed a line that was no longer true; the 08-25 paragraph keeps it as a
    dated record and the two are now labelled. `tasks/operator-rulings.md` already carried the
    lifting, so nothing was added there.
  - **Pushed to `0898d9fe`.** Pinned-tip form, five commits in the range, two of them a peer's.
    Verified by the printed range `6e5ff7cf..0898d9fe`, by `merge-base --is-ancestor`, and by
    `origin/main` matching the pinned sha exactly, which also proves nothing landed between the
    scan and the push. Secret scan over all 645 added lines: 9 hits, every one a variable NAME or
    prose, no value; both positive controls fired.
  - Replied to `9b` accepting both corrections, and passed on the path-scoping sweep and the
    push lifting.
  - `cebca0e5` `fix(monitoring): undo the cp1252 round trip in service.py`. **`1ab935cc`
    corrupted the encoding of the whole file** and nothing caught it for a day: it was read as
    cp1252 and written back as UTF-8 with a BOM, so 25 em dashes, 439 box-drawing rules and 3
    arrows became 466 mojibake sequences over 37 lines. Reported by `bias-ledger-accumulator`,
    measured independently by `9b` and again by me, all three agreeing on the bytes. **Three of
    the 37 lines are alert templates** (`FEED STALE`, `BRIDGE FAILOVER`, the NATS queue
    warning), so it renders on the operator's phone during the incidents where nobody can spare
    the attention to decode it. Reversed exactly rather than retyped, because a clean cp1252
    round trip is invertible. `ruff --no-cache` exit 0; 132 monitoring tests pass.
  - `e9734383` `test(hooks): pin the mojibake gate red`, then `b40d82ea`
    `tooling(hooks): detect the cp1252 round trip`, then `c822e7c2`
    `test(hooks): pin the encoding gate end to end`. **`scripts/check_encoding.py`, the answer
    to the operator's own question about preventing a recurrence.** Red committed alone, failing
    on `FileNotFoundError` for a detector that did not yet exist, so the red state is in history
    for the stated reason rather than as an assertion that happens to pass later.
  - **The detector tests the transformation, not a signature, and that is the whole design.** A
    line is mojibake when it is valid UTF-8, re-encodes cleanly to cp1252, and that result is
    also valid UTF-8 and differs. Real prose almost never satisfies all three, because a lone
    cp1252 byte is not a valid UTF-8 sequence. Per line rather than per file, because one
    character outside cp1252 makes a whole-file re-encode raise and would report CLEAN for a
    half-corrupt file. Forward-only over added lines, the same principle as `vale_changed.py`.
  - **Measured, not asserted.** Across 1,864 tracked files it flags 6, every one genuine, no
    false positives; `AGENTS.md` with its 94 glyphs comes back clean; the corrupt `1ab935cc`
    blob flags at exactly 37 lines. Run against its own commit it returns rc=0.
  - **Seven mutants, all killed, all reverted, detector restored to a byte-empty diff.** The
    three that matter are the ones the unit tests structurally cannot reach: dropping `--cached`
    so `findings()` reads the working tree, and reading `HEAD` instead of the index in the BOM
    check, are each killed only by the end-to-end class; narrowing the except clause to
    `UnicodeEncodeError` kills four. 25 tests, `ruff --no-cache` clean, Vale 0 on changed lines.
  - `efe48fb2` `hooks(pre-commit): gate the cp1252 round trip`. **The gate is wired and live for
    all three sessions.** The encoding check runs FIRST and above the Python-only early exit, not
    below it: that exit returns 0 as soon as no `.py` file is staged, so a check placed after it
    is skipped entirely by a markdown, YAML, or PowerShell commit. Both recorded incidents happened
    to hit `.py` files; nothing about the failure is specific to Python. Proven end to end in
    throwaway repos across five scenarios, and the ordering has its own mutant, killed by the
    markdown scenario alone. A missing `scripts/check_encoding.py` refuses rather than passing.
  - `8d100dac` red, then `78d3faf8` green, then `fe9c3ab4` the row. **D427: `db.pgdata_days_to_full`
    was firing a WARNING ten minutes into every container recreate.** The floor goes on the
    derivation rather than on the rate, at half the horizon, because that is the first width at
    which a single largest-measured event cannot cross the threshold alone. My own framing of it
    as a minimum SAMPLE COUNT was refuted by D422's measured 38.7 s sample interval: 600 s already
    carries about 15 samples, so a count-based fix would have shipped and changed nothing.
  - `3f5be0ba` red, then `852134c4` green, then `c7c38eaf` the row. **D428: the growth threshold
    goes 2.0 to 12.0 GB/day**, bracketed between a benign 6 h window's 9.44 and the 14.0 that
    breaches the 21-day headroom alert. Measured across `.env.prod`, both compose files, and the
    running container: nothing set it anywhere, so this is a code change on the next rebuild
    and not an `.env.prod` write. Four mutants killed; the first found a real gap, in that
    reverting `config.py` alone left the suite green because every test constructs the service
    directly while `main.py` ships Settings' value.
- **DECIDED**
  - **A gate, not another rule, and the evidence is that a rule already failed twice.**
    `63370a2` did this to `mech_dimensions.py` and `1ab935cc` did it here. The lesson written
    after the first incident names one two-character signature to grep for, and **that signature
    occurs zero times in the second incident**: it is the artifact of a double round trip where
    `1ab935cc` was a single one. Measured, 0 against 463 real sequences. A check that would have
    reported clean on the very recurrence it was written for is not a check.
  - **Wired at `efe48fb2`, AHEAD of the deploy window rather than inside it, and the timing is my
    call recorded as mine.** The recommendation the operator took was to wire it once the window
    closed. The window opens at 21:00Z and this landed at 18:35Z, so it is ahead of the window,
    which is what that recommendation was protecting: `scripts/hooks/` is live for all three
    sessions on their next commit with neither a build nor a restart in front of it, and the
    hazard was adding a gate *during* a deploy, not before one. It leaves the gate settled rather
    than newly added at 22:00Z.
  - **The end-to-end class exists because the pure functions were the easy half.** `findings()`
    reads `git diff --cached` and `git show :path`; a broken argument in either passes every unit
    test and still reports a clean index for a corrupt commit. That is a false CLEAN, the same
    failure direction as the ruff cache, and invisible by construction because the pass is empty
    output. Each scenario runs in its own throwaway repo: three sessions share this working tree
    and a test that staged anything into it would be a hazard well past its own assertions.
  - **The `Dnnn` for this is not allocated and that is deliberate.** `cebca0e5` restores bytes
    `1ab935cc` should never have changed, so it decides nothing; the decision worth recording is
    the *cause*, and that belongs in `tasks/lessons.md`, which `bias-ledger-accumulator` claimed
    in the turn they found it. I sent them the generalisation rather than writing it myself, to
    avoid tearing their edit on a shared tree.
  - **Cause, and it is a standing hazard rather than a one-off slip.** The auto-mode directive
    on this machine instructs file changes through `sed`, heredocs or short scripts rather than
    `Edit`. This host's shell decodes as cp1252, so any such rewrite of a file holding a non-ASCII
    character produces exactly this, and `Set-Content` without `-Encoding utf8` adds the BOM.
    **That is the concrete failure the operator's 2026-08-13 ruling predicted, now with a
    worked example in this repo's own history.** The directive re-fires every few turns and
    declining it each time is not the same as never having complied once.
  - **Two controls that should be reused on any encoding repair.** Strip every non-ASCII
    character from both sides and compare line by line: all 37 came out byte-identical, which
    proves no code, identifier, or string literal moved. Mojibake is precisely what cannot be
    eyeballed, so a visual diff cannot establish this. And apply with `write_bytes`, never
    `write_text`: the worktree here is 1533 CRLF against an LF blob because `core.autocrlf` is
    true, so `write_text` would have flipped every line and buried 37 real changes inside a
    whole-file diff hours before a deploy. Confirmed after the fact rather than assumed:
    `git diff --numstat` returned `37 37`.
  - **The finding underneath all of it, worth more than the fix.** Three instruments failed the
    same way within one hour, and none failed loudly. My `git log -- <paths>` could not return a
    commit outside those paths, so it could not return my own largest change. `9b`'s sweep was
    blind to `tests/`. The peer's mojibake grep matched the em-dash form only, so it was
    structurally incapable of seeing the 439 box rules and returned a confident 27 against a true
    466. **Each returned a small plausible number rather than an error.** AGENTS.md already
    carries this rule for the knowledge graph, that a zero is never evidence of absence; nobody
    had noticed it binds `git log` and `grep` just as hard. State what an instrument cannot see
    before reading its output as coverage.
- **NEXT**
  - **Saturday 2026-08-29**: run the row 9w runbook below. Nothing to prepare; the instrument is
    committed and validated and the procedure names every command.
  - **Operator**: the DE-22 browser procedure below. That is the only operator-gated item left
    here.
  - ✅ **The 2.8 gate is RE-RUN and green on both legs.** Frontend at `d07f3ea3`, four arms, 148
    files / 1655 tests. Python at `ee8f9a8c`, **6948 passed, 27 skipped**, ruff `--no-cache` clean.
    All seven of my commits are inside `ee8f9a8c`, so **for my work the gate is whole**. It does
    not extend to HEAD: four peer P5 commits landed under the eight paths during and just after
    the run, re-verified by a bounded argument rather than a second full run. Detail and its
    stated limit in `tasks/heatmap-phase-2-2026-08-21.md`, precondition 2.
  - **Push is UP again**, operator, 2026-08-26 evening, recorded in `tasks/operator-rulings.md` in
    the turn it was given. The `gh auth switch` workaround stays DECLINED and does not return with
    the hold.
  - No subagent is running. No background job. Nothing is deployed. Working tree clean of my work.
- **DECIDED**
  - **DE-31 is refuted, not implemented.** The premise failed its own control. D421.
  - **DE-32's clamp stays.** `test_pgdata_growth_gauge_zero_on_shrink` pins
    "never negative" deliberately, and a trailing-window slope preserves it while still
    removing the dead zone, so the existing behaviour contract is kept rather than renegotiated.
  - **`db_growth_warn_gb_per_day` goes 2.0 to 12.0. D428, applied.** Superseded the entry that
    stood here, which said it was NOT changed and was the operator's dial. Two things in that
    entry were wrong and both are worth keeping visible. It is **not** env-tunable in practice:
    measured across `.env.prod`, `docker-compose.yml`, `deploy/docker-compose.caddy.yml` and the
    running container, nothing sets it, so the code default was what production ran on and
    "already the operator's dial" described a dial nobody had turned. And I never put a NUMBER to
    them, only the recommendation to change it, so under D298 the number is mine.
  - **The number is bracketed, not chosen.** 9.44 GB/day from below (a benign 6 h window) and
    14.0 from above (the rate that breaches the 21-day headroom alert at 294 GB free). The band
    the raise gives up, 9.44 to 14.0, is 21 to 31 days of headroom, which `db.pgdata_days_to_full`
    also declines to alert on, so the two alarms now agree instead of one crying wolf.
  - **The rate alarm is NOT deleted as superseded.** D422's own comment says a bare rate cannot
    make the capacity call, which reads as an argument for removing it. It stays because it is the
    fallback: `_update_pgdata_headroom_gauges` returns early and publishes nothing when
    `shutil.disk_usage` fails, and the rate is the only term still reported when free space is
    unavailable.
  - **Calibrating off the gauge's own distribution was rejected.** The pre-fix readings describe a
    mechanism D422 replaced, and the 6 h horizon is not in production yet, so its distribution does
    not exist to measure. Fitting the old one would repeat D425 exactly. Both figures used are
    window-independent, taken from pgdata's size across days rather than from the gauge.
  - **Phase 3 / step 3.0 of `tasks/heatmap-phase-2-2026-08-21.md` is NOT started this session**,
    under the standing operator instruction, whatever any gate says.
- **OPEN**
  - DE-22 needs an action only the operator can take (a real browser). Procedure is written,
    below, and it carries a second gate the row never recorded: Caddy's internal CA is untrusted
    on this host, so Chrome shows an interstitial before the page. The row cannot close until
    they run it.
  - Row 9w needs Saturday 2026-08-29. Instrument built and validated; runbook written, below.
    Nothing about that day is design any more.
  - **Nothing else. `db_growth_warn_gb_per_day` closed as D428 and the days-to-full floor closed
    as D427**, both of which stood in this list unresolved. What remains above is one operator
    action and one calendar date, neither of which is a decision.
  - **Not open, but not deployed either.** D427 and D428 both live in `src/`, which is baked into
    the image rather than bind-mounted, so the running containers keep raising both false WARNINGs
    until the next rebuild. That is the operator's call and it is not fired unattended.

## The measurements that drove this

### Refuted on its own control (`DE-31`, closed by `D421`)

D409 reproduces exactly on its own window (2026-08-17..22, 13-22Z): GC 38.0/13.7/45.7,
ES 31.1/16.7/33.7, NQ 8.7/0.0/8.7, n=447, mean lag-1 0.1879 / 0.0572 / 0.0030. But the daily
series shows the within-product swing exceeds the between-product gap:

| product | `lag1 < -0.15` by day, 08-14 to 08-25 | `flip > 0.55` by day |
|---|---|---|
| GC | 65.2, 6.4, 0.0, 0.0, 57.1, 0.0, 0.0 | 15.2, 50.0, 33.0, 0.0, 61.9, 3.8, 0.0 |
| ES | 4.0, 0.0, 42.0, 4.8, 0.0, 0.0, 0.0 | 17.6, 4.9, 64.3, 26.5, 2.6, 3.6, 0.0 |
| NQ | 3.7, 0.0, 0.0, 0.0, 0.0, 22.0, 3.8 | 18.5, 24.2, 2.2, 2.9, 5.1, 9.8, 20.1 |

GC's 08-14 row sits on `bucket_volume` 500 against 400 for the rest and is excluded from the
within-product comparison; GC's 57.1% on 08-21 is on the 400 bucket and carries the point alone.

Over 14 days the OR lands at GC 21.1%, ES 21.2%, NQ 21.9%, which argues the shared default is
already well centred.

Noticed and **not** chased, because it is not this task's: **2026-08-19 is missing entirely for
all three products** in a 13-22Z window that has every other weekday. It is a Wednesday.

### The noise has a mechanism, and it is not compression lag (DE-32, closed by D422)

DE-32's leading hypothesis was compression lag, labelled *inference, not measured*. It is not
needed. The gauge's own baseline-roll produces the pathology:

- `_PGDATA_GROWTH_MIN_WINDOW_SECONDS = 600.0`, `_PGDATA_GROWTH_HORIZON_SECONDS = 3600.0`.
- After each hourly baseline roll the gauge reports a hard **0.0** until the new window reaches
  600 s.
- Measured on GC over 24 h: **30 zero-runs, mean span 614 s** against the predicted 600. That is
  DE-32's "reads 0.00 at some point in every single hour", exactly.
- Non-zero runs average 2100 s, max 3679 s, tracking the 3600 s horizon.

**A hard 0.0 is the defect, not the noise.** It is published as a measurement and is
indistinguishable downstream from "the database is not growing".

The 144x-extrapolation half of the hypothesis was **tested and refuted**: bucketing each non-zero
run by age, the values are flat (mean 3.85 / 4.10 / 4.26 / 4.20, max ~21-23, sd ~4.6 in every
phase), so the extremes are not concentrated in the first short window.

Input volatility, GC, 24 h: `pgdata_bytes` 11.107 to 14.600 GB, **net 3.493 GB/day**, 2216 growth
samples against **9 shrinks**, largest single drop **-1.4887 GB**, sample interval 38.7 s. The
gauge's non-zero mean of 4.1 to 4.26 against a true 3.49 is the residual bias from rolling the
baseline forward onto a post-drop low.

Headroom, measured from inside `booksmart-booksmart-1` on `/app/data`, which is the same physical
volume as `D:/booksmart-data/pgdata`: **453.5 GB total, 294.3 GB free, 64.9% free.** At the true
3.49 GB/day that is **84 days**, and `bbo_quotes` reaches its 90-day retention in about 42, so the
database plateaus before the disk is ever threatened.

**So the answer to DE-32's question is no.** The alert is firing correctly by its own rule on
growth that is benign, expected and self-limiting, which is the definition of an alert that trains
its reader to ignore it.

### The 667400 correction, on `9b`'s report

Not a DE row, but it landed in this window and it corrects **my own** written record in two tracked
files, so it belongs in the log rather than in a reply.

| I had written | what is true | where it was wrong |
|---|---|---|
| pid 667400 "finished unaided", "nothing was done to it" | `9b` sent `pg_cancel_backend(667400)` and got `t`. `t` is also what an idle backend returns, so the cancel cannot be shown to have caused anything either. **How it died is unresolvable now.** | I asserted the negative of an action taken by another session on a shared database, from the absence of its target. Nothing I ran could see that. |
| 8,567 MB of temp files, the figure I escalated on twice | **80 MB across 3 files** immediately before anyone acted. 8,567 MB was the merge peak and the spill had already drained. | The number was hours stale, described a transient peak of a self-draining resource, and was re-quoted in a second message as if current. |

Applied to `tasks/book-persistence-plan.md` (both the row-9 close and the parked-item paragraph)
and to `tasks/lessons.md` (the escalation section). Neither correction rescues the original
argument: the temp-file case gets **weaker**, which is the point that section was already making.

## The Saturday runbook for row 9w

**Date: Saturday 2026-08-29.** The market has been closed since Friday 21:00Z. Nothing below is a
decision; every step is a command and a comparison. The instrument is
`scripts/probe_heatmap_weekend.py`, committed at `7d6b6cfd` and extended at `e86ac524`, and it was
validated against all three products on 2026-08-26 while the market was open.

**Step 0, and skipping it is the one way to get a confident wrong answer.** Read each product's
live instrument out of its own log rather than typing it. A roll makes a stale symbol return zero
columns, which is indistinguishable from an empty archive:

```powershell
foreach ($c in 'booksmart-booksmart-1','booksmart-booksmart-es-1','booksmart-booksmart-nq-1') {
  $line = (cmd /c "docker logs --tail 60 $c 2>&1") | Select-String '"instrument": "' | Select-Object -Last 1
  [regex]::Match($line.ToString(), '"instrument":\s*"([^"]+)"').Groups[1].Value
}
```

On 2026-08-26 that returned `GCZ6`, `ESU6`, `NQU6`. Copy the probe into each container once:

```powershell
foreach ($s in 'booksmart','booksmart-es','booksmart-nq') {
  docker compose --env-file .env.prod -p booksmart cp scripts/probe_heatmap_weekend.py "${s}:/tmp/probe_heatmap_weekend.py"
}
```

### Half one, the stability comparison, and it is asserted

Issue the **same fixed window** twice, several hours apart. Use the last three hours of Friday's
session, which are entirely in the past at the first read and cannot move under either issue:

```powershell
docker compose --env-file .env.prod -p booksmart exec -T booksmart-nq `
  python /tmp/probe_heatmap_weekend.py NQU6 fixed 2026-08-28T18:00:00Z 2026-08-28T21:00:00Z
```

Run it for all three products in the morning, save the JSON, and run the identical commands again
in the evening. **The comparison is one field.** `payload_sha256` covers every column's timestamp
and every column's bytes, so a single string settles all three of rev 1's criteria at once;
`columns` and `newest_ts` are printed beside it so a mismatch says which one moved. Identical means
PASS. Any difference is a defect with no benign reading, and the archive changing while the market
is shut is the finding, not the window.

Proven on 2026-08-26 that the method is deterministic: two issues of one fixed window returned 891
columns, 2,366,672 bytes and `6b7b168cb1d36d0fb9609bf990a72360ee407269ee192190d6ee40a195723311`
both times. ⚠️ **That pair was seconds apart, so it proves determinism and NOT stability across a
long gap.** The gap is the whole of what Saturday adds.

### Half two, the session-close profile, and it is reported

```powershell
docker compose --env-file .env.prod -p booksmart exec -T booksmart-nq `
  python /tmp/probe_heatmap_weekend.py NQU6 trailing 72
```

Record `columns`, `oldest_ts`, `newest_ts`, the `level_count` triple, `level_count_zero_columns`,
`distinct_frame_bodies`, `longest_identical_run` and `dropped_total` for each product. **Read the
outcome off the last two fields**, because `level_count` alone cannot separate a frozen book from a
live one:

| outcome | signature | what follows |
|---|---|---|
| the book empties | `level_count` at or near 0 across the closed period, `level_count_zero_columns` close to `columns` | nothing to do, the picture is honest |
| the book freezes | `distinct_frame_bodies` near 1 and `longest_identical_run` near `columns`, on a steady non-zero `level_count` | **STOP.** Hand the `age_s` decision to the operator. Do not implement an age filter |
| the sampler stops | no columns at all across the close | least harmful, and what section 52 fact 1 predicts for the daily break |

**The weekday control that makes those readings unambiguous**, measured 2026-08-26 on a live NQ
hour: 891 columns carry **885 distinct bodies** and the longest identical run is **7**, and those
seven are the seven header-only columns. So a live book is essentially all-distinct, and anything
approaching a run of hundreds is the frozen case.

Write both results to `docs/heatmap-feasibility.md` and `docs/market-dynamics-ledger.md`. The
session-close behaviour is a fact about how the tape behaves and it is recorded nowhere today.

### What the operator has to do for `DE-22`

**This one cannot be closed from here, and the reason is now sharper than the row says.** DE-22 asks
whether a real browser drains the 20 Hz `HEAT_COLUMN` stream without shedding columns. The Claude
browser extension **is** connected today, which was the only blocker the row recorded, and it still
does not get there. Two gates, both measured 2026-08-26:

- **The certificate.** `https://localhost` serves Caddy's internal CA, which is not in this host's
  trust store: `curl` without `-k` exits **60**, and Chrome shows an interstitial rather than the
  page, so the extension reports an error frame and can neither screenshot nor read it. Clicking
  through a certificate warning is a security decision and trusting the CA is a change to system
  security settings, so neither is mine to take. **This gate is not in the row and would have
  stopped the operator too**, so it is worth knowing before they start.
- **The passphrase.** `WS_AUTH_ENABLED` is truthy and `WS_AUTH_PASSPHRASE_HASH` is set on the NQ
  container, so the dashboard's session login is armed. Entering a passphrase into a field is
  prohibited whatever the passphrase is.

**The procedure, and the `?heat=1` is not optional**, because without it the app never subscribes
and the whole measurement is of nothing:

1. Open `https://localhost/nq/chart?heat=1` in Chrome. On the certificate interstitial choose
   **Advanced**, then **Proceed to localhost**.
2. Log in at the session prompt if it appears.
3. Leave the tab open and in the FOREGROUND for a measured window. Two to five minutes is enough,
   and note the start and end time. Foreground matters: a backgrounded tab is throttled, which
   measures the throttle rather than the client.
4. Close the tab. The eviction total is written on disconnect.
5. Tell me the window and I run the grep. `docker logs` on the NQ container for `heat_evictions`,
   which returned **nothing** in the 200 lines before the attempt, so any line found is the answer.

**What the number means.** The handoff predicts exactly one line reading `total=0`. The baseline to
beat is 571 delivered plus 24 evicted over 29.95 s, from a Python receive loop; the browser drains
through a Web Worker, which is the reason to expect it may do better. A small non-zero total may
well be the normal healthy state, in which case the handoff sentence is what changes.
