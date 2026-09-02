using Google.Protobuf;
using Rti;
using Serilog;

namespace BookSmart.Rithmic;

/// <summary>
/// Normalised instrument record returned by SearchOptionSymbolsAsync.
/// </summary>
public sealed record DiscoveredInstrument(
    string Symbol,
    string Exchange,
    string Underlying,
    string Expiration,
    string InstrumentType,
    string PutCallIndicator,
    double StrikePrice,
    string ProductCode);

/// <summary>
/// Manages market data subscriptions — sends RequestMarketDataUpdate (100)
/// and RequestDepthByOrderUpdates (117) for configured symbols, plus
/// RequestSearchSymbols (109) for option chain discovery and
/// RequestMarketDataUpdateByUnderlying (105) for whole-chain option streaming.
/// </summary>
public sealed class SubscriptionManager
{
    private readonly ILogger _log = Log.ForContext<SubscriptionManager>();
    private readonly Func<byte[], CancellationToken, Task> _sendFrame;
    private readonly Func<bool>? _isConnected;

    // LastTrade + BBO + OrderBook. Shared by the subscribe and the unsubscribe
    // because template 100 requires update_bits on BOTH: an unsubscribe that
    // omits it is rejected with rp_code "1010, update bits field is missing" and
    // Rithmic keeps the stream, while UnsubscribeMarketData drops its local key
    // regardless, so the bridge believes a subscription is released that is not.
    // Held as one constant rather than computed at each site so the two cannot
    // drift apart, which is the state that produced the defect. See §53.
    private const uint MarketDataUpdateBits =
        (uint)RequestMarketDataUpdate.Types.UpdateBits.LastTrade |
        (uint)RequestMarketDataUpdate.Types.UpdateBits.Bbo |
        (uint)RequestMarketDataUpdate.Types.UpdateBits.OrderBook;

    // Sent-on-this-connection dedup sets (cleared by ClearAll on reconnect) and the
    // desired (commanded) sets that SURVIVE a reconnect so every runtime-added
    // symbol / rolled front-month is replayed. All guarded by _subsLock.
    private readonly object _subsLock = new();
    private readonly HashSet<string> _activeSubscriptions = new();
    private readonly HashSet<string> _activeMboSubscriptions = new();
    private readonly Dictionary<string, (string Symbol, string Exchange)> _desiredFutures = new();
    private readonly Dictionary<string, (string Symbol, string Exchange)> _desiredMbo = new();

    // By-underlying option subscriptions (template 105) keyed
    // underlying:exchange:expiration. Survives ClearAll() so it can be re-sent
    // verbatim after a reconnect via ResubscribeByUnderlyingAsync.
    private readonly object _byUnderlyingLock = new();
    private readonly Dictionary<string, (string Underlying, string Exchange,
        string Expiration, uint UpdateBits)> _byUnderlyingSubs = new();

    // Per-symbol option subscriptions (template 100) keyed symbol:exchange. Same
    // contract as _byUnderlyingSubs: survives ClearAll() and is replayed by
    // ResubscribeOptionSymbolsAsync. See that method for why it lives here.
    private readonly object _optionSymbolLock = new();
    private readonly Dictionary<string, (string Symbol, string Exchange, uint UpdateBits)>
        _optionSymbolSubs = new();

    // Pending symbol-search requests keyed by correlation id (echoed via user_msg).
    // MessageRouter appends instruments as each 110 arrives and completes the TCS
    // on the frame carrying a non-empty rp_code (mid-frames carry rq_handler_rp_code).
    private readonly object _searchLock = new();
    private readonly Dictionary<string, (
        TaskCompletionSource<List<DiscoveredInstrument>> Tcs,
        List<DiscoveredInstrument> Instruments)> _pendingSearches = new();
    private long _nextCorrId;

    public SubscriptionManager(
        Func<byte[], CancellationToken, Task> sendFrame,
        Func<bool>? isConnected = null)
    {
        _sendFrame = sendFrame;
        _isConnected = isConnected;
    }

    /// <summary>
    /// Send a frame, and undo the local state that recorded it if the send throws.
    /// </summary>
    /// <remarks>
    /// Every subscribe and unsubscribe mutates its bookkeeping under a lock and
    /// then awaits the send. The mutation has to come first, because it is what
    /// makes the dedup guards atomic: moving it after the send would let two
    /// concurrent calls both decide they were the first and both transmit. That
    /// ordering leaves one hole, which this closes: a send that throws never
    /// reached Rithmic, so any state describing it is a belief about the remote
    /// that the remote does not share, and nothing downstream would ever notice.
    /// The subscribe side is the worse half, because the dedup guard then reads
    /// that state and short-circuits, so a single dropped frame keeps a symbol
    /// dark until the next reconnect instead of being retried.
    ///
    /// Only the belief is rolled back, never the recorded intent. After a failed
    /// unsubscribe the intent to unsubscribe still stands, and after a failed
    /// subscribe the intent to subscribe still stands and is exactly what the
    /// reconnect replay uses to recover, so <c>_desiredFutures</c> and
    /// <c>_desiredMbo</c> are deliberately left alone by every caller here.
    ///
    /// The exception is rethrown: the caller asked for something that did not
    /// happen. This does NOT cover a frame that was sent and then rejected by
    /// Rithmic, which needs the response attributed back to its request. See
    /// docs/heatmap-feasibility.md §56.
    /// </remarks>
    private static async Task SendOrRollbackAsync(Func<Task> send, Action rollback)
    {
        try
        {
            await send();
        }
        catch
        {
            rollback();
            throw;
        }
    }

    public async Task SubscribeMarketData(string symbol, string exchange, CancellationToken ct)
    {
        var key = $"{symbol}:{exchange}";
        bool alreadySent;
        lock (_subsLock)
        {
            _desiredFutures[key] = (symbol, exchange);
            alreadySent = !_activeSubscriptions.Add(key);
        }
        if (alreadySent)
        {
            _log.Debug("{Event} {Symbol} {Exchange}", "rithmic.already_subscribed", symbol, exchange);
            return;
        }

        var request = new RequestMarketDataUpdate
        {
            TemplateId = 100,
            Symbol = symbol,
            Exchange = exchange,
            Request = RequestMarketDataUpdate.Types.Request.Subscribe,
            UpdateBits = MarketDataUpdateBits,
        };

        await SendOrRollbackAsync(
            () => _sendFrame(request.ToByteArray(), ct),
            () => { lock (_subsLock) _activeSubscriptions.Remove(key); });
        _log.Information("{Event} {Symbol} {Exchange} {UpdateBits}",
            "rithmic.subscribe_market_data", symbol, exchange, MarketDataUpdateBits);
    }

    public async Task SubscribeDepthByOrder(string symbol, string exchange, CancellationToken ct)
    {
        var key = $"mbo:{symbol}:{exchange}";
        var desiredKey = $"{symbol}:{exchange}";
        bool alreadySent;
        lock (_subsLock)
        {
            _desiredMbo[desiredKey] = (symbol, exchange);
            alreadySent = !_activeMboSubscriptions.Add(key);
        }
        if (alreadySent)
        {
            _log.Debug("{Event} {Symbol} {Exchange}", "rithmic.mbo_already_subscribed", symbol, exchange);
            return;
        }

        // depth_price is deliberately LEFT UNSET. It is proto2-optional here, so
        // assigning 0.0 sets the has-bit and puts `depth_price: 0` on the wire —
        // whereas the pre-bridge async_rithmic path, which is the only path this
        // account is recorded as having received MBO on, compiles the request
        // from a proto3 descriptor that drops scalar defaults and therefore sent
        // NO depth_price for the same `depth_price=0.0` call. Rithmic accepted
        // our request with rp_code 0 and then sent zero template-160 messages.
        // UnsubscribeDepthByOrder has always omitted the field; this makes the
        // pair agree. See docs/heatmap-feasibility.md §17.
        var request = new RequestDepthByOrderUpdates
        {
            TemplateId = 117,
            Symbol = symbol,
            Exchange = exchange,
            Request = RequestDepthByOrderUpdates.Types.Request.Subscribe,
        };

        await SendOrRollbackAsync(
            () => _sendFrame(request.ToByteArray(), ct),
            () => { lock (_subsLock) _activeMboSubscriptions.Remove(key); });
        _log.Information("{Event} {Symbol} {Exchange}",
            "rithmic.subscribe_depth_by_order", symbol, exchange);
    }

    public async Task UnsubscribeMarketData(string symbol, string exchange, CancellationToken ct)
    {
        var key = $"{symbol}:{exchange}";
        bool wasActive;
        lock (_subsLock)
        {
            _desiredFutures.Remove(key);
            wasActive = _activeSubscriptions.Remove(key);
        }
        if (!wasActive) return;

        var request = new RequestMarketDataUpdate
        {
            TemplateId = 100,
            Symbol = symbol,
            Exchange = exchange,
            Request = RequestMarketDataUpdate.Types.Request.Unsubscribe,
            UpdateBits = MarketDataUpdateBits,
        };

        await SendOrRollbackAsync(
            () => _sendFrame(request.ToByteArray(), ct),
            () => { lock (_subsLock) _activeSubscriptions.Add(key); });
        _log.Information("{Event} {Symbol} {Exchange} {UpdateBits}",
            "rithmic.unsubscribe_market_data", symbol, exchange, MarketDataUpdateBits);
    }

    /// <summary>
    /// Drop a market-data stream and immediately re-ask for it, so Rithmic owes a
    /// fresh SNAPSHOT_IMAGE on a symbol this connection is already carrying.
    /// </summary>
    /// <remarks>
    /// A bare re-subscribe cannot do this: <see cref="SubscribeMarketData"/>
    /// returns before it builds a frame when the key is already in
    /// <c>_activeSubscriptions</c>, so nothing reaches the wire, and a stream
    /// Rithmic never stopped sending is owed no image.
    ///
    /// Neither can a call to <see cref="UnsubscribeMarketData"/> followed by a
    /// subscribe. That method also removes the key from <c>_desiredFutures</c>,
    /// deliberately, because a real unsubscribe records the INTENT to stop
    /// wanting the symbol, and the rollback restores only the belief. A reseed
    /// carries no such intent: the desired state is unchanged throughout, so this
    /// method never touches <c>_desiredFutures</c> or <c>_desiredMbo</c> and a
    /// reconnect landing anywhere inside the sequence replays correctly.
    ///
    /// On a symbol this connection does not hold there is nothing to drop, so the
    /// unsubscribe leg is skipped and the reseed degenerates to a plain subscribe.
    ///
    /// <paramref name="delayMs"/> is the gap between the two frames. It sits
    /// inside one bridge-side action, so nothing outside the bridge can insert
    /// it; it exists so the deciding measurement can be re-run with a gap and no
    /// rebuild. MBO is untouched: it is a separate subscription (template 117)
    /// and does not carry the book image.
    /// </remarks>
    public async Task ReseedMarketData(string symbol, string exchange, int delayMs, CancellationToken ct)
    {
        var key = $"{symbol}:{exchange}";
        bool wasActive;
        lock (_subsLock) wasActive = _activeSubscriptions.Remove(key);

        if (wasActive)
        {
            await SendOrRollbackAsync(
                () => SendMarketDataRequestAsync(
                    symbol, exchange, RequestMarketDataUpdate.Types.Request.Unsubscribe, ct),
                () => { lock (_subsLock) _activeSubscriptions.Add(key); });

            if (delayMs > 0) await Task.Delay(delayMs, ct);
        }

        // Record the subscription before the send, for the reason SendOrRollbackAsync
        // documents: the mutation is what makes the dedup guard atomic, and the
        // rollback is what stops a send that threw from being remembered.
        lock (_subsLock) _activeSubscriptions.Add(key);
        await SendOrRollbackAsync(
            () => SendMarketDataRequestAsync(
                symbol, exchange, RequestMarketDataUpdate.Types.Request.Subscribe, ct),
            () => { lock (_subsLock) _activeSubscriptions.Remove(key); });

        _log.Information("{Event} {Symbol} {Exchange} {UpdateBits}",
            "rithmic.reseed_market_data", symbol, exchange, MarketDataUpdateBits);
    }

    private Task SendMarketDataRequestAsync(
        string symbol, string exchange,
        RequestMarketDataUpdate.Types.Request request, CancellationToken ct)
    {
        var msg = new RequestMarketDataUpdate
        {
            TemplateId = 100,
            Symbol = symbol,
            Exchange = exchange,
            Request = request,
            UpdateBits = MarketDataUpdateBits,
        };
        return _sendFrame(msg.ToByteArray(), ct);
    }

    public async Task UnsubscribeDepthByOrder(string symbol, string exchange, CancellationToken ct)
    {
        var key = $"mbo:{symbol}:{exchange}";
        var desiredKey = $"{symbol}:{exchange}";
        bool wasActive;
        lock (_subsLock)
        {
            _desiredMbo.Remove(desiredKey);
            wasActive = _activeMboSubscriptions.Remove(key);
        }
        if (!wasActive) return;

        var request = new RequestDepthByOrderUpdates
        {
            TemplateId = 117,
            Symbol = symbol,
            Exchange = exchange,
            Request = RequestDepthByOrderUpdates.Types.Request.Unsubscribe,
        };

        await SendOrRollbackAsync(
            () => _sendFrame(request.ToByteArray(), ct),
            () => { lock (_subsLock) _activeMboSubscriptions.Add(key); });
        _log.Information("{Event} {Symbol} {Exchange}",
            "rithmic.unsubscribe_depth_by_order", symbol, exchange);
    }

    /// <summary>
    /// Subscribe to a whole option chain via RequestMarketDataUpdateByUnderlying
    /// (template 105). One request streams BBO, trades (with aggressor) and — when
    /// requested via update_bits — open interest for every listed option on the
    /// underlying/expiration. The subscription is recorded in <c>_byUnderlyingSubs</c>
    /// (keyed underlying:exchange:expiration) so it can be re-sent after reconnect.
    /// </summary>
    public async Task SubscribeOptionsByUnderlyingAsync(
        string underlying, string exchange, string expirationYYYYMMDD, uint updateBits,
        CancellationToken ct)
    {
        var key = $"{underlying}:{exchange}:{expirationYYYYMMDD}";
        // Capture what was there rather than rolling back with a bare Remove: this
        // is an indexer assignment, so re-subscribing a chain that is already
        // registered overwrites an entry Rithmic still holds, and removing it on a
        // failed send would strand that chain with no local record of it.
        (string Underlying, string Exchange, string Expiration, uint UpdateBits)? previous;
        lock (_byUnderlyingLock)
        {
            previous = _byUnderlyingSubs.TryGetValue(key, out var existing) ? existing : null;
            _byUnderlyingSubs[key] = (underlying, exchange, expirationYYYYMMDD, updateBits);
        }

        await SendOrRollbackAsync(
            () => SendByUnderlyingRequestAsync(
                underlying, exchange, expirationYYYYMMDD, updateBits,
                RequestMarketDataUpdateByUnderlying.Types.Request.Subscribe, ct),
            () =>
            {
                lock (_byUnderlyingLock)
                {
                    if (previous is { } prior) _byUnderlyingSubs[key] = prior;
                    else _byUnderlyingSubs.Remove(key);
                }
            });

        _log.Information("{Event} {Underlying} {Exchange} {Expiration} {UpdateBits} {ActiveCount}",
            "rithmic.subscribe_options_by_underlying",
            underlying, exchange, expirationYYYYMMDD, updateBits, ActiveOptionSubscriptionCount);
    }

    /// <summary>
    /// Unsubscribe a whole option chain (template 105) and drop it from the
    /// by-underlying registry so it is not re-sent on the next reconnect.
    /// </summary>
    public async Task UnsubscribeOptionsByUnderlyingAsync(
        string underlying, string exchange, string expirationYYYYMMDD, CancellationToken ct)
    {
        var key = $"{underlying}:{exchange}:{expirationYYYYMMDD}";
        (string Underlying, string Exchange, string Expiration, uint UpdateBits) removed;
        lock (_byUnderlyingLock)
        {
            if (!_byUnderlyingSubs.TryGetValue(key, out removed)) return;
            _byUnderlyingSubs.Remove(key);
        }

        await SendOrRollbackAsync(
            () => SendByUnderlyingRequestAsync(
                underlying, exchange, expirationYYYYMMDD, removed.UpdateBits,
                RequestMarketDataUpdateByUnderlying.Types.Request.Unsubscribe, ct),
            () => { lock (_byUnderlyingLock) _byUnderlyingSubs[key] = removed; });

        _log.Information("{Event} {Underlying} {Exchange} {Expiration}",
            "rithmic.unsubscribe_options_by_underlying", underlying, exchange, expirationYYYYMMDD);
    }

    /// <summary>
    /// Re-send every registered by-underlying option subscription. Called after a
    /// reconnect once the futures/front-month subscriptions have been restored.
    /// </summary>
    public async Task ResubscribeByUnderlyingAsync(CancellationToken ct)
    {
        List<(string Underlying, string Exchange, string Expiration, uint UpdateBits)> entries;
        lock (_byUnderlyingLock)
            entries = _byUnderlyingSubs.Values.ToList();

        if (entries.Count == 0) return;

        _log.Information("{Event} {Count}", "rithmic.options_resubscribe", entries.Count);
        foreach (var e in entries)
        {
            await SendByUnderlyingRequestAsync(
                e.Underlying, e.Exchange, e.Expiration, e.UpdateBits,
                RequestMarketDataUpdateByUnderlying.Types.Request.Subscribe, ct);
        }
    }

    private async Task SendByUnderlyingRequestAsync(
        string underlying, string exchange, string expirationYYYYMMDD, uint updateBits,
        RequestMarketDataUpdateByUnderlying.Types.Request request, CancellationToken ct)
    {
        var msg = new RequestMarketDataUpdateByUnderlying
        {
            TemplateId = 105,
            UnderlyingSymbol = underlying,
            Exchange = exchange,
            ExpirationDate = expirationYYYYMMDD,
            Request = request,
            UpdateBits = updateBits,
        };

        await _sendFrame(msg.ToByteArray(), ct);
    }

    /// <summary>
    /// Subscribe named option symbols one at a time via RequestMarketDataUpdate
    /// (template 100) with caller-supplied bits, so a chain can run without BBO
    /// while chosen strikes still quote. Each symbol is recorded for replay before
    /// its frame goes out and rolled back if that send throws, so the registry
    /// only ever claims what actually reached the wire.
    /// </summary>
    public async Task SubscribeOptionSymbolsAsync(
        IReadOnlyList<string> symbols, string exchange, uint updateBits, CancellationToken ct)
    {
        if (symbols.Count == 0) return;

        foreach (var symbol in symbols)
        {
            var key = $"{symbol}:{exchange}";
            (string Symbol, string Exchange, uint UpdateBits)? previous;
            lock (_optionSymbolLock)
            {
                previous = _optionSymbolSubs.TryGetValue(key, out var existing) ? existing : null;
                _optionSymbolSubs[key] = (symbol, exchange, updateBits);
            }

            await SendOrRollbackAsync(
                () => SendOptionSymbolRequestAsync(
                    symbol, exchange, updateBits,
                    RequestMarketDataUpdate.Types.Request.Subscribe, ct),
                () =>
                {
                    lock (_optionSymbolLock)
                    {
                        if (previous is { } prior) _optionSymbolSubs[key] = prior;
                        else _optionSymbolSubs.Remove(key);
                    }
                });
        }

        _log.Information("{Event} {Request} {Count} {Exchange} {UpdateBits}",
            "rithmic.option_symbols_market_data",
            RequestMarketDataUpdate.Types.Request.Subscribe, symbols.Count, exchange, updateBits);
    }

    /// <summary>
    /// Unsubscribe named option symbols (template 100). The bits are required on
    /// an unsubscribe too, per the MarketDataUpdateBits note above, and the mask
    /// used is the RECORDED one rather than the caller's: a live probe on
    /// 2026-09-01 cleared bits-2 registrations at 2049 and left a residual
    /// trickle on three of ten symbols. An unrecorded symbol falls back to the
    /// caller's mask instead of being swallowed, because Rithmic may hold a
    /// subscription this registry does not.
    /// </summary>
    public async Task UnsubscribeOptionSymbolsAsync(
        IReadOnlyList<string> symbols, string exchange, uint updateBits, CancellationToken ct)
    {
        if (symbols.Count == 0) return;

        var known = 0;
        foreach (var symbol in symbols)
        {
            var key = $"{symbol}:{exchange}";
            (string Symbol, string Exchange, uint UpdateBits)? removed;
            lock (_optionSymbolLock)
            {
                removed = _optionSymbolSubs.TryGetValue(key, out var existing) ? existing : null;
                _optionSymbolSubs.Remove(key);
            }
            if (removed is not null) known++;

            await SendOrRollbackAsync(
                () => SendOptionSymbolRequestAsync(
                    symbol, exchange, removed?.UpdateBits ?? updateBits,
                    RequestMarketDataUpdate.Types.Request.Unsubscribe, ct),
                () =>
                {
                    lock (_optionSymbolLock)
                    {
                        if (removed is { } prior) _optionSymbolSubs[key] = prior;
                    }
                });
        }

        // Known below Count means the caller believes symbols are subscribed that
        // this bridge never sent, which is the drift signal worth alerting on.
        _log.Information("{Event} {Request} {Count} {Known} {Exchange}",
            "rithmic.option_symbols_market_data",
            RequestMarketDataUpdate.Types.Request.Unsubscribe, symbols.Count, known, exchange);
    }

    private Task SendOptionSymbolRequestAsync(
        string symbol, string exchange, uint updateBits,
        RequestMarketDataUpdate.Types.Request request, CancellationToken ct)
    {
        var msg = new RequestMarketDataUpdate
        {
            TemplateId = 100,
            Symbol = symbol,
            Exchange = exchange,
            Request = request,
            UpdateBits = updateBits,
        };
        return _sendFrame(msg.ToByteArray(), ct);
    }

    /// <summary>
    /// Re-send every recorded per-symbol option subscription after a reconnect.
    ///
    /// This registry lives here rather than in Python because the two sides see
    /// different events: the bridge replays on every Rithmic SOCKET reconnect
    /// with its process alive, while Python only replays on a bridge PROCESS
    /// restart, which it detects from uptime_seconds in rithmic.status. Holding
    /// it in Python alone would drop in-band BBO on every socket reconnect while
    /// trades and open interest kept flowing, leaving every liveness check green
    /// through a silent quote blackout.
    /// </summary>
    public async Task ResubscribeOptionSymbolsAsync(CancellationToken ct)
    {
        List<(string Symbol, string Exchange, uint UpdateBits)> entries;
        lock (_optionSymbolLock) entries = _optionSymbolSubs.Values.ToList();
        if (entries.Count == 0) return;

        _log.Information("{Event} {Count}", "rithmic.option_symbols_resubscribe", entries.Count);

        foreach (var entry in entries)
        {
            await SendOptionSymbolRequestAsync(
                entry.Symbol, entry.Exchange, entry.UpdateBits,
                RequestMarketDataUpdate.Types.Request.Subscribe, ct);
        }
    }

    /// <summary>Per-symbol option subscriptions believed live at Rithmic.</summary>
    public int ActiveOptionSymbolSubscriptionCount
    {
        get { lock (_optionSymbolLock) return _optionSymbolSubs.Count; }
    }

    /// <summary>
    /// Clear the sent-on-this-connection dedup sets so subscriptions are re-sent
    /// after reconnect. The DESIRED futures/MBO registries and BOTH option
    /// registries deliberately SURVIVE this call — they are re-applied by
    /// <see cref="ResubscribeFuturesAsync"/>, <see cref="ResubscribeByUnderlyingAsync"/>
    /// and <see cref="ResubscribeOptionSymbolsAsync"/>.
    /// </summary>
    public void ClearAll()
    {
        lock (_subsLock)
        {
            _activeSubscriptions.Clear();
            _activeMboSubscriptions.Clear();
        }
        _log.Information("{Event}", "rithmic.subscriptions_cleared");
    }

    /// <summary>
    /// Replay every runtime-commanded futures + MBO subscription (the desired sets,
    /// which survive ClearAll) after a reconnect so a symbol added by NATS command or
    /// a front-month roll is not lost. Each replay goes through the normal Subscribe
    /// path, so the active(sent) dedup means config instruments already re-sent by the
    /// connection loop are skipped and only the extras are re-sent.
    /// </summary>
    public async Task ResubscribeFuturesAsync(CancellationToken ct)
    {
        List<(string Symbol, string Exchange)> futures;
        List<(string Symbol, string Exchange)> mbo;
        lock (_subsLock)
        {
            futures = _desiredFutures.Values.ToList();
            mbo = _desiredMbo.Values.ToList();
        }

        if (futures.Count == 0 && mbo.Count == 0) return;

        _log.Information("{Event} {FuturesCount} {MboCount}",
            "rithmic.futures_resubscribe", futures.Count, mbo.Count);
        foreach (var (symbol, exchange) in futures)
            await SubscribeMarketData(symbol, exchange, ct);
        foreach (var (symbol, exchange) in mbo)
            await SubscribeDepthByOrder(symbol, exchange, ct);
    }

    /// <summary>
    /// Snapshot of the active MBO subscription keys, taken under the subscription
    /// lock so a concurrent Add/Remove cannot corrupt an enumerating reader.
    /// </summary>
    public IReadOnlySet<string> ActiveMboSubscriptions
    {
        get { lock (_subsLock) return new HashSet<string>(_activeMboSubscriptions); }
    }

    public int ActiveOptionSubscriptionCount
    {
        get { lock (_byUnderlyingLock) return _byUnderlyingSubs.Count; }
    }

    // ─── Option chain discovery via RequestSearchSymbols (109) ───

    /// <summary>
    /// Search Rithmic for the listed option symbols whose name contains
    /// <paramref name="searchText"/> (an OG contract code such as "OGQ6") on the
    /// given exchange. Returns the parsed call/put records for the whole chain.
    ///
    /// The ticker plant answers asynchronously on the live market-data websocket:
    /// one template=110 frame per matching symbol — mid-stream frames carry
    /// rq_handler_rp_code, and the collection ends on the frame carrying a
    /// non-empty rp_code. The handler in MessageRouter appends each 110 to the
    /// pending-request list and completes the TaskCompletionSource on that
    /// end-frame.
    /// </summary>
    public async Task<List<DiscoveredInstrument>> SearchOptionSymbolsAsync(
        string searchText,
        string exchange,
        TimeSpan? timeout,
        CancellationToken ct,
        string? productCode = null)
    {
        // Fail fast when Rithmic is not connected: the 109 frame would be silently
        // dropped by the sender and the caller would wait out the full timeout for a
        // reply that can never arrive. Complete exceptionally up front instead.
        if (_isConnected != null && !_isConnected())
        {
            throw new InvalidOperationException(
                $"Not connected to Rithmic; cannot search {searchText} {exchange}");
        }

        var corrId = $"search-{Interlocked.Increment(ref _nextCorrId)}";
        var tcs = new TaskCompletionSource<List<DiscoveredInstrument>>(
            TaskCreationOptions.RunContinuationsAsynchronously);
        var list = new List<DiscoveredInstrument>();

        lock (_searchLock)
            _pendingSearches[corrId] = (tcs, list);

        try
        {
            var request = new RequestSearchSymbols
            {
                TemplateId = 109,
                SearchText = searchText,
                SearchPattern = RequestSearchSymbols.Types.Pattern.Contains,
                Exchange = exchange,
                // FUTURE_OPTION = 2 (instrument_type is int32 on the wire).
                InstrumentType = (int)RequestSearchSymbols.Types.InstrumentType.FutureOption,
            };
            // Narrow weekly searches add product_code (field 100749) so the ticker
            // plant returns only that product; broad CONTAINS searches leave it unset.
            if (!string.IsNullOrEmpty(productCode))
                request.ProductCode = productCode;
            request.UserMsg.Add(corrId);

            await _sendFrame(request.ToByteArray(), ct);
            _log.Information(
                "{Event} {SearchText} {ProductCode} {Exchange} {CorrId}",
                "rithmic.symbol_search_request", searchText, productCode ?? string.Empty,
                exchange, corrId);

            using var timeoutCts = CancellationTokenSource.CreateLinkedTokenSource(ct);
            timeoutCts.CancelAfter(timeout ?? TimeSpan.FromSeconds(30));
            using (timeoutCts.Token.Register(() =>
                tcs.TrySetException(new TimeoutException(
                    $"Symbol search timed out for {searchText} {exchange}"))))
            {
                return await tcs.Task.ConfigureAwait(false);
            }
        }
        finally
        {
            lock (_searchLock)
                _pendingSearches.Remove(corrId);
        }
    }

    /// <summary>
    /// Called by MessageRouter when a template=110 frame arrives. Parses the
    /// spaced option symbol ("ROOT C2650") into put/call + strike + underlying
    /// ("GC" + root[2:]); malformed symbols are skipped. The collection completes
    /// on the frame carrying a non-empty rp_code (mid-frames carry only
    /// rq_handler_rp_code).
    /// </summary>
    internal void HandleSearchSymbol(ResponseSearchSymbols resp)
    {
        if (resp.UserMsg.Count == 0) return;
        var corrId = resp.UserMsg[0];

        if (TryParseOptionSymbol(
                resp.Symbol, resp.ExpirationDate, resp.Exchange, resp.ProductCode, out var instrument))
        {
            lock (_searchLock)
            {
                if (_pendingSearches.TryGetValue(corrId, out var entry))
                    entry.Instruments.Add(instrument!);
            }
        }

        // The frame carrying a non-empty rp_code marks the end of the collection.
        if (resp.RpCode.Count > 0)
        {
            lock (_searchLock)
            {
                if (_pendingSearches.TryGetValue(corrId, out var entry))
                {
                    _log.Information(
                        "{Event} {CorrId} {Count} {RpCode}",
                        "rithmic.symbol_search_complete",
                        corrId,
                        entry.Instruments.Count,
                        string.Join(",", resp.RpCode));
                    entry.Tcs.TrySetResult(entry.Instruments);
                }
            }
        }
    }

    /// <summary>
    /// Parse a spaced option symbol such as "OGQ6 C2650" into a DiscoveredInstrument.
    /// token0 is the root contract; token1 is C|P followed by the integer strike.
    /// Underlying is the "GC" + root[2:] slice — correct for 4-char monthly OG
    /// roots only and meaningless for 5-char weekly roots (e.g. "G1RM6" gives
    /// "GCRM6"). The field is informational: the Python side derives the real
    /// template-105 subscription underlying itself and never reads it.
    /// Returns false for malformed input.
    /// </summary>
    private static bool TryParseOptionSymbol(
        string? symbol, string? expiration, string? exchange, string? productCode,
        out DiscoveredInstrument? instrument)
    {
        instrument = null;
        if (string.IsNullOrWhiteSpace(symbol)) return false;

        var parts = symbol.Split(' ', StringSplitOptions.RemoveEmptyEntries);
        if (parts.Length != 2) return false;

        var root = parts[0];
        var spec = parts[1];
        if (root.Length < 3 || spec.Length < 2) return false;

        var putCall = spec[0];
        if (putCall != 'C' && putCall != 'P') return false;

        if (!double.TryParse(
                spec.AsSpan(1),
                System.Globalization.NumberStyles.Number,
                System.Globalization.CultureInfo.InvariantCulture,
                out var strike))
            return false;

        var underlying = "GC" + root[2..];
        instrument = new DiscoveredInstrument(
            symbol!,
            exchange ?? string.Empty,
            underlying,
            expiration ?? string.Empty,
            "FUTURE_OPTION",
            putCall.ToString(),
            strike,
            productCode ?? string.Empty);
        return true;
    }
}
