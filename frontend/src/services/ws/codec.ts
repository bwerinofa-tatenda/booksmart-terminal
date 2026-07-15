/**
 * Pure frame decoder — JSON (text) or MessagePack (binary). Exposed standalone so
 * vitest can exercise it without spawning a Worker (§2.6 port of the v1
 * `wsWorkerProtocol.decodeFrame`).
 *
 * The caller narrows on the returned object's `eventType` to drive dispatch.
 */

import { decode as msgpackDecode } from '@msgpack/msgpack';

export function decodeFrame(data: string | ArrayBuffer | Uint8Array): Record<string, unknown> {
  if (typeof data === 'string') {
    return JSON.parse(data) as Record<string, unknown>;
  }
  const view = data instanceof Uint8Array ? data : new Uint8Array(data);
  return msgpackDecode(view) as Record<string, unknown>;
}
