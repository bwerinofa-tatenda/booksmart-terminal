/**
 * TapePage (§5 P6) — the Orderflow section. Layout top→bottom: SummaryStrip
 * (ORDERFLOW; live-derived chips + killzone) → 3 stat tiles (get_history over the
 * visible range) → sticky filter row (+ RangePicker) → virtualized event tape.
 *
 * The live subscription always feeds the strip; the tape BODY shows live events in
 * LIVE mode and `get_history` rows in RANGE mode (the RangePicker switches the whole
 * page). Auto-on-open tape hydration is DEFERRED to backfill Phase D (P5 precedent);
 * the stat tiles DO query get_history — that is their pinned source. Remounted per
 * product via `key`.
 *
 * With the market CLOSED the LIVE window is an empty box (`lastSession.ts`), so the
 * page widens once and pins itself to the newest session with data — a fallback for
 * the shut hours only, not the deferred auto-hydrate.
 */

import { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router';
import { Chip } from '../../components/Chip';
import { EmptyState } from '../../components/EmptyState';
import { RangePicker, type TimeContext } from '../../components/RangePicker';
import { SummaryStrip } from '../../components/SummaryStrip';
import { marketStripProps, useMarketState } from '../../shell/useMarketState';
import { KillzoneChip } from '../../shell/KillzoneChip';
import { fmtClockUtc } from '../../lib/clock';
import { useProduct, useProductFacts } from '../../products/productContext';
import { tradingDayStartEpoch } from '../../products/tradingDay';
import type { ProductId } from '../../products/registry';
import type { SessionSpec } from '../../types/hello';
import { lastSessionWithData } from './lastSession';
import { StatTiles } from './StatTiles';
import { TapeFilterRow } from './TapeFilterRow';
import { TapeList } from './TapeList';
import { computeStats, computeStripMetrics, countSessionsInRange, fmtAge } from './orderflowStats';
import { applyTapeFilter, type SideFilter } from './tapeFilter';
import { EVENT_FILTER_DEFAULTS, toTapeFilter, useEventFiltersStore } from '../../store/eventFilters';
import type { TapeKind } from './tapeEvent';
import { useOrderflowHistory } from './useOrderflowHistory';
import { useTapeLive } from './useTapeLive';
import './orderflow.css';

/** Tape-domain retention floor (D13): absorption/sweeps/large-trades/markers → `events` (365d). */
const MAX_RANGE_DAYS = 365;

/** LIVE stat-tile range end advances on this cadence so "today since 21:00 UTC" keeps
 *  moving during a session, without re-paging get_history on every streamed event. */
const TILE_REFRESH_S = 30;

/** Stable empty sessions (avoids a fresh `[]` identity churning memo deps). */
const NO_SESSIONS: readonly SessionSpec[] = [];

/** How far back the closed-market fallback looks for the last session with data. A
 *  week clears every weekend and long-holiday gap; beyond it the page says how far it
 *  looked rather than silently paging a month it would trim away anyway. */
const CLOSED_FALLBACK_DAYS = 7;

const DAY_S = 86_400;

/** Window the widened closed-market query runs over — frozen at the moment the
 *  fallback engages, so it does NOT re-page every `TILE_REFRESH_S` tick. Nothing new
 *  can land in it: the market is shut. */
interface FallbackWindow {
  sinceS: number;
  beforeS: number;
}

function rangeBounds(
  ctx: TimeContext,
  liveNowS: number,
  fallback: FallbackWindow | null,
): { sinceS: number; beforeS: number } {
  if (ctx.mode === 'LIVE') {
    return fallback ?? { sinceS: tradingDayStartEpoch(), beforeS: liveNowS };
  }
  return { sinceS: Math.floor(ctx.start.getTime() / 1000), beforeS: Math.floor(ctx.end.getTime() / 1000) };
}

function pctChip(v: number | null): string {
  return v === null ? '—' : `${Math.round(v)}%`;
}

function OrderflowDashboard({ product }: { product: ProductId }) {
  const facts = useProductFacts(product);
  const decimals = facts?.price_decimals ?? 2;
  const sessions = facts?.sessions ?? NO_SESSIONS;
  const navigate = useNavigate();

  const [ctx, setCtx] = useState<TimeContext>({ mode: 'LIVE' });
  // Persisted per product (B10/B11) — a reload or a rail navigate used to reset the
  // type chips and MIN SIZE to defaults, silently widening the tape the operator had
  // narrowed. `kinds` is stored as an array; the Set is rebuilt here.
  const stored = useEventFiltersStore((s) => s.byProduct[product]) ?? EVENT_FILTER_DEFAULTS;
  const setStored = useEventFiltersStore((s) => s.set);
  const filter = useMemo(() => toTapeFilter(stored), [stored]);
  const [fallback, setFallback] = useState<FallbackWindow | null>(null);
  const market = useMarketState();

  // LIVE mode advances the range end on a coarse cadence (tileNowS) so the stat
  // tiles keep tracking the session; RANGE mode ignores it (explicit picker bounds),
  // so it never re-pages get_history on every streamed event.
  const [tileNowS, setTileNowS] = useState(() => Math.floor(Date.now() / 1000));
  useEffect(() => {
    const id = setInterval(() => setTileNowS(Math.floor(Date.now() / 1000)), TILE_REFRESH_S * 1000);
    return () => clearInterval(id);
  }, []);
  const { sinceS, beforeS } = useMemo(
    () => rangeBounds(ctx, tileNowS, fallback),
    [ctx, tileNowS, fallback],
  );

  const live = useTapeLive(product, decimals); // always on: strip + LIVE body
  const history = useOrderflowHistory(product, sinceS, beforeS, decimals, true);

  // A live tape whose newest event predates the current trading day is not live at
  // all — it is the WS replay ring serving a fossil (measured 2026-07-26: GC's ring
  // still holds the 2026-07-19 file, 40 liquidity markers a week old). Treating that
  // as "we have data" suppressed the fallback and left GC showing week-old markers
  // stamped as now. Only applied with the market SHUT: while it is open the live tape
  // always wins, so a quiet session straddling the 21:00 roll is never discarded.
  const liveIsCurrent =
    live.length > 0 && (market.open === true || live[0].ts >= tradingDayStartEpoch());

  // Closed-market fallback (operator item 7). "Today since 21:00 UTC" is an empty box
  // on a weekend, so the Events page read as broken while Friday's tape sat one
  // boundary below it. When the current window comes back genuinely empty, widen ONCE
  // and let the query find the last session with data. Engages only with the market
  // shut AND no CURRENT live event in hand, so a quiet live session still shows its own
  // empty tape rather than yesterday's — and the first live event drops it straight
  // back to today.
  const wantFallback = ctx.mode !== 'LIVE' ? false : market.open !== true && !liveIsCurrent;

  // Both halves below ADJUST STATE DURING RENDER rather than from an effect, which is
  // what `react-hooks/set-state-in-effect` asks for. Neither is a synchronisation with
  // an outside system; both are "this state is stale for the props we now have", and
  // React's documented answer to that is the compare-with-previous form. It re-renders
  // before the browser paints, so the discarded pass is never visible, and each branch
  // is self-terminating: the first only fires on a CHANGE of `wantFallback`, the second
  // only while `fallback` is still null.
  const [prevWantFallback, setPrevWantFallback] = useState(wantFallback);
  if (prevWantFallback !== wantFallback) {
    setPrevWantFallback(wantFallback);
    // Dropping the widened window on the way OUT is what makes a later re-entry
    // compute a FRESH end bound instead of re-serving the one captured on first entry.
    if (fallback !== null) setFallback(null);
  }
  if (wantFallback && fallback === null && history.status === 'done' && history.rows.length === 0) {
    setFallback({
      sinceS: tradingDayStartEpoch() - CLOSED_FALLBACK_DAYS * DAY_S,
      // `tileNowS`, not `Date.now()`: reading the clock during render is impure and
      // StrictMode's double invoke would stamp two different windows. Captured here,
      // so it stops ticking and cannot re-page `get_history` on every tile refresh.
      beforeS: tileNowS,
    });
  }

  // The widened window spans several sessions — pin to the newest one so the tape is
  // ONE session, and denominate the tiles over that session rather than the week.
  const lastSession = useMemo(
    () => (fallback === null ? null : lastSessionWithData(history.rows)),
    [fallback, history.rows],
  );
  const tileRows = lastSession?.rows ?? history.rows;
  const tileSinceS = lastSession?.sinceS ?? sinceS;
  const tileBeforeS = lastSession?.beforeS ?? beforeS;

  // `nowS` ticks each second (strip EV/HR rolling window + LAST LT age); Date.now()
  // stays out of render (purity) — the clock lives in an effect.
  const [nowS, setNowS] = useState(0);
  useEffect(() => {
    const tick = () => setNowS(Math.floor(Date.now() / 1000));
    tick();
    const id = setInterval(tick, 1000);
    return () => clearInterval(id);
  }, []);

  // On the fallback the live tape is empty, so the strip would read 0 / — / — / —
  // above a full session. Run the same pure metrics over the fallback session against
  // its OWN last event: in-session rates, and a LAST LT age measured at the close
  // instead of "2880m 0s since Friday".
  const strip = lastSession
    ? computeStripMetrics(lastSession.rows, lastSession.asOfS)
    : computeStripMetrics(liveIsCurrent ? live : [], nowS);
  const stats = useMemo(() => computeStats(tileRows), [tileRows]);
  const sessionCount = useMemo(
    () => countSessionsInRange(sessions, tileSinceS, tileBeforeS),
    [sessions, tileSinceS, tileBeforeS],
  );

  // LIVE body: the in-memory live tape (newest-first) plus, on a cold start where the
  // replay ring is empty, the current trading day's persisted rows STRICTLY OLDER than
  // the oldest live event (a clean time-partition → no fuzzy cross-source dedup). Live
  // empty (e.g. Sunday) → just the current-day history (honestly empty when none).
  // RANGE mode is unchanged. The history pager already runs in LIVE mode (stat tiles).
  const bodyRows = useMemo(() => {
    if (ctx.mode !== 'LIVE') return history.rows;
    if (history.status !== 'done') return liveIsCurrent ? live : [];
    if (!liveIsCurrent) return tileRows;
    const oldestLiveTs = live[live.length - 1].ts;
    return [...live, ...history.rows.filter((r) => r.ts < oldestLiveTs)];
  }, [ctx.mode, history.rows, history.status, live, liveIsCurrent, tileRows]);
  const filtered = useMemo(() => applyTapeFilter(bodyRows, filter), [bodyRows, filter]);

  const toggleKind = (k: TapeKind) =>
    setStored(product, {
      kinds: stored.kinds.includes(k) ? stored.kinds.filter((x) => x !== k) : [...stored.kinds, k],
    });
  const setSide = (side: SideFilter) => setStored(product, { side });
  const setMinSize = (minSize: number) => setStored(product, { minSize });

  const onLocate = (tsEpoch: number) => navigate(`/${product}/chart?t=${tsEpoch}`);

  // Only stamped on the fallback: with a live session the tape IS now, and an AS OF
  // there would be noise. Same wording as the Flow strip, so "MARKET CLOSED · AS OF
  // FRI 20:55 UTC" reads the same way on both pages.
  const asOf = lastSession ? `AS OF ${fmtClockUtc(lastSession.asOfS)}` : undefined;

  return (
    <section className="page tp-page">
      <SummaryStrip title="ORDERFLOW" {...marketStripProps(market)} asOf={asOf}>
        <Chip k="EV/HR">{strip.evPerHour}</Chip>
        <Chip k="FT RATE">{pctChip(strip.ftRatePct)}</Chip>
        <Chip k="HELD">{pctChip(strip.heldPct)}</Chip>
        <Chip k="LAST LT">{fmtAge(strip.lastLtAgeS)}</Chip>
        <KillzoneChip key={product} />
      </SummaryStrip>

      <StatTiles stats={stats} sessions={sessionCount} loading={history.status === 'loading'} />

      <TapeFilterRow
        filter={filter}
        onToggleKind={toggleKind}
        onSetSide={setSide}
        onSetMinSize={setMinSize}
        right={<RangePicker value={ctx} onChange={setCtx} maxDays={MAX_RANGE_DAYS} />}
      />

      {ctx.mode === 'RANGE' && history.truncated && (
        <div className="tp-trunc low num">showing the newest 5 pages per type</div>
      )}

      {/* The fallback search is bounded — say how far it looked rather than leaving a
          dry 7-day sweep indistinguishable from a quiet hour. */}
      {fallback !== null && history.status === 'done' && lastSession === null && (
        <div className="tp-trunc low num">no events in the last {CLOSED_FALLBACK_DAYS} days</div>
      )}

      {ctx.mode === 'RANGE' && history.status === 'error' ? (
        <EmptyState
          title="range query failed"
          description="the server dropped or rejected the request — retry the range"
        />
      ) : (
        <TapeList events={filtered} decimals={decimals} onLocate={onLocate} />
      )}
    </section>
  );
}

export function TapePage() {
  const { active } = useProduct();
  return <OrderflowDashboard key={active} product={active} />;
}
