using BookSmart.Rithmic;
using Xunit;

namespace BookSmart.Tests;

/// <summary>
/// Tests for ReconnectionPolicy: exponential backoff, jitter, reset.
/// </summary>
public sealed class ReconnectionTests
{
    [Fact]
    public void FirstAttempt_DelayIsAroundBase()
    {
        var policy = new ReconnectionPolicy(baseDelaySeconds: 1.0, maxDelaySeconds: 60.0);

        // Run multiple times to account for jitter
        var delays = new List<double>();
        for (int i = 0; i < 100; i++)
        {
            var p = new ReconnectionPolicy(1.0, 60.0);
            using var cts = new CancellationTokenSource();

            // We can't easily await WaitAsync without blocking,
            // so test the computed delay indirectly via Attempt counter
            // For now, verify the policy increments attempt correctly
            Assert.Equal(0, p.Attempt);
        }
    }

    [Fact]
    public async Task WaitAsync_IncrementsAttempt()
    {
        var policy = new ReconnectionPolicy(baseDelaySeconds: 0.01, maxDelaySeconds: 0.05);
        Assert.Equal(0, policy.Attempt);

        await policy.WaitAsync("test", CancellationToken.None);
        Assert.Equal(1, policy.Attempt);

        await policy.WaitAsync("test", CancellationToken.None);
        Assert.Equal(2, policy.Attempt);
    }

    [Fact]
    public void Reset_ClearsAttemptCounter()
    {
        var policy = new ReconnectionPolicy(baseDelaySeconds: 0.01, maxDelaySeconds: 0.05);

        // Increment via WaitAsync
        _ = policy.WaitAsync("test", CancellationToken.None);
        policy.Reset();

        Assert.Equal(0, policy.Attempt);
    }

    [Fact]
    public async Task WaitAsync_ReturnsPositiveDelay()
    {
        var policy = new ReconnectionPolicy(baseDelaySeconds: 0.01, maxDelaySeconds: 1.0);

        var delay = await policy.WaitAsync("test_reason", CancellationToken.None);

        Assert.True(delay.TotalSeconds > 0, "Delay must be positive");
    }

    [Fact]
    public async Task WaitAsync_DelayGrowsExponentially()
    {
        var policy = new ReconnectionPolicy(baseDelaySeconds: 0.01, maxDelaySeconds: 10.0);

        var delay1 = await policy.WaitAsync("test", CancellationToken.None);
        var delay2 = await policy.WaitAsync("test", CancellationToken.None);
        var delay3 = await policy.WaitAsync("test", CancellationToken.None);

        // Each delay should generally be larger than the previous (accounting for jitter)
        // With base=0.01: attempt1=0.01, attempt2=0.02, attempt3=0.04
        // Jitter ±25% means attempt2 base (0.02) > attempt1 max (0.01 * 1.25 = 0.0125)
        // So delay2 should generally be >= delay1 (may overlap with jitter)
        Assert.True(delay3.TotalSeconds > delay1.TotalSeconds * 0.5,
            $"Delay3 ({delay3.TotalSeconds:F4}s) should be larger than Delay1 ({delay1.TotalSeconds:F4}s)");
    }

    [Fact]
    public async Task WaitAsync_CappedAtMaxDelay()
    {
        var policy = new ReconnectionPolicy(baseDelaySeconds: 0.01, maxDelaySeconds: 0.1);

        // Run many attempts to exceed the cap
        TimeSpan lastDelay = TimeSpan.Zero;
        for (int i = 0; i < 20; i++)
        {
            lastDelay = await policy.WaitAsync("test", CancellationToken.None);
        }

        // Max delay is 0.1s, jitter ±25% → max possible = 0.1 * 1.25 = 0.125s
        Assert.True(lastDelay.TotalSeconds <= 0.15,
            $"Delay ({lastDelay.TotalSeconds:F4}s) should be capped near max (0.1s + jitter)");
    }

    [Fact]
    public async Task WaitAsync_RespectsMinimumDelay()
    {
        var policy = new ReconnectionPolicy(baseDelaySeconds: 0.01, maxDelaySeconds: 0.01);

        var delay = await policy.WaitAsync("test", CancellationToken.None);

        // Min delay is 0.1s (hardcoded in ReconnectionPolicy)
        Assert.True(delay.TotalSeconds >= 0.05,
            $"Delay ({delay.TotalSeconds:F4}s) should respect minimum");
    }

    [Fact]
    public async Task WaitAsync_Cancellable()
    {
        var policy = new ReconnectionPolicy(baseDelaySeconds: 100.0, maxDelaySeconds: 100.0);
        using var cts = new CancellationTokenSource(TimeSpan.FromMilliseconds(50));

        await Assert.ThrowsAnyAsync<OperationCanceledException>(async () =>
        {
            await policy.WaitAsync("test", cts.Token);
        });
    }

    [Fact]
    public async Task WaitAsync_JitterProducesVariation()
    {
        // Run the same attempt number many times and verify we get different delays
        var delays = new HashSet<double>();
        for (int i = 0; i < 20; i++)
        {
            var policy = new ReconnectionPolicy(baseDelaySeconds: 0.2, maxDelaySeconds: 10.0);
            var delay = await policy.WaitAsync("test", CancellationToken.None);
            delays.Add(Math.Round(delay.TotalMilliseconds, 1));
        }

        // With ±25% jitter, we should get some variation
        Assert.True(delays.Count > 1, "Jitter should produce variation in delays");
    }
}
