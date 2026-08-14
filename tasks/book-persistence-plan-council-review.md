# Final adversarial gate: `tasks/book-persistence-plan.md`

**Two-model council. Both legs ran.** Leg 1 (opus) was completed blind and written down before any
Codex output was read. Leg 2 was `gpt-5.6-sol` at effort `high` via `codex-companion.mjs`, dispatched
read-only, run to completion in the background (exit 0). Leg 3 was adversarial consolidation, in
which every finding from both legs was tested by trying to refute it against the code and the running
system.

Date: 2026-08-14. Subject at 737 lines, 59,876 bytes.

---

## TOTAL FINDING COUNT: 36

**10 blockers, 14 majors, 12 minors.**

That number is the count of verified findings. It is stated here so it cannot be reconstructed later
from a grep that matches only headings; a previous review of the heatmap plan was miscounted exactly
that way. If you later read a smaller number anywhere, this one is right.

## VERDICT: REJECT

Not "needs fixes". Three separate load-bearing mechanisms in this plan do not work as described, and
each is on the critical path of the part that contains it:

- **Part A cannot deliver its data to a client.** The wire it specifies cannot traverse the reply
  path it names (B1).
- **Part C's conditional cannot make its decision.** The check runs before the thing it measures is
  running (B2), and the flag it reads goes stale on three separate real events (B3).
- **Part C's first test cannot be written.** The seam it assumes does not exist in the bridge and
  cannot be created without a refactor the plan does not schedule (B6).

Each of those is independently sufficient to stop the phase that owns it. Beyond that, two arithmetic
claims that the plan uses to argue it is safe are wrong in opposite directions (B5, B10), and the two
control documents together leave the stated goal unowned (M14).

This is fixable. Nothing here says the design is wrong; C's lever and A's store both look like the
right shapes. What is wrong is that the plan asserts a set of mechanisms it did not check, which is
precisely the failure the brief warned about.

---

## The cull

Adversarial verification, stated in full so the rate is visible.

| | raw | refuted | unsettled | surviving |
|---|---|---|---|---|
| opus leg | 30 | 7 | 0 | 23 |
| codex leg | 27 | 1 | 2 | 24 |
| **union** | **57** | **8** | **2** | **47** |

47 surviving items collapse across 11 duplicate pairs into **36 distinct findings**.

**Refuted by opus, against itself (7).** Each of these was a finding I had written down and then
killed by running the check:

1. "The BatchWriter needs per-table `on_conflict` branching for the new table." Refuted:
   `recorder/batch_writer.py:437-438` already ends in `else: stmt = stmt.on_conflict_do_nothing()`,
   so a new table needs no branch.
2. "`reconcile_retention_policies` only adjusts existing policies, never creates one." Refuted:
   `main.py:1134-1146` creates when absent.
3. "Timescale will refuse `ON CONFLICT` against compressed chunks." Refuted for 2.26.1.
4. "C2's probe would contaminate `minute_bars` with MESU6." Refuted: `feeds/bars/feed.py:126`
   subscribes on an exact subject.
5. "C2's probe risks a HISTORY_PLANT forced logout." Refuted: `LiveBarClient.OnSubscribe`
   (`LiveBarClient.cs:224-232`) sends template 200 on the socket that is already open; it does not
   open a competing login. The collateral is real but it is a different collateral, and it survives
   as M11.
6. "§62.2's deployment claim is stale." Refuted, and the plan is exactly right: the image is dated
   2026-08-14T05:55:00Z, which postdates both `cef154e` (2026-08-13T22:10:04Z) and `c935b0b`
   (2026-08-13T23:00:47Z), and the container `.Created` of 2026-08-14T08:26:50Z matches the plan
   verbatim. Checked with `docker inspect`, per the AGENTS.md rule about `.Created` rather than the
   uptime column.
7. "The sizing formula omits the 32-byte frame header." Refuted in favour of the codex finding: the
   plan stores the bytea as the payload only, so `72 + 6N` is right. The real defect is a different
   one and it survives as M7.

Two more of my own minors died during consolidation and are worth naming because both were the kind
of claim this gate exists to stop:

- "The plan uses wrong module paths throughout." **False.** `grep -n "order_book" tasks/book-persistence-plan.md`
  returns nine citations and every one is a bare filename with a correct line range. The plan never
  writes a wrong directory. The real, much smaller defect survives as m3.
- "C-D9 puts `book_reseed.py` in the wrong directory." **False.** `src/booksmart/feeds/` exists and
  holds `nats_feed.py`, so `feeds/book_reseed.py` sits next to its caller. Defensible placement.

**Refuted from the codex leg (1).**

- Codex M2, "C1's bridge restart verifies only `connected=true` and does not confirm the three
  products resume". Refuted: `feeds/nats_feed.py:773-812` is a dedicated `_handle_bridge_restart`
  that re-publishes the subscribe payloads for every tracked instrument. Recovery is automatic. A
  residue survives as m11, and, more importantly, reading this code produced one of the strongest
  findings in the report (it is the third leg of B3).

**Codex claims moved to open questions (2).** Codex M4 (tier bucket identity across a sampler stall)
and Codex M8 (no pre-change test baseline) could not be settled to a standard I would report as
verified. M8 is close enough to actionable that it appears as m12; M4 is in the open questions.

**Codex leg limitations, disclosed.** Codex reported that Docker named-pipe access was blocked for
it, there is no .NET SDK on this host, and pytest could not create a temp directory. Its source
reading and its arithmetic stand on their own. Its claims about the running containers and about
`dotnet test` were unverified by it, so I verified those myself with Docker access; that is how
opus refutation 6 above was settled.

---

# BLOCKERS

## B1. `[opus]` `src/booksmart/websocket/server.py:1267` The BKH2 wire cannot traverse the reply path

**Problem.** A-D8 and A5 specify that `get_heatmap_columns` returns binary BKH2 frames over the
existing WebSocket request and reply mechanism. It cannot. `_send_reply` serialises unconditionally:

```python
message = json.dumps(reply)
```

The msgpack transcode is downstream of that and re-parses the JSON string
(`_encode_binary` at `server.py:619-627` does `msgpack.packb(json.loads(json_message), ...)`), and it
is per-client and optional (`server.py:634-638`). So bytes never reach it.

**Why it is wrong.** The plan treats the transport as solved because a binary format already exists
on this server. It does not follow. Demonstrated:

```
python -c "import json; json.dumps({'frames': [b'BKH2']})"
TypeError: Object of type bytes is not JSON serializable
```

No existing action in `_dispatch_history_action` (`server.py:1279`) returns bytes or base64; there is
no precedent to copy. Base64 was measured at 1.334x, which erases a meaningful part of the payload
budget the tier table at `tasks/book-persistence-plan.md:541-546` is built on, and that budget is
what selects the tier.

**Fix.** Decide the transport explicitly before A5 is written, and put it in the decision table. Three
honest options: base64 inside the JSON reply with the tier budget re-derived at 1.334x; a separate
binary push keyed to the `reqId` that bypasses `_send_reply`; or teach `_send_reply` a bytes path,
which is a shared-message-loop change and needs its own review.

**Command.** `Read src/booksmart/websocket/server.py` at :1267, :619-627, :634-638, :1126-1155,
:1279; the `json.dumps` probe above.

## B2. `[codex, confirmed by opus]` `src/booksmart/main.py:5518, :5815, :6090` The seed check runs before the feed task exists

**Problem.** C-D8 makes the reseed conditional: after `feed.subscribe(...)`, wait
`book_reseed_wait_seconds` (default 5.0), and if the book has seen no snapshot, publish `reseed`
once. The ordering in `main.py` defeats it:

```
5518: await feed.subscribe([active_instrument])
5815: seed_summary = await asyncio.wait_for(replay_seeder.seed(...), timeout=settings.seed_timeout_seconds)
5883: async def process_feed():
6090: feed_task = asyncio.create_task(process_feed())
```

`seed_timeout_seconds` is 120 (`config.py:533`). Nothing drains the feed queue between :5518 and
:6090, so `order_book.replace_mbp_levels` (:6063, inside `process_feed`) has not run once when the
5 s window expires.

**Why it is wrong.** The conditional degenerates into "always reseed". That is the exact behaviour
C-D8 exists to prevent, and its stated reason for existing is that an unconditional reseed
"would interrupt a live feed for nothing" (`tasks/book-persistence-plan.md:224`). So the plan ships
the harm it identified while believing it has a guard against it. Worse, it is silent: the reseed
publishes, a second image arrives, and nothing logs that the check was vacuous.

**Fix.** Anchor the wait to the feed task, not to `subscribe`. Either start the 5 s clock after
`feed_task` is created, or await a first-MBP-message event rather than sleeping. Whichever is chosen,
C3 needs a test that pins the ordering, because this is an ordering bug that no unit test of
`ensure_book_seeded` in isolation can catch.

**Command.** `grep -n "await feed.subscribe\|async def process_feed\|replace_mbp_levels\|create_task(process_feed" src/booksmart/main.py`;
`Read src/booksmart/main.py` at :5812-5822; `grep -n "seed_timeout_seconds" src/booksmart/config.py`.

## B3. `[codex, confirmed and extended by opus]` The seed latch goes stale on at least three real events

**Problem.** C-D7 (`tasks/book-persistence-plan.md:223`) sets `_last_snapshot_mono` on update_type 3
and resets it in `clear()` only. `docs/heatmap-poc-plan.md:544-559`, which this plan declares binding
and inherits, names **six** triggers that must move a book out of `SEEDED`. C-D7 implements one.

Three of the missing five are confirmed live paths:

1. **`_MBP_CLEAR` (update_type 1) and `_MBP_NO_BOOK` (2).**
   `src/booksmart/feeds/rithmic/order_book.py:185-191` empties `_levels`, drops the batch state and
   `return`s **without calling `self.clear()`**. The latch survives an event that empties the book.
2. **A bridge restart.** `src/booksmart/feeds/nats_feed.py:773-812` re-publishes the subscribe
   payloads directly, and its own docstring says so: "this bypasses subscribe() (whose dedupe guard
   would skip already-subscribed instruments) and re-publishes the command payloads directly". POC
   D10's trigger 4 is phrased as `NatsFeed.subscribe()` issuing a subscribe command, so a hook placed
   there does not fire on the one event that most reliably produces a fresh image.
3. **A contract roll**, POC D10 trigger 6, which has no implementation named anywhere in this plan.

**Why it is wrong, and why it is a blocker rather than a major.** The plan's own closing argument is
that this store must never render "a picture of a book that was never there". A stale latch produces
exactly that, in both directions: C skips a reseed it should have made, and A persists an empty or
half-filled column stamped as seeded. Both parts of the plan depend on this one float; the plan says
so at :223, that "both C (should I reseed?) and A (should I persist this column?) need it".

**Extension that makes it worse.** POC D10 defines **three** states, `SEEDED`, `UNSEEDED` and
`UNCONFIRMED`, with distinct flag bits and distinct render rules (UNSEEDED renders `row_count = 0`;
UNCONFIRMED renders rows normally). A single `seconds_since_snapshot()` float cannot express three
states. See M8, which is the same defect seen from A's side.

**Fix.** Implement the reset for all six D10 triggers, not one, and represent the three states rather
than a boolean. Pin each trigger with its own test; a single "clear unseeds the book" test, which is
what C3 step 8 specifies, leaves five triggers unpinned.

**Command.** `Read src/booksmart/feeds/rithmic/order_book.py` at :154-165, :185-206;
`Read docs/heatmap-poc-plan.md` at :544-570; `Read src/booksmart/feeds/nats_feed.py` at :758-815.

## B4. `[opus]` `src/booksmart/main.py:4306` Retention reconciliation is a weekly cron, not a startup step

**Problem.** The plan states at :126 that retention policies are reconciled at startup, and success
criterion 1 (:452) is written to be checkable at deploy on that basis. The registration is:

```python
scheduler.add_cron_job(retention_reconcile_scheduled, day_of_week="sun", hour=2, minute=15, ...)
```

Weekly, Sunday 02:15. `retention_reconcile_scheduled` is at :4277,
`reconcile_retention_policies` at :1109-1156, `_retention_policy_targets` at :1086-1106.

**Why it is wrong.** Two consequences, both on the production Timescale volume at
`D:/booksmart-data/pgdata`. First, a deploy on a Monday leaves the new hypertable with no retention
policy for up to six days, and the plan's own sizing puts that at roughly 0.4 GB per product per
week. Second, success criterion 1 cannot be checked at deploy time at all, so the plan has an
acceptance criterion that will be marked green by inspection rather than by measurement, which is how
a criterion silently stops being a gate.

**Fix.** Either call `reconcile_retention_policies` once at startup in addition to the weekly cron
(small, and it makes criterion 1 true as written), or apply the retention policy inside the migration
and change criterion 1 to a psql assertion against `timescaledb_information.jobs`. The second is
better because it is checkable by the harness named in M4.

**Command.** `grep -n "retention_reconcile_scheduled\|add_cron_job(retention_reconcile" src/booksmart/main.py`;
`Read src/booksmart/main.py` at :1086-1156, :4277, :4306.

## B5. `[opus]` A2's composition guard is arithmetically impossible

**Problem.** A2 specifies a test that the tier rollup composes: that aggregating four tier-N buckets
gives the same result as aggregating the sixteen tier-(N-1) buckets underneath them. With integer
sizes and a mean taken with a fixed divisor, this is false.

**Why it is wrong.** Exhaustive check over all 4-tuples of sizes 0..15 in each of four sub-buckets:
**18,432 of 65,536 cases fail**, a 28.1% failure rate. The minimal counterexample is
`S = (0, 0, 1, 15)`: the two-level rollup gives 0 where the one-level rollup gives 1. The cause is
integer truncation at each level, and it always truncates downward, so the error is not noise; it is
a systematic downward bias on exactly the quiet, thin levels that a liquidity heatmap exists to show.
That is the opposite of the artefact A-D3 says it chose the fixed divisor to avoid.

**Fix.** Three real options, and this is a design choice the operator should make, not a bug to patch:
carry the sum plus the count and divide only at render; round half-up instead of truncating, which
reduces but does not eliminate the failure; or drop the composition claim, roll every tier from tier
0 rather than from the tier below, and delete the test. Rolling every tier from tier 0 costs more
sampler work and is the honest option.

**Command.** Exhaustive Python enumeration over `range(16)**4`, printing the failure count and the
minimal counterexample.

## B6. `[codex, extended by opus]` `services/rithmic-bridge/src/Nats/CommandListener.cs:15, :88` C1's first red test cannot be written

**Problem.** C1 step 1 (`tasks/book-persistence-plan.md:255-259`) specifies a red test in which
"the injected `LiveBarClient` double records no `OnSubscribe`/`OnUnsubscribe`". No such double can
exist:

- `CommandListener` is `public sealed class` (`:15`), so it cannot be subclassed.
- `DispatchCommand` is `private async Task` (`:88`), so no test can call it.
- `_liveBars` is typed `LiveBarClient?` (`:26`), and `LiveBarClient` is itself
  `public sealed class` (`LiveBarClient.cs:27`). There is no `ILiveBarClient` interface.
- There is no `InternalsVisibleTo` anywhere in `services/rithmic-bridge/src/`. The only matches for
  that string are compiled framework DLLs under `bin/`.

`CommandListenerTests.cs` exists, which is why this reads as covered, but it tests only static
helpers (`DedupeBySymbol`, `Filter`) and DTO deserialisation. It never constructs a `CommandListener`
and never reaches `DispatchCommand`.

**Why it is wrong.** C1's gate is `dotnet test services/rithmic-bridge` green, and the plan asserts
the test fails first for a stated reason. Neither is achievable on the specified route. If the test
is written with `liveBars: null` to get it to compile, the `_liveBars?.` calls become no-ops and that
half of the assertion passes vacuously, in both the original and the mutated build. The mutation the
plan names ("route `reseed` to the existing `unsubscribe` case") would still be killed by the
template-117 assertion, so the test is not entirely dead; but the half that pins C-D3, which is the
decision that keeps the reseed off the live-bar path, is dead.

**Fix, and it is better than the plan's design.** Put the reseed sequencing in `SubscriptionManager`
as a public `ReseedMarketData(symbol, exchange, ct)`. That class is the bridge's one existing test
seam: its constructor takes `Func<byte[], CancellationToken, Task> sendFrame`
(`SubscriptionManager.cs:69-75`) and `SubscriptionManagerTests.cs:27` already drives it that way.
`CommandListener`'s `case "reseed":` then becomes a single call that does not mention `_liveBars` at
all, so C-D3 is guaranteed structurally instead of asserted by a double that cannot be built. This
also removes the need for any interface extraction on the live-bar path, which would have been a
larger blast radius than the feature.

**Command.** `grep -n "public sealed class CommandListener\|Task DispatchCommand\|_liveBars" services/rithmic-bridge/src/Nats/CommandListener.cs`;
`grep -n "class LiveBarClient" services/rithmic-bridge/src/Rithmic/LiveBarClient.cs`;
`grep -rn "InternalsVisibleTo" services/rithmic-bridge/src/`;
`grep -n "new SubscriptionManager" services/rithmic-bridge/tests/BookSmart.Tests/SubscriptionManagerTests.cs`;
`grep -n "class\|Assert" services/rithmic-bridge/tests/BookSmart.Tests/CommandListenerTests.cs`.

## B7. `[codex, confirmed]` C-D4's 500 ms retry cannot be executed at the gate

**Problem.** The C2 STOP gate at :294-296 says: if image #2 is absent with zero delay, re-run once
with a 500 ms gap between the two frames (C-D4), and only then STOP. But the gap in question is
between two sends that happen **inside one bridge-side `reseed` action**. Nothing on the probe side
can insert a delay there.

**Why it is wrong.** The gate's own escape hatch requires a second C# change plus an image rebuild
plus a redeploy, none of which appear in the step list or the ordering. So the STOP will be reached
in a state where the plan says "try one more thing" and the operator cannot try it without opening a
new change. A gate whose escape hatch is unschedulable is a gate that will be argued past, which is
the exact failure mode the brief asked about.

**Fix.** Either put the delay behind a command field in C1 (`cmd.DelayMs`, defaulted to 0), so the
gate can exercise it without a rebuild, or delete C-D4 and make the gate unconditional. The first is
about four lines and is worth it; the second is honest. What is not acceptable is leaving a
conditional the operator cannot evaluate.

**Command.** `Read tasks/book-persistence-plan.md` at :219-226, :282-299;
`Read services/rithmic-bridge/src/Nats/CommandListener.cs` at :88-176.

## B8. `[codex, confirmed]` A5 and A6 specify contradictory join semantics

**Problem.** A-D11 states the request range is half-open, `[from, t_join)`. A5 step 12 (:654) pins
`the query filters ts <= t_join`, which is closed. A6 step 16's mutation (:682) says "make the range
inclusive of `t_join`; the no-double-count test fails".

**Why it is wrong.** Two specified tests contradict each other: one requires `<=` to pass, the other
requires `<=` to fail. Whichever is written second will be quietly changed to match the code, which
is the precise mechanism AGENTS.md's red-before-green rule exists to prevent, and the precise
mechanism by which two green reviewed tests in this repo came to encode the bug they guarded. The
substance also matters: at tier 0 the boundary column is 1 second wide, and a double count there is a
visible doubled stripe at the live-history seam, which is the first thing an operator will look at.

**Fix.** Pick half-open, say so once, and make both tests assert the same inequality. Add the seam
case explicitly: a column whose `ts` equals `t_join` exactly must appear in exactly one of the two
sources.

**Command.** `Read tasks/book-persistence-plan.md` at :469-483 (A-D11), :652-656, :676-682.

## B9. `[both]` Band off-by-one against a binding decision

**Problem.** The plan builds a 1,025-row band (a centre row plus 512 either side). The POC plan's
D7 at `docs/heatmap-poc-plan.md:512` binds `row_count = 1024` with
`base_tick = round(mid / tick_size) - 512`.

**Why it is wrong.** Three consequences, and the third is a runtime crash. First, the two documents
disagree about the width of the same wall. Second, every sizing and threshold number in the plan is
computed on 1,025 rather than 1,024, which is where B10 lands. Third, A6 step 16 expands a sparse
frame into a dense scratch of `texRows` length; with 1,025 source rows against D6's 1,024-length
array, the last row writes index 1024 of a 1024-length `Uint8Array`. In JavaScript a typed-array
out-of-range write is silently dropped rather than throwing, so this will not even fail loudly; it
will drop the top row of the band.

**Fix.** Use 1,024. If a centre row is wanted, take 512 below and 511 above, or move the centre; do
not widen the band. If 1,025 is genuinely required, that is an amendment to POC D7 and it belongs in
that document with its own decision row, since D6's frame layout and the WebGL texture rows both key
off it.

**Command.** `Read docs/heatmap-poc-plan.md` at :487-505, :512; `Read tasks/book-persistence-plan.md`
at :494-508, :676-682.

## B10. `[codex, confirmed and quantified by opus]` The growth alarm claim is inverted, and it composes with B4

**Problem.** The plan argues at :530-534 that at 953 or more in-band levels the store alone trips the
existing growth alarm, and calls that "reachable rather than theoretical", presenting it as a safety
net. The gauge is computed in **GiB**, not decimal GB:

```python
growth_gb_per_day = (bytes_delta / float(1024**3)) * (86400.0 / elapsed_seconds)
```
(`src/booksmart/monitoring/service.py:707-709`, threshold `db.pgdata_growth_gb_per_day` at :282,
`db_growth_warn_gb_per_day: float = 2.0` at `config.py:551`.)

Recomputed on the plan's own inputs (115,087.5 columns per product per day, three products,
`72 + 6N` bytes):

| N | decimal GB/day | GiB/day | trips 2.0? |
|---|---|---|---|
| 953 | 1.9991 | 1.86178 | no |
| 1024 | 2.1462 | 1.99876 | **no** |
| 1025 | 2.1482 | 2.00069 | yes |

True threshold: **N = 1,024.64 rows.**

**Why it is wrong, and why it is a blocker.** On its own this would be a major: a stated backstop
that does not fire. It is a blocker because of what it composes with. Under D7's binding 1,024-row
band (B9), the alarm is **unreachable by construction**: the band physically cannot hold enough
levels to trip it. It becomes reachable only via the plan's own disputed 1,025th row, and then by
0.03%, which is inside any reasonable measurement error. Now add B4: the retention policy may not
exist for up to six days. So on the production volume the plan has, simultaneously, no automatic
size control and no alarm, while its text asserts it has both. Neither B4 nor B10 alone would justify
REJECT; the composition is what does, and per-phase review is structurally unable to see it because
the two live in different phases.

**Fix.** Correct the arithmetic in the plan text to GiB. Then either lower `db_growth_warn_gb_per_day`
so the store is actually covered, or, better, add `heatmap_columns` to `_HYPERTABLE_SIZE_TABLES`
(`monitoring/service.py:232-241`, currently 8 tables) and alarm on that table's own growth rather
than on whole-database growth, which is a far better signal for a single new writer. See m10.

**Command.** `Read src/booksmart/monitoring/service.py` at :232-241, :282, :652-656, :707-709;
`grep -n "db_growth_warn_gb_per_day" src/booksmart/config.py`; Python recomputation of the table above.

---

# MAJORS

## M1. `[opus]` A-D13's hoist enables about twenty unrelated write paths

`recorder_enabled` currently gates a block at `main.py:1850-1861` that constructs the BatchWriter,
and roughly 25 sites read `batch_writer`. A-D13 hoists that construction so the heatmap sampler can
use it. The side effect is that with `RECORDER_ENABLED=false`, every indicator-event write path and
`data_coverage_audit_scheduled` start running, because :4239 guards on
`bar_repo is None or batch_writer is None` and that becomes false. Production is unaffected today
(`RECORDER_ENABLED` is absent from `.env.prod`, so the `True` default at `config.py:526` applies;
confirmed by a redacted name-only grep), but staging and any local run with the recorder off change
behaviour silently.

**Fix.** Gate the hoisted construction on `(recorder_enabled or heatmap_store_enabled)` and leave the
downstream sites keyed to `recorder_enabled` as they are.

**Command.** `grep -n "batch_writer" src/booksmart/main.py | wc -l`; `Read src/booksmart/main.py` at
:1850-1861, :3672, :4239; `grep -n "RECORDER" .env.prod | sed 's/=.*/=<redacted>/'`.

## M2. `[both]` BKH2 drops D6's `row_count` and records the band width nowhere

D6's frame layout carries `row_count` as a u16 at offset 24 (`docs/heatmap-poc-plan.md:487-505`).
The BKH2 layout at `tasks/book-persistence-plan.md:494-508` omits it, and the band width appears in
no frame field, no database column, and no envelope field. Two consequences: A-D6's claim that
widening the band later "needs no migration" is unsupported, because nothing recorded on disk says
how wide the old rows were; and `dropped`, which is success criterion 5, is uninterpretable across a
band change, since dropping 40 levels from a 1,024-row band and from a 2,048-row band are different
events with the same number.

**Fix.** Keep `row_count` in the frame, or add `band_ticks` as a column on `heatmap_columns`. The
column is cheaper and survives a codec change.

## M3. `[opus]` The join-gap proof is false at tier 0

The gap bound at :548-554 is derived and then asserted to hold at every tier. At tier 0 the plan's
own formula gives a 60 s span rendering to 26.7 px, which is a visible band at the seam, not the
sub-pixel gap the proof claims. The proof holds at the higher tiers and was evidently checked there.

**Fix.** Restate the bound per tier and name tier 0's actual gap, or change the join rule to overlap
by one column at tier 0 and de-duplicate client side.

## M4. `[both, merged]` A3 names a precedent that contradicts it, and ignores the instrument that already exists

A3 specifies a migration test asserting the hypertable, the compression policy and the chunk
interval, and names `tests/test_migration_0013.py` as precedent. That file's own docstring
(`tests/test_migration_0013.py:1-7`) says it validates model metadata and the revision chain
"WITHOUT connecting to a live database". It cannot assert any of the three things A3 wants.

The right instrument already exists and the plan does not mention it:
`scripts/test_migrations_timescale.ps1` starts a throwaway container of the pinned image on port
5439 with a scratch volume, runs `alembic upgrade head`, asserts hypertables in
`timescaledb_information.hypertables` and compression plus retention policies in
`timescaledb_information.jobs`, then does `downgrade -1` and re-upgrade for idempotence. Its expected
table list is enumerated at `scripts/test_migrations_timescale.ps1:44-51`.

**Fix.** Use the harness, add `heatmap_columns` to its table list at :44-51, and drop the pytest
assertions that cannot work. Note that the harness carries a known staleness defect of its own
(`tasks/backend-relaunch-build-sheet.md:772` records that it still treats 0020 as head against a
repository head of 0021), so budget for that.

**Command.** `Read tests/test_migration_0013.py` at :1-7;
`grep -rn "test_migrations_timescale" --include=*.md --include=*.ps1 --include=*.py .`

## M5. `[opus]` `mid` is undefined for the exact case A-D14 mandates persisting

`base_tick` is derived from `mid`. A-D14 requires persisting unseeded and unconfirmed columns so the
gap is visible rather than silently absent. In precisely those states there may be no BBO and
therefore no `mid`, and the plan does not say what `base_tick` is then. The in-repo precedent for
this exact problem is `depth_streamer.py:71-80`, which the plan does not cite.

**Fix.** Specify the fallback (last known mid, with an age, or the previous column's `base_tick`) and
put it in the decision table.

## M6. `[opus]` D8's `scale_ref` window is specified in columns and A changes the column rate twentyfold

POC D8 (`docs/heatmap-poc-plan.md:530-532`) recomputes `scale_ref` as a p99 over the last 50,000
samples, every 200 columns, which at the POC's 20 Hz is 10 seconds. A's base tier is 1 Hz, so the
same rule is a 200 second recompute interval. The plan adopts D8 verbatim without re-deriving it.

**Fix.** Re-specify the recompute interval in seconds, or make it a function of the tier, and say
whether `scale_ref` is stored per column (it is not in the BKH2 layout, which means historical
columns cannot be re-coloured consistently with live ones; POC M5 at :86 already records this as an
open defect on the live side).

## M7. `[codex, confirmed]` A-D8's "the read path re-encodes nothing" is false and nothing pins the bytes

The bytea stored on the row is the frame **payload**, not the whole frame. The 32-byte header must
therefore be packed at read time, on every read, for every frame. A-D8's claim is wrong as stated,
and no test in A5 or A6 pins the outbound byte sequence, so a header field written in the wrong
endianness or the wrong order would pass every specified test and fail only in the renderer, which
is out of scope for this plan and therefore will not be exercised.

**Fix.** Either store the complete frame including the header, or add a golden-bytes test on the
read path. A golden byte string is the right gate here; this is exactly the class of question where
a mechanical check outranks reasoning.

## M8. `[codex, confirmed, extended by opus]` A-D14 and A4 test 4 pin opposite behaviours, and both miss the third state

A-D14 says persist unseeded columns "as-is". A4 test 4 requires `level_count == 0` for an unseeded
book. An unseeded book does accumulate deltas as they arrive, so its level count is generally not
zero, and the test pins a behaviour the code will not have.

The extension: POC D10 defines three states and gives them different render rules, UNSEEDED at
`row_count = 0` and UNCONFIRMED at normal rows. The plan's single `seconds_since_snapshot()` float
cannot distinguish them, so A4 test 4 is not merely wrong, it is asserting the UNSEEDED rule against
a value that will sometimes be UNCONFIRMED. Same root cause as B3, seen from A's side.

**Fix.** Represent the three states explicitly and write one test per state.

## M9. `[codex, confirmed]` A missing source column still divides by four

The tier rollup uses a fixed divisor. A missing source column, from a sampler stall or a restart,
therefore contributes zero to the numerator and one to the denominator, so a one second outage
renders as a 25% darker wall at tier 1 rather than as a gap. That contradicts A-D14's own principle,
stated in the same plan, that a scar must be visible rather than smoothed away.

**Fix.** Carry the contributing count in the frame and either divide by it or flag the bucket as
partial.

## M10. `[opus]` The reseed's unsubscribe leg can strand the symbol out of `_desiredFutures`

`UnsubscribeMarketData` removes the key from **both** `_activeSubscriptions` and `_desiredFutures`
(`SubscriptionManager.cs:193-194`) before sending, and `SendOrRollbackAsync` rolls back only
`_activeSubscriptions` (`:209`). If the send throws, the symbol is gone from `_desiredFutures`, and
`ResubscribeFuturesAsync` (`:368-386`) will not restore it on the next reconnect. The product then
goes dark until someone restarts it.

The window is narrow: `RithmicConnection.SendFrameAsync` returns silently when the socket is not
open (`RithmicConnection.cs:400-402`), so only a mid-send failure or a cancellation reaches the
throw path. It is narrow, not absent, and a reseed deliberately performs this unsubscribe on a live
production symbol, which is a thing nothing does today.

**Fix.** Roll back `_desiredFutures` too, or, better, do not go through
`UnsubscribeMarketData` at all: give the reseed its own path that sends unsubscribe and subscribe
without mutating `_desiredFutures` in between, since the desired state never actually changes during
a reseed.

## M11. `[opus]` C2's probe fires `_liveBars` on the production HISTORY_PLANT socket

C2's probe publishes a plain `subscribe` for MESU6 (:284-286). `CommandListener.cs:98` calls
`_liveBars?.OnSubscribe(...)` unconditionally on that path, and `:107` calls `OnUnsubscribe` on the
teardown. So the probe touches the live-bar client on the shared HISTORY_PLANT connection, which is
exactly the collateral C-D1 exists to avoid, during a measurement whose whole purpose is to be
non-invasive on a live trading system.

**Fix, and it is free.** C1 test 2 already establishes that `reseed` on a symbol the bridge does not
hold emits SUBSCRIBE and nothing else, because `UnsubscribeMarketData` early-returns at `:196`. So
C2 can use `reseed` for **both** legs: the first `reseed` acts as the subscribe and the positive
control, the second is the deciding datum. No `_liveBars` call on either.

## M12. `[codex, confirmed]` `tick_size` resolution is ambiguous and the two answers differ

A5 step 13 (:659) has the request carry an `instrument`, and step 14 (:667) says to read `tick_size`
"from the product spec, not from a stored column". It does not say which product's spec. Each
container runs one `WebSocketServer` bound to one instrument (`server.py:395`, `:405-411`), but all
three products write into the same shared `heatmap_columns` table, so a cross-product request is
expressible. GC's `tick_size` is 0.10 (`src/booksmart/products/gc.py:36`) and ES and NQ are both
0.25 (`es.py:62`, `nq.py:60`), so resolving from the wrong side gives a price axis wrong by a factor
of 2.5 with no error raised. `server.py` carries no spec today; `grep -n "tick_size\|ProductSpec"` on
it returns nothing.

**Fix.** Resolve through `src/booksmart/products/registry.py` keyed on the **requested** instrument's
root, and reject a request whose root does not resolve. Add the mismatch case to the A5 test list.

## M13. `[codex, confirmed]` The stated reason for rejecting continuous aggregates is not valid

The plan argues CAGGs "cannot" do what the sampler-side rollup does. That impossibility argument does
not hold for TimescaleDB 2.7 and later. The conclusion may still be right, and there are good reasons
to prefer sampler-side rollup here, notably that the aggregation is over an opaque bytea payload
rather than over a numeric column. But the reason as written is wrong, and a decision defended by a
wrong reason will be re-litigated.

**Fix.** Restate A-D3's rationale on the ground that actually holds.

## M14. `[both]` The two documents together leave the stated goal unowned

The book-persistence plan stops at A6 step 17, "**No renderer**: A stops here, per the scope
boundary" (:683-684), and its scope boundary section (:424-441) hands the picture to the POC plan's
Phase 3. The POC plan excludes it from the other side, twice: "Live only. No history, no LOD pyramid,
no overlays" (`docs/heatmap-poc-plan.md:234`) and "Out of scope and named so it is not forgotten: the
LOD pyramid, tile cache, persistence, zoom, trade bubbles, and the F12 mount" (`:1676`).

So the decoded BKH2 frames have no consumer in either plan, and the operator's stated requirement,
"market closed, chart opens, last 3 days visible", is owned by nobody. The plan asserts at :440 that
"the weekend requirement is met when both are in". Against the POC plan's own text, it is not.

**Fix.** Either widen the POC plan's Phase 3 to accept a history source, with its own decision row,
or add a Phase A7 here that mounts the decoder in the renderer. It does not matter which document
takes it, but one of them must, and the handoff sentence in this plan should cite the POC line that
accepts it rather than a phase that excludes it.

---

# MINORS

**m1. `[codex]`** Success criterion 3 requires the log string `rithmic.reseed`; C1 step 3 (:267)
specifies `nats.command_reseed`. The criterion will fail against a correct implementation.

**m2. `[opus]`** The A decisions appear twice, at :416-422 and :469-483, with divergent content.
A-D4 reads "~109 MB/day and 1 insert/s" in one and "4/s" in the other, and 109 matches no row of the
sizing table at :520-525. Two sessions share this tree; a duplicated decision table is how a
correction lands in one copy only.

**m3. `[opus]`** C3 step 8 puts the new test at `tests/feeds/test_order_book_seeded.py` while both
existing order-book test files live at `tests/feeds/rithmic/`
(`test_order_book_mbo.py`, `test_order_book_mbp.py`). Move it next to its siblings. Note that the
plan's `order_book.py` citations are all correct line ranges on a bare filename; the module is at
`src/booksmart/feeds/rithmic/order_book.py`.

**m4. `[opus]`** The `HEATMAP_` env prefix is already taken. `HeatmapSettings`
(`config.py:638-660`) declares `model_config = {"env_prefix": "HEATMAP_", ...}` for the liquidity
heatmap indicator, a different subsystem. `Settings` has no prefix (`config.py:506`, `:554`), so the
plan's `book_reseed_enabled` and `heatmap_store_enabled` are bare names and will not collide; but any
future `HEATMAP_`-prefixed name for this store will bind to the wrong class. Name them
`heatmap_store_*` consistently and say so.

**m5. `[opus]`** A1 step 1 commits a stub alongside the test it calls "red, committed alone". That
weakens the rule's evidentiary purpose, which is that the red state is readable in git history.

**m6. `[opus]`** No existing test references `_retention_policy_targets`, so the plan's addition to it
lands unpinned.

**m7. `[opus]`** `dropped` is a u16 in the frame, saturating at 65,535, but an `int` in the row. Under
a wide-band pathological book the two disagree and success criterion 5 reads the wrong one.

**m8. `[opus]`** First boot after the migration races `add_retention_policy` across three containers.
It is log-only and already caught at `main.py:4283`, so it is noise rather than damage, but it will
appear in the logs at exactly the moment someone is watching the deploy.

**m9. `[opus]`** `heatmap_store_enabled` defaults to `True` while its precondition is a hand-applied
migration. If the deploy order at A4 step 11 is not followed exactly, the default is the thing that
turns a missed step into a flood of failing inserts. Default it to `False` for one deploy, or make
the sampler no-op when the table is absent.

**m10. `[opus]`** `heatmap_columns` is added neither to `_HYPERTABLE_SIZE_TABLES`
(`monitoring/service.py:232-241`, currently 8 tables) nor to the migration harness's expected-table
list (`scripts/test_migrations_timescale.ps1:44-51`). The first is the fix for B10; the second is the
fix for M4.

**m11. `[opus]`** C1 step 4's verify list stops at the bridge: `.Created`, a clean start, and
`connected=true`. Recovery of the three products is automatic
(`feeds/nats_feed.py:773-812`), so this is not the hazard it looks like, but the step should still
confirm tick flow resumed on all three, because that is the observation that distinguishes "the
bridge is up" from "the desk is not dark", and this repo has already lost 5h11m to that distinction
(the docstring at `nats_feed.py:763` records it).

**m12. `[codex]`** No step captures a pre-change test baseline. AGENTS.md makes "a test was already
failing before your changes started" a STOP condition, and without a recorded baseline that STOP
cannot be evaluated. The heatmap POC plan does this correctly at its Step 0.0, by count and by SHA;
copy that.

---

## Checked and clean

Stated so the absence is known to be checked rather than skipped.

- **No STOP condition is tripped.** No Rithmic protobuf shape change (the plan adds a NATS command
  action, not a proto field); no Python Rithmic path (the reseed publishes on `rithmic.command`, as
  required); no `BaseFeed` or `BaseOptionsFeed` interface change; no deletion of substantial
  implemented logic; no `.env` write from code (C-D10's settings are read, and the plan emits no
  env file).
- **Ordering is right where it is specified.** A4 step 11 puts the migration before the image rebuild
  and cites the migration-0028 hazard by name. C1 deploys inert, because nothing publishes `reseed`
  until C3. No step leaves the system emitting nothing.
- **The sizing table reproduces.** All four rows of :520-525 recompute exactly on `72 + 6N`. The
  arithmetic error is not in the table; it is in the GiB-versus-GB conversion downstream of it (B10).
- **The plan's protocol claims are correct.** `request_market_data_update.proto` exposes
  `enum Request { SUBSCRIBE = 1; UNSUBSCRIBE = 2; }` and nothing else, so there is genuinely no
  snapshot verb, and the unsubscribe-then-subscribe design is the only route. The dedup at
  `SubscriptionManager.cs:116-129` (`alreadySent = !_activeSubscriptions.Add(key)`) is exactly as the
  plan describes, and C's design survives it, because the unsubscribe clears the key first.
- **The update-type claim the brief warned about is correct in this plan.** The brief cautioned that
  its own earlier statement about update types 6 and 7 was wrong and that the wire carries 4, 5, 6
  and 7. Checked against `docs/heatmap-feasibility.md` §63.3 and §65.3: the wire carries all four,
  and the plan says so. That error class did not land here.
- **§62.2's deployment claim is exactly right**, verified against the image and container timestamps
  rather than against the document. See refutation 6 in the cull.

---

## Disagreements between the legs, and how they were adjudicated

1. **The bridge restart path.** Codex said C1's restart verification was insufficient and treated
   recovery as unproven. I found `_handle_bridge_restart` at `feeds/nats_feed.py:773-812` and
   refuted the strong form. **Adjudication: codex refuted, downgraded to m11.** The interesting part
   is that reading the code to refute it produced the third leg of B3, which is a blocker neither leg
   had. That is the argument for verifying rather than averaging.

2. **The 32-byte header.** I had a minor saying the sizing formula omits it; codex had a finding
   saying the read path must pack it. Both cannot be right, because the first assumes the header is
   stored and the second assumes it is not. The plan stores the payload only, so **codex is right and
   my finding is refuted**; it survives as M7.

3. **The growth alarm.** I had verified the 953 figure as arithmetically consistent with the plan's
   own inputs and let it stand. Codex found the GiB-versus-GB conversion. **Codex is right**, and on
   recomputation the claim does not merely shift, it inverts: the alarm is unreachable under the
   binding band width. This is the single finding most dependent on the council being two models,
   because my leg had already checked that multiplication and passed it.

4. **Continuous aggregates.** Codex called the CAGG rejection a blocker; I read the rationale as
   wrong but the conclusion as defensible. **Adjudicated to major (M13)**: fix the reason, keep the
   decision.

5. **Severity of the A-D13 hoist.** Codex rated it higher than I did. I checked `.env.prod` by
   redacted name grep and found `RECORDER_ENABLED` absent, so production takes the `True` default and
   is unaffected today. **Adjudicated to major (M1)**, not blocker, on the strength of that
   measurement.

---

## Open questions

Neither confirmed nor refuted. Not mixed in above.

1. **Tier bucket identity across a sampler stall** (codex M4). If the sampler misses columns, do the
   tier bucket boundaries stay aligned to wall-clock epochs, or do they drift with the data? The plan
   does not say, and I could not determine the intent from the text. If they drift, two clients
   requesting the same window at different times get different buckets, which would break success
   criterion 4's stability requirement. Worth a sentence in A-D3 either way.

2. **Feed queue depth during the seeding window.** `nats_feed.py:190` sets
   `asyncio.Queue(maxsize=50_000)` and the queue is shared across event types with overflow drop
   counters, so overflow is a real event here. Nothing drains it for up to 120 s (B2). At NQ's
   measured rates the arithmetic suggests the queue survives, but the estimate is not tight enough
   to report as a finding, and if it does overflow the snapshot itself can be the message dropped.
   Measuring this is one probe and it should be done before C3, because it changes whether B2's fix
   is sufficient.

3. **Whether `permessage-deflate` is active on the WebSocket.** The POC plan flags this as unknown at
   its Phase 2 verify step. It matters more for A than for the POC, because it determines whether
   B1's base64 option is actually as expensive as 1.334x on the wire or substantially cheaper. One
   browser-console observation settles it and it would inform B1's fix choice.

---

## What was verified, and what could not be

**Run and passing as evidence.** Exhaustive integer enumeration for B5 (65,536 cases, 18,432
failures, minimal counterexample `(0,0,1,15)`). Independent recomputation of the sizing table, all
four rows exact. Recomputation of the growth threshold in both GB and GiB for B10. The
`json.dumps(bytes)` failure for B1. `docker inspect` on the bridge image and container for the
deployment claim. Redacted name-only grep on `.env.prod` for `RECORDER_ENABLED`, per the standing
rule that the file is never opened.

**Read as primary evidence.** `src/booksmart/main.py` (:1086-1156, :1850-1861, :3672, :4239, :4277,
:4283, :4306, :5518, :5812-5822, :5883, :6063, :6090); `src/booksmart/websocket/server.py` (:395,
:405-411, :619-627, :634-638, :1126-1155, :1267, :1279-1300, :1397);
`src/booksmart/feeds/rithmic/order_book.py` (:36-49, :154-165, :185-206, :293-305, :317);
`src/booksmart/feeds/nats_feed.py` (:190, :276, :324-390, :758-815);
`src/booksmart/monitoring/service.py` (:232-241, :282, :652-656, :707-709);
`src/booksmart/config.py` (:506, :526, :532-533, :542, :551, :554, :638-660);
`src/booksmart/recorder/batch_writer.py` (:76, :192, :380-439);
`src/booksmart/products/{gc,es,nq}.py`; `services/rithmic-bridge/src/Nats/CommandListener.cs`
(:15, :26, :31, :88-176); `services/rithmic-bridge/src/Rithmic/SubscriptionManager.cs` (:26-75,
:103-129, :187-212, :351-386, :426); `services/rithmic-bridge/src/Rithmic/LiveBarClient.cs` (:19,
:27, :224-232); `services/rithmic-bridge/src/Rithmic/RithmicConnection.cs` (:400-402);
`services/rithmic-bridge/tests/BookSmart.Tests/{CommandListenerTests,SubscriptionManagerTests}.cs`;
`docs/heatmap-poc-plan.md` (:86, :126, :234, :487-505, :512, :530-532, :544-570, :767-807, :901,
:1676); `docs/heatmap-feasibility.md` (§63.3 at :6346-6371, §65.3 at :6553 onward);
`tests/test_migration_0013.py:1-7`; `scripts/test_migrations_timescale.ps1` references.

**Not checked, and it matters.**

- **`dotnet build` and `dotnet test` were not run.** There is no .NET SDK on this host, which the
  codex leg reported independently. Every C# finding here is from source reading, not from a build.
  B6 in particular should be confirmed by attempting to write the test before C1 starts; the language
  rules make it certain enough to report, but the cheap mechanical check exists and should outrank
  my reading.
- **No test suite was run.** This gate reviews a plan, not a change; there is no diff to regress.
  The corollary is that m12's baseline is genuinely missing and should be captured before A1.
- **No live probe was issued to the bridge.** Verifying whether Rithmic actually re-images on a
  resubscribe is C2's entire purpose and it is correctly the plan's own gate. Nothing here
  pre-empts it.
- **The renderer side of M14 was judged from the two plan documents only.** No frontend code exists
  for either path yet, so the gap is a documentary one; if a third document claims the handoff, I did
  not find it.

---

## The one thing to fix first

B2 and B3 together mean C's conditional does not work and its state flag is unreliable, so if C ships
as written it will reseed unconditionally on every restart, on a live production feed, for all three
products, while the plan's text says it will not. That is the finding with the largest live blast
radius, it is cheap to fix, and it is upstream of the C2 gate: running the gate before fixing it
measures the wrong system.

---

# Independent verification of B2, B3 and B6 (main session, 2026-08-14)

Everything above this line is the council's own report. This section is a separate pass by the main
session, run at the operator's instruction, against the three blockers that rested on reading rather
than on execution. B5, B10, B1 and B9 were not re-checked because each is an arithmetic result or an
executed failure and a second opinion adds nothing to those.

**Verdict: all three CONFIRMED. One of the three needed its reasoning corrected, which changes its
fix menu but not its status.**

## B2 CONFIRMED, by source reading on the market-open path

The ordering holds, and the path that matters is the one it holds on:

- `main.py:5701-5702`, `if market_data_allowed(...): await connect_market_feeds()`.
- `connect_market_feeds` is defined at `:5509` and reaches `await feed.subscribe([active_instrument])`
  at `:5518`.
- `:5814-5818` then blocks: `await asyncio.wait_for(replay_seeder.seed(...), timeout=settings.seed_timeout_seconds)`.
- `config.py:533` sets `seed_timeout_seconds: int = 120`.
- `:6090` only afterwards runs `feed_task = asyncio.create_task(process_feed())`.

So the process subscribes, then blocks for up to 120 seconds, and only then starts the task that
drains ticks into the book. C-D8's 5 second wait cannot observe a seeded book, and the conditional
reseed degenerates to unconditional exactly as the council stated.

**Method note, because the first attempt was wrong.** I first tried to find each site's enclosing
function with an `awk` scan for the nearest preceding `def`. That returns the wrong answer for
nested coroutines, because after a nested function's body ends the scan keeps the stale match: it
placed `:5815` inside `log_background_task_exception` and `:6090` inside `handle_signal`, both
absurd. The question was settled instead by grepping every reference to `connect_market_feeds` and
checking the indentation column of each site. Recording the false step because the wrong tool gave a
confident wrong answer rather than an error.

## B3 CONFIRMED, both legs that are checkable by reading

**Leg 1.** `feeds/rithmic/order_book.py:185-191`: the `_MBP_CLEAR` / `_MBP_NO_BOOK` branch empties
`_levels`, `_level_updated_mono` and the batch state, then `return`s. It never calls `self.clear()`,
which is the method at `:154-165` that resets `_bbo` and `_sequence`. So a latch reset placed in
`clear()` does not fire when the book is emptied by a control message.

**Leg 2.** `feeds/nats_feed.py:773-783`, `_handle_bridge_restart`. Its own docstring is the evidence:
it "bypasses subscribe() (whose dedupe guard would skip already-subscribed instruments) and
re-publishes the command payloads directly". A latch reset living in `subscribe()` cannot fire on a
bridge restart, which is POC D10's trigger 4.

**Leg 3, the roll, was not re-checked here.** The council reports it as unimplemented; nothing in
this pass contradicts that, but nothing in this pass confirms it either.

## B6 CONFIRMED BY THE COMPILER, with its reasoning corrected

The council's conclusion is right and its stated reasoning was imprecise in a way that matters.

**What is not the barrier.** `CommandListener`'s constructor at `CommandListener.cs:31-36` is
**public** and already takes `LiveBarClient? liveBars = null`. Injection is therefore available, and
the private `DispatchCommand` at `:88` is reachable through the public listen path. So "the double
cannot be injected" is not the problem.

**What is the barrier.** `Rithmic/LiveBarClient.cs:27` declares `public sealed class LiveBarClient :
IAsyncDisposable`, it has **zero** `virtual` members, and it exposes no interface beyond
`IAsyncDisposable`. There is no `InternalsVisibleTo` in the source. A double of that type cannot be
constructed at all, so there is nothing to pass to the parameter that is already waiting for it.

**The mechanical check, which the council could not run.** Confirmed first that the host genuinely
has no SDK: `dotnet.exe` resolves at `C:\Program Files\dotnet\dotnet.exe` but `dotnet --list-sdks`
returns nothing and `--version` fails with "No .NET SDKs were found", so the council's disclosure was
exactly accurate. Built instead in `mcr.microsoft.com/dotnet/sdk:8.0`. A temporary probe deriving
from `LiveBarClient` produced:

```
/src/tests/BookSmart.Tests/ZzB6Probe.cs(13,39): error CS0509:
    'ZzB6ProbeDouble': cannot derive from sealed type 'LiveBarClient'
```

The probe was deleted immediately and the tree confirmed clean.

**Why the correction changes something.** If the barrier were injection, the fix would be to add a
constructor parameter, and that parameter already exists. Since the barrier is sealing, the real
options are to extract an interface from `LiveBarClient`, to unseal it, or to take the council's own
suggestion and put `ReseedMarketData` on `SubscriptionManager`, which already carries the bridge's
only test seam. The third remains the best of the three and is now better supported than before.

## C# baseline captured, which closes m12 for the bridge half

Run in the SDK container against the unmodified tree:

- `dotnet build`: **Build succeeded, 0 Warning(s), 0 Error(s)**.
- `dotnet test`: **Passed! Failed: 0, Passed: 211, Skipped: 0, Total: 211**.

That is the pre-change baseline m12 says no step captures, for the C# side. Recorded here so the STOP
condition "a test was already failing before your changes started" can actually be evaluated for the
bridge.

## Python baseline captured, which closes m12 entirely

Run on the host against the unmodified tree, at `458cfd1`:

```
PYTHONPATH=src python -m pytest tests -q
5621 passed, 27 skipped, 11558 warnings in 451.89s (0:07:31)
```

**Zero failures.** `PYTHONPATH=src` is not optional here and is not decoration: the editable install
on this machine points at the sibling repo `Projects/booksmart`, so a bare `python -m pytest` collects
the wrong tree. Anyone re-running this baseline must use that form or the comparison is meaningless.

The count has grown since the last recorded green run, 5,185 passed at `351aa4d`, with the skip count
unchanged at 27. So both sides of m12 now have a pre-change baseline, both are clean, and **any red
that appears during A or C belongs to that work.** The 7.5-minute runtime is worth planning around: a
red-before-green cycle on the Python side costs about fifteen minutes of suite time per iteration, so
the plan should say which subset each step runs rather than implying the full suite every time.
