using Serilog;

namespace BookSmart.Nats;

/// <summary>
/// Bounded retry around the bridge's FIRST NATS connect.
///
/// NatsOpts' reconnect settings (MaxReconnectRetry, ReconnectWaitMin/Max) are
/// documented as applying when an established connection is lost. They do not
/// cover the initial connect: MaxReconnectRetry already defaults to unlimited,
/// so if it did, the bridge could not have died on its first attempt at all.
/// It did, on 2026-08-12, 1.8s before nats-server was ready.
///
/// Past the budget the exception propagates and the process exits exactly as it
/// did before. That is deliberate: `restart: unless-stopped` then retries from a
/// clean slate, which is a better answer to a genuinely absent NATS than a
/// process that retries forever and never reports.
/// </summary>
internal static class NatsConnectRetry
{
    private static readonly ILogger _log = Log.ForContext(typeof(NatsConnectRetry));

    /// <summary>30 attempts 2s apart, so a 60s budget. The observed race was
    /// 1.8s; this covers a slow or loaded host bringing nats up.</summary>
    internal const int DefaultMaxAttempts = 30;

    internal static readonly TimeSpan DefaultDelay = TimeSpan.FromSeconds(2);

    /// <param name="what">Which connection, for the log line: several are opened.</param>
    internal static async Task<T> ConnectAsync<T>(
        string what,
        Func<Task<T>> connect,
        int maxAttempts,
        TimeSpan delay,
        CancellationToken ct)
    {
        for (var attempt = 1; ; attempt++)
        {
            try
            {
                var result = await connect();
                if (attempt > 1)
                {
                    _log.Information(
                        "{Event} {What} {Attempt}",
                        "nats.connect_recovered", what, attempt);
                }
                return result;
            }
            // Exhausting the budget rethrows the LAST failure, which is the one
            // describing why NATS is still unreachable now. A cancelled token
            // stops immediately and surfaces the connect error rather than
            // waiting out the remaining attempts during shutdown.
            catch (Exception ex) when (attempt < maxAttempts && !ct.IsCancellationRequested)
            {
                _log.Warning(
                    "{Event} {What} {Attempt} {MaxAttempts} {Error}",
                    "nats.connect_retry", what, attempt, maxAttempts, ex.Message);
                await Task.Delay(delay, ct);
            }
        }
    }
}
