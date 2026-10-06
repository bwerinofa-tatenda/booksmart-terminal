/**
 * `DeltaCard` (K22, K47, K55, W9, W10) — the long delta card. It draws the cells the
 * run in force stored, one per timeframe, then the session's own two numbers.
 *
 * A cell the classifier didn't score keeps its word and is dimmed, and the card's
 * count leaves it out; that is the same rule as the FLOW page's AXIS R column.
 */

import { fmtDeltaFull, fmtSigned } from '../../../products/format';
import type { AxisRVerdict } from '../../../types/events';
import { deltaCount, voteOf } from '../intelView';
import { DASH, NO_CELLS, NO_READING } from '../wording';
import type { DeltaCell, DeltaCells, SpecialistFinding } from './specialistCycle';
import { VoteChip } from './SpecialistCard';

const KEY = 'cumulative_delta';

const FINE =
  "per timeframe: the delta, the price change over the same window, then the reward check: ✓ rewarded · ~ unrewarded · ✗ divergent. A dim cell is under its delta floor: it keeps its word and the card doesn't count it.";

/** The delta's own element: the mockup's colour above zero and below. */
function deltaClass(delta: number | null): string {
  if (delta !== null && delta > 0) return 'itl-dv itl-up';
  if (delta !== null && delta < 0) return 'itl-dv itl-dn';
  return 'itl-dv';
}

/** The reward check of the AXIS R column; a cell with no verdict has none. */
function rewardOf(verdict: AxisRVerdict | null): { className: string; word: string } {
  if (verdict === 'REWARDED') return { className: 'itl-vd itl-up', word: '✓ REWARDED' };
  if (verdict === 'UNREWARDED') return { className: 'itl-vd itl-un', word: '~ UNREWARDED' };
  if (verdict === 'DIVERGENT') return { className: 'itl-vd itl-dn', word: '✗ DIVERGENT' };
  if (verdict === 'FLAT') return { className: 'itl-vd', word: '·' };
  return { className: 'itl-vd', word: DASH };
}

/** A price change in points, or a dash with no unit when the run stored none. */
function pointsText(points: number | null): string {
  return points === null ? DASH : `${fmtSigned(points, 1)} pts`;
}

function TimeframeCell({ cell }: { cell: DeltaCell }) {
  const dim = cell.belowFloor || cell.verdict === 'FLAT' || cell.verdict === null;
  const reward = rewardOf(cell.verdict);
  return (
    <li className={dim ? 'itl-low' : undefined} aria-label={cell.tf}>
      <div className="itl-tf">{cell.tf}</div>
      <div className={deltaClass(cell.delta)}>{fmtDeltaFull(cell.delta)}</div>
      <div className="itl-rt">{pointsText(cell.points)}</div>
      <div className={reward.className}>{reward.word}</div>
    </li>
  );
}

function SessionCell({ cells }: { cells: DeltaCells }) {
  return (
    <li className="itl-ses" aria-label="session">
      <div className="itl-tf">session</div>
      <div className={deltaClass(cells.sessionDelta)}>{fmtDeltaFull(cells.sessionDelta)}</div>
      <div className="itl-rt">{pointsText(cells.sessionPoints)}</div>
      <div className="itl-vd">not scored</div>
    </li>
  );
}

export function DeltaCard({
  finding,
  hl,
}: {
  finding: SpecialistFinding | null;
  hl: boolean;
}) {
  const cells = finding?.deltaCells ?? null;
  return (
    <section className={hl ? 'itl-panel itl-hl' : 'itl-panel'} aria-label={KEY}>
      <div className="itl-hd">
        <span className="itl-key">{KEY}</span>
        {finding === null ? (
          <span className="itl-state">{NO_READING}</span>
        ) : (
          <>
            <span className="itl-state">{finding.state ?? DASH}</span>
            <VoteChip vote={voteOf(finding)} />
            {cells !== null && <span className="itl-vote">{deltaCount(cells)}</span>}
          </>
        )}
      </div>
      {finding !== null && (
        <div className="itl-bd">
          {finding.oneLine !== null && <p className="itl-one">{finding.oneLine}</p>}
          {cells === null ? (
            <p className="itl-fine">{NO_CELLS}</p>
          ) : (
            <ul className="itl-dcells">
              {cells.timeframes.map((cell) => (
                <TimeframeCell key={cell.tf} cell={cell} />
              ))}
              <SessionCell cells={cells} />
            </ul>
          )}
          <p className="itl-fine">{FINE}</p>
        </div>
      )}
    </section>
  );
}
