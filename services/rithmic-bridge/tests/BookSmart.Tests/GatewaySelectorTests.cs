using BookSmart.Rithmic;
using Xunit;

namespace BookSmart.Tests;

/// <summary>
/// Tests for GatewaySelector failover: 3 consecutive transport failures rotate,
/// auth failures never rotate, a plant refusal condemns the gateway outright and
/// rotates on the first report, per-gateway cooldown is honored, and a stable
/// session resets the preference to the primary without bypassing the primary's
/// own cooldown or its quarantine.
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
    public void GatewayUnusable_RotatesImmediately()
    {
        // A plant refusal (rp_code 14, "unknown request") arrives on a socket that
        // connected, authenticated and then stayed up, so neither of the existing
        // two categories sees it: ReportTransportFailure is never called because
        // nothing dropped, and ReportAuthFailure is never called because the login
        // succeeded. Waiting for three strikes is wrong here as well. The refusal
        // is deterministic, so attempts two and three return the same answer and
        // the only thing the wait buys is more dark tape.
        var sel = new GatewaySelector(new[] { "gwA", "gwB" });
        Assert.Equal("gwA", sel.Current);

        sel.ReportGatewayUnusable("rp_code 14, unknown request");

        Assert.Equal("gwB", sel.Current);
        Assert.Equal(1, sel.Rotations);
        Assert.Equal("rp_code 14, unknown request", sel.LastError);
    }

    [Fact]
    public void GatewayUnusable_QuarantineOutlivesTheCooldown()
    {
        // The cooldown is zero here, so nothing but the quarantine can keep the
        // selector off gwA. An entitlement refusal does not heal in five minutes,
        // and a cooldown that expires invites exactly the rotate-away-rotate-back
        // cycling that D305 records.
        var sel = new GatewaySelector(new[] { "gwA", "gwB" }, cooldown: TimeSpan.Zero);

        sel.ReportGatewayUnusable("rp_code 14");
        Assert.Equal("gwB", sel.Current);

        // Three transport failures on gwB would otherwise rotate back to gwA.
        sel.ReportTransportFailure();
        sel.ReportTransportFailure();
        sel.ReportTransportFailure();

        Assert.Equal("gwB", sel.Current);
        Assert.Equal(1, sel.Rotations);
    }

    [Fact]
    public void StableSession_DoesNotReturnToAQuarantinedPrimary()
    {
        // ReportStableSession resets the preference to the head of the list. With
        // a zero cooldown the existing cooling-down guard cannot fire, so the
        // quarantine has to hold that reset on its own. Otherwise sixty seconds of
        // a healthy socket on gwB sends the next reconnect straight back to the
        // gateway that refuses to serve market data, which is the same shape as
        // the D5 cooldown bypass one category over.
        var sel = new GatewaySelector(new[] { "gwA", "gwB" }, cooldown: TimeSpan.Zero);

        sel.ReportGatewayUnusable("rp_code 14");
        Assert.Equal("gwB", sel.Current);

        sel.ReportStableSession();

        Assert.Equal("gwB", sel.Current);
    }

    [Fact]
    public void GatewayUnusable_WhenEveryGatewayIsQuarantined_StaysPut()
    {
        // The quarantine bounds the whole mechanism: each gateway is condemned at
        // most once, so a list of N rotates at most N-1 times however many
        // refusals arrive. Without that bound a reconnect-and-resubscribe loop
        // against a plant that refuses everything is a rotation storm, and the
        // bridge spends the outage walking the list instead of retrying.
        var sel = new GatewaySelector(new[] { "gwA", "gwB" }, cooldown: TimeSpan.Zero);

        sel.ReportGatewayUnusable("rp_code 14");
        Assert.Equal("gwB", sel.Current);
        Assert.Equal(1, sel.Rotations);

        sel.ReportGatewayUnusable("rp_code 14");
        sel.ReportGatewayUnusable("rp_code 14");

        Assert.Equal("gwB", sel.Current);
        Assert.Equal(1, sel.Rotations);
    }

    [Fact]
    public void GatewayUnusable_ClearsTheTransportStreak()
    {
        // The streak counts failures on the gateway being left, so carrying it
        // across a rotation makes the first transport failure on the new gateway
        // the third, and the selector leaves a gateway it has not actually tried.
        var sel = new GatewaySelector(
            new[] { "gwA", "gwB", "gwC" }, cooldown: TimeSpan.Zero);

        sel.ReportTransportFailure();
        sel.ReportTransportFailure(); // Streak stands at 2, one short of rotating.
        sel.ReportGatewayUnusable("rp_code 14"); // Rotate to gwB, and clear the 2.
        Assert.Equal("gwB", sel.Current);
        Assert.Equal(1, sel.Rotations);

        sel.ReportTransportFailure();

        Assert.Equal("gwB", sel.Current);
        Assert.Equal(1, sel.Rotations); // Without the clear this failure is the 3rd.
    }

    [Fact]
    public void TransportRotation_SkipsAQuarantinedGateway()
    {
        // A transport rotation walks the list in order, so a quarantine that is
        // recorded but not consulted puts the selector straight back on the
        // condemned gateway. The cooldown is zero here so that the quarantine is
        // the only thing that can keep gwA out of the walk.
        var sel = new GatewaySelector(
            new[] { "gwA", "gwB", "gwC" }, cooldown: TimeSpan.Zero);

        sel.ReportGatewayUnusable("rp_code 14"); // gwA condemned, now on gwB.
        Assert.Equal("gwB", sel.Current);

        sel.ReportTransportFailure();
        sel.ReportTransportFailure();
        sel.ReportTransportFailure(); // gwB -> gwC.
        Assert.Equal("gwC", sel.Current);

        sel.ReportTransportFailure();
        sel.ReportTransportFailure();
        sel.ReportTransportFailure(); // Next in list order is gwA, which is condemned.

        Assert.Equal("gwB", sel.Current);
        Assert.Equal(3, sel.Rotations);
    }

    [Fact]
    public void SingleGateway_UnusableNeverRotates()
    {
        // This is the shape production runs today: RITHMIC_GATEWAYS holds one
        // entry, so the whole mechanism ships inert and the bridge keeps retrying
        // the only address it has. Current still has to answer, because there is
        // nowhere else to send the connection.
        var sel = new GatewaySelector(new[] { "gwA" });

        for (var i = 0; i < 5; i++)
            sel.ReportGatewayUnusable("rp_code 14");

        Assert.Equal("gwA", sel.Current);
        Assert.Equal(0, sel.Rotations);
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
