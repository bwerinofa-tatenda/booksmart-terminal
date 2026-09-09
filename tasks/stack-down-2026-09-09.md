# The whole stack has been down since 2026-09-08T23:03Z: incident

Discovered by me, not reported. A `docker compose exec` probe for an unrelated diagnosis answered
`failed to connect to the docker API at npipe:////./pipe/dockerDesktopLinuxEngine`. That is not a
permission block and not the intermittent Bash no-op; the Docker daemon is genuinely absent.

```
STATUS: RECOVERED. All 8 containers up and healthy, GC seeded clean, briefs emitting again.
LAST UPDATED: 2026-09-09 05:19Z
OWNER: main session
OUTAGE: 2026-09-08T22:54:45Z (last healthy) to 2026-09-09T05:15:51Z (options feed connected).
        6 h 21 min, on a Wednesday, across the whole Asian session and most of the European one.

DONE:
  - Measured the outage. `Get-Process *docker*` returns NOTHING, so no daemon, no containers.
  - Cause established from the Windows event log, not inferred: event 1074 at 2026-09-09T01:03:26
    local (2026-09-08T23:03:26Z), "The process C:\WINDOWS\servicing\TrustedInstaller.exe has
    initiated the restart of computer DESKTOP-KDNVJIF on behalf of user NT AUTHORITY\SYSTEM for the
    following reason: Operating System: Upgrade (Planned)". A Windows Update reboot. There is a
    second, earlier 1074 at 00:59:10 local from MoUsoCoreWorker.exe, "Service pack (Planned)", so
    the update took the machine down twice.
  - Bounded the outage from the autoheal state file, C:\booksmart-logs\docker-autoheal-state.json:
    `lastHealthyUtc` is 2026-09-08T22:54:45Z. The host went down 9 minutes later. So the stack has
    been dark since 22:54:45Z at the latest, which is 6 hours 18 minutes as of 05:13Z, across the
    whole Asian session and most of the European one on a Wednesday with markets open.
  - Established why nothing recovered it, and it is BY DESIGN rather than a defect.
    C:\booksmart-logs\docker-autoheal.jsonl:7523, :7525 and :7527 each read
    `{"event":"skipped","probes":"error,error,error","reason":"Docker Desktop is not running -
    treating as deliberately stopped, not a wedge"}`. The autoheal task distinguishes a stopped
    Docker Desktop from a wedged container and refuses to fight an operator who stopped it. Correct
    in general and wrong here, because nobody stopped it: Windows Update did.
  - Established that the scheduled task itself did not run for six hours. The log jumps from a
    run-start at 2026-09-08T22:54:45Z (:7521) straight to 2026-09-09T04:59:46Z (:7522), so nothing
    probed between the reboot and the operator's login this morning. `schtasks /Query` shows the
    task Ready with a next run time, so it is healthy now.
  - Issued `Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"` at 05:12:50Z.
  - CONFIRMED RECOVERED. All 8 containers up at 05:13:10Z; timescaledb, nats and rithmic-bridge all
    report `healthy`. The three product containers crash-looped twice first, at 05:14:14Z and
    05:15:17Z, on `RuntimeError: Refusing to start the recorder with no database.
    postgres_ready=False after wait_for_postgres`. That is the DESIGNED fail-fast, not a fault: the
    restart policy retried until Postgres passed its healthcheck, and the third attempt connected at
    05:15:28Z. GC then went NATS connected 05:15:29Z, options feed connected 05:15:51Z.
  - CONFIRMED they STARTED rather than were RECREATED, which is what proves the staged `.env.prod`
    edit did not fire. Every `.Created` is unchanged (2026-09-07T06:29 for the five product
    containers, 2026-08-14 and 2026-08-12 for timescaledb and nats) while every `.State.StartedAt`
    is 2026-09-09T05:13:10Z.
  - CONFIRMED the startup seed ran and every suite passed: `seed.start` 05:17:34.162Z,
    `seed.complete duration_seconds=4.440 suites_failed=0` 05:17:38.601Z, with
    `seed.trade_stats replay_rows=39644 svi_buckets=197`, `seed.large_trades_restored alerts=10`,
    `seed.clusterer_restored checkpoints=8`, `options.oi_seeded strikes=490` and
    `seed.uoa_replayed trades=388 adv_rows=17946`.
  - SETTLED what is staged in `.env.prod`, names only, and it is BENIGN. Exactly one key:
    `JOURNAL_SERVER_TIMEZONE`, present in the file and in no container, so it is an ADDITION and
    changes nothing that is currently set. It is the MT5 trade-journal work (D536, zone
    Europe/Athens) from the other session. Every other apparent difference cleared as a permanent
    compose pin: `DATABASE_URL`, `NATS_URL`, `WS_AUTH_ENABLED`, `WS_AUTH_SECRET`,
    `WS_AUTH_PASSPHRASE_HASH` and the three `*_TELEGRAM_BOT_TOKEN` keys are all set in the service's
    own `environment:` block, which BEATS `env_file` (docker-compose.yml:27-41, :105-119, :162-176,
    :261-265, :299-304). The three bot tokens are deliberately blanked there because the real token
    is interpolated into `TELEGRAM_BOT_TOKEN`, so they disagree permanently and by design.

DECIDED:
  - Start Docker Desktop rather than hand it over. The premise autoheal is declining on is FALSE
    here, measurably: the event log says Windows Update, not an operator. Restoring a stack that an
    unattended update knocked over is restorative and reversible, and every minute costs tape.
  - Do NOT run `docker compose up -d`, and do not recreate anything, until the staged `.env.prod`
    question below is settled. Containers restarted by the daemon after a reboot START, and a start
    does not re-read `env_file`; `up -d` can CREATE, and a create detonates whatever is staged.

OPEN:
  - Whether Docker Desktop should start on boot at all. It did not after this update, and the
    scheduled autoheal task did not run either between the 23:03Z reboot and the operator's login at
    04:59Z, so for six hours NOTHING was watching. That pair is the actual exposure: the outage was
    not caused by a bug in anything we own, and nothing we own could have caught it. This is the
    operator's call and it is the one recommendation in this file. See below.
  - `JOURNAL_SERVER_TIMEZONE` stays staged. It is benign and additive, so there is no reason to
    force a recreate for it; it lands on the next deploy. Recorded here so nobody re-derives it.

NEXT: nothing blocking. The stack is healthy and the GC open-interest diagnosis is unblocked; that
work continues in tasks/gc-oi-dark-2026-09-08.md, which this restart supplied fresh evidence for.
```

## The recommendation, and it is the only one here

**Two independent guards were both absent for the same six hours, and neither absence is a defect in
anything this repo owns.** Docker Desktop does not start on boot, and the autoheal Scheduled Task
does not run without an interactive login. Either one alone would have covered this: Docker Desktop
starting on boot would have brought the stack back at 23:05Z, and an autoheal task running as a
service would have at least recorded the outage as it happened rather than six hours later.

⚠️ **And note the failure mode is worse than "nothing ran", because autoheal's own logic would have
declined anyway.** Its three post-login runs each wrote
`"reason":"Docker Desktop is not running - treating as deliberately stopped, not a wedge"`. That
rule is correct as written and must not simply be inverted: an autoheal that starts Docker Desktop
whenever it finds it stopped will fight an operator who stopped it on purpose, which is the exact
scenario the rule was written for. If this is worth closing, the discriminator is available and
cheap, and it is the one this diagnosis used: **a reboot since `lastHealthyUtc` means nobody stopped
Docker, the machine did**, readable from event 1074 or from `LastBootUpTime`. That is a real change
to a production watchdog, so it is the operator's to authorise rather than mine to take.

## Why this is worth a file rather than a line in a report

Three things here are each recoverable only from a source that rotates or resets, and two of them
would have been gone by tomorrow.

The **cause** is in the Windows event log, which rolls. The **bound on the outage** is
`lastHealthyUtc` in a state file that the next successful heal overwrites: the moment the stack
comes back healthy, the only record that it was ever down for six hours is this file and the JSONL.
And the **staged `.env.prod` edit** stops being detectable the instant anything recreates a
container, because the discriminator is a timestamp comparison and a recreate resets the side that
made it visible. That is the same shape as the `ctime` trap: the measurement destroys itself.
