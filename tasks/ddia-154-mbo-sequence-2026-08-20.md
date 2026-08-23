# #154: the MBO exchange sequence number is decoded on the wire and discarded

Phase 12 item, `docs/ddia-alignment-sprint-2026-08-09.md:283-303`. This file is the spec and the
progress log for it.

## STATUS

- **STATUS:** ✅ **layer 1 complete, both halves, and DEPLOYED in `74eb7e2f` on 2026-08-22.** The
  "not deployed" this line carried is struck. Confirmed by ancestry rather than by reading:
  `6f48039` and `f145842` are both ancestors of the deployed commit. **NEXT's open question is
  therefore answered by events** - it asked whether to deploy an instrument while the feed was
  dark, and the instrument shipped inside the heatmap Phase 2 deploy rather than on its own
  schedule. The feed is live again as of the 2026-08-23 22:00Z reopen, so OPEN's real question,
  whether Rithmic populates `sequence_number` on this account, is now answerable and is the one
  thing left here
- **LAST UPDATED:** 2026-08-20
- **DONE:**
  - `daaa7d0` the ten tests, committed on their own so the red state is in history. They errored on
    `AttributeError: module 'booksmart.feeds.nats_feed' has no attribute
    'reset_mbo_sequence_tracking'`
  - `6f48039` the implementation in `src/booksmart/feeds/nats_feed.py`: the tracking block at
    `:129-238`, the `_record_mbo_sequence` call in `_deserialize_tick`'s MBO branch at `:1316`, and
    `**_mbo_sequence_totals()` in `get_status()` at `:610`
  - green: 6014 passed, 27 skipped. `ruff check src scripts tests` clean
  - `pin-the-defect`: 15 mutations applied, all 15 killed, file restored and re-run green. The set
    covers every branch of `_record_mbo_sequence`, both keying decisions, both halves of the status
    payload, all three ways to break the log cadence, and the call site itself
  - `3e77c77` the record: D296 in `docs/work-inventory.md`, the sprint section, and the Phase 12 row
  - `a5a71e4` the guard that pins the wire constants the tests restate, and the lesson behind it
  - `91d25b4` the three export tests, committed on their own. One of the three was red, on an empty
    published set against the seven expected; the other two are guards that hold either way
  - `f145842` the export in `src/booksmart/monitoring/service.py:664-690`, and the fourth assertion
    added to the first test to close the one real survivor of its mutation pass. Seven of eight
    mutants killed; the survivor drops the trailing dot from the key prefix, which no other status
    key distinguishes, so it is equivalent rather than unguarded. Green: 6018 passed, 27 skipped
- **NEXT:** nothing. Layer 1 is finished, and the one thing that follows it is the operator's:
  whether to deploy an instrument while the feed is dark, since a deploy recreates the containers
  and there is no live MBO to instrument until Rithmic returns
- **DECIDED:** see the decisions section; four calls are already taken and should not be re-argued
- **OPEN:** whether Rithmic populates `sequence_number` at all on this account. Not answerable while
  the market data plant refuses, which is the whole reason layer 1 is an instrument rather than a fix

## What the item says, and what measurement changed about it

The item is right that the value is discarded. `_K_SEQUENCE_NUMBER = 18` is declared at
`src/booksmart/feeds/nats_feed.py:88` and a grep across `src/` returns that declaration and nothing
else, so nothing reads it. The bridge does put it on the wire:
`services/rithmic-bridge/src/Rithmic/MessageRouter.cs:335` reads it off `DepthByOrder` and `:351`
stamps it onto the published tick, and `NormalizedTick.cs:82` carries it as `[Key(18)]`.

Three things measured on 2026-08-20 change what should be built. All three are code facts, readable
without live data.

**1. The sequence is per batch, not per tick.** `HandleMbo` (`MessageRouter.cs:322-358`) takes one
`DepthByOrder` message, computes `count` across its parallel repeated fields, and publishes `count`
separate ticks in a loop, every one of them carrying the same `sequenceNumber` computed once at
`:335` outside the loop. `:356-357` counts the elements past the first, which is the bridge telling
us batches of more than one are expected. So a naive last-seen comparison sees every tick after the
first in a batch as a duplicate, and a detector that treats a repeat as an anomaly would fire
constantly on a healthy stream.

**2. An absent sequence is indistinguishable from zero.** `:335` is
`dbo.HasSequenceNumber ? dbo.SequenceNumber : 0`, so a stream where Rithmic never populates the
field arrives as an unbroken run of zeros. A gap detector keyed on that would never fire and would
report a clean stream, which is the worst possible failure for a loss detector: silence that reads
as health. Nothing in Python or in the database persists the value, so this cannot be settled from
stored data.

**3. The prescribed remedy is unsafe in one of the two modes the book supports.** The item says to
force `OrderBook.clear()` on a gap. `process_mbo_event` returns immediately at
`src/booksmart/feeds/rithmic/order_book.py:100-101` once `_has_mbp_source` is set, which `:257-258`
sets on the first MBP frame of any kind, and `__init__` at `:67-71` records that the flag is never
reset, not even by `clear()`. So on a feed carrying MBP the level view is MBP-sourced and MBO writes
nothing to it, while `:288` records that every MBP message after the first is a delta. Clearing an
MBP-built book because of a gap in a stream that no longer writes it would discard a good book and
leave it to rebuild by delta. The clear must be conditional on the MBO path actually being the level
source, and the docstring at `:91-98` already states that the simulator case is exactly that.

## Decisions

- **D1. Layer 1 is observation only.** Decode, track, count, log. No `clear()`, no
  `ingest_loss_events` write, no `OrderBook` change, no new config. The reason is finding 2: the
  action half cannot be specified correctly until the stream's own semantics are measured, and the
  only way to measure them is to ship the instrument. This is the same call `6e5a747` made for the
  empty MBP frame, in the same file, and the commit message for it states the reasoning in the same
  terms.
- **D2. Absent is counted separately from clean.** A distinct `absent` counter is the discriminator
  finding 2 demands. If production returns all-absent, the item closes as unbuildable on this feed
  rather than passing as a clean stream.
- **D3. A repeat is a normal outcome, not an anomaly.** Finding 1. The counters name four ordinary
  outcomes (`absent`, `repeat`, `advance`, `first`) and two anomalies (`gap`, `backwards`), so a
  healthy stream is legible rather than merely quiet.
- **D4. The counters are logged as well as counted.** `6e5a747` added `_empty_mbp_discards` and
  exposed it in neither `get_status()` nor `system_metrics`, so the question it was built to answer
  is still unanswerable from production and can only be read from a test. Do not repeat that. The
  rate-limited log line is what makes this reachable from `docker logs`, and `get_status()` carries
  the numbers for anything that reads the feed's status. The feed's status method is `get_status()`;
  there is no `get_stats()`, and a test written against one fails on `AttributeError`.

## The export, and why it stopped being a handover

Persisting the counters to `system_metrics` needs a `set_gauge` call in
`src/booksmart/monitoring/service.py`, which enumerates its gauges one by one rather than iterating
the feed's status, so a new status key reaches nothing until a line is added for it. This section
first said the file was not mine to edit, because the other session on this tree had committed it
hours earlier (`9c9b82d`). That was the right reading at the time and the wrong one to keep: their
work there was committed and pushed, the path was clean in the working tree, and file ownership was
the only thing holding the item in the handover bin. Ownership had resolved, so the work came back
to me and was done. The mitigation for a shared tree is procedural rather than abstention: check
`git diff` on the path immediately before committing, and commit path-scoped.

Three decisions inside it, none of them re-openable without a reason:

- **D5. All seven counters are exported, not the two anomalies.** `first`, `absent`, `repeat`,
  `advance`, `gap`, and `backwards` are exclusive over MBO ticks, so their sum is comparable against
  `bridge.mbo_count`, and a shortfall there is loss between the bridge and this process, which is a
  different channel from the sequence gaps themselves. `missing` counts lost sequence numbers rather
  than ticks and sits outside that sum. Exporting `gap` alone would give a number with nothing to
  divide it by, and `repeat` against `advance` is the ratio that says whether one sequence still
  covers a whole `DepthByOrder` batch, which is the fact D1 defers the action half on.
- **D6. The keys are selected by prefix, not listed.** The list already exists, in
  `_MBO_SEQUENCE_OUTCOMES`. A second copy in the monitoring service would be a hand-maintained
  mirror that drifts silently. The type test in the same condition is load-bearing rather than
  defensive: `mbo_sequence.by_instrument` is a nested dict, `float()` raises on it, and the block
  sits inside a blanket `except Exception: pass` that would swallow the raise along with every
  bridge gauge declared below it.
- **D7. No alert threshold.** Same call D141 took on `feed.queue_overflow_drops` three lines above,
  for the same reason: the base rate is unmeasured, which is the whole reason the item exists, so an
  alert set today would either sit permanently lit or never fire and there is no way to tell which
  from here. The gauges are the input to that decision, not a substitute for it.

## Success criteria

1. `_K_SEQUENCE_NUMBER` is read on the MBO path.
2. Per-instrument last-seen tracking that treats an intra-batch repeat as normal.
3. Six counters, keyed by instrument, covering `first`, `absent`, `repeat`, `advance`, `gap` and
   `backwards`, plus the total count of missing sequence numbers across all gaps.
4. A gap or a backwards step logs at the first occurrence and every thousandth after it, matching
   the cadence `_empty_mbp_discards` already uses at `nats_feed.py:1241-1250`.
5. `get_status()` carries the numbers.
6. No behaviour change: the same events reach the queue, in the same order, and the order book is
   untouched.
7. `PYTHONPATH=src python -m pytest tests -q` green and `python -m ruff check src scripts tests`
   clean, both with output shown.
8. Every guard mutated, killed and reverted per `pin-the-defect`.
9. The counters reach `system_metrics`, so the question can be answered from production rather than
   only from a test. This is criterion 5 finished rather than a second reading of it: a status
   method nothing samples is still a number that never leaves the process.

All nine met on 2026-08-20. Criterion 3 shipped seven counters rather than six: `missing` is the
width the gaps swallowed and is carried alongside the six outcomes, because one gap of five hundred
and five hundred gaps of one are different failures and a single number cannot tell them apart.
