using System.Reflection;
using BookSmart.Configuration;
using BookSmart.Metrics;
using BookSmart.Nats;
using BookSmart.Rithmic;
using NATS.Client.Core;
using Xunit;

namespace BookSmart.Tests;

/// <summary>
/// Three callers could open a depth-by-order subscription and only one of them
/// ever asked whether anything wanted the data. The Python side has stopped
/// requesting MBO, which leaves the other two asking Rithmic for a stream with no
/// consumer, and a bridge restart RE-OPENS it, so the orphan outlives the change
/// that was supposed to end it.
///
/// What these arms pin is the asymmetry, not the absence: the connect loop has no
/// data_types to consult, so it stops subscribing outright, while the roll
/// command has one and is made to consult it the way the subscribe command
/// already does. The last arm is the control that separates those two, because a
/// gate and a deletion look identical from the no-mbo side.
/// </summary>
public sealed class MboOrphanTests
{
    private static MethodInfo BeginSession =>
        typeof(RithmicConnection).GetMethod(
            "BeginSessionAsync", BindingFlags.NonPublic | BindingFlags.Instance)
        ?? throw new MissingMethodException(nameof(RithmicConnection), "BeginSessionAsync");

    private static MethodInfo Dispatch =>
        typeof(CommandListener).GetMethod(
            "DispatchCommand", BindingFlags.NonPublic | BindingFlags.Instance)
        ?? throw new MissingMethodException(nameof(CommandListener), "DispatchCommand");

    private static readonly FieldInfo ActiveSubsField =
        typeof(SubscriptionManager).GetField(
            "_activeSubscriptions", BindingFlags.NonPublic | BindingFlags.Instance)!;

    /// <summary>
    /// The plain market-data subscriptions the manager believes it has open. Not
    /// exposed publicly, and read here rather than skipped because it is the
    /// control: without it, an arm asserting that no MBO subscription exists also
    /// passes when nothing ran at all.
    /// </summary>
    private static IReadOnlyCollection<string> ActiveSubscriptions(SubscriptionManager subs) =>
        new List<string>((HashSet<string>)ActiveSubsField.GetValue(subs)!);

    // ── the connect loop ──────────────────────────────────────────────────

    [Fact]
    public async Task BeginSession_SubscribesMarketData_ButNotDepthByOrder()
    {
        var config = new RithmicConfig();
        config.Instruments.Add(new InstrumentConfig { Symbol = "GCM6", Exchange = "COMEX" });
        var connection = new RithmicConnection(
            config, new GatewaySelector(new[] { "gw" }), new BridgeMetrics());

        await (Task)BeginSession.Invoke(connection, new object[] { CancellationToken.None })!;

        Assert.Contains("GCM6:COMEX", ActiveSubscriptions(connection.Subscriptions));
        Assert.Empty(connection.Subscriptions.ActiveMboSubscriptions);
    }

    // ── the roll command ──────────────────────────────────────────────────

    private static async Task<SubscriptionManager> Roll(List<string>? dataTypes)
    {
        var subs = new SubscriptionManager((_, _) => Task.CompletedTask);
        await using var nats = new NatsConnection();
        var listener = new CommandListener(
            nats, subs, new FrontMonthResolver((_, _) => Task.CompletedTask));

        var cmd = new BridgeCommand
        {
            Action = "roll",
            OldSymbol = "GCM6",
            NewSymbol = "GCQ6",
            Exchange = "COMEX",
            DataTypes = dataTypes,
        };

        await (Task)Dispatch.Invoke(listener, new object[] { cmd, CancellationToken.None })!;
        return subs;
    }

    [Fact]
    public async Task Roll_WithoutMboInDataTypes_DoesNotSubscribeDepthByOrder()
    {
        // This is the shape Python actually sends. Its roll command carries no
        // data_types field at all, so the null case is the live one and the
        // three-type case below it is the near miss.
        var subs = await Roll(null);

        Assert.Contains("GCQ6:COMEX", ActiveSubscriptions(subs));
        Assert.Empty(subs.ActiveMboSubscriptions);
    }

    [Fact]
    public async Task Roll_WithDataTypesExcludingMbo_DoesNotSubscribeDepthByOrder()
    {
        var subs = await Roll(new List<string> { "trade", "bbo", "mbp" });

        Assert.Contains("GCQ6:COMEX", ActiveSubscriptions(subs));
        Assert.Empty(subs.ActiveMboSubscriptions);
    }

    /// <summary>
    /// The control. Both arms above pass just as well against a roll that lost
    /// its SubscribeDepthByOrder call entirely, and a deletion there would be
    /// wrong: the bridge must still serve MBO to a caller that asks for it, which
    /// is what separates removing the ASKING from removing the ABILITY.
    /// </summary>
    [Fact]
    public async Task Roll_WithMboInDataTypes_StillSubscribesDepthByOrder()
    {
        var subs = await Roll(new List<string> { "trade", "bbo", "mbo" });

        Assert.Contains("GCQ6:COMEX", ActiveSubscriptions(subs));
        Assert.Contains("mbo:GCQ6:COMEX", subs.ActiveMboSubscriptions);
    }
}
