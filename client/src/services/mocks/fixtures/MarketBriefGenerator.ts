import type { DataSource } from '../../data-source/DataSource';
import { EventType } from '../../data-source/DataSource';
import type { MarketBrief } from '@/types/events';
import { isDemoMode } from '../demoMode';

// Normal cadence: one brief every 10 minutes. In demo mode we rotate
// through the brief templates every 2 minutes so all four show up
// during a short demonstration.
const SESSION_INTERVAL_MS = 600_000; // 10 minutes
const DEMO_INTERVAL_MS = 120_000;    // 2 minutes

const BRIEF_TEMPLATES = [
  `## Gold Futures (GCM5) — Session Brief

**Bias:** Cautiously bullish. Delta alignment across 15m–1h is net positive. VPIN remains below the warning threshold.

- **Key Support:** 2665–2668 (liquidity stacking observed)
- **Key Resistance:** 2695–2700 (call wall proximity)
- **Hedging Pressure:** Neutral-to-bullish; dealer gamma is slightly short.
- **Program Activity:** No sustained buy/sell programs detected in the last 15 minutes.

> Watch for absorption events near 2700 — repeated failures may signal a fade opportunity.`,

  `## Gold Futures (GCM5) — Session Brief

**Bias:** Bearish tilt. Sell-side delta dominance on 5m and 10m timeframes. VPIN is elevated.

- **Key Support:** 2660 (put wall strike)
- **Key Resistance:** 2690 (contested zone with high liquidity pulling)
- **Hedging Pressure:** Bearish; regime_intensity rising.
- **Program Activity:** Sell program detected (confidence 72%).

> Risk of accelerated downside if 2660 support breaks. Monitor absorption for signs of institutional defense.`,

  `## Gold Futures (GCM5) — Session Brief

**Bias:** Neutral / Range-bound. Mixed delta signals across timeframes. Calendar risk ahead.

- **Key Support:** 2670 (persistent bid stacking)
- **Key Resistance:** 2692 (offer stacking + spoof activity flagged)
- **Hedging Pressure:** Neutral. Balanced gamma exposure.
- **Program Activity:** Brief buy program (48s) absorbed at resistance.

> FOMC minutes release pending — expect reduced liquidity and wider spreads. Tighten risk parameters.`,

  `## Gold Futures (GCM5) — Session Brief

**Bias:** Strongly bullish. Multi-timeframe delta aligned bullish. Gamma squeeze conditions forming.

- **Key Support:** 2680 (defended 3x in last hour)
- **Key Resistance:** 2710 (call wall magnet)
- **Hedging Pressure:** Bullish; dealers net-short gamma — amplified moves expected.
- **Program Activity:** Sustained buy program (2m 15s, confidence 88%).

> Breakout above 2700 could trigger accelerated move toward 2710 call wall. Trail stops.`,
];

export class MarketBriefGenerator {
  private ds: DataSource;
  private interval: ReturnType<typeof setInterval> | null = null;
  private briefIndex = 0;

  constructor(ds: DataSource) {
    this.ds = ds;
  }

  start(): void {
    if (this.interval) return;
    // Emit first brief immediately
    this.emit();
    const interval = isDemoMode() ? DEMO_INTERVAL_MS : SESSION_INTERVAL_MS;
    this.interval = setInterval(() => this.emit(), interval);
  }

  stop(): void {
    if (this.interval) {
      clearInterval(this.interval);
      this.interval = null;
    }
  }

  private emit(): void {
    const content = BRIEF_TEMPLATES[this.briefIndex % BRIEF_TEMPLATES.length];
    this.briefIndex++;

    const event: MarketBrief = {
      content,
      timestamp: new Date().toISOString(),
    };

    this.ds.publish(EventType.MARKET_BRIEF, event);
  }
}
