import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import {
  WIRE_PROTOCOL_AUTH_PREFIX,
  WIRE_SUBPROTOCOLS,
  type WorkerCommand,
  type WorkerMessage,
} from "./wsWorkerProtocol";

// ---------------------------------------------------------------------------
// Drive the real worker module with a fake `WebSocket` + a fake worker global.
// The module registers a `message` listener on `self` and posts back via
// `self.postMessage`; we capture both so we can feed commands and assert the
// status/unauthorized messages it emits.
// ---------------------------------------------------------------------------

class FakeWebSocket {
  static instances: FakeWebSocket[] = [];
  static OPEN = 1;
  static CONNECTING = 0;

  url: string;
  protocols?: string | string[];
  binaryType = "blob";
  readyState = FakeWebSocket.CONNECTING;

  onopen: (() => void) | null = null;
  onclose: (() => void) | null = null;
  onerror: (() => void) | null = null;
  onmessage: ((evt: MessageEvent) => void) | null = null;

  constructor(url: string, protocols?: string | string[]) {
    this.url = url;
    this.protocols = protocols;
    FakeWebSocket.instances.push(this);
  }

  open(): void {
    this.readyState = FakeWebSocket.OPEN;
    this.onopen?.();
  }

  fireClose(): void {
    this.readyState = 3;
    this.onclose?.();
  }

  close(): void {
    this.readyState = 3;
  }

  send(): void {}
}

let postMessages: WorkerMessage[] = [];
let messageHandler: ((evt: MessageEvent) => void) | null = null;

function dispatch(cmd: WorkerCommand): void {
  messageHandler?.({ data: cmd } as MessageEvent);
}

beforeEach(async () => {
  vi.useFakeTimers();
  postMessages = [];
  messageHandler = null;
  FakeWebSocket.instances = [];

  const fakeSelf = {
    postMessage: (msg: WorkerMessage) => postMessages.push(msg),
    addEventListener: (_type: string, handler: (evt: MessageEvent) => void) => {
      messageHandler = handler;
    },
  };
  vi.stubGlobal("self", fakeSelf);
  vi.stubGlobal("WebSocket", FakeWebSocket as unknown as typeof WebSocket);

  vi.resetModules();
  await import("./ws.worker");
});

afterEach(() => {
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

function lastWs(): FakeWebSocket {
  return FakeWebSocket.instances[FakeWebSocket.instances.length - 1];
}

describe("ws.worker auth + reconnect", () => {
  it("carries the session token in a fresh per-connection subprotocol array", () => {
    dispatch({ cmd: "connect", url: "ws://test", token: "tok-9" });
    const ws = lastWs();
    expect(ws.protocols).toEqual([
      ...WIRE_SUBPROTOCOLS,
      `${WIRE_PROTOCOL_AUTH_PREFIX}tok-9`,
    ]);
    // Shared constant untouched.
    expect(
      WIRE_SUBPROTOCOLS.some((p) => p.startsWith(WIRE_PROTOCOL_AUTH_PREFIX)),
    ).toBe(false);
  });

  it("emits unauthorized and does NOT reconnect on close-before-open", () => {
    dispatch({ cmd: "connect", url: "ws://test", token: "tok-9" });
    const ws = lastWs();
    // Close before ever opening = rejected upgrade.
    ws.fireClose();

    expect(postMessages.some((m) => m.type === "unauthorized")).toBe(true);

    const countBefore = FakeWebSocket.instances.length;
    vi.advanceTimersByTime(60_000);
    // No reconnect socket was created.
    expect(FakeWebSocket.instances.length).toBe(countBefore);
  });

  it("reconnects on a transient drop after the socket has opened", () => {
    dispatch({ cmd: "connect", url: "ws://test", token: "tok-9" });
    const ws = lastWs();
    ws.open();
    expect(
      postMessages.some((m) => m.type === "status" && m.status === "connected"),
    ).toBe(true);

    const countBefore = FakeWebSocket.instances.length;
    ws.fireClose();
    // No unauthorized for a post-open drop.
    expect(postMessages.some((m) => m.type === "unauthorized")).toBe(false);

    vi.advanceTimersByTime(60_000);
    // A reconnect socket was created.
    expect(FakeWebSocket.instances.length).toBeGreaterThan(countBefore);
  });
});
