using Rti;

namespace BookSmart.Rithmic;

/// <summary>
/// Maintains per-instrument BBO state and merges partial BestBidOffer updates.
///
/// Rithmic BBO payloads can be one-sided (presence_bits) and can explicitly clear
/// sides (clear_bits). This cache reconstructs coherent top-of-book snapshots so
/// downstream consumers do not misinterpret omitted sides as zero-price updates.
/// </summary>
public sealed class BboQuoteCache
{
    private readonly Dictionary<string, BboQuote> _quotes = new();

    public bool TryMerge(BestBidOffer bbo, out BboQuote quote)
    {
        var key = BuildKey(bbo.Symbol, bbo.Exchange);
        _quotes.TryGetValue(key, out var state);

        var bidMask = (uint)BestBidOffer.Types.PresenceBits.Bid;
        var askMask = (uint)BestBidOffer.Types.PresenceBits.Ask;

        var hasBid = !bbo.HasPresenceBits || (bbo.PresenceBits & bidMask) != 0;
        var hasAsk = !bbo.HasPresenceBits || (bbo.PresenceBits & askMask) != 0;
        var clearBid = bbo.HasClearBits && (bbo.ClearBits & bidMask) != 0;
        var clearAsk = bbo.HasClearBits && (bbo.ClearBits & askMask) != 0;

        if (!hasBid && !hasAsk && !clearBid && !clearAsk)
        {
            quote = default;
            return false;
        }

        if (clearBid)
        {
            state = state with { BidPrice = 0.0, BidSize = 0 };
        }

        if (clearAsk)
        {
            state = state with { AskPrice = 0.0, AskSize = 0 };
        }

        if (hasBid)
        {
            var nextBidPrice = bbo.HasBidPrice ? bbo.BidPrice : 0.0;
            if (nextBidPrice > 0)
            {
                var nextBidSize = bbo.HasBidSize ? bbo.BidSize : state.BidSize;
                state = state with { BidPrice = nextBidPrice, BidSize = Math.Max(0, nextBidSize) };
            }
            else
            {
                state = state with { BidPrice = 0.0, BidSize = 0 };
            }
        }

        if (hasAsk)
        {
            var nextAskPrice = bbo.HasAskPrice ? bbo.AskPrice : 0.0;
            if (nextAskPrice > 0)
            {
                var nextAskSize = bbo.HasAskSize ? bbo.AskSize : state.AskSize;
                state = state with { AskPrice = nextAskPrice, AskSize = Math.Max(0, nextAskSize) };
            }
            else
            {
                state = state with { AskPrice = 0.0, AskSize = 0 };
            }
        }

        if (state.BidPrice <= 0 && state.AskPrice <= 0)
        {
            _quotes.Remove(key);
            quote = default;
            return false;
        }

        _quotes[key] = state;
        quote = state;
        return true;
    }

    public void Clear() => _quotes.Clear();

    private static string BuildKey(string symbol, string exchange) =>
        $"{symbol ?? string.Empty}:{exchange ?? string.Empty}";

    public readonly record struct BboQuote(double BidPrice, int BidSize, double AskPrice, int AskSize);
}
