"""Pure volume-profile analytics: POC, Value Area, and High Volume Nodes.

Deterministic functions operating on a ``{bin_price: accumulator}`` mapping.
Each accumulator exposes ``.total_volume``, ``.buy_volume``, ``.sell_volume``,
and ``.delta`` (== buy_volume - sell_volume); the tracker's ``_BinAccumulator``
qualifies. Bin prices are assumed already rounded to the shared grid.
"""

from __future__ import annotations

from datetime import date as _date
from typing import Protocol


class _BinLike(Protocol):
    total_volume: int
    buy_volume: int
    sell_volume: int
    delta: int


def compute_poc(bins: dict[float, _BinLike]) -> tuple[float, int, int] | None:
    """Return (price, total_volume, delta) for the point of control.

    The POC is the bin with the greatest total_volume; ties are broken by the
    lowest bin price. Returns None if there are no bins.
    """
    if not bins:
        return None
    # Sort by (-total_volume, price): highest volume first, lowest price wins ties.
    poc_price, poc_acc = min(
        bins.items(),
        key=lambda item: (-item[1].total_volume, item[0]),
    )
    return poc_price, poc_acc.total_volume, poc_acc.delta


def compute_value_area(
    bins: dict[float, _BinLike],
    value_area_pct: float = 0.70,
) -> tuple[float | None, float | None]:
    """Return (value_area_low, value_area_high) via standard expand-from-POC.

    Starts at the POC bin and greedily expands to whichever adjacent side has
    the greater volume (ties favour the upper side) until accumulated volume
    reaches ``total * value_area_pct``. Returns (None, None) if total is zero.
    """
    if not bins:
        return None, None

    total = sum(acc.total_volume for acc in bins.values())
    if total == 0:
        return None, None

    target = total * value_area_pct

    # Price-ascending indexed list for contiguous neighbour expansion.
    ordered = sorted(bins.items(), key=lambda item: item[0])
    prices = [price for price, _ in ordered]
    volumes = [acc.total_volume for _, acc in ordered]
    last_index = len(ordered) - 1

    # POC index within the ordered list (highest volume, lowest price on ties).
    poc_index = min(
        range(len(ordered)),
        key=lambda i: (-volumes[i], prices[i]),
    )

    lo = hi = poc_index
    va_vol = volumes[poc_index]

    while va_vol < target and (lo > 0 or hi < last_index):
        vol_below = volumes[lo - 1] if lo > 0 else -1
        vol_above = volumes[hi + 1] if hi < last_index else -1
        if vol_above >= vol_below:  # ties favour the upper side
            hi += 1
            va_vol += vol_above
        else:
            lo -= 1
            va_vol += vol_below

    return prices[lo], prices[hi]


def compute_hvns(
    bins: dict[float, _BinLike],
    max_hvns: int = 9,
    min_separation: float = 0.0,
    prominence_pct: float = 0.25,
    grid_step: float = 0.0,
) -> list[dict]:
    """Return accepted local-maximum high-volume nodes, excluding the POC.

    ``grid_step`` is where a bin's neighbours are and must be the bin width,
    since _local_peak_nodes looks up prices at exactly that offset and a value
    off the grid reads absent bins as empty ones. ``min_separation`` is how far
    apart two shelves must be before they are two levels, which is a fact about
    the instrument rather than about the histogram drawn over it.

    The two coincided for the whole of this indicator's life because there was
    one grid, and D268 gave the profile its own finer one, which halved the
    radius as a side effect. Zero keeps the old meaning: derive the step from
    ``min_separation``, or from the bins when that is zero too. D272.
    """
    poc = compute_poc(bins)
    if poc is None:
        return []
    poc_price, poc_volume, _ = poc
    if poc_volume == 0:
        return []

    grid_step = _grid_step(bins, grid_step if grid_step > 0 else min_separation)
    if grid_step <= 0:
        return []
    prominence_floor = poc_volume * prominence_pct
    candidates = [
        node
        for node in _local_peak_nodes(bins, grid_step)
        if node["price"] != poc_price and node["volume"] >= prominence_floor
    ]
    candidates.sort(key=lambda h: (-h["volume"], h["price"]))

    selected: list[dict] = []
    anchors = [poc_price]  # keep nodes out of the POC's immediate cluster
    for cand in candidates:
        if len(selected) >= max_hvns:
            break
        if min_separation > 0.0 and any(
            abs(cand["price"] - anchor) <= min_separation + 1e-9 for anchor in anchors
        ):
            continue
        selected.append(cand)
        anchors.append(cand["price"])
    return selected


def compute_lvns(
    bins: dict[float, _BinLike],
    high_volume_nodes: list[dict],
    lvn_max_pct: float = 0.40,
    max_lvns: int = 4,
    grid_step: float = 0.0,
) -> list[dict]:
    """Return low-volume valleys between accepted peaks and the POC."""
    poc = compute_poc(bins)
    if poc is None:
        return []
    poc_price, poc_volume, _ = poc
    if poc_volume == 0:
        return []

    step = grid_step if grid_step > 0 else _grid_step(bins, 0.0)
    if step <= 0:
        return []

    peaks_by_price = {poc_price: poc_volume}
    for node in high_volume_nodes:
        price = node.get("price")
        if price is None:
            continue
        peaks_by_price[float(price)] = int(node.get("volume", 0) or 0)

    peaks = sorted(peaks_by_price.items(), key=lambda item: item[0])
    if len(peaks) < 2:
        return []

    lvns: list[dict] = []
    for (left_price, left_volume), (right_price, right_volume) in zip(
        peaks, peaks[1:], strict=False
    ):
        valley_bins: list[tuple[float, int]] = []
        price = round(left_price + step, 6)
        while price < right_price - 1e-9:
            acc = bins.get(price)
            valley_bins.append((price, acc.total_volume if acc is not None else 0))
            price = round(price + step, 6)
        if not valley_bins:
            continue
        valley_price, valley_volume = min(valley_bins, key=lambda item: (item[1], item[0]))
        if valley_volume <= lvn_max_pct * min(left_volume, right_volume):
            lvns.append({"price": valley_price, "volume": valley_volume})
            if len(lvns) >= max_lvns:
                break
    return lvns


def compute_naked_pocs(rows: list[dict]) -> list[dict]:
    """Return prior POCs not touched by any later persisted session range."""
    normalized = []
    for row in rows:
        normalized.append(
            {
                "date": _coerce_date(row.get("date")),
                "raw_date": row.get("date"),
                "poc": _coerce_float(row.get("poc")),
                "session_low": _coerce_float(row.get("session_low")),
                "session_high": _coerce_float(row.get("session_high")),
            }
        )
    normalized.sort(key=lambda row: row["date"] or _date.min, reverse=True)
    newest_date = next((row["date"] for row in normalized if row["date"] is not None), None)

    later_ranges: list[tuple[float, float]] = []
    later_range_unknown = False
    naked: list[dict] = []
    for row in normalized:
        poc = row["poc"]
        if poc is not None and not later_range_unknown:
            touched_later = any(low <= poc <= high for low, high in later_ranges)
            if not touched_later:
                age_days = None
                if newest_date is not None and row["date"] is not None:
                    age_days = (newest_date - row["date"]).days + 1
                naked.append(
                    {
                        "price": poc,
                        "date": (
                            row["date"].isoformat()
                            if row["date"] is not None
                            else row["raw_date"]
                        ),
                        "age_days": age_days,
                    }
                )

        low = row["session_low"]
        high = row["session_high"]
        if low is None or high is None:
            later_range_unknown = True
            continue
        later_ranges.append((min(low, high), max(low, high)))
    return naked


def compute_top_volume_bins(bins: dict[float, _BinLike], n: int = 10) -> list[float]:
    """Return the prices of the top ``n`` volume bins (POC included, no de-cluster).

    Ranking is by total_volume descending, lowest price wins ties. Zero-volume
    bins are excluded. Used for confluence tagging of resting key levels.
    """
    ranked = sorted(
        (price for price, acc in bins.items() if acc.total_volume > 0),
        key=lambda price: (-bins[price].total_volume, price),
    )
    return ranked[:n]


def _grid_step(bins: dict[float, _BinLike], min_separation: float) -> float:
    if min_separation > 0:
        return min_separation
    prices = sorted(bins)
    deltas = [
        round(b - a, 6)
        for a, b in zip(prices, prices[1:], strict=False)
        if b > a
    ]
    return min(deltas) if deltas else 0.0


def _local_peak_nodes(bins: dict[float, _BinLike], grid_step: float) -> list[dict]:
    prices = sorted(bins)
    nodes: list[dict] = []
    i = 0
    while i < len(prices):
        price = prices[i]
        acc = bins[price]
        volume = acc.total_volume
        if volume <= 0:
            i += 1
            continue

        j = i
        while (
            j + 1 < len(prices)
            and abs(prices[j + 1] - prices[j] - grid_step) <= 1e-9
            and bins[prices[j + 1]].total_volume == volume
        ):
            j += 1

        left_acc = bins.get(round(prices[i] - grid_step, 6))
        right_acc = bins.get(round(prices[j] + grid_step, 6))
        left_volume = left_acc.total_volume if left_acc is not None else 0
        right_volume = right_acc.total_volume if right_acc is not None else 0
        if volume > left_volume and volume > right_volume:
            nodes.append(_node_dict(price, acc))
        i = j + 1
    return nodes


def _node_dict(price: float, acc: _BinLike) -> dict:
    return {
        "price": price,
        "volume": acc.total_volume,
        "delta": acc.delta,
        "buy_volume": acc.buy_volume,
        "sell_volume": acc.sell_volume,
    }


def _coerce_date(value: object) -> _date | None:
    if value is None:
        return None
    if isinstance(value, _date):
        return value
    try:
        return _date.fromisoformat(str(value))
    except (TypeError, ValueError):
        return None


def _coerce_float(value: object) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None
