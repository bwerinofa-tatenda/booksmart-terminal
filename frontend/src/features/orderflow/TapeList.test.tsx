import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';
import { fireEvent, render } from '@testing-library/react';
import { setVirtualViewport, restoreVirtualViewport } from '../../test/virtualViewport';
import { TapeList } from './TapeList';
import type { TapeEvent } from './tapeEvent';

// jsdom reports 0 for offsetHeight/offsetWidth; @tanstack/react-virtual measures
// the scroll element via those, so give it a viewport to virtualize against.
beforeAll(setVirtualViewport);
afterAll(restoreVirtualViewport);

const T0 = 1_704_067_200;

function row(over: Partial<TapeEvent> = {}): TapeEvent {
  return {
    id: 'r0',
    kind: 'ABSORPTION',
    ts: T0,
    px: 2650,
    size: 100,
    side: 'BUY',
    badgeLabel: 'ABSORB',
    badgeVariant: 'bull',
    detail: 'impact 1.20',
    bold: false,
    ftOrig: null,
    terminal: null,
    ...over,
  };
}

function synth(count: number): TapeEvent[] {
  return Array.from({ length: count }, (_, i) => row({ id: `r${i}`, ts: T0 - i, detail: `row ${i}` }));
}

/** Cell class to the header label that sits above it. The pairing IS the contract. */
const TRACKS = [
  ['tp-ts', 'TIME'],
  ['tp-badge', 'EVENT'],
  ['tp-side', 'SIDE'],
  ['tp-px', 'PRICE'],
  ['tp-size', 'SIZE'],
  ['tp-detail', 'DETAIL'],
  ['tp-locate', ''],
] as const;

describe('TapeList — virtualization + locate', () => {
  it('5000 rows: only a small window is in the DOM, full height is reserved', () => {
    const { container } = render(<TapeList events={synth(5000)} decimals={1} onLocate={() => undefined} />);
    const rendered = container.querySelectorAll('.tp-row').length;
    expect(rendered).toBeGreaterThan(0);
    expect(rendered).toBeLessThan(200); // virtualized — never all 5000
    // total scroll height reserved for all rows (5000 × 28px)
    const rows = container.querySelector('.tp-rows') as HTMLElement;
    expect(rows.style.height).toBe(`${5000 * 28}px`);
  });

  it('empty state when there are no events', () => {
    const { container } = render(<TapeList events={[]} decimals={1} onLocate={() => undefined} />);
    expect(container.querySelector('.tp-row')).toBeNull();
    expect(container.textContent).toContain('no events');
  });

  it('Locate button fires onLocate with the row ts', () => {
    const onLocate = vi.fn();
    const { container } = render(<TapeList events={synth(3)} decimals={1} onLocate={onLocate} />);
    const btn = container.querySelector('.tp-locate') as HTMLButtonElement;
    fireEvent.click(btn);
    expect(onLocate).toHaveBeenCalledWith(T0); // newest row ts
  });
});

describe('TapeList — the column header', () => {
  it('names all six columns in the order the rows render them', () => {
    const { container } = render(<TapeList events={synth(3)} decimals={1} onLocate={() => undefined} />);
    const head = container.querySelector('.tp-head');
    expect(head).not.toBeNull();
    // The trailing empty cell reserves the Locate track, so the header grid and
    // the row grid have the same column count and cannot drift out of line.
    expect([...(head?.children ?? [])].map((el) => el.textContent)).toEqual([
      'TIME', 'EVENT', 'SIDE', 'PRICE', 'SIZE', 'DETAIL', '',
    ]);
  });

  it('every row lays its cells out in the order the header names', () => {
    // The test above pins the HEADER's order and cannot see the row's, but CSS grid
    // places by DOM order, so a row whose cells run in a different sequence renders
    // every price under SIDE with nothing failing. Read both sequences off the DOM.
    const { container } = render(<TapeList events={synth(3)} decimals={1} onLocate={() => undefined} />);
    const headLabels = [...container.querySelectorAll('.tp-head > *')].map((el) => el.textContent ?? '');
    for (const r of container.querySelectorAll('.tp-row')) {
      const rowLabels = [...r.children].map((el) => TRACKS.find(([cls]) => el.classList.contains(cls))?.[1]);
      expect(rowLabels).toEqual(headLabels);
    }
  });

  it('is not itself counted as an event row', () => {
    const { container } = render(<TapeList events={synth(3)} decimals={1} onLocate={() => undefined} />);
    expect(container.querySelectorAll('.tp-row')).toHaveLength(3);
  });

  it('survives an empty tape, so the columns stay named', () => {
    // The header sits OUTSIDE the scroll region. Rendering it only alongside rows
    // would leave the empty state as an unlabelled box, which is the state the
    // page spends every weekend in.
    const { container } = render(<TapeList events={[]} decimals={1} onLocate={() => undefined} />);
    expect(container.querySelector('.tp-head')).not.toBeNull();
    // Assert the placement the comment claims: inside the scroller it would scroll
    // away with the rows, which is the whole reason it is a sibling.
    expect(container.querySelector('[data-testid="tape-scroll"] .tp-head')).toBeNull();
    expect(container.textContent).toContain('no events');
  });
});

describe('TapeList — screen-reader semantics', () => {
  it('exposes the visual grid as a table, so a bare number keeps its column name', () => {
    // The old row was one sentence, so a screen reader got the units with the
    // numbers. Columns move the labels into a separate element, and the roles are
    // the only thing that puts the two back together.
    const { container } = render(<TapeList events={synth(2)} decimals={1} onLocate={() => undefined} />);
    expect(container.querySelector('[role="table"]')).not.toBeNull();
    expect(container.querySelector('.tp-head')?.getAttribute('role')).toBe('row');
    expect(
      [...container.querySelectorAll('.tp-head > [role="columnheader"]')].map((el) => el.textContent),
    ).toEqual(['TIME', 'EVENT', 'SIDE', 'PRICE', 'SIZE', 'DETAIL']);
    expect(container.querySelector('.tp-rows')?.getAttribute('role')).toBe('rowgroup');
    const first = container.querySelector('.tp-row');
    expect(first?.getAttribute('role')).toBe('row');
    // Six cells, not seven: the Locate button stays a button, and the header's
    // matching track is the aria-hidden spacer.
    expect(first?.querySelectorAll('[role="cell"]')).toHaveLength(6);
  });
});

describe('TapeList — the cells the column split created', () => {
  it('SIDE renders the raw vocabulary, both BUY/SELL and LONG/SHORT', () => {
    // Not translated. `tapeFilter` aliases LONG to the BUY chip so the filter
    // selects it, but an episode is LONG on the tape, and printing BUY there
    // would show a direction in words the detector never used.
    const { container } = render(
      <TapeList
        events={[row({ id: 'a', side: 'BUY' }), row({ id: 'b', ts: T0 - 1, side: 'LONG' })]}
        decimals={1}
        onLocate={() => undefined}
      />,
    );
    expect([...container.querySelectorAll('.tp-side')].map((el) => el.textContent)).toEqual(['BUY', 'LONG']);
  });

  it('a side-less row renders an em dash rather than an empty cell', () => {
    const { container } = render(
      <TapeList events={[row({ side: null })]} decimals={1} onLocate={() => undefined} />,
    );
    expect(container.querySelector('.tp-side')?.textContent).toBe('—');
  });

  it('SIZE keeps the en-US separator the detail string used to pin', () => {
    // Moved here with the column. Dropping the explicit locale renders whatever
    // the reader's browser says, and `1.500` under de-DE is one and a half
    // contracts. Caught here because this host's locale is en-ZA.
    const { container } = render(
      <TapeList events={[row({ size: 1500 })]} decimals={1} onLocate={() => undefined} />,
    );
    expect(container.querySelector('.tp-size')?.textContent).toBe('1,500');
  });

  it('EVENT repeats its badge label as a hover title', () => {
    // Same reason as DETAIL below. The badge ellipsises inside the fixed 136px
    // track, and this label is the 18-character worst case the track was sized on.
    const { container } = render(
      <TapeList events={[row({ badgeLabel: 'LOADING_AGGRESSIVE' })]} decimals={1} onLocate={() => undefined} />,
    );
    const badge = container.querySelector('.tp-badge');
    expect(badge?.textContent).toBe('LOADING_AGGRESSIVE');
    expect(badge?.getAttribute('title')).toBe('LOADING_AGGRESSIVE');
  });

  it('DETAIL renders the normalizer string and repeats it as a hover title', () => {
    // The column ellipsises at its track width, so the full string has to stay
    // reachable without opening the chart.
    const detail = 'Δ−640 · LARGE · AT LEVEL';
    const { container } = render(
      <TapeList events={[row({ detail })]} decimals={1} onLocate={() => undefined} />,
    );
    const cell = container.querySelector('.tp-detail');
    expect(cell?.textContent).toBe(detail);
    expect(cell?.getAttribute('title')).toBe(detail);
  });
});
