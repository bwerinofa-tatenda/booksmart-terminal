import { describe, expect, it } from 'vitest';
import { applyNewsState, deriveSignalPins, resolveVp } from './useOverlayData';
import { createOverlayData } from './overlays/data';
import type { SignalCard } from '../../store/signals';
import type { ChartController } from './ChartController';
import type { MinuteBar, VisibleRange } from './engine/types';

const SESSION_VP = { poc: 100, vah: 101, val: 99, sessionHigh: 102, sessionLow: 98, priorDay: null, bins: [] };

function bar(time: number, price = 100): MinuteBar {
  return { time, open: price, high: price + 1, low: price - 1, close: price, volume: 10, bidVolume: 6, askVolume: 4 };
}

/** Minimal controller stub — resolveVp only reads getRawBars + getVisibleRange. */
function stub(bars: MinuteBar[], range?: VisibleRange): ChartController {
  return {
    getRawBars: () => bars,
    getVisibleRange: () =>
      range ?? { off: 0, cnt: bars.length, total: bars.length, fromTs: null, toTs: null, atLive: true },
  } as unknown as ChartController;
}

describe('resolveVp — non-SESSION lookback honesty (round-3 review #5)', () => {
  it('SESSION returns the backend profile, and asking for it is not a fallback', () => {
    const data = createOverlayData();
    data.vp = { ...SESSION_VP };
    expect(resolveVp(stub([]), data, 'SESSION')).toEqual({ vp: data.vp, fellBack: false, windowStart: null });
  });

  it('reports the fallback when there are NO loaded bars to derive from (#5a)', () => {
    const data = createOverlayData();
    data.vp = { ...SESSION_VP };
    data.vpBinWidth = 1;
    // With the newest-bar anchor a fixed window is empty ONLY when the buffer is empty.
    // D265 replaces the ` · SESSION` label suffix this used to carry: the fact is about
    // the window the trader asked for, so it is reported at the lookback control and not
    // on the three prices, which are the same prices either way.
    expect(resolveVp(stub([]), data, '4H')).toEqual({ vp: data.vp, fellBack: true, windowStart: null });
  });

  it('empty window with no session profile → no vp, and nothing was fallen back TO', () => {
    const data = createOverlayData(); // vp stays null
    data.vpBinWidth = 1;
    expect(resolveVp(stub([]), data, '4H')).toEqual({ vp: null, fellBack: false, windowStart: null });
  });

  it('reports the fallback on EVERY substituting branch, not only the empty window', () => {
    // One rule rather than three answers: a non-SESSION lookback that ends up handing back
    // `data.vp` has substituted, whatever made it substitute. Two of these branches used to
    // return a null marker, which is the silent fallback #5a was raised about, surviving in
    // the two cases the fix did not name.
    const data = createOverlayData();
    data.vp = { ...SESSION_VP };
    data.vpBinWidth = 1;
    const now = Math.floor(Date.now() / 1000);
    // VISIBLE with no resolved range: the span is unknown, so the window cannot be built.
    const noRange = resolveVp(stub([bar(now - 60)]), data, 'VISIBLE');
    expect(noRange.vp).toBe(data.vp);
    expect(noRange.fellBack).toBe(true);
    // Bars in the window, but no bin width, so the client profile cannot be computed.
    const noWidth = createOverlayData();
    noWidth.vp = { ...SESSION_VP };
    const noBins = resolveVp(stub([bar(now - 120), bar(now - 60)]), noWidth, '1H');
    expect(noBins.vp).toBe(noWidth.vp);
    expect(noBins.fellBack).toBe(true);
  });

  it('re-derives from loaded bars with the market CLOSED — window anchors to the newest bar, not now (round-4 FIX 5)', () => {
    const data = createOverlayData();
    data.vp = { ...SESSION_VP };
    data.vpBinWidth = 1;
    // Every bar is 2 days old (market closed since). A now-anchored 4H window would be
    // empty → silent SESSION fallback (the old bug). The newest-bar anchor derives a
    // real client profile from the loaded bars instead.
    const closedAt = Math.floor(Date.now() / 1000) - 2 * 24 * 3600;
    const controller = stub([bar(closedAt - 5 * 3600, 101), bar(closedAt - 60, 100), bar(closedAt, 99)]);
    const res = resolveVp(controller, data, '4H');
    expect(res.vp).not.toBeNull();
    expect(res.vp).not.toBe(data.vp); // client-computed, NOT the stale SESSION object
    expect(res.fellBack).toBe(false);
  });

  it('30M and 1H windows compute a client profile (round-4 FIX 5)', () => {
    const data = createOverlayData();
    data.vp = { ...SESSION_VP };
    data.vpBinWidth = 1;
    const now = Math.floor(Date.now() / 1000);
    const controller = stub([bar(now - 40 * 60, 101), bar(now - 20 * 60, 100), bar(now - 60, 99)]);
    for (const lb of ['30M', '1H'] as const) {
      const res = resolveVp(controller, data, lb);
      expect(res.vp).not.toBeNull();
      expect(res.vp).not.toBe(data.vp);
      expect(res.fellBack).toBe(false);
    }
  });

  it('SESSION restore returns the backend tracker snapshot after a non-SESSION lookback', () => {
    const data = createOverlayData();
    data.vp = { ...SESSION_VP };
    data.vpBinWidth = 1;
    const now = Math.floor(Date.now() / 1000);
    const controller = stub([bar(now - 120), bar(now - 60)]);
    expect(resolveVp(controller, data, '1H').vp).not.toBe(data.vp); // client-computed
    expect(resolveVp(controller, data, 'SESSION')).toEqual({ vp: data.vp, fellBack: false, windowStart: null }); // restored
  });

  it('recomputes a client profile, no fallback, when the window has bars', () => {
    const data = createOverlayData();
    data.vp = { ...SESSION_VP };
    data.vpBinWidth = 1;
    const now = Math.floor(Date.now() / 1000);
    // An older bar reaches back past the 4H window, so the window is fully covered and the
    // client profile is computed off it: nothing is substituted and `fellBack` stays false.
    // (This used to read "APPROX, not PARTIAL/SESSION", naming the three-valued provenance
    // marker R6 deleted; `resolveVp` returns no marker at all now.)
    const controller = stub([bar(now - 5 * 3600), bar(now - 120), bar(now - 60)]);
    const res = resolveVp(controller, data, '4H');
    expect(res.vp).not.toBeNull();
    expect(res.vp).not.toBe(data.vp); // client-computed, not the session object
    expect(res.fellBack).toBe(false);
  });

  it('VISIBLE computes over the visible span', () => {
    const data = createOverlayData();
    data.vp = { ...SESSION_VP };
    data.vpBinWidth = 1;
    const range: VisibleRange = { off: 0, cnt: 3, total: 3, fromTs: 1000, toTs: 1120, atLive: true };
    const res = resolveVp(stub([bar(1000), bar(1060), bar(1120)], range), data, 'VISIBLE');
    expect(res.vp).not.toBeNull();
    expect(res.fellBack).toBe(false);
    expect(res.windowStart).toBe(1000); // line-extent anchor = the visible span start
  });

  it('fixed lookbacks report windowStart = newest bar - lookback (line-extent anchor)', () => {
    const data = createOverlayData();
    data.vp = { ...SESSION_VP };
    data.vpBinWidth = 1;
    const now = Math.floor(Date.now() / 1000);
    const controller = stub([bar(now - 5 * 3600), bar(now - 120), bar(now - 60)]);
    const res = resolveVp(controller, data, '4H');
    expect(res.windowStart).toBe(now - 60 - 4 * 3600);
  });
});

/**
 * L3 step 8. The routing that decides which chart surface a stored card reaches.
 *
 * Asserted from the POSITIVE side and with a finite `entryPrice` on the emission,
 * because the negative half alone is already true today: the null-price guard drops
 * an emission before it can be drawn (F6), so a test of only that half is green for
 * the wrong reason and survives the mutant that maps `level_price` into `entryPrice`.
 */
/** `EpisodeEmission.reasoning`'s real three-line shape: the changelog, the confirming
 *  limb, then the conviction against its gate. Kept verbatim because the card prints it
 *  rather than recomposing it, so a paraphrase here would not pin what a trader reads. */
const EMISSION_NARRATIVE = [
  'short case 0.71, up from 0.58: RESOLVED_HOLD at 3408 (+0.10), FLOW_DELTA (+0.03)',
  'Confirmed by RESOLVED_HOLD held at 3408, 600s old.',
  'Conviction 0.71 against a 0.60 threshold.',
].join('\n');

describe('deriveSignalPins — an emission is a separate surface, not a signal', () => {
  function card(over: Partial<SignalCard> = {}): SignalCard {
    return {
      signalId: 'a',
      instrument: 'GCZ6',
      signalType: 'LONG',
      confidence: 0.6,
      timestamp: 1_780_000_000,
      entryPrice: 2650,
      targets: [],
      stopLoss: null,
      status: 'ACTIVE',
      biasReasoning: '',
      aiProvider: '',
      aiModel: '',
      hasEmissionDecision: false,
      emissionDecision: undefined,
      declaredConfidence: null,
      placementPath: undefined,
      episodeEmission: false,
      levelPrice: null,
      conviction: null,
      convictionThreshold: null,
      ...over,
    };
  }

  const emission = (over: Partial<SignalCard> = {}) =>
    card({
      signalId: 'BIAS-1',
      signalType: 'SHORT',
      episodeEmission: true,
      levelPrice: 3408,
      conviction: 0.71,
      convictionThreshold: 0.6,
      biasReasoning: EMISSION_NARRATIVE,
      ...over,
    });

  it('routes an emission to bias and keeps it OUT of signals, price or no price', () => {
    // The finite price is the whole point of this arm. An emission carries none today,
    // so a fixture leaving it null would pass against the existing null guard alone and
    // would prove nothing about the routing key.
    const withPrice = deriveSignalPins([emission({ entryPrice: 3408 })]);
    expect(withPrice.signals).toEqual([]);
    expect(withPrice.bias).toHaveLength(1);

    const withoutPrice = deriveSignalPins([emission({ entryPrice: null })]);
    expect(withoutPrice.signals).toEqual([]);
    expect(withoutPrice.bias).toHaveLength(1);
  });

  it('carries the emission geometry, and never a price', () => {
    const [mark] = deriveSignalPins([emission()]).bias;
    expect(mark).toEqual({
      ts: 1_780_000_000,
      code: 'BIAS-1',
      side: 'S',
      conviction: 0.71,
      threshold: 0.6,
      levelPrice: 3408,
      reasoning: EMISSION_NARRATIVE,
    });
    // H7: `levelPrice` is its own field. Mapping it onto a pin price is the one edit
    // that puts a bias mark in the price field at a level, which 4.1 leg 3 forbids.
    expect(mark).not.toHaveProperty('price');
  });

  it('drops an emission whose side is neither LONG nor SHORT', () => {
    // F6. The card resolves three ways (`SignalBoard.tsx` sideOf) and the pin resolved
    // two, so anything not exactly SHORT drew as a LONG bias rather than not drawing.
    // Latent: production emits only LONG and SHORT, so nothing looks wrong today.
    const out = deriveSignalPins([emission({ signalType: 'NEUTRAL' })]);
    expect(out.bias).toEqual([]);
    expect(out.signals).toEqual([]);
  });

  it('keeps a LONG emission on the long side', () => {
    // The control for the arm above: the fix is "skip the unknown", not "skip the
    // ones that are not SHORT", and only a positive side arm separates the two.
    const [mark] = deriveSignalPins([emission({ signalType: 'LONG' })]).bias;
    expect(mark.side).toBe('B');
  });

  it('leaves an ordinary signal on the signal surface', () => {
    const out = deriveSignalPins([card()]);
    expect(out.bias).toEqual([]);
    expect(out.signals).toEqual([{ ts: 1_780_000_000, price: 2650, dir: 'B', invalidated: false }]);
  });

  it('drops an ordinary signal whose side is neither LONG nor SHORT', () => {
    // G2, and this ternary is the last fail-open on the surface. `signalType` is the raw
    // wire string and `signalCard.ts` misses to '', so a payload without the field drew a
    // LONG arrow at a real entry price: a direction the producer never gave. The triangle
    // IS the direction and has no neutral form, which is F6's reason for the capsule.
    expect(deriveSignalPins([card({ signalType: 'NEUTRAL' })]).signals).toEqual([]);
    expect(deriveSignalPins([card({ signalType: '' })]).signals).toEqual([]);
  });

  it('keeps a SHORT signal on the short side', () => {
    // The control for the arm above: the fix is "skip the unknown", not "skip whatever
    // is not LONG", and only a positive short arm separates the two.
    const [pin] = deriveSignalPins([card({ signalType: 'SHORT' })]).signals;
    expect(pin.dir).toBe('S');
  });

  it('drops a priceless NON-emission from both surfaces', () => {
    // The control that pins the routing key. A pre-lifecycle AI signal also lacks a
    // price, so an implementation routing on `entryPrice === null` would turn one into
    // a bias mark and would still pass every arm above.
    const out = deriveSignalPins([card({ entryPrice: null })]);
    expect(out.signals).toEqual([]);
    expect(out.bias).toEqual([]);
  });
});

/**
 * NEWS_STATE is an authoritative snapshot, so the handler REPLACES the news list
 * rather than merging into it. That is the whole difference from every other
 * overlay domain on this hook, all of which are rings with dedup: an econ event
 * that leaves the 14-day window, or a headline the scraper supersedes, has to
 * disappear from the chart on the next frame, and a merge cannot express that.
 */
describe('applyNewsState — the snapshot replaces, it does not accumulate', () => {
  const econ = {
    key: '2026-08-26|16:30|USD|core pce price index m/m',
    name: 'Core PCE Price Index m/m',
    country: 'USD',
    ts: 1_787_000_000,
    actual: '0.3%',
    forecast: '0.1%',
    previous: '0.2%',
  };
  const headline = { key: 'https://x/1', title: 'Fed holds', ts: 1_786_999_000 };

  it('maps an econ row and a headline row onto one list', () => {
    const data = createOverlayData();
    applyNewsState(data, { events: [econ], headlines: [headline] });

    expect(data.news).toEqual([
      {
        kind: 'econ',
        key: econ.key,
        name: 'Core PCE Price Index m/m',
        country: 'USD',
        ts: 1_787_000_000,
        actual: '0.3%',
        forecast: '0.1%',
        previous: '0.2%',
      },
      {
        kind: 'headline',
        key: 'https://x/1',
        name: 'Fed holds',
        country: null,
        ts: 1_786_999_000,
        actual: null,
        forecast: null,
        previous: null,
      },
    ]);
  });

  it('drops the rows a later snapshot no longer carries', () => {
    const data = createOverlayData();
    applyNewsState(data, { events: [econ, { ...econ, key: 'stale', ts: 1_786_000_000 }], headlines: [headline] });
    expect(data.news).toHaveLength(3);

    applyNewsState(data, { events: [econ], headlines: [] });

    expect(data.news.map((n) => n.key)).toEqual([econ.key]);
  });

  it('carries a released actual through on the SAME key, without duplicating the mark', () => {
    // The common case rather than an edge one: an event is published scheduled and
    // then republished with its print, under the natural key it already had.
    const data = createOverlayData();
    applyNewsState(data, { events: [{ ...econ, actual: null }], headlines: [] });
    applyNewsState(data, { events: [econ], headlines: [] });

    expect(data.news).toHaveLength(1);
    expect(data.news[0].actual).toBe('0.3%');
  });

  it('skips a row with no key or no usable ts, and survives a missing list', () => {
    const data = createOverlayData();
    applyNewsState(data, {
      events: [{ ...econ, key: '' }, { ...econ, key: 'no-ts', ts: null }],
      headlines: 'not a list',
    });
    expect(data.news).toEqual([]);

    applyNewsState(data, {});
    expect(data.news).toEqual([]);
  });

  it('reads an absent econ field as absent rather than as an empty print', () => {
    // `actual: null` is what drives the scheduled/no-print states downstream, so a
    // field coerced to '' would render a release that never happened.
    const data = createOverlayData();
    applyNewsState(data, { events: [{ key: 'k', name: 'CPI', country: 'EUR', ts: 1 }], headlines: [] });

    expect(data.news[0]).toEqual({
      kind: 'econ',
      key: 'k',
      name: 'CPI',
      country: 'EUR',
      ts: 1,
      actual: null,
      forecast: null,
      previous: null,
    });
  });

  it('marks a Medium row for the lesser mark, and no other row', () => {
    // The mark is what draws a release smaller and keeps its card from calling a print
    // due. A row with no level comes from an older server and stays a High tablet.
    const data = createOverlayData();
    applyNewsState(data, {
      events: [
        { ...econ, key: 'medium', impact: 2 },
        { ...econ, key: 'high', impact: 3 },
        { ...econ, key: 'no level' },
        { ...econ, key: 'null level', impact: null },
      ],
      headlines: [headline],
    });

    expect(data.news.map((n) => [n.key, n.medium === true])).toEqual([
      ['medium', true],
      ['high', false],
      ['no level', false],
      ['null level', false],
      [headline.key, false],
    ]);
  });
});
