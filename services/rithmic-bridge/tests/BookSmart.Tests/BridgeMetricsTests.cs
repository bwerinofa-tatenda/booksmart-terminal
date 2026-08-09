using System.Text.Json;
using BookSmart.Metrics;
using Xunit;

namespace BookSmart.Tests;

/// <summary>
/// Tests for BridgeMetrics: thread-safe counters, status JSON output.
/// </summary>
public sealed class BridgeMetricsTests
{
    [Fact]
    public void IncrementTrades_ThreadSafe()
    {
        var metrics = new BridgeMetrics();
        const int count = 10000;

        Parallel.For(0, count, _ => metrics.IncrementTrades());

        Assert.Equal(count, metrics.TradeCount);
    }

    [Fact]
    public void IncrementBbo_ThreadSafe()
    {
        var metrics = new BridgeMetrics();
        const int count = 10000;

        Parallel.For(0, count, _ => metrics.IncrementBbo());

        Assert.Equal(count, metrics.BboCount);
    }

    [Fact]
    public void IncrementMbo_ThreadSafe()
    {
        var metrics = new BridgeMetrics();
        const int count = 10000;

        Parallel.For(0, count, _ => metrics.IncrementMbo());

        Assert.Equal(count, metrics.MboCount);
    }

    [Fact]
    public void IncrementReconnects_ThreadSafe()
    {
        var metrics = new BridgeMetrics();

        metrics.IncrementReconnects();
        metrics.IncrementReconnects();
        metrics.IncrementReconnects();

        Assert.Equal(3, metrics.Reconnects);
    }

    [Fact]
    public void IncrementNatsPublishErrors_Counted()
    {
        var metrics = new BridgeMetrics();

        metrics.IncrementNatsPublishErrors();

        Assert.Equal(1, metrics.NatsPublishErrors);
    }

    [Fact]
    public void IncrementOptionsBbo_Counted()
    {
        var metrics = new BridgeMetrics();

        metrics.IncrementOptionsBbo();
        metrics.IncrementOptionsBbo();

        Assert.Equal(2, metrics.OptionsBboCount);
    }

    [Fact]
    public void IncrementOptionsTrade_Counted()
    {
        var metrics = new BridgeMetrics();

        metrics.IncrementOptionsTrade();
        metrics.IncrementOptionsTrade();
        metrics.IncrementOptionsTrade();

        Assert.Equal(3, metrics.OptionsTradeCount);
    }

    [Fact]
    public void ToStatusJson_ContainsOptionsTradeCount()
    {
        var metrics = new BridgeMetrics();
        metrics.IncrementOptionsTrade();
        metrics.IncrementOptionsTrade();

        var json = metrics.ToStatusJson();
        var doc = JsonDocument.Parse(json);

        Assert.Equal(2, doc.RootElement.GetProperty("options_trade_count").GetInt64());
    }

    [Fact]
    public void State_DefaultIsConnecting()
    {
        var metrics = new BridgeMetrics();
        Assert.Equal("CONNECTING", metrics.State);
    }

    [Fact]
    public void State_CanBeSet()
    {
        var metrics = new BridgeMetrics();
        metrics.State = "STREAMING";
        Assert.Equal("STREAMING", metrics.State);
    }

    [Fact]
    public void UptimeSeconds_IsPositive()
    {
        var metrics = new BridgeMetrics();
        Assert.True(metrics.UptimeSeconds >= 0);
    }

    [Fact]
    public void MemoryMb_IsPositive()
    {
        var metrics = new BridgeMetrics();
        Assert.True(metrics.MemoryMb > 0);
    }

    // ── ToStatusJson Tests ────────────────────────────────────────────────

    [Fact]
    public void ToStatusJson_ReturnsValidJson()
    {
        var metrics = new BridgeMetrics();
        metrics.State = "STREAMING";
        metrics.Symbol = "GCM6";
        metrics.Exchange = "COMEX";

        var json = metrics.ToStatusJson();
        Assert.NotNull(json);
        Assert.True(json.Length > 0);

        // Should be valid JSON
        var doc = JsonDocument.Parse(json);
        Assert.NotNull(doc);
    }

    [Fact]
    public void ToStatusJson_ContainsExpectedFields()
    {
        var metrics = new BridgeMetrics();
        metrics.State = "STREAMING";
        metrics.Symbol = "GCM6";
        metrics.Exchange = "COMEX";
        metrics.HeartbeatRttMs = 12.5;
        metrics.HeartbeatCount = 100;
        metrics.MboActive = true;
        metrics.OptionsSubscribedCount = 200;

        metrics.IncrementTrades();
        metrics.IncrementTrades();
        metrics.IncrementBbo();
        metrics.IncrementMbo();
        metrics.IncrementTradeFramesReceived();
        metrics.IncrementTradeFramesReceived();
        metrics.IncrementTradeFramesReceived();
        metrics.IncrementTradeDroppedPresence();
        metrics.IncrementTradeDroppedFlaggedNoPrice();

        var json = metrics.ToStatusJson();
        var doc = JsonDocument.Parse(json);
        var root = doc.RootElement;

        Assert.Equal("STREAMING", root.GetProperty("state").GetString());
        Assert.Equal("GCM6", root.GetProperty("symbol").GetString());
        Assert.Equal("COMEX", root.GetProperty("exchange").GetString());
        Assert.Equal(12.5, root.GetProperty("heartbeat_rtt_ms").GetDouble());
        Assert.Equal(100, root.GetProperty("heartbeat_count").GetInt64());
        Assert.True(root.GetProperty("mbo_active").GetBoolean());
        Assert.Equal(200, root.GetProperty("options_subscribed_count").GetInt32());
        Assert.Equal(2, root.GetProperty("trade_count").GetInt64());
        Assert.Equal(3, root.GetProperty("trade_frames_received").GetInt64());
        Assert.Equal(1, root.GetProperty("trade_dropped_presence").GetInt64());
        Assert.Equal(1, root.GetProperty("trade_dropped_flagged_no_price").GetInt64());
        Assert.Equal(1, root.GetProperty("bbo_count").GetInt64());
        Assert.Equal(1, root.GetProperty("mbo_count").GetInt64());
    }

    [Fact]
    public void ToStatusJson_ContainsGatewayAndBackpressureFields()
    {
        var metrics = new BridgeMetrics();
        metrics.CurrentGateway = "gwB.rithmic.com";
        metrics.GatewayRotations = 2;
        metrics.LastGatewayError = "socket";
        metrics.IncrementNatsDroppedTicks();
        metrics.NatsQueueDepth = 42;
        metrics.IncrementMboBatchedElements(3);
        metrics.LastHistoryRpCode = "13";

        var json = metrics.ToStatusJson();
        var root = JsonDocument.Parse(json).RootElement;

        Assert.Equal("gwB.rithmic.com", root.GetProperty("current_gateway").GetString());
        Assert.Equal(2, root.GetProperty("gateway_rotations").GetInt64());
        Assert.Equal("socket", root.GetProperty("last_gateway_error").GetString());
        Assert.Equal(1, root.GetProperty("nats_dropped_ticks").GetInt64());
        Assert.Equal(42, root.GetProperty("nats_queue_depth").GetInt32());
        Assert.Equal(3, root.GetProperty("mbo_batched_elements").GetInt64());
        Assert.Equal("13", root.GetProperty("last_history_rpcode").GetString());
    }

    [Fact]
    public void ToStatusJson_UsesSnakeCaseNaming()
    {
        var metrics = new BridgeMetrics();
        var json = metrics.ToStatusJson();
        var jsonStr = System.Text.Encoding.UTF8.GetString(json);

        // Verify snake_case naming (not camelCase or PascalCase)
        Assert.Contains("heartbeat_rtt_ms", jsonStr);
        Assert.Contains("trade_count", jsonStr);
        Assert.Contains("bbo_count", jsonStr);
        Assert.Contains("mbo_count", jsonStr);
        Assert.Contains("mbp_count", jsonStr);
        Assert.Contains("uptime_seconds", jsonStr);
        Assert.Contains("nats_publish_errors", jsonStr);
        Assert.Contains("memory_mb", jsonStr);
        Assert.Contains("options_subscribed_count", jsonStr);
        Assert.Contains("last_heartbeat_utc", jsonStr);
        Assert.Contains("last_trade_ssboe", jsonStr);
        Assert.Contains("mbo_active", jsonStr);
        Assert.Contains("options_bbo_count", jsonStr);
        Assert.Contains("options_trade_count", jsonStr);
        Assert.Contains("trade_frames_received", jsonStr);
        Assert.Contains("trade_dropped_presence", jsonStr);
        Assert.Contains("trade_dropped_unflagged_no_data", jsonStr);
        Assert.Contains("trade_dropped_unflagged_partial", jsonStr);
        Assert.Contains("trade_dropped_flagged_no_price", jsonStr);
        Assert.Contains("trade_dropped_flagged_no_size", jsonStr);
        Assert.Contains("trade_dropped_flagged_no_data", jsonStr);

        // Retired by #151. The aggregate aliased "statistic update, right to drop"
        // with "print the bridge could not read", and reading it is what misled;
        // leaving it in the payload would invite the next reader to read it again.
        Assert.DoesNotContain("trade_dropped_invalid", jsonStr);

        // Should NOT contain PascalCase versions
        Assert.DoesNotContain("HeartbeatRttMs", jsonStr);
        Assert.DoesNotContain("TradeCount", jsonStr);
    }

    [Fact]
    public void ToStatusJson_HeartbeatRttRounded()
    {
        var metrics = new BridgeMetrics();
        metrics.HeartbeatRttMs = 12.3456789;

        var json = metrics.ToStatusJson();
        var doc = JsonDocument.Parse(json);
        var rtt = doc.RootElement.GetProperty("heartbeat_rtt_ms").GetDouble();

        // Should be rounded to 1 decimal
        Assert.Equal(12.3, rtt);
    }

    [Fact]
    public void ToStatusJson_UptimeRounded()
    {
        var metrics = new BridgeMetrics();
        var json = metrics.ToStatusJson();
        var doc = JsonDocument.Parse(json);
        var uptime = doc.RootElement.GetProperty("uptime_seconds").GetDouble();

        // Should be rounded to 0 decimals
        Assert.Equal(Math.Round(uptime, 0), uptime);
    }

    [Fact]
    public void AllCounters_StartAtZero()
    {
        var metrics = new BridgeMetrics();

        Assert.Equal(0, metrics.TradeCount);
        Assert.Equal(0, metrics.BboCount);
        Assert.Equal(0, metrics.MboCount);
        Assert.Equal(0, metrics.MbpCount);
        Assert.Equal(0, metrics.OptionsBboCount);
        Assert.Equal(0, metrics.Reconnects);
        Assert.Equal(0, metrics.NatsPublishErrors);
        Assert.Equal(0, metrics.TradeFramesReceived);
        Assert.Equal(0, metrics.TradeDroppedPresence);
        Assert.Equal(0, metrics.TradeDroppedUnflaggedNoData);
        Assert.Equal(0, metrics.TradeDroppedUnflaggedPartial);
        Assert.Equal(0, metrics.TradeDroppedFlaggedNoPrice);
        Assert.Equal(0, metrics.TradeDroppedFlaggedNoSize);
        Assert.Equal(0, metrics.TradeDroppedFlaggedNoData);
    }

    [Fact]
    public void MixedIncrements_AllCorrect()
    {
        var metrics = new BridgeMetrics();

        for (int i = 0; i < 5; i++) metrics.IncrementTrades();
        for (int i = 0; i < 3; i++) metrics.IncrementBbo();
        for (int i = 0; i < 7; i++) metrics.IncrementMbo();
        for (int i = 0; i < 2; i++) metrics.IncrementMbp();
        metrics.IncrementOptionsBbo();
        metrics.IncrementReconnects();

        Assert.Equal(5, metrics.TradeCount);
        Assert.Equal(3, metrics.BboCount);
        Assert.Equal(7, metrics.MboCount);
        Assert.Equal(2, metrics.MbpCount);
        Assert.Equal(1, metrics.OptionsBboCount);
        Assert.Equal(1, metrics.Reconnects);
    }
}
