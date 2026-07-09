using System.Text.Json;
using BookSmart.Models;
using BookSmart.Nats;
using BookSmart.Rithmic;
using Google.Protobuf;
using MessagePack;
using Rti;
using Xunit;

namespace BookSmart.Tests;

public sealed class HistoryPlantClientTests
{
    [Fact]
    public void BuildVolumeProfileMinuteBarsRequestPayload_EncodesTemplate208()
    {
        var payload = HistoryPlantClient.BuildVolumeProfileMinuteBarsRequestPayload(
            "req-123", "GCM6", "COMEX", 1_717_500_000, 1_717_501_800, 30);

        var request = RequestVolumeProfileMinuteBars.Parser.ParseFrom(payload);

        Assert.Equal(208, request.TemplateId);
        Assert.Equal("GCM6", request.Symbol);
        Assert.Equal("COMEX", request.Exchange);
        Assert.Equal(30, request.BarTypePeriod);
        Assert.Equal(1_717_500_000, request.StartIndex);
        Assert.Equal(1_717_501_800, request.FinishIndex);
        Assert.Equal(new[] { "req-123" }, request.UserMsg);
    }

    [Fact]
    public void MapVolumeProfileResponse_PopulatesPayloadKeys14To17()
    {
        var response = new ResponseVolumeProfileMinuteBars
        {
            TemplateId = 209,
            Marker = 1_717_500_000,
            OpenPrice = 2350.1,
            HighPrice = 2351.0,
            LowPrice = 2349.8,
            ClosePrice = 2350.7,
            Volume = 120,
            BidVolume = 50,
            AskVolume = 70,
            NumTrades = 33,
        };
        response.ProfilePrice.Add(2349.9);
        response.ProfilePrice.Add(2350.0);
        response.ProfileBidVolume.Add(10);
        response.ProfileBidVolume.Add(20);
        response.ProfileAskVolume.Add(30);
        response.ProfileAskVolume.Add(40);
        response.ProfileNoAggressorVolume.Add(5);
        response.ProfileNoAggressorVolume.Add(6);

        var bar = HistoryPlantClient.MapVolumeProfileResponse("req-123", "GCM6", "COMEX", response);
        var payload = MessagePackSerializer.Deserialize<object?[]>(
            MessagePackSerializer.Serialize(bar));

        Assert.Equal(new[] { 2349.9, 2350.0 }, bar.ProfilePrices);
        Assert.Equal(new long[] { 10, 20 }, bar.ProfileBidVolumes);
        Assert.Equal(new long[] { 30, 40 }, bar.ProfileAskVolumes);
        Assert.Equal(new long[] { 5, 6 }, bar.ProfileNoAggressorVolumes);
        Assert.Equal(new[] { 2349.9, 2350.0 }, ReadDoubleArray(payload[14]));
        Assert.Equal(new long[] { 10, 20 }, ReadLongArray(payload[15]));
        Assert.Equal(new long[] { 30, 40 }, ReadLongArray(payload[16]));
        Assert.Equal(new long[] { 5, 6 }, ReadLongArray(payload[17]));
    }

    [Fact]
    public void MapTimeBarResponse_DailyPutsSettlementAtKey13()
    {
        var response = new ResponseTimeBarReplay
        {
            TemplateId = 203,
            Marker = 1_717_500_000,
            OpenPrice = 2350.1,
            HighPrice = 2351.0,
            LowPrice = 2349.8,
            ClosePrice = 2350.7,
            Volume = 120,
            BidVolume = 50,
            AskVolume = 70,
            NumTrades = 33,
            SettlementPrice = 2348.5,
        };

        var bar = HistoryPlantClient.MapTimeBarResponse(
            "req-123", "GCM6", "COMEX", HistoryBarKind.Daily, response);
        var payload = MessagePackSerializer.Deserialize<object?[]>(
            MessagePackSerializer.Serialize(bar));

        Assert.Equal(2348.5, bar.SettlementPrice);
        Assert.Equal(2348.5, Convert.ToDouble(payload[13]));
    }

    [Fact]
    public void LegacyCommandWithoutBarKind_ProducesTodayMinuteRequestBytes()
    {
        const string json = """
            {"action":"history_replay","request_id":"req-123","symbol":"GCM6","exchange":"COMEX",
             "start_ssboe":1717500000,"finish_ssboe":1717501800,"bar_period_minutes":5}
            """;

        var cmd = JsonSerializer.Deserialize(json, CommandJsonContext.Default.BridgeCommand);

        Assert.NotNull(cmd);
        Assert.Null(cmd!.BarKind);
        Assert.True(CommandListener.TryParseHistoryBarKind(cmd.BarKind, out var barKind));

        var actual = HistoryPlantClient.BuildTimeBarReplayRequestPayload(
            cmd.RequestId!,
            cmd.Symbol!,
            cmd.Exchange!,
            cmd.StartSsboe!.Value,
            cmd.FinishSsboe!.Value,
            barKind,
            cmd.BarPeriodMinutes!.Value,
            1);

        var expectedRequest = new RequestTimeBarReplay
        {
            TemplateId = 202,
            Symbol = cmd.Symbol,
            Exchange = cmd.Exchange,
            BarType = RequestTimeBarReplay.Types.BarType.MinuteBar,
            BarTypePeriod = cmd.BarPeriodMinutes.Value,
            StartIndex = checked((int)cmd.StartSsboe.Value),
            FinishIndex = checked((int)cmd.FinishSsboe.Value),
        };
        expectedRequest.UserMsg.Add(cmd.RequestId);
        var expected = expectedRequest.ToByteArray();

        Assert.Equal(expected, actual);
    }

    // ── Replay status derivation (truncation + honest error) ─────────────

    [Theory]
    [InlineData(5000, "truncated")]  // suspected server cap
    [InlineData(10000, "truncated")] // suspected server cap
    [InlineData(4999, "complete")]
    [InlineData(1, "complete")]
    [InlineData(0, "empty")]
    public void DeriveReplayStatus_NoError(int barCount, string expected)
    {
        Assert.Equal(expected, HistoryPlantClient.DeriveReplayStatus(barCount, null));
    }

    [Theory]
    [InlineData(0)]
    [InlineData(5)]
    [InlineData(5000)]
    public void DeriveReplayStatus_WithError_IsAlwaysError(int barCount)
    {
        // An errored minute replay is a failure regardless of bar count — no tick
        // fallback, no false "complete".
        Assert.Equal("error", HistoryPlantClient.DeriveReplayStatus(barCount, "time_bar_rp_code=1"));
    }

    private static double[] ReadDoubleArray(object? value)
    {
        return value switch
        {
            double[] doubles => doubles,
            object?[] items => items.Select(Convert.ToDouble).ToArray(),
            _ => throw new Xunit.Sdk.XunitException($"Unexpected value type: {value?.GetType().FullName ?? "null"}"),
        };
    }

    private static long[] ReadLongArray(object? value)
    {
        return value switch
        {
            long[] longs => longs,
            object?[] items => items.Select(Convert.ToInt64).ToArray(),
            _ => throw new Xunit.Sdk.XunitException($"Unexpected value type: {value?.GetType().FullName ?? "null"}"),
        };
    }
}
