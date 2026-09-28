using System;
using MessagePack;

namespace BookSmart.Models;

/// <summary>
/// Minimal wire format published to NATS via MessagePack.
/// All fields present in every message; unused fields are zero-valued.
/// Target: < 200 bytes per tick.
/// </summary>
[MessagePackObject]
public sealed class NormalizedTick
{
    /// <summary>1=TRADE, 2=BBO, 3=MBO, 4=MBP</summary>
    [Key(0)]
    public byte Type { get; set; }

    [Key(1)]
    public string Symbol { get; set; } = string.Empty;

    [Key(2)]
    public string Exchange { get; set; } = string.Empty;

    /// <summary>Seconds since BOE (exchange timestamp)</summary>
    [Key(3)]
    public long Ssboe { get; set; }

    /// <summary>Microseconds</summary>
    [Key(4)]
    public int Usecs { get; set; }

    // --- TRADE fields (type=1) ---

    [Key(5)]
    public double TradePrice { get; set; }

    [Key(6)]
    public int TradeSize { get; set; }

    /// <summary>1=BUY, 2=SELL</summary>
    [Key(7)]
    public byte Aggressor { get; set; }

    /// <summary>Cumulative session volume</summary>
    [Key(8)]
    public ulong TradeVolume { get; set; }

    // --- BBO fields (type=2) ---

    [Key(9)]
    public double BidPrice { get; set; }

    [Key(10)]
    public int BidSize { get; set; }

    [Key(11)]
    public double AskPrice { get; set; }

    [Key(12)]
    public int AskSize { get; set; }

    // --- MBO fields (type=3) ---

    [Key(13)]
    public string OrderId { get; set; } = string.Empty;

    /// <summary>1=NEW, 2=CHANGE, 3=DELETE</summary>
    [Key(14)]
    public byte MboAction { get; set; }

    /// <summary>1=BUY, 2=SELL</summary>
    [Key(15)]
    public byte MboSide { get; set; }

    [Key(16)]
    public double MboPrice { get; set; }

    [Key(17)]
    public int MboSize { get; set; }

    [Key(18)]
    public ulong SequenceNumber { get; set; }

    // --- MBP depth arrays (type=4) — full order-book snapshot per update ---

    /// <summary>Bid prices for each level (index 0 = best bid)</summary>
    [Key(19)]
    public double[] MbpBidPrices { get; set; } = Array.Empty<double>();

    /// <summary>Bid sizes for each level (parallel to MbpBidPrices)</summary>
    [Key(20)]
    public int[] MbpBidSizes { get; set; } = Array.Empty<int>();

    /// <summary>Ask prices for each level (index 0 = best ask)</summary>
    [Key(21)]
    public double[] MbpAskPrices { get; set; } = Array.Empty<double>();

    /// <summary>Ask sizes for each level (parallel to MbpAskPrices)</summary>
    [Key(22)]
    public int[] MbpAskSizes { get; set; } = Array.Empty<int>();

    /// <summary>OrderBook UpdateType: 1=CLEAR, 2=NO_BOOK, 3=SNAPSHOT_IMAGE, 4=BEGIN, 5=MIDDLE, 6=END, 7=SOLO</summary>
    [Key(23)]
    public byte MbpUpdateType { get; set; }

    // --- Open interest (option chains; carried alongside BBO/trade ticks) ---

    /// <summary>Open interest from the dedicated OpenInterest carrier (0 if absent)</summary>
    [Key(24)]
    public ulong OpenInterest { get; set; }

    // --- Session identity (every tick type) ---

    /// <summary>
    /// Which authenticated Rithmic session this tick was published on. Advances
    /// by one per session, so a consumer that seeded its order book on one
    /// generation can tell that a later tick belongs to a different one and that
    /// everything it holds is from before a gap it did not see.
    ///
    /// Appended as the highest key on purpose. A MessagePackObject keyed by
    /// integer serialises as an array, and the Python consumer reads it
    /// positionally through a bounds-checked accessor, so a decoder that predates
    /// this field ignores the extra element instead of failing on it.
    /// </summary>
    [Key(25)]
    public uint ConnectionGeneration { get; set; }

    /// <summary>
    /// True when the vendor marked this frame a subscription snapshot: a restatement
    /// of the last trade that already happened, not a new print. Appended as the
    /// highest key for the reason given on ConnectionGeneration above.
    /// </summary>
    [Key(26)]
    public bool IsSnapshot { get; set; }
}

/// <summary>
/// Tick type constants matching the NormalizedTick.Type field.
/// </summary>
public static class TickType
{
    public const byte Trade = 1;
    public const byte Bbo = 2;
    public const byte Mbo = 3;
    public const byte Mbp = 4;
}
