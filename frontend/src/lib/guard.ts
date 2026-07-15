/**
 * Primitive runtime guards for the `unknown`-typed seam (§4.8 r2).
 *
 * Rule: absent / wrong-type → `null` (the phase's "—" null-state). NEVER coerce
 * a null/absent value to 0. Unknown extra keys are ignored (structural typing).
 */

export function isObject(v: unknown): v is Record<string, unknown> {
  return typeof v === 'object' && v !== null && !Array.isArray(v);
}

export function isArray(v: unknown): v is unknown[] {
  return Array.isArray(v);
}

/** Finite number or `null` — non-finite, null, missing, wrong-type all → `null`. */
export function finiteNumber(v: unknown): number | null {
  return typeof v === 'number' && Number.isFinite(v) ? v : null;
}

export function str(v: unknown): string | null {
  return typeof v === 'string' ? v : null;
}

export function bool(v: unknown): boolean | null {
  return typeof v === 'boolean' ? v : null;
}
