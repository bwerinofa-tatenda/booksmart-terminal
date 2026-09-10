import { afterEach, describe, expect, it, vi } from 'vitest';

import type { Bkh2Header } from '../bkh2';
import type { HeatmapHistoryColumn } from '../column';
import { HeatmapEngine, textureLimitOk } from './HeatmapEngine';
import { BAND_ROWS, TEX_ROWS } from './reDerive';
import { RING_CAPACITY } from './ring';

/**
 * Step 1.5.2: the engine's CPU half of drawing one window per bar run.
 *
 * Two of the four changes are reachable without a GPU and are pinned here:
 * `clear`, which the fetch loop calls before every reply, and the backwards
 * guard, which keeps a late column out of `ring.write` (`ring.ts:118`), where
 * it wipes every slot and leaves `firstAbsIdx` above `lastAbsIdx`.
 *
 * The other two are the shader's origin uniform and the per-region loop.
 * jsdom returns null from `getContext('webgl2')` (D349), so `draw` returns at
 * its first guard here and no assertion in this file can reach either one. The
 * two `draw` arms below say so rather than pretending otherwise; the
 * instrument that sees them is the two-region phase in
 * `scripts/headless-heatmap.mjs`.
 *
 * Staged the way 1.4a was: `clear` ships as an empty body and
 * `droppedBackwards` as a counter nothing increments, so each arm fails on a
 * count rather than on a missing method.
 */

const PERIOD = 100;

function columnAt(ts: number, baseTick = 20_000): HeatmapHistoryColumn {
  const header: Bkh2Header = {
    version: 2,
    flags: 0,
    symbol_id: 0,
    price_per_row: 1,
    epoch_ms: ts,
    base_tick: baseTick,
    row_count: BAND_ROWS,
    scale_ref: 200,
    mid_tick: baseTick + BAND_ROWS / 2,
    level_count: 0,
    dropped: 0,
    tier: 0,
    source_count: 1,
  };
  return { ts, header, dense: new Uint16Array(BAND_ROWS * 2).fill(7) };
}

/** An engine on a 100 ms grid holding a column at each of `stamps`.
 *
 * The arrow is load-bearing: `map(columnAt)` passes the array index as the
 * second argument, which since `columnAt` gained a base tick would make every
 * fixture column sit at base 0, 1, 2 and pass these arms for the wrong reason. */
function engineWith(...stamps: number[]): HeatmapEngine {
  const engine = new HeatmapEngine();
  engine.setColumnPeriod(PERIOD);
  engine.ingest(stamps.map((ts) => columnAt(ts)));
  return engine;
}

describe('HeatmapEngine.ingest, positioning a whole batch', () => {
  it('restages once for a page that trends, not once per departure', () => {
    // The council's Codex M2, measured on the live engine path: a history page
    // rebuilds repeatedly because each rebuild spends part of the headroom the
    // next column then leaves again. These four columns walk 1,500 ticks a
    // step, which through the per-column trigger is three restages: one for
    // the first column, then 23,000 leaving the band centred on 20,000, then
    // 24,500 leaving the band that restage produced.
    const engine = new HeatmapEngine();
    engine.setColumnPeriod(PERIOD);
    engine.ingest([
      columnAt(1000, 20_000),
      columnAt(1100, 21_500),
      columnAt(1200, 23_000),
      columnAt(1300, 24_500),
    ]);

    expect(engine.rebuilds).toBe(1);
  });

  it('leaves the texture alone for a page that already fits', () => {
    // The live drain is a batch as well, two to four columns twenty times a
    // second, so a pre-pass that re-derives unconditionally would both restage
    // and walk the whole ring on every frame. The first page centres on
    // 20,100 - 1,074 = 19,026; the second sits 1,174 and 1,274 above that,
    // inside the band, so neither the walk nor the restage is owed.
    const engine = new HeatmapEngine();
    engine.setColumnPeriod(PERIOD);
    engine.ingest([columnAt(1000, 20_000), columnAt(1100, 20_100)]);
    expect(engine.rebuilds).toBe(1);

    engine.ingest([columnAt(1200, 20_200), columnAt(1300, 20_300)]);

    expect(engine.rebuilds).toBe(1);
  });

  it('holds the bands the ring already carries', () => {
    // The batch's own union is not the whole union. The second page is 2,274
    // above the base, so it does re-derive, and the bands at 20,000 have to
    // survive it: union [20,000, 23,348) is 3,348 wide, the newest column
    // takes the 1,536 cap, and the base is 21,300 - 1,536 = 19,764, which
    // puts tick 20,000 at row 236. Off the page's own union alone the base
    // would be 20,226 and the same tick would fall 226 rows below the texture.
    const engine = new HeatmapEngine();
    engine.setColumnPeriod(PERIOD);
    engine.ingest([columnAt(1000, 20_000), columnAt(1100, 20_100)]);
    engine.ingest([columnAt(1200, 21_200), columnAt(1300, 21_300)]);
    engine.setPriceWindow({ loPrice: 20_000, hiPrice: 20_010, tickSize: 1 });

    expect(engine.priceView.rowAtBottom).toBe(236);
  });

  it('does not widen the union with a column it is about to drop', () => {
    // A backwards column never reaches the ring, so its band must not reach
    // the union either. Counted in, base 5,000 drags the union to 17,348 wide
    // and forces a restage the page does not need.
    const engine = new HeatmapEngine();
    engine.setColumnPeriod(PERIOD);
    engine.ingest([columnAt(1000, 20_000), columnAt(1100, 20_100)]);
    engine.ingest([columnAt(500, 5_000), columnAt(1200, 20_200), columnAt(1300, 20_300)]);

    expect(engine.rebuilds).toBe(1);
    expect(engine.droppedBackwards).toBe(1);
  });

  it('does not restage when the walk lands where the texture already was', () => {
    // Forcing the walk is not the same as moving the base. With the newest
    // column already at the 1,536 cap, a band arriving below the base widens
    // the union downward only, and the cap gives back the same answer. Nothing
    // staged is invalidated, so nothing is owed a restage.
    const engine = new HeatmapEngine();
    engine.setColumnPeriod(PERIOD);
    engine.ingest([
      columnAt(1000, 20_000),
      columnAt(1100, 21_500),
      columnAt(1200, 23_000),
      columnAt(1300, 24_500),
    ]);
    expect(engine.rebuilds).toBe(1);

    // 21,000 is 1,964 below the base 22,964, so it cannot sit where the
    // texture is and the pre-pass has to walk. What it finds is the union it
    // already had, [20,000, 26,548), and 24,500 - 1,536 is 22,964 again.
    engine.ingest([columnAt(1400, 21_000), columnAt(1500, 24_500)]);

    expect(engine.rebuilds).toBe(1);
  });

  it('lands on the base the whole page asks for', () => {
    // The control on the arm above, and the reason one restage is enough. The
    // page's union is [20,000, 26,548), which is 6,548 wide and cannot fit, so
    // the newest column takes the 1,536 cap and the base is 24,500 - 1,536 =
    // 22,964. That is also where the per-column walk ends up, after paying for
    // three restages to get there.
    const engine = new HeatmapEngine();
    engine.setColumnPeriod(PERIOD);
    engine.ingest([
      columnAt(1000, 20_000),
      columnAt(1100, 21_500),
      columnAt(1200, 23_000),
      columnAt(1300, 24_500),
    ]);
    engine.setPriceWindow({ loPrice: 24_500, hiPrice: 24_510, tickSize: 1 });

    expect(engine.priceView.rowAtBottom).toBe(1536);
  });

  it('settles instead of rebuilding on every alternation', () => {
    // Codex council finding 1, second half. Mids alternating between 34,512 and
    // 36,049 are an ordinary two-sided session, and before the clamp the base
    // alternated with them, 33,489 then 32,976, because the headroom target
    // chases the newest column. Every one of those is a full-ring rebuild.
    //
    // The union of the two bands is 3,585 rows against a 4,096-row texture, so
    // one base draws both, and an arrival from inside the union is owed nothing
    // at all: it leaves at the early-out, before the ring walk. Two rebuilds,
    // the seed and the single move that covers both, however long it runs.
    const engine = new HeatmapEngine();
    engine.setColumnPeriod(PERIOD);
    engine.ingest([columnAt(1000, 33_488)]);
    expect(engine.rebuilds).toBe(1);

    // Singly, because a batch is positioned once and would hide the per-arrival
    // trigger this pins.
    for (let i = 0; i < 6; i += 1) {
      engine.ingest([columnAt(1100 + i * PERIOD, i % 2 === 0 ? 35_025 : 33_488)]);
    }

    expect(engine.rebuilds).toBe(2);
  });
});

describe('HeatmapEngine.clear', () => {
  it('empties the engine', () => {
    const engine = engineWith(1000, 1100, 1200);
    expect(engine.columnCount).toBe(3);
    engine.clear();
    expect(engine.columnCount).toBe(0);
  });

  it('keeps the grid period, which is what separates it from a re-base', () => {
    // The fetch loop clears on every reply and re-bases only when the tier
    // moved. A clear that reset the period would put the next page on 50 ms.
    const engine = engineWith(1000, 1100);
    engine.clear();
    expect(engine.columnPeriodMs).toBe(PERIOD);
  });

  it('lets the next column land on the cleared grid', () => {
    // `columnCount` reads two fields. This reads the ring, which a clear that
    // only nulled the two indices would leave holding its old generations.
    const engine = engineWith(1000, 1100, 1200);
    engine.clear();
    engine.ingest([columnAt(1100)]);
    expect(engine.columnCount).toBe(1);
    expect(engine.tsAt(0)).toBe(1100);
  });

  it('drops the viewport base, so the next page centres on its own prices', () => {
    // The council's Opus N3. A clear that leaves the base set lets the next
    // page land inside the stale 2,048-tick band and never re-derive, so the
    // texture stays centred on the prices of the page before it. Base 21,000
    // is 1,000 above the old 20,000, an offset of 2,024 from the stale base
    // 18,976, so nothing in `needsReDerive` fires and only the null can force
    // the walk. W5 narrowed that margin from 1,048 rows to 24 and the arm
    // still holds, which is what says it tests the clear and not the band.
    //
    // Cleared, the arriving column is its own union: 21,000 - 1,024 = 19,976,
    // so a pane opening at tick 20,000 is row 24. Holding the stale base
    // 18,976 the same pane reads row 1,024.
    const engine = engineWith(1000, 1100);
    engine.clear();
    engine.ingest([columnAt(1200, 21_000)]);
    engine.setPriceWindow({ loPrice: 20_000, hiPrice: 20_010, tickSize: 1 });

    expect(engine.priceView.rowAtBottom).toBe(24);
  });

  it('leaves no base for a price window to resolve against', () => {
    // The discriminator between nulling the base and zeroing it. Zero still
    // re-derives on the arm above, because 21,000 is outside the drift band
    // from zero as well, but a cleared engine holding nothing would answer a
    // price window with a row measured off tick zero rather than with the
    // whole-texture default it owes.
    const engine = engineWith(1000, 1100);
    engine.setPriceWindow({ loPrice: 20_000, hiPrice: 20_010, tickSize: 1 });
    engine.clear();

    expect(engine.priceView).toEqual({ rowAtBottom: 0, rowSpan: TEX_ROWS });
  });

  it('is what setColumnPeriod clears through', () => {
    const engine = engineWith(1000, 1100);
    const spy = vi.spyOn(engine, 'clear');
    engine.setColumnPeriod(4_000);
    expect(spy).toHaveBeenCalledTimes(1);
  });

  it('is not called when the period has not moved', () => {
    // Control on the arm above, and the one D461's lesson applies to: a setter
    // clearing unconditionally would empty the ring on every ingested page.
    const engine = engineWith(1000, 1100);
    const spy = vi.spyOn(engine, 'clear');
    engine.setColumnPeriod(PERIOD);
    expect(spy).not.toHaveBeenCalled();
  });
});

describe('HeatmapEngine backwards guard', () => {
  it('drops a backwards column and keeps what the ring holds', () => {
    const engine = engineWith(1000, 1100);
    engine.ingest([columnAt(500)]);
    expect(engine.columnCount).toBe(2);
    expect(engine.droppedBackwards).toBe(1);
  });

  it('keeps the two it held readable, not merely counted', () => {
    // `columnCount` is derived from two indices, and the wipe this guard exists
    // to prevent moves both of them. `tsAt` answers NaN for a wiped slot.
    const engine = engineWith(1000, 1100);
    engine.ingest([columnAt(500)]);
    expect(engine.tsAt(0)).toBe(1000);
    expect(engine.tsAt(1)).toBe(1100);
  });

  it('does not drop a column that overwrites the newest bucket', () => {
    // The live path: at a coarse tier every 50 ms column falls in the bucket
    // already held, and dropping those would freeze the right edge. A ts is a
    // bucket CLOSE, so the pair sharing bucket 9 at this period is 950 and 1000.
    const engine = engineWith(950);
    engine.ingest([columnAt(1000)]);
    expect(engine.columnCount).toBe(1);
    expect(engine.droppedBackwards).toBe(0);
    expect(engine.tsAt(0)).toBe(1000);
  });

  it('does not drop the first column of a fresh engine', () => {
    // Control: with no newest index there is nothing to be behind.
    const engine = engineWith(1000);
    expect(engine.columnCount).toBe(1);
    expect(engine.droppedBackwards).toBe(0);
  });

  it('takes a column behind the newest after a clear', () => {
    // Control, and the pair to the guard: history for an earlier window is
    // exactly a backwards page, so the fetch loop clears first and the guard
    // must not then refuse the reply.
    const engine = engineWith(1000, 1100);
    engine.clear();
    engine.ingest([columnAt(500)]);
    expect(engine.columnCount).toBe(1);
    expect(engine.tsAt(0)).toBe(500);
  });
});

describe('textureLimitOk', () => {
  // Set D item D4. The book texture is `TEX_ROWS` wide by `RING_CAPACITY` tall.
  // The fix cycle of 2026-08-30 took TEX_ROWS to 4096, so the binding dimension
  // moved off the ring's 2,400 and onto the texture, and a device reporting
  // WebGL2's guaranteed minimum of 2,048 is now refused twice over. The engine
  // says so once rather than allocate into a rejection.
  it('refuses the WebGL2 guaranteed minimum', () => {
    expect(textureLimitOk(2048)).toBe(false);
  });

  it('refuses one below the dimension that binds', () => {
    expect(textureLimitOk(4095)).toBe(false);
  });

  it('refuses a device that holds the ring but not the texture', () => {
    // The consequence the fix cycle accepted rather than hid. Desktop reports
    // at least 8192 and current mobile at least 4096; parts reporting between
    // 2,048 and 4,095 stop being served, and they are served a warning.
    expect(textureLimitOk(RING_CAPACITY)).toBe(false);
  });

  it('accepts the dimension that binds', () => {
    expect(textureLimitOk(4096)).toBe(true);
  });

  it('accepts what a desktop context reports', () => {
    expect(textureLimitOk(8192)).toBe(true);
  });
});

describe('HeatmapEngine against the texture limit', () => {
  // The wiring half, which needs a context jsdom does not have. A fake one is
  // enough: what is under test is whether the constructor ASKS, so the fake
  // answers `MAX_TEXTURE_SIZE` and refuses a program, and the two arms differ
  // only in the limit it reports.
  const MAX_TEXTURE_SIZE = 0x0d33;

  let lost: ReturnType<typeof vi.fn>;

  function fakeContext(maxTextureSize: number): WebGL2RenderingContext {
    return {
      MAX_TEXTURE_SIZE,
      getParameter: (name: number) => (name === MAX_TEXTURE_SIZE ? maxTextureSize : 0),
      createProgram: () => null,
      getExtension: (name: string) =>
        name === 'WEBGL_lose_context' ? { loseContext: lost } : null,
    } as unknown as WebGL2RenderingContext;
  }

  function withContext(maxTextureSize: number): void {
    lost = vi.fn();
    vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockReturnValue(
      fakeContext(maxTextureSize) as unknown as RenderingContext,
    );
  }

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('does not initialise a context that cannot hold the texture', () => {
    const warn = vi.spyOn(console, 'warn').mockImplementation(() => undefined);
    withContext(2048);
    const engine = new HeatmapEngine();
    // `debugSample` is the one reader that answers null on a context and a
    // value otherwise, so it separates refused from merely undrawn.
    expect(engine.debugSample(0)).toBeNull();
    expect(warn).toHaveBeenCalledTimes(1);
    // Refusing the context is not the same as not having one. The browser
    // holds a live WebGL2 context per canvas against a small hard limit, and
    // `dispose` returns at its own null check without ever reaching the
    // release, so a mount and unmount cycle on such a device leaks one each
    // time until the oldest context in the tab is killed to make room.
    expect(lost).toHaveBeenCalledTimes(1);
  });

  it('keeps a context it accepted', () => {
    // The control on the release, and the one that says the engine does not
    // simply lose whatever it is handed.
    withContext(8192);
    expect(() => new HeatmapEngine()).toThrow('WebGL2 refused to create a program');
    expect(lost).not.toHaveBeenCalled();
  });

  it('goes on to initialise a context that clears the limit', () => {
    // Control, and the arm that proves the limit is what stopped the one above:
    // past the check the constructor reaches `link`, which this fake refuses.
    withContext(8192);
    expect(() => new HeatmapEngine()).toThrow('WebGL2 refused to create a program');
  });
});

describe('HeatmapEngine.draw regions, under jsdom', () => {
  // The DOCUMENTED GAP, stated rather than dressed up. jsdom has no WebGL2, so
  // `draw` returns at its context guard whatever it is passed and nothing here
  // reaches the loop, the origin uniform or the clear. The same property with a
  // context is asserted in the headless gate's phase 5, which is the instrument
  // that can see all four.
  it('leaves the held window alone, with regions', () => {
    const engine = engineWith(1000, 1100);
    engine.setWindow({ fromMs: 1000, toMs: 1200 });
    const before = engine.view;
    engine.draw([{ x0: 0, x1: 100, fromMs: 5000, toMs: 6000 }]);
    expect(engine.view).toEqual(before);
  });

  it('leaves the held window alone, with no regions', () => {
    const engine = engineWith(1000, 1100);
    engine.setWindow({ fromMs: 1000, toMs: 1200 });
    const before = engine.view;
    engine.draw();
    expect(engine.view).toEqual(before);
  });
});
