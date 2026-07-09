namespace BookSmart.Rithmic;

/// <summary>
/// Thrown when a Rithmic login is rejected by rp_code (bad credentials / wrong
/// system). Classified as an AUTH failure by the gateway selector — auth
/// failures never trigger gateway rotation (another gateway won't fix creds).
/// </summary>
public sealed class RithmicLoginRejectedException : Exception
{
    public RithmicLoginRejectedException(string message) : base(message) { }
}

/// <summary>
/// Thrown when a HISTORY_PLANT login is denied with rp_code 13 (capacity /
/// too many concurrent sessions). One-shot replays retry with backoff inside
/// their timeout budget; the persistent live-bar client lets its reconnect
/// backoff handle it.
/// </summary>
public sealed class HistoryPlantBusyException : Exception
{
    public HistoryPlantBusyException(string message) : base(message) { }
}

/// <summary>
/// Thrown when a HISTORY_PLANT replay login is rejected with a non-success,
/// non-busy rp_code. Carries the rejected login rp_code so the replay status
/// can still report last_history_rpcode (P10.6) instead of null.
/// </summary>
public sealed class HistoryPlantLoginRejectedException : Exception
{
    public string RpCode { get; }

    public HistoryPlantLoginRejectedException(string message, string rpCode) : base(message)
    {
        RpCode = rpCode;
    }
}
