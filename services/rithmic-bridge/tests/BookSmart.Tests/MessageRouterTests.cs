using Google.Protobuf;
using BookSmart.Models;
using BookSmart.Nats;
using BookSmart.Rithmic;
using Rti;
using Xunit;

namespace BookSmart.Tests;

/// <summary>
/// Tests for MessageRouter: template_id dispatch, NormalizedTick output,
/// counter increments, event firing.
/// </summary>
public sealed class MessageRouterTests
{
    private readonly List<byte[]> _sentFrames = new();
    private readonly HeartbeatManager _heartbeat;
    private readonly SubscriptionManager _subscriptions;
    private readonly FrontMonthResolver _frontMonth;
    private readonly MessageRouter _router;

    public MessageRouterTests()
    {
        _heartbeat = new HeartbeatManager((payload, ct) =>
        {
            _sentFrames.Add(payload);
            return Task.CompletedTask;
        });
        _subscriptions = new SubscriptionManager((payload, ct) => Task.CompletedTask);
        _frontMonth = new FrontMonthResolver((payload, ct) => Task.CompletedTask);
        _router = new MessageRouter(_heartbeat, _subscriptions, _frontMonth);
    }

    // ── Trade (template_id=150) ───────────────────────────────────────────

    [Fact]
    public void Route_Trade_DoesNotThrow()
    {
        var trade = new LastTrade
        {
            TemplateId = 150,
            Symbol = "GCM6",
            Exchange = "COMEX",
            TradePrice = 3050.50,
            TradeSize = 5,
            Aggressor = LastTrade.Types.TransactionType.Buy,
        };

        // Should route without throwing
        _router.Route(150, trade.ToByteArray());
    }

    // ── BBO (template_id=151) ─────────────────────────────────────────────

    [Fact]
    public void Route_Bbo_DoesNotThrow()
    {
        var bbo = new BestBidOffer
        {
            TemplateId = 151,
            Symbol = "GCM6",
            Exchange = "COMEX",
            BidPrice = 3050.00,
            BidSize = 10,
            AskPrice = 3050.50,
            AskSize = 8,
        };

        _router.Route(151, bbo.ToByteArray());
    }

    // ── MBO (template_id=160) ─────────────────────────────────────────────

    [Fact]
    public void Route_Mbo_DoesNotThrow()
    {
        var mbo = new DepthByOrder
        {
            TemplateId = 160,
            Symbol = "GCM6",
            Exchange = "COMEX",
        };
        mbo.ExchangeOrderId.Add("ORD123");
        mbo.DepthPrice.Add(3050.0);
        mbo.DepthSize.Add(10);
        mbo.TransactionType.Add(DepthByOrder.Types.TransactionType.Buy);

        _router.Route(160, mbo.ToByteArray());
    }

    // ── MBO batch: every element published in order (template_id=160) ─────

    [Fact]
    public void Route_Mbo_ThreeElements_PublishesEachInOrder()
    {
        var metrics = new BookSmart.Metrics.BridgeMetrics();
        var publisher = new NatsPublisher("nats://fake:4222", metrics);
        _router.SetPublisher(publisher);

        var mbo = new DepthByOrder
        {
            TemplateId = 160,
            Symbol = "GCM6",
            Exchange = "COMEX",
            SequenceNumber = 99,
        };
        mbo.ExchangeOrderId.Add(new[] { "O1", "O2", "O3" });
        mbo.DepthPrice.Add(new[] { 3050.0, 3051.0, 3052.0 });
        mbo.DepthSize.Add(new[] { 10, 20, 30 });
        mbo.TransactionType.Add(new[]
        {
            DepthByOrder.Types.TransactionType.Buy,
            DepthByOrder.Types.TransactionType.Sell,
            DepthByOrder.Types.TransactionType.Buy,
        });
        mbo.UpdateType.Add(new[]
        {
            DepthByOrder.Types.UpdateType.New,
            DepthByOrder.Types.UpdateType.Change,
            DepthByOrder.Types.UpdateType.Delete,
        });

        _router.Route(160, mbo.ToByteArray());

        var ticks = new List<NormalizedTick>();
        while (publisher.TryReadTick(out var item))
            ticks.Add(MessagePack.MessagePackSerializer.Deserialize<NormalizedTick>(item.Payload));

        Assert.Equal(3, ticks.Count);
        Assert.Equal(new[] { "O1", "O2", "O3" }, ticks.Select(t => t.OrderId).ToArray());
        Assert.Equal(new[] { 3050.0, 3051.0, 3052.0 }, ticks.Select(t => t.MboPrice).ToArray());
        Assert.All(ticks, t => Assert.Equal((ulong)99, t.SequenceNumber));
        Assert.Equal(3, metrics.MboCount);
        Assert.Equal(2, metrics.MboBatchedElements); // count - 1
    }

    [Fact]
    public void Route_Mbo_SingleElement_NoBatchMetric()
    {
        var metrics = new BookSmart.Metrics.BridgeMetrics();
        var publisher = new NatsPublisher("nats://fake:4222", metrics);
        _router.SetPublisher(publisher);

        var mbo = new DepthByOrder { TemplateId = 160, Symbol = "GCM6", Exchange = "COMEX" };
        mbo.ExchangeOrderId.Add("O1");
        mbo.DepthPrice.Add(3050.0);
        mbo.DepthSize.Add(10);
        mbo.TransactionType.Add(DepthByOrder.Types.TransactionType.Buy);
        mbo.UpdateType.Add(DepthByOrder.Types.UpdateType.New);

        _router.Route(160, mbo.ToByteArray());

        Assert.Equal(1, metrics.MboCount);
        Assert.Equal(0, metrics.MboBatchedElements);
    }

    // ── MBP (template_id=156) ─────────────────────────────────────────────

    [Fact]
    public void Route_Mbp_DoesNotThrow()
    {
        var mbp = new OrderBook
        {
            TemplateId = 156,
            Symbol = "GCM6",
            Exchange = "COMEX",
        };
        mbp.BidPrice.Add(3050.0);
        mbp.BidSize.Add(10);
        mbp.AskPrice.Add(3050.5);
        mbp.AskSize.Add(8);

        _router.Route(156, mbp.ToByteArray());
    }

    // ── Symbol search response (template_id=110) ──────────────────────────

    [Fact]
    public void Route_SearchSymbols_DoesNotThrow()
    {
        var resp = new ResponseSearchSymbols
        {
            TemplateId = 110,
            Symbol = "OGQ6 C2650",
            Exchange = "COMEX",
            ExpirationDate = "20260728",
            InstrumentType = "FUTURE_OPTION",
        };
        resp.UserMsg.Add("search-1");

        _router.Route(110, resp.ToByteArray());
    }

    // ── Market-data-by-underlying ack (template_id=106) ───────────────────

    [Fact]
    public void Route_MarketDataByUnderlyingResponse_DoesNotThrow()
    {
        var resp = new ResponseMarketDataUpdateByUnderlying
        {
            TemplateId = 106,
            UnderlyingSymbol = "GCQ6",
            Exchange = "COMEX",
            ExpirationDate = "20260728",
        };
        resp.RpCode.Add("0");

        _router.Route(106, resp.ToByteArray());
    }

    // ── Open interest carrier (template_id=158) ───────────────────────────

    [Fact]
    public void Route_OpenInterest_WithPublisher_ExercisesBboPath_DoesNotThrow()
    {
        // With a publisher set, HandleOpenInterest runs past the publisher==null
        // guard and builds the OI-carrying Bbo tick, then routes it through
        // PublishBbo (which sends to rithmic.options.bbo.* for OG symbols).
        var metrics = new BookSmart.Metrics.BridgeMetrics();
        var publisher = new NatsPublisher("nats://fake:4222", metrics);
        _router.SetPublisher(publisher);

        var oi = new OptionOpenInterest
        {
            TemplateId = 158,
            Symbol = "OGQ6 C2650",
            Exchange = "COMEX",
            OpenInterest = 1234,
        };

        _router.Route(158, oi.ToByteArray());
    }

    [Fact]
    public void OpenInterest_OptionSymbol_RoutesToOptionsBboSubject()
    {
        // The OI carrier is published as a BBO-typed tick, so its subject is the
        // options BBO subject for OG symbols.
        Assert.Equal(
            "rithmic.options.bbo.OGQ6_C2650.COMEX",
            NatsPublisher.BboSubject("OGQ6 C2650", "COMEX"));
    }

    // ── Deleted discovery templates 103/104 now fall through ──────────────

    [Fact]
    public void Route_Template103_FallsToUnknownPath_DoesNotThrow()
    {
        // 103/104 are no longer handled; a garbage payload must not throw — it
        // simply hits the unknown-template (or decode_error) path.
        _router.Route(103, new byte[] { 0x00 });
    }

    [Fact]
    public void Route_Template104_FallsToUnknownPath_DoesNotThrow()
    {
        _router.Route(104, new byte[] { 0x00 });
    }

    // ── Heartbeat routing (template_id=18/19) ─────────────────────────────

    [Fact]
    public void Route_ServerHeartbeat_ForwardsToHeartbeatManager()
    {
        var request = new RequestHeartbeat
        {
            TemplateId = 18,
            Ssboe = 1744000000,
            Usecs = 0,
        };

        _router.Route(18, request.ToByteArray());

        // HeartbeatManager should have sent a response
        Assert.Single(_sentFrames);
        Assert.Equal(1, _heartbeat.HeartbeatCount);
    }

    [Fact]
    public void Route_HeartbeatResponse_ForwardsToHeartbeatManager()
    {
        var response = new ResponseHeartbeat
        {
            TemplateId = 19,
        };

        _router.Route(19, response.ToByteArray());

        Assert.Equal(1, _heartbeat.HeartbeatCount);
    }

    // ── Reject (template_id=75) ───────────────────────────────────────────

    [Fact]
    public void Route_Reject_LogsAndDoesNotThrow()
    {
        var reject = new Reject { TemplateId = 75 };
        reject.RpCode.Add("11");
        reject.UserMsg.Add("parse error");

        // Should log the reject and not throw
        _router.Route(75, reject.ToByteArray());
    }

    // ── ForcedLogout (template_id=77) ─────────────────────────────────────

    [Fact]
    public void Route_ForcedLogout_FiresOnForcedLogoutEvent()
    {
        bool logoutFired = false;
        _router.OnForcedLogout += () => logoutFired = true;

        // ForcedLogout is a simple message — build minimal protobuf
        // template_id=77 is the identifier
        var msg = new ForcedLogout { TemplateId = 77 };
        _router.Route(77, msg.ToByteArray());

        Assert.True(logoutFired);
    }

    // ── Market-data subscribe response (template_id=101) ──────────────────
    //
    // rp_code 14 is the plant refusing the request itself on a socket that had
    // connected, authenticated and stayed up. It is the shape of the 2026-08-19
    // outage, and the router only logged a warning for it.

    private static ResponseMarketDataUpdate SubscribeResponse(string rpCode)
    {
        var resp = new ResponseMarketDataUpdate { TemplateId = 101 };
        resp.RpCode.Add(rpCode);
        resp.UserMsg.Add("sub-1");
        return resp;
    }

    [Fact]
    public void Route_MarketDataResponse_RpCode14_FiresOnGatewayUnusable()
    {
        string? reason = null;
        _router.OnGatewayUnusable += r => reason = r;

        _router.Route(101, SubscribeResponse("14").ToByteArray());

        Assert.NotNull(reason);
        Assert.Contains("14", reason);
    }

    [Fact]
    public void Route_MarketDataResponse_Success_DoesNotFireOnGatewayUnusable()
    {
        var fired = false;
        _router.OnGatewayUnusable += _ => fired = true;

        _router.Route(101, SubscribeResponse("0").ToByteArray());

        Assert.False(fired);
    }

    [Fact]
    public void Route_MarketDataResponse_SuccessAlongsideRefusal_DoesNotFireOnGatewayUnusable()
    {
        // rp_code is a repeated field, so success and a refusal can arrive in the
        // same response. Success wins, which is the convention this codebase
        // already runs on: IsSuccess_TrueWhenSuccessElementPresentAmongOthers
        // pins the same reading one layer down. A gateway that just subscribed
        // something is serving market data, whatever else it also said.
        var fired = false;
        _router.OnGatewayUnusable += _ => fired = true;

        var resp = new ResponseMarketDataUpdate { TemplateId = 101 };
        resp.RpCode.Add("0");
        resp.RpCode.Add("14");

        _router.Route(101, resp.ToByteArray());

        Assert.False(fired);
    }

    [Fact]
    public void Route_MarketDataResponse_SymbolRejection_DoesNotFireOnGatewayUnusable()
    {
        // A symbol-level rejection is about the request, not the gateway. D297
        // closed correcting the subscription state here because the proto carries
        // no symbol and no exchange, so the rp_code is the only discriminator
        // available, and condemning a gateway for one bad contract would be a
        // worse failure than the outage the mechanism exists for.
        var fired = false;
        _router.OnGatewayUnusable += _ => fired = true;

        _router.Route(101, SubscribeResponse("1006").ToByteArray());

        Assert.False(fired);
    }

    // ── Unknown template_id ───────────────────────────────────────────────

    [Fact]
    public void Route_UnknownTemplateId_DoesNotThrow()
    {
        // Route an unknown template_id — should just log debug, not crash
        _router.Route(999, new byte[] { 0x00 });
    }

    // ── Invalid protobuf ──────────────────────────────────────────────────

    [Fact]
    public void Route_InvalidProtobuf_DoesNotThrow()
    {
        // Known template_id but garbage payload — should catch InvalidProtocolBufferException
        _router.Route(150, new byte[] { 0xFF, 0xFF, 0xFF });
    }

    // ── NormalizedTick output — no publisher (sealed) ────────────────────

    [Fact]
    public void Route_Trade_WithoutPublisher_DoesNotThrow()
    {
        // No publisher set — should route without crash
        var trade = new LastTrade
        {
            TemplateId = 150,
            Symbol = "GCM6",
            Exchange = "COMEX",
            TradePrice = 3050.50,
            TradeSize = 5,
        };

        _router.Route(150, trade.ToByteArray());
    }

    [Fact]
    public void Route_AllTypes_WithoutPublisher_DoesNotThrow()
    {
        var trade = new LastTrade { TemplateId = 150, Symbol = "GCM6", Exchange = "COMEX" };
        var bbo = new BestBidOffer { TemplateId = 151, Symbol = "GCM6", Exchange = "COMEX" };
        var mbp = new OrderBook { TemplateId = 156, Symbol = "GCM6", Exchange = "COMEX" };
        var mbo = new DepthByOrder { TemplateId = 160, Symbol = "GCM6", Exchange = "COMEX" };

        _router.Route(150, trade.ToByteArray());
        _router.Route(150, trade.ToByteArray());
        _router.Route(151, bbo.ToByteArray());
        _router.Route(156, mbp.ToByteArray());
        _router.Route(160, mbo.ToByteArray());
        _router.Route(160, mbo.ToByteArray());
        _router.Route(160, mbo.ToByteArray());
    }

    [Fact]
    public void SetPublisher_DoesNotThrow()
    {
        // SetPublisher with a real (unconnected) publisher should not crash
        var metrics = new BookSmart.Metrics.BridgeMetrics();
        var publisher = new NatsPublisher("nats://fake:4222", metrics);
        _router.SetPublisher(publisher);
    }

    // ── #151: the trade exits, partitioned ────────────────────────────────
    //
    // Driven through the real Route(150, ...) path with a real NatsPublisher and
    // BridgeMetrics, never by calling the counter methods directly. A control
    // assembled by poking metrics cannot fail when the router stops calling them,
    // which is the whole failure this item exists to make visible.
    //
    // The publisher never connects. EnqueueTick only serializes and writes to a
    // bounded in-process channel, so no NATS server is involved.

    /// <summary>
    /// LAST_TRADE, taken from the generated enum rather than a literal 1, so the
    /// test's notion of the bit and the router's agree by construction instead of
    /// by coincidence. The enum is generated from the vendor's proto, so it is the
    /// contract being tested against, not a surface a mutation could move.
    /// </summary>
    private const uint LastTradeBit = (uint)LastTrade.Types.PresenceBits.LastTrade;

    /// <summary>
    /// Build one LastTrade frame. A field left null is genuinely absent, so
    /// HasTradePrice / HasTradeSize / HasPresenceBits read false; passing 0
    /// sets the field to a non-positive value instead, which is a different
    /// condition and is covered separately below.
    /// </summary>
    private static LastTrade TradeFrame(
        string symbol = "GCM6",
        uint? presenceBits = null,
        double? price = null,
        int? size = null)
    {
        var trade = new LastTrade { TemplateId = 150, Symbol = symbol, Exchange = "COMEX" };
        if (presenceBits.HasValue) trade.PresenceBits = presenceBits.Value;
        if (price.HasValue) trade.TradePrice = price.Value;
        if (size.HasValue) trade.TradeSize = size.Value;
        return trade;
    }

    /// <summary>
    /// One frame for every way HandleTrade can end, 12 in total.
    ///
    /// The price and size arms deliberately carry DIFFERENT counts (2 and 3).
    /// With both at 2 a mutant that swaps the two labels passes every assertion,
    /// which it did until this frame was added.
    /// </summary>
    private static LastTrade[] EveryTradeExit() => new[]
    {
        // Presence field present, LAST_TRADE clear: a statistic update, not a print.
        TradeFrame(presenceBits: 0, price: 3050.5, size: 5),

        // No presence field at all. The vendor never claimed these were prints.
        TradeFrame(),                                           // neither field usable
        TradeFrame(price: 3050.5),                              // partial, price only
        TradeFrame(size: 5),                                    // partial, size only

        // LAST_TRADE set: the vendor said these ARE prints and they were dropped.
        TradeFrame(presenceBits: LastTradeBit, size: 5),                 // price absent
        TradeFrame(presenceBits: LastTradeBit, price: 0, size: 5),       // price non-positive
        TradeFrame(presenceBits: LastTradeBit, price: 3050.5),           // size absent
        TradeFrame(presenceBits: LastTradeBit, price: 3050.5, size: 0),  // size non-positive
        TradeFrame(presenceBits: LastTradeBit, price: 4012.0, size: 0),  // asymmetry, see above
        TradeFrame(presenceBits: LastTradeBit),                          // neither field

        // Published.
        TradeFrame(presenceBits: LastTradeBit, price: 3050.5, size: 5),
        TradeFrame("OGZ6 C4000", LastTradeBit, 12.5, 3),
    };

    private (BookSmart.Metrics.BridgeMetrics Metrics, NatsPublisher Publisher) RouteFramesWithPublisher(
        params LastTrade[] trades)
    {
        var metrics = new BookSmart.Metrics.BridgeMetrics();
        var publisher = new NatsPublisher("nats://fake:4222", metrics);
        _router.SetPublisher(publisher);
        foreach (var trade in trades)
        {
            _router.Route(150, trade.ToByteArray());
        }
        return (metrics, publisher);
    }

    private BookSmart.Metrics.BridgeMetrics RouteFrames(params LastTrade[] trades) =>
        RouteFramesWithPublisher(trades).Metrics;

    [Fact]
    public void Route_Trade_InvalidDropsSplitIntoTheirConstituentConditions()
    {
        var metrics = RouteFrames(EveryTradeExit());

        Assert.Equal(12, metrics.TradeFramesReceived);
        Assert.Equal(1, metrics.TradeDroppedPresence);

        // Correct to drop: nothing here was ever flagged as a print.
        Assert.Equal(1, metrics.TradeDroppedUnflaggedNoData);
        Assert.Equal(2, metrics.TradeDroppedUnflaggedPartial);

        // Loss: flagged as a print, and the bridge could not read it.
        Assert.Equal(2, metrics.TradeDroppedFlaggedNoPrice);
        Assert.Equal(3, metrics.TradeDroppedFlaggedNoSize);
        Assert.Equal(1, metrics.TradeDroppedFlaggedNoData);

        Assert.Equal(1, metrics.TradeCount);
        Assert.Equal(1, metrics.OptionsTradeCount);
    }

    [Fact]
    public void Route_Trade_EveryExitIsAccountedForAgainstFramesReceived()
    {
        // The identity the DDIA sprint asked for. It closes by construction in
        // the source; this pins it so a fourth exit added later cannot go
        // uncounted the way the aliased invalid counter did.
        var metrics = RouteFrames(EveryTradeExit());

        var accounted =
            metrics.TradeDroppedPresence
            + metrics.TradeDroppedUnflaggedNoData
            + metrics.TradeDroppedUnflaggedPartial
            + metrics.TradeDroppedFlaggedNoPrice
            + metrics.TradeDroppedFlaggedNoSize
            + metrics.TradeDroppedFlaggedNoData
            + metrics.TradeCount
            + metrics.OptionsTradeCount;

        Assert.Equal(metrics.TradeFramesReceived, accounted);
    }

    [Fact]
    public void Route_Trade_ValidPrintIsStillPublishedUnchanged()
    {
        // Positive control, built from the same producer as the arms above: a
        // frame Rithmic really sends for a real print must survive the split.
        //
        // It reads the tick back off the publisher's queue rather than trusting
        // TradeCount. An incremented counter only proves a counter moved; the
        // claim being controlled is that the print still reaches NATS carrying
        // the values it arrived with, and only the payload can show that.
        var (metrics, publisher) = RouteFramesWithPublisher(
            TradeFrame(presenceBits: LastTradeBit, price: 3050.5, size: 5));

        Assert.Equal(1, metrics.TradeFramesReceived);
        Assert.Equal(1, metrics.TradeCount);
        Assert.Equal(0, metrics.TradeDroppedPresence);
        Assert.Equal(0, metrics.TradeDroppedFlaggedNoPrice);
        Assert.Equal(0, metrics.TradeDroppedFlaggedNoSize);
        Assert.Equal(0, metrics.TradeDroppedFlaggedNoData);

        var ticks = new List<NormalizedTick>();
        while (publisher.TryReadTick(out var item))
            ticks.Add(MessagePack.MessagePackSerializer.Deserialize<NormalizedTick>(item.Payload));

        var tick = Assert.Single(ticks);
        Assert.Equal(TickType.Trade, tick.Type);
        Assert.Equal("GCM6", tick.Symbol);
        Assert.Equal("COMEX", tick.Exchange);
        Assert.Equal(3050.5, tick.TradePrice);
        Assert.Equal(5, tick.TradeSize);
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void Route_Trade_CarriesTheSnapshotFlagAtKey26(bool isSnapshot)
    {
        // Python reads the flag positionally at index 26 (_K_IS_SNAPSHOT), so the raw
        // array is read as well as the decoded field: a key moved off 26 still
        // round-trips in C# and is lost to every Python consumer.
        var trade = TradeFrame("OGZ6 C4000", LastTradeBit, 12.5, 3);
        if (isSnapshot) trade.IsSnapshot = true;
        var (_, publisher) = RouteFramesWithPublisher(trade);

        Assert.True(publisher.TryReadTick(out var item));
        var tick = MessagePack.MessagePackSerializer.Deserialize<NormalizedTick>(item.Payload);
        Assert.Equal(isSnapshot, tick.IsSnapshot);

        var reader = new MessagePack.MessagePackReader(item.Payload);
        Assert.True(reader.ReadArrayHeader() > 26);
        for (var i = 0; i < 26; i++) reader.Skip();
        Assert.Equal(isSnapshot, reader.ReadBoolean());
    }
}

/// <summary>
/// Tests for NormalizedTick construction — verifies the wire format matches
/// the C# [Key(N)] attributes used by MessagePack serialization.
/// </summary>
public sealed class NormalizedTickTests
{
    [Fact]
    public void Trade_FieldMapping()
    {
        var tick = new NormalizedTick
        {
            Type = TickType.Trade,
            Symbol = "GCM6",
            Exchange = "COMEX",
            Ssboe = 1744000000,
            Usecs = 500000,
            TradePrice = 3050.50,
            TradeSize = 5,
            Aggressor = 1, // BUY
            TradeVolume = 12500,
        };

        Assert.Equal(TickType.Trade, tick.Type);
        Assert.Equal("GCM6", tick.Symbol);
        Assert.Equal("COMEX", tick.Exchange);
        Assert.Equal(1744000000, tick.Ssboe);
        Assert.Equal(500000, tick.Usecs);
        Assert.Equal(3050.50, tick.TradePrice);
        Assert.Equal(5, tick.TradeSize);
        Assert.Equal(1, tick.Aggressor);
        Assert.Equal((ulong)12500, tick.TradeVolume);
    }

    [Fact]
    public void Bbo_FieldMapping()
    {
        var tick = new NormalizedTick
        {
            Type = TickType.Bbo,
            Symbol = "GCM6",
            Exchange = "COMEX",
            BidPrice = 3050.00,
            BidSize = 10,
            AskPrice = 3050.50,
            AskSize = 8,
        };

        Assert.Equal(TickType.Bbo, tick.Type);
        Assert.Equal(3050.00, tick.BidPrice);
        Assert.Equal(10, tick.BidSize);
        Assert.Equal(3050.50, tick.AskPrice);
        Assert.Equal(8, tick.AskSize);
    }

    [Fact]
    public void Mbo_FieldMapping()
    {
        var tick = new NormalizedTick
        {
            Type = TickType.Mbo,
            Symbol = "GCM6",
            Exchange = "COMEX",
            OrderId = "ORD456",
            MboAction = 1, // ADD
            MboSide = 1,   // BUY
            MboPrice = 3050.0,
            MboSize = 15,
            SequenceNumber = 42,
        };

        Assert.Equal(TickType.Mbo, tick.Type);
        Assert.Equal("ORD456", tick.OrderId);
        Assert.Equal(1, tick.MboAction);
        Assert.Equal(1, tick.MboSide);
        Assert.Equal(3050.0, tick.MboPrice);
        Assert.Equal(15, tick.MboSize);
        Assert.Equal((ulong)42, tick.SequenceNumber);
    }

    [Fact]
    public void DefaultValues_AreZero()
    {
        var tick = new NormalizedTick();

        Assert.Equal(0, tick.Type);
        Assert.Equal(string.Empty, tick.Symbol);
        Assert.Equal(string.Empty, tick.Exchange);
        Assert.Equal(0, tick.Ssboe);
        Assert.Equal(0, tick.Usecs);
        Assert.Equal(0.0, tick.TradePrice);
        Assert.Equal(0, tick.TradeSize);
        Assert.Equal(0, tick.Aggressor);
        Assert.Equal((ulong)0, tick.TradeVolume);
        Assert.Equal(0.0, tick.BidPrice);
        Assert.Equal(0, tick.BidSize);
        Assert.Equal(0.0, tick.AskPrice);
        Assert.Equal(0, tick.AskSize);
        Assert.Equal(string.Empty, tick.OrderId);
        Assert.Equal(0, tick.MboAction);
        Assert.Equal(0, tick.MboSide);
        Assert.Equal(0.0, tick.MboPrice);
        Assert.Equal(0, tick.MboSize);
        Assert.Equal((ulong)0, tick.SequenceNumber);
    }

    [Fact]
    public void MessagePack_RoundTrip()
    {
        var original = new NormalizedTick
        {
            Type = TickType.Trade,
            Symbol = "GCM6",
            Exchange = "COMEX",
            Ssboe = 1744000000,
            Usecs = 500000,
            TradePrice = 3050.50,
            TradeSize = 5,
            Aggressor = 1,
            TradeVolume = 12500,
        };

        var bytes = MessagePack.MessagePackSerializer.Serialize(original);
        var deserialized = MessagePack.MessagePackSerializer.Deserialize<NormalizedTick>(bytes);

        Assert.Equal(original.Type, deserialized.Type);
        Assert.Equal(original.Symbol, deserialized.Symbol);
        Assert.Equal(original.Exchange, deserialized.Exchange);
        Assert.Equal(original.Ssboe, deserialized.Ssboe);
        Assert.Equal(original.Usecs, deserialized.Usecs);
        Assert.Equal(original.TradePrice, deserialized.TradePrice);
        Assert.Equal(original.TradeSize, deserialized.TradeSize);
        Assert.Equal(original.Aggressor, deserialized.Aggressor);
        Assert.Equal(original.TradeVolume, deserialized.TradeVolume);
    }

    [Fact]
    public void MessagePack_SerializedSize_Under200Bytes()
    {
        var tick = new NormalizedTick
        {
            Type = TickType.Trade,
            Symbol = "GCM6",
            Exchange = "COMEX",
            Ssboe = 1744000000,
            Usecs = 500000,
            TradePrice = 3050.50,
            TradeSize = 5,
            Aggressor = 1,
            TradeVolume = 12500,
        };

        var bytes = MessagePack.MessagePackSerializer.Serialize(tick);
        Assert.True(bytes.Length < 200, $"Serialized size {bytes.Length} bytes exceeds 200 byte target");
    }

    [Fact]
    public void TickType_Constants()
    {
        Assert.Equal(1, TickType.Trade);
        Assert.Equal(2, TickType.Bbo);
        Assert.Equal(3, TickType.Mbo);
        Assert.Equal(4, TickType.Mbp);
    }
}

public sealed class BboQuoteCacheTests
{
    [Fact]
    public void TryMerge_PartialAskUpdate_KeepsPreviousBid()
    {
        var cache = new BboQuoteCache();

        var full = new BestBidOffer
        {
            Symbol = "GCM6",
            Exchange = "COMEX",
            PresenceBits = (uint)(BestBidOffer.Types.PresenceBits.Bid | BestBidOffer.Types.PresenceBits.Ask),
            BidPrice = 3050.0,
            BidSize = 12,
            AskPrice = 3050.5,
            AskSize = 9,
        };

        Assert.True(cache.TryMerge(full, out var first));
        Assert.Equal(3050.0, first.BidPrice);
        Assert.Equal(12, first.BidSize);
        Assert.Equal(3050.5, first.AskPrice);
        Assert.Equal(9, first.AskSize);

        var askOnly = new BestBidOffer
        {
            Symbol = "GCM6",
            Exchange = "COMEX",
            PresenceBits = (uint)BestBidOffer.Types.PresenceBits.Ask,
            AskPrice = 3050.7,
            AskSize = 11,
        };

        Assert.True(cache.TryMerge(askOnly, out var merged));
        Assert.Equal(3050.0, merged.BidPrice);
        Assert.Equal(12, merged.BidSize);
        Assert.Equal(3050.7, merged.AskPrice);
        Assert.Equal(11, merged.AskSize);
    }

    [Fact]
    public void TryMerge_ClearBits_RemovesSpecifiedSide()
    {
        var cache = new BboQuoteCache();

        var full = new BestBidOffer
        {
            Symbol = "GCM6",
            Exchange = "COMEX",
            PresenceBits = (uint)(BestBidOffer.Types.PresenceBits.Bid | BestBidOffer.Types.PresenceBits.Ask),
            BidPrice = 3050.0,
            BidSize = 10,
            AskPrice = 3050.5,
            AskSize = 8,
        };

        Assert.True(cache.TryMerge(full, out _));

        var clearBid = new BestBidOffer
        {
            Symbol = "GCM6",
            Exchange = "COMEX",
            ClearBits = (uint)BestBidOffer.Types.PresenceBits.Bid,
            PresenceBits = (uint)BestBidOffer.Types.PresenceBits.Ask,
            AskPrice = 3050.6,
            AskSize = 7,
        };

        Assert.True(cache.TryMerge(clearBid, out var merged));
        Assert.Equal(0.0, merged.BidPrice);
        Assert.Equal(0, merged.BidSize);
        Assert.Equal(3050.6, merged.AskPrice);
        Assert.Equal(7, merged.AskSize);
    }

    [Fact]
    public void TryMerge_NoPresenceAndNoClear_ReturnsFalse()
    {
        var cache = new BboQuoteCache();

        var empty = new BestBidOffer
        {
            Symbol = "GCM6",
            Exchange = "COMEX",
            PresenceBits = 0,
        };

        Assert.False(cache.TryMerge(empty, out _));
    }
}
