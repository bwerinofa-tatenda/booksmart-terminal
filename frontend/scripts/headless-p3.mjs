// P3 headless gate (§5 P3): boot the app in mock mode, drive the shell, and run
// STRUCTURAL DOM assertions + screenshots across {dark,light}×{gold,ice,violet,slate}.
// Zero console errors / pageerrors is a HARD gate; any failed assertion exits non-zero.
/* global document, getComputedStyle -- page.evaluate callbacks run in the browser */
import { spawn } from 'node:child_process';
import { mkdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

process.env.PLAYWRIGHT_BROWSERS_PATH ??= 'D:/pw-browsers';
const { chromium } = await import('playwright');

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PORT = Number(process.env.HEADLESS_PORT ?? 5188);
const base = `http://localhost:${PORT}`;
const outDir = path.join(root, '.artifacts');
const VIEWPORT = { width: 1440, height: 900 };
const THEMES = ['dark', 'light'];
const ACCENTS = ['gold', 'ice', 'violet', 'slate'];
// Expected --accent resolution (dark preset) — proves token wiring.
const ACCENT_RGB_DARK = { gold: 'rgb(185, 137, 47)', ice: 'rgb(72, 150, 219)' };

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
function check(name, cond) {
  if (cond) console.log(`  ok  ${name}`);
  else failures.push(name);
}

let browser;
try {
  await waitForServer(`${base}/`);
  await mkdir(outDir, { recursive: true });
  browser = await chromium.launch();
  // Pin dark color-scheme so the default `system` theme resolves to the dark
  // palette (matching ACCENT_RGB_DARK); light shots set data-theme explicitly.
  const page = await browser.newPage({ viewport: VIEWPORT, colorScheme: 'dark' });
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(`[console.error] ${m.text()}`);
  });
  page.on('pageerror', (e) => errors.push(`[pageerror] ${e.message}`));

  // ---- shell route (a dashboard section — the chart page has no summary strip,
  // so the killzone chip lives in the dashboard strips; /nq/chart below still
  // smoke-tests the live chart page) ----
  await page.goto(`${base}/gc/flow`, { waitUntil: 'networkidle' });
  await page.waitForSelector('.brand', { timeout: 15_000 });
  await page.waitForTimeout(400); // fonts/mock settle

  const shell = await page.evaluate(() => {
    const q = (s) => document.querySelector(s);
    const railBtns = [...document.querySelectorAll('.rail-btn span')].map((e) => e.textContent);
    const kz = [...document.querySelectorAll('.strip .chip .k')].map((e) => e.textContent);
    return {
      brand: (q('.brand')?.textContent ?? '').includes('BOOKSMART'),
      railLabels: railBtns,
      topbarH: q('.topbar') ? getComputedStyle(q('.topbar')).height : null,
      railW: q('.rail') ? getComputedStyle(q('.rail')).width : null,
      prodTiles: document.querySelectorAll('.prod').length,
      hasKz: kz.includes('KZ'),
      brandFont: q('.brand') ? getComputedStyle(q('.brand')).fontSize : null,
      bxBg: q('.brand .bx') ? getComputedStyle(q('.brand .bx')).backgroundColor : null,
      uiScale: document.documentElement.dataset.uiScale,
    };
  });

  check('brand present', shell.brand);
  check(
    'rail has 6 labels CHART/FLOW/EVENTS/STRUCT/OPTIONS/INTEL',
    JSON.stringify(shell.railLabels) === JSON.stringify(['CHART', 'FLOW', 'EVENTS', 'STRUCT', 'OPTIONS', 'INTEL']),
  );
  check('topbar height 46px', shell.topbarH === '46px');
  check('rail width 56px', shell.railW === '56px');
  check('3 product tiles', shell.prodTiles === 3);
  check('killzone chip present (KZ)', shell.hasKz);
  check('ui-scale defaults to 100', shell.uiScale === '100');
  check('brand font-size resolves to 11.5px at 100% (D11 rem anchor)', shell.brandFont === '11.5px');
  check('accent token (gold, dark) resolves via --accent', shell.bxBg === ACCENT_RGB_DARK.gold);

  // D11: 110% scales the rem-based chrome (11.5 × 1.1 = 12.65px).
  const brand110 = await page.evaluate(() => {
    document.documentElement.dataset.uiScale = '110';
    const v = getComputedStyle(document.querySelector('.brand')).fontSize;
    document.documentElement.dataset.uiScale = '100';
    return v;
  });
  check('brand font-size scales to 12.65px at 110% (D11)', brand110 === '12.65px');

  // ice accent token resolves
  const iceBx = await page.evaluate(() => {
    document.documentElement.dataset.accent = 'ice';
    const v = getComputedStyle(document.querySelector('.brand .bx')).backgroundColor;
    delete document.documentElement.dataset.accent;
    return v;
  });
  check('accent token (ice, dark) resolves via --accent', iceBx === ACCENT_RGB_DARK.ice);

  // shell screenshots: {dark,light} × {gold,ice,violet,slate}
  for (const theme of THEMES) {
    for (const accent of ACCENTS) {
      await page.evaluate(
        ({ theme, accent }) => {
          document.documentElement.dataset.theme = theme;
          if (accent === 'gold') delete document.documentElement.dataset.accent;
          else document.documentElement.dataset.accent = accent;
        },
        { theme, accent },
      );
      await page.waitForTimeout(150);
      await page.screenshot({ path: path.join(outDir, `p3-shell-${theme}-${accent}.png`) });
    }
  }

  // settings popover (dark/gold)
  await page.evaluate(() => {
    document.documentElement.dataset.theme = 'dark';
    delete document.documentElement.dataset.accent;
  });
  await page.click('button[aria-label="Settings"]');
  await page.waitForSelector('.pop', { timeout: 5_000 });
  const popHasAppearance = await page.evaluate(
    () => document.querySelector('.pop')?.textContent?.includes('APPEARANCE') ?? false,
  );
  check('settings popover renders APPEARANCE', popHasAppearance);
  await page.screenshot({ path: path.join(outDir, 'p3-settings-popover-dark.png') });
  await page.keyboard.press('Escape');

  // ---- peek route (/nq/chart → ES peek) ----
  await page.goto(`${base}/nq/chart`, { waitUntil: 'networkidle' });
  await page.waitForSelector('.peek.on', { timeout: 15_000 });
  const peek = await page.evaluate(() => {
    const el = document.querySelector('.peek');
    const cs = el ? getComputedStyle(el) : null;
    return {
      present: !!el,
      label: el?.querySelector('.lab')?.textContent ?? null,
      right: cs?.right,
      bottom: cs?.bottom,
    };
  });
  check('peek dock present on /nq/chart', peek.present);
  check('peek label = PEEK · ES', peek.label === 'PEEK · ES');
  check('peek bottom offset right:14px', peek.right === '14px');
  check('peek bottom offset bottom:14px', peek.bottom === '14px');
  for (const theme of THEMES) {
    await page.evaluate((t) => (document.documentElement.dataset.theme = t), theme);
    await page.waitForTimeout(150);
    await page.screenshot({ path: path.join(outDir, `p3-peek-${theme}.png`) });
  }

  // top-docked peek offset (top:54px)
  const peekTop = await page.evaluate(() => {
    const el = document.querySelector('.peek');
    el?.classList.add('top');
    const cs = el ? getComputedStyle(el) : null;
    const v = cs?.top;
    el?.classList.remove('top');
    return v;
  });
  check('top peek offset top:54px', peekTop === '54px');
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
console.log('\nP3 HEADLESS OK — structural assertions passed; zero console errors; screenshots in .artifacts/');
