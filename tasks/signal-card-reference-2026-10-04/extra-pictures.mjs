// Takes the pictures of the card states that the p9, p13 and p15 headless pictures don't
// show: the Decision section open, a blocked attempt open, and the bias column.
// It needs the signal source, so run it at the commit README.md names, from frontend/:
//   node ../tasks/signal-card-reference-2026-10-04/extra-pictures.mjs
// It writes to frontend/.artifacts/card-ref/.
import { spawn } from 'node:child_process';
import { mkdir } from 'node:fs/promises';
import { createRequire } from 'node:module';
import path from 'node:path';

const root = process.cwd();
const require = createRequire(path.join(root, 'package.json'));
process.env.PLAYWRIGHT_BROWSERS_PATH ??= 'D:/pw-browsers';
const { chromium } = require('playwright');

const PORT = 5214;
const WIDTH = 1920;
const base = `http://localhost:${PORT}`;
const outDir = path.join(root, '.artifacts', 'card-ref');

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
  throw new Error(`dev server did not start\n${serverLog}`);
}

const notes = [];
const errors = [];
let browser;
let code = 0;
try {
  await waitForServer(`${base}/`);
  await mkdir(outDir, { recursive: true });
  browser = await chromium.launch();
  const page = await browser.newPage({
    viewport: { width: WIDTH, height: 1100 },
    deviceScaleFactor: 2,
    colorScheme: 'dark',
  });
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(`[console.error] ${m.text()}`);
  });
  page.on('pageerror', (e) => errors.push(`[pageerror] ${e.message}`));

  await page.goto(`${base}/gc/intel`, { waitUntil: 'networkidle' });
  await page.waitForSelector('#m-signals .sig-card', { timeout: 15_000 });
  await page.waitForTimeout(3_000);

  // A bias (episode emission) row: the mock feed has none, so two are put into the same
  // store the board reads, through the app's own parser.
  const biasCount = await page.evaluate(async () => {
    const { useSignalStore } = await import('/src/store/signals.ts');
    const { parseSignalCard } = await import('/src/features/intel/signalCard.ts');
    const now = Math.floor(Date.now() / 1000);
    const rows = [
      {
        signal_id: 'GC-BIAS-REF-1',
        instrument: 'GCZ6',
        signal_type: 'LONG',
        confidence: 'LOW',
        timestamp: now - 900,
        status: 'EMISSION',
        bias_reasoning: 'long case 0.71, up from 0.48',
        episode_emission: true,
        episode_type: 'RESOLVED_HOLD',
        confirming_at: new Date((now - 900) * 1000).toISOString().slice(0, 19),
        level_price: 2648.5,
        conviction: 0.71,
        conviction_threshold: 0.6,
      },
      {
        signal_id: 'GC-BIAS-REF-2',
        instrument: 'GCZ6',
        signal_type: 'SHORT',
        confidence: 'LOW',
        timestamp: now - 2400,
        status: 'EMISSION',
        bias_reasoning: 'short case 0.64, up from 0.52',
        episode_emission: true,
        episode_type: 'RESOLVED_BREAK',
        confirming_at: new Date((now - 2400) * 1000).toISOString().slice(0, 19),
        level_price: 2655.0,
        conviction: 0.64,
        conviction_threshold: 0.6,
      },
    ];
    const cards = rows.map((r) => parseSignalCard(r)).filter((c) => c !== null);
    const st = useSignalStore.getState();
    const cur = st.byProduct.gc ?? [];
    useSignalStore.setState({ byProduct: { ...st.byProduct, gc: [...cards, ...cur] } });
    return cards.length;
  });
  notes.push(`bias cards parsed: ${biasCount}`);
  await page.waitForTimeout(300);

  const biasToggle = page.locator('#m-signals .sig-bias-toggle');
  if ((await biasToggle.getAttribute('aria-pressed')) !== 'true') await biasToggle.click();
  await page.waitForTimeout(300);
  notes.push(`bias chip text: ${(await biasToggle.innerText()).replace(/\s+/g, ' ')}`);
  notes.push(`board has bias column: ${(await page.locator('#m-signals .sig-board.has-bias').count()) === 1}`);

  // Decision section, expanded on the first card that has one.
  const decToggle = page.locator('#m-signals .sig-decision-toggle').first();
  await decToggle.click();
  await page.waitForTimeout(300);
  notes.push(`decision panels open: ${await page.locator('#m-signals .dec-panel').count()}`);

  // Gated attempts: open the module, then its first row.
  await page.locator('#m-gated .mbtn').click();
  await page.waitForTimeout(400);
  const gatedRows = page.locator('#m-gated .gat-row');
  notes.push(`gated rows: ${await gatedRows.count()}`);
  if ((await gatedRows.count()) > 0) {
    await gatedRows.first().locator('.gat-row-head').click();
    await page.waitForTimeout(300);
  }
  notes.push(`gated row panels open: ${await page.locator('#m-gated .dec-panel').count()}`);

  // A viewport as tall as the page, so nothing scrolls and the sticky header stays at the
  // top; an element picture of a module taller than the viewport came out mostly blank.
  // The app shell is viewport-high and an inner pane scrolls, so grow the viewport by what
  // that pane hides.
  let height = 1100;
  for (let i = 0; i < 3; i += 1) {
    const hidden = await page.evaluate(() => {
      let el = document.querySelector('#m-signals');
      let most = 0;
      while (el) {
        most = Math.max(most, el.scrollHeight - el.clientHeight);
        el.scrollTop = 0;
        el = el.parentElement;
      }
      return most;
    });
    if (hidden <= 1) break;
    height = Math.min(height + hidden, 7000);
    await page.setViewportSize({ width: WIDTH, height });
    await page.waitForTimeout(500);
  }
  notes.push(`viewport height: ${height}`);

  const rectOf = (selector, hasSelector) =>
    page.evaluate(
      ([sel, has]) => {
        const el = [...document.querySelectorAll(sel)].find((e) => !has || e.querySelector(has));
        if (!el) return null;
        const r = el.getBoundingClientRect();
        return { x: r.x, y: r.y, width: r.width, height: r.height };
      },
      [selector, hasSelector ?? null],
    );

  for (const theme of ['dark', 'light']) {
    await page.evaluate((t) => (document.documentElement.dataset.theme = t), theme);
    await page.waitForTimeout(300);
    const shot = async (name, rect, maxHeight) => {
      if (!rect) {
        notes.push(`MISSING ${name}-${theme}`);
        return;
      }
      const pad = 8;
      const clip = {
        x: Math.max(0, rect.x - pad),
        y: Math.max(0, rect.y - pad),
        width: rect.width + 2 * pad,
        height: Math.min(rect.height, maxHeight ?? rect.height) + 2 * pad,
      };
      await page.screenshot({ path: path.join(outDir, `${name}-${theme}.png`), clip });
      if (theme === 'dark') notes.push(`${name}: ${Math.round(rect.width)} x ${Math.round(rect.height)} css px`);
    };
    await shot('board-with-bias', await rectOf('#m-signals'), 1500);
    await shot('bias-column', await rectOf('#m-signals .sig-board.has-bias .sig-col'), 700);
    await shot('card-decision', await rectOf('#m-signals .sig-card', '.dec-panel'), 1500);
    await shot('gated-attempts', await rectOf('#m-gated'), 1300);
  }
} catch (e) {
  code = 1;
  notes.push(`[fatal] ${e instanceof Error ? e.message : String(e)}`);
} finally {
  await browser?.close();
  server.kill();
}
for (const n of notes) console.log(n);
console.log(`console errors: ${errors.length}`);
for (const e of errors.slice(0, 5)) console.log(`  ${e}`);
process.exit(code);
