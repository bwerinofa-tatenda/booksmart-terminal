import { useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router';
import { ChevronsUpDown, X } from 'lucide-react';
import { Sparkline } from '../components/micro/Sparkline';
import { useToast } from '../components/toastContext';
import { useDataSource } from '../app/dataSourceContext';
import { finiteNumber, str } from '../lib/guard';
import { fmtDeltaCompact, fmtPct, fmtPrice } from '../products/format';
import { useProduct } from '../products/productContext';
import { tileQuote } from '../products/quote';
import { peerOf, type ProductId } from '../products/registry';
import { usePeekStore } from '../store/peek';
import { NO_CLOSES, tradingDayStartEpoch, type SessionCloses } from '../products/tradingDay';
import { useRestoredTypes } from '../store/staleness';
import { flowRegimeShort } from './flowRegimeShort';
import './peek.css';

const CVD_SAMPLE_MS = 10_000; // ≤ 1 sample / 10s (§5 P3 PeekDock pin)
const CVD_CAP = 120;
const CUE_NEW_S = 5 * 60; // sibling's fresh extreme
const CUE_STALE_S = 15 * 60; // active product's un-confirmed extreme

interface Extremes {
  high: number;
  highTs: number;
  low: number;
  lowTs: number;
  boundary: number;
}

function updateExtremes(ref: React.MutableRefObject<Extremes | null>, price: number): void {
  const now = Math.floor(Date.now() / 1000);
  const boundary = tradingDayStartEpoch();
  const s = ref.current;
  if (!s || s.boundary !== boundary) {
    ref.current = { high: price, highTs: now, low: price, lowTs: now, boundary };
    return;
  }
  if (price > s.high) {
    s.high = price;
    s.highTs = now;
  }
  if (price < s.low) {
    s.low = price;
    s.lowTs = now;
  }
}

function nonConfirmationCue(
  activeEx: Extremes | null,
  peerEx: Extremes | null,
  activeName: string,
  peerName: string,
): string | null {
  if (!activeEx || !peerEx) return null;
  const now = Math.floor(Date.now() / 1000);
  if (now - peerEx.highTs <= CUE_NEW_S && now - activeEx.highTs >= CUE_STALE_S) {
    return `${peerName} new session high — ${activeName} not confirming`;
  }
  if (now - peerEx.lowTs <= CUE_NEW_S && now - activeEx.lowTs >= CUE_STALE_S) {
    return `${peerName} new session low — ${activeName} not confirming`;
  }
  return null;
}

/**
 * ES↔NQ peek dock (D5). Renders only for a product WITH a peer (GC has none → no
 * peek) when peek is shown. Sibling last + session Δ%, `full_session_cvd`
 * sparkline + value, `SVI.flow_regime` chip, non-confirmation cue, SWAP, hide,
 * position toggle. StrictMode-idempotent subscriptions.
 */
export function PeekDock() {
  const { active, section, facts, closes } = useProduct();
  const peer = peerOf(active);
  const { show, position, setPosition, setShow } = usePeekStore();

  if (!peer || !show) return null;
  return (
    <PeekCard
      key={peer}
      active={active}
      peer={peer}
      section={section}
      peerDecimals={facts[peer]?.price_decimals ?? 2}
      peerCloses={closes[peer] ?? NO_CLOSES}
      position={position}
      onTogglePosition={() => setPosition(position === 'bottom' ? 'top' : 'bottom')}
      onHide={() => setShow(false)}
    />
  );
}

interface PeekCardProps {
  active: ProductId;
  peer: ProductId;
  section: string | undefined;
  peerDecimals: number;
  peerCloses: SessionCloses;
  position: 'top' | 'bottom';
  onTogglePosition: () => void;
  onHide: () => void;
}

function PeekCard({
  active,
  peer,
  section,
  peerDecimals,
  peerCloses,
  position,
  onTogglePosition,
  onHide,
}: PeekCardProps) {
  const ds = useDataSource();
  const navigate = useNavigate();
  const toast = useToast();

  const [peerLast, setPeerLast] = useState<number | null>(null);
  const peerRestored = useRestoredTypes(peer);
  const [cvdLatest, setCvdLatest] = useState<number | null>(null);
  const [cvdSeries, setCvdSeries] = useState<number[]>([]);
  const [regime, setRegime] = useState<string | null>(null);
  const [cue, setCue] = useState<string | null>(null);

  const activeEx = useRef<Extremes | null>(null);
  const peerEx = useRef<Extremes | null>(null);
  const lastSampleRef = useRef(0);

  // Sibling last price + session extremes for the cue.
  useEffect(() => {
    return ds.subscribe(peer, 'PRICE_TICK', (ev) => {
      const price = finiteNumber((ev as { price?: unknown }).price);
      if (price === null) return;
      setPeerLast(price);
      updateExtremes(peerEx, price);
    });
  }, [ds, peer]);

  // Active product's own session extremes (to detect non-confirmation).
  useEffect(() => {
    return ds.subscribe(active, 'PRICE_TICK', (ev) => {
      const price = finiteNumber((ev as { price?: unknown }).price);
      if (price !== null) updateExtremes(activeEx, price);
    });
  }, [ds, active]);

  // Sibling session-CVD ring (throttled) + latest value.
  useEffect(() => {
    return ds.subscribe(peer, 'DELTA', (ev) => {
      const v = finiteNumber((ev as { full_session_cvd?: unknown }).full_session_cvd);
      if (v === null) return;
      setCvdLatest(v);
      const now = Date.now();
      if (now - lastSampleRef.current >= CVD_SAMPLE_MS) {
        lastSampleRef.current = now;
        setCvdSeries((prev) => [...prev.slice(-(CVD_CAP - 1)), v]);
      }
    });
  }, [ds, peer]);

  // Sibling flow regime for the SVI chip.
  useEffect(() => {
    return ds.subscribe(peer, 'SVI', (ev) => {
      const r = str((ev as { flow_regime?: unknown }).flow_regime);
      if (r !== null) setRegime(r);
    });
  }, [ds, peer]);

  const peerName = peer.toUpperCase();
  const activeName = active.toUpperCase();

  // Recompute the non-confirmation cue from the extreme refs each second (refs are
  // read in the timer callback, never during render).
  useEffect(() => {
    const id = setInterval(
      () => setCue(nonConfirmationCue(activeEx.current, peerEx.current, activeName, peerName)),
      1000,
    );
    return () => clearInterval(id);
  }, [activeName, peerName]);

  const { price: peerPrice, pct } = tileQuote(peerLast, peerRestored?.PRICE_TICK, peerCloses);
  const svi = flowRegimeShort(regime);

  const swap = () => navigate(`/${peer}/${section ?? 'chart'}`);
  const hide = () => {
    onHide();
    toast('Peek hidden — re-enable in Settings');
  };

  return (
    <div className={`peek on${position === 'top' ? ' top' : ''}`}>
      <div>
        <div className="lab">PEEK · {peerName}</div>
        <div className="px num">
          {fmtPrice(peerPrice, peerDecimals)}{' '}
          <span className={pct == null ? '' : pct < 0 ? 'dn' : 'up'} style={{ fontSize: '0.625rem' }}>
            {pct == null ? '—' : fmtPct(pct)}
          </span>
        </div>
      </div>
      <Sparkline data={cvdSeries} height={26} color="auto" />
      <div>
        <div className="lab">CVD</div>
        <div className="num val">
          <span className={cvdLatest != null && cvdLatest < 0 ? 'dn' : 'up'}>
            {fmtDeltaCompact(cvdLatest)}
          </span>
        </div>
      </div>
      <div>
        <div className="lab">SVI</div>
        <div className="num val">
          {svi.label}
          {svi.arrow && <span className={svi.arrowClass}>{svi.arrow}</span>}
        </div>
      </div>
      {cue !== null && <div className="cue">{cue}</div>}
      <button type="button" className="swap" onClick={swap}>
        SWAP
      </button>
      <button
        type="button"
        className="pkbtn"
        title="Move to top / bottom"
        aria-label="Move peek to top or bottom"
        onClick={onTogglePosition}
      >
        <ChevronsUpDown size={12} strokeWidth={1.6} aria-hidden="true" />
      </button>
      <button type="button" className="pkbtn" title="Hide peek" aria-label="Hide peek" onClick={hide}>
        <X size={12} strokeWidth={1.6} aria-hidden="true" />
      </button>
    </div>
  );
}
