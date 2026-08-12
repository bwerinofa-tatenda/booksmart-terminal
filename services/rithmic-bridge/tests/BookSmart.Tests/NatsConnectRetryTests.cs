using BookSmart.Nats;
using Xunit;

namespace BookSmart.Tests;

/// <summary>
/// Tests for the bounded retry around the bridge's FIRST NATS connect.
///
/// On 2026-08-12 the bridge started 1.8s before nats-server was ready, got one
/// attempt, threw "can not connect uris: nats://nats:4222" and exited. The three
/// product processes then published their subscribe commands into the 21s gap
/// left by the dead bridge. NATS core does not persist, so those commands were
/// discarded, and because neither side logged an error the desk stayed dark for
/// 5h11m.
///
/// NatsOpts' own reconnect settings do not cover this. They are documented as
/// applying when an established connection is lost, and MaxReconnectRetry
/// already defaults to unlimited, which could not have produced that error on
/// the first connect at all.
///
/// The delay is a parameter purely so these run in milliseconds; production
/// passes the real budget from NatsConnectRetry's own defaults.
/// </summary>
public sealed class NatsConnectRetryTests
{
    private static readonly TimeSpan Brief = TimeSpan.FromMilliseconds(1);

    [Fact]
    public async Task ServerAlreadyUp_ConnectsOnceAndDoesNotWait()
    {
        // A 30s delay that must never be awaited: if a healthy connect started
        // sleeping, this test would take half a minute instead of failing.
        var attempts = 0;

        var conn = await NatsConnectRetry.ConnectAsync(
            "test",
            () => { attempts++; return Task.FromResult("conn"); },
            maxAttempts: 5,
            delay: TimeSpan.FromSeconds(30),
            ct: CancellationToken.None);

        Assert.Equal(1, attempts);
        Assert.Equal("conn", conn);
    }

    [Fact]
    public async Task ServerNotReadyYet_RetriesUntilItIs()
    {
        // The 2026-08-12 signature: nats is still starting, the first attempts
        // fail, a later one succeeds. Without a retry the first failure is fatal.
        var attempts = 0;

        var conn = await NatsConnectRetry.ConnectAsync(
            "test",
            () =>
            {
                attempts++;
                if (attempts < 3)
                    throw new InvalidOperationException(
                        "can not connect uris: nats://nats:4222");
                return Task.FromResult("conn");
            },
            maxAttempts: 5,
            delay: Brief,
            ct: CancellationToken.None);

        Assert.Equal(3, attempts);
        // The connection the winning attempt built is what the caller gets.
        Assert.Equal("conn", conn);
    }

    [Fact]
    public async Task ServerNeverComesUp_ExhaustsBudgetAndRethrowsTheLastError()
    {
        // Past the budget the process must still die exactly as it does today,
        // so the daemon restarts it with a clean slate. The retry buys time; it
        // does not turn a genuinely absent NATS into a silent success.
        var attempts = 0;

        var ex = await Assert.ThrowsAsync<InvalidOperationException>(() =>
            NatsConnectRetry.ConnectAsync<string>(
                "test",
                () =>
                {
                    attempts++;
                    throw new InvalidOperationException($"boom {attempts}");
                },
                maxAttempts: 4,
                delay: Brief,
                ct: CancellationToken.None));

        Assert.Equal(4, attempts);
        // The LAST failure, which describes why NATS is unreachable now, not
        // the first one from 60 seconds ago.
        Assert.Equal("boom 4", ex.Message);
    }

    [Fact]
    public async Task ShutdownDuringRetry_StopsImmediatelyAndSurfacesTheConnectError()
    {
        // A 30s delay with a 100-attempt budget: if cancellation were not
        // honoured this would hang rather than fail, so asserting a single
        // attempt is what keeps shutdown from waiting out the whole budget.
        using var cts = new CancellationTokenSource();
        var attempts = 0;

        var ex = await Assert.ThrowsAsync<InvalidOperationException>(() =>
            NatsConnectRetry.ConnectAsync<string>(
                "test",
                () =>
                {
                    attempts++;
                    cts.Cancel();
                    throw new InvalidOperationException("nope");
                },
                maxAttempts: 100,
                delay: TimeSpan.FromSeconds(30),
                ct: cts.Token));

        Assert.Equal(1, attempts);
        Assert.Equal("nope", ex.Message);
    }
}
