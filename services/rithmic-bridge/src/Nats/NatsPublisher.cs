using System.Text.Json;
using System.Text.Json.Serialization;
using System.Threading.Channels;
using MessagePack;
using NATS.Client.Core;
using BookSmart.Metrics;
using BookSmart.Models;
using Serilog;

namespace BookSmart.Nats;

/// <summary>
/// Publishes NormalizedTick messages to NATS Core subjects.
/// Tick data uses MessagePack; status uses JSON.
/// Routing: spaced option symbols ("ROOT C####"/"ROOT P####") → rithmic.options.{type},
/// others → rithmic.{type}.
/// </summary>
public sealed class NatsPublisher : IAsyncDisposable
{
    // Path a container healthcheck stats via `find -mmin -1`: the status loop
    // touches it every 5s so a wedged bridge (loop stalled) is detected.
    private const string HealthFilePath = "/tmp/bridge-health";

    // Bounded funnel for the high-rate tick paths (trade/bbo/mbo/mbp). A single
    // drain task awaits the real NATS publishes; when the queue is full new ticks
    // are DROPPED (and counted) rather than growing memory without bound.
    private const int TickQueueCapacity = 10_000;

    private readonly ILogger _log = Log.ForContext<NatsPublisher>();
    private readonly BridgeMetrics _metrics;
    private readonly string _natsUrl;
    // FullMode.Wait keeps TryWrite non-blocking AND observable: it returns false when
    // the queue is full, so EnqueueTick drops the newest tick and counts it. (The
    // Drop* modes make TryWrite always return true, hiding the drop from the counter.)
    private readonly Channel<(string Subject, byte[] Payload)> _tickChannel =
        Channel.CreateBounded<(string, byte[])>(new BoundedChannelOptions(TickQueueCapacity)
        {
            FullMode = BoundedChannelFullMode.Wait,
            SingleReader = true,
            SingleWriter = false,
        });
    private NatsConnection? _nats;
    private CancellationTokenSource? _statusCts;
    private Task? _statusTask;
    private Task? _tickDrainTask;
    private bool _disposed;

    public NatsPublisher(string natsUrl, BridgeMetrics metrics)
    {
        _natsUrl = natsUrl;
        _metrics = metrics;
    }

    public async Task ConnectAsync(CancellationToken ct)
    {
        var opts = new NatsOpts
        {
            Url = _natsUrl,
            Name = "rithmic-bridge",
        };

        // A fresh NatsConnection per attempt, disposed when the attempt fails:
        // NATS.Net does not document a connection whose ConnectAsync threw as
        // safe to re-drive, and a discarded one must not keep its resources.
        _nats = await NatsConnectRetry.ConnectAsync(
            "publisher",
            async () =>
            {
                var conn = new NatsConnection(opts);
                try
                {
                    await conn.ConnectAsync();
                }
                catch
                {
                    await conn.DisposeAsync();
                    throw;
                }
                return conn;
            },
            NatsConnectRetry.DefaultMaxAttempts,
            NatsConnectRetry.DefaultDelay,
            ct);

        _log.Information("{Event} {Url}", "nats.connected", _natsUrl);

        // Start status publisher (every 5s) and the single tick-drain consumer.
        _statusCts = CancellationTokenSource.CreateLinkedTokenSource(ct);
        _statusTask = StatusPublishLoop(_statusCts.Token);
        _tickDrainTask = TickDrainLoop(_statusCts.Token);
    }

    /// <summary>
    /// Replace characters that are illegal in a NATS subject token. Live OG option
    /// symbols carry a space ("OGQ6 C2650") which would break the subject, so the
    /// space becomes an underscore in the token only — the payload Symbol stays raw.
    /// </summary>
    internal static string SanitizeToken(string s) => s.Replace(' ', '_');

    /// <summary>
    /// Structural option-symbol test: true iff the symbol is the spaced form
    /// "ROOT C####"/"ROOT P####" — a space, then a second token of 'C' or 'P'
    /// followed by one or more digits (digits only). Agrees with
    /// <c>SubscriptionManager.TryParseOptionSymbol</c> for every real chain
    /// symbol (integer strikes; no root-length floor here, no decimal strikes
    /// accepted). A StartsWith("OG") test mis-routed the Monday–Thursday
    /// weekly roots (e.g. "G1RM6 P4055"), which do not begin with OG, to the
    /// futures subjects.
    /// </summary>
    internal static bool IsOptionSymbol(string symbol)
    {
        if (string.IsNullOrEmpty(symbol)) return false;

        var parts = symbol.Split(' ', StringSplitOptions.RemoveEmptyEntries);
        if (parts.Length != 2) return false;

        var spec = parts[1];
        if (spec.Length < 2) return false;
        if (spec[0] != 'C' && spec[0] != 'P') return false;

        for (var i = 1; i < spec.Length; i++)
        {
            if (!char.IsAsciiDigit(spec[i])) return false;
        }

        return true;
    }

    /// <summary>
    /// Build the trade subject for a symbol. Spaced option symbols route to
    /// <c>rithmic.options.trade.*</c>; everything else to <c>rithmic.trade.*</c>.
    /// The symbol token is sanitized; pure and unit-testable.
    /// </summary>
    internal static string TradeSubject(string symbol, string exchange) =>
        IsOptionSymbol(symbol)
            ? $"rithmic.options.trade.{SanitizeToken(symbol)}.{exchange}"
            : $"rithmic.trade.{SanitizeToken(symbol)}.{exchange}";

    /// <summary>
    /// Build the BBO subject for a symbol. Spaced option symbols route to
    /// <c>rithmic.options.bbo.*</c>; everything else to <c>rithmic.bbo.*</c>.
    /// The symbol token is sanitized; pure and unit-testable.
    /// </summary>
    internal static string BboSubject(string symbol, string exchange) =>
        IsOptionSymbol(symbol)
            ? $"rithmic.options.bbo.{SanitizeToken(symbol)}.{exchange}"
            : $"rithmic.bbo.{SanitizeToken(symbol)}.{exchange}";

    public void PublishTrade(NormalizedTick tick)
    {
        EnqueueTick(TradeSubject(tick.Symbol, tick.Exchange), tick);
        if (IsOptionSymbol(tick.Symbol))
        {
            _metrics.IncrementOptionsTrade();
        }
        else
        {
            _metrics.IncrementTrades();
            _metrics.LastTradeSsboe = tick.Ssboe;
        }
    }

    public void RecordTradeFrameReceived() => _metrics.IncrementTradeFramesReceived();

    public void RecordTradeDroppedPresence() => _metrics.IncrementTradeDroppedPresence();

    public void RecordTradeDroppedUnflaggedNoData() => _metrics.IncrementTradeDroppedUnflaggedNoData();

    public void RecordTradeDroppedUnflaggedPartial() => _metrics.IncrementTradeDroppedUnflaggedPartial();

    public void RecordTradeDroppedFlaggedNoPrice() => _metrics.IncrementTradeDroppedFlaggedNoPrice();

    public void RecordTradeDroppedFlaggedNoSize() => _metrics.IncrementTradeDroppedFlaggedNoSize();

    public void RecordTradeDroppedFlaggedNoData() => _metrics.IncrementTradeDroppedFlaggedNoData();

    public void RecordMboBatchedElements(long count) => _metrics.IncrementMboBatchedElements(count);

    /// <summary>
    /// Publish BBO tick. Routes spaced option symbols to options subject automatically.
    /// </summary>
    public void PublishBbo(NormalizedTick tick)
    {
        EnqueueTick(BboSubject(tick.Symbol, tick.Exchange), tick);
        if (IsOptionSymbol(tick.Symbol))
        {
            _metrics.IncrementOptionsBbo();
        }
        else
        {
            _metrics.IncrementBbo();
        }
    }

    public void PublishMbo(NormalizedTick tick)
    {
        EnqueueTick($"rithmic.mbo.{tick.Symbol}.{tick.Exchange}", tick);
        _metrics.IncrementMbo();
    }

    public void PublishMbp(NormalizedTick tick)
    {
        EnqueueTick($"rithmic.mbp.{tick.Symbol}.{tick.Exchange}", tick);
        _metrics.IncrementMbp();
    }

    /// <summary>
    /// Build the live-bar subject. Live bars are futures (e.g. GCM6) with no spaces,
    /// so the token is used verbatim — parallel to <see cref="PublishHistoryBarAsync"/>.
    /// </summary>
    internal static string LiveBarSubject(string symbol, string exchange) =>
        $"rithmic.bars.live.{symbol}.{exchange}";

    /// <summary>
    /// Publish a single live time bar to <c>rithmic.bars.live.{symbol}.{exchange}</c>
    /// as MessagePack. Forwarded thin from the live-bar HISTORY_PLANT client; Python
    /// dedups by bar-open epoch.
    /// </summary>
    public async Task PublishLiveBarAsync(HistoricalBar bar)
    {
        if (_nats == null) return;

        var subject = LiveBarSubject(bar.Symbol, bar.Exchange);
        try
        {
            var data = MessagePackSerializer.Serialize(bar);
            await _nats.PublishAsync(subject, data, cancellationToken: CancellationToken.None);
            _metrics.IncrementLiveBarsPublished();
        }
        catch (Exception ex)
        {
            _metrics.IncrementNatsPublishErrors();
            _log.Error(ex, "{Event} {Subject}", "nats.live_bar_publish_error", subject);
        }
    }

    /// <summary>
    /// Publish a single replayed history bar to
    /// <c>rithmic.history.bars.{symbol}.{exchange}</c> as MessagePack.
    /// </summary>
    public async Task PublishHistoryBarAsync(HistoricalBar bar)
    {
        if (_nats == null) return;

        var subject = $"rithmic.history.bars.{bar.Symbol}.{bar.Exchange}";
        try
        {
            var data = MessagePackSerializer.Serialize(bar);
            await _nats.PublishAsync(subject, data, cancellationToken: CancellationToken.None);
        }
        catch (Exception ex)
        {
            _metrics.IncrementNatsPublishErrors();
            _log.Error(ex, "{Event} {Subject} {RequestId}",
                "nats.history_bar_publish_error", subject, bar.RequestId);
        }
    }

    /// <summary>
    /// Publish replay completion status to <c>rithmic.history.status</c>.
    /// Status JSON is the only signal Python uses to know the replay is done.
    /// </summary>
    public async Task PublishHistoryStatusAsync(
        string requestId,
        string symbol,
        string exchange,
        string status,
        int barCount,
        string? error,
        string? replayKind = null,
        string? barKind = null,
        string? lastHistoryRpCode = null)
    {
        if (_nats == null) return;

        var payload = new HistoryStatusPayload
        {
            RequestId = requestId,
            Symbol = symbol,
            Exchange = exchange,
            Status = status,
            BarCount = barCount,
            Error = error,
            ReplayKind = replayKind,
            BarKind = barKind,
            LastHistoryRpCode = lastHistoryRpCode,
        };

        try
        {
            var bytes = JsonSerializer.SerializeToUtf8Bytes(
                payload, HistoryJsonContext.Default.HistoryStatusPayload);
            await _nats.PublishAsync("rithmic.history.status", bytes, cancellationToken: CancellationToken.None);
        }
        catch (Exception ex)
        {
            _metrics.IncrementNatsPublishErrors();
            _log.Error(ex, "{Event} {RequestId}", "nats.history_status_publish_error", requestId);
        }
    }

    /// <summary>
    /// Serialize a tick and enqueue it for the drain loop. Synchronous and
    /// non-blocking: when the bounded queue is full the tick is DROPPED and
    /// <c>nats_dropped_ticks</c> is incremented, so a slow NATS server cannot
    /// grow the bridge's memory without bound. Called on the read-loop thread.
    /// </summary>
    internal void EnqueueTick(string subject, NormalizedTick tick)
    {
        // Stamp the session here rather than where each tick is built. This is
        // the one place every published tick passes through on its way to being
        // serialized, so a publish path added later is stamped by construction
        // instead of by whoever remembers to. The read loop writes this while the
        // connect loop advances it, which is why the counter is interlocked.
        tick.ConnectionGeneration = _metrics.ConnectionGeneration;

        byte[] data;
        try
        {
            data = MessagePackSerializer.Serialize(tick);
        }
        catch (Exception ex)
        {
            _metrics.IncrementNatsPublishErrors();
            _log.Error(ex, "{Event} {Subject} {Symbol}",
                "nats.serialize_error", subject, tick.Symbol);
            return;
        }

        if (!_tickChannel.Writer.TryWrite((subject, data)))
            _metrics.IncrementNatsDroppedTicks();
    }

    /// <summary>Test seam: read one queued tick in FIFO order.</summary>
    internal bool TryReadTick(out (string Subject, byte[] Payload) item) =>
        _tickChannel.Reader.TryRead(out item);

    /// <summary>
    /// Single consumer for the tick funnel: drains the bounded channel in FIFO
    /// order and awaits the real NATS publish per item, with the same per-call
    /// try/catch the direct paths use.
    /// </summary>
    private async Task TickDrainLoop(CancellationToken ct)
    {
        _log.Information("{Event}", "nats.tick_drain_started");
        try
        {
            await foreach (var (subject, data) in _tickChannel.Reader.ReadAllAsync(ct))
            {
                if (_nats == null) continue;
                try
                {
                    await _nats.PublishAsync(subject, data, cancellationToken: ct);
                }
                catch (OperationCanceledException) when (ct.IsCancellationRequested)
                {
                    break;
                }
                catch (Exception ex)
                {
                    _metrics.IncrementNatsPublishErrors();
                    _log.Error(ex, "{Event} {Subject}", "nats.publish_error", subject);
                }
            }
        }
        catch (OperationCanceledException)
        {
            // Drain loop stopped on shutdown.
        }
    }

    private async Task StatusPublishLoop(CancellationToken ct)
    {
        _log.Information("{Event}", "nats.status_publisher_started");

        while (!ct.IsCancellationRequested)
        {
            try
            {
                await Task.Delay(TimeSpan.FromSeconds(5), ct);

                // Liveness marker for the container healthcheck (best-effort; a
                // failed touch must not increment the NATS error counter).
                TouchHealthFile();

                if (_nats == null) continue;

                _metrics.NatsQueueDepth = _tickChannel.Reader.Count;
                var json = _metrics.ToStatusJson();
                await _nats.PublishAsync("rithmic.status", json, cancellationToken: ct);

                _log.Debug("{Event} {Bytes}", "nats.status_published", json.Length);
            }
            catch (OperationCanceledException)
            {
                break;
            }
            catch (Exception ex)
            {
                _metrics.IncrementNatsPublishErrors();
                _log.Error(ex, "{Event}", "nats.status_publish_error");
            }
        }
    }

    /// <summary>
    /// Touch the healthcheck file so the container `find -mmin -1` probe sees a
    /// fresh mtime. Best-effort: the path is Linux-only and absent under tests, so
    /// any failure is swallowed at debug level.
    /// </summary>
    private void TouchHealthFile()
    {
        try
        {
            File.WriteAllText(HealthFilePath, DateTime.UtcNow.ToString("o"));
        }
        catch (Exception ex)
        {
            _log.Debug(ex, "{Event}", "nats.health_touch_failed");
        }
    }

    public async ValueTask DisposeAsync()
    {
        if (_disposed) return;
        _disposed = true;

        _statusCts?.Cancel();
        _tickChannel.Writer.TryComplete();

        if (_statusTask != null)
        {
            try { await _statusTask; } catch { /* shutdown */ }
        }

        if (_tickDrainTask != null)
        {
            try { await _tickDrainTask; } catch { /* shutdown */ }
        }

        _statusCts?.Dispose();

        if (_nats != null)
        {
            await _nats.DisposeAsync();
        }

        _log.Information("{Event}", "nats.disconnected");
    }
}

internal sealed class HistoryStatusPayload
{
    [JsonPropertyName("request_id")]
    public string RequestId { get; set; } = string.Empty;

    [JsonPropertyName("symbol")]
    public string Symbol { get; set; } = string.Empty;

    [JsonPropertyName("exchange")]
    public string Exchange { get; set; } = string.Empty;

    [JsonPropertyName("status")]
    public string Status { get; set; } = string.Empty;

    [JsonPropertyName("bar_count")]
    public int BarCount { get; set; }

    [JsonPropertyName("error")]
    public string? Error { get; set; }

    [JsonPropertyName("replay_kind")]
    public string? ReplayKind { get; set; }

    [JsonPropertyName("bar_kind")]
    public string? BarKind { get; set; }

    [JsonPropertyName("last_history_rpcode")]
    public string? LastHistoryRpCode { get; set; }
}

[JsonSerializable(typeof(HistoryStatusPayload))]
internal partial class HistoryJsonContext : JsonSerializerContext { }
