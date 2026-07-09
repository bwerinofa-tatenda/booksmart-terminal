using System.Buffers.Binary;
using System.Net.Security;
using System.Net.WebSockets;
using System.Security.Cryptography.X509Certificates;
using Google.Protobuf;
using BookSmart.Configuration;
using BookSmart.Models;
using BookSmart.Nats;
using Rti;
using Serilog;

namespace BookSmart.Rithmic;

public enum HistoryBarKind
{
    Minute,
    Second,
    Daily,
    VolumeProfile,
}

/// <summary>
/// One-shot client for Rithmic's HISTORY_PLANT. Each call to
/// <see cref="ReplayHistoryAsync"/> opens a fresh WSS connection,
/// replays bars, publishes every received bar to NATS, and sends a
/// single completion status per request_id.
/// </summary>
public sealed class HistoryPlantClient
{
    private readonly ILogger _log = Log.ForContext<HistoryPlantClient>();
    private readonly RithmicConfig _config;
    private readonly NatsPublisher _publisher;
    private readonly GatewaySelector _gatewaySelector;
    private readonly X509Certificate2? _caCert;

    // HISTORY_PLANT session budget: empirically >= 2 concurrent sessions are permitted on this login
    // (the persistent LiveBarClient session and one-shot replays coexisted in production, 2026-06-15).
    // The exact ceiling is UNCONFIRMED with Rithmic. This gate serializes one-shot REPLAY logins to avoid
    // rp_code 13 capacity denials under burst; it does NOT mean "one session per login", and LiveBarClient
    // intentionally does not take this gate (a persistent holder would starve replays). If Rithmic confirms
    // the real budget, record it here and in RITHMIC_HISTORY_SINGLE_OWNER's doc line.
    private static readonly SemaphoreSlim _historyPlantGate = new(1, 1);

    // Bar counts that exactly hit a suspected Rithmic server-side replay cap — a reply
    // of exactly this size is treated as TRUNCATED (a failure), not complete. Confirm
    // the real caps with Rithmic.
    private const int HistoryReplayCapPrimary = 5000;
    private const int HistoryReplayCapSecondary = 10000;

    // rp_code 13 busy-retry backoff (seconds) inside the per-replay timeout budget.
    private static readonly int[] BusyRetryDelaysSeconds = { 5, 15, 30 };

    private const int RequestTimeBarReplayTemplateId = 202;
    private const int ResponseTimeBarReplayTemplateId = 203;
    private const int RequestVolumeProfileMinuteBarsTemplateId = 208;
    private const int ResponseVolumeProfileMinuteBarsTemplateId = 209;
    private const int ResponseLoginTemplateId = 11;
    private const int RequestHeartbeatTemplateId = 18;
    private const int ResponseHeartbeatTemplateId = 19;
    private const int RejectTemplateId = 75;
    private const int ForcedLogoutTemplateId = 77;

    public HistoryPlantClient(RithmicConfig config, NatsPublisher publisher, GatewaySelector gatewaySelector)
    {
        _config = config;
        _publisher = publisher;
        _gatewaySelector = gatewaySelector;

        if (File.Exists(config.SslCertPath))
        {
            _caCert = LoadPemCertificate(config.SslCertPath);
        }
    }

    public async Task<int> ReplayHistoryAsync(
        string requestId,
        string symbol,
        string exchange,
        long startSsboe,
        long finishSsboe,
        HistoryBarKind barKind,
        int barPeriodMinutes,
        int barPeriodSeconds,
        TimeSpan timeout,
        CancellationToken ct)
    {
        // Acquire the gate on the caller's token BEFORE starting the per-request
        // timeout clock, so a queued replay does not burn its timeout budget while
        // waiting. The whole connect->login->replay->close lifetime is serialized.
        await _historyPlantGate.WaitAsync(ct);
        try
        {
            using var timeoutCts = CancellationTokenSource.CreateLinkedTokenSource(ct);
            timeoutCts.CancelAfter(timeout);
            var token = timeoutCts.Token;
            var barKindName = BarKindName(barKind);
            var replayKind = barKind == HistoryBarKind.VolumeProfile ? "volume_profile" : "time";

            var barCount = 0;
            string? errorMessage = null;
            string? lastRpCode = null;

            // rp_code 13 = HISTORY_PLANT busy: retry the whole connect->login->replay
            // a few times with backoff inside the timeout budget before giving up.
            for (var attempt = 0; ; attempt++)
            {
                try
                {
                    (barCount, errorMessage, lastRpCode) = await TryReplayOnceAsync(
                        requestId, symbol, exchange, startSsboe, finishSsboe,
                        barKind, barKindName, barPeriodMinutes, barPeriodSeconds, token);
                    break;
                }
                catch (HistoryPlantBusyException ex)
                {
                    lastRpCode = "13";
                    if (attempt >= BusyRetryDelaysSeconds.Length || token.IsCancellationRequested)
                    {
                        errorMessage = "history_plant_busy: " + ex.Message;
                        break;
                    }
                    var delaySeconds = BusyRetryDelaysSeconds[attempt] + Random.Shared.NextDouble() * 2.0;
                    _log.Warning("{Event} {RequestId} {Attempt} {DelaySeconds}",
                        "rithmic.history_plant_busy_retry", requestId, attempt + 1, delaySeconds);
                    try
                    {
                        await Task.Delay(TimeSpan.FromSeconds(delaySeconds), token);
                    }
                    catch (OperationCanceledException)
                    {
                        errorMessage = "history_plant_busy_timeout";
                        break;
                    }
                }
                catch (OperationCanceledException) when (timeoutCts.IsCancellationRequested && !ct.IsCancellationRequested)
                {
                    errorMessage = $"timeout after {timeout.TotalSeconds:F0}s";
                    break;
                }
                catch (HistoryPlantLoginRejectedException ex)
                {
                    lastRpCode = ex.RpCode;
                    errorMessage = ex.Message;
                    _log.Error(ex, "{Event} {RequestId} {Symbol} {Exchange} {BarKind}",
                        "rithmic.history_replay_error", requestId, symbol, exchange, barKindName);
                    break;
                }
                catch (Exception ex)
                {
                    errorMessage = ex.Message;
                    _log.Error(ex, "{Event} {RequestId} {Symbol} {Exchange} {BarKind}",
                        "rithmic.history_replay_error", requestId, symbol, exchange, barKindName);
                    break;
                }
            }

            var status = DeriveReplayStatus(barCount, errorMessage);
            if (status == "truncated")
            {
                _log.Warning("{Event} {RequestId} {Symbol} {Exchange} {BarKind} {BarCount}",
                    "history.replay_truncated", requestId, symbol, exchange, barKindName, barCount);
            }

            try
            {
                await _publisher.PublishHistoryStatusAsync(
                    requestId, symbol, exchange, status, barCount, errorMessage,
                    replayKind, barKindName, lastRpCode);
            }
            catch (Exception ex)
            {
                _log.Error(ex, "{Event}", "rithmic.history_status_publish_error");
            }

            _log.Information("{Event} {RequestId} {Symbol} {Exchange} {Status} {BarCount} {ReplayKind} {BarKind} {Error}",
                "rithmic.history_replay_finished",
                requestId,
                symbol,
                exchange,
                status,
                barCount,
                replayKind,
                barKindName,
                errorMessage);

            return barCount;
        }
        finally
        {
            _historyPlantGate.Release();
        }
    }

    /// <summary>
    /// One connect->login->replay->close attempt. Returns the bar count, any
    /// replay-level error message, and the login rp_code. Throws
    /// <see cref="HistoryPlantBusyException"/> when the login is denied with
    /// rp_code 13 so the caller can retry with backoff.
    /// </summary>
    private async Task<(int BarCount, string? Error, string? LastRpCode)> TryReplayOnceAsync(
        string requestId,
        string symbol,
        string exchange,
        long startSsboe,
        long finishSsboe,
        HistoryBarKind barKind,
        string barKindName,
        int barPeriodMinutes,
        int barPeriodSeconds,
        CancellationToken token)
    {
        ClientWebSocket? ws = null;
        try
        {
            ws = CreateWebSocket();
            var uri = new Uri(_config.GetWssUri(_gatewaySelector.Current));
            await ws.ConnectAsync(uri, token);

            await SendFrameAsync(ws, BuildLoginRequest(), token);
            var loginPayload = await ReadFrameOfTemplateAsync(ws, ResponseLoginTemplateId, token);
            var loginResp = ResponseLogin.Parser.ParseFrom(loginPayload);
            var rpCodes = string.Join(", ", loginResp.RpCode);
            var lastRpCode = string.Join(",", loginResp.RpCode);

            if (RpCodes.IsHistoryPlantBusy(loginResp.RpCode))
                throw new HistoryPlantBusyException($"HISTORY_PLANT busy: rp_code=[{rpCodes}]");
            if (!RpCodes.IsSuccess(loginResp.RpCode))
            {
                // Carry the rejected login rp_code out so the replay status still reports
                // last_history_rpcode (P10.6) rather than dropping it on the throw.
                throw new HistoryPlantLoginRejectedException(
                    $"HISTORY_PLANT login failed: rp_code=[{rpCodes}] user_msg=[{string.Join(", ", loginResp.UserMsg)}]",
                    lastRpCode);
            }

            _log.Information("{Event} {RequestId} {Symbol} {Exchange} {BarKind}",
                "rithmic.history_plant_logged_in", requestId, symbol, exchange, barKindName);

            int barCount;
            string? errorMessage;
            switch (barKind)
            {
                case HistoryBarKind.Minute:
                case HistoryBarKind.Second:
                case HistoryBarKind.Daily:
                    (barCount, errorMessage) = await TryReplayTimeBarsAsync(
                        ws, requestId, symbol, exchange, startSsboe, finishSsboe,
                        barKind, barPeriodMinutes, barPeriodSeconds, token);
                    break;

                case HistoryBarKind.VolumeProfile:
                    (barCount, errorMessage) = await TryReplayVolumeProfileBarsAsync(
                        ws, requestId, symbol, exchange, startSsboe, finishSsboe, barPeriodMinutes, token);
                    break;

                default:
                    throw new ArgumentOutOfRangeException(nameof(barKind), barKind, "Unsupported history bar kind");
            }

            return (barCount, errorMessage, lastRpCode);
        }
        finally
        {
            if (ws != null)
            {
                try
                {
                    if (ws.State == WebSocketState.Open)
                        await ws.CloseAsync(WebSocketCloseStatus.NormalClosure, "history_done", CancellationToken.None);
                }
                catch { /* best effort */ }
                ws.Dispose();
            }
        }
    }

    /// <summary>
    /// Derive the replay status. A reply that exactly hits a suspected server-side
    /// cap (5000/10000 bars) is TRUNCATED — treated as a failure by the Python
    /// backfill, not a partial success. Confirm the real caps with Rithmic.
    /// </summary>
    internal static string DeriveReplayStatus(int barCount, string? errorMessage)
    {
        if (errorMessage != null) return "error";
        if (barCount == 0) return "empty";
        if (barCount == HistoryReplayCapPrimary || barCount == HistoryReplayCapSecondary)
            return "truncated";
        return "complete";
    }

    internal static byte[] BuildTimeBarReplayRequestPayload(
        string requestId,
        string symbol,
        string exchange,
        long startSsboe,
        long finishSsboe,
        HistoryBarKind barKind,
        int barPeriodMinutes,
        int barPeriodSeconds)
    {
        var request = new RequestTimeBarReplay
        {
            TemplateId = RequestTimeBarReplayTemplateId,
            Symbol = symbol,
            Exchange = exchange,
            BarType = barKind switch
            {
                HistoryBarKind.Minute => RequestTimeBarReplay.Types.BarType.MinuteBar,
                HistoryBarKind.Second => RequestTimeBarReplay.Types.BarType.SecondBar,
                HistoryBarKind.Daily => RequestTimeBarReplay.Types.BarType.DailyBar,
                _ => throw new ArgumentOutOfRangeException(nameof(barKind), barKind, "Unsupported time-bar kind"),
            },
            BarTypePeriod = barKind switch
            {
                HistoryBarKind.Minute => barPeriodMinutes,
                HistoryBarKind.Second => barPeriodSeconds,
                HistoryBarKind.Daily => 1,
                _ => throw new ArgumentOutOfRangeException(nameof(barKind), barKind, "Unsupported time-bar kind"),
            },
            StartIndex = checked((int)startSsboe),
            FinishIndex = checked((int)finishSsboe),
        };
        request.UserMsg.Add(requestId);
        return request.ToByteArray();
    }

    internal static byte[] BuildVolumeProfileMinuteBarsRequestPayload(
        string requestId,
        string symbol,
        string exchange,
        long startSsboe,
        long finishSsboe,
        int barPeriodMinutes)
    {
        var request = new RequestVolumeProfileMinuteBars
        {
            TemplateId = RequestVolumeProfileMinuteBarsTemplateId,
            Symbol = symbol,
            Exchange = exchange,
            BarTypePeriod = barPeriodMinutes,
            StartIndex = checked((int)startSsboe),
            FinishIndex = checked((int)finishSsboe),
        };
        request.UserMsg.Add(requestId);
        return request.ToByteArray();
    }

    internal static HistoricalBar MapTimeBarResponse(
        string requestId,
        string symbol,
        string exchange,
        HistoryBarKind barKind,
        ResponseTimeBarReplay response) => new()
    {
        RequestId = requestId,
        Symbol = symbol,
        Exchange = exchange,
        Ssboe = response.Marker,
        Usecs = 0,
        OpenPrice = response.HasOpenPrice ? response.OpenPrice : 0.0,
        HighPrice = response.HasHighPrice ? response.HighPrice : 0.0,
        LowPrice = response.HasLowPrice ? response.LowPrice : 0.0,
        ClosePrice = response.ClosePrice,
        Volume = response.HasVolume ? response.Volume : 0UL,
        BidVolume = response.HasBidVolume ? response.BidVolume : 0UL,
        AskVolume = response.HasAskVolume ? response.AskVolume : 0UL,
        NumTrades = response.HasNumTrades ? response.NumTrades : 0UL,
        SettlementPrice = barKind == HistoryBarKind.Daily && response.HasSettlementPrice
            ? response.SettlementPrice
            : null,
    };

    internal static HistoricalBar MapVolumeProfileResponse(
        string requestId,
        string symbol,
        string exchange,
        ResponseVolumeProfileMinuteBars response) => new()
    {
        RequestId = requestId,
        Symbol = symbol,
        Exchange = exchange,
        Ssboe = response.Marker,
        Usecs = 0,
        OpenPrice = response.HasOpenPrice ? response.OpenPrice : 0.0,
        HighPrice = response.HasHighPrice ? response.HighPrice : 0.0,
        LowPrice = response.HasLowPrice ? response.LowPrice : 0.0,
        ClosePrice = response.HasClosePrice ? response.ClosePrice : 0.0,
        Volume = response.HasVolume ? response.Volume : 0UL,
        BidVolume = response.HasBidVolume ? response.BidVolume : 0UL,
        AskVolume = response.HasAskVolume ? response.AskVolume : 0UL,
        NumTrades = response.HasNumTrades ? response.NumTrades : 0UL,
        ProfilePrices = response.ProfilePrice.ToArray(),
        ProfileBidVolumes = response.ProfileBidVolume.Select(v => (long)v).ToArray(),
        ProfileAskVolumes = response.ProfileAskVolume.Select(v => (long)v).ToArray(),
        ProfileNoAggressorVolumes = response.ProfileNoAggressorVolume.Select(v => (long)v).ToArray(),
    };

    private async Task<(int BarCount, string? Error)> TryReplayTimeBarsAsync(
        ClientWebSocket ws,
        string requestId,
        string symbol,
        string exchange,
        long startSsboe,
        long finishSsboe,
        HistoryBarKind barKind,
        int barPeriodMinutes,
        int barPeriodSeconds,
        CancellationToken token)
    {
        await SendFrameAsync(
            ws,
            BuildTimeBarReplayRequestPayload(
                requestId,
                symbol,
                exchange,
                startSsboe,
                finishSsboe,
                barKind,
                barPeriodMinutes,
                barPeriodSeconds),
            token);

        var barCount = 0;
        string? error = null;

        while (!token.IsCancellationRequested)
        {
            var (templateId, payload) = await ReadFrameAsync(ws, token);

            if (HandleControlFrame(ws, templateId, payload, out var controlError))
            {
                if (controlError != null)
                {
                    error = controlError;
                    break;
                }
                continue;
            }

            if (templateId != ResponseTimeBarReplayTemplateId)
                continue;

            var response = ResponseTimeBarReplay.Parser.ParseFrom(payload);

            if (response.RqHandlerRpCode.Count > 0
                && response.RqHandlerRpCode.Any(c => !string.IsNullOrEmpty(c) && c != "0"))
            {
                error = "time_bar_rq_handler_rp_code=" + string.Join(",", response.RqHandlerRpCode);
                break;
            }

            if (response.HasClosePrice && response.HasMarker)
            {
                await _publisher.PublishHistoryBarAsync(
                    MapTimeBarResponse(requestId, symbol, exchange, barKind, response));
                barCount++;
            }

            if (response.RqHandlerRpCode.Count == 0 && response.RpCode.Count > 0)
            {
                if (response.RpCode.Any(c => !string.IsNullOrEmpty(c) && c != "0"))
                    error = "time_bar_rp_code=" + string.Join(",", response.RpCode);
                break;
            }
        }

        return (barCount, error);
    }

    private async Task<(int BarCount, string? Error)> TryReplayVolumeProfileBarsAsync(
        ClientWebSocket ws,
        string requestId,
        string symbol,
        string exchange,
        long startSsboe,
        long finishSsboe,
        int barPeriodMinutes,
        CancellationToken token)
    {
        await SendFrameAsync(
            ws,
            BuildVolumeProfileMinuteBarsRequestPayload(
                requestId, symbol, exchange, startSsboe, finishSsboe, barPeriodMinutes),
            token);

        var barCount = 0;
        string? error = null;

        while (!token.IsCancellationRequested)
        {
            var (templateId, payload) = await ReadFrameAsync(ws, token);

            if (HandleControlFrame(ws, templateId, payload, out var controlError))
            {
                if (controlError != null)
                {
                    error = controlError;
                    break;
                }
                continue;
            }

            if (templateId != ResponseVolumeProfileMinuteBarsTemplateId)
                continue;

            var response = ResponseVolumeProfileMinuteBars.Parser.ParseFrom(payload);

            var rqCodes = response.RqHandlerRpCode
                .Where(c => !string.IsNullOrEmpty(c))
                .ToArray();
            if (rqCodes.Length > 0)
            {
                _log.Information("{Event} {RequestId} {RpCode}",
                    "rithmic.history_volume_profile_rq_handler_rp_code",
                    requestId,
                    string.Join(",", rqCodes));
            }

            if (response.HasClosePrice && response.HasMarker)
            {
                await _publisher.PublishHistoryBarAsync(
                    MapVolumeProfileResponse(requestId, symbol, exchange, response));
                barCount++;
            }

            if (response.RqHandlerRpCode.Count == 0 && response.RpCode.Count > 0)
            {
                if (response.RpCode.Any(c => !string.IsNullOrEmpty(c) && c != "0"))
                    error = "volume_profile_rp_code=" + string.Join(",", response.RpCode);
                break;
            }
        }

        return (barCount, error);
    }

    private static string BarKindName(HistoryBarKind barKind) =>
        barKind switch
        {
            HistoryBarKind.Minute => "minute",
            HistoryBarKind.Second => "second",
            HistoryBarKind.Daily => "daily",
            HistoryBarKind.VolumeProfile => "volume_profile",
            _ => throw new ArgumentOutOfRangeException(nameof(barKind), barKind, "Unsupported history bar kind"),
        };

    /// <summary>
    /// Handle heartbeat, reject, and forced-logout frames inline during replay.
    /// Returns true if the frame was consumed (caller should continue/break).
    /// Sets <paramref name="error"/> if the frame is fatal.
    /// </summary>
    private bool HandleControlFrame(
        ClientWebSocket ws, int templateId, byte[] payload, out string? error)
    {
        error = null;
        switch (templateId)
        {
            case RequestHeartbeatTemplateId:
                var reqHb = RequestHeartbeat.Parser.ParseFrom(payload);
                var respHb = new ResponseHeartbeat
                {
                    TemplateId = ResponseHeartbeatTemplateId,
                    Ssboe = reqHb.HasSsboe ? reqHb.Ssboe : 0,
                    Usecs = reqHb.HasUsecs ? reqHb.Usecs : 0,
                };
                _ = SendFrameAsync(ws, respHb.ToByteArray(), CancellationToken.None);
                _log.Debug("{Event}", "rithmic.history_heartbeat_responded");
                return true;

            case ResponseHeartbeatTemplateId:
                _log.Debug("{Event}", "rithmic.history_heartbeat_received");
                return true;

            case RejectTemplateId:
                var reject = Reject.Parser.ParseFrom(payload);
                error = $"reject: {string.Join(", ", reject.UserMsg)}";
                _log.Warning("{Event} {Error}", "rithmic.history_reject", error);
                return true;

            case ForcedLogoutTemplateId:
                error = "forced_logout";
                _log.Warning("{Event}", "rithmic.history_forced_logout");
                return true;

            default:
                return false;
        }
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
}
