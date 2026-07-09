import type {
  MarketBrief,
  SignalModel,
  SignalSessionSummary,
  SignalSummary,
  TradeEvent,
} from "@/types/events";
import {
  BASE_SIGMA,
  YEAR_SECONDS,
  TICK_SIZE,
  randn,
  roundToTick,
  type TradeEventGenerator,
} from "./TradeEventGenerator";

/**
 * Synthetic PAST data so mock mode shows full offline scroll-back.
 *
 * Mirrors the backend's `get_bars` / `get_large_trades` wire shapes. Walks a GBM
 * BACKWARD from the live mock price (`TradeEventGenerator.currentPrice`) so the
 * newest synthetic bar's close equals the current price — the history → live
 * join is seamless and monotonic. Large-trade `trade_id`s use a distinct
 * `mock-hist-*` namespace so they never collide with the live `mock-*` ids the
 * tracker dedups against.
 */

/** One minute bar in the `get_bars` reply shape (UTC unix seconds, ascending). */
export interface SyntheticBar {
  time: number;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export class SyntheticHistoryGenerator {
  private tradeGen: TradeEventGenerator;

  constructor(tradeGen: TradeEventGenerator) {
    this.tradeGen = tradeGen;
  }

  /**
   * `limit` minute bars ending at the current minute, ascending by time. The
   * last bar's close == the live mock price so live ticks extend it cleanly.
   */
  bars(limit = 1500): SyntheticBar[] {
    const nowMin = Math.floor(Date.now() / 60000) * 60; // unix sec, minute floor
    let price = this.tradeGen.currentPrice;
    const out: SyntheticBar[] = [];
    const dtYear = 60 / YEAR_SECONDS;
    const sqrtDt = Math.sqrt(dtYear);
    for (let i = 0; i < limit; i++) {
      const epoch = nowMin - i * 60; // newest first; reversed at the end
      const close = roundToTick(price);
      // Small intra-minute spread for O/H/L around the close.
      const open = roundToTick(close + randn() * TICK_SIZE * 2);
      const high = roundToTick(Math.max(open, close) + Math.abs(randn()) * TICK_SIZE);
      const low = roundToTick(Math.min(open, close) - Math.abs(randn()) * TICK_SIZE);
      out.push({
        time: epoch,
        open,
        high,
        low,
        close,
        volume: 50 + Math.floor(Math.random() * 400),
      });
      // Step the GBM backward one minute.
      price = roundToTick(price - price * BASE_SIGMA * sqrtDt * randn());
      if (price <= 0) price = TICK_SIZE;
    }
    return out.reverse(); // ascending, matches the backend
  }

  /**
   * `limit` large-trade alerts walking into the past from now. Newest-first;
   * all volumes are >= `threshold`. The tracker re-sorts and re-filters anyway.
   */
  largeTrades(limit = 50, threshold = 20): TradeEvent[] {
    const out: TradeEvent[] = [];
    let t = Date.now();
    let price = this.tradeGen.currentPrice;
    const dtYear = 60 / YEAR_SECONDS;
    const sqrtDt = Math.sqrt(dtYear);
    const floor = Math.max(threshold, 20);
    for (let i = 0; i < limit; i++) {
      t -= (30 + Math.random() * 60) * 1000; // 30–90s apart, into the past
      const vol = floor + Math.floor(Math.random() * 131); // floor .. floor+130
      out.push({
        instrument: "GCM5",
        exchange_timestamp: new Date(t).toISOString(),
        price: roundToTick(price),
        volume: vol,
        side: Math.random() < 0.5 ? "BUY" : "SELL",
        trade_id: `mock-hist-${i}`,
      });
      price = roundToTick(price - price * BASE_SIGMA * sqrtDt * randn());
      if (price <= 0) price = TICK_SIZE;
    }
    return out; // newest-first
  }

  // ── Briefs + signals history (so Briefs/Signal Labs populate offline) ───
  // The real backend serves these via list_briefs / list_signal_sessions /
  // list_signals / get_signal; mock mode mirrors them with a small, internally
  // consistent backlog (session -> codes -> full record).

  private _signals: SignalModel[] | null = null;
  private _sessions: SignalSessionSummary[] = [];
  private _bySession = new Map<string, SignalModel[]>();
  private _byCode = new Map<string, SignalModel>();

  /** `limit` synthetic market briefs, newest-first. */
  briefs(limit = 30): MarketBrief[] {
    const out: MarketBrief[] = [];
    const now = Date.now();
    const kzs = ["NY1", "LON1", "ASIA1"];
    const n = Math.min(limit, 8);
    for (let i = 0; i < n; i++) {
      const ts = new Date(now - i * 3.5 * 3600_000);
      out.push({
        briefId: 1000 - i,
        timestamp: ts.toISOString(),
        killzone: kzs[i % kzs.length],
        content: this.briefContent(kzs[i % kzs.length], i),
      });
    }
    return out; // newest-first
  }

  /** Session rows for `list_signal_sessions`, newest-first. */
  signalSessions(limit = 30): SignalSessionSummary[] {
    this.buildSignals();
    return this._sessions.slice(0, limit);
  }

  /** Signal summaries for one session (`list_signals`). */
  signalSummaries(session: string, limit = 100): SignalSummary[] {
    this.buildSignals();
    const group = this._bySession.get(session) ?? [];
    return group.slice(0, limit).map((s) => ({
      signal_id: s.signal_id,
      signal_code: s.signal_id,
      signal_type: s.signal_type,
      status: s.status,
      killzone: s.killzone,
      confidence: s.confidence ?? null,
      timestamp: s.timestamp,
    }));
  }

  /** Full record for `get_signal` (code === signal_id here). */
  signal(code: string): SignalModel | null {
    this.buildSignals();
    return this._byCode.get(code) ?? null;
  }

  private briefContent(kz: string, i: number): string {
    const bias = i % 2 === 0 ? "Bullish" : "Bearish";
    const px = this.tradeGen.currentPrice;
    return [
      `## Market Context`,
      `GC in the ${kz} session; ${bias.toLowerCase()} intraday structure reacting to the prior value area.`,
      ``,
      `## Bias`,
      `${bias} while ${bias === "Bullish" ? "above" : "below"} the developing POC.`,
      ``,
      `## Key Levels`,
      `- Resistance: ${roundToTick(px + 6)}`,
      `- Support: ${roundToTick(px - 6)}`,
      ``,
      `## Confidence`,
      `${60 + ((i * 7) % 30)}%`,
      ``,
      `## Plan`,
      `Fade extremes into value; stand aside on acceptance outside range.`,
    ].join("\n");
  }

  private buildSignals(): void {
    if (this._signals) return;
    const defs = [
      { dayAgo: 0, abbr: "NY", killzone: "NY1", n: 2, dir: "LONG" as const },
      { dayAgo: 1, abbr: "LON", killzone: "LON1", n: 2, dir: "SHORT" as const },
      { dayAgo: 2, abbr: "AS", killzone: "ASIA1", n: 1, dir: "LONG" as const },
    ];
    const now = Date.now();
    const px = this.tradeGen.currentPrice;
    const all: SignalModel[] = [];
    for (const d of defs) {
      const day = new Date(now - d.dayAgo * 86400_000);
      const session = this.ddmmyy(day) + d.abbr;
      const group: SignalModel[] = [];
      for (let s = 1; s <= d.n; s++) {
        const code = `${session}${s}`;
        const long = d.dir === "LONG";
        const entry = roundToTick(px + (long ? -3 : 3));
        const sig: SignalModel = {
          signal_id: code,
          instrument: "GCM5",
          signal_type: d.dir,
          confidence: s === 1 ? "HIGH" : "MEDIUM",
          timestamp: new Date(day.getTime() - s * 1800_000).toISOString(),
          entry_price: entry,
          targets: [
            { label: "T1", price: roundToTick(entry + (long ? 5 : -5)), hit: false },
            { label: "T2", price: roundToTick(entry + (long ? 10 : -10)), hit: false },
          ],
          stop_loss: roundToTick(entry + (long ? -4 : 4)),
          status: s === 1 ? "ACTIVE" : "WAITING",
          bias_reasoning: `${long ? "Long" : "Short"} ${d.killzone}: flow and structure aligned at the level.`,
          killzone: d.killzone,
          ai_provider: "mock",
          ai_model: "mock-signal-v1",
        };
        group.push(sig);
        this._byCode.set(code, sig);
      }
      this._bySession.set(session, group);
      this._sessions.push({
        session,
        killzone: d.killzone,
        count: d.n,
        latest: group[0].timestamp,
      });
      all.push(...group);
    }
    this._sessions.sort((a, b) => (b.latest ?? "").localeCompare(a.latest ?? ""));
    this._signals = all;
  }

  private ddmmyy(d: Date): string {
    const dd = String(d.getUTCDate()).padStart(2, "0");
    const mm = String(d.getUTCMonth() + 1).padStart(2, "0");
    const yy = String(d.getUTCFullYear() % 100).padStart(2, "0");
    return `${dd}${mm}${yy}`;
  }
}
