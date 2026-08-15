"""A bounded census of the collections a set of root objects holds.

Built to name the collection behind the wedge cycle recorded in
`docs/docker-wedge-root-cause-2026-08-14.md`, where the three product
processes grow 16 to 33 MB per minute until the WSL VM has no headroom
left. The census runs inside one of those processes, near that ceiling,
so it is written not to become the thing that tips it over.

Three properties follow from that, and each has its own test:

* `vars()` reads the instance ``__dict__`` directly. No property, no
  descriptor and no ``__getattr__`` hook fires, so walking a live order
  book cannot recompute one, block on one, or raise out of the
  monitoring cycle.
* Only built-in containers are measured, so no application ``__len__``
  runs and nothing is materialised. ``tracemalloc`` and
  ``gc.get_objects()`` were both rejected for the opposite reason: each
  allocates in proportion to the heap it is being asked to describe,
  which at 95% VM occupancy is the wrong instrument.
* The walk is bounded four ways. Depth alone bounds nothing when the
  fan-out is wide, so there is also a per-container follow limit and a
  total visit cap. None of those three bound *time*: a visit is cheap or
  expensive according to how many attributes the object carries, and at
  the visit cap a dense graph measured 553 ms median and 928 ms max. So
  elapsed time is the fourth bound and, on anything dense, the operative
  one. That synthetic graph is far denser than the real roots: pointed at
  a feed holding a filled order book and a 1,200-deep event queue, the
  walk returns in microseconds.

The output is a ranking of member counts, not of bytes. A count is what
distinguishes a collection that grows without bound from one that is
merely large, and that is the question the wedge poses.
"""

from __future__ import annotations

import time
from collections import deque
from collections.abc import Mapping
from dataclasses import dataclass
from types import BuiltinFunctionType, FunctionType, MethodType, ModuleType

DEFAULT_MAX_DEPTH = 6
DEFAULT_TOP_N = 25
DEFAULT_FOLLOW_LIMIT = 50
DEFAULT_MAX_VISITS = 10_000
# The operative bound on a dense graph, where the visit cap alone was worth
# 553 ms median and 928 ms max. It is a budget, not a guarantee, and the
# measured behaviour is worth knowing before reading a slow sample as a bug:
# against 100 ms the walk runs ~110 ms typical, the extra being one
# iteration's body after the last deadline check, with a tail to ~285 ms when
# a GC pause lands inside the walk. The final sort is free even at 12,000
# entries (measured 0.0 ms), so the loop is the whole cost.
DEFAULT_TIME_BUDGET_MS = 100.0

_FOLLOWABLE = (list, tuple, deque, dict)
_CONTAINERS = (*_FOLLOWABLE, set, frozenset)
_SCALARS = (str, bytes, bytearray, int, float, complex, type(None))
_OPAQUE = (type, ModuleType, FunctionType, MethodType, BuiltinFunctionType)


def _label(key: object) -> str:
    """Name a dict key without running anything the application wrote.

    `repr()` on an arbitrary key is application code: it can take a lock,
    recompute, or raise out of the monitoring cycle. Only the built-in
    scalars get their real repr; anything else is named by its type, which
    is enough to find the entry again. The check is on the exact type, not
    `isinstance`, because a str subclass can override `__repr__`.
    """
    if type(key) in (str, int, float, bool, type(None)):
        return repr(key)
    return f"<{type(key).__name__}>"


@dataclass(frozen=True, slots=True)
class CensusEntry:
    """One collection: where it was found, its type, and how many members."""

    path: str
    type_name: str
    size: int


@dataclass(frozen=True, slots=True)
class CensusResult:
    """The ranking, and whether it can be read as one.

    ``complete`` is the load-bearing field. A walk that drained its queue
    and a walk that stopped at a bound return the same shape, so without
    it "nothing grew between samples" cannot be told apart from "the walk
    never reached the thing that grew". That ambiguity made the first
    live readings unreadable: the 25th entry fell from 83, 69 and 52 to
    24 on three processes at once while net object count rose, and
    nothing in the output said which of the two it was.

    ``visits`` and ``elapsed_ms`` say which bound to move when it is
    False. At the visit cap, raise the cap; well inside it, the time
    budget is what bit.
    """

    entries: list[CensusEntry]
    visits: int
    elapsed_ms: float
    complete: bool


def census(
    roots: Mapping[str, object],
    *,
    max_depth: int = DEFAULT_MAX_DEPTH,
    top_n: int = DEFAULT_TOP_N,
    follow_limit: int = DEFAULT_FOLLOW_LIMIT,
    max_visits: int = DEFAULT_MAX_VISITS,
    time_budget_ms: float = DEFAULT_TIME_BUDGET_MS,
) -> CensusResult:
    """Rank the largest built-in collections reachable from ``roots``.

    ``roots`` maps a label to a live object; the label starts the dotted
    path each entry reports. The walk is breadth-first, so when the visit
    cap bites it has spent its budget on the shallow structures the owning
    objects hold directly rather than on one deep chain.

    Returns the ranking together with whether the walk finished; see
    ``CensusResult`` for why the second half is not optional.
    """
    entries: list[CensusEntry] = []
    expanded: set[int] = set()
    recorded: set[int] = set()
    queue: deque[tuple[object, str, int]] = deque(
        (obj, label, 0) for label, obj in roots.items()
    )

    def consider(value: object, path: str, depth: int) -> None:
        if isinstance(value, _SCALARS) or isinstance(value, _OPAQUE):
            return
        if isinstance(value, _CONTAINERS):
            # A live book is reachable through several owners. Recording it
            # once per path would let one collection fill the ranking.
            if id(value) in recorded:
                return
            recorded.add(id(value))
            size = len(value)
            entries.append(
                CensusEntry(path=path, type_name=type(value).__name__, size=size)
            )
            # Sets are measured but never walked: their iteration order moves
            # with PYTHONHASHSEED, so member paths would not be reproducible.
            if size > follow_limit or not isinstance(value, _FOLLOWABLE):
                return
        queue.append((value, path, depth))

    visits = 0
    # `perf_counter`, not `monotonic`, and on Windows this is the difference
    # between a bound and a suggestion. Measured on this host 2026-08-15:
    # `monotonic` is `GetTickCount64()` with a resolution of 15.625 ms, so a
    # 100 ms budget was being enforced with about six ticks of headroom and a
    # short walk reported an elapsed of exactly 0.0. `perf_counter` is
    # `QueryPerformanceCounter()` at 100 ns. Both are monotonic; only one can
    # measure a budget this size. A read costs ~60 ns either way, so checking
    # every visit stays well under a millisecond across the whole walk.
    started = time.perf_counter()
    deadline = started + time_budget_ms / 1000.0
    while queue and visits < max_visits and time.perf_counter() < deadline:
        obj, path, depth = queue.popleft()
        # Identity, not equality: two equal deques are two allocations, and a
        # reference cycle has to terminate. Everything reached here is held by
        # a root, so it cannot be freed mid-walk and have its id reused.
        if id(obj) in expanded:
            continue
        expanded.add(id(obj))
        visits += 1
        if depth > max_depth:
            continue

        if isinstance(obj, dict):
            for key, value in tuple(obj.items()):
                consider(value, f"{path}[{_label(key)}]", depth + 1)
            continue
        if isinstance(obj, _FOLLOWABLE):
            for index, value in enumerate(tuple(obj)):
                consider(value, f"{path}[{index}]", depth + 1)
            continue

        try:
            attrs = vars(obj)
        except TypeError:
            # No instance __dict__, so nothing to read without touching the
            # object. __slots__ holders and C extension types land here.
            continue
        # Snapshot: a writer thread mutating this __dict__ mid-iteration would
        # otherwise raise out of the monitoring cycle.
        for name, value in tuple(attrs.items()):
            consider(value, f"{path}.{name}", depth + 1)

    # An empty queue is the only exit that means the ranking is the true top N.
    # The other two exits leave work undone, and `top_n` truncating afterwards
    # is not truncation of the walk, so it does not enter into this.
    complete = not queue
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    entries.sort(key=lambda entry: (-entry.size, entry.path))
    return CensusResult(
        entries=entries[:top_n],
        visits=visits,
        elapsed_ms=elapsed_ms,
        complete=complete,
    )
