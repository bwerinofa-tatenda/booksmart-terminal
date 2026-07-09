import { useCallback, useState } from "react";
import { useStore } from "@/store";
import { login, LoginError } from "@/services/data-source/login";

const WS_URL =
  (import.meta.env.VITE_WS_URL as string | undefined) ?? "ws://localhost:8765";

function errorMessage(err: unknown): string {
  if (err instanceof LoginError) {
    switch (err.code) {
      case "invalid_passphrase":
        return "Incorrect passphrase.";
      case "rate_limited":
        return "Too many attempts. Please wait and try again.";
      case "connection":
        return "Could not reach the server. Check your connection.";
      default:
        return "Login failed. Please try again.";
    }
  }
  return "Login failed. Please try again.";
}

export default function LoginScreen() {
  const authStatus = useStore((s) => s.authStatus);
  const startAuthing = useStore((s) => s.startAuthing);
  const loginSuccess = useStore((s) => s.loginSuccess);
  const loginFailed = useStore((s) => s.loginFailed);

  const [passphrase, setPassphrase] = useState("");
  const [error, setError] = useState<string | null>(null);

  const busy = authStatus === "authing";

  const onSubmit = useCallback(
    async (e: React.FormEvent) => {
      e.preventDefault();
      if (busy || passphrase.length === 0) return;
      setError(null);
      startAuthing();
      try {
        // The passphrase is used transiently here and never persisted.
        const { token } = await login(WS_URL, passphrase);
        setPassphrase("");
        loginSuccess(token);
      } catch (err) {
        loginFailed();
        setError(errorMessage(err));
      }
    },
    [busy, passphrase, startAuthing, loginSuccess, loginFailed],
  );

  return (
    <div className="login-screen">
      <form className="login-card" onSubmit={onSubmit}>
        <h1 className="login-title">BookSmart</h1>
        <p className="login-subtitle">Enter your passphrase to continue.</p>

        <input
          type="password"
          className="login-input"
          placeholder="Passphrase"
          value={passphrase}
          autoFocus
          autoComplete="current-password"
          disabled={busy}
          onChange={(e) => setPassphrase(e.target.value)}
        />

        {error && (
          <div className="login-error" role="alert">
            {error}
          </div>
        )}

        <button
          type="submit"
          className="login-submit"
          disabled={busy || passphrase.length === 0}
        >
          {busy ? "Signing in…" : "Sign in"}
        </button>
      </form>
    </div>
  );
}
