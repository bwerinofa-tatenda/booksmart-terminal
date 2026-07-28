/**
 * RegimeModule (#m-regime, span 5) — "REGIME MONITOR". Two orthogonal per-TF axes
 * over 9 fixed rungs (5m→24h): Price (signed) + Vol (unsigned). Raw table (mockup
 * markup) so the `.rgp-*`/`.rgv-*`/`.rg-null` cell classes + the changed-cell flash
 * live on the `<td>`. `null` renders `·`, NEVER 0/BALANCED/QUIET. Header summary =
 * the shortest non-null rung. LIVE-only (§4.9 history exclusion) — never hydrated,
 * so with no live frame there is nothing to fall back to and the module says which
 * nothing it is instead of rendering a ladder of nine `·`.
 *
 * Each of the five rungs the detector watches also carries how long its label has
 * held (`· held 2h`), beside the label rather than in a column of its own — #128,
 * ruled by D122; see the block above `holdText`.
 */

import { useEffect, useState } from 'react';
import { Badge } from '../../../components/Badge';
import { EmptyState } from '../../../components/EmptyState';
import { ModuleCard } from '../../../components/ModuleCard';
import {
  REGIME_TIMEFRAME_KEYS,
  type RegimeDetectorAnchor,
  type RegimeTimeframeKey,
  type RegimeTimeframes,
} from '../../../types/events';
import {
  hasRenderedRung,
  priceCell,
  priceRegimeSign,
  shortestNonNullRung,
  volCell,
  type RegimeCell,
} from '../regimeCells';
import { buildRegimeAnchors, fmtHold, type RegimeAnchor } from '../regimeTransition';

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

/* ── the hold (#128, ruled D122) ──────────────────────────────────────────────
 * "How long has this label been in force" had no surface on the page: the
 * detector computes it, REGIME_UPDATE carries it (#109) and `buildRegimeAnchors`
 * folds it, and nothing rendered it. It belongs HERE, beside the label it
 * qualifies — not in a HELD column and not in a strip of its own.
 *
 * Why in-cell. The detector watches five (axis, window) pairs out of the card's
 * eighteen cells, so a column would be ~72% empty and would have to be TWO
 * columns (price and vol hold independently) to be honest — five columns and 26
 * blanks. A strip has to restate the label to attach a number to it, and then the
 * same fact reads in two places that can disagree; that is exactly why the
 * previous anchor strip was removed on 2026-07-28.
 */

/** Recompute cadence for the hold text. `fmtHold` renders whole minutes below an
 *  hour and whole hours above, so a faster tick would re-render the card to paint
 *  the same characters, and a slower one would leave a visibly stale `12m`. */
const HOLD_TICK_MS = 60_000;

/** Coarse wall clock for the hold arithmetic — an interval, never a per-render
 *  `Date.now()` (render stays pure, and the ladder re-renders every 5s). */
function useNowMs(): number {
  const [nowMs, setNowMs] = useState(() => Date.now());
  useEffect(() => {
    const id = setInterval(() => setNowMs(Date.now()), HOLD_TICK_MS);
    return () => clearInterval(id);
  }, []);
  return nowMs;
}

/** `PRICE|15m` → anchor, for the per-cell lookup. */
function anchorKey(axis: RegimeAnchor['axis'], window: RegimeTimeframeKey): string {
  return `${axis}|${window}`;
}

/**
 * The suffix printed after a cell's label, or null to print nothing.
 *
 * Two distinct silences, deliberately kept apart. NO anchor means this (axis, rung)
 * is not one of the five the detector watches — there is no hold to state, and the
 * thirteen unwatched cells stay bare. An anchor whose ladder rung is UNFILLED has
 * no label to date, so it stays bare too rather than printing `held —` beside a `·`.
 *
 * What DOES print `held —` is the case worth seeing: a watched pair whose ladder
 * label the detector has not confirmed yet, i.e. the ladder has just moved and the
 * confirmation streak is still running. That is a real state, not a gap.
 *
 * The word "held" is load-bearing rather than decoration: a bare `· 2h` sits in a
 * row whose first column already reads `15m` / `30m` / `1h`, and would read as a
 * second timeframe.
 */
function holdText(a: RegimeAnchor | undefined): string | null {
  if (!a || a.label === null) return null;
  return `held ${a.isLowerBound ? '≥' : ''}${fmtHold(a.heldMinutes)}`;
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

export function RegimeModule({
  regime,
  liveAnchors,
}: {
  regime: RegimeTimeframes | null;
  liveAnchors: readonly RegimeDetectorAnchor[];
}) {
  const flashes = useRegimeFlashes(regime);
  const nowMs = useNowMs();
  // NO rows are passed, and that is the point rather than an omission: this card is
  // LIVE-only by its own contract (never hydrated, §4.9), so sourcing its hold from a
  // history query would break that. Since #109 the detector's anchors ride on every
  // REGIME_UPDATE and are the exact source anyway — `label_started` survives the
  // cooldown, which differencing published transitions does not.
  //
  // An EMPTY `liveAnchors` is the older-backend case, and the whole hold is dropped
  // there rather than printing `held —` in five cells forever. This mirrors the
  // `live.size > 0` reasoning inside `buildRegimeAnchors`: a non-empty list is the
  // proof the backend emits them at all.
  const anchors = new Map<string, RegimeAnchor>();
  if (liveAnchors.length > 0) {
    for (const a of buildRegimeAnchors([], regime, nowMs, liveAnchors)) {
      anchors.set(anchorKey(a.axis, a.window), a);
    }
  }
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
      span={9}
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
            // The hold rides INSIDE the cell (D122). It cannot disturb the flash: the
            // `<td>` key is the flash nonce, and `diffFlashes` compares labels only —
            // so a minute tick re-renders the text without replaying the animation.
            const ph = holdText(anchors.get(anchorKey('PRICE', tf)));
            const vh = holdText(anchors.get(anchorKey('VOL', tf)));
            return (
              <tr key={tf}>
                <td key="tf">{tf}</td>
                <td key={`p${pf?.nonce ?? 0}`} className={pf ? `${pc.cls} ${pf.cls}` : pc.cls}>
                  {cellText(pc)}
                  {ph !== null && <span className="rg-hold"> · {ph}</span>}
                </td>
                <td key={`v${vf?.nonce ?? 0}`} className={vf ? `${vc.cls} ${vf.cls}` : vc.cls}>
                  {cellText(vc)}
                  {vh !== null && <span className="rg-hold"> · {vh}</span>}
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
