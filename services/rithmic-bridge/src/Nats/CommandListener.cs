using System.Text;
using System.Text.Json;
using System.Text.Json.Serialization;
using NATS.Client.Core;
using BookSmart.Rithmic;
using Serilog;

namespace BookSmart.Nats;

/// <summary>
/// Subscribes to "rithmic.command" on NATS and dispatches JSON commands
/// to SubscriptionManager for subscribe/unsubscribe/roll operations
/// (both futures and options).
/// </summary>
public sealed class CommandListener : IAsyncDisposable
{
    // LAST_TRADE | BBO | OPEN_INTEREST — open interest flows on this gateway via the
    // dedicated OpenInterest carrier (template 158), so request it alongside trades+BBO.
    // This is the DEFAULT now, not the only option: see ResolveOptionUpdateBits.
    private const uint OptionUpdateBits = 1 | 2 | 2048;

    /// <summary>
    /// Resolve the update bits for an options chain subscription.
    ///
    /// Template 105 subscribes a whole chain per underlying and expiration, so
    /// the bits decide the traffic. Measured 2026-08-21 over 90s on the live
    /// stream: 745,552 option BBO messages against 74 option trades. A consumer
    /// that only reads prints therefore asks for LAST_TRADE | OPEN_INTEREST
    /// (2049) and sheds the rest, keeping every strike and every expiration.
    ///
    /// Absent means the caller did not ask, so keep today's behaviour: an older
    /// publisher must not silently lose its quotes on a bridge upgrade.
    ///
    /// Zero is rejected rather than honoured. It requests no updates at all,
    /// which is a chain that subscribes successfully and then stays silent, and
    /// a feed that looks subscribed while delivering nothing is the failure this
    /// change exists to prevent.
    /// </summary>
    internal static uint ResolveOptionUpdateBits(uint? requested) =>
        requested is > 0 ? requested.Value : OptionUpdateBits;

    // BBO alone. After the strike trim the chain carries trades and open interest
    // for every strike, and this per-symbol layer buys quotes back for the in-band
    // ones only. NOT the futures constant, which also sets OrderBook.
    private const uint OptionSymbolUpdateBits = 2;

    /// <summary>
    /// Resolve the update bits for a per-symbol option subscription.
    ///
    /// Zero is rejected for the ResolveOptionUpdateBits reason: it asks for no
    /// updates, which is a symbol that subscribes and then stays silent.
    /// </summary>
    internal static uint ResolveOptionSymbolUpdateBits(uint? requested) =>
        requested is > 0 ? requested.Value : OptionSymbolUpdateBits;

    private readonly ILogger _log = Log.ForContext<CommandListener>();
    private readonly NatsConnection _nats;
    private readonly SubscriptionManager _subscriptions;
    private readonly FrontMonthResolver _frontMonth;
    private readonly HistoryPlantClient? _history;
    private readonly LiveBarClient? _liveBars;
    private CancellationTokenSource? _cts;
    private Task? _listenTask;
    private bool _disposed;

    public CommandListener(
        NatsConnection nats,
        SubscriptionManager subscriptions,
        FrontMonthResolver frontMonth,
        HistoryPlantClient? history = null,
        LiveBarClient? liveBars = null)
    {
        _nats = nats;
        _subscriptions = subscriptions;
        _frontMonth = frontMonth;
        _history = history;
        _liveBars = liveBars;
    }

    public void Start(CancellationToken ct)
    {
        _cts = CancellationTokenSource.CreateLinkedTokenSource(ct);
        _listenTask = ListenLoop(_cts.Token);
    }

    private async Task ListenLoop(CancellationToken ct)
    {
        _log.Information("{Event}", "nats.command_listener_started");

        try
        {
            await foreach (var msg in _nats.SubscribeAsync<byte[]>("rithmic.command", cancellationToken: ct))
            {
                try
                {
                    if (msg.Data == null || msg.Data.Length == 0) continue;

                    var json = Encoding.UTF8.GetString(msg.Data);
                    var cmd = JsonSerializer.Deserialize(json, CommandJsonContext.Default.BridgeCommand);
                    if (cmd == null) continue;

                    _log.Information("{Event} {Action} {Json}",
                        "nats.command_received", cmd.Action, json);

                    await DispatchCommand(cmd, ct);
                }
                catch (JsonException ex)
                {
                    _log.Error(ex, "{Event}", "nats.command_parse_error");
                }
                catch (Exception ex)
                {
                    _log.Error(ex, "{Event}", "nats.command_dispatch_error");
                }
            }
        }
        catch (OperationCanceledException)
        {
            _log.Information("{Event}", "nats.command_listener_stopped");
        }
    }

    // Internal rather than private so the wiring between a parsed command and the
    // subscription it produces can be tested. Resolving the update bits correctly
    // and then not passing them to the subscribe is a mutation that survives every
    // unit test of the resolver, and it is the worst available failure: the log
    // says the chain runs on 2049 while the wire carries 2051, so the traffic cut
    // silently does not happen. InternalsVisibleTo(BookSmart.Tests) is already
    // declared in the csproj.
    internal async Task DispatchCommand(BridgeCommand cmd, CancellationToken ct)
    {
        switch (cmd.Action?.ToLowerInvariant())
        {
            case "subscribe":
                if (!string.IsNullOrEmpty(cmd.Symbol) && !string.IsNullOrEmpty(cmd.Exchange))
                {
                    await _subscriptions.SubscribeMarketData(cmd.Symbol, cmd.Exchange, ct);
                    if (cmd.DataTypes?.Contains("mbo") == true)
                        await _subscriptions.SubscribeDepthByOrder(cmd.Symbol, cmd.Exchange, ct);
                    _liveBars?.OnSubscribe(cmd.Symbol, cmd.Exchange);
                }
                break;

            case "unsubscribe":
                if (!string.IsNullOrEmpty(cmd.Symbol) && !string.IsNullOrEmpty(cmd.Exchange))
                {
                    await _subscriptions.UnsubscribeMarketData(cmd.Symbol, cmd.Exchange, ct);
                    await _subscriptions.UnsubscribeDepthByOrder(cmd.Symbol, cmd.Exchange, ct);
                    _liveBars?.OnUnsubscribe(cmd.Symbol, cmd.Exchange);
                }
                break;

            case "reseed":
                // No _liveBars call on either leg. The reseed drops and re-asks for
                // one market-data stream; it is not a change of what is subscribed,
                // so the HISTORY_PLANT live-bar client has nothing to hear about it.
                if (!string.IsNullOrEmpty(cmd.Symbol) && !string.IsNullOrEmpty(cmd.Exchange))
                {
                    // Awaited inline, so the delay head-of-line blocks every other
                    // command on rithmic.command, roll and unsubscribe included.
                    // That is against the rule list_options states thirty lines
                    // below, and it is accepted here because the value is bounded
                    // in practice: C3 publishes BOOK_RESEED_DELAY_MS, default 500.
                    // It is an unbounded int off NATS and nothing clamps it, so a
                    // large one would stall the loop. C1 gate 1, minor m2.
                    //
                    // Do not read the ?? 0 below as the expected value. D279
                    // measured 0 failing 2 of 2, because the resubscribe takes
                    // effect and no fresh image is delivered, while 100 ms and
                    // 500 ms passed 3 of 3. The default stays 0 because a command
                    // that omits the field is asking for no delay, and this is not
                    // the place to decide the caller's policy.
                    var delayMs = cmd.DelayMs ?? 0;
                    _log.Information("{Event} {Symbol} {Exchange} {DelayMs}",
                        "nats.command_reseed", cmd.Symbol, cmd.Exchange, delayMs);
                    await _subscriptions.ReseedMarketData(cmd.Symbol, cmd.Exchange, delayMs, ct);
                }
                break;

            case "roll":
                if (!string.IsNullOrEmpty(cmd.OldSymbol) && !string.IsNullOrEmpty(cmd.NewSymbol)
                    && !string.IsNullOrEmpty(cmd.Exchange))
                {
                    _log.Information("{Event} {OldSymbol} {NewSymbol} {Exchange}",
                        "nats.command_roll", cmd.OldSymbol, cmd.NewSymbol, cmd.Exchange);

                    await _subscriptions.UnsubscribeMarketData(cmd.OldSymbol, cmd.Exchange, ct);
                    await _subscriptions.UnsubscribeDepthByOrder(cmd.OldSymbol, cmd.Exchange, ct);
                    await _subscriptions.SubscribeMarketData(cmd.NewSymbol, cmd.Exchange, ct);
                    // Same gate as the subscribe case above, and the asymmetry
                    // between the two was the defect: a roll used to re-open MBO
                    // on the new contract whether or not the caller had asked for
                    // it on the old one. The unsubscribe leg above is deliberately
                    // NOT gated, because dropping a stream the caller no longer
                    // names is what a roll is for.
                    if (cmd.DataTypes?.Contains("mbo") == true)
                        await _subscriptions.SubscribeDepthByOrder(cmd.NewSymbol, cmd.Exchange, ct);
                    _liveBars?.OnRoll(cmd.OldSymbol, cmd.NewSymbol, cmd.Exchange);
                }
                break;

            case "subscribe_options_underlying":
                if (!string.IsNullOrEmpty(cmd.Underlying) && !string.IsNullOrEmpty(cmd.Exchange)
                    && !string.IsNullOrEmpty(cmd.ExpirationDate))
                {
                    var optionBits = ResolveOptionUpdateBits(cmd.UpdateBits);
                    if (optionBits != OptionUpdateBits)
                    {
                        _log.Information("{Event} {Underlying} {Expiration} {UpdateBits}",
                            "nats.option_update_bits_override",
                            cmd.Underlying, cmd.ExpirationDate, optionBits);
                    }
                    await _subscriptions.SubscribeOptionsByUnderlyingAsync(
                        cmd.Underlying, cmd.Exchange, cmd.ExpirationDate, optionBits, ct);
                }
                break;

            case "unsubscribe_options_underlying":
                if (!string.IsNullOrEmpty(cmd.Underlying) && !string.IsNullOrEmpty(cmd.Exchange)
                    && !string.IsNullOrEmpty(cmd.ExpirationDate))
                {
                    await _subscriptions.UnsubscribeOptionsByUnderlyingAsync(
                        cmd.Underlying, cmd.Exchange, cmd.ExpirationDate, ct);
                }
                break;

            case "subscribe_options_symbols":
                if (cmd.Symbols is { Count: > 0 } && !string.IsNullOrEmpty(cmd.Exchange))
                {
                    await _subscriptions.SubscribeOptionSymbolsAsync(
                        cmd.Symbols, cmd.Exchange,
                        ResolveOptionSymbolUpdateBits(cmd.UpdateBits), ct);
                }
                break;

            case "unsubscribe_options_symbols":
                if (cmd.Symbols is { Count: > 0 } && !string.IsNullOrEmpty(cmd.Exchange))
                {
                    await _subscriptions.UnsubscribeOptionSymbolsAsync(
                        cmd.Symbols, cmd.Exchange,
                        ResolveOptionSymbolUpdateBits(cmd.UpdateBits), ct);
                }
                break;

            case "list_options":
                // Run off the command loop like history_replay: a 30s symbol search
                // must not head-of-line block subscribe/roll commands behind it.
                _ = Task.Run(async () =>
                {
                    try { await HandleListOptions(cmd, ct); }
                    catch (Exception ex)
                    {
                        _log.Error(ex, "{Event}", "nats.list_options_unhandled");
                    }
                }, ct);
                break;

            case "get_front_month":
                _ = Task.Run(async () =>
                {
                    try { await HandleGetFrontMonth(cmd, ct); }
                    catch (Exception ex)
                    {
                        _log.Error(ex, "{Event}", "nats.get_front_month_unhandled");
                    }
                }, ct);
                break;

            case "history_replay":
                await HandleHistoryReplay(cmd, ct);
                break;

            default:
                _log.Warning("{Event} {Action}", "nats.command_unknown", cmd.Action);
                break;
        }
    }

    /// <summary>
    /// On-demand pull of the current front-month contract for one (symbol, exchange)
    /// pair. Sends template=113 with need_updates=false; the matching template=114
    /// reply is republished by the resolver to
    /// <c>rithmic.front_month.{symbol}.{exchange}</c> (forced — bypasses dedupe) so
    /// Python's persistent subscriber receives a fresh message even if the contract
    /// hasn't changed. On timeout we publish an explicit error payload so callers
    /// don't wait the full Python-side timeout.
    /// </summary>
    private async Task HandleGetFrontMonth(BridgeCommand cmd, CancellationToken ct)
    {
        var symbol = cmd.Symbol ?? cmd.Underlying;
        var exchange = cmd.Exchange;

        if (string.IsNullOrEmpty(symbol) || string.IsNullOrEmpty(exchange))
        {
            _log.Warning("{Event} {Cmd}",
                "nats.get_front_month_invalid",
                JsonSerializer.Serialize(cmd, CommandJsonContext.Default.BridgeCommand));
            return;
        }

        _log.Information("{Event} {Symbol} {Exchange}",
            "nats.get_front_month_request", symbol, exchange);

        try
        {
            await _frontMonth.QueryOnceAsync(symbol, exchange, TimeSpan.FromSeconds(10), ct);
            // The resolver's HandleResponse already published to
            // rithmic.front_month.{symbol}.{exchange} with forceRepublish=true.
            // Nothing more to do on the happy path.
        }
        catch (TimeoutException)
        {
            _log.Warning("{Event} {Symbol} {Exchange}",
                "rithmic.front_month_query_timeout", symbol, exchange);
            await PublishFrontMonthError(symbol, exchange, "timeout", ct);
        }
        catch (OperationCanceledException) when (ct.IsCancellationRequested)
        {
            // Shutting down — don't publish error.
        }
        catch (Exception ex)
        {
            _log.Error(ex, "{Event} {Symbol} {Exchange}",
                "rithmic.front_month_query_error", symbol, exchange);
            await PublishFrontMonthError(symbol, exchange, "error", ct);
        }
    }

    private async Task PublishFrontMonthError(
        string symbol, string exchange, string error, CancellationToken ct)
    {
        var subject = $"rithmic.front_month.{symbol}.{exchange}";
        var payload = new FrontMonthErrorPayload
        {
            Symbol = symbol,
            Exchange = exchange,
            Error = error,
            Source = "pull",
            QueriedAtUtc = DateTime.UtcNow.ToString("o"),
        };
        var bytes = JsonSerializer.SerializeToUtf8Bytes(
            payload, CommandJsonContext.Default.FrontMonthErrorPayload);
        try
        {
            await _nats.PublishAsync(subject, bytes, cancellationToken: ct);
        }
        catch (Exception ex)
        {
            _log.Error(ex, "{Event} {Subject}",
                "nats.front_month_error_publish_failed", subject);
        }
    }

    /// <summary>
    /// Discover the authoritative listed-instrument set by running template-109
    /// symbol searches — a CONTAINS search per OG code in <c>option_contracts</c>
    /// (monthly) and a narrow product-code search per weekly code in
    /// <c>option_products</c> — then merge, dedupe by symbol, and publish to
    /// <c>rithmic.options.discovered.{underlying}.{exchange}</c> (keyed by the GC
    /// contract from the command). Python subscribes to that subject before sending
    /// <c>subscribe_options_underlying</c> so no guessed strikes ever hit Rithmic.
    /// </summary>
    private async Task HandleListOptions(BridgeCommand cmd, CancellationToken ct)
    {
        var hasContracts = cmd.OptionContracts is { Count: > 0 };
        var hasProducts = cmd.OptionProducts is { Count: > 0 };
        if (string.IsNullOrEmpty(cmd.Underlying)
            || string.IsNullOrEmpty(cmd.Exchange)
            || (!hasContracts && !hasProducts))
        {
            _log.Warning("{Event} {Cmd}", "nats.list_options_invalid",
                JsonSerializer.Serialize(cmd, CommandJsonContext.Default.BridgeCommand));
            return;
        }

        var collected = new List<DiscoveredInstrument>();
        if (hasContracts)
        {
            foreach (var optionContract in cmd.OptionContracts!)
            {
                try
                {
                    var discovered = await _subscriptions.SearchOptionSymbolsAsync(
                        optionContract, cmd.Exchange!,
                        timeout: TimeSpan.FromSeconds(30), ct);
                    collected.AddRange(discovered);
                }
                catch (TimeoutException)
                {
                    _log.Warning("{Event} {Underlying} {Exchange} {OptionContract}",
                        "rithmic.discovery_timeout",
                        cmd.Underlying, cmd.Exchange, optionContract);
                }
                catch (Exception ex)
                {
                    _log.Error(ex, "{Event} {Underlying} {Exchange} {OptionContract}",
                        "rithmic.discovery_failed",
                        cmd.Underlying, cmd.Exchange, optionContract);
                }
            }
        }

        if (hasProducts)
        {
            foreach (var productCode in cmd.OptionProducts!)
            {
                try
                {
                    var discovered = await _subscriptions.SearchOptionSymbolsAsync(
                        productCode, cmd.Exchange!,
                        timeout: TimeSpan.FromSeconds(30), ct, productCode: productCode);
                    collected.AddRange(discovered);
                }
                catch (TimeoutException)
                {
                    _log.Warning("{Event} {Underlying} {Exchange} {ProductCode}",
                        "rithmic.discovery_timeout",
                        cmd.Underlying, cmd.Exchange, productCode);
                }
                catch (Exception ex)
                {
                    _log.Error(ex, "{Event} {Underlying} {Exchange} {ProductCode}",
                        "rithmic.discovery_failed",
                        cmd.Underlying, cmd.Exchange, productCode);
                }
            }
        }

        var deduped = DedupeBySymbol(collected);
        var merged = FilterDiscoveredInstruments(
            deduped, cmd, DateOnly.FromDateTime(DateTime.UtcNow));

        var expirationDates = merged
            .Select(i => i.Expiration)
            .Where(e => !string.IsNullOrEmpty(e))
            .Distinct()
            .ToList();

        var subject = $"rithmic.options.discovered.{cmd.Underlying}.{cmd.Exchange}";
        var payload = new DiscoveredOptionsPayload
        {
            Underlying = cmd.Underlying!,
            Exchange = cmd.Exchange!,
            ExpirationDates = expirationDates,
            Instruments = merged.Select(i => new DiscoveredInstrumentPayload
            {
                Symbol = i.Symbol,
                Exchange = i.Exchange,
                Underlying = i.Underlying,
                Expiration = i.Expiration,
                InstrumentType = i.InstrumentType,
                PutCallIndicator = i.PutCallIndicator,
                StrikePrice = i.StrikePrice,
                ProductCode = i.ProductCode,
            }).ToList(),
        };

        var bytes = JsonSerializer.SerializeToUtf8Bytes(
            payload, CommandJsonContext.Default.DiscoveredOptionsPayload);
        await _nats.PublishAsync(subject, bytes, cancellationToken: ct);

        _log.Information("{Event} {Subject} {MergedCount} {FilteredCount} {PayloadBytes}",
            "rithmic.discovery_published", subject, deduped.Count, merged.Count, bytes.Length);
    }

    /// <summary>
    /// Collapse discovered instruments to one entry per <c>Symbol</c>, preserving
    /// first-seen order. The monthly CONTAINS searches and the weekly product-code
    /// searches can surface the same listed symbol, so the merged set is deduped
    /// before it is published. Pure and unit-testable.
    /// </summary>
    internal static List<DiscoveredInstrument> DedupeBySymbol(
        IEnumerable<DiscoveredInstrument> instruments)
    {
        var seen = new HashSet<string>(StringComparer.Ordinal);
        var result = new List<DiscoveredInstrument>();
        foreach (var instrument in instruments)
        {
            if (seen.Add(instrument.Symbol))
                result.Add(instrument);
        }
        return result;
    }

    /// <summary>
    /// Pre-filter the deduped instrument set by strike band and days-to-expiry
    /// BEFORE the reply payload is built, so the published JSON stays under the
    /// NATS max_payload. Mirrors Python's <c>_filter_discovered_options</c>
    /// (strike + DTE legs); product allow-listing and symbol parsing stay
    /// Python-only. When no filter fields are present the list is returned
    /// unchanged for backward compatibility. Pure and unit-testable.
    /// </summary>
    internal static List<DiscoveredInstrument> FilterDiscoveredInstruments(
        List<DiscoveredInstrument> instruments, BridgeCommand cmd, DateOnly todayUtc)
    {
        // Strike filter only applies when both spot and band are present and > 0.
        var strikeFilter = cmd.Spot is { } spot && spot > 0
            && cmd.StrikeBandDollars is { } band && band > 0;

        var weeklyProducts = new HashSet<string>(
            cmd.OptionProducts ?? Enumerable.Empty<string>(),
            StringComparer.OrdinalIgnoreCase);

        var result = new List<DiscoveredInstrument>();
        foreach (var instrument in instruments)
        {
            if (strikeFilter)
            {
                if (instrument.StrikePrice <= 0
                    || Math.Abs(instrument.StrikePrice - cmd.Spot!.Value) > cmd.StrikeBandDollars!.Value)
                    continue;
            }

            // Weekly instruments are capped by weekly_max_days_to_expiry, monthly
            // by max_days_to_expiry; each cap applies only when its field is set.
            var isWeekly = !string.IsNullOrEmpty(instrument.ProductCode)
                && weeklyProducts.Contains(instrument.ProductCode);
            var cap = isWeekly ? cmd.WeeklyMaxDaysToExpiry : cmd.MaxDaysToExpiry;

            if (cap is { } maxDte)
            {
                // expiration is YYYYMMDD; keep when empty/unparseable (lenient).
                var exp = (instrument.Expiration ?? string.Empty).Trim();
                if (exp.Length >= 8
                    && DateOnly.TryParseExact(exp[..8], "yyyyMMdd", out var expDate))
                {
                    var dte = expDate.DayNumber - todayUtc.DayNumber;
                    if (dte < 0 || dte > maxDte)
                        continue;
                }
            }

            result.Add(instrument);
        }
        return result;
    }

    /// <summary>
    /// Honour a Python-side <c>history_replay</c> request: open a HISTORY_PLANT
    /// connection via <see cref="HistoryPlantClient"/>, replay bars (time bars
    /// primary, tick bars fallback) in the requested time window, and publish
    /// bars + final status to NATS.
    ///
    /// Runs the replay on a background <see cref="Task.Run"/> so the
    /// command listener loop is never blocked. The replay publishes its
    /// own completion status to <c>rithmic.history.status</c>, which is
    /// what Python waits on.
    /// </summary>
    private Task HandleHistoryReplay(BridgeCommand cmd, CancellationToken ct)
    {
        if (_history == null)
        {
            _log.Warning("{Event}", "rithmic.history_replay_unavailable");
            return Task.CompletedTask;
        }

        if (string.IsNullOrEmpty(cmd.Symbol)
            || string.IsNullOrEmpty(cmd.Exchange)
            || string.IsNullOrEmpty(cmd.RequestId)
            || cmd.StartSsboe is null
            || cmd.FinishSsboe is null)
        {
            _log.Warning("{Event} {Cmd}", "rithmic.history_replay_invalid",
                JsonSerializer.Serialize(cmd, CommandJsonContext.Default.BridgeCommand));
            return Task.CompletedTask;
        }

        var minutes = cmd.BarPeriodMinutes is { } m && m > 0 ? m : 1;
        var seconds = cmd.BarPeriodSeconds is { } s && s > 0 ? s : 1;
        var timeoutSeconds = cmd.TimeoutSeconds is { } t && t > 0 ? t : 60;
        var requestId = cmd.RequestId!;
        var symbol = cmd.Symbol!;
        var exchange = cmd.Exchange!;
        var startSsboe = cmd.StartSsboe!.Value;
        var finishSsboe = cmd.FinishSsboe!.Value;
        if (!TryParseHistoryBarKind(cmd.BarKind, out var barKind))
        {
            _log.Warning("{Event} {RequestId} {BarKind}",
                "rithmic.history_replay_invalid_bar_kind", requestId, cmd.BarKind ?? string.Empty);
            return Task.CompletedTask;
        }

        _ = Task.Run(async () =>
        {
            try
            {
                await _history.ReplayHistoryAsync(
                    requestId,
                    symbol,
                    exchange,
                    startSsboe,
                    finishSsboe,
                    barKind,
                    minutes,
                    seconds,
                    TimeSpan.FromSeconds(timeoutSeconds),
                    ct);
            }
            catch (Exception ex)
            {
                _log.Error(ex, "{Event} {RequestId}",
                    "rithmic.history_replay_unhandled", requestId);
            }
        }, ct);

        return Task.CompletedTask;
    }

    internal static bool TryParseHistoryBarKind(string? raw, out HistoryBarKind kind)
    {
        switch ((raw ?? "minute").Trim().ToLowerInvariant())
        {
            case "minute":
                kind = HistoryBarKind.Minute;
                return true;
            case "second":
                kind = HistoryBarKind.Second;
                return true;
            case "daily":
                kind = HistoryBarKind.Daily;
                return true;
            case "volume_profile":
                kind = HistoryBarKind.VolumeProfile;
                return true;
            default:
                kind = default;
                return false;
        }
    }

    public async ValueTask DisposeAsync()
    {
        if (_disposed) return;
        _disposed = true;

        _cts?.Cancel();
        _cts?.Dispose();

        if (_listenTask != null)
        {
            try { await _listenTask; } catch { /* shutdown */ }
        }
    }
}

/// <summary>
/// JSON command schema for rithmic.command subject.
/// </summary>
internal sealed class BridgeCommand
{
    [JsonPropertyName("action")]
    public string? Action { get; set; }

    [JsonPropertyName("symbol")]
    public string? Symbol { get; set; }

    [JsonPropertyName("exchange")]
    public string? Exchange { get; set; }

    [JsonPropertyName("data_types")]
    public List<string>? DataTypes { get; set; }

    [JsonPropertyName("old_symbol")]
    public string? OldSymbol { get; set; }

    [JsonPropertyName("new_symbol")]
    public string? NewSymbol { get; set; }

    // reseed command field: milliseconds to wait between the UNSUBSCRIBE and the
    // SUBSCRIBE frames. Absent, null or 0 sends them back to back.
    //
    // Nullable like every other optional numeric here, and for a reason the type
    // alone does not show: the parse runs upstream of DispatchCommand, so a value
    // this type cannot hold drops the WHOLE command as nats.command_parse_error
    // rather than just the field. As a bare int, an explicit "delay_ms": null
    // silently swallowed the reseed, which is what a Python publisher sends for a
    // setting that is None. C1 gate 1, minor m1. The plan's frozen spec cell says
    // `public int DelayMs`; this deviates from it deliberately.
    [JsonPropertyName("delay_ms")]
    public int? DelayMs { get; set; }

    // list_options command fields
    [JsonPropertyName("underlying")]
    public string? Underlying { get; set; }

    [JsonPropertyName("option_contracts")]
    public List<string>? OptionContracts { get; set; }

    // Optional weekly product codes — one narrow product-code search each.
    [JsonPropertyName("option_products")]
    public List<string>? OptionProducts { get; set; }

    // Optional list_options pre-filter fields — when present the bridge filters
    // the discovered instruments before building the reply payload (keeps it
    // under the NATS max_payload). All optional for backward compatibility.
    [JsonPropertyName("spot")]
    public double? Spot { get; set; }

    [JsonPropertyName("strike_band_dollars")]
    public double? StrikeBandDollars { get; set; }

    [JsonPropertyName("max_days_to_expiry")]
    public int? MaxDaysToExpiry { get; set; }

    [JsonPropertyName("weekly_max_days_to_expiry")]
    public int? WeeklyMaxDaysToExpiry { get; set; }

    // subscribe_options_underlying / unsubscribe_options_underlying command field
    [JsonPropertyName("expiration_date")]
    public string? ExpirationDate { get; set; }

    // subscribe_options_symbols / unsubscribe_options_symbols command field: the
    // explicit option symbols to subscribe one at a time, rather than a chain.
    [JsonPropertyName("symbols")]
    public List<string>? Symbols { get; set; }

    // Optional Rithmic UpdateBits for subscribe_options_underlying. Absent keeps
    // the LAST_TRADE | BBO | OPEN_INTEREST default; a trade-only consumer sends
    // 2049 to shed the quote firehose. Nullable for the DelayMs reason above and
    // not merely for symmetry: the parse runs upstream of DispatchCommand, so a
    // bare uint turns an explicit "update_bits": null - which is what a Python
    // publisher sends for a setting that is None - into a dropped SUBSCRIBE.
    [JsonPropertyName("update_bits")]
    public uint? UpdateBits { get; set; }

    // history_replay command fields
    [JsonPropertyName("request_id")]
    public string? RequestId { get; set; }

    [JsonPropertyName("start_ssboe")]
    public long? StartSsboe { get; set; }

    [JsonPropertyName("finish_ssboe")]
    public long? FinishSsboe { get; set; }

    [JsonPropertyName("bar_period_minutes")]
    public int? BarPeriodMinutes { get; set; }

    [JsonPropertyName("bar_kind")]
    public string? BarKind { get; set; }

    [JsonPropertyName("bar_period_seconds")]
    public int? BarPeriodSeconds { get; set; }

    [JsonPropertyName("timeout_seconds")]
    public int? TimeoutSeconds { get; set; }
}

/// <summary>
/// Payload published to <c>rithmic.options.discovered.{underlying}.{exchange}</c>
/// in response to a <c>list_options</c> command.
/// </summary>
internal sealed class DiscoveredOptionsPayload
{
    [JsonPropertyName("underlying")]
    public string Underlying { get; set; } = string.Empty;

    [JsonPropertyName("exchange")]
    public string Exchange { get; set; } = string.Empty;

    [JsonPropertyName("expiration_dates")]
    public List<string> ExpirationDates { get; set; } = new();

    [JsonPropertyName("instruments")]
    public List<DiscoveredInstrumentPayload> Instruments { get; set; } = new();
}

internal sealed class DiscoveredInstrumentPayload
{
    [JsonPropertyName("symbol")]
    public string Symbol { get; set; } = string.Empty;

    [JsonPropertyName("exchange")]
    public string Exchange { get; set; } = string.Empty;

    [JsonPropertyName("underlying")]
    public string Underlying { get; set; } = string.Empty;

    [JsonPropertyName("expiration")]
    public string Expiration { get; set; } = string.Empty;

    [JsonPropertyName("instrument_type")]
    public string InstrumentType { get; set; } = string.Empty;

    [JsonPropertyName("put_call_indicator")]
    public string PutCallIndicator { get; set; } = string.Empty;

    [JsonPropertyName("strike_price")]
    public double StrikePrice { get; set; }

    [JsonPropertyName("product_code")]
    public string ProductCode { get; set; } = string.Empty;
}

/// <summary>
/// Error payload published to <c>rithmic.front_month.{symbol}.{exchange}</c>
/// when a pull fails (timeout, exception). Shaped to be a strict subset of
/// FrontMonthPayload so Python consumers can use a single decoder — the
/// presence of <c>error</c> + null <c>trading_symbol</c> signals the failure.
/// </summary>
internal sealed class FrontMonthErrorPayload
{
    [JsonPropertyName("symbol")]
    public string Symbol { get; set; } = string.Empty;

    [JsonPropertyName("exchange")]
    public string Exchange { get; set; } = string.Empty;

    [JsonPropertyName("trading_symbol")]
    public string? TradingSymbol { get; set; }

    [JsonPropertyName("error")]
    public string Error { get; set; } = string.Empty;

    [JsonPropertyName("source")]
    public string Source { get; set; } = string.Empty;

    [JsonPropertyName("queried_at_utc")]
    public string QueriedAtUtc { get; set; } = string.Empty;
}

[JsonSerializable(typeof(BridgeCommand))]
[JsonSerializable(typeof(DiscoveredOptionsPayload))]
[JsonSerializable(typeof(DiscoveredInstrumentPayload))]
[JsonSerializable(typeof(FrontMonthErrorPayload))]
internal partial class CommandJsonContext : JsonSerializerContext { }
