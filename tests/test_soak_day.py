"""Pin the soak-day ledger reader.

The ES/NQ observe soak accepts on six alert rates being in band for five consecutive
days, and nothing in the system records a per-day verdict. A break in the middle of the
streak is therefore invisible until the last day, at which point the streak restarts and
eight days are gone. The ledger in docs/es-calibration-plan.md closes that, and this
module is the thing that fills a row without the two hand-steps that can get it wrong.

Both of those steps fail silently, which is why they are tested rather than trusted.

The first is that the rates query CANNOT RETURN A ZERO. It is three grouped counts
unioned together, so a detector that fired nothing on a day has no row at all. Measured
on 2026-08-20 the output carries eight rows and ESU6 svi is not among them; the correct
reading of that absence is 0, and a reader that keys straight off the output either
raises or drops the detector, and dropping it reads as a day with nothing wrong.

The second is the band. It is 0.5x to 2x GC's own count for that detector on that day,
computed from the same output, and the plan warns in its own words never to read it off
the pre-computed brackets in measurement 6, which were stale once already in the
direction that would have bought a threshold change for a product that was never out of
band.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import soak_day  # noqa: E402

# The shape psql returns under `-At -F '|'`, taken from the real 2026-08-20 run.
# ESU6 svi is absent because it fired nothing, which is the whole point of the fixture.
_PSQL_OUTPUT = "\n".join(
    [
        "2026-08-20|ESU6|absorption|9",
        "2026-08-20|ESU6|sweep|6",
        "2026-08-20|GCZ6|absorption|7",
        "2026-08-20|GCZ6|svi|7",
        "2026-08-20|GCZ6|sweep|2",
        "2026-08-20|NQU6|absorption|1",
        "2026-08-20|NQU6|svi|1",
        "2026-08-20|NQU6|sweep|2",
    ]
)


def test_a_detector_with_no_rows_reads_zero_rather_than_missing():
    rates = soak_day.parse_rates(_PSQL_OUTPUT)
    assert rates["2026-08-20"]["ES"]["svi"] == 0
    assert rates["2026-08-20"]["ES"]["absorption"] == 9


def test_every_product_and_detector_is_present_for_a_day_that_appears_at_all():
    rates = soak_day.parse_rates(_PSQL_OUTPUT)
    day = rates["2026-08-20"]
    assert set(day) == set(soak_day.PRODUCTS)
    for product in soak_day.PRODUCTS:
        assert set(day[product]) == set(soak_day.DETECTORS)


def test_instruments_are_keyed_by_product_not_by_contract():
    # Contracts roll. Keying on the exact string silently reports zeros for every
    # detector from the roll onward, which is a clean-looking way to lose the soak.
    rates = soak_day.parse_rates("2026-12-01|ESZ6|absorption|4")
    assert rates["2026-12-01"]["ES"]["absorption"] == 4


def test_band_is_half_to_double_the_gc_count():
    assert soak_day.band(6) == (3.0, 12.0)


def test_the_band_includes_both_of_its_endpoints():
    assert soak_day.classify(3, 6) == "in"
    assert soak_day.classify(12, 6) == "in"
    assert soak_day.classify(2, 6) == "low"
    assert soak_day.classify(13, 6) == "high"


def test_a_zero_gc_count_is_undefined_rather_than_in_band():
    # 0.5x to 2x of nothing is nothing, so the reference did not fire and the day says
    # nothing about ES or NQ. Reporting that as in band passes a day that was not
    # measured, which is the failure the ledger exists to make visible.
    assert soak_day.band(0) is None
    assert soak_day.classify(0, 0) == "undefined"
    assert soak_day.classify(5, 0) == "undefined"


def test_out_of_band_names_the_product_the_detector_and_the_direction():
    # Worked by hand off the spec, not off the code. GC is 7/7/2, so the svi and
    # absorption band is 3.5 to 14 and the sweep band is 1 to 4. ES 9/0/6 is in, low
    # and HIGH; NQ 1/1/2 is low, low and in. ES sweep being high is the entry a reader
    # scanning for a starved product misses, and it is the direction that matters,
    # since a detector firing four times too often is as far out as one that is silent.
    day = soak_day.parse_rates(_PSQL_OUTPUT)["2026-08-20"]
    assert soak_day.out_of_band(day) == [
        "ES svi low",
        "ES sweep high",
        "NQ absorption low",
        "NQ svi low",
    ]


def test_gc_is_the_reference_and_is_never_judged_against_itself():
    # GC against GC is 1.0x by construction, so scoring it adds three vacuous passes
    # and, worse, makes a GC-only outage look like two products in band.
    day = soak_day.parse_rates("2026-08-21|GCZ6|absorption|9")["2026-08-21"]
    assert "GC" not in " ".join(soak_day.out_of_band(day))


def test_the_ledger_row_orders_the_counts_abs_svi_swp():
    day = soak_day.parse_rates(_PSQL_OUTPUT)["2026-08-20"]
    row = soak_day.ledger_row("1", "2026-08-20", day)
    assert row.startswith("| 1 | 2026-08-20 Thu | 9/0/6 | 1/1/2 | 7/7/2 | ")


def test_the_verdict_is_the_out_of_band_list_when_there_is_one():
    day = soak_day.parse_rates(_PSQL_OUTPUT)["2026-08-20"]
    assert soak_day.ledger_row("1", "2026-08-20", day).endswith(
        "| OUT: ES svi low, ES sweep high, NQ absorption low, NQ svi low |"
    )


def test_a_day_the_reference_did_not_measure_is_not_countable_rather_than_out():
    # GC svi fires nothing, so the svi band does not exist and ES and NQ cannot be
    # scored on it. Calling that OUT blames the two products for a gap in the
    # reference, and a reader repairing an ES threshold off it would be tuning
    # against a GC outage.
    day = soak_day.parse_rates(
        "\n".join(
            [
                "2026-08-21|GCZ6|absorption|6",
                "2026-08-21|GCZ6|sweep|6",
                "2026-08-21|ESU6|absorption|6",
                "2026-08-21|ESU6|sweep|6",
                "2026-08-21|NQU6|absorption|6",
                "2026-08-21|NQU6|sweep|6",
            ]
        )
    )["2026-08-21"]
    assert soak_day.ledger_row("2", "2026-08-21", day).endswith(
        "| not countable: ES svi undefined, NQ svi undefined |"
    )


def test_the_verdict_is_in_band_when_nothing_is_out():
    day = soak_day.parse_rates(
        "\n".join(
            [
                "2026-08-21|GCZ6|absorption|6",
                "2026-08-21|GCZ6|svi|6",
                "2026-08-21|GCZ6|sweep|6",
                "2026-08-21|ESU6|absorption|6",
                "2026-08-21|ESU6|svi|6",
                "2026-08-21|ESU6|sweep|6",
                "2026-08-21|NQU6|absorption|6",
                "2026-08-21|NQU6|svi|6",
                "2026-08-21|NQU6|sweep|6",
            ]
        )
    )["2026-08-21"]
    assert soak_day.ledger_row("2", "2026-08-21", day).endswith("| in band |")
