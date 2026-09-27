"""Hold a signal while the bridge's own feed runs late.

The Python-side tick age measures arrival, so it reads near zero on a late tape
that still arrives. The bridge's stamp measures the data. Plan and pricing:
tasks/feed-age-gate-2026-09-26.md.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from booksmart.feeds.base import BaseFeed

# A6, decided 2026-09-25: priced on 141 September signals (32 held).
BRIDGE_FEED_AGE_LIMIT_SECONDS = 60.0

_KEY = "bridge.feed_age_seconds"


def bridge_feed_age_hold(feed: BaseFeed) -> str | None:
    """The reason to hold a signal on the bridge's feed age, or None to send it.

    Returns:
        ``age=<n>s limit=60s`` over the limit, ``age=unmeasured limit=60s`` when
        the feed carries the key without a value, and None within the limit or
        when the feed has no bridge at all (synthetic and replay).
    """
    status = feed.get_status()
    if _KEY not in status:
        return None
    age = status[_KEY]
    limit = f"limit={BRIDGE_FEED_AGE_LIMIT_SECONDS:.0f}s"
    if age is None:
        return f"age=unmeasured {limit}"
    if age <= BRIDGE_FEED_AGE_LIMIT_SECONDS:
        return None
    return f"age={age:.0f}s {limit}"
