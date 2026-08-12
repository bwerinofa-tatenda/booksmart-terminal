namespace BookSmart.Rithmic;

/// <summary>
/// Ordered Rithmic gateway list with failover rotation. Only TRANSPORT failures
/// (handshake timeout / socket / TLS) count toward rotation: after 3 consecutive
/// transport failures on the current gateway the selector advances to the next
/// gateway that is not in its per-gateway cooldown (default 5 min). AUTH failures
/// (rp_code login rejection) never rotate — a wrong credential is not fixed by a
/// different gateway. A proven-stable session resets the preference back to the
/// first gateway, but only when that gateway is not itself still cooling down.
/// Thread-safe: the main connection drives rotation; the history
/// and live-bar clients only READ <see cref="Current"/>.
/// </summary>
public sealed class GatewaySelector
{
    private const int RotateAfterConsecutiveFailures = 3;

    private readonly object _lock = new();
    private readonly List<string> _gateways;
    private readonly TimeSpan _cooldown;
    private readonly Dictionary<int, DateTime> _cooldownUntilUtc = new();
    private int _index;
    private int _consecutiveTransportFailures;
    private long _rotations;
    private string? _lastError;

    public GatewaySelector(IReadOnlyList<string> gateways, TimeSpan? cooldown = null)
    {
        if (gateways is null || gateways.Count == 0)
            throw new ArgumentException("At least one gateway is required", nameof(gateways));
        _gateways = gateways.ToList();
        _cooldown = cooldown ?? TimeSpan.FromMinutes(5);
    }

    public string Current { get { lock (_lock) return _gateways[_index]; } }

    public long Rotations { get { lock (_lock) return _rotations; } }

    public string? LastError { get { lock (_lock) return _lastError; } }

    /// <summary>
    /// Record a transport-class failure (handshake timeout / socket / TLS). Rotates
    /// to the next non-cooldown gateway once <see cref="RotateAfterConsecutiveFailures"/>
    /// consecutive transport failures have landed on the current gateway. The gateway
    /// being left is placed on cooldown so a flap does not immediately rotate back.
    /// </summary>
    public void ReportTransportFailure(string? error = null)
    {
        lock (_lock)
        {
            _lastError = error;
            _consecutiveTransportFailures++;
            if (_consecutiveTransportFailures < RotateAfterConsecutiveFailures) return;
            _consecutiveTransportFailures = 0;
            if (_gateways.Count == 1) return;

            var now = DateTime.UtcNow;
            var from = _index;
            for (var step = 1; step < _gateways.Count; step++)
            {
                var candidate = (from + step) % _gateways.Count;
                if (_cooldownUntilUtc.TryGetValue(candidate, out var until) && until > now)
                    continue; // still cooling down — skip
                _cooldownUntilUtc[from] = now + _cooldown;
                _index = candidate;
                _rotations++;
                return;
            }
            // Every alternate gateway is in cooldown — stay put (cooldown honored).
        }
    }

    /// <summary>Record an auth-class failure (login rp_code rejection). Never rotates.</summary>
    public void ReportAuthFailure(string? error = null)
    {
        lock (_lock)
        {
            _lastError = error;
            // Record the error only. An auth failure (wrong credential) is orthogonal to
            // transport health, so it must NOT reset the consecutive-transport-failure
            // streak — otherwise intermittent auth rejections would mask a dead regional
            // gateway and prevent rotation (P10.5).
        }
    }

    /// <summary>
    /// A session proved stable: clear the consecutive-failure count and reset the
    /// preference back to the first (primary) gateway, unless the primary is still
    /// inside its own cooldown window, in which case the current gateway is kept.
    /// </summary>
    public void ReportStableSession()
    {
        lock (_lock)
        {
            _consecutiveTransportFailures = 0;
            // Returning to the head of the list still has to honour that gateway's
            // cooldown. Without this check a session that merely survived 60 seconds
            // bypasses the cooldown ReportTransportFailure had just written, and the
            // next reconnect goes straight back to the gateway that was failing. That
            // is not hypothetical: it executed in production on 2026-08-11, sending
            // the bridge back to a gateway that failed again ten seconds later.
            if (_cooldownUntilUtc.TryGetValue(0, out var until) && until > DateTime.UtcNow)
                return;
            _index = 0;
        }
    }
}
