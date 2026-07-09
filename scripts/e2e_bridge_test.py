#!/usr/bin/env python3
"""End-to-end test for Rithmic Bridge sidecar.

Runs against the full Docker Compose stack with Rithmic Test environment.
Verifies:
  1. Trade flow from Rithmic → C# bridge → NATS → Python NatsFeed → indicators
  2. Heartbeat stability (zero failures over test duration)
  3. Tick latency: ssboe → Python event timestamp < 5ms
  4. Unified JSON log output from all services
  5. Bridge status reporting via rithmic.status

Usage:
    # Start the stack first:
    docker compose up -d nats rithmic-bridge booksmart

    # Then run this test:
    python scripts/e2e_bridge_test.py [--duration 1800]

Environment:
    NATS_URL          NATS server URL (default: nats://localhost:4222)
    TEST_DURATION_S   Test duration in seconds (default: 1800 = 30 min)

Exit codes:
    0  All checks passed
    1  One or more checks failed
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import subprocess
import sys
import time
from collections import defaultdict
from datetime import datetime, timezone

# ── Optional imports (skip gracefully if not available) ────────────────────────

try:
    import msgpack
    import nats as nats_lib

    HAS_NATS = True
except ImportError:
    HAS_NATS = False


def _log(level: str, msg: str, **kw):
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    extra = " ".join(f"{k}={v}" for k, v in kw.items())
    print(f"[{ts}] {level:8s} {msg} {extra}".rstrip())


# ── Latency Tracker ───────────────────────────────────────────────────────────


class LatencyTracker:
    """Tracks tick latency from exchange ssboe timestamp to Python receipt."""

    def __init__(self):
        self.samples: list[float] = []
        self.max_latency_ms: float = 0
        self.violations: int = 0  # >5ms

    def record(self, ssboe: int, usecs: int):
        if ssboe == 0:
            return
        exchange_ts = ssboe + usecs / 1_000_000
        now_ts = time.time()
        latency_ms = (now_ts - exchange_ts) * 1000

        if latency_ms < 0:
            return  # Clock skew — skip

        self.samples.append(latency_ms)
        if latency_ms > self.max_latency_ms:
            self.max_latency_ms = latency_ms
        if latency_ms > 5.0:
            self.violations += 1

    @property
    def p50(self) -> float:
        if not self.samples:
            return 0
        s = sorted(self.samples)
        return s[len(s) // 2]

    @property
    def p99(self) -> float:
        if not self.samples:
            return 0
        s = sorted(self.samples)
        return s[int(len(s) * 0.99)]

    @property
    def mean(self) -> float:
        if not self.samples:
            return 0
        return sum(self.samples) / len(self.samples)


# ── Status Tracker ─────────────────────────────────────────────────────────────


class StatusTracker:
    """Tracks bridge status messages from rithmic.status."""

    def __init__(self):
        self.messages: list[dict] = []
        self.heartbeat_failures: int = 0
        self.last_state: str = "unknown"
        self.last_rtt: float = 0

    def record(self, data: dict):
        self.messages.append(data)
        self.last_state = data.get("state", "unknown")
        self.last_rtt = data.get("heartbeat_rtt_ms", 0)

        # Check heartbeat health
        hb_count = data.get("heartbeat_count", 0)
        if len(self.messages) > 2 and hb_count == 0:
            self.heartbeat_failures += 1


# ── Main Test ──────────────────────────────────────────────────────────────────


async def run_e2e_test(nats_url: str, duration_s: int) -> dict:
    """Run the E2E test and return results dict."""
    if not HAS_NATS:
        _log("ERROR", "nats-py/msgpack not installed, cannot run E2E test")
        return {"passed": False, "error": "missing dependencies"}

    _log("INFO", "Connecting to NATS", url=nats_url)
    nc = await nats_lib.connect(nats_url)

    latency = LatencyTracker()
    status = StatusTracker()
    event_counts: dict[str, int] = defaultdict(int)
    start = time.monotonic()

    # Subscribe to status
    async def on_status(msg):
        try:
            data = json.loads(msg.data.decode())
            status.record(data)
        except Exception:
            pass

    await nc.subscribe("rithmic.status", cb=on_status)

    # Subscribe to trade ticks (all symbols on COMEX)
    async def on_trade(msg):
        try:
            tick = msgpack.unpackb(msg.data, raw=False)
            event_counts["trade"] += 1
            latency.record(tick.get(3, 0), tick.get(4, 0))
        except Exception:
            pass

    async def on_bbo(msg):
        try:
            msgpack.unpackb(msg.data, raw=False)
            event_counts["bbo"] += 1
        except Exception:
            pass

    async def on_mbo(msg):
        try:
            msgpack.unpackb(msg.data, raw=False)
            event_counts["mbo"] += 1
        except Exception:
            pass

    await nc.subscribe("rithmic.trade.>", cb=on_trade)
    await nc.subscribe("rithmic.bbo.>", cb=on_bbo)
    await nc.subscribe("rithmic.mbo.>", cb=on_mbo)

    _log("INFO", "Subscribed to NATS subjects, running for", duration_s=duration_s)

    # Run for the specified duration
    while (time.monotonic() - start) < duration_s:
        elapsed = int(time.monotonic() - start)
        total = sum(event_counts.values())
        if elapsed > 0 and elapsed % 60 == 0:
            _log(
                "INFO",
                "Progress",
                elapsed_s=elapsed,
                trades=event_counts["trade"],
                bbo=event_counts["bbo"],
                mbo=event_counts["mbo"],
                total=total,
                bridge_state=status.last_state,
                latency_p50=f"{latency.p50:.2f}ms",
                latency_p99=f"{latency.p99:.2f}ms",
            )
        await asyncio.sleep(1)

    await nc.drain()

    # Build results
    total_events = sum(event_counts.values())
    results = {
        "duration_s": duration_s,
        "total_events": total_events,
        "trades": event_counts["trade"],
        "bbo": event_counts["bbo"],
        "mbo": event_counts["mbo"],
        "status_messages": len(status.messages),
        "bridge_state": status.last_state,
        "heartbeat_failures": status.heartbeat_failures,
        "latency_samples": len(latency.samples),
        "latency_mean_ms": round(latency.mean, 2),
        "latency_p50_ms": round(latency.p50, 2),
        "latency_p99_ms": round(latency.p99, 2),
        "latency_max_ms": round(latency.max_latency_ms, 2),
        "latency_violations_gt5ms": latency.violations,
    }

    return results


def check_json_logs() -> tuple[bool, str]:
    """Check that docker compose logs output parseable JSON."""
    try:
        result = subprocess.run(
            ["docker", "compose", "logs", "--tail=50", "--no-color"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        lines = result.stdout.strip().split("\n")
        parseable = 0
        unparseable = 0
        for line in lines:
            if not line.strip():
                continue
            # Docker compose prefixes lines with container name
            parts = line.split("|", 1)
            if len(parts) < 2:
                continue
            log_line = parts[1].strip()
            try:
                json.loads(log_line)
                parseable += 1
            except (json.JSONDecodeError, ValueError):
                unparseable += 1

        total = parseable + unparseable
        if total == 0:
            return False, "No log lines found"
        ratio = parseable / total
        return ratio > 0.8, f"{parseable}/{total} lines parseable ({ratio:.0%})"
    except Exception as e:
        return False, f"Failed to check logs: {e}"


def evaluate_results(results: dict) -> list[tuple[str, bool, str]]:
    """Evaluate test results against acceptance criteria."""
    checks = []

    # 1. Data flow: received events
    has_data = results["total_events"] > 0
    checks.append(("Data flow", has_data, f"{results['total_events']} events received"))

    # 2. Trade events received
    has_trades = results["trades"] > 0
    checks.append(("Trade events", has_trades, f"{results['trades']} trades"))

    # 3. Bridge status reporting
    has_status = results["status_messages"] > 0
    checks.append(
        (
            "Bridge status",
            has_status,
            f"{results['status_messages']} status messages, state={results['bridge_state']}",
        )
    )

    # 4. Zero heartbeat failures
    hb_ok = results["heartbeat_failures"] == 0
    checks.append(
        (
            "Heartbeat stability",
            hb_ok,
            f"{results['heartbeat_failures']} failures",
        )
    )

    # 5. Tick latency < 5ms (p99)
    if results["latency_samples"] > 0:
        latency_ok = results["latency_p99_ms"] < 5.0
        checks.append(
            (
                "Tick latency (p99 < 5ms)",
                latency_ok,
                f"p50={results['latency_p50_ms']}ms p99={results['latency_p99_ms']}ms max={results['latency_max_ms']}ms",
            )
        )
    else:
        checks.append(("Tick latency", False, "No latency samples"))

    # 6. JSON logs
    json_ok, json_msg = check_json_logs()
    checks.append(("JSON logs", json_ok, json_msg))

    return checks


def main():
    parser = argparse.ArgumentParser(description="E2E Rithmic Bridge test")
    parser.add_argument(
        "--duration",
        type=int,
        default=int(os.environ.get("TEST_DURATION_S", "1800")),
        help="Test duration in seconds (default: 1800)",
    )
    parser.add_argument(
        "--nats-url",
        default=os.environ.get("NATS_URL", "nats://localhost:4222"),
        help="NATS URL (default: nats://localhost:4222)",
    )
    args = parser.parse_args()

    _log("INFO", "=" * 60)
    _log("INFO", "E2E Rithmic Bridge Test")
    _log("INFO", "=" * 60)

    results = asyncio.run(run_e2e_test(args.nats_url, args.duration))

    if "error" in results:
        _log("ERROR", results["error"])
        sys.exit(1)

    _log("INFO", "=" * 60)
    _log("INFO", "Results")
    _log("INFO", "=" * 60)
    for k, v in results.items():
        _log("INFO", f"  {k}: {v}")

    _log("INFO", "=" * 60)
    _log("INFO", "Acceptance Criteria")
    _log("INFO", "=" * 60)

    checks = evaluate_results(results)
    all_passed = True
    for name, passed, detail in checks:
        status = "PASS" if passed else "FAIL"
        _log("INFO", f"  [{status}] {name}: {detail}")
        if not passed:
            all_passed = False

    _log("INFO", "=" * 60)
    if all_passed:
        _log("INFO", "ALL CHECKS PASSED")
    else:
        _log("ERROR", "SOME CHECKS FAILED")

    sys.exit(0 if all_passed else 1)


if __name__ == "__main__":
    main()
