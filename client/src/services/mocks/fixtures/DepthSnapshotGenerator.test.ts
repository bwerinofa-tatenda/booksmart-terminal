import { afterEach, describe, expect, it, vi } from 'vitest';
import type { DataSource } from '../../data-source/DataSource';
import { EventType } from '../../data-source/DataSource';
import type { TradeEventGenerator } from './TradeEventGenerator';
import type { DepthLevel, DepthSnapshotEvent } from '@/types/events';
import {
  DepthSnapshotGenerator,
  selectTopDepthLevels,
} from './DepthSnapshotGenerator';

afterEach(() => {
  vi.restoreAllMocks();
});

describe('selectTopDepthLevels', () => {
  it('keeps the 10 highest-volume levels and returns them price-sorted', () => {
    const levels: DepthLevel[] = [
      { p: 100.9, bs: 0, as: 1 },
      { p: 99.4, bs: 12, as: 0 },
      { p: 100.7, bs: 0, as: 2 },
      { p: 99.5, bs: 11, as: 0 },
      { p: 100.5, bs: 0, as: 3 },
      { p: 99.6, bs: 10, as: 0 },
      { p: 100.3, bs: 0, as: 4 },
      { p: 99.7, bs: 9, as: 0 },
      { p: 100.1, bs: 0, as: 5 },
      { p: 99.8, bs: 8, as: 0 },
      { p: 100.0, bs: 0, as: 7 },
      { p: 99.9, bs: 6, as: 0 },
    ];

    const selected = selectTopDepthLevels(levels, 10);
    const expected = levels
      .filter((level) => {
        const volume = level.bs + level.as;
        return volume !== 1 && volume !== 2;
      })
      .sort((a, b) => a.p - b.p);

    expect(selected).toHaveLength(10);
    expect(selected).toEqual(expected);
  });
});

describe('DepthSnapshotGenerator', () => {
  it('publishes depth snapshots capped to the 10 strongest resting-order levels', () => {
    vi.spyOn(Math, 'random').mockReturnValue(0.5);

    const publish = vi.fn();
    const dataSource = {
      publish,
      subscribe: vi.fn(() => () => undefined),
    } as unknown as DataSource;
    const tradeGen = {
      currentPrice: 4825,
    } as unknown as TradeEventGenerator;
    const generator = new DepthSnapshotGenerator(dataSource, tradeGen);
    const emit = (generator as unknown as { emit: () => void }).emit.bind(generator);

    emit();

    expect(publish).toHaveBeenCalledTimes(1);

    const [eventType, event] = publish.mock.calls[0] as [string, DepthSnapshotEvent];

    expect(eventType).toBe(EventType.DEPTH_SNAPSHOT);
    expect(event.levels).toHaveLength(10);
    expect(event.levels).toEqual([...event.levels].sort((a, b) => a.p - b.p));
    expect(event.levels.map((level) => Number(level.p.toFixed(1)))).toEqual([
      4824.5,
      4824.6,
      4824.7,
      4824.8,
      4824.9,
      4825.1,
      4825.2,
      4825.3,
      4825.4,
      4825.5,
    ]);
  });
});
