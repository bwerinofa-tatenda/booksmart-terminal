using BookSmart.Rithmic;
using Xunit;

namespace BookSmart.Tests;

/// <summary>
/// Rithmic permits ONE HISTORY_PLANT session per login and evicts the incumbent when a
/// second login arrives (measured 2026-08-05: 15 of 18 live-bar forced logouts landed
/// within 10 ms of a one-shot replay login). The lease makes that budget explicit in
/// process so the two clients hand the slot over instead of fighting for it.
///
/// Replays keep absolute priority, which is what Rithmic already enforces anyway.
/// </summary>
public class HistoryPlantLeaseTests
{
    private static readonly TimeSpan Timeout = TimeSpan.FromSeconds(5);

    [Fact]
    public async Task LiveHolder_IsRevoked_WhenReplayRegisters()
    {
        var lease = new HistoryPlantLease();
        using var live = await lease.AcquireForLiveAsync(CancellationToken.None);

        Assert.False(live.YieldRequested.IsCancellationRequested);

        // Start a replay; it cannot acquire yet, but registering must revoke the holder.
        var replay = Task.Run(() => lease.AcquireForReplayAsync(CancellationToken.None));

        await WaitFor(() => live.YieldRequested.IsCancellationRequested);
        Assert.True(live.YieldRequested.IsCancellationRequested);

        live.Dispose();
        (await replay.WaitAsync(Timeout)).Dispose();
    }

    [Fact]
    public async Task Replay_DoesNotAcquire_UntilLiveHolderReleases()
    {
        var lease = new HistoryPlantLease();
        var live = await lease.AcquireForLiveAsync(CancellationToken.None);

        var replay = lease.AcquireForReplayAsync(CancellationToken.None);
        await WaitFor(() => live.YieldRequested.IsCancellationRequested);

        // The holder has been asked to yield but has not yet done so: the slot is still taken.
        Assert.False(replay.IsCompleted);

        live.Dispose();
        (await replay.WaitAsync(Timeout)).Dispose();
    }

    [Fact]
    public async Task LiveClient_Waits_WhileAnyReplayIsPending()
    {
        var lease = new HistoryPlantLease();
        using var replay = await lease.AcquireForReplayAsync(CancellationToken.None);

        var live = lease.AcquireForLiveAsync(CancellationToken.None);
        await Task.Delay(50);
        Assert.False(live.IsCompleted);

        replay.Dispose();
        (await live.WaitAsync(Timeout)).Dispose();
    }

    [Fact]
    public async Task LiveClient_KeepsWaiting_WhileReplaysArriveBackToBack()
    {
        // The startup hydration burst is ~25 replay logins a minute. The live client must
        // not slip in between two of them, take the slot, and be evicted 10 ms later.
        var lease = new HistoryPlantLease();
        var first = await lease.AcquireForReplayAsync(CancellationToken.None);
        var second = lease.AcquireForReplayAsync(CancellationToken.None);

        var live = lease.AcquireForLiveAsync(CancellationToken.None);

        first.Dispose();
        var secondHeld = await second.WaitAsync(Timeout);

        await Task.Delay(50);
        Assert.False(live.IsCompleted);

        secondHeld.Dispose();
        (await live.WaitAsync(Timeout)).Dispose();
    }

    [Fact]
    public async Task Replays_StillSerialise_AgainstEachOther()
    {
        // The behaviour HistoryPlantClient's own gate provided must survive the move.
        var lease = new HistoryPlantLease();
        using var first = await lease.AcquireForReplayAsync(CancellationToken.None);

        var second = lease.AcquireForReplayAsync(CancellationToken.None);
        await Task.Delay(50);
        Assert.False(second.IsCompleted);

        first.Dispose();
        (await second.WaitAsync(Timeout)).Dispose();
    }

    [Fact]
    public async Task YieldToken_IsPerSession_NotShared()
    {
        // A revocation aimed at a dropped session must not cancel the next one's token,
        // the same trap P10.13 fixed for the stable-reset timer.
        var lease = new HistoryPlantLease();
        var live = await lease.AcquireForLiveAsync(CancellationToken.None);
        var replay = lease.AcquireForReplayAsync(CancellationToken.None);
        await WaitFor(() => live.YieldRequested.IsCancellationRequested);
        live.Dispose();
        (await replay.WaitAsync(Timeout)).Dispose();

        using var live2 = await lease.AcquireForLiveAsync(CancellationToken.None);
        Assert.False(live2.YieldRequested.IsCancellationRequested);
    }

    private static async Task WaitFor(Func<bool> condition)
    {
        var deadline = DateTime.UtcNow + Timeout;
        while (DateTime.UtcNow < deadline)
        {
            if (condition()) return;
            await Task.Delay(5);
        }

        Assert.Fail("condition not met within timeout");
    }
}
