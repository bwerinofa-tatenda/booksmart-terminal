"""CSV writer and Markdown comparison report for replay results."""

from __future__ import annotations

import csv
import math
from collections import Counter
from pathlib import Path
from typing import Any


# ---------------------------------------------------------------------------
# CSV I/O
# ---------------------------------------------------------------------------

CSV_COLUMNS = [
    "id",
    "instrument",
    "killzone",
    "original_outcome",
    "replay_outcome",
    "original_failed_gate",
    "replay_failed_gate",
    "replay_signal_type",
    "replay_confidence",
    "replay_latency_ms",
]


def write_csv(results: list[dict[str, Any]], path: str | Path) -> None:
    """Write replay results to a CSV file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS, extrasaction="ignore")
        writer.writeheader()
        for row in results:
            writer.writerow(row)


def read_csv(path: str | Path) -> list[dict[str, Any]]:
    """Read a replay CSV back into a list of dicts."""
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)


# ---------------------------------------------------------------------------
# Comparison report
# ---------------------------------------------------------------------------

def _gate_histogram(rows: list[dict[str, Any]], key: str) -> dict[str, int]:
    counts: dict[str, int] = Counter()
    for r in rows:
        gate = r.get(key)
        if gate:
            counts[gate] += 1
    return dict(sorted(counts.items(), key=lambda kv: -kv[1]))


def _binomial_ci(successes: int, trials: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score interval for a proportion (95% by default)."""
    if trials == 0:
        return 0.0, 0.0
    p = successes / trials
    denom = 1 + z * z / trials
    centre = (p + z * z / (2 * trials)) / denom
    spread = z * math.sqrt((p * (1 - p) + z * z / (4 * trials)) / trials) / denom
    return max(0.0, centre - spread), min(1.0, centre + spread)


def compare(
    baseline_path: str | Path,
    candidate_path: str | Path,
) -> str:
    """Generate a Markdown comparison report from two replay CSVs.

    Returns the Markdown text.
    """
    baseline = read_csv(baseline_path)
    candidate = read_csv(candidate_path)

    # Index candidate by attempt id for paired comparison
    cand_by_id = {r["id"]: r for r in candidate}

    total = len(baseline)
    b_emitted = sum(1 for r in baseline if r["original_outcome"] == "EMITTED")
    c_emitted = sum(
        1 for r in candidate if r["replay_outcome"] == "EMITTED"
    )

    crossovers: list[str] = []
    for b_row in baseline:
        c_row = cand_by_id.get(b_row["id"])
        if c_row is None:
            continue
        b_out = b_row.get("original_outcome", "")
        c_out = c_row.get("replay_outcome", "")
        if b_out != c_out:
            crossovers.append(
                f"- id={b_row['id']}: {b_out} → {c_out}"
            )

    b_gates = _gate_histogram(baseline, "original_failed_gate")
    c_gates = _gate_histogram(candidate, "replay_failed_gate")

    # Emission rates
    b_rate = b_emitted / total if total else 0.0
    c_rate = c_emitted / total if total else 0.0
    b_lo, b_hi = _binomial_ci(b_emitted, total)
    c_lo, c_hi = _binomial_ci(c_emitted, total)

    lines = [
        "# Replay Comparison Report",
        "",
        f"**Attempts:** {total}",
        "",
        "## Emission Rate",
        "",
        "| Arm | EMITTED | Rate | 95% CI |",
        "|---|---|---|---|",
        f"| Baseline | {b_emitted} | {b_rate:.1%} | [{b_lo:.1%}, {b_hi:.1%}] |",
        f"| Candidate | {c_emitted} | {c_rate:.1%} | [{c_lo:.1%}, {c_hi:.1%}] |",
        f"| Delta | {c_emitted - b_emitted:+d} | {c_rate - b_rate:+.1%} | |",
        "",
        "## Gate Histogram",
        "",
        "### Baseline (original_failed_gate)",
        "",
    ]
    if b_gates:
        lines.append("| Gate | Count |")
        lines.append("|---|---|")
        for gate, count in b_gates.items():
            lines.append(f"| {gate} | {count} |")
    else:
        lines.append("_No failed gates._")

    lines.extend([
        "",
        "### Candidate (replay_failed_gate)",
        "",
    ])
    if c_gates:
        lines.append("| Gate | Count |")
        lines.append("|---|---|")
        for gate, count in c_gates.items():
            lines.append(f"| {gate} | {count} |")
    else:
        lines.append("_No failed gates._")

    lines.extend([
        "",
        "## Crossovers (outcome changed)",
        "",
    ])
    if crossovers:
        lines.extend(crossovers)
    else:
        lines.append("_No crossovers._")

    lines.append("")
    return "\n".join(lines)
