using System.Text.Json;
using System.Text.Json.Serialization;
using Google.Protobuf;
using Rti;
using Serilog;

namespace BookSmart.Rithmic;

/// <summary>
/// Resolves and tracks the front-month futures contract for one or more
/// (symbol, exchange) pairs via Rithmic templates 113 (request), 114
/// (response), and 116 (update push).
///
/// Two paths:
///   1. PUSH — at startup the resolver subscribes with need_updates=true.
///      Rithmic delivers one initial template=114 response then a stream of
///      template=116 updates whenever the front-month rolls. The resolver
///      publishes to <c>rithmic.front_month.{symbol}.{exchange}</c> only on
///      change (bridge-side dedupe).
///
///   2. PULL — on-demand <c>get_front_month</c> commands publish a fresh
///      template=113 request with need_updates=false and a correlation id in
///      user_msg. The matching template=114 reply completes a
///      TaskCompletionSource and is republished to the same NATS subject
///      (subject to the same dedupe).
///
/// Rithmic returns rp_code=7 during maintenance windows — we surface the
/// raw rp_code in the published payload so Python can fall back without
/// guessing.
/// </summary>
public sealed class FrontMonthResolver
{
    private readonly ILogger _log = Log.ForContext<FrontMonthResolver>();
    private readonly Func<byte[], CancellationToken, Task> _sendFrame;
    private Func<string, byte[], Task>? _publish;

    // Last-published trading_symbol per "symbol:exchange" key. Used for
    // bridge-side dedupe so identical pushes don't trigger Python work.
    private readonly object _cacheLock = new();
    private readonly Dictionary<string, string> _lastPublished = new();

    // Pairs we are tracking with need_updates=true. Re-subscribed on reconnect.
    private readonly List<(string Symbol, string Exchange)> _trackedPairs = new();

    // Pending on-demand pulls keyed by correlation id (echoed in user_msg).
    private readonly object _pendingLock = new();
    private readonly Dictionary<string, TaskCompletionSource<ResponseFrontMonthContract>> _pending = new();
    private long _nextCorrId;

    public FrontMonthResolver(Func<byte[], CancellationToken, Task> sendFrame)
    {
        _sendFrame = sendFrame;
    }

    /// <summary>
    /// Provide the publish callback used for republishing front-month answers
    /// (typically wrapping <c>NatsConnection.PublishAsync(subject, bytes)</c>).
    /// Set after NATS connects in Program.cs.
    /// </summary>
    public void SetPublisher(Func<string, byte[], Task> publish)
    {
        _publish = publish;
    }

    /// <summary>
    /// Configure the set of (symbol, exchange) pairs that the resolver should
    /// keep a persistent need_updates=true subscription open for. Called by
    /// the connection lifecycle so the same set is re-applied on reconnect.
    /// </summary>
    public void SetTrackedPairs(IEnumerable<(string Symbol, string Exchange)> pairs)
    {
        _trackedPairs.Clear();
        _trackedPairs.AddRange(pairs);
    }

    /// <summary>
    /// Clear the dedupe cache so that the next response — typically the
    /// initial 114 after a reconnect — always republishes. Pending pulls are
    /// faulted so callers don't hang across a reconnect.
    /// </summary>
    public void ClearAll()
    {
        lock (_cacheLock) _lastPublished.Clear();

        List<TaskCompletionSource<ResponseFrontMonthContract>> toFault;
        lock (_pendingLock)
        {
            toFault = _pending.Values.ToList();
            _pending.Clear();
        }
        foreach (var tcs in toFault)
        {
            tcs.TrySetException(new OperationCanceledException("Rithmic connection reset"));
        }

        _log.Information("{Event}", "rithmic.front_month_cache_cleared");
    }

    /// <summary>
    /// Re-subscribe to every tracked pair. Called after Rithmic auth completes
    /// (initial connect + each reconnect).
    /// </summary>
    public async Task SubscribeAllAsync(CancellationToken ct)
    {
        foreach (var (symbol, exchange) in _trackedPairs)
        {
            await SubscribeAsync(symbol, exchange, ct);
        }
    }

    /// <summary>
    /// Subscribe to push updates for one pair (need_updates=true).
    /// Idempotent at Rithmic — calling twice produces a single subscription.
    /// </summary>
    public async Task SubscribeAsync(string symbol, string exchange, CancellationToken ct)
    {
        var request = new RequestFrontMonthContract
        {
            TemplateId = 113,
            Symbol = symbol,
            Exchange = exchange,
            NeedUpdates = true,
        };

        await _sendFrame(request.ToByteArray(), ct);
        _log.Information("{Event} {Symbol} {Exchange}",
            "rithmic.front_month_subscribe", symbol, exchange);
    }

    /// <summary>
    /// One-shot pull (need_updates=false) returning the current front-month
    /// trading_symbol. Used by the NATS <c>get_front_month</c> command path
    /// and for ad-hoc queries. Times out if Rithmic doesn't reply.
    /// </summary>
    public async Task<ResponseFrontMonthContract> QueryOnceAsync(
        string symbol,
        string exchange,
        TimeSpan timeout,
        CancellationToken ct)
    {
        var corrId = $"fm-{Interlocked.Increment(ref _nextCorrId)}";
        var tcs = new TaskCompletionSource<ResponseFrontMonthContract>(
            TaskCreationOptions.RunContinuationsAsynchronously);

        lock (_pendingLock) _pending[corrId] = tcs;

        try
        {
            var request = new RequestFrontMonthContract
            {
                TemplateId = 113,
                Symbol = symbol,
                Exchange = exchange,
                NeedUpdates = false,
            };
            request.UserMsg.Add(corrId);

            await _sendFrame(request.ToByteArray(), ct);
            _log.Information("{Event} {Symbol} {Exchange} {CorrId}",
                "rithmic.front_month_query_sent", symbol, exchange, corrId);

            using var timeoutCts = CancellationTokenSource.CreateLinkedTokenSource(ct);
            timeoutCts.CancelAfter(timeout);
            using (timeoutCts.Token.Register(() =>
                tcs.TrySetException(new TimeoutException(
                    $"Front-month query timed out for {symbol}/{exchange}"))))
            {
                return await tcs.Task.ConfigureAwait(false);
            }
        }
        finally
        {
            lock (_pendingLock) _pending.Remove(corrId);
        }
    }

    /// <summary>Called by MessageRouter when a template=114 frame arrives.</summary>
    internal void HandleResponse(ResponseFrontMonthContract resp)
    {
        // A user_msg correlation id means this is a reply to an on-demand
        // pull issued via QueryOnceAsync (e.g. the NATS `get_front_month`
        // command). In that case the caller is waiting on a NATS subject —
        // we MUST republish even if the value hasn't changed, otherwise the
        // Python `query_front_month()` await would hang until timeout.
        var isPullReply = resp.UserMsg.Count > 0;
        if (isPullReply)
        {
            var corrId = resp.UserMsg[0];
            lock (_pendingLock)
            {
                if (_pending.TryGetValue(corrId, out var tcs))
                {
                    tcs.TrySetResult(resp);
                }
            }
        }

        var rpCode = resp.RpCode.Count > 0 ? string.Join(",", resp.RpCode) : "0";
        Publish(
            symbol: resp.Symbol ?? string.Empty,
            exchange: resp.Exchange ?? string.Empty,
            tradingSymbol: resp.TradingSymbol ?? string.Empty,
            tradingExchange: resp.TradingExchange ?? string.Empty,
            symbolName: resp.SymbolName ?? string.Empty,
            isFrontMonth: resp.HasIsFrontMonthSymbol && resp.IsFrontMonthSymbol,
            rpCode: rpCode,
            isMaintenance: RpCodes.IsMaintenance(resp.RpCode),
            source: isPullReply ? "pull" : "subscription",
            forceRepublish: isPullReply);
    }

    /// <summary>Called by MessageRouter when a template=116 frame arrives.</summary>
    internal void HandleUpdate(FrontMonthContractUpdate update)
    {
        Publish(
            symbol: update.Symbol ?? string.Empty,
            exchange: update.Exchange ?? string.Empty,
            tradingSymbol: update.TradingSymbol ?? string.Empty,
            tradingExchange: update.TradingExchange ?? string.Empty,
            symbolName: update.SymbolName ?? string.Empty,
            isFrontMonth: update.HasIsFrontMonthSymbol && update.IsFrontMonthSymbol,
            rpCode: "0",
            isMaintenance: false,
            source: "update",
            forceRepublish: false);
    }

    private void Publish(
        string symbol,
        string exchange,
        string tradingSymbol,
        string tradingExchange,
        string symbolName,
        bool isFrontMonth,
        string rpCode,
        bool isMaintenance,
        string source,
        bool forceRepublish)
    {
        // Maintenance window (rp_code element == "7") or other empty answer — surface
        // as a payload with error so Python can fall back deterministically. Element
        // match, not substring: a front-month rp_code "17" is NOT maintenance.
        if (string.IsNullOrEmpty(tradingSymbol) || isMaintenance)
        {
            _log.Warning(
                "{Event} {Symbol} {Exchange} {RpCode} {Source}",
                "rithmic.front_month_empty", symbol, exchange, rpCode, source);

            var errorPayload = new FrontMonthPayload
            {
                Symbol = symbol,
                Exchange = exchange,
                TradingSymbol = null,
                TradingExchange = null,
                SymbolName = null,
                IsFrontMonth = false,
                RpCode = rpCode,
                Error = isMaintenance ? "maintenance_window" : "empty",
                Source = source,
                QueriedAtUtc = DateTime.UtcNow.ToString("o"),
            };
            _ = PublishAsync(symbol, exchange, errorPayload);
            return;
        }

        var key = $"{symbol}:{exchange}";
        bool changed;
        string? previous;
        lock (_cacheLock)
        {
            _lastPublished.TryGetValue(key, out previous);
            changed = previous != tradingSymbol;
            // Always update the cache so subsequent dedupes see the current
            // value, even when forceRepublish is true.
            _lastPublished[key] = tradingSymbol;
        }

        if (!changed && !forceRepublish)
        {
            _log.Debug("{Event} {Symbol} {Exchange} {TradingSymbol} {Source}",
                "rithmic.front_month_unchanged", symbol, exchange, tradingSymbol, source);
            return;
        }

        _log.Information(
            "{Event} {Symbol} {Exchange} {Previous} {TradingSymbol} {Source} {Forced}",
            "rithmic.front_month_published",
            symbol, exchange, previous, tradingSymbol, source, forceRepublish);

        var payload = new FrontMonthPayload
        {
            Symbol = symbol,
            Exchange = exchange,
            TradingSymbol = tradingSymbol,
            TradingExchange = tradingExchange,
            SymbolName = symbolName,
            IsFrontMonth = isFrontMonth,
            RpCode = rpCode,
            Error = null,
            Source = source,
            QueriedAtUtc = DateTime.UtcNow.ToString("o"),
        };
        _ = PublishAsync(symbol, exchange, payload);
    }

    private async Task PublishAsync(string symbol, string exchange, FrontMonthPayload payload)
    {
        if (_publish == null)
        {
            _log.Debug("{Event}", "rithmic.front_month_no_publisher");
            return;
        }

        try
        {
            var subject = $"rithmic.front_month.{symbol}.{exchange}";
            var bytes = JsonSerializer.SerializeToUtf8Bytes(
                payload, FrontMonthJsonContext.Default.FrontMonthPayload);
            await _publish(subject, bytes);
        }
        catch (Exception ex)
        {
            _log.Error(ex, "{Event} {Symbol} {Exchange}",
                "rithmic.front_month_publish_error", symbol, exchange);
        }
    }
}

/// <summary>
/// JSON payload published to <c>rithmic.front_month.{symbol}.{exchange}</c>.
/// Mirrors the option-discovery payload structure. Nullable fields signal
/// error states (maintenance window, empty response).
/// </summary>
public sealed class FrontMonthPayload
{
    [JsonPropertyName("symbol")]
    public string Symbol { get; set; } = string.Empty;

    [JsonPropertyName("exchange")]
    public string Exchange { get; set; } = string.Empty;

    [JsonPropertyName("trading_symbol")]
    public string? TradingSymbol { get; set; }

    [JsonPropertyName("trading_exchange")]
    public string? TradingExchange { get; set; }

    [JsonPropertyName("symbol_name")]
    public string? SymbolName { get; set; }

    [JsonPropertyName("is_front_month")]
    public bool IsFrontMonth { get; set; }

    [JsonPropertyName("rp_code")]
    public string RpCode { get; set; } = string.Empty;

    /// <summary>"maintenance_window" | "empty" | null</summary>
    [JsonPropertyName("error")]
    public string? Error { get; set; }

    /// <summary>"response" (template 114) or "update" (template 116).</summary>
    [JsonPropertyName("source")]
    public string Source { get; set; } = string.Empty;

    [JsonPropertyName("queried_at_utc")]
    public string QueriedAtUtc { get; set; } = string.Empty;
}

[JsonSerializable(typeof(FrontMonthPayload))]
internal partial class FrontMonthJsonContext : JsonSerializerContext { }
