import { describe, expect, it } from 'vitest';
import { normalizeTapeEvent, sortTapeNewestFirst, type TapeEvent, type TapeKind } from './tapeEvent';

const D = 1; // GC decimals

/** normalize + assert non-null (the no-non-null-assertion lint rule bans `!`). */
function norm(kind: TapeKind, raw: Record<string, unknown>, decimals = D): TapeEvent {
  const ev = normalizeTapeEvent(kind, raw, decimals);
  if (ev === null) throw new Error(`expected a TapeEvent for ${kind}`);
  return ev;
}

describe('normalizeTapeEvent — the six wire shapes + D-H9 dedup ids', () => {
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
    expect(ev.fields).toBe('ABSORB BUY · 900 @ 2650.5 · impact 1.25');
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
    expect(ev.fields).toBe('SWEEP SELL · 500 @ 2649.0 · impact 2.00');
  });

  it('LARGE_TRADE: id=trade_id, bold when volume ≥ 3×threshold', () => {
    const big = norm('LARGE_TRADE', {
      ts: 2000, price: 2651, volume: 150, side: 'BUY', threshold: 40, trade_id: 'LT99',
    });
    expect(big.id).toBe('LT99');
    expect(big.size).toBe(150);
    expect(big.bold).toBe(true); // 150 ≥ 3×40=120
    expect(big.fields).toBe('BUY 150 @ 2651.0 (≥40)');

    const small = norm('LARGE_TRADE', {
      ts: 2001, price: 2651, volume: 100, side: 'BUY', threshold: 40, trade_id: 'LT100',
    });
    expect(small.bold).toBe(false); // 100 < 120
  });

  it('LARGE_TRADE_FT: px=—, size=volume_total, id=originating_trade_id+stage, ftOrig set', () => {
    const ev = norm('LARGE_TRADE_FT', {
      ts: 3000, side: 'SELL', stage: '5m', volume_total: 320, originating_trade_id: 'LT77',
    });
    expect(ev.px).toBeNull();
    expect(ev.size).toBe(320);
    expect(ev.id).toBe('LT77+5m');
    expect(ev.ftOrig).toBe('LT77');
    expect(ev.fields).toBe('FT 5m · SELL 320 (from #LT77)');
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
    expect(ev.fields).toBe('STACKING BUY · Δ−640 · LARGE · AT LEVEL');

    const pull = norm('LIQUIDITY_MARKER', {
      timestamp: 4001, price_level: 2648, event_type: 'PULLING', side: 'SELL',
      volume_delta: 200, size_bucket: 'SMALL', at_key_level: false,
      implication: 'BEARISH', marker_state: 'PULL_UNFILLED', distance_ticks: 3,
    });
    expect(pull.badgeVariant).toBe('bear'); // implication
    expect(pull.fields).not.toContain('AT LEVEL');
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
    expect(held.fields).toBe('TEST A · TEST→S1_CONFIRMED · HELD · NAKED');

    const broken = norm('LEVEL_REACTION', {
      ts: 5001, level_price: 2650, tier: 'B', kind: 'BREAK', state: 'S2_CONFIRMED',
      prev_state: 'TEST', outcome: null, naked: false,
    });
    expect(broken.badgeVariant).toBe('bear');
    expect(broken.terminal).toBe('BROKEN');
    expect(broken.fields).toBe('BREAK B · TEST→S2_CONFIRMED');

    const tracking = norm('LEVEL_REACTION', {
      ts: 5002, level_price: 2650, tier: 'C', kind: 'TEST', state: 'APPROACH',
      prev_state: null, outcome: null, naked: false,
    });
    expect(tracking.badgeVariant).toBe('neut');
    expect(tracking.terminal).toBeNull();
    expect(tracking.fields).toBe('TEST C · —→APPROACH');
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

describe('sortTapeNewestFirst', () => {
  it('orders by ts descending', () => {
    const rows = [{ ts: 1 }, { ts: 3 }, { ts: 2 }] as TapeEvent[];
    expect(sortTapeNewestFirst(rows).map((r) => r.ts)).toEqual([3, 2, 1]);
  });
});
