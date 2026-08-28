"""Every mechanical Finding carries a readable one-line.

Operator ruling 2026-08-28, reversing the M3 decision that deliberately left
``one_line`` unset (the ``_mech_finding`` docstring and ``mech_directive.py``).
The panel cards render ``one_line`` and rendered nothing on all six dimensions
from the mech switch on 2026-08-05 until this landed.

The load-bearing test is the source scan. A new ``_defer`` failure class added
without an entry in ``_DEFER_LINE`` is how this regresses, and it regresses
silently, because a missing line is a blank card rather than an error.
"""

from __future__ import annotations

import ast
import inspect

import pytest

from booksmart.ai import mech_dimensions
from booksmart.ai.mech_dimensions import classify_volume_profile

# stale_clock never appears as a literal at a _defer call site: _svi_stale_class
# returns it and it arrives through a variable. Any OTHER unresolvable argument
# is a new dynamic class, which test_the_scan_resolves_every_defer_call fails on.
_DYNAMIC_DEFER_CLASSES = frozenset({"stale_clock"})
_DYNAMIC_DEFER_EXPRESSIONS = frozenset({"stale"})


def _table() -> dict[str, str]:
    table = getattr(mech_dimensions, "_DEFER_LINE", None)
    assert isinstance(table, dict), (
        "mech_dimensions._DEFER_LINE is missing: _defer needs a failure-class to "
        "one-line table so every DEFER card renders a sentence"
    )
    return table


def _literals(node: ast.AST | None) -> list[str]:
    """String constants reachable from a ``_defer`` failure-class argument."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [node.value]
    if isinstance(node, ast.IfExp):
        return _literals(node.body) + _literals(node.orelse)
    return []


def _defer_call_classes() -> tuple[set[str], set[str]]:
    """(resolved failure-class literals, unresolved argument expressions)."""
    tree = ast.parse(inspect.getsource(mech_dimensions))
    found: set[str] = set()
    unresolved: set[str] = set()
    for node in ast.walk(tree):
        if not (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "_defer"
            and len(node.args) >= 2
        ):
            continue
        literals = _literals(node.args[1])
        if literals:
            found.update(literals)
        else:
            unresolved.add(ast.unparse(node.args[1]))
    return found, unresolved


# ── the source scan ──────────────────────────────────────────────────────────


def test_the_scan_resolves_every_defer_call():
    """The scan below is only a guard while it still sees every call site."""
    found, unresolved = _defer_call_classes()

    assert found, "the AST scan found no _defer call sites at all"
    assert unresolved == _DYNAMIC_DEFER_EXPRESSIONS, (
        f"unresolved _defer failure-class arguments changed: {sorted(unresolved)}. "
        "A new dynamic argument escapes the coverage test below, so either make it "
        "a literal or add it to _DYNAMIC_DEFER_CLASSES with the function that "
        "produces it."
    )


def test_every_defer_failure_class_has_a_line():
    found, _ = _defer_call_classes()
    emitted = found | _DYNAMIC_DEFER_CLASSES
    missing = sorted(emitted - set(_table()))

    assert not missing, (
        f"these failure classes render a blank card: {missing}. Every class a "
        "_defer call can emit needs a line in _DEFER_LINE."
    )


def test_defer_line_table_carries_no_dead_entries():
    """A line for a class nothing emits is drift the other way."""
    found, _ = _defer_call_classes()
    emitted = found | _DYNAMIC_DEFER_CLASSES
    dead = sorted(set(_table()) - emitted)

    assert not dead, f"_DEFER_LINE entries no _defer call can reach: {dead}"


# ── the lines themselves ─────────────────────────────────────────────────────


def test_every_defer_line_is_prose_not_an_enum_echo():
    """A line that restates the class name tells the reader nothing new."""
    table = _table()
    for failure_class, line in sorted(table.items()):
        assert line.strip(), f"{failure_class} maps to an empty line"
        assert line.strip() != failure_class, (
            f"{failure_class} maps to its own name, which the card already shows"
        )
        assert "_" not in line, (
            f"{failure_class} maps to {line!r}, which still reads as an enum"
        )


def test_volume_profile_defer_carries_its_line():
    """The dimension the operator saw blank, resolved through production."""
    ctx = {"volume_profile": {"developing_poc": 4630.0}}

    f = classify_volume_profile(ctx)

    assert f is not None
    assert f.degraded is True
    assert f.failure_class == "developing_va_unimplemented"
    assert f.one_line, "the VP card renders one_line and it is still blank"
    assert f.one_line == _table()["developing_va_unimplemented"]


def test_defer_line_survives_an_unmapped_class():
    """An unmapped class degrades to a sentence, never to None."""
    f = mech_dimensions._defer("svi", "a_class_no_table_knows")

    assert f.one_line
    assert "a_class_no_table_knows" in f.one_line


# ── the non-degraded constructor ─────────────────────────────────────────────


def test_mech_finding_requires_a_one_line():
    """Required, not defaulted, for the reason bias is: silence is the defect."""
    with pytest.raises(TypeError):
        mech_dimensions._mech_finding("svi", "TRENDING_LONG", "LONG")


def test_mech_finding_carries_the_line_it_was_given():
    f = mech_dimensions._mech_finding(
        "svi", "TRENDING_LONG", "LONG", one_line="trending long, volume clock live"
    )

    assert f.one_line == "trending long, volume clock live"
    assert f.degraded is False
    assert f.confidence is None
