// Headless gate (P0+): serve the app (vite dev — the kitchen sink is dev-only),
// open a route, collect console errors/pageerrors, screenshot both themes.
// Exits non-zero on any error. Reusable: HEADLESS_PATH / HEADLESS_NAME override
// the route for later phases.
/* global document -- page.evaluate callbacks execute in the browser context */
import { spawn } from 'node:child_process';
import { mkdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

process.env.PLAYWRIGHT_BROWSERS_PATH ??= 'D:/pw-browsers';
const { chromium } = await import('playwright');

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PORT = Number(process.env.HEADLESS_PORT ?? 5199);
const ROUTE = process.env.HEADLESS_PATH ?? '/dev/kitchen-sink';
const NAME = process.env.HEADLESS_NAME ?? 'kitchen-sink';
const base = `http://localhost:${PORT}`;

const viteBin = path.join(root, 'node_modules', 'vite', 'bin', 'vite.js');
const server = spawn(process.execPath, [viteBin, '--port', String(PORT), '--strictPort'], {
  cwd: root,
  stdio: ['ignore', 'pipe', 'pipe'],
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
let browser;
try {
  await waitForServer(`${base}/`);
  browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1440, height: 2400 } });
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(`[console.error] ${m.text()}`);
  });
  page.on('pageerror', (e) => errors.push(`[pageerror] ${e.message}`));

  await page.goto(base + ROUTE, { waitUntil: 'networkidle' });
  await page.waitForTimeout(500); // fonts/canvas settle

  const outDir = path.join(root, '.artifacts');
  await mkdir(outDir, { recursive: true });
  for (const theme of ['dark', 'light']) {
    await page.evaluate((t) => {
      document.documentElement.dataset.theme = t;
    }, theme);
    await page.waitForTimeout(350);
    await page.screenshot({ path: path.join(outDir, `${NAME}-${theme}.png`), fullPage: true });
  }
} catch (e) {
  errors.push(`[fatal] ${e instanceof Error ? e.message : String(e)}`);
} finally {
  await browser?.close();
  server.kill();
}

if (errors.length > 0) {
  console.error(`HEADLESS CHECK FAILED — ${errors.length} error(s) on ${ROUTE}:`);
  for (const e of errors) console.error(`  ${e}`);
  process.exit(1);
}
console.log(`HEADLESS CHECK OK — ${ROUTE}: zero console errors/pageerrors; screenshots: .artifacts/${NAME}-{dark,light}.png`);
