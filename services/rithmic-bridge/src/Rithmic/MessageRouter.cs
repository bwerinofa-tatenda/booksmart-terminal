using Google.Protobuf;
using BookSmart.Models;
using BookSmart.Nats;
using Rti;
using Serilog;

namespace BookSmart.Rithmic;

/// <summary>
/// Dispatches decoded protobuf frames by template_id to registered handlers.
/// </summary>
public sealed class MessageRouter
{
    private readonly ILogger _log = Log.ForContext<MessageRouter>();
    private readonly HeartbeatManager _heartbeat;
    private readonly SubscriptionManager _subscriptions;
    private readonly FrontMonthResolver _frontMonth;
    private readonly BboQuoteCache _bboQuoteCache = new();
    private NatsPublisher? _publisher;

    public event Action? OnForcedLogout;

    /// <summary>
    /// The plant refused a market-data subscribe with rp_code 14 on a socket that
    /// is connected and authenticated. The argument is the refusal text, for the
    /// selector's LastError.
    /// </summary>
    public event Action<string>? OnGatewayUnusable;

    public MessageRouter(
        HeartbeatManager heartbeat,
        SubscriptionManager subscriptions,
        FrontMonthResolver frontMonth)
    {
        _heartbeat = heartbeat;
        _subscriptions = subscriptions;
        _frontMonth = frontMonth;
    }

    /// <summary>
    /// Set the NATS publisher for forwarding decoded ticks.
    /// Called after NATS connection is established.
    /// </summary>
    public void SetPublisher(NatsPublisher publisher)
    {
        _publisher = publisher;
    }

    /// <summary>
    /// Clear cached per-symbol state that should not survive reconnects.
    /// </summary>
    public void ClearCaches()
    {
        _bboQuoteCache.Clear();
    }

    public void Route(int templateId, byte[] payload)
    {
        try
        {
            switch (templateId)
            {
                case 18: // RequestHeartbeat from server
                    var reqHb = RequestHeartbeat.Parser.ParseFrom(payload);
                    _heartbeat.HandleServerHeartbeatRequest(reqHb);
                    break;

                case 19: // ResponseHeartbeat (reply to our proactive heartbeat)
                    var respHb = ResponseHeartbeat.Parser.ParseFrom(payload);
                    _heartbeat.HandleHeartbeatResponse(respHb);
                    break;

                case 75: // Reject
                    var reject = Reject.Parser.ParseFrom(payload);
                    HandleReject(reject);
                    break;

                case 77: // ForcedLogout
                    HandleForcedLogout();
                    break;

                case 101: // ResponseMarketDataUpdate
                    var respMd = ResponseMarketDataUpdate.Parser.ParseFrom(payload);
                    HandleMarketDataResponse(respMd);
                    break;

                case 106: // ResponseMarketDataUpdateByUnderlying (subscribe ack)
                    var respMdu = ResponseMarketDataUpdateByUnderlying.Parser.ParseFrom(payload);
                    HandleMarketDataByUnderlyingResponse(respMdu);
                    break;

                case 110: // ResponseSearchSymbols (one per matching option symbol)
                    var respSearch = ResponseSearchSymbols.Parser.ParseFrom(payload);
                    _subscriptions.HandleSearchSymbol(respSearch);
                    break;

                case 114: // ResponseFrontMonthContract (reply to template=113 request)
                    var respFm = ResponseFrontMonthContract.Parser.ParseFrom(payload);
                    _frontMonth.HandleResponse(respFm);
                    break;

                case 116: // FrontMonthContractUpdate (push when front-month rolls)
                    var fmUpdate = FrontMonthContractUpdate.Parser.ParseFrom(payload);
                    _frontMonth.HandleUpdate(fmUpdate);
                    break;

                case 118: // ResponseDepthByOrderUpdates
                    var respDbo = ResponseDepthByOrderUpdates.Parser.ParseFrom(payload);
                    HandleDepthByOrderResponse(respDbo);
                    break;

                case 150: // LastTrade
                    var trade = LastTrade.Parser.ParseFrom(payload);
                    HandleTrade(trade);
                    break;

                case 151: // BestBidOffer
                    var bbo = BestBidOffer.Parser.ParseFrom(payload);
                    HandleBbo(bbo);
                    break;

                case 156: // OrderBook (MBP)
                    var book = OrderBook.Parser.ParseFrom(payload);
                    HandleMbp(book);
                    break;

                case 158: // OpenInterest (per-symbol OI carrier for option chains)
                    var oi = OptionOpenInterest.Parser.ParseFrom(payload);
                    HandleOpenInterest(oi);
                    break;

                case 160: // DepthByOrder (MBO)
                    var dbo = DepthByOrder.Parser.ParseFrom(payload);
                    HandleMbo(dbo);
                    break;

                default:
                    _log.Information(
                        "{Event} {TemplateId} {PayloadBytes}",
                        "rithmic.unhandled_template",
                        templateId,
                        payload.Length);
                    break;
            }
        }
        catch (InvalidProtocolBufferException ex)
        {
            _log.Error(ex, "{Event} {TemplateId}", "rithmic.decode_error", templateId);
        }
    }

    private void HandleTrade(LastTrade trade)
    {
        _publisher?.RecordTradeFrameReceived();

        // Check presence_bits: the LAST_TRADE bit means price/size are valid.
        // Taken from the generated enum rather than a literal 1, so a vendor
        // renumbering shows up as a compile error instead of a silent miscount.
        const uint lastTradeBit = (uint)LastTrade.Types.PresenceBits.LastTrade;
        if (trade.HasPresenceBits && (trade.PresenceBits & lastTradeBit) == 0)
        {
            _publisher?.RecordTradeDroppedPresence();
            return;
        }

        // Drop trades with no valid price or size. Reaching here means presence was
        // NOT clear, so either the field is absent or LAST_TRADE is set; that is
        // what separates a statistic update we are right to drop from a print
        // the bridge could not read. Counting both as one number was #151.
        //
        // Read the three flagged_* counters below as an UPPER BOUND on lost tape,
        // not as a measurement of it. What is proven is that the eight exits
        // partition the received frames and that the labels are applied
        // consistently. Whether an absent presence field really always means a
        // statistic update is a claim about Rithmic that only the live counters
        // can settle, and only once this has run against the real feed.
        var priceUnusable = !trade.HasTradePrice || trade.TradePrice <= 0;
        var sizeUnusable = !trade.HasTradeSize || trade.TradeSize <= 0;
        if (priceUnusable || sizeUnusable)
        {
            if (!trade.HasPresenceBits)
            {
                // The vendor never claimed this was a print.
                if (priceUnusable && sizeUnusable)
                {
                    _publisher?.RecordTradeDroppedUnflaggedNoData();
                }
                else
                {
                    _publisher?.RecordTradeDroppedUnflaggedPartial();
                }
            }
            else if (priceUnusable && sizeUnusable)
            {
                _publisher?.RecordTradeDroppedFlaggedNoData();
            }
            else if (priceUnusable)
            {
                _publisher?.RecordTradeDroppedFlaggedNoPrice();
            }
            else
            {
                _publisher?.RecordTradeDroppedFlaggedNoSize();
            }
            return;
        }

        var side = trade.HasAggressor
            ? (trade.Aggressor == LastTrade.Types.TransactionType.Buy ? "BUY" : "SELL")
            : "UNKNOWN";

        _log.Debug("{Event} {Symbol} {Price} {Size} {Side}",
            "rithmic.trade", trade.Symbol, trade.TradePrice, trade.TradeSize, side);

        if (_publisher != null)
        {
            var tick = new NormalizedTick
            {
                Type = TickType.Trade,
                Symbol = trade.Symbol ?? string.Empty,
                Exchange = trade.Exchange ?? string.Empty,
                Ssboe = trade.HasSsboe ? trade.Ssboe : 0,
                Usecs = trade.HasUsecs ? trade.Usecs : 0,
                TradePrice = trade.TradePrice,
                TradeSize = trade.TradeSize,
                Aggressor = trade.HasAggressor
                    ? (byte)(trade.Aggressor == LastTrade.Types.TransactionType.Buy ? 1 : 2)
                    : (byte)0,
                TradeVolume = trade.HasVolume ? (ulong)trade.Volume : 0,
                IsSnapshot = trade.HasIsSnapshot && trade.IsSnapshot,
            };
            _publisher.PublishTrade(tick);
        }
    }

    private void HandleBbo(BestBidOffer bbo)
    {
        if (_publisher == null)
            return;

        if (!_bboQuoteCache.TryMerge(bbo, out var quote))
            return;

        var tick = new NormalizedTick
        {
            Type = TickType.Bbo,
            Symbol = bbo.Symbol ?? string.Empty,
            Exchange = bbo.Exchange ?? string.Empty,
            Ssboe = bbo.HasSsboe ? bbo.Ssboe : 0,
            Usecs = bbo.HasUsecs ? bbo.Usecs : 0,
            BidPrice = quote.BidPrice,
            BidSize = quote.BidSize,
            AskPrice = quote.AskPrice,
            AskSize = quote.AskSize,
        };

        // NatsPublisher routes OG* symbols to options subject automatically
        _publisher.PublishBbo(tick);
    }

    private void HandleMbp(OrderBook book)
    {
        if (_publisher == null) return;

        // Copy all bid/ask levels (Rithmic sends up to ~10 per side)
        // Filter out zero-price or zero-size entries to minimise payload.
        var bidCount = Math.Min(book.BidPrice.Count, book.BidSize.Count);
        var askCount = Math.Min(book.AskPrice.Count, book.AskSize.Count);

        var bidPrices = new double[bidCount];
        var bidSizes = new int[bidCount];
        for (var i = 0; i < bidCount; i++)
        {
            bidPrices[i] = book.BidPrice[i];
            bidSizes[i] = book.BidSize[i];
        }

        var askPrices = new double[askCount];
        var askSizes = new int[askCount];
        for (var i = 0; i < askCount; i++)
        {
            askPrices[i] = book.AskPrice[i];
            askSizes[i] = book.AskSize[i];
        }

        var tick = new NormalizedTick
        {
            Type = TickType.Mbp,
            Symbol = book.Symbol ?? string.Empty,
            Exchange = book.Exchange ?? string.Empty,
            Ssboe = book.HasSsboe ? book.Ssboe : 0,
            Usecs = book.HasUsecs ? book.Usecs : 0,
            // Keep top-of-book in legacy slots for backwards compatibility
            BidPrice = bidCount > 0 ? bidPrices[0] : 0,
            BidSize = bidCount > 0 ? bidSizes[0] : 0,
            AskPrice = askCount > 0 ? askPrices[0] : 0,
            AskSize = askCount > 0 ? askSizes[0] : 0,
            // Full depth arrays for order-book reconstruction
            MbpBidPrices = bidPrices,
            MbpBidSizes = bidSizes,
            MbpAskPrices = askPrices,
            MbpAskSizes = askSizes,
            MbpUpdateType = book.HasUpdateType ? (byte)book.UpdateType : (byte)0,
        };
        _publisher.PublishMbp(tick);
    }

    private void HandleOpenInterest(OptionOpenInterest oi)
    {
        if (_publisher == null) return;
        if (!oi.HasOpenInterest) return;

        // OI arrives on its own template, so carry it on a BBO-typed tick with only
        // OpenInterest populated. The OG routing in PublishBbo sends it to the
        // options subject, where the Python BBO handler merges OI forward into the
        // rebuilt quote (price/size slots stay zero and are ignored on this path).
        var tick = new NormalizedTick
        {
            Type = TickType.Bbo,
            Symbol = oi.Symbol ?? string.Empty,
            Exchange = oi.Exchange ?? string.Empty,
            Ssboe = oi.HasSsboe ? oi.Ssboe : 0,
            Usecs = oi.HasUsecs ? oi.Usecs : 0,
            OpenInterest = oi.OpenInterest,
        };

        _publisher.PublishBbo(tick);
    }

    private void HandleMbo(DepthByOrder dbo)
    {
        if (_publisher == null) return;

        // DepthByOrder batches multiple order updates into parallel repeated fields.
        // Publish ONE NormalizedTick per element (in wire order) instead of dropping
        // everything past index 0 — mirrors the per-element HandleMbp handling.
        var count = Math.Min(
            Math.Min(
                Math.Min(dbo.UpdateType.Count, dbo.TransactionType.Count),
                Math.Min(dbo.DepthPrice.Count, dbo.DepthSize.Count)),
            dbo.ExchangeOrderId.Count);

        var sequenceNumber = dbo.HasSequenceNumber ? dbo.SequenceNumber : 0;

        for (var i = 0; i < count; i++)
        {
            var tick = new NormalizedTick
            {
                Type = TickType.Mbo,
                Symbol = dbo.Symbol ?? string.Empty,
                Exchange = dbo.Exchange ?? string.Empty,
                Ssboe = dbo.HasSsboe ? dbo.Ssboe : 0,
                Usecs = dbo.HasUsecs ? dbo.Usecs : 0,
                OrderId = dbo.ExchangeOrderId[i],
                MboSide = (byte)(dbo.TransactionType[i] == DepthByOrder.Types.TransactionType.Buy ? 1 : 2),
                MboPrice = dbo.DepthPrice[i],
                MboSize = dbo.DepthSize[i],
                MboAction = (byte)dbo.UpdateType[i],
                SequenceNumber = sequenceNumber,
            };
            _publisher.PublishMbo(tick);
        }

        if (count > 1)
            _publisher.RecordMboBatchedElements(count - 1);
    }

    private void HandleReject(Reject reject)
    {
        var codes = string.Join(", ", reject.RpCode);
        var msgs = string.Join(", ", reject.UserMsg);
        _log.Error("{Event} {RpCode} {UserMsg}", "rithmic.reject", codes, msgs);
    }

    private void HandleForcedLogout()
    {
        _log.Warning("{Event}", "rithmic.forced_logout");
        OnForcedLogout?.Invoke();
    }

    private void HandleMarketDataResponse(ResponseMarketDataUpdate resp)
    {
        var codes = string.Join(", ", resp.RpCode);
        var msgs = string.Join(", ", resp.UserMsg);
        if (RpCodes.IsSuccess(resp.RpCode))
        {
            _log.Information("{Event} {RpCode} {UserMsg}", "rithmic.subscription_ok", codes, msgs);
            return;
        }

        _log.Warning("{Event} {RpCode} {UserMsg}", "rithmic.subscription_error", codes, msgs);

        // rp_code 14 is the plant refusing the request itself, not the symbol. The
        // response names no symbol and no exchange (D297), so the code is the only
        // discriminator: a symbol-level rejection carries its own code and must not
        // condemn the gateway.
        if (RpCodes.IsUnknownRequest(resp.RpCode))
        {
            OnGatewayUnusable?.Invoke($"rp_code {codes}: {msgs}");
        }
    }

    private void HandleMarketDataByUnderlyingResponse(ResponseMarketDataUpdateByUnderlying resp)
    {
        var codes = string.Join(", ", resp.RpCode);
        var handlerCodes = string.Join(", ", resp.RqHandlerRpCode);
        // Exact element match — substring matching would log rp_code "1006"
        // (expiration date missing) as success because it contains a '0'.
        if (resp.RpCode.Contains("0") || resp.RqHandlerRpCode.Contains("0"))
        {
            _log.Information("{Event} {RpCode} {RqHandlerRpCode}",
                "rithmic.options_underlying_subscription_ok", codes, handlerCodes);
        }
        else
        {
            _log.Warning("{Event} {RpCode} {RqHandlerRpCode}",
                "rithmic.options_underlying_subscription_error", codes, handlerCodes);
        }
    }

    private void HandleDepthByOrderResponse(ResponseDepthByOrderUpdates resp)
    {
        var codes = string.Join(", ", resp.RpCode);
        var msgs = string.Join(", ", resp.UserMsg);
        if (RpCodes.IsSuccess(resp.RpCode))
        {
            _log.Information("{Event} {RpCode} {UserMsg}", "rithmic.dbo_subscription_ok", codes, msgs);
        }
        else
        {
            _log.Warning("{Event} {RpCode} {UserMsg}", "rithmic.dbo_subscription_error", codes, msgs);
        }
    }
}
