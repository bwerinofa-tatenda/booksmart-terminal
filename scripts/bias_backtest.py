"""Stub for the 30m bias backtest; the behaviour lands in the next commit."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Bar:
    epoch: int
    open: float
    high: float
    low: float
    close: float


@dataclass(frozen=True)
class Bucket:
    start: int
    open: float
    high: float
    low: float
    close: float


@dataclass(frozen=True)
class Run:
    generated_at: int
    as_of: int
    status: str
    permission: str | None


@dataclass(frozen=True)
class Leg:
    price: float
    reason: str


@dataclass(frozen=True)
class Trade:
    product: str
    side: str
    signal_end: int
    fill_time: int
    entry: float
    stop_distance: float
    atr: float
    floor_bound: bool
    legs: tuple[Leg, Leg]
    exit_time: int
    net: float
    r: float
    session: date
    data_end: bool


@dataclass(frozen=True)
class Simulation:
    trades: list[Trade]
    skips: Counter


@dataclass(frozen=True)
class Outcome:
    product: str
    side: str
    when: int
    session: date
    points: float
    atr_units: float | None


@dataclass(frozen=True)
class Obs:
    when: int
    value: float


@dataclass(frozen=True)
class SlotTest:
    stat: float
    p: float | None
    tested: list
    untested: list


@dataclass(frozen=True)
class Verdict:
    n: int
    mean: float | None
    t: float | None
    discovery_mean: float | None
    holdout_mean: float | None
    edge: bool


@dataclass(frozen=True)
class Data:
    runs: dict
    bars: dict
    events: list


@dataclass(frozen=True)
class Analysis:
    outcomes: dict
    base: dict
    variant: dict


def five_minute_buckets(bars):
    raise NotImplementedError


def simulate(product, runs, bars, events, *, exit_on_none=False):
    raise NotImplementedError


def forward_outcomes(product, runs, bars):
    raise NotImplementedError


def clustered_t(values, clusters):
    raise NotImplementedError


def session_date(epoch):
    raise NotImplementedError


def general_bucket(epoch):
    raise NotImplementedError


def slot_label(epoch):
    raise NotImplementedError


def slot_test(obs, *, n_perm=10000, seed=20261019, min_rows=5):
    raise NotImplementedError


def edge_verdict(values, sessions):
    raise NotImplementedError


def analyse(data):
    raise NotImplementedError


def render(analysis, *, n_perm=10000):
    raise NotImplementedError
