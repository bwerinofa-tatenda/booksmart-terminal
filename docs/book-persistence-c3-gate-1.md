# Book persistence, C3 steps 8 and 9 (schedule row 4) - final gate 1

```
STATUS: in progress
LAST UPDATED: opus leg complete and written in full, including all mutation runs
LEGS: opus: WRITTEN (this file, below). SECOND LEG: NOT DISPATCHED. This agent was invoked as a
      SINGLE STRONG LEG at max effort, which A-D33 as amended by D252 makes a valid shape. This is
      NOT a council. No Fable leg, no Codex leg, no scratch file for either. Read every finding
      below as single-model.
CONFIRMED: C3-1, C3-2, C3-3, C3-4, C3-5, C3-6, C3-7, C3-8, C3-9, C3-10 (see the findings table)
REFUTED:  R1 empty snapshot seeds a zero-level book; R2 the wire never carries update_type 3;
          R3 the journal-ingest failure is caused by this change; R4 a realistic clock-mixing bug
          in seed_state goes undetected; R5 the NATS-down early return in _handle_bridge_restart
          permanently loses the unseed
OUTSTANDING: nothing. Verdict below is final for this leg.
```

**Subject.** `798c2ed` (red test, alone) and `c219afa` (the code), plus the two follow-ups on the
same surface that landed before the gate ran: `7f00e30` (widens `test_delta_does_not_mark_seeded`)
and `b5c9be3` (drops the `sent` condition on the bridge-restart unseed). HEAD at review time is
`b5c9be3`.

**Spec.** `tasks/book-persistence-plan.md`, `### C3. Python side, live rollout`, steps 8 and 9, with
C-D7, C-D8 and C's success criterion 5, plus `docs/heatmap-poc-plan.md` D10 and D11, which C-D7
makes binding. The spec is FROZEN and was not edited by this gate.

**Shape.** SINGLE LEG, Opus, `max`. Not a council.

---

## Verdict

**FIX-FIRST.** One major, nine minors, no blocker. The code is correct as written on every path I
could reach; what fails the bar is the test set around it. Three of the five implemented triggers
have no test at all, verified mechanically rather than argued.

**Cull: 16 raw -> 10 verified, 6 refuted.**

---

## 1. Correctness against the spec

### Every test step 8 names is present, under its exact name

| Plan's name | Present | Asserts what the plan says |
|---|---|---|
| `test_snapshot_marks_seeded` | yes | update_type 3 -> `SEEDED`. Yes. |
| `test_delta_does_not_mark_seeded` | yes | update_type 7 on a fresh book. Yes, and widened at `7f00e30` to a full BEGIN/MIDDLE/END batch. |
| `test_mbp_clear_unseeds` | yes | update_type 1. Yes. |
| `test_mbp_no_book_unseeds` | yes | update_type 2. Yes. |
| `test_clear_unseeds` | yes | `clear()`. Yes. |
| `test_mark_unseeded_is_explicit` | yes | the hook itself, and that it does not empty `_levels` (D11). See C3-1: it does NOT assert that triggers 4 or 6 call it. |
| `test_state_escalates_to_unconfirmed_after_wait` | yes | Yes. |
| `test_state_returns_to_seeded_on_next_snapshot` | yes | Yes, and it is the one that pins non-absorption. |

### Every code site step 9 names is present

`OrderBook` fields `_seeded`, `_unseeded_since`, `_seed_generation`; methods `is_seeded()`,
`seed_state(now_mono)`, `mark_unseeded()`; `_seeded = True` only in the `_MBP_SNAPSHOT` branch;
`mark_unseeded()` in `clear()`, in the `_MBP_CLEAR`/`_MBP_NO_BOOK` branch, in `NatsFeed.subscribe`
(`nats_feed.py:400-401`), in `_handle_bridge_restart` (`:868-869`) and in `_on_instrument_change`
(`main.py:2225`). Trigger 5 is absent and the absence is documented in the field comment and the
commit body, which is what C-D8 requires.

### Premise checks that passed

- `update_type` reaches the book from the wire, not from a default. `nats_feed.py:1213` reads
  msgpack key **23**; `services/rithmic-bridge/src/Models/NormalizedTick.cs:103-104` is
  `[Key(23)] public byte MbpUpdateType`, set at `MessageRouter.cs:295` from Rithmic's own
  `book.UpdateType`. `main.py:6081-6085` passes it through explicitly. So the only branch that can
  seed the book is reachable on the live path.
- An empty `update_type == 3` frame cannot seed a zero-level book: `nats_feed.py:1237` discards any
  MBP frame with no bids and no asks unless the type is 1 or 2, so it never reaches
  `replace_mbp_levels`. (Refutation R1.)

---

## 2. Red before green, read from git

- `git show --stat 798c2ed`: **one file, `tests/feeds/rithmic/test_order_book_seeded.py`, new,
  162 insertions**. No source file. Test-only confirmed.
- Checked out detached at `798c2ed` in a scratch worktree and ran it:
  `ImportError: cannot import name 'SEED_WAIT_SECONDS' from 'booksmart.feeds.rithmic.order_book'`,
  1 error during collection. That is exactly the reason the commit body states.
- **Caveat, and it is why the mutations carry the weight here.** The red is a single collection-level
  `ImportError`, so it shows the API is absent and nothing more. It does not show that any individual
  assertion discriminates. See C3-3, C3-4 and C3-5 for the three assertions that turn out not to.

At `b5c9be3`: `8 passed` for the file, `59 passed` for `tests/feeds/rithmic`.

---

## 3. The mutations

Applied in a detached worktree at `b5c9be3`, reverted after each run, worktree confirmed clean
against `git status --porcelain` afterwards. Scope `tests/feeds/rithmic` (59 tests) unless stated.

### The implementer's named set, re-derived independently and confirmed

| # | Mutation | Result | Matches the report |
|---|---|---|---|
| NAMED 1 | move `_seeded = True` / `_unseeded_since = None` / `_seed_generation += 1` up beside `self._has_mbp_source = True` | **KILLED** by `test_delta_does_not_mark_seeded` (1 failed / 157 passed, run over all of `tests/feeds`) | yes |
| NAMED 2 | drop `mark_unseeded()` from the `_MBP_CLEAR` / `_MBP_NO_BOOK` branch | **KILLED** by `test_mbp_clear_unseeds` AND `test_mbp_no_book_unseeds` (2 failed / 57 passed) | yes |
| NAMED 3 | add `_unconfirmed_latch`, set on escalation, return `UNCONFIRMED` first thereafter | **KILLED** by `test_state_returns_to_seeded_on_next_snapshot` only; `test_state_escalates_to_unconfirmed_after_wait` still passed (1 failed / 58 passed) | yes, including the point that only the absorbing-state test discriminates |
| EXTRA D | also seed on `_MBP_END` | **KILLED** by `test_delta_does_not_mark_seeded` (1 failed / 58 passed) | yes, and it is dead without `7f00e30`'s widening |

Four of the seven reported mutations re-derived and confirmed. The brief asked for at least two.
EXTRA A, B and C were not re-run; they are structurally the same shape as NAMED 2 and are believable
on that basis, and nothing in the four I did run contradicts them.

### The mutations the implementer did NOT try

| # | Mutation | Result |
|---|---|---|
| M5+M6+M7 | delete `mark_unseeded()` from **all three call sites**: `NatsFeed.subscribe`, `_handle_bridge_restart`, `_on_instrument_change` | **SURVIVED THE WHOLE SUITE.** `PYTHONPATH=src python -m pytest tests -q`: **5698 passed, 27 skipped, 0 failed**, 606.98 s. |
| M8 | `mark_unseeded()` stamps `_unseeded_since` only when it is `None`, so a repeat trigger does not restart the escalation clock | **SURVIVED** |
| M9 | drop `self._unseeded_since = None` from the `_MBP_SNAPSHOT` branch | **SURVIVED** |
| M10 | escalation boundary `>=` becomes `>` | **SURVIVED** |
| M11 | `is_seeded()` answers off `_seed_generation > 0`, the cache beside the flag | KILLED, 4 tests |
| M12 | `seed_state()` drops the `if self._seeded` early return | KILLED, 2 tests |
| M13 | `SEED_WAIT_SECONDS = 30.0` becomes `5.0` | **SURVIVED** |
| M14 | `seed_state()`'s default clock becomes `0.0` instead of `time.monotonic()` | **SURVIVED** |
| M15 | `seed_state()`'s default clock becomes `time.time()` (a realistic clock-mixing bug) | KILLED, 4 tests |

M11, M12 and M15 are the "cache next to a guard" and "guard in front of a guard" probes the brief
asked for, and all three are killed, so the flag/counter and flag/stamp pairs are genuinely pinned
against each other. The surviving five are findings C3-1, C3-3, C3-4, C3-5 and C3-7 below.

---

## 4. Blast radius

Clean. `c219afa` is +108/-0 across exactly `src/booksmart/feeds/nats_feed.py`,
`src/booksmart/feeds/rithmic/order_book.py` and `src/booksmart/main.py`; `798c2ed` is +162/-0 on the
one test file; `7f00e30` is +14/-0 on the test file; `b5c9be3` is +4/-1 and the one deleted line is
its own, from `c219afa`, four commits earlier. No pre-existing logic deleted, no file touched outside
the four named. The one new import (`enum.Enum`) is used. No orphans.
`python -m ruff check src scripts tests` -> `All checks passed!`.

---

## 5. Findings

### C3-1 [opus] [MAJOR] all three live-path trigger call sites are unpinned

`src/booksmart/feeds/nats_feed.py:400-401`, `:868-869`, `src/booksmart/main.py:2225`.

**Problem.** Delete `mark_unseeded()` from all three and the entire suite still passes: 5698 passed,
27 skipped, **0 failed**. Triggers 4 (both call sites) and 6 are guarded by nothing.

**Why it is wrong.** C's success criterion 5 is explicit: *"each of the five implemented triggers
moves it out of `SEEDED` under its own test"*. Three of five have no such test.
`test_mark_unseeded_is_explicit` tests the **method**, and step 8's list describes it as *"the hook
triggers 4 and 6 call"*, so step 8 read alone is literally satisfied. That is precisely why per-phase
review passed and why this is a composition finding rather than a phase finding: the phase's own
checklist is green and the criterion the phase exists to serve is not. It is also the same defect
class the plan itself names as the reason C-D7 exists, at C-D7's rationale: *"rev 1's single reset
site left five triggers unpinned."* Row 4 has reduced five unpinned triggers to three, not to zero.

The exposure is real rather than notional. `b5c9be3` is a live-path behaviour change to one of these
exact lines, made four commits after the code landed, and **no test moved from red to green or green
to red when it was made**. A future edit to any of the three reverts the feature silently.

**Suggested fix.** Three tests, one per site, each driving the production path with a fake NATS
client and a real `OrderBook` seeded by a `update_type=3` call: `NatsFeed.subscribe` on a seeded
book leaves it `UNSEEDED`; `_handle_bridge_restart` does the same, **and does it when every
`publish` raises**, which is the case `b5c9be3` exists to cover and which nothing currently
exercises; and the roll site. `tests/integration/test_nats_feed.py` and
`tests/integration/test_nats_feed_status.py` already build the fakes the first two need.

### C3-2 [opus] [MINOR] `SEED_WAIT_SECONDS` is a second, non-configurable home for a number C-D11 already promises as a setting

`src/booksmart/feeds/rithmic/order_book.py:46`.

**Problem.** C-D11 defines `book_reseed_timeout_seconds`, default `30.0`, and justifies it in the
plan's own words as the value that *"matches POC D10's `seed_wait_ms = 30_000`"*. `SEED_WAIT_SECONDS`
is D10's `seed_wait_ms` again, hardcoded, in a different module, arriving one step earlier.

**Why it is wrong.** One specified quantity with two implementations, of which only one is reachable
by the operator. When step 11 lands, `BOOK_RESEED_TIMEOUT_SECONDS=10` will make the reseed give up
after 10 s while the book still reads `UNSEEDED` rather than `UNCONFIRMED` until 30 s, and nothing
will say so. Neither value is wrong today and nothing consumes either yet, which is why this is a
minor rather than a major, but it is much cheaper to reconcile now than after step 11 ships a knob
that half works.

**Suggested fix.** At step 11, feed `SEED_WAIT_SECONDS` from `Settings` as the default rather than
leaving two constants, or record explicitly in the plan's working notes that the render escalation
and the reseed timeout are deliberately separate quantities that happen to share a value.

### C3-3 [opus] [MINOR] the value 30.0 is pinned by no test, because both state tests derive their boundary from the constant

`tests/feeds/rithmic/test_order_book_seeded.py:143-145`, `:160`.

**Problem.** `SEED_WAIT_SECONDS = 30.0` -> `5.0` and the suite stays green (M13). The two state
tests assert at `SEED_WAIT_SECONDS - 0.5` and `SEED_WAIT_SECONDS + 0.5`, so they pin the *shape* of
the escalation and are blind to its *threshold*.

**Why it is wrong.** This is the exact failure mode the brief names and this repository has shipped
twice: a test derived from the implementation rather than from the requirement. The requirement is a
number with a stated derivation, D10's *"sized from §44.1's measured 0.6 s to 23.6 s seed latency,
clearing the measured worst case by 27 percent"*. Nothing holds the code to it.

**Suggested fix.** One line: `assert SEED_WAIT_SECONDS == 30.0`, with D10 cited, in the same file.

### C3-4 [opus] [MINOR] nothing escalates to `UNCONFIRMED` through the clock production will actually use

`src/booksmart/feeds/rithmic/order_book.py:227`.

**Problem.** Every test that reaches the escalation comparison passes an explicit `now_mono`. Every
test that calls `seed_state()` with no argument short-circuits earlier, on `_seeded` or on
`_unseeded_since is None`. So `now = time.monotonic()` is never exercised on the path that matters:
replace it with `0.0` and the suite is green (M14).

**Why it is wrong, and how far.** Partially refuted, and the refutation is worth stating because it
sets the severity. The realistic version of this bug, `time.time()` against a monotonic stamp, **is**
caught, by four tests (M15). What survives is only the direction that reads too small, which is the
direction in which the book never escalates and the heatmap therefore renders nothing instead of
rendering with an unconfirmed treatment. That is the fail-safe direction, so this is a minor.

**Suggested fix.** One test that calls `seed_state()` with no argument, after monkeypatching
`order_book.time.monotonic` forward past the wait, and asserts `UNCONFIRMED`. The `_freeze` helper
already in the file does most of it.

### C3-5 [opus] [MINOR] `self._unseeded_since = None` in the snapshot branch is unobservable

`src/booksmart/feeds/rithmic/order_book.py:291`.

**Problem.** Removing it leaves the suite green (M9), and the reason is structural rather than a
coverage gap: `seed_state()` returns `SEEDED` before it reads `_unseeded_since`, and the only writer
of `_seeded = False` is `mark_unseeded()`, which always restamps. So the assignment cannot change
any observable behaviour.

**Why it matters at all.** It is not a bug and I nearly cut it. It survives because it reads as
participating state and does not, which is a small trap for whoever wires Part A's sampler and
reaches for `_unseeded_since` to compute "seconds unseeded". Either delete it or say in the comment
that it is hygiene rather than mechanism.

### C3-6 [opus] [MINOR] `_seed_generation` has no reader, and it occupies the name trigger 5 needs

`src/booksmart/feeds/rithmic/order_book.py:88`, `:292`.

**Problem.** Nothing in `src/` reads `_seed_generation`. Its only readers are three assertions in the
new test file, reaching through the private name. C-D7 does name the field, so it is not
unrequested; but D10's only definition of a generation on `OrderBook` is trigger 5's, *"OrderBook
records the generation of the tick that last seeded it"*, which is a **connection** identity, and the
implementation makes it a count of this book's own seeds instead.

**Why it is wrong.** Two different quantities, one name, and the one that is built is the one nobody
consumes. The field comment does flag the divergence, which is why this is a minor and not worse, but
whoever implements trigger 5 arrives at an occupied name holding a plausible-looking integer.

**Suggested fix.** Either give it a reader now or rename it `_seed_count` and leave `_seed_generation`
free for the DTO field it is reserved for.

### C3-7 [opus] [MINOR] the restamping rule is a real choice and no test states it

`src/booksmart/feeds/rithmic/order_book.py:241`.

**Problem.** `mark_unseeded()` restamps `_unseeded_since` unconditionally, so two triggers inside the
wait window restart the escalation clock. Making it stamp only once leaves the suite green (M8).

**Why it matters.** The two behaviours differ on exactly the sequence the daily break produces:
`reset_market_runtime_state` calls `order_book.clear()` (`main.py:5480`) and the reopen calls
`feed.subscribe(...)`, so two triggers fire on one recovery. Under the code, the clock runs from the
subscribe; under the mutant, from the clear. The code's choice is the correct one, because D10 defines
`UNSEEDED` as *"a reset happened and no image has arrived **since**"*, and "since" is the most recent
reset. It is unpinned, and the anchor is the thing a later refactor would get wrong.

### C3-8 [opus] [MINOR] the change marks BEFORE the risky operation at one site and AFTER it at the other two

`src/booksmart/feeds/nats_feed.py:394-401` against `src/booksmart/main.py:2218-2228`.

**Problem.** The roll site marks first and `c219afa`'s own commit body argues for it: *"a failure
part-way through is exactly the case that must not stay stamped SEEDED."* Both `NatsFeed` sites mark
**after** `await self._nc.publish(...)`, which is not wrapped in `try`. A raising publish in
`subscribe()` propagates out of the loop with `_subscribed_instruments` already mutated and the book
still stamped as it was.

**Why it matters, and how much.** This is the same shape `b5c9be3` fixed one function away, still
open. It is a minor rather than a major because the reachable damage is small: on the reopen path
`clear()` has already unseeded the book, so `subscribe()`'s mark is redundant there for the flag and
load-bearing only for starting the escalation clock; and at startup a raising publish takes the whole
product down anyway. Note also the tiny window in the other direction: during the `await publish` the
drain task can apply a queued snapshot, and the mark then discards a seed that was just earned.

**Suggested fix.** Move `mark_unseeded()` above the `publish` in both `NatsFeed` sites, for the reason
the roll site already gives.

### C3-9 [opus] [MINOR] a book that has never been reset can never escalate, which is a function of history, not of condition

`src/booksmart/feeds/rithmic/order_book.py:223-226`.

**Problem.** `_unseeded_since is None` returns `UNSEEDED` unconditionally, so a book that has never
been reset stays `UNSEEDED` however long it goes without an image.

**Why it is wrong.** D10's whole correction is that the state is *"derived from the condition"* and
not from history; this branch is the one place it is derived from history. In production the startup
`subscribe()` closes it, so the consequence is confined to feeds that never call it: under
`FEED_MODE=synthetic` or `replay` the book is `UNSEEDED` (D10: render nothing, which D10 says is
correct and by design for synthetic) until a roll fires `main.py:2225` - which is **outside** the
`isinstance(feed, NatsFeed)` guard, so it runs on those feeds too - and 30 s later the same book
reads `UNCONFIRMED`, which D10 renders. So a synthetic heatmap renders nothing before a roll and
something after one.

**Suggested fix.** Either stamp `_unseeded_since` in `__init__` so construction starts the clock, or
put the roll's `mark_unseeded()` inside the `isinstance(feed, NatsFeed)` block. The first is better;
"the book has never held an image" and "the book lost its image" are the same thing to a renderer.

### C3-10 [opus] [MINOR] pre-existing, outside this change: an intermittent wall-clock flake in the journal suite

`tests/test_journal_ingest.py:1655`,
`TestARebuildSaysWhichRowsItTouched::test_derived_at_moves_when_a_position_is_rebuilt`.

**Problem.** My first full-suite run at `b5c9be3` reported **1 failed, 5697 passed, 27 skipped**; the
second reported **5698 passed, 0 failed**. The test passes alone and passes with its own module
(71 passed).

**Why it is not this change's, stated so nobody re-opens it.** `assert position.derived_at > first`
compares two wall-clock stamps taken microseconds apart, and Windows clock resolution makes equality
reachable. The file was last touched by `6e58137`, the journal feature commit; nothing in
`order_book.py`, `nats_feed.py` or `main.py`'s roll path is on its path. The C0 baseline at `ca4964b`
recorded 0 failed, so it is not a standing red and the AGENTS.md STOP condition does not fire. It is
recorded here because an intermittent red in the suite this plan measures against will be read as a
regression by the next phase that runs it.

---

## 6. Refuted, with the reason

| # | Claim | Why it did not survive |
|---|---|---|
| R1 | An empty `update_type == 3` frame stamps the book `SEEDED` with zero levels. | `nats_feed.py:1237` discards any MBP frame with no bids and no asks unless the type is 1 or 2, so an empty snapshot never reaches `replace_mbp_levels`. |
| R2 | The wire may not carry `update_type == 3`, so nothing would ever seed in production while every test passes. | msgpack key 23 on both sides: `nats_feed.py:1213` against `NormalizedTick.cs:103-104`, populated at `MessageRouter.cs:295` from Rithmic's own `book.UpdateType`. |
| R3 | The journal-ingest failure is a regression from this change. | Passes in isolation, passes in-module, passed on the second full run of the identical tree. Wall-clock strict-`>` comparison. Kept as C3-10, reclassified as pre-existing. |
| R4 | `seed_state()`'s untested default clock hides a realistic bug. | The realistic form, `time.time()` against a monotonic stamp, is killed by four tests (M15). Only the fail-safe direction survives. Kept as C3-4, downgraded to minor. |
| R5 | The NATS-down early return at `nats_feed.py:827-831` loses the unseed permanently, which contradicts `b5c9be3`'s own rationale. | It also skips `_last_subscribe_at = time.monotonic()` at `:860`, so the restart condition at `:963-967` still holds and the next status message re-fires the handler once NATS is back. Self-healing. |
| R6 | `_handle_bridge_restart` can fire repeatedly and hold the book out of `UNCONFIRMED` forever by restamping. | The handler sets `_last_subscribe_at` before it marks, which falsifies the condition that fires it. No sub-30 s repeat path exists on any of the five triggers; `_MBP_CLEAR` and `_MBP_NO_BOOK` are measured at zero occurrences in 166,671 (POC §48). |

---

## 7. What is missing, and what nobody asked for

**Missing.** Only C3-1: tests for triggers 4 and 6. Everything else step 8 and step 9 name is
present. Trigger 5's absence is correct per C-D8 and is documented in three places.

**Unrequested, and all of it defensible.** `SeedState` as a `str`-mixin `Enum` where the plan says
only that `seed_state` returns one of three states; the `now_mono: float | None = None` default where
the plan writes `seed_state(now_mono)`; and `b5c9be3` itself, which is a correction to `c219afa`
rather than new scope. The `str` mixin is worth one note for Part A, which will encode this flag:
`SeedState.SEEDED.value` and `json.dumps` both give `"SEEDED"`, but `str()` and f-string interpolation
give `"SeedState.SEEDED"` on Python 3.12. Log the `.value`.

---

## 8. Open questions

- Whether step 11 will reconcile `SEED_WAIT_SECONDS` with `book_reseed_timeout_seconds` (C3-2) is a
  decision for the plan, not for me, and the plan is frozen. Recorded rather than resolved.
- `_seed_generation`'s intended consumer (C3-6). C-D7 names the field and defines no reader; D10
  defines a reader for a different quantity of the same name. Neither document says what row 4's
  version is for.

## 9. What I verified, and what I could not

Run, with results:

- `git show --stat 798c2ed` -> one test file, 162 insertions, no source. Test-only red commit.
- Detached worktree at `798c2ed`, `PYTHONPATH=src python -m pytest tests/feeds/rithmic/test_order_book_seeded.py -q` -> `ImportError: cannot import name 'SEED_WAIT_SECONDS'`, 1 collection error.
- Detached worktree at `b5c9be3`, same file -> `8 passed`. `tests/feeds/rithmic` -> `59 passed`. `tests/feeds` -> `158 collected`.
- Full suite at `b5c9be3`, twice: `1 failed, 5697 passed, 27 skipped, 417 s` and `5698 passed, 27 skipped, 607 s`. Baseline for comparison is `tasks/book-persistence-baselines-2026-08-16.md`: 5680 passed, 27 skipped, 0 failed at `ca4964b`.
- `python -m ruff check src scripts tests` -> `All checks passed!`.
- Fifteen mutations, each applied to a scratch worktree and reverted, worktree confirmed clean afterwards. Table in section 3.

Not checked, and named rather than glossed:

- **No live or container measurement.** No product container was running and nothing here was observed against a real MBP stream. Every claim about the live path is read from source plus the plan's own recorded measurements.
- **`dotnet test` not re-run.** This host has no .NET SDK; row 4 touches no C#, so nothing here needed it.
- EXTRA A, B and C from the implementer's list were not re-derived. Four of seven were.
- The `_seeded` flag has **no production reader yet** in either part, so nothing downstream of `seed_state()` could be exercised end to end. That arrives at step 11 and in A2.
