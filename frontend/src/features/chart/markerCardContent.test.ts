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
  BiasPinLive,
  EventPinLive,
  LargeTradeLive,
  NewsPinLive,
  ReactionPinLive,
  SignalPinLive,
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

function signal(over: Partial<SignalPinLive> = {}): MarkHit {
  const mark: SignalPinLive = { ts: TS, price: 3450.5, dir: 'B', invalidated: false, ...over };
  return { ...GEOM, kind: 'signal', mark };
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
    for (const hit of [largeTrade(), eventPin('absorption'), signal(), reaction()]) {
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

describe('markerCardContent - signal pins', () => {
  it('reads the direction as LONG and SHORT rather than as a side', () => {
    expect(markerCardContent(signal(), 1).label).toBe('SIGNAL LONG');
    expect(markerCardContent(signal({ dir: 'S' }), 1).label).toBe('SIGNAL SHORT');
  });

  it('carries the price with no size, because a signal has none', () => {
    expect(text(signal())).toEqual(['@ 3450.5']);
  });

  // Mutation-driven. The size row is pinned to the product's decimals two describes up,
  // but the price-only row is formatted by a different helper, and every arm above it
  // uses a price whose raw toString already equals its one-decimal form. So a mapper
  // printing the raw number passed all of them.
  it('formats the price-only row through the product decimals too', () => {
    expect(text(signal({ price: 7751.75 }), 2)).toEqual(['@ 7751.75']);
    expect(text(signal({ price: 7751.75 }), 0)).toEqual(['@ 7752']);
  });

  // D75 keeps an invalidated call on the chart at reduced alpha, so the chart stays the
  // record of what was called and how it resolved. Without this line, hovering a dimmed
  // arrow says nothing about why it is dim.
  it('notes an invalidated call, and notes nothing on a live one', () => {
    expect(markerCardContent(signal({ invalidated: true }), 1).note).toBe('INVALIDATED');
    expect(markerCardContent(signal(), 1).note).toBeUndefined();
  });

  it('accents an invalidated call by its direction, the same as a live one', () => {
    // The de-emphasis is the mark's, not the card's: the card is up because the trader
    // asked for this one, so telling them the direction is the whole point of opening it.
    expect(markerCardContent(signal({ dir: 'S', invalidated: true }), 1).accent).toBe('bear');
  });
});

/**
 * L3 step 11. The bias card, which is the one card that must be unable to read like a
 * trade: an emission has no entry, no stop and no target, and the card is where that
 * would otherwise be invented.
 *
 * The narrative is asserted line for line rather than by a shape, because the card
 * PRINTS the payload's own sentence. `BiasLedger.changelog` and
 * `EpisodeEmission.reasoning` compose it by arithmetic on the server, so a card
 * recomposing it here would be a second sentence that can disagree with the one
 * Telegram already sent.
 */
describe('markerCardContent - bias marks (L3 step 11)', () => {
  const NARRATIVE = [
    'short case 0.71, up from 0.58: RESOLVED_HOLD at 3408 (+0.10), FLOW_DELTA (+0.03)',
    'Confirmed by RESOLVED_HOLD held at 3408, 600s old.',
    'Conviction 0.71 against a 0.60 threshold.',
  ].join('\n');

  const emission = (over: Partial<BiasPinLive> = {}): BiasPinLive => ({
    ts: TS,
    code: 'BIAS-1',
    side: 'S',
    conviction: 0.71,
    threshold: 0.6,
    levelPrice: 3408.5,
    reasoning: NARRATIVE,
    ...over,
  });

  function bias(over: Partial<BiasPinLive> = {}): MarkHit {
    return { ...GEOM, kind: 'bias', mark: [emission(over)] };
  }

  /** A step-12 group: the collapse hands the card every member, newest first. */
  function group(...members: BiasPinLive[]): MarkHit {
    return { ...GEOM, kind: 'bias', mark: [emission(), ...members] };
  }

  it('labels it BIAS and reads the side as LONG and SHORT', () => {
    // Not "SIGNAL". The list surface already says BIAS on its badge
    // (`SignalBoard.tsx:183`), and two words for one thing is how a trader comes to
    // believe there are two things.
    expect(markerCardContent(bias({ side: 'B' }), 1).label).toBe('BIAS LONG');
    expect(markerCardContent(bias(), 1).label).toBe('BIAS SHORT');
  });

  it('accents by side', () => {
    expect(markerCardContent(bias({ side: 'B' }), 1).accent).toBe('bull');
    expect(markerCardContent(bias(), 1).accent).toBe('bear');
  });

  it('prints the confirming level through the product decimals', () => {
    // Section 4.3 item 4, and it is also L4's tether terminus, so the number the card
    // prints and the number the tether points at have to be the same one.
    expect(text(bias())[0]).toBe('@ 3408.5');
    expect(text(bias(), 2)[0]).toBe('@ 3408.50');
  });

  it('carries the payload narrative line for line, rather than recomposing it', () => {
    expect(text(bias()).slice(1)).toEqual(NARRATIVE.split('\n'));
  });

  it('prints the level alone when the narrative is blank', () => {
    // An emission stored before the field existed. A blank string appended as a row
    // would be an empty line under the level, which reads as data that failed to arrive.
    expect(text(bias({ reasoning: '' }))).toEqual(['@ 3408.5']);
  });

  it('omits the level row rather than printing a dash when there is no level', () => {
    expect(text(bias({ levelPrice: null, reasoning: '' }))).toEqual([]);
  });

  it('carries a meter at the conviction against its gate, toned by side', () => {
    // Section 4.3 item 1 is the whole reason this is a meter and not a number: the
    // predicate has two limbs, and a reader cannot tell a 0.71 that fired from a 0.71
    // that did not unless the gate is on screen beside it.
    expect(markerCardContent(bias(), 1).meter).toEqual({ value: 0.71, gate: 0.6, tone: 'bear' });
    expect(markerCardContent(bias({ side: 'B' }), 1).meter?.tone).toBe('bull');
  });

  it('omits the meter when either number is missing', () => {
    // `in`, not `toBeUndefined`: `toEqual` ignores an undefined-valued key, so an
    // implementation writing `meter: undefined` would pass a comparison and still put
    // an empty bar on the card.
    expect('meter' in markerCardContent(bias({ conviction: null }), 1)).toBe(false);
    expect('meter' in markerCardContent(bias({ threshold: null }), 1)).toBe(false);
  });

  it('carries the emission time', () => {
    expect(markerCardContent(bias(), 1).time).toBe(CLOCK);
  });

  /**
   * D482. A tablet this capsule covers whole draws no glyph and pushes no hit entry, so
   * this card is the only place that release exists at all.
   */
  describe('a release the capsule covers', () => {
    const release = (over: Partial<NewsPinLive> = {}): NewsPinLive => ({
      ts: TS_LATER,
      key: '2026-08-31|13:30|USD|Core CPI m/m',
      kind: 'econ',
      name: 'Core CPI m/m',
      country: 'USD',
      actual: '0.2%',
      forecast: '0.1%',
      previous: '0.1%',
      ...over,
    });

    const covered = (...under: NewsPinLive[]): MarkHit => ({
      ...GEOM,
      kind: 'bias',
      mark: [emission()],
      under: under as [NewsPinLive, ...NewsPinLive[]],
    });

    it('prints the release, which nothing else on the screen names', () => {
      expect(text(covered(release())).slice(-2)).toEqual([
        'release this bar',
        `${CLOCK_LATER} Core CPI m/m · beat fc by 0.1pp`,
      ]);
    });

    it('prints every covered release, one line each on the news card pattern', () => {
      expect(text(covered(release(), release({ name: 'Unemployment Claims' }))).slice(-3)).toEqual([
        'release this bar',
        `${CLOCK_LATER} Core CPI m/m · beat fc by 0.1pp`,
        `${CLOCK_LATER} Unemployment Claims · beat fc by 0.1pp`,
      ]);
    });

    /**
     * F4 of the phase review. Cover is decided by pixel distance and so by the zoom, so
     * one wheel notch decides whether the trader reads this release on its own tablet or
     * on the capsule over it. The surprise is the one number that says whether the print
     * mattered, so it travels; the rest of the news card does not, or the release section
     * grows longer than the emission it is context for.
     */
    it('carries the surprise, which is the half of the print a trader acts on', () => {
      expect(text(covered(release({ actual: '227K', forecast: '230K' }))).slice(-1)).toEqual([
        `${CLOCK_LATER} Core CPI m/m · missed fc by 3K`,
      ]);
    });

    it('colours the surprise alone, so the release name stays neutral context', () => {
      // The tone is the whole reason this is two spans and not one string. A bias card
      // must not read like a call, so the beat is coloured and the name it hangs off is
      // not, which is the same split the news card draws.
      expect(tones(covered(release())).at(-1)).toEqual([null, 'bull']);
    });

    it('drops the surprise when the two cannot honestly be subtracted', () => {
      // Fails closed through the same `parseRelease` the news card uses, so a unit
      // mismatch cannot print a reading in no unit at all. One implementation, so the
      // two cards cannot disagree about the same release.
      expect(text(covered(release({ actual: '227K', forecast: '0.1%' }))).slice(-1)).toEqual([
        `${CLOCK_LATER} Core CPI m/m`,
      ]);
      expect(text(covered(release({ forecast: null }))).slice(-1)).toEqual([
        `${CLOCK_LATER} Core CPI m/m`,
      ]);
    });

    it('keeps the emission reading first, so the release is context and not the lead', () => {
      // The bias card is the one card that must not read like a trade, and a release
      // above the level would make the release look like the reason to act on it.
      expect(text(covered(release()))[0]).toBe('@ 3408.5');
    });

    it('says nothing about releases on a bar that covers none', () => {
      expect(text(bias())).not.toContain('release this bar');
    });
  });

  /**
   * L3 step 12. The card is the only place a collapsed group is legible: the capsule
   * shows the latest score and nothing else, so a burst of three would otherwise read as
   * one emission and the two the trader cannot see are the ones that show the case
   * BUILDING.
   */
  describe('a collapsed group', () => {
    /** Derived from the zone, not from the module under test, for the reason at the top
     *  of this file. `Date` alone would follow the host and read the axis wrong. */
    const clockAt = (ts: number) => harare.format(ts * 1000);
    const earlier = emission({ ts: TS - 600, code: 'BIAS-0', conviction: 0.58 });

    it('leads with the newest member, whole', () => {
      // Everything the single-member card prints, unchanged. The group adds lines; it
      // does not replace the reading with a summary of one.
      const c = markerCardContent(group(earlier), 1);
      expect(c.label).toBe('BIAS SHORT');
      expect(c.meter).toEqual({ value: 0.71, gate: 0.6, tone: 'bear' });
      expect(text(group(earlier)).slice(0, 4)).toEqual(['@ 3408.5', ...NARRATIVE.split('\n')]);
    });

    it('lists each older member on one line, newest first', () => {
      // One line, not a narrative each: three full narratives is a card taller than the
      // chart, and the older readings are here to show the direction of travel.
      const oldest = emission({ ts: TS - 1200, code: 'BIAS-X', side: 'B', conviction: 0.4 });
      expect(text(group(earlier, oldest)).slice(4)).toEqual([
        `${clockAt(TS - 600)} SHORT 0.58`,
        `${clockAt(TS - 1200)} LONG 0.40`,
      ]);
    });

    it('tones each older line by ITS OWN side', () => {
      // A group is not one case. A long emission and a short one can land on one bar, and
      // a line coloured by the lead would say the opposite of what it reads.
      const flipped = emission({ ts: TS - 600, code: 'BIAS-0', side: 'B', conviction: 0.58 });
      const rows = markerCardContent(group(flipped), 1).rows;
      expect(rows[rows.length - 1].map((s) => s.tone)).toContain('bull');
    });

    it('drops the score from an older line that has none, rather than printing a blank', () => {
      const scoreless = emission({ ts: TS - 600, code: 'BIAS-0', conviction: null });
      expect(text(group(scoreless)).slice(4)).toEqual([`${clockAt(TS - 600)} SHORT`]);
    });

    it('spans the time from the oldest member to the newest', () => {
      // The LQM cluster card's own rule (`markerCardContent.ts:179`), and for the same
      // reason: one stamp on a merged mark says the burst happened at an instant.
      expect(markerCardContent(group(earlier), 1).time).toBe(`${clockAt(TS - 600)} to ${CLOCK}`);
      expect(markerCardContent(bias(), 1).time).toBe(CLOCK);
    });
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
    key: '2026-08-31|13:30|USD|Core CPI m/m',
    kind: 'econ',
    name: 'Core CPI m/m',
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
    expect(c.label).toBe('Core CPI m/m');
    expect(c.accent).toBe('neutral');
    expect(c.time).toBe(CLOCK);
    expect(c.meter).toBeUndefined();
  });

  it('describes the group LEAD, the member the tablet and the tether key on', () => {
    // newsGroups sorts econ ahead of headline, so a bar carrying the CPI print and the FF
    // story about it leads on the print. A card titled by any other member would name the
    // story while the hovered tablet's own rule points at the print.
    at(TS + 1);
    expect(markerCardContent(card(econ(), headline()), 1).label).toBe('Core CPI m/m');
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

  it('counts the rest of the bar and names them, one line each', () => {
    // The tablet is one mark for the whole bar, so the card is where the other releases
    // on it exist at all.
    at(TS + 1);
    const r = text(card(econ(), econ({ ts: TS + 60, name: 'PPI m/m' }), headline()));
    expect(r).toContain('+2 more this bar');
    // The whole tail, not its last two lines: the lead is described by the rows ABOVE the
    // count and naming it again here would read as a fourth release on the bar.
    expect(r.slice(r.indexOf('+2 more this bar') + 1)).toEqual([
      `${clockAt(TS + 60)} PPI m/m`,
      `${CLOCK} Fed speaker crosses the wires`,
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
});
