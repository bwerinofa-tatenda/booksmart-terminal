/** Step 3.3a stub. Deliberately wrong: the red state belongs in git history. */

export const TEX_ROWS = 2048;
export const COLUMN_ROWS = 1024;
export const DRIFT_BUDGET = TEX_ROWS - COLUMN_ROWS;

export function needsReDerive(baseTick: number, viewportBaseTick: number): boolean {
  const offset = baseTick - viewportBaseTick;
  return !(offset < 0 || offset > DRIFT_BUDGET);
}

export function viewportBaseFor(baseTick: number): number {
  return baseTick;
}
