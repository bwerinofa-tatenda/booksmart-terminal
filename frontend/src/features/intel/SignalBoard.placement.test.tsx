/**
 * SignalBoard "Placement" section + recipe chip (§5W2 P15). Asserts: all three
 * placement_path states render (PENDING / ACTIVE / TERMINAL); an absent key → NO section
 * (byte-identical vs the P9 card); every guard (zero planned-risk → no R; mfe 0 → no T1
 * capture; missing activation → "entry never touched"); the header recipe chip present/absent;
 * a mutated same-signal_id payload (grown MFE) updates the section newest-wins; and the P13
 * DecisionPanel tolerates the evolved Plan-4 decision shape (H5–H11 / P3/P4 / construction).
 */

import { afterEach, describe, expect, it } from 'vitest';
import { fireEvent } from '@testing-library/react';
import { type SignalCard, useSignalStore } from '../../store/signals';
import { renderShell, createFakeDataSource } from '../../test/shellHarness';
import { parseSignalCard } from './signalCard';
import { EMPTY_RANGE } from './useSignalRange';
import { SignalBoard } from './SignalBoard';

/** A coherent ACTIVE placement (LONG: min ≤ activation ≤ max; mfe=max−act, mae=act−min). */
const ACTIVE_PATH = {
  state: 'ACTIVE',
  emitted_at: '2026-07-16T13:00:00',
  activation_at: '2026-07-16T13:01:00',
  activation_price: 2650,
  entry_zone_low: 2649.9,
  entry_zone_high: 2650.1,
  min_price: 2647,
  max_price: 2665,
  mfe_points: 15,
  mae_points: 3,
  planned_risk_points: 10,
  t1_reward_points: 10,
  target_crosses: [
    { index: 0, planned_price: 2660, first_cross_at: '2026-07-16T13:10:00', first_cross_price: 2660 },
    { index: 1, planned_price: 2670, first_cross_at: null, first_cross_price: null },
  ],
  terminal_at: null,
  terminal_price: null,
  terminal_reason: null,
};

const PLAN4_DECISION = {
  emit: true,
  final_tier: 'MEDIUM',
  net: 4.5,
  gates: {
    H1: 'PASS', H2: 'PASS', H3: 'PASS', H4: 'PASS',
    H5: 'SKIPPED_DISABLED', H6: 'SKIPPED_DISABLED', H7: 'SKIPPED_DISABLED', H8: 'SKIPPED_DISABLED',
    H9: 'SKIPPED_DISABLED', H10: 'SKIPPED_DISABLED', H11: 'SKIPPED_DISABLED', B1: 'PASS',
  },
  components: { E1: 3, E3: 1.5, E4: 0.5, P1: -0.5, P2: 0, TRANSITION_ALIGN: 0, FRESH_FLOW: 0, UOA_CONFIRM: 0, P3: -1, P4: 0 },
  primary_reason: null,
  mode: 'shadow',
  construction: { selected_recipe_id: 'S3_TRAP_REVERSAL', recipe_status: 'PASS' },
  counterfactual_net: 3.5,
  counterfactual_tier: 'LOW',
  construction_would_block: false,
  construction_primary_reason: null,
};

function baseRaw(extra: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    signal_id: 'SIG-1',
    instrument: 'GCQ6',
    signal_type: 'LONG',
    confidence: 'MEDIUM',
    timestamp: 1_780_000_000,
    entry_price: 2650,
    targets: [
      { label: 'T1', price: 2660, hit: false },
      { label: 'T2', price: 2670, hit: false },
      { label: 'T3', price: 2680, hit: false },
    ],
    stop_loss: 2640,
    status: 'ACTIVE',
    bias_reasoning: '',
    ai_provider: 'anthropic',
    ai_model: 'claude',
    ...extra,
  };
}

function seed(raw: Record<string, unknown>) {
  const card = parseSignalCard(raw);
  if (card === null) throw new Error('parseSignalCard returned null');
  useSignalStore.setState({ byProduct: { gc: [card] } });
}

function board() {
  return renderShell(<SignalBoard
      product="gc"
      events={new Map()}
      decimals={1}
      ctx={{ mode: 'LIVE' }}
      onCtxChange={() => {}}
      range={EMPTY_RANGE}
    />, {
    ds: createFakeDataSource(),
  });
}

afterEach(() => useSignalStore.setState({ byProduct: {} }));

describe('Placement section — three states', () => {
  it('ACTIVE: badge, activation, excursion bar with MFE/MAE ticks + crossed target, numeric row', () => {
    seed(baseRaw({ placement_path: ACTIVE_PATH }));
    const { container } = board();
    const place = container.querySelector('.sig-place');
    expect(place).not.toBeNull();
    expect(place?.textContent).toContain('ACTIVE');
    expect(place?.textContent).toContain('entry 2650.0');
    // excursion bar ticks
    expect(container.querySelector('.pp-tick.pp-mfe')).not.toBeNull();
    expect(container.querySelector('.pp-tick.pp-mae')).not.toBeNull();
    expect(container.querySelector('.pp-target.crossed')).not.toBeNull(); // T1 ✓
    // numeric row: MFE 15.0 pts (1.5R) · MAE 3.0 pts · T1 capture 67%
    const nums = container.querySelector('.pp-nums')?.textContent ?? '';
    expect(nums).toContain('MFE 15.0 pts');
    expect(nums).toContain('(1.5R)');
    expect(nums).toContain('MAE 3.0 pts');
    expect(nums).toContain('T1 capture 67%');
  });

  it('PENDING: "entry never touched", no MFE/MAE ticks, "—" excursions', () => {
    seed(baseRaw({ placement_path: { state: 'PENDING_ENTRY', entry_zone_low: 2649.9, entry_zone_high: 2650.1 } }));
    const { container } = board();
    const place = container.querySelector('.sig-place');
    expect(place?.textContent).toContain('PENDING ENTRY');
    expect(place?.textContent).toContain('entry never touched');
    expect(container.querySelector('.pp-tick.pp-mfe')).toBeNull();
    expect(container.querySelector('.pp-nums')?.textContent).toContain('MFE — pts');
  });

  it('TERMINAL: "TERMINAL: {reason}" badge + terminal excursions', () => {
    seed(
      baseRaw({
        placement_path: {
          ...ACTIVE_PATH,
          state: 'TERMINAL',
          terminal_at: '2026-07-16T13:30:00',
          terminal_price: 2640,
          terminal_reason: 'STOP_HIT',
          min_price: 2640,
          mae_points: 10,
        },
      }),
    );
    const { container } = board();
    expect(container.querySelector('.sig-place')?.textContent).toContain('TERMINAL: STOP_HIT');
    expect(container.querySelector('.pp-tick.pp-mae')).not.toBeNull();
  });

  it('TERMINAL ENTRY_NOT_TOUCHED (never activated) → "entry never touched"', () => {
    seed(
      baseRaw({
        placement_path: {
          state: 'TERMINAL',
          terminal_reason: 'ENTRY_NOT_TOUCHED',
          entry_zone_low: 2649.9,
          entry_zone_high: 2650.1,
          activation_price: null,
        },
      }),
    );
    const { container } = board();
    const place = container.querySelector('.sig-place');
    expect(place?.textContent).toContain('TERMINAL: ENTRY_NOT_TOUCHED');
    expect(place?.textContent).toContain('entry never touched');
  });
});

describe('Placement section — absent-key byte identity + guards', () => {
  it('absent placement_path → NO Placement section (byte-identical vs P9)', () => {
    seed(baseRaw());
    const { container } = board();
    expect(container.querySelector('.sig-place')).toBeNull();
    expect(container.innerHTML).not.toContain('pp-');
    expect(container.innerHTML).not.toContain('sig-place');
    // the rest of the card still renders
    expect(container.querySelector('.sig-levels')).not.toBeNull();
  });

  it('planned_risk 0 → the R term is omitted', () => {
    seed(baseRaw({ placement_path: { ...ACTIVE_PATH, planned_risk_points: 0 } }));
    const nums = board().container.querySelector('.pp-nums')?.textContent ?? '';
    expect(nums).toContain('MFE 15.0 pts');
    expect(nums).not.toContain('R)');
  });

  it('planned_risk absent → the R term is omitted', () => {
    const noRisk: Record<string, unknown> = { ...ACTIVE_PATH };
    delete noRisk.planned_risk_points;
    seed(baseRaw({ placement_path: noRisk }));
    expect(board().container.querySelector('.pp-nums')?.textContent).not.toContain('R)');
  });

  it('mfe 0 → T1 capture renders "—" (no absurd ε magnitude), R shows 0.0R', () => {
    seed(baseRaw({ placement_path: { ...ACTIVE_PATH, mfe_points: 0, max_price: 2650 } }));
    const nums = board().container.querySelector('.pp-nums')?.textContent ?? '';
    expect(nums).toContain('T1 capture —'); // em-dash placeholder, consistent with MFE/MAE siblings
    expect(nums).not.toContain('T1 capture 0%'); // NOT a computed 0% / absurd ε magnitude
    expect(nums).toContain('(0.0R)');
  });

  it('unknown state → neutral badge with the raw string, still renders', () => {
    seed(baseRaw({ placement_path: { state: 'FUTURE_STATE' } }));
    expect(board().container.querySelector('.sig-place')?.textContent).toContain('FUTURE_STATE');
  });
});

describe('recipe chip (construction.selected_recipe_id)', () => {
  it('present in the decision JSON → header chip renders', () => {
    seed(baseRaw({ emission_decision: PLAN4_DECISION }));
    const chip = board().container.querySelector('.sig-recipe');
    expect(chip).not.toBeNull();
    expect(chip?.textContent).toBe('S3_TRAP_REVERSAL');
  });

  it('no construction → no recipe chip', () => {
    seed(baseRaw({ emission_decision: { emit: true, net: 4, gates: { H1: 'PASS' } } }));
    expect(board().container.querySelector('.sig-recipe')).toBeNull();
  });

  it('absent emission_decision → no recipe chip', () => {
    seed(baseRaw());
    expect(board().container.querySelector('.sig-recipe')).toBeNull();
  });
});

describe('DecisionPanel tolerates the evolved Plan-4 decision shape', () => {
  it('H5–H11 SKIPPED_DISABLED render as SKIP chips; P3 bar renders; no crash', () => {
    seed(baseRaw({ emission_decision: PLAN4_DECISION }));
    const { container } = board();
    fireEvent.click(container.querySelector('.sig-decision-toggle') as HTMLButtonElement);
    const panel = container.querySelector('.dec-panel');
    expect(panel).not.toBeNull();
    // all 12 gates render (H1..H4, H5..H11, B1)
    expect(panel?.querySelectorAll('.dec-gate')).toHaveLength(12);
    // the construction gates map to SKIP (SKIPPED_DISABLED → SKIP), not the "?" unknown
    expect(panel?.querySelectorAll('.dec-gate-skip').length).toBeGreaterThanOrEqual(7);
    expect(panel?.querySelector('.dec-gate-unknown')).toBeNull();
    // P3 (nonzero) renders as a component bar
    expect(panel?.textContent).toContain('P3');
  });
});

describe('mutable placement_path → newest-wins by signal_id', () => {
  it('a re-created same-signal_id payload with a grown MFE updates the section', () => {
    const first = parseSignalCard(baseRaw({ placement_path: { ...ACTIVE_PATH, mfe_points: 5, max_price: 2655 } }));
    const grown = parseSignalCard(baseRaw({ placement_path: { ...ACTIVE_PATH, mfe_points: 20, max_price: 2670 } }));
    if (first === null || grown === null) throw new Error('parseSignalCard returned null');
    const store = useSignalStore.getState();
    store.upsertCreated('gc', first as SignalCard);
    store.upsertCreated('gc', grown as SignalCard); // same id → replace, newest wins (no dedup drop)
    expect(useSignalStore.getState().byProduct.gc).toHaveLength(1);
    const nums = board().container.querySelector('.pp-nums')?.textContent ?? '';
    expect(nums).toContain('MFE 20.0 pts');
    expect(nums).not.toContain('MFE 5.0 pts');
  });
});
