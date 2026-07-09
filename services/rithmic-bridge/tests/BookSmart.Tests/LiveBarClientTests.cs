using System.Net.WebSockets;
using System.Reflection;
using BookSmart.Configuration;
using BookSmart.Metrics;
using BookSmart.Nats;
using BookSmart.Rithmic;
using Rti;
using Xunit;

namespace BookSmart.Tests;

/// <summary>
/// Tests for LiveBarClient: 200 SUBSCRIBE/UNSUBSCRIBE encoding, roll semantics,
/// resubscribe-after-reconnect, TimeBar→HistoricalBar mapping, and the
/// frame-received metric. The client is driven through a capturing sendFrame (the
/// same seam SubscriptionManagerTests use) so the exact wire bytes are decoded.
/// </summary>
public sealed class LiveBarClientTests
{
    private readonly List<byte[]> _sentFrames = new();
    private readonly BridgeMetrics _metrics = new();
    private readonly LiveBarClient _client;

    public LiveBarClientTests()
    {
        // A publisher that is never connected: PublishLiveBarAsync no-ops cleanly
        // (its _nats is null) so HandleTimeBar can be exercised without a socket.
        var publisher = new NatsPublisher("nats://localhost:4222", _metrics);

        _client = new LiveBarClient(
            new RithmicConfig(), publisher, _metrics,
            (payload, _) =>
            {
                _sentFrames.Add(payload);
                return Task.CompletedTask;
            });
    }

    // ── 200 RequestTimeBarUpdate encoding ─────────────────────────────────

    [Fact]
    public void OnSubscribe_EncodesTemplate200Subscribe()
    {
        _client.OnSubscribe("GCM6", "COMEX");

        var sub = Assert.Single(_sentFrames);
        var req = RequestTimeBarUpdate.Parser.ParseFrom(sub);

        Assert.Equal(200, req.TemplateId);
        Assert.Equal(RequestTimeBarUpdate.Types.Request.Subscribe, req.Request);
        Assert.Equal(RequestTimeBarUpdate.Types.BarType.MinuteBar, req.BarType);
        Assert.Equal(1, req.BarTypePeriod);
        Assert.Equal("GCM6", req.Symbol);
        Assert.Equal("COMEX", req.Exchange);
        Assert.Equal(1, _client.LiveBarSubscriptionCount);
    }

    [Fact]
    public void OnUnsubscribe_EncodesUnsubscribe()
    {
        _client.OnSubscribe("GCM6", "COMEX");
        _sentFrames.Clear();

        _client.OnUnsubscribe("GCM6", "COMEX");

        var unsub = Assert.Single(_sentFrames);
        var req = RequestTimeBarUpdate.Parser.ParseFrom(unsub);
        Assert.Equal(200, req.TemplateId);
        Assert.Equal(RequestTimeBarUpdate.Types.Request.Unsubscribe, req.Request);
        Assert.Equal("GCM6", req.Symbol);
        Assert.Equal(0, _client.LiveBarSubscriptionCount);
    }

    [Fact]
    public void OnRoll_SendsUnsubOldThenSubNew_AndTracksOnlyNew()
    {
        _client.OnSubscribe("GCM6", "COMEX");
        _sentFrames.Clear();

        _client.OnRoll("GCM6", "GCQ6", "COMEX");

        Assert.Equal(2, _sentFrames.Count);

        var unsub = RequestTimeBarUpdate.Parser.ParseFrom(_sentFrames[0]);
        Assert.Equal(RequestTimeBarUpdate.Types.Request.Unsubscribe, unsub.Request);
        Assert.Equal("GCM6", unsub.Symbol);

        var sub = RequestTimeBarUpdate.Parser.ParseFrom(_sentFrames[1]);
        Assert.Equal(RequestTimeBarUpdate.Types.Request.Subscribe, sub.Request);
        Assert.Equal("GCQ6", sub.Symbol);

        Assert.Equal(1, _client.LiveBarSubscriptionCount);
    }

    [Fact]
    public async Task ResubscribeAll_SendsOneSubscribePerTrackedSymbol()
    {
        _client.OnSubscribe("GCM6", "COMEX");
        _client.OnSubscribe("GCQ6", "COMEX");
        _sentFrames.Clear();

        await _client.ResubscribeAllAsync(CancellationToken.None);

        Assert.Equal(2, _sentFrames.Count);

        var symbols = _sentFrames
            .Select(f => RequestTimeBarUpdate.Parser.ParseFrom(f))
            .Select(r =>
            {
                Assert.Equal(RequestTimeBarUpdate.Types.Request.Subscribe, r.Request);
                return r.Symbol;
            })
            .ToHashSet();

        Assert.Contains("GCM6", symbols);
        Assert.Contains("GCQ6", symbols);
    }

    // ── TimeBar → HistoricalBar mapping ───────────────────────────────────

    [Fact]
    public void MapBar_MapsTimeBarToHistoricalBar()
    {
        var bar = new TimeBar
        {
            TemplateId = 250,
            Symbol = "GCM6",
            Exchange = "COMEX",
            Marker = 1717500000,
            OpenPrice = 2350.1,
            HighPrice = 2351.0,
            LowPrice = 2349.5,
            ClosePrice = 2350.7,
            Volume = 120,
            BidVolume = 50,
            AskVolume = 70,
            NumTrades = 33,
        };

        var hb = LiveBarClient.MapBar(bar);

        Assert.Equal("live", hb.RequestId);
        Assert.Equal("GCM6", hb.Symbol);
        Assert.Equal("COMEX", hb.Exchange);
        Assert.Equal(1717500000, hb.Ssboe);
        Assert.Equal(0, hb.Usecs);
        Assert.Equal(2350.1, hb.OpenPrice);
        Assert.Equal(2351.0, hb.HighPrice);
        Assert.Equal(2349.5, hb.LowPrice);
        Assert.Equal(2350.7, hb.ClosePrice);
        Assert.Equal(120UL, hb.Volume);
        Assert.Equal(50UL, hb.BidVolume);
        Assert.Equal(70UL, hb.AskVolume);
        Assert.Equal(33UL, hb.NumTrades);
    }

    [Fact]
    public void MapBar_MissingFields_DefaultToZero()
    {
        var bar = new TimeBar { TemplateId = 250 };

        var hb = LiveBarClient.MapBar(bar);

        Assert.Equal("live", hb.RequestId);
        Assert.Equal(string.Empty, hb.Symbol);
        Assert.Equal(string.Empty, hb.Exchange);
        Assert.Equal(0, hb.Ssboe);
        Assert.Equal(0.0, hb.OpenPrice);
        Assert.Equal(0.0, hb.HighPrice);
        Assert.Equal(0.0, hb.LowPrice);
        Assert.Equal(0.0, hb.ClosePrice);
        Assert.Equal(0UL, hb.Volume);
        Assert.Equal(0UL, hb.BidVolume);
        Assert.Equal(0UL, hb.AskVolume);
        Assert.Equal(0UL, hb.NumTrades);
    }

    [Fact]
    public void MapBar_MarkerNearInt32Max_WidensToLongUnchanged()
    {
        // A marker close to int32.MaxValue (still positive) must survive the
        // int32 -> long widening verbatim (Ssboe carries the marker as-is).
        const int marker = 2147483000;
        var bar = new TimeBar
        {
            TemplateId = 250,
            Symbol = "GCM6",
            Exchange = "COMEX",
            Marker = marker,
            ClosePrice = 1,
        };

        var hb = LiveBarClient.MapBar(bar);

        Assert.Equal(2147483000L, hb.Ssboe);
        Assert.Equal((long)marker, hb.Ssboe);
    }

    // ── Identity guard: empty symbol/exchange frames are dropped ──────────

    [Fact]
    public async Task HandleTimeBar_EmptySymbol_SkipsPublishAndDoesNotCount()
    {
        // No Symbol/Exchange => invalid NATS subject. Frame must be skipped:
        // not published and not counted (LiveBarFramesReceived stays 0).
        await _client.HandleTimeBar(new TimeBar { TemplateId = 250, Marker = 1, ClosePrice = 1 });

        Assert.Equal(0, _metrics.LiveBarFramesReceived);
    }

    [Fact]
    public async Task HandleTimeBar_EmptyExchange_SkipsPublishAndDoesNotCount()
    {
        await _client.HandleTimeBar(new TimeBar
        {
            TemplateId = 250,
            Symbol = "GCM6",
            Marker = 1,
            ClosePrice = 1,
        });

        Assert.Equal(0, _metrics.LiveBarFramesReceived);
    }

    // ── Background send: a faulted send is observed, never thrown ──────────

    [Fact]
    public async Task OnSubscribe_FaultedSend_DoesNotThrowUnobserved()
    {
        var publisher = new NatsPublisher("nats://localhost:4222", _metrics);
        var client = new LiveBarClient(
            new RithmicConfig(), publisher, _metrics,
            (_, _) => Task.FromException(new InvalidOperationException("boom")));

        // SendInBackground attaches a logging continuation; a faulted send must
        // not surface as an unobserved task exception.
        client.OnSubscribe("GCM6", "COMEX");

        // Give the continuation a turn to run and observe the fault.
        await Task.Delay(50);

        Assert.Equal(1, client.LiveBarSubscriptionCount);
    }

    // ── Liveness watchdog staleness decision (frozen clock) ───────────────

    [Fact]
    public void IsFrameStale_TrueWhenBeyondThreshold()
    {
        var t0 = new DateTime(2026, 7, 4, 12, 0, 0, DateTimeKind.Utc);
        Assert.True(LiveBarClient.IsFrameStale(
            t0.AddSeconds(91), t0, TimeSpan.FromSeconds(90)));
    }

    [Fact]
    public void IsFrameStale_FalseWithinThreshold()
    {
        var t0 = new DateTime(2026, 7, 4, 12, 0, 0, DateTimeKind.Utc);
        Assert.False(LiveBarClient.IsFrameStale(
            t0.AddSeconds(89), t0, TimeSpan.FromSeconds(90)));
    }

    // ── Watchdog aborts the socket on a stale frame (frozen clock) ─────────

    [Fact]
    public void AbortIfFrameStale_StaleFrame_AbortsSocketAndSignalsExit()
    {
        var client = NewWatchdogClient();

        // Give the client a real (unconnected) socket and stamp the last frame ~120s
        // before the frozen "now" — well past the 90s stale threshold.
        var ws = new ClientWebSocket();
        SetPrivate(client, "_ws", ws);
        var now = new DateTime(2026, 7, 4, 12, 0, 0, DateTimeKind.Utc);
        SetPrivate(client, "_lastFrameTicksUtc", now.AddSeconds(-120).Ticks);

        var aborted = client.AbortIfFrameStale(now);

        Assert.True(aborted); // took the abort branch -> heartbeat loop returns
        // A fresh ClientWebSocket has no inner socket, so Abort() tears it down to
        // Closed (from the initial None) — proof the watchdog acted on the socket.
        Assert.Equal(WebSocketState.Closed, ws.State);
    }

    [Fact]
    public void AbortIfFrameStale_FreshFrame_DoesNotAbort()
    {
        var client = NewWatchdogClient();

        var ws = new ClientWebSocket();
        SetPrivate(client, "_ws", ws);
        var now = new DateTime(2026, 7, 4, 12, 0, 0, DateTimeKind.Utc);
        SetPrivate(client, "_lastFrameTicksUtc", now.AddSeconds(-10).Ticks);

        var aborted = client.AbortIfFrameStale(now);

        Assert.False(aborted);
        // The socket is left untouched (still at its initial None state).
        Assert.Equal(WebSocketState.None, ws.State);
    }

    private LiveBarClient NewWatchdogClient() =>
        new(new RithmicConfig(), new NatsPublisher("nats://localhost:4222", _metrics), _metrics,
            (_, _) => Task.CompletedTask);

    private static void SetPrivate(object target, string field, object value) =>
        target.GetType().GetField(field, BindingFlags.NonPublic | BindingFlags.Instance)!
            .SetValue(target, value);

    // ── Metrics increment on frame handled ────────────────────────────────

    [Fact]
    public async Task HandleTimeBar_IncrementsFramesReceived()
    {
        Assert.Equal(0, _metrics.LiveBarFramesReceived);

        await _client.HandleTimeBar(new TimeBar
        {
            TemplateId = 250,
            Symbol = "GCM6",
            Exchange = "COMEX",
            Marker = 1,
            ClosePrice = 1,
        });

        Assert.Equal(1, _metrics.LiveBarFramesReceived);
    }
}
