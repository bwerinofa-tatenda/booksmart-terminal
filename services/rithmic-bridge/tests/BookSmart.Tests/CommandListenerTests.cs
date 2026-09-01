using System.Text.Json;
using BookSmart.Nats;
using BookSmart.Rithmic;
using NATS.Client.Core;
using Rti;
using Xunit;

namespace BookSmart.Tests;

/// <summary>
/// Tests for the list_options command surface that does not need a live NATS
/// connection: parsing the optional <c>option_products</c> array off the
/// command JSON, and the pure merge/dedupe-by-symbol helper that combines the
/// monthly-contract and weekly-product search results before publishing.
/// </summary>
public sealed class CommandListenerTests
{
    private static DiscoveredInstrument Instrument(string symbol, string productCode) =>
        new(symbol, "COMEX", "GCQ6", "20260604", "FUTURE_OPTION", "C", 2650.0, productCode);

    // ── option_products parsing ───────────────────────────────────────────

    [Fact]
    public void BridgeCommand_ParsesOptionProductsArray()
    {
        const string json = """
            {"action":"list_options","underlying":"GCQ6","exchange":"COMEX",
             "option_contracts":["OGQ6","OGV6"],
             "option_products":["OG1","G1R","G1M"]}
            """;

        var cmd = JsonSerializer.Deserialize(json, CommandJsonContext.Default.BridgeCommand);

        Assert.NotNull(cmd);
        Assert.Equal("list_options", cmd!.Action);
        Assert.Equal(new[] { "OGQ6", "OGV6" }, cmd.OptionContracts);
        Assert.Equal(new[] { "OG1", "G1R", "G1M" }, cmd.OptionProducts);
    }

    [Fact]
    public void BridgeCommand_OptionProductsAbsent_IsNull()
    {
        const string json = """
            {"action":"list_options","underlying":"GCQ6","exchange":"COMEX",
             "option_contracts":["OGQ6"]}
            """;

        var cmd = JsonSerializer.Deserialize(json, CommandJsonContext.Default.BridgeCommand);

        Assert.NotNull(cmd);
        Assert.Null(cmd!.OptionProducts);
        Assert.Equal(new[] { "OGQ6" }, cmd.OptionContracts);
    }

    // ── reseed delay_ms parsing ───────────────────────────────────────────

    /// <summary>
    /// C1 gate 1, minor m1. delay_ms was the only non-nullable value type on
    /// BridgeCommand, so an EXPLICIT null threw JsonException. The parse at
    /// CommandListener.cs:64 sits upstream of DispatchCommand, so the throw is
    /// caught as nats.command_parse_error and the WHOLE command is dropped, not
    /// just the field, with no reseed-specific log to say a reseed was asked for.
    /// It bites the moment C3's publisher exists: a setting that is None
    /// serialises to "delay_ms": null. Every other optional numeric on this DTO
    /// is nullable and tolerates it. The bridge takes JSON off NATS from anywhere,
    /// so this is the right side of the boundary to be tolerant on.
    /// </summary>
    [Fact]
    public void BridgeCommand_DelayMsExplicitNull_StillParsesTheCommand()
    {
        const string json = """{"action":"reseed","symbol":"MESU6","exchange":"CME","delay_ms":null}""";

        var cmd = JsonSerializer.Deserialize(json, CommandJsonContext.Default.BridgeCommand);

        Assert.NotNull(cmd);
        Assert.Equal("reseed", cmd!.Action);
        Assert.Equal("MESU6", cmd.Symbol);
        Assert.Equal(0, cmd.DelayMs ?? 0);
    }

    /// <summary>
    /// The control, and it is a distinct JSON shape rather than a re-run of the
    /// one above: absent is the case C3 publishes and null is the case a Python
    /// None produces, and they reach the parser as different tokens.
    /// </summary>
    [Fact]
    public void BridgeCommand_DelayMsAbsent_DefaultsToNoGap()
    {
        const string json = """{"action":"reseed","symbol":"MESU6","exchange":"CME"}""";

        var cmd = JsonSerializer.Deserialize(json, CommandJsonContext.Default.BridgeCommand);

        Assert.NotNull(cmd);
        Assert.Equal(0, cmd!.DelayMs ?? 0);
    }

    /// <summary>
    /// The gap survives the nullable type. C2's escape hatch is the only reason
    /// delay_ms exists, so a value that parses to null would make the second
    /// measurement a silent repeat of the first while reading as a distinct one.
    /// </summary>
    [Fact]
    public void BridgeCommand_DelayMsPresent_IsCarried()
    {
        const string json = """{"action":"reseed","symbol":"MESU6","exchange":"CME","delay_ms":500}""";

        var cmd = JsonSerializer.Deserialize(json, CommandJsonContext.Default.BridgeCommand);

        Assert.NotNull(cmd);
        Assert.Equal(500, cmd!.DelayMs ?? 0);
    }

    // ── DedupeBySymbol merge ──────────────────────────────────────────────

    [Fact]
    public void DedupeBySymbol_CollapsesDuplicateSymbols_PreservesFirstSeenOrder()
    {
        var collected = new List<DiscoveredInstrument>
        {
            Instrument("OGQ6 C2650", "OG"),
            Instrument("G1RM6 P4055", "G1R"),
            Instrument("OGQ6 C2650", "OG"), // duplicate from a second search
            Instrument("G1MM6 C3500", "G1M"),
        };

        var merged = CommandListener.DedupeBySymbol(collected);

        Assert.Equal(3, merged.Count);
        Assert.Equal(
            new[] { "OGQ6 C2650", "G1RM6 P4055", "G1MM6 C3500" },
            merged.Select(i => i.Symbol).ToArray());
    }

    [Fact]
    public void DedupeBySymbol_DistinctSymbols_AllKept()
    {
        var collected = new List<DiscoveredInstrument>
        {
            Instrument("OG1M6 C3250", "OG1"),
            Instrument("G1RM6 P4055", "G1R"),
        };

        var merged = CommandListener.DedupeBySymbol(collected);

        Assert.Equal(2, merged.Count);
    }

    [Fact]
    public void DedupeBySymbol_Empty_ReturnsEmpty()
    {
        var merged = CommandListener.DedupeBySymbol(new List<DiscoveredInstrument>());
        Assert.Empty(merged);
    }

    // ── FilterDiscoveredInstruments strike + DTE pre-filter ────────────────

    // Strike / expiration controllable for the pre-filter tests; product_code
    // drives weekly-vs-monthly DTE-cap classification.
    private static DiscoveredInstrument Strike(
        string symbol, double strike, string expiration, string productCode) =>
        new(symbol, "COMEX", "GCQ6", expiration, "FUTURE_OPTION", "C", strike, productCode);

    // 2026-06-04 reference "today" for deterministic DTE arithmetic.
    private static readonly DateOnly Today = new(2026, 6, 4);

    private static BridgeCommand FilterCmd(
        double? spot = null,
        double? band = null,
        int? maxDte = null,
        int? weeklyMaxDte = null,
        List<string>? optionProducts = null) =>
        new()
        {
            Action = "list_options",
            Underlying = "GCQ6",
            Exchange = "COMEX",
            Spot = spot,
            StrikeBandDollars = band,
            MaxDaysToExpiry = maxDte,
            WeeklyMaxDaysToExpiry = weeklyMaxDte,
            OptionProducts = optionProducts,
        };

    [Fact]
    public void Filter_NoFilterFields_ReturnsListUnchanged()
    {
        var input = new List<DiscoveredInstrument>
        {
            Strike("OGQ6 C9999", 9999.0, "20260604", "OG"),
            Strike("G1RM6 P0001", 1.0, "20991231", "G1R"),
        };

        var result = CommandListener.FilterDiscoveredInstruments(input, FilterCmd(), Today);

        Assert.Equal(2, result.Count);
        Assert.Equal(
            new[] { "OGQ6 C9999", "G1RM6 P0001" },
            result.Select(i => i.Symbol).ToArray());
    }

    [Fact]
    public void Filter_StrikeInBandKept_OutOfBandDropped()
    {
        var input = new List<DiscoveredInstrument>
        {
            Strike("IN_LOW", 4300.0, "20260604", "OG"),  // |4300-4489.30| = 189.3 <= 200
            Strike("IN_HIGH", 4689.0, "20260604", "OG"), // |4689-4489.30| = 199.7 <= 200
            Strike("OUT_LOW", 4280.0, "20260604", "OG"), // 209.3 > 200
            Strike("OUT_HIGH", 4700.0, "20260604", "OG"),// 210.7 > 200
        };

        var result = CommandListener.FilterDiscoveredInstruments(
            input, FilterCmd(spot: 4489.30, band: 200.0), Today);

        Assert.Equal(
            new[] { "IN_LOW", "IN_HIGH" },
            result.Select(i => i.Symbol).ToArray());
    }

    [Fact]
    public void Filter_NonPositiveStrikeDropped_WhenStrikeFilterActive()
    {
        var input = new List<DiscoveredInstrument>
        {
            Strike("ZERO", 0.0, "20260604", "OG"),
            Strike("NEG", -1.0, "20260604", "OG"),
            Strike("GOOD", 4489.0, "20260604", "OG"),
        };

        var result = CommandListener.FilterDiscoveredInstruments(
            input, FilterCmd(spot: 4489.30, band: 200.0), Today);

        Assert.Equal(new[] { "GOOD" }, result.Select(i => i.Symbol).ToArray());
    }

    [Fact]
    public void Filter_StrikeSkipped_WhenSpotOrBandAbsent()
    {
        var input = new List<DiscoveredInstrument>
        {
            Strike("FAR", 9999.0, "20260604", "OG"),
            Strike("ZERO", 0.0, "20260604", "OG"),
        };

        // band present but spot null -> strike filter must NOT engage (zero kept).
        var noSpot = CommandListener.FilterDiscoveredInstruments(
            input, FilterCmd(band: 200.0), Today);
        Assert.Equal(2, noSpot.Count);

        // spot present but band null -> still no strike filter.
        var noBand = CommandListener.FilterDiscoveredInstruments(
            input, FilterCmd(spot: 4489.30), Today);
        Assert.Equal(2, noBand.Count);
    }

    [Fact]
    public void Filter_WeeklyAndMonthlyDteCaps_AppliedByProductCode()
    {
        // OG = monthly (cap 75), G1R = weekly (cap 14). 20260620 is 16 DTE.
        var input = new List<DiscoveredInstrument>
        {
            Strike("MONTHLY", 4489.0, "20260620", "OG"),  // 16 <= 75 -> kept
            Strike("WEEKLY", 4489.0, "20260620", "G1R"),  // 16 > 14  -> dropped
        };

        var result = CommandListener.FilterDiscoveredInstruments(
            input,
            FilterCmd(maxDte: 75, weeklyMaxDte: 14, optionProducts: new List<string> { "G1R" }),
            Today);

        Assert.Equal(new[] { "MONTHLY" }, result.Select(i => i.Symbol).ToArray());
    }

    [Fact]
    public void Filter_WeeklyClassification_IsCaseInsensitive()
    {
        // command lists "g1r" lowercase; instrument product_code is "G1R".
        var input = new List<DiscoveredInstrument>
        {
            Strike("WEEKLY", 4489.0, "20260620", "G1R"),  // 16 > 14 weekly cap -> dropped
        };

        var result = CommandListener.FilterDiscoveredInstruments(
            input,
            FilterCmd(maxDte: 75, weeklyMaxDte: 14, optionProducts: new List<string> { "g1r" }),
            Today);

        Assert.Empty(result);
    }

    [Fact]
    public void Filter_ZeroDte_Kept()
    {
        // 20260604 == today -> dte 0, must be kept (0DTE trades all day).
        var input = new List<DiscoveredInstrument>
        {
            Strike("TODAY", 4489.0, "20260604", "OG"),
        };

        var result = CommandListener.FilterDiscoveredInstruments(
            input, FilterCmd(maxDte: 75), Today);

        Assert.Equal(new[] { "TODAY" }, result.Select(i => i.Symbol).ToArray());
    }

    [Fact]
    public void Filter_NegativeDte_Dropped()
    {
        // 20260603 is yesterday -> dte -1, expired root dropped.
        var input = new List<DiscoveredInstrument>
        {
            Strike("EXPIRED", 4489.0, "20260603", "OG"),
        };

        var result = CommandListener.FilterDiscoveredInstruments(
            input, FilterCmd(maxDte: 75), Today);

        Assert.Empty(result);
    }

    [Fact]
    public void Filter_DteJustOverCap_Dropped()
    {
        // cap 14; 20260619 is exactly 15 DTE -> dropped. 20260618 (14) kept.
        var input = new List<DiscoveredInstrument>
        {
            Strike("AT_CAP", 4489.0, "20260618", "G1R"),   // 14 == cap -> kept
            Strike("OVER_CAP", 4489.0, "20260619", "G1R"), // 15 > cap  -> dropped
        };

        var result = CommandListener.FilterDiscoveredInstruments(
            input,
            FilterCmd(weeklyMaxDte: 14, optionProducts: new List<string> { "G1R" }),
            Today);

        Assert.Equal(new[] { "AT_CAP" }, result.Select(i => i.Symbol).ToArray());
    }

    [Fact]
    public void Filter_EmptyOrGarbageExpiration_Kept()
    {
        // DTE cap active, but unparseable/empty expirations are kept (lenient).
        var input = new List<DiscoveredInstrument>
        {
            Strike("EMPTY", 4489.0, "", "OG"),
            Strike("SHORT", 4489.0, "2026", "OG"),
            Strike("GARBAGE", 4489.0, "NOTADATE", "OG"),
        };

        var result = CommandListener.FilterDiscoveredInstruments(
            input, FilterCmd(maxDte: 75), Today);

        Assert.Equal(
            new[] { "EMPTY", "SHORT", "GARBAGE" },
            result.Select(i => i.Symbol).ToArray());
    }

    [Fact]
    public void BridgeCommand_ParsesOptionalFilterFields()
    {
        const string json = """
            {"action":"list_options","underlying":"GCQ6","exchange":"COMEX",
             "option_contracts":["OGQ6"],"option_products":["G1R"],
             "spot":4489.30,"strike_band_dollars":200.0,
             "max_days_to_expiry":75,"weekly_max_days_to_expiry":14}
            """;

        var cmd = JsonSerializer.Deserialize(json, CommandJsonContext.Default.BridgeCommand);

        Assert.NotNull(cmd);
        Assert.Equal(4489.30, cmd!.Spot);
        Assert.Equal(200.0, cmd.StrikeBandDollars);
        Assert.Equal(75, cmd.MaxDaysToExpiry);
        Assert.Equal(14, cmd.WeeklyMaxDaysToExpiry);
    }

    [Fact]
    public void BridgeCommand_FilterFieldsAbsent_AreNull()
    {
        const string json = """
            {"action":"list_options","underlying":"GCQ6","exchange":"COMEX",
             "option_contracts":["OGQ6"]}
            """;

        var cmd = JsonSerializer.Deserialize(json, CommandJsonContext.Default.BridgeCommand);

        Assert.NotNull(cmd);
        Assert.Null(cmd!.Spot);
        Assert.Null(cmd.StrikeBandDollars);
        Assert.Null(cmd.MaxDaysToExpiry);
        Assert.Null(cmd.WeeklyMaxDaysToExpiry);
    }

    [Fact]
    public void BridgeCommand_ParsesHistoryBarKindAndSecondPeriod()
    {
        const string json = """
            {"action":"history_replay","request_id":"req-123","symbol":"GCM6","exchange":"COMEX",
             "start_ssboe":1717500000,"finish_ssboe":1717501800,
             "bar_kind":"second","bar_period_seconds":15}
            """;

        var cmd = JsonSerializer.Deserialize(json, CommandJsonContext.Default.BridgeCommand);

        Assert.NotNull(cmd);
        Assert.Equal("second", cmd!.BarKind);
        Assert.Equal(15, cmd.BarPeriodSeconds);
    }

    // ── subscribe_options_underlying update_bits ──────────────────────────

    /// <summary>
    /// Template 105 subscribes a whole chain and the bits are hardcoded to
    /// LAST_TRADE | BBO | OPEN_INTEREST, so every strike on every subscribed
    /// expiration streams quotes. Measured 2026-08-21 over 90s on the live
    /// stream: 745,552 option BBO messages against 74 option trades. Dropping
    /// the BBO bit for the trade-only taps removes that traffic while keeping
    /// every strike and expiration subscribed. The caller has to be able to ask
    /// for it, which is what this field is.
    /// </summary>
    [Fact]
    public void BridgeCommand_ParsesUpdateBits()
    {
        const string json = """
            {"action":"subscribe_options_underlying","underlying":"GCQ6","exchange":"COMEX",
             "expiration_date":"20260828","update_bits":2049}
            """;

        var cmd = JsonSerializer.Deserialize(json, CommandJsonContext.Default.BridgeCommand);

        Assert.NotNull(cmd);
        Assert.Equal("subscribe_options_underlying", cmd!.Action);
        Assert.Equal(2049u, cmd.UpdateBits);
    }

    [Fact]
    public void BridgeCommand_UpdateBitsAbsent_IsNull()
    {
        const string json = """
            {"action":"subscribe_options_underlying","underlying":"GCQ6","exchange":"COMEX",
             "expiration_date":"20260828"}
            """;

        var cmd = JsonSerializer.Deserialize(json, CommandJsonContext.Default.BridgeCommand);

        Assert.NotNull(cmd);
        Assert.Null(cmd!.UpdateBits);
    }

    /// <summary>
    /// The DelayMs lesson (C1 gate 1, minor m1) applied before it can bite a
    /// second time. The parse at CommandListener.cs:64 sits upstream of
    /// DispatchCommand, so a value the type cannot hold drops the WHOLE command
    /// as nats.command_parse_error rather than just the field. A Python
    /// publisher sends null for a setting that is None, so uint? is load-bearing
    /// and a bare uint would silently swallow the whole subscribe.
    /// </summary>
    [Fact]
    public void BridgeCommand_UpdateBitsExplicitNull_StillParsesTheCommand()
    {
        const string json = """
            {"action":"subscribe_options_underlying","underlying":"GCQ6","exchange":"COMEX",
             "expiration_date":"20260828","update_bits":null}
            """;

        var cmd = JsonSerializer.Deserialize(json, CommandJsonContext.Default.BridgeCommand);

        Assert.NotNull(cmd);
        Assert.Equal("subscribe_options_underlying", cmd!.Action);
        Assert.Equal("GCQ6", cmd.Underlying);
        Assert.Null(cmd.UpdateBits);
    }

    [Fact]
    public void ResolveOptionUpdateBits_AbsentKeepsTradesBboAndOpenInterest()
    {
        // 2051. An older Python image sends no field, and must keep the
        // behaviour it has today rather than quietly losing its quotes.
        Assert.Equal(1u | 2u | 2048u, CommandListener.ResolveOptionUpdateBits(null));
    }

    [Fact]
    public void ResolveOptionUpdateBits_HonoursATradeOnlyRequest()
    {
        // 2049, LAST_TRADE | OPEN_INTEREST. Open interest is kept deliberately:
        // session_volume / open_interest is the core UOA ratio.
        Assert.Equal(2049u, CommandListener.ResolveOptionUpdateBits(2049u));
    }

    /// <summary>
    /// Zero requests no updates at all, which is a silently dark chain - the
    /// exact failure this whole change exists to prevent. Fall back to the
    /// default rather than honour it.
    /// </summary>
    [Fact]
    public void ResolveOptionUpdateBits_ZeroFallsBackRatherThanSubscribingToNothing()
    {
        Assert.Equal(1u | 2u | 2048u, CommandListener.ResolveOptionUpdateBits(0u));
    }

    // -- the resolved bits reach the wire ---------------------------------

    /// <summary>
    /// Dispatch a subscribe_options_underlying and return the update_bits field
    /// of the template-105 frame it put on the wire.
    ///
    /// The four tests above prove the resolver returns the right number. None of
    /// them proves the number is USED: replacing the resolved value with the
    /// constant at the call site leaves every one of them green while the wire
    /// carries 2051 and the log claims 2049. That is a fix which reports itself
    /// as applied and is not, so the seam has to reach the encoded frame.
    ///
    /// Nothing here needs a live connection. The subscribe branch touches only
    /// the SubscriptionManager, which is driven through a capturing sendFrame in
    /// the same way SubscriptionManagerTests drives it.
    /// </summary>
    private static async Task<uint> DispatchedUpdateBitsAsync(string json)
    {
        var sent = new List<byte[]>();
        var subscriptions = new SubscriptionManager((payload, _) =>
        {
            sent.Add(payload);
            return Task.CompletedTask;
        });
        var frontMonth = new FrontMonthResolver((_, _) => Task.CompletedTask);

        await using var nats = new NatsConnection();
        var listener = new CommandListener(nats, subscriptions, frontMonth);

        var cmd = JsonSerializer.Deserialize(json, CommandJsonContext.Default.BridgeCommand);
        Assert.NotNull(cmd);

        await listener.DispatchCommand(cmd!, CancellationToken.None);

        var frame = Assert.Single(sent);
        var req = RequestMarketDataUpdateByUnderlying.Parser.ParseFrom(frame);
        Assert.Equal(105, req.TemplateId);
        Assert.Equal("GCQ6", req.UnderlyingSymbol);
        Assert.Equal("20260828", req.ExpirationDate);
        return req.UpdateBits;
    }

    [Fact]
    public async Task SubscribeOptionsUnderlying_PutsTheRequestedBitsOnTheWire()
    {
        const string json = """
            {"action":"subscribe_options_underlying","underlying":"GCQ6","exchange":"COMEX",
             "expiration_date":"20260828","update_bits":2049}
            """;

        Assert.Equal(2049u, await DispatchedUpdateBitsAsync(json));
    }

    [Fact]
    public async Task SubscribeOptionsUnderlying_WithoutBits_PutsTheDefaultOnTheWire()
    {
        const string json = """
            {"action":"subscribe_options_underlying","underlying":"GCQ6","exchange":"COMEX",
             "expiration_date":"20260828"}
            """;

        Assert.Equal(1u | 2u | 2048u, await DispatchedUpdateBitsAsync(json));
    }

    // -- subscribe_options_symbols / unsubscribe_options_symbols -----------

    [Fact]
    public void BridgeCommand_ParsesSymbolsArray()
    {
        const string json = """
            {"action":"subscribe_options_symbols","exchange":"COMEX",
             "symbols":["OGV6 C4400","OGV6 P4400"]}
            """;

        var cmd = JsonSerializer.Deserialize(json, CommandJsonContext.Default.BridgeCommand);

        Assert.NotNull(cmd);
        Assert.Equal("subscribe_options_symbols", cmd!.Action);
        Assert.Equal(new[] { "OGV6 C4400", "OGV6 P4400" }, cmd.Symbols);
    }

    [Fact]
    public void BridgeCommand_SymbolsAbsent_IsNull()
    {
        const string json = """{"action":"subscribe","symbol":"GCZ6","exchange":"COMEX"}""";

        var cmd = JsonSerializer.Deserialize(json, CommandJsonContext.Default.BridgeCommand);

        Assert.NotNull(cmd);
        Assert.Null(cmd!.Symbols);
    }

    [Fact]
    public void ResolveOptionSymbolUpdateBits_AbsentAsksForBboAlone()
    {
        // The chain carries trades and open interest after the trim; the per-symbol
        // layer exists only to buy back BBO for the in-band strikes.
        Assert.Equal(2u, CommandListener.ResolveOptionSymbolUpdateBits(null));
    }

    [Fact]
    public void ResolveOptionSymbolUpdateBits_HonoursAnExplicitRequest()
    {
        Assert.Equal(2049u, CommandListener.ResolveOptionSymbolUpdateBits(2049u));
    }

    [Fact]
    public void ResolveOptionSymbolUpdateBits_ZeroFallsBackRatherThanSubscribingToNothing()
    {
        Assert.Equal(2u, CommandListener.ResolveOptionSymbolUpdateBits(0u));
    }

    /// <summary>
    /// Dispatch one command and decode every template-100 frame it put on the wire.
    /// </summary>
    private static async Task<List<RequestMarketDataUpdate>> DispatchedSymbolFramesAsync(string json)
    {
        var sent = new List<byte[]>();
        var subscriptions = new SubscriptionManager((payload, _) =>
        {
            sent.Add(payload);
            return Task.CompletedTask;
        });
        var frontMonth = new FrontMonthResolver((_, _) => Task.CompletedTask);

        await using var nats = new NatsConnection();
        var listener = new CommandListener(nats, subscriptions, frontMonth);

        var cmd = JsonSerializer.Deserialize(json, CommandJsonContext.Default.BridgeCommand);
        Assert.NotNull(cmd);
        await listener.DispatchCommand(cmd!, CancellationToken.None);

        return sent.Select(RequestMarketDataUpdate.Parser.ParseFrom).ToList();
    }

    [Fact]
    public async Task SubscribeOptionSymbols_SendsOneTemplate100PerSymbol()
    {
        const string json = """
            {"action":"subscribe_options_symbols","exchange":"COMEX",
             "symbols":["OGV6 C4400","OGV6 P4400"]}
            """;

        var frames = await DispatchedSymbolFramesAsync(json);

        Assert.Equal(2, frames.Count);
        Assert.All(frames, f => Assert.Equal(100, f.TemplateId));
        Assert.All(frames, f => Assert.Equal("COMEX", f.Exchange));
        Assert.All(frames, f =>
            Assert.Equal(RequestMarketDataUpdate.Types.Request.Subscribe, f.Request));
        Assert.Equal(new[] { "OGV6 C4400", "OGV6 P4400" }, frames.Select(f => f.Symbol));
    }

    [Fact]
    public async Task SubscribeOptionSymbols_DefaultsToBboWithoutTheOrderBookBit()
    {
        // The futures per-symbol path sends LastTrade|Bbo|OrderBook. Per option
        // strike, OrderBook is either a reject or the flood this change exists to
        // stop, so this path must not inherit that constant.
        const string json = """
            {"action":"subscribe_options_symbols","exchange":"COMEX","symbols":["OGV6 C4400"]}
            """;

        var frame = Assert.Single(await DispatchedSymbolFramesAsync(json));

        Assert.Equal(2u, frame.UpdateBits);
        Assert.Equal(
            0u, frame.UpdateBits & (uint)RequestMarketDataUpdate.Types.UpdateBits.OrderBook);
    }

    [Fact]
    public async Task SubscribeOptionSymbols_HonoursExplicitBits()
    {
        const string json = """
            {"action":"subscribe_options_symbols","exchange":"COMEX",
             "symbols":["OGV6 C4400"],"update_bits":2049}
            """;

        Assert.Equal(2049u, Assert.Single(await DispatchedSymbolFramesAsync(json)).UpdateBits);
    }

    [Fact]
    public async Task UnsubscribeOptionSymbols_CarriesUpdateBits()
    {
        // Template 100 requires update_bits on the UNSUBSCRIBE too: omitting it is
        // rejected with rp_code 1010 and Rithmic keeps the stream. See the
        // MarketDataUpdateBits comment in SubscriptionManager.
        const string json = """
            {"action":"unsubscribe_options_symbols","exchange":"COMEX","symbols":["OGV6 C4400"]}
            """;

        var frame = Assert.Single(await DispatchedSymbolFramesAsync(json));

        Assert.Equal(RequestMarketDataUpdate.Types.Request.Unsubscribe, frame.Request);
        Assert.Equal(2u, frame.UpdateBits);
    }

    [Fact]
    public async Task SubscribeOptionSymbols_EmptySymbolList_SendsNothing()
    {
        const string json = """
            {"action":"subscribe_options_symbols","exchange":"COMEX","symbols":[]}
            """;

        Assert.Empty(await DispatchedSymbolFramesAsync(json));
    }

    [Fact]
    public async Task SubscribeOptionSymbols_MissingExchange_SendsNothing()
    {
        const string json = """
            {"action":"subscribe_options_symbols","symbols":["OGV6 C4400"]}
            """;

        Assert.Empty(await DispatchedSymbolFramesAsync(json));
    }
}
