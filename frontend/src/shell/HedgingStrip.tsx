import { useEffect, useRef, useState } from 'react';
import { Badge } from '../components/Badge';
import { useDataSource } from '../app/dataSourceContext';
import { finiteNumber, isArray, isObject, str } from '../lib/guard';
import { normalizeHistoryRows } from '../lib/historyRow';
import { fmtPrice } from '../products/format';
import { useProduct, useProductFacts } from '../products/productContext';
import { runWhenConnected } from '../services/datasource/connectionGate';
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

/** ALL-DTE header seed from the newest persisted hedging + options_snapshots rows. */
interface HeaderSeed {
  score: number | null;
  direction: string | null;
  regime: string | null;
  regimeIntensity: number | null;
  callWall: number | null;
  putWall: number | null;
  zeroGamma: number | null;
  ts: number | null;
}
const EMPTY_SEED: HeaderSeed = {
  score: null,
  direction: null,
  regime: null,
  regimeIntensity: null,
  callWall: null,
  putWall: null,
  zeroGamma: null,
  ts: null,
};

/** Newest row of a limit:1 `get_history` reply (ascending → last), epoch-coerced; null if empty. */
function firstRow(reply: unknown, cursor: string): Record<string, unknown> | null {
  if (!isObject(reply) || !isArray(reply.rows) || reply.rows.length === 0) return null;
  const rows = normalizeHistoryRows(reply.rows as Record<string, unknown>[], cursor);
  return rows.length > 0 ? rows[rows.length - 1] : null;
}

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
 *
 * Closed-market cold start: with no live NOR cached ladder frame (the in-memory
 * replay ring is empty after a backend restart while the market is closed) the
 * ALL-DTE header would blank. It is then seeded from the newest persisted
 * `hedging` + `options_snapshots` rows — a live/cached frame always wins.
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
  // true once ANY ladder frame (live OR the connect-replay cache) has arrived — gates
  // the closed-market header seed so it never fires or overwrites when a frame exists.
  const liveSeenRef = useRef(false);
  const [seed, setSeed] = useState<HeaderSeed>(EMPTY_SEED);

  useEffect(() => {
    liveSeenRef.current = false;
    const unsub = ds.subscribe(active, 'OPTIONS_LADDER', (ev) => {
      liveSeenRef.current = true; // live OR cached-replay frame — the seed stands down
      const raw = ev as { buckets?: unknown; ts?: unknown };
      setSnap({ buckets: parseLadderBuckets(raw.buckets), ts: finiteNumber(raw.ts) });
    });

    // Connection-gated (D-H1 pull-only). The cached replay lands SYNCHRONOUSLY during
    // the subscribe above, so `liveSeenRef` already reflects a present frame → no
    // fetch; and a frame arriving before the reply lands discards it → no overwrite.
    const stopSeed = runWhenConnected(ds, active, () => {
      if (liveSeenRef.current) return;
      const hedgingReq = ds
        .request(active, 'get_history', { domain: 'hedging', limit: 1 })
        .then((reply) => firstRow(reply, 'timestamp'))
        .catch(() => null);
      const snapReq = ds
        .request(active, 'get_history', { domain: 'options_snapshots', limit: 1 })
        .then((reply) => firstRow(reply, 'ts'))
        .catch(() => null);
      void Promise.all([hedgingReq, snapReq]).then(([hRow, sRow]) => {
        if (liveSeenRef.current) return; // a live/cached frame beat the reply
        if (hRow === null && sRow === null) return; // nothing persisted → stay dashed
        const hTs = hRow ? finiteNumber(hRow.timestamp) : null;
        const sTs = sRow ? finiteNumber(sRow.ts) : null;
        const contributing = [hTs, sTs].filter((t): t is number => t !== null);
        setSeed({
          score: hRow ? finiteNumber(hRow.score) : null,
          direction: hRow ? str(hRow.direction) : null,
          regime: hRow ? str(hRow.regime) : null,
          regimeIntensity: hRow ? finiteNumber(hRow.regime_intensity) : null,
          callWall: sRow ? finiteNumber(sRow.call_wall_strike) : null,
          putWall: sRow ? finiteNumber(sRow.put_wall_strike) : null,
          zeroGamma: sRow ? finiteNumber(sRow.zero_gamma) : null,
          // ASOF = the OLDER of the two contributing timestamps (null if neither).
          ts: contributing.length > 0 ? Math.min(...contributing) : null,
        });
      });
    });

    return () => {
      unsub();
      stopSeed();
    };
  }, [ds, active]);

  useEffect(() => {
    const id = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(id);
  }, []);

  const bucket = snap.buckets?.[DTE_TO_BUCKET[dte]];
  // The persisted seed backs ONLY the ALL-DTE header, and ONLY while no live/cached
  // ladder frame has arrived (buckets still null). A live frame — even one without
  // the selected bucket — always wins; non-ALL DTE selections stay dashed.
  const seedActive = snap.buckets === null && dte === 'all';
  const h = bucket?.hedging;

  const score = bucket ? h?.score ?? null : seedActive ? seed.score : null;
  const direction = bucket ? h?.direction ?? null : seedActive ? seed.direction : null;
  const regime = bucket ? h?.regime ?? null : seedActive ? seed.regime : null;
  const gamma = bucket ? h?.regime_intensity ?? null : seedActive ? seed.regimeIntensity : null;
  const callWall = bucket ? bucket.call_wall?.strike ?? null : seedActive ? seed.callWall : null;
  const putWall = bucket ? bucket.put_wall?.strike ?? null : seedActive ? seed.putWall : null;
  const zeroGamma = bucket ? bucket.zero_gamma ?? null : seedActive ? seed.zeroGamma : null;
  // The seed row carries no status, so a seeded null stays an em dash.
  const zgStatus = bucket ? bucket.zero_gamma_status ?? null : null;
  const hasSource = bucket != null || seedActive;

  const fillPct = score !== null ? Math.abs(score) * 50 : 0;
  const fillClass = score === null ? '' : score < 0 ? ' bear' : ' bull';
  const scoreText = score === null ? EMDASH : `${score > 0 ? '+' : MINUS}${Math.abs(score).toFixed(2)}`;

  const wall = (v: number | null | undefined) => (v == null ? EMDASH : fmtPrice(v, dec));
  const wallsText = hasSource ? `${wall(callWall)} / ${wall(putWall)}` : EMDASH;
  // NO FLIP is a measured fact about the book, so it must not read as the em
  // dash the other four statuses earn. The label omits the grid width because
  // the frontend cannot know it: GC runs +/-5%, the CBOE arm +/-50%.
  const zgOneSided = hasSource && zeroGamma == null && zgStatus === 'one_sided';
  const zgText = zgOneSided ? 'NO FLIP' : hasSource ? wall(zeroGamma) : EMDASH;
  const zgTitle = zgOneSided
    ? 'Net GEX keeps one sign across the whole profile grid, so there is no flip level to show.'
    : undefined;

  // ASOF is frame-level: any live ladder stamps snap.ts even without the selected
  // bucket; only with no frame at all does the seed's (older) timestamp back it.
  const asofTs = snap.ts !== null ? snap.ts : seedActive ? seed.ts : null;
  const ageS = asofTs !== null ? Math.max(0, Math.floor(now / 1000) - asofTs) : null;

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
      <div className="hp-mini opt" title={zgTitle}>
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
