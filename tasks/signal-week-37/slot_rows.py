"""Recompute each product's fifteen busiest half-hour slots from the Forty-Six Half Hours arrays."""

import json
import sys
from pathlib import Path

SOURCE = "https://claude.ai/code/artifact/e7a4b712-1c6b-4b47-8513-75a3ca03ae8a"
EXCLUDED_SLOT = 1230
NAMES = {"GC": "Gold", "ES": "E-mini S&P 500", "NQ": "E-mini Nasdaq-100"}

SLOTS = [0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330, 360, 390, 420, 450, 480, 510,
         540, 570, 600, 630, 660, 690, 720, 750, 780, 810, 840, 870, 900, 930, 960, 990, 1020,
         1050, 1080, 1110, 1140, 1170, 1200, 1230, 1320, 1350, 1380, 1410]

VS = {
    "GC": [1.30, 1.72, 1.79, 1.39, 1.15, 1.34, 0.96, 0.88, 0.83, 0.87, 1.23, 1.35, 1.23, 0.99,
           0.92, 1.04, 1.09, 0.90, 0.84, 0.91, 0.82, 0.94, 0.98, 1.33, 1.66, 1.73, 2.06, 2.08,
           1.74, 1.48, 1.72, 1.25, 1.08, 0.94, 0.94, 0.97, 0.95, 1.01, 0.95, 0.81, 0.62, 0.42,
           0.90, 0.70, 0.94, 1.35],
    "ES": [1.12, 1.00, 0.91, 0.90, 0.74, 0.72, 0.65, 0.65, 0.72, 0.72, 0.77, 0.90, 0.89, 0.93,
           0.81, 1.00, 1.13, 0.79, 0.83, 0.75, 0.87, 1.05, 1.00, 1.09, 1.29, 1.24, 2.40, 2.65,
           2.46, 2.18, 2.04, 1.60, 1.48, 1.51, 1.35, 1.29, 1.16, 1.20, 1.33, 1.43, 0.89, 0.48,
           1.09, 0.62, 0.81, 1.03],
    "NQ": [1.35, 1.15, 1.02, 1.02, 0.82, 0.77, 0.66, 0.69, 0.67, 0.77, 0.88, 1.03, 0.90, 0.88,
           0.89, 0.99, 1.01, 0.77, 0.83, 0.74, 0.67, 0.88, 0.95, 1.12, 1.33, 1.17, 2.50, 2.88,
           2.08, 1.83, 1.78, 1.53, 1.24, 1.24, 1.14, 0.99, 0.87, 1.10, 1.14, 1.15, 0.76, 0.40,
           1.01, 0.66, 0.83, 1.20],
}

PTS = {
    "GC": [14.1, 19.0, 19.6, 15.5, 12.5, 14.6, 10.6, 9.3, 9.3, 9.4, 13.7, 14.4, 13.2, 10.3, 10.2,
           10.8, 11.5, 9.5, 9.0, 9.5, 8.6, 10.3, 10.6, 14.3, 18.3, 18.7, 21.9, 22.7, 18.7, 15.8,
           17.9, 13.9, 11.6, 10.5, 10.5, 10.5, 10.4, 10.9, 10.4, 8.6, 6.7, 4.4, 9.5, 7.6, 9.9,
           14.5],
    "ES": [10.5, 9.5, 8.5, 8.3, 7.0, 6.8, 6.0, 6.0, 6.6, 6.6, 7.1, 8.4, 8.3, 8.8, 7.5, 9.3, 10.4,
           7.4, 7.8, 6.9, 8.0, 9.8, 9.4, 10.4, 12.1, 11.5, 22.5, 24.4, 23.1, 20.1, 18.9, 14.9,
           13.9, 14.0, 12.8, 12.0, 10.8, 11.0, 12.4, 13.3, 8.3, 4.5, 10.3, 5.8, 7.5, 9.5],
    "NQ": [92.0, 78.8, 69.5, 68.5, 55.8, 51.8, 46.0, 47.5, 45.9, 51.5, 59.6, 69.8, 61.8, 59.3,
           59.8, 65.8, 70.9, 52.3, 56.5, 50.3, 45.5, 59.3, 63.8, 77.3, 90.3, 78.5, 168.0, 196.3,
           142.8, 126.3, 122.3, 102.8, 86.0, 84.5, 76.1, 67.8, 59.5, 74.3, 80.3, 78.3, 51.3,
           26.9, 69.5, 44.9, 56.8, 81.3],
}

HIT = {
    "GC": [71, 91, 94, 82, 63, 67, 46, 36, 37, 43, 64, 75, 68, 47, 46, 57, 54, 43, 37, 40, 30, 45,
           48, 70, 90, 85, 97, 97, 82, 79, 78, 69, 57, 48, 48, 48, 48, 52, 48, 42, 23, 5, 43, 34,
           49, 75],
    "ES": [14, 11, 11, 8, 3, 3, 2, 3, 2, 6, 2, 5, 5, 9, 9, 9, 11, 6, 2, 0, 2, 5, 15, 15, 30, 27,
           62, 69, 63, 56, 49, 35, 32, 29, 19, 22, 25, 27, 24, 27, 16, 4, 15, 5, 12, 17],
    "NQ": [63, 57, 45, 46, 32, 30, 30, 26, 29, 27, 41, 44, 26, 41, 30, 40, 45, 24, 29, 17, 17, 27,
           37, 52, 65, 58, 93, 94, 94, 93, 87, 65, 58, 57, 53, 42, 38, 53, 54, 57, 32, 7, 48, 27,
           29, 56],
}

# The control rows of docs/market-dynamics-ledger.md section 8.56, as (points, multiple).
LEDGER = {
    "12:30": {"GC": (18.7, 1.73), "ES": (11.5, 1.24), "NQ": (78.5, 1.17)},
    "13:00": {"GC": (21.9, 2.06), "ES": (22.5, 2.40), "NQ": (168.0, 2.50)},
    "13:30": {"GC": (22.7, 2.08), "ES": (24.4, 2.65), "NQ": (196.3, 2.88)},
    "14:00": {"GC": (18.7, 1.74), "ES": (23.1, 2.46), "NQ": (142.8, 2.08)},
    "15:00": {"GC": (17.9, 1.72), "ES": (18.9, 2.04), "NQ": (122.3, 1.78)},
}


def hhmm(minutes: int) -> str:
    return f"{minutes // 60 % 24:02d}:{minutes % 60:02d}"


def ledger_problems() -> list[str]:
    problems = []
    for utc, by_product in LEDGER.items():
        index = SLOTS.index(int(utc[:2]) * 60 + int(utc[3:]))
        for code, expected in by_product.items():
            found = (PTS[code][index], VS[code][index])
            if found != expected:
                problems.append(f"ledger {code} {utc}: arrays say {found}, ledger says {expected}")
    return problems


def products() -> list[dict]:
    result = []
    for code in ("GC", "ES", "NQ"):
        ranked = sorted((m for m in SLOTS if m != EXCLUDED_SLOT),
                        key=lambda m, c=code: -PTS[c][SLOTS.index(m)])
        rows = []
        for rank, minute in enumerate(ranked[:15], start=1):
            i = SLOTS.index(minute)
            rows.append({
                "rank": rank,
                "utc": hhmm(minute),
                "local": hhmm(minute + 120),
                "platform": hhmm(minute + 180),
                "median_move_pts": PTS[code][i],
                "multiple": VS[code][i],
                "hit_25bp_pct": HIT[code][i],
            })
        result.append({"product": code, "name": NAMES[code], "rows": rows})
    return result


def main() -> int:
    if len(sys.argv) == 2 and sys.argv[1] == "rows":
        print(json.dumps(products(), indent=2))
        return 0
    if len(sys.argv) != 3 or sys.argv[1] != "check":
        print("usage: python slot_rows.py rows | check DATA_JSON")
        return 2
    data = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    problems = ledger_problems()
    if data.get("slots", {}).get("products") != products():
        problems.append("slots.products differs from the rows recomputed from the study")
    for problem in problems:
        print(f"slot_rows: {problem}")
    if problems:
        return 1
    print("slot_rows: 45 rows match the study and the ledger 8.56 controls")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
