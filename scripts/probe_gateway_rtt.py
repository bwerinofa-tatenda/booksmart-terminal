"""F2a: measure TCP and TLS round-trip time to each configured Rithmic gateway.

Why this exists. GatewaySelector treats the gateway list as an ORDERED preference
and returns to the head whenever a session proves stable, so the head gateway is
preferred on position alone. Nothing in the bridge has ever measured whether the
head is also the fastest, or even whether it is currently usable. If it is not,
every stable-session reset moves the tick feed onto a worse path.

What it measures. `RithmicConfig.GetWssUri` dials `wss://{gateway}:443/`, so the
transport under test is TLS on 443, which is what this probe completes. It sends
no Rithmic protocol, presents no credential and logs in to nothing, so it cannot
disturb a live session or consume a login slot.

TCP and TLS are timed and reported SEPARATELY, and that separation is the point.
The first version of this probe collapsed them into one failure count, so a
gateway that accepted TCP in 34 ms and then aborted the TLS handshake was
reported as "all connects failed" and dropped from the ranking entirely. That
reads as an unreachable host when the truth is a broken handshake on a fast path,
which is a different defect with a different owner.

Run it on the compose network so the egress path matches the bridge's:

  docker run --rm --network booksmart_default \
    -v "<repo>/scripts:/probe:ro" booksmart-booksmart:latest \
    python /probe/probe_gateway_rtt.py

Read the SPREAD between gateways, not the absolute numbers. A single sample set
from one host on one day is not a latency budget; it answers the narrower
question of whether the ordering in RITHMIC_GATEWAYS reflects reality.

WHAT THIS PROBE CANNOT ANSWER, AND IT IS THE QUESTION YOU ARE PROBABLY ASKING.
A fast gateway is not a gateway that serves you. This probe stops at the TLS
handshake, which every Rithmic head completes for anyone; whether a head carries
MARKET DATA for this account is decided after the login, by rp_code on
subscribe_market_data, and nothing here goes near it. The two properties are
independent, and on this account they point in opposite directions.

That is not a caution, it is the record of an outage. On 2026-08-18 this probe
ranked rprotocol-za first on a 30 ms handshake, that ranking became the head of
RITHMIC_GATEWAYS, and the change fired on the next container recreate two days
later. ZA accepts the socket, takes the login and then refuses market data; SG
refuses it with rp_code 14 on a healthy socket. Cost: 35.1 hours of tape. NYC is
slow from here by a factor of eight and is the only head measured to serve this
account. See tasks/feed-dark-2026-08-20.md and D305.

So a ranking out of this script is never sufficient to reorder RITHMIC_GATEWAYS.
The precondition is docs/work-inventory.md:1971, which is the vendor telling us
which hostnames serve market data for this account, and it is still open.
"""

from __future__ import annotations

import os
import socket
import ssl
import statistics
import sys
import time

# The fallback list leads with NYC because that is the head the live config
# holds and the only one measured to serve this account's market data. It is
# NOT a latency preference and it is not what this probe is measuring: the
# order here exists so a run with RITHMIC_GATEWAYS unset does not print ZA at
# the top of a table that says nothing about whether ZA serves us. See the
# docstring above.
GATEWAYS = [
    g.strip()
    for g in os.environ.get(
        "RITHMIC_GATEWAYS",
        "rprotocol-nyc.rithmic.com,rprotocol-za.rithmic.com,"
        "rprotocol-sg.rithmic.com,rprotocol-ie.rithmic.com",
    ).split(",")
    if g.strip()
]
PORT = int(os.environ.get("RITHMIC_PORT", "443"))
SAMPLES = int(sys.argv[1]) if len(sys.argv) > 1 else 10
TIMEOUT = 10.0


def one_connect(host: str, addr: str, ctx: ssl.SSLContext):
    """One fresh connection. Returns (tcp_ms, tls_ms, tcp_err, tls_err).

    tcp_ms is populated whenever the socket connected, whether or not the TLS
    handshake that follows succeeds.
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(TIMEOUT)
    try:
        t0 = time.perf_counter()
        try:
            sock.connect((addr, PORT))
        except OSError as exc:
            return None, None, f"{type(exc).__name__}: {exc}", None
        tcp_ms = (time.perf_counter() - t0) * 1000.0
        t1 = time.perf_counter()
        try:
            with ctx.wrap_socket(sock, server_hostname=host):
                tls_ms = (time.perf_counter() - t1) * 1000.0
        except (OSError, ssl.SSLError) as exc:
            return tcp_ms, None, None, f"{type(exc).__name__}: {exc}"
        return tcp_ms, tls_ms, None, None
    finally:
        try:
            sock.close()
        except OSError:
            pass


def main() -> int:
    ctx = ssl.create_default_context()
    print(f"===== Rithmic gateway RTT, {SAMPLES} samples each, wss port {PORT} =====\n")
    print(f"{'gateway':<30} {'resolved':<16} {'tcp p50':>8} {'tls p50':>8} "
          f"{'tcp fail':>8} {'tls fail':>8}")

    rows = {}
    errors = {}
    for host in GATEWAYS:
        try:
            addr = socket.getaddrinfo(host, PORT, socket.AF_INET, socket.SOCK_STREAM)[0][4][0]
        except OSError as exc:
            print(f"{host:<30} {'DNS FAILED':<16} {exc}")
            continue
        tcp, tls, tcp_fail, tls_fail = [], [], 0, 0
        for _ in range(SAMPLES):
            a, b, ea, eb = one_connect(host, addr, ctx)
            if a is None:
                tcp_fail += 1
                errors.setdefault(host, ea)
                continue
            tcp.append(a)
            if b is None:
                tls_fail += 1
                errors.setdefault(host, eb)
            else:
                tls.append(b)
        tcp_p50 = statistics.median(tcp) if tcp else None
        tls_p50 = statistics.median(tls) if tls else None
        rows[host] = (addr, tcp_p50, tls_p50, tcp_fail, tls_fail)
        print(f"{host:<30} {addr:<16} "
              f"{('%8.1f' % tcp_p50) if tcp_p50 is not None else '       -'} "
              f"{('%8.1f' % tls_p50) if tls_p50 is not None else '       -'} "
              f"{tcp_fail:8d} {tls_fail:8d}")

    if errors:
        print("\nfirst error per gateway:")
        for host, err in errors.items():
            print(f"  {host:<30} {err[:110]}")

    usable = {h: v for h, v in rows.items() if v[2] is not None}
    broken = [h for h, v in rows.items() if v[2] is None]

    if broken:
        print("\nCANNOT COMPLETE A TLS HANDSHAKE, so the bridge cannot use it at all:")
        for h in broken:
            v = rows[h]
            tcpdesc = f"TCP fine at {v[1]:.1f} ms" if v[1] is not None else "TCP also failed"
            print(f"  {h}  ({tcpdesc})")

    if not usable:
        print("\nNo gateway completed a handshake. Check egress before reading anything else.")
        return 1

    ranked = sorted(usable.items(), key=lambda kv: kv[1][1])
    print("\nRanked by median TCP RTT, usable gateways only:")
    for i, (h, v) in enumerate(ranked, 1):
        print(f"  {i}. {h:<30} {v[1]:7.1f} ms")

    head = GATEWAYS[0]
    fastest = ranked[0][0]
    print(f"\nconfigured head : {head}")
    print(f"fastest usable  : {fastest}")

    if head not in rows:
        # DNS failed for the head, so it never reached `rows` and it is not in
        # `broken` either. Without this branch the comparison below indexes
        # rows[head] and raises KeyError, which reads as a broken probe rather
        # than as the finding it is: the configured primary does not resolve.
        print("\nThe configured head did not RESOLVE, so the selector prefers by\n"
              "position a name that has no address. Every stable-session reset\n"
              "sends the feed at a gateway it cannot even look up.")
        return 1

    if head in broken:
        print("\nThe configured head cannot complete a handshake, and the selector\n"
              "still prefers it by position. Every stable-session reset sends the\n"
              "feed back to a gateway that cannot connect.")
    elif head == fastest:
        print("\nThe configured head IS the fastest usable gateway, so preferring it\n"
              "by position agrees with latency on this sample.")
    else:
        delta = rows[head][1] - ranked[0][1][1]
        print(f"\nThe configured head is usable but NOT the fastest: it costs\n"
              f"{delta:.1f} ms of median RTT against {fastest}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
