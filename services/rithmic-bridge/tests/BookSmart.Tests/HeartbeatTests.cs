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
