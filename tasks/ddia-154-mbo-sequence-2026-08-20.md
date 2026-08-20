# #154: the MBO exchange sequence number is decoded on the wire and discarded

Phase 12 item, `docs/ddia-alignment-sprint-2026-08-09.md:283-303`. This file is the spec and the
progress log for it.

## STATUS

- **STATUS:** in progress, layer 1 only (observation, no behaviour change)
- **LAST UPDATED:** 2026-08-20
- **DONE:** nothing committed yet
- **NEXT:** write the failing test in `tests/integration/test_nats_feed.py` and commit it alone, so
  the red state is in git history. Command: `PYTHONPATH=src python -m pytest
  tests/integration/test_nats_feed.py -q -k mbo_sequence`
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
  exposed it in neither `get_stats()` nor `system_metrics`, so the question it was built to answer is
  still unanswerable from production and can only be read from a test. Do not repeat that. The
  rate-limited log line is what makes this reachable from `docker logs`, and `get_stats()` carries
  the numbers for anything that reads the feed's status.

## Handover, and why it is not mine to apply

Persisting the counters to `system_metrics` needs a `set_gauge` call in
`src/booksmart/monitoring/service.py`, beside the existing `bridge.mbo_count` at `:694-697`. That
file was last committed today by the other session on this working tree (`9c9b82d`), so it is not
mine to edit. The exact addition is one call per counter against `status.get("mbo_sequence.<name>")`.

## Success criteria

1. `_K_SEQUENCE_NUMBER` is read on the MBO path.
2. Per-instrument last-seen tracking that treats an intra-batch repeat as normal.
3. Six counters, keyed by instrument, covering `first`, `absent`, `repeat`, `advance`, `gap` and
   `backwards`, plus the total count of missing sequence numbers across all gaps.
4. A gap or a backwards step logs at the first occurrence and every thousandth after it, matching
   the cadence `_empty_mbp_discards` already uses at `nats_feed.py:1241-1250`.
5. `get_stats()` carries the numbers.
6. No behaviour change: the same events reach the queue, in the same order, and the order book is
   untouched.
7. `PYTHONPATH=src python -m pytest tests -q` green and `python -m ruff check src scripts tests`
   clean, both with output shown.
8. Every guard mutated, killed and reverted per `pin-the-defect`.
