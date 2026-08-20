using System.Reflection;
using BookSmart.Configuration;
using BookSmart.Metrics;
using BookSmart.Models;
using BookSmart.Nats;
using BookSmart.Rithmic;
using MessagePack;
using Xunit;

namespace BookSmart.Tests;

/// <summary>
/// ConnectionGeneration is the wire mechanism for the consumer's fifth unseed
/// trigger: a book seeded on one Rithmic session must not keep being applied to
/// ticks from the next one, because the gap between them is exactly what it
/// cannot see. Two properties carry that, and they fail in different places, so
/// they are asserted apart. The number has to advance once per authenticated
/// session, and the current number has to reach the WIRE on every tick, which is
/// why these decode the published bytes instead of reading the object back.
///
/// The number resetting to 1 when the process restarts is not a hole here. That
/// case belongs to the consumer's separate bridge-restart trigger; this one is
/// for a reconnect inside one process, which is the case the restart trigger
/// cannot see.
/// </summary>
public sealed class ConnectionGenerationTests
{
    private static MethodInfo BeginSession =>
        typeof(RithmicConnection).GetMethod(
            "BeginSessionAsync", BindingFlags.NonPublic | BindingFlags.Instance)
        ?? throw new MissingMethodException(nameof(RithmicConnection), "BeginSessionAsync");

    private static RithmicConnection NewConnection(BridgeMetrics metrics) =>
        new(new RithmicConfig(), new GatewaySelector(new[] { "gw" }), metrics);

    /// <summary>
    /// Open a session the way RunAsync does after a successful login. There is no
    /// socket, so every frame the session would send is dropped by SendFrameAsync
    /// and only the local bookkeeping happens, which is all these tests read.
    /// </summary>
    private static Task BeginSessionAsync(RithmicConnection connection) =>
        (Task)BeginSession.Invoke(connection, new object[] { CancellationToken.None })!;

    private static NormalizedTick Mbp() => new()
    {
        Type = TickType.Mbp,
        Symbol = "GCM6",
        Exchange = "COMEX",
        MbpBidPrices = new[] { 4489.3 },
        MbpBidSizes = new[] { 7 },
    };

    /// <summary>
    /// Read the tick back the way the consumer does, off the bytes the publisher
    /// queued. Asserting on the NormalizedTick instance instead would pass on a
    /// field that is set and never serialised.
    /// </summary>
    private static NormalizedTick DrainOne(NatsPublisher publisher)
    {
        Assert.True(publisher.TryReadTick(out var item));
        return MessagePackSerializer.Deserialize<NormalizedTick>(item.Payload);
    }

    [Fact]
    public async Task BeginSession_AdvancesTheGeneration()
    {
        var metrics = new BridgeMetrics();
        var connection = NewConnection(metrics);

        await BeginSessionAsync(connection);
        Assert.Equal(1u, metrics.ConnectionGeneration);

        await BeginSessionAsync(connection);
        Assert.Equal(2u, metrics.ConnectionGeneration);
    }

    [Fact]
    public async Task PublishedMbpTick_CarriesTheGenerationOnTheWire()
    {
        var metrics = new BridgeMetrics();
        var connection = NewConnection(metrics);
        var publisher = new NatsPublisher("nats://fake:4222", metrics);

        await BeginSessionAsync(connection);
        publisher.PublishMbp(Mbp());

        // Non-zero is the property the deploy check reads. A field wired to a
        // counter that never moves decodes as 0 and looks like "no reconnects
        // have happened", which is indistinguishable from working.
        Assert.Equal(1u, DrainOne(publisher).ConnectionGeneration);
    }

    [Fact]
    public async Task TicksAcrossAReconnect_CarryDifferentGenerations()
    {
        var metrics = new BridgeMetrics();
        var connection = NewConnection(metrics);
        var publisher = new NatsPublisher("nats://fake:4222", metrics);

        await BeginSessionAsync(connection);
        publisher.PublishMbp(Mbp());
        await BeginSessionAsync(connection);
        publisher.PublishMbp(Mbp());

        var before = DrainOne(publisher).ConnectionGeneration;
        var after = DrainOne(publisher).ConnectionGeneration;

        // Strictly greater, not merely different: the consumer's rule is that a
        // LATER generation unseeds, so a value that changed without advancing
        // would satisfy an inequality and still never fire the trigger.
        Assert.True(after > before, $"expected the second session to be later, got {before} then {after}");
    }

    [Fact]
    public void EveryPublishPath_StampsTheGeneration()
    {
        var metrics = new BridgeMetrics();
        var publisher = new NatsPublisher("nats://fake:4222", metrics);
        metrics.IncrementConnectionGeneration();

        // Trade and BBO are stamped for the same reason MBP is: the consumer
        // holds session-scoped state off more than the book, and a per-path stamp
        // is the thing that rots when a fifth path is added later.
        publisher.PublishTrade(new NormalizedTick
        {
            Type = TickType.Trade, Symbol = "GCM6", Exchange = "COMEX",
            TradePrice = 4489.3, TradeSize = 1,
        });
        publisher.PublishBbo(new NormalizedTick
        {
            Type = TickType.Bbo, Symbol = "GCM6", Exchange = "COMEX",
            BidPrice = 4489.2, AskPrice = 4489.4,
        });
        publisher.PublishMbp(Mbp());

        Assert.Equal(1u, DrainOne(publisher).ConnectionGeneration);
        Assert.Equal(1u, DrainOne(publisher).ConnectionGeneration);
        Assert.Equal(1u, DrainOne(publisher).ConnectionGeneration);
    }
}
