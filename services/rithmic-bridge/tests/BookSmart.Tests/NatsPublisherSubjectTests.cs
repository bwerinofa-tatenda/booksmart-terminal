using BookSmart.Nats;
using Xunit;

namespace BookSmart.Tests;

/// <summary>
/// Tests for the pure static subject builders on NatsPublisher: token
/// sanitisation, the structural option-symbol predicate, and
/// option-vs-futures routing for trade and BBO subjects.
/// </summary>
public sealed class NatsPublisherSubjectTests
{
    // ── IsOptionSymbol ────────────────────────────────────────────────────

    [Theory]
    [InlineData("OGQ6 C2650", true)]   // monthly Friday call
    [InlineData("G1RM6 P4055", true)]  // weekly Thursday put (no OG prefix)
    [InlineData("ECG10M604 C5350", true)] // co-streamed event contract, spaced form
    [InlineData("GCQ6", false)]        // futures: no space
    [InlineData("G1RM6", false)]       // option root alone: no space
    [InlineData("OGQ6 X123", false)]   // second token not C/P
    public void IsOptionSymbol_MatchesSpacedCallPutForm(string symbol, bool expected)
    {
        Assert.Equal(expected, NatsPublisher.IsOptionSymbol(symbol));
    }

    // ── SanitizeToken ─────────────────────────────────────────────────────

    [Fact]
    public void SanitizeToken_ReplacesSpaceWithUnderscore()
    {
        Assert.Equal("OGQ6_C2650", NatsPublisher.SanitizeToken("OGQ6 C2650"));
    }

    [Fact]
    public void SanitizeToken_LeavesTokenWithoutSpaceUnchanged()
    {
        Assert.Equal("GCM6", NatsPublisher.SanitizeToken("GCM6"));
    }

    // ── TradeSubject ──────────────────────────────────────────────────────

    [Fact]
    public void TradeSubject_OptionSymbol_RoutesToOptionsTrade_Sanitized()
    {
        Assert.Equal(
            "rithmic.options.trade.OGQ6_C2650.COMEX",
            NatsPublisher.TradeSubject("OGQ6 C2650", "COMEX"));
    }

    [Fact]
    public void TradeSubject_FuturesSymbol_RoutesToTrade()
    {
        Assert.Equal(
            "rithmic.trade.GCM6.COMEX",
            NatsPublisher.TradeSubject("GCM6", "COMEX"));
    }

    // ── BboSubject ────────────────────────────────────────────────────────

    [Fact]
    public void BboSubject_OptionSymbol_RoutesToOptionsBbo_Sanitized()
    {
        Assert.Equal(
            "rithmic.options.bbo.OGQ6_P10000.COMEX",
            NatsPublisher.BboSubject("OGQ6 P10000", "COMEX"));
    }

    [Fact]
    public void BboSubject_FuturesSymbol_RoutesToBbo()
    {
        Assert.Equal(
            "rithmic.bbo.GCM6.COMEX",
            NatsPublisher.BboSubject("GCM6", "COMEX"));
    }

    // ── Weekly-root routing (no OG prefix) ────────────────────────────────

    [Fact]
    public void TradeSubject_WeeklyRoot_RoutesToOptionsTrade_Sanitized()
    {
        Assert.Equal(
            "rithmic.options.trade.G1RM6_P4055.COMEX",
            NatsPublisher.TradeSubject("G1RM6 P4055", "COMEX"));
    }

    [Fact]
    public void BboSubject_WeeklyRoot_RoutesToOptionsBbo_Sanitized()
    {
        Assert.Equal(
            "rithmic.options.bbo.G1RM6_P4055.COMEX",
            NatsPublisher.BboSubject("G1RM6 P4055", "COMEX"));
    }

    [Fact]
    public void TradeSubject_FuturesUnderlying_StaysOnFuturesSubject()
    {
        Assert.Equal(
            "rithmic.trade.GCQ6.COMEX",
            NatsPublisher.TradeSubject("GCQ6", "COMEX"));
    }

    [Fact]
    public void BboSubject_FuturesUnderlying_StaysOnFuturesSubject()
    {
        Assert.Equal(
            "rithmic.bbo.GCQ6.COMEX",
            NatsPublisher.BboSubject("GCQ6", "COMEX"));
    }
}
