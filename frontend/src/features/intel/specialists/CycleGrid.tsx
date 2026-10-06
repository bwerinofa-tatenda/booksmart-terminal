/**
 * `CycleGrid` (K30, N54, N56, W16) — the Cycles grid: one column per candle close, and
 * the read that was in force at each one.
 *
 * The component draws a model and holds no state.
 */

import { Fragment, useEffect, useRef } from 'react';
import { Seg } from '../../../components/Seg';
import type { SegOption } from '../../../components/Seg';
import type { gridModel } from '../intelView';
import type { GridCell, GridColumn } from '../intelView';
import type { Grain } from '../intelTime';

type Model = ReturnType<typeof gridModel>;

/** The three frames of the switch, widest first; the label is the mockup's own. */
const GRAINS: readonly SegOption<Grain>[] = [
  { value: '4h', label: '4H' },
  { value: '1h', label: '1H' },
  { value: '30m', label: '30m' },
];

/** The mockup's legend at `:439-445`; the wide mark is a read that held. */
const LEGEND: readonly { vote: string; wide?: boolean; word: string }[] = [
  { vote: 'L', word: 'long' },
  { vote: 'S', word: 'short' },
  { vote: '·', word: 'neutral, or stand aside' },
  { vote: 'D', word: 'defer' },
  { vote: 'L', wide: true, word: 'one run, still in force' },
];

function markClass(vote: string, answer: boolean, selected: boolean): string {
  const names = ['itl-tc'];
  if (answer) names.push('itl-ans');
  if (vote === 'L') names.push('itl-L');
  else if (vote === 'S') names.push('itl-S');
  else if (vote === 'D') names.push('itl-D');
  if (selected) names.push('itl-sel');
  return names.join(' ');
}

/** The close a click selects; the NOW column returns to the live view. */
function closeOf(columns: readonly GridColumn[], index: number): number | null {
  const column = columns[index];
  if (column === undefined) return null;
  return column.isNow ? null : column.closeS;
}

/** The column on view: the selected close, or the NOW column when none is. */
function selectedOf(column: GridColumn, selectedCloseS: number | null): boolean {
  return selectedCloseS === null ? column.isNow : column.closeS === selectedCloseS;
}

/** Whether a cell's span holds the selected column. */
function spanSelected(
  columns: readonly GridColumn[],
  cell: GridCell,
  selectedCloseS: number | null,
): boolean {
  return columns
    .slice(cell.start, cell.start + cell.span)
    .some((column) => selectedOf(column, selectedCloseS));
}

/** The mockup's three answer rows under the separator (`:813`, `:819`). */
const ANSWER_ROWS: readonly string[] = ['fusion', 'bias 4H', 'bias 30m'];

/** The separator sits between the specialists and the answer rows (`:629-631`). */
const SEPARATOR_AFTER = 'candles';

function Cell({
  cell,
  answer,
  selected,
  onSelect,
}: {
  cell: GridCell;
  answer: boolean;
  selected: boolean;
  onSelect: () => void;
}) {
  const style = { gridColumn: `span ${cell.span}` };
  if (cell.vote === null || cell.aria === null) return <div style={style} />;
  return (
    <button
      type="button"
      className={markClass(cell.vote, answer, selected)}
      style={style}
      aria-label={cell.aria}
      onClick={onSelect}
    >
      {cell.vote}
    </button>
  );
}

export function CycleGrid({
  model,
  grain,
  onGrain,
  selectedCloseS,
  onSelect,
}: {
  model: Model;
  grain: Grain;
  onGrain: (grain: Grain) => void;
  selectedCloseS: number | null;
  onSelect: (closeS: number | null) => void;
}) {
  const scroller = useRef<HTMLDivElement | null>(null);
  // The newest column is the one the trader came for, so the scroller opens at its end.
  useEffect(() => {
    const el = scroller.current;
    if (el !== null) el.scrollLeft = el.scrollWidth;
  }, [grain]);

  return (
    <section className="itl-panel" aria-label="Cycles">
      <div className="itl-hd">
        <h2>Cycles</h2>
        <Seg ariaLabel="Cycle frame" options={GRAINS} value={grain} onChange={onGrain} />
        <span className="itl-grow" />
        <span className="itl-muted">{model.spanLine}</span>
      </div>
      <div className="itl-bd">
        <div className="itl-tlwrap" ref={scroller}>
          <div className="itl-tl">
            <div className="itl-lab" />
            {model.dayGroups.map((day) => (
              <div key={day.label} className="itl-day" style={{ gridColumn: `span ${day.span}` }}>
                {day.label}
              </div>
            ))}
            <div className="itl-lab">close · NY</div>
            {model.columns.map((column, i) => {
              const selected = selectedOf(column, selectedCloseS);
              return (
                <button
                  key={column.closeS}
                  type="button"
                  className={`itl-hr${column.isNow ? ' itl-now' : ''}${selected ? ' itl-sel' : ''}`}
                  aria-label={column.aria}
                  aria-pressed={selected}
                  onClick={() => onSelect(closeOf(model.columns, i))}
                >
                  {column.label}
                </button>
              );
            })}
            {model.rows.map((row) => {
              const answer = ANSWER_ROWS.includes(row.label);
              return (
                <Fragment key={row.label}>
                  <div className={answer ? 'itl-lab itl-ans' : 'itl-lab'}>{row.label}</div>
                  {row.cells.map((cell) => (
                    <Cell
                      key={`${row.label}-${cell.start}`}
                      cell={cell}
                      answer={answer}
                      selected={spanSelected(model.columns, cell, selectedCloseS)}
                      onSelect={() => onSelect(closeOf(model.columns, cell.start))}
                    />
                  ))}
                  {row.label === SEPARATOR_AFTER && <div className="itl-sepr" />}
                </Fragment>
              );
            })}
          </div>
        </div>
        <div className="itl-legend">
          {LEGEND.map((entry) => (
            <span key={entry.word}>
              <i className={`${markClass(entry.vote, false, false)}${entry.wide === true ? ' itl-wide' : ''}`}>
                {entry.vote}
              </i>
              {entry.word}
            </span>
          ))}
        </div>
        <p className="itl-rule">{model.rule}</p>
        <dl className="itl-dl">
          <dt>Deferred in view</dt>
          <dd>{model.deferred.length === 0 ? 'none in view' : model.deferred.join(' · ')}</dd>
        </dl>
      </div>
    </section>
  );
}
