/**
 * `SpecialistCard` (K32, K47, M3, M16, W9) — one of the four top-row cards, and
 * `VoteChip`, which the delta card, the candles card and the FUSION line reuse.
 *
 * The card draws what the stored finding holds and nothing else: no confidence, no
 * latency, no `from cache` chip.
 */

import { Fragment } from 'react';
import { Chip } from '../../../components/Chip';
import { fmtPrice } from '../../../products/format';
import { voteOf, type Vote } from '../intelView';
import { DASH, NO_READING } from '../wording';
import { PrintWindows } from './PrintWindows';
import type { SpecialistFinding } from './specialistCycle';

/** The mockup's `CHIP` on a vote: its text, and its class under the `itl-` prefix. */
const VOTE_CHIP: Readonly<Record<Vote, { className: string; text: string }>> = {
  L: { className: 'itl-long', text: '▲ LONG' },
  S: { className: 'itl-short', text: '▼ SHORT' },
  '·': { className: '', text: '· NEUTRAL' },
  D: { className: 'itl-defer', text: 'DEFER' },
};

export function VoteChip({ vote }: { vote: Vote }) {
  const { className, text } = VOTE_CHIP[vote];
  return <Chip className={className}>{text}</Chip>;
}

/** A state that may wrap after an underscore, never inside a word. */
function StateText({ state }: { state: string }) {
  const parts = state.split('_');
  return (
    <div className="itl-state">
      {parts.map((part, i) => (
        <Fragment key={`${i}-${part}`}>
          {i < parts.length - 1 ? `${part}_` : part}
          {i < parts.length - 1 ? <wbr /> : null}
        </Fragment>
      ))}
    </div>
  );
}

export function SpecialistCard({
  specialistKey,
  finding,
  decimals,
  hl,
}: {
  specialistKey: string;
  finding: SpecialistFinding | null;
  decimals: number;
  hl: boolean;
}) {
  return (
    <section
      className={hl ? 'itl-panel itl-spec itl-hl' : 'itl-panel itl-spec'}
      aria-label={specialistKey}
    >
      <div className="itl-bd">
        <div className="itl-row">
          <span className="itl-key">{specialistKey}</span>
        </div>
        {finding === null ? (
          <div className="itl-state">{NO_READING}</div>
        ) : (
          <>
            <StateText state={finding.state ?? DASH} />
            <div className="itl-row">
              <VoteChip vote={voteOf(finding)} />
            </div>
            {finding.oneLine !== null && <p className="itl-one">{finding.oneLine}</p>}
            {finding.printCells !== null && (
              <PrintWindows cells={finding.printCells} decimals={decimals} />
            )}
            {finding.primaryLevel !== null && (
              <div className="itl-row itl-foot">
                <Chip>
                  {fmtPrice(finding.primaryLevel, decimals)}
                  {finding.primaryLevelRole !== null && ` ${finding.primaryLevelRole}`}
                </Chip>
              </div>
            )}
          </>
        )}
      </div>
    </section>
  );
}
