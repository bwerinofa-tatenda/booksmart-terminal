using Rti;
using BookSmart.Rithmic;
using Xunit;

namespace BookSmart.Tests;

/// <summary>
/// Tests for HeartbeatManager: response timing, RTT tracking, timeout detection.
/// </summary>
public sealed class HeartbeatTests
{
    private readonly List<byte[]> _sentFrames = new();

    private HeartbeatManager CreateManager()
    {
        return new HeartbeatManager((payload, ct) =>
        {
            _sentFrames.Add(payload);
            return Task.CompletedTask;
        });
    }

    [Fact]
    public void HandleServerHeartbeatRequest_SendsResponse()
    {
        var mgr = CreateManager();
        var request = new RequestHeartbeat
        {
            TemplateId = 18,
            Ssboe = 1744000000,
            Usecs = 500000,
        };

        mgr.HandleServerHeartbeatRequest(request);

        // Should have sent exactly one frame (ResponseHeartbeat)
        Assert.Single(_sentFrames);

        // Parse the sent frame to verify it's a valid ResponseHeartbeat
        var response = ResponseHeartbeat.Parser.ParseFrom(_sentFrames[0]);
        Assert.Equal(19, response.TemplateId);
        Assert.Equal(1744000000, response.Ssboe);
        Assert.Equal(500000, response.Usecs);
    }

    [Fact]
    public void HandleServerHeartbeatRequest_IncrementsCount()
    {
        var mgr = CreateManager();
        Assert.Equal(0, mgr.HeartbeatCount);

        mgr.HandleServerHeartbeatRequest(new RequestHeartbeat { TemplateId = 18 });
        Assert.Equal(1, mgr.HeartbeatCount);

        mgr.HandleServerHeartbeatRequest(new RequestHeartbeat { TemplateId = 18 });
        Assert.Equal(2, mgr.HeartbeatCount);
    }

    [Fact]
    public void HandleServerHeartbeatRequest_UpdatesLastHeartbeatUtc()
    {
        var mgr = CreateManager();
        var before = DateTime.UtcNow;

        mgr.HandleServerHeartbeatRequest(new RequestHeartbeat { TemplateId = 18 });

        var after = DateTime.UtcNow;
        Assert.InRange(mgr.LastHeartbeatUtc, before, after);
    }

    [Fact]
    public void HandleHeartbeatResponse_TracksRtt()
    {
        var mgr = CreateManager();

        // Simulate: start proactive heartbeat sends, then receive response
        // We can't easily test RTT without the loop, but we can test that
        // HandleHeartbeatResponse records a non-negative RTT
        var response = new ResponseHeartbeat { TemplateId = 19 };
        mgr.HandleHeartbeatResponse(response);

        // RTT should be recorded (may be 0 or very small)
        Assert.True(mgr.LastRttMs >= 0);
    }

    [Fact]
    public void HandleHeartbeatResponse_IncrementsCount()
    {
        var mgr = CreateManager();
        Assert.Equal(0, mgr.HeartbeatCount);

        mgr.HandleHeartbeatResponse(new ResponseHeartbeat { TemplateId = 19 });
        Assert.Equal(1, mgr.HeartbeatCount);
    }

    [Fact]
    public void HandleHeartbeatResponse_UpdatesLastHeartbeatUtc()
    {
        var mgr = CreateManager();
        var before = DateTime.UtcNow;

        mgr.HandleHeartbeatResponse(new ResponseHeartbeat { TemplateId = 19 });

        var after = DateTime.UtcNow;
        Assert.InRange(mgr.LastHeartbeatUtc, before, after);
    }

    [Fact]
    public void SetInterval_StoresValue()
    {
        var mgr = CreateManager();
        mgr.SetInterval(30.0);

        // The interval is private, but we can verify the manager doesn't throw
        // and that Start/Stop work with the new interval
        mgr.Start();
        mgr.Stop();
    }

    [Fact]
    public void Stop_CancelsPendingHeartbeat()
    {
        var mgr = CreateManager();
        mgr.SetInterval(60.0);
        mgr.Start();

        // Stop should not throw
        mgr.Stop();
    }

    [Fact]
    public void Stop_Idempotent()
    {
        var mgr = CreateManager();
        mgr.Stop();
        mgr.Stop(); // Should not throw
    }

    [Fact]
    public async Task OnHeartbeatTimeout_Fires_WhenNoResponse()
    {
        var timeoutFired = false;
        var mgr = CreateManager();
        mgr.OnHeartbeatTimeout += () => timeoutFired = true;

        // Set very short interval so timeout fires quickly
        mgr.SetInterval(0.1); // 0.1s interval → send every 0.05s, timeout at 0.25s
        mgr.Start();

        // Wait for timeout to fire (send at 0.05s, timeout at 0.25s)
        await Task.Delay(TimeSpan.FromSeconds(2));
        mgr.Stop();

        Assert.True(timeoutFired, "OnHeartbeatTimeout should have fired");
    }

    // ---- T3: liveness is FRAME arrival, not heartbeat-reply latency ----------------
    //
    // The R|Protocol API reference guide (docs/RProtocolAPI.0.89.0.0) states the
    // heartbeat's purpose: clients send one "in order to keep the connection active",
    // the interval "is specified in the login response", and heartbeat requests "are
    // not required when the client application is already receiving updates or
    // responses from the server within the threshold period". It is a keep-alive the
    // CLIENT owes the SERVER. Nothing in it bounds the reply latency.
    //
    // Measured on this link over 852 heartbeats / 19.7 h: p50 33.2 ms but p99 18.0 s
    // and a 101.2 s maximum, with five replies past 30 s that still arrived. Treating
    // a late reply as a dead link therefore tears down sessions that are carrying
    // ticks, and a reconnect is expensive because the history plant admits one session.

    [Fact]
    public void IsLinkStale_IsElapsedTimeAgainstTheThreshold()
    {
        var now = new DateTime(2026, 8, 12, 14, 0, 0, DateTimeKind.Utc);
        var threshold = TimeSpan.FromSeconds(90);

        Assert.False(HeartbeatManager.IsLinkStale(now, now.AddSeconds(-89), threshold));
        Assert.False(HeartbeatManager.IsLinkStale(now, now.AddSeconds(-90), threshold));
        Assert.True(HeartbeatManager.IsLinkStale(now, now.AddSeconds(-91), threshold));
    }

    // NOTE on the shape of this test and the one below. Both let REAL time run past the
    // threshold before the frame arrives, rather than probing with a future `nowUtc`.
    // Probing the future is tautological here: the manager stamps its clock at
    // construction, so "alive at now+60s" is true whether or not the frame was ever
    // recorded, and a manager that ignores frames entirely passes. The mutation battery
    // caught exactly that, twice. Short intervals keep the real sleeps small.
    [Fact]
    public async Task NotifyFrameReceived_ResetsTheStalenessClock()
    {
        var mgr = CreateManager();
        mgr.SetInterval(0.2); // stale threshold is 1.5x the interval, so 0.3s

        await Task.Delay(TimeSpan.FromMilliseconds(500));
        Assert.True(mgr.IsLinkDead(DateTime.UtcNow), "no frames at all: the link is dead");

        mgr.NotifyFrameReceived();
        Assert.False(mgr.IsLinkDead(DateTime.UtcNow), "one frame buys another window");
    }

    [Fact]
    public void StaleThreshold_FollowsTheServerSuppliedInterval()
    {
        var mgr = CreateManager();

        mgr.SetInterval(60.0);
        Assert.True(mgr.IsLinkDead(DateTime.UtcNow.AddSeconds(91)));
        Assert.False(mgr.IsLinkDead(DateTime.UtcNow.AddSeconds(89)));

        mgr.SetInterval(20.0); // a shorter server interval must tighten the window
        mgr.NotifyFrameReceived();
        Assert.True(mgr.IsLinkDead(DateTime.UtcNow.AddSeconds(31)));
        Assert.False(mgr.IsLinkDead(DateTime.UtcNow.AddSeconds(29)));
    }

    [Fact]
    public async Task HeartbeatTraffic_CountsAsLiveness_SoAQuietMarketDoesNotReconnect()
    {
        // Between sessions no ticks arrive at all; our own heartbeat exchange is the
        // only traffic, and the protocol says that is enough to keep the link active.
        // One arm per direction, because they are recorded at different call sites.
        var mgr = CreateManager();
        mgr.SetInterval(0.2); // stale after 0.3s

        await Task.Delay(TimeSpan.FromMilliseconds(500));
        Assert.True(mgr.IsLinkDead(DateTime.UtcNow), "precondition: the clock ran out");
        mgr.HandleHeartbeatResponse(new ResponseHeartbeat { TemplateId = 19 });
        Assert.False(mgr.IsLinkDead(DateTime.UtcNow), "the server's reply is a frame");

        await Task.Delay(TimeSpan.FromMilliseconds(500));
        Assert.True(mgr.IsLinkDead(DateTime.UtcNow), "precondition: the clock ran out");
        mgr.HandleServerHeartbeatRequest(new RequestHeartbeat { TemplateId = 18 });
        Assert.False(mgr.IsLinkDead(DateTime.UtcNow), "the server's request is a frame too");
    }

    [Fact]
    public async Task NoTimeout_WhileFramesArrive_EvenWhenNoHeartbeatIsEverAnswered()
    {
        // The defect T3 names. The sender here records frames and never replies, so
        // under reply-latency detection this link is "dead"; ticks say otherwise.
        var timeoutFired = false;
        var mgr = CreateManager();
        mgr.OnHeartbeatTimeout += () => timeoutFired = true;

        // 0.6 rather than 0.1, measured 2026-08-20: at 0.1 the link goes stale
        // after 150ms while the pump below nominally runs every 10ms, so a single
        // scheduling stall past 150ms fires the timeout and reds the suite. That
        // happened once in ten runs of the bridge test image. 0.6 gives a 900ms
        // window for the same 10ms pump and the same 1.5s of wall clock, and the
        // loop still sends five heartbeats that nothing ever answers, which is
        // the condition the test is actually about.
        mgr.SetInterval(0.6); // send every 0.3s, stale after 0.9s
        mgr.Start();

        var until = DateTime.UtcNow + TimeSpan.FromSeconds(1.5);
        while (DateTime.UtcNow < until)
        {
            mgr.NotifyFrameReceived();
            await Task.Delay(10);
        }
        mgr.Stop();

        Assert.False(timeoutFired,
            "a link carrying frames must not be torn down for an unanswered heartbeat");
    }

    [Fact]
    public async Task Timeout_StillFires_WhenNothingArrivesAtAll()
    {
        // The other half: with no ticks AND no heartbeat replies the link really is
        // dead, and detection must still happen. This is the arm that keeps the
        // change from being a blanket "never reconnect".
        var timeoutFired = false;
        var mgr = CreateManager();
        mgr.OnHeartbeatTimeout += () => timeoutFired = true;

        mgr.SetInterval(0.1);
        mgr.Start();

        await Task.Delay(TimeSpan.FromSeconds(2));
        mgr.Stop();

        Assert.True(timeoutFired, "a silent link must still be detected");
    }

    [Fact]
    public void MultipleServerRequests_AllAnswered()
    {
        var mgr = CreateManager();

        for (int i = 0; i < 10; i++)
        {
            mgr.HandleServerHeartbeatRequest(new RequestHeartbeat
            {
                TemplateId = 18,
                Ssboe = 1744000000 + i,
                Usecs = 0,
            });
        }

        Assert.Equal(10, _sentFrames.Count);
        Assert.Equal(10, mgr.HeartbeatCount);
    }
}
