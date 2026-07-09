import type { StateCreator } from "zustand";

// ---------------------------------------------------------------------------
// Auth slice — single-user session login.
//
// The session token lives in-memory AND in `sessionStorage` (NOT localStorage:
// it must not survive a closed tab and must not leak across browser sessions).
// The passphrase is NEVER persisted anywhere — it is used only transiently by
// the LoginScreen's one-shot login call.
// ---------------------------------------------------------------------------

const TOKEN_KEY = "booksmart:session-token";

export type AuthStatus = "anon" | "authing" | "authed";

function loadToken(): string | null {
  try {
    return sessionStorage.getItem(TOKEN_KEY);
  } catch {
    return null;
  }
}

export interface AuthSlice {
  sessionToken: string | null;
  authStatus: AuthStatus;
  /** Mark a login attempt as in-flight (LoginScreen calls this before the WS login). */
  startAuthing: () => void;
  /** Store a server-issued session token + flip to authed. */
  loginSuccess: (token: string) => void;
  /** Return to anon (e.g. a failed login attempt) without clearing a prior token. */
  loginFailed: () => void;
  /** Clear the session token + return to anon (logout or token expiry). */
  logout: () => void;
}

export const createAuthSlice: StateCreator<AuthSlice, [], [], AuthSlice> = (
  set,
) => {
  const existing = loadToken();
  return {
    sessionToken: existing,
    authStatus: existing ? "authed" : "anon",

    startAuthing: () => set({ authStatus: "authing" }),

    loginSuccess: (token) => {
      try {
        sessionStorage.setItem(TOKEN_KEY, token);
      } catch {
        // sessionStorage unavailable (private mode / quota) — keep in memory.
      }
      set({ sessionToken: token, authStatus: "authed" });
    },

    loginFailed: () => set({ authStatus: "anon" }),

    logout: () => {
      try {
        sessionStorage.removeItem(TOKEN_KEY);
      } catch {
        // ignore
      }
      set({ sessionToken: null, authStatus: "anon" });
    },
  };
};
