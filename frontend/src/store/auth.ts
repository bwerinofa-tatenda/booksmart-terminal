import { create } from 'zustand';
import { createJSONStorage, persist } from 'zustand/middleware';

/**
 * Session token slice (D16). Persisted to `sessionStorage` (NOT localStorage) via
 * `persist` middleware — zero hand-rolled storage. Only `{token, expiresAt}` is
 * stored; the passphrase is NEVER persisted. Expiry/malformed handling lives in
 * `services/auth/session.ts` (deleted before connect).
 */
export interface AuthState {
  token: string | null;
  /** epoch ms; `Date.now() + ttl*1000` at login. */
  expiresAt: number | null;
  setSession: (token: string, expiresAt: number) => void;
  clear: () => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      token: null,
      expiresAt: null,
      setSession: (token, expiresAt) => set({ token, expiresAt }),
      clear: () => set({ token: null, expiresAt: null }),
    }),
    {
      name: 'booksmart.auth.v1',
      storage: createJSONStorage(() => sessionStorage),
      partialize: (s) => ({ token: s.token, expiresAt: s.expiresAt }),
    },
  ),
);
