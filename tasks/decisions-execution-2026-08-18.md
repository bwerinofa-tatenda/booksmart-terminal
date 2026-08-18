# Executing the 2026-08-18 decision sheet

> **STATUS: COMPLETE except decision 1, which is stopped on another session's working tree.**
> **LAST UPDATED:** 2026-08-18 08:40Z, after C2 passed and the autoheal task was re-enabled.
>
> **DONE**
> - Step 1: `BookSmartDockerAutoHeal` disabled. `Get-ScheduledTask` reports `Disabled`.
> - Step 2: `AI_VALUE_REJECT_ENABLED=true` appended to `.env.prod` at line 217, targeted,
>   without echoing the file. Redacted grep returns `217:AI_VALUE_REJECT_ENABLED=<redacted>`.
>   Binding proved directly: `AIConfig().value_reject_enabled` is `True` with the variable set
>   and `False` without it, so the name in the file is the name the code reads.
> - Step 3: `docker compose build rithmic-bridge` -> "Image booksmart-rithmic-bridge Built".
> - Step 4: recreated `rithmic-bridge` at 08:21:40Z, then the three product containers at
>   08:24:01Z with `--force-recreate --no-build`. The product image is untouched, so nothing
>   from the dirty working tree shipped.
> - Step 5, verified rather than assumed:
>   - Bridge resubscribed at 08:21:48Z: `subscription_ok` x3, `live_bar_subscription_ack` x3,
>     `options_underlying_subscription_ok` x10, and `docker ps` reports it healthy.
>   - Tick flow resumed on all three products within a minute of the recreate. Rows in
>     `public.trades` after 08:24:10Z: ESU6 25, GCZ6 16, NQU6 41, newest 08:25:05Z.
>   - The flag is present in all three product containers by `docker inspect`.
>   - No crash loop: all three sent a STARTUP market brief (ids 167611, 167612, 167613) and
>     zero `error` or `critical` lines across 400 log lines each. **The first run of that scan
>     was vacuous** and is recorded because it is the trap, not the finding: the pattern was
>     `"level":"error"` and these lines are `"level": "error"` with a space, so the empty result
>     meant the regex matched nothing at all. The re-run carries its own positive control, 241
>     of 243 lines matching as `info`, which is what makes the zero readable.
>
> - Step 6, C2: **PASS, at `delay_ms=500` only.** Detail in section 5, recorded as **D279**.
> - Step 7: `BookSmartDockerAutoHeal` re-enabled, `Get-ScheduledTask` reports `Ready`. The copied
>   probe was removed from the container. The window is closed.
> - Recorded: **D279** in `docs/work-inventory.md`; the D-G section and the operator list in
>   `docs/implementation-order-2026-08-15.md`; the outcome table in
>   `docs/decisions-open-2026-08-18.md`; the NATS host-route trap in `AGENTS.md`.
>
> **NEXT**
> - Nothing here. Six of the seven recommendations are carried out or recorded.
> - The one open item is decision 1, and it is not waiting on me. Re-run the section 2 pre-flight
>   once the other session commits or reverts `src/booksmart/core/`,
>   `alembic/versions/0036_active_contract_state.py` and `tests/test_contract_state.py`, then
>   `scripts/deploy.ps1`.
>
> **DECIDED**
> - **Decision 1, the product deploy, is STOPPED and is not attempted.** See section 2. It is
>   the only recommendation on the sheet I am not carrying out, and the reason is a fact that
>   appeared in the tree after the sheet was written.
> - Decisions 6 and 7 are vendor-portal actions with no local half left. They stay the
>   operator's by necessity, not by rule.
> - The autoheal scheduled task is disabled for the window and re-enabled in a `finally`,
>   because it restarts containers every 5 minutes and would race a deliberate recreate.
>
> **OPEN**
> - Decision 1 stays open until the other session commits or reverts its working-tree changes.

---

## 1. What the operator authorised

"continue with the recommendations, lets finish this", 2026-08-18, against the seven
recommendations in `docs/decisions-open-2026-08-18.md`.

| # | Recommendation | Disposition |
|---|---|---|
| 1 | Deploy T24 Layer 1, bundled | 🛑 **STOPPED**, section 2 |
| 2 | Apply `AI_VALUE_REJECT_ENABLED` | ✅ applied, live in all three containers |
| 3 | Soak window, yes with a start date | 📝 recorded, section 4 |
| 4 | D-G, authorise C2 | ✅ run, **PASS at 500 ms only**, section 5, D279 |
| 5 | C1 step 4, the bridge deploy | ✅ deployed and verified |
| 6 | D-E, rotate at iVolatility | operator, no local half remains |
| 7 | `.env.prod` disclosure, rotate the subset | operator, vendor portals |

## 2. Why decision 1 is stopped, measured rather than judged

The decision sheet said, and it was true when written, that a deploy would ship exactly the
T24 fix plus four chart commits with no migration pending. **That is no longer true.** Measured
immediately before acting:

```
git status --porcelain
 M src/booksmart/core/active_instrument.py
 M src/booksmart/core/models.py
 M tests/test_contract_state.py
?? alembic/versions/0036_active_contract_state.py
?? src/booksmart/core/contract_state.py
```

`scripts/deploy.ps1` builds the image from the **working tree** and then migrates from that
freshly built image. So a deploy right now would:

1. **Apply an untracked migration to the production database.**
   `0036_active_contract_state.py` is not in git. Once applied it bumps alembic's head, and if
   the session that wrote it then edits or renames the file, the database and the repository
   diverge with no way back short of a hand-written down-migration.
2. **Ship another session's mid-flight work.** `ActiveContractModel`, three new provider
   properties and a new `contract_state.py` module that nothing imports yet, committed against
   a deliberately RED test (`5f262dc`, "pin the boot seed order, red").

Neither is mine to take on their behalf, and the first is irreversible in the way that matters.

**What unblocks it, and it is one condition:** the other session commits or reverts
`src/booksmart/core/`, `alembic/versions/0036_active_contract_state.py` and
`tests/test_contract_state.py`. Then re-run the pre-flight and deploy. The T24 change itself is
committed, pushed and unaffected by the wait.

**Nothing else on the sheet depends on the deploy.** Decisions 2, 4 and 5 touch the env file,
the bridge image and the live Rithmic session, none of which is built from the dirty paths.

## 3. The order of operations, and why it is this order

One interruption window, because each restart costs 2 to 6 RTH minutes of tape through the
one-session history-plant limit.

1. **Disable `BookSmartDockerAutoHeal`.** It fires every 5 minutes and restarts containers; a
   deliberate recreate inside its window is a race.
2. **Append the flag to `.env.prod`.** No effect until a recreate.
3. **Build the bridge image** (`docker compose build rithmic-bridge`). Nothing live changes.
4. **Recreate, in one window:** `rithmic-bridge` first so tick flow resumes before the
   consumers come back, then the three product containers with `--force-recreate --no-build`,
   which picks up the flag and deliberately does NOT rebuild the product image from the dirty
   tree.
5. **Verify** before the probe: bridge `connected=true`, tick flow on all three products, the
   flag present in all three containers, no crash loop.
6. **Run C2** (`python scripts/probe_book_reseed.py`), which is decision 4 and is the only step
   that publishes a new command to the production Rithmic session.
7. **Re-enable the autoheal task**, in a `finally`, whether or not any step above failed.

## 4. Decision 3, the soak window

Recorded rather than executed, because it is a block of operator time rather than a command.
The standing recommendation was yes with a stated start date, and the sheet's refinement was to
start it after a few days of repaired tape. **That refinement is void: the repair is not
deployed and cannot be until decision 1 unblocks.** So the start date is a consequence of the
deploy, not of the calendar, and the honest form of the ruling is: yes, starting on the first
full session after T24 Layer 1 is live.


## 5. Decision 4, C2, and why its pass is conditional

Run inside the compose network against the production Rithmic session on `MESU6:CME`.

| run | `delay_ms` | leg 1, the control | leg 2, the deciding datum |
|---|---|---|---|
| 1 | 0 | image at +0.789 s | **no image**, and no other MBP messages either |
| 2 | 500 | image at +0.546 s | **image at +1.292 s**, 1238 bid / 771 ask |
| 3 | 0 | image at +0.734 s | **no image**, but **5 other MBP messages arrived** |
| 4 | 500 | image at +0.521 s | **image at +1.020 s**, 1248 bid / 759 ask |
| 5 | 100 | image at +0.519 s | **image at +0.618 s**, 1242 bid / 766 ask |

**Control 5 of 5. Zero delay 0 for 2, non-zero 3 for 3.** Runs 3 to 5 were the operator asking for the
probe again, and they changed the finding rather than confirming it.

⚠️ **Run 3 refutes what runs 1 and 2 were written up as saying, and the shape of the mistake is worth
keeping.** After run 1 I recorded that the stream never re-established, because that leg returned no
snapshot **and no depth updates at all**. Run 3 returned **5 depth updates and still no snapshot**.
So the subscription is live afterwards, run 1's silence was a thin micro tape, and **one observation
of an absence was carrying an inference it could not support**. The absence was real; what it meant
was not measured. The reproducible fact is narrower: **at zero delay the resubscribe takes effect and
no fresh image is delivered**, which is the worse of the two failures, because a live stream with a
book that was never re-imaged looks healthy from every angle a caller can see.

🔎 **Leading explanation, and it is the confound the probe's own docstring already describes for the
2026-08-12 attempt, now on the other side of the fix:** the subscribe reaches Rithmic before the
unsubscribe has been processed, so it lands as a duplicate on a stream Rithmic still holds live, which
is owed no image. **Run 5 is what lifts this above a story:** 100 ms is enough, so the threshold is
inside (0, 100] ms, which is a race and not a policy. Not directly proven; Rithmic's side is not
observable from here.

✅ **The bridge is cleared by its own timestamps, not by argument.** `nats.command_reseed` to
`rithmic.reseed_market_data` is **0.0016 s** at `delay_ms=0` and **0.5009 s** at 500, so the delay is
applied where it is meant to be and both frames dispatch identically. **C-D4 calls 500 ms a retry; it
is the required setting**, and C3 has to carry it.

Nothing running needs correcting for it today: `rg 'reseed|delay_ms' src/` returns only `reseed_svi`,
which is the SVI backfill and unrelated, so no Python publishes a `reseed` command yet.

**The host route does not work and fails in the shape of a hung probe.** `python
scripts/probe_book_reseed.py` from the host retry-loops on `TimeoutError` forever, because nats
declares `4222:4222` in compose but the running container publishes nothing. Measured: `docker compose
port nats 4222` answers `invalid IP:0`, `docker ps` shows a bare `4222/tcp`, `Test-NetConnection` is
false. The container was created 2026-08-12 and predates the ports block. It is written up in
`AGENTS.md` as a fourth member of the "indistinguishable from a real refusal" class.

**One thing appeared in the bridge log that this task did not cause and is not closing.** At 08:24:59Z,
right after the product recreate, `rithmic.live_bar_connection_error` reports `HISTORY_PLANT busy:
rp_code=[13, permission denied]`. That is the known one-session history-plant limit that every restart
pays, not a consequence of the probe, which ran seven minutes later.
