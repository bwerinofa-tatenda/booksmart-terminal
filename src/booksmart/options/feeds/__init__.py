"""Options feed implementations."""

from .base import BaseOptionsFeed
from .factory import create_options_feed, OptionsProviderError
from .oic_feed import OICOptionsFeed
from .replay_feed import ReplayOptionsFeed

# NatsOptionsFeed requires nats-py + msgpack (optional locally, always in Docker)
try:
    from .nats_options_feed import NatsOptionsFeed
except ImportError:
    NatsOptionsFeed = None  # type: ignore[assignment,misc]

__all__ = [
    "BaseOptionsFeed",
    "NatsOptionsFeed",
    "OICOptionsFeed",
    "ReplayOptionsFeed",
    "create_options_feed",
    "OptionsProviderError",
]
