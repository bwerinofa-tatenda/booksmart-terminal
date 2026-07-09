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
/// - Triggers reconnect if no response in 2.5x interval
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
    private TaskCompletionSource<bool>? _pendingHeartbeat;
    private CancellationTokenSource? _proactiveCts;
    private Task? _proactiveTask;

    public event Action? OnHeartbeatTimeout;

    public double LastRttMs => _lastRttMs;
    public long HeartbeatCount => Interlocked.Read(ref _heartbeatCount);
    public DateTime LastHeartbeatUtc => _lastHeartbeatUtc;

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

        _pendingHeartbeat?.TrySetResult(true);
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
        _pendingHeartbeat?.TrySetCanceled();
        _pendingHeartbeat = null;
    }

    private async Task ProactiveHeartbeatLoop(CancellationToken ct)
    {
        var sendInterval = TimeSpan.FromSeconds(_intervalSeconds / 2.0);
        var timeoutDuration = TimeSpan.FromSeconds(_intervalSeconds * 2.5);

        _log.Information("{Event} {SendIntervalMs} {TimeoutMs}",
            "rithmic.heartbeat_loop_started",
            sendInterval.TotalMilliseconds,
            timeoutDuration.TotalMilliseconds);

        while (!ct.IsCancellationRequested)
        {
            try
            {
                await Task.Delay(sendInterval, ct);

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

                _pendingHeartbeat = new TaskCompletionSource<bool>(TaskCreationOptions.RunContinuationsAsynchronously);
                _rttWatch.Restart();

                await _sendFrame(request.ToByteArray(), ct);

                // Wait for response with timeout
                var completed = await Task.WhenAny(
                    _pendingHeartbeat.Task,
                    Task.Delay(timeoutDuration, ct));

                if (completed != _pendingHeartbeat.Task)
                {
                    _log.Error("{Event} {TimeoutMs}",
                        "rithmic.heartbeat_timeout", timeoutDuration.TotalMilliseconds);
                    OnHeartbeatTimeout?.Invoke();
                    return; // Exit loop — reconnection will restart it
                }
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
