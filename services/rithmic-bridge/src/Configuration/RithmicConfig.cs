using Serilog;

namespace BookSmart.Configuration;

public sealed class RithmicConfig
{
    public string User { get; set; } = string.Empty;
    public string Password { get; set; } = string.Empty;
    public string SystemName { get; set; } = "Rithmic Paper Trading";
    public string Gateway { get; set; } = "rprotocol-za.rithmic.com";
    /// <summary>
    /// Ordered gateway hostnames for failover (env <c>RITHMIC_GATEWAYS</c>, csv).
    /// Defaults to a single-element list holding <see cref="Gateway"/> until the
    /// operator confirms alternate hostnames with Rithmic.
    /// </summary>
    public List<string> Gateways { get; set; } = new();
    public int Port { get; set; } = 443;
    public string AppName { get; set; } = "tabw:BookSmart";
    public string AppVersion { get; set; } = "1.0.0";
    public List<InstrumentConfig> Instruments { get; set; } = new();
    /// <summary>
    /// Pairs the bridge keeps a persistent front-month subscription open for
    /// (need_updates=true). Defaults to GC:COMEX. Format identical to
    /// Instruments: "SYM:EXCH,SYM:EXCH".
    /// </summary>
    public List<InstrumentConfig> FrontMonthTrack { get; set; } = new();
    public string SslCertPath { get; set; } = "rithmic_ssl_cert_auth_params";
    public string NatsUrl { get; set; } = "nats://nats:4222";

    /// <summary>Whether the persistent live-bar HISTORY_PLANT client is started.</summary>
    public bool LiveBarsEnabled { get; set; } = true;

    /// <summary>
    /// When true (env <c>RITHMIC_HISTORY_SINGLE_OWNER</c>), the persistent live-bar
    /// HISTORY_PLANT session is disabled so one-shot replays own the single history
    /// session budget. Default false = current behavior (both sessions coexist).
    /// </summary>
    public bool HistorySingleOwner { get; set; }

    public static RithmicConfig FromEnvironment()
    {
        var config = new RithmicConfig
        {
            User = GetRequired("RITHMIC_USER"),
            Password = GetRequired("RITHMIC_PASSWORD"),
            SystemName = Environment.GetEnvironmentVariable("RITHMIC_SYSTEM") ?? "Rithmic Paper Trading",
            Gateway = NormalizeGateway(Environment.GetEnvironmentVariable("RITHMIC_GATEWAY") ?? "rprotocol-za.rithmic.com"),
        };

        // Ordered gateway list for failover. Unset -> single-element [Gateway].
        var gatewaysRaw = Environment.GetEnvironmentVariable("RITHMIC_GATEWAYS");
        if (!string.IsNullOrWhiteSpace(gatewaysRaw))
        {
            foreach (var gw in gatewaysRaw.Split(
                ',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries))
            {
                config.Gateways.Add(NormalizeGateway(gw));
            }
        }
        if (config.Gateways.Count == 0)
            config.Gateways.Add(config.Gateway);

        var portStr = Environment.GetEnvironmentVariable("RITHMIC_PORT");
        if (!string.IsNullOrEmpty(portStr) && int.TryParse(portStr, out var port))
            config.Port = port;

        var instruments = Environment.GetEnvironmentVariable("RITHMIC_INSTRUMENTS") ?? "GCM6:COMEX";
        foreach (var pair in instruments.Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries))
        {
            var parts = pair.Split(':');
            if (parts.Length == 2)
            {
                config.Instruments.Add(new InstrumentConfig
                {
                    Symbol = parts[0].Trim(),
                    Exchange = parts[1].Trim()
                });
            }
        }

        var trackRaw = Environment.GetEnvironmentVariable("RITHMIC_FRONT_MONTH_TRACK") ?? "GC:COMEX";
        foreach (var pair in trackRaw.Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries))
        {
            var parts = pair.Split(':');
            if (parts.Length == 2)
            {
                config.FrontMonthTrack.Add(new InstrumentConfig
                {
                    Symbol = parts[0].Trim(),
                    Exchange = parts[1].Trim()
                });
            }
        }

        var certPath = Environment.GetEnvironmentVariable("RITHMIC_SSL_CERT_PATH");
        if (!string.IsNullOrEmpty(certPath))
            config.SslCertPath = certPath;

        var natsUrl = Environment.GetEnvironmentVariable("NATS_URL");
        if (!string.IsNullOrEmpty(natsUrl))
            config.NatsUrl = natsUrl;

        var liveBars = Environment.GetEnvironmentVariable("BRIDGE_LIVE_BARS");
        if (!string.IsNullOrEmpty(liveBars)
            && (liveBars.Equals("0", StringComparison.OrdinalIgnoreCase)
                || liveBars.Equals("false", StringComparison.OrdinalIgnoreCase)))
        {
            config.LiveBarsEnabled = false;
        }

        var singleOwner = Environment.GetEnvironmentVariable("RITHMIC_HISTORY_SINGLE_OWNER");
        if (!string.IsNullOrEmpty(singleOwner)
            && (singleOwner.Equals("1", StringComparison.OrdinalIgnoreCase)
                || singleOwner.Equals("true", StringComparison.OrdinalIgnoreCase)))
        {
            config.HistorySingleOwner = true;
            // The one-shot replay path must own the single history session budget, so
            // the persistent live-bar HISTORY_PLANT login is not started in this mode.
            config.LiveBarsEnabled = false;
            Log.Information("{Event} {LiveBarsDisabled}",
                "rithmic.history_single_owner", true);
        }

        return config;
    }

    private static string GetRequired(string name)
    {
        var value = Environment.GetEnvironmentVariable(name);
        if (string.IsNullOrEmpty(value))
            throw new InvalidOperationException($"Required environment variable '{name}' is not set.");
        return value;
    }

    /// <summary>
    /// Strip scheme (wss://) and port (:443) if someone passes a full URL instead of just a hostname.
    /// </summary>
    private static string NormalizeGateway(string raw)
    {
        if (Uri.TryCreate(raw, UriKind.Absolute, out var uri) && !string.IsNullOrEmpty(uri.Host))
            return uri.Host;
        return raw;
    }

    /// <summary>
    /// Build the WSS URI for a gateway. Defaults to <see cref="Gateway"/> when no
    /// override is supplied; the failover path passes <c>GatewaySelector.Current</c>.
    /// </summary>
    public string GetWssUri(string? gateway = null) => $"wss://{gateway ?? Gateway}:{Port}/";
}

public sealed class InstrumentConfig
{
    public string Symbol { get; set; } = string.Empty;
    public string Exchange { get; set; } = string.Empty;

    public override string ToString() => $"{Symbol}:{Exchange}";
}
