import { describe, expect, it } from 'vitest';
import {
  nestedDegradeVariants,
  omitKey,
  withUnknownKey,
} from '../services/mock/fixtures/degraded';
import { buildEvent } from '../services/mock/fixtures/events';
import { seededStream } from '../services/mock/prng';
import {
  parseCobBalance,
  parseCobBins,
  parseCobRegime,
  parseDeltaTimeframes,
  parseHvns,
  parseLadderBuckets,
  parsePriorDay,
  parseProductFacts,
  parseRegimeAnchors,
  parseRegimeTimeframes,
  parseServerFacts,
} from './guards';

/* -- valid nested samples pulled from the normal fixture builders ---------- */

function ev(type: Parameters<typeof buildEvent>[0]): Record<string, unknown> {
  return buildEvent(type, 'gc', seededStream('gc', String(type)));
}
const hello = ev('HELLO');
const validProduct = hello.product as Record<string, unknown>;
const validServer = hello.server as Record<string, unknown>;
const validDeltaTfs = ev('DELTA').timeframes as Record<string, unknown>;
const validBuckets = ev('OPTIONS_LADDER').buckets as Record<string, unknown>;
const cob = ev('COB_SNAPSHOT');
const validBalance = cob.balance as Record<string, unknown>;
const validRegime = cob.regime as Record<string, unknown>;
const validBins = cob.bins as unknown[];
const vp = ev('VOLUME_PROFILE');
const validHvns = vp.hvns as unknown[];
const validPriorDay = vp.prior_day as Record<string, unknown>;

const INVALID_NON_OBJECTS = [undefined, null, 'x', 5, true] as const;

describe('strict object guards → null on absent/wrong-type; valid on extra key', () => {
  const strict: [string, (v: unknown) => unknown, Record<string, unknown>, string][] = [
    ['parseProductFacts', parseProductFacts, validProduct, 'tick_size'],
    ['parseServerFacts', parseServerFacts, validServer, 'ws_contract'],
    ['parsePriorDay', parsePriorDay, validPriorDay, 'poc'],
  ];

  for (const [name, guard, valid, requiredKey] of strict) {
    it(`${name} — full §4.8 degrade matrix`, () => {
      const m = nestedDegradeVariants(valid, requiredKey);
      expect(guard(valid)).not.toBeNull(); // baseline valid
      expect(guard(m.missingObject)).toBeNull();
      expect(guard(m.missingKey)).toBeNull(); // required key gone → whole shape null
      expect(guard(m.nullValue)).toBeNull();
      expect(guard(m.wrongScalar)).toBeNull();
      expect(guard(m.emptyArray)).toBeNull(); // array is not the object shape
      expect(guard(m.unknownExtraKey)).not.toBeNull(); // extra key ignored
      for (const bad of INVALID_NON_OBJECTS) expect(guard(bad)).toBeNull();
    });
  }
});

describe('parseProductFacts — roll_epoch is nullable, not required (D13)', () => {
  it('keeps a server epoch and answers null when there is none', () => {
    expect(parseProductFacts({ ...validProduct, roll_epoch: 1_755_465_300 })?.roll_epoch).toBe(1_755_465_300);
    // Nothing has rolled: null, not 0, which is a real epoch in 1970 and would
    // put the marker at the far left of every chart.
    expect(parseProductFacts({ ...validProduct, roll_epoch: null })?.roll_epoch).toBeNull();
  });

  it('still parses a HELLO that carries no roll_epoch at all', () => {
    // The field cannot join the required set: a server older than this change
    // omits it, and rejecting the whole product block would take the chart's
    // tick size and sessions down with it over a marker.
    const parsed = parseProductFacts(omitKey(validProduct, 'roll_epoch'));
    expect(parsed).not.toBeNull();
    expect(parsed?.roll_epoch).toBeNull();
  });
});

describe('parseProductFacts — market_hours is nullable, not required', () => {
  const cal = { tz: 'America/New_York', open: '18:00', close: '17:00', holidays: ['2026-01-01'] };

  it('keeps a well-formed calendar', () => {
    expect(parseProductFacts({ ...validProduct, market_hours: cal })?.market_hours).toEqual(cal);
  });

  it('answers null for an absent calendar and still parses the product', () => {
    const parsed = parseProductFacts(omitKey(validProduct, 'market_hours'));
    expect(parsed).not.toBeNull();
    expect(parsed?.market_hours).toBeNull();
  });

  it('answers null for a timezone this client cannot compute in', () => {
    // ET session arithmetic on a non-ET calendar yields ranges that look right
    // and are not; the presets disable instead of guessing.
    const other = { ...cal, tz: 'Europe/London' };
    expect(parseProductFacts({ ...validProduct, market_hours: other })?.market_hours).toBeNull();
  });

  it('answers null for a malformed holiday list', () => {
    const bad = { ...cal, holidays: [1, 2] };
    expect(parseProductFacts({ ...validProduct, market_hours: bad })?.market_hours).toBeNull();
  });
});

describe('lenient balance/regime guards — nullable fields, never coerced to 0', () => {
  it('parseCobBalance keeps null fields as null', () => {
    expect(parseCobBalance(validBalance)).not.toBeNull();
    const nulled = parseCobBalance({ bid_pct: null, near_bid_pct: null });
    expect(nulled).toEqual({ bid_pct: null, near_bid_pct: null });
    // missing key → field null (not 0)
    expect(parseCobBalance(omitKey(validBalance, 'bid_pct'))?.bid_pct).toBeNull();
    // extra key tolerated
    expect(parseCobBalance(withUnknownKey(validBalance))).not.toBeNull();
    for (const bad of INVALID_NON_OBJECTS) expect(parseCobBalance(bad)).toBeNull();
    expect(parseCobBalance([])).toBeNull();
  });

  it('parseCobRegime renames all three D490 wire keys to their camel form', () => {
    // The only place shift_ticks/shift_basis/dwell_s become shiftTicks/
    // shiftBasis/dwellSeconds. Returning null for all three unconditionally used
    // to survive the whole suite, because every other arm asserts `state` alone
    // and the mock parity check excludes the nested regime dict by its comment.
    expect(
      parseCobRegime({
        state: 'UPTREND',
        confidence: 0.8,
        shift_ticks: 3.8,
        shift_basis: 'avg',
        dwell_s: 742.5,
      }),
    ).toEqual({
      state: 'UPTREND',
      confidence: 0.8,
      shiftTicks: 3.8,
      shiftBasis: 'avg',
      dwellSeconds: 742.5,
    });
  });

  it('parseCobRegime keeps null fields as null', () => {
    // A payload from a backend predating D490 carries neither shift nor dwell;
    // each must parse to null rather than be absent from the object.
    expect(parseCobRegime({ state: null, confidence: null })).toEqual({
      state: null,
      confidence: null,
      shiftTicks: null,
      shiftBasis: null,
      dwellSeconds: null,
    });
    expect(parseCobRegime(withUnknownKey(validRegime))).not.toBeNull();
    for (const bad of INVALID_NON_OBJECTS) expect(parseCobRegime(bad)).toBeNull();
    expect(parseCobRegime([])).toBeNull();
  });

  it('the D490 epoch key is not read as the dwell, because a deploy sends both', () => {
    // D499 council F4 renamed `since` to `dwell_s`. The direction this guard
    // runs in is new build against old payload, which `deploy.ps1` opens by
    // swapping `dist` before `up -d`: 1756000000 would format as `20324d`.
    expect(parseCobRegime({ state: 'UPTREND', confidence: 0.8, since: 1756000000 })).toEqual({
      state: 'UPTREND',
      confidence: 0.8,
      shiftTicks: null,
      shiftBasis: null,
      dwellSeconds: null,
    });
  });
});

describe('object-of-rows guards — partial on missing rung, null on non-object', () => {
  it('parseDeltaTimeframes', () => {
    const parsed = parseDeltaTimeframes(validDeltaTfs);
    expect(parsed).not.toBeNull();
    // missing rung → valid partial (that TF absent, not null-the-whole)
    const partial = parseDeltaTimeframes(omitKey(validDeltaTfs, '5m'));
    expect(partial).not.toBeNull();
    expect(partial?.['5m']).toBeUndefined();
    expect(partial?.['15m']).toBeDefined();
    // extra unknown key tolerated
    expect(parseDeltaTimeframes(withUnknownKey(validDeltaTfs))).not.toBeNull();
    // returns_points null stays null (no coercion)
    const nulledRung = parseDeltaTimeframes({ '5m': { ...(validDeltaTfs['5m'] as object), returns_points: null } });
    expect(nulledRung?.['5m']?.returns_points).toBeNull();
    for (const bad of [undefined, null, 'x', 5, []]) expect(parseDeltaTimeframes(bad)).toBeNull();
  });

  it('parseDeltaTimeframes carries the backend axis_r verdict', () => {
    // The terminal renders this verdict, it does not compute one. The floors it
    // turns on are per product and resolved server-side, so a row that arrives
    // without a readable verdict must degrade to null — never to a guess.
    const tf = validDeltaTfs['5m'] as Record<string, unknown>;
    const withVerdict = parseDeltaTimeframes({
      '5m': { ...tf, axis_r: { verdict: 'DIVERGENT', side: 'SELL', below_floor: true } },
    });
    expect(withVerdict?.['5m']?.axis_r).toEqual({
      verdict: 'DIVERGENT',
      side: 'SELL',
      below_floor: true,
    });

    // FLAT is the one verdict with no aggressor side, so null is legal here.
    const noSide = parseDeltaTimeframes({
      '5m': { ...tf, axis_r: { verdict: 'FLAT', side: null, below_floor: false } },
    });
    expect(noSide?.['5m']?.axis_r?.side).toBeNull();

    // Every unusable shape degrades the FIELD to null and keeps the ROW, whose
    // other numbers are still good.
    const unusable: unknown[] = [
      undefined,
      null,
      'REWARDED',
      {},
      { verdict: 'REWARDED', side: 'BUY' },
      { verdict: 'MAYBE', side: 'BUY', below_floor: false },
      { verdict: 'REWARDED', side: 'UP', below_floor: false },
      { verdict: 'REWARDED', side: 'BUY', below_floor: 'no' },
    ];
    for (const bad of unusable) {
      const parsed = parseDeltaTimeframes({ '5m': { ...tf, axis_r: bad } });
      expect(parsed?.['5m'], String(bad)).toBeDefined();
      expect(parsed?.['5m']?.axis_r, JSON.stringify(bad)).toBeNull();
    }
  });

  it('parseDeltaTimeframes carries the backend delta_state', () => {
    // The header badge's floor is per product and calibrated (D386), so the
    // browser cannot compute this and the state arrives already decided. The
    // 300 it replaces was hardcoded here and product-blind, which is the same
    // duplication D381 deleted from axisR.ts one commit earlier.
    const tf = validDeltaTfs['30m'] as Record<string, unknown>;

    for (const state of ['BUYERS_PAYING', 'SELLERS_PAYING', 'BALANCED']) {
      const parsed = parseDeltaTimeframes({ '30m': { ...tf, delta_state: state } });
      expect(parsed?.['30m']?.delta_state, state).toBe(state);
    }

    // An explicit null is the backend saying "cannot judge", not a parse miss.
    const unjudged = parseDeltaTimeframes({ '30m': { ...tf, delta_state: null } });
    expect(unjudged?.['30m']?.delta_state).toBeNull();

    // Absent on the six rows that never carry it, and on any older server.
    const absent = parseDeltaTimeframes({ '5m': omitKey(tf, 'delta_state') });
    expect(absent?.['5m']?.delta_state).toBeNull();

    // Every unusable shape degrades the FIELD and keeps the ROW. The two
    // near-misses matter most: a word outside the set and the right word in
    // the wrong case both have to fail closed rather than reach the badge.
    for (const bad of [undefined, 5, {}, [], 'PAYING', 'buyers_paying']) {
      const parsed = parseDeltaTimeframes({ '30m': { ...tf, delta_state: bad } });
      expect(parsed?.['30m'], JSON.stringify(bad)).toBeDefined();
      expect(parsed?.['30m']?.delta_state, JSON.stringify(bad)).toBeNull();
    }
  });

  it('parseRegimeTimeframes keeps null axes', () => {
    const parsed = parseRegimeTimeframes({ '5m': { price_regime: null, vol_regime: null, returns_points: null, range_points: null } });
    expect(parsed?.['5m']).toEqual({ price_regime: null, vol_regime: null, returns_points: null, range_points: null });
    for (const bad of [undefined, null, 'x', 5, []]) expect(parseRegimeTimeframes(bad)).toBeNull();
  });

  it('parseLadderBuckets — absent bucket omitted, non-object → null', () => {
    const parsed = parseLadderBuckets(validBuckets);
    expect(parsed?.all).toBeDefined();
    const absent = parseLadderBuckets(omitKey(validBuckets, '1dte'));
    expect(absent?.['1dte']).toBeUndefined();
    expect(absent?.all).toBeDefined();
    // zero_gamma null outside all/0dte is valid (not a bug)
    expect(parsed?.weekly?.zero_gamma).toBeNull();
    for (const bad of [undefined, null, 'x', 5, []]) expect(parseLadderBuckets(bad)).toBeNull();
  });

  it('parseLadderBucket — a null pc_ratio is kept, not rejected', () => {
    const allBucket = validBuckets.all as Record<string, unknown>;
    const noCalls = { ...validBuckets, all: { ...allBucket, pc_ratio: null } };
    expect(parseLadderBuckets(noCalls)?.all).not.toBeUndefined();
    expect(parseLadderBuckets(noCalls)?.all?.pc_ratio).toBeNull();
  });

  it('parseLadderBuckets — a zero-gamma status outside the set fails closed', () => {
    const allBucket = validBuckets.all as Record<string, unknown>;
    const withStatus = (s: unknown) =>
      parseLadderBuckets({ ...validBuckets, all: { ...allBucket, zero_gamma_status: s } })?.all
        ?.zero_gamma_status;

    expect(withStatus('one_sided')).toBe('one_sided');
    // The near-misses are what matter: only NO FLIP is rendered off this field,
    // so an unknown token must degrade to the em dash rather than reach the cell.
    for (const bad of [undefined, null, 5, {}, 'ONE_SIDED', 'onesided', '']) {
      expect(withStatus(bad), JSON.stringify(bad)).toBeNull();
    }
  });
});

describe('array guards — [] valid empty, non-array → null, bad elements skipped', () => {
  it('parseCobBins', () => {
    expect(parseCobBins(validBins)?.length).toBeGreaterThan(0);
    expect(parseCobBins([])).toEqual([]); // empty array is valid empty, not null
    for (const bad of [undefined, null, 'x', 5]) expect(parseCobBins(bad)).toBeNull();
    // malformed element skipped, valid ones kept
    const mixed = parseCobBins([{ price: 1, bid: 2, ask: 3 }, { price: 'bad' }]);
    expect(mixed).toEqual([{ price: 1, bid: 2, ask: 3 }]);
  });

  it('parseHvns', () => {
    expect(parseHvns(validHvns)?.length).toBeGreaterThan(0);
    expect(parseHvns([])).toEqual([]);
    for (const bad of [undefined, null, 'x', 5]) expect(parseHvns(bad)).toBeNull();
  });
});

describe('parseRegimeAnchors — [] for anything unusable, never null', () => {
  const iso = '2026-06-20T11:12:00+00:00';
  const valid = { axis: 'PRICE', window: '15m', confirmed_label: 'DRIFT_UP', label_started: iso };

  it('coerces label_started ISO → epoch SECONDS', () => {
    // The unit matters: the consumer subtracts it from `Date.now()/1000` beside a
    // history row's `createdAt`. Milliseconds here would render a 56-year hold.
    expect(parseRegimeAnchors([valid])).toEqual([
      {
        axis: 'PRICE',
        window: '15m',
        confirmed_label: 'DRIFT_UP',
        label_started: Date.parse(iso) / 1000,
        label_seeded_at: null,
      },
    ]);
  });

  it('a seeded anchor keeps a null start rather than being dropped', () => {
    // The pair is still authoritative — it is the START that is unknown. Dropping
    // the entry would send the consumer back to history for that pair.
    const parsed = parseRegimeAnchors([{ ...valid, label_started: null }]);
    expect(parsed).toHaveLength(1);
    expect(parsed[0]?.label_started).toBeNull();
    expect(parsed[0]?.confirmed_label).toBe('DRIFT_UP');
  });

  it('an unparseable start is null, never NaN', () => {
    const parsed = parseRegimeAnchors([{ ...valid, label_started: 'not a date' }]);
    expect(parsed[0]?.label_started).toBeNull();
    // A number is NOT accepted: seconds-vs-milliseconds cannot be told apart, and a
    // confidently wrong duration is worse than "—".
    expect(parseRegimeAnchors([{ ...valid, label_started: 1_780_000_000 }])[0]?.label_started).toBeNull();
  });

  it('label_seeded_at gets the SAME coercion and the same refusals (#127)', () => {
    // It renders as a "≥" bound on the same strip, so a millisecond stamp here would put a
    // 56-year lower bound on the card just as readily.
    const seedIso = '2026-06-20T09:12:00+00:00';
    const seeded = parseRegimeAnchors([{ ...valid, label_started: null, label_seeded_at: seedIso }]);
    expect(seeded[0]?.label_seeded_at).toBe(Date.parse(seedIso) / 1000);
    expect(seeded[0]?.label_started).toBeNull();
    for (const bad of ['not a date', 1_780_000_000, undefined, null]) {
      expect(parseRegimeAnchors([{ ...valid, label_seeded_at: bad }])[0]?.label_seeded_at).toBeNull();
    }
  });

  it('drops entries outside the closed axis/window sets and keeps the rest', () => {
    const mixed = parseRegimeAnchors([
      { ...valid, axis: 'FLOW' },
      { ...valid, window: '3m' },
      { ...valid, confirmed_label: null },
      'nonsense',
      valid,
    ]);
    expect(mixed).toEqual([
      {
        axis: 'PRICE',
        window: '15m',
        confirmed_label: 'DRIFT_UP',
        label_started: Date.parse(iso) / 1000,
        label_seeded_at: null,
      },
    ]);
  });

  it('absent / non-array → [] (an older backend simply omits the key)', () => {
    for (const bad of [undefined, null, 'x', 5, {}]) expect(parseRegimeAnchors(bad)).toEqual([]);
  });
});
