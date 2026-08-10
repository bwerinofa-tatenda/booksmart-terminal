// U2 headless gate: the on-screen half of the U2 success criterion, which a jsdom test
// cannot answer because jsdom has no layout engine. Boots the app in mock mode on
// /gc/chart and measures, for every `.seg` button on the page:
//
//   * icon buttons  - the vertical offset between the SVG's centre and the button's centre.
//     Off-centre is the defect; ~0 is the fix.
//   * text buttons  - the full bounding rect, compared against a CONTROL render. `.seg` is a
//     P0 shared component, so "the cursor icons are centred" is only half the criterion; the
//     other half is that the all-text controls (timeframe, CANDLES/LINE) did not move.
//
// The control is measured in the same page, by forcing `.seg button{display:block}` - which
// is exactly the pre-U2 computed value, since a flex item's `inline-block` is blockified.
// Measuring both states in one run means the comparison cannot drift on font loading,
// viewport or theme.
//
// The third assertion is the one that stops the first from being tautological: the control
// MUST show the offset. A probe that reports "centred" under both renders is not measuring
// centring at all.
/* global document, getComputedStyle -- page.evaluate callbacks run in the browser context */
import { spawn } from 'node:child_process';
import { mkdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

process.env.PLAYWRIGHT_BROWSERS_PATH ??= 'D:/pw-browsers';
const { chromium } = await import('playwright');

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PORT = Number(process.env.HEADLESS_PORT ?? 5220);
const base = `http://localhost:${PORT}`;
const outDir = path.join(root, '.artifacts');
const VIEWPORT = { width: 1440, height: 900 };

// A centre offset this small is sub-pixel rounding, not a visible misalignment.
const CENTRED_PX = 0.5;
// Below this the control is not reproducing the defect, so assertion 1 proves nothing.
const DEFECT_PX = 1.0;
// Layout is deterministic across two measurements of the same page, so "unmoved" is exact.
const MOVED_PX = 0.02;

const viteBin = path.join(root, 'node_modules', 'vite', 'bin', 'vite.js');
const server = spawn(process.execPath, [viteBin, '--port', String(PORT), '--strictPort'], {
  cwd: root,
  stdio: ['ignore', 'pipe', 'pipe'],
  env: { ...process.env, VITE_USE_MOCK: 'true' },
});
let serverLog = '';
server.stdout.on('data', (d) => (serverLog += String(d)));
server.stderr.on('data', (d) => (serverLog += String(d)));

async function waitForServer(url, timeoutMs = 60_000) {
  const t0 = Date.now();
  while (Date.now() - t0 < timeoutMs) {
    try {
      const res = await fetch(url);
      if (res.ok) return;
    } catch {
      /* not up yet */
    }
    await new Promise((r) => setTimeout(r, 300));
  }
  throw new Error(`dev server did not start on ${url}\n--- server log ---\n${serverLog}`);
}

const errors = [];
const failures = [];
const check = (name, cond) => (cond ? console.log(`  ok  ${name}`) : failures.push(name));

let browser;
try {
  await waitForServer(`${base}/`);
  await mkdir(outDir, { recursive: true });
  browser = await chromium.launch();
  const page = await browser.newPage({ viewport: VIEWPORT, colorScheme: 'dark' });
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(`[console.error] ${m.text()}`);
  });
  page.on('pageerror', (e) => errors.push(`[pageerror] ${e.message}`));

  await page.goto(`${base}/gc/chart`, { waitUntil: 'networkidle' });
  await page.waitForSelector('.seg button', { timeout: 15_000 });
  // Icon metrics are meaningless until the mono font has actually resolved, because the
  // pre-fix line box is sized by the font, not by the icon.
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(500);

  const measure = () =>
    page.evaluate(() => {
      const rows = [];
      document.querySelectorAll('.seg').forEach((seg, gi) => {
        const group = seg.getAttribute('aria-label') ?? `group-${gi}`;
        seg.querySelectorAll('button').forEach((btn, bi) => {
          const b = btn.getBoundingClientRect();
          const svg = btn.querySelector('svg');
          const row = {
            key: `${group}#${bi}`,
            kind: svg === null ? 'text' : 'icon',
            armed: btn.getAttribute('aria-pressed') === 'true',
            display: getComputedStyle(btn).display,
            x: b.x,
            y: b.y,
            w: b.width,
            h: b.height,
            dy: null,
          };
          if (svg !== null) {
            const s = svg.getBoundingClientRect();
            row.dy = (s.top + s.bottom) / 2 - (b.top + b.bottom) / 2;
          }
          rows.push(row);
        });
        const g = seg.getBoundingClientRect();
        rows.push({
          key: `[group] ${group}`,
          kind: 'group',
          armed: false,
          display: getComputedStyle(seg).display,
          x: g.x,
          y: g.y,
          w: g.width,
          h: g.height,
          dy: null,
        });
      });
      const bar = document.querySelector('.seg')?.parentElement;
      if (bar != null) {
        const r = bar.getBoundingClientRect();
        rows.push({
          key: `[bar] ${bar.className || bar.tagName}`,
          kind: 'bar',
          armed: false,
          display: getComputedStyle(bar).display,
          x: r.x,
          y: r.y,
          w: r.width,
          h: r.height,
          dy: null,
        });
      }
      return rows;
    });

  const setControl = (on) =>
    page.evaluate((enabled) => {
      document.getElementById('u2-control')?.remove();
      if (enabled) {
        const s = document.createElement('style');
        s.id = 'u2-control';
        // The pre-U2 computed value: `.seg button` declares no `display`, and a flex item's
        // UA `inline-block` blockifies to `block`.
        s.textContent = '.seg button{display:block}';
        document.head.appendChild(s);
      }
    }, on);

  await setControl(true);
  const control = await measure();
  await page.screenshot({ path: path.join(outDir, 'u2-seg-control.png'), fullPage: false });
  await setControl(false);
  const actual = await measure();
  await page.screenshot({ path: path.join(outDir, 'u2-seg-actual.png'), fullPage: false });

  const byKey = new Map(control.map((r) => [r.key, r]));
  const icons = actual.filter((r) => r.kind === 'icon');
  const texts = actual.filter((r) => r.kind === 'text');

  console.log(`\n  measured ${actual.length} .seg buttons (${icons.length} icon, ${texts.length} text)`);
  console.log(`  computed display: control=${control[0]?.display} actual=${actual[0]?.display}`);
  for (const r of icons) {
    const c = byKey.get(r.key);
    console.log(
      `    ${r.key.padEnd(22)} ${r.armed ? 'ARMED  ' : '       '} dy control=${c?.dy?.toFixed(2)}  actual=${r.dy.toFixed(2)}` +
        `   h ${c?.h.toFixed(2)} -> ${r.h.toFixed(2)}`,
    );
  }

  console.log('\n  containers (actual minus control):');
  for (const r of actual.filter((x) => x.kind === 'group' || x.kind === 'bar')) {
    const c = byKey.get(r.key);
    console.log(
      `    ${r.key.padEnd(28)} dy=${(r.y - c.y).toFixed(2)} dh=${(r.h - c.h).toFixed(2)}   (h ${c.h.toFixed(2)} -> ${r.h.toFixed(2)})`,
    );
  }

  check('at least one icon Seg button and one text Seg button are on the page', icons.length > 0 && texts.length > 0);
  check('an armed icon Seg button is on the page (the operator\'s "when selected")', icons.some((r) => r.armed));

  // 1. The fix.
  const offIcons = icons.filter((r) => Math.abs(r.dy) > CENTRED_PX);
  check(
    `every icon Seg button is vertically centred (|dy| <= ${CENTRED_PX}px)` +
      (offIcons.length > 0 ? `, off: ${offIcons.map((r) => `${r.key}=${r.dy.toFixed(2)}`).join(', ')}` : ''),
    offIcons.length === 0,
  );

  // 2. The P0 guard: the all-text segmented controls must not have been disturbed.
  //
  // Stated as three assertions rather than one blanket "unmoved", because a blanket check
  // fails here for a reason that is the fix working rather than the fix breaking something.
  // The icon buttons were 4.5px TALLER than they needed to be (a 12px SVG on a text baseline
  // overflows its line box downward), so the icon groups were setting the toolbar's height.
  // Centring them lets the bar shrink to the height of the text groups, and everything in it
  // re-centres. Nothing about the text controls themselves changes. So: they must not resize,
  // they must not shift inside their own group, and the ONE residual movement must be exactly
  // the bar re-centring and nothing else. The third is what keeps this from being a licence
  // for arbitrary drift.
  const resized = texts.filter((r) => {
    const c = byKey.get(r.key);
    return c === undefined || Math.abs(c.w - r.w) > MOVED_PX || Math.abs(c.h - r.h) > MOVED_PX;
  });
  const groupOf = (row, set) => set.find((g) => g.kind === 'group' && g.key === `[group] ${row.key.split('#')[0]}`);
  const shifted = texts.filter((r) => {
    const c = byKey.get(r.key);
    const ga = groupOf(r, actual);
    const gc = groupOf(c, control);
    if (c === undefined || ga === undefined || gc === undefined) return true;
    return Math.abs(r.x - ga.x - (c.x - gc.x)) > MOVED_PX || Math.abs(r.y - ga.y - (c.y - gc.y)) > MOVED_PX;
  });
  const barA = actual.find((r) => r.kind === 'bar');
  const barC = control.find((r) => r.kind === 'bar');
  const expectedShift = (barA.h - barC.h) / 2;
  const unexplained = texts.filter((r) => {
    const c = byKey.get(r.key);
    return Math.abs(c.x - r.x) > MOVED_PX || Math.abs(r.y - c.y - expectedShift) > MOVED_PX;
  });
  console.log(
    `\n  toolbar height ${barC.h.toFixed(2)} -> ${barA.h.toFixed(2)}, so every child re-centres by ${expectedShift.toFixed(2)}px`,
  );

  check(
    'no all-text Seg button changed SIZE' +
      (resized.length > 0 ? `, resized: ${resized.map((r) => r.key).join(', ')}` : ''),
    resized.length === 0,
  );
  check(
    'no all-text Seg button moved INSIDE its own group' +
      (shifted.length > 0 ? `, shifted: ${shifted.map((r) => r.key).join(', ')}` : ''),
    shifted.length === 0,
  );
  check(
    `every all-text Seg button's movement is EXACTLY the ${expectedShift.toFixed(2)}px bar re-centring and nothing else` +
      (unexplained.length > 0 ? `, unexplained: ${unexplained.map((r) => r.key).join(', ')}` : ''),
    unexplained.length === 0,
  );

  // 3. Icon-labelled and text-labelled buttons must be the SAME height, so every segmented
  // control in a toolbar lines up. Centring on its own made the icon buttons shorter than the
  // text ones, which only swapped one mismatch for another; the strut in `Seg.css` is what
  // closes it. Asserted over every button and every group on the page, not just the pair.
  const btnHeights = [...new Set(actual.filter((r) => r.kind !== 'group' && r.kind !== 'bar').map((r) => r.h.toFixed(2)))];
  const groupHeights = [...new Set(actual.filter((r) => r.kind === 'group').map((r) => r.h.toFixed(2)))];
  check(`every .seg button is the same height, icon or text (heights seen: ${btnHeights.join(', ')})`, btnHeights.length === 1);
  check(`every .seg group is the same height (heights seen: ${groupHeights.join(', ')})`, groupHeights.length === 1);

  // 4. Anti-tautology: the control must actually reproduce the defect.
  const worstControl = Math.max(...icons.map((r) => Math.abs(byKey.get(r.key)?.dy ?? 0)));
  check(
    `the control render DOES show the offset (worst |dy| = ${worstControl.toFixed(2)}px > ${DEFECT_PX}px), so assertion 1 is not vacuous`,
    worstControl > DEFECT_PX,
  );
} catch (e) {
  failures.push(`[fatal] ${e instanceof Error ? e.message : String(e)}`);
} finally {
  await browser?.close();
  server.kill();
}

let failed = false;
if (errors.length > 0) {
  failed = true;
  console.error(`\nCONSOLE ERRORS (${errors.length}):`);
  for (const e of errors) console.error(`  ${e}`);
}
if (failures.length > 0) {
  failed = true;
  console.error(`\nFAILED ASSERTIONS (${failures.length}):`);
  for (const f of failures) console.error(`  ${f}`);
}
if (failed) process.exit(1);
console.log('\nU2 HEADLESS OK: icon Seg buttons centred, all-text Seg buttons unmoved against an in-page control; screenshots in .artifacts/');
