"""Capture the half-hour chime application's fact sheets as fixtures for the outlook port.

Runs the application's own ``facts.build`` for three views while recording what its four
database readers returned, and writes one gzip file per view. The port's tests rebuild
each sheet from the recorded rows and compare it with the recorded text.

    python tasks/outlook-capture-fixtures.py --app <folder> --as-of "2026-10-02 14:02:30+00"
"""

from __future__ import annotations

import argparse
import gzip
import importlib
import io
import json
import sys
from pathlib import Path

CAPTURES = (("GC", "30m", "gc_30m"), ("GC", "4h", "gc_4h"), ("ES", "30m", "es_30m"))
READERS = ("_resolve_contract", "_bars", "_book", "_prints")
RECORD_KEYS = {
    "_resolve_contract": "resolved",
    "_bars": "bars",
    "_book": "book",
    "_prints": "prints",
}
INT_KEYS = {
    "epoch", "ny_min", "sess_start", "sess_end", "volume", "bid_volume", "ask_volume",
    "avg_volume", "max_volume", "trade_volume", "threshold_contracts", "ref_epoch",
    "last_bar_epoch",
}
FLOAT_KEYS = {
    "open", "high", "low", "close", "price_zone", "bucket_start", "bucket_end",
    "persistence_pct", "price",
}
ABSENT_BOOK = "Book facts are absent"


class ReaderCalledTwice(RuntimeError):
    pass


def _convert_row(row: dict) -> dict:
    out = {}
    for key, value in row.items():
        if key in INT_KEYS:
            out[key] = None if value in ("", None) else int(value)
        elif key in FLOAT_KEYS:
            out[key] = None if value in ("", None) else float(value)
        else:
            out[key] = value
    return out


def _convert(value):
    if isinstance(value, dict):
        return _convert_row(value)
    return [_convert_row(row) for row in value]


def _capture(facts, product: str, as_of: str, frame: str) -> dict:
    """One ``build`` with each reader wrapped; the originals are put back afterwards."""
    recorded: dict[str, object] = {}
    originals = {name: getattr(facts, name) for name in READERS}

    def wrap(name: str):
        original = originals[name]

        def reader(*args, **kwargs):
            if name in recorded:
                raise ReaderCalledTwice(
                    f"{name} was called twice inside one build of {product} {frame}"
                )
            result = original(*args, **kwargs)
            recorded[name] = result
            return result

        return reader

    for name in READERS:
        setattr(facts, name, wrap(name))
    try:
        sheet = facts.build(product, as_of, frame)
    finally:
        for name, original in originals.items():
            setattr(facts, name, original)

    capture = {"product": product, "frame": frame, "as_of": as_of}
    for name in READERS:
        capture[RECORD_KEYS[name]] = _convert(recorded.get(name, {} if name == READERS[0] else []))
    capture["sheet"] = sheet.render()
    capture["ids"] = sheet.ids()
    return capture


def _encode(capture: dict) -> bytes:
    """Gzip of sorted-key JSON with a zero modification time, so a rerun gives the same bytes."""
    buffer = io.BytesIO()
    with gzip.GzipFile(filename="", fileobj=buffer, mode="wb", mtime=0) as handle:
        handle.write(json.dumps(capture, sort_keys=True).encode("utf-8"))
    return buffer.getvalue()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--app", required=True, help="the folder that holds the halfhour_chime package"
    )
    parser.add_argument(
        "--as-of",
        required=True,
        help='a timestamp the application accepts, such as "2026-10-02 14:02:30+00"',
    )
    parser.add_argument(
        "--out", default="tests/fixtures/outlook", help="the folder the fixtures are written to"
    )
    args = parser.parse_args(argv)

    sys.path.insert(0, str(Path(args.app)))
    facts = importlib.import_module("halfhour_chime.bias.facts")

    encoded: list[tuple[str, dict, bytes]] = []
    for product, frame, stem in CAPTURES:
        try:
            capture = _capture(facts, product, args.as_of, frame)
        except ReaderCalledTwice as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        except Exception as exc:
            print(f"{product} {frame}: {exc}", file=sys.stderr)
            return 2
        if ABSENT_BOOK in capture["sheet"]:
            print(f"{product} {frame}: the sheet has no book facts", file=sys.stderr)
            return 3
        encoded.append((stem, capture, _encode(capture)))

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for stem, capture, data in encoded:
        name = f"{stem}.json.gz"
        (out / name).write_bytes(data)
        print(
            f"{name}: {len(capture['bars'])} bars, {len(capture['book'])} book rows, "
            f"{len(capture['prints'])} prints, {len(capture['ids'])} facts, {len(data)} bytes"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
