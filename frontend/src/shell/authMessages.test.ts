import { describe, expect, it } from 'vitest';
import { LoginError } from '../services/auth/login';
import { messageFor } from './authMessages';

describe('messageFor — plan §5 P2 auth-error map (STATIC)', () => {
  it('maps each server code verbatim', () => {
    expect(messageFor(new LoginError('x', 'invalid_passphrase'))).toBe('Incorrect passphrase.');
    expect(messageFor(new LoginError('x', 'rate_limited'))).toBe('Too many attempts. Wait before retrying.');
    expect(messageFor(new LoginError('x', 'connection'))).toBe(
      'Could not reach the server. Check your connection.',
    );
    expect(messageFor(new LoginError('x', 'unknown'))).toBe('Login failed. Please try again.');
  });

  it('falls back for a non-LoginError', () => {
    expect(messageFor(new Error('boom'))).toBe('Login failed. Please try again.');
    expect(messageFor('nope')).toBe('Login failed. Please try again.');
  });
});
