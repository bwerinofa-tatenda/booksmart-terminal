using BookSmart.Configuration;
using Xunit;

namespace BookSmart.Tests;

/// <summary>
/// Tests for RithmicConfig.FromEnvironment: ordered gateway parsing (with single
/// fallback) and the single-owner flag forcing live bars off. These mutate process
/// environment variables, so the tests live in one class (xunit runs a class's
/// tests sequentially) and restore every variable they touch.
/// </summary>
[Collection("EnvConfig")]
public sealed class RithmicConfigTests
{
    private static readonly string[] Vars =
    {
        "RITHMIC_USER", "RITHMIC_PASSWORD", "RITHMIC_GATEWAY",
        "RITHMIC_GATEWAYS", "RITHMIC_HISTORY_SINGLE_OWNER", "BRIDGE_LIVE_BARS",
    };

    private static Dictionary<string, string?> Snapshot()
    {
        var saved = new Dictionary<string, string?>();
        foreach (var v in Vars)
            saved[v] = Environment.GetEnvironmentVariable(v);
        return saved;
    }

    private static void Restore(Dictionary<string, string?> saved)
    {
        foreach (var kv in saved)
            Environment.SetEnvironmentVariable(kv.Key, kv.Value);
    }

    private static void SetCredentials()
    {
        Environment.SetEnvironmentVariable("RITHMIC_USER", "u");
        Environment.SetEnvironmentVariable("RITHMIC_PASSWORD", "p");
    }

    [Fact]
    public void Gateways_ParsedFromCsv()
    {
        var saved = Snapshot();
        try
        {
            SetCredentials();
            Environment.SetEnvironmentVariable("RITHMIC_HISTORY_SINGLE_OWNER", null);
            Environment.SetEnvironmentVariable("RITHMIC_GATEWAYS", "gwA.rithmic.com, gwB.rithmic.com");

            var config = RithmicConfig.FromEnvironment();

            Assert.Equal(new[] { "gwA.rithmic.com", "gwB.rithmic.com" }, config.Gateways);
        }
        finally
        {
            Restore(saved);
        }
    }

    [Fact]
    public void Gateways_FallBackToSingleGatewayWhenUnset()
    {
        var saved = Snapshot();
        try
        {
            SetCredentials();
            Environment.SetEnvironmentVariable("RITHMIC_HISTORY_SINGLE_OWNER", null);
            Environment.SetEnvironmentVariable("RITHMIC_GATEWAYS", null);
            Environment.SetEnvironmentVariable("RITHMIC_GATEWAY", "solo.rithmic.com");

            var config = RithmicConfig.FromEnvironment();

            Assert.Equal(new[] { "solo.rithmic.com" }, config.Gateways);
        }
        finally
        {
            Restore(saved);
        }
    }

    [Fact]
    public void HistorySingleOwner_ForcesLiveBarsOff()
    {
        var saved = Snapshot();
        try
        {
            SetCredentials();
            Environment.SetEnvironmentVariable("RITHMIC_GATEWAYS", null);
            Environment.SetEnvironmentVariable("BRIDGE_LIVE_BARS", null);
            Environment.SetEnvironmentVariable("RITHMIC_HISTORY_SINGLE_OWNER", "true");

            var config = RithmicConfig.FromEnvironment();

            Assert.True(config.HistorySingleOwner);
            Assert.False(config.LiveBarsEnabled);
        }
        finally
        {
            Restore(saved);
        }
    }

    [Fact]
    public void HistorySingleOwner_DefaultsFalse_LiveBarsOn()
    {
        var saved = Snapshot();
        try
        {
            SetCredentials();
            Environment.SetEnvironmentVariable("RITHMIC_GATEWAYS", null);
            Environment.SetEnvironmentVariable("BRIDGE_LIVE_BARS", null);
            Environment.SetEnvironmentVariable("RITHMIC_HISTORY_SINGLE_OWNER", null);

            var config = RithmicConfig.FromEnvironment();

            Assert.False(config.HistorySingleOwner);
            Assert.True(config.LiveBarsEnabled);
        }
        finally
        {
            Restore(saved);
        }
    }
}
