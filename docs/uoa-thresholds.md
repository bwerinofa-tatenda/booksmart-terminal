# UOA Detection Thresholds — GC Options on COMEX

## CME Rule 526 Block Trade Thresholds

Block trades are privately negotiated transactions executed apart from the public auction market. Per CME Rule 526, minimum quantity thresholds apply.

### COMEX Gold Options Block Trade Minimums

| Product | Symbol | Description | Minimum Contracts | Reporting Window |
|---------|--------|-------------|-------------------|------------------|
| Gold Option | OG | Standard GC options | **50** | 15 minutes |
| Gold Weekly Friday Option | OG1-OG5 | Weekly expirations | **10** | 15 minutes |
| Micro Gold Option | OMG | 1/10th size | **25** | 15 minutes |

### Related Gold Products

| Product | Symbol | Description | Minimum Contracts | Reporting Window |
|---------|--------|-------------|-------------------|------------------|
| Gold Futures | GC | 100 oz contract | 50 | 15 minutes |
| Gold Futures TAS | GCT | Trade-at-Settlement | 50 | 15 minutes |
| E-Mini Gold Futures | QO | 50 oz contract | 25 | 15 minutes |
| Micro Gold Futures | MGC | 10 oz contract | 25 | 15 minutes |

**Source**: CME Group Block Trade Minimum Thresholds List (RA2402-5)

---

## UOA Detection Thresholds

### Volume-Based Thresholds

| Metric | Threshold | Description |
|--------|-----------|-------------|
| **ADV Multiple** | 2.0x | Volume > 2x ADV flags as unusual |
| **Block Trade** | 50 contracts | Single trade ≥50 contracts (OG) |
| **Sweep Candidate** | 10 contracts | Minimum size for sweep detection |

### Institutional Order Size Heuristics

Based on typical GC options market activity:

| Order Size | Classification | Notes |
|------------|----------------|-------|
| 1-9 contracts | Retail | Small speculative trades |
| 10-49 contracts | Active Trader | Could be retail or small institutional |
| 50-99 contracts | Institutional | Meets block trade threshold |
| 100-499 contracts | Large Institutional | Significant positioning |
| 500+ contracts | Major Flow | Likely hedge fund or dealer |

### Contract Value Reference (GC = $3,000/oz)

| Contracts | Notional Value | Delta Exposure (ATM) |
|-----------|----------------|---------------------|
| 10 | $3,000,000 | ~$1,500,000 |
| 50 | $15,000,000 | ~$7,500,000 |
| 100 | $30,000,000 | ~$15,000,000 |
| 500 | $150,000,000 | ~$75,000,000 |

*GC contract = 100 oz gold. ATM delta ≈ 0.50*

---

## Aggressor Detection

Rithmic `LastTrade` message includes `aggressor` field:

```protobuf
enum TransactionType {
    BUY  = 1;  // Buyer lifted the offer
    SELL = 2;  // Seller hit the bid
}
optional TransactionType aggressor = 112003;
```

### Interpretation

| Aggressor | Market Impact | Interpretation |
|-----------|---------------|----------------|
| BUY (1) | Lifts offer | Bullish intent — willing to pay up |
| SELL (2) | Hits bid | Bearish intent — willing to sell down |

---

## ADV Baseline Strategy

### Transition Timeline

| Days | Source | Method |
|------|--------|--------|
| 1-4 | External (Barchart) | Fetch daily ADV per strike |
| 5+ | Rolling Intraday | 5-day rolling average from own data |

### Fallback Logic

1. If external fetch fails → use previous day's cached ADV
2. If no cache available → skip UOA detection for that strike
3. Log transition: `"ADV baseline switched from external source to rolling intraday (5-day)"`

### ADV Sources

| Source | Type | Cost | Notes |
|--------|------|------|-------|
| **Barchart** | Web scraping | Free | Volume column on options page |
| CME DataMine | Official | Paid | Historical tick data |
| Quandl/Nasdaq | API | Paid | End-of-day options data |
| Own Data | Rolling | Free | After 5 days of collection |

---

## Unusual Activity Flags

### Primary Signals

1. **Volume Spike**: Current volume > 2x ADV
2. **Block Trade**: Single trade ≥ 50 contracts
3. **Sweep Pattern**: Multiple rapid trades across strikes
4. **OI Surge**: Open interest change > 20% intraday

### Secondary Signals

1. **Aggressor Imbalance**: >70% same direction in 5-min window
2. **Premium Paid**: Trades consistently at ask (calls) or bid (puts)
3. **Unusual Strike**: Activity in far OTM strikes (>15% from spot)
4. **Expiration Clustering**: Heavy activity in near-term expirations

---

## Implementation Notes

### Symbol Format

```
OG{month}{year}{C/P}{strike}

Examples:
- OGJ6C2800 = April 2026 Call $2800
- OGM6P2600 = June 2026 Put $2600

Month codes: F=Jan, G=Feb, H=Mar, J=Apr, K=May, M=Jun,
             N=Jul, Q=Aug, U=Sep, V=Oct, X=Nov, Z=Dec
```

### Data Requirements

- **Rithmic TICKER_PLANT**: LastTrade with aggressor field
- **Rithmic subscription**: CME COMEX options data (~$40/month)
- **Historical storage**: SQLite for rolling ADV calculation

### Performance Targets

- ADV lookup: <1ms per symbol
- UOA detection: <10ms per trade
- Baseline refresh: Daily at market open
