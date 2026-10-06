"""The ported fact sheet against sheets the half-hour chime application rendered."""

import gzip  # noqa: I001
import json
from pathlib import Path

import pytest

from booksmart.outlook import facts as bf
from booksmart.outlook.loader import SheetInputs
from booksmart.products.registry import get_product_by_root
from booksmart.research.episode_outcomes import t3_distance

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "outlook"
STEMS = ("gc_30m", "gc_4h", "es_30m")


def _load(stem: str) -> tuple[dict, SheetInputs]:
    with gzip.open(FIXTURES / f"{stem}.json.gz", "rt", encoding="utf-8") as handle:
        fixture = json.load(handle)
    inputs = SheetInputs(
        resolved=fixture["resolved"],
        bars=fixture["bars"],
        book=fixture["book"],
        prints=fixture["prints"],
    )
    return fixture, inputs


def _first_difference(expected: str, got: str) -> str:
    want, have = expected.splitlines(), got.splitlines()
    for number, (a, b) in enumerate(zip(want, have, strict=False), start=1):
        if a != b:
            return f"line {number} differs.\nexpected: {a}\nthe port: {b}"
    return f"the application's sheet has {len(want)} lines and the port's has {len(have)}"


@pytest.mark.parametrize("stem", STEMS)
def test_the_port_renders_the_applications_sheet(stem):
    fixture, inputs = _load(stem)
    rendered = bf.build(fixture["product"], inputs, fixture["frame"]).render()
    assert rendered == fixture["sheet"], f"{stem}: {_first_difference(fixture['sheet'], rendered)}"


@pytest.mark.parametrize("stem", STEMS)
def test_the_port_gives_the_applications_fact_ids(stem):
    fixture, inputs = _load(stem)
    ids = bf.build(fixture["product"], inputs, fixture["frame"]).ids()
    assert ids == fixture["ids"], f"{stem}: the port's fact ids differ from the application's"


def test_an_unknown_product_is_refused_in_the_applications_words():
    _, inputs = _load("gc_30m")
    with pytest.raises(bf.OutlookUnavailable) as raised:
        bf.build("XX", inputs, "30m")
    assert str(raised.value) == "Unknown product 'XX'. Use ES, NQ or GC."


def test_a_stale_bar_is_refused_in_the_applications_words():
    fixture, inputs = _load("gc_30m")
    resolved = dict(fixture["resolved"])
    resolved["ref_epoch"] = resolved["last_bar_epoch"] + 60 + 1200
    stale = SheetInputs(
        resolved=resolved, bars=inputs.bars, book=inputs.book, prints=inputs.prints
    )
    with pytest.raises(bf.OutlookUnavailable) as raised:
        bf.build("GC", stale, "30m")
    assert str(raised.value) == (
        f"The newest {resolved['instrument']} minute bar is 20 minutes old. "
        "The market is closed or the feed is down, so there is no bias to give."
    )


def test_an_unknown_frame_reads_as_30m():
    fixture, inputs = _load("gc_30m")
    rendered = bf.build("GC", inputs, "2h").render()
    assert rendered == fixture["sheet"], _first_difference(fixture["sheet"], rendered)


@pytest.mark.parametrize("root", ("GC", "ES", "NQ"))
def test_product_constants_equal_the_registrys(root):
    spec = get_product_by_root(root)
    assert bf.PRODUCTS[root]["tick"] == spec.tick_size, f"{root}: tick"
    assert bf.PRODUCTS[root]["decimals"] == spec.price_decimals, f"{root}: decimals"
    assert bf.PRODUCTS[root]["t3"] == t3_distance(root), f"{root}: t3"
