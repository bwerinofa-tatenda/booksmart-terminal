using Google.Protobuf;
using BookSmart.Rithmic;
using Rti;
using Xunit;

namespace BookSmart.Tests;

/// <summary>
/// Tests for SubscriptionManager option paths: 109 symbol-search encoding and
/// completion, spaced-symbol parsing, 105 by-underlying encoding, and survival
/// of the by-underlying registry across ClearAll() + reconnect resubscribe.
///
/// The manager is driven through a capturing sendFrame (the same pattern the
/// MessageRouter tests use) so we can decode the exact bytes put on the wire.
/// </summary>
public sealed class SubscriptionManagerTests
{
    private readonly List<byte[]> _sentFrames = new();
    private readonly SubscriptionManager _subscriptions;

    public SubscriptionManagerTests()
    {
        _subscriptions = new SubscriptionManager((payload, ct) =>
        {
            _sentFrames.Add(payload);
            return Task.CompletedTask;
        });
    }

    // ── 109 RequestSearchSymbols encoding ─────────────────────────────────

    [Fact]
    public async Task SearchOptionSymbols_EncodesRequestFields()
    {
        // Kick off the search; it will block on the completion TCS, so run it
        // as a background task and complete it via the handler below.
        var task = _subscriptions.SearchOptionSymbolsAsync(
            "OGQ6", "COMEX", TimeSpan.FromSeconds(5), CancellationToken.None);

        // One frame should have been sent immediately (the 109 request).
        Assert.Single(_sentFrames);
        var req = RequestSearchSymbols.Parser.ParseFrom(_sentFrames[0]);

        Assert.Equal(109, req.TemplateId);
        Assert.Equal("OGQ6", req.SearchText);
        Assert.Equal(RequestSearchSymbols.Types.Pattern.Contains, req.SearchPattern);
        Assert.Equal("COMEX", req.Exchange);
        Assert.Equal((int)RequestSearchSymbols.Types.InstrumentType.FutureOption, req.InstrumentType);
        Assert.Single(req.UserMsg);

        // Default search leaves product_code unset (empty on the wire).
        Assert.Equal(string.Empty, req.ProductCode);

        // Complete the collection so the task does not dangle.
        var corrId = req.UserMsg[0];
        var end = new ResponseSearchSymbols { TemplateId = 110 };
        end.UserMsg.Add(corrId);
        end.RpCode.Add("0");
        _subscriptions.HandleSearchSymbol(end);

        await task;
    }

    [Fact]
    public async Task SearchOptionSymbols_WithProductCode_EncodesProductCodeField()
    {
        var task = _subscriptions.SearchOptionSymbolsAsync(
            "G1R", "COMEX", TimeSpan.FromSeconds(5), CancellationToken.None,
            productCode: "G1R");

        Assert.Single(_sentFrames);
        var req = RequestSearchSymbols.Parser.ParseFrom(_sentFrames[0]);

        Assert.Equal(109, req.TemplateId);
        Assert.Equal("G1R", req.SearchText);
        Assert.Equal("G1R", req.ProductCode);
        Assert.Equal(RequestSearchSymbols.Types.Pattern.Contains, req.SearchPattern);
        Assert.Equal("COMEX", req.Exchange);
        Assert.Equal((int)RequestSearchSymbols.Types.InstrumentType.FutureOption, req.InstrumentType);

        // Complete the collection so the task does not dangle.
        var corrId = req.UserMsg[0];
        var end = new ResponseSearchSymbols { TemplateId = 110 };
        end.UserMsg.Add(corrId);
        end.RpCode.Add("0");
        _subscriptions.HandleSearchSymbol(end);

        await task;
    }

    // ── 110 collection completes on rp_code end-frame + symbol parsing ────

    [Fact]
    public async Task SearchOptionSymbols_CompletesOnRpCodeEndFrame_AndParsesSymbols()
    {
        var task = _subscriptions.SearchOptionSymbolsAsync(
            "OGQ6", "COMEX", TimeSpan.FromSeconds(5), CancellationToken.None);

        var req = RequestSearchSymbols.Parser.ParseFrom(_sentFrames[0]);
        var corrId = req.UserMsg[0];

        // A valid call symbol (mid-frame: rq_handler_rp_code only).
        var call = new ResponseSearchSymbols
        {
            TemplateId = 110,
            Symbol = "OGQ6 C2650",
            Exchange = "COMEX",
            ExpirationDate = "20260728",
            ProductCode = "OG",
        };
        call.UserMsg.Add(corrId);
        call.RqHandlerRpCode.Add("0");
        _subscriptions.HandleSearchSymbol(call);

        // A valid put symbol.
        var put = new ResponseSearchSymbols
        {
            TemplateId = 110,
            Symbol = "OGQ6 P10000",
            Exchange = "COMEX",
            ExpirationDate = "20260728",
        };
        put.UserMsg.Add(corrId);
        put.RqHandlerRpCode.Add("0");
        _subscriptions.HandleSearchSymbol(put);

        // A malformed symbol that must be skipped.
        var bad = new ResponseSearchSymbols
        {
            TemplateId = 110,
            Symbol = "GARBAGE",
            Exchange = "COMEX",
        };
        bad.UserMsg.Add(corrId);
        bad.RqHandlerRpCode.Add("0");
        _subscriptions.HandleSearchSymbol(bad);

        // Not yet complete (no rp_code seen).
        Assert.False(task.IsCompleted);

        // End frame carries a non-empty rp_code → collection completes.
        var end = new ResponseSearchSymbols { TemplateId = 110 };
        end.UserMsg.Add(corrId);
        end.RpCode.Add("0");
        _subscriptions.HandleSearchSymbol(end);

        var result = await task;
        Assert.Equal(2, result.Count);

        var c = Assert.Single(result, i => i.PutCallIndicator == "C");
        Assert.Equal("OGQ6 C2650", c.Symbol);
        Assert.Equal(2650.0, c.StrikePrice);
        Assert.Equal("GCQ6", c.Underlying);
        Assert.Equal("20260728", c.Expiration);
        Assert.Equal("OG", c.ProductCode);

        var p = Assert.Single(result, i => i.PutCallIndicator == "P");
        Assert.Equal("OGQ6 P10000", p.Symbol);
        Assert.Equal(10000.0, p.StrikePrice);
        Assert.Equal("GCQ6", p.Underlying);
    }

    // ── 105 RequestMarketDataUpdateByUnderlying encoding ──────────────────

    [Fact]
    public async Task SubscribeOptionsByUnderlying_EncodesExpirationAndUpdateBits()
    {
        const uint updateBits = 1 | 2 | 2048; // LAST_TRADE | BBO | OPEN_INTEREST

        await _subscriptions.SubscribeOptionsByUnderlyingAsync(
            "GCQ6", "COMEX", "20260728", updateBits, CancellationToken.None);

        var sub = Assert.Single(_sentFrames);
        var req = RequestMarketDataUpdateByUnderlying.Parser.ParseFrom(sub);

        Assert.Equal(105, req.TemplateId);
        Assert.Equal("GCQ6", req.UnderlyingSymbol);
        Assert.Equal("COMEX", req.Exchange);
        Assert.Equal("20260728", req.ExpirationDate);
        Assert.Equal(RequestMarketDataUpdateByUnderlying.Types.Request.Subscribe, req.Request);
        Assert.Equal(updateBits, req.UpdateBits);
        Assert.Equal(1, _subscriptions.ActiveOptionSubscriptionCount);
    }

    [Fact]
    public async Task UnsubscribeOptionsByUnderlying_SendsUnsubscribe_AndDropsRegistry()
    {
        await _subscriptions.SubscribeOptionsByUnderlyingAsync(
            "GCQ6", "COMEX", "20260728", 3, CancellationToken.None);
        _sentFrames.Clear();

        await _subscriptions.UnsubscribeOptionsByUnderlyingAsync(
            "GCQ6", "COMEX", "20260728", CancellationToken.None);

        var unsub = Assert.Single(_sentFrames);
        var req = RequestMarketDataUpdateByUnderlying.Parser.ParseFrom(unsub);
        Assert.Equal(RequestMarketDataUpdateByUnderlying.Types.Request.Unsubscribe, req.Request);
        Assert.Equal(0, _subscriptions.ActiveOptionSubscriptionCount);
    }

    // ── 100 RequestMarketDataUpdate unsubscribe carries update_bits ───────

    [Fact]
    public async Task UnsubscribeMarketData_SendsSameUpdateBitsAsSubscribe()
    {
        await _subscriptions.SubscribeMarketData("GCZ6", "COMEX", CancellationToken.None);
        var sub = RequestMarketDataUpdate.Parser.ParseFrom(Assert.Single(_sentFrames));
        _sentFrames.Clear();

        await _subscriptions.UnsubscribeMarketData("GCZ6", "COMEX", CancellationToken.None);

        var unsub = RequestMarketDataUpdate.Parser.ParseFrom(Assert.Single(_sentFrames));
        Assert.Equal(RequestMarketDataUpdate.Types.Request.Unsubscribe, unsub.Request);

        // Rithmic rejects a template-100 unsubscribe carrying no update_bits with
        // rp_code "1010, update bits field is missing", measured on all three
        // products at the 2026-08-13 daily break. update_bits is `optional` in
        // proto2, so leaving it unset omits it from the wire entirely rather than
        // sending 0, and UnsubscribeMarketData drops the local _activeSubscriptions
        // key regardless of the response. The bridge therefore believed the stream
        // was released while Rithmic kept it, which is why a later subscribe is not
        // a new subscription and no SNAPSHOT_IMAGE is owed. See §53.
        //
        // Assert on the has-bit, not the value: an absent field and a present 0
        // both read as 0 through the accessor, and only the former is the defect.
        Assert.True(unsub.HasUpdateBits,
            "unsubscribe must carry update_bits; Rithmic rejects it with rp_code 1010 otherwise");
        Assert.Equal(sub.UpdateBits, unsub.UpdateBits);
    }

    // ── Desired futures/MBO survive ClearAll and are replayed on reconnect ─

    [Fact]
    public async Task ResubscribeFutures_ReplaysRuntimeAddedAndRolledSymbols()
    {
        // Config seed + a runtime-added symbol, then a roll GCM6 -> GCG7.
        await _subscriptions.SubscribeMarketData("GCM6", "COMEX", CancellationToken.None);
        await _subscriptions.SubscribeMarketData("GCQ6", "COMEX", CancellationToken.None);
        await _subscriptions.UnsubscribeMarketData("GCM6", "COMEX", CancellationToken.None);
        await _subscriptions.SubscribeMarketData("GCG7", "COMEX", CancellationToken.None);

        // Reconnect drops the sent sets; desired must survive and replay.
        _subscriptions.ClearAll();
        _sentFrames.Clear();

        await _subscriptions.ResubscribeFuturesAsync(CancellationToken.None);

        var symbols = _sentFrames
            .Select(f => RequestMarketDataUpdate.Parser.ParseFrom(f))
            .Select(r => r.Symbol)
            .ToHashSet();

        Assert.Contains("GCQ6", symbols);
        Assert.Contains("GCG7", symbols);
        Assert.DoesNotContain("GCM6", symbols); // rolled away -> removed from desired
    }

    [Fact]
    public async Task ConcurrentSubscribeUnsubscribeCount_DoesNotThrow()
    {
        // Own manager with a no-op sender so the shared capture list is not the
        // thing under contention — the subscription sets are.
        var manager = new SubscriptionManager((payload, ct) => Task.CompletedTask);

        var tasks = new List<Task>();
        for (var i = 0; i < 50; i++)
        {
            var sym = $"S{i}";
            tasks.Add(Task.Run(async () =>
            {
                for (var j = 0; j < 20; j++)
                {
                    await manager.SubscribeMarketData(sym, "COMEX", CancellationToken.None);
                    await manager.SubscribeDepthByOrder(sym, "COMEX", CancellationToken.None);
                    _ = manager.ActiveMboSubscriptions.Count;
                    await manager.UnsubscribeMarketData(sym, "COMEX", CancellationToken.None);
                    await manager.UnsubscribeDepthByOrder(sym, "COMEX", CancellationToken.None);
                }
            }));
        }

        await Task.WhenAll(tasks);
    }

    // ── list_options fail-fast when disconnected (no 30s hang) ────────────

    [Fact]
    public async Task SearchOptionSymbols_WhenDisconnected_ThrowsImmediately()
    {
        var manager = new SubscriptionManager(
            (payload, ct) => Task.CompletedTask, isConnected: () => false);

        await Assert.ThrowsAnyAsync<InvalidOperationException>(() =>
            manager.SearchOptionSymbolsAsync(
                "OGQ6", "COMEX", TimeSpan.FromSeconds(30), CancellationToken.None));
    }

    // ── Registry survives ClearAll() and resubscribe re-sends ─────────────

    [Fact]
    public async Task ByUnderlyingRegistry_SurvivesClearAll_AndResubscribeResends()
    {
        await _subscriptions.SubscribeOptionsByUnderlyingAsync(
            "GCQ6", "COMEX", "20260728", 2051, CancellationToken.None);
        Assert.Equal(1, _subscriptions.ActiveOptionSubscriptionCount);

        // ClearAll must NOT drop the by-underlying registry.
        _subscriptions.ClearAll();
        Assert.Equal(1, _subscriptions.ActiveOptionSubscriptionCount);

        // Resubscribe should re-send the 105 request verbatim.
        _sentFrames.Clear();
        await _subscriptions.ResubscribeByUnderlyingAsync(CancellationToken.None);

        var resent = Assert.Single(_sentFrames);
        var req = RequestMarketDataUpdateByUnderlying.Parser.ParseFrom(resent);
        Assert.Equal(105, req.TemplateId);
        Assert.Equal("GCQ6", req.UnderlyingSymbol);
        Assert.Equal("20260728", req.ExpirationDate);
        Assert.Equal(RequestMarketDataUpdateByUnderlying.Types.Request.Subscribe, req.Request);
        Assert.Equal((uint)2051, req.UpdateBits);
    }

    // ── 117 RequestDepthByOrderUpdates encoding ───────────────────────────

    /// <summary>
    /// The 117 subscribe must leave <c>depth_price</c> ABSENT from the wire.
    ///
    /// This is the field the bridge and the pre-bridge async_rithmic path
    /// disagreed on. That library compiles the request from a proto3
    /// descriptor, where a scalar at its default value is not serialized, so
    /// its documented `depth_price=0.0` call sent NO depth_price. Our
    /// descriptor is proto2 (Proto/request_depth_by_order_updates.proto:1),
    /// where the field is presence-tracked: assigning 0.0 sets the has-bit and
    /// WriteTo emits `depth_price: 0`. Rithmic accepted that request with
    /// rp_code 0 and then never sent a single template-160 message.
    ///
    /// Asserting on HasDepthPrice rather than on the value is the whole point:
    /// DepthPrice reads back as 0.0 either way, so only presence distinguishes
    /// "unset" from "explicitly zero", which is the distinction that reaches
    /// the vendor.
    /// </summary>
    [Fact]
    public async Task SubscribeDepthByOrder_LeavesDepthPriceUnset()
    {
        await _subscriptions.SubscribeDepthByOrder("ESU6", "CME", CancellationToken.None);

        var sent = Assert.Single(_sentFrames);
        var req = RequestDepthByOrderUpdates.Parser.ParseFrom(sent);

        Assert.Equal(117, req.TemplateId);
        Assert.Equal("ESU6", req.Symbol);
        Assert.Equal("CME", req.Exchange);
        Assert.Equal(RequestDepthByOrderUpdates.Types.Request.Subscribe, req.Request);

        Assert.False(req.HasDepthPrice);
    }

    /// <summary>
    /// The unsubscribe (117 with request=UNSUBSCRIBE) must match the subscribe:
    /// no depth_price, or the two requests do not refer to the same thing.
    /// </summary>
    [Fact]
    public async Task UnsubscribeDepthByOrder_LeavesDepthPriceUnset()
    {
        await _subscriptions.SubscribeDepthByOrder("ESU6", "CME", CancellationToken.None);
        _sentFrames.Clear();
        await _subscriptions.UnsubscribeDepthByOrder("ESU6", "CME", CancellationToken.None);

        var sent = Assert.Single(_sentFrames);
        var req = RequestDepthByOrderUpdates.Parser.ParseFrom(sent);

        Assert.Equal(117, req.TemplateId);
        Assert.Equal(RequestDepthByOrderUpdates.Types.Request.Unsubscribe, req.Request);
        Assert.False(req.HasDepthPrice);
    }
}
