// G8 label-band check (plan `docs/chart-gutter-redesign-plan.md` sections 5.2 and 5.3).
//
// Two things in G8 cannot be checked anywhere else. The class colour moved from a border
// to the text (GD7) and the dash takes it through `currentColor`, which is a stylesheet
// mechanism, and jsdom applies no stylesheet; and section 5.3's width argument is its own
// admission, "arithmetic from the stylesheet, not a browser measurement". So this boots
// the same `/dev/golden` route the golden gate uses and measures both, at the default
// text step and at `xl`, which is the widest.
//
// It asserts what is ruled and REPORTS what is not: a descriptor that does not fit is
// printed with the width it wanted, because how much of a long descriptor a trader should
// see is the operator's call and not this script's.
/* global document, window, getComputedStyle -- page.evaluate callbacks run in the browser */
import { spawn } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

process.env.PLAYWRIGHT_BROWSERS_PATH ??= 'D:/pw-browsers';
const { chromium } = await import('playwright');

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PORT = Number(process.env.HEADLESS_PORT ?? 5201);
const base = `http://localhost:${PORT}`;
const VIEWPORT = { width: 1440, height: 900 };
/** The ruled labels band, GD1 and `bands.ts`'s `LABEL_W`. */
const BAND_W = 110;

// What `composeKeyLevels` can actually emit, after the 2026-08-17 shortening (plan §5.3).
// The golden route's own chips are the MOCKUP's verbatim strings, injected pre-composed and
// never routed through `composeKeyLevels`, so measuring them measures the mockup rather than
// production. These are measured by writing each one into a real chip's descriptor element,
// which keeps the same box, the same face and the same text step.
//
// `fit: true` is asserted, because making these fit is what the shortening was for. The
// maximal stacks are reported instead: a level that is simultaneously off-session, merged
// with a resting block and naked is the case the ellipsis was ruled for.
const PRODUCTION_DESCRIPTORS = [
  { d: 'POC', fit: true },
  { d: 'VAH', fit: true },
  { d: 'VAL', fit: true },
  { d: 'POC · APPROX', fit: true },
  { d: 'VAH · PARTIAL', fit: true },
  { d: 'PD POC', fit: true },
  { d: 'PD VAH', fit: true },
  { d: '86% · 234', fit: true },
  { d: 'POC +RESTING', fit: true },
  { d: 'PDH · NAKED', fit: true },
  // The four the 2026-08-17 rename produced, and the reason for it: every structural
  // NAME is now three or four characters, so a name plus one honest annotation fits at
  // both text steps. Before it, `WEEKLY HIGH · NAKED` wanted 100px at `m` and 135px at
  // `xl` against the 90px field, which put the ellipsis on ordinary levels rather than
  // on the maximal stacks it was ruled for.
  { d: 'HOD', fit: true },
  { d: 'LOD', fit: true },
  { d: 'WKH', fit: true },
  { d: 'WKL', fit: true },
  { d: 'HOD · NAKED', fit: true },
  { d: 'WKH · NAKED', fit: true },
  { d: 'HOD +RESTING', fit: true },
  // The one survivor of that class, measured and accepted rather than fixed. `PD POC`
  // is the longest structural name left at six characters, and with one annotation it
  // fits at `m` and wants 98px at `xl`, so about 92% shows. Taking it further means
  // compressing the prior-day prefix, which buys 8px on one level at one text step.
  { d: 'PD POC · NAKED', fit: false },
  // Maximal stacks: every annotation the composer can append, at once. `PARTIAL` rather
  // than `APPROX` is the true worst case, one character longer and equally producible
  // (`useOverlayData.ts` sets either). These are what the ellipsis was ruled for.
  { d: 'POC · APPROX +RESTING', fit: false },
  { d: 'POC · PARTIAL +RESTING · NAKED', fit: false },
  { d: 'HOD +RESTING · NAKED', fit: false },
  { d: '100% · 12345 +RESTING · NAKED', fit: false },
];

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
function check(name, cond, detail) {
  if (cond) console.log(`  ok  ${name}`);
  else failures.push(detail ? `${name}: ${detail}` : name);
}

/** Runs in the browser: everything G8 changed, per chip and per step. */
function probeBand() {
  const gutter = document.querySelector('#lvl-gutter');
  const chips = [...document.querySelectorAll('#lvl-gutter .lvl')];
  const g = gutter.getBoundingClientRect();
  return {
    bandWidth: gutter.offsetWidth,
    chips: chips.map((el) => {
      const cs = getComputedStyle(el);
      const dash = el.querySelector('.ldash');
      const d = el.querySelector('.d');
      const r = el.getBoundingClientRect();
      return {
        cls: el.className.replace('lvl', '').trim(),
        d: d?.textContent ?? '',
        color: cs.color,
        dashColor: dash ? getComputedStyle(dash).borderTopColor : null,
        dashWidth: dash ? getComputedStyle(dash).width : null,
        borderRight: cs.borderRightWidth,
        background: cs.backgroundColor,
        left: r.left - g.left,
        right: r.right - g.left,
        // scrollWidth past clientWidth is the definition of "did not fit", and the
        // difference is how much text the ellipsis is eating.
        wanted: d?.scrollWidth ?? 0,
        got: d?.clientWidth ?? 0,
      };
    }),
  };
}

let browser;
try {
  await waitForServer(`${base}/`);
  browser = await chromium.launch();
  const page = await browser.newPage({ viewport: VIEWPORT, colorScheme: 'dark' });
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(`[console.error] ${m.text()}`);
  });
  page.on('pageerror', (e) => errors.push(`[pageerror] ${e.message}`));

  await page.goto(`${base}/dev/golden`, { waitUntil: 'networkidle' });
  await page.waitForFunction(() => window.__goldenReady === true, { timeout: 15_000 });
  await page.waitForSelector('#lvl-gutter .lvl', { timeout: 15_000 });
  await page.waitForTimeout(300);

  for (const step of ['m', 'xl']) {
    await page.evaluate((s) => (document.documentElement.dataset.chtext = s), step);
    await page.waitForTimeout(200);
    const probe = await page.evaluate(probeBand);
    console.log(`\n  --- text step ${step} ---`);

    check(`[${step}] the band is ${BAND_W}px`, probe.bandWidth === BAND_W, `got ${probe.bandWidth}`);
    check(`[${step}] chips rendered`, probe.chips.length > 0, `got ${probe.chips.length}`);

    for (const c of probe.chips) {
      const tag = `[${step}] ${c.cls} "${c.d}"`;
      // GD7: the plate and the border are gone, and the colour is on the text.
      check(`${tag} has no border plate`, parseFloat(c.borderRight) === 0, c.borderRight);
      check(
        `${tag} has no background plate`,
        c.background === 'rgba(0, 0, 0, 0)' || c.background === 'transparent',
        c.background,
      );
      // GD7's mechanism: the dash takes the chip's colour through `currentColor`. If the
      // two ever disagree the dash has acquired a colour of its own.
      check(`${tag} dash colour === text colour`, c.dashColor === c.color, `${c.dashColor} vs ${c.color}`);
      check(`${tag} dash is 9px`, c.dashWidth === '9px', String(c.dashWidth));
      // 5.3: nothing may spill out of the band in either direction.
      check(`${tag} stays inside the band`, c.left >= 0 && c.right <= BAND_W, `${c.left} to ${c.right}`);
    }

    // Section 5.3's own claim, measured. It is reported rather than asserted: the plan
    // rules the ellipsis, so truncation is the designed behaviour, but the width it
    // argued from is "SESSION LOW at 11 characters" and production concatenates merge
    // annotations onto the descriptor, which is a different number.
    const cut = probe.chips.filter((c) => c.wanted > c.got + 0.5);
    if (cut.length === 0) {
      console.log(`  ok  [${step}] every descriptor fits the band uncut`);
    } else {
      for (const c of cut) {
        const pct = Math.round((c.got / c.wanted) * 100);
        console.log(
          `  NOTE [${step}] "${c.d}" (${c.d.length} chars) wanted ${c.wanted}px, got ${c.got}px, about ${pct}% shown`,
        );
      }
    }

    // The same measurement against what production composes, which is not what the golden
    // route renders. This is what turns the shortening's "it fits now" from arithmetic off
    // the stylesheet into a browser measurement, which is the exact failure §5.3 records.
    const prod = await page.evaluate((cands) => {
      const d = document.querySelector('#lvl-gutter .lvl .d');
      const was = d.textContent;
      const out = cands.map((c) => {
        d.textContent = c.d;
        return { ...c, wanted: d.scrollWidth, got: d.clientWidth };
      });
      d.textContent = was;
      return out;
    }, PRODUCTION_DESCRIPTORS);
    for (const c of prod) {
      const fits = c.wanted <= c.got + 0.5;
      if (c.fit) {
        check(`[${step}] production "${c.d}" fits uncut`, fits, `wanted ${c.wanted}px, got ${c.got}px`);
      } else if (!fits) {
        const pct = Math.round((c.got / c.wanted) * 100);
        console.log(
          `  NOTE [${step}] production "${c.d}" (${c.d.length} chars) wanted ${c.wanted}px, got ${c.got}px, about ${pct}% shown`,
        );
      } else {
        console.log(`  NOTE [${step}] production "${c.d}" now fits; the ellipsis case has moved`);
      }
    }
  }

  // Distinct classes must still produce distinct colours, or the class channel is gone.
  await page.evaluate(() => (document.documentElement.dataset.chtext = 'm'));
  const colours = await page.evaluate(() =>
    [...document.querySelectorAll('#lvl-gutter .lvl')].map(
      (el) => `${el.className.replace('lvl', '').trim()}=${getComputedStyle(el).color}`,
    ),
  );
  const distinct = new Set(colours.map((c) => c.split('=')[0]));
  check(
    'a class change is a colour change',
    distinct.size < 2 || new Set(colours.map((c) => c.split('=')[1])).size >= 2,
    colours.join(', '),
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
console.log('\nG8 LABEL BAND OK: 110px band, no plate, dash on currentColor, nothing spills, both text steps.');
