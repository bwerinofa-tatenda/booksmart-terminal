/**
 * `PrintWindows` — the fold on the large-prints card: every window of the study the
 * run in force stored, closed until pressed so the card keeps its height.
 */

import { useState } from 'react';
import { fmtDeltaFull, fmtPrice } from '../../../products/format';
import type { PrintCells, PrintWindow } from './specialistCycle';

function countText(count: number, word: string, volume: number | null): string {
  return `${count} ${word}${count === 1 ? '' : 's'} ${volume ?? 0}`;
}

function netClass(net: number | null): string {
  if (net !== null && net > 0) return 'itl-up';
  if (net !== null && net < 0) return 'itl-dn';
  return '';
}

function WindowRow({
  window,
  decides,
  decimals,
}: {
  window: PrintWindow;
  decides: boolean;
  decimals: number;
}) {
  const buys = window.buyCount ?? 0;
  const sells = window.sellCount ?? 0;
  const { largest } = window;
  return (
    <li aria-label={window.name}>
      <div className="itl-tf">
        {window.name}
        {decides && <span className="itl-tag">DECIDES</span>}
      </div>
      {buys + sells === 0 ? (
        <div className="itl-pl itl-none">no large prints</div>
      ) : (
        <>
          <div className="itl-pl">
            {countText(buys, 'buy', window.buyVolume)} · {countText(sells, 'sell', window.sellVolume)} ·{' '}
            <span className={netClass(window.netVolume)}>net {fmtDeltaFull(window.netVolume)}</span>
          </div>
          <div className="itl-pl">
            avg buy {fmtPrice(window.buyAvgPrice, decimals)} · avg sell{' '}
            {fmtPrice(window.sellAvgPrice, decimals)}
          </div>
          {largest !== null && (
            <div className="itl-pl">
              largest {largest.volume ?? 0} {largest.side.toLowerCase()} at{' '}
              {fmtPrice(largest.price, decimals)}
            </div>
          )}
        </>
      )}
    </li>
  );
}

export function PrintWindows({ cells, decimals }: { cells: PrintCells; decimals: number }) {
  const [open, setOpen] = useState(false);
  return (
    <>
      <button
        type="button"
        className="itl-more"
        aria-expanded={open}
        onClick={() => setOpen(!open)}
      >
        <span className="itl-tri">{open ? '▾' : '▸'}</span>
        <span>windows</span>
      </button>
      {open && (
        <ul className="itl-pw">
          {cells.windows.map((window) => (
            <WindowRow
              key={window.name}
              window={window}
              decides={window.name === cells.deciding}
              decimals={decimals}
            />
          ))}
        </ul>
      )}
    </>
  );
}
