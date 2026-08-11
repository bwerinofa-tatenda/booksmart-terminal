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
      // `.seg[role="group"]`, NOT `.seg`. The class is used for two unrelated things:
      // `Seg.tsx` and the two hand-rolled controls all set `role="group"`, while
      // `UoaBiasSplit.tsx` puts `className="seg bull|bear|neut"` on three proportion-bar
      // spans that are not controls at all. A bare `.seg` selector picks those up on the
      // options page and reports them as segmented controls of the wrong height.
      document.querySelectorAll('.seg[role="group"]').forEach((seg, gi) => {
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
      const bar = document.querySelector('.seg[role="group"]')?.parentElement;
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
        // The pre-U2 computed value: `.seg button` declared no `display`, and a flex item's
        // UA `inline-block` blockifies to `block`. `content:none` removes the strut too, so
        // this is the state BOTH U2 commits together changed, not just the first.
        s.textContent = '.seg button{display:block}.seg button::before{content:none}';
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

  // 5. COVERAGE. Everything above measures ONE page. `.seg` is a P0 shared component and the
  // U2 change altered the height of every button carrying it, so measuring /gc/chart and
  // shipping to the whole application is a coverage claim nothing checked. This pass renders
  // BOTH states on every other surface that mounts a segmented control.
  //
  // What it does NOT assert is that every `.seg` button in the app is one height. An earlier
  // version did, and it was a false invariant that this file invented: the app deliberately
  // has two tiers, measured at 10px/2px padding on the chart and 10.5px/3px elsewhere, which
  // are exactly the two the mockup declares (`.tf button` and `.seg button`). The chart
  // toolbar opts into the compact one by carrying BOTH classes on one element
  // (`ChartToolbar.tsx:94`, `ChartDrawTools.tsx:52`: `className="seg tf"`).
  //
  // Worth knowing, and NOT this probe's business to fix: those two rules have identical
  // (0,1,1) specificity, so nothing but stylesheet import order decides which one wins. It
  // is `.tf` today. Flip the import order and every chart toolbar button silently grows.
  // That fragility predates U2 and is recorded rather than patched here.
  //
  // So the claim this pass defends is blast radius, not uniformity: whatever the tiers are,
  // U2 must not have MOVED a surface it was not aimed at. Control and actual are rendered on
  // each surface in turn, so every surface answers that for itself.
  const SURFACES = [
    { name: 'settings', path: '/gc/settings' },
    { name: 'flow', path: '/gc/flow' },
    { name: 'orderflow', path: '/gc/orderflow' },
    { name: 'structure', path: '/gc/structure' },
    { name: 'options', path: '/gc/options' },
    { name: 'flow/delta', path: '/gc/flow/delta' },
    { name: 'kitchen-sink', path: '/dev/kitchen-sink' },
    // The overlay popover is not reachable by URL; it is mounted by the chart toolbar's
    // OVERLAYS chip and holds six segmented controls, more than any page but Settings.
    {
      name: 'chart/overlay-popover',
      path: '/gc/chart',
      open: async (p) => {
        // By its text, not by `[aria-haspopup="dialog"]`: the TopBar settings button carries
        // that attribute too, so the bare selector opens the wrong popover and then times out
        // waiting for a control that was never mounted.
        await p.click('button.chip:has-text("OVERLAYS")');
        await p.waitForSelector('.seg[aria-label="Chart text size"]', { timeout: 10_000 });
      },
    },
  ];

  const coverRows = () =>
    page.evaluate(() => {
      const out = [];
      document.querySelectorAll('.seg[role="group"]').forEach((seg, gi) => {
        const group = seg.getAttribute('aria-label') ?? `group-${gi}`;
        const g = seg.getBoundingClientRect();
        out.push({ kind: 'group', key: group, h: g.height, dy: null, dx: null, free: null });
        seg.querySelectorAll('button').forEach((btn, bi) => {
          const b = btn.getBoundingClientRect();
          const svg = btn.querySelector('svg');
          const cs = getComputedStyle(btn);
          // The label's INK box, not the button's: `flex:1` stretches the button, so the
          // button's own rect can never show whether the label inside it is centred.
          let box;
          if (svg === null) {
            const r = document.createRange();
            r.selectNodeContents(btn);
            box = r.getBoundingClientRect();
          } else {
            box = svg.getBoundingClientRect();
          }
          out.push({
            kind: svg === null ? 'text' : 'icon',
            key: `${group}#${bi}`,
            h: b.height,
            dy: svg === null ? null : (box.top + box.bottom) / 2 - (b.top + b.bottom) / 2,
            dx: (box.left + box.right) / 2 - (b.left + b.right) / 2,
            // Free space is what decides whether horizontal centring can be observed at all.
            free: b.width - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight) - box.width,
          });
        });
      });
      return out;
    });

  const coverage = [];
  for (const s of SURFACES) {
    await page.goto(`${base}${s.path}`, { waitUntil: 'networkidle' });
    if (s.open !== undefined) await s.open(page);
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(300);
    // Both renders on every surface, not just the shipped one. Uniformity alone cannot say
    // whether a surface that disagrees was MOVED by U2 or already disagreed, and those are
    // different findings with different owners.
    await setControl(true);
    const before = await coverRows();
    await setControl(false);
    const rowsHere = await coverRows();
    coverage.push({ ...s, rows: rowsHere, before });
  }

  console.log('\n  COVERAGE (surfaces the original pass never rendered):');
  const emptySurfaces = [];
  const offIconSurfaces = [];
  const movedSurfaces = [];
  for (const c of coverage) {
    const btns = c.rows.filter((r) => r.kind !== 'group');
    const grps = c.rows.filter((r) => r.kind === 'group');
    const bh = [...new Set(btns.map((r) => r.h.toFixed(2)))];
    const gh = [...new Set(grps.map((r) => r.h.toFixed(2)))];
    const nIcon = btns.filter((r) => r.kind === 'icon').length;
    const worstIcon = btns.reduce((m, r) => (r.dy === null ? m : Math.max(m, Math.abs(r.dy))), 0);
    if (grps.length === 0) emptySurfaces.push(c.name);
    if (worstIcon > CENTRED_PX) offIconSurfaces.push(`${c.name}=${worstIcon.toFixed(2)}`);
    // Per element, keyed, so "moved" names the control rather than the page.
    const beforeH = new Map(c.before.map((r) => [`${r.kind}:${r.key}`, r.h]));
    const moved = c.rows.filter((r) => {
      const b = beforeH.get(`${r.kind}:${r.key}`);
      return b === undefined || Math.abs(b - r.h) > MOVED_PX;
    });
    if (moved.length > 0) movedSurfaces.push({ name: c.name, moved });
    const bhBefore = [...new Set(c.before.filter((r) => r.kind !== 'group').map((r) => r.h.toFixed(2)))];
    console.log(
      `    ${c.name.padEnd(22)} ${String(grps.length).padStart(2)} groups ${String(btns.length).padStart(3)} buttons` +
        ` (${nIcon} icon)   btn h ${(bhBefore.join(',') || '-').padStart(13)} -> ${bh.join(',') || '-'}` +
        `  grp h=${gh.join(',') || '-'}  worst icon dy=${worstIcon.toFixed(2)}`,
    );
  }

  // Anti-tautology for the coverage pass: a surface that rendered no control asserts nothing,
  // and "every height agrees" over an empty set passes while measuring nothing at all.
  check(
    'every coverage surface actually mounted a segmented control' +
      (emptySurfaces.length > 0 ? `, empty: ${emptySurfaces.join(', ')}` : ''),
    emptySurfaces.length === 0,
  );
  // The blast-radius claim. Every non-chart surface must render identically with and without
  // the pre-U2 style, or U2 reached somewhere it was not aimed.
  const offChart = movedSurfaces.filter((m) => !m.name.startsWith('chart/'));
  check(
    'no surface outside the chart moved between the pre-U2 control and the shipped render' +
      (offChart.length > 0
        ? `, moved: ${offChart.map((m) => `${m.name} (${m.moved.map((r) => r.key).join(', ')})`).join('; ')}`
        : ''),
    offChart.length === 0,
  );
  // ...and the arm that stops the line above passing for the wrong reason. If `setControl`
  // silently stopped applying on these later page loads, every surface would compare equal to
  // itself and the assertion would be green while measuring nothing. The overlay popover
  // mounts the chart toolbar, so it MUST move.
  check(
    'the chart-bearing surface DID move, so the control is still being applied after navigation' +
      (movedSurfaces.length > 0 ? ` (moved: ${movedSurfaces.map((m) => m.name).join(', ')})` : ''),
    movedSurfaces.some((m) => m.name.startsWith('chart/')),
  );
  check(
    `every icon .seg button on every surface is centred (|dy| <= ${CENTRED_PX}px)` +
      (offIconSurfaces.length > 0 ? `, off: ${offIconSurfaces.join(', ')}` : ''),
    offIconSurfaces.length === 0,
  );

  // 6. HORIZONTAL. Everything above is vertical, and `Seg.css:8` centres on both axes. The
  // horizontal half was going unasserted, and it is not a formality: removing
  // `justify-content:center` slides labels left by up to 29.90px.
  //
  // It cannot be checked against the pre-U2 control, which is why it needs its own arm. Under
  // the control's `display:block` the UA's `text-align:center` still centres the label, so
  // control and actual BOTH read 0.00 and a control-vs-actual comparison sees nothing. Flex is
  // what stops `text-align` positioning the item; `justify-content` is what replaces it.
  //
  // Only a STRETCHED group can show this. `flex:1` gives every button in a group an equal
  // share, so a short label in a wide group has free space to be centred within, while the
  // chart toolbar's content-sized groups have 0.00px and would report a false all-clear.
  const spacious = coverage.flatMap((c) =>
    c.rows.filter((r) => r.kind !== 'group' && r.free !== null && r.free > 1).map((r) => ({ ...r, surface: c.name })),
  );
  const offX = spacious.filter((r) => Math.abs(r.dx) > CENTRED_PX);
  check(
    `every .seg label with room to move is horizontally centred (${spacious.length} with >1px free, |dx| <= ${CENTRED_PX}px)` +
      (offX.length > 0 ? `, off: ${offX.map((r) => `${r.surface}/${r.key}=${r.dx.toFixed(2)}`).join(', ')}` : ''),
    offX.length === 0 && spacious.length > 0,
  );

  // The arm that makes it mean something: force the pre-`justify-content` behaviour back and
  // the labels must slide. Without this, a page where every group happened to be content-sized
  // would pass the check above while measuring nothing at all.
  await page.goto(`${base}/gc/chart`, { waitUntil: 'networkidle' });
  await page.click('button.chip:has-text("OVERLAYS")');
  await page.waitForSelector('.seg[aria-label="Chart text size"]', { timeout: 10_000 });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);
  await page.addStyleTag({ content: '.seg button{justify-content:flex-start !important}' });
  await page.waitForTimeout(200);
  const unjustified = await coverRows();
  const shippedDx = new Map(
    (coverage.find((c) => c.name === 'chart/overlay-popover')?.rows ?? []).map((r) => [`${r.kind}:${r.key}`, r.dx]),
  );
  const slid = unjustified.filter((r) => {
    const s = shippedDx.get(`${r.kind}:${r.key}`);
    return r.dx !== null && s !== undefined && s !== null && Math.abs(r.dx - s) > DEFECT_PX;
  });
  const worstSlide = slid.reduce((m, r) => Math.max(m, Math.abs(r.dx - shippedDx.get(`${r.kind}:${r.key}`))), 0);
  console.log(
    `\n  without justify-content: ${slid.length} labels slide, worst ${worstSlide.toFixed(2)}px` +
      (slid.length > 0 ? ` (${slid[0].key})` : ''),
  );
  check(
    `WITHOUT justify-content the labels DO slide (${slid.length} by up to ${worstSlide.toFixed(2)}px > ${DEFECT_PX}px), so the check above can fail`,
    slid.length > 0,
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
