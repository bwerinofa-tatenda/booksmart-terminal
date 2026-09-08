import { describe, expect, it } from 'vitest';
import {
  TAPE_KINDS,
  TAPE_KIND_LABEL,
  normalizeTapeEvent,
  sortTapeNewestFirst,
  type TapeEvent,
  type TapeKind,
} from './tapeEvent';

const D = 1; // GC decimals

/** normalize + assert non-null (the no-non-null-assertion lint rule bans `!`). */
function norm(kind: TapeKind, raw: Record<string, unknown>, decimals = D): TapeEvent {
  const ev = normalizeTapeEvent(kind, raw, decimals);
  if (ev === null) throw new Error(`expected a TapeEvent for ${kind}`);
  return ev;
}

describe('normalizeTapeEvent — the six v1 wire shapes + D-H9 dedup ids', () => {
  it('ABSORPTION: ts=timestamp, px=price_level, size=volume, id=timestamp+price_level+side, side color', () => {
    const ev = norm('ABSORPTION', {
      timestamp: 1000,
      price_level: 2650.5,
      volume: 900,
      side: 'BUY',
      price_impact: 1.25,
    });
    expect(ev.ts).toBe(1000);
    expect(ev.px).toBe(2650.5);
    expect(ev.size).toBe(900);
    expect(ev.id).toBe('1000+2650.5+BUY');
    expect(ev.badgeVariant).toBe('bull');
    expect(ev.badgeLabel).toBe('ABSORB');
    // The kind, side, size and price each have their own column now, so DETAIL
    // is the remainder and must not restate any of them.
    expect(ev.detail).toBe('impact 1.25');
  });

  it('SWEEP: same shape, SELL → bear', () => {
    const ev = norm('SWEEP', {
      timestamp: 1001,
      price_level: 2649,
      volume: 500,
      side: 'SELL',
      price_impact: 2,
    });
    expect(ev.id).toBe('1001+2649+SELL');
    expect(ev.badgeVariant).toBe('bear');
    expect(ev.detail).toBe('impact 2.00');
  });

  it('LARGE_TRADE: id=trade_id, bold when volume ≥ 3×threshold', () => {
    const big = norm('LARGE_TRADE', {
      ts: 2000, price: 2651, volume: 1500, side: 'BUY', threshold: 400, trade_id: 'LT99',
    });
    expect(big.id).toBe('LT99');
    expect(big.size).toBe(1500);
    expect(big.bold).toBe(true); // 1500 ≥ 3×400=1200
    expect(big.detail).toBe('≥400');

    const small = norm('LARGE_TRADE', {
      ts: 2001, price: 2651, volume: 100, side: 'BUY', threshold: 40, trade_id: 'LT100',
    });
    expect(small.bold).toBe(false); // 100 < 120

    // Four figures deliberately: the threshold is the only separated number left
    // in this file now that size renders in its own column, and 'en-US' is
    // explicit because this host's locale is en-ZA, which groups with a narrow
    // no-break space. Dropping the locale dies here and would be silently
    // equivalent on a US CI box. The SIZE cell's own pin moved to TapeList.
    const wide = norm('LARGE_TRADE', {
      ts: 2002, price: 2651, volume: 5000, side: 'BUY', threshold: 1200, trade_id: 'LT101',
    });
    expect(wide.detail).toBe('≥1,200');
  });

  it('LARGE_TRADE_FT: px=—, size=volume_total, id=originating_trade_id+stage, ftOrig set', () => {
    const ev = norm('LARGE_TRADE_FT', {
      ts: 3000, side: 'SELL', stage: '5m', volume_total: 320, originating_trade_id: 'LT77',
    });
    expect(ev.px).toBeNull();
    expect(ev.size).toBe(320);
    expect(ev.id).toBe('LT77+5m');
    expect(ev.ftOrig).toBe('LT77');
    expect(ev.detail).toBe('5m · from #LT77');
  });

  it('LIQUIDITY_MARKER: size=|volume_delta|, id=timestamp+price_level+event_type, BULLISH→bull + AT LEVEL', () => {
    const ev = norm('LIQUIDITY_MARKER', {
      timestamp: 4000, price_level: 2648, event_type: 'STACKING', side: 'BUY',
      volume_delta: -640, size_bucket: 'LARGE', at_key_level: true,
      implication: 'BULLISH', marker_state: 'DEFENDED_LEVEL', distance_ticks: 2,
    });
    expect(ev.size).toBe(640); // abs
    expect(ev.id).toBe('4000+2648+STACKING');
    expect(ev.badgeVariant).toBe('bull'); // implication
    expect(ev.badgeLabel).toBe('STACKING');
    // The SIGN survives into DETAIL even though SIZE shows the same number. SIZE
    // is |volume_delta| because the MIN SIZE filter compares against it, so the
    // column cannot say whether liquidity was added or removed; Δ can.
    expect(ev.detail).toBe('Δ−640 · LARGE · AT LEVEL');

    const pull = norm('LIQUIDITY_MARKER', {
      timestamp: 4001, price_level: 2648, event_type: 'PULLING', side: 'SELL',
      volume_delta: 200, size_bucket: 'SMALL', at_key_level: false,
      implication: 'BEARISH', marker_state: 'PULL_UNFILLED', distance_ticks: 3,
    });
    expect(pull.badgeVariant).toBe('bear'); // implication
    expect(pull.detail).not.toContain('AT LEVEL');
  });

  it('LIQUIDITY_MARKER: badge colour comes from implication, not from stacking vs pulling', () => {
    // The absorption case the five-state doctrine exists for. Liquidity is being
    // pulled, but it is being pulled off a bid that keeps refilling at the touch,
    // so the producer reads it bullish. Colouring off event_type alone calls this
    // bearish, which is the opposite of what the tape says.
    const absorbed = norm('LIQUIDITY_MARKER', {
      timestamp: 4100, price_level: 2648, event_type: 'PULLING', side: 'BUY',
      volume_delta: -300, size_bucket: 'LARGE', at_key_level: true,
      implication: 'BULLISH', marker_state: 'ABSORPTION', distance_ticks: 1,
    });
    expect(absorbed.badgeVariant).toBe('bull');

    // A stack far from price that nobody is defending. Stacking, and the producer
    // calls it neutral, because distance decides before fill versus cancel does.
    const far = norm('LIQUIDITY_MARKER', {
      timestamp: 4101, price_level: 2660, event_type: 'STACKING', side: 'SELL',
      volume_delta: 900, size_bucket: 'LARGE', at_key_level: false,
      implication: 'NEUTRAL', marker_state: 'MAGNET_TARGET', distance_ticks: 40,
    });
    expect(far.badgeVariant).toBe('neut');

    // A payload with no implication at all colours neutral rather than guessing.
    const bare = norm('LIQUIDITY_MARKER', {
      timestamp: 4102, price_level: 2648, event_type: 'STACKING', side: 'BUY',
      volume_delta: 100, size_bucket: 'SMALL', at_key_level: false,
    });
    expect(bare.badgeVariant).toBe('neut');
  });

  it('LEVEL_REACTION: size-less, id=ts+level_price+state, terminal S1→bull/HELD S2→bear/BROKEN', () => {
    const held = norm('LEVEL_REACTION', {
      ts: 5000, level_price: 2650, tier: 'A', kind: 'TEST', state: 'S1_CONFIRMED',
      prev_state: 'TEST', outcome: 'HELD', naked: true,
    });
    expect(held.size).toBeNull(); // size-less
    expect(held.id).toBe('5000+2650+S1_CONFIRMED');
    expect(held.badgeVariant).toBe('bull');
    expect(held.terminal).toBe('HELD');
    // Unchanged by the column split: LEVEL_REACTION is side-less and size-less,
    // and its badge is the constant REACTION, so none of its detail moved out.
    expect(held.detail).toBe('TEST A · TEST→S1_CONFIRMED · HELD · NAKED');

    const broken = norm('LEVEL_REACTION', {
      ts: 5001, level_price: 2650, tier: 'B', kind: 'BREAK', state: 'S2_CONFIRMED',
      prev_state: 'TEST', outcome: null, naked: false,
    });
    expect(broken.badgeVariant).toBe('bear');
    expect(broken.terminal).toBe('BROKEN');
    expect(broken.detail).toBe('BREAK B · TEST→S2_CONFIRMED');

    const tracking = norm('LEVEL_REACTION', {
      ts: 5002, level_price: 2650, tier: 'C', kind: 'TEST', state: 'APPROACH',
      prev_state: null, outcome: null, naked: false,
    });
    expect(tracking.badgeVariant).toBe('neut');
    expect(tracking.terminal).toBeNull();
    expect(tracking.detail).toBe('TEST C · —→APPROACH');
  });

  it('returns null when id-critical fields are missing', () => {
    expect(normalizeTapeEvent('ABSORPTION', { price_level: 1, side: 'BUY' }, D)).toBeNull(); // no ts
    expect(normalizeTapeEvent('LARGE_TRADE', { ts: 1 }, D)).toBeNull(); // no trade_id
    expect(normalizeTapeEvent('LEVEL_REACTION', { ts: 1, level_price: 2 }, D)).toBeNull(); // no state
  });

  it('the id is stable across live vs history sources (decimals-independent)', () => {
    const live = norm('ABSORPTION', { timestamp: 1, price_level: 2650.5, volume: 5, side: 'BUY', price_impact: 0 }, 1);
    const hist = norm('ABSORPTION', { timestamp: 1, price_level: 2650.5, volume: 5, side: 'BUY', price_impact: 0 }, 2);
    expect(live.id).toBe(hist.id);
  });
});

/**
 * EPISODE, the seventh kind (§5 P6 step 4). The wire shape is
 * `websocket/serializers.serialize_episode` minus `eventType` for the live frame
 * and `history_api.normalize_pattern_episode_history` for the replayed one; the
 * two are field-identical on purpose, so one normalizer serves both.
 */
describe('normalizeTapeEvent — EPISODE, the seventh kind', () => {
  const OPENED = '2026-06-20T11:57:00+00:00';
  const RESOLVED = '2026-06-20T12:00:00+00:00';

  /** A resolved episode as it arrives, stamp already coerced to epoch seconds. */
  function episode(overrides: Record<string, unknown> = {}): Record<string, unknown> {
    return {
      ts: 6000,
      instrument: 'GCQ6',
      episode_type: 'STOP_RUN_RECLAIM',
      side: 'LONG',
      level_price: 2348,
      verdict: 'PROMOTED',
      opened_at: OPENED,
      duration_seconds: 180,
      session_bucket: 'NEW_YORK',
      instant_regime: 'TRENDING_LONG',
      confirmed_regime: 'DRIFT_LONG',
      transitions: [
        ['SWEPT', OPENED],
        ['RECLAIMED', RESOLVED],
      ],
      ...overrides,
    };
  }

  it('EPISODE is a tape kind and carries a rail label', () => {
    expect(TAPE_KINDS).toContain('EPISODE');
    expect(TAPE_KIND_LABEL.EPISODE).toBe('EPISODE');
  });

  it('PROMOTED LONG: bull, badge is the episode_type, size-less, id=ts+level+type', () => {
    const ev = norm('EPISODE', episode());
    expect(ev.ts).toBe(6000);
    expect(ev.px).toBe(2348);
    expect(ev.size).toBeNull(); // size-less → always passes the MIN SIZE filter
    expect(ev.side).toBe('LONG');
    expect(ev.id).toBe('6000+2348+STOP_RUN_RECLAIM');
    expect(ev.badgeLabel).toBe('STOP_RUN_RECLAIM');
    expect(ev.badgeVariant).toBe('bull');
    expect(ev.terminal).toBeNull();
    expect(ev.bold).toBe(false);
    // episode_type is the badge and side/price are columns, so DETAIL keeps only
    // the verdict, the duration and the phase chain.
    expect(ev.detail).toBe('PROMOTED · 3m00s · SWEPT→RECLAIMED');
  });

  it('PROMOTED SHORT → bear', () => {
    const ev = norm('EPISODE', episode({ side: 'SHORT', episode_type: 'FAILED_BREAKOUT' }));
    expect(ev.badgeVariant).toBe('bear');
    expect(ev.id).toBe('6000+2348+FAILED_BREAKOUT');
  });

  it('INVALIDATED and EXPIRED are neutral whatever the side', () => {
    // episodes/events.py rules that INVALIDATED "counts against the pattern" —
    // against the pattern, not in favour of the other side. Painting an
    // invalidated LONG bear would read as a short signal the detector never gave.
    for (const side of ['LONG', 'SHORT']) {
      expect(norm('EPISODE', episode({ side, verdict: 'INVALIDATED' })).badgeVariant).toBe('neut');
      expect(norm('EPISODE', episode({ side, verdict: 'EXPIRED' })).badgeVariant).toBe('neut');
    }
  });

  it('the colour rule is the EPISODE one, not the shared BUY/SELL one', () => {
    // The control. `sideVariant` regexes buy/sell, and `side` here is LONG/SHORT,
    // so reusing it would return neut for every episode ever emitted — a whole
    // tape kind rendered grey, looking deliberate. Same payload side through a
    // kind that DOES use the shared rule, to prove the difference is the rule.
    expect(norm('EPISODE', episode({ side: 'LONG' })).badgeVariant).toBe('bull');
    const shared = norm('ABSORPTION', {
      timestamp: 6000, price_level: 2348, volume: 10, side: 'LONG', price_impact: 0,
    });
    expect(shared.badgeVariant).toBe('neut');
  });

  it('a sub-minute episode reports seconds; an absent duration is an em dash', () => {
    expect(norm('EPISODE', episode({ duration_seconds: 45 })).detail).toContain('· 45s ·');
    expect(norm('EPISODE', episode({ duration_seconds: 3661 })).detail).toContain('· 61m01s ·');
    expect(norm('EPISODE', episode({ duration_seconds: null })).detail).toContain('· — ·');
    // ON the boundary, not either side of it. 45 and 3661 bracket the `< 60`
    // branch without ever evaluating it, so relaxing it to `<= 60` renders a
    // one-minute episode as `60s` and survives the whole suite. One minute is an
    // ordinary duration for a stop-run reclaim.
    expect(norm('EPISODE', episode({ duration_seconds: 60 })).detail).toContain('· 1m00s ·');
  });

  it('an absent or empty phase chain renders an em dash rather than throwing', () => {
    expect(norm('EPISODE', episode({ transitions: [] })).detail).toMatch(/· —$/);
    expect(norm('EPISODE', episode({ transitions: null })).detail).toMatch(/· —$/);
    expect(norm('EPISODE', episode({ transitions: 'nonsense' })).detail).toMatch(/· —$/);
  });

  it('a chain with malformed ELEMENTS drops them rather than rendering "null"', () => {
    // The three arms above are all caught by `!Array.isArray(raw)` or by the
    // empty array, so none of them reaches the per-element filter. That filter
    // is the reason the redundant `raw.length === 0` clause was deleted at
    // 8903929a, so it has to be pinned on the case its docstring claims: drop
    // the filter and `['junk']` renders the literal string `null` into a
    // trader-visible field.
    expect(norm('EPISODE', episode({ transitions: ['junk'] })).detail).toMatch(/· —$/);
    expect(norm('EPISODE', episode({ transitions: [['SWEPT', OPENED], 'junk'] })).detail)
      .toMatch(/· SWEPT$/);
  });

  it('returns null when id-critical fields are missing', () => {
    expect(normalizeTapeEvent('EPISODE', episode({ ts: undefined }), D)).toBeNull();
    expect(normalizeTapeEvent('EPISODE', episode({ level_price: undefined }), D)).toBeNull();
    expect(normalizeTapeEvent('EPISODE', episode({ episode_type: undefined }), D)).toBeNull();
  });

  it('the id is stable across live vs history (decimals-independent)', () => {
    expect(norm('EPISODE', episode(), 1).id).toBe(norm('EPISODE', episode(), 2).id);
  });
});

describe('sortTapeNewestFirst', () => {
  it('orders by ts descending', () => {
    const rows = [{ ts: 1 }, { ts: 3 }, { ts: 2 }] as TapeEvent[];
    expect(sortTapeNewestFirst(rows).map((r) => r.ts)).toEqual([3, 2, 1]);
  });
});
