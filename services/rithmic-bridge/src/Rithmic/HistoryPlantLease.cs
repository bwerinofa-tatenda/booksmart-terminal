using Serilog;

namespace BookSmart.Rithmic;

/// <summary>
/// The single HISTORY_PLANT session budget, made explicit in process.
///
/// Rithmic permits ONE HISTORY_PLANT session per login and evicts the incumbent with a
/// template 77 forced logout when a second login arrives. Measured 2026-08-05: 15 of 18
/// <c>live_bar_forced_logout</c> events landed within 10 ms of a one-shot
/// <c>history_plant_logged_in</c>, and the three that did not were three hours from any
/// replay. All 315 replays finished; only the live-bar side ever lost. The newer login wins.
///
/// This supersedes the assumption at <see cref="HistoryPlantClient"/>'s former private gate,
/// which recorded ">= 2 concurrent sessions are permitted" as UNCONFIRMED. It is 1.
///
/// Replays keep absolute priority, which is what Rithmic enforces anyway. The persistent
/// live-bar holder yields instead of fighting: registering a replay revokes the holder's
/// <see cref="LiveHold.YieldRequested"/> token immediately, before the replay queues for the
/// slot, and the live client may not reacquire until no replay is pending. That answers the
/// starvation objection which is why the live client did not take the old gate.
/// </summary>
public sealed class HistoryPlantLease
{
    private readonly ILogger _log = Log.ForContext<HistoryPlantLease>();

    // The one Rithmic session. Every login of either kind holds this for its lifetime.
    private readonly SemaphoreSlim _slot = new(1, 1);

    private readonly object _lock = new();

    // Replays that have registered and not yet released, whether or not they hold the slot.
    // Non-zero blocks the live client from acquiring, so a burst is not interleaved.
    private int _replaysPending;

    // Yield token of the current live holder, or null when there is none. Per session:
    // cleared on release so a revocation aimed at a dropped session cannot cancel the next
    // one's token, the same trap P10.13 fixed for the stable-reset timer.
    private CancellationTokenSource? _liveYield;

    // Completes when _replaysPending falls to zero. Replaced each time it rises from zero.
    private TaskCompletionSource _idle = CompletedSource();

    /// <summary>
    /// Register a replay and take the session. Registration happens first and synchronously,
    /// so the live holder is told to get out of the way before this call queues for the slot.
    /// Dispose the returned handle to release; disposal is idempotent.
    /// </summary>
    public async Task<IDisposable> AcquireForReplayAsync(CancellationToken ct)
    {
        CancellationTokenSource? revoke;
        lock (_lock)
        {
            if (_replaysPending++ == 0)
                _idle = new TaskCompletionSource(TaskCreationOptions.RunContinuationsAsynchronously);
            revoke = _liveYield;
        }

        if (revoke is not null)
        {
            _log.Information("{Event}", "rithmic.history_plant_live_yield_requested");
            // CancelAsync, not Cancel: the live client's registration aborts a socket, and
            // that must not run on the replay's thread inside its acquire path.
            await revoke.CancelAsync();
        }

        try
        {
            await _slot.WaitAsync(ct);
        }
        catch
        {
            Deregister();
            throw;
        }

        return new Hold(() =>
        {
            _slot.Release();
            Deregister();
        });
    }

    /// <summary>
    /// Take the session for the persistent live-bar client. Blocks while any replay is
    /// pending. The returned hold carries a token that is cancelled when a replay wants the
    /// session; the caller must drop its connection and dispose the hold when it fires.
    /// </summary>
    public async Task<LiveHold> AcquireForLiveAsync(CancellationToken ct)
    {
        while (true)
        {
            Task idle;
            lock (_lock)
                idle = _replaysPending == 0 ? Task.CompletedTask : _idle.Task;

            await idle.WaitAsync(ct);
            await _slot.WaitAsync(ct);

            lock (_lock)
            {
                // A replay may have registered while this call was queued for the slot.
                // Hand it straight back rather than take a session about to be evicted.
                if (_replaysPending == 0)
                {
                    _liveYield = new CancellationTokenSource();
                    return new LiveHold(this, _liveYield);
                }
            }

            _slot.Release();
        }
    }

    private void Deregister()
    {
        lock (_lock)
        {
            if (--_replaysPending == 0)
                _idle.TrySetResult();
        }
    }

    private void ReleaseLive(CancellationTokenSource yield)
    {
        lock (_lock)
        {
            if (ReferenceEquals(_liveYield, yield))
                _liveYield = null;
        }

        yield.Dispose();
        _slot.Release();
    }

    private static TaskCompletionSource CompletedSource()
    {
        var source = new TaskCompletionSource(TaskCreationOptions.RunContinuationsAsynchronously);
        source.SetResult();
        return source;
    }

    /// <summary>
    /// A held live-bar session. <see cref="YieldRequested"/> fires when a replay needs the
    /// plant; the holder must disconnect and dispose. Disposal is idempotent.
    /// </summary>
    public sealed class LiveHold : IDisposable
    {
        private readonly HistoryPlantLease _lease;
        private readonly CancellationTokenSource _yield;
        private int _released;

        internal LiveHold(HistoryPlantLease lease, CancellationTokenSource yield)
        {
            _lease = lease;
            _yield = yield;
        }

        public CancellationToken YieldRequested => _yield.Token;

        public void Dispose()
        {
            if (Interlocked.Exchange(ref _released, 1) != 0) return;
            _lease.ReleaseLive(_yield);
        }
    }

    private sealed class Hold : IDisposable
    {
        private readonly Action _release;
        private int _released;

        internal Hold(Action release) => _release = release;

        public void Dispose()
        {
            if (Interlocked.Exchange(ref _released, 1) != 0) return;
            _release();
        }
    }
}
