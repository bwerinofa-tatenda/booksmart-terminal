import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { useAuthStore } from '../../store/auth';
import { clearSession, currentValidToken, isSessionValid, saveSession } from './session';

beforeEach(() => useAuthStore.setState({ token: null, expiresAt: null }));
afterEach(() => useAuthStore.setState({ token: null, expiresAt: null }));

describe('session policy', () => {
  it('saveSession stores token + expiresAt (ttl seconds → ms)', () => {
    const before = Date.now();
    saveSession('tok', 3600);
    const { token, expiresAt } = useAuthStore.getState();
    expect(token).toBe('tok');
    expect(expiresAt).toBeGreaterThanOrEqual(before + 3600 * 1000);
  });

  it('currentValidToken returns the token while unexpired', () => {
    saveSession('tok', 3600);
    expect(currentValidToken()).toBe('tok');
    expect(isSessionValid()).toBe(true);
  });

  it('deletes an expired session before returning null', () => {
    useAuthStore.setState({ token: 'tok', expiresAt: Date.now() - 1000 });
    expect(currentValidToken()).toBeNull();
    expect(useAuthStore.getState().token).toBeNull(); // cleared
  });

  it('treats a malformed (missing expiresAt) session as invalid and clears it', () => {
    useAuthStore.setState({ token: 'tok', expiresAt: null });
    expect(currentValidToken()).toBeNull();
    expect(useAuthStore.getState().token).toBeNull();
  });

  it('clearSession drops the token', () => {
    saveSession('tok', 3600);
    clearSession();
    expect(useAuthStore.getState().token).toBeNull();
  });
});
