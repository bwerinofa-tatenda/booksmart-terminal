using BookSmart.Rithmic;
using Xunit;

namespace BookSmart.Tests;

/// <summary>
/// Tests for GatewaySelector failover: 3 consecutive transport failures rotate,
/// auth failures never rotate, per-gateway cooldown is honored, and a stable
/// session resets the preference to the primary.
/// </summary>
public sealed class GatewaySelectorTests
{
    [Fact]
    public void ThreeConsecutiveTransportFailures_Rotate()
    {
        var sel = new GatewaySelector(new[] { "gwA", "gwB" });
        Assert.Equal("gwA", sel.Current);

        sel.ReportTransportFailure();
        sel.ReportTransportFailure();
        Assert.Equal("gwA", sel.Current); // < 3, no rotation yet
        Assert.Equal(0, sel.Rotations);

        sel.ReportTransportFailure(); // 3rd -> rotate
        Assert.Equal("gwB", sel.Current);
        Assert.Equal(1, sel.Rotations);
    }

    [Fact]
    public void AuthFailure_NeverRotates()
    {
        var sel = new GatewaySelector(new[] { "gwA", "gwB" });

        for (var i = 0; i < 10; i++)
            sel.ReportAuthFailure("bad creds");

        Assert.Equal("gwA", sel.Current);
        Assert.Equal(0, sel.Rotations);
        Assert.Equal("bad creds", sel.LastError);
    }

    [Fact]
    public void AuthFailure_DoesNotBreakConsecutiveTransportStreak()
    {
        var sel = new GatewaySelector(new[] { "gwA", "gwB" });

        // Two transport failures, then an auth failure, then one more transport failure.
        // An auth failure is orthogonal to transport health and must NOT reset the streak,
        // so the third transport failure rotates — an intermittent auth blip cannot mask a
        // dead regional gateway.
        sel.ReportTransportFailure();
        sel.ReportTransportFailure();
        sel.ReportAuthFailure("bad creds");
        sel.ReportTransportFailure();

        Assert.Equal("gwB", sel.Current);
        Assert.Equal(1, sel.Rotations);
    }

    [Fact]
    public void Cooldown_HonoredWithinWindow()
    {
        var sel = new GatewaySelector(new[] { "gwA", "gwB" }, cooldown: TimeSpan.FromMinutes(5));

        // Rotate A -> B (A now on cooldown).
        sel.ReportTransportFailure();
        sel.ReportTransportFailure();
        sel.ReportTransportFailure();
        Assert.Equal("gwB", sel.Current);
        Assert.Equal(1, sel.Rotations);

        // 3 more failures on B would rotate back to A, but A is still cooling down,
        // so the selector stays on B.
        sel.ReportTransportFailure();
        sel.ReportTransportFailure();
        sel.ReportTransportFailure();
        Assert.Equal("gwB", sel.Current);
        Assert.Equal(1, sel.Rotations);
    }

    [Fact]
    public void StableSession_ResetsToPrimary()
    {
        var sel = new GatewaySelector(new[] { "gwA", "gwB" });

        sel.ReportTransportFailure();
        sel.ReportTransportFailure();
        sel.ReportTransportFailure();
        Assert.Equal("gwB", sel.Current);

        sel.ReportStableSession();
        Assert.Equal("gwA", sel.Current);
    }

    [Fact]
    public void SingleGateway_NeverRotates()
    {
        var sel = new GatewaySelector(new[] { "gwA" });

        for (var i = 0; i < 9; i++)
            sel.ReportTransportFailure();

        Assert.Equal("gwA", sel.Current);
        Assert.Equal(0, sel.Rotations);
    }

    [Fact]
    public void EmptyGateways_Throws()
    {
        Assert.Throws<ArgumentException>(() => new GatewaySelector(Array.Empty<string>()));
    }
}
