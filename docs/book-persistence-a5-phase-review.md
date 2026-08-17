# A5 phase review - book-persistence plan

```
STATUS: complete
LAST UPDATED: full suite run and recorded (5777 passed, 27 skipped, 0 failed);
  ten findings written up and verified; all seven axes answered; 34 mutations run
  and tallied; ruff clean. Nothing outstanding.
CHECKED (clean unless a finding says otherwise):
  - src/booksmart/heatmap/repository.py, full read.
  - The 2d6f2d3 diff to websocket/server.py (+10, four hunks) and main.py (+12).
  - websocket/server.py:1104-1320 (auth gate, error handling, dispatcher),
    :380-405, :600-660 (recv loop, binary transcode), :812-882 (outbound queues).
  - src/booksmart/heatmap/column.py, src/booksmart/heatmap/sampler.py TIER_SECONDS,
    alembic/versions/0035_heatmap_columns.py, core/models.py HeatmapColumnModel,
    core/database.py:92-113, products/registry.py:57-71, config.py:553-559.
  - main.py:1745-1790 (_build_recorder_stack), :1881-1945 (_heatmap_emit,
    _start_column_sampler), :2883-2897 (the A5 wiring).
  - tests/websocket/test_heatmap_history_action.py, tests/heatmap/test_column_repository.py,
    tests/heatmap/test_store_wiring.py:760-790, tests/websocket/test_history_api.py:590-615.
  - tasks/book-persistence-plan.md A5 step text :4995-5068, NEXT block :766-833,
    A-D9/A-D15/A-D16/A-D24/A-D26/A-D29, rev-1 audit rows :270/:272/:277/:285.
  - docs/heatmap-feasibility.md section 71, all five subsections.
  - frontend/src/features/heatmap/fetchHeatmapHistory.ts, read only, to check the
    contract's client half. A7 is out of scope and is not graded here.
CONFIRMED: F1 and F2 (major), F3 F4 F5 F6 F7 F8 F9 F10 (minor). Ten findings from
  twenty raw candidates; ten refuted and listed.
OUTSTANDING: nothing.
```

**Anchor.** Every line citation is against commit `1bc37ce`. Re-verified after nine
commits landed from the concurrent session (`HEAD` is now `fa372c1`):
`git diff --stat 1bc37ce -- src/booksmart/heatmap/ src/booksmart/websocket/server.py
src/booksmart/main.py src/booksmart/core/models.py src/booksmart/config.py
tests/heatmap/ tests/websocket/test_heatmap_history_action.py` still returns nothing,
so working-copy line numbers equal anchor line numbers for every file cited below.

**Subject.** A5, the server-side heatmap history read path: `c160c0c` (red, eleven
tests alone), `2d6f2d3` (green, twelve tests), `177d9aa` (the mutation round's four
aiosqlite tests), and step 3 written up in `docs/heatmap-feasibility.md` section 71.

**Verdict: FIX-FIRST.** Two majors, both on test adequacy, both with a concrete
surviving mutation. No blocker. The behaviour under review is correct on every path
I could reach; what is missing is the pin on two guards that a recorded decision
rules, in a phase whose own report states that its mutation round found and closed
the one adequacy hole it had.

**Cull: 20 raw candidates -> 10 verified -> 10 refuted.**

**Method for the mutation work.** No tracked file was edited. A scratch pytest
plugin reads `src/booksmart/heatmap/repository.py`, applies one string
substitution, compiles the result into a fresh module object and installs it in
`sys.modules` before collection. Control run with no mutation: **16 passed**.

---

## Findings

### F1 [MAJOR] `src/booksmart/heatmap/repository.py:113` - the real query's return expression is pinned by nothing, and the frame bytes are the half that matters

```python
return [(_to_epoch_ms(ts), bytes(frame)) for ts, frame in result.all()]
```

`tests/heatmap/test_column_repository.py` exists precisely because every test in
`test_heatmap_history_action.py` injects a fake repository, so the real statement
was unpinned. It closed the WHERE clause, the ORDER BY and the LIMIT. It did not
touch this line, and three mutations on it survive the whole A5 suite:

| mutation applied to `:113` | result |
| --- | --- |
| `return [(0, bytes(frame)) for _ts, frame in result.all()]` | **16 passed** |
| `return [(_to_epoch_ms(ts) + 3600000, bytes(frame)) for ...]` | **16 passed** |
| `return [(_to_epoch_ms(ts), bytes(frame)[:40]) for ...]` | **16 passed** |

The third is the serious one. Truncating every frame to its 40-byte header throws
away the entire sparse payload of every column the archive will ever serve, and the
suite stays green. A-D9 is *"the whole BKH2 frame is stored, header included, in one
`frame bytea` column, and the read path returns it byte for byte"*, and M7's read
half is what `test_base64_frames_are_byte_identical_to_stored` is for; but that test
runs against the fake repository and never reaches a database. Byte identity is
therefore asserted on the encoder (`tests/heatmap/test_column.py:52`), on the write
side against a fake writer (`tests/heatmap/test_store_wiring.py:784`) and on the
fake read side, and on no path that resolves a real query.

Why the existing assertions cannot catch it: `test_column_repository.py:51`'s
`_stamps` helper reads `decode_header(frame).epoch_ms` and
`test_one_instrument_and_one_tier_per_call:129` reads `decode_header(frame).tier`.
Both live entirely inside the first 40 bytes. The module docstring at
`tests/heatmap/test_column_repository.py:13-14` says *"The assertions are on the
FRAMES, which are exact bytes and carry their own `epoch_ms` in the BKH2 header"* -
they are on decoded header fields, not on bytes. That sentence is the compensation
the module offers for what SQLite cannot check, so it is load-bearing, and it
overstates what is there.

The first mutation is the same line's other half: `ts` is what the reply carries per
column and what `next_before` is computed from, and a constant zero passes.

**Smallest fix.** In `test_the_limit_takes_the_newest_rows`, assert the frames
rather than only their headers, and assert the stamp deltas rather than only the
frame epochs:

```python
assert [frame for _ts, frame in rows] == [
    _frame(last, tier=0),
    _frame(last - STEP_MS, tier=0),
    _frame(last - 2 * STEP_MS, tier=0),
]
ts_values = [ts for ts, _frame in rows]
assert [b - a for a, b in pairwise(ts_values)] == [-STEP_MS, -STEP_MS]
```

The delta assertion is invariant under SQLite's local-time shift, so it is honest on
this backend. A uniform offset (the second row of the table) is genuinely unkillable
here, and that residue, rather than the current wording, is what the docstring
should say.

### F2 [MAJOR] `src/booksmart/heatmap/repository.py:34-36` - A-D24's clamp bounds are asserted against the module's own constants, so both caps can be changed to anything and the suite stays green

```python
DEFAULT_MAX_COLUMNS = 2600
MIN_MAX_COLUMNS = 200
MAX_MAX_COLUMNS = 4096
```

`test_max_columns_is_clamped` (`:158-167`) sends `max_columns=0` and asserts
`repo.calls[-1][4] == MIN_MAX_COLUMNS`, then sends `999_999` and asserts
`== MAX_MAX_COLUMNS`. The assertion is the constant itself, so it cannot fail on a
wrong value. Measured:

| mutation | result |
| --- | --- |
| `MIN_MAX_COLUMNS = 7` | **16 passed** |
| `MAX_MAX_COLUMNS = 99999` | **16 passed** |
| `DEFAULT_MAX_COLUMNS = 2000` | **16 passed** |
| `DEFAULT_MAX_COLUMNS = 50` | 1 failed (incidental, via tier selection in the byte-cap test) |

The plan's own step text names the literals: *":5017 `test_max_columns_is_clamped`:
0 clamps to 200, 999,999 clamps to 4,096"*, and A-D24 rules *"clamped to [200,
4096]"* with 4096 chosen so it *"matches A-D15's column cap exactly"*. The test
asserts the symbol instead of the number, which is a silent deviation from the step
and leaves one of A-D15's two caps guarded by an assertion that cannot fail.

Consequence of the undetected regression, which is why this is a major rather than a
nit: the column cap is what bounds the DB read and the peak memory, not the byte
cap. The byte cap is applied in Python after the full `LIMIT` fetch, so with
`MAX_MAX_COLUMNS = 99999` a saturated-book request pulls 99,999 x 4,136 = **413 MB**
out of Postgres into one list and then trims the reply to 8 MiB. Nothing fails.
The floor matters less but is real: at `MIN_MAX_COLUMNS = 7` every paging client
does about thirty times the round trips A-D24 sized for.

This is the "the positive control can BE the defect" shape from this project's own
memory: the arm asserting good input is admitted was written against the code.

**Smallest fix.** Two literals:

```python
assert repo.calls[-1][4] == 200
assert repo.calls[-1][4] == 4096
```

and one line asserting the default, since `DEFAULT_MAX_COLUMNS` is only caught
incidentally at a value far from 2600: send no `max_columns` over a span that puts
2600 and 2000 on different tiers, or assert `repo.calls[-1][4] == 2600` directly.

### F3 [MINOR] `src/booksmart/heatmap/repository.py:174` - "keep the first column whatever it costs" is unpinned, and it is the guard that makes `truncated` imply a cursor

Deleting `kept and ` from

```python
if kept and spent + len(frame) > budget:
```

leaves **16 passed**. No test sets `max_read_bytes` below one frame, so nothing
exercises the branch that the comment at `:171-173` exists to justify.

Failure it admits: with `HEATMAP_STORE_MAX_READ_BYTES` below a single frame (a frame
is at most `40 + 4 * 1024 = 4136` bytes, measured, so any value under about 4 KiB),
the mutant returns a page with zero columns, `truncated: true` and
`next_before: null`. That combination is otherwise impossible in this code -
`byte_capped` can only be set with `kept` non-empty, and `len(rows) >= max_columns`
cannot hold with `rows` empty once `max_columns` is clamped to at least 200 - and the
client half relies on it: `frontend/src/features/heatmap/fetchHeatmapHistory.ts:143`
walks `while (page.truncated && page.next_before !== null ...)`, so it would return
an empty history flagged truncated and draw nothing, with no error anywhere.

Verified directly that the real code holds the invariant: with `max_read_bytes=1`
and a 4,136-byte frame the reply is `cols=1, raw=4136, truncated=True,
next_before=1700004094999`.

**Smallest fix.** One test: a repository whose `max_read_bytes` is smaller than one
frame returns exactly one column, `truncated` true, and a non-null `next_before`.

### F4 [MINOR] `src/booksmart/heatmap/repository.py:145-146` - the client-supplied tier's range check is unpinned

Replacing

```python
if not 0 <= tier < len(TIER_SECONDS):
    raise BadRequestError(f"unknown_tier:{requested_tier}")
```

with `pass` leaves **16 passed**. `test_server_selects_the_tier:154-155` only covers
a tier arriving *without* a cursor; no test sends an out-of-range tier *with* one,
which is the only shape that reaches this guard.

Failure it admits, both measured against the real dispatcher: `{next_before: 10,
tier: 7}` raises `IndexError` at `TIER_SECONDS[tier]` (`:151`), which
`_handle_client_message:1182-1188` turns into a generic `internal_error` plus a
logged traceback rather than the `BadRequestError` reply the contract specifies. And
`tier: -1` does not raise at all: `TIER_SECONDS[-1]` is 256, so the reply claims
`tier: -1, tier_seconds: 256` while the query for `tier = -1` returns an empty page
with `truncated: false`. A silent empty answer to a well-formed-looking request.

The real code is correct on both: measured, `tier=7` returns
`{'ok': False, 'error': 'unknown_tier:7'}` and `tier=-1` returns
`{'ok': False, 'error': 'unknown_tier:-1'}`.

**Smallest fix.** Extend `test_server_selects_the_tier` with
`pytest.raises(BadRequestError)` on `tier=7` and on `tier=-1`, both carrying a
`next_before`.

### F5 [MINOR] `src/booksmart/main.py:2885-2888` - the wiring test pins the call's NAME and nothing about its arguments, so the byte budget's config binding is unwired-safe

`test_main_hands_the_server_the_heatmap_repository` (`:327-342`) asserts two
substrings of `inspect.getsource(main.main)`:

```python
assert "HeatmapColumnRepository(" in source
assert "heatmap_repo=heatmap_repo," in source
```

Measured directly against `main.main`'s source: deleting
`max_read_bytes=settings.heatmap_store_max_read_bytes,` removes 62 characters and
**both assertions still pass**. Neither mentions `max_read_bytes`; neither mentions
the session factory.

That kwarg is the only reader of `Settings.heatmap_store_max_read_bytes`
(`config.py:559`): grep over `src/` and `tests/` returns one comment reference and
this one use. So the mutant makes `HEATMAP_STORE_MAX_READ_BYTES`, which the plan
lists in the env block at `:4991`, a setting nothing reads, silently reverting the
budget to the module default. The two values are equal today (`8_388_608` both), so
no observable behaviour distinguishes the mutant from the real code unless an
operator overrides the env var, which is exactly the case it exists for.

This is the A4 M7 shape one level further down, and `2d6f2d3`'s own commit message
names that shape as the reason the twelfth test exists. The test caught "is it
constructed at all" and not "is it constructed from the configuration".

**Smallest fix.** Add
`assert "max_read_bytes=settings.heatmap_store_max_read_bytes" in source` beside the
two that are there. Better, extract the two-line construction into a module-level
helper and pin it by calling it, the way A4 extracted `_build_recorder_stack`.

### F6 [MINOR] `src/booksmart/websocket/server.py:313-316` - the docstring states a production condition that `main.py` contradicts, and the branch it describes is unreachable

```
heatmap_repo: Optional BKH2 column-store reader for chart heatmap
    history (``get_heatmap_columns``, A-D24). Absent when the store
    is off, and the action then answers with an empty page rather
    than an error, so the client's paging loop terminates.
```

`main.py:2885` constructs `HeatmapColumnRepository` **unconditionally**, with its own
comment at `:2879-2882` saying so and giving the reason (the session factory is lazy
and the store's own flag governs whether there is anything to read).
`main.py:2889` is the only `WebSocketServer(` construction site in `src/` (grep). So
`heatmap_repo` is never absent in production, "absent when the store is off" is
false, and the `if repo is None: return reply` branch at `repository.py:161-162` is
reachable only from a test that does not exist: deleting those two lines leaves
**16 passed**.

Not a live defect, but a stated production behaviour that is both wrong and
untested, and it is the kind of sentence a later reader acts on.

**Smallest fix.** Correct the docstring to say the repository is always constructed,
and either add the one test for the `None` path or delete the branch.

### F7 [MINOR] `src/booksmart/heatmap/repository.py:127-130` - three client-controllable inputs answer `internal_error` with a logged traceback instead of `BadRequestError`

```python
from_ms = int(msg.get("from_ms", 0))
cursor = msg.get("next_before")
to_ms = int(cursor) if cursor is not None else int(msg["to_ms"])
max_columns = clamp_max_columns(msg.get("max_columns", DEFAULT_MAX_COLUMNS))
```

Measured through the real `_handle_client_message` on an authenticated socket:

```
missing to_ms      -> {'ok': False, 'error': 'internal_error'}
from_ms='abc'      -> {'ok': False, 'error': 'internal_error'}
max_columns=None   -> {'ok': False, 'error': 'internal_error'}
no instrument      -> {'ok': False, 'error': 'unresolvable_instrument:'}
valid              -> {'ok': True, tier 0, tier_seconds 1}
```

`internal_error` also carries `logger.exception` at `server.py:1183-1187`, so a
client sending `"max_columns": null` produces a stack trace in production logs for
what is a bad request. The plan names `get_bars` as the precedent A-D24 follows
deliberately, and `get_bars` (`:1313-1316`) defaults every field with `.get`; the
missing-`instrument` path here already does the right thing, so the inconsistency is
inside one function.

**Smallest fix.** Give `to_ms` the same treatment as `instrument`: raise
`BadRequestError("missing_to_ms")` when absent, and wrap the three `int()` calls so a
non-numeric value raises `BadRequestError` rather than propagating.

### F8 [MINOR] the reply path costs about 86 ms of blocking event-loop CPU per maximal request, the binary transcode buys 0.3 percent, and the reply lands in an unbounded queue

Measured at the byte cap with a saturated book (4,136-byte frames):

```
cols=2028  message=11.26 MB  msgpack=11.23 MB
build=32 ms  json.dumps=28 ms  transcode(json.loads+packb)=26 ms  TOTAL blocking=86 ms
```

Three things follow, none of them recorded in section 71, which measured the wire
and stopped there.

1. **The transcode is nearly free of benefit and not free of cost.** The frontend
   negotiates `booksmart-binary-v1` (`frontend/src/services/ws/protocol.ts:8`), so
   `_send_to_client:641-642` runs `msgpack.packb(json.loads(json_message))` on the
   11.26 MB string. MessagePack cannot compress a base64 payload, so it returns
   11.23 MB, a 0.3 percent saving for 26 ms of CPU. A-D14's cost was argued on wire
   bytes and on blast radius; this is the third column.
2. **All 86 ms is synchronous on the loop that also serves the live tape**, which
   carries a 20 Hz depth tick. Nothing here is wrapped in `asyncio.to_thread`.
3. **The reply goes to the control deque, which is unbounded and never dropped**
   (`_enqueue_for_client:836-854`, and its own docstring says so). Requests are
   handled one at a time per connection (`:605-606`), but the drain task is
   independent, so an authenticated client that pipelines faster than the socket
   drains accumulates 11.26 MB per in-flight reply in server memory with no cap.

Related and bounded: the byte cap is applied in Python **after** the full `LIMIT`
fetch, so a saturated 4,096-column request reads 4,096 x 4,136 = 16.94 MB out of
Postgres and discards 8.55 MB of it. That is half of the waste A-D15's rationale
says the pre-base64 budget was chosen to avoid; the encode-then-discard half is
genuinely avoided, the read-then-discard half is not. Bounded at roughly 2x, so it
is a note rather than a defect on its own, but it is what makes F2's ceiling matter.

**Smallest fix.** None of this needs code in A5. What it needs is one line in
section 71 and in A-D14's row recording the CPU figure and the msgpack result, so
A7's client work and any later transport argument start from the measured number
rather than from the wire ratio alone.

### F9 [MINOR] `tasks/book-persistence-plan.md:3893` - A-D24 still specifies a paging request the code rejects

A-D24's decision text reads: *"the reply carries `next_before = oldest_returned_ts - 1`
together with the `tier` it was selected at, and the client passes **both** back,
`to_ms = next_before` and `tier = tier`"*.

Measured against the implementation:

```
A-D24 literal page-2 request {instrument, from_ms, to_ms: <next_before>, tier: 4}
  -> BadRequestError: tier_without_cursor
```

The implementation moved `next_before` to its own request field, which is the
coherent reading (A-D24's own authorisation rule is *"only when it arrives with a
`next_before` the server issued"*, which presumes such a field, so the row was
internally inconsistent). The change is recorded in the plan's NEXT block at
`:776-779` with its reason, and the reason is sound. What was not done is amending
the decision row, so the authority document still describes a request that returns an
error. Anyone building a second client from A-D24 - a probe, an e2e helper, the
Python side of a parity test - writes the rejected form.

This is a decision quietly re-made in a progress note rather than in the decision
that owns it.

**Smallest fix.** One edit to A-D24's row: `next_before = next_before` and
`tier = tier`, with the sentence about `to_ms` deleted.

### F10 [MINOR] `src/booksmart/heatmap/repository.py:57` - the boundary of A-D24's selection inequality is unpinned

```python
if span_s / period <= max_columns:
```

Weakening `<=` to `<` leaves **16 passed**. This is the smallest finding in the set
and I grade it as such, but it is a seam every test avoids and A-D24 states the rule
as arithmetic, so the boundary is a ruled value rather than an implementation
detail.

Why nothing sits on it: every case the suite and the plan use is far from equality.
The plan's worked row is 259,200 s / 256 = 1,012.5 against 2,600, and the suite's
spans give 30 min -> tier 0, 2 h -> tier 1, 3 days -> tier 4, 7 days -> tier 4. I ran
the ladder directly against the real function and it matches the plan's `:272` row
exactly on all four. Equality needs a span of exactly `max_columns * period` seconds,
which no test constructs.

Behaviour the mutant admits, computed against both forms of the function:

| span, `max_columns` | `<=` (real) | `<` (mutant) |
| --- | --- | --- |
| 2,600,000 ms, 2,600 | tier 0 | tier 1 |
| 10,400,000 ms, 2,600 | tier 1 | tier 2 |
| 200,000 ms, 200 | tier 0 | tier 1 |
| 259,200,000 ms, 2,600 (the plan's case) | tier 4 | tier 4 |

So a request whose finest tier fits the budget *exactly* is silently served one tier
coarser, at a quarter of the resolution from tier 1 up. Nothing errors, and nothing
in the reply tells the client it got less than it could have had.

**Smallest fix.** One case in `test_server_selects_the_tier`: `from_ms` and `to_ms`
exactly 2,600 seconds apart with the default `max_columns` must select tier 0.

---

## Refuted (checked, and clean)

1. **`get_pg_session` is a bare async generator, so `async with self._session_factory()`
   fails in production.** Refuted: `core/database.py:98` decorates it with
   `@asynccontextmanager`. The tests inject an `async_sessionmaker`, which is a
   different object shape, so this was worth checking and it holds.
2. **Reader and writer use different session factories or different databases.**
   Refuted: `main.py:2111` passes `get_pg_session` into `_build_recorder_stack` and
   `main.py:2886` passes the same callable into the repository.
3. **The model is missing a schema qualifier for a table created outside `public`.**
   Refuted: `0035_heatmap_columns.py:57` creates `public.heatmap_columns` and the
   model carries no schema, which is the same shape as every other model here.
4. **`max(1, int(max_read_bytes))` at `:89` is an unpinned guard.** It has no test,
   but it is an **equivalent** mutant: for any budget at or below zero the loop still
   keeps exactly one column, because the first column bypasses the check. Dead
   defensive code, not a hole.
5. **A missing `instrument` returns a reply instead of raising** (rev 1 step 13's
   named trap). Refuted: `msg.get("instrument", "")` gives `""`, which prefixes no
   registered root, so `get_product_for_symbol` raises `KeyError` and `:125` converts
   it to `BadRequestError`; measured reply is
   `{'ok': False, 'error': 'unresolvable_instrument:'}`.
6. **Unauthenticated requests reach the action.** Refuted:
   `_handle_client_message:1152-1154` returns `unauthorized` before the action chain
   is entered, for every action, and it is pinned generically at
   `tests/websocket/test_history_api.py:615`. A5 needs no test of its own for this.
7. **`tick_size` is read from a stored column** (rev 1 `:285`'s rule). Refuted:
   `:154` reads `spec.tick_size` off the spec resolved from the *requested*
   instrument, and the serving-side mutant is killed by
   `test_tick_size_and_row_count_are_in_the_reply`.
8. **The `getattr` removals left an orphan.** Refuted: `grep getattr` over
   `repository.py` returns nothing, `main.py:2887` is direct attribute access, and
   the field exists at `config.py:559`. Two other `getattr(settings, "heatmap_*",
   default)` fallbacks remain at `main.py:1126` and `:1757`, both with existing
   fields (`config.py:553`, `:558`) and therefore both dead in the same way - but
   both are A4's lines, and the A5 note correctly scopes its claim to "both mine".
   Leaving them is right under minimal blast radius.
9. **The middle tiers of the selection ladder are unpinned, so only tier 0 and the
   tier-4 fallback are covered.** This was my hypothesis on reading the suite's four
   spans, and it is **refuted by mutation**: making `select_tier` skip tiers 1, 2 and
   3 entirely gives **1 failed, 15 passed**, killed by
   `test_paging_holds_one_tier_across_both_pages`, whose negative control compares
   the tier an unpinned second page would select against page 1's. The ladder's
   interior is load-bearing in that test even though no test names a middle tier.
   Only the equality boundary survives, which is F10.
10. **`max(span_ms, 0)` at `:55` is an unpinned clamp, so an inverted window
    (`to_ms < from_ms`) is unguarded.** Removing the clamp leaves **16 passed**, but
    it is an **equivalent** mutant, not a hole: a negative span divided by any period
    is negative, which satisfies `<= max_columns` at index 0, so both forms return
    tier 0. The inverted window then produces an empty page from the SQL predicates
    either way. Defensive code with no reachable behaviour difference.

---

## The seven axes, answered

### 1. Do A-D15's two caps bound the reply on the path the dispatcher takes? Yes.

Measured end to end through `get_heatmap_columns` with a real `encode_column` frame:

| case | columns | raw bytes | budget | message |
| --- | --- | --- | --- | --- |
| 8 MiB budget, saturated book (4,136 B/frame) | 2,028 | 8,387,808 | 8,388,608 | 11.26 MB |
| 1-byte budget (first column kept regardless) | 1 | 4,136 | 1 | 5.7 KB |
| thin book (200 B/frame), column cap binds | 4,096 | 819,200 | 8,388,608 | 1.24 MB |

The byte cap is enforced at `:170-178`, which is where the bytes are actually
accumulated, not where the column count is decided; `spent` never exceeds `budget`
except for the single first column, whose overshoot is bounded by one frame at
4,136 bytes. The column cap is enforced in SQL at `:109`. Both caps are exercised by
a test: the byte cap by `test_byte_cap_binds_before_column_cap_at_large_n`, the
column cap by `test_truncation_keeps_the_newest_columns` (200 columns out of 300
rows) and by `test_max_columns_is_clamped`. So the "flips inside the observed range"
warning is covered on both sides, and the 11.26 MB figure independently confirms
section 71.4's 11.3 MB.

**No cap can be exceeded on any path I could construct, so there is no blocker or
major on enforcement.** The majors are on the pins: F2 shows the column cap's value
is guarded by an assertion that cannot fail, which is the way this bound will regress
if it ever does.

One arithmetic nit inside the module: the comment at `:173` says one oversized frame
is "bounded at 4 + 4*1024 bytes". The header is 40 bytes (`column.py:20`), so the
bound is 4,136, which I measured. Not worth its own finding, but the number in the
comment is wrong by the header.

### 2. Is the branch really a branch? Yes.

`git show 2d6f2d3 -- src/booksmart/websocket/server.py` is four hunks, +10 lines: one
keyword argument (`:298`), four docstring lines (`:313-316`), one assignment
(`:404`), and the four-line dispatcher branch at `:1373-1376`. `_handle_client_message`,
`_send_reply`, `_process_request`, `_enqueue_for_client`, `_drain_client_queue` and
`_send_to_client` are all untouched. The `:270` effort downgrade's stated premise
holds as written.

### 3. Test adequacy, and the same shape one level further down.

The plan's account of its own round is accurate as far as it goes: opening the range
at the top and ordering ascending do now die (measured: 3 failures and 1 failure
respectively), as do dropping the limit, the tier predicate, the instrument
predicate, and closing the range at the bottom. **Four seams remain that every test
avoids**: the return expression of the very statement those tests were written to
pin (F1), the argument list of the construction in `main()` (F5), the ruled constants
asserted against themselves (F2), and the equality boundary of the selection rule
(F10). Each is reported with the exact mutation that survives.

Two seams I suspected and could not sustain are in refutations 9 and 10: the ladder's
middle tiers are killed by the paging test's negative control, and the span clamp is
equivalent. Both are recorded so the next reader does not re-run them.

### 4. The sqlite backend's limits: honest in intent, overstated in wording.

Naming what the backend cannot check is the right call and the precedent
(`test_bar_repository_sources.py`) is real. But the compensation the docstring claims
is not the compensation that is there: the assertions read decoded header fields, not
bytes, so the substitute for the unassertable `ts` does not cover the frame either.
That is F1. What is genuinely unpinnable on this backend is a *uniform* offset, and
that is the sentence the module should carry.

### 5. The equivalent mutant, and the comment it refuted. Correct, with one number off.

Re-measured independently: `datetime.fromtimestamp(ms // 1000, tz=utc) +
timedelta(milliseconds=ms % 1000)` versus `datetime.fromtimestamp(ms / 1000, tz=utc)`
gives **0 mismatches over 700,000 random epochs spanning 2017 to 2106**. So the old
comment's claim that a float divide "can land a query bound a microsecond off a
stored ts" is indeed false for every epoch this store can hold, and the correction is
right. The mutation does survive the suite (16 passed), which is what "equivalent"
predicts.

The divergence year is slightly off: the comment at `:68` and the test docstring at
`test_column_repository.py:139` both say "around 2255"; scanning 3,000 consecutive
milliseconds at the start of every year from 2100, the **first year with any mismatch
is 2243** (1,440 of 3,000). "About 2255" is within its own hedge, but it is stated as
a measurement, so the measured number should be the one written.

No test discriminates only past 2255: `test_the_epoch_converters_round_trip_whole_milliseconds`
uses `0, 1, 999, 1000, BASE_MS, BASE_MS+1, BASE_MS+999`, all in 1970 or 2023, and its
docstring says explicitly that it is deliberately not that test. Clean.

Worth recording rather than grading: the **write** path uses the divide
(`main.py:1896`, `datetime.fromtimestamp(ts_ms / 1000.0, tz=timezone.utc)`) while the
read bound uses the split. The closed-at-top boundary therefore depends on the two
constructions agreeing exactly, which is what the measurement above establishes.
`test_store_wiring.py:790` asserts the write side with `pytest.approx`, so it would
not catch a sub-millisecond drift if one ever appeared.

### 6. The two dead `getattr` fallbacks: removal complete, no orphan.

See refutation 8.

### 7. Defects on the live reply path.

Auth is handled upstream and pinned generically (refutation 6). A missing
`instrument` raises and is delivered as a reply (refutation 5). `tick_size` comes
from the product spec resolved on the requested instrument (refutation 7). The
instrument is echoed from the request, which is what A-D16 wants and what lets a
client match reply to request. What is left is F4 (the tier range check), F7 (three
inputs answering `internal_error`) and F8 (resource cost).

**One open question rather than a finding**, because I could not find a caller to
decide it: the query matches `instrument` exactly, and the writer stores
`provider.get_symbol()` (`main.py:1940`), which strips any `:EXCHANGE` suffix
(`active_instrument.py:288`). But `get_product_for_symbol` is deliberately
suffix-tolerant and resolves `"GCZ6:COMEX"` and even `"GC"` happily. So a client
sending either form gets a well-formed reply with the right `tick_size`, zero
columns, `truncated: false` and no error. Whether that is reachable depends on what
string A7's caller passes into `fetchHeatmapHistory`, and `fetchHeatmapHistory` takes
it from its caller with no normalisation. If the answer is "always the bare symbol",
this is nothing; if not, it is a silent empty chart. Cheapest insurance either way is
one line in `get_heatmap_columns` normalising to `instrument.split(":", 1)[0]`, which
matches what the writer stores by construction rather than by convention.

---

## Plan conformance

All eleven tests rev 4's step text names at `:5006-5039` are present, under the names
it gives, plus the twelfth wiring test. Nine of the ten mutations the step lists are
demonstrated dead here; the tenth ("re-encode the frame instead of returning the
stored bytes") is dead only against the fake, which is F1.

Two deviations from the step text, both recorded in the NEXT block with reasons that
check out:

- **Four of the eleven red tests were rebuilt while implementing.** The stated reason
  is that selection already guarantees a first request cannot exceed the column cap.
  I verified the arithmetic: if `span_s / P <= max_columns` with `max_columns` an
  integer, the count of tier boundaries in `(from, to]` is at most
  `ceil(span_s / P) <= max_columns`, so only the "else the largest tier" fallback can
  truncate a first request. The rebuilt tests use exactly that shape. Sound.
- **`next_before` became its own request field.** Sound, and it is F9 only because the
  decision row was not amended with it.

Rev 1's `:277` also named "an unauthenticated request gets `unauthorized`" and "plus
the D14 registry assertion still passing". Neither appears in rev 4's step text and
neither is in the A5 suite. The first is satisfied structurally and pinned elsewhere
(refutation 6). The second cannot be satisfied at all: `HEAT_COLUMN` appears in no
`.py` file anywhere in the repository (grep over `src/` and `tests/` returns nothing;
it exists only in four plan and gate documents), so the assertion the audit row calls
"carried as a test that must stay green through A5" does not exist and never did.
That is the plan's bookkeeping, which is out of scope here, and it is recorded so the
next reader does not go looking for a test that was never written.

---

## Verified

- **`PYTHONPATH=src python -m pytest tests -q` -> 5777 passed, 27 skipped, 0 failed,
  in 7:14.** Clean.
- Two earlier full-suite runs each reported one failure, and **both were torn reads
  from the concurrent session, not real**. The first stopped at
  `tests/test_economic_calendar.py::TestCalendarPersistsHeadlines::test_headlines_are_written_and_read_back`
  (1 failed, 3638 passed under `-x`); the second, started after that, failed instead
  at
  `tests/test_journal_ingest.py::TestARebuildSaysWhichRowsItTouched::test_derived_at_moves_when_a_position_is_rebuilt`
  (1 failed, 5776 passed) and did **not** re-fail the calendar test. Each passes
  alone (66 and 71 in their own files), `pytest-randomly` is not installed so
  ordering is deterministic, neither file contains a single reference to `heatmap`,
  `websocket` or `WebSocketServer`, and nine commits from the other session landed
  during the runs (`08e4971`..`fa372c1`, including `5853550 tests(news): pin the
  headline persistence tests to a clock`). The third run, on a settled tree, is green
  end to end. Neither failure is attributable to A5.
- `PYTHONPATH=src python -m pytest tests/websocket/test_heatmap_history_action.py tests/heatmap -q`
  -> **74 passed**.
- `python -m ruff check src scripts tests` -> **All checks passed!**
- Mutation harness control, no mutation, the two A5 modules -> **16 passed**.
- **34 mutations applied and run**, per-mutation results captured. **20 killed, 11
  survived, 3 equivalent.** Of the eleven survivors, ten are reported (three under
  F1, three under F2, one each under F3, F4, F6 and F10) and one is not: removing
  `.strip()` from the instrument read survives, but the strip is speculative input
  handling with no contract behind it in either direction, so there is nothing to
  assert. The three equivalents are `max(1, ...)` on the budget, the `_to_datetime`
  divide, and the `max(span_ms, 0)` span clamp.
- Reply-size and blocking-CPU probes through the real `get_heatmap_columns` and a
  real `msgpack.packb(json.loads(...))` transcode: numbers in F8 and axis 1.
- Malformed-request probe through the real `WebSocketServer._handle_client_message`
  on an authenticated socket: table in F7.
- `inspect.getsource(main.main)` probe for F5: both assertions survive the
  62-character deletion.
- `_to_datetime` equivalence measurement: 0 mismatches over 700,000 epochs
  2017-2106; first mismatching year 2243.
- The selection ladder run directly against the real `select_tier`: 30 min -> 0,
  2 h -> 1, 3 days -> 4, 7 days -> 4, matching the plan's `:272` row.

**Could not check:** anything against production. The store is off on all three
products, migration 0035 is not applied there, and the deployed image predates
`booksmart.heatmap` entirely, so no real BKH2 frame exists and every frame in every
probe above is synthetic, exactly as section 71.5 says. The Postgres side of
`load_columns` (asyncpg returning tz-aware datetimes, and the query plan against the
`(ts, instrument, tier)` primary key with `create_default_indexes => FALSE`) is
therefore unmeasured here; the second is A3's surface, not A5's.
