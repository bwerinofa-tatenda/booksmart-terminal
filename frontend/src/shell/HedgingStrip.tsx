import { useEffect, useState } from 'react';
import { Badge } from '../components/Badge';
import { useDataSource } from '../app/dataSourceContext';
import { finiteNumber } from '../lib/guard';
import { fmtPrice } from '../products/format';
import { useProduct, useProductFacts } from '../products/productContext';
import { parseLadderBuckets } from '../types/guards';
import type { LadderBuckets } from '../types/events';

/** Mockup DTE options → contract bucket keys (wk→weekly, mo→monthly). */
const DTE_TO_BUCKET = {
  all: 'all',
  '0dte': '0dte',
  '1dte': '1dte',
  wk: 'weekly',
  mo: 'monthly',
} as const;
type Dte = keyof typeof DTE_TO_BUCKET;

const EMDASH = '—';
const MINUS = '−';
const STALE_AGE_S = 15 * 60;

function dirVariant(dir: string): 'bull' | 'bear' | 'neut' {
  if (dir.includes('BULL')) return 'bull';
  if (dir.includes('BEAR')) return 'bear';
  return 'neut';
}

function ageLabel(ageS: number): string {
  return ageS < 60 ? `${ageS}s` : `${Math.floor(ageS / 60)}m`;
}

/**
 * Hedging-pressure strip (§1 D6 / §5 P3 pin). DTE dropdown selects an
 * `OPTIONS_LADDER` bucket; the score bar fills from center (bear/bull by sign),
 * direction badge renders VERBATIM, plus regime + Γ, walls, zero-γ, and the
 * snapshot asof-age (1s re-render; > 15 min → warn). A missing selected bucket
 * shows an empty bar + "—", but the strip always shows the asof age.
 */
export function HedgingStrip() {
  const ds = useDataSource();
  const { active } = useProduct();
  const facts = useProductFacts(active);
  const dec = facts?.price_decimals ?? 2;

  const [dte, setDte] = useState<Dte>('all');
  const [snap, setSnap] = useState<{ buckets: LadderBuckets | null; ts: number | null }>({
    buckets: null,
    ts: null,
  });
  // `now` (epoch ms) ticks every 1s so the asof age recomputes without reading the
  // clock during render (impurity). Reset on product switch via a `key` remount.
  const [now, setNow] = useState(() => Date.now());

  useEffect(() => {
    return ds.subscribe(active, 'OPTIONS_LADDER', (ev) => {
      const raw = ev as { buckets?: unknown; ts?: unknown };
      setSnap({ buckets: parseLadderBuckets(raw.buckets), ts: finiteNumber(raw.ts) });
    });
  }, [ds, active]);

  useEffect(() => {
    const id = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(id);
  }, []);

  const bucket = snap.buckets?.[DTE_TO_BUCKET[dte]];
  const hedging = bucket?.hedging;
  const score = hedging?.score ?? null;

  const fillPct = score !== null ? Math.abs(score) * 50 : 0;
  const fillClass = score === null ? '' : score < 0 ? ' bear' : ' bull';
  const scoreText = score === null ? EMDASH : `${score > 0 ? '+' : MINUS}${Math.abs(score).toFixed(2)}`;

  const direction = hedging?.direction ?? null;
  const regime = hedging?.regime ?? null;
  const gamma = hedging?.regime_intensity;

  const wall = (v: number | null | undefined) => (v == null ? EMDASH : fmtPrice(v, dec));
  const wallsText = bucket
    ? `${wall(bucket.call_wall?.strike)} / ${wall(bucket.put_wall?.strike)}`
    : EMDASH;
  const zgText = bucket ? wall(bucket.zero_gamma) : EMDASH;

  const ageS = snap.ts !== null ? Math.max(0, Math.floor(now / 1000) - snap.ts) : null;

  return (
    <div className="tb-seg hedging">
      <div className="hp-lab">
        HEDGING
        <br />
        PRESSURE
      </div>
      <select
        aria-label="DTE scope"
        value={dte}
        onChange={(e) => setDte(e.target.value as Dte)}
      >
        <option value="all">ALL DTE</option>
        <option value="0dte">0DTE</option>
        <option value="1dte">1DTE</option>
        <option value="wk">WEEKLY</option>
        <option value="mo">MONTHLY</option>
      </select>
      <div className="hp-score-wrap">
        <div className="hp-bar">
          <div className="mid" />
          <div
            className={`fill${fillClass}`}
            style={{ left: score !== null && score < 0 ? `${50 - fillPct}%` : '50%', width: `${fillPct}%` }}
          />
        </div>
        <div className="hp-nums">
          <span>{MINUS}1</span>
          <span className="num">{scoreText}</span>
          <span>+1</span>
        </div>
      </div>
      <Badge variant={direction ? dirVariant(direction) : 'neut'}>{direction ?? EMDASH}</Badge>
      <div className="hp-mini">
        <b className="num">{regime ?? EMDASH}</b>
        <span>
          REGIME · Γ{' '}
          <i className="num" style={{ fontStyle: 'normal' }}>
            {gamma != null ? gamma.toFixed(2) : EMDASH}
          </i>
        </span>
      </div>
      <div className="hp-mini opt">
        <b className="num">{wallsText}</b>
        <span>CALL / PUT WALL</span>
      </div>
      <div className="hp-mini opt">
        <b className="num">{zgText}</b>
        <span>ZERO-Γ</span>
      </div>
      <div className="hp-mini">
        <b className={`num${ageS !== null && ageS > STALE_AGE_S ? ' stale' : ''}`}>
          {ageS !== null ? ageLabel(ageS) : EMDASH}
        </b>
        <span>ASOF</span>
      </div>
    </div>
  );
}
