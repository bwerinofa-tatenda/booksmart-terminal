"""Product scoping for the shared-spine signal tables.

All three product processes (GC / ES / NQ) point at ONE ``booksmart_data``
schema, so every read of ``signals``/``signal_attempts`` spans all three
unless it says otherwise.

The trap this closes: ``instrument`` holds the exchange-qualified contract
(e.g. ``"GCQ6:COMEX"``), not the product root, so
``Model.instrument == get_active_product().root_symbol`` matches ZERO rows
and reads as "no signals yet" rather than a bug. Scope on the root as a
PREFIX instead, since the sequence counter and Signal Lab session views must
not reset on a contract roll. Contract-level distinctions stay the caller's
job — see ``core.active_instrument.contract_symbol``.
"""

from __future__ import annotations

from ..products.registry import get_active_product


def product_scope(column, prefix: str | None = None) -> list:
    """Predicates restricting ``column`` to one product's instruments.

    ``prefix`` defaults to the active product's root symbol. Pass something
    longer to narrow further — a bare contract (``"GCQ6"``) or the qualified
    form (``"GCQ6:COMEX"``) both work, since the stored value starts with it.

    An EMPTY prefix takes the default too, not an empty LIKE. Callers thread
    ``signal.get("instrument")`` straight in, and that is ``""`` — not ``None`` —
    when the key exists but is blank; ``LIKE '%'`` would match every row and
    silently restore the cross-product read this exists to remove. Fail closed.

    Returns a LIST so it splats into an existing ``.where(...)``, matching the
    nested ``_product_scope`` helpers already in :mod:`.repository`. It differs
    from those in one deliberate way: ``None`` here means "the active product",
    NOT "unscoped". These call sites are the product-blind reads from D58, and a
    default that silently spans products is the defect being fixed, so the
    unscoped view has to be spelled out rather than fallen into.

    No LIKE-escaping: registered roots are plain uppercase letters (GC/ES/NQ),
    asserted in ``tests/test_signals_product_scope.py``.
    """
    root = prefix or get_active_product().root_symbol
    return [column.like(f"{root}%")]
