"""Read-only: what the calendar expiry-week rule would drop on GC if GC were not exempt.

For each P5 GC date, the front contract's calendar expiry_date is tested against the date's
Monday-to-Friday week. Prints the P5 dates the rule would drop. Nothing is written but stdout.
"""

import sys
from datetime import timedelta
from pathlib import Path

ROOT = Path(r"C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal")
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

from booksmart.products.registry import get_product  # noqa: E402
from scripts import first_screen_data as fd  # noqa: E402


def main():
    calendar = get_product("GC").calendar
    dropped = []
    for day, name in fd.frozen_admitted("GC"):
        expiry = calendar.contract_for_symbol(name, as_of=day).expiry_date
        monday = day - timedelta(days=day.weekday())
        if monday <= expiry <= monday + timedelta(days=4):
            dropped.append(f"{day.isoformat()} {name} (expiry {expiry.isoformat()})")
    print(f"GC P5 dates the rule would drop: {len(dropped)}")
    for line in dropped:
        print("  " + line)


if __name__ == "__main__":
    main()
