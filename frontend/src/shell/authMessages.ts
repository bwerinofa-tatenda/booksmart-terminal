import { LoginError } from '../services/auth/login';

/**
 * Plan §5 P2 auth-error map (STATIC — `rate_limited` shows NO countdown; the
 * built P1 reply carries no retry-after field).
 */
export function messageFor(err: unknown): string {
  if (err instanceof LoginError) {
    switch (err.code) {
      case 'invalid_passphrase':
        return 'Incorrect passphrase.';
      case 'rate_limited':
        return 'Too many attempts. Wait before retrying.';
      case 'connection':
        return 'Could not reach the server. Check your connection.';
    }
  }
  return 'Login failed. Please try again.';
}
