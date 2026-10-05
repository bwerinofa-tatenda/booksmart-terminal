/**
 * MH3. What each drawn mark says on its card.
 *
 * The time is derived here through `Date.toTimeString` rather than through the
 * formatter the module uses, so an arm pins the VALUE and not the call. Asserting
 * `fmtTs(ts)` against a mapper that calls `fmtTs` agrees with itself in any
 * timezone, including one where both are wrong.
 */

import { afterAll, afterEach, describe, expect, it, vi } from 'vitest';
import { markerCardContent, parseRelease } from './markerCardContent';
import type { CobLevel, HoverHit, LevelLine, LqmCluster, MarkHit } from './engine/types';
import type {
  EventPinLive,
  LargeTradeLive,
  NewsPinLive,
  ReactionPinLive,
} from './overlays/data';

/**
 * F5. The card clock is the AXIS clock, and these stamps say so independently of the
 * module under test: the zone is written out here rather than read back from it.
 *
 * The host this runs on is UTC+2, which is Africa/Harare's offset, so a card following
 * the host agrees with the axis here and disagrees for every other viewer. The stub
 * below is what makes that difference visible, and `HOST_CLOCK` is the control that the
 * stub took effect.
 */
const TS = 1_700_000_913;
const harare = new Intl.DateTimeFormat('en-GB', {
  timeZone: 'Africa/Harare',
  hour: '2-digit',
  minute: '2-digit',
  second: '2-digit',
  hour12: false,
});
const CLOCK = harare.format(TS * 1000);
/** A cluster spans time, so MH4 needs a second stamp and its own clock. */
const TS_LATER = TS + 149;
const CLOCK_LATER = harare.format(TS_LATER * 1000);

// Hoisted ABOVE the imports, which is load-bearing rather than tidy. The card's shared
// formatter is built once at module scope, so it captures whatever zone was ambient when
// the import ran: set in a `beforeAll` this arrives too late, the formatter holds the
// host zone, and dropping the explicit zone from it becomes undetectable. Measured as a
// surviving mutant, F5-3, which this turns into a kill.
const TZ_BEFORE = vi.hoisted(() => {
  const before = process.env.TZ;
  process.env.TZ = 'America/New_York';
  return before;
});
afterAll(() => {
  process.env.TZ = TZ_BEFORE;
});
const HOST_CLOCK = () => new Date(TS * 1000).toTimeString().slice(0, 8);

/** Geometry is MH1's and the card never reads it; one constant keeps it out of the way. */
const GEOM = { x: 100, y: 200, r: 8 };

function largeTrade(over: Partial<LargeTradeLive> = {}): MarkHit {
  const mark: LargeTradeLive = {
    ts: TS,
    tradeId: 'a1',
    price: 3450.5,
    volume: 120,
    side: 'B',
    threshold: 20,
    ...over,
  };
  return { ...GEOM, kind: 'largeTrade', mark };
}

function eventPin(kind: 'absorption' | 'sweep', over: Partial<EventPinLive> = {}): MarkHit {
  const mark: EventPinLive = { ts: TS, price: 3450.5, side: 'B', volume: 88, ...over };
  return { ...GEOM, kind, mark };
}

function reaction(over: Partial<ReactionPinLive> = {}): MarkHit {
  const mark: ReactionPinLive = {
    ts: TS,
    price: 3450.5,
    tier: 'A',
    role: 'support',
    state: 'S1_CONFIRMED',
    ...over,
  };
  return { ...GEOM, kind: 'reaction', mark };
}

function cluster(over: Partial<LqmCluster> = {}): MarkHit {
  const mark: LqmCluster = {
    x: 100,
    ySum: 200,
    wSum: 1,
    net: 140,
    lastSide: 'stack',
    lastT: TS,
    stackSum: 180,
    pullSum: -40,
    count: 6,
    firstT: TS,
    ...over,
  };
  return { ...GEOM, kind: 'lqm', mark };
}

/** The card's rows flattened to plain strings; tone is asserted separately where it matters. */
const text = (h: MarkHit, decimals = 1) => markerCardContent(h, decimals).rows.map((r) => r.map((s) => s.text).join(''));
const tones = (h: MarkHit) => markerCardContent(h, 1).rows.map((r) => r.map((s) => s.tone ?? null));

describe('markerCardContent - the card clock is the axis clock (F5)', () => {
  it('reads the stamp in the axis timezone, on every kind of card', () => {
    // A card sits directly over the ruler that dates it. Two clock conventions in one
    // frame is not a formatting detail: the trader reads the card's time against the
    // axis to place the mark, and a two-hour disagreement places it on the wrong bar.
    expect(HOST_CLOCK()).not.toBe(CLOCK); // the stub took effect, so this can fail
    for (const hit of [largeTrade(), eventPin('absorption'), reaction()]) {
      expect(markerCardContent(hit, 1).time).toBe(CLOCK);
    }
  });

  it('spans two stamps in the same zone, so a range cannot mix conventions', () => {
    expect(markerCardContent(cluster({ lastT: TS_LATER }), 1).time).toBe(
      `${CLOCK} to ${CLOCK_LATER}`,
    );
  });
});

describe('markerCardContent - large trades and the tape', () => {
  it('labels an alert-grade buy LARGE BUY', () => {
    const c = markerCardContent(largeTrade(), 1);
    expect(c.label).toBe('LARGE BUY');
    expect(c.accent).toBe('bull');
    expect(c.rows.map((r) => r.map((s) => s.text).join(''))).toEqual(['120 contracts @ 3450.5']);
    expect(c.time).toBe(CLOCK);
  });

  it('labels an alert-grade sell LARGE SELL', () => {
    const c = markerCardContent(largeTrade({ side: 'S' }), 1);
    expect(c.label).toBe('LARGE SELL');
    expect(c.accent).toBe('bear');
  });

  // D383: the chart draws two trade rings and `largeTrades.ts` draws both. A tape row is
  // minted at a NON-FINITE threshold (`tradeMarks.ts:37`), which is the only thing that
  // separates a print the backend alerted on from one the trader surfaced by lowering a
  // filter. One label across both would say those are the same thing.
  it('labels a sub-gate tape print BUY, not LARGE BUY', () => {
    expect(markerCardContent(largeTrade({ threshold: Infinity }), 1).label).toBe('BUY');
  });

  it('labels a sub-gate tape sell SELL', () => {
    const c = markerCardContent(largeTrade({ side: 'S', threshold: Infinity }), 1);
    expect(c.label).toBe('SELL');
    expect(c.accent).toBe('bear');
  });

  it('formats the price through the product decimals, not a fixed one', () => {
    expect(text(largeTrade({ price: 7751.75 }), 2)).toEqual(['120 contracts @ 7751.75']);
    expect(text(largeTrade({ price: 7751.75 }), 0)).toEqual(['120 contracts @ 7752']);
  });
});

describe('markerCardContent - event pins', () => {
  it('names the event and its side', () => {
    expect(markerCardContent(eventPin('absorption'), 1).label).toBe('ABSORPTION BUY');
    expect(markerCardContent(eventPin('absorption', { side: 'S' }), 1).label).toBe('ABSORPTION SELL');
    expect(markerCardContent(eventPin('sweep'), 1).label).toBe('SWEEP BUY');
    expect(markerCardContent(eventPin('sweep', { side: 'S' }), 1).label).toBe('SWEEP SELL');
  });

  it('carries the size and the price', () => {
    expect(text(eventPin('sweep'))).toEqual(['88 contracts @ 3450.5']);
  });

  it('accents by side', () => {
    expect(markerCardContent(eventPin('sweep'), 1).accent).toBe('bull');
    expect(markerCardContent(eventPin('sweep', { side: 'S' }), 1).accent).toBe('bear');
  });
});

describe('markerCardContent - reaction pins (MH3b)', () => {
  const card = (over: Partial<ReactionPinLive>) => markerCardContent(reaction(over), 1);

  it('names the level and what it did, not just that a reaction happened', () => {
    const c = card({ tier: 'A', role: 'support', state: 'S1_CONFIRMED' });
    expect(c.label).toBe('SUPPORT HELD');
    expect(c.rows.map((r) => r.map((s) => s.text).join(''))).toEqual(['Tier A @ 3450.5']);
    expect(c.time).toBe(CLOCK);
  });

  it('reads the outcome word out of reactionBadge rather than a second label map', () => {
    expect(card({ state: 'S2_CONFIRMED' }).label).toBe('SUPPORT BROKEN');
    expect(card({ state: 'S3_CONFIRMED' }).label).toBe('SUPPORT TRAP');
    expect(card({ state: 'S4_BALANCE' }).label).toBe('SUPPORT BALANCE');
    expect(card({ state: 'S5_WATCH' }).label).toBe('SUPPORT WATCH');
    expect(card({ state: 'S6_PHANTOM' }).label).toBe('SUPPORT PHANTOM');
    expect(card({ role: 'resistance', state: 'S1_CONFIRMED' }).label).toBe('RESISTANCE HELD');
  });

  // The accent is the direction the EVENT implies, not the badge variant. `reactionBadge`
  // returns bull for S1_CONFIRMED whatever the role, which is right on the STRUCT page
  // because the row is already labelled by level; on a card floating alone over the chart
  // a green RESISTANCE HELD says up when the event means down.
  it('accents a hold by the side of the level it held', () => {
    expect(card({ role: 'support', state: 'S1_CONFIRMED' }).accent).toBe('bull');
    expect(card({ role: 'resistance', state: 'S1_CONFIRMED' }).accent).toBe('bear');
  });

  it('accents a break the other way round', () => {
    expect(card({ role: 'support', state: 'S2_CONFIRMED' }).accent).toBe('bear');
    expect(card({ role: 'resistance', state: 'S2_CONFIRMED' }).accent).toBe('bull');
  });

  // The least obvious row in the table, so it is the one to check first: a trap is a break
  // that reversed, so it colours like a HOLD while its label says TRAP.
  it('colours a trap like a hold, against its own label', () => {
    expect(card({ role: 'support', state: 'S3_CONFIRMED' }).accent).toBe('bull');
    expect(card({ role: 'resistance', state: 'S3_CONFIRMED' }).accent).toBe('bear');
  });

  it('stays neutral on the three outcomes that resolve nothing', () => {
    // 96.1% of terminal reactions are S5_WATCH, so this is the card's COMMON rendering
    // and not an edge case (7,162 rows over four contracts, ledger 7.15).
    for (const state of ['S4_BALANCE', 'S5_WATCH', 'S6_PHANTOM']) {
      expect(card({ role: 'support', state }).accent).toBe('neutral');
      expect(card({ role: 'resistance', state }).accent).toBe('neutral');
    }
  });

  // Neither producer filters on `state`, so a pin sitting mid-transition is already on the
  // chart. The state renders verbatim, which is a word from a vocabulary disjoint from the
  // outcomes, so it cannot be misread as one; falling through to an outcome label would
  // claim the level resolved when it has not.
  it('names an in-progress transition by its state and gives it no direction', () => {
    expect(card({ state: 'APPROACH' }).label).toBe('SUPPORT APPROACH');
    expect(card({ role: 'resistance', state: 'BREAK_TEST' }).label).toBe('RESISTANCE BREAK_TEST');
    expect(card({ state: 'TEST' }).accent).toBe('neutral');
    expect(card({ role: 'resistance', state: 'REVERSAL_WATCH' }).accent).toBe('neutral');
    expect(card({ state: 'TRACKING' }).accent).toBe('neutral');
  });

  // D453: the naked and value-edge pairs repeat S1/S2's outcome word ON PURPOSE, because a
  // trader asks what the level did before asking what kind it was. Dropping the qualifier
  // reinstates the collision one layer out, with BROKEN rendered for both a naked break and
  // a value break.
  it('carries the qualifier that separates two levels sharing one outcome word', () => {
    expect(text(reaction({ tier: 'C', state: 'NAKED_BREAK' }))).toEqual(['Tier C · naked @ 3450.5']);
    expect(text(reaction({ tier: 'B', state: 'VALUE_BREAK' }))).toEqual(['Tier B · value edge @ 3450.5']);
    expect(card({ tier: 'C', state: 'NAKED_BREAK' }).label).toBe('SUPPORT BROKEN');
    expect(card({ role: 'resistance', state: 'VALUE_REJECT_CONFIRMED' }).label).toBe('RESISTANCE REJECTED');
  });

  it('leaves the qualifier off the six that draw no such distinction', () => {
    expect(text(reaction({ state: 'S2_CONFIRMED' }))).toEqual(['Tier A @ 3450.5']);
  });

  it('accents the naked and value pairs the same way as the S* pair they share a word with', () => {
    expect(card({ state: 'NAKED_HOLD' }).accent).toBe('bull');
    expect(card({ state: 'NAKED_BREAK' }).accent).toBe('bear');
    expect(card({ role: 'resistance', state: 'VALUE_REJECT_CONFIRMED' }).accent).toBe('bear');
    expect(card({ role: 'resistance', state: 'VALUE_BREAK' }).accent).toBe('bull');
  });

  // `level_reaction.py:359` emits `unknown` where the level has no side. A directional
  // accent needs a side to be measured against, and `UNKNOWN HELD` reads as a defect.
  it('drops the prefix and the direction on a level with no side', () => {
    const c = card({ role: 'unknown', state: 'S1_CONFIRMED' });
    expect(c.label).toBe('HELD');
    expect(c.accent).toBe('neutral');
  });

  // The producers coerce a missing field to '', so an empty tier is reachable from a
  // malformed row rather than only from a type. `Tier  @ 3450.5` reads as a broken card.
  it('drops the tier segment when the row carried no tier', () => {
    expect(text(reaction({ tier: '' }))).toEqual(['@ 3450.5']);
  });

  it('renders an unknown state rather than crashing on it', () => {
    const c = card({ state: 'S7_INVENTED' });
    expect(c.label).toBe('SUPPORT S7_INVENTED');
    expect(c.accent).toBe('neutral');
  });

  it('formats its price through the product decimals', () => {
    expect(text(reaction({ price: 7751.75 }), 0)).toEqual(['Tier A @ 7752']);
  });
});

describe('markerCardContent - stack/pull clusters (MH4)', () => {
  /** Every span of one row as `text` + `tone`, so a colour can be read off a mixed line. */
  const spans = (h: MarkHit, row: number) => markerCardContent(h, 1).rows[row].map((s) => [s.text, s.tone]);

  it('labels from the NET, which is what the marker draws', () => {
    expect(markerCardContent(cluster({ net: 140 }), 1).label).toBe('STACK');
    expect(markerCardContent(cluster({ net: -140 }), 1).label).toBe('PULL');
  });

  // `levelsOverlay.ts:229` draws a zero-net cluster from `lastSide`. The card has to use
  // the same tiebreak or it names a mark the opposite of the colour it was drawn in.
  it('breaks a zero net on lastSide, the same way the mark is drawn', () => {
    expect(markerCardContent(cluster({ net: 0, lastSide: 'stack' }), 1).label).toBe('STACK');
    expect(markerCardContent(cluster({ net: 0, lastSide: 'pull' }), 1).label).toBe('PULL');
  });

  it('accents with the label', () => {
    expect(markerCardContent(cluster({ net: 140 }), 1).accent).toBe('bull');
    expect(markerCardContent(cluster({ net: -140 }), 1).accent).toBe('bear');
  });

  // The whole of MH4: the marker is one triangle whatever it was built from, so `+140`
  // alone cannot say whether the book gained 140 lots or gained 180 and lost 40.
  it('shows the two sides the net was built from', () => {
    expect(text(cluster())[0]).toBe('stack +180  pull −40');
  });

  it('carries the net and how many events made it', () => {
    expect(text(cluster())[1]).toBe('net +140 · 6 events');
    expect(text(cluster({ net: -140, stackSum: 40, pullSum: -180 }))[1]).toBe('net −140 · 6 events');
  });

  it('says 1 event, not 1 events', () => {
    expect(text(cluster({ count: 1 }))[1]).toBe('net +140 · 1 event');
  });

  // A cluster that only pulled still shows the stack column, at zero. Dropping the column
  // would make the two shapes of card differ in their layout rather than in their numbers,
  // and a bare `0` reads as missing where `+0` reads as measured.
  it('keeps both columns on a one-sided cluster', () => {
    expect(text(cluster({ net: -40, stackSum: 0, pullSum: -40 }))[0]).toBe('stack +0  pull −40');
  });

  // Stack is a bid building and pull is one leaving, whichever of them won. Colouring the
  // pair by the net would paint the losing side in the winner's colour.
  it('colours stack bull and pull bear whatever the net did', () => {
    const pulling = cluster({ net: -140, stackSum: 40, pullSum: -180 });
    expect(spans(pulling, 0)).toEqual([
      ['stack ', undefined],
      ['+40', 'bull'],
      ['  pull ', undefined],
      ['−180', 'bear'],
    ]);
  });

  // Mutation-driven, and the gap was asymmetric: the stack/pull row above reads all four
  // of its spans with their tones, so only this row could take a colour on its wording.
  // The number is the directional thing on the line; the count is not.
  it('colours the net by the net and nothing else on the line', () => {
    expect(spans(cluster({ net: 140 }), 1)).toEqual([
      ['net ', undefined],
      ['+140', 'bull'],
      [' · 6 events', undefined],
    ]);
    expect(spans(cluster({ net: -140 }), 1)[1]).toEqual(['−140', 'bear']);
  });

  // The merged events span time, and how long a cluster took is what separates one burst
  // from a level being worked for three minutes.
  it('spans the cluster from its first event to its last', () => {
    expect(markerCardContent(cluster({ firstT: TS, lastT: TS_LATER }), 1).time).toBe(`${CLOCK} to ${CLOCK_LATER}`);
  });

  it('collapses to one time when the whole cluster landed on one second', () => {
    expect(markerCardContent(cluster({ firstT: TS, lastT: TS }), 1).time).toBe(CLOCK);
  });
});

/**
 * MH7c. The band tier's four cards. None of the three payloads carries a `ts`, which
 * is the shape difference from every mark above: a level is a price that persists,
 * not a thing that happened at a moment, so only the roll has a time line at all.
 */
describe('markerCardContent - the price-anchored bands (MH7)', () => {
  const BAND = { x: 100, y: 200, x0: 0, x1: 700, y0: 200, y1: 200, axis: 'h' as const };
  const level = (over: Partial<LevelLine> = {}): HoverHit => ({
    ...BAND,
    kind: 'level',
    mark: { px: 3450.5, cls: 'sup', d: '86% · 234', ...over },
  });
  const cob = (over: Partial<CobLevel> = {}): HoverHit => ({
    ...BAND,
    kind: 'cob',
    mark: { px: 3450.5, size: 480, ...over },
  });
  const roll = (): HoverHit => ({ ...BAND, kind: 'roll', mark: { t: TS } });
  const rows = (h: HoverHit, decimals = 1) =>
    markerCardContent(h, decimals).rows.map((r) => r.map((s) => s.text).join(''));

  it('names a key level by the side it is holding', () => {
    expect(markerCardContent(level({ cls: 'sup' }), 1).label).toBe('SUPPORT');
    expect(markerCardContent(level({ cls: 'res' }), 1).label).toBe('RESISTANCE');
    expect(markerCardContent(level({ cls: 'con' }), 1).label).toBe('CONTESTED');
  });

  it('names the two options levels apart from the key levels', () => {
    expect(markerCardContent(level({ cls: 'gex', gex: 'call' }), 1).label).toBe('GEX WALL');
    expect(markerCardContent(level({ cls: 'zg' }), 1).label).toBe('ZERO GAMMA');
  });

  // MH9 C2. `gex` produces seven lines and only two of them are walls; the other five
  // are the top-|GEX| ladder strikes, which the card called a wall while the row under
  // it said `GEX · <signed>`. The sub-kind is carried on the line for the same reason
  // `va` is: it only ever survived inside `d`, which nothing downstream can parse.
  it('tells a gamma wall from a ladder strike', () => {
    expect(markerCardContent(level({ cls: 'gex', gex: 'put' }), 1).label).toBe('GEX WALL');
    expect(markerCardContent(level({ cls: 'gex', gex: 'ladder' }), 1).label).toBe('GEX STRIKE');
  });

  it('accents a level by its side and leaves the rest neutral', () => {
    expect(markerCardContent(level({ cls: 'sup' }), 1).accent).toBe('bull');
    expect(markerCardContent(level({ cls: 'res' }), 1).accent).toBe('bear');
    expect(markerCardContent(level({ cls: 'con' }), 1).accent).toBe('neutral');
    expect(markerCardContent(level({ cls: 'gex' }), 1).accent).toBe('neutral');
    expect(markerCardContent(level({ cls: 'zg' }), 1).accent).toBe('neutral');
  });

  // `d` is the descriptor the gutter chip already prints, composed in `keyLevels.ts`
  // as persistence over resting size. Reading it rather than recomposing it is what
  // keeps the card and the chip from drifting.
  it('carries the price and the level own descriptor', () => {
    expect(rows(level())).toEqual(['@ 3450.5', '86% · 234']);
  });

  it('drops the descriptor row when the level has none', () => {
    expect(rows(level({ d: '' }))).toEqual(['@ 3450.5']);
  });

  it('gives a level NO time line', () => {
    expect(markerCardContent(level(), 1).time).toBeUndefined();
  });

  it('formats a level price through the product decimals', () => {
    expect(rows(level(), 0)).toEqual(['@ 3451', '86% · 234']);
  });

  it('names a resting block and prints its size', () => {
    const c = markerCardContent(cob(), 1);
    expect(c.label).toBe('RESTING BLOCK');
    expect(c.accent).toBe('neutral');
    expect(rows(cob())).toEqual(['480 contracts @ 3450.5']);
    expect(c.time).toBeUndefined();
  });

  // The roll is the one band that IS a moment, and the moment is the whole of what it
  // says: the client is never told which contract it rolled from.
  it('names the roll and carries its time', () => {
    const c = markerCardContent(roll(), 1);
    expect(c.label).toBe('CONTRACT ROLL');
    expect(c.accent).toBe('neutral');
    expect(c.time).toBe(CLOCK);
    expect(rows(roll())).toEqual(['front month changed']);
  });
});

/**
 * The news card (news-mark plan A.0, phase 5).
 *
 * The one card whose content depends on the CLOCK as well as on the mark: a scheduled
 * release and one that never printed are the same wire row half an hour apart, so
 * `Date.now` is stubbed per arm rather than left ambient.
 */
describe('markerCardContent - news marks (news-mark plan A.0)', () => {
  const GRACE_S = 30 * 60;
  const clockAt = (ts: number) => harare.format(ts * 1000);

  const at = (nowS: number) => vi.spyOn(Date, 'now').mockReturnValue(nowS * 1000);
  afterEach(() => vi.restoreAllMocks());

  const econ = (over: Partial<NewsPinLive> = {}): NewsPinLive => ({
    ts: TS,
    key: '2026-08-31|13:30|USD|Core Retail Sales m/m',
    kind: 'econ',
    name: 'Core Retail Sales m/m',
    country: 'USD',
    actual: '0.2%',
    forecast: '0.1%',
    previous: '0.1%',
    ...over,
  });

  const headline = (over: Partial<NewsPinLive> = {}): NewsPinLive => ({
    ts: TS,
    key: 'https://ff/news/1',
    kind: 'headline',
    name: 'Fed speaker crosses the wires',
    country: null,
    actual: null,
    forecast: null,
    previous: null,
    ...over,
  });

  const card = (...members: NewsPinLive[]): MarkHit => ({
    ...GEOM,
    kind: 'news',
    mark: [members[0] ?? econ(), ...members.slice(1)],
  });

  it('labels an economic release by its own name and never by a direction', () => {
    // The operator ruled out impact and direction colour on this mark (rulings 1 and 2),
    // and the card is held to the same rule the tablet is: a release is context, so
    // nothing here may read as a call.
    at(TS + 1);
    const c = markerCardContent(card(econ()), 1);
    expect(c.label).toBe('Core Retail Sales m/m');
    expect(c.accent).toBe('neutral');
    expect(c.time).toBe(CLOCK);
  });

  it('describes the group LEAD, the member the tablet and the tether key on', () => {
    // newsGroups sorts econ ahead of headline, so a bar carrying a print and the FF
    // story about it leads on the print. A card titled by any other member would name the
    // story while the hovered tablet's own rule points at the print.
    at(TS + 1);
    expect(markerCardContent(card(econ(), headline()), 1).label).toBe('Core Retail Sales m/m');
    expect(text(card(econ(), headline()))[0]).toBe('USD · High');
  });

  it('names the currency and the impact on the first row', () => {
    at(TS + 1);
    expect(text(card(econ()))[0]).toBe('USD · High');
    // Every event on this feed is high impact by construction, so a row saying so for a
    // currency it does not have would be all label and no content.
    expect(text(card(econ({ country: null })))[0]).toBe('High');
  });

  it('prints actual, forecast and previous, and skips the fields that are absent', () => {
    at(TS + 1);
    expect(text(card(econ()))[1]).toBe('Actual 0.2% · Fc 0.1% · Prev 0.1%');
    expect(text(card(econ({ previous: null })))[1]).toBe('Actual 0.2% · Fc 0.1%');
    expect(text(card(econ({ actual: null, previous: null })))[1]).toBe('Fc 0.1%');
  });

  it('drops the release row entirely when the feed carried none of the three', () => {
    // Rather than an empty row with three separators, which reads as a formatting fault.
    at(TS + 1);
    expect(text(card(econ({ actual: null, forecast: null, previous: null })))).not.toContain('');
  });

  it('states the surprise against forecast, in both directions and when it is nil', () => {
    at(TS + 1);
    expect(text(card(econ()))[2]).toBe('beat fc by 0.1pp');
    expect(text(card(econ({ actual: '0.0%' })))[2]).toBe('missed fc by 0.1pp');
    expect(text(card(econ({ actual: '0.1%' })))[2]).toBe('in line with fc');
  });

  it('tones the surprise green for a beat, red for a miss, and not at all in line', () => {
    // Operator ruling 2026-08-31, DECIDED 16. The tone is on this span alone: the card's
    // accent and the axis mark both stay neutral, so rulings 1 and 2 are untouched.
    at(TS + 1);
    expect(tones(card(econ()))[2]).toEqual(['bull']);
    expect(tones(card(econ({ actual: '0.0%' })))[2]).toEqual(['bear']);
    expect(tones(card(econ({ actual: '0.1%' })))[2]).toEqual([null]);
  });

  it('leaves every other row of the card untoned', () => {
    // A card that tones two rows says the tone belongs to the release rather than to the
    // surprise, which is the reading the operator's rulings 1 and 2 rule out.
    at(TS + 1);
    expect(tones(card(econ())).filter((r) => r.some((t) => t !== null))).toHaveLength(1);
  });

  it('carries the suffix through for a count, and calls a percentage move pp', () => {
    // A move from 0.1% to 0.2% is a tenth of a POINT and not a tenth of a percent, and
    // the two differ by a factor the trader would have to catch by eye.
    at(TS + 1);
    expect(text(card(econ({ actual: '227K', forecast: '230K' })))[2]).toBe('missed fc by 3K');
  });

  it('omits the surprise row when the two cannot honestly be subtracted', () => {
    // Fails closed on every shape the feed is known to carry that is not one number: a
    // rate corridor, a unit change, and a field the scrape never filled.
    at(TS + 1);
    const rowsOf = (over: Partial<NewsPinLive>) => text(card(econ(over)));
    expect(rowsOf({ actual: '0.50|0.75', forecast: '0.50' })).toHaveLength(2);
    expect(rowsOf({ actual: '227K', forecast: '0.1%' })).toHaveLength(2);
    expect(rowsOf({ forecast: null })).toHaveLength(2);
  });

  it('says the print is awaited while it is due, and never seen once it is not', () => {
    // The two statements a trader acts on differently: one is a reason to wait and the
    // other is a reason to stop waiting. The tablet draws them apart too.
    at(TS + 1);
    expect(text(card(econ({ actual: null })))).toContain('awaiting print');
    at(TS + GRACE_S + 1);
    expect(text(card(econ({ actual: null })))).toContain('no print recorded');
  });

  it('says neither once the actual has landed', () => {
    at(TS + GRACE_S * 10);
    const r = text(card(econ()));
    expect(r).not.toContain('awaiting print');
    expect(r).not.toContain('no print recorded');
  });

  it('names a Medium release as Medium, and keeps its forecast row', () => {
    at(TS + 1);
    const r = text(card(econ({ medium: true, actual: null })));
    expect(r[0]).toBe('USD · Medium');
    expect(r[1]).toBe('Fc 0.1% · Prev 0.1%');
  });

  it('never calls a Medium print due or missing, because nothing checks for one', () => {
    // No sweep looks for a Medium release's actual (S41), so either sentence would
    // describe a check that does not run.
    at(TS + 1);
    expect(text(card(econ({ medium: true, actual: null })))).not.toContain('awaiting print');
    at(TS + GRACE_S + 1);
    expect(text(card(econ({ medium: true, actual: null })))).not.toContain('no print recorded');
  });

  it('prints a headline as its own title, with no release rows to fill', () => {
    // A headline IS its own print, so it never ages into the state an econ row does.
    at(TS + GRACE_S * 10);
    const c = markerCardContent(card(headline()), 1);
    expect(c.label).toBe('Fed speaker crosses the wires');
    expect(c.accent).toBe('neutral');
    expect(c.time).toBe(CLOCK);
    expect(text(card(headline()))).toEqual(['FF breaking news']);
  });

  it('counts the rest of the bar, and gives each release its own rows', () => {
    // The tablet is one mark for the whole bar, so the card is where the other releases
    // on it exist at all.
    at(TS + 1);
    const r = text(
      card(
        econ(),
        econ({
          ts: TS + 60,
          name: 'Non-Farm Employment Change',
          actual: '227K',
          forecast: '230K',
          previous: '215K',
        }),
        headline(),
      ),
    );
    expect(r).toContain('+2 more this bar');
    // The whole tail, not its last rows: the lead is described by the rows ABOVE the
    // count and naming it again here would read as a fourth release on the bar.
    expect(r.slice(r.indexOf('+2 more this bar') + 1)).toEqual([
      `${clockAt(TS + 60)} Non-Farm Employment Change`,
      'Actual 227K · Fc 230K · Prev 215K',
      'missed fc by 3K',
      `${CLOCK} Fed speaker crosses the wires`,
    ]);
  });

  it("tones each release's surprise by its own numbers", () => {
    at(TS + 1);
    const t = tones(
      card(
        econ(),
        econ({
          name: 'Non-Farm Employment Change',
          actual: '227K',
          forecast: '230K',
          previous: '215K',
        }),
      ),
    );
    expect(t.filter((r) => r.some((x) => x !== null))).toEqual([['bull'], ['bear']]);
  });

  it("prints every release's numbers and surprise whichever one leads", () => {
    at(TS + 1);
    const a = econ({
      name: 'Average Hourly Earnings m/m',
      actual: '0.1%',
      forecast: '0.3%',
      previous: '0.3%',
    });
    const b = econ({
      name: 'Non-Farm Employment Change',
      actual: '29K',
      forecast: '89K',
      previous: '133K',
    });
    const c = econ({ name: 'Unemployment Rate', actual: '4.2%', forecast: '4.1%', previous: '4.1%' });
    const all = expect.arrayContaining([
      'Actual 0.1% · Fc 0.3% · Prev 0.3%',
      'missed fc by 0.2pp',
      'Actual 29K · Fc 89K · Prev 133K',
      'missed fc by 60K',
      'Actual 4.2% · Fc 4.1% · Prev 4.1%',
      'missed fc by 0.1pp',
    ]);
    expect(text(card(a, b, c)), 'Average Hourly Earnings leads').toEqual(all);
    expect(text(card(c, b, a)), 'Unemployment Rate leads').toEqual(all);
  });

  it('reads a print above forecast as a miss where lower is better', () => {
    at(TS + 1);
    const cases = [
      { name: 'Unemployment Rate', actual: '4.2%', forecast: '4.1%', row: 'missed fc by 0.1pp' },
      { name: 'Unemployment Claims', actual: '205K', forecast: '200K', row: 'missed fc by 5K' },
      { name: 'Claimant Count Change', actual: '27.8K', forecast: '8.3K', row: 'missed fc by 19.5K' },
    ];
    for (const { name, actual, forecast, row } of cases) {
      const c = card(econ({ name, actual, forecast }));
      expect(text(c)[2], name).toBe(row);
      expect(tones(c)[2], name).toEqual(['bear']);
    }
  });

  it('reads a print below forecast as a beat where lower is better', () => {
    at(TS + 1);
    const cases = [
      { name: 'Unemployment Rate', actual: '4.1%', forecast: '4.2%', row: 'beat fc by 0.1pp' },
      { name: 'Unemployment Claims', actual: '197K', forecast: '200K', row: 'beat fc by 3K' },
      { name: 'Claimant Count Change', actual: '-11.0K', forecast: '6.7K', row: 'beat fc by 17.7K' },
    ];
    for (const { name, actual, forecast, row } of cases) {
      const c = card(econ({ name, actual, forecast }));
      expect(text(c)[2], name).toBe(row);
      expect(tones(c)[2], name).toEqual(['bull']);
    }
  });

  it('reads an inflation print above forecast as a miss', () => {
    at(TS + 1);
    const cases = [
      { name: 'Core CPI m/m', actual: '0.3%', forecast: '0.2%', row: 'missed fc by 0.1pp' },
      { name: 'CPI y/y', actual: '3.5%', forecast: '3.4%', row: 'missed fc by 0.1pp' },
      { name: 'PPI m/m', actual: '0.3%', forecast: '0.2%', row: 'missed fc by 0.1pp' },
      {
        name: 'Core PCE Price Index m/m',
        actual: '0.3%',
        forecast: '0.2%',
        row: 'missed fc by 0.1pp',
      },
      {
        name: 'Prelim UoM Inflation Expectations',
        actual: '4.8%',
        forecast: '4.6%',
        row: 'missed fc by 0.2pp',
      },
    ];
    for (const { name, actual, forecast, row } of cases) {
      const c = card(econ({ name, actual, forecast }));
      expect(text(c)[2], name).toBe(row);
      expect(tones(c)[2], name).toEqual(['bear']);
    }
  });

  it('reads an inflation print below forecast as a beat', () => {
    at(TS + 1);
    const cases = [
      { name: 'Core CPI y/y', actual: '2.5%', forecast: '2.6%', row: 'beat fc by 0.1pp' },
      { name: 'Core PPI m/m', actual: '0.2%', forecast: '0.3%', row: 'beat fc by 0.1pp' },
      {
        name: 'Core PCE Price Index m/m',
        actual: '0.2%',
        forecast: '0.3%',
        row: 'beat fc by 0.1pp',
      },
      {
        name: 'Prelim UoM Inflation Expectations',
        actual: '4.5%',
        forecast: '4.6%',
        row: 'beat fc by 0.1pp',
      },
    ];
    for (const { name, actual, forecast, row } of cases) {
      const c = card(econ({ name, actual, forecast }));
      expect(text(c)[2], name).toBe(row);
      expect(tones(c)[2], name).toEqual(['bull']);
    }
  });

  it('reads a policy rate above forecast as a miss', () => {
    at(TS + 1);
    const cases = [
      { name: 'Federal Funds Rate', actual: '4.25%', forecast: '4.00%', row: 'missed fc by 0.25pp' },
      { name: 'BOJ Policy Rate', actual: '1.00%', forecast: '0.75%', row: 'missed fc by 0.25pp' },
      { name: 'Official Bank Rate', actual: '4.00%', forecast: '3.75%', row: 'missed fc by 0.25pp' },
      { name: 'Main Refinancing Rate', actual: '2.90%', forecast: '2.65%', row: 'missed fc by 0.25pp' },
    ];
    for (const { name, actual, forecast, row } of cases) {
      const c = card(econ({ name, actual, forecast }));
      expect(text(c)[2], name).toBe(row);
      expect(tones(c)[2], name).toEqual(['bear']);
    }
  });

  it('reads a policy rate below forecast as a beat', () => {
    at(TS + 1);
    const cases = [
      { name: 'Federal Funds Rate', actual: '3.75%', forecast: '4.00%', row: 'beat fc by 0.25pp' },
      { name: 'BOJ Policy Rate', actual: '0.50%', forecast: '0.75%', row: 'beat fc by 0.25pp' },
      { name: 'Official Bank Rate', actual: '3.50%', forecast: '3.75%', row: 'beat fc by 0.25pp' },
      { name: 'Main Refinancing Rate', actual: '2.40%', forecast: '2.65%', row: 'beat fc by 0.25pp' },
    ];
    for (const { name, actual, forecast, row } of cases) {
      const c = card(econ({ name, actual, forecast }));
      expect(text(c)[2], name).toBe(row);
      expect(tones(c)[2], name).toEqual(['bull']);
    }
  });

  it('keeps a rate that is no policy rate on the default side', () => {
    // Guards a rule that would take any name holding "rate".
    at(TS + 1);
    const cases = [
      { name: 'Capacity Utilization Rate', actual: '77.5%', forecast: '77.3%', row: 'beat fc by 0.2pp' },
    ];
    for (const { name, actual, forecast, row } of cases) {
      const c = card(econ({ name, actual, forecast }));
      expect(text(c)[2], name).toBe(row);
      expect(tones(c)[2], name).toEqual(['bull']);
    }
  });

  it('says a release after the lead is awaited, then never seen', () => {
    const members = [econ(), econ({ name: 'PPI m/m', actual: null })];
    at(TS + 1);
    const early = text(card(...members));
    expect(early.slice(early.indexOf('+1 more this bar') + 1)).toEqual([
      `${CLOCK} PPI m/m`,
      'Fc 0.1% · Prev 0.1%',
      'awaiting print',
    ]);
    at(TS + GRACE_S + 1);
    const late = text(card(...members));
    expect(late.slice(late.indexOf('+1 more this bar') + 1)).toEqual([
      `${CLOCK} PPI m/m`,
      'Fc 0.1% · Prev 0.1%',
      'no print recorded',
    ]);
  });

  it('adds no state row under a Medium release after the lead', () => {
    const members = [
      econ(),
      econ({ name: 'ISM Services PMI', medium: true, actual: null, forecast: '51.5', previous: '52.0' }),
    ];
    at(TS + 1);
    const early = text(card(...members));
    expect(early.slice(early.indexOf('+1 more this bar') + 1)).toEqual([
      `${CLOCK} ISM Services PMI`,
      'Fc 51.5 · Prev 52.0',
    ]);
    at(TS + GRACE_S + 1);
    const late = text(card(...members));
    expect(late.slice(late.indexOf('+1 more this bar') + 1)).toEqual([
      `${CLOCK} ISM Services PMI`,
      'Fc 51.5 · Prev 52.0',
    ]);
  });

  it('says nothing about a bar holding one release', () => {
    at(TS + 1);
    expect(text(card(econ())).some((r) => r.includes('more this bar'))).toBe(false);
  });
});

/**
 * `parseRelease` (news-mark plan A.0). The surprise row's whole content, and the one
 * place a card does arithmetic on wire text rather than printing it.
 */
describe('parseRelease', () => {
  it('subtracts two readings that share a suffix', () => {
    expect(parseRelease('0.2%', '0.1%')).toEqual({ text: 'beat fc by 0.1pp', tone: 'bull' });
    expect(parseRelease('227K', '230K')).toEqual({ text: 'missed fc by 3K', tone: 'bear' });
    expect(parseRelease('1.5', '1.2')).toEqual({ text: 'beat fc by 0.3', tone: 'bull' });
    expect(parseRelease('3.4M', '3.4M')).toEqual({ text: 'in line with fc' });
  });

  it('keeps the decimals the feed itself used', () => {
    // Rather than a fixed width. `0.2 - 0.1` is 0.30000000000000004 in binary floating
    // point, so a raw subtraction prints seventeen digits of noise.
    expect(parseRelease('0.20%', '0.10%')?.text).toBe('beat fc by 0.10pp');
    expect(parseRelease('1.25', '1.2')?.text).toBe('beat fc by 0.05');
  });

  it('reads a signed reading as signed', () => {
    expect(parseRelease('-0.1%', '0.1%')).toEqual({ text: 'missed fc by 0.2pp', tone: 'bear' });
    expect(parseRelease('0.1%', '-0.1%')).toEqual({ text: 'beat fc by 0.2pp', tone: 'bull' });
  });

  it('returns nothing rather than a wrong number when the two do not compare', () => {
    // Every one of these is a real shape on this feed. A suffix mismatch is the dangerous
    // one, because both sides parse and the subtraction would silently succeed.
    expect(parseRelease('227K', '0.1%')).toBeNull();
    expect(parseRelease('0.50|0.75', '0.50')).toBeNull();
    expect(parseRelease('< 0.1%', '0.1%')).toBeNull();
    expect(parseRelease('', '0.1%')).toBeNull();
    expect(parseRelease(null, '0.1%')).toBeNull();
    expect(parseRelease('0.1%', null)).toBeNull();
  });

  it('takes the beat side from its caller when lower is better', () => {
    expect(parseRelease('4.2%', '4.1%', true)).toEqual({ text: 'missed fc by 0.1pp', tone: 'bear' });
    expect(parseRelease('197K', '200K', true)).toEqual({ text: 'beat fc by 3K', tone: 'bull' });
    expect(parseRelease('4.1%', '4.1%', true)).toEqual({ text: 'in line with fc' });
  });
});
