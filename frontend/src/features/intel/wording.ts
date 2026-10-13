/**
 * Every phrase a trader reads that the mockup has no text for, copied from the
 * table "Wording the mockup doesn't have".
 *
 * A function takes clock text its caller has already formatted; `{frame}` text
 * comes from `frameLabel`.
 */

export type BiasFrame = '30m' | '4h' | 'session' | 'day';

/** The four sessions of a trading day, as the card names them. */
export type SessionName = 'Sydney' | 'Asia' | 'London' | 'New York';

/** A frame as the switch and the card's head spell it. */
export function frameLabel(frame: BiasFrame): string {
  if (frame === 'session') return 'Session';
  if (frame === 'day') return 'Day';
  return frame === '4h' ? '4H' : '30m';
}

/** A frame inside a sentence, where the session and the day are common words. */
export function frameWord(frame: BiasFrame): string {
  return frame === 'session' || frame === 'day' ? frame : frameLabel(frame);
}

export function sessionTitle(name: SessionName): string {
  return `${name} session`;
}

export function atSessionOpen(name: SessionName): string {
  return `at the ${name} open`;
}

export function ranAtSessionOpen(name: SessionName): string {
  return `Run at the ${name} open`;
}

export function staleSessionSuffix(name: SessionName): string {
  return ` · no answer yet for the ${name} open`;
}

export function noValidAnswerAtOpen(name: SessionName, asOfHm: string): string {
  return `No valid answer at the ${name} open. The facts below are as of ${asOfHm} SAST.`;
}

export function runAtOpenDidNotFinish(name: SessionName): string {
  return `The run at the ${name} open did not finish. There is no answer for this session.`;
}

export function noStoredSessionAnswer(name: SessionName): string {
  return `No stored answer for the ${name} open.`;
}

export const NO_STORED_DAY_ANSWER = 'No stored day answer for this trading day.';

/** A stored permission as the page says it. */
export const PERMISSION_HEADS: Readonly<Record<'LONG' | 'SHORT' | 'NONE', string>> = {
  LONG: 'Longs only',
  SHORT: 'Shorts only',
  NONE: 'Stand aside',
};

export function noAnswerYet(frame: BiasFrame): string {
  return `No ${frameWord(frame)} answer yet.`;
}

export function staleSuffix(closeHm: string): string {
  return ` · no answer yet for the ${closeHm} close`;
}

export function noValidAnswer(closeHm: string, asOfHm: string): string {
  return `No valid answer for the ${closeHm} SAST close. The facts below are as of ${asOfHm} SAST.`;
}

export function noValidAnswerOnDemand(asOfHm: string): string {
  return `No valid answer on demand. The facts below are as of ${asOfHm} SAST.`;
}

export function runDidNotFinish(closeHm: string): string {
  return `The run for the ${closeHm} SAST close did not finish. There is no answer for this close.`;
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
  return `No stored answer for the ${closeHm} SAST close.`;
}

export const CADENCE_NOT_CHANGED = 'Specialist cadence not changed.';

export const LOADING_ANSWER = 'loading the last answer…';
export const LOADING_CYCLES = 'loading specialist cycles…';
export const LOADING_CYCLES_NOTE = 'hydrating the newest panels';

export const BIAS_QUERY_FAILED = 'bias query failed';
export const SPECIALIST_QUERY_FAILED = 'specialist query failed';

export const OLDER_NOT_LOADED_SUFFIX = ' · older columns not loaded';

export const NO_CYCLES_YET = 'no specialist cycles yet';
