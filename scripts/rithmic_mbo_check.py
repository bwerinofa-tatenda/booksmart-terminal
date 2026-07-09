#!/usr/bin/env python3
"""Rithmic MBO (Market-By-Order) Data Verification Script.

Connects to Rithmic, subscribes to GCM5:COMEX (Gold futures), and checks
whether the feed provides MBO data (individual orders with order_id) or
only MBP data (aggregated price levels).

MBO data is REQUIRED for:
- Order flow analysis (spoofing detection, absorption)
- Full order book reconstruction
- Individual order tracking

If only MBP is available, the entire order book reconstruction approach
needs to be redesigned.

Usage:
    python scripts/rithmic_mbo_check.py

Output:
    MBO CONFIRMED - if order_id fields are present in depth messages
    MBP ONLY — STOP - if no order_id fields (aggregated data only)
"""

import asyncio
import logging
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

# Load .env from project root
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(env_path)

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from async_rithmic import RithmicClient  # noqa: E402
from async_rithmic.enums import DataType, SysInfraType  # noqa: E402

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


class MBOChecker:
    """Checks whether Rithmic provides MBO or MBP data."""

    # Target instrument for testing
    SYMBOL = "GCM5"
    EXCHANGE = "COMEX"

    # Number of messages to collect before making determination
    TARGET_MESSAGES = 20

    def __init__(self):
        self.user = os.getenv("RITHMIC_USER", "")
        self.password = os.getenv("RITHMIC_PASSWORD", "")
        self.system = os.getenv("RITHMIC_SYSTEM", "Rithmic Paper Trading")
        self.gateway = os.getenv("RITHMIC_GATEWAY", "rituz00100.rithmic.com:443")
        self.app_name = os.getenv("RITHMIC_APP_NAME", "booksmart")
        self.app_version = os.getenv("RITHMIC_APP_VERSION", "1.0.0")

        self.client = None
        self.messages = []
        self.mbo_confirmed = False
        self.mbp_only = False

    async def run(self) -> str:
        """Execute the MBO check and return result."""
        logger.info("=" * 60)
        logger.info("RITHMIC MBO DATA VERIFICATION")
        logger.info("=" * 60)
        logger.info("Target: %s:%s", self.SYMBOL, self.EXCHANGE)
        logger.info("Collecting first %d order book messages...", self.TARGET_MESSAGES)
        logger.info("-" * 60)

        if not self.user or not self.password:
            logger.error("RITHMIC_USER and RITHMIC_PASSWORD must be set in .env")
            return "ERROR: Missing credentials"

        try:
            # Create client
            self.client = RithmicClient(
                user=self.user,
                password=self.password,
                system_name=self.system,
                app_name=self.app_name,
                app_version=self.app_version,
                url=self.gateway,
            )

            # Set up event handlers
            self.client.on_market_depth += self._on_market_depth
            self.client.on_order_book += self._on_order_book

            # Connect to ticker plant only
            logger.info("Connecting to Rithmic...")
            await self.client.connect(plants=[SysInfraType.TICKER_PLANT])
            logger.info("Connected!")

            # Subscribe to market depth (MBO) data
            logger.info("Subscribing to depth-by-order for %s:%s...", self.SYMBOL, self.EXCHANGE)

            # First get a reference price to subscribe at
            # Subscribe to BBO to get current price
            await self.client.subscribe_to_market_data(self.SYMBOL, self.EXCHANGE, DataType.BBO)

            # Wait briefly for BBO
            await asyncio.sleep(2)

            # Subscribe to depth-by-order at multiple price levels
            # We'll try subscribing at price 0 which should give us all levels
            try:
                await self.client.subscribe_to_market_depth(
                    self.SYMBOL,
                    self.EXCHANGE,
                    depth_price=0.0,  # Subscribe to all price levels
                )
            except Exception as e:
                logger.warning("Could not subscribe to depth at price 0: %s", e)
                # Try alternative approach - subscribe to order book (MBP)
                await self.client.subscribe_to_market_data(
                    self.SYMBOL, self.EXCHANGE, DataType.ORDER_BOOK
                )

            # Wait for messages
            logger.info("Waiting for order book messages...")
            timeout = 30  # seconds
            start = datetime.now(timezone.utc)

            while len(self.messages) < self.TARGET_MESSAGES:
                elapsed = (datetime.now(timezone.utc) - start).total_seconds()
                if elapsed > timeout:
                    logger.warning(
                        "Timeout after %d seconds with %d messages", timeout, len(self.messages)
                    )
                    break
                await asyncio.sleep(0.1)

            # Analyze results
            return self._analyze_results()

        except Exception as e:
            logger.exception("Error during MBO check: %s", e)
            return f"ERROR: {e}"

        finally:
            if self.client:
                try:
                    await self.client.disconnect()
                except Exception:
                    pass

    async def _on_market_depth(self, msg):
        """Handle DepthByOrder (MBO) messages - template_id 160."""
        self.messages.append(
            {
                "type": "depth_by_order",
                "template_id": 160,
                "has_order_id": bool(msg.exchange_order_id)
                if hasattr(msg, "exchange_order_id")
                else False,
                "order_ids": list(msg.exchange_order_id)
                if hasattr(msg, "exchange_order_id")
                else [],
                "raw": msg,
            }
        )

        if hasattr(msg, "exchange_order_id") and msg.exchange_order_id:
            self.mbo_confirmed = True
            logger.info(
                "MBO message #%d: order_id=%s", len(self.messages), msg.exchange_order_id[0]
            )
        else:
            logger.info("MBO message #%d: NO order_id", len(self.messages))

    async def _on_order_book(self, msg):
        """Handle OrderBook (MBP) messages - template_id 156."""
        self.messages.append(
            {
                "type": "order_book",
                "template_id": 156,
                "has_order_id": False,  # MBP never has order_id
                "raw": msg,
            }
        )
        self.mbp_only = True
        logger.info("MBP message #%d (aggregated level)", len(self.messages))

    def _analyze_results(self) -> str:
        """Analyze collected messages and determine MBO vs MBP."""
        logger.info("-" * 60)
        logger.info("ANALYSIS")
        logger.info("-" * 60)

        total = len(self.messages)
        mbo_count = sum(1 for m in self.messages if m["type"] == "depth_by_order")
        mbp_count = sum(1 for m in self.messages if m["type"] == "order_book")
        with_order_id = sum(1 for m in self.messages if m.get("has_order_id"))

        logger.info("Total messages: %d", total)
        logger.info("DepthByOrder (MBO): %d", mbo_count)
        logger.info("OrderBook (MBP): %d", mbp_count)
        logger.info("Messages with order_id: %d", with_order_id)

        if total == 0:
            result = "ERROR: No messages received"
            logger.error(result)
            return result

        if with_order_id > 0:
            result = "MBO CONFIRMED"
            logger.info("=" * 60)
            logger.info("[OK] %s", result)
            logger.info("=" * 60)
            logger.info("MBO data is available with exchange_order_id field.")
            logger.info("Order flow analysis and full book reconstruction are possible.")

            # Show sample order IDs
            sample_ids = []
            for m in self.messages:
                if m.get("order_ids"):
                    sample_ids.extend(m["order_ids"][:3])
                if len(sample_ids) >= 5:
                    break
            if sample_ids:
                logger.info("Sample order IDs: %s", sample_ids[:5])

            return result

        if mbp_count > 0 and mbo_count == 0:
            result = "MBP ONLY — STOP"
            logger.error("=" * 60)
            logger.error("[FAIL] %s", result)
            logger.error("=" * 60)
            logger.error("Only aggregated MBP data available. No individual order IDs.")
            logger.error("The order book reconstruction approach needs redesign.")
            logger.error("See docs/rithmic-mbp-fallback.md for next steps.")
            return result

        if mbo_count > 0 and with_order_id == 0:
            result = "MBP ONLY — STOP"
            logger.warning("=" * 60)
            logger.warning("[WARN] %s", result)
            logger.warning("=" * 60)
            logger.warning("DepthByOrder messages received but WITHOUT order_id field.")
            logger.warning("This may indicate MBP-only subscription or demo limitations.")
            return result

        result = "INCONCLUSIVE"
        logger.warning("Could not determine MBO vs MBP status")
        return result


async def main():
    """Entry point."""
    checker = MBOChecker()
    result = await checker.run()

    print()
    print("=" * 60)
    print(f"RESULT: {result}")
    print("=" * 60)

    # Exit with appropriate code
    if result == "MBO CONFIRMED":
        sys.exit(0)
    elif "MBP ONLY" in result:
        sys.exit(1)
    else:
        sys.exit(2)


if __name__ == "__main__":
    asyncio.run(main())
