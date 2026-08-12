using NATS.Client.Core;
using BookSmart.Configuration;
using BookSmart.Logging;
using BookSmart.Metrics;
using BookSmart.Nats;
using BookSmart.Rithmic;
using Serilog;

// Configure Serilog with structlog-compatible JSON output
Log.Logger = new LoggerConfiguration()
    .MinimumLevel.Information()
    .Enrich.FromLogContext()
    .WriteTo.Console(new StructlogFormatter())
    .CreateLogger();

var log = Log.ForContext("SourceContext", "BookSmart.Program");

try
{
    log.Information("{Event} {Version}", "rithmic.bridge_starting", "1.0.0");

    // Load configuration from environment variables
    var config = RithmicConfig.FromEnvironment();

    log.Information("{Event} {Gateway} {System} {Instruments} {FrontMonthTrack} {NatsUrl}",
        "rithmic.config_loaded",
        config.Gateway,
        config.SystemName,
        string.Join(", ", config.Instruments),
        string.Join(", ", config.FrontMonthTrack),
        config.NatsUrl);

    // Set up graceful shutdown
    using var cts = new CancellationTokenSource();
    Console.CancelKeyPress += (_, e) =>
    {
        e.Cancel = true;
        log.Information("{Event}", "rithmic.shutdown_signal");
        cts.Cancel();
    };

    AppDomain.CurrentDomain.ProcessExit += (_, _) =>
    {
        if (!cts.IsCancellationRequested)
        {
            log.Information("{Event}", "rithmic.process_exit");
            cts.Cancel();
        }
    };

    // Shared metrics for status publishing
    var metrics = new BridgeMetrics();
    if (config.Instruments.Count > 0)
    {
        metrics.Symbol = config.Instruments[0].Symbol;
        metrics.Exchange = config.Instruments[0].Exchange;
    }

    // Shared gateway selector (ordered failover list). The main connection drives
    // rotation; the history/live-bar clients only read GatewaySelector.Current.
    var gatewaySelector = new GatewaySelector(config.Gateways);

    // Connect to NATS
    await using var publisher = new NatsPublisher(config.NatsUrl, metrics);
    await publisher.ConnectAsync(cts.Token);

    // Create Rithmic connection and wire NATS publisher into the router
    await using var connection = new RithmicConnection(config, gatewaySelector, metrics);
    connection.Router.SetPublisher(publisher);

    // Start command listener (subscribe/unsubscribe/roll/get_front_month via NATS)
    var natsOpts = new NatsOpts { Url = config.NatsUrl, Name = "rithmic-bridge-cmd" };
    // Retried like the publisher's connect above. This is the connection the
    // CommandListener runs on, so losing the race here is what leaves the
    // bridge with no way to receive a subscribe command at all.
    var cmdNats = await NatsConnectRetry.ConnectAsync(
        "command",
        async () =>
        {
            var conn = new NatsConnection(natsOpts);
            try
            {
                await conn.ConnectAsync();
            }
            catch
            {
                await conn.DisposeAsync();
                throw;
            }
            return conn;
        },
        NatsConnectRetry.DefaultMaxAttempts,
        NatsConnectRetry.DefaultDelay,
        cts.Token);

    // FrontMonthResolver publishes to rithmic.front_month.{sym}.{exch} via the
    // same command NATS connection (separate from the tick-publishing
    // connection to avoid contention on high-rate tick paths).
    connection.FrontMonth.SetPublisher((subject, bytes) =>
        cmdNats.PublishAsync(subject, bytes).AsTask());

    // History plant client: opens a fresh HISTORY_PLANT login per
    // history_replay command, publishes replayed bars to NATS, then closes.
    var historyClient = new HistoryPlantClient(config, publisher, gatewaySelector);

    // Persistent live-bar HISTORY_PLANT client: a second login that streams
    // 1-minute time bars (template 250) for tracked instruments to
    // rithmic.bars.live.*. Fire-and-forget like the metrics loop below.
    LiveBarClient? liveBarClient = config.LiveBarsEnabled
        ? new LiveBarClient(config, publisher, metrics, gatewaySelector)
        : null;

    await using var cmdListener = new CommandListener(
        cmdNats, connection.Subscriptions, connection.FrontMonth, historyClient, liveBarClient);
    cmdListener.Start(cts.Token);

    // Hold the live-bar task so it can be awaited and the client disposed
    // deterministically at shutdown (rather than fire-and-forget).
    Task? liveBarTask = null;
    if (liveBarClient != null)
        liveBarTask = liveBarClient.RunAsync(cts.Token);

    // Feed metrics from heartbeat/router into BridgeMetrics for status publishing
    _ = Task.Run(async () =>
    {
        while (!cts.Token.IsCancellationRequested)
        {
            // STREAMING only once authenticated (heartbeat running); CONNECTING while
            // the socket is open pre-auth; DISCONNECTED otherwise.
            metrics.State = connection.Authenticated
                ? "STREAMING"
                : (connection.IsConnected ? "CONNECTING" : "DISCONNECTED");
            metrics.HeartbeatRttMs = connection.Heartbeat.LastRttMs;
            metrics.HeartbeatCount = connection.Heartbeat.HeartbeatCount;
            metrics.LastHeartbeatUtc = connection.Heartbeat.LastHeartbeatUtc;
            metrics.MboActive = connection.Subscriptions.ActiveMboSubscriptions.Count > 0;
            metrics.OptionsSubscribedCount = connection.Subscriptions.ActiveOptionSubscriptionCount;
            metrics.LiveBarSubscribedCount = liveBarClient?.LiveBarSubscriptionCount ?? 0;
            metrics.LiveBarsConnected = liveBarClient?.IsConnected ?? false;
            metrics.CurrentGateway = gatewaySelector.Current;
            metrics.GatewayRotations = gatewaySelector.Rotations;
            metrics.LastGatewayError = gatewaySelector.LastError;
            try { await Task.Delay(1000, cts.Token); } catch { break; }
        }
    }, cts.Token);

    // Run Rithmic connection (blocks until shutdown)
    await connection.RunAsync(cts.Token);

    // Deterministic live-bar shutdown: RunAsync exits promptly when cts fires
    // (its reconnection wait honors the token), so bound the wait and dispose.
    if (liveBarTask != null)
    {
        try
        {
            await liveBarTask.WaitAsync(TimeSpan.FromSeconds(5));
        }
        catch (Exception ex)
        {
            log.Warning(ex, "{Event}", "live_bar_shutdown_wait_failed");
        }
    }
    if (liveBarClient != null)
        await liveBarClient.DisposeAsync();

    log.Information("{Event}", "rithmic.bridge_stopped");
}
catch (Exception ex)
{
    log.Fatal(ex, "{Event} {Error}", "rithmic.fatal", ex.Message);
    Environment.ExitCode = 1;
}
finally
{
    await Log.CloseAndFlushAsync();
}
