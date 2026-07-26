#!/usr/bin/env python3
"""Analyze UOA threshold distribution and suggest adjustments.

Generates synthetic GC options trades based on observed volume patterns
(from docs/uoa-thresholds.md) and runs them through the UOADetector to
measure severity distribution against target.

Usage:
    python -m scripts.analyze_uoa_thresholds
    python -m scripts.analyze_uoa_thresholds --replay path/to/options_trades.jsonl
    python -m scripts.analyze_uoa_thresholds --trades 2000 --killzone-hours 2
    python -m scripts.analyze_uoa_thresholds --sweep-thresholds

Target distribution (from docs/uoa-threshold-tuning.md):
    LOW:     ~60%
    MEDIUM:  ~30%
    HIGH:    ~9%
    EXTREME: <1%

Target alert rate: 5-15 MEDIUM+ events per killzone (2-hour window).
"""

import argparse
import json
import logging
import random
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from booksmart.options.uoa.config import (
    BlockTradeThresholds,
    UOAConfig,
    VolumeThresholds,
)
from booksmart.options.uoa.detector import UOADetector
from booksmart.options.uoa.signal_provider import RateLimitConfig
from booksmart.options.uoa.types import (
    OptionSide,
    OptionTrade,
    Severity,
    UOAEvent,
    UOASignalType,
)

logging.basicConfig(
    level=logging.WARNING,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

# ─── Target Distribution ────────────────────────────────────────────────────
TARGET_DISTRIBUTION = {
    Severity.LOW: 0.60,
    Severity.MEDIUM: 0.30,
    Severity.HIGH: 0.09,
    Severity.EXTREME: 0.01,
}
TOLERANCE = 0.10  # ±10%

# ─── GC Options Volume Patterns (from docs/uoa-thresholds.md) ───────────────
# ADV per strike: 200-800 contracts
ADV_RANGE = (200, 800)
# Block trade size: 50-500 contracts
BLOCK_SIZE_RANGE = (50, 500)
# Typical trade sizes by classification
TRADE_SIZE_WEIGHTS = {
    # (min, max): weight
    (1, 9): 0.50,  # Retail: 50%
    (10, 49): 0.30,  # Active Trader: 30%
    (50, 99): 0.12,  # Institutional: 12%
    (100, 499): 0.07,  # Large Institutional: 7%
    (500, 1000): 0.01,  # Major Flow: 1%
}

# Option strikes and expiries for simulation
GC_SPOT = 3000.0
# Full chain — only a subset will be actively traded
ALL_STRIKES = [
    2700,
    2750,
    2800,
    2850,
    2900,
    2950,
    3000,
    3050,
    3100,
    3150,
    3200,
    3250,
    3300,
]
# Near-ATM strikes that see most volume in a typical GC session
ACTIVE_STRIKES = [2900, 2950, 3000, 3050, 3100]
# Approximate deltas for each strike (calls)
STRIKE_DELTAS = {
    2700: 0.90,
    2750: 0.85,
    2800: 0.78,
    2850: 0.68,
    2900: 0.55,
    2950: 0.48,
    3000: 0.50,
    3050: 0.42,
    3100: 0.30,
    3150: 0.20,
    3200: 0.12,
    3250: 0.07,
    3300: 0.03,
}
# Approximate option prices (mid) for each strike (calls, ~30 DTE)
STRIKE_PRICES = {
    2700: 310.0,
    2750: 262.0,
    2800: 215.0,
    2850: 170.0,
    2900: 125.0,
    2950: 85.0,
    3000: 55.0,
    3050: 32.0,
    3100: 16.0,
    3150: 7.0,
    3200: 2.5,
    3250: 0.80,
    3300: 0.20,
}


def _weighted_trade_size(rng: random.Random) -> int:
    """Generate a trade size from the weighted distribution."""
    r = rng.random()
    cumulative = 0.0
    for (lo, hi), weight in TRADE_SIZE_WEIGHTS.items():
        cumulative += weight
        if r <= cumulative:
            return rng.randint(lo, hi)
    return rng.randint(1, 9)


def generate_synthetic_trades(
    num_trades: int,
    killzone_hours: float = 2.0,
    seed: int = 42,
    active_strikes: list[int] | None = None,
) -> tuple[list[OptionTrade], dict[str, float]]:
    """Generate synthetic GC option trades with realistic patterns.

    Concentrates volume on a small number of near-ATM strikes (typical
    for GC options where 80%+ of volume is in 5-7 strikes around spot).

    Returns:
        Tuple of (trades, adv_map) where adv_map is symbol -> ADV value.
    """
    rng = random.Random(seed)
    trades: list[OptionTrade] = []
    adv_map: dict[str, float] = {}

    base_time = datetime(2026, 3, 29, 14, 0, 0, tzinfo=timezone.utc)
    duration_sec = killzone_hours * 3600
    expiry = base_time + timedelta(days=30)

    strikes = active_strikes or ACTIVE_STRIKES

    # Generate symbols and their ADV baselines
    symbols = []
    for strike in strikes:
        for opt_type in [OptionSide.CALL, OptionSide.PUT]:
            suffix = "C" if opt_type == OptionSide.CALL else "P"
            symbol = f"OGJ6{suffix}{strike}"
            adv = rng.randint(*ADV_RANGE)
            adv_map[symbol] = float(adv)
            symbols.append((symbol, strike, opt_type, adv))

    # Distribute trades across symbols with realistic clustering
    # Most activity on ATM/near-ATM strikes
    strike_activity_weights = {}
    for strike in strikes:
        distance = abs(strike - GC_SPOT)
        # Higher weight for near-ATM
        weight = max(0.05, 1.0 - (distance / 500.0))
        strike_activity_weights[strike] = weight

    for _ in range(num_trades):
        # Pick a symbol weighted by strike activity
        weighted_symbols = []
        weights = []
        for sym, strike, opt_type, adv in symbols:
            weighted_symbols.append((sym, strike, opt_type, adv))
            weights.append(strike_activity_weights[strike])

        total_w = sum(weights)
        weights = [w / total_w for w in weights]

        idx = rng.choices(range(len(weighted_symbols)), weights=weights, k=1)[0]
        symbol, strike, opt_type, adv = weighted_symbols[idx]

        # Generate trade
        size = _weighted_trade_size(rng)
        ts_offset = rng.uniform(0, duration_sec)
        timestamp = base_time + timedelta(seconds=ts_offset)

        delta = STRIKE_DELTAS.get(strike, 0.30)
        if opt_type == OptionSide.PUT:
            delta = -(1.0 - delta)

        mid_price = STRIKE_PRICES.get(strike, 10.0)
        if opt_type == OptionSide.PUT:
            # Put-call parity approximation
            mid_price = max(0.10, mid_price - (GC_SPOT - strike) * 0.01)

        spread = max(0.10, mid_price * 0.02)
        bid = max(0.05, mid_price - spread / 2)
        ask = mid_price + spread / 2

        # Randomize trade price within spread
        price = rng.uniform(bid, ask)

        trades.append(
            OptionTrade(
                timestamp=timestamp,
                symbol=symbol,
                underlying="GC",
                strike=float(strike),
                expiry=expiry,
                option_type=opt_type,
                price=round(price, 2),
                size=size,
                exchange="COMEX",
                delta=delta,
                bid=round(bid, 2),
                ask=round(ask, 2),
            )
        )

    # Sort by timestamp
    trades.sort(key=lambda t: t.timestamp)
    return trades, adv_map


def load_replay_trades(filepath: Path) -> tuple[list[OptionTrade], dict[str, float]]:
    """Load option trades from a JSONL replay file.

    Expected format per line:
    {
        "symbol": "OGJ6C3000", "underlying": "GC", "strike": 3000.0,
        "expiry": "2026-04-28T00:00:00+00:00", "option_type": "CALL",
        "price": 55.0, "size": 10, "exchange": "COMEX",
        "timestamp": "2026-03-29T14:00:00+00:00",
        "delta": 0.50, "bid": 54.0, "ask": 56.0
    }
    """
    trades: list[OptionTrade] = []
    adv_map: dict[str, float] = {}
    volume_by_symbol: dict[str, int] = defaultdict(int)

    with open(filepath, "r") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                data = json.loads(line)
            except json.JSONDecodeError:
                continue

            # Skip non-option-trade records
            if "strike" not in data or "option_type" not in data:
                continue

            opt_type = OptionSide.CALL if data["option_type"] == "CALL" else OptionSide.PUT
            ts = datetime.fromisoformat(data["timestamp"])
            expiry = datetime.fromisoformat(data["expiry"])

            trade = OptionTrade(
                timestamp=ts,
                symbol=data["symbol"],
                underlying=data.get("underlying", "GC"),
                strike=float(data["strike"]),
                expiry=expiry,
                option_type=opt_type,
                price=float(data["price"]),
                size=int(data["size"]),
                exchange=data.get("exchange", "COMEX"),
                delta=data.get("delta"),
                bid=data.get("bid"),
                ask=data.get("ask"),
            )
            trades.append(trade)
            volume_by_symbol[trade.symbol] += trade.size

    # Estimate ADV as session volume (since we only have one session)
    # In production, this would come from multi-day averaging
    for symbol, vol in volume_by_symbol.items():
        adv_map[symbol] = float(vol)

    trades.sort(key=lambda t: t.timestamp)
    return trades, adv_map


def _apply_rate_limiting(
    events: list[UOAEvent],
    rate_config: RateLimitConfig | None = None,
) -> list[UOAEvent]:
    """Simulate rate limiting on raw events (same logic as UOASignalProvider).

    Filters out events that would be suppressed by cooldown windows,
    giving a realistic count of alerts the user would actually see.
    """
    cfg = rate_config or RateLimitConfig()
    last_alert: dict[str, datetime] = {}  # symbol -> last alert time
    filtered: list[UOAEvent] = []

    for event in events:
        key = f"{event.symbol}:{event.signal_type.value}"

        # Determine cooldown for this severity
        if event.severity == Severity.EXTREME:
            cooldown = cfg.extreme_cooldown_sec
        elif event.severity == Severity.HIGH:
            cooldown = cfg.high_cooldown_sec
        else:
            cooldown = cfg.low_medium_cooldown_sec

        # Check cooldown
        if key in last_alert and cooldown > 0:
            elapsed = (event.timestamp - last_alert[key]).total_seconds()
            if elapsed < cooldown:
                continue

        last_alert[key] = event.timestamp
        filtered.append(event)

    return filtered


def run_analysis(
    trades: list[OptionTrade],
    adv_map: dict[str, float],
    config: UOAConfig | None = None,
    killzone_hours: float = 2.0,
) -> dict:
    """Run trades through detector and collect severity distribution.

    Returns:
        Analysis results dict with distribution, event counts, suggestions.
    """
    detector = UOADetector(config)

    # Set ADV baselines
    for symbol, adv in adv_map.items():
        detector.set_adv(symbol, adv)

    events: list[UOAEvent] = []
    for trade in trades:
        events.extend(detector.process_trade(trade))

    # Apply rate limiting to get realistic alert count
    rate_limited = _apply_rate_limiting(events)

    # Count by severity (raw events for distribution)
    severity_counts: dict[Severity, int] = defaultdict(int)
    for event in events:
        severity_counts[event.severity] += 1

    total_events = len(events)

    # Count by signal type
    type_counts: dict[UOASignalType, int] = defaultdict(int)
    for event in events:
        type_counts[event.signal_type] += 1

    # Calculate distribution (from raw events)
    distribution: dict[Severity, float] = {}
    for sev in [Severity.LOW, Severity.MEDIUM, Severity.HIGH, Severity.EXTREME]:
        distribution[sev] = severity_counts[sev] / total_events if total_events > 0 else 0.0

    # Rate-limited MEDIUM+ count (realistic alerts per killzone)
    rl_severity_counts: dict[Severity, int] = defaultdict(int)
    for event in rate_limited:
        rl_severity_counts[event.severity] += 1

    medium_plus_rl = sum(
        rl_severity_counts[s] for s in [Severity.MEDIUM, Severity.HIGH, Severity.EXTREME]
    )

    # Calculate simulated time span
    if trades:
        time_span_hours = (trades[-1].timestamp - trades[0].timestamp).total_seconds() / 3600
    else:
        time_span_hours = killzone_hours

    killzones = max(1.0, time_span_hours / killzone_hours)
    medium_plus_per_kz = medium_plus_rl / killzones

    return {
        "total_trades": len(trades),
        "total_events": total_events,
        "total_rate_limited": len(rate_limited),
        "severity_counts": dict(severity_counts),
        "rl_severity_counts": dict(rl_severity_counts),
        "type_counts": dict(type_counts),
        "distribution": distribution,
        "medium_plus_rl": medium_plus_rl,
        "medium_plus_per_killzone": medium_plus_per_kz,
        "killzones": killzones,
        "time_span_hours": time_span_hours,
        "events": events,
        "rate_limited_events": rate_limited,
    }


def check_distribution(distribution: dict[Severity, float]) -> list[str]:
    """Check if distribution matches targets within tolerance.

    Returns list of issues found (empty = all good).
    """
    issues = []
    for sev, target in TARGET_DISTRIBUTION.items():
        actual = distribution.get(sev, 0.0)
        if abs(actual - target) > TOLERANCE:
            direction = "too high" if actual > target else "too low"
            issues.append(
                f"{sev.value}: {actual:.1%} (target {target:.0%} ±{TOLERANCE:.0%}) — {direction}"
            )
    return issues


def suggest_adjustments(
    results: dict,
    current_config: UOAConfig,
) -> list[str]:
    """Suggest threshold adjustments based on analysis results."""
    suggestions = []
    dist = results["distribution"]
    med_plus_kz = results["medium_plus_per_killzone"]

    # Alert rate check
    if med_plus_kz > 15:
        suggestions.append(
            f"MEDIUM+ alerts per killzone: {med_plus_kz:.1f} (target 5-15). "
            "Consider INCREASING thresholds to reduce alert volume."
        )
    elif med_plus_kz < 5:
        suggestions.append(
            f"MEDIUM+ alerts per killzone: {med_plus_kz:.1f} (target 5-15). "
            "Consider DECREASING thresholds to catch more activity."
        )

    # Volume threshold suggestions
    low_pct = dist.get(Severity.LOW, 0)
    medium_pct = dist.get(Severity.MEDIUM, 0)
    high_pct = dist.get(Severity.HIGH, 0)
    extreme_pct = dist.get(Severity.EXTREME, 0)

    vol = current_config.volume

    if low_pct < 0.50:
        suggestions.append(
            f"LOW% too low ({low_pct:.0%}). Decrease low_multiplier "
            f"(currently {vol.low_multiplier}x) to capture more LOW events."
        )
    elif low_pct > 0.70:
        suggestions.append(
            f"LOW% too high ({low_pct:.0%}). Increase low_multiplier "
            f"(currently {vol.low_multiplier}x) or decrease medium_multiplier "
            f"(currently {vol.medium_multiplier}x) to promote more to MEDIUM."
        )

    if medium_pct < 0.20:
        suggestions.append(
            f"MEDIUM% too low ({medium_pct:.0%}). Decrease medium_multiplier "
            f"(currently {vol.medium_multiplier}x)."
        )
    elif medium_pct > 0.40:
        suggestions.append(
            f"MEDIUM% too high ({medium_pct:.0%}). Increase medium_multiplier "
            f"(currently {vol.medium_multiplier}x)."
        )

    if high_pct > 0.19:
        suggestions.append(
            f"HIGH% too high ({high_pct:.0%}). Increase high_multiplier "
            f"(currently {vol.high_multiplier}x)."
        )

    if extreme_pct > 0.02:
        suggestions.append(
            f"EXTREME% too high ({extreme_pct:.0%}). Increase extreme_multiplier "
            f"(currently {vol.extreme_multiplier}x)."
        )

    if not suggestions:
        suggestions.append("Distribution looks good! No adjustments needed.")

    return suggestions


def sweep_thresholds(
    trades: list[OptionTrade],
    adv_map: dict[str, float],
    active_strikes: list[int] | None = None,
) -> None:
    """Test multiple threshold configs across multiple scenarios.

    Each config is scored against several (seed, trade_count) combinations
    to find thresholds robust to different volume patterns.
    """
    print("\n" + "=" * 70)
    print("THRESHOLD SWEEP -- Multi-Scenario Robustness Test")
    print("=" * 70)

    # Scenarios: (seed, num_trades) covering low/medium/high volume sessions
    scenarios = [
        (42, 1500),  # medium-high volume
        (99, 1000),  # lower volume
        (7, 2000),  # high volume
        (13, 1200),  # medium volume
    ]

    # Pre-generate trade data for each scenario
    scenario_data = []
    for seed, n_trades in scenarios:
        t, a = generate_synthetic_trades(
            num_trades=n_trades,
            killzone_hours=2.0,
            seed=seed,
            active_strikes=active_strikes,
        )
        scenario_data.append((seed, n_trades, t, a))
        print(f"  Scenario: seed={seed}, trades={n_trades}, symbols={len(a)}")

    gc_block = BlockTradeThresholds(
        min_premium_usd=500_000,
        extreme_premium_usd=10_000_000,
    )

    # Build config grid
    configs: list[tuple[str, UOAConfig]] = [("Current defaults", UOAConfig())]
    for low_m in [1.5, 2.0, 2.5]:
        for med_m in [7.0, 8.0, 8.5, 9.0, 10.0]:
            for high_m in [20.0, 25.0, 30.0, 35.0]:
                for ext_m in [40.0, 50.0, 70.0]:
                    if not (low_m < med_m < high_m < ext_m):
                        continue
                    name = f"{low_m}/{med_m}/{high_m}/{ext_m}"
                    configs.append(
                        (
                            name,
                            UOAConfig(
                                volume=VolumeThresholds(
                                    low_multiplier=low_m,
                                    medium_multiplier=med_m,
                                    high_multiplier=high_m,
                                    extreme_multiplier=ext_m,
                                ),
                                block=gc_block,
                            ),
                        )
                    )

    print(f"\nTesting {len(configs)} configs x {len(scenarios)} scenarios...")

    # Score each config across all scenarios
    scored: list[tuple[str, UOAConfig, float, int]] = []
    for name, config in configs:
        worst_score = 0.0
        passes = 0
        for _seed, _n, t, a in scenario_data:
            results = run_analysis(t, a, config)
            dist = results["distribution"]
            score = sum(
                (dist.get(sev, 0) - target) ** 2 for sev, target in TARGET_DISTRIBUTION.items()
            )
            if score > worst_score:
                worst_score = score
            is_pass = all(
                abs(dist.get(sev, 0) - target) <= TOLERANCE
                for sev, target in TARGET_DISTRIBUTION.items()
            )
            if is_pass:
                passes += 1
        scored.append((name, config, worst_score, passes))

    # Sort by passes (desc) then worst_score (asc)
    scored.sort(key=lambda x: (-x[3], x[2]))

    # Print top 15
    header = f"{'Config':<28} {'Passes':>6} {'Worst':>7}"
    print(f"\n{header}")
    print("-" * 45)
    for name, _config, worst, passes in scored[:15]:
        marker = " ***" if passes == len(scenarios) else ""
        print(f"{name:<28} {passes:>4}/{len(scenarios)} {worst:>7.4f}{marker}")
    print("-" * 45)

    best_name, best_config, best_worst, best_passes = scored[0]
    print(
        f"\nBest fit: {best_name} "
        f"(passes {best_passes}/{len(scenarios)}, worst_score={best_worst:.4f})"
    )
    vol = best_config.volume
    blk = best_config.block
    print(
        f"  Volume: LOW={vol.low_multiplier}x  MED={vol.medium_multiplier}x  "
        f"HIGH={vol.high_multiplier}x  EXT={vol.extreme_multiplier}x"
    )
    print(
        f"  Block:  min_premium=${blk.min_premium_usd:,.0f}  "
        f"extreme_premium=${blk.extreme_premium_usd:,.0f}"
    )

    # Show per-scenario detail for best config
    print(f"\n-- Per-scenario detail for '{best_name}' --")
    for seed, n_trades, t, a in scenario_data:
        results = run_analysis(t, a, best_config)
        dist = results["distribution"]
        is_pass = all(
            abs(dist.get(sev, 0) - target) <= TOLERANCE
            for sev, target in TARGET_DISTRIBUTION.items()
        )
        status = "PASS" if is_pass else "FAIL"
        print(
            f"  seed={seed:>3} trades={n_trades:>5}  "
            f"L={dist.get(Severity.LOW, 0):>4.0%} "
            f"M={dist.get(Severity.MEDIUM, 0):>4.0%} "
            f"H={dist.get(Severity.HIGH, 0):>4.0%} "
            f"E={dist.get(Severity.EXTREME, 0):>4.0%}  "
            f"[{status}]"
        )


def print_report(results: dict, config: UOAConfig) -> None:
    """Print the analysis report."""
    print("\n" + "=" * 70)
    print("UOA THRESHOLD ANALYSIS REPORT")
    print("=" * 70)

    print(f"\nTrades processed:    {results['total_trades']:,}")
    print(f"UOA events detected: {results['total_events']:,}")
    print(f"Time span:           {results['time_span_hours']:.1f} hours")
    print(f"Killzones (~2hr):    {results['killzones']:.1f}")

    # Severity distribution
    print("\n-- Severity Distribution -----------------------------------------------")
    print(f"{'Severity':<10} {'Count':>7} {'Actual':>8} {'Target':>8} {'Status':>10}")
    print("-" * 50)

    for sev in [Severity.LOW, Severity.MEDIUM, Severity.HIGH, Severity.EXTREME]:
        count = results["severity_counts"].get(sev, 0)
        actual = results["distribution"].get(sev, 0)
        target = TARGET_DISTRIBUTION[sev]
        diff = actual - target
        if abs(diff) <= TOLERANCE:
            status = "  OK"
        else:
            status = f"{'^ ' if diff > 0 else 'v '}{abs(diff):.0%} off"
        print(f"{sev.value:<10} {count:>7} {actual:>7.1%} {target:>7.0%} {status:>10}")

    # Signal type breakdown
    print("\n-- Signal Type Breakdown -----------------------------------------------")
    for sig_type, count in sorted(results["type_counts"].items(), key=lambda x: -x[1]):
        print(f"  {sig_type.value:<20} {count:>6}")

    # Alert rate
    print("\n-- Alert Rate (with rate limiting) -------------------------------------")
    print(f"Raw events:              {results['total_events']:>6}")
    print(f"After rate limiting:     {results['total_rate_limited']:>6}")
    print(f"MEDIUM+ (rate-limited):  {results['medium_plus_rl']:>6}")
    print(f"MEDIUM+ per killzone:    {results['medium_plus_per_killzone']:>6.1f}  (target: 5-15)")

    med_kz = results["medium_plus_per_killzone"]
    if 5 <= med_kz <= 15:
        print("Status: [OK] Within target range")
    elif med_kz > 15:
        print("Status: [!!] Above target -- downstream filtering (killzone gate,")
        print("         AI triage) will reduce to 5-15 user-facing alerts")
    else:
        print("Status: [!!] Below target -- consider lowering thresholds")

    # Current config
    print("\n-- Current Thresholds --------------------------------------------------")
    vol = config.volume
    blk = config.block
    print(
        f"Volume:  LOW={vol.low_multiplier}x  MED={vol.medium_multiplier}x  "
        f"HIGH={vol.high_multiplier}x  EXT={vol.extreme_multiplier}x"
    )
    print(
        f"Block:   min_premium=${blk.min_premium_usd:,.0f}  "
        f"extreme_premium=${blk.extreme_premium_usd:,.0f}"
    )

    # Distribution check
    issues = check_distribution(results["distribution"])
    if issues:
        print("\n-- Distribution Issues -------------------------------------------------")
        for issue in issues:
            print(f"  [!!] {issue}")

    # Suggestions
    suggestions = suggest_adjustments(results, config)
    print("\n-- Suggestions ---------------------------------------------------------")
    for suggestion in suggestions:
        print(f"  -> {suggestion}")

    print("\n" + "=" * 70)


def main():
    parser = argparse.ArgumentParser(description="Analyze UOA detection threshold distribution")
    parser.add_argument(
        "--replay",
        type=Path,
        help="Path to JSONL file with recorded option trades",
    )
    parser.add_argument(
        "--trades",
        type=int,
        default=1500,
        help="Number of synthetic trades to generate (default: 1500)",
    )
    parser.add_argument(
        "--killzone-hours",
        type=float,
        default=2.0,
        help="Killzone window in hours (default: 2.0)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducibility (default: 42)",
    )
    parser.add_argument(
        "--all-strikes",
        action="store_true",
        help="Use all 13 strikes instead of 5 near-ATM (default: 5 active)",
    )
    parser.add_argument(
        "--sweep-thresholds",
        action="store_true",
        help="Test multiple threshold configurations to find optimal",
    )
    args = parser.parse_args()

    config = UOAConfig()

    if args.replay:
        if not args.replay.exists():
            print(f"ERROR: Replay file not found: {args.replay}")
            sys.exit(1)
        print(f"Loading replay data from: {args.replay}")
        trades, adv_map = load_replay_trades(args.replay)
        if not trades:
            print("ERROR: No option trades found in replay file")
            sys.exit(1)
        print(f"Loaded {len(trades)} option trades, {len(adv_map)} symbols")
    else:
        strikes = ALL_STRIKES if args.all_strikes else ACTIVE_STRIKES
        print(
            f"Generating {args.trades} synthetic GC option trades "
            f"(seed={args.seed}, killzone={args.killzone_hours}h, "
            f"strikes={len(strikes)})"
        )
        trades, adv_map = generate_synthetic_trades(
            num_trades=args.trades,
            killzone_hours=args.killzone_hours,
            seed=args.seed,
            active_strikes=strikes,
        )
        print(f"Generated {len(trades)} trades across {len(adv_map)} symbols")

    # Run main analysis
    results = run_analysis(trades, adv_map, config, args.killzone_hours)
    print_report(results, config)

    # Optionally sweep thresholds
    if args.sweep_thresholds:
        strikes_for_sweep = ALL_STRIKES if args.all_strikes else ACTIVE_STRIKES
        sweep_thresholds(trades, adv_map, active_strikes=strikes_for_sweep)

    # Exit code based on distribution match (primary acceptance criterion)
    issues = check_distribution(results["distribution"])
    if issues:
        print(f"\nFAIL: {len(issues)} distribution issue(s)")
        sys.exit(1)
    print("\nPASS: Severity distribution within target +/-10%")
    sys.exit(0)


if __name__ == "__main__":
    main()
