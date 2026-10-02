/* Check the built Atlas page in a real browser.
 *
 *   node viz/verify.mjs [--shots]
 *
 * Three views: 1440x900 light, 1440x900 dark, 390x844 touch. A view fails on a
 * page or console error, a horizontal page scroll, a model error, a node count
 * that differs from the model, two visible labels that overlap, a runtime
 * click that does not select it, and (desktop only) a building that leaves
 * the stage or is narrower than 22 px at the opening zoom.
 *
 * Leg 2 adds, per view: every model edge routed; a selection that lights its
 * routes, halo and connections list; a vehicle that can be chosen and shows its
 * payload; Follow a print stepping through every hop by keyboard; Step inside
 * opening for a building that has steps. One extra desktop context runs with
 * reduced motion and must show no moving vehicle while routes still light.
 *
 * --shots writes the screenshots next to this file. Playwright is borrowed from frontend/.
 */
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const { chromium } = await import(pathToFileURL(join(HERE, "..", "frontend", "node_modules", "playwright", "index.mjs")).href);
const PAGE = pathToFileURL(join(HERE, "booksmart-atlas.html")).href;
const SHOTS = process.argv.includes("--shots");

const VIEWS = [
  { name: "desk", shot: "desk.png", opts: { viewport: { width: 1440, height: 900 }, colorScheme: "light" }, desktop: true, zoom: "zoom.png" },
  { name: "dark", shot: "dark.png", opts: { viewport: { width: 1440, height: 900 }, colorScheme: "dark" }, desktop: true, zoom: "zoom-dark.png" },
  { name: "phone", shot: "phone.png", opts: { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, colorScheme: "light" }, desktop: false },
];

/* Runs in the page. Returns the problems it can see right now. */
function probe(desktop){
  const out = [];
  const A = window.__atlas;
  if (!A) return ["window.__atlas is missing"];
  if (A.modelErrors.length) out.push("modelErrors: " + A.modelErrors.slice(0, 5).join(" | "));
  const nodes = [...document.querySelectorAll("g.node")];
  if (nodes.length !== A.nodes) out.push("drew " + nodes.length + " g.node for " + A.nodes + " model nodes");
  if (document.documentElement.scrollWidth > window.innerWidth + 1) out.push("page scrolls sideways: " + document.documentElement.scrollWidth + " > " + window.innerWidth);
  const tags = [...document.querySelectorAll(".nlab:not(.off)")].map(t => ({ t: t.textContent, r: t.getBoundingClientRect() }));
  for (let a = 0; a < tags.length; a++) for (let b = a + 1; b < tags.length; b++){
    const p = tags[a].r, q = tags[b].r;
    if (p.left < q.right - 1 && p.right > q.left + 1 && p.top < q.bottom - 1 && p.bottom > q.top + 1)
      out.push("labels overlap: " + tags[a].t + " / " + tags[b].t);
  }
  if (desktop){
    const s = document.getElementById("stage").getBoundingClientRect();
    for (const g of nodes){
      const r = g.querySelector(".hit").getBoundingClientRect(), id = g.dataset.id;
      if (r.left < s.left - 1 || r.right > s.right + 1 || r.top < s.top - 1 || r.bottom > s.bottom + 1) out.push(id + " is outside the stage");
      if (r.width < 22) out.push(id + " is " + r.width.toFixed(1) + " px wide");
    }
  }
  return out;
}

/* A point on the runtime that the runtime itself would receive. */
function findPoint(id){
  const g = document.querySelector('g.node[data-id="' + id + '"]');
  const r = g.getBoundingClientRect();
  for (let y = r.top + r.height * .2; y < r.bottom; y += 3)
    for (let x = r.left + r.width * .2; x < r.right; x += 3){
      if (x < 0 || y < 0 || x > innerWidth || y > innerHeight) continue;
      const hit = document.elementFromPoint(x, y);
      if (hit && hit.closest && hit.closest("g.node") === g) return { x, y };
    }
  return null;
}

/* The share of the stage the buildings fill on the tighter axis, and the centring error. */
function framing(){
  const s = document.getElementById("stage").getBoundingClientRect();
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  for (const g of document.querySelectorAll("g.node")){
    const r = g.querySelector(".hit").getBoundingClientRect();
    x0 = Math.min(x0, r.left); y0 = Math.min(y0, r.top); x1 = Math.max(x1, r.right); y1 = Math.max(y1, r.bottom);
  }
  return { fillX: +((x1 - x0) / s.width).toFixed(3), fillY: +((y1 - y0) / s.height).toFixed(3),
           offX: Math.round((x0 + x1) / 2 - (s.left + s.right) / 2), offY: Math.round((y0 + y1) / 2 - (s.top + s.bottom) / 2) };
}

/* What a selection should light, read from the page's own model. */
function selectionState(id){
  const m = JSON.parse(document.getElementById("model").textContent);
  const out = m.edges.filter(e => e.a === id), inn = m.edges.filter(e => e.b === id);
  const others = new Set(out.map(e => e.b).concat(inn.map(e => e.a)));
  const halo = document.querySelector("#halo .h-sel");
  const lab = document.querySelector(".nlab.sel");
  return {
    out: out.length, inn: inn.length,
    rows: document.querySelectorAll("#panel .crow, .crow").length,
    others: others.size,
    lines: document.querySelectorAll("#rlines .rline").length,
    conn: document.querySelectorAll("g.node.conn").length,
    dim: document.querySelectorAll("g.node.dim").length,
    total: m.nodes.length,
    haloW: halo ? parseFloat(getComputedStyle(halo).strokeWidth) : 0,
    tag: lab ? !lab.classList.contains("off") : false,
  };
}

const browser = await chromium.launch();
let failed = false;

for (const v of VIEWS){
  const ctx = await browser.newContext(v.opts);
  const page = await ctx.newPage();
  const problems = [];
  const touch = !!v.opts.hasTouch;
  page.on("pageerror", e => problems.push("pageerror: " + e.message));
  page.on("console", m => {
    if (m.type() !== "error") return;
    const url = (m.location() && m.location().url) || "";
    if (/fonts\.(googleapis|gstatic)\.com/.test(url) || /ERR_(INTERNET_DISCONNECTED|NAME_NOT_RESOLVED|CONNECTION|NETWORK)/.test(m.text())) return;
    problems.push("console error: " + m.text());
  });
  await page.goto(PAGE, { waitUntil: "load", timeout: 20000 });
  await page.waitForTimeout(1900);   // the opening rise is about 1.5 s

  problems.push(...await page.evaluate(probe, v.desktop));
  const route = await page.evaluate(() => ({ edges: window.__atlas.edges, routed: window.__atlas.routed, unrouted: window.__atlas.unrouted }));
  if (route.unrouted.length || route.routed !== route.edges) problems.push("unrouted edges: " + JSON.stringify(route.unrouted));
  const frame = await page.evaluate(framing);
  if (SHOTS) await page.screenshot({ path: join(HERE, v.shot) });

  // traffic runs on the opening view
  const veh0 = await page.evaluate(() => window.__atlas.vehicles());
  if (veh0 < 1) problems.push("no vehicle on the road at the opening view");

  // select the runtime by clicking it
  const pt = await page.evaluate(findPoint, "runtime");
  let how = "pointer";
  if (pt){
    if (touch) await page.touchscreen.tap(pt.x, pt.y); else await page.mouse.click(pt.x, pt.y);
  } else {
    how = "dispatch (runtime is off screen)";
    await page.evaluate(() => document.querySelector('g.node[data-id="runtime"]').dispatchEvent(new MouseEvent("click", { bubbles: true })));
  }
  await page.waitForTimeout(500);
  const sel = await page.evaluate(() => ({
    cls: document.querySelector('g.node[data-id="runtime"]').classList.contains("sel"),
    h1: (document.querySelector("#reader h1") || {}).textContent || "",
  }));
  if (!(sel.cls && /runtime/i.test(sel.h1))) problems.push("clicking the runtime did not select it (" + how + "): sel=" + sel.cls + " h1=" + JSON.stringify(sel.h1));
  problems.push(...(await page.evaluate(probe, false)).filter(p => p.startsWith("labels overlap")).map(p => "after select, " + p));

  // the selection lights its routes, its halo, its neighbours; the rest step back
  const ss = await page.evaluate(selectionState, "runtime");
  if (ss.rows !== ss.out + ss.inn) problems.push("connections list has " + ss.rows + " rows, the model has " + (ss.out + ss.inn));
  if (ss.lines < 1) problems.push("selecting the runtime lit no route");
  if (ss.conn !== ss.others) problems.push("connected buildings: " + ss.conn + " drawn, " + ss.others + " in the model");
  if (ss.dim !== ss.total - 1 - ss.others) problems.push("stepped back: " + ss.dim + " of " + (ss.total - 1 - ss.others));
  if (ss.haloW < 3) problems.push("selection halo is " + ss.haloW + " px thick");
  if (!ss.tag) problems.push("the selected building has no visible tag");
  if (SHOTS && v.name === "desk") await page.screenshot({ path: join(HERE, "sel.png") });
  if (SHOTS && v.name === "phone") await page.screenshot({ path: join(HERE, "phone-sel.png") });

  // a row of the connections list selects the other building
  const other = await page.evaluate(() => { const r = document.querySelector(".crow"); return r ? r.dataset.id : null; });
  if (other){
    await page.evaluate(() => document.querySelector(".crow").click());
    await page.waitForTimeout(400);
    const now = await page.evaluate(() => (document.querySelector("g.node.sel") || {dataset: {}}).dataset.id);
    if (now !== other) problems.push("connections row did not select " + other + " (got " + now + ")");
  }

  // a vehicle can be chosen and shows its payload
  await page.evaluate(() => window.__atlas.go("runtime", 1.1));
  await page.evaluate(() => document.getElementById("trafficBtn").click());   // hold still for the click
  await page.waitForTimeout(400);
  const veh = await page.evaluate(() => {
    const m = JSON.parse(document.getElementById("model").textContent);
    for (let k = 0; k < m.edges.length; k++){
      const e = m.edges[k];
      if (!(e.rate > 0 && e.samples && e.samples.length)) continue;
      const el = window.__atlas.spawn(k, .5);
      if (!el) continue;
      const r = el.querySelector(".vhit").getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
      const s = document.getElementById("stage").getBoundingClientRect();
      const hit = x > s.left + 20 && x < s.right - 20 && y > s.top + 20 && y < s.bottom - 20 ? document.elementFromPoint(x, y) : null;
      const out = { k, x, y, label: e.label, sample: e.samples[0].p };
      if (hit && hit.closest(".veh") === el) return out;
    }
    return null;
  });
  if (veh){
    if (touch) await page.touchscreen.tap(veh.x, veh.y); else await page.mouse.click(veh.x, veh.y);
  }
  if (!veh) problems.push("no vehicle could be reached by the pointer");
  else {
    await page.waitForTimeout(300);
    const shown = await page.evaluate(() => ({ h1: (document.querySelector("#reader h1") || {}).textContent || "", mono: (document.querySelector("#reader .mono") || {}).textContent || "" }));
    if (!/On the road/.test(shown.h1)) problems.push("choosing a vehicle did not open its reader view: " + shown.h1);
    if (shown.mono.trim() !== veh.sample.trim()) problems.push("the vehicle's payload block does not match the model sample");
  }
  // a vehicle with no sample shows its label and both buildings
  const bare = await page.evaluate(() => {
    const m = JSON.parse(document.getElementById("model").textContent);
    const k = m.edges.findIndex(e => e.rate > 0 && !(e.samples && e.samples.length));
    if (k < 0) return null;
    const el = window.__atlas.spawn(k, .5); el.dispatchEvent(new MouseEvent("click", { bubbles: true }));
    const name = id => m.nodes.find(n => n.id === id).name;
    return { label: m.edges[k].label, a: name(m.edges[k].a), b: name(m.edges[k].b) };
  });
  if (bare){
    const t = await page.evaluate(() => document.querySelector("#reader").textContent);
    if (!t.includes(bare.label) || !t.includes(bare.a) || !t.includes(bare.b)) problems.push("a vehicle with no sample does not show its label and both buildings");
  }
  await page.evaluate(() => document.getElementById("trafficBtn").click());

  // Follow a print: every hop by keyboard
  await page.evaluate(() => document.getElementById("followBtn").click());
  await page.waitForTimeout(500);
  const hops = await page.evaluate(() => JSON.parse(document.getElementById("model").textContent).trace.length);
  const seen = [];
  for (let k = 0; k < hops; k++){
    const t = await page.evaluate(() => ({ i: window.__atlas.traceIndex(), step: (document.querySelector("#reader .hopcount span") || {}).textContent || "", h1: (document.querySelector("#reader h1") || {}).textContent || "", pay: !!document.querySelector("#reader .mono"), note: document.querySelectorAll("#reader .prose").length }));
    seen.push(t.i);
    if (t.i !== k) problems.push("trace is at hop " + t.i + ", expected " + k);
    if (t.step !== "Step " + (k + 1) + " of " + hops) problems.push("hop " + k + " count reads " + JSON.stringify(t.step));
    if (!t.h1 || !t.pay || !t.note) problems.push("hop " + k + " is missing its title, payload or note");
    if (SHOTS && v.desktop && v.name === "desk" && k === 5){ await page.waitForTimeout(1400); await page.screenshot({ path: join(HERE, "trace.png") }); }
    if (SHOTS && !v.desktop && k === 5){ await page.waitForTimeout(1400); await page.screenshot({ path: join(HERE, "phone-trace.png") }); }
    if (k < hops - 1){ await page.keyboard.press("ArrowRight"); await page.waitForTimeout(260); }
  }
  await page.keyboard.press("ArrowLeft"); await page.waitForTimeout(200);
  if ((await page.evaluate(() => window.__atlas.traceIndex())) !== hops - 2) problems.push("ArrowLeft did not step back");
  await page.keyboard.press("Escape"); await page.waitForTimeout(250);
  if ((await page.evaluate(() => window.__atlas.traceIndex())) !== -1) problems.push("Escape did not leave Follow a print");
  problems.push(...(await page.evaluate(probe, false)).filter(p => p.startsWith("labels overlap")).map(p => "after trace, " + p));

  // Step inside
  const inner = await page.evaluate(() => JSON.parse(document.getElementById("model").textContent).nodes.filter(n => n.inside && n.inside.length).map(n => ({ id: n.id, n: n.inside.length })));
  const target = inner.find(x => x.id === "runtime") || inner[0];
  await page.evaluate(id => window.__atlas.go(id, 1), target.id);
  await page.waitForTimeout(450);
  await page.evaluate(() => document.querySelector('[data-act="inside"]').click());
  await page.waitForTimeout(500);
  const ins = await page.evaluate(() => ({ mode: window.__atlas.mode, slabs: window.__atlas.insideSlabs(), steps: document.querySelectorAll("#isteps .istep").length }));
  if (ins.mode !== "inside") problems.push("Step inside did not open for " + target.id);
  if (ins.slabs !== target.n || ins.steps !== target.n) problems.push("inside shows " + ins.slabs + " floors and " + ins.steps + " labels for " + target.n + " steps");
  const box = await page.evaluate(() => {
    const s = document.getElementById("stage").getBoundingClientRect(), bad = [];
    for (const el of document.querySelectorAll("#isteps .istep")){ const r = el.getBoundingClientRect(); if (r.left < s.left - 1 || r.right > s.right + 1 || r.top < s.top - 1 || r.bottom > s.bottom + 1) bad.push(el.textContent.slice(0, 20)); }
    const rs = [...document.querySelectorAll("#isteps .istep")].map(e => e.getBoundingClientRect());
    for (let a = 0; a < rs.length; a++) for (let b = a + 1; b < rs.length; b++) if (rs[a].left < rs[b].right && rs[a].right > rs[b].left && rs[a].top < rs[b].bottom - 1 && rs[a].bottom > rs[b].top + 1) bad.push("overlap " + a + "/" + b);
    return bad;
  });
  if (box.length) problems.push("inside labels: " + box.join("; "));
  if (SHOTS && v.name === "desk"){ await page.waitForTimeout(1500); await page.screenshot({ path: join(HERE, "inside.png") }); }
  if (SHOTS && v.name === "dark"){ await page.waitForTimeout(1500); await page.screenshot({ path: join(HERE, "inside-dark.png") }); }
  if (SHOTS && v.name === "phone") await page.screenshot({ path: join(HERE, "phone-inside.png") });
  await page.keyboard.press("Escape"); await page.waitForTimeout(250);
  if ((await page.evaluate(() => window.__atlas.mode)) !== "city") problems.push("Escape did not leave Step inside");

  // the most covered building stays selectable from the directory; it is findable, and
  // the buildings in front of it go see-through only when more than half of it is hidden
  await page.evaluate(() => window.__atlas.go("runtime", .5));
  await page.waitForTimeout(300);
  const hidden = await page.evaluate(() => {
    const ids = [...document.querySelectorAll("g.node")].map(g => g.dataset.id);
    const [id, share] = ids.map(i => [i, window.__atlas.coverage(i)]).sort((a, b) => b[1] - a[1])[0];
    document.querySelector('.drow[data-id="' + id + '"]').click();
    return { id, share, sel: (document.querySelector("g.node.sel") || { dataset: {} }).dataset.id,
             tag: !!document.querySelector(".nlab.sel:not(.off)"), veil: document.querySelectorAll("g.node.veil").length };
  });
  if (hidden.sel !== hidden.id) problems.push("the most covered building (" + hidden.id + ") could not be selected from the directory");
  if (!hidden.tag) problems.push(hidden.id + " has no visible tag when selected");
  if ((hidden.share > .5) !== (hidden.veil > 0)) problems.push(hidden.id + " is " + hidden.share + " covered and " + hidden.veil + " buildings are see-through");

  // zoomed view, for the shots
  if (v.zoom){
    await page.evaluate(() => window.__atlas.go("signals", 1.4));
    await page.waitForTimeout(500);
    problems.push(...(await page.evaluate(probe, false)).filter(p => p.startsWith("labels overlap")).map(p => "at zoom, " + p));
    if (SHOTS) await page.screenshot({ path: join(HERE, v.zoom) });
  }

  const info = await page.evaluate(() => ({ nodes: window.__atlas.nodes, buildings: window.__atlas.buildings, edges: window.__atlas.edges, routed: window.__atlas.routed, k: +window.__atlas.k.toFixed(3), labels: document.querySelectorAll(".nlab:not(.off)").length }));
  const ok = problems.length === 0;
  if (!ok) failed = true;
  console.log(JSON.stringify({ view: v.name, ok, ...info, hops: seen.length, frame, covered: [hidden.id, hidden.share], problems }));
  await ctx.close();
}

/* Reduced motion: routes still light, and nothing moves. */
{
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, colorScheme: "light", reducedMotion: "reduce" });
  const page = await ctx.newPage();
  const problems = [];
  page.on("pageerror", e => problems.push("pageerror: " + e.message));
  await page.goto(PAGE, { waitUntil: "load", timeout: 20000 });
  await page.waitForTimeout(900);
  const snap = () => page.evaluate(() => [...document.querySelectorAll(".veh")].map(g => g.getAttribute("transform")).join("|"));
  const a = await snap();
  await page.waitForTimeout(900);
  const b = await snap();
  if (a !== b) problems.push("vehicles moved under reduced motion");
  await page.evaluate(() => window.__atlas.go("runtime", .9));
  await page.waitForTimeout(300);
  const lit = await page.evaluate(() => ({ lines: document.querySelectorAll("#rlines .rline").length, flow: document.querySelectorAll("#rlines .rflow").length }));
  if (lit.lines < 1) problems.push("no route lit under reduced motion");
  if (lit.flow) problems.push("route flow animation present under reduced motion");
  console.log(JSON.stringify({ view: "reduced-motion", ok: problems.length === 0, ...lit, problems }));
  if (problems.length) failed = true;
  await ctx.close();
}

await browser.close();
console.log(failed ? "FAIL" : "PASS");
process.exit(failed ? 1 : 0);
