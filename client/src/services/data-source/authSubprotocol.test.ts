import { describe, expect, it } from "vitest";
import {
  buildConnectionSubprotocols,
  WIRE_PROTOCOL_AUTH_PREFIX,
  WIRE_SUBPROTOCOLS,
} from "./wsWorkerProtocol";

describe("buildConnectionSubprotocols", () => {
  it("appends the session token as booksmart-auth.<token>", () => {
    const arr = buildConnectionSubprotocols("tok-123");
    expect(arr).toEqual([
      ...WIRE_SUBPROTOCOLS,
      `${WIRE_PROTOCOL_AUTH_PREFIX}tok-123`,
    ]);
  });

  it("returns wire subprotocols unchanged when no token (login socket)", () => {
    expect(buildConnectionSubprotocols()).toEqual([...WIRE_SUBPROTOCOLS]);
  });

  it("NEVER mutates the shared WIRE_SUBPROTOCOLS constant", () => {
    const before = [...WIRE_SUBPROTOCOLS];
    const a = buildConnectionSubprotocols("t1");
    const b = buildConnectionSubprotocols("t2");
    // Each call returns a fresh array.
    expect(a).not.toBe(b);
    expect(a).not.toBe(WIRE_SUBPROTOCOLS);
    // The shared constant is untouched and has no auth entry.
    expect(WIRE_SUBPROTOCOLS).toEqual(before);
    expect(
      WIRE_SUBPROTOCOLS.some((p) => p.startsWith(WIRE_PROTOCOL_AUTH_PREFIX)),
    ).toBe(false);
  });
});
