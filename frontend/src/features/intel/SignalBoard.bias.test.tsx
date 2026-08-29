/**
 * L2 step 5 of tasks/bias-surface-plan-2026-08-28.md: the emission row.
 *
 * F14 is what the first three arms fail on today. An emission carries no lifecycle, so
 * `derivedStatus` hands back its wire status unchanged, the board's three-way filter drops
 * it into ACTIVE - WAITING, and the strip counts it as a live trade. It is not one, and it
 * never becomes one.
 *
 * Every arm drives the real `parseSignalCard` over the wire shape `EpisodeEmission.to_signal()`
 * produces, so a drift at either end lands here rather than in a hand-written card literal.
 */

import { afterEach, describe, expect, it } from 'vitest';
import { act } from '@testing-library/react';
import { useSignalStore } from '../../store/signals';
import { useOverlaySettingsStore, withOverlayDefaults } from '../../store/overlaySettings';
import { renderShell, createFakeDataSource } from '../../test/shellHarness';
import { parseSignalCard } from './signalCard';
import { EMPTY_RANGE } from './useSignalRange';
import { SignalBoard } from './SignalBoard';
import { IntelPage } from './IntelPage';

/** `to_signal()` plus the `status: EMISSION` the serializer synthesises for a row with none. */
function emission(extra: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    signal_id: 'GC-BIAS-1',
    instrument: 'GCQ6',
    signal_type: 'LONG',
    // F12: the producer hardcodes this tier and the real reading is `conviction`.
    confidence: 'LOW',
    timestamp: 1_780_000_000,
    status: 'EMISSION',
    bias_reasoning: 'long case 0.71, up from 0.48',
    episode_emission: true,
    episode_type: 'RESOLVED_HOLD',
    confirming_at: '2026-08-28T09:14:00',
    level_price: 3408.5,
    conviction: 0.71,
    conviction_threshold: 0.6,
    ...extra,
  };
}

/** An ordinary live signal, so no arm can pass by hiding every card on the board. */
function signal(extra: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    signal_id: 'SIG-1',
    instrument: 'GCQ6',
    signal_type: 'SHORT',
    confidence: 'MEDIUM',
    timestamp: 1_780_000_100,
    entry_price: 2650,
    targets: [{ label: 'T1', price: 2640, hit: false }],
    stop_loss: 2655,
    status: 'ACTIVE',
    bias_reasoning: '',
    ...extra,
  };
}

function seed(rows: Record<string, unknown>[]) {
  const cards = rows.map((r) => {
    const c = parseSignalCard(r);
    if (c === null) throw new Error('parseSignalCard returned null');
    return c;
  });
  useSignalStore.setState({ byProduct: { gc: cards } });
}

function board() {
  return renderShell(
    <SignalBoard
      product="gc"
      events={new Map()}
      decimals={1}
      ctx={{ mode: 'LIVE' }}
      onCtxChange={() => {}}
      range={EMPTY_RANGE}
    />,
    { ds: createFakeDataSource() },
  );
}

/** The accessible name of a column group, resolved through `aria-labelledby` as an AT would. */
function groupName(col: Element): string {
  const id = col.getAttribute('aria-labelledby');
  if (id === null) return '';
  return col.ownerDocument.getElementById(id)?.textContent ?? '';
}

/** The one column whose accessible name starts with `label`. */
function column(container: HTMLElement, label: string): Element | undefined {
  return [...container.querySelectorAll('.sig-col')].find((c) => groupName(c).startsWith(label));
}

/** A strip Chip's value with its `k` label stripped ("ACTIVE1" -> "1"). */
function chipValue(container: HTMLElement, key: string): string {
  const chip = [...container.querySelectorAll('.chip')].find(
    (c) => c.querySelector('.k')?.textContent === key,
  );
  if (!chip) throw new Error(`chip "${key}" not found`);
  return (chip.textContent ?? '').replace(key, '');
}

/** The one switch both surfaces read (§4.5). */
function showBias(on: boolean) {
  useOverlaySettingsStore.getState().setGear('gc', 'pinsGear', { bias: on });
}

afterEach(() => {
  useSignalStore.setState({ byProduct: {} });
  // Reset to the DEFAULTS, never to a hardcoded false: writing false here is what makes the
  // "off by default" arm read its own reset and pass whatever the default actually is.
  useOverlaySettingsStore.setState({
    byProduct: { gc: withOverlayDefaults(), es: withOverlayDefaults(), nq: withOverlayDefaults() },
  });
});

describe('an emission is not a live trade', () => {
  it('the ACTIVE column holds the signal and not the emission', () => {
    seed([emission(), signal()]);
    const { container } = board();
    const active = column(container, 'ACTIVE');
    expect(active).toBeDefined();
    const ids = [...active!.querySelectorAll('.sig-card')].map((c) => c.textContent ?? '');
    expect(ids).toHaveLength(1);
    expect(ids[0]).toContain('2650');
  });

  it('the emission sits in its own BIAS group', () => {
    showBias(true);
    seed([emission(), signal()]);
    const { container } = board();
    const bias = column(container, 'BIAS');
    expect(bias).toBeDefined();
    expect(bias!.getAttribute('role')).toBe('group');
    expect(bias!.querySelectorAll('.sig-card')).toHaveLength(1);
  });

  it('the BIAS group is absent when nothing was emitted, so the board is unchanged', () => {
    // Switched ON, so this pins the group on CONTENT rather than passing on the switch.
    showBias(true);
    seed([signal()]);
    const { container } = board();
    expect(column(container, 'BIAS')).toBeUndefined();
    expect(container.querySelectorAll('.sig-col')).toHaveLength(3);
  });

  it('the strip counts the signal only, and the emission is not an outcome either', async () => {
    seed([emission(), signal()]);
    const { container } = renderShell(<IntelPage />, {
      ds: createFakeDataSource(),
      product: { active: 'gc', section: 'intel' },
    });
    await act(async () => {});

    expect(chipValue(container, 'ACTIVE')).toBe('1');
    // Not terminal either: excluding it from ACTIVE by calling it HIT would be a worse bug.
    expect(chipValue(container, 'LAST OUTCOME')).toBe('—');
  });
});

describe('the routing key is `episode_emission`, never the status', () => {
  // Both arms hold `episode_emission` and `status` apart. Every other arm in this file sets
  // them together, so a split rewritten to read the status stays green across all of them.
  it('routes on the key even when the wire status is a lifecycle one', () => {
    showBias(true);
    // Realistic rather than contrived: `_signal_status` returns an explicit status first
    // (serializers.py:531-533), so a stored EMISSION row carrying one arrives exactly here.
    seed([emission({ status: 'ACTIVE' })]);
    const { container } = board();
    expect(column(container, 'BIAS')?.querySelectorAll('.sig-card')).toHaveLength(1);
    expect(column(container, 'ACTIVE')?.querySelectorAll('.sig-card')).toHaveLength(0);

    // The card's own three branches read the key too. Asserting placement alone leaves each
    // of them free to route on the status, which is a mutant that survived the first pass.
    const card = container.querySelector('.sig-card');
    expect(card?.querySelector('.sig-meter')).not.toBeNull();
    expect(card?.textContent).toContain('BIAS');
    const labels = [...(card?.querySelectorAll('.sig-levels span') ?? [])].map((s) => s.textContent);
    expect(labels).toEqual(['LEVEL']);
  });

  it('the strip counts on the key too, so a lifecycle status cannot re-arm it', async () => {
    seed([emission({ status: 'ACTIVE' }), signal()]);
    const { container } = renderShell(<IntelPage />, {
      ds: createFakeDataSource(),
      product: { active: 'gc', section: 'intel' },
    });
    await act(async () => {});
    expect(chipValue(container, 'ACTIVE')).toBe('1');
  });

  it('a truthy non-true key is not an emission, so it stays in the lifecycle', () => {
    showBias(true);
    seed([emission({ episode_emission: 'yes' })]);
    const { container } = board();
    expect(column(container, 'BIAS')).toBeUndefined();
    expect(column(container, 'ACTIVE')?.querySelectorAll('.sig-card')).toHaveLength(1);
  });
});

describe('the counters read the board, not the unsplit list', () => {
  // F-B2. A killzone with emissions and no AI signal is the common case here, and it
  // rendered three empty columns under a badge reading 2 with no empty state to explain
  // them, because both counters were left over `signals` when the split landed.
  it('a board holding only hidden emissions says so and counts zero', () => {
    seed([emission()]);
    const { container } = board();
    expect(container.querySelector('.empty h3')?.textContent).toMatch(/no signals yet/i);
    expect(container.querySelector('.badge')?.textContent).toBe('0');
    // The BIAS control still counts the hidden one, which is what makes it pressable.
    expect(container.querySelector('.sig-bias-n')?.textContent).toBe('1');
  });

  it('switching the group on brings both the badge and the board back', () => {
    showBias(true);
    seed([emission()]);
    const { container } = board();
    expect(container.querySelector('.empty')).toBeNull();
    expect(container.querySelector('.badge')?.textContent).toBe('1');
  });
});

describe('the emission card shows what an emission has', () => {
  it('carries a BIAS badge', () => {
    showBias(true);
    seed([emission()]);
    const { container } = board();
    const card = container.querySelector('.sig-card');
    expect(card?.textContent).toContain('BIAS');
    expect(card?.textContent).not.toContain('EMISSION');
  });

  it('has the level and no entry, stop, target or placeholder dash', () => {
    showBias(true);
    // Carrying a full trade geometry on purpose. The cells are removed by the emission KEY,
    // never by the prices being absent, and a fixture with no prices cannot tell the two
    // apart: it passes under a board that prints whatever price it is handed. L3 mutant M1.
    seed([
      emission({
        entry_price: 2650,
        stop_loss: 2655,
        targets: [{ label: 'T1', price: 2640, hit: false }],
      }),
    ]);
    const { container } = board();
    const card = container.querySelector('.sig-card');
    const labels = [...(card?.querySelectorAll('.sig-levels span') ?? [])].map((s) => s.textContent);
    // The level is the emission's whole geometry; the other three cells do not exist for it.
    expect(labels).toEqual(['LEVEL']);
    expect(card?.textContent).toContain('3408.5');
    // A dash reads as data that failed to arrive, which is why the cells are removed not blanked.
    expect(card?.textContent).not.toContain('—');
  });

  it('draws the conviction meter against the gate rather than the LOW tier', () => {
    showBias(true);
    seed([emission()]);
    const { container } = board();
    const card = container.querySelector('.sig-card');
    const fill = card?.querySelector<HTMLElement>('.sig-meter-fill');
    const gate = card?.querySelector<HTMLElement>('.sig-meter-gate');
    expect(fill?.style.width).toBe('71%');
    expect(gate?.style.left).toBe('60%');
    expect(card?.querySelector('.sig-meter')?.getAttribute('aria-label')).toBe(
      'conviction 71% against gate 60%',
    );
    expect(card?.textContent).not.toContain('LOW');
  });
});

describe('one switch, and the control says what is behind it', () => {
  it('is off by default, so the group is hidden until a trader asks for it', () => {
    seed([emission(), signal()]);
    const { container } = board();
    expect(column(container, 'BIAS')).toBeUndefined();
    expect(container.querySelector('.sig-bias-toggle')?.getAttribute('aria-pressed')).toBe('false');
  });

  it('counts what is hidden, so the control is not a switch onto nothing', () => {
    seed([emission(), signal()]);
    const { container } = board();
    // Read from the store slice, never from the rendered rows: with the group hidden there
    // are no rows to count, and a control reading zero is the one that never gets pressed.
    expect(container.querySelector('.sig-bias-n')?.textContent).toBe('1');
  });

  it('reveals the group when it is switched on', () => {
    showBias(true);
    seed([emission(), signal()]);
    const { container } = board();
    expect(column(container, 'BIAS')).toBeDefined();
    expect(container.querySelector('.sig-bias-toggle')?.getAttribute('aria-pressed')).toBe('true');
  });

  it('hiding the group does not put the emission back among the live trades', () => {
    seed([emission(), signal()]);
    const { container } = board();
    const active = column(container, 'ACTIVE');
    expect(active?.querySelectorAll('.sig-card')).toHaveLength(1);
  });
});
