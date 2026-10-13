import { describe, expect, it, vi } from 'vitest';
import type { Mock } from 'vitest';
import { fireEvent, render, screen, within } from '@testing-library/react';
import type { BiasInput, BiasView } from '../intelView';
import { biasView } from '../intelView';
import type { BiasFrame } from '../wording';
import { fullRun, leanRun, NOW_S, NY_CAL, NY_OPEN, onDemandRun } from '../testFixtures';
import type { OutlookRun, OutlookRunLean } from './outlookRun';
import { normalizeLeanRun, normalizeRun } from './outlookRun';
import { BiasCard } from './BiasCard';

/** The 11:00 New York close both default rows are for. */
const CLOSE_S = 1_790_953_200;

type Status = 'idle' | 'loading' | 'done' | 'error';

interface Props {
  frame: BiasFrame;
  view: BiasView;
  run: OutlookRun | null;
  runStatus: Status;
  listStatus: Status;
  symbol: string;
  contract: string;
  onFrame: Mock;
  onGenerate: Mock;
  onFamily: Mock;
}

interface Over {
  row?: Record<string, unknown>;
  onDemandAtS?: number;
  runs?: Record<string, unknown>[];
  view?: Partial<BiasInput>;
  props?: Partial<Props>;
}

/** The lean row the view reads: the scheduled one, or a run on demand. */
function leanWire(o: Over): Record<string, unknown> {
  const base = o.onDemandAtS === undefined ? leanRun(7, '30m', CLOSE_S) : onDemandRun(7, '30m', o.onDemandAtS);
  return { ...base, ...o.row };
}

/** The full row the card draws: the same lean fields, plus the answer and the facts. */
function fullWire(o: Over): Record<string, unknown> {
  const onDemand = o.onDemandAtS === undefined ? {} : onDemandRun(7, '30m', o.onDemandAtS);
  return { ...fullRun(7, '30m', CLOSE_S), ...onDemand, ...o.row };
}

function propsOf(o: Over): Required<Props> {
  // The default list carries the previous half-hour's run too: at NOW_S the card's
  // overdue clock has already visited it, the way the chime-lead cadence arranges it.
  const held = o.runs ?? [leanWire(o), leanRun(8, '30m', 1_790_951_400)];
  const runs = held.map((row) => normalizeLeanRun(row)).filter((run): run is OutlookRunLean => run !== null);
  return {
    frame: '30m',
    view: biasView({
      cal: NY_CAL,
      nowS: NOW_S,
      frame: '30m',
      runs,
      selectedCloseS: null,
      generating: null,
      generatingSinceMs: null,
      busyFrame: null,
      requestFailed: false,
      phase: 'open',
      ...o.view,
    }),
    run: normalizeRun(fullWire(o)),
    runStatus: 'done',
    listStatus: 'done',
    symbol: 'GC',
    contract: 'GCZ6',
    onFrame: vi.fn(),
    onGenerate: vi.fn(),
    onFamily: vi.fn(),
    ...o.props,
  };
}

function draw(over: Over = {}) {
  const props = propsOf(over);
  const { rerender } = render(<BiasCard {...props} />);
  return {
    card: screen.getByRole('region', { name: 'Bias' }),
    frames: screen.getByRole('group', { name: 'Bias frame' }),
    statusLine: () => screen.getByRole('status'),
    onFrame: props.onFrame,
    onGenerate: props.onGenerate,
    onFamily: props.onFamily,
    redraw: (o: Over) => rerender(<BiasCard {...propsOf(o)} />),
  };
}

/** The fold whose button names it, found by the word in its own name. */
function fold(word: string): HTMLElement {
  return screen.getByRole('button', { name: new RegExp(word) });
}

describe('BiasCard', () => {
  it('the head names the product, the contract and the two frames', () => {
    const { frames } = draw();
    expect(screen.getByRole('heading', { name: 'BIAS' })).toBeInTheDocument();
    expect(screen.getByText('GC')).toBeInTheDocument();
    expect(screen.getByText('GCZ6')).toBeInTheDocument();
    expect(within(frames).getByRole('button', { name: '30m▲' })).toHaveAttribute(
      'aria-pressed',
      'true',
    );
    expect(within(frames).getByRole('button', { name: '4H' })).toHaveAttribute(
      'aria-pressed',
      'false',
    );
  });

  it('a click on a frame asks for it', () => {
    const { frames, onFrame } = draw();
    fireEvent.click(within(frames).getByRole('button', { name: '4H' }));
    expect(onFrame).toHaveBeenCalledWith('4h');
  });

  describe('the contract chip follows the run shown', () => {
    it("the run's own contract", () => {
      draw({ row: { contract: 'GCV6' } });
      expect(screen.getByText('GCV6')).toBeInTheDocument();
      expect(screen.queryByText('GCZ6')).not.toBeInTheDocument();
    });

    it('the prop, with no run', () => {
      draw({ runs: [], props: { run: null, runStatus: 'idle' } });
      expect(screen.getByText('GCZ6')).toBeInTheDocument();
    });
  });

  describe('the card says what its frame reads', () => {
    it('the 30m frame', () => {
      const { card } = draw();
      expect(card).toHaveTextContent(
        'The last closed 30m candle carries the answer, with 15m, 1h and 4h around it.',
      );
    });

    it('the 4h frame', () => {
      const { card } = draw({
        runs: [],
        view: { frame: '4h' },
        props: { frame: '4h', run: null, runStatus: 'idle' },
      });
      expect(card).toHaveTextContent(
        'The last closed 4h candle carries the answer, with 1h and day around it.',
      );
    });
  });

  describe('the session and day frames', () => {
    /** The card on `frame`, drawing the scheduled or on-demand row given. */
    function drawFrame(frame: 'session' | 'day', lean: Record<string, unknown>, over: Record<string, unknown> = {}) {
      return draw({
        runs: [{ ...lean, ...over }],
        view: { frame },
        props: { frame, run: normalizeRun({ ...fullRun(7, frame, NY_OPEN), ...lean, ...over }) },
      });
    }

    it('the switch offers four frames', () => {
      const { frames, onFrame } = draw();
      expect(within(frames).getAllByRole('button')).toHaveLength(4);
      fireEvent.click(within(frames).getByRole('button', { name: 'Session' }));
      expect(onFrame).toHaveBeenCalledWith('session');
      fireEvent.click(within(frames).getByRole('button', { name: 'Day' }));
      expect(onFrame).toHaveBeenCalledWith('day');
    });

    it('the session frame names its session and says what it reads', () => {
      const { card, statusLine, frames } = drawFrame('session', leanRun(7, 'session', NY_OPEN));
      expect(screen.getByText('New York session')).toBeInTheDocument();
      expect(card).toHaveTextContent(
        'The session that just closed carries the answer, with the day and the sessions before it around it.',
      );
      expect(statusLine()).toHaveTextContent('as of 15:02 SAST · at the New York open');
      expect(screen.getByText('Run at the New York open')).toBeInTheDocument();
      expect(within(frames).getByRole('button', { name: 'Session▲' })).toHaveAttribute(
        'aria-pressed',
        'true',
      );
    });

    it('the day frame says what it reads and promises no next run', () => {
      const { card, statusLine } = drawFrame('day', onDemandRun(7, 'day', 1_790_953_500));
      expect(screen.getByText('Day', { selector: '.itl-frame' })).toBeInTheDocument();
      expect(card).toHaveTextContent(
        'The trading day since the 18:00 New York open carries the answer, read through its sessions. It runs on demand only.',
      );
      expect(statusLine()).toHaveTextContent('as of 17:05 SAST · on demand');
      expect(card).not.toHaveTextContent('next run');
    });

    it('a scheduled session run with no valid answer names its open', () => {
      const { card } = drawFrame('session', leanRun(7, 'session', NY_OPEN), {
        status: 'no_answer',
        answer: null,
        permission: null,
        confidence: null,
      });
      expect(card).toHaveTextContent(
        'No valid answer at the New York open. The facts below are as of 15:02 SAST.',
      );
    });

    it('a scheduled session run that did not finish names its open', () => {
      const { card } = drawFrame('session', leanRun(7, 'session', NY_OPEN), {
        status: 'failed',
        answer: null,
        facts: null,
        error: null,
      });
      expect(card).toHaveTextContent(
        'The run at the New York open did not finish. There is no answer for this session.',
      );
    });
  });

  it('GENERATE NOW asks for a run', () => {
    const { onGenerate } = draw();
    const button = screen.getByRole('button', { name: 'GENERATE NOW' });
    expect(button).toBeEnabled();
    fireEvent.click(button);
    expect(onGenerate).toHaveBeenCalledTimes(1);
  });

  it('GENERATE NOW is off when the view says so', () => {
    const { statusLine } = draw({ view: { phase: 'closed' } });
    expect(screen.getByRole('button', { name: 'GENERATE NOW' })).toBeDisabled();
    expect(statusLine()).toHaveTextContent(
      'as of 17:02 SAST · after the 17:00 close · market closed',
    );
  });

  it('while a run is asked for, the button and the line say so', () => {
    const { statusLine } = draw({
      view: { generating: '30m', generatingSinceMs: (NOW_S - 7) * 1000 },
    });
    expect(screen.getByRole('button', { name: 'GENERATING…' })).toBeDisabled();
    expect(statusLine()).toHaveTextContent('Reading the tape and asking the model… 7s');
  });

  it('the status line and the next run are the view\'s', () => {
    const { card, statusLine } = draw();
    expect(statusLine()).toHaveTextContent('as of 17:02 SAST · after the 17:00 close');
    expect(card).toHaveTextContent('next run 17:29 SAST, in 12 min');
  });

  it('an answered run draws the verdict, the confidence, the since line and the summary', () => {
    draw();
    expect(screen.getByText('▲ Longs only')).toBeInTheDocument();
    expect(screen.getByText('confidence')).toBeInTheDocument();
    expect(screen.getByText('MEDIUM')).toBeInTheDocument();
    expect(screen.getByText('Longs only for 2 closes, since 16:32 SAST')).toBeInTheDocument();
    expect(screen.getByText('Buyers hold the 30m.')).toBeInTheDocument();
  });

  describe('the verdict follows the permission', () => {
    it('short', () => {
      draw({ row: { permission: 'SHORT' } });
      expect(screen.getByText('▼ Shorts only')).toBeInTheDocument();
    });

    it('none', () => {
      draw({ row: { permission: 'NONE' } });
      expect(screen.getByText('○ Stand aside')).toBeInTheDocument();
    });
  });

  it('the Reasoning fold is open and counts its parts', () => {
    draw();
    const button = fold('Reasoning');
    expect(button).toHaveAttribute('aria-expanded', 'true');
    expect(button).toHaveTextContent('1 for · 1 against · 1 would change it');
    expect(button).toHaveTextContent('HIDE');
    expect(screen.getByText('Reasons for')).toBeInTheDocument();
    expect(screen.getByText('Reasons against')).toBeInTheDocument();
    expect(screen.getByText('What would change it')).toBeInTheDocument();
    expect(screen.getByText('r1')).toBeInTheDocument();
    expect(screen.getByText('r2')).toBeInTheDocument();
    expect(screen.getByText('w1')).toBeInTheDocument();
  });

  it('a click closes a fold', () => {
    draw();
    const button = fold('Reasoning');
    fireEvent.click(button);
    expect(button).toHaveAttribute('aria-expanded', 'false');
    expect(button).toHaveTextContent('SHOW');
    expect(screen.queryByText('r1')).not.toBeInTheDocument();
  });

  it('the Facts fold is closed and counts the sheet', () => {
    draw();
    const button = fold('Facts');
    expect(button).toHaveAttribute('aria-expanded', 'false');
    expect(button).toHaveTextContent('3 on the fact sheet');
    expect(button).toHaveTextContent('SHOW');
    expect(screen.queryByText('f1')).not.toBeInTheDocument();
    fireEvent.click(button);
    const list = screen.getByRole('list', { name: 'Facts' });
    const items = within(list).getAllByRole('listitem');
    expect(items).toHaveLength(3);
    expect(items[0]).toHaveTextContent('C1');
    expect(items[0]).toHaveTextContent('UP');
    expect(items[0]).toHaveTextContent('f1');
    expect(items[1]).toHaveTextContent('F2');
    expect(items[1]).toHaveTextContent('NONE');
    expect(items[1]).toHaveTextContent('f2');
    expect(items[2]).toHaveTextContent('B1');
    expect(items[2]).toHaveTextContent('DOWN');
    expect(items[2]).toHaveTextContent('f3');
  });

  it('the byline and the disclaimer', () => {
    const { card } = draw();
    expect(
      screen.getByText(
        'via m-1 • FACTS for GC (GCZ6) on the 30m frame as of 2026-10-02 10:02 New York time',
      ),
    ).toBeInTheDocument();
    expect(card).toHaveTextContent(
      'Decision support only. Confidence measures how consistently the facts agree, not the chance of a winning trade.',
    );
  });

  it('a fact chip opens its fact', () => {
    const spy = vi.spyOn(Element.prototype, 'scrollIntoView');
    draw();
    expect(screen.getAllByRole('button', { name: 'Open fact C1' })).toHaveLength(2);
    expect(screen.getAllByRole('button', { name: 'Open fact B1' })).toHaveLength(1);
    fireEvent.click(screen.getByRole('button', { name: 'Open fact B1' }));
    expect(fold('Facts')).toHaveAttribute('aria-expanded', 'true');
    expect(spy).toHaveBeenCalledWith({ block: 'nearest' });
    expect(spy.mock.contexts[0]).toHaveTextContent('f3');
    spy.mockRestore();
  });

  it('a fact chip marks its family while the pointer or the focus is on it', () => {
    const { onFamily } = draw();
    const chip = screen.getByRole('button', { name: 'Open fact B1' });
    fireEvent.pointerEnter(chip);
    expect(onFamily).toHaveBeenCalledWith('B');
    fireEvent.pointerLeave(chip);
    expect(onFamily).toHaveBeenCalledWith(null);
    fireEvent.focus(chip);
    expect(onFamily).toHaveBeenCalledWith('B');
    fireEvent.blur(chip);
    expect(onFamily).toHaveBeenCalledWith(null);
  });

  it('the folds return to their defaults when another run is shown', () => {
    const { redraw } = draw();
    fireEvent.click(fold('Reasoning'));
    fireEvent.click(fold('Facts'));
    expect(fold('Reasoning')).toHaveAttribute('aria-expanded', 'false');
    expect(fold('Facts')).toHaveAttribute('aria-expanded', 'true');
    redraw({ row: leanRun(8, '30m', 1_790_951_400), view: { selectedCloseS: 1_790_951_400 } });
    expect(fold('Reasoning')).toHaveAttribute('aria-expanded', 'true');
    expect(fold('Facts')).toHaveAttribute('aria-expanded', 'false');
  });

  describe('a run with no valid answer says so and opens the facts', () => {
    const NO_ANSWER = { status: 'no_answer', answer: null, permission: null, confidence: null };

    it('a scheduled run', () => {
      const { card } = draw({ row: NO_ANSWER });
      expect(card).toHaveTextContent(
        'No valid answer for the 17:00 SAST close. The facts below are as of 17:02 SAST.',
      );
      expect(fold('Facts')).toHaveAttribute('aria-expanded', 'true');
      expect(screen.getByText('f1')).toBeInTheDocument();
      expect(screen.queryByRole('button', { name: /Reasoning/ })).not.toBeInTheDocument();
      expect(screen.queryByText('confidence')).not.toBeInTheDocument();
      expect(card).not.toHaveTextContent('Decision support only');
    });

    it('a run on demand', () => {
      const { card } = draw({ row: NO_ANSWER, onDemandAtS: 1_790_953_500 });
      expect(card).toHaveTextContent(
        'No valid answer on demand. The facts below are as of 17:05 SAST.',
      );
      expect(fold('Facts')).toHaveAttribute('aria-expanded', 'true');
      expect(screen.getByText('f1')).toBeInTheDocument();
      expect(screen.queryByRole('button', { name: /Reasoning/ })).not.toBeInTheDocument();
      expect(screen.queryByText('confidence')).not.toBeInTheDocument();
      expect(card).not.toHaveTextContent('Decision support only');
    });
  });

  it('a run that could not start shows its stored sentence', () => {
    const { card } = draw({
      row: {
        status: 'unavailable',
        answer: null,
        facts: null,
        error: 'The market is closed.',
        permission: null,
        confidence: null,
      },
    });
    expect(card).toHaveTextContent('The market is closed.');
    expect(screen.queryByRole('button', { name: /Facts/ })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Reasoning/ })).not.toBeInTheDocument();
  });

  describe('a run that did not finish says so', () => {
    const FAILED = { status: 'failed', answer: null, facts: null, error: null };

    it('a scheduled run', () => {
      const { card } = draw({ row: FAILED });
      expect(card).toHaveTextContent(
        'The run for the 17:00 SAST close did not finish. There is no answer for this close.',
      );
    });

    it('a run on demand', () => {
      const { card } = draw({ row: FAILED, onDemandAtS: 1_790_953_500 });
      expect(card).toHaveTextContent(
        'The run on demand did not finish. There is no answer from it.',
      );
    });
  });

  describe("with no run the card draws the view's words", () => {
    it('live', () => {
      const { card } = draw({ runs: [], props: { run: null, runStatus: 'idle' } });
      expect(card).toHaveTextContent('No 30m answer yet.');
    });

    it('at a past close', () => {
      const { card } = draw({
        runs: [],
        view: { selectedCloseS: 1_790_951_400 },
        props: { run: null, runStatus: 'idle' },
      });
      expect(card).toHaveTextContent('No stored answer for the 16:30 SAST close.');
    });
  });

  describe('while the list loads, and when its read fails', () => {
    it('loading', () => {
      const { card } = draw({
        runs: [],
        props: { run: null, runStatus: 'idle', listStatus: 'loading' },
      });
      expect(card).toHaveTextContent('loading the last answer…');
      expect(card).not.toHaveTextContent('No 30m answer yet.');
    });

    it('idle', () => {
      const { card } = draw({
        runs: [],
        props: { run: null, runStatus: 'idle', listStatus: 'idle' },
      });
      expect(card).toHaveTextContent('loading the last answer…');
      expect(card).not.toHaveTextContent('No 30m answer yet.');
    });

    it('error', () => {
      const { card } = draw({
        runs: [],
        props: { run: null, runStatus: 'idle', listStatus: 'error' },
      });
      expect(card).toHaveTextContent('bias query failed');
    });
  });

  describe('while the full run loads, and when its fetch fails', () => {
    it('loading', () => {
      const { card } = draw({ props: { run: null, runStatus: 'loading' } });
      expect(card).toHaveTextContent('loading the last answer…');
      expect(card).not.toHaveTextContent('Longs only');
    });

    it('error', () => {
      const { card } = draw({ props: { run: null, runStatus: 'error' } });
      expect(card).toHaveTextContent('bias query failed');
      expect(card).not.toHaveTextContent('Longs only');
    });
  });

  it('at a past close the card shows the stored run and cannot generate', () => {
    const { card, statusLine } = draw({
      row: leanRun(7, '30m', 1_790_951_400),
      view: { selectedCloseS: 1_790_951_400 },
    });
    expect(statusLine()).toHaveTextContent('as of 16:32 SAST · return to live to generate');
    expect(screen.getByRole('button', { name: 'GENERATE NOW' })).toBeDisabled();
    expect(card).not.toHaveTextContent('next run');
    expect(screen.getByText('Run on the 16:30 SAST close')).toBeInTheDocument();
  });
});
