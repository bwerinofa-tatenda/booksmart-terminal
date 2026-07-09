using System.Text.Json;
using Google.Protobuf;
using BookSmart.Rithmic;
using Rti;
using Xunit;

namespace BookSmart.Tests;

/// <summary>
/// Tests for FrontMonthResolver: subscribe wire format, push dedupe,
/// forced republish on pull, maintenance-window handling, cache reset.
/// </summary>
public sealed class FrontMonthResolverTests
{
    private readonly List<byte[]> _sentFrames = new();
    private readonly List<(string Subject, byte[] Bytes)> _publishes = new();
    private readonly FrontMonthResolver _resolver;

    public FrontMonthResolverTests()
    {
        _resolver = new FrontMonthResolver((payload, ct) =>
        {
            _sentFrames.Add(payload);
            return Task.CompletedTask;
        });
        _resolver.SetPublisher((subject, bytes) =>
        {
            _publishes.Add((subject, bytes));
            return Task.CompletedTask;
        });
    }

    private static T DecodePayload<T>(byte[] bytes) =>
        JsonSerializer.Deserialize<T>(bytes)!;

    private sealed record PayloadShape(
        string Symbol,
        string Exchange,
        string? TradingSymbol,
        string? Error,
        string Source);

    private PayloadShape LastPayload()
    {
        var doc = JsonDocument.Parse(_publishes[^1].Bytes);
        var root = doc.RootElement;
        return new PayloadShape(
            root.GetProperty("symbol").GetString() ?? "",
            root.GetProperty("exchange").GetString() ?? "",
            root.TryGetProperty("trading_symbol", out var ts) && ts.ValueKind != JsonValueKind.Null
                ? ts.GetString() : null,
            root.TryGetProperty("error", out var er) && er.ValueKind != JsonValueKind.Null
                ? er.GetString() : null,
            root.GetProperty("source").GetString() ?? "");
    }

    // ── Subscribe wire format ─────────────────────────────────────────────

    [Fact]
    public async Task SubscribeAsync_SendsTemplate113WithNeedUpdatesTrue()
    {
        await _resolver.SubscribeAsync("GC", "COMEX", CancellationToken.None);

        Assert.Single(_sentFrames);
        var sent = RequestFrontMonthContract.Parser.ParseFrom(_sentFrames[0]);
        Assert.Equal(113, sent.TemplateId);
        Assert.Equal("GC", sent.Symbol);
        Assert.Equal("COMEX", sent.Exchange);
        Assert.True(sent.HasNeedUpdates);
        Assert.True(sent.NeedUpdates);
        Assert.Empty(sent.UserMsg);
    }

    [Fact]
    public async Task SubscribeAllAsync_AppliesTrackedPairs()
    {
        _resolver.SetTrackedPairs(new[] { ("GC", "COMEX"), ("ES", "CME") });

        await _resolver.SubscribeAllAsync(CancellationToken.None);

        Assert.Equal(2, _sentFrames.Count);
        var first = RequestFrontMonthContract.Parser.ParseFrom(_sentFrames[0]);
        var second = RequestFrontMonthContract.Parser.ParseFrom(_sentFrames[1]);
        Assert.Equal("GC", first.Symbol);
        Assert.Equal("ES", second.Symbol);
    }

    // ── Push (template 114 subscription response, template 116 update) ───

    [Fact]
    public void HandleResponse_InitialSubscriptionResponse_PublishesOnce()
    {
        var resp = new ResponseFrontMonthContract
        {
            TemplateId = 114,
            Symbol = "GC",
            Exchange = "COMEX",
            TradingSymbol = "GCM6",
            TradingExchange = "COMEX",
            SymbolName = "GC JUN 26",
            IsFrontMonthSymbol = true,
        };
        // No user_msg → treated as subscription response, not pull reply.

        _resolver.HandleResponse(resp);

        Assert.Single(_publishes);
        Assert.Equal("rithmic.front_month.GC.COMEX", _publishes[0].Subject);
        var payload = LastPayload();
        Assert.Equal("GCM6", payload.TradingSymbol);
        Assert.Null(payload.Error);
        Assert.Equal("subscription", payload.Source);
    }

    [Fact]
    public void HandleUpdate_SameTradingSymbol_DoesNotRepublish()
    {
        // Prime the cache with an initial response.
        var initial = new ResponseFrontMonthContract
        {
            TemplateId = 114,
            Symbol = "GC", Exchange = "COMEX",
            TradingSymbol = "GCM6", TradingExchange = "COMEX",
            IsFrontMonthSymbol = true,
        };
        _resolver.HandleResponse(initial);
        Assert.Single(_publishes);

        // A subsequent update echoing the SAME trading symbol must be deduped.
        var update = new FrontMonthContractUpdate
        {
            TemplateId = 116,
            Symbol = "GC", Exchange = "COMEX",
            TradingSymbol = "GCM6", TradingExchange = "COMEX",
            IsFrontMonthSymbol = true,
        };
        _resolver.HandleUpdate(update);

        Assert.Single(_publishes);   // still only the initial publish
    }

    [Fact]
    public void HandleUpdate_DifferentTradingSymbol_Republishes()
    {
        var initial = new ResponseFrontMonthContract
        {
            TemplateId = 114,
            Symbol = "GC", Exchange = "COMEX",
            TradingSymbol = "GCM6", TradingExchange = "COMEX",
        };
        _resolver.HandleResponse(initial);

        var rolled = new FrontMonthContractUpdate
        {
            TemplateId = 116,
            Symbol = "GC", Exchange = "COMEX",
            TradingSymbol = "GCQ6", TradingExchange = "COMEX",
        };
        _resolver.HandleUpdate(rolled);

        Assert.Equal(2, _publishes.Count);
        var second = LastPayload();
        Assert.Equal("GCQ6", second.TradingSymbol);
        Assert.Equal("update", second.Source);
    }

    // ── Pull (template 113 with user_msg, template 114 reply) ────────────

    [Fact]
    public async Task QueryOnceAsync_SendsTemplate113WithoutNeedUpdates()
    {
        var queryTask = _resolver.QueryOnceAsync(
            "GC", "COMEX", TimeSpan.FromSeconds(5), CancellationToken.None);

        // Pull request frame should be on the wire before the reply arrives.
        Assert.Single(_sentFrames);
        var sent = RequestFrontMonthContract.Parser.ParseFrom(_sentFrames[0]);
        Assert.Equal(113, sent.TemplateId);
        Assert.True(sent.HasNeedUpdates);
        Assert.False(sent.NeedUpdates);
        Assert.Single(sent.UserMsg);   // correlation id present

        // Simulate Rithmic reply echoing the corr id.
        var corrId = sent.UserMsg[0];
        var reply = new ResponseFrontMonthContract
        {
            TemplateId = 114,
            Symbol = "GC", Exchange = "COMEX",
            TradingSymbol = "GCM6", TradingExchange = "COMEX",
        };
        reply.UserMsg.Add(corrId);
        _resolver.HandleResponse(reply);

        var resp = await queryTask;
        Assert.Equal("GCM6", resp.TradingSymbol);
    }

    [Fact]
    public async Task QueryOnceAsync_PullReply_ForcesRepublishEvenWhenUnchanged()
    {
        // Prime the cache so the pull reply's trading_symbol equals the cached.
        var initial = new ResponseFrontMonthContract
        {
            TemplateId = 114,
            Symbol = "GC", Exchange = "COMEX",
            TradingSymbol = "GCM6", TradingExchange = "COMEX",
        };
        _resolver.HandleResponse(initial);
        Assert.Single(_publishes);

        // Issue a pull. Reply has same trading symbol but correlation id present.
        var queryTask = _resolver.QueryOnceAsync(
            "GC", "COMEX", TimeSpan.FromSeconds(5), CancellationToken.None);
        var sent = RequestFrontMonthContract.Parser.ParseFrom(_sentFrames[^1]);
        var pullReply = new ResponseFrontMonthContract
        {
            TemplateId = 114,
            Symbol = "GC", Exchange = "COMEX",
            TradingSymbol = "GCM6", TradingExchange = "COMEX",
        };
        pullReply.UserMsg.Add(sent.UserMsg[0]);
        _resolver.HandleResponse(pullReply);

        await queryTask;

        // Forced republish so Python's persistent subscriber sees a fresh msg.
        Assert.Equal(2, _publishes.Count);
        Assert.Equal("pull", LastPayload().Source);
    }

    [Fact]
    public async Task QueryOnceAsync_TimesOutWhenNoReply()
    {
        var task = _resolver.QueryOnceAsync(
            "GC", "COMEX", TimeSpan.FromMilliseconds(50), CancellationToken.None);

        await Assert.ThrowsAsync<TimeoutException>(async () => await task);
    }

    // ── Maintenance window / empty answer ────────────────────────────────

    [Fact]
    public void HandleResponse_RpCode7_PublishesMaintenanceError()
    {
        var resp = new ResponseFrontMonthContract
        {
            TemplateId = 114,
            Symbol = "GC", Exchange = "COMEX",
            // trading_symbol intentionally absent
        };
        resp.RpCode.Add("7");

        _resolver.HandleResponse(resp);

        Assert.Single(_publishes);
        var payload = LastPayload();
        Assert.Null(payload.TradingSymbol);
        Assert.Equal("maintenance_window", payload.Error);
    }

    [Fact]
    public void HandleResponse_EmptyTradingSymbol_PublishesEmptyError()
    {
        var resp = new ResponseFrontMonthContract
        {
            TemplateId = 114,
            Symbol = "GC", Exchange = "COMEX",
        };
        resp.RpCode.Add("0");

        _resolver.HandleResponse(resp);

        Assert.Single(_publishes);
        Assert.Equal("empty", LastPayload().Error);
    }

    [Fact]
    public void HandleResponse_RpCode17_IsNotMaintenance()
    {
        // rp_code "17" contains '7' as a substring but is NOT the maintenance
        // element "7" — an empty answer here is "empty", never "maintenance_window".
        var resp = new ResponseFrontMonthContract
        {
            TemplateId = 114,
            Symbol = "GC", Exchange = "COMEX",
            // trading_symbol absent -> empty answer, but not maintenance.
        };
        resp.RpCode.Add("17");

        _resolver.HandleResponse(resp);

        Assert.Single(_publishes);
        Assert.Equal("empty", LastPayload().Error);
    }

    // ── ClearAll faults pending pulls + clears dedupe cache ──────────────

    [Fact]
    public async Task ClearAll_FaultsPendingPulls()
    {
        var task = _resolver.QueryOnceAsync(
            "GC", "COMEX", TimeSpan.FromSeconds(30), CancellationToken.None);

        _resolver.ClearAll();

        await Assert.ThrowsAsync<OperationCanceledException>(async () => await task);
    }

    [Fact]
    public void ClearAll_ResetsDedupeCacheSoNextResponseRepublishes()
    {
        // Prime the cache.
        var initial = new ResponseFrontMonthContract
        {
            TemplateId = 114,
            Symbol = "GC", Exchange = "COMEX",
            TradingSymbol = "GCM6", TradingExchange = "COMEX",
        };
        _resolver.HandleResponse(initial);
        Assert.Single(_publishes);

        _resolver.ClearAll();

        // Identical post-reset response should republish (cache was cleared).
        _resolver.HandleResponse(initial);
        Assert.Equal(2, _publishes.Count);
    }
}
