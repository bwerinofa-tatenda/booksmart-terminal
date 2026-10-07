/**
 * The active product's topic set, and the opt-in that carries the live column.
 *
 * `HEAT_COLUMN` is not like the other topics and the difference is the reason
 * this file exists. Every entry in the matrix is a JSON broadcast the server
 * emits whether or not anybody is listening; the live column is a 20 Hz binary
 * tail whose PRODUCTION is gated on there being a subscriber, so asking for it
 * is what makes the server walk the book twenty times a second. It is therefore
 * off by default and asked for explicitly, and both halves are pinned here.
 *
 * D357 is why it is in this file at all. Phase 2's exit criterion is columns
 * arriving in a browser and Step 3.5 was to write the subscription, so the phase
 * could not meet its own criterion; the operator went with pulling the
 * subscription forward.
 */

import { describe, expect, it } from 'vitest';

import {
  BASE_TOPICS,
  HEAT_TOPIC,
  PEEK_TOPICS,
  WATCHLIST_TOPICS,
  activeProductTopics,
  liveHeatRequested,
  topicsForSection,
  withExtraTopics,
} from './topics';

describe('the live column opt-in', () => {
  it('is off when nothing asks for it', () => {
    expect(liveHeatRequested('')).toBe(false);
  });

  it('is on for ?heat=1', () => {
    expect(liveHeatRequested('?heat=1')).toBe(true);
  });

  it('is on for ?heat=1 among other parameters', () => {
    // The real shape: the operator opens the dashboard they already use and
    // appends the flag, so it is never the only parameter.
    expect(liveHeatRequested('?live=0&heat=1')).toBe(true);
  });

  it('is off for a value that is not 1', () => {
    // Exact-match and not truthiness. `?heat=0` reading as ON is the failure
    // that would arm the tail for somebody trying to turn it off.
    expect(liveHeatRequested('?heat=0')).toBe(false);
    expect(liveHeatRequested('?heat=true')).toBe(false);
  });
});

describe('the active product topic set', () => {
  it('is the section set when the column is not asked for', () => {
    // The control. Without it every case below passes on a function that
    // appends the column unconditionally, which is the expensive direction.
    const topics = activeProductTopics('chart');

    expect(topics).toEqual(topicsForSection('chart'));
    expect(topics).not.toContain(HEAT_TOPIC);
  });

  it('appends the column when it is asked for', () => {
    const topics = activeProductTopics('chart', { heat: true });

    expect(topics).toContain(HEAT_TOPIC);
    // Appended to the section set rather than replacing it: a route that asked
    // for the column and lost its own topics would render an empty chart.
    for (const topic of topicsForSection('chart')) expect(topics).toContain(topic);
  });

  it('carries NEWS_STATE on the chart section and nowhere else', () => {
    // A section topic rather than a base one. The snapshot is the whole 14-day
    // window in one frame and only the chart's time axis draws it, so a route
    // that cannot show a news mark must not ask the server to send it one.
    expect(topicsForSection('chart') as readonly string[]).toContain('NEWS_STATE');
    expect(BASE_TOPICS as readonly string[]).not.toContain('NEWS_STATE');
    expect(topicsForSection('flow') as readonly string[]).not.toContain('NEWS_STATE');
  });

  it('drops LARGE_TRADE_FT from the chart and keeps it on orderflow', () => {
    // `subscribe` REPLACES the server-side filter, so a topic in this list is a stream the
    // server pushes for as long as the route is open. The chart drew follow-through as a
    // star and the operator had that removed (2026-09-04), which left the subscription with
    // no consuming surface: every event was parsed, cursored and dropped. The orderflow
    // half is the control - the event still has a reader there, so this is a partition and
    // not a retirement, and a fix that deleted the topic outright would fail here.
    expect(topicsForSection('chart') as readonly string[]).not.toContain('LARGE_TRADE_FT');
    expect(topicsForSection('orderflow') as readonly string[]).toContain('LARGE_TRADE_FT');
  });

  it('carries the base set with no section, and the column with it', () => {
    // The boot path. A direct load with no section in the URL takes this
    // branch, and it is a separate branch from the one above rather than the
    // same one with a default.
    expect(activeProductTopics(undefined)).toEqual(BASE_TOPICS);
    expect(activeProductTopics(undefined, { heat: true })).toContain(HEAT_TOPIC);
  });

  it('carries OUTLOOK and SPECIALIST_CYCLE on the intel section and nowhere else', () => {
    expect(topicsForSection('intel') as readonly string[]).toContain('OUTLOOK');
    expect(topicsForSection('intel') as readonly string[]).toContain('SPECIALIST_CYCLE');
    expect(BASE_TOPICS as readonly string[]).not.toContain('OUTLOOK');
    expect(topicsForSection('chart') as readonly string[]).not.toContain('OUTLOOK');
  });

  it('subscribes to no brief topic, on the base set or on any section', () => {
    const sections = ['chart', 'flow', 'orderflow', 'structure', 'options', 'intel'] as const;
    const all = [BASE_TOPICS, ...sections.map((s) => topicsForSection(s))].flat() as readonly string[];
    expect(all).not.toContain('MARKET_BRIEF');
    // The control: the same sweep does see a topic that is subscribed.
    expect(all).toContain('OUTLOOK');
  });

  it('subscribes to no signal topic, on the base set or on any section', () => {
    const sections = ['chart', 'flow', 'orderflow', 'structure', 'options', 'intel'] as const;
    const all = [BASE_TOPICS, ...sections.map((s) => topicsForSection(s))].flat() as readonly string[];
    expect(all).not.toContain('SIGNAL_CREATED');
    expect(all).not.toContain('SIGNAL_UPDATED');
    // The control: the same sweep does see a topic that is subscribed.
    expect(all).toContain('OUTLOOK');
  });
});

describe('the topics a setting adds to a connection', () => {
  it('leaves a set as it is when nothing is added', () => {
    // The control, and the default: with notifications off every connection asks
    // the server for exactly what it asked for before the setting existed.
    expect(withExtraTopics(WATCHLIST_TOPICS, [])).toEqual(WATCHLIST_TOPICS);
    expect(withExtraTopics(PEEK_TOPICS, [])).toEqual(PEEK_TOPICS);
    expect(activeProductTopics('flow', { extra: [] })).toEqual(topicsForSection('flow'));
  });

  it('adds the extras to a watchlist and a peek connection', () => {
    expect(withExtraTopics(WATCHLIST_TOPICS, ['LARGE_TRADE', 'OUTLOOK'])).toEqual([
      'PRICE_TICK',
      'LARGE_TRADE',
      'OUTLOOK',
    ]);
    expect(withExtraTopics(PEEK_TOPICS, ['NEWS_STATE'])).toEqual(['PRICE_TICK', 'DELTA', 'SVI', 'NEWS_STATE']);
  });

  it('adds the extras to the active section and keeps the section set whole', () => {
    const topics = activeProductTopics('flow', { extra: ['LARGE_TRADE', 'NEWS_STATE'] });
    expect(topics).toContain('LARGE_TRADE');
    expect(topics).toContain('NEWS_STATE');
    for (const topic of topicsForSection('flow')) expect(topics).toContain(topic);
  });

  it('sends a topic once when the section already carries it', () => {
    const topics = activeProductTopics('chart', { extra: ['LARGE_TRADE', 'OUTLOOK'], heat: true });
    expect(topics.filter((t) => t === 'LARGE_TRADE')).toHaveLength(1);
    expect(topics).toContain('OUTLOOK');
    expect(topics).toContain(HEAT_TOPIC);
  });

  it('adds the extras with no section in the route', () => {
    expect(activeProductTopics(undefined, { extra: ['OUTLOOK'] })).toEqual([...BASE_TOPICS, 'OUTLOOK']);
  });
});
