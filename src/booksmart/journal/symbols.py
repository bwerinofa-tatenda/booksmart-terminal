"""The recorded broker-symbol to BookSmart-product mapping.

Operator-supplied 2026-08-09. These are seeded into ``journal_symbol_map`` on
first ingest and never overwritten afterwards, so a hand edit in the database
outlives a redeploy.

Every entry here pairs a CFD or spot instrument with a futures contract. They
track each other; they are not the same instrument, they trade on different
venues with different hours and a basis that is not constant. The mapping exists
so a trade can be read against the market context BookSmart holds. It is not a
claim that the two prices are comparable, and nothing in this package compares
a fill price with a futures print.

``.pro`` is the broker's account-class suffix. A different account class gives
different strings and needs its own rows.
"""

from __future__ import annotations

DEFAULT_PROVIDER = "mt5"

DEFAULT_SYMBOL_MAP: dict[str, str] = {
    "XAUUSD.pro": "GC",
    "US500.pro": "ES",
    "NAS100.pro": "NQ",
}

SYMBOL_MAP_NOTES: dict[str, str] = {
    "XAUUSD.pro": "spot gold; context only, not price-comparable with COMEX GC",
    "US500.pro": "S&P 500 CFD; context only, not price-comparable with the E-mini",
    "NAS100.pro": "Nasdaq 100 CFD; context only, not price-comparable with the E-mini",
}
