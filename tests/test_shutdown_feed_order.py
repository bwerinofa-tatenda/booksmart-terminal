import json
from datetime import datetime, timezone

from fakes.nats_client import FakeNatsClient

from booksmart import main
from booksmart.feeds.nats_feed import NatsFeed
from booksmart.options.feeds.config import RithmicOptionsConfig
from booksmart.options.feeds.nats_options_feed import NatsOptionsFeed


def _commands(client):
    return [json.loads(p) for s, p in client.published if s == "rithmic.command"]


def _futures_feed_on(client):
    feed = NatsFeed()
    feed._nc = client
    return feed


def _subscribed_options_feed(client, **kwargs):
    options = NatsOptionsFeed(shared_nats_client=client, **kwargs)
    options._subscribed_symbols = {"OGZ6 C4400"}
    options._expiry_by_root = {"OGZ6": datetime(2026, 11, 24, tzinfo=timezone.utc)}
    return options


async def test_shutdown_unsubscribes_option_strikes_before_the_shared_client_drains():
    client = FakeNatsClient()
    options = _subscribed_options_feed(client, config=RithmicOptionsConfig())
    options._bridge_symbol_subs = {"OGZ6 C4400"}

    await main._shutdown_market_feeds(_futures_feed_on(client), None, options, None)

    actions = [c["action"] for c in _commands(client)]
    assert "unsubscribe_options_symbols" in actions, (
        f"GC shutdown left its option strikes on the bridge; commands sent: {actions}"
    )


async def test_shutdown_unsubscribes_the_uoa_tap_chain():
    client = FakeNatsClient()
    tap = _subscribed_options_feed(
        client, config=RithmicOptionsConfig(exchange="CME"), trade_only=True
    )

    await main._shutdown_market_feeds(_futures_feed_on(client), None, None, tap)

    chain_drops = [
        c for c in _commands(client) if c["action"] == "unsubscribe_options_underlying"
    ]
    assert [c["exchange"] for c in chain_drops] == ["CME"], (
        f"ES/NQ shutdown left the UOA tap's chain on the bridge; sent: {_commands(client)}"
    )
