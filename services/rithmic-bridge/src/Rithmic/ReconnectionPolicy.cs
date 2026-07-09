using Serilog;

namespace BookSmart.Rithmic;

/// <summary>
/// Exponential backoff with jitter for reconnection attempts.
/// Base: 1s, Max: 60s, Jitter: ±25%
/// </summary>
public sealed class ReconnectionPolicy
{
    private readonly ILogger _log = Log.ForContext<ReconnectionPolicy>();
    private readonly double _baseDelaySeconds;
    private readonly double _maxDelaySeconds;
    private readonly Random _rng = new();
    private int _attempt;

    public ReconnectionPolicy(double baseDelaySeconds = 1.0, double maxDelaySeconds = 60.0)
    {
        _baseDelaySeconds = baseDelaySeconds;
        _maxDelaySeconds = maxDelaySeconds;
    }

    public int Attempt => _attempt;

    public void Reset()
    {
        _attempt = 0;
    }

    public async Task<TimeSpan> WaitAsync(string reason, CancellationToken ct)
    {
        _attempt++;
        var exponential = _baseDelaySeconds * Math.Pow(2, _attempt - 1);
        var capped = Math.Min(exponential, _maxDelaySeconds);

        // Add ±25% jitter
        var jitter = capped * (_rng.NextDouble() * 0.5 - 0.25);
        var delay = TimeSpan.FromSeconds(Math.Max(0.1, capped + jitter));

        _log.Information("{Event} {Attempt} {Reason} {DelayS}",
            "rithmic.reconnecting", _attempt, reason, delay.TotalSeconds);

        await Task.Delay(delay, ct);
        return delay;
    }
}
