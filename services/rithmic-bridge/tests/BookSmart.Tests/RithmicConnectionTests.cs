using System.Net.WebSockets;
using System.Reflection;
using BookSmart.Configuration;
using BookSmart.Metrics;
using BookSmart.Rithmic;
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
}
