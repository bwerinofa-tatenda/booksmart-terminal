using System.Buffers.Binary;
using System.Net.Security;
using System.Net.WebSockets;
using System.Security.Cryptography.X509Certificates;
using Google.Protobuf;
using BookSmart.Configuration;
using BookSmart.Metrics;
using Rti;
using Serilog;

namespace BookSmart.Rithmic;

/// <summary>
/// WebSocket client connecting to Rithmic via WSS.
/// Wire format: [4-byte big-endian length][protobuf payload] per WebSocket message.
/// Connection flow: sysinfo (temp connection) → login → heartbeat → subscribe → read loop.
/// </summary>
public sealed class RithmicConnection : IAsyncDisposable
{
    private readonly ILogger _log = Log.ForContext<RithmicConnection>();
    private readonly RithmicConfig _config;
    private readonly GatewaySelector _gatewaySelector;
    private readonly BridgeMetrics _metrics;
    private readonly MessageRouter _router;
    private readonly HeartbeatManager _heartbeat;
    private readonly SubscriptionManager _subscriptions;
    private readonly FrontMonthResolver _frontMonth;
    private readonly ReconnectionPolicy _reconnectionPolicy;
    private readonly X509Certificate2? _caCert;
    private ClientWebSocket? _ws;
    private readonly SemaphoreSlim _sendLock = new(1, 1);
    private volatile bool _authenticated;
    private bool _disposed;

    // Hoisted out of ReadFrameAsync: one 64 KiB scratch buffer and one
    // MemoryStream for the life of the connection instead of a fresh pair per
    // inbound frame. Safe because reads on this socket are strictly sequential -
    // ReadSingleFrameAsync is awaited during login and ReadLoopAsync runs only
    // after it returns, so the two never overlap. If a second reader is ever
    // added, this has to go back to per-call locals or take a lock.
    private readonly byte[] _readBuffer = new byte[65536];
    private readonly MemoryStream _readStream = new(65536);

    // MessageType declares template_id and nothing else, but message_type.proto
    // is proto2 and the C# runtime retains unknown fields by default, so parsing
    // a full market-data frame here built an UnknownFieldSet holding every other
    // field just to read one int and drop it. The payload is parsed again by its
    // real parser downstream, so that retention was pure waste on every frame.
    private static readonly MessageParser<Rti.MessageType> TemplateIdParser =
        Rti.MessageType.Parser.WithDiscardUnknownFields(true);

    public bool IsConnected => _ws?.State == WebSocketState.Open;

    /// <summary>True only while logged in with the heartbeat loop running.</summary>
    public bool Authenticated => _authenticated;
    public MessageRouter Router => _router;
    public HeartbeatManager Heartbeat => _heartbeat;
    public SubscriptionManager Subscriptions => _subscriptions;
    public FrontMonthResolver FrontMonth => _frontMonth;

    public RithmicConnection(RithmicConfig config, GatewaySelector gatewaySelector, BridgeMetrics metrics)
    {
        _config = config;
        _gatewaySelector = gatewaySelector;
        _metrics = metrics;
        _reconnectionPolicy = new ReconnectionPolicy();

        // Load CA certificate for SSL validation
        if (File.Exists(config.SslCertPath))
        {
            _caCert = LoadPemCertificate(config.SslCertPath);
            _log.Information("{Event} {Path}", "rithmic.ssl_cert_loaded", config.SslCertPath);
        }
        else
        {
            _log.Warning("{Event} {Path}", "rithmic.ssl_cert_not_found", config.SslCertPath);
        }

        _heartbeat = new HeartbeatManager(SendFrameAsync);
        _subscriptions = new SubscriptionManager(SendFrameAsync, () => IsConnected);
        _frontMonth = new FrontMonthResolver(SendFrameAsync);
        _frontMonth.SetTrackedPairs(
            config.FrontMonthTrack.Select(p => (p.Symbol, p.Exchange)));
        _router = new MessageRouter(_heartbeat, _subscriptions, _frontMonth);

        // Wire up reconnect triggers
        _heartbeat.OnHeartbeatTimeout += () => ReconnectAsync("heartbeat_timeout");
        _router.OnForcedLogout += () => ReconnectAsync("forced_logout");
        _router.OnGatewayUnusable += OnGatewayUnusable;
    }

    /// <summary>
    /// The plant refused to serve market data on this gateway. Condemn it, and
    /// tear the socket down ONLY if that actually moved the selector: rotating is
    /// what the reconnect exists to pick up, so with nowhere to rotate to the
    /// reconnect draws the same refusal and the bridge loops instead of retrying.
    /// </summary>
    private void OnGatewayUnusable(string reason)
    {
        var before = _gatewaySelector.Rotations;
        _gatewaySelector.ReportGatewayUnusable(reason);
        if (_gatewaySelector.Rotations == before)
        {
            _log.Warning("{Event} {Reason}", "rithmic.gateway_unusable_no_alternate", reason);
            return;
        }

        _log.Warning("{Event} {Gateway} {Reason}",
            "rithmic.gateway_condemned", _gatewaySelector.Current, reason);
        ReconnectAsync("gateway_unusable");
    }

    /// <summary>
    /// Main connection lifecycle with automatic reconnection.
    /// </summary>
    public async Task RunAsync(CancellationToken ct)
    {
        while (!ct.IsCancellationRequested)
        {
            var shuttingDown = false;
            // Per-session token scoping the stable-reset timer to THIS session: it is
            // canceled in the finally on disconnect so a stale timer from a dropped
            // session can never reset a later reconnect's backoff / gateway preference
            // (P10.13).
            using var sessionCts = CancellationTokenSource.CreateLinkedTokenSource(ct);
            try
            {
                await ConnectAndAuthenticateAsync(ct);

                await BeginSessionAsync(ct);

                // Only a session that stays connected + authenticated for 60s counts
                // as stable — then reset the backoff and the gateway preference. A
                // login-then-immediate-kick loop keeps backing off. Scoped to this
                // session's token so a stale timer cannot reset a later reconnect.
                _ = StableSessionResetAsync(sessionCts.Token);

                // Run read loop until disconnection
                await ReadLoopAsync(ct);
            }
            catch (OperationCanceledException) when (ct.IsCancellationRequested)
            {
                _log.Information("{Event}", "rithmic.shutdown_requested");
                shuttingDown = true;
            }
            catch (Exception ex)
            {
                _log.Error(ex, "{Event}", "rithmic.connection_error");
                ReportConnectionFailure(ex);
            }
            finally
            {
                // Single disposal owner: the read/connect body above only ever aborts
                // the socket; the actual dispose happens here on every iteration.
                _heartbeat.Stop();
                await DisposeWebSocketAsync();
                // Cancel this session's stable-reset timer so it cannot fire against a
                // later reconnect.
                sessionCts.Cancel();
            }

            if (shuttingDown) break;

            if (!ct.IsCancellationRequested)
            {
                _metrics.IncrementReconnects();
                await _reconnectionPolicy.WaitAsync("connection_lost", ct);
            }
        }
    }

    /// <summary>
    /// Open a freshly authenticated session: number it, drop the per-connection
    /// state the previous one left behind, then re-establish every subscription
    /// that should exist on this one.
    /// </summary>
    /// <remarks>
    /// Extracted from <see cref="RunAsync"/> so it can be asserted on. Everything
    /// here is otherwise reachable only through a real WebSocket connect and a
    /// real login, which means the claim that a session opens no depth-by-order
    /// subscription had nowhere to be tested. Calling it without a socket is safe
    /// and is what the tests do: SendFrameAsync returns early unless the socket is
    /// Open, so the calls below record local intent and transmit nothing.
    /// </remarks>
    private async Task BeginSessionAsync(CancellationToken ct)
    {
        // Number the session before anything can publish on it, so no tick can
        // carry the previous session's generation. This runs after the login
        // rather than on socket open: a rejected login opens no session, and
        // counting it would tell the consumer to discard a book over a gap that
        // never happened.
        _metrics.IncrementConnectionGeneration();

        // Clear stale subscription state (commands received before login
        // were silently dropped by SendFrameAsync) then re-subscribe.
        _subscriptions.ClearAll();
        _frontMonth.ClearAll();
        _router.ClearCaches();

        // Subscribe to configured instruments (seeds the desired sets on
        // first connect).
        //
        // Market data only. This loop used to open a depth-by-order subscription
        // for every configured instrument as well, with nothing consulted about
        // whether anything wanted it, which is what kept MBO alive after the
        // consumer stopped asking: a restart re-opened the stream the change was
        // meant to end. It is DELETED here rather than gated the way the roll
        // command below it now is, because a configured instrument is a symbol
        // and an exchange and carries no data_types to consult. MBO is still
        // reachable, through the subscribe and roll commands, which is where a
        // caller can say it wants it.
        foreach (var inst in _config.Instruments)
        {
            await _subscriptions.SubscribeMarketData(inst.Symbol, inst.Exchange, ct);
        }

        // Open persistent front-month subscriptions (need_updates=true).
        // Each tracked pair gets one initial 114 response then async 116
        // pushes whenever Rithmic rolls the front month.
        await _frontMonth.SubscribeAllAsync(ct);

        // Replay every runtime-commanded futures/MBO subscription (config
        // ∪ desired) plus both option registries, the by-underlying chains
        // (105) and the per-symbol strikes (100), so nothing is lost here.
        await _subscriptions.ResubscribeFuturesAsync(ct);
        await _subscriptions.ResubscribeByUnderlyingAsync(ct);
        await _subscriptions.ResubscribeOptionSymbolsAsync(ct);
    }

    /// <summary>
    /// Classify a connection-loop failure for gateway failover: a login rp_code
    /// rejection is an AUTH failure (never rotates); everything else (handshake
    /// timeout, socket, TLS, mid-stream drop) is a TRANSPORT failure.
    /// </summary>
    private void ReportConnectionFailure(Exception ex)
    {
        if (ex is RithmicLoginRejectedException)
            _gatewaySelector.ReportAuthFailure(ex.Message);
        else
            _gatewaySelector.ReportTransportFailure(ex.Message);
    }

    /// <summary>
    /// One-shot 60s timer: if the session is still connected + authenticated when it
    /// fires, treat it as stable — reset the reconnection backoff and the gateway
    /// preference to the primary.
    /// </summary>
    private async Task StableSessionResetAsync(CancellationToken ct)
    {
        try
        {
            await Task.Delay(TimeSpan.FromSeconds(60), ct);
        }
        catch (OperationCanceledException)
        {
            return;
        }

        if (IsConnected && _authenticated)
        {
            _reconnectionPolicy.Reset();
            _gatewaySelector.ReportStableSession();
            _log.Information("{Event}", "rithmic.session_stable_backoff_reset");
        }
    }

    private async Task ConnectAndAuthenticateAsync(CancellationToken ct)
    {
        var gateway = _gatewaySelector.Current;
        var uri = new Uri(_config.GetWssUri(gateway));

        _log.Information("{Event} {Gateway} {System}",
            "rithmic.connecting", gateway, _config.SystemName);

        // Bound the whole sysinfo+connect+login handshake so a half-open socket can
        // never hang the connect indefinitely — a timeout falls through to the
        // reconnection backoff (mirrors HistoryPlantClient's per-replay timeout).
        using var handshakeCts = CancellationTokenSource.CreateLinkedTokenSource(ct);
        handshakeCts.CancelAfter(TimeSpan.FromSeconds(20));
        var hct = handshakeCts.Token;

        // Step 1: System info on a temporary connection (server closes after response)
        using (var sysWs = CreateWebSocket())
        {
            await sysWs.ConnectAsync(uri, hct);
            _log.Information("{Event}", "rithmic.sysinfo_connected");

            var sysReq = new RequestRithmicSystemInfo { TemplateId = 16 };
            sysReq.UserMsg.Add("system_info");
            await SendLengthPrefixedAsync(sysWs, sysReq.ToByteArray(), hct);

            var sysPayload = await ReceiveLengthPrefixedAsync(sysWs, hct);
            var sysInfoResp = ResponseRithmicSystemInfo.Parser.ParseFrom(sysPayload);
            _log.Information("{Event} {Systems}",
                "rithmic.system_info", string.Join(", ", sysInfoResp.SystemName));
        }

        // Step 2: Fresh connection for login
        _ws = CreateWebSocket();
        await _ws.ConnectAsync(uri, hct);
        _log.Information("{Event} {Gateway}", "rithmic.login_connected", gateway);

        await SendFrameAsync(BuildLoginRequest(), hct);
        var loginResp = await ReadSingleFrameAsync<ResponseLogin>(11, hct);

        var rpCodes = string.Join(", ", loginResp.RpCode);
        _log.Information("{Event} {RpCode} {UserMsg}",
            "rithmic.login_response", rpCodes, string.Join(", ", loginResp.UserMsg));

        if (!RpCodes.IsSuccess(loginResp.RpCode))
        {
            var msgs = string.Join(", ", loginResp.UserMsg);
            throw new RithmicLoginRejectedException($"Login failed: {rpCodes} - {msgs}");
        }

        // Extract heartbeat interval
        var interval = loginResp.HasHeartbeatInterval ? loginResp.HeartbeatInterval : 60.0;
        _heartbeat.SetInterval(interval);
        _heartbeat.Start();
        _authenticated = true;

        _log.Information("{Event} {Gateway} {System} {HeartbeatInterval}",
            "rithmic.connected", gateway, _config.SystemName, interval);
    }


    private byte[] BuildLoginRequest()
    {
        var request = new RequestLogin
        {
            TemplateId = 10,
            TemplateVersion = "3.9",
            User = _config.User,
            Password = _config.Password,
            AppName = _config.AppName,
            AppVersion = _config.AppVersion,
            SystemName = _config.SystemName,
            InfraType = RequestLogin.Types.SysInfraType.TickerPlant,
        };

        return request.ToByteArray();
    }

    /// <summary>
    /// Send protobuf bytes with 4-byte big-endian length prefix on a specific WebSocket.
    /// </summary>
    private static async Task SendLengthPrefixedAsync(ClientWebSocket ws, byte[] payload, CancellationToken ct)
    {
        var frame = new byte[4 + payload.Length];
        BinaryPrimitives.WriteInt32BigEndian(frame.AsSpan(0, 4), payload.Length);
        Buffer.BlockCopy(payload, 0, frame, 4, payload.Length);

        await ws.SendAsync(
            new ArraySegment<byte>(frame),
            WebSocketMessageType.Binary,
            endOfMessage: true,
            cancellationToken: ct);
    }

    /// <summary>
    /// Receive a length-prefixed WebSocket message, strip the 4-byte prefix.
    /// </summary>
    private static async Task<byte[]> ReceiveLengthPrefixedAsync(ClientWebSocket ws, CancellationToken ct)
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
        return raw.AsSpan(4).ToArray();
    }

    /// <summary>
    /// Read a single frame expecting a specific template_id.
    /// Other messages received before the expected one are routed normally.
    /// </summary>
    private async Task<T> ReadSingleFrameAsync<T>(int expectedTemplateId, CancellationToken ct)
        where T : IMessage<T>, new()
    {
        var parser = new MessageParser<T>(() => new T());

        while (!ct.IsCancellationRequested)
        {
            var (templateId, payload) = await ReadFrameAsync(ct);

            if (templateId == expectedTemplateId)
            {
                return parser.ParseFrom(payload);
            }

            // Route unexpected messages normally
            _router.Route(templateId, payload);
        }

        throw new OperationCanceledException(ct);
    }

    private async Task ReadLoopAsync(CancellationToken ct)
    {
        _log.Information("{Event}", "rithmic.read_loop_started");

        while (!ct.IsCancellationRequested && _ws?.State == WebSocketState.Open)
        {
            try
            {
                var (templateId, payload) = await ReadFrameAsync(ct);
                _router.Route(templateId, payload);
            }
            catch (WebSocketException ex)
            {
                // A post-login socket drop is a TRANSPORT failure: report it so repeated
                // mid-stream drops rotate the gateway (P10.5). The read loop then exits
                // and RunAsync's finally disposes + reconnects.
                _log.Warning(ex, "{Event}", "rithmic.websocket_error");
                _gatewaySelector.ReportTransportFailure(ex.Message);
                return;
            }
            catch (OperationCanceledException)
            {
                return;
            }
        }
    }

    /// <summary>
    /// Read a single length-prefixed WebSocket message.
    /// Strips 4-byte prefix, extracts template_id for routing.
    /// </summary>
    private async Task<(int TemplateId, byte[] Payload)> ReadFrameAsync(CancellationToken ct)
    {
        _readStream.SetLength(0);

        WebSocketReceiveResult result;
        do
        {
            result = await _ws!.ReceiveAsync(new ArraySegment<byte>(_readBuffer), ct);

            if (result.MessageType == WebSocketMessageType.Close)
                throw new WebSocketException("Server closed connection");

            _readStream.Write(_readBuffer, 0, result.Count);
        } while (!result.EndOfMessage);

        var length = (int)_readStream.Length;
        if (length < 4)
            throw new InvalidOperationException($"Frame too short: {length} bytes");

        // One copy where there were two: the old code materialised the whole
        // frame with ToArray() and then copied it again to strip the 4-byte
        // length prefix. GetBuffer() is safe on a MemoryStream built from a
        // capacity - that constructor leaves the buffer publicly visible.
        var payload = new byte[length - 4];
        Buffer.BlockCopy(_readStream.GetBuffer(), 4, payload, 0, payload.Length);

        // Every inbound frame, whatever its template, is proof the link is alive. This
        // is the single choke point for reads on this socket, so it is the one place
        // that has to report it (T3). The heartbeat watchdog reads nothing else.
        _heartbeat.NotifyFrameReceived();

        // Parse just the template_id using the lightweight MessageType message
        var msgType = TemplateIdParser.ParseFrom(payload);
        return (msgType.TemplateId, payload);
    }

    /// <summary>
    /// Send protobuf bytes with 4-byte big-endian length prefix.
    /// Thread-safe via semaphore.
    /// </summary>
    public async Task SendFrameAsync(byte[] payload, CancellationToken ct)
    {
        if (_ws?.State != WebSocketState.Open) return;

        var frame = new byte[4 + payload.Length];
        BinaryPrimitives.WriteInt32BigEndian(frame.AsSpan(0, 4), payload.Length);
        Buffer.BlockCopy(payload, 0, frame, 4, payload.Length);

        await _sendLock.WaitAsync(ct);
        try
        {
            await _ws.SendAsync(
                new ArraySegment<byte>(frame),
                WebSocketMessageType.Binary,
                endOfMessage: true,
                cancellationToken: ct);
        }
        finally
        {
            _sendLock.Release();
        }
    }

    private void ReconnectAsync(string reason)
    {
        _log.Warning("{Event} {Reason}", "rithmic.reconnect_triggered", reason);
        _heartbeat.Stop();
        // Abort only — the read loop exits and RunAsync's finally is the single
        // owner that disposes the socket. Aborting a disposed socket is swallowed.
        try { _ws?.Abort(); } catch { /* already disposed */ }
    }

    private ClientWebSocket CreateWebSocket()
    {
        var ws = new ClientWebSocket();
        ws.Options.RemoteCertificateValidationCallback = ValidateServerCertificate;
        return ws;
    }

    private bool ValidateServerCertificate(
        object sender,
        X509Certificate? certificate,
        X509Chain? chain,
        SslPolicyErrors sslPolicyErrors)
    {
        // If we don't have a CA cert, accept any certificate (not recommended for production)
        if (_caCert == null) return true;

        if (sslPolicyErrors == SslPolicyErrors.None) return true;

        // Build custom chain with the Rithmic CA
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

    private async Task DisposeWebSocketAsync()
    {
        _authenticated = false;

        // Claim the socket atomically so concurrent callers (RunAsync cleanup +
        // ReconnectAsync + DisposeAsync) cannot double-dispose the same instance.
        var ws = Interlocked.Exchange(ref _ws, null);
        if (ws is null) return;

        try
        {
            if (ws.State == WebSocketState.Open)
                await ws.CloseAsync(WebSocketCloseStatus.NormalClosure, "Disconnecting", CancellationToken.None);
        }
        catch { /* Best effort close */ }
        finally
        {
            ws.Dispose();
        }
    }

    public async ValueTask DisposeAsync()
    {
        if (_disposed) return;
        _disposed = true;

        _heartbeat.Stop();
        await DisposeWebSocketAsync();
        _sendLock.Dispose();
        _readStream.Dispose();
        _caCert?.Dispose();
    }
}
