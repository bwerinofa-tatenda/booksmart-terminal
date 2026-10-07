/**
 * Every phrase a trader reads that the mockup has no text for, copied from the
 * table "Wording the mockup doesn't have".
 *
 * A function takes clock text its caller has already formatted; `{frame}` text
 * comes from `frameLabel`.
 */

export type BiasFrame = '30m' | '4h';

/** The two frames as the wording table spells them. */
export function frameLabel(frame: BiasFrame): string {
  return frame === '4h' ? '4H' : '30m';
}

/** A stored permission as the page says it. */
export const PERMISSION_HEADS: Readonly<Record<'LONG' | 'SHORT' | 'NONE', string>> = {
  LONG: 'Longs only',
  SHORT: 'Shorts only',
  NONE: 'Stand aside',
};

export function noAnswerYet(frame: BiasFrame): string {
  return `No ${frameLabel(frame)} answer yet.`;
}

export function staleSuffix(closeHm: string): string {
  return ` · no answer yet for the ${closeHm} close`;
}

export function noValidAnswer(closeHm: string, asOfHm: string): string {
  return `No valid answer for the ${closeHm} NY close. The facts below are as of ${asOfHm} NY.`;
}

export function noValidAnswerOnDemand(asOfHm: string): string {
  return `No valid answer on demand. The facts below are as of ${asOfHm} NY.`;
}

export function runDidNotFinish(closeHm: string): string {
  return `The run for the ${closeHm} NY close did not finish. There is no answer for this close.`;
}

export const RUN_ON_DEMAND_DID_NOT_FINISH =
  'The run on demand did not finish. There is no answer from it.';

export type MarketPhase = 'open' | 'break' | 'closed';

export function marketSuffix(phase: MarketPhase | null): string {
  if (phase === 'closed') return ' · market closed';
  if (phase === 'break') return ' · scheduled break';
  return '';
}

export const NO_RUN_IN_FORCE = 'no specialist run in force';
export const NO_READING = 'no reading';
export const NO_FUSED_PANEL = 'no fused panel for this cycle';
export const DASH = '—';

export const NO_CELLS = 'No timeframe cells for this run.';

export const REQUEST_FAILED_SUFFIX = ' · the request did not go through';

export function noStoredAnswer(closeHm: string): string {
  return `No stored answer for the ${closeHm} NY close.`;
}

export const CADENCE_NOT_CHANGED = 'Specialist cadence not changed.';

export const LOADING_ANSWER = 'loading the last answer…';
export const LOADING_CYCLES = 'loading specialist cycles…';
export const LOADING_CYCLES_NOTE = 'hydrating the newest panels';

export const BIAS_QUERY_FAILED = 'bias query failed';
export const SPECIALIST_QUERY_FAILED = 'specialist query failed';

export const OLDER_NOT_LOADED_SUFFIX = ' · older columns not loaded';

export const NO_CYCLES_YET = 'no specialist cycles yet';
