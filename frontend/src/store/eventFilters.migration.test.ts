import { describe, expect, it, vi } from 'vitest';

/**
 * A1 (P6 review rev 2, leg A) — the migration has to fire for the NEXT kind, not
 * only for the last one.
 *
 * `migrateProductEventFilter` gates its union on a flat literal `version < 2`,
 * while `withKindsAddedAfterV1` unions in EVERY member of `TAPE_KINDS_AFTER_V1`.
 * The two only agree while that list holds a single entry, which is why the rest
 * of the suite stays green: today's data cannot separate them. Add an eighth kind,
 * append it to the list as its own docstring instructs, bump the version to 3, and
 * every v2 blob — which after P6 deploys is every operator — takes the no-union
 * branch, gets the kind allowlisted out by `withEventFilterDefaults`, and receives
 * it switched OFF. That is verbatim the failure the docstring at `eventFilters.ts`
 * says the code exists to prevent, and verbatim F1 of the rev-1 report one version
 * later, now reaching the persisted store and the server blob at once.
 *
 * So the eighth kind is mocked into existence here, introduced at version 3,
 * because that is the first moment the two rules disagree. The mock supplies BOTH
 * the flat list and the introduction map, so this file is identical either side of
 * the fix and what turns from red to green is the code rather than the test.
 *
 * It is a file of its own because `vi.mock` is hoisted over the whole module graph
 * of the file it sits in: widening `TAPE_KINDS` would move `EVENT_FILTER_DEFAULTS`
 * underneath every other arm in `eventFilters.test.ts`.
 */
vi.mock('../features/orderflow/tapeEvent', async (importOriginal) => {
  const actual = await importOriginal<typeof import('../features/orderflow/tapeEvent')>();
  return {
    ...actual,
    TAPE_KINDS: [...actual.TAPE_KINDS, 'FUTURE_KIND'],
    TAPE_KINDS_AFTER_V1: [...actual.TAPE_KINDS_AFTER_V1, 'FUTURE_KIND'],
    TAPE_KIND_INTRODUCED_AT: { EPISODE: 2, FUTURE_KIND: 3 },
  };
});

import { migrateProductEventFilter, type ProductEventFilter } from './eventFilters';

/** A stored blob with one kind selected, which is the case the union acts on. */
const stored = { kinds: ['SWEEP'], side: 'ALL', minSize: 0 } as ProductEventFilter;

describe('migrateProductEventFilter — an eighth kind, introduced at v3', () => {
  it('a v2 blob gains the kind introduced after it was written', () => {
    // The whole finding. Under the flat literal this returns ['SWEEP'] and the
    // new kind ships dark for every operator who has ever loaded the dashboard.
    expect(migrateProductEventFilter(stored, 2).kinds).toEqual(['SWEEP', 'FUTURE_KIND']);
  });

  it('a v3 blob is left exactly as stored', () => {
    // The other side of the boundary: at the version that introduced it, absent
    // really does mean deselected, and resurrecting it would fight the operator.
    expect(migrateProductEventFilter(stored, 3).kinds).toEqual(['SWEEP']);
  });

  it('a v1 blob gains BOTH post-v1 kinds, in TAPE_KINDS order', () => {
    expect(migrateProductEventFilter(stored, 1).kinds).toEqual([
      'SWEEP',
      'EPISODE',
      'FUTURE_KIND',
    ]);
  });

  it('a deliberately EMPTY selection stays empty at every version', () => {
    for (const version of [1, 2, 3]) {
      expect(migrateProductEventFilter({ kinds: [] }, version).kinds).toEqual([]);
    }
  });
});
