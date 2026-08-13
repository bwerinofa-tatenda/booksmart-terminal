# Section 31 — Data Recording and Replay

> **Scope:** Replay feeds (`ReplayFeed`, `ReplayOptionsFeed`) and the status of the killzone JSONL recording subsystem (currently **reserved / not implemented**).

---

## 31.1 Killzone JSONL Recording — Reserved, Not Wired

**Status:** *Conceptual only.* The `RecordingMode` enum exists in `src/booksmart/config.py` (`FULL`, `KILLZONE_ONLY`, `MBP_ONLY`) but **no code path consumes it**. There is no `src/booksmart/feeds/recording.py`, no recording-writer task in `main.py`, and no JSONL files are produced by the runtime. `Settings.recordings_dir` (`{DATA_ROOT}/recordings`) is created at startup by `Settings.ensure_data_dirs()` but remains empty.

The original design intent — recording all `TradeEvent`, `BBOEvent`, and `OrderBookEvent` to JSONL files during active killzones — is preserved here as a reference for future implementation. The intended modes were:

| Mode | What would be recorded | Bandwidth |
|---|---|---|
| `FULL` | All MBO ticks | Highest (~20–50 MB/killzone) |
| `KILLZONE_ONLY` | MBO during killzones, MBP otherwise | Medium |
| `MBP_ONLY` | Order book snapshots only | Lowest |

If recording is reactivated, `KILLZONE_ONLY` is the recommended default. Recording all 23 hours of GC overnight session at MBO resolution would consume impractical disk space.

**Practical implication:** for now, replay corpora must be obtained externally (manually-captured NATS dumps, third-party tick data) rather than from BookSmart's own runtime.

---

## 31.2 `ReplayFeed` — Replaying JSONL Recordings

**File:** `src/booksmart/feeds/simulator/replay_feed.py`

`ReplayFeed` implements `BaseFeed` and replays a JSONL recording file through the same `stream()` interface as `NatsFeed`. This allows every indicator to run unchanged against historical data, provided someone produces a JSONL recording in the expected format.

Activated via:
```env
FEED_MODE=replay
REPLAY_FILE=/app/data/recordings/<your_recording>.jsonl
REPLAY_SPEED=1.0   # 1.0 = real-time, 10.0 = 10x faster, 0.0 = instant
REPLAY_LOOP=false  # true = loop file indefinitely
```

`REPLAY_SPEED=0.0` (instant) delivers all events as fast as possible — useful for indicator validation without waiting for real-time playback. `REPLAY_LOOP=true` causes `ReplayFeed` to restart from the beginning of the file on EOF for sustained integration testing.

Each line of the JSONL file is a JSON-serialised event dict with a `"type"` discriminator field. The exact schema is defined inside `replay_feed.py` and must match the producer's serialisation format.

---

## 31.3 `ReplayOptionsFeed` — Replaying Options Chain Recordings

**File:** `src/booksmart/options/feeds/replay_feed.py`

Replays options chain snapshots from a JSONL file. The recording format is one `OptionsChainSnapshot` JSON per line. Used in:

- CI integration tests that require options data without API credentials.
- UOA detector validation against known-good historical chains.
- `OptionsEngine` pipeline testing with controlled inputs.

`ReplayOptionsFeed.provides_greeks()` returns `True` or `False` based on whether the first recorded snapshot contains non-null `delta` or `gamma` values, correctly inferring the original feed type (CBOE provides Greeks; NATS does not, so `OptionsEngine` runs the local `GreeksCalculator` instead).

Recording these files is currently a manual scripting exercise (see `scripts/record_gc_options.py` if present).

---

## 31.4 Replay Feed Activation

The `FeedMode` enum in `config.py`:

```python
class FeedMode(str, Enum):
    SYNTHETIC = "synthetic"   # SyntheticFeed — generated data, no files
    REPLAY = "replay"         # ReplayFeed — JSONL file
    NATS = "nats"             # NatsFeed — live from C# bridge
```

`main.py` selects the appropriate feed implementation based on `Settings.feed_mode`. `REPLAY` mode requires `REPLAY_FILE` to be set; `ReplayFeed.connect()` will fail loudly if the file is missing.

---

## 31.5 If You Need Recording Today

Until the runtime recording subsystem is wired, two practical options:

1. **External NATS capture** — start a `nats sub 'rithmic.>'` consumer outside BookSmart and write the messages to a file. This produces a raw bridge-level dump rather than an event-level JSONL, so a separate replay-translator tool is required to convert it into `ReplayFeed`-compatible input.
2. **Run against `SyntheticFeed`** for indicator and AI-pipeline validation that doesn't need historical fidelity. Synthetic feed produces deterministic-ish output suitable for regression testing.

If recording becomes a hard requirement, the implementation work is straightforward: a `RecordingFeedWrapper` that decorates any `BaseFeed`, intercepts `stream()`, writes each event to a per-killzone JSONL file under `Settings.recordings_dir`, and respects the existing `RecordingMode` enum.
