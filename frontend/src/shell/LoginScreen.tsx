import { useEffect, useRef, useState } from 'react';
import { PRODUCTS } from '../products/registry';
import { login } from '../services/auth/login';
import { saveSession } from '../services/auth/session';
import { resolveWsUrl } from '../services/ws/ConnectionManager';
import { messageFor } from './authMessages';
import './LoginScreen.css';

/**
 * Passphrase gate (D16). The mockup has NO login view, so geometry follows the
 * plan/GPT reference: full-viewport `--bg0`, centered 360px `--bg1` panel. The
 * passphrase lives only in component state and is NEVER stored.
 */
export function LoginScreen() {
  const [passphrase, setPassphrase] = useState('');
  const [error, setError] = useState('');
  const [pending, setPending] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (pending || passphrase.length === 0) return;
    setPending(true);
    setError('');
    try {
      const url = resolveWsUrl(PRODUCTS[0]); // gc — server ignores the path
      const { token, ttl } = await login(url, passphrase);
      saveSession(token, ttl);
      // AuthGate re-renders on the auth-store update and mounts the shell.
    } catch (err) {
      setError(messageFor(err));
      setPending(false);
    }
  };

  return (
    <div className="login-screen">
      <form className="login-panel" onSubmit={submit}>
        <div className="login-brand">
          <div className="bx" />
          <span>
            BOOKSMART <em>TERMINAL</em>
          </span>
        </div>
        <div className="login-label">SESSION AUTHENTICATION</div>
        <input
          ref={inputRef}
          className="login-input mono"
          type="password"
          value={passphrase}
          onChange={(e) => setPassphrase(e.target.value)}
          disabled={pending}
          autoComplete="current-password"
          aria-label="Passphrase"
          placeholder="Passphrase"
        />
        <button className="login-submit" type="submit" disabled={pending || passphrase.length === 0}>
          {pending ? 'AUTHENTICATING…' : 'AUTHENTICATE'}
        </button>
        {error !== '' && (
          <div className="login-error" role="alert">
            {error}
          </div>
        )}
      </form>
    </div>
  );
}
