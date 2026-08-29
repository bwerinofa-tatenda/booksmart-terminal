/**
 * MH2. The card is written imperatively, so what is pinned here is what the
 * WRITER puts in the host, not what a render produced: a React-state card would
 * pass a render assertion and fail the perf gate the split exists for.
 */

import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { createRef } from 'react';
import { render } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { MarkerInfoCard, writeMarkerCard, type MarkerCardContent } from './MarkerInfoCard';

function mount() {
  const ref = createRef<HTMLDivElement>();
  render(<MarkerInfoCard hostRef={ref} />);
  const host = ref.current;
  if (host === null) throw new Error('MarkerInfoCard rendered no host');
  return host;
}

const LARGE_BUY: MarkerCardContent = {
  accent: 'bull',
  label: 'LARGE BUY',
  rows: [[{ text: '33 contracts @ 7751.75' }]],
  time: '10:28:33',
};

/** The cluster card: two rows, three tones on the first (MH4's shape). */
const CLUSTER: MarkerCardContent = {
  accent: 'bull',
  label: 'STACK',
  rows: [
    [{ text: 'stack ' }, { text: '+180', tone: 'bull' }, { text: '  pull ' }, { text: '-40', tone: 'bear' }],
    [{ text: 'net ' }, { text: '+140', tone: 'bull' }, { text: '  ·  6 events' }],
  ],
  time: '10:28:33 to 10:31:02',
};

const rows = (host: HTMLElement) => [...host.querySelectorAll('.row')].map((r) => r.textContent);

describe('MarkerInfoCard', () => {
  it('is hidden with nothing written to it', () => {
    expect(mount().hidden).toBe(true);
  });

  it('shows the label, the detail row and the time', () => {
    const host = mount();
    writeMarkerCard(host, LARGE_BUY, { x: 10, y: 20 });

    expect(host.hidden).toBe(false);
    expect(host.querySelector('.lbl')?.textContent).toBe('LARGE BUY');
    expect(rows(host)).toEqual(['33 contracts @ 7751.75']);
    expect(host.querySelector('.t')?.textContent).toBe('10:28:33');
  });

  it('carries the accent tone on the card, so the bar colours from CSS alone', () => {
    const host = mount();
    writeMarkerCard(host, { ...LARGE_BUY, accent: 'bear', label: 'LARGE SELL' }, { x: 0, y: 0 });
    expect(host.dataset.tone).toBe('bear');
  });

  /*
   * F5 (MH phase review). The arm above pins the tone the bar colours FROM and
   * nothing pinned the bar itself: `bar` appeared in this file only inside a test
   * name. Both properties here are load-bearing under `.mkcard { display: flex }` --
   * the class is what `.mkcard .bar` selects for its 3px width, and the ORDER is the
   * whole of what puts it on the leading edge rather than after the text.
   *
   * The element's TAG is deliberately not asserted. `<i>` and `<span>` style
   * identically under a class selector, so pinning it would refuse a harmless change
   * without protecting anything.
   */
  it('puts the accent bar first, which is what places it on the leading edge', () => {
    const host = mount();
    writeMarkerCard(host, LARGE_BUY, { x: 0, y: 0 });
    expect(host.children).toHaveLength(2);
    expect(host.children[0].className).toBe('bar');
    expect(host.children[1].className).toBe('body');
  });

  it('gives each span its own tone, so one row can carry three colours', () => {
    const host = mount();
    writeMarkerCard(host, CLUSTER, { x: 0, y: 0 });

    expect(rows(host)).toEqual(['stack +180  pull -40', 'net +140  ·  6 events']);
    const first = [...host.querySelectorAll('.row')][0].querySelectorAll('span');
    expect([...first].map((s) => s.dataset.tone)).toEqual([undefined, 'bull', undefined, 'bear']);
  });

  it('writes the position it is handed, and does not place the card itself', () => {
    const host = mount();
    writeMarkerCard(host, LARGE_BUY, { x: 143, y: 88 });
    expect(host.style.left).toBe('143px');
    expect(host.style.top).toBe('88px');
  });

  it('adds the time line only when there is a time', () => {
    // MH7 made `time` optional and nothing pinned the guard, so an unconditional
    // append survived a mutation pass. A level is a price that persists rather than a
    // thing that happened, and the failure is an empty line under every band card.
    const host = mount();
    const { time: _t, ...LEVEL } = LARGE_BUY;
    writeMarkerCard(host, { ...LEVEL, label: 'SUPPORT' }, { x: 0, y: 0 });
    expect(host.querySelector('.t')).toBeNull();

    writeMarkerCard(host, LARGE_BUY, { x: 0, y: 0 });
    expect(host.querySelector('.t')?.textContent).toBe('10:28:33');
  });

  // L3 step 11. Same shape as the two guards above, and for the same reason: an
  // unconditional append is what a mutation pass found surviving on `time`, and the meter
  // is worse than an empty line because an empty BAR reads as a conviction of zero.
  it('adds the meter only when there is one', () => {
    const host = mount();
    writeMarkerCard(host, LARGE_BUY, { x: 0, y: 0 });
    expect(host.querySelector('.mk-meter')).toBeNull();

    writeMarkerCard(host, { ...LARGE_BUY, meter: { value: 0.71, gate: 0.6, tone: 'bear' } }, { x: 0, y: 0 });
    const meter = host.querySelector('.mk-meter');
    expect(meter?.getAttribute('data-tone')).toBe('bear');
    // Percentages, so the bar is laid out by the browser rather than by a pixel width
    // this code would have to recompute on every resize.
    expect(meter?.querySelector<HTMLElement>('.mk-meter-fill')?.style.width).toBe('71%');
    expect(meter?.querySelector<HTMLElement>('.mk-meter-gate')?.style.left).toBe('60%');
  });

  it('adds the note line only when there is a note', () => {
    const host = mount();
    writeMarkerCard(host, LARGE_BUY, { x: 0, y: 0 });
    expect(host.querySelector('.note')).toBeNull();

    writeMarkerCard(host, { ...LARGE_BUY, note: 'INVALIDATED' }, { x: 0, y: 0 });
    expect(host.querySelector('.note')?.textContent).toBe('INVALIDATED');
  });

  it('REPLACES the previous content rather than appending to it', () => {
    // The failure this catches is a card that grows a row every hover. It reads
    // correct on the first mark and is wrong from the second one on, which is
    // exactly the case a single-write test never reaches.
    const host = mount();
    writeMarkerCard(host, CLUSTER, { x: 0, y: 0 });
    writeMarkerCard(host, LARGE_BUY, { x: 0, y: 0 });

    expect(rows(host)).toEqual(['33 contracts @ 7751.75']);
    expect(host.querySelectorAll('.lbl')).toHaveLength(1);
    expect(host.querySelectorAll('.t')).toHaveLength(1);
  });

  it('hides on a null write and keeps nothing hittable behind', () => {
    const host = mount();
    writeMarkerCard(host, LARGE_BUY, { x: 0, y: 0 });
    writeMarkerCard(host, null, null);

    expect(host.hidden).toBe(true);
    expect(rows(host)).toEqual([]);
  });
});

describe('MarkerInfoCard styling', () => {
  // Asserted against the stylesheet TEXT because vitest loads no CSS, so
  // `getComputedStyle` cannot see a rule from a file. Same instrument as
  // `theme/uiScale.cssContract.test.ts`, and the same reason: the rule is
  // load-bearing and invisible to every render test.
  const css = readFileSync(join(process.cwd(), 'src/features/chart/chart.css'), 'utf8');

  it('takes no pointer events, so the card can never eat a click meant for the canvas', () => {
    const rule = /\.mkcard\s*\{([^}]*)\}/.exec(css);
    expect(rule).not.toBeNull();
    expect(rule?.[1]).toMatch(/pointer-events:\s*none/);
  });

  it('positions absolutely, inside the chart wrap rather than the page', () => {
    const rule = /\.mkcard\s*\{([^}]*)\}/.exec(css);
    expect(rule?.[1]).toMatch(/position:\s*absolute/);
  });

  // The rule above is `display: flex` at author origin, so it beats the UA sheet's
  // `[hidden] { display: none }` and the `hidden` attribute stops hiding anything. No
  // render test can catch that: jsdom 29 answers `none` for `.mkcard[hidden]` either
  // way, because it parses the author rule but does not model cascade origin (MH9 C1).
  it('hides when the `hidden` attribute is set, which `display: flex` would otherwise beat', () => {
    const rule = /\.mkcard\[hidden\]\s*\{([^}]*)\}/.exec(css);
    expect(rule).not.toBeNull();
    expect(rule?.[1]).toMatch(/display:\s*none/);
  });
});
