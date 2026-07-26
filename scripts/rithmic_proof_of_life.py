#!/usr/bin/env python3
"""Rithmic Connection Proof-of-Life Script.

Minimal script to verify SSL connectivity to Rithmic paper gateway.
Does NOT modify connection.py — purely exploratory.

Tries both raw SSL (port 56000) and WebSocket approaches.
"""

import asyncio
import logging
import os
import socket
import ssl
import struct
from enum import Enum
from pathlib import Path

# Load .env from project root
from dotenv import load_dotenv

env_path = Path(__file__).parent.parent / ".env"
load_dotenv(env_path)

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

# Optional: websockets library for WebSocket connection
try:
    import websockets

    HAS_WEBSOCKETS = True
except ImportError:
    HAS_WEBSOCKETS = False


class ConnectionState(Enum):
    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    SSL_HANDSHAKE = "ssl_handshake"
    CONNECTED = "connected"
    SENDING_MESSAGE = "sending_message"
    AWAITING_RESPONSE = "awaiting_response"
    RECEIVED_RESPONSE = "received_response"
    ERROR = "error"
    CLOSED = "closed"


class RithmicProofOfLife:
    """Minimal proof-of-life connection to Rithmic gateway via WebSocket."""

    # R|Protocol API gateways (approved April 2026)
    # See docs/rithmic-gateways.md for full reference
    GATEWAYS = {
        "chicago": {"host": "rprotocol.rithmic.com", "port": 443},
        "newyork": {"host": "rprotocol-nyc.rithmic.com", "port": 443},
        "sydney": {"host": "rprotocol-au.rithmic.com", "port": 443},
        "saopaolo": {"host": "rprotocol-br.rithmic.com", "port": 443},
        "colo75": {"host": "rprotocol-colo75.rithmic.com", "port": 443},
        "frankfurt": {"host": "rprotocol-de.rithmic.com", "port": 443},
        "hongkong": {"host": "rprotocol-hk.rithmic.com", "port": 443},
        "ireland": {"host": "rprotocol-ie.rithmic.com", "port": 443},
        "mumbai": {"host": "rprotocol-in.rithmic.com", "port": 443},
        "seoul": {"host": "rprotocol-kr.rithmic.com", "port": 443},
        "capetown": {"host": "rprotocol-za.rithmic.com", "port": 443},
        "tokyo": {"host": "rprotocol-jp.rithmic.com", "port": 443},
        "singapore": {"host": "rprotocol-sg.rithmic.com", "port": 443},
    }

    def __init__(self):
        self.state = ConnectionState.DISCONNECTED
        self.ws = None

        # Load credentials from environment
        self.user = os.getenv("RITHMIC_USER", "")
        self.password = os.getenv("RITHMIC_PASSWORD", "")
        self.system = os.getenv("RITHMIC_SYSTEM", "Rithmic Paper Trading")
        self.gateway = os.getenv("RITHMIC_GATEWAY", "capetown")
        self.app_name = os.getenv("RITHMIC_APP_NAME", "booksmart")
        self.app_version = os.getenv("RITHMIC_APP_VERSION", "1.0.0")
        self.fcm_id = os.getenv("RITHMIC_FCM_ID", "Rithmic")
        self.ib_id = os.getenv("RITHMIC_IB_ID", "Rithmic")

    def _set_state(self, new_state: ConnectionState) -> None:
        old_state = self.state
        self.state = new_state
        logger.info("State: %s → %s", old_state.value, new_state.value)

    def _get_gateway_uri(self) -> str:
        gw = self.GATEWAYS.get(self.gateway, self.GATEWAYS["capetown"])
        return f"wss://{gw['host']}:{gw['port']}/"

    async def run_async(self) -> None:
        """Execute the proof-of-life connection test."""
        logger.info("=" * 60)
        logger.info("RITHMIC PROOF-OF-LIFE CONNECTION TEST")
        logger.info("=" * 60)

        # Print configuration (mask password)
        logger.info("Configuration:")
        logger.info("  User:       %s", self.user or "(not set)")
        logger.info("  Password:   %s", "***" if self.password else "(not set)")
        logger.info("  System:     %s", self.system)
        logger.info("  Gateway:    %s", self.gateway)
        logger.info("  FCM ID:     %s", self.fcm_id)
        logger.info("  IB ID:      %s", self.ib_id)
        logger.info("  App Name:   %s", self.app_name)
        logger.info("  App Ver:    %s", self.app_version)

        gw = self.GATEWAYS.get(self.gateway, self.GATEWAYS["capetown"])
        host, port = gw["host"], gw["port"]
        logger.info("  Target:     %s:%d", host, port)
        logger.info("-" * 60)

        if not self.user or not self.password:
            logger.error("RITHMIC_USER and RITHMIC_PASSWORD must be set in .env")
            return

        # Use WebSocket for R Protocol API
        uri = f"wss://{host}:{port}"
        logger.info("  WebSocket URI: %s", uri)

        if not HAS_WEBSOCKETS:
            logger.error("websockets library required. Install with: pip install websockets")
            return

        try:
            await self._connect_websocket(uri)
        except Exception as e:
            self._set_state(ConnectionState.ERROR)
            logger.error("Connection failed: %s", e)
            logger.exception("Full traceback:")
        finally:
            await self._close_websocket()

    async def _connect_raw_ssl(self, host: str, port: int) -> None:
        """Establish SSL connection to Rithmic gateway."""
        self._set_state(ConnectionState.CONNECTING)

        logger.info("Creating TCP socket...")
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.settimeout(30.0)  # Longer timeout for SSL

        logger.info("Connecting to %s:%d...", host, port)
        self.sock.connect((host, port))
        logger.info("TCP connection established")

        self._set_state(ConnectionState.SSL_HANDSHAKE)
        logger.info("Initiating SSL handshake...")

        # Create SSL context - Rithmic uses standard TLS
        ssl_context = ssl.create_default_context()
        # Don't verify cert for now (Rithmic may use internal CA)
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE

        self.ssl_sock = ssl_context.wrap_socket(self.sock, server_hostname=host)

        logger.info("SSL handshake complete!")
        logger.info("  SSL Version: %s", self.ssl_sock.version())
        logger.info("  Cipher:      %s", self.ssl_sock.cipher())

        self._set_state(ConnectionState.CONNECTED)

        # Send message and receive response
        await self._send_raw_message()
        await self._receive_raw_response()

    async def _send_raw_message(self) -> None:
        """Send a minimal protobuf message over raw SSL."""
        self._set_state(ConnectionState.SENDING_MESSAGE)

        # Build RequestRithmicSystemInfo (template_id=16)
        message = self._build_system_info_request()

        # Rithmic protocol: 4-byte big-endian length prefix + protobuf
        length_prefix = struct.pack(">I", len(message))
        full_message = length_prefix + message

        logger.info(
            "Sending %d bytes (4-byte prefix + %d-byte payload)", len(full_message), len(message)
        )
        logger.debug("Raw hex: %s", full_message.hex())

        self.ssl_sock.sendall(full_message)
        self._set_state(ConnectionState.AWAITING_RESPONSE)

    async def _receive_raw_response(self) -> None:
        """Receive response over raw SSL."""
        logger.info("Waiting for response (timeout: 10s)...")
        self.ssl_sock.settimeout(10.0)

        try:
            # Read 4-byte length prefix
            length_data = self._recv_exact(4)
            if length_data:
                msg_length = struct.unpack(">I", length_data)[0]
                logger.info("Received length prefix: %d bytes expected", msg_length)

                if 0 < msg_length < 1_000_000:
                    body = self._recv_exact(msg_length)
                    if body:
                        self._set_state(ConnectionState.RECEIVED_RESPONSE)
                        logger.info("Received %d bytes of response data", len(body))
                        logger.info("Raw hex: %s", body.hex())
                        self._try_decode_response(body)
                else:
                    logger.warning("Unusual message length: %d", msg_length)
            else:
                logger.warning("No length prefix received")

        except socket.timeout:
            logger.warning("Timeout waiting for response")
            # Try reading any available data
            self.ssl_sock.settimeout(0.1)
            try:
                data = self.ssl_sock.recv(4096)
                if data:
                    logger.info("Received %d bytes (raw): %s", len(data), data.hex())
            except Exception:
                pass

    def _recv_exact(self, n: int) -> bytes | None:
        """Receive exactly n bytes from SSL socket."""
        data = b""
        while len(data) < n:
            chunk = self.ssl_sock.recv(n - len(data))
            if not chunk:
                return None
            data += chunk
        return data

    def _close_raw_ssl(self) -> None:
        """Close raw SSL connection."""
        self._set_state(ConnectionState.CLOSED)
        if hasattr(self, "ssl_sock") and self.ssl_sock:
            try:
                self.ssl_sock.close()
            except Exception:
                pass
        if hasattr(self, "sock") and self.sock:
            try:
                self.sock.close()
            except Exception:
                pass
        logger.info("Connection closed")
        logger.info("=" * 60)

    async def _connect_websocket(self, uri: str) -> None:
        """Establish WebSocket connection to gateway and exchange messages."""
        self._set_state(ConnectionState.CONNECTING)

        logger.info("Opening WebSocket to %s...", uri)

        ssl_context = ssl.create_default_context()

        self._set_state(ConnectionState.SSL_HANDSHAKE)
        self.ws = await asyncio.wait_for(
            websockets.connect(
                uri,
                ssl=ssl_context,
                max_size=2**23,  # 8 MB
                ping_interval=None,
            ),
            timeout=15.0,
        )

        logger.info("WebSocket connection established!")
        logger.info("  Local addr:  %s", self.ws.local_address)
        logger.info("  Remote addr: %s", self.ws.remote_address)

        self._set_state(ConnectionState.CONNECTED)

        # Send system info request and receive response
        await self._send_system_info_request()
        await self._receive_response()

    async def _close_websocket(self) -> None:
        """Close the WebSocket connection."""
        self._set_state(ConnectionState.CLOSED)
        if self.ws:
            try:
                await self.ws.close()
            except Exception:
                pass
            self.ws = None
        logger.info("Connection closed")
        logger.info("=" * 60)

    async def _send_system_info_request(self) -> None:
        """Send a minimal RequestRithmicSystemInfo message (template_id=16)."""
        self._set_state(ConnectionState.SENDING_MESSAGE)

        # Build a minimal protobuf message for RequestRithmicSystemInfo
        # Template ID 16 is the system info request
        message = self._build_system_info_request()

        logger.info("Sending RequestRithmicSystemInfo (%d bytes)", len(message))
        logger.debug("Raw hex: %s", message.hex())

        await self.ws.send(message)
        self._set_state(ConnectionState.AWAITING_RESPONSE)

    def _build_system_info_request(self) -> bytes:
        """Build RequestRithmicSystemInfo protobuf message.

        Based on Rithmic R Protocol:
        - template_id (field 154467) = 16
        - user_msg (field 132760) = optional string
        """
        parts = []

        def encode_varint(value: int) -> bytes:
            result = []
            while value > 127:
                result.append((value & 0x7F) | 0x80)
                value >>= 7
            result.append(value)
            return bytes(result)

        def encode_varint_field(field_num: int, value: int) -> bytes:
            tag = (field_num << 3) | 0
            return encode_varint(tag) + encode_varint(value)

        def encode_string(field_num: int, value: str) -> bytes:
            encoded = value.encode("utf-8")
            tag = (field_num << 3) | 2
            return encode_varint(tag) + encode_varint(len(encoded)) + encoded

        # template_id = 16 (RequestRithmicSystemInfo)
        parts.append(encode_varint_field(154467, 16))

        # user_msg = "proof_of_life"
        parts.append(encode_string(132760, "proof_of_life"))

        return b"".join(parts)

    async def _receive_response(self) -> None:
        """Receive and log raw response from server."""
        logger.info("Waiting for response (timeout: 10s)...")

        try:
            raw = await asyncio.wait_for(self.ws.recv(), timeout=10.0)
            self._set_state(ConnectionState.RECEIVED_RESPONSE)

            logger.info("Received %d bytes", len(raw))
            logger.info("Raw hex: %s", raw.hex())

            # Try to extract readable strings
            self._try_decode_response(raw)

        except asyncio.TimeoutError:
            logger.warning("Timeout waiting for response")
        except Exception as e:
            logger.error("Error receiving response: %s", e)

    def _try_decode_response(self, data: bytes) -> None:
        """Attempt to extract readable information from response."""
        logger.info("-" * 40)
        logger.info("Attempting to decode response...")

        # Look for ASCII strings
        ascii_parts = []
        current = []
        for b in data:
            if 32 <= b < 127:
                current.append(chr(b))
            else:
                if len(current) >= 4:
                    ascii_parts.append("".join(current))
                current = []
        if len(current) >= 4:
            ascii_parts.append("".join(current))

        if ascii_parts:
            logger.info("Readable strings found:")
            for s in ascii_parts:
                logger.info("  '%s'", s)

        # Check for common error patterns
        data_lower = data.lower()
        error_patterns = [
            b"invalid",
            b"error",
            b"failed",
            b"denied",
            b"unauthorized",
            b"rejected",
            b"bad",
            b"unknown",
            b"not found",
        ]
        for pattern in error_patterns:
            if pattern in data_lower:
                logger.warning("Possible error indicator found: %s", pattern.decode())

    async def _close(self) -> None:
        """Close the WebSocket connection."""
        self._set_state(ConnectionState.CLOSED)
        if self.ws:
            try:
                await self.ws.close()
            except Exception:
                pass
            self.ws = None
        logger.info("Connection closed")
        logger.info("=" * 60)


def main():
    """Entry point."""
    print()
    tester = RithmicProofOfLife()
    asyncio.run(tester.run_async())
    print()


if __name__ == "__main__":
    main()
