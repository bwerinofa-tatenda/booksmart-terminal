using System.Buffers.Binary;
using System.Net.Security;
using System.Net.WebSockets;
using System.Security.Cryptography.X509Certificates;
using Google.Protobuf;
using BookSmart.Configuration;
using BookSmart.Metrics;
using BookSmart.Models;
using BookSmart.Nats;
using Rti;
using Serilog;

namespace BookSmart.Rithmic;

/// <summary>
/// Persistent slim client for Rithmic's HISTORY_PLANT dedicated to live 1-minute
/// time-bar streaming (RequestTimeBarUpdate / TimeBar, templates 200/201/250).
///
/// This is a SECOND HISTORY_PLANT login, separate from <see cref="RithmicConnection"/>
/// (which logs in as TICKER_PLANT and whose MessageRouter has no 201/250 cases) and
/// from <see cref="HistoryPlantClient"/> (which is one-shot per replay). It keeps a
/// long-lived connection open, resubscribing every tracked instrument after each
/// reconnect, and forwards EVERY received TimeBar (template 250) to
/// <c>rithmic.bars.live.{symbol}.{exchange}</c>. Python dedups by the bar's marker
/// epoch (Rithmic's end-of-interval label), so the bridge does no close detection here.
/// </summary>
public sealed class LiveBarClient : IAsyncDisposable
{
    private const int RequestLoginTemplateId = 10;
    private const int ResponseLoginTemplateId = 11;
    private const int RequestHeartbeatTemplateId = 18;
    private const int ResponseHeartbeatTemplateId = 19;
    private const int RequestTimeBarUpdateTemplateId = 200;
    private const int ResponseTimeBarUpdateTemplateId = 201;
    private const int TimeBarTemplateId = 250;
    private const int RejectTemplateId = 75;
    private const int ForcedLogoutTemplateId = 77;

    // Frame goes stale after this long with no bar OR heartbeat reply — the socket
    // is treated as silently dead and aborted so RunAsync reconnects.
    private static readonly TimeSpan FrameStaleThreshold = TimeSpan.FromSeconds(90);

    private readonly ILogger _log = Log.ForContext<LiveBarClient>();
    private readonly RithmicConfig _config;
    private readonly NatsPublisher _publisher;
    private readonly BridgeMetrics _metrics;
    private readonly GatewaySelector? _gatewaySelector;
    private readonly ReconnectionPolicy _reconnectionPolicy = new();
    private readonly X509Certificate2? _caCert;
    private readonly SemaphoreSlim _sendLock = new(1, 1);

    // Monotonic-ish UTC ticks of the last received frame (any template), updated on
    // every ReadFrameAsync so the heartbeat watchdog can detect a dead socket.
    private long _lastFrameTicksUtc = DateTime.UtcNow.Ticks;

    // Frame-sender seam. Defaults to the real socket sender; tests inject a
    // capturing delegate via the internal ctor. The OnSubscribe/OnUnsubscribe/
    // OnRoll methods always call this; the open-socket guard lives inside the
    // default sender (SendOverSocketAsync), mirroring SubscriptionManager.
    private readonly Func<byte[], CancellationToken, Task> _sendFrame;

    // Tracked instruments keyed "SYM:EXCH"; lock-guarded. Seeded from config.
    private readonly object _trackLock = new();
    private readonly HashSet<string> _tracked = new();

    private ClientWebSocket? _ws;
    private bool _disposed;

    public LiveBarClient(
        RithmicConfig config, NatsPublisher publisher, BridgeMetrics metrics, GatewaySelector gatewaySelector)
        : this(config, publisher, metrics, null, gatewaySelector)
    {
    }

    internal LiveBarClient(
        RithmicConfig config,
        NatsPublisher publisher,
        BridgeMetrics metrics,
        Func<byte[], CancellationToken, Task>? sendFrame,
        GatewaySelector? gatewaySelector = null)
    {
        _config = config;
        _publisher = publisher;
        _metrics = metrics;
        _gatewaySelector = gatewaySelector;
        _sendFrame = sendFrame ?? SendOverSocketAsync;

        if (File.Exists(config.SslCertPath))
        {
            _caCert = LoadPemCertificate(config.SslCertPath);
        }

        foreach (var inst in config.Instruments)
        {
            _tracked.Add(Key(inst.Symbol, inst.Exchange));
        }
    }

    public bool IsConnected => _ws?.State == WebSocketState.Open;

    public int LiveBarSubscriptionCount
    {
        get { lock (_trackLock) return _tracked.Count; }
    }

    /// <summary>
    /// Main connection lifecycle with automatic reconnection. Opens a HISTORY_PLANT
    /// login, resubscribes all tracked instruments, then reads until disconnect.
    /// </summary>
    public async Task RunAsync(CancellationToken ct)
    {
        while (!ct.IsCancellationRequested)
        {
            // Per-session token scoping the stable-reset timer to THIS connection: it is
            // canceled in the finally on disconnect so a stale timer from a dropped
            // session cannot reset a later reconnect's backoff (P10.13).
            using var sessionCts = CancellationTokenSource.CreateLinkedTokenSource(ct);
            try
            {
                _ws = CreateWebSocket();

                // Bound the connect+login handshake so a half-open socket cannot hang
                // the login indefinitely; a timeout falls through to reconnect backoff.
                using (var handshakeCts = CancellationTokenSource.CreateLinkedTokenSource(ct))
                {
                    handshakeCts.CancelAfter(TimeSpan.FromSeconds(20));
                    var hct = handshakeCts.Token;

                    await _ws.ConnectAsync(new Uri(_config.GetWssUri(_gatewaySelector?.Current)), hct);

                    await SendFrameAsync(_ws, BuildLoginRequest(), hct);
                    var loginPayload = await ReadFrameOfTemplateAsync(_ws, ResponseLoginTemplateId, hct);
                    var loginResp = ResponseLogin.Parser.ParseFrom(loginPayload);
                    var rpCodes = string.Join(", ", loginResp.RpCode);
                    _metrics.LastHistoryRpCode = string.Join(",", loginResp.RpCode);
                    if (RpCodes.IsHistoryPlantBusy(loginResp.RpCode))
                    {
                        // rp_code 13 = HISTORY_PLANT busy: let RunAsync's reconnect
                        // backoff handle it rather than retrying inline.
                        throw new HistoryPlantBusyException(
                            $"live-bar HISTORY_PLANT busy: rp_code=[{rpCodes}]");
                    }
                    if (!RpCodes.IsSuccess(loginResp.RpCode))
                    {
                        throw new InvalidOperationException(
                            $"live-bar HISTORY_PLANT login failed: rp_code=[{rpCodes}] "
                            + $"user_msg=[{string.Join(", ", loginResp.UserMsg)}]");
                    }
                }

                _log.Information("{Event}", "rithmic.live_bar_logged_in");

                // Defer the backoff reset: only a session that stays connected for 60s
                // is stable — a login-then-immediate-kick loop must keep backing off.
                // Scoped to this session's token so a stale timer cannot reset a later
                // reconnect.
                _ = StableResetTimerAsync(sessionCts.Token);

                // Seed the liveness watchdog so it does not fire on the first tick.
                Interlocked.Exchange(ref _lastFrameTicksUtc, DateTime.UtcNow.Ticks);

                await ResubscribeAllAsync(ct);

                // Proactive heartbeat: idle HISTORY_PLANT periods (CME break, weekends)
                // produce no bars for hours, so without our own keepalive the socket can
                // be silently dropped. The loop is scoped to this connection via a linked
                // CTS and stops when the read loop exits.
                using var hbCts = CancellationTokenSource.CreateLinkedTokenSource(ct);
                var hbTask = ProactiveHeartbeatLoopAsync(hbCts.Token);
                try
                {
                    await ReadLoopAsync(ct);
                }
                finally
                {
                    hbCts.Cancel();
                    try { await hbTask; } catch { /* loop swallows; nothing to observe */ }
                }
            }
            catch (OperationCanceledException) when (ct.IsCancellationRequested)
            {
                break;
            }
            catch (Exception ex)
            {
                _log.Error(ex, "{Event}", "rithmic.live_bar_connection_error");
            }
            finally
            {
                await DisposeWebSocketAsync();
                // Cancel this session's stable-reset timer so it cannot fire against a
                // later reconnect.
                sessionCts.Cancel();
            }

            if (!ct.IsCancellationRequested)
            {
                _metrics.IncrementLiveBarReconnects();
                await _reconnectionPolicy.WaitAsync("live_bar_connection_lost", ct);
            }
        }
    }

    /// <summary>
    /// Re-send a SUBSCRIBE for every tracked instrument. Called after each
    /// successful login so a reconnect never loses a live-bar stream.
    /// </summary>
    internal async Task ResubscribeAllAsync(CancellationToken ct)
    {
        List<string> keys;
        lock (_trackLock)
            keys = _tracked.ToList();

        if (keys.Count == 0) return;

        _log.Information("{Event} {Count}", "rithmic.live_bar_resubscribe", keys.Count);
        foreach (var key in keys)
        {
            var (symbol, exchange) = Split(key);
            await SendSubscribe(symbol, exchange);
        }
    }

    public void OnSubscribe(string symbol, string exchange)
    {
        bool added;
        lock (_trackLock)
            added = _tracked.Add(Key(symbol, exchange));

        if (added)
            SendInBackground(SendSubscribe(symbol, exchange), "subscribe");
    }

    public void OnUnsubscribe(string symbol, string exchange)
    {
        bool removed;
        lock (_trackLock)
            removed = _tracked.Remove(Key(symbol, exchange));

        if (removed)
            SendInBackground(SendUnsubscribe(symbol, exchange), "unsubscribe");
    }

    public void OnRoll(string oldSymbol, string newSymbol, string exchange)
    {
        lock (_trackLock)
        {
            _tracked.Remove(Key(oldSymbol, exchange));
            _tracked.Add(Key(newSymbol, exchange));
        }

        _log.Information("{Event} {OldSymbol} {NewSymbol} {Exchange}",
            "rithmic.live_bar_roll", oldSymbol, newSymbol, exchange);

        SendInBackground(SendUnsubscribe(oldSymbol, exchange), "roll_unsubscribe");
        SendInBackground(SendSubscribe(newSymbol, exchange), "roll_subscribe");
    }

    /// <summary>
    /// Observe a fire-and-forget send: a faulted send (e.g. socket closed mid-flight)
    /// is logged rather than left as an unobserved task exception.
    /// </summary>
    private void SendInBackground(Task task, string what) =>
        _ = task.ContinueWith(
            t =>
            {
                if (t.IsFaulted)
                    _log.Warning(t.Exception?.GetBaseException(),
                        "{Event} {What}", "rithmic.live_bar_send_failed", what);
            },
            TaskScheduler.Default);

    private Task SendSubscribe(string symbol, string exchange) =>
        _sendFrame(new RequestTimeBarUpdate
        {
            TemplateId = RequestTimeBarUpdateTemplateId,
            Symbol = symbol,
            Exchange = exchange,
            Request = RequestTimeBarUpdate.Types.Request.Subscribe,
            BarType = RequestTimeBarUpdate.Types.BarType.MinuteBar,
            BarTypePeriod = 1,
        }.ToByteArray(), CancellationToken.None);

    private Task SendUnsubscribe(string symbol, string exchange) =>
        _sendFrame(new RequestTimeBarUpdate
        {
            TemplateId = RequestTimeBarUpdateTemplateId,
            Symbol = symbol,
            Exchange = exchange,
            Request = RequestTimeBarUpdate.Types.Request.Unsubscribe,
            BarType = RequestTimeBarUpdate.Types.BarType.MinuteBar,
            BarTypePeriod = 1,
        }.ToByteArray(), CancellationToken.None);

    private async Task ReadLoopAsync(CancellationToken ct)
    {
        _log.Information("{Event}", "rithmic.live_bar_read_loop_started");

        while (!ct.IsCancellationRequested && _ws?.State == WebSocketState.Open)
        {
            try
            {
                var (templateId, payload) = await ReadFrameAsync(_ws, ct);

                // Record liveness on EVERY frame (incl. template-19 heartbeat replies)
                // so the watchdog only aborts a truly silent socket.
                Interlocked.Exchange(ref _lastFrameTicksUtc, DateTime.UtcNow.Ticks);

                switch (templateId)
                {
                    case RequestHeartbeatTemplateId:
                        // Answer server template-18 requests through the locked sender so
                        // the reply inherits the SendOverSocketAsync TOCTOU guard and shares
                        // the send lock with proactive heartbeats / subscribes.
                        var reqHb = RequestHeartbeat.Parser.ParseFrom(payload);
                        var respHb = new ResponseHeartbeat
                        {
                            TemplateId = ResponseHeartbeatTemplateId,
                            Ssboe = reqHb.HasSsboe ? reqHb.Ssboe : 0,
                            Usecs = reqHb.HasUsecs ? reqHb.Usecs : 0,
                        };
                        await _sendFrame(respHb.ToByteArray(), CancellationToken.None);
                        _log.Debug("{Event}", "rithmic.live_bar_heartbeat_responded");
                        break;

                    case ResponseHeartbeatTemplateId:
                        _log.Debug("{Event}", "rithmic.live_bar_heartbeat_received");
                        break;

                    case ResponseTimeBarUpdateTemplateId:
                        var ack = ResponseTimeBarUpdate.Parser.ParseFrom(payload);
                        var ackCodes = string.Join(", ", ack.RpCode);
                        if (ack.RpCode.Any(c => !string.IsNullOrEmpty(c) && c != "0"))
                        {
                            _log.Warning("{Event} {RpCode} {UserMsg}",
                                "rithmic.live_bar_subscription_error",
                                ackCodes, string.Join(", ", ack.UserMsg));
                        }
                        else
                        {
                            _log.Information("{Event} {RpCode}",
                                "rithmic.live_bar_subscription_ack", ackCodes);
                        }
                        break;

                    case TimeBarTemplateId:
                        await HandleTimeBar(TimeBar.Parser.ParseFrom(payload));
                        break;

                    case RejectTemplateId:
                        var reject = Reject.Parser.ParseFrom(payload);
                        _log.Warning("{Event} {RpCode} {UserMsg}",
                            "rithmic.live_bar_reject",
                            string.Join(", ", reject.RpCode),
                            string.Join(", ", reject.UserMsg));
                        break;

                    case ForcedLogoutTemplateId:
                        _log.Warning("{Event}", "rithmic.live_bar_forced_logout");
                        return;

                    default:
                        _log.Debug("{Event} {TemplateId}",
                            "rithmic.live_bar_unhandled", templateId);
                        break;
                }
            }
            catch (WebSocketException ex)
            {
                _log.Warning(ex, "{Event}", "rithmic.live_bar_websocket_error");
                return;
            }
            catch (OperationCanceledException)
            {
                return;
            }
        }
    }

    /// <summary>
    /// Send a bare RequestHeartbeat (template 18, template_id only) every 30s so an
    /// idle socket is never silently dropped. Routes through the locked sender; the
    /// server's template-19 reply is read and ignored by the read loop.
    /// </summary>
    private async Task ProactiveHeartbeatLoopAsync(CancellationToken ct)
    {
        while (!ct.IsCancellationRequested)
        {
            try
            {
                await Task.Delay(TimeSpan.FromSeconds(30), ct);

                // Liveness watchdog: no frame (bar OR heartbeat reply) for >90s means
                // the socket is silently dead. Abort so the read loop exits and
                // RunAsync reconnects.
                if (AbortIfFrameStale(DateTime.UtcNow))
                    return;

                await _sendFrame(
                    new RequestHeartbeat { TemplateId = RequestHeartbeatTemplateId }.ToByteArray(),
                    ct);
                _log.Debug("{Event}", "rithmic.live_bar_heartbeat_sent");
            }
            catch (OperationCanceledException)
            {
                return;
            }
            catch (Exception ex)
            {
                // A heartbeat SEND failure means the socket is unusable — abort so
                // RunAsync reconnects rather than looping on a dead socket.
                _log.Warning(ex, "{Event}", "rithmic.live_bar_heartbeat_send_failed");
                _ws?.Abort();
                return;
            }
        }
    }

    /// <summary>True when no frame has been received within <paramref name="threshold"/>.</summary>
    internal static bool IsFrameStale(DateTime nowUtc, DateTime lastFrameUtc, TimeSpan threshold) =>
        nowUtc - lastFrameUtc > threshold;

    /// <summary>
    /// Watchdog step: if no frame has arrived within <see cref="FrameStaleThreshold"/>
    /// as of <paramref name="nowUtc"/>, abort the socket so the read loop exits and
    /// RunAsync reconnects; returns true when it aborted (the heartbeat loop then
    /// returns). Split out so a frozen-clock test can drive the abort deterministically.
    /// </summary>
    internal bool AbortIfFrameStale(DateTime nowUtc)
    {
        var lastFrameUtc = new DateTime(Interlocked.Read(ref _lastFrameTicksUtc), DateTimeKind.Utc);
        if (!IsFrameStale(nowUtc, lastFrameUtc, FrameStaleThreshold))
            return false;

        _log.Warning("{Event} {SecondsSinceFrame}",
            "rithmic.live_bar_watchdog_abort",
            (nowUtc - lastFrameUtc).TotalSeconds);
        _ws?.Abort();
        return true;
    }

    /// <summary>
    /// One-shot 60s timer: if the socket is still connected when it fires, treat the
    /// session as stable and reset the reconnection backoff.
    /// </summary>
    private async Task StableResetTimerAsync(CancellationToken ct)
    {
        try
        {
            await Task.Delay(TimeSpan.FromSeconds(60), ct);
        }
        catch (OperationCanceledException)
        {
            return;
        }

        if (IsConnected)
        {
            _reconnectionPolicy.Reset();
            _log.Information("{Event}", "rithmic.live_bar_session_stable_backoff_reset");
        }
    }

    /// <summary>
    /// Forward a single live TimeBar to NATS, then count the frame. THIN: every
    /// 250 frame is published; epoch dedup is Python's responsibility.
    /// </summary>
    internal async Task HandleTimeBar(TimeBar bar)
    {
        // Skip frames missing Symbol or Exchange: an empty token would form an
        // invalid NATS subject (rithmic.bars.live..). Do not count or publish.
        if (string.IsNullOrEmpty(bar.Symbol) || string.IsNullOrEmpty(bar.Exchange))
        {
            _log.Warning("{Event} {Symbol} {Exchange}",
                "rithmic.live_bar_missing_identity", bar.Symbol ?? string.Empty,
                bar.Exchange ?? string.Empty);
            return;
        }

        var hb = MapBar(bar);
        await _publisher.PublishLiveBarAsync(hb);
        _metrics.IncrementLiveBarFramesReceived();
    }

    /// <summary>
    /// Map a wire TimeBar to the shared HistoricalBar contract. RequestId is the
    /// literal "live" marker. Ssboe carries the TimeBar marker verbatim — Rithmic's
    /// END-of-interval label (a bar labelled 12:35:00 covers 12:34-12:35). int32 in
    /// the official proto; widens to long (year-2038 limit lives in Rithmic's schema,
    /// not ours).
    /// </summary>
    internal static HistoricalBar MapBar(TimeBar bar) => new()
    {
        RequestId = "live",
        Symbol = bar.Symbol ?? string.Empty,
        Exchange = bar.Exchange ?? string.Empty,
        Ssboe = bar.HasMarker ? (long)bar.Marker : 0L,
        Usecs = 0,
        OpenPrice = bar.HasOpenPrice ? bar.OpenPrice : 0.0,
        HighPrice = bar.HasHighPrice ? bar.HighPrice : 0.0,
        LowPrice = bar.HasLowPrice ? bar.LowPrice : 0.0,
        ClosePrice = bar.HasClosePrice ? bar.ClosePrice : 0.0,
        Volume = bar.HasVolume ? bar.Volume : 0UL,
        BidVolume = bar.HasBidVolume ? bar.BidVolume : 0UL,
        AskVolume = bar.HasAskVolume ? bar.AskVolume : 0UL,
        NumTrades = bar.HasNumTrades ? bar.NumTrades : 0UL,
    };

    private static string Key(string symbol, string exchange) => $"{symbol}:{exchange}";

    private static (string Symbol, string Exchange) Split(string key)
    {
        var idx = key.IndexOf(':');
        return idx < 0
            ? (key, string.Empty)
            : (key[..idx], key[(idx + 1)..]);
    }

    private byte[] BuildLoginRequest()
    {
        var request = new RequestLogin
        {
            TemplateId = RequestLoginTemplateId,
            TemplateVersion = "3.9",
            User = _config.User,
            Password = _config.Password,
            AppName = _config.AppName,
            AppVersion = _config.AppVersion,
            SystemName = _config.SystemName,
            InfraType = RequestLogin.Types.SysInfraType.HistoryPlant,
        };
        return request.ToByteArray();
    }

    private ClientWebSocket CreateWebSocket()
    {
        var ws = new ClientWebSocket();
        ws.Options.RemoteCertificateValidationCallback = ValidateServerCertificate;
        return ws;
    }

    private bool ValidateServerCertificate(
        object sender, X509Certificate? certificate, X509Chain? chain, SslPolicyErrors sslPolicyErrors)
    {
        if (_caCert == null) return true;
        if (sslPolicyErrors == SslPolicyErrors.None) return true;

        if (chain != null && certificate != null)
        {
            chain.ChainPolicy.ExtraStore.Add(_caCert);
            chain.ChainPolicy.VerificationFlags = X509VerificationFlags.AllowUnknownCertificateAuthority;
            var cert2 = new X509Certificate2(certificate);
            return chain.Build(cert2);
        }
        return false;
    }

    private static X509Certificate2 LoadPemCertificate(string path)
    {
        var pem = File.ReadAllText(path);
        var certBytes = Convert.FromBase64String(
            pem.Replace("-----BEGIN CERTIFICATE-----", "")
               .Replace("-----END CERTIFICATE-----", "")
               .Replace("\r", "")
               .Replace("\n", ""));
        return new X509Certificate2(certBytes);
    }

    /// <summary>
    /// Default frame sender over the live socket. No-ops if the socket is not open
    /// (so OnSubscribe before connect is harmless and is replayed by ResubscribeAll).
    /// </summary>
    private async Task SendOverSocketAsync(byte[] payload, CancellationToken ct)
    {
        await _sendLock.WaitAsync(ct);
        try
        {
            // Capture the socket reference INSIDE the lock and check state on the
            // local: a reconnect can null/replace _ws between the guard and the
            // send, so both the open-check and SendAsync must use the same local.
            var ws = _ws;
            if (ws?.State != WebSocketState.Open) return;

            var frame = new byte[4 + payload.Length];
            BinaryPrimitives.WriteInt32BigEndian(frame.AsSpan(0, 4), payload.Length);
            Buffer.BlockCopy(payload, 0, frame, 4, payload.Length);

            await ws.SendAsync(
                new ArraySegment<byte>(frame), WebSocketMessageType.Binary, true, ct);
        }
        finally
        {
            _sendLock.Release();
        }
    }

    private static async Task SendFrameAsync(ClientWebSocket ws, byte[] payload, CancellationToken ct)
    {
        var frame = new byte[4 + payload.Length];
        BinaryPrimitives.WriteInt32BigEndian(frame.AsSpan(0, 4), payload.Length);
        Buffer.BlockCopy(payload, 0, frame, 4, payload.Length);
        await ws.SendAsync(new ArraySegment<byte>(frame), WebSocketMessageType.Binary, true, ct);
    }

    private static async Task<(int TemplateId, byte[] Payload)> ReadFrameAsync(
        ClientWebSocket ws, CancellationToken ct)
    {
        var buffer = new byte[65536];
        using var ms = new MemoryStream();

        WebSocketReceiveResult result;
        do
        {
            result = await ws.ReceiveAsync(new ArraySegment<byte>(buffer), ct);
            if (result.MessageType == WebSocketMessageType.Close)
                throw new WebSocketException("Server closed connection");
            ms.Write(buffer, 0, result.Count);
        } while (!result.EndOfMessage);

        var raw = ms.ToArray();
        if (raw.Length < 4)
            throw new InvalidOperationException($"Frame too short: {raw.Length} bytes");
        var payload = raw.AsSpan(4).ToArray();
        var msgType = MessageType.Parser.ParseFrom(payload);
        return (msgType.TemplateId, payload);
    }

    private static async Task<byte[]> ReadFrameOfTemplateAsync(
        ClientWebSocket ws, int expectedTemplateId, CancellationToken ct)
    {
        while (!ct.IsCancellationRequested)
        {
            var (templateId, payload) = await ReadFrameAsync(ws, ct);
            if (templateId == expectedTemplateId) return payload;
        }
        throw new OperationCanceledException(ct);
    }

    private async Task DisposeWebSocketAsync()
    {
        if (_ws != null)
        {
            try
            {
                if (_ws.State == WebSocketState.Open)
                    await _ws.CloseAsync(
                        WebSocketCloseStatus.NormalClosure, "Disconnecting", CancellationToken.None);
            }
            catch { /* Best effort close */ }

            _ws.Dispose();
            _ws = null;
        }
    }

    public async ValueTask DisposeAsync()
    {
        if (_disposed) return;
        _disposed = true;

        await DisposeWebSocketAsync();
        _sendLock.Dispose();
        _caCert?.Dispose();
    }
}
