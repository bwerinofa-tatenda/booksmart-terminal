using BookSmart.Rithmic;
using Xunit;

namespace BookSmart.Tests;

/// <summary>
/// Tests for GatewaySelector failover: 3 consecutive transport failures rotate,
/// auth failures never rotate, per-gateway cooldown is honored, and a stable
/// session resets the preference to the primary without bypassing the primary's
/// own cooldown.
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
    public void StableSession_ResetsToPrimary_WhenThePrimaryIsNotCoolingDown()
    {
        // Rewritten 2026-08-12, and the rewrite is the point. The original built
        // its scenario by rotating away from gwA, which is the one action that
        // puts gwA on cooldown, and then asserted that a stable session returns
        // to gwA regardless. That assertion IS defect D5, so the test was green
        // because the test and the defect agreed, and the review that read it
        // saw the cooldown bypass written down as the expected result.
        //
        // A zero cooldown reaches the same off-primary state with gwA available,
        // which is the case this reset actually exists for. The cooldown case is
        // now covered by StableSession_DoesNotReturnToACoolingDownGateway.
        var sel = new GatewaySelector(new[] { "gwA", "gwB" }, cooldown: TimeSpan.Zero);

        sel.ReportTransportFailure();
        sel.ReportTransportFailure();
        sel.ReportTransportFailure();
        Assert.Equal("gwB", sel.Current);

        sel.ReportStableSession();
        Assert.Equal("gwA", sel.Current);
    }

    [Fact]
    public void StableSession_DoesNotReturnToACoolingDownGateway()
    {
        // Measured in production 2026-08-11: ZA failed three times, the selector
        // cooled ZA down and rotated to SG, SG connected at 13:35:00 and proved
        // stable, ReportStableSession() sent the selector straight back to ZA at
        // 13:41:16, and ZA failed again ten seconds later. The cooldown that
        // ReportTransportFailure had just written was never consulted.
        var sel = new GatewaySelector(new[] { "gwA", "gwB" }, cooldown: TimeSpan.FromMinutes(5));

        sel.ReportTransportFailure();
        sel.ReportTransportFailure();
        sel.ReportTransportFailure();
        Assert.Equal("gwB", sel.Current); // gwA is now cooling down for 5 minutes.

        sel.ReportStableSession();

        Assert.Equal("gwB", sel.Current);
    }

    [Fact]
    public void StableSession_ClearsTheFailureStreak_EvenWhenItCannotResetThePreference()
    {
        // The method does two things, so pinning the preference half must not
        // leave the streak half unpinned.
        //
        // Two traps sit in this scenario, and the first version of this test fell
        // into both. ReportTransportFailure zeroes the streak itself on the
        // rotating failure, so after exactly three failures the streak is already
        // zero and ReportStableSession has nothing left to clear: the call has to
        // be made with a PARTIAL streak standing. And with only two gateways the
        // rotation that a missed reset would cause is unreachable anyway, because
        // the only alternative is the primary and the primary is cooling down, so
        // Rotations cannot tell the two behaviours apart. A third gateway gives
        // that rotation somewhere to land.
        var sel = new GatewaySelector(
            new[] { "gwA", "gwB", "gwC" }, cooldown: TimeSpan.FromMinutes(5));

        sel.ReportTransportFailure();
        sel.ReportTransportFailure();
        sel.ReportTransportFailure(); // Rotate to gwB, gwA now cooling. Streak back to 0.
        Assert.Equal("gwB", sel.Current);
        Assert.Equal(1, sel.Rotations);

        sel.ReportTransportFailure();
        sel.ReportTransportFailure(); // Streak now stands at 2, one short of rotating.
        Assert.Equal(1, sel.Rotations);

        sel.ReportStableSession(); // Keeps gwB (gwA cools), and must clear the 2.

        sel.ReportTransportFailure();
        Assert.Equal("gwB", sel.Current);
        Assert.Equal(1, sel.Rotations); // Without the reset this failure is the 3rd, and rotates to gwC.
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
