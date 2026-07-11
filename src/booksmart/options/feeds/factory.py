"""Factory function for creating options feeds based on provider configuration."""

from __future__ import annotations

import logging
import os
from datetime import date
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
    options_spec=None,
) -> BaseOptionsFeed:
    """Create an options feed based on provider selection.

    Provider selection priority:
    1. Explicit `provider` argument
    2. OPTIONS_PROVIDER environment variable
    3. Default to "rithmic"

    Args:
        provider: Provider name ("oic" or "rithmic"). If None, uses env var or default.
        config: OptionsConfig instance. If None, loads from environment.
        options_spec: The active product's resolved options arm (council #2). When
            provided, the CBOE feed uses it directly instead of resolving through
            the active-instrument singleton.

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
    elif selected_provider == "cboe":
        return _create_cboe_feed(config, options_spec=options_spec)
    else:
        raise OptionsProviderError(
            f"Unknown options provider: {selected_provider}. "
            f"Valid options: 'oic', 'rithmic', 'cboe'"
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


def _create_cboe_feed(
    config: "OptionsConfig | None" = None, options_spec=None
) -> BaseOptionsFeed:
    """Create the CBOE index-options analytics feed for the active product (WP7b).

    The active product's ``options`` arm must be a ``CboeIndexOptionsSpec`` (ES/NQ
    via WP8). Endpoint base URL + optional auth are read from ``CBOE_BASE_URL`` /
    ``CBOE_API_KEY`` — no live endpoint is ever baked in (OD-5); an unset base URL
    boots the feed in a degraded no-data state rather than guessing a host. The
    own-futures price source for basis translation is injected by main.py after
    construction via ``set_futures_price_source``.
    """
    from ...products import CboeIndexOptionsSpec, get_active_product
    from .cboe_feed import CboeOptionsFeed

    if config is None:
        from ...config import load_options_config

        config = load_options_config()

    spec = options_spec if options_spec is not None else get_active_product().options
    if not isinstance(spec, CboeIndexOptionsSpec):
        raise OptionsProviderError(
            "provider=cboe requires the active product's options spec to be a "
            f"CboeIndexOptionsSpec; got {type(spec).__name__}"
        )

    base_url = _first_non_empty(os.getenv("CBOE_BASE_URL", ""))
    api_key = _first_non_empty(os.getenv("CBOE_API_KEY", ""))

    try:
        feed = CboeOptionsFeed(
            spec=spec,
            base_url=base_url,
            api_key=api_key,
            poll_interval_minutes=spec.poll_minutes,
            spot_stale_seconds=config.spot_stale_seconds,
        )
        logger.info(
            "CboeOptionsFeed created: ticker=%s rth_only=%s endpoint=%s",
            spec.underlying_symbol,
            spec.rth_only,
            "configured" if base_url else "UNSET (degraded)",
        )
        return feed
    except Exception as e:
        raise OptionsProviderError(f"Failed to create CBOE feed: {e}") from e


def create_uoa_tap_feed(
    *,
    uoa_source,
    contract_multiplier: int,
    spot_stale_seconds: float,
    nats_url: str | None = None,
    strike_band_dollars: float | None = None,
    max_days_to_expiry: int | None = None,
    weekly_max_days_to_expiry: int | None = None,
    spot_fallback: float | None = None,
    calendar=None,
    market_hours=None,
):
    """Build the engine-less CME options-on-futures UOA tap feed (§5.7 slice ii).

    A SECOND ``NatsOptionsFeed``, distinct from the analytics feed, that taps CME
    ES/NQ options TRADE prints for the shared ``UOADetector``. Every GC-hardwired
    ``RithmicOptionsConfig`` default factory (underlying / exchange / expiry
    wall-time / strike intervals / product roots) is OVERRIDDEN with explicit
    values from ``uoa_source`` so the tap never inherits GC symbology. The feed
    carries the spec symbology (``parse``) + the product contract multiplier
    (premium math). It is NEVER handed to ``OptionsEngine`` — trade-tap only.

    The ``options_policy`` trio (``strike_band_dollars`` /
    ``max_days_to_expiry`` / ``weekly_max_days_to_expiry``) is threaded from the
    active product's analysis template (council #3): without it the discovery
    filter kept GC's 200/75/14 band instead of NQ's 1200/45/14. ``None`` leaves
    the GC dataclass default in place.

    ``calendar`` / ``market_hours`` (council B1c/B1d): the ACTIVE product's
    contract calendar + market hours, threaded into the feed so discovery seed
    codes, settlement resolution, the discovery-retry gate and FeedStatus are
    product-true. ``calendar`` also pins the discovery-fallback contract
    (``RITHMIC_OPTIONS_UNDERLYING_CONTRACT`` alias, init beats env) to the
    product front month so a provider failure can never resolve a GOLD
    contract. ``None`` (bare/test construction) keeps the GC defaults —
    byte-identical.
    """
    from .config import RithmicOptionsConfig
    from .nats_options_feed import NatsOptionsFeed

    # Explicit kwargs override the GC-hardwired default factories. The two
    # expiry-wall-time fields carry a ``validation_alias`` (RITHMIC_EXPIRY_*), so
    # pydantic-settings only accepts them under the alias name; the rest bind by
    # field name and win over env.
    config_kwargs = {
        "underlying": uoa_source.underlying,
        "exchange": uoa_source.exchange,
        "strike_interval_near": uoa_source.strike_interval_near,
        "strike_interval_far": uoa_source.strike_interval_far,
        "option_products": list(uoa_source.monthly_roots),
        "weekly_option_products": list(uoa_source.weekly_roots),
        "spot_stale_seconds": spot_stale_seconds,
        "RITHMIC_EXPIRY_LOCAL_TIME": uoa_source.expiry_local_time,
        "RITHMIC_EXPIRY_TIMEZONE": uoa_source.expiry_timezone,
    }
    if strike_band_dollars is not None:
        config_kwargs["strike_band_dollars"] = strike_band_dollars
    if max_days_to_expiry is not None:
        config_kwargs["max_days_to_expiry"] = max_days_to_expiry
    if weekly_max_days_to_expiry is not None:
        config_kwargs["weekly_max_days_to_expiry"] = weekly_max_days_to_expiry
    if calendar is not None:
        # B1c: bind the discovery-fallback contract to the ACTIVE product's
        # front month under the field's validation_alias (init kwargs beat
        # env), so ``_resolve_underlying_contract``'s provider-failure fallback
        # can never resolve a GOLD contract.
        config_kwargs["RITHMIC_OPTIONS_UNDERLYING_CONTRACT"] = calendar.get_front_month(
            date.today()
        ).symbol
    tap_config = RithmicOptionsConfig(**config_kwargs)
    resolved_url = nats_url or os.getenv("NATS_URL", "").strip() or "nats://nats:4222"
    return NatsOptionsFeed(
        config=tap_config,
        nats_url=resolved_url,
        symbology=uoa_source.symbology,
        contract_multiplier=contract_multiplier,
        spot_fallback=spot_fallback,
        calendar=calendar,
        market_hours=market_hours,
    )


def get_available_providers() -> list[str]:
    """Return list of available options providers."""
    return ["oic", "rithmic", "cboe"]


def validate_provider(provider: str) -> bool:
    """Check if a provider name is valid."""
    return provider.lower() in get_available_providers()
