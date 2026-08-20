# Deploy health sweep, 2026-08-05

Run immediately after the value-area participation floor deploy (`4a9cf80`). The question asked was
"what would affect the app in production if we deploy now".

**Verdict: no confirmed high-impact defect.** Nothing was fixed because nothing that was found is both
confirmed and broken. Every finding is recorded below with the evidence that placed it, including the
hypotheses that were ruled out, so the next session re-measures instead of re-arguing.

## The probe

Five gates, each one command, each repeatable.

```bash
# static
PYTHONPATH=src python -m pytest tests -q -p no:randomly
python -m ruff check src scripts tests
git status --porcelain --untracked-files=no
PYTHONPATH=src python -m alembic heads

# live
docker compose -f docker-compose.yml --env-file .env.prod -p booksmart ps
docker compose -f docker-compose.yml --env-file .env.prod -p booksmart \
    logs --no-color --since 20m <service> | grep -v '"level": "info"'
```

One trap worth recording: the first census grepped `'"level": "error", "event": ...'` and returned
empty, which reads as a pass. The real key order is `event` first, `level` second, so the pattern could
never match. A check whose pass condition is empty output has to be proven able to produce a hit before
its silence means anything. The corrected census is the one above.

## Confirmed healthy

| Gate | Result |
|---|---|
| Test suite | 5219 passed, 27 skipped, 409s |
| Ruff, `src scripts tests` | All checks passed |
| Tracked working tree | clean, nothing uncommitted would ship |
| Alembic | single head `0028`, sprint added no migration |
| Containers | all 8 running |
| Resolved gate in-container | GC 8, ES 5, NQ 6 |
| Product services, 20m non-info | 3 lines, all covered below |
| Watchdog | healthy. It logs only on failure, so its silence is the pass |

The watchdog point is worth stating because its two-lines-then-silence looks like a wedge.
`monitoring/watchdog.py` has `_CHECK_INTERVAL = 60` and every log site inside the loop is
warning/error/critical. Silence is the healthy state, established by reading the loop rather than by
assuming.

## Findings, triaged

### 1. Bridge evicts the live-bar client during boot backfill. KNOWN, SELF-HEALED. Not a blocker.

Twelve reconnect attempts in the first seven minutes after the recreate, backoff climbing to 70s, only
3 `live_bar_subscription_ack` against 7 `live_bar_forced_logout`. The cause is in the exception itself:

```
BookSmart.Rithmic.HistoryPlantBusyException: live-bar HISTORY_PLANT busy:
rp_code=[13, permission denied]   at LiveBarClient.RunAsync ... LiveBarClient.cs:line 140
```

The boot backfill and the live-bar client both need HISTORY_PLANT, Rithmic permits one session, and
the replay login wins. This is the already-recorded defect: `HistoryPlantClient.cs:36` asserts ">= 2
permitted" and that is wrong. The fix is half-built and paused.

It was not treated as a blocker because it resolves itself, and that was measured rather than assumed:

- Backfill is converging, not looping. 94 commands parsed, **0 repeated `(symbol, start_ssboe)`
  windows** out of 94 distinct, spans collapsing from ~270s to 1s as it reaches the present.
- The control: a later window contains `rithmic.live_bar_session_stable_backoff_reset` and zero further
  attempts. The steady state does not have the symptom; the restart does.

Cost is the recorded 2 to 6 RTH minutes of live-bar darkness per restart, which this restart exceeded
(roughly 15 minutes), but it is bounded and it clears. Unchanged conclusion: the durable fix belongs to
the paused bridge workstream, not to a deploy sweep.

### 2. `recorder.batch_write_failed table=uoa_events rows=12`. UNREPRODUCED, evidence destroyed.

Seen once before the recreate. It did not recur in any window sampled after. The traceback is
unavailable because the container it was logged in has been replaced, and `exc_info=True` means the
root cause was in exactly the text that is now gone.

Three hypotheses were raised and all three were **ruled out**, each by one command:

1. *Row dict versus column mismatch.* Refuted. All 19 keys emitted by `uoa_event_to_row_dict`
   (`core/models.py:755`) exist as columns on `UOAEventModel` (`core/models.py:460`).
2. *Duplicate primary key from the boot replay.* This was the strongest story: `event_seq` is a
   per-process in-memory counter (`uoa/detector.py:131`) that resets on restart while the seeder
   replays trades, so a replayed event could collide on `(ts, symbol, signal_type, event_seq)`.
   Refuted: `uoa_events` takes the `else` branch in `_write_insert` and gets
   `on_conflict_do_nothing()` (`recorder/batch_writer.py:375`), so a duplicate cannot raise.
3. *Numeric overflow or infinity on a ratio.* Refuted. Every division is guarded by a positive
   denominator check (`detector.py:403, 485, 487, 553, 555`; `snapshot_adapter.py:245`).

What *is* confirmed, structurally, and matters if this recurs: the per-table batch is one transaction
by design (`batch_writer.py:337-340`), so **one bad row discards all twelve**, at WARNING level. That
is not silent data loss, because `on_loss` is wired (`recorder/coverage.py:57`) and the gap lands in
coverage, but the row content is gone.

Next step when it recurs, and it must be done before any container recreate: capture the traceback.

```bash
docker compose -f docker-compose.yml --env-file .env.prod -p booksmart \
    logs --no-color --since 24h booksmart booksmart-es booksmart-nq \
  | grep -A 30 batch_write_failed > tasks/uoa-batch-write-traceback.txt
```

### 3. `Calendar fetch got HTTP 429, retrying in 60s / 300s`, NQ only. BENIGN.

Upstream rate limit, retried with escalating backoff, no error followed. No action.

### 4. `Options pipeline skipped (degraded): spot_source=stale`. NEEDS A MARKET-HOURS RECHECK.

One occurrence. The sweep ran at 21:27 UTC, which is 17:27 ET, inside the CME 17:00 to 18:00 ET
maintenance break, so a stale spot is the expected reading and this is very likely benign. It is
recorded rather than dismissed because the window could not distinguish "stale because the market is
shut" from "stale because the spot source is broken". Re-run the non-info census during RTH; if the
line persists with the market open, it is real.

## Corrections to the earlier record

- **WP10 B1 is already fixed.** It was handed back at the end of the sprint as an open live question on
  the grounds that ES and NQ discovery would address gold contracts while `features.uoa` is true. That
  is stale. `products/base.py:335 candidate_monthly_contracts` ("council B1a de-gold") and
  `products/base.py:361 settlement_contract` ("council B1b") both exist and are discovered by `getattr`
  from `NatsOptionsFeed`, with GC keeping its own OG derivation. `tests/test_wp10_fix_b_esnq.py` covers
  it. No further action.
- **`seed.uoa_failed` was a misquote.** No such event name exists in the tree. The real seeder events
  are `seed.uoa_skipped: dependency unavailable` and `seed.uoa_replayed`
  (`backfill/seeder.py:444, 529`). Neither appeared in any window sampled today. The earlier note
  should not be carried forward as an observed failure.

## Blocked probes

❌ **NEITHER OF THESE IS BLOCKED, AND THE SECOND ONE MATTERS. Re-measured 2026-08-20.** Both were
named honestly on 2026-08-05 rather than substituted with inference, which was right; the label then
outlived the refusal it described and nothing re-tested it. `AGENTS.md` re-measured production DB
reads as **runnable** on 2026-08-13, a fortnight ago, in the same entry that explains why a refusal
and a wrong database name look identical from the error text.

- ~~`docker compose exec booksmart python -m alembic current`~~ ✅ **RUNS, and it answers `0037
  (head)`.** The reasoning under it is superseded rather than wrong: local heads resolved to a single
  `0028` when this was written, and the chain has moved nine revisions since. The inference offered
  in its place ("consistent with the chain being applied but not the same as reading it") was
  correct and unnecessary.
- ~~Production DB reads generally~~ ✅ **RUN.** The documented form is
  `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d
  booksmart -c "..."`. Note the database is `booksmart`; a probe naming `booksmart_data` as the
  database fails and reads as a permission block, which is one of the ways this label survived.
  🔑 **The consequence is the reason this correction is worth making at all: this line is what still
  parks ruling 9 (`context_payload` capture, dark on all three products since 2026-07-30 14:50Z),
  which ruling 12 elevated to the top of the queue.** It has therefore been sitting behind a
  non-blocker for a fortnight. **Picked up and DISCHARGED the same day, 2026-08-20, as D320**, and
  the outcome is worth stating here rather than only in the ruling: the capture never broke, the
  outage was real but ran 2026-07-30 15:00Z to 2026-08-04 06:00Z and self-resolved 16 days ago, and
  the 761 stub rows are all `PIPELINE_ERROR` at `NO_CURRENT_SPECIALIST_BIAS`, which is the capture
  site recording faithfully rather than failing. Ruling 9's own test could not have found any of
  that, because `context_payload` is `bytea` and it prescribed `count()`, which reads a 141-byte
  stub as healthy. Full record in `tasks/va-trigger-state-2026-08-05.md` ruling 9, and in D320.

## Probe trap: how to verify the participation gate without getting a false answer

Recorded because it produced a false reading during this sweep and would read as a live defect.

`load_volume_profile_config()` takes `template: AnalysisTemplate | None = None`
(`config.py:836`). Called bare, `section` is `None`, `_pick` falls through to the dataclass default,
and **every product returns 8**, which is GC's value. Production does not call it that way: it calls
`load_volume_profile_config(analysis_template)` at `main.py:1932`, with the template resolved from the
profile at `main.py:1609`.

So a bare in-container probe reports "ES and NQ are both 8, the per-product values did not ship". That
is an artefact of the probe. The correct probe reproduces the runtime's own resolution:

```bash
docker compose -f docker-compose.yml --env-file .env.prod -p booksmart exec -T <service> python -c "
from booksmart.products.profiles import load_profile_from_env, resolve_path
from booksmart.products.templates import load_template
from booksmart.config import load_volume_profile_config as L
p = load_profile_from_env()
t = load_template(resolve_path(p.instance.template))
print(p.instance.product, p.instance.template, L(t).min_occupied_bins)
"
```

Verified 2026-08-05 against the running stack:

```
GC | config/templates/gc-default.yaml | 8
ES | config/templates/es-draft.yaml   | 5
NQ | config/templates/nq-draft.yaml   | 6
```

Note the template paths in that output. They are the second half of the check, because ES and NQ
resolve the `-draft` files while GC resolves `-default`, and an edit aimed at the wrong file ships
inert. Printing the path alongside the value is what distinguishes "the value is right" from "the value
is right in the file the runtime actually reads".

If Git Bash is the shell, `exec` needs `MSYS_NO_PATHCONV=1` or a container-absolute path like
`/app/...` is rewritten to `C:/Program Files/Git/app/...` and the command fails on a missing file,
which looks like a broken container rather than a mangled argument.

## Not deploy-relevant, noted once

Untracked junk sitting in the repo root: `.coverage`, `du.exe.stackdump`, and a root-level
`node_modules/` distinct from `client/node_modules`. None affects the image, since `scripts/` and these
paths are not copied in. Left alone under the do-not-clean-what-you-did-not-touch rule.
