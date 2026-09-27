"""Read-only: segment 0 pulled twice per product; rows, bytes, gzip bytes, SHA-256, equality."""

import gzip
import hashlib
import sys
import time
from pathlib import Path

ROOT = Path(r"C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal")
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from scripts.first_screen_data import PRODUCTS, pull_sql, run_psql  # noqa: E402

started = time.perf_counter()
for product in PRODUCTS:
    t0 = time.perf_counter()
    first = run_psql(pull_sql(product))
    second = run_psql(pull_sql(product))
    raw = first.encode("utf-8")
    print(
        product,
        "rows", first.count("\n"),
        "bytes", len(raw),
        "gzip", len(gzip.compress(raw)),
        "sha", hashlib.sha256(raw).hexdigest()[:16],
        "same", first == second,
        f"{time.perf_counter() - t0:.1f} s",
    )
print(f"elapsed {time.perf_counter() - started:.1f} s")
