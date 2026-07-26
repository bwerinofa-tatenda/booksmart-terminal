/**
 * RegimeModule (#m-regime, span 5) — "REGIME MONITOR". Two orthogonal per-TF axes
 * over 9 fixed rungs (5m→24h): Price (signed) + Vol (unsigned). Raw table (mockup
 * markup) so the `.rgp-*`/`.rgv-*`/`.rg-null` cell classes + the changed-cell flash
 * live on the `<td>`. `null` renders `·`, NEVER 0/BALANCED/QUIET. Header summary =
 * the shortest non-null rung. LIVE-only (§4.9 history exclusion) — never hydrated,
 * so with no live frame there is nothing to fall back to and the module says which
 * nothing it is instead of rendering a ladder of nine `·`.
 */

import { useState } from 'react';
import { Badge } from '../../../components/Badge';
import { EmptyState } from '../../../components/EmptyState';
import { ModuleCard } from '../../../components/ModuleCard';
import { REGIME_TIMEFRAME_KEYS, type RegimeTimeframes } from '../../../types/events';
import {
  hasRenderedRung,
  priceCell,
  priceRegimeSign,
  shortestNonNullRung,
  volCell,
  type RegimeCell,
} from '../regimeCells';

interface Flash {
  /** Bumped each time this cell changes — used as the `<td>` key so the 1s fade
   *  animation replays on every change (mount replays a CSS animation). */
  nonce: number;
  cls: string;
}

type Flashes = Record<string, Flash>;

function priceFlashClass(price: string | null): string {
  const s = priceRegimeSign(price);
  return s === 'up' ? 'rg-flash-bull' : s === 'dn' ? 'rg-flash-bear' : 'rg-flash-neut';
}

function volFlashClass(vol: string | null): string {
  // pin: vol change highlights warn, or bear for EXPANDED.
  return vol === 'EXPANDED' ? 'rg-flash-bear' : 'rg-flash-warn';
}

/** Pure diff of the previous vs current rungs → the changed cells' flash entries
 *  (nonces bumped off `base`). `null` when nothing changed. Never flashes the first
 *  population (`prev` null). */
function diffFlashes(
  prev: RegimeTimeframes | null,
  next: RegimeTimeframes | null,
  base: Flashes,
): Flashes | null {
  if (!prev || !next) return null;
  const out: Flashes = {};
  let changed = false;
  for (const tf of REGIME_TIMEFRAME_KEYS) {
    const pPrice = prev[tf]?.price_regime ?? null;
    const nPrice = next[tf]?.price_regime ?? null;
    if (nPrice !== pPrice) {
      const key = `${tf}.p`;
      out[key] = { cls: priceFlashClass(nPrice), nonce: (base[key]?.nonce ?? 0) + 1 };
      changed = true;
    }
    const pVol = prev[tf]?.vol_regime ?? null;
    const nVol = next[tf]?.vol_regime ?? null;
    if (nVol !== pVol) {
      const key = `${tf}.v`;
      out[key] = { cls: volFlashClass(nVol), nonce: (base[key]?.nonce ?? 0) + 1 };
      changed = true;
    }
  }
  return changed ? out : null;
}

/** One-shot changed-cell highlight (components.md §11 Live updates). Uses the
 *  endorsed render-time "store previous value" pattern (no effect): when `regime`
 *  identity changes, diff it against the stored previous and bump the changed
 *  cells' flash entries. */
function useRegimeFlashes(regime: RegimeTimeframes | null): Flashes {
  const [prev, setPrev] = useState<RegimeTimeframes | null>(null);
  const [flashes, setFlashes] = useState<Flashes>({});

  if (regime !== prev) {
    const diff = diffFlashes(prev, regime, flashes);
    if (diff) setFlashes({ ...flashes, ...diff });
    setPrev(regime);
  }

  return flashes;
}

function cellText(c: RegimeCell): string {
  return c.glyph ? `${c.glyph} ${c.label}` : c.label;
}

function RegimeHeaderBadge({ regime }: { regime: RegimeTimeframes | null }) {
  const rung = shortestNonNullRung(regime);
  if (!rung) return <Badge variant="neut">—</Badge>;
  return (
    <Badge variant="neut" className="num">
      {rung.tf} · <span className={priceRegimeSign(rung.price)}>{rung.price}</span> ·{' '}
      {rung.vol ?? '·'}
    </Badge>
  );
}

export function RegimeModule({ regime }: { regime: RegimeTimeframes | null }) {
  const flashes = useRegimeFlashes(regime);
  // A ladder of nine `·` reads as "computed, and the answer is nothing" — the
  // operator read the closed-market Flow page as blank (2026-07-26). Say WHICH
  // nothing, the way CobModule beside it already does, and keep the two causes
  // apart: no frame at all is a closed market; a frame that classifies no rung is
  // the ladder warming up (it needs 10/20 periods before it will label one). The
  // "market closed" wording is only reachable with NO frame, so it cannot be on
  // screen during live trading for longer than the first frame takes to arrive.
  const noFrame = regime === null;
  const filled = hasRenderedRung(regime);

  return (
    <ModuleCard
      title="REGIME MONITOR"
      moduleId="regime"
      span={5}
      badge={<RegimeHeaderBadge regime={regime} />}
    >
      {!filled ? (
        <EmptyState title={noFrame ? 'no regime data · market closed' : 'regime warming up'} />
      ) : (
      <table className="rgtable">
        <thead>
          <tr>
            <th>TF</th>
            <th>PRICE</th>
            <th>VOL</th>
          </tr>
        </thead>
        <tbody className="mono">
          {REGIME_TIMEFRAME_KEYS.map((tf) => {
            const row = regime?.[tf];
            const pc = priceCell(row?.price_regime ?? null);
            const vc = volCell(row?.vol_regime ?? null);
            const pf = flashes[`${tf}.p`];
            const vf = flashes[`${tf}.v`];
            return (
              <tr key={tf}>
                <td key="tf">{tf}</td>
                <td key={`p${pf?.nonce ?? 0}`} className={pf ? `${pc.cls} ${pf.cls}` : pc.cls}>
                  {cellText(pc)}
                </td>
                <td key={`v${vf?.nonce ?? 0}`} className={vf ? `${vc.cls} ${vf.cls}` : vc.cls}>
                  {cellText(vc)}
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
      )}
    </ModuleCard>
  );
}
