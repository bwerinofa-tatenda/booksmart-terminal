export const EventType = {
  TRADE: 'TRADE',
  DELTA: 'DELTA',
  SVI: 'SVI',
  SVI_ALERT: 'SVI_ALERT',
  ABSORPTION: 'ABSORPTION',
  SWEEP: 'SWEEP',
  LIQUIDITY_MARKER: 'LIQUIDITY_MARKER',
  LIQUIDITY_KEY_LEVEL: 'LIQUIDITY_KEY_LEVEL',
  ECONOMIC_CALENDAR: 'ECONOMIC_CALENDAR',
  HEDGING_PRESSURE: 'HEDGING_PRESSURE',
  PROGRAM_DETECTION: 'PROGRAM_DETECTION',
  SIGNAL_CREATED: 'SIGNAL_CREATED',
  SIGNAL_UPDATED: 'SIGNAL_UPDATED',
  MARKET_BRIEF: 'MARKET_BRIEF',
  KILLZONE_ACTIVATED: 'KILLZONE_ACTIVATED',
  KILLZONE_DEACTIVATED: 'KILLZONE_DEACTIVATED',
  PRICE_TICK: 'PRICE_TICK',
  MARKET_HOLIDAY: 'MARKET_HOLIDAY',
  UOA: 'UOA',
  UOA_STATUS: 'UOA_STATUS',
  OPTIONS_STATUS: 'OPTIONS_STATUS',
  DEPTH_SNAPSHOT: 'DEPTH_SNAPSHOT',
  REPLY: 'REPLY',
} as const;

export type EventType = (typeof EventType)[keyof typeof EventType];

export interface DataSource {
  subscribe<T>(eventType: EventType, callback: (e: T) => void): () => void;
  publish(eventType: EventType, event: unknown): void;
  request<T = unknown>(
    action: string,
    params?: Record<string, unknown>,
  ): Promise<T>;
}
