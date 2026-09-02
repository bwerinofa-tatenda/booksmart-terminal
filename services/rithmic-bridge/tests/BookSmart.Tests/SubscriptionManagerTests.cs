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

    // Set by the send-failure tests to make the next _sendFrame throw. The frame
    // is NOT recorded when it throws, because a send that threw did not happen.
    private bool _sendThrows;

    public SubscriptionManagerTests()
    {
        _subscriptions = new SubscriptionManager((payload, ct) =>
        {
            if (_sendThrows) throw new IOException("socket closed");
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

    // ── A send that threw did not happen, so local state must not record it ──

    // Every subscribe and unsubscribe mutates state under _subsLock and THEN
    // awaits _sendFrame. If the send throws, the mutation stands and the bridge's
    // belief diverges from Rithmic with nothing reporting it. The assertion in
    // both tests is the retry: after a failed send, the next attempt must still
    // put a frame on the wire. Without the rollback it does not, because the
    // dedup guard short-circuits on state describing a send that never happened.

    [Fact]
    public async Task SubscribeMarketData_RetriesAfterAFailedSend()
    {
        _sendThrows = true;
        await Assert.ThrowsAsync<IOException>(() =>
            _subscriptions.SubscribeMarketData("GCZ6", "COMEX", CancellationToken.None));
        Assert.Empty(_sentFrames);

        // The failure was transient. The intent to subscribe still stands, so the
        // retry has to reach the wire; otherwise one dropped frame leaves the
        // symbol dark until the next reconnect, which is the worse half of this
        // defect because `alreadySent` never lets the caller notice.
        _sendThrows = false;
        await _subscriptions.SubscribeMarketData("GCZ6", "COMEX", CancellationToken.None);

        var req = RequestMarketDataUpdate.Parser.ParseFrom(Assert.Single(_sentFrames));
        Assert.Equal(RequestMarketDataUpdate.Types.Request.Subscribe, req.Request);
        Assert.Equal("GCZ6", req.Symbol);
    }

    [Fact]
    public async Task UnsubscribeMarketData_RetriesAfterAFailedSend()
    {
        await _subscriptions.SubscribeMarketData("GCZ6", "COMEX", CancellationToken.None);
        _sentFrames.Clear();

        _sendThrows = true;
        await Assert.ThrowsAsync<IOException>(() =>
            _subscriptions.UnsubscribeMarketData("GCZ6", "COMEX", CancellationToken.None));
        Assert.Empty(_sentFrames);

        // Rithmic never saw the unsubscribe, so it is still streaming this symbol.
        // The retry must reach the wire; without the rollback wasActive is false
        // and the call returns early, leaving the stream on forever.
        _sendThrows = false;
        await _subscriptions.UnsubscribeMarketData("GCZ6", "COMEX", CancellationToken.None);

        var req = RequestMarketDataUpdate.Parser.ParseFrom(Assert.Single(_sentFrames));
        Assert.Equal(RequestMarketDataUpdate.Types.Request.Unsubscribe, req.Request);
        Assert.Equal("GCZ6", req.Symbol);
    }

    [Fact]
    public async Task SubscribeDepthByOrder_RetriesAfterAFailedSend()
    {
        _sendThrows = true;
        await Assert.ThrowsAsync<IOException>(() =>
            _subscriptions.SubscribeDepthByOrder("ESU6", "CME", CancellationToken.None));

        _sendThrows = false;
        await _subscriptions.SubscribeDepthByOrder("ESU6", "CME", CancellationToken.None);

        var req = RequestDepthByOrderUpdates.Parser.ParseFrom(Assert.Single(_sentFrames));
        Assert.Equal(RequestDepthByOrderUpdates.Types.Request.Subscribe, req.Request);
    }

    [Fact]
    public async Task UnsubscribeDepthByOrder_RetriesAfterAFailedSend()
    {
        await _subscriptions.SubscribeDepthByOrder("ESU6", "CME", CancellationToken.None);
        _sentFrames.Clear();

        _sendThrows = true;
        await Assert.ThrowsAsync<IOException>(() =>
            _subscriptions.UnsubscribeDepthByOrder("ESU6", "CME", CancellationToken.None));

        _sendThrows = false;
        await _subscriptions.UnsubscribeDepthByOrder("ESU6", "CME", CancellationToken.None);

        var req = RequestDepthByOrderUpdates.Parser.ParseFrom(Assert.Single(_sentFrames));
        Assert.Equal(RequestDepthByOrderUpdates.Types.Request.Unsubscribe, req.Request);
    }

    [Fact]
    public async Task SubscribeOptionsByUnderlying_DoesNotRecordAFailedSend()
    {
        _sendThrows = true;
        await Assert.ThrowsAsync<IOException>(() =>
            _subscriptions.SubscribeOptionsByUnderlyingAsync(
                "GCQ6", "COMEX", "20260728", 7, CancellationToken.None));

        // The chain was never subscribed, so it must not be counted as active and
        // must not be replayed on the next reconnect as though it were.
        Assert.Equal(0, _subscriptions.ActiveOptionSubscriptionCount);
    }

    [Fact]
    public async Task SubscribeOptionsByUnderlying_KeepsThePriorEntryWhenAnOverwriteFails()
    {
        await _subscriptions.SubscribeOptionsByUnderlyingAsync(
            "GCQ6", "COMEX", "20260728", 7, CancellationToken.None);
        _sentFrames.Clear();

        // Re-subscribing the same chain is an indexer assignment, so it overwrites
        // an entry Rithmic still holds. Rolling the failure back with a bare Remove
        // would strand that chain; the prior entry has to come back intact.
        _sendThrows = true;
        await Assert.ThrowsAsync<IOException>(() =>
            _subscriptions.SubscribeOptionsByUnderlyingAsync(
                "GCQ6", "COMEX", "20260728", 15, CancellationToken.None));

        Assert.Equal(1, _subscriptions.ActiveOptionSubscriptionCount);

        // The stored mask is what a reconnect replays, so read it back that way:
        // it must be the 7 Rithmic acknowledged, not the 15 that never landed.
        _sendThrows = false;
        await _subscriptions.ResubscribeByUnderlyingAsync(CancellationToken.None);

        var replayed = RequestMarketDataUpdateByUnderlying.Parser.ParseFrom(
            Assert.Single(_sentFrames));
        Assert.Equal(7u, replayed.UpdateBits);
    }

    [Fact]
    public async Task UnsubscribeOptionsByUnderlying_KeepsTheChainAfterAFailedSend()
    {
        await _subscriptions.SubscribeOptionsByUnderlyingAsync(
            "GCQ6", "COMEX", "20260728", 7, CancellationToken.None);
        _sentFrames.Clear();

        _sendThrows = true;
        await Assert.ThrowsAsync<IOException>(() =>
            _subscriptions.UnsubscribeOptionsByUnderlyingAsync(
                "GCQ6", "COMEX", "20260728", CancellationToken.None));

        // Rithmic still holds the chain. Dropping the record here strands it with
        // nothing on our side that knows it exists.
        Assert.Equal(1, _subscriptions.ActiveOptionSubscriptionCount);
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

    // ── 100 reseed: drop the stream and re-ask, so Rithmic owes a fresh image ──

    /// <summary>
    /// The reseed is an UNSUBSCRIBE immediately followed by a SUBSCRIBE on the
    /// same symbol, and nothing else. It exists because SubscribeMarketData
    /// de-duplicates: a symbol already in _activeSubscriptions returns before it
    /// builds a frame, so a bare re-subscribe puts nothing on the wire and
    /// Rithmic is owed no SNAPSHOT_IMAGE for a stream it never stopped sending.
    ///
    /// Both frames carry update_bits. Rithmic rejects a template-100 unsubscribe
    /// that omits it with rp_code "1010, update bits field is missing" and keeps
    /// the stream, which would turn the whole reseed back into the no-op above.
    /// </summary>
    [Fact]
    public async Task Reseed_OnActiveSymbol_SendsUnsubscribeThenSubscribe_WithUpdateBits()
    {
        await _subscriptions.SubscribeMarketData("GCZ6", "COMEX", CancellationToken.None);
        _sentFrames.Clear();

        await _subscriptions.ReseedMarketData("GCZ6", "COMEX", 0, CancellationToken.None);

        // Exactly two frames, both template 100. template_id is field 154467 in
        // every Rithmic request, so a 117 depth-by-order frame would surface here
        // as TemplateId 117: these two assertions are also the assertion that the
        // reseed sent no MBO frame and touched no second subscription (C-D3).
        Assert.Equal(2, _sentFrames.Count);
        var unsub = RequestMarketDataUpdate.Parser.ParseFrom(_sentFrames[0]);
        var sub = RequestMarketDataUpdate.Parser.ParseFrom(_sentFrames[1]);
        Assert.Equal(100, unsub.TemplateId);
        Assert.Equal(100, sub.TemplateId);

        Assert.Equal(RequestMarketDataUpdate.Types.Request.Unsubscribe, unsub.Request);
        Assert.Equal(RequestMarketDataUpdate.Types.Request.Subscribe, sub.Request);
        Assert.Equal("GCZ6", unsub.Symbol);
        Assert.Equal("GCZ6", sub.Symbol);
        Assert.Equal("COMEX", unsub.Exchange);
        Assert.Equal("COMEX", sub.Exchange);

        // Assert on the has-bit as well as the value: update_bits is optional in
        // proto2, so an absent field and a present 0 both read back as 0 through
        // the accessor and only the former is the defect.
        Assert.True(unsub.HasUpdateBits,
            "reseed unsubscribe must carry update_bits; Rithmic rejects it with rp_code 1010 otherwise");
        Assert.True(sub.HasUpdateBits);
        Assert.Equal(7u, unsub.UpdateBits); // LAST_TRADE | BBO | ORDER_BOOK
        Assert.Equal(7u, sub.UpdateBits);
    }

    /// <summary>
    /// The reseed must not touch _desiredFutures. UnsubscribeMarketData removes
    /// the key there deliberately, because a real unsubscribe records the intent
    /// to stop wanting the symbol; a reseed states no such intent. If the reseed
    /// borrowed that method, any reconnect after it would replay a desired set
    /// with the symbol missing and take that product dark until the next restart.
    /// </summary>
    [Fact]
    public async Task Reseed_LeavesDesiredFuturesIntact()
    {
        await _subscriptions.SubscribeMarketData("GCZ6", "COMEX", CancellationToken.None);
        await _subscriptions.ReseedMarketData("GCZ6", "COMEX", 0, CancellationToken.None);

        // ClearAll drops the sent-on-this-connection set, exactly as a reconnect
        // does; the desired set is what ResubscribeFuturesAsync replays from.
        _subscriptions.ClearAll();
        _sentFrames.Clear();

        await _subscriptions.ResubscribeFuturesAsync(CancellationToken.None);

        var symbols = _sentFrames
            .Select(f => RequestMarketDataUpdate.Parser.ParseFrom(f))
            .Select(r => r.Symbol)
            .ToHashSet();
        Assert.Contains("GCZ6", symbols);
    }

    /// <summary>
    /// The test above is the one the plan calls "the one that protects a live
    /// product from going dark", and on its own it protects nothing: it is green
    /// against a no-op stub and green against the natural wrong implementation,
    /// which is a reseed that borrows UnsubscribeMarketData and then subscribes.
    /// SubscribeMarketData re-adds the desired key, so by the time that test
    /// reaches ResubscribeFuturesAsync the desired set is whole again whatever
    /// the reseed did to it. The hazard is the desired set DURING the reseed and
    /// after a FAILED send: UnsubscribeMarketData removes the key before the send
    /// and SendOrRollbackAsync restores only _activeSubscriptions, on purpose, so
    /// a throw under the borrowed implementation leaves the desired set one symbol
    /// short for good and the next reconnect replays without it. That is a product
    /// dark until a bridge restart. C1 gate 1, major G1.
    /// </summary>
    [Fact]
    public async Task Reseed_LeavesDesiredFuturesIntact_WhenTheUnsubscribeSendThrows()
    {
        await _subscriptions.SubscribeMarketData("GCZ6", "COMEX", CancellationToken.None);
        _sentFrames.Clear();

        _sendThrows = true;
        await Assert.ThrowsAsync<IOException>(() =>
            _subscriptions.ReseedMarketData("GCZ6", "COMEX", 0, CancellationToken.None));
        _sendThrows = false;

        _subscriptions.ClearAll();
        _sentFrames.Clear();
        await _subscriptions.ResubscribeFuturesAsync(CancellationToken.None);

        var symbols = _sentFrames
            .Select(f => RequestMarketDataUpdate.Parser.ParseFrom(f))
            .Select(r => r.Symbol)
            .ToHashSet();
        Assert.Contains("GCZ6", symbols);
    }

    /// <summary>
    /// A symbol the connection does not hold has nothing to unsubscribe from, so
    /// the reseed degenerates to a plain subscribe. Sending an UNSUBSCRIBE for a
    /// stream Rithmic is not sending draws rp_code noise for no benefit, and it
    /// is the leg C2's probe fires first on a symbol it has never subscribed.
    /// </summary>
    [Fact]
    public async Task Reseed_OnUnknownSymbol_SendsOnlySubscribe()
    {
        await _subscriptions.ReseedMarketData("GCZ6", "COMEX", 0, CancellationToken.None);

        var sent = Assert.Single(_sentFrames);
        var req = RequestMarketDataUpdate.Parser.ParseFrom(sent);
        Assert.Equal(100, req.TemplateId);
        Assert.Equal(RequestMarketDataUpdate.Types.Request.Subscribe, req.Request);
        Assert.Equal("GCZ6", req.Symbol);
    }

    /// <summary>
    /// delay_ms is C2's escape hatch: if Rithmic withholds the image because the
    /// two frames arrive back to back, the measurement is re-run with a gap and
    /// no rebuild. The gap sits between two sends inside one bridge-side action,
    /// so nothing outside the bridge can insert it, and a delay that is silently
    /// ignored would make that second measurement a repeat of the first while
    /// reading as a distinct one. Hence the elapsed-time assertion, which the
    /// frame assertions alone cannot make.
    /// </summary>
    [Fact]
    public async Task Reseed_WithDelayMs_StillSendsBothFramesInOrder()
    {
        await _subscriptions.SubscribeMarketData("GCZ6", "COMEX", CancellationToken.None);
        _sentFrames.Clear();

        var started = System.Diagnostics.Stopwatch.StartNew();
        await _subscriptions.ReseedMarketData("GCZ6", "COMEX", 50, CancellationToken.None);
        started.Stop();

        Assert.Equal(2, _sentFrames.Count);
        Assert.Equal(RequestMarketDataUpdate.Types.Request.Unsubscribe,
            RequestMarketDataUpdate.Parser.ParseFrom(_sentFrames[0]).Request);
        Assert.Equal(RequestMarketDataUpdate.Types.Request.Subscribe,
            RequestMarketDataUpdate.Parser.ParseFrom(_sentFrames[1]).Request);

        // A lower bound with headroom for timer granularity. A dropped delay is
        // sub-millisecond here, so the margin cannot hide one.
        Assert.True(started.ElapsedMilliseconds >= 40,
            $"reseed with delayMs=50 returned after {started.ElapsedMilliseconds} ms; the delay was not applied");
    }

    /// <summary>
    /// The re-activation at the end of the reseed is what makes a SECOND reseed
    /// work, and nothing asserted _activeSubscriptions after a reseed in any
    /// form. Delete that one line and the whole suite stays green while C2's
    /// deciding measurement inverts: the probe publishes reseed TWICE, and the
    /// second pass would see wasActive false, skip the UNSUBSCRIBE and send a
    /// bare SUBSCRIBE on a stream Rithmic never stopped. Rithmic is owed no
    /// image, image #2 never arrives, and the STOP gate concludes "Rithmic
    /// withholds the image per session" for a purely bridge-side reason. Two
    /// smaller consequences ride on the same early return in
    /// UnsubscribeMarketData: the probe's teardown would put nothing on the wire
    /// and leave the symbol streaming on the shared production connection, and in
    /// C3 a roll after a reseed would leak the old contract. C1 gate 1, major G2.
    /// This is also the only test that pins C2's two-leg sequence directly.
    /// </summary>
    [Fact]
    public async Task Reseed_Twice_StillSendsUnsubscribeOnTheSecondPass()
    {
        await _subscriptions.SubscribeMarketData("GCZ6", "COMEX", CancellationToken.None);
        await _subscriptions.ReseedMarketData("GCZ6", "COMEX", 0, CancellationToken.None);
        _sentFrames.Clear();

        await _subscriptions.ReseedMarketData("GCZ6", "COMEX", 0, CancellationToken.None);

        Assert.Equal(2, _sentFrames.Count);
        Assert.Equal(RequestMarketDataUpdate.Types.Request.Unsubscribe,
            RequestMarketDataUpdate.Parser.ParseFrom(_sentFrames[0]).Request);
        Assert.Equal(RequestMarketDataUpdate.Types.Request.Subscribe,
            RequestMarketDataUpdate.Parser.ParseFrom(_sentFrames[1]).Request);
    }

    // ── Per-symbol option registry survives reconnect and replays ─────────

    /// <summary>
    /// The per-symbol option subscriptions (template 100) need the same registry
    /// the by-underlying chains have, for a reason measured on 2026-09-01: the
    /// bridge replays its chains on every Rithmic SOCKET reconnect with the
    /// process still alive, while the Python side only replays on a bridge
    /// PROCESS restart, which it detects from uptime_seconds in rithmic.status.
    /// A registry held only in Python therefore loses in-band BBO on every socket
    /// reconnect while trades and open interest keep flowing, so every liveness
    /// check stays green through a silent quote blackout. The soak record has 299
    /// reconnects, so this is a routine event, not a corner case.
    /// </summary>
    [Fact]
    public async Task SubscribeOptionSymbols_RecordsEachSymbolForReplay()
    {
        await _subscriptions.SubscribeOptionSymbolsAsync(
            new[] { "OGZ6 C4500", "OGZ6 C4600" }, "COMEX", 2, CancellationToken.None);

        Assert.Equal(2, _subscriptions.ActiveOptionSymbolSubscriptionCount);

        _sentFrames.Clear();
        await _subscriptions.ResubscribeOptionSymbolsAsync(CancellationToken.None);

        var replayed = _sentFrames
            .Select(f => RequestMarketDataUpdate.Parser.ParseFrom(f))
            .ToList();

        Assert.Equal(2, replayed.Count);
        Assert.All(replayed, r =>
        {
            Assert.Equal(100, r.TemplateId);
            Assert.Equal("COMEX", r.Exchange);
            Assert.Equal(RequestMarketDataUpdate.Types.Request.Subscribe, r.Request);
            Assert.Equal(2u, r.UpdateBits);
        });
        Assert.Equal(
            new HashSet<string> { "OGZ6 C4500", "OGZ6 C4600" },
            replayed.Select(r => r.Symbol).ToHashSet());
    }

    [Fact]
    public async Task OptionSymbolRegistry_SurvivesClearAll_AndResubscribeResends()
    {
        await _subscriptions.SubscribeOptionSymbolsAsync(
            new[] { "OGZ6 C4500" }, "COMEX", 2, CancellationToken.None);

        // ClearAll drops what Rithmic forgot on the dropped socket. The desired
        // set is what tells us to ask for it again, so it must survive.
        _subscriptions.ClearAll();
        Assert.Equal(1, _subscriptions.ActiveOptionSymbolSubscriptionCount);

        _sentFrames.Clear();
        await _subscriptions.ResubscribeOptionSymbolsAsync(CancellationToken.None);

        var req = RequestMarketDataUpdate.Parser.ParseFrom(Assert.Single(_sentFrames));
        Assert.Equal("OGZ6 C4500", req.Symbol);
        Assert.Equal(RequestMarketDataUpdate.Types.Request.Subscribe, req.Request);
    }

    [Fact]
    public async Task UnsubscribeOptionSymbols_DropsTheSymbolFromReplay()
    {
        await _subscriptions.SubscribeOptionSymbolsAsync(
            new[] { "OGZ6 C4500", "OGZ6 C4600" }, "COMEX", 2, CancellationToken.None);
        await _subscriptions.UnsubscribeOptionSymbolsAsync(
            new[] { "OGZ6 C4500" }, "COMEX", 2, CancellationToken.None);

        Assert.Equal(1, _subscriptions.ActiveOptionSymbolSubscriptionCount);

        _sentFrames.Clear();
        await _subscriptions.ResubscribeOptionSymbolsAsync(CancellationToken.None);

        var req = RequestMarketDataUpdate.Parser.ParseFrom(Assert.Single(_sentFrames));
        Assert.Equal("OGZ6 C4600", req.Symbol);
    }

    /// <summary>
    /// Unsubscribe must carry the bits the subscribe was made with, not whatever
    /// the caller passes now. Measured on the live plant 2026-09-01: clearing a
    /// bits-2 registration with bits 2049 left a residual trickle on three of ten
    /// probe symbols, and re-sending at 2 cleared it to zero over 45 seconds. The
    /// by-underlying path already does this with removed.UpdateBits.
    /// </summary>
    [Fact]
    public async Task UnsubscribeOptionSymbols_SendsTheRecordedBits()
    {
        await _subscriptions.SubscribeOptionSymbolsAsync(
            new[] { "OGZ6 C4500" }, "COMEX", 2, CancellationToken.None);
        _sentFrames.Clear();

        await _subscriptions.UnsubscribeOptionSymbolsAsync(
            new[] { "OGZ6 C4500" }, "COMEX", 2049, CancellationToken.None);

        var req = RequestMarketDataUpdate.Parser.ParseFrom(Assert.Single(_sentFrames));
        Assert.Equal(RequestMarketDataUpdate.Types.Request.Unsubscribe, req.Request);
        Assert.Equal(2u, req.UpdateBits);
    }

    [Fact]
    public async Task UnsubscribeOptionSymbols_UnknownSymbol_StillSendsTheRequest()
    {
        // Nothing recorded, so fall back to the caller's bits rather than
        // swallowing the request: Rithmic may hold a subscription we do not.
        await _subscriptions.UnsubscribeOptionSymbolsAsync(
            new[] { "OGZ6 C9999" }, "COMEX", 2049, CancellationToken.None);

        var req = RequestMarketDataUpdate.Parser.ParseFrom(Assert.Single(_sentFrames));
        Assert.Equal(RequestMarketDataUpdate.Types.Request.Unsubscribe, req.Request);
        Assert.Equal(2049u, req.UpdateBits);
    }

    [Fact]
    public async Task SubscribeOptionSymbols_ReplaysTheLatestBits()
    {
        await _subscriptions.SubscribeOptionSymbolsAsync(
            new[] { "OGZ6 C4500" }, "COMEX", 2, CancellationToken.None);
        await _subscriptions.SubscribeOptionSymbolsAsync(
            new[] { "OGZ6 C4500" }, "COMEX", 2049, CancellationToken.None);

        Assert.Equal(1, _subscriptions.ActiveOptionSymbolSubscriptionCount);

        _sentFrames.Clear();
        await _subscriptions.ResubscribeOptionSymbolsAsync(CancellationToken.None);

        var req = RequestMarketDataUpdate.Parser.ParseFrom(Assert.Single(_sentFrames));
        Assert.Equal(2049u, req.UpdateBits);
    }

    [Fact]
    public async Task SubscribeOptionSymbols_DoesNotRecordAFailedSend()
    {
        _sendThrows = true;
        await Assert.ThrowsAsync<IOException>(() =>
            _subscriptions.SubscribeOptionSymbolsAsync(
                new[] { "OGZ6 C4500" }, "COMEX", 2, CancellationToken.None));

        Assert.Equal(0, _subscriptions.ActiveOptionSymbolSubscriptionCount);
    }

    /// <summary>
    /// A mid-batch failure must keep the symbols that already went out. Dropping
    /// the whole batch would strand every earlier symbol subscribed at Rithmic
    /// with nothing on our side that knows it exists, which is the same defect
    /// the by-underlying rollback tests pin one chain at a time.
    /// </summary>
    [Fact]
    public async Task SubscribeOptionSymbols_KeepsTheSymbolsSentBeforeAFailure()
    {
        var sent = 0;
        var manager = new SubscriptionManager((payload, ct) =>
        {
            if (++sent == 2) throw new IOException("socket closed");
            return Task.CompletedTask;
        });

        await Assert.ThrowsAsync<IOException>(() =>
            manager.SubscribeOptionSymbolsAsync(
                new[] { "OGZ6 C4500", "OGZ6 C4600", "OGZ6 C4700" },
                "COMEX", 2, CancellationToken.None));

        Assert.Equal(1, manager.ActiveOptionSymbolSubscriptionCount);
    }

    [Fact]
    public async Task UnsubscribeOptionSymbols_KeepsTheSymbolAfterAFailedSend()
    {
        await _subscriptions.SubscribeOptionSymbolsAsync(
            new[] { "OGZ6 C4500" }, "COMEX", 2, CancellationToken.None);

        _sendThrows = true;
        await Assert.ThrowsAsync<IOException>(() =>
            _subscriptions.UnsubscribeOptionSymbolsAsync(
                new[] { "OGZ6 C4500" }, "COMEX", 2, CancellationToken.None));

        // Rithmic still streams it. Forgetting it here leaks a subscription that
        // no later drift diff can see, let alone remove.
        Assert.Equal(1, _subscriptions.ActiveOptionSymbolSubscriptionCount);
    }

    [Fact]
    public async Task ResubscribeOptionSymbols_SendsNothingWhenNothingIsSubscribed()
    {
        await _subscriptions.ResubscribeOptionSymbolsAsync(CancellationToken.None);

        Assert.Empty(_sentFrames);
    }
}
