"""Startup helpers for options-feed initialization with degraded-mode handling."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Callable

from .feeds.factory import OptionsAuthConfigError, OptionsProviderError, create_options_feed

if TYPE_CHECKING:
    from ..config import OptionsConfig
    from .feeds.base import BaseOptionsFeed

logger = logging.getLogger(__name__)


def build_options_unavailable_message(provider: str, reason: str) -> str:
    return f"Options feed unavailable (provider={provider}): {reason}"


def initialize_options_feed(
    *,
    options_settings: "OptionsConfig",
    set_options_status: Callable[[bool, str], None],
    provider: str | None = None,
    options_spec=None,
) -> "BaseOptionsFeed | None":
    # ``provider`` is resolved from the active product's options arm in main.py
    # (council #2); fall back to the env-driven OptionsConfig value when omitted.
    provider = provider or options_settings.provider.value
    # ``options_spec`` (the resolved arm) is threaded to the CBOE factory only when
    # supplied; omitting it keeps the historical ``(provider, config)`` call shape.
    extra = {"options_spec": options_spec} if options_spec is not None else {}

    try:
        feed = create_options_feed(provider=provider, config=options_settings, **extra)
        logger.info("Options feed created: provider=%s", provider)
        return feed
    except OptionsAuthConfigError as exc:
        if provider == "oic":
            logger.warning(
                "Options auth misconfigured for provider=%s: %s. "
                "Use OIC_BEARER_TOKEN or OIC_EMAIL/OIC_PASSWORD. "
                "Continuing in degraded mode without options feed.",
                provider,
                exc,
            )
        else:
            logger.warning(
                "Options auth misconfigured for provider=%s: %s. "
                "Continuing in degraded mode without options feed.",
                provider,
                exc,
            )
        set_options_status(False, build_options_unavailable_message(provider, str(exc)))
    except OptionsProviderError as exc:
        logger.warning(
            "Options feed startup failed for provider=%s: %s. "
            "Continuing in degraded mode without options feed.",
            provider,
            exc,
        )
        set_options_status(False, build_options_unavailable_message(provider, str(exc)))

    return None
