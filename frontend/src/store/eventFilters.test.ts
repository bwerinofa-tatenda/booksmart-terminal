import { beforeEach, describe, expect, it } from 'vitest';
import { TAPE_KINDS } from '../features/orderflow/tapeEvent';
import { applyTapeFilter } from '../features/orderflow/tapeFilter';
import {
  EVENT_FILTER_DEFAULTS,
  migrateEventFilters,
  toTapeFilter,
  useEventFiltersStore,
  withEventFilterDefaults,
  type ProductEventFilter,
} from './eventFilters';

describe('withEventFilterDefaults', () => {
  it('allowlists kinds, dropping anything not a real tape kind', () => {
    const out = withEventFilterDefaults({ kinds: ['SWEEP', 'NOT_A_KIND', 'SWEEP'] as never });
    expect(out.kinds).toEqual(['SWEEP']); // junk dropped, duplicate collapsed
  });

  it('PRESERVES an empty selection — it is a choice the operator can make', () => {
    expect(withEventFilterDefaults({ kinds: [] }).kinds).toEqual([]);
  });

  it('falls back only when kinds is not an array at all', () => {
    expect(withEventFilterDefaults({ kinds: 'SWEEP' as never }).kinds).toEqual(TAPE_KINDS);
    expect(withEventFilterDefaults({ kinds: null as never }).kinds).toEqual(TAPE_KINDS);
  });

  it('coerces a junk side and a junk minSize', () => {
    const out = withEventFilterDefaults({ side: 'sideways' as never, minSize: -5 });
    expect(out.side).toBe('ALL');
    expect(out.minSize).toBe(0);
    expect(withEventFilterDefaults({ minSize: NaN }).minSize).toBe(0);
    expect(withEventFilterDefaults({ minSize: Infinity }).minSize).toBe(0);
    expect(withEventFilterDefaults({ minSize: 250 }).minSize).toBe(250); // a real value survives
  });
});

/**
 * The trap this slice exists to avoid: `TapeFilter.kinds` is a `Set`, and a `Set`
 * JSON-serialises to `{}`. Persisting the filter model directly would rehydrate an
 * EMPTY selection, which matches no events — the tape would come back blank rather
 * than merely un-filtered, reading as a broken page instead of a lost setting.
 */
describe('kinds survives a JSON round-trip (the Set trap)', () => {
  const row = { kind: 'SWEEP' as const, ts: 1, size: 10, side: 'BUY', price: 1 };

  it('an array round-trips; the Set it replaces would not', () => {
    const stored: ProductEventFilter = { kinds: ['SWEEP'], side: 'ALL', minSize: 0 };
    const revived = withEventFilterDefaults(JSON.parse(JSON.stringify(stored)));
    expect(revived.kinds).toEqual(['SWEEP']);
    expect(applyTapeFilter([row] as never, toTapeFilter(revived))).toHaveLength(1);

    // What persisting the Set-shaped model would have produced.
    const asSet = JSON.parse(JSON.stringify({ kinds: new Set(['SWEEP']), side: 'ALL', minSize: 0 }));
    expect(asSet.kinds).toEqual({});
    expect(applyTapeFilter([row] as never, toTapeFilter(withEventFilterDefaults(asSet)))).toHaveLength(1);
    // ^ non-array → defaults (all kinds on), which is the safe fallback; the point is
    // that the stored selection itself is gone.
    expect(withEventFilterDefaults(asSet).kinds).toEqual(TAPE_KINDS);
  });

  it('toTapeFilter rebuilds the Set the filter model consumes', () => {
    const f = toTapeFilter({ kinds: ['SWEEP', 'ABSORPTION'], side: 'BUY', minSize: 3 });
    expect(f.kinds.has('SWEEP')).toBe(true);
    expect(f.kinds.has('LARGE_TRADE')).toBe(false);
    expect(f.side).toBe('BUY');
    expect(f.minSize).toBe(3);
  });
});

describe('useEventFiltersStore', () => {
  beforeEach(() => {
    useEventFiltersStore.setState(migrateEventFilters(undefined) as never);
  });

  it('defaults every product to all-types-on', () => {
    expect(useEventFiltersStore.getState().get('gc')).toEqual(EVENT_FILTER_DEFAULTS);
  });

  it('keeps products independent — MIN SIZE is not comparable across them', () => {
    useEventFiltersStore.getState().set('gc', { minSize: 50 });
    expect(useEventFiltersStore.getState().get('gc').minSize).toBe(50);
    expect(useEventFiltersStore.getState().get('es').minSize).toBe(0);
  });

  it('patches one field without dropping the others', () => {
    useEventFiltersStore.getState().set('gc', { kinds: ['SWEEP'] });
    useEventFiltersStore.getState().set('gc', { side: 'BUY' });
    const gc = useEventFiltersStore.getState().get('gc');
    expect(gc.kinds).toEqual(['SWEEP']);
    expect(gc.side).toBe('BUY');
  });
});

describe('migrateEventFilters', () => {
  it('coerces every persisted product and fills absent ones', () => {
    const out = migrateEventFilters({
      byProduct: { gc: { kinds: ['SWEEP', 'bogus'], side: 'BUY', minSize: 7 } },
    });
    expect(out.byProduct.gc).toEqual({ kinds: ['SWEEP'], side: 'BUY', minSize: 7 });
    expect(out.byProduct.es).toEqual(EVENT_FILTER_DEFAULTS);
  });

  it('a shapeless or absent blob yields fresh defaults', () => {
    expect(migrateEventFilters(undefined).byProduct.gc).toEqual(EVENT_FILTER_DEFAULTS);
    expect(migrateEventFilters({ nope: 1 }).byProduct.nq).toEqual(EVENT_FILTER_DEFAULTS);
  });
});

/**
 * A kind introduced AFTER a blob was persisted is not a deselected kind (§5 P6
 * step 4). `withEventFilterDefaults` allowlists with `TAPE_KINDS.filter((k) =>
 * raw.includes(k))`, so a v1 array written before EPISODE existed cannot contain
 * it and the kind arrives switched OFF for every existing operator. That is the
 * worst failure shape available here: the tape looks deployed and shows nothing,
 * with no error to grep for. The persist version is what separates "did not
 * exist" from "turned off", so the migration has to read it.
 */
describe('migrateEventFilters — a kind added after v1 is ON, not deselected', () => {
  it('a v1 blob gains EPISODE, in TAPE_KINDS order', () => {
    const out = migrateEventFilters(
      { byProduct: { gc: { kinds: ['SWEEP'], side: 'ALL', minSize: 0 } } },
      1,
    );
    expect(out.byProduct.gc.kinds).toEqual(['SWEEP', 'EPISODE']);
  });

  it('a deliberately EMPTY selection stays empty', () => {
    // The one case where absent really does mean "show me nothing". Unioning a
    // kind into it would resurrect a selection the operator cleared on purpose,
    // and the existing arm above rules that an empty array is preserved.
    const out = migrateEventFilters({ byProduct: { gc: { kinds: [] } } }, 1);
    expect(out.byProduct.gc.kinds).toEqual([]);
  });

  it('a current-version blob is left exactly as stored', () => {
    const out = migrateEventFilters(
      { byProduct: { gc: { kinds: ['SWEEP'], side: 'ALL', minSize: 0 } } },
      2,
    );
    expect(out.byProduct.gc.kinds).toEqual(['SWEEP']);
  });

  it('the store persists at version 2 and hands the version to the migration', () => {
    // The load-bearing arm. A migration that reads the version is inert if the
    // persist config drops it on the way in, which is exactly what the v1 lambda
    // did, and nothing above would notice.
    const opts = useEventFiltersStore.persist.getOptions();
    expect(opts.version).toBe(2);
    const migrated = opts.migrate?.(
      { byProduct: { gc: { kinds: ['SWEEP'], side: 'ALL', minSize: 0 } } },
      1,
    ) as { byProduct: Record<string, ProductEventFilter> };
    expect(migrated.byProduct.gc.kinds).toContain('EPISODE');
  });
});
