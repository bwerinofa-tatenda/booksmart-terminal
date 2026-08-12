using System.Diagnostics;
using Google.Protobuf;
using Rti;
using Serilog;

namespace BookSmart.Rithmic;

/// <summary>
/// Handles Rithmic heartbeats:
/// - Responds immediately to server RequestHeartbeat (template_id=18)
/// - Sends proactive RequestHeartbeat every heartbeat_interval/2
/// - Tracks RTT, warns if > 5s
/// - Triggers reconnect when NO FRAME OF ANY KIND has arrived for 1.5x interval
///
/// The last point is the T3 change, and it is the protocol's own model rather than
/// ours. The R|Protocol reference guide (docs/RProtocolAPI.0.89.0.0) describes the
/// heartbeat as a keep-alive the CLIENT owes the SERVER: clients send one "in order
/// to keep the connection active", the interval "is specified in the login response",
/// and requests "are not required when the client application is already receiving
/// updates or responses from the server within the threshold period". Nothing in it
/// bounds the REPLY latency, so reply latency is not a liveness signal.
///
/// This class previously reconnected when a reply did not arrive within 2.5x the
/// interval. Measured over 852 heartbeats / 19.7h the reply RTT ran p50 33.2ms but
/// p99 18.0s with a 101.2s maximum, so that rule tore down links that were carrying
/// ticks perfectly well, and a reconnect is expensive because the history plant
/// admits one session at a time. <see cref="LiveBarClient"/> already had the right
/// sensor on the other plant ("no bar OR heartbeat reply" for 90s); this mirrors it.
/// </summary>
public sealed class HeartbeatManager
{
    private readonly ILogger _log = Log.ForContext<HeartbeatManager>();
    private readonly Func<byte[], CancellationToken, Task> _sendFrame;
    private double _intervalSeconds = 60.0;
    private readonly Stopwatch _rttWatch = new();
    private long _heartbeatCount;
    private double _lastRttMs;
    private DateTime _lastHeartbeatUtc = DateTime.UtcNow;
    private CancellationTokenSource? _proactiveCts;
    private Task? _proactiveTask;

    // Monotonic-ish UTC ticks of the last frame received on this connection, updated
    // by the read loop for EVERY template and by the two heartbeat entry points below
    // (they are frame arrivals too, which keeps the class correct standalone rather
    // than only correct once the read loop is wired to it).
    private long _lastFrameTicksUtc = DateTime.UtcNow.Ticks;

    // True between sending a heartbeat and its reply. It no longer gates reconnection;
    // it survives so an unanswered heartbeat on a live link still leaves a trace,
    // which is the diagnostic the old timeout used to provide.
    private bool _awaitingReply;

    public event Action? OnHeartbeatTimeout;

    public double LastRttMs => _lastRttMs;
    public long HeartbeatCount => Interlocked.Read(ref _heartbeatCount);
    public DateTime LastHeartbeatUtc => _lastHeartbeatUtc;

    /// <summary>
    /// How long the link may stay silent before it is treated as dead. Derived from
    /// the server-supplied interval rather than fixed, because the protocol makes the
    /// login response authoritative for it. At the usual 60s interval this is 90s,
    /// the same window <see cref="LiveBarClient"/> uses.
    /// </summary>
    private TimeSpan StaleThreshold => TimeSpan.FromSeconds(_intervalSeconds * 1.5);

    public HeartbeatManager(Func<byte[], CancellationToken, Task> sendFrame)
    {
        _sendFrame = sendFrame;
    }

    public void SetInterval(double intervalSeconds)
    {
        _intervalSeconds = intervalSeconds;
        _log.Information("{Event} {Interval}",
            "rithmic.heartbeat_interval_set", intervalSeconds);
    }

    /// <summary>
    /// A frame of any template arrived: the link is alive. Called by the connection's
    /// read loop, which is the single choke point for inbound frames.
    /// </summary>
    public void NotifyFrameReceived()
    {
        Interlocked.Exchange(ref _lastFrameTicksUtc, DateTime.UtcNow.Ticks);
    }

    /// <summary>True when nothing has been received within <paramref name="threshold"/>.</summary>
    internal static bool IsLinkStale(DateTime nowUtc, DateTime lastFrameUtc, TimeSpan threshold) =>
        nowUtc - lastFrameUtc > threshold;

    /// <summary>
    /// True when the link has been silent past <see cref="StaleThreshold"/> as of
    /// <paramref name="nowUtc"/>. Split out so a frozen-clock test can drive the
    /// decision without waiting on the loop, mirroring LiveBarClient.AbortIfFrameStale.
    /// </summary>
    internal bool IsLinkDead(DateTime nowUtc) =>
        IsLinkStale(nowUtc, new DateTime(Interlocked.Read(ref _lastFrameTicksUtc), DateTimeKind.Utc), StaleThreshold);

    /// <summary>
    /// Server sent us RequestHeartbeat (18) — respond immediately with ResponseHeartbeat (19).
    /// </summary>
    public void HandleServerHeartbeatRequest(RequestHeartbeat request)
    {
        var response = new ResponseHeartbeat
        {
            TemplateId = 19,
            Ssboe = request.HasSsboe ? request.Ssboe : 0,
            Usecs = request.HasUsecs ? request.Usecs : 0,
        };

        var payload = response.ToByteArray();
        _ = _sendFrame(payload, CancellationToken.None);

        Interlocked.Increment(ref _heartbeatCount);
        _lastHeartbeatUtc = DateTime.UtcNow;
        NotifyFrameReceived();

        _log.Debug("{Event}", "rithmic.heartbeat_responded");
    }

    /// <summary>
    /// We received ResponseHeartbeat (19) in reply to our proactive heartbeat.
    /// </summary>
    public void HandleHeartbeatResponse(ResponseHeartbeat response)
    {
        _rttWatch.Stop();
        _lastRttMs = _rttWatch.Elapsed.TotalMilliseconds;
        _lastHeartbeatUtc = DateTime.UtcNow;
        NotifyFrameReceived();
        _awaitingReply = false;

        Interlocked.Increment(ref _heartbeatCount);

        if (_lastRttMs > 5000)
        {
            _log.Warning("{Event} {RttMs} {Interval}",
                "rithmic.heartbeat_slow", _lastRttMs, _intervalSeconds);
        }
        else
        {
            _log.Information("{Event} {RttMs} {Interval}",
                "rithmic.heartbeat", _lastRttMs, _intervalSeconds);
        }
    }

    /// <summary>
    /// Start the proactive heartbeat loop (send RequestHeartbeat every interval/2).
    /// </summary>
    public void Start()
    {
        Stop();
        _proactiveCts = new CancellationTokenSource();
        _proactiveTask = ProactiveHeartbeatLoop(_proactiveCts.Token);
    }

    public void Stop()
    {
        _proactiveCts?.Cancel();
        _proactiveCts?.Dispose();
        _proactiveCts = null;
        _awaitingReply = false;
    }

    private async Task ProactiveHeartbeatLoop(CancellationToken ct)
    {
        var sendInterval = TimeSpan.FromSeconds(_intervalSeconds / 2.0);
        var staleThreshold = StaleThreshold;

        _log.Information("{Event} {SendIntervalMs} {StaleThresholdMs}",
            "rithmic.heartbeat_loop_started",
            sendInterval.TotalMilliseconds,
            staleThreshold.TotalMilliseconds);

        while (!ct.IsCancellationRequested)
        {
            try
            {
                await Task.Delay(sendInterval, ct);

                // Liveness check BEFORE sending, and on frame arrival rather than reply
                // latency. The loop no longer blocks on the reply at all, so a slow or
                // missing reply cannot delay the next send or end the session on its own.
                var nowUtc = DateTime.UtcNow;
                if (IsLinkDead(nowUtc))
                {
                    var silentFor = nowUtc - new DateTime(
                        Interlocked.Read(ref _lastFrameTicksUtc), DateTimeKind.Utc);
                    _log.Error("{Event} {StaleThresholdMs} {SilentSeconds}",
                        "rithmic.heartbeat_timeout",
                        staleThreshold.TotalMilliseconds,
                        silentFor.TotalSeconds);
                    OnHeartbeatTimeout?.Invoke();
                    return; // Exit loop, reconnection will restart it
                }

                // An unanswered heartbeat on a link that is still carrying frames is no
                // longer fatal, but it is worth seeing: it is what the old timeout used
                // to report, and it is the shape a half-open socket would take.
                if (_awaitingReply)
                {
                    _log.Warning("{Event} {Interval}",
                        "rithmic.heartbeat_unanswered", _intervalSeconds);
                }

                // Send proactive heartbeat
                var now = DateTimeOffset.UtcNow;
                var ssboe = (int)now.ToUnixTimeSeconds();
                var usecs = now.Millisecond * 1000;

                var request = new RequestHeartbeat
                {
                    TemplateId = 18,
                    Ssboe = ssboe,
                    Usecs = usecs,
                };

                _awaitingReply = true;
                _rttWatch.Restart();

                await _sendFrame(request.ToByteArray(), ct);
            }
            catch (OperationCanceledException)
            {
                break;
            }
            catch (Exception ex)
            {
                _log.Error(ex, "{Event}", "rithmic.heartbeat_error");
            }
        }
    }
}
