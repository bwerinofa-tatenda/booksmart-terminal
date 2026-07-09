"""Factory function for creating options feeds based on provider configuration."""

from __future__ import annotations

import logging
import os
from typing import TYPE_CHECKING

from .base import BaseOptionsFeed

if TYPE_CHECKING:
    from ...config import OptionsConfig

logger = logging.getLogger(__name__)


class OptionsProviderError(Exception):
    """Raised when options provider initialization fails."""

    pass


class OptionsAuthConfigError(OptionsProviderError):
    pass


def _first_non_empty(*values: str) -> str:
    for value in values:
        cleaned = value.strip()
        if cleaned:
            return cleaned
    return ""


def create_options_feed(
    provider: str | None = None,
    config: "OptionsConfig | None" = None,
) -> BaseOptionsFeed:
    """Create an options feed based on provider selection.

    Provider selection priority:
    1. Explicit `provider` argument
    2. OPTIONS_PROVIDER environment variable
    3. Default to "rithmic"

    Args:
        provider: Provider name ("oic" or "rithmic"). If None, uses env var or default.
        config: OptionsConfig instance. If None, loads from environment.

    Returns:
        Configured BaseOptionsFeed instance

    Raises:
        OptionsProviderError: If provider is invalid or initialization fails
    """
    # Determine provider
    selected_provider = provider or os.getenv("OPTIONS_PROVIDER", "").lower().strip() or "rithmic"

    logger.info("Creating options feed: provider=%s", selected_provider)

    if selected_provider == "oic":
        return _create_oic_feed(config)
    elif selected_provider == "rithmic":
        return _create_nats_options_feed(config)
    else:
        raise OptionsProviderError(
            f"Unknown options provider: {selected_provider}. Valid options: 'oic', 'rithmic'"
        )


def _create_oic_feed(config: "OptionsConfig | None" = None) -> BaseOptionsFeed:
    """Create OIC/iVolatility options feed."""
    from .oic_feed import OICOptionsFeed

    if config is None:
        from ...config import load_options_config

        config = load_options_config()

    # Check for required credentials
    email = _first_non_empty(
        config.oic_email,
        os.getenv("OIC_EMAIL", ""),
        os.getenv("OPTIONS_OIC_EMAIL", ""),
    )
    password = _first_non_empty(
        config.oic_password,
        os.getenv("OIC_PASSWORD", ""),
        os.getenv("OPTIONS_OIC_PASSWORD", ""),
    )
    bearer_token = _first_non_empty(
        config.bearer_token,
        os.getenv("OIC_BEARER_TOKEN", ""),
        os.getenv("OPTIONS_BEARER_TOKEN", ""),
        os.getenv("IVOL_BEARER_TOKEN", ""),
    )

    if not bearer_token and (not email or not password):
        raise OptionsAuthConfigError(
            "configure OIC_BEARER_TOKEN or both OIC_EMAIL and OIC_PASSWORD"
        )

    try:
        feed = OICOptionsFeed(
            email=email or None,
            password=password or None,
            user_id=config.oic_user_id,
            bearer_token=bearer_token or None,
            stock_id=config.stock_id,
            region_id=config.region_id,
            poll_interval_minutes=config.fetch_interval_min,
        )
        logger.info(
            "OIC feed created: symbol=%s, poll_interval=%d min",
            config.symbol,
            config.fetch_interval_min,
        )
        return feed

    except Exception as e:
        raise OptionsProviderError(f"Failed to create OIC feed: {e}") from e


def _create_nats_options_feed(config: "OptionsConfig | None" = None) -> BaseOptionsFeed:
    """Create NatsOptionsFeed for CME GC options via C# rithmic-bridge.

    All Rithmic options data now flows through the C# sidecar → NATS.
    The live connection and discovery filters are loaded directly from
    `RithmicOptionsConfig` via `RITHMIC_*` environment variables.
    """
    from .config import RithmicOptionsConfig
    from .nats_options_feed import NatsOptionsFeed

    if config is None:
        from ...config import load_options_config

        config = load_options_config()

    # spot_stale_seconds is locked to OptionsConfig (env OPTIONS_SPOT_STALE_SECONDS);
    # thread it into the feed config so there is a single source of truth.
    rithmic_config = RithmicOptionsConfig(spot_stale_seconds=config.spot_stale_seconds)
    nats_url = os.getenv("NATS_URL", "").strip() or "nats://nats:4222"

    try:
        feed = NatsOptionsFeed(
            config=rithmic_config,
            nats_url=nats_url,
        )
        logger.info(
            "NatsOptionsFeed created: underlying=%s, exchange=%s, nats=%s",
            rithmic_config.underlying,
            rithmic_config.exchange,
            nats_url,
        )
        return feed

    except Exception as e:
        raise OptionsProviderError(f"Failed to create NatsOptionsFeed: {e}") from e


def get_available_providers() -> list[str]:
    """Return list of available options providers."""
    return ["oic", "rithmic"]


def validate_provider(provider: str) -> bool:
    """Check if a provider name is valid."""
    return provider.lower() in get_available_providers()
