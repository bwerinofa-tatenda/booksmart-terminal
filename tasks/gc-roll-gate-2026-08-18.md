# The volume-crossover roll gate: build log

Executing `docs/gc-roll-volume-crossover-plan-2026-07-23.md`. That document is the design
authority and is not re-argued here; this file is the progress log the AGENTS.md rule
requires, plus the corrections the plan's own premises need after four weeks.

> **STATUS: PHASE 1 NOT STARTED. Spec written, premises re-measured, nothing built.**
> **LAST UPDATED:** 2026-08-18, at the spec commit.
>
> **DONE**
> - Nothing built yet. This block exists from the first step, not from the first commit
>   of code, because the interruption this log survives can land before either.
>
> **NEXT**
> - Phase 1 step 1, RED: `tests/test_contract_state.py`, on no
>   `src/booksmart/core/contract_state.py`. Commit the red alone.
>   Verify: `$env:PYTHONPATH="src"; python -m pytest tests/test_contract_state.py -q`
>   fails on the missing module, and on nothing else.
>
> **DECIDED**
> - **Why this is being built now at all, when the implementation order files it under
>   tier 6, "deliberately not scheduled".** That tier names one trigger for this item and
>   only this item: *"it should be pulled forward if the frontend chain runs long."* The
>   frontend chain closed at `0b3ffa4`; tier 4 is closed to its C2 operator tail; tier 5's
>   one actionable item is in flight in the other session and the rest of that tier is
>   operator-blocked. So the trigger is met and this is the only unblocked, unclaimed work
>   left. It is also the only item anywhere in the order with a DATE on it: ES and NQ hit
>   the same premature-roll exposure in mid-September, which is about three and a half
>   weeks out. Recorded as **D278**.
> - **The whole backend lands INERT, and that is what makes it safe to build alone.** D10
>   gives `RITHMIC_CONTRACT_OVERRIDE` absolute precedence over the gate, and the GC service
>   is running with `RITHMIC_CONTRACT_OVERRIDE=GCZ6:COMEX` right now, measured from the
>   container rather than read from `.env.prod`. So phases 1 to 3 cannot move a live
>   contract while that pin stands, no matter what the gate concludes. **Removing the pin
>   is the operator's one-word step and is not part of this task**, per the standing
>   no-shadow-launch flag on anything that makes the system more active.
> - **Migration number is 0036, not the plan's 0023.** Head is `0035_heatmap_columns.py`
>   (`down_revision = "0034"`), and the `0023` slot the plan reserved has been
>   `0023_signal_attempt_error_message.py` for weeks. Nothing else about D6 moves.
> - **Commit per phase, deploy never.** The plan's "1 to 3 land as ONE backend unit" is a
>   DEPLOY constraint, not a commit constraint: the three are inert separately but only
>   coherent together. Red-first per phase, and no `deploy.ps1` run in this task.
>
> **OPEN**
> - none inside this task. The one decision that is the operator's is the override
>   removal, and it is stated above rather than carried as an open item, because nothing
>   here waits on it.

---

## 1. What the plan says that is no longer true

Three premises, all re-measured on 2026-08-18. None of them touches a design decision;
all three would waste a step if followed literally.

| The plan says | Measured today | Consequence |
|---|---|---|
| The mitigation in place is `RITHMIC_CONTRACT_OVERRIDE=GCQ6:COMEX` (`:8`) | `RITHMIC_CONTRACT_OVERRIDE=GCZ6:COMEX` on `booksmart-booksmart-1` | The Aug pin was itself the bug once GCQ6 expired and left GC dark for four days; it was repointed to December. The override tier is unchanged and D10 still holds |
| Migration `0023_active_contract_state.py` (D6, and the primary-files list) | Head is `0035`; `0023` is `0023_signal_attempt_error_message.py` | The new migration is **0036**, `down_revision = "0035"` |
| The context is GCV6 flagged over GCQ6 (`:3-6`) | That specific event is long past | The DESIGN is unaffected: it never depended on which pair collided. What carries the urgency now is ES and NQ in mid-September |

Everything else in the plan was checked against the tree and stands. `ContractCalendar`
is at `core/contract_calendar.py:65` and `get_next_contract` at `:356` (D2).
`ActiveInstrumentProvider._resolve_sync` has the five tiers D8 modifies
(`core/active_instrument.py:409-427`), `check_for_roll` is at `:370`,
`_on_feed_front_month_change` at `:443`, and `_last_instrument` is the field D8 repoints.
`commit_roll` does not exist, which is what D9 adds. None of
`core/contract_state.py`, `core/roll_gate.py` or
`frontend/src/features/chart/overlays/rollMarker.ts` exists.

## 2. The five phases, each with the check that closes it

Each phase is red first, in its own commit, then green in a second commit, then a
mutation pass on every guard the phase adds.

1. **Persistence and boot adoption.** Migration 0036 `active_contract`;
   `ActiveContractModel` in `core/models.py`; `core/contract_state.py` as the store; the
   boot seed order **override then persisted then recorded-max-volume then
   async-resolve**. Closes when the seed order is pinned by a test per tier, including
   the one that matters: a persisted row is ignored while an override is set.
2. **Provider gating.** The persisted contract becomes the authoritative answer below the
   override and above the bridge cache, in both `_resolve_sync` and the async path; roll
   firing is stripped out of `_on_feed_front_month_change`, which keeps logging;
   `commit_roll(new, *, source)` becomes the only live-mode transition. Closes when the
   existing push-to-roll assertions in `tests/test_active_instrument_bridge.py` have been
   rewritten to assert the opposite, which the plan's risk list says in terms is intended.
3. **The gate.** `core/roll_gate.py`: candidate from the calendar, both contracts' daily
   volume fetched on demand, strictly-greater in each of the last two complete settled
   sessions, wired to a DST-guarded daily cron plus one startup catch-up, live mode only.
   Closes when a single down-session is shown to break the confirmation, because that is
   the property D3 exists for and a two-session counter is easy to write without it.
4. **The roll broadcast.** A fresh HELLO on `_on_instrument_change`; `get_bars` honours an
   explicit `instrument`. Closes when a `get_bars` naming a contract returns that
   contract's bars rather than the active one; the plan marks this load-bearing and says
   do not descope it, because `BARS_lookback_hours=16` is under two sessions and the heal
   window would otherwise re-stitch the new contract's live bars onto the old one's
   history.
5. **The chart.** `useChartHistory` requests the confirmed contract and rehydrates on a
   contract change; the roll marker overlay. Closes on `npx tsc -b` and `npx vitest run`,
   never on `npm run build`, which writes straight into the live caddy mount.

## 3. Blast radius, and the one thing that is not mine

`core/models.py`, `core/active_instrument.py`, `core/contract_state.py` (new),
`core/roll_gate.py` (new), `alembic/versions/0036_active_contract_state.py` (new),
`main.py`, `websocket/server.py`, and the chart feature directory.

The migration is additive: one new table, no column dropped and no existing row touched,
so it is reversible by `DROP TABLE`. It is NOT applied to production by this task.

**What is not mine:** removing `RITHMIC_CONTRACT_OVERRIDE`. That is the step that lets
the gate decide anything at all, it makes the system more active on the live path, and
the plan's own first-deploy risk says to keep the pin through the first boot and remove
it only once the seed is proven. Everything up to it is built here.
