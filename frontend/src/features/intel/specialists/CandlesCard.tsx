/**
 * `CandlesCard` (K22, K47, W9, W10) — the candles card: the cells the run in force
 * stored, each its candle state, then its flow and its lean.
 *
 * The card draws no sentence of its own, as the mockup's doesn't.
 */

import { candleVote, h12Sentence, voteOf } from '../intelView';
import { DASH, NO_CELLS, NO_READING } from '../wording';
import type { CandleCell, SpecialistFinding } from './specialistCycle';
import { VoteChip } from './SpecialistCard';

const KEY = 'candles';

const FINE = 'candle state, then flow: ◆ with · ◇ against · · flat, then lean: ▲ up · ▼ down · ○ none';

/** The mockup's tag on a timeframe that carries a rule of its own. */
const TAGS: Readonly<Record<string, string>> = { '15m': 'H12', '30m': 'STATE', '4h': 'STATE' };

/** The mockup's `FLOWW` and `LEANW`; a word the run didn't store is a dash. */
function flowWord(flow: CandleCell['flow']): string {
  if (flow === 'FLOW_WITH') return '◆ with';
  if (flow === 'FLOW_AGAINST') return '◇ against';
  if (flow === 'FLOW_FLAT') return '· flat';
  return DASH;
}

function leanWord(lean: CandleCell['lean']): { className: string; word: string } {
  if (lean === 'UP') return { className: 'itl-up', word: '▲ up' };
  if (lean === 'DOWN') return { className: 'itl-dn', word: '▼ down' };
  if (lean === 'NONE') return { className: '', word: '○ none' };
  return { className: '', word: DASH };
}

/** The timeframe's own name; the stored `daily` is drawn as `1d`. */
function nameOf(tf: string): string {
  return tf === 'daily' ? '1d' : tf;
}

function TimeframeCell({ cell }: { cell: CandleCell }) {
  const name = nameOf(cell.tf);
  const lean = leanWord(cell.lean);
  const tag = TAGS[name];
  return (
    <li aria-label={name}>
      <div className="itl-tf">
        {name}
        {tag !== undefined && <span className="itl-tag">{tag}</span>}
      </div>
      <div className="itl-st">{cell.state ?? DASH}</div>
      <div className="itl-fw">
        {flowWord(cell.flow)} · <span className={lean.className}>{lean.word}</span>
      </div>
    </li>
  );
}

export function CandlesCard({
  finding,
  hl,
}: {
  finding: SpecialistFinding | null;
  hl: boolean;
}) {
  const cells = finding?.candleCells ?? null;
  const vote = cells === null ? null : candleVote(cells);
  const h12 = cells === null ? null : h12Sentence(cells);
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
            {vote !== null && <span className="itl-vote">{vote}</span>}
          </>
        )}
      </div>
      {finding !== null && (
        <div className="itl-bd">
          {cells === null ? (
            <p className="itl-fine">{NO_CELLS}</p>
          ) : (
            <ul className="itl-cc">
              {cells.timeframes.map((cell) => (
                <TimeframeCell key={cell.tf} cell={cell} />
              ))}
            </ul>
          )}
          {h12 !== null && (
            <p className="itl-fine">
              <b>{h12}</b>
            </p>
          )}
          <p className="itl-fine">{FINE}</p>
        </div>
      )}
    </section>
  );
}
