using System.Diagnostics;
using System.Text.Json;
using System.Text.Json.Serialization;

namespace BookSmart.Metrics;

/// <summary>
/// Thread-safe counters and gauges for the status payload.
/// Published every 5s to rithmic.status as JSON.
/// </summary>
public sealed class BridgeMetrics
{
    private readonly DateTime _startTime = DateTime.UtcNow;
    private long _tradeCount;
    private long _bboCount;
    private long _mboCount;
    private long _mbpCount;
    private long _optionsBboCount;
    private long _optionsTradeCount;
    private long _reconnects;
    private long _natsPublishErrors;
    private long _tradeFramesReceived;
    private long _tradeDroppedPresence;

    // The five conditions the single _tradeDroppedInvalid used to alias. Reaching
    // that branch means presence was not clear, so either the field is absent or
    // LAST_TRADE is set, and that is what separates "correct to drop" from "loss".
    // Together they partition the old counter exactly, which is what lets the
    // eight trade exits sum to _tradeFramesReceived: these five, the presence
    // drop, and the two publish paths (outright and option).
    //
    // The three flagged_* counters are an UPPER BOUND on lost tape, not a
    // measurement of it. The partition is proven; the reading of an absent
    // presence field as "statistic update" is a claim about the vendor that only
    // the live counters can settle.
    private long _tradeDroppedUnflaggedNoData;
    private long _tradeDroppedUnflaggedPartial;
    private long _tradeDroppedFlaggedNoPrice;
    private long _tradeDroppedFlaggedNoSize;
    private long _tradeDroppedFlaggedNoData;

    private long _liveBarFramesReceived;
    private long _liveBarsPublished;
    private long _liveBarReconnects;
    private long _mboBatchedElements;
    private long _natsDroppedTicks;

    // Session identity, not a counter of events, and it lives here because this is
    // already the one object both RithmicConnection and NatsPublisher hold: the
    // connection advances it, the publisher stamps it onto every tick. The
    // alternative was a publisher reference on the connection, which today has
    // none, for the sake of one integer.
    private long _connectionGeneration;

    public void IncrementTrades() => Interlocked.Increment(ref _tradeCount);
    public void IncrementBbo() => Interlocked.Increment(ref _bboCount);
    public void IncrementMbo() => Interlocked.Increment(ref _mboCount);
    public void IncrementMbp() => Interlocked.Increment(ref _mbpCount);
    public void IncrementOptionsBbo() => Interlocked.Increment(ref _optionsBboCount);
    public void IncrementOptionsTrade() => Interlocked.Increment(ref _optionsTradeCount);
    public void IncrementReconnects() => Interlocked.Increment(ref _reconnects);
    public void IncrementNatsPublishErrors() => Interlocked.Increment(ref _natsPublishErrors);
    public void IncrementTradeFramesReceived() => Interlocked.Increment(ref _tradeFramesReceived);
    public void IncrementTradeDroppedPresence() => Interlocked.Increment(ref _tradeDroppedPresence);
    public void IncrementTradeDroppedUnflaggedNoData() => Interlocked.Increment(ref _tradeDroppedUnflaggedNoData);
    public void IncrementTradeDroppedUnflaggedPartial() => Interlocked.Increment(ref _tradeDroppedUnflaggedPartial);
    public void IncrementTradeDroppedFlaggedNoPrice() => Interlocked.Increment(ref _tradeDroppedFlaggedNoPrice);
    public void IncrementTradeDroppedFlaggedNoSize() => Interlocked.Increment(ref _tradeDroppedFlaggedNoSize);
    public void IncrementTradeDroppedFlaggedNoData() => Interlocked.Increment(ref _tradeDroppedFlaggedNoData);
    public void IncrementLiveBarFramesReceived() => Interlocked.Increment(ref _liveBarFramesReceived);
    public void IncrementLiveBarsPublished() => Interlocked.Increment(ref _liveBarsPublished);
    public void IncrementLiveBarReconnects() => Interlocked.Increment(ref _liveBarReconnects);
    public void IncrementMboBatchedElements(long count) => Interlocked.Add(ref _mboBatchedElements, count);
    public void IncrementNatsDroppedTicks() => Interlocked.Increment(ref _natsDroppedTicks);

    /// <summary>Advance to the next Rithmic session. Called once per login.</summary>
    public void IncrementConnectionGeneration() => Interlocked.Increment(ref _connectionGeneration);

    public long TradeCount => Interlocked.Read(ref _tradeCount);
    public long BboCount => Interlocked.Read(ref _bboCount);
    public long MboCount => Interlocked.Read(ref _mboCount);
    public long MbpCount => Interlocked.Read(ref _mbpCount);
    public long OptionsBboCount => Interlocked.Read(ref _optionsBboCount);
    public long OptionsTradeCount => Interlocked.Read(ref _optionsTradeCount);
    public long Reconnects => Interlocked.Read(ref _reconnects);
    public long NatsPublishErrors => Interlocked.Read(ref _natsPublishErrors);
    public long TradeFramesReceived => Interlocked.Read(ref _tradeFramesReceived);
    public long TradeDroppedPresence => Interlocked.Read(ref _tradeDroppedPresence);
    public long TradeDroppedUnflaggedNoData => Interlocked.Read(ref _tradeDroppedUnflaggedNoData);
    public long TradeDroppedUnflaggedPartial => Interlocked.Read(ref _tradeDroppedUnflaggedPartial);
    public long TradeDroppedFlaggedNoPrice => Interlocked.Read(ref _tradeDroppedFlaggedNoPrice);
    public long TradeDroppedFlaggedNoSize => Interlocked.Read(ref _tradeDroppedFlaggedNoSize);
    public long TradeDroppedFlaggedNoData => Interlocked.Read(ref _tradeDroppedFlaggedNoData);
    public long LiveBarFramesReceived => Interlocked.Read(ref _liveBarFramesReceived);
    public long LiveBarsPublished => Interlocked.Read(ref _liveBarsPublished);
    public long LiveBarReconnects => Interlocked.Read(ref _liveBarReconnects);
    public long MboBatchedElements => Interlocked.Read(ref _mboBatchedElements);
    public long NatsDroppedTicks => Interlocked.Read(ref _natsDroppedTicks);

    /// <summary>
    /// The current session number, read on the read-loop thread for every tick
    /// while the connect loop writes it from another. Narrowed to uint here
    /// because that is the wire type on NormalizedTick; the backing field is long
    /// only so it can use the same Interlocked pair as everything above it.
    /// </summary>
    public uint ConnectionGeneration => (uint)Interlocked.Read(ref _connectionGeneration);

    /// <summary>State set externally by the connection manager.</summary>
    public string State { get; set; } = "CONNECTING";

    /// <summary>Primary futures symbol being tracked.</summary>
    public string Symbol { get; set; } = string.Empty;

    /// <summary>Primary exchange.</summary>
    public string Exchange { get; set; } = string.Empty;

    /// <summary>Set by HeartbeatManager.</summary>
    public double HeartbeatRttMs { get; set; }

    /// <summary>Set by HeartbeatManager.</summary>
    public long HeartbeatCount { get; set; }

    /// <summary>Set by HeartbeatManager.</summary>
    public DateTime LastHeartbeatUtc { get; set; } = DateTime.UtcNow;

    /// <summary>Whether MBO data is actively subscribed.</summary>
    public bool MboActive { get; set; }

    /// <summary>Last trade ssboe for staleness detection.</summary>
    public long LastTradeSsboe { get; set; }

    /// <summary>Number of option symbols currently subscribed.</summary>
    public int OptionsSubscribedCount { get; set; }

    /// <summary>Number of live-bar symbols currently subscribed.</summary>
    public int LiveBarSubscribedCount { get; set; }

    /// <summary>Whether the live-bar HISTORY_PLANT client is logged in.</summary>
    public bool LiveBarsConnected { get; set; }

    /// <summary>Gateway the main connection is currently using (failover).</summary>
    public string CurrentGateway { get; set; } = string.Empty;

    /// <summary>Cumulative gateway rotations performed by the selector.</summary>
    public long GatewayRotations { get; set; }

    /// <summary>Last gateway transport/auth error surfaced by the selector.</summary>
    public string? LastGatewayError { get; set; }

    /// <summary>Depth of the bounded NATS tick-publish queue (backpressure).</summary>
    public int NatsQueueDepth { get; set; }

    /// <summary>Last HISTORY_PLANT login rp_code (e.g. "13" = busy).</summary>
    public string? LastHistoryRpCode { get; set; }

    public double UptimeSeconds => (DateTime.UtcNow - _startTime).TotalSeconds;

    public long MemoryMb => Process.GetCurrentProcess().WorkingSet64 / (1024 * 1024);

    /// <summary>
    /// Build the full JSON status payload for rithmic.status.
    /// </summary>
    public byte[] ToStatusJson()
    {
        var payload = new StatusPayload
        {
            State = State,
            Symbol = Symbol,
            Exchange = Exchange,
            HeartbeatRttMs = Math.Round(HeartbeatRttMs, 1),
            HeartbeatCount = HeartbeatCount,
            LastHeartbeatUtc = LastHeartbeatUtc.ToString("yyyy-MM-ddTHH:mm:ssZ"),
            LastTradeSsboe = LastTradeSsboe,
            MboActive = MboActive,
            UptimeSeconds = Math.Round(UptimeSeconds, 0),
            Reconnects = Reconnects,
            TradeCount = TradeCount,
            BboCount = BboCount,
            MboCount = MboCount,
            MbpCount = MbpCount,
            OptionsBboCount = OptionsBboCount,
            OptionsTradeCount = OptionsTradeCount,
            OptionsSubscribedCount = OptionsSubscribedCount,
            NatsPublishErrors = NatsPublishErrors,
            TradeFramesReceived = TradeFramesReceived,
            TradeDroppedPresence = TradeDroppedPresence,
            TradeDroppedUnflaggedNoData = TradeDroppedUnflaggedNoData,
            TradeDroppedUnflaggedPartial = TradeDroppedUnflaggedPartial,
            TradeDroppedFlaggedNoPrice = TradeDroppedFlaggedNoPrice,
            TradeDroppedFlaggedNoSize = TradeDroppedFlaggedNoSize,
            TradeDroppedFlaggedNoData = TradeDroppedFlaggedNoData,
            LiveBarFramesReceived = LiveBarFramesReceived,
            LiveBarsPublished = LiveBarsPublished,
            LiveBarReconnects = LiveBarReconnects,
            LiveBarSubscribedCount = LiveBarSubscribedCount,
            LiveBarsConnected = LiveBarsConnected,
            MboBatchedElements = MboBatchedElements,
            NatsDroppedTicks = NatsDroppedTicks,
            NatsQueueDepth = NatsQueueDepth,
            CurrentGateway = CurrentGateway,
            GatewayRotations = GatewayRotations,
            LastGatewayError = LastGatewayError,
            LastHistoryRpCode = LastHistoryRpCode,
            MemoryMb = MemoryMb,
        };

        return JsonSerializer.SerializeToUtf8Bytes(payload, StatusJsonContext.Default.StatusPayload);
    }
}

[JsonSerializable(typeof(StatusPayload))]
[JsonSourceGenerationOptions(PropertyNamingPolicy = JsonKnownNamingPolicy.SnakeCaseLower)]
internal partial class StatusJsonContext : JsonSerializerContext { }

internal sealed class StatusPayload
{
    public string State { get; set; } = string.Empty;
    public string Symbol { get; set; } = string.Empty;
    public string Exchange { get; set; } = string.Empty;
    public double HeartbeatRttMs { get; set; }
    public long HeartbeatCount { get; set; }
    public string LastHeartbeatUtc { get; set; } = string.Empty;
    public long LastTradeSsboe { get; set; }
    public bool MboActive { get; set; }
    public double UptimeSeconds { get; set; }
    public long Reconnects { get; set; }
    public long TradeCount { get; set; }
    public long BboCount { get; set; }
    public long MboCount { get; set; }
    public long MbpCount { get; set; }
    public long OptionsBboCount { get; set; }
    public long OptionsTradeCount { get; set; }
    public int OptionsSubscribedCount { get; set; }
    public long NatsPublishErrors { get; set; }
    public long TradeFramesReceived { get; set; }
    public long TradeDroppedPresence { get; set; }
    public long TradeDroppedUnflaggedNoData { get; set; }
    public long TradeDroppedUnflaggedPartial { get; set; }
    public long TradeDroppedFlaggedNoPrice { get; set; }
    public long TradeDroppedFlaggedNoSize { get; set; }
    public long TradeDroppedFlaggedNoData { get; set; }
    public long LiveBarFramesReceived { get; set; }
    public long LiveBarsPublished { get; set; }
    public long LiveBarReconnects { get; set; }
    public int LiveBarSubscribedCount { get; set; }
    public bool LiveBarsConnected { get; set; }
    public long MboBatchedElements { get; set; }
    public long NatsDroppedTicks { get; set; }
    public int NatsQueueDepth { get; set; }
    public string CurrentGateway { get; set; } = string.Empty;
    public long GatewayRotations { get; set; }
    public string? LastGatewayError { get; set; }

    // Explicit name so the field matches the history.status payload's
    // "last_history_rpcode" rather than the auto snake_case "last_history_rp_code".
    [JsonPropertyName("last_history_rpcode")]
    public string? LastHistoryRpCode { get; set; }
    public long MemoryMb { get; set; }
}
