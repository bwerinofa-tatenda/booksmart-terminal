using System.Net.WebSockets;
using System.Reflection;
using BookSmart.Configuration;
using BookSmart.Metrics;
using BookSmart.Rithmic;
using Google.Protobuf;
using Rti;
using Xunit;

namespace BookSmart.Tests;

/// <summary>
/// Tests for RithmicConnection state and disposal safety. A fresh connection is not
/// connected/authenticated, and concurrent disposal must not throw (the socket is
/// claimed atomically by a single disposal owner).
/// </summary>
public sealed class RithmicConnectionTests
{
    private static RithmicConnection NewConnection() =>
        new(new RithmicConfig(), new GatewaySelector(new[] { "gw" }), new BridgeMetrics());

    [Fact]
    public void FreshConnection_IsNotConnectedOrAuthenticated()
    {
        var connection = NewConnection();

        Assert.False(connection.IsConnected);
        Assert.False(connection.Authenticated);
    }

    [Fact]
    public async Task ConcurrentDisposeWebSocket_ClaimsSocketOnce_DoesNotThrow()
    {
        var connection = NewConnection();

        // Give the connection a real (unconnected) socket so the dispose path actually
        // runs the atomic claim + Dispose instead of short-circuiting on a null _ws.
        var wsField = typeof(RithmicConnection).GetField(
            "_ws", BindingFlags.NonPublic | BindingFlags.Instance)!;
        wsField.SetValue(connection, new ClientWebSocket());

        var dispose = typeof(RithmicConnection).GetMethod(
            "DisposeWebSocketAsync", BindingFlags.NonPublic | BindingFlags.Instance)!;

        // Two callers race on the same socket: the Interlocked.Exchange claim must let
        // exactly one dispose it while the loser no-ops (never double-dispose / throw).
        var t1 = (Task)dispose.Invoke(connection, null)!;
        var t2 = (Task)dispose.Invoke(connection, null)!;

        await Task.WhenAll(t1, t2);

        // The winning claim nulls the field; the loser saw null and returned.
        Assert.Null(wsField.GetValue(connection));
    }

    private static readonly FieldInfo WsField = typeof(RithmicConnection).GetField(
        "_ws", BindingFlags.NonPublic | BindingFlags.Instance)!;

    private static readonly FieldInfo RouterField = typeof(RithmicConnection).GetField(
        "_router", BindingFlags.NonPublic | BindingFlags.Instance)!;

    /// <summary>
    /// Drive a real rp_code 14 subscribe response through the router the
    /// connection actually wired, rather than raising the event directly. The
    /// claim under test is that a frame off the wire reaches the selector, and
    /// only the real Route path can show that.
    /// </summary>
    private static (GatewaySelector Selector, ClientWebSocket Socket) RefuseSubscribe(
        params string[] gateways)
    {
        var selector = new GatewaySelector(gateways);
        var connection = new RithmicConnection(new RithmicConfig(), selector, new BridgeMetrics());

        var socket = new ClientWebSocket();
        WsField.SetValue(connection, socket);

        var router = (MessageRouter)RouterField.GetValue(connection)!;
        var refusal = new ResponseMarketDataUpdate { TemplateId = 101 };
        refusal.RpCode.Add("14");
        refusal.UserMsg.Add("unknown request");
        router.Route(101, refusal.ToByteArray());

        return (selector, socket);
    }

    [Fact]
    public void SubscribeRefusal_CondemnsTheGatewayAndTearsDownTheSocket()
    {
        // The rotation only changes which gateway the NEXT connect attempt uses,
        // so without the teardown the live socket stays on the condemned gateway
        // and the preference change is inert until something else drops it.
        var (selector, socket) = RefuseSubscribe("gwA", "gwB");

        Assert.Equal("gwB", selector.Current);
        Assert.Equal(1, selector.Rotations);

        // Abort on a socket that never connected lands in Closed, not Aborted:
        // Aborted is reachable only from an open connection. Closed against the
        // untouched None below is what separates the two cases here.
        Assert.Equal(WebSocketState.Closed, socket.State);
    }

    [Fact]
    public void SubscribeRefusal_WithNowhereToRotate_LeavesTheSocketAlone()
    {
        // Production runs a single-entry RITHMIC_GATEWAYS, so this is the live
        // shape. Every reconnect resubscribes, and every resubscribe draws the
        // same refusal, so tearing the socket down here is a reconnect loop that
        // fixes nothing. The rotation count is what separates the two cases.
        var (selector, socket) = RefuseSubscribe("gwA");

        Assert.Equal("gwA", selector.Current);
        Assert.Equal(0, selector.Rotations);
        Assert.Equal(WebSocketState.None, socket.State);
    }

    /// <summary>
    /// The per-symbol option registry is only worth holding if the reconnect
    /// path actually replays it, and that call is the one line no other test
    /// reaches: SubscriptionManager's own tests drive ResubscribeOptionSymbolsAsync
    /// directly, so deleting the call site leaves the whole registry inert with
    /// the suite still green. Added after that mutant survived a first pass.
    /// </summary>
    [Fact]
    public async Task BeginSession_ReplaysThePerSymbolOptionRegistry()
    {
        var connection = NewConnection();

        // Arrange through the public API on a manager with a capturing sender,
        // then swap it in. The connection's own SendFrameAsync drops frames
        // while the socket is closed, so it can observe nothing on its own.
        var sent = new List<byte[]>();
        var subscriptions = new SubscriptionManager((payload, ct) =>
        {
            sent.Add(payload);
            return Task.CompletedTask;
        });
        await subscriptions.SubscribeOptionSymbolsAsync(
            new[] { "OGZ6 C4500" }, "COMEX", 2, CancellationToken.None);
        sent.Clear();

        typeof(RithmicConnection)
            .GetField("_subscriptions", BindingFlags.NonPublic | BindingFlags.Instance)!
            .SetValue(connection, subscriptions);

        var begin = typeof(RithmicConnection).GetMethod(
            "BeginSessionAsync", BindingFlags.NonPublic | BindingFlags.Instance)!;
        await (Task)begin.Invoke(connection, new object?[] { CancellationToken.None })!;

        var replayed = sent
            .Select(f => RequestMarketDataUpdate.Parser.ParseFrom(f))
            .Where(r => r.TemplateId == 100 && r.Symbol == "OGZ6 C4500")
            .ToList();

        var req = Assert.Single(replayed);
        Assert.Equal("COMEX", req.Exchange);
        Assert.Equal(RequestMarketDataUpdate.Types.Request.Subscribe, req.Request);
        Assert.Equal(2u, req.UpdateBits);
    }
}
