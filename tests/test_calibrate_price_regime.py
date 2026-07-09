from __future__ import annotations

from datetime import datetime, timezone

from booksmart.indicators.delta.price_regime import PRICE_REGIME_THRESHOLDS
from scripts import calibrate_price_regime as cpr


def _write_bars_csv(path, base_epoch, closes):
    """Write a minute-bar CSV (ts,open,high,low,close) with contiguous stamps."""
    lines = ["ts,open,high,low,close"]
    for i, close in enumerate(closes):
        ts = base_epoch + i * 60
        lines.append(f"{ts},{close},{close},{close},{close}")
    path.write_text("\n".join(lines) + "\n")


def test_percentile_linear_interpolation():
    ordered = [10.0, 20.0, 30.0, 40.0, 50.0]
    assert cpr._percentile(ordered, 50) == 30.0
    assert cpr._percentile(ordered, 60) == 34.0
    assert cpr._percentile(ordered, 70) == 38.0
    assert cpr._percentile(ordered, 80) == 42.0
    assert cpr._percentile(ordered, 90) == 46.0


def test_30m_percentiles_match_hand_computed(tmp_path):
    base = int(datetime(2026, 1, 5, 12, 0, tzinfo=timezone.utc).timestamp())
    # 35 contiguous minute bars: flat 100 for indices 0..29, then a step ramp
    # 110,120,130,140,150 for indices 30..34. Only stamps 30..34 have a bar 30
    # minutes back, so the five 30m-covered net returns are 10,20,30,40,50.
    closes = [100.0] * 30 + [110.0, 120.0, 130.0, 140.0, 150.0]
    csv_path = tmp_path / "bars.csv"
    _write_bars_csv(csv_path, base, closes)

    bars = cpr.load_csv_bars(str(csv_path))
    assert len(bars) == 35

    analysis = cpr.analyze(bars)
    assert analysis["bar_count"] == 35

    overall = analysis["windows"]["30m"]["overall"]
    assert overall["n"] == 5
    assert overall["p50"] == 30.0
    assert overall["p60"] == 34.0
    assert overall["p70"] == 38.0
    assert overall["p80"] == 42.0
    assert overall["p90"] == 46.0

    # Suggested ladder = drift:p60 / trend:p80 (overall).
    assert analysis["windows"]["30m"]["suggested"] == {"drift": 34.0, "trend": 42.0}

    # Windows longer than the 35-minute sample have no fully-spanned stamps.
    assert analysis["windows"]["1h"]["overall"] is None


def test_report_names_every_ladder_window(tmp_path):
    base = int(datetime(2026, 1, 5, 12, 0, tzinfo=timezone.utc).timestamp())
    closes = [100.0] * 30 + [110.0, 120.0, 130.0, 140.0, 150.0]
    csv_path = tmp_path / "bars.csv"
    _write_bars_csv(csv_path, base, closes)

    analysis = cpr.analyze(cpr.load_csv_bars(str(csv_path)))
    report = cpr.format_report(analysis, source_desc="csv test")
    for name in PRICE_REGIME_THRESHOLDS:
        assert name in report
    assert "PRICE-REGIME THRESHOLD CALIBRATION" in report


def test_main_csv_path_exits_zero(tmp_path, capsys):
    base = int(datetime(2026, 1, 5, 12, 0, tzinfo=timezone.utc).timestamp())
    closes = [100.0] * 30 + [110.0, 120.0, 130.0, 140.0, 150.0]
    csv_path = tmp_path / "bars.csv"
    _write_bars_csv(csv_path, base, closes)

    rc = cpr.main(["--csv", str(csv_path)])
    assert rc == 0
    out = capsys.readouterr().out
    assert "PRICE-REGIME THRESHOLD CALIBRATION" in out
    for name in PRICE_REGIME_THRESHOLDS:
        assert name in out
