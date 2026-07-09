# Rithmic Integration Guide

> Everything needed to connect BookSmart to Rithmic live data via R|Trader Pro demo.

## Account Setup

- **Demo type**: R|Trader Pro 2-week trial (live market data)
- **System name**: `Rithmic Paper Trading` (for demo/paper accounts)
- **Gateway**: `paper` (demo) or `chicago` (live production)
- **Primary instrument**: `GCM5:COMEX` (Gold June 2025 futures)

## Connection Architecture

```
RithmicFeed
  ├── ConnectionManager  — SSL socket lifecycle, state machine, reconnection
  ├── HeartbeatMonitor   — Independent keepalive, dead connection detection
  ├── MBOHandler         — Protobuf → OrderBookEvent normalization
  ├── TradeHandler       — Protobuf → TradeEvent normalization
  └── OrderBook          — In-memory book built from MBO events (shared instance)
```

### Connection State Machine

```
DISCONNECTED → CONNECTING → AUTHENTICATING → CONNECTED → SUBSCRIBING → STREAMING
                                                                          ↓
FATAL ← (bad creds/banned)                                          RECONNECTING
                                                                      ↓        ↑
                                                                   BACKOFF ────┘
```

**Fatal patterns** (no retry): invalid credentials, login failed, account disabled/suspended/banned, not authorized, unsupported version, license expired.

### Reconnection Strategy
- Exponential backoff: base 1s, max 60s, with 0.5 jitter
- Connect timeout: 10s
- Login timeout: 15s
- On reconnect: re-subscribe all instruments, emit `FeedReconnected` event with warm-up window
- Warm-up period: 60s after reconnect (data may be stale/partial)
- Silence timeout: 90s — no data received = dead connection

### Actual Connection Details (Discovered)

| Setting | Value | Notes |
|---------|-------|-------|
| Gateway URI | `wss://rituz00100.rithmic.com/` | WebSocket over SSL, port 443 |
| Protocol | R Protocol (protobuf over WebSocket) | NOT R|API+ (different host pattern) |
| System Info Request | Template ID 16 | Returns available systems and their login URIs |
| Login Request | Template ID 10 | Uses template_version "5.27" |
| FCM/IB ID | "Rithmic" | For direct trial accounts; brokers use their own codes |

## Protocol Details

- **Transport**: Protobuf messages over SSL WebSocket
- **Data type**: MBO (Market-By-Order) — individual order-level updates, not just aggregated price levels
- **MBO actions**: ADD, MODIFY, DELETE — each with order_id, side, price, size
- **Trade data**: Individual fills with exchange timestamp, price, volume, side (buyer/seller initiated)
- **BBO**: Best bid/offer updates derived from order book state

### Critical: MBO vs MBP

R|Trader Pro demo **should** provide MBO data for futures. If it only provides MBP (Market-By-Price / aggregated levels), the entire order book reconstruction approach needs rethinking. **Verify MBO availability immediately on first connection.**

### Protobuf Template IDs

| Template ID | Message Type | Description |
|-------------|--------------|-------------|
| 10 | RequestLogin | Login request |
| 11 | ResponseLogin | Login response (rp_code "0" = success) |
| 16 | RequestRithmicSystemInfo | Get available systems |
| 17 | ResponseRithmicSystemInfo | System info with gateway URIs |
| 19 | ResponseHeartbeat | Heartbeat response |
| 75 | Reject | Error/rejection message |
| 77 | ForcedLogout | Server-initiated logout |
| 101/118 | Subscription responses | Market data subscription acks |
| 150 | LastTrade | Trade tick data |
| 151 | BestBidOffer | BBO update |
| 156 | OrderBook | MBP (aggregated levels) — NOT what we want |
| 160 | DepthByOrder | MBO (individual orders) — THIS is what we need |

### Protobuf Quirks Discovered

1. **Timestamp format**: Rithmic uses `ssboe` (seconds since beginning of epoch) + `usecs` (microseconds). Convert with: `datetime.fromtimestamp(ssboe + usecs / 1_000_000, tz=timezone.utc)`

2. **Array fields**: Many fields in DepthByOrder are arrays (e.g., `depth_price[]`, `depth_size[]`, `exchange_order_id[]`). Access first element: `msg.depth_price[0]`

3. **Update types**: MBO update_type enum: 1=NEW (ADD), 2=CHANGE (MODIFY), 3=DELETE

4. **Transaction types**: 1=BUY, 2=SELL

5. **Aggressor field**: In LastTrade, `aggressor` is a string "B" or "S" (or "BUY"/"SELL")

6. **rp_code responses**: Login success = rp_code[0] == "0". Any other value is an error.

7. **System info redirect**: After requesting system info, you may get a different gateway URI for login. Must reconnect to that URI.

## Protobuf Status

The `RithmicFeed` is **fully implemented** with protobuf decoding using the `async_rithmic` library bindings. The proto files are in `src/booksmart/feeds/rithmic/proto/`.

## Environment Variables

```env
FEED_MODE=rithmic
RITHMIC_USER=<your_demo_username>
RITHMIC_PASSWORD=<your_demo_password>
RITHMIC_SYSTEM=Rithmic Paper Trading
RITHMIC_GATEWAY=paper
RITHMIC_APP_NAME=booksmart
RITHMIC_APP_VERSION=1.0.0
RITHMIC_INSTRUMENTS=GCM5:COMEX
RITHMIC_RECORDING_MODE=killzone
RITHMIC_CONNECT_TIMEOUT=10.0
RITHMIC_RECONNECT_BASE_DELAY=1.0
RITHMIC_RECONNECT_MAX_DELAY=60.0
RITHMIC_WARM_UP_SECONDS=60.0
RITHMIC_SILENCE_TIMEOUT=90.0
```

### Recording Modes

Controls MBO vs MBP subscription to balance fidelity against bandwidth:

| Mode | During Killzone | Outside Killzone |
|------|-----------------|------------------|
| `full` | MBO + MBP | MBO + MBP |
| `killzone` | MBO + MBP | MBP only |
| `mbp` | MBP only | MBP only |

`killzone` (default) is recommended — MBO provides individual order-level data (template_id 160, with `exchange_order_id`) during active sessions, falling back to aggregated MBP (template_id 156) outside killzones. The client monitors killzone boundaries every 5 seconds and dynamically subscribes/unsubscribes.

## Market Hours & Edge Cases

### COMEX Gold Futures Trading Hours (UTC)
- **Open**: Sunday 23:00 UTC
- **Close**: Friday 22:00 UTC
- **Daily break**: 22:00-23:00 UTC (Mon-Thu)

### Expected Behavior by Period

| Period | Expected Data | Notes |
|--------|---------------|-------|
| Market open (trading hours) | Full MBO/trade stream | Normal operation |
| Daily break (22:00-23:00 UTC) | No data | Connection stays alive, no events |
| Weekend (Sat-Sun before 23:00) | No data | Market closed |
| Pre-market (thin liquidity) | Sparse data | Lower event rate, wider spreads |
| Rithmic maintenance | Connection may drop | Usually brief, auto-reconnect handles it |

### Handling Edge Cases

The `RithmicFeed` includes market status awareness:
```python
from booksmart.feeds.rithmic.config import get_market_status, is_market_open

status = get_market_status()
# Returns: {
#   "market_open": True/False,
#   "in_maintenance": True/False,
#   "expect_data": True/False,
#   "next_open": "Sunday 23:00 UTC" (if closed),
#   ...
# }
```

## Data Recording

Use `scripts/test_rithmic_connection.py --record` to:
1. Connect to Rithmic with live credentials
2. Capture raw events to a file
3. Replay later with `ReplayFeed` for testing without a live connection

**Do this early in the demo period** — you only have 2 weeks of access.

Recorded event types depend on `RITHMIC_RECORDING_MODE` — in `killzone` mode, files captured during a killzone will contain MBO events (`type: "mbo"`); files captured outside will contain only MBP (`type: "mbp"`).

### Killzone Recording Strategy

Record during high-volume killzones for best data quality:
- **NY1-NY2** (14:00-15:30 UTC): Maximum volume, most valuable
- **LON1-LON2** (07:30-09:30 UTC): Good European session data
- Target: **At least 3 full killzone sessions** before demo expires

## Monitoring & Metrics

### get_status() Output

```python
status = feed.get_status()
# Returns comprehensive dict including:
# - Connection state, uptime, reconnect count
# - Heartbeat RTT, last message times
# - Order book levels/orders
# - Trade/MBO validation stats (received, yielded, dropped)
# - Market status (open, maintenance, expect_data)
```

### Prometheus Metrics

```python
metrics = feed.get_prometheus_metrics()
# Returns text in Prometheus exposition format:
# rithmic_connected{gateway="paper"} 1
# rithmic_trades_total{gateway="paper"} 12345
# rithmic_market_open{instrument="GCM5:COMEX"} 1
# ...
```

## Feed Event Flow (from main.py)

```python
async for event in feed.stream():
    if isinstance(event, TradeEvent):
        → absorption.on_trade(event)
        → delta.on_trade(event)
        → programs.on_trade(event)
        → vpin.on_trade(event)
        → programs.check_detection() (once per second)

    elif isinstance(event, BBOEvent):
        → order_book.update_bbo(event)
        → programs.on_bbo_update(bid, bid_size, ask, ask_size)

    elif isinstance(event, OrderBookEvent):
        → order_book.process_mbo_event(event)  # only for non-Rithmic feeds
        → heatmap.on_mbo_event(event, order_book)
        → liquidity.on_book_update(order_book)
        → heatmap.on_book_update(order_book)
```

Note: For `RithmicFeed`, the `MBOHandler` already processes MBO events on the shared `OrderBook` instance — `main.py` skips the `order_book.process_mbo_event()` call to avoid double-processing.

## Rithmic-Specific Config (`feeds/rithmic/config.py`)

Contains gateway mapping (hostname/port per region), system names, market hours definitions, and all connection tuning parameters.

## Troubleshooting

### Common Errors

| Error | Cause | Solution |
|-------|-------|----------|
| `SSL certificate verify failed` | Wrong gateway URL or network issue | Check `RITHMIC_GATEWAY` setting, verify internet connection |
| `Connection refused` | Firewall blocking port 443 | Allow outbound WSS connections |
| `invalid credentials` | Wrong username/password | Double-check env vars, ensure demo is active |
| `login failed` | Account issue | Contact Rithmic support, verify demo hasn't expired |
| `account disabled/suspended` | Trial expired or violation | Request new demo or check account status |
| `not authorized` | Missing data permissions | Ensure demo includes market data for GCM5 |
| `Silence timeout` | No data received for 90s | Check if market is open; may be normal outside trading hours |
| `Heartbeat timeout` | Connection dead but not closed | Auto-reconnect should trigger; check network stability |

### Debugging Steps

1. **Check market status first**:
   ```python
   from booksmart.feeds.rithmic.config import get_market_status
   print(get_market_status())
   ```

2. **Verify credentials**:
   ```bash
   echo $RITHMIC_USER $RITHMIC_GATEWAY
   ```

3. **Run proof-of-life script**:
   ```bash
   python scripts/rithmic_proof_of_life.py
   ```

4. **Check connection state**:
   ```python
   print(feed.get_status())
   ```

5. **Monitor with Prometheus metrics**:
   ```python
   print(feed.get_prometheus_metrics())
   ```

### No Data During Market Hours?

1. Check `get_status()` — is `market_status.expect_data` True?
2. Verify subscription: is instrument in `subscribed` list?
3. Check `last_message_received` timestamp
4. Look for `events_dropped_*` counters in validation stats
5. Check for MBP vs MBO: template_id 160 = MBO (good), 156 = MBP (bad)

### Connection Keeps Dropping?

1. Check `reconnects` counter and `last_reconnect_reason`
2. Review `heartbeat_rtt` — high latency (>5s) indicates network issues
3. Look for FATAL state — no auto-retry, manual intervention required
4. Check if happening during daily break (22:00-23:00 UTC) — expected

### Data Quality Issues?

1. Check `validation_ratio` in trade/MBO stats — should be close to 1.0
2. High `events_dropped_stale` — clock sync issue or data delay
3. High `events_dropped_invalid` — unexpected data format, check logs
4. High `events_dropped_duplicate` — normal for some exchanges

