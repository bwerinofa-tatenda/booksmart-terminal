import { useEffect, type ReactNode } from 'react';
import { useAuthStore } from '../store/auth';
import { currentValidToken } from '../services/auth/session';
import { LoginScreen } from './LoginScreen';

/**
 * Auth gate (D16). `VITE_USE_MOCK=true` bypasses login entirely. Otherwise the
 * shell renders only with a present, unexpired session token; a rejected upgrade
 * (worker `unauthorized` → `clearSession`) or logout drops the token and routes
 * back to the LoginScreen.
 */
export function AuthGate({ children }: { children: ReactNode }) {
  const mock = import.meta.env.VITE_USE_MOCK === 'true';
  const token = useAuthStore((s) => s.token);

  // Delete expired/malformed storage before it can reach a connect (the expiry
  // comparison uses Date.now(), so it lives in an effect — never in render). If
  // it clears the token, the store update re-renders straight to LoginScreen.
  useEffect(() => {
    if (!mock) currentValidToken();
  }, [mock]);

  const authed = mock || (typeof token === 'string' && token.length > 0);
  if (!authed) return <LoginScreen />;
  return children;
}
