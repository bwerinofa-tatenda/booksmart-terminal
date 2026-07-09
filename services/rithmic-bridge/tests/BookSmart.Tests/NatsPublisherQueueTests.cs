using BookSmart.Metrics;
using BookSmart.Models;
using BookSmart.Nats;
using Xunit;

namespace BookSmart.Tests;

/// <summary>
/// Tests for the bounded NATS tick queue: overflow drops (and counts) beyond the
/// capacity, and FIFO order is preserved for enqueued ticks. The publisher is never
/// connected, so nothing drains — the queue fills to capacity deterministically.
/// </summary>
public sealed class NatsPublisherQueueTests
{
    private static NormalizedTick Tick(string symbol) => new()
    {
        Type = TickType.Trade,
        Symbol = symbol,
        Exchange = "COMEX",
        TradePrice = 1.0,
        TradeSize = 1,
    };

    [Fact]
    public void EnqueueTick_OverCapacity_DropsAndCounts()
    {
        var metrics = new BridgeMetrics();
        var publisher = new NatsPublisher("nats://fake:4222", metrics);

        const int capacity = 10_000;
        const int overflow = 50;
        for (var i = 0; i < capacity + overflow; i++)
            publisher.EnqueueTick($"rithmic.trade.s{i}.COMEX", Tick($"S{i}"));

        Assert.Equal(overflow, metrics.NatsDroppedTicks);
    }

    [Fact]
    public void EnqueueTick_PreservesFifoOrder()
    {
        var metrics = new BridgeMetrics();
        var publisher = new NatsPublisher("nats://fake:4222", metrics);

        publisher.EnqueueTick("s.A", Tick("A"));
        publisher.EnqueueTick("s.B", Tick("B"));
        publisher.EnqueueTick("s.C", Tick("C"));

        Assert.True(publisher.TryReadTick(out var a));
        Assert.Equal("s.A", a.Subject);
        Assert.True(publisher.TryReadTick(out var b));
        Assert.Equal("s.B", b.Subject);
        Assert.True(publisher.TryReadTick(out var c));
        Assert.Equal("s.C", c.Subject);
        Assert.False(publisher.TryReadTick(out _));
        Assert.Equal(0, metrics.NatsDroppedTicks);
    }
}
