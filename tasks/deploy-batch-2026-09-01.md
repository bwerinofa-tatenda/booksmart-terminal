# Deploy batch, 2026-09-01 - manifest, acceptance criteria and window procedure

The batched deploy window ruled by the operator on 2026-09-01
(`tasks/operator-rulings.md`): the backlog ships as ONE window at the end, from THIS session,
once the peer session is done and the remaining build work has landed. This file is condition 1
of that ruling, which is mine and was ratified: **the manifest is written AS work lands, not
reconstructed at the window**, and the acceptance criteria are written down BEFORE the window
opens.

## STATUS

- **STATUS:** ⛔ **REJECTED BY BOTH COUNCIL LEGS.** Window NOT scheduled. Nothing deployed. The
  code is fine and every mechanical gate passes; what is wrong is **this manifest's model of what
  the deploy changes**. Corrections pending, listed under NEXT (1).
- **LAST UPDATED:** 2026-09-01, both council legs landed and reconciled.
- **DONE:** the measurement below; the manifest rows for everything pending. **Item 10, the
  options discovery retry, is IN**: red `17b94d25`, green `97858543`, D487, five mutants and
  five kills. That was the last build item for this batch.
- ⚠️ **CORRECTED at first review, and the method is the finding: the first draft was missing
  `fef9060c` entirely** (§2.4), which is a live `config/` arm changing ES 5m large-trade alert
  volume. **Reading the manifest back would never have found it.** What found it was counting
  its rows against the measured set - 27 rows against 28 commits - and then deriving the
  bind-mount set with `git log -- config skills` rather than trusting the prose. **Re-run both
  reconciliations at the window**, not just the total.
- ⛔ **THE FINDING THAT OUTRANKS EVERY OTHER LINE IN THIS FILE, and it inverts the window's
  urgency: production is ALREADY in the half-state this deploy was written to create.** The four
  `config/` arms went live at the 2026-08-31 restarts, so the emission gate is armed at its final
  thresholds on all three products, and `deliver=bot.broadcast_signal` was ALREADY the wiring in
  the running image, so the Telegram path is live too. What is NOT deployed is the set of fixes
  that make an emission behave: `64b04b51` (an emission becomes the cooldown anchor on the next
  restart and suppresses a real AI signal), `eedcd42c` (the Lab shows a permanent ACTIVE with no
  geometry) and `d4ee1380` (the board frame arrives unpopulated). **So this deploy is the FIX for
  a live defect, not the introduction of a new one**, and the exposure ends at the first emission
  rather than at the window. Measured 2026-09-01: 77 checks, **zero** emissions, max conviction
  GC 0.264/0.36, NQ 0.251/0.32, ES 0.448/0.88. Nothing has fired yet, which is luck.
- **NEXT (1), BOTH LEGS LANDED. Verdicts: Opus REJECT, Codex REJECT.** Opus returned 4 blockers,
  5 majors, 5 minors, 5 self-refuted hypotheses and 19 confirmed-correct; Codex returned 5
  blockers, 4 additional findings and 7 confirmed-correct. Both were dispatched 2026-09-01
  against commit **`7b21df8f`**, so every line number and sha in their findings resolves with
  `git show 7b21df8f:<path>` and NOT against the working copy, which has moved. **Scope given to
  both:** are the claims true, are the section 4 acceptance criteria binary and checkable, and
  what is missing, with the `fef9060c` omission handed over as the worked precedent. Read-only,
  findings not edits. The corrections they call for are listed at the end of this block.
  - Opus leg report: `docs/deploy-batch-review-2026-09-01-opus.md`
  - Codex leg report: `docs/deploy-batch-review-2026-09-01-codex.md`
  - ⚠️ **The two legs were blind in OPPOSITE directions, and that is the whole return on running
    two.** Codex was denied Docker outright - no runtime state, no logs, no mounts, no container
    times - so it reviewed the TREE, and its one blocker that is wrong is wrong for exactly that
    reason (it reads `b89b8471`'s Caddyfile change as shipping at the window; the running caddy
    config already carries the scoped matcher). Opus had Docker and `psql` and reviewed the
    RUNNING SYSTEM, and its four blockers all turn on facts Codex could not reach. **Neither leg
    alone would have rejected this manifest on the right grounds.** A single-leg council here
    would have returned a confident, well-evidenced, half-blind APPROVE.
  - ⚠️ **The Codex leg COULD NOT WRITE ITS OWN REPORT, and the file above is a transcription by
    the caller.** Dispatched without `--write` because the brief said read-only, it reviewed for
    22 minutes, tried `apply_patch`, and was refused with `writing is blocked by read-only
    sandbox`. Its findings existed only inside the job result. **A read-only dispatch must still
    carve out the report path**, or the leg cannot leave the artifact the dispatch exists to
    produce. Next council: scope `--write` to `docs/<subject>-<gate>.md`, or say in the brief
    that the caller persists the result payload.
  - ⚠️ **The Codex leg does NOT run inline. It hands off to its own background runtime and the
    dispatching agent returns immediately**, in about two minutes and one tool call, which looks
    exactly like a completed review and is not one. Its work is
    **`task-mti8flez-g6mc0z`**, polled with `/codex:status task-mti8flez-g6mc0z`. **That id is
    the only handle to the leg**: lose it and the running review is unreachable even though it
    is still working. The dispatching subagent cannot chase it either - `codex:codex-rescue` is
    a stateless forwarder whose own scope forbids `status`, `result` and `cancel`, so asking it
    to poll returns a refusal, not a report. Polling is the caller's job.
  - ⚠️ **And polling it from a shell answers `No job found` unless `CLAUDE_PLUGIN_DATA` is set,
    which is a CONFIDENT FALSE NEGATIVE on a job that is running fine.** The job store is
    `path.join(process.env.CLAUDE_PLUGIN_DATA, "state")` and falls back to
    `os.tmpdir()/codex-companion` when the variable is absent
    (`plugins/cache/openai-codex/codex/1.0.4/scripts/lib/state.mjs:41-43`). The slash command
    inherits it; a bare `node codex-companion.mjs status` does not, so it reads an empty store
    from a different day and reports the leg missing. The shell form that works:

    ```powershell
    $env:CLAUDE_PLUGIN_DATA = "$env:USERPROFILE\.claude\plugins\data\codex-openai-codex"
    node "$env:USERPROFILE\.claude\plugins\cache\openai-codex\codex\1.0.4\scripts\codex-companion.mjs" status <job-id>
    ```

    Same shape as the blocked-probe class in `AGENTS.md`: a wrong store, an MSYS path rewrite and
    a real refusal are indistinguishable from the error text alone. Measured 2026-09-01; the
    tmpdir store answered `No job found` while the plugin-data store answered `running, 3m 52s`.
  - **Whether either got far enough to leave anything behind:**
    `ls docs/deploy-batch-review-2026-09-01-*.md`. An empty result after an interruption means
    the review was LOST, not that it was never asked for. Both paths are already un-ignored in
    `.gitignore`, so a written report is trackable the moment it lands.
- **NEXT (2):** the operator's call on the section 6 blocker (a time-bombed test, diagnosed,
  not mine to fix under the STOP condition). Then re-measure section 1 and open the window.
- **DECIDED:** the strike trim is EXCLUDED (its rollback IS the deploy ordering); item 10 is
  IN; the window runs from this session, reversing D480's routing.
- **OPEN:** the four config arms' expected-behaviour rows are written from their commits and
  their `Dnnn` rows, not from the peer session; anything they hold that is not in the record is
  not captured here. The frontend acceptance rows are theirs to supply.

## 1. The measurement (recompute at the window; this rots from both ends)

Taken 2026-09-01. Image built **`2026-08-27T22:24:48Z`**, `frontend/dist` built
**`2026-08-27T22:24:33Z`**, so both halves are five days behind.

| | count | note |
| --- | --- | --- |
| Python image paths (Dockerfile-derived) | **28** | the manifest in section 2 |
| **Alembic migrations in the range** | **0** | the irreversible half of a deploy is ABSENT |
| Frontend commits (`deploy.ps1` rebuilds `dist` in the same window) | **261** | section 3 |
| All paths, any file | 568 | ignore; counts `docs/` and `tasks/` |

`.env.prod` is **clean** by the D340 cheap discriminator: mtime `2026-08-20T12:09:59Z`, a week
before the image, so every container already booted on the file as it stands. Nothing is staged
to fire at the recreate. Re-run it at the window over the five services that declare
`env_file`, per the 2026-08-27 correction (the stateful infrastructure containers declare none
and will always look stale).

⚠️ **The zero migrations is what makes a batch this size defensible.** Rollback stays
`git revert` plus the `:rollback` image tag and `frontend/dist.rollback` all the way through.
**If a migration lands before the window, re-read this decision**: it changes the risk class,
because a migration is the one part no revert undoes.

## 2. The Python half (28 commits)

⚠️ **Four commits touch the live `config/` bind mount, and THREE of them are emission arms.**
The fourth, `fef9060c`, is ES's large-trade bar and has its own subsection at 2.4. All four are
already inside the containers and cached out of the running processes, so all four fire
together at the recreate. Derived, not counted by eye:
`git log --oneline --since="$img" -- config skills`.

### 2.1 THE HEADLINE: episode emissions go live on all three products for the first time

This is the largest behaviour change in the batch and it is the one to watch. It is not a
single commit: three config arms plus nine code commits combine, and **the config half is
already in the containers** (live bind mount) and cached out of the running processes, so it
fires at the recreate alongside the code.

| sha | what | expected visible change |
| --- | --- | --- |
| `3f89faba` | config(gc): arm the bias-ledger emission breaker | GC emission gate armed |
| `a9214d83` | config: conviction thresholds per product, GC **0.36**, ES **0.88**, NQ **0.32**, from the shipped 0.60 | the gate becomes reachable at all; D464 |
| `ec9481f5` | config: `emission_enabled` on ES and NQ | all three products armed; D465 |
| `f6b77ef3` | fix(ledger): refuse an epsilon outrunning the fresh window | config validation, D457; a bad ledger config now raises at load rather than pruning a live invalidation |
| `8b21ba2c` | feat(bias): send an emission to the board and to Telegram | **a new class of Telegram message** |
| `66831801` | fix(bias): name the failing leg on the delivery log | `episodes.emission_delivery_failed` names Telegram or WS |
| `7abee443` | docs(bias): record that the ws leg cannot fail | comment only |
| `d4ee1380` | fix(ws): forward the bias keys on the live signal frame | a live emission reaches the chart and board fully populated instead of looking like a failed-load signal |
| `eedcd42c` | fix(signals): show emissions in the lab under their own key | Signal Lab shows EMISSION, not a permanently ACTIVE signal with no geometry; D460 |
| `64b04b51` | fix(signals): keep emissions out of the cooldown anchor | an emission no longer suppresses a real AI signal after a restart; D458 |
| `2e686fbe` | fix(scripts): filter emissions out of both replay harnesses | offline studies only; D462 |
| `d2a9ad49` | feat(p8): census the episode population per detector | offline research script; no runtime path |

🔑 **The crisp acceptance check for this whole group is the threshold, not an emission.**
`ec9481f5`'s own body records that in a 24-hour capture across all three containers **every**
`emission_check` line reported `thr=0.6`, so D464 had never taken effect anywhere. After the
recreate those lines must read **0.36 on GC, 0.88 on ES, 0.32 on NQ**. If they still read 0.6,
the config did not take (templates are read once per process).

⚠️ **Zero emissions on day one is the EXPECTED case, not a failure.** The thresholds target each
product's own p99, which is roughly one emission per product per day, and the three-per-session
cap is a backstop rather than the mechanism. **ES's 0.88 is the least trustworthy of the three**
because its tail is a single 72-minute burst; its recalibration trigger is a second independent
burst, which this deploy does not supply.

### 2.2 News pipeline (backend)

| sha | what | expected visible change |
| --- | --- | --- |
| `acc3ef53` | window readers behind the chart snapshot | none alone |
| `ba4e4217` | broadcast the news window as a `NEWS_STATE` snapshot every 60s, on change only | the chart receives news events |
| `20f29bed` | fingerprint revisions, hold a degraded read | a revised forecast reaches an open chart; a store outage holds the last good window instead of painting an empty one |
| `a42c143c` | read the actual from its own release row | **fixes a wrong-month "surprise"**: the scrape had been returning the previous release's number, and the mark colours a beat green and a miss red; D478 |

### 2.3 Display and prompt fidelity

| sha | what | expected visible change |
| --- | --- | --- |
| `ae9bed1c` | give every mechanical finding a one-line | INTEL > SPECIALISTS cards stop rendering an empty one-line on all six dimensions (broken since 2026-08-05); ConfidenceBar removed |
| `2d2f8514` | name the cause of a blank zero-gamma | the cell reads `NO FLIP` instead of an em dash when the book keeps one sign |
| `b582e884` | say which blank the flip level is | the AI prompt distinguishes "no flip in profile range" from `n/a` |
| `3d96a50f` | admit the sydney abbreviation when grouping | the SYD killzone stops being dropped from the Lab selector and stops bucketing as UNKNOWN in the replay study |
| `95e23ff1` | open the COB display path past the signal floor | the chart resting column shows blocks down to size 1, up to 120, where the AI path keeps its locked floor; D483 |

### 2.4 ES large-trade gating: the fourth config arm

| sha | what | expected visible change |
| --- | --- | --- |
| `fef9060c` | config(es): the 5m follow-through bar drops 4000 to 1500 | **ES 5m large-trade alerts go from rare to routine**; D475 |

⚠️ **This one changes live alert VOLUME on a product, and it was missing from the first draft
of this manifest entirely.** The stage gates signed net volume, which cancels opposing flow and
so grows sub-linearly in window length (ES measures 1.17x from 60s to 300s), while the old 4000
was exactly 5x the 1m bar of 800 and so linear. It fired **once in ten days** against the 1m
stage's 67. At 1500 the replayed 5m fire count is **0.68 of its own 1m stage**, inside the
0.58-0.70 band GC and NQ sit in.

🔑 **So the acceptance expectation is a rate, not a single alert**: after the window, ES 5m
follow-through alerts should appear at roughly two thirds the rate of ES 1m ones. Near-silence
means the config did not take; a flood well past the 1m rate means the calibration is wrong and
1500 is too low. The commit's own body records that the running ES container keeps 4000 until
it is restarted, which is why this fires at the recreate rather than already being live.

### 2.5 Monitoring (this session)

| sha | what | expected visible change |
| --- | --- | --- |
| `f9344157` | feed-age WARNING tier, per-rule alert state, product tag, options reason | **new WARNING pages**, and every alert names its product |
| `e4654a96` | close the criticals plan | the rule comment cites D485; no behaviour |
| `97858543` | keep retrying discovery while a cached options chain is served | **the options-down CRITICAL clears itself**: today it stands until the next roll or spot drift; D487 |

⚠️ **Expect WARNINGs that have never fired before, and do not read them as a fault.** Eight days
of samples hold **157** in the 60-90s band and **209** in 90-180s, and the feed is chronically
late in US afternoons. A day with no WARNING at all, over a week, would be the anomaly worth
investigating. CRITICALs still go to the monitoring topic until the profile YAML lands (§5).

### 2.6 No behaviour

`5d9d96d2`, `6c9d266d`, `5e02ccf9`: wave-3 lane-B docstring trims under the D429 comment
budget. Token identity all STRING, citation multiset unchanged, docstring counts unchanged.

## 3. The frontend half (261 commits)

⚠️ **This is effectively a whole frontend release and it is the larger half of the batch by
volume.** `deploy.ps1` builds it into `frontend/dist.next` and swaps atomically, so it carries
its own rollback (`frontend/dist.rollback`); a bare `npm run build` must never be used, because
`frontend/dist` is bind-mounted into the running caddy container on the public TLS edge.

**Feature groups visible in the log.** The acceptance rows here are the peer session's to
supply; what is captured is the shape and the two structural risks.

- **Liquidity heatmap behind the candles**, a new WebGL render surface: engine mount, ring
  buffer, texture staging, fetch and refetch loops, column budget, viewport anchoring.
  ✅ **Default OFF** (`CHART_DEFAULTS.heatmap = false`), so it is opt-in and cannot break a chart
  nobody turned it on for.
- **Marker hover cards** on the chart: hover resolution, placement off the mark and off the
  gutter, clearing rules, per-shape hit radii, card content per mark kind.
- **Bias surface**: emission capsules in the pad band, tethers to the level, its own overlay
  ring, burst collapsing, an EMISSION column and conviction meter on the signal board.
  **`pinsGear.bias` default false**, so the chart pin is opt-in; the board column is content-gated.
- **News marks**: tablets in the axis band, news cards, beat/miss colouring, cover handling
  against capsules. **`pinsGear.news` default true**, so these appear by default.
- **COB resting column**: **defaults ON** (`cob: true`), pairs with `95e23ff1` above.
- Smaller: structure terminal badges, timeline finding-row opacity, fusion directive-count
  attribution, panel unwritten-rule separation.

🔑 **Structural risk 1, and it is per-browser and one-way: the persisted chart settings
MIGRATE on first load.** `50671623`, `11db83d0`, `b4990e48` and `568d875f` move the store
version and derive it from the defaults rev. Every existing browser's stored overlay and chart
settings are mapped through the migration the first time the new bundle loads. A corrupt or
unexpected blob falls back to defaults rather than throwing, which is the designed behaviour,
but a trader who had customised toggles may find them reset. **Worth a heads-up to yourself
before the window rather than a surprise after it.**

🔑 **Structural risk 2: the heatmap takes a WebGL context.** A refused or lost context is
handled (`0e942ecf` releases a refused context, `5b927c0a` pins it), and the feature is default
off, so the exposure is limited to anyone who enables it.

## 4. Acceptance criteria, written BEFORE the window

Binary checks, in order. This is the list the post-deploy read is scored against, so it does
not grow afterwards.

1. `deploy.ps1` exits 0; health gate green on all five containers; caddy edge green.
2. DB reports `(head)`. **The migration step is expected to be a no-op** (zero migrations in
   the range); a migration actually running means section 1 was recomputed wrong.
3. All three product containers import and log startup with no `ValueError` from a template or
   profile parse.
4. **`emission_check` reports `thr=0.36` on GC, `thr=0.88` on ES, `thr=0.32` on NQ.** Any 0.6
   means the config arms did not take.
5. `bridge.feed_age_seconds` returns to its normal range; no CRITICAL storm in the first hour.
6. A monitoring alert, when one fires, carries its product tag in the header.
7. The frontend loads; the chart renders; news tablets present; the COB resting column present;
   the heatmap absent unless toggled on.
8. The critical topic 24088 is still EMPTY, and criticals still arrive in the monitoring topic.
   That is correct until §5 lands.
9. Zero emissions is a pass. Do not treat an emission's absence as a failed deploy.

**Read over the first full session rather than at the gate**, because they are rates:

10. **ES 5m follow-through alerts run at roughly two thirds the rate of ES 1m ones** (§2.4).
    Near-silence means the config did not take; a flood past the 1m rate means 1500 is too low.
11. **A feed-age WARNING fires at some point** (§2.5). Silence for a week, given the chronic
    afternoon lateness, means the tier is not wired rather than that the feed got better.
12. **An options-down CRITICAL, if one occurs, clears itself** rather than standing until the
    next roll (§2.5, D487).

## 5. After the image is live, and only then

`monitoring_critical: 24088` under `delivery.threads` in
`config/profiles/{gc,es-draft,nq-draft}.yaml`.

⚠️ **THE ORDER IS LOAD-BEARING.** `_parse_delivery` is strict, so an unknown thread category
raises `ValueError` at profile load; `config/` is a live bind mount and a watchdog restarts
processes, so writing the key against an image that predates the category crash-loops all three
products on their next process start. Same shape as the 2026-08-14 `{{svi_gate}}` incident.
After the edit, it is read on each process's next start.

## 6. Pre-window checklist

⛔ **BLOCKER, found 2026-09-01 and NOT fixed, because a pre-existing red is a STOP condition:
`tests/test_historical_levels.py::TestCoverageMeta::test_flags_short_history_month` fails, and
it started failing at midnight when the date rolled.** The suite is 1 failed, 7,209 passed, 27
skipped. Nothing in this batch caused it and the product is fine; the test is time-bombed.

**Diagnosed, so the decision is one word rather than a sprint.** The test pins `_NOW =
2026-06-12` but calls `provider.refresh()`, which takes no `now` and reads the real clock. Its
fake repo returns bars only for windows whose ET month equals `_NOW`'s. Measured directly:

| clock | months the 3-month refresh requests | June present |
| --- | --- | --- |
| 2026-08-31 | June, July, August | yes, so `actual_months == 1` and it passes |
| 2026-09-01 | July, August, September | **no, so `actual_months == 0` and it fails** |

So it survived exactly three months and expired on schedule. **The fix is to stop the fake
gating on a fixed month** - gate on the newest window the repo is asked for, or thread a `now`
into `refresh` the way `compute` already takes one. Either is a test-only change. **The
operator's call, per the STOP condition; it is not blocking any other work in this batch.**

- [ ] That red resolved, or explicitly accepted, so the window opens on a known suite state.
- [ ] Peer session finished and its work committed. Tree clean, or `-Force` taken as a recorded
      decision with the divergence measured first, per D344's shape.
- [ ] Recompute section 1. Both counts and the migration count.
- [ ] `.env.prod` discriminator over the five `env_file` services only.
- [ ] `Memory\Available MBytes` and the commit limit. A build bounced the Docker engine mid-RTH
      on 2026-08-18; do not start one on a starved host.
- [ ] Off-RTH.
- [ ] `Disable-ScheduledTask -TaskName BookSmartDockerAutoHeal`, re-enabled in a `finally` and
      confirmed back at `Ready`.
- [ ] `deploy.ps1`'s build then migrate then recreate order left intact. Do not take it apart.
- [ ] A classifier refusal is a retryable event: retry, count the attempts, report the count,
      build no theory about which commands are refused.

## 7. Rollback

- **Python:** the `:rollback` image tag, or `git revert` of the named commit. No migration to
  unwind.
- **Frontend:** `frontend/dist.rollback` holds the previous build; caddy is force-recreated on
  the swap because the bind-mount inode changes.
- **Config:** the four arms (three emission, one ES large-trade) revert by editing the YAML
  back, live on the mount, effective on each process's next start.
- ⚠️ **The health gate's auto-rollback is STACK-WIDE, and with 28 commits landing at once that
  is the outcome to expect if anything crash-loops.** `deploy.ps1:36-39` is explicit: a
  crash-loop in NQ alone reverts GC and ES too, on the reasoning that all five images are built
  from one tree at one commit, so a crash in any of them condemns the commit rather than the
  container. **There is no partial success in this window.** Verified in the script rather than
  assumed, along with the `:rollback` tag and the `-Rollback` switch this section relies on.
- ⚠️ **Persisted browser settings do not roll back.** A migrated store stays migrated.
