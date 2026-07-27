import { beforeEach, describe, expect, it } from 'vitest';
import {
  coerceDrawing,
  coerceDrawings,
  DRAWINGS_MAX_PER_PRODUCT,
  migrateDrawings,
  useDrawingsStore,
  type Anchor,
  type Drawing,
} from './drawings';

const A: Anchor = { ts: 1_700_000_000, px: 2400.5 };
const B: Anchor = { ts: 1_700_003_600, px: 2410.25 };

function hline(id: string): Drawing {
  return { id, kind: 'hline', a: A };
}

describe('coerceDrawing', () => {
  it('accepts the three kinds', () => {
    expect(coerceDrawing({ id: '1', kind: 'hline', a: A })).toEqual({ id: '1', kind: 'hline', a: A });
    expect(coerceDrawing({ id: '2', kind: 'vline', a: A })).toEqual({ id: '2', kind: 'vline', a: A });
    expect(coerceDrawing({ id: '3', kind: 'trend', a: A, b: B })).toEqual({
      id: '3',
      kind: 'trend',
      a: A,
      b: B,
    });
  });

  it('drops an unknown kind, a missing id and a non-object', () => {
    expect(coerceDrawing({ id: '1', kind: 'fib', a: A })).toBeNull();
    expect(coerceDrawing({ kind: 'hline', a: A })).toBeNull();
    expect(coerceDrawing({ id: '', kind: 'hline', a: A })).toBeNull();
    expect(coerceDrawing(null)).toBeNull();
    expect(coerceDrawing('hline')).toBeNull();
  });

  it('drops a non-finite anchor — a NaN price would paint nothing at no y', () => {
    expect(coerceDrawing({ id: '1', kind: 'hline', a: { ts: 1, px: NaN } })).toBeNull();
    expect(coerceDrawing({ id: '1', kind: 'hline', a: { ts: Infinity, px: 1 } })).toBeNull();
    expect(coerceDrawing({ id: '1', kind: 'hline', a: { ts: '1', px: 1 } })).toBeNull();
    expect(coerceDrawing({ id: '1', kind: 'hline' })).toBeNull();
  });

  it('drops a trend with one end — a segment needs both', () => {
    expect(coerceDrawing({ id: '1', kind: 'trend', a: A })).toBeNull();
    expect(coerceDrawing({ id: '1', kind: 'trend', a: A, b: { ts: 1 } })).toBeNull();
  });

  it('ignores a stray b on a single-anchor kind', () => {
    expect(coerceDrawing({ id: '1', kind: 'hline', a: A, b: B })).toEqual({ id: '1', kind: 'hline', a: A });
  });
});

describe('coerceDrawings', () => {
  it('drops bad entries individually rather than failing the list', () => {
    const out = coerceDrawings([hline('a'), { id: 'b', kind: 'fib', a: A }, hline('c')]);
    expect(out.map((d) => d.id)).toEqual(['a', 'c']);
  });

  it('drops duplicate ids — two drawings with one id make selection ambiguous', () => {
    expect(coerceDrawings([hline('a'), hline('a')]).map((d) => d.id)).toEqual(['a']);
  });

  it('truncates an over-cap list instead of letting it grow unbounded', () => {
    const many = Array.from({ length: DRAWINGS_MAX_PER_PRODUCT + 20 }, (_, i) => hline(`d${i}`));
    expect(coerceDrawings(many)).toHaveLength(DRAWINGS_MAX_PER_PRODUCT);
  });

  it('a non-array yields an empty list', () => {
    expect(coerceDrawings(undefined)).toEqual([]);
    expect(coerceDrawings({ 0: hline('a') })).toEqual([]);
  });
});

describe('useDrawingsStore', () => {
  beforeEach(() => {
    useDrawingsStore.setState(migrateDrawings(undefined) as never);
  });

  it('starts empty for every product', () => {
    expect(useDrawingsStore.getState().get('gc')).toEqual([]);
    expect(useDrawingsStore.getState().get('nq')).toEqual([]);
  });

  it('add assigns an id and keeps products independent', () => {
    expect(useDrawingsStore.getState().add('gc', { kind: 'hline', a: A })).toBe(true);
    const gc = useDrawingsStore.getState().get('gc');
    expect(gc).toHaveLength(1);
    expect(gc[0].id).toBeTruthy();
    expect(gc[0].a).toEqual(A);
    expect(useDrawingsStore.getState().get('es')).toEqual([]); // a GC level means nothing on ES
  });

  // §4: refusing is annoying, evicting deletes work the operator did by hand.
  it('REFUSES at the cap and evicts nothing', () => {
    for (let i = 0; i < DRAWINGS_MAX_PER_PRODUCT; i += 1) {
      expect(useDrawingsStore.getState().add('gc', { kind: 'hline', a: A })).toBe(true);
    }
    const before = useDrawingsStore.getState().get('gc');
    expect(useDrawingsStore.getState().add('gc', { kind: 'hline', a: B })).toBe(false);
    expect(useDrawingsStore.getState().get('gc')).toEqual(before); // nothing added, nothing dropped
    expect(useDrawingsStore.getState().add('es', { kind: 'hline', a: A })).toBe(true); // cap is per product
  });

  it('move updates the dragged anchors and leaves the rest alone', () => {
    useDrawingsStore.getState().add('gc', { kind: 'trend', a: A, b: B });
    useDrawingsStore.getState().add('gc', { kind: 'hline', a: A });
    const [trend, other] = useDrawingsStore.getState().get('gc');
    useDrawingsStore.getState().move('gc', trend.id, { b: { ts: B.ts + 60, px: 2500 } });
    const after = useDrawingsStore.getState().get('gc');
    expect(after[0].a).toEqual(A); // untouched end stays
    expect(after[0].b).toEqual({ ts: B.ts + 60, px: 2500 });
    expect(after[1]).toEqual(other);
  });

  it('move on a stale id is a no-op', () => {
    useDrawingsStore.getState().add('gc', { kind: 'hline', a: A });
    const before = useDrawingsStore.getState().get('gc');
    useDrawingsStore.getState().move('gc', 'gone', { a: B });
    expect(useDrawingsStore.getState().get('gc')).toEqual(before);
  });

  it('remove takes one, clear takes the product only', () => {
    useDrawingsStore.getState().add('gc', { kind: 'hline', a: A });
    useDrawingsStore.getState().add('gc', { kind: 'vline', a: B });
    useDrawingsStore.getState().add('es', { kind: 'hline', a: A });
    const [first] = useDrawingsStore.getState().get('gc');
    useDrawingsStore.getState().remove('gc', first.id);
    expect(useDrawingsStore.getState().get('gc')).toHaveLength(1);
    useDrawingsStore.getState().clear('gc');
    expect(useDrawingsStore.getState().get('gc')).toEqual([]);
    expect(useDrawingsStore.getState().get('es')).toHaveLength(1);
  });
});

describe('migrateDrawings', () => {
  it('coerces every persisted product and fills absent ones', () => {
    const out = migrateDrawings({
      byProduct: { gc: [hline('a'), { id: 'b', kind: 'nope', a: A }] },
    });
    expect(out.byProduct.gc.map((d) => d.id)).toEqual(['a']);
    expect(out.byProduct.es).toEqual([]);
  });

  it('a shapeless or absent blob yields empty lists, not a broken store', () => {
    expect(migrateDrawings(undefined).byProduct.gc).toEqual([]);
    expect(migrateDrawings({ nope: 1 }).byProduct.nq).toEqual([]);
  });
});
