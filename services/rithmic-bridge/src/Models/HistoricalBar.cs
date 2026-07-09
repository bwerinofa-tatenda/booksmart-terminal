using MessagePack;

namespace BookSmart.Models;

[MessagePackObject]
public sealed class HistoricalBar
{
    [Key(0)]
    public string RequestId { get; set; } = string.Empty;

    [Key(1)]
    public string Symbol { get; set; } = string.Empty;

    [Key(2)]
    public string Exchange { get; set; } = string.Empty;

    [Key(3)]
    public long Ssboe { get; set; }

    [Key(4)]
    public int Usecs { get; set; }

    [Key(5)]
    public double OpenPrice { get; set; }

    [Key(6)]
    public double HighPrice { get; set; }

    [Key(7)]
    public double LowPrice { get; set; }

    [Key(8)]
    public double ClosePrice { get; set; }

    [Key(9)]
    public ulong Volume { get; set; }

    [Key(10)]
    public ulong BidVolume { get; set; }

    [Key(11)]
    public ulong AskVolume { get; set; }

    [Key(12)]
    public ulong NumTrades { get; set; }

    [Key(13)]
    public double? SettlementPrice { get; set; }

    [Key(14)]
    public double[]? ProfilePrices { get; set; }

    [Key(15)]
    public long[]? ProfileBidVolumes { get; set; }

    [Key(16)]
    public long[]? ProfileAskVolumes { get; set; }

    [Key(17)]
    public long[]? ProfileNoAggressorVolumes { get; set; }
}
