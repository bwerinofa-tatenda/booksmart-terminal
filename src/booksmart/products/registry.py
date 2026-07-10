"""Product registry — keyed by ``product_id``, with a lookup-by-root helper.

An unknown ``product_id`` (or root) raises a loud ``KeyError`` — there is never
a silent gold fallback.
"""

from __future__ import annotations

from .base import ProductSpec
from .es import ES
from .gc import GC
from .nq import NQ

_REGISTRY: dict[str, ProductSpec] = {}


def register(spec: ProductSpec) -> None:
    """Register a product spec under its ``product_id``."""
    _REGISTRY[spec.product_id] = spec


def get_product(product_id: str) -> ProductSpec:
    """Return the spec for ``product_id`` or raise a loud ``KeyError``."""
    try:
        return _REGISTRY[product_id]
    except KeyError:
        raise KeyError(
            f"Unknown product_id {product_id!r}; "
            f"registered: {sorted(_REGISTRY)}"
        ) from None


def get_product_by_root(root_symbol: str) -> ProductSpec:
    """Return the spec whose ``root_symbol`` matches, or raise a loud ``KeyError``."""
    for spec in _REGISTRY.values():
        if spec.root_symbol == root_symbol:
            return spec
    raise KeyError(
        f"No registered product with root_symbol {root_symbol!r}; "
        f"registered roots: {sorted(s.root_symbol for s in _REGISTRY.values())}"
    )


def get_active_product() -> ProductSpec:
    """Return the spec for the active product (single-instance v1).

    Resolves the configured root via the active-instrument provider — the same
    default ``PromptBuilder`` uses — so code-side prompt personas that have no
    ``context`` (``ai/eval.py`` judges, the orchestrator veto) can parameterize
    from ``spec.prose`` without threading a spec through their call chains.
    """
    from ..core.active_instrument import get_active_instrument_provider

    return get_product_by_root(get_active_instrument_provider().root_symbol)


def get_product_for_symbol(symbol: str) -> ProductSpec:
    """Return the spec whose ``root_symbol`` prefixes ``symbol`` (longest match).

    Length-agnostic: a full trading symbol (root + month/year, optionally with
    an ``:EXCHANGE`` suffix) resolves to its product regardless of suffix
    length. Raises a loud ``KeyError`` when no registered root prefixes
    ``symbol`` — never a silent product fallback.
    """
    matches = [s for s in _REGISTRY.values() if symbol.startswith(s.root_symbol)]
    if not matches:
        raise KeyError(
            f"No registered product root prefixes symbol {symbol!r}; "
            f"registered roots: {sorted(s.root_symbol for s in _REGISTRY.values())}"
        )
    return max(matches, key=lambda s: len(s.root_symbol))


register(GC)
register(ES)
register(NQ)
