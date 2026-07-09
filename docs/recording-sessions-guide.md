# Recording Sessions Guide

> How to record high-quality killzone sessions for ReplayFeed validation.

## Overview

Recording live market data during killzones serves two purposes:
1. **Demo insurance**: When the Rithmic demo expires, recordings allow continued development
2. **Reproducible testing**: Validate indicators and system behavior with real market data

### Recording Mode

The `RITHMIC_RECORDING_MODE` environment variable controls what data is captured:

| Mode | During Killzone | Outside Killzone |
|------|-----------------|------------------|
| `full` | MBO + MBP | MBO + MBP |
| `killzone` *(default)* | MBO + MBP | MBP only |
| `mbp` | MBP only | MBP only |

For session recording, `killzone` mode is recommended — it captures high-fidelity MBO (individual order events) exactly when it matters and drops back to MBP otherwise, reducing file size significantly.

## Prerequisites

- Active Rithmic demo account
- Environment configured (see `docs/rithmic-integration-guide.md`)
- `data/recordings/` directory exists

## Recording Commands

### Basic Recording
```bash
python scripts/test_rithmic_connection.py --record
```

### Killzone-Only Recording (Recommended)
```bash
python scripts/test_rithmic_connection.py --record --killzone-only
```
This pauses recording outside killzones to save storage and focus on high-quality data.

## Target Sessions

### Priority 1: NY Sessions (Highest Volume)
| Killzone | UTC Time | Priority | Notes |
|----------|----------|----------|-------|
| **NY2** | 14:40-15:30 | ⭐⭐⭐ | Most significant, highest volume |
| **NY3** | 15:40-16:30 | ⭐⭐⭐ | Strong continuation |
| **NY1** | 14:00-14:30 | ⭐⭐ | Market open volatility |

### Priority 2: London Sessions
| Killzone | UTC Time | Priority | Notes |
|----------|----------|----------|-------|
| **LON2** | 08:40-09:30 | ⭐⭐ | London high activity |
| **LON1** | 07:30-08:25 | ⭐⭐ | London open |

### Priority 3: Asia/Late NY
| Killzone | UTC Time | Priority | Notes |
|----------|----------|----------|-------|
| **ASIA1/2** | 01:00-03:50 | ⭐ | Lower volume, useful for thin market testing |
| **NY5/6** | 19:40-22:40 | ⭐ | Evening wrap-up |

## Recording Checklist

### Before Recording
- [ ] Verify demo is active: `python scripts/rithmic_proof_of_life.py`
- [ ] Check market status: market should be open
- [ ] Ensure `data/recordings/` exists
- [ ] Clear disk space (expect ~50-100MB per killzone)

### During Recording
- [ ] Monitor console for event counts
- [ ] Watch for connection drops (auto-reconnect should handle)
- [ ] Note any unusual behavior in a log

### After Recording
- [ ] Verify file created in `data/recordings/`
- [ ] Check file size (should be 10-100MB for a full killzone)
- [ ] Validate with ReplayFeed:
  ```bash
  FEED_MODE=replay REPLAY_FILE=data/recordings/GCM5_xxx.jsonl python -m booksmart.main
  ```
- [ ] Count events match: recorded N, replayed N

## Expected File Format

Each recording is a JSONL file (one JSON object per line):
```jsonl
{"timestamp": "2026-03-29T14:40:00.123456Z", "type": "trade", "raw": {...}}
{"timestamp": "2026-03-29T14:40:00.234567Z", "type": "mbo", "raw": {...}}
{"timestamp": "2026-03-29T14:40:00.345678Z", "type": "bbo", "raw": {...}}
```

In `killzone` mode, `type: "mbo"` events only appear during active killzones. Outside killzones you will see `type: "mbp"` (aggregated price levels) instead. Both replay correctly via `ReplayFeed`.

### File Naming Convention
- Basic: `GCM5_YYYYMMDD_HHMMSS.jsonl`
- Killzone-specific: `GCM5_NY2_YYYYMMDD_HHMMSS.jsonl`

## Quality Metrics

### Good Recording
- 1000+ trades per 30-minute killzone
- 5000+ MBO events per killzone
- Validation ratio > 0.95 (few dropped events)
- No gaps > 1 minute

### Warning Signs
- Very few events → market may be thin/closed
- Many dropped events → check validation stats
- Large gaps → possible disconnection (check reconnects)
- File < 1MB → incomplete session

## Sprint Recording Goals

### Minimum Viable
- [ ] **2 full killzone sessions** (any)
- [ ] Both validate successfully with ReplayFeed

### Target
- [ ] **1 NY2 session** (highest priority)
- [ ] **1 LON2 session** (European coverage)
- [ ] **1 other session** (variety)

### Stretch
- [ ] 5+ sessions across different killzones
- [ ] At least one "thin market" session (Asia or late NY)

## ReplayFeed Validation

After recording, validate each session:

```bash
# Quick validation (instant replay)
FEED_MODE=replay REPLAY_FILE=data/recordings/GCM5_NY2_20260329.jsonl \
  python scripts/replay_session.py --speed=0

# Real-time validation
FEED_MODE=replay REPLAY_FILE=data/recordings/GCM5_NY2_20260329.jsonl \
  python scripts/replay_session.py --speed=1

# Check all indicators fire
# Output should show non-zero counts for:
# - TradeEvent processed
# - OrderBookEvent processed  
# - AbsorptionEvent emitted
# - DeltaUpdate emitted
# - VPINUpdate emitted
```

## Troubleshooting

### No events recorded
1. Check market is open: `from booksmart.feeds.rithmic.config import is_market_open; print(is_market_open())`
2. Verify connection: `feed.get_status()["connected"]`
3. Check subscription: instrument in `subscribed` list?

### Recording interrupted
- Files are flushed periodically; partial recordings are usually usable
- Restart recording; new file will be created
- Previous partial file can still be validated

### ReplayFeed errors
- Check file exists and is readable
- Verify JSON format (each line must be valid JSON)
- Check timestamps are ISO8601 format with timezone

## Storage Notes

- Recordings are stored in `data/recordings/` (gitignored)
- Back up recordings separately — they're irreplaceable after demo expires
- Compress old recordings: `gzip data/recordings/GCM5_*.jsonl`
- Expected sizes:
  - 30-minute killzone: 10-50MB
  - Full trading day: 200-500MB

## Recording Schedule Template

| Date | Session | Killzone | Status | File | Notes |
|------|---------|----------|--------|------|-------|
| YYYY-MM-DD | NY | NY2 | ☐ Pending | - | - |
| YYYY-MM-DD | LON | LON2 | ☐ Pending | - | - |
| YYYY-MM-DD | NY | NY1-NY3 | ☐ Pending | - | - |
