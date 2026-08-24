# Audit: is `RECORDER_ENABLED=false` a kill switch for the episode layer?

**Measured 2026-08-24 22:45Z** against `main` at the working tree's current revision.
**Answer: partly, and not in the way the claim needs.** It stops the episode layer
from *writing*. It does not stop it from *running*, it is not a fast lever, and it
takes the entire tape down with it.

## The claim under audit

Peer session `booksmart-terminal-ea` reported that session 68 decided to ship the
episode layer unguarded, on the grounds that the kill-switch chain was verified end
to end and so `RECORDER_ENABLED=false` is "a real lever if the episode layer
misbehaves on first live contact".

The write half of that chain is correct. The other three properties a lever needs
were not checked, and none of them holds.

## Finding 1: the write path does hold

`EpisodeRunner._record` calls `record_episode(event, batch_writer=self._batch_writer)`
(`src/booksmart/episodes/runner.py:258-260`), and `record_episode` returns before
queueing anything when the writer is absent:

```python
if runtime_flags.SEEDING_ACTIVE or batch_writer is None:
    return
batch_writer.add(TABLE_KEY, episode_event_to_row_dict(event))
```

`src/booksmart/episodes/store.py:34-36`. That short-circuit is real, and
`RECORDER_ENABLED=false` does reach it: `batch_writer = writer if
settings.recorder_enabled else None` at `src/booksmart/main.py:1901`. No episode row
is written. This finding confirms the peer's chain as far as it goes.

## Finding 2: it does not stop the episode layer running

`EpisodeRunner` is constructed unconditionally at `src/booksmart/main.py:2627` and
subscribes to the event bus unconditionally at `:2633`. There is no flag in front of
either call, and `grep -i episode src/booksmart/config.py` returns nothing at all, so
no `EPISODE_*` setting exists. With `RECORDER_ENABLED=false` the detector still
receives every event, still allocates, and still runs `StopRunReclaimDetector` on the
hot path. Only the terminal `add` is suppressed.

That matters because of what "misbehaves on first live contact" usually means. An
unhandled exception in the detector, a runaway allocation, or a hot-path cost that
starves the loop are all untouched by this flag. It suppresses rows, not execution,
and rows are the one failure mode that is cheap to clean up afterwards.

## Finding 3: it is not a fast lever

`RECORDER_ENABLED` is set nowhere. It is absent from `docker-compose.yml`, absent
from `.env.prod` (a redacted grep returns only `RECORDER_MBP_ENABLED`, at `:37`), and
absent from the environment of `booksmart-booksmart-1`. It therefore falls through to
its default, `recorder_enabled: bool = True` at `src/booksmart/config.py:533`.

⚠️ **A grep for the upper-case key returns nothing in `docker-compose.yml` and that
is a false negative worth naming**, because the file does discuss the setting: the
comment at `:48-49` explains `wants_recorder` as "recorder_enabled or
heatmap_store_enabled", in lower-case prose. Confirming the key is unset takes a
case-insensitive search. I made this exact mistake while checking my own draft.

So pulling it is not a flip of an existing value. It is an edit that introduces the
key, and both available homes take effect on a **container recreate**: a compose
`environment:` entry by definition, and an `.env.prod` key because a container reads
`env_file` only at create (D305). There is no live path, and the two live bind mounts
that would offer one, `config/` and `skills/`, do not carry this setting.

A recreate is not free here. Section 8.13a of `docs/market-dynamics-ledger.md`
measures the cost twice: `MinuteBarATR` needs 15 contiguous 15-minute buckets of live
tape, so a recreate opens a 3 h 45 min window in which ATR is unavailable, and
emission is itself conditional on ATR. The lever costs signals for most of a session.

## Finding 4: the blast radius is the whole tape, not the episode layer

`batch_writer` is not the episode layer's writer. It is the data path's switch, and
`main.py:1845-1847` says so explicitly. Measured: 33 `batch_writer` gates across four
files, 28 of them in `main.py`. Setting it to `None` drops, among others, signal
events, SVI metrics and alerts, delta updates, absorption, sweeps, liquidity markers,
refills, key levels and regime, hedging pressure, UOA, large trades with their
follow-through, startup backfill recovery, the daily coverage audit, regime-watch
persistence, and the clusterer checkpoints.

⚠️ **This is a condition the repo has already been through, from the other
direction.** `main.py:1800-1803` records that when `postgres_ready` stayed False for
the life of a process after an auto-heal restart, `_build_recorder_stack` returned an
empty stack and "the roughly twenty-five `batch_writer is None` gates downstream then
dropped the whole" tape. That is the 30-hour persistence outage. Using
`RECORDER_ENABLED=false` as an episode kill switch reproduces that outage
deliberately, to suppress one table.

## What this changes

Nothing about whether the episode layer should ship, which is not this audit's
question and is not mine to rule on. What it changes is the safety argument attached
to that decision. The lever named in it is slow, blunt, and does not stop the code
whose misbehaviour it is meant to contain.

If a real lever is wanted, it is a dedicated flag read at the `EpisodeRunner`
construction site so that `subscribe` is skipped, and it belongs to whoever owns that
layer. That is a design call on another session's in-flight work, so it is reported
here rather than implemented.

## Commands

```
grep -rn "recorder_enabled" src/ --include=*.py
grep -rn "batch_writer" src/booksmart/episodes/
grep -i episode src/booksmart/config.py          # no matches
grep -n "RECORDER" .env.prod | sed 's/=.*/=<redacted>/'
docker inspect booksmart-booksmart-1 --format '{{range .Config.Env}}{{println .}}{{end}}' | grep RECORDER
```
