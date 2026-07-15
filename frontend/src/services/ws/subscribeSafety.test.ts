import { afterEach, describe, expect, it, vi } from 'vitest';
import { RpcDisconnectedError, RpcServerError, RpcTimeoutError } from './rpc';
import { tolerateTopicError } from './subscribeSafety';

describe('tolerateTopicError', () => {
  afterEach(() => vi.restoreAllMocks());

  it('swallows an unknown-topic subscribe server error (all-topics fallback)', () => {
    const warn = vi.spyOn(console, 'warn').mockImplementation(() => undefined);
    tolerateTopicError(new RpcServerError('subscribe', 'r1', 'unknown topic: KILLZONE_UPDATE', null));
    expect(warn).not.toHaveBeenCalled();
  });

  it('swallows a transient disconnect (re-issued on reconnect)', () => {
    const warn = vi.spyOn(console, 'warn').mockImplementation(() => undefined);
    tolerateTopicError(new RpcDisconnectedError('subscribe', 'r2'));
    expect(warn).not.toHaveBeenCalled();
  });

  it('surfaces an unexpected error (e.g. timeout, or a non-subscribe server error)', () => {
    const warn = vi.spyOn(console, 'warn').mockImplementation(() => undefined);
    tolerateTopicError(new RpcTimeoutError('subscribe', 'r3'));
    tolerateTopicError(new RpcServerError('get_history', 'r4', 'bad domain', null));
    tolerateTopicError(new Error('boom'));
    expect(warn).toHaveBeenCalledTimes(3);
  });
});
