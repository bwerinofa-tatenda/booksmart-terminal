/* Verification harness for booksmart-atlas.html.
 *
 *   node viz/verify.mjs            probe only
 *   node viz/verify.mjs --shots    probe and write PNGs next to this file
 *
 * Playwright is not a dependency of this directory; it is borrowed from the
 * frontend's node_modules, which is why the import is a computed file URL
 * rather than a bare specifier. Nothing here installs anything.
 *
 * The counts that matter are the collision ones. They are geometric, taken from
 * getBoundingClientRect on the rendered text against every box and every other
 * visible name, because a screenshot read by eye passed this page twice while
 * names were still overprinting each other.
 */
import { pathToFileURL } from "node:url";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const { chromium } = await import(
  pathToFileURL(join(HERE, "..", "frontend", "node_modules", "playwright", "index.mjs")).href
);

const PAGE = pathToFileURL(join(HERE, "booksmart-atlas.html")).href;
const SHOTS = process.argv.includes("--shots");

const VIEWS = [
  { name: "desk",  w: 1440, h: 900, scheme: "light", touch: false },
  { name: "dark",  w: 1440, h: 900, scheme: "dark",  touch: false },
  { name: "phone", w: 390,  h: 844, scheme: "light", touch: true  },
];

function probe(){
  const q = s => document.querySelectorAll(s).length;
  const de = document.documentElement;
  const stage = document.getElementById("stage").getBoundingClientRect();
  const nodes = [...document.querySelectorAll(".node")];
  const boxes = nodes.map(n => n.getBoundingClientRect());
  const inStage = b => b.right > stage.left && b.left < stage.right
                    && b.bottom > stage.top && b.top < stage.bottom;
  // 1px of slack: a hairline touch is not an overprint
  const over = (a,b) => a.left < b.right-1 && b.left < a.right-1
                     && a.top  < b.bottom-1 && b.top  < a.bottom-1;

  const names = [...document.querySelectorAll(".nlab")]
    .filter(t => getComputedStyle(t).display !== "none");
  const stages = [...document.querySelectorAll(".rlab")]
    .filter(t => getComputedStyle(t).display !== "none");

  let onBox = 0, onName = 0, onStage = 0;
  const worst = [];
  names.forEach((t,i) => {
    const r = t.getBoundingClientRect();
    if (boxes.some(b => over(r,b))) { onBox++; worst.push("box: "+t.textContent); }
    if (stages.some(s => over(r, s.getBoundingClientRect()))) { onStage++; worst.push("stage: "+t.textContent); }
    for (let j=i+1; j<names.length; j++)
      if (over(r, names[j].getBoundingClientRect())) { onName++; worst.push("name: "+t.textContent); break; }
  });
  stages.forEach(s => {
    const r = s.getBoundingClientRect();
    if (boxes.some(b => over(r,b))) { onBox++; worst.push("box: "+s.textContent); }
  });

  // a box has to be big enough to read a key letter on and to hit with a thumb
  const boxPx = Math.round(Math.min(...boxes.map(b => b.width)));
  return {
    boxes: nodes.length, inView: boxes.filter(inStage).length, boxPx,
    edges: q(".edge"), snippets: q(".dot"),
    enclosures: q(".region"), stageNames: stages.length,
    namesPlaced: names.length, namesTotal: q(".nlab"),
    collisions: onBox + onName + onStage, worst: worst.slice(0,6),
    scale: getComputedStyle(de).getPropertyValue("--k").trim(),
    pageScrollsX: de.scrollWidth > de.clientWidth || document.body.scrollWidth > document.body.clientWidth,
    title: document.title,
  };
}

let failed = 0;
const browser = await chromium.launch();
for (const v of VIEWS){
  const ctx = await browser.newContext({
    viewport:{width:v.w, height:v.h}, colorScheme:v.scheme,
    deviceScaleFactor:2, hasTouch:v.touch, isMobile:v.touch,
  });
  const page = await ctx.newPage();
  const errs = [];
  page.on("pageerror", e => errs.push("pageerror: " + e.message));
  page.on("console", m => { if (m.type() === "error") errs.push("console: " + m.text()); });

  await page.goto(PAGE, {waitUntil:"load"});
  await page.waitForTimeout(1200);
  const r = await page.evaluate(probe);

  // a box must select, and the reader must follow it
  await page.locator('g.node[data-id="runtime"]').click({force:true});
  await page.waitForTimeout(350);
  r.selects = await page.evaluate(() =>
    (document.querySelector(".node.sel")||{}).getAttribute?.("data-id") === "runtime"
    && /Runtime loop/.test(document.querySelector("#body h1")?.textContent || ""));

  if (SHOTS) await page.screenshot({path: join(HERE, v.name + ".png")});

  /* A phone does not have to show every box: it opens at a legibility floor and
     pans along the flow, so the check there is that a box is big enough to read
     and to hit, not that all 44 are on screen at once. A wide screen must fit
     the lot. */
  const bad = r.collisions > 0 || r.pageScrollsX || !r.selects || errs.length
           || r.boxPx < 24
           || (!v.touch && r.inView !== r.boxes);
  if (bad) failed++;
  console.log("\n=== " + v.name + " " + v.w + "x" + v.h + " " + v.scheme + " ===");
  console.log(JSON.stringify(r));
  console.log(errs.length ? errs.slice(0,8).join("\n") : "no errors");
  await ctx.close();
}
await browser.close();
console.log(failed ? "\nFAIL: " + failed + " of " + VIEWS.length + " views"
                   : "\nPASS: " + VIEWS.length + " views");
process.exit(failed ? 1 : 0);
