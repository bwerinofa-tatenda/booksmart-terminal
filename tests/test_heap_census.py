"""Guards for the heap census instrument.

Written before the implementation. The census exists to name the collection
behind the wedge leak documented in `docs/docker-wedge-root-cause-2026-08-14.md`,
and it runs inside a live trading process that is already near the VM memory
ceiling. So the safety properties below are not defensive extras; each one is a
way the instrument could take the process down, and each gets its own test.
"""

from collections import deque

import pytest

from booksmart.monitoring.heap_census import CensusEntry, census


class _Holder:
    def __init__(self, **kwargs) -> None:
        for name, value in kwargs.items():
            setattr(self, name, value)


class _RaisingProperty:
    """A live indicator may expose a computed property. Touching it during a
    census could recompute a book, raise, or block. `vars()` never fires it."""

    def __init__(self) -> None:
        self.buffer = deque(range(7))

    @property
    def boom(self):  # pragma: no cover - the whole point is it never runs
        raise RuntimeError("census invoked a property")


def test_ranks_the_largest_collection_first() -> None:
    root = _Holder(small=deque(range(3)), big=deque(range(1000)))

    result = census({"root": root}).entries

    assert result[0].path == "root.big"
    assert result[0].size == 1000
    assert result[0].type_name == "deque"


def test_reports_a_dotted_path_through_nested_objects() -> None:
    root = _Holder(child=_Holder(grandchild=_Holder(buffer=list(range(500)))))

    result = census({"root": root}).entries
    paths = {entry.path: entry.size for entry in result}

    assert paths["root.child.grandchild.buffer"] == 500


def test_does_not_invoke_properties() -> None:
    root = _Holder(target=_RaisingProperty())

    # A getattr-based walk raises RuntimeError here instead of returning.
    result = census({"root": root}).entries
    paths = {entry.path for entry in result}

    assert "root.target.buffer" in paths
    assert not any(path.endswith("boom") for path in paths)


class _RaisingRepr:
    def __repr__(self) -> str:  # pragma: no cover - the point is it never runs
        raise RuntimeError("census invoked __repr__")


def test_does_not_invoke_repr_on_a_dict_key() -> None:
    # Labelling a dict entry with its key is the one remaining place the walk
    # would run application code. A key's __repr__ is arbitrary: it can take a
    # lock, recompute, or raise straight out of the monitoring cycle. The
    # property guard is worth nothing if the path label reintroduces the hole.
    root = _Holder(mapping={_RaisingRepr(): list(range(40))})

    result = census({"root": root}).entries

    assert any(entry.size == 40 for entry in result)


def test_terminates_on_a_reference_cycle() -> None:
    a = _Holder(items=list(range(10)))
    b = _Holder(items=list(range(20)), peer=a)
    a.peer = b

    result = census({"a": a}).entries
    paths = {entry.path for entry in result}

    assert "a.items" in paths
    assert "a.peer.items" in paths
    # `a` is reached again through b.peer but must not be walked a second time.
    assert not any(path.startswith("a.peer.peer") for path in paths)


def test_the_cycle_guard_saves_the_visit_budget() -> None:
    # The test above reads paths, and the alias guard already suppresses a
    # collection found twice - so it passes with the cycle guard removed. What
    # a cycle actually costs is visits. A cluster that references itself gets
    # re-expanded once per level, and the census spends its whole budget on
    # four objects instead of reaching the collection behind them. Measured:
    # the buffer below needs 8 visits with the guard and 47 without it.
    hubs = [_Holder() for _ in range(4)]
    for index, hub in enumerate(hubs):
        for other_index, other in enumerate(hubs):
            if index != other_index:
                setattr(hub, f"p{other_index}", other)
    hubs[0].tail = _Holder(next=_Holder(next=_Holder(buffer=list(range(999)))))

    result = census({"root": _Holder(hub=hubs[0])}, max_depth=40, max_visits=12).entries

    assert any(entry.size == 999 for entry in result)


def test_honours_the_depth_bound() -> None:
    deep = _Holder(buffer=list(range(300)))
    root = _Holder(one=_Holder(two=_Holder(three=deep)))

    shallow = {entry.path for entry in census({"root": root}, max_depth=2).entries}
    deeper = {entry.path for entry in census({"root": root}, max_depth=8).entries}

    assert "root.one.two.three.buffer" not in shallow
    assert "root.one.two.three.buffer" in deeper


def test_follows_into_small_containers_but_not_large_ones() -> None:
    small = [_Holder(inner=list(range(11)))]
    large = [_Holder(inner=list(range(13))) for _ in range(60)]
    root = _Holder(small=small, large=large)

    result = census({"root": root}, follow_limit=50).entries
    sizes = {entry.path: entry.size for entry in result}

    # The large container's own size is still reported - that is the signal.
    assert sizes["root.large"] == 60
    # But walking 60 members to find their innards is work we refuse to do.
    assert not any(".inner" in path and path.startswith("root.large") for path in sizes)
    assert any(".inner" in path for path in sizes if path.startswith("root.small"))


def test_stops_at_the_visit_cap() -> None:
    # Depth alone does not bound breadth: follow_limit ** max_depth is unbounded
    # work, so a visit cap is what actually protects the process.
    chain = _Holder(buffer=list(range(5)))
    for _ in range(40):
        chain = _Holder(peer=chain, items=[_Holder(leaf=list(range(3))) for _ in range(10)])

    # top_n must be lifted out of the way. At its default of 25 this assertion
    # holds whether or not a visit cap exists, which would make it tautological.
    capped = census({"root": chain}, max_depth=100, top_n=1000, max_visits=25).entries
    uncapped = census({"root": chain}, max_depth=100, top_n=1000, max_visits=100_000).entries

    assert len(uncapped) > 400
    assert len(capped) < 40


def test_reports_a_shared_collection_once() -> None:
    # A live book is commonly reachable through several owners. Reporting it
    # once per path would let one collection fill the whole ranking.
    shared = list(range(900))
    root = _Holder(owner=_Holder(book=shared), mirror=_Holder(book=shared))

    result = census({"root": root}).entries
    hits = [entry for entry in result if entry.size == 900]

    assert len(hits) == 1
    # Which of the two equal-length paths labels it is not worth pinning.
    assert hits[0].path in {"root.owner.book", "root.mirror.book"}


class _WithClassLevelState:
    registry = list(range(700))


def test_does_not_walk_into_modules_or_classes() -> None:
    # A live orchestrator holds module and class references as a matter of
    # course, and `vars()` works on both. Walking either turns a census of
    # application state into a census of the import graph.
    import json

    root = _Holder(module=json, klass=_WithClassLevelState, items=list(range(8)))

    result = census({"root": root}).entries

    assert {entry.path for entry in result} == {"root.items"}


def test_abandons_the_walk_when_the_time_budget_is_spent() -> None:
    # Measured on a dense graph at the visit cap: 553 ms median, 928 ms max.
    # That runs on the event loop of a process consuming a market data queue,
    # so the cap has to be on elapsed time and not only on work done. A visit
    # is cheap or expensive depending on how many attributes an object has,
    # which is exactly what a count cannot bound.
    root = _Holder(
        **{f"c{index}": _Holder(inner=list(range(index + 1))) for index in range(60)}
    )

    generous = census({"root": root}, top_n=1000, time_budget_ms=5000).entries
    spent = census({"root": root}, top_n=1000, time_budget_ms=0).entries

    assert len(generous) > len(spent)


def test_top_n_limits_the_result() -> None:
    root = _Holder(**{f"c{i}": list(range(i + 1)) for i in range(30)})

    result = census({"root": root}, top_n=5).entries

    assert len(result) == 5
    assert result[0].size == 30


def test_result_is_stable_for_equal_sizes() -> None:
    root = _Holder(bbb=list(range(4)), aaa=list(range(4)))

    first = census({"root": root}).entries
    second = census({"root": root}).entries

    assert first == second
    assert [entry.path for entry in first if entry.size == 4] == ["root.aaa", "root.bbb"]


def test_skips_objects_without_a_dict() -> None:
    class _Slotted:
        __slots__ = ("value",)

        def __init__(self) -> None:
            self.value = 1

    root = _Holder(slotted=_Slotted(), items=list(range(6)))

    result = census({"root": root}).entries

    assert {entry.path for entry in result} == {"root.items"}


def test_strings_are_not_reported_as_collections() -> None:
    root = _Holder(name="a" * 5000, items=list(range(2)))

    result = census({"root": root}).entries

    assert {entry.path for entry in result} == {"root.items"}


def test_scalars_do_not_consume_the_visit_budget() -> None:
    # Most attributes of a real object are numbers and strings. If each one
    # costs a visit, the cap is spent before the walk reaches anything that
    # holds memory. Skipping a string later, when `vars()` refuses it, is too
    # late - the visit is already gone.
    noise = {f"n{index}": index for index in range(40)}
    root = _Holder(**noise, target=_Holder(buffer=list(range(50))))

    result = census({"root": root}, max_visits=3).entries

    assert any(entry.path == "root.target.buffer" for entry in result)


def test_entry_is_hashable_and_comparable() -> None:
    assert CensusEntry(path="a", type_name="list", size=1) == CensusEntry(
        path="a", type_name="list", size=1
    )


@pytest.mark.parametrize("roots", [{}, {"root": _Holder()}])
def test_empty_input_returns_empty_list(roots) -> None:
    assert census(roots).entries == []


def test_reports_whether_the_walk_finished() -> None:
    # A truncated ranking and a complete one are the same shape, so "nothing
    # grew between samples" cannot be told apart from "the walk never reached
    # the thing that grew". That ambiguity is what made the first live reading
    # unreadable; see `docs/docker-wedge-root-cause-2026-08-14.md` section 11,
    # where the 25th entry fell from 83 to 24 on three processes at once and
    # the log could not say whether that was the data or the budget.
    root = _Holder(
        **{f"c{index}": _Holder(inner=list(range(index + 1))) for index in range(60)}
    )

    generous = census({"root": root}, top_n=1000, time_budget_ms=5000)
    spent = census({"root": root}, top_n=1000, time_budget_ms=0)

    assert generous.complete is True
    assert spent.complete is False


def test_reports_which_bound_the_walk_spent() -> None:
    # `complete` says the ranking is short; these say which knob to turn. A
    # walk stopped with visits at the cap wants a bigger cap, one stopped well
    # inside it wants more milliseconds. Also pins `complete` against the visit
    # cap rather than the time budget, so neither bound can go unreported.
    root = _Holder(**{f"c{index}": list(range(index + 1)) for index in range(30)})

    result = census({"root": root}, max_visits=5)

    assert result.visits == 5
    assert result.elapsed_ms > 0.0
    assert result.complete is False
