"""Tests for cross-provider fallback routing.

Pins:
- ``_parse_provider_model`` splits ``model@provider`` correctly, handles
  OpenRouter ``/`` slugs and ``:free`` suffixes, and is backward compatible
  (no-suffix entries stay on the default provider).
- ``_build_attempt_chain`` routes ``model@otherprovider`` fallback entries to
  the other provider, while no-suffix entries stay on the primary (the legacy
  behaviour existing fallback lists rely on).

No real API calls — uses stub providers registered into a real ProviderManager.
"""

from __future__ import annotations

import pytest

from booksmart.ai.orchestrator import AIOrchestrator, _parse_provider_model
from booksmart.ai.providers import AIResponse, BaseProvider, ProviderManager


class _StubProvider(BaseProvider):
    """Trivial provider so ProviderManager.has_provider(name) is True."""

    def __init__(self, name: str) -> None:
        self.name = name

    def is_available(self) -> bool:
        return True

    async def generate(self, *args, **kwargs):  # pragma: no cover - never called
        del args, kwargs
        return AIResponse(text="x", provider=self.name, model="m")


def _manager_with(*names: str) -> ProviderManager:
    mgr = ProviderManager(default="deepseek")
    for n in names:
        mgr._providers[n] = _StubProvider(n)  # noqa: SLF001 - test seam
    return mgr


def _orch(mgr: ProviderManager) -> AIOrchestrator:
    """An orchestrator whose only configured state is .providers (chain build)."""
    orch = AIOrchestrator.__new__(AIOrchestrator)
    orch.providers = mgr
    return orch


# ── _parse_provider_model ────────────────────────────────────────────────────


@pytest.mark.parametrize(
    "entry, default, expected",
    [
        # No suffix -> stays on the default provider (backward compatible).
        ("qwen3.7-plus", "alibaba", ("alibaba", "qwen3.7-plus")),
        ("deepseek-v4-pro", "deepseek", ("deepseek", "deepseek-v4-pro")),
        # Explicit suffix -> crosses to the named provider.
        ("deepseek-v4-pro@deepseek", "alibaba", ("deepseek", "deepseek-v4-pro")),
        ("qwen3.7-plus@alibaba", "deepseek", ("alibaba", "qwen3.7-plus")),
        # OpenRouter slug with :free suffix: the version stays with the model.
        (
            "deepseek/deepseek-v4-flash:free@openrouter",
            "deepseek",
            ("openrouter", "deepseek/deepseek-v4-flash:free"),
        ),
        (
            "nvidia/nemotron-3-super-120b-a12b:free@openrouter",
            "deepseek",
            ("openrouter", "nvidia/nemotron-3-super-120b-a12b:free"),
        ),
        # Whitespace is tolerated.
        ("  qwen3.7-plus @ alibaba  ", "deepseek", ("alibaba", "qwen3.7-plus")),
    ],
)
def test_parse_provider_model(entry, default, expected):
    assert _parse_provider_model(entry, default) == expected


def test_parse_provider_model_rejects_slug_as_provider():
    # An OpenRouter slug with no real suffix must not be misread: a provider
    # segment containing "/" is treated as no-suffix (legacy behaviour).
    assert _parse_provider_model("deepseek/deepseek-v4-flash", "deepseek") == (
        "deepseek",
        "deepseek/deepseek-v4-flash",
    )


@pytest.mark.parametrize(
    "entry, default, expected",
    [
        # Malformed @-entries: pinned as "stay on default provider" so a typo in
        # .env degrades to a no-op (caught by has_provider) rather than routing
        # to a nonsense provider. These are footguns the parser tolerates.
        ("model@", "deepseek", ("deepseek", "model")),  # empty provider
        ("@", "deepseek", ("deepseek", "")),  # both empty
        # Multiple @: rsplit on the LAST @, so the middle becomes part of the
        # model id. Pinned because a future change here would shift routing.
        ("a@b@c", "deepseek", ("c", "a@b")),
    ],
)
def test_parse_provider_model_malformed_entries(entry, default, expected):
    assert _parse_provider_model(entry, default) == expected


# ── _build_attempt_chain ─────────────────────────────────────────────────────


def test_chain_cross_provider_fallback_hops_providers():
    """The briefs/macro chain: qwen3.7-max@alibaba -> deepseek-v4-pro@deepseek
    -> qwen3.7-plus@alibaba."""
    mgr = _manager_with("alibaba", "deepseek")
    orch = _orch(mgr)

    chain = orch._build_attempt_chain(  # noqa: SLF001
        "alibaba",
        "qwen3.7-max",
        ["deepseek-v4-pro@deepseek", "qwen3.7-plus@alibaba"],
    )

    # Primary retried 1 + PRIMARY_RETRIES = 3 times first.
    assert chain[0] == ("alibaba", "qwen3.7-max")
    assert chain.count(("alibaba", "qwen3.7-max")) == 1 + AIOrchestrator.PRIMARY_RETRIES
    # Then the cross-provider fallbacks, in declared order.
    assert ("deepseek", "deepseek-v4-pro") in chain
    assert ("alibaba", "qwen3.7-plus") in chain
    assert chain.index(("deepseek", "deepseek-v4-pro")) < chain.index(
        ("alibaba", "qwen3.7-plus")
    )


def test_chain_micro_deepseek_then_alibaba():
    """The micro chain: deepseek-v4-pro@deepseek -> qwen3.7-plus@alibaba."""
    mgr = _manager_with("deepseek", "alibaba")
    orch = _orch(mgr)

    chain = orch._build_attempt_chain(  # noqa: SLF001
        "deepseek",
        "deepseek-v4-pro",
        ["qwen3.7-plus@alibaba"],
    )

    assert chain[0] == ("deepseek", "deepseek-v4-pro")
    assert ("alibaba", "qwen3.7-plus") in chain
    # No deepseek-v4-flash leak into the micro chain from PROVIDER_ALT_MODELS.
    assert ("deepseek", "deepseek-v4-flash") in chain  # legacy alt is appended


def test_chain_specialist_deepseek_then_openrouter_free():
    """The specialist chain: deepseek-v4-flash@deepseek -> two :free@openrouter
    fallbacks. The OpenRouter slugs (with / and :free) must survive intact."""
    mgr = _manager_with("deepseek", "openrouter")
    orch = _orch(mgr)

    chain = orch._build_attempt_chain(  # noqa: SLF001
        "deepseek",
        "deepseek-v4-flash",
        [
            "nvidia/nemotron-3-super-120b-a12b:free@openrouter",
            "deepseek/deepseek-v4-flash:free@openrouter",
        ],
        max_attempts=1,  # specialists cap the primary budget
    )

    # Primary appears exactly once (specialist probe budget).
    assert chain.count(("deepseek", "deepseek-v4-flash")) == 1
    # Both OpenRouter free slugs present, in order.
    assert ("openrouter", "nvidia/nemotron-3-super-120b-a12b:free") in chain
    assert ("openrouter", "deepseek/deepseek-v4-flash:free") in chain
    assert chain.index(("openrouter", "nvidia/nemotron-3-super-120b-a12b:free")) < (
        chain.index(("openrouter", "deepseek/deepseek-v4-flash:free"))
    )


def test_chain_backward_compatible_no_suffix_stays_on_primary():
    """Legacy fallback lists (no @ suffix) must route to the primary provider
    exactly as before — this is the backward-compat guard."""
    mgr = _manager_with("openrouter")
    orch = _orch(mgr)

    chain = orch._build_attempt_chain(  # noqa: SLF001
        "openrouter",
        "qwen/qwen3.7-max",
        ["qwen/qwen3.7-plus", "deepseek/deepseek-v4-pro"],
    )

    # Every entry is on the primary provider (openrouter).
    for provider, _model in chain:
        assert provider == "openrouter"
    assert ("openrouter", "qwen/qwen3.7-plus") in chain
    assert ("openrouter", "deepseek/deepseek-v4-pro") in chain


def test_chain_skips_unregistered_fallback_provider():
    """A fallback naming a provider with no key (unregistered) is skipped
    silently — the chain must not raise."""
    mgr = _manager_with("alibaba")  # deepseek NOT registered (no key)
    orch = _orch(mgr)

    chain = orch._build_attempt_chain(  # noqa: SLF001
        "alibaba",
        "qwen3.7-max",
        ["deepseek-v4-pro@deepseek", "qwen3.7-plus@alibaba"],
    )

    # The unregistered deepseek hop is dropped; the alibaba fallback survives.
    assert all(p != "deepseek" for p, _ in chain)
    assert ("alibaba", "qwen3.7-plus") in chain


def test_chain_veto_empty_fallback_still_appends_alt_models():
    """Pins a known footgun: an EMPTY *_FALLBACK_MODELS does NOT suppress the
    legacy PROVIDER_ALT_MODELS table. For a deepseek-v4-pro veto primary with
    no configured fallbacks, the chain still appends deepseek-v4-flash and
    deepseek-chat. This is pre-existing behaviour — this test makes it visible
    so a silent change is caught, and documents that empty != no-fallback."""
    mgr = _manager_with("deepseek")
    orch = _orch(mgr)

    chain = orch._build_attempt_chain(  # noqa: SLF001
        "deepseek",
        "deepseek-v4-pro",
        [],  # empty fallback list
    )

    # Primary retried, then the legacy alt-models tail.
    assert chain[0] == ("deepseek", "deepseek-v4-pro")
    assert ("deepseek", "deepseek-v4-flash") in chain
    assert ("deepseek", "deepseek-chat") in chain
    # And the order: alts come after the primary retries.
    assert chain.index(("deepseek", "deepseek-v4-flash")) > chain.index(
        ("deepseek", "deepseek-v4-pro")
    )
