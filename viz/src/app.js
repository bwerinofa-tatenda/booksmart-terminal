/* The page around the city: state, camera, directory, reader, labels, theme, and
 * everything that moves: routes, traffic, Follow a print, Step inside.
 * City geometry lives in city.js; this file never builds a shape by hand.
 */
"use strict";
(function(){

const $ = id => document.getElementById(id);
const esc = City.esc;
const NS = "http://www.w3.org/2000/svg";
const model = JSON.parse($("model").textContent);
const root = document.documentElement;
const map = $("map"), world = $("world"), stage = $("stage");
const mq = q => window.matchMedia(q).matches;
const reduced = () => mq("(prefers-reduced-motion: reduce)");
const phone = () => mq("(max-width: 760px)");
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

const atlas = window.__atlas = { nodes: model.nodes.length, buildings: 0, modelErrors: City.validate(model), unrouted: [], k: 1,
  edges: model.edges.length, routed: 0 };

const groups = new Map(model.districts.map(d => [d.id, d]));
const byId = new Map(model.nodes.map(n => [n.id, n]));
const COND = { dark: "Dark", warn: "Watch", ok: "Closed", note: "Note" };

/* -- build the town ---------------------------------------------------- */

const W = City.prepare(model);
const gnd = City.ground(W);
$("defs").innerHTML = City.defs(model) + '<clipPath id="landclip">' + gnd.clip + "</clipPath>";
$("ground").innerHTML = gnd.water + gnd.lanes + gnd.land + gnd.plates + gnd.parks + gnd.roads + gnd.lettering + gnd.plots;
$("shadows").innerHTML = gnd.shadows;

const built = new Map();     // id -> <g class="node">
for (const n of model.nodes){
  try { built.set(n.id, City.building(n, W)); }
  catch (e){ atlas.modelErrors.push(n.id + ": could not be drawn, " + e.message); }
}
atlas.buildings = built.size;
const lighthouse = [...built.values()].find(g => g._geo.beam);
if (lighthouse) $("ground").insertAdjacentHTML("beforeend", City.beamWedge(lighthouse._geo));

const cityLayer = $("city");
const scenery = City.trees(model);

/* One depth-sorted layer: buildings, trees and vehicles. Larger key is nearer and
   drawn later. A vehicle re-enters the order by sortIn() when it changes tile. */
function sortCity(){
  const items = [...cityLayer.children];
  const rank = new Map(items.map((el, k) => [el, k]));
  items.sort((a, b) => (a._geo.key - b._geo.key) || (rank.get(a) - rank.get(b)));
  for (const el of items) cityLayer.appendChild(el);
  return items;
}
function sortIn(el){
  el.remove();
  let c = cityLayer.firstChild;
  while (c && c._geo.key <= el._geo.key) c = c.nextSibling;
  cityLayer.insertBefore(el, c);
}
for (const g of built.values()) cityLayer.appendChild(g);
for (const t of scenery) cityLayer.appendChild(t);
const ordered = sortCity();
ordered.forEach((el, k) => el.style.setProperty("--d", (k / ordered.length * .35).toFixed(3) + "s"));

/* -- roads: one route per edge ----------------------------------------- */

const router = City.router(W);
const items = model.edges.map((e, k) => {
  const r = router.edge(e);
  if (!r) atlas.unrouted.push(e.a + " -> " + e.b);
  return { e, k, r };
});
atlas.routed = items.filter(x => x.r).length;
const outOf = new Map(model.nodes.map(n => [n.id, []])), into = new Map(model.nodes.map(n => [n.id, []]));
for (const it of items){ if (outOf.has(it.e.a)) outOf.get(it.e.a).push(it); if (into.has(it.e.b)) into.get(it.e.b).push(it); }

/* -- camera ------------------------------------------------------------ */

const cam = { k: .3, tx: 0, ty: 0 };
const B = City.bounds(model, [...built.values()].map(g => g._geo));
let touched = false, anim = 0, mode = "city";

function size(){ const r = stage.getBoundingClientRect(); return { w: r.width, h: r.height }; }
function apply(){
  world.setAttribute("transform", "translate(" + cam.tx.toFixed(2) + " " + cam.ty.toFixed(2) + ") scale(" + cam.k.toFixed(4) + ")");
  map.style.setProperty("--k", cam.k.toFixed(4));
  atlas.k = cam.k;
  scaleMarks();
  scheduleLabels();
}
function fitTarget(){
  const { w, h } = size();
  if (phone()){
    const pad = 24, all = B.all, bw = all.x1 - all.x0, bh = all.y1 - all.y0;
    const k = Math.max(.34, Math.min((w - 2 * pad) / bw, (h - 2 * pad) / bh));
    let tx = (w - bw * k) / 2 - all.x0 * k, ty = (h - bh * k) / 2 - all.y0 * k;
    if (bw * k > w - 2 * pad){                                // too wide: pin to the bridge end
      tx = pad - all.x0 * k;
      const bridge = model.nodes.find(n => n.form.type === "bridge");
      if (bridge && built.has(bridge.id)){ const b = built.get(bridge.id)._geo.bbox; ty = h * .34 - k * (b.y0 + b.y1) / 2; }
    }
    return { k, tx, ty };
  }
  /* The land is wider than the buildings by an empty tip at the far end, so the frame
     follows the buildings, with 4% of the stage left on the tight axis; the tip may run
     off the stage. */
  const x0 = B.bld.x0, x1 = B.bld.x1, y0 = B.bld.y0, y1 = B.bld.y1;
  const k = Math.max(.22, Math.min(w * .92 / (x1 - x0), h * .92 / (y1 - y0)));
  return { k, tx: (w - (x1 - x0) * k) / 2 - x0 * k, ty: (h - (y1 - y0) * k) / 2 - y0 * k };
}
function fitAll(instant){ ease(fitTarget(), instant || !touched); touched = false; }

function ease(to, instant, ms){
  cancelAnimationFrame(anim);
  if (instant || reduced()){ Object.assign(cam, to); apply(); return; }
  const from = { k: cam.k, tx: cam.tx, ty: cam.ty }, t0 = performance.now(), D = ms || 350;
  const step = now => {
    const t = Math.min(1, (now - t0) / D), e = t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
    cam.k = from.k + (to.k - from.k) * e; cam.tx = from.tx + (to.tx - from.tx) * e; cam.ty = from.ty + (to.ty - from.ty) * e;
    apply();
    if (t < 1) anim = requestAnimationFrame(step);
  };
  anim = requestAnimationFrame(step);
}
function zoomAt(px, py, f){
  cancelAnimationFrame(anim); touched = true;
  const k2 = clamp(cam.k * f, .2, 3), r = k2 / cam.k;
  cam.tx = px - (px - cam.tx) * r; cam.ty = py - (py - cam.ty) * r; cam.k = k2;
  apply();
}
/* The part of the stage the bottom sheet leaves visible. */
function band(){
  const { w, h } = size();
  if (!phone()) return { w, h };
  const open = $("reader").classList.contains("full") ? 1 : $("reader").classList.contains("half") ? .46 * window.innerHeight : 56;
  return { w, h: Math.max(140, h - open) };
}
function goTo(id, k, instant){
  const g = built.get(id); if (!g) return;
  const { w, h } = band(), geo = g._geo, cy = (geo.bbox.y0 + geo.bbox.y1) / 2;
  const kk = clamp(k || Math.max(cam.k, .9), .2, 3);
  touched = true;
  ease({ k: kk, tx: w / 2 - kk * geo.cx, ty: h / 2 - kk * cy }, instant);
}
function reveal(id){
  const g = built.get(id); if (!g) return;
  const { w, h } = band(), geo = g._geo, cy = (geo.bbox.y0 + geo.bbox.y1) / 2;
  const sx = cam.tx + cam.k * geo.cx, sy = cam.ty + cam.k * cy;
  if (sx > 30 && sx < w - 30 && sy > 40 && sy < h - 40) return;
  touched = true;
  ease({ k: cam.k, tx: w / 2 - cam.k * geo.cx, ty: h / 2 - cam.k * cy });
}

const pts = new Map();
let pan = null, pinch = null, dragged = false;
map.addEventListener("pointerdown", e => {
  if (mode !== "city") return;
  if (e.pointerType === "mouse" && e.button !== 0) return;
  pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
  cancelAnimationFrame(anim);
  if (pts.size === 1){ pan = { id: e.pointerId, x: e.clientX, y: e.clientY, tx: cam.tx, ty: cam.ty, on: false }; dragged = false; }
  else if (pts.size === 2){
    const [a, b] = [...pts.values()];
    pinch = { d: Math.hypot(a.x - b.x, a.y - b.y), k: cam.k }; pan = null; dragged = true;
  }
});
map.addEventListener("pointermove", e => {
  if (!pts.has(e.pointerId)) return;
  pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
  if (pinch && pts.size >= 2){
    const [a, b] = [...pts.values()], r = stage.getBoundingClientRect();
    const d = Math.hypot(a.x - b.x, a.y - b.y);
    zoomAt((a.x + b.x) / 2 - r.left, (a.y + b.y) / 2 - r.top, clamp(pinch.k * d / pinch.d, .2, 3) / cam.k);
    return;
  }
  if (!pan || pan.id !== e.pointerId) return;
  const dx = e.clientX - pan.x, dy = e.clientY - pan.y;
  if (!pan.on && Math.hypot(dx, dy) > 4){ pan.on = true; dragged = true; touched = true; map.classList.add("grab"); try { map.setPointerCapture(e.pointerId); } catch (_) {} }
  if (pan.on){ cam.tx = pan.tx + dx; cam.ty = pan.ty + dy; apply(); }
});
const endPointer = e => {
  pts.delete(e.pointerId);
  if (pts.size < 2) pinch = null;
  if (pts.size === 0){ pan = null; map.classList.remove("grab"); }
};
map.addEventListener("pointerup", endPointer);
map.addEventListener("pointercancel", endPointer);
map.addEventListener("wheel", e => {
  e.preventDefault();
  if (mode !== "city") return;
  const r = stage.getBoundingClientRect();
  zoomAt(e.clientX - r.left, e.clientY - r.top, Math.exp(-e.deltaY * .0016));
}, { passive: false });

map.addEventListener("click", e => {
  if (mode !== "city") return;
  if (dragged){ dragged = false; return; }
  const g = e.target.closest(".node"), v = e.target.closest(".veh");
  closeDrawer();
  if (v && v._v && v._v.item.k >= 0){ lastPick = v._v; selectEdge(v._v.item.k); return; }
  if (g){ select(g.dataset.id); if (phone()) reveal(g.dataset.id); }
  else if (sel || selEdge !== null) select(null);
});
map.addEventListener("keydown", e => {
  const g = e.target.closest && e.target.closest(".node");
  if (g && (e.key === "Enter" || e.key === " ")){ e.preventDefault(); select(g.dataset.id); }
});
let hov = null;
if (mq("(hover: hover)")){
  map.addEventListener("pointerover", e => { const g = e.target.closest(".node"); const id = g ? g.dataset.id : null; if (id !== hov){ hov = id; scheduleLabels(); } });
  map.addEventListener("pointerleave", () => { if (hov){ hov = null; scheduleLabels(); } });
}

$("zIn").onclick = () => { const s = size(); zoomAt(s.w / 2, s.h / 2, 1.35); };
$("zOut").onclick = () => { const s = size(); zoomAt(s.w / 2, s.h / 2, 1 / 1.35); };
$("zReset").onclick = () => { touched = false; ease(fitTarget()); };

/* -- labels ------------------------------------------------------------ */

const labels = new Map(), leads = new Map(), width12 = new Map();
for (const n of model.nodes){
  if (!built.has(n.id)) continue;
  const l = document.createElementNS(NS, "path");
  l.setAttribute("class", "lead off");
  $("labels").appendChild(l);
  leads.set(n.id, l);
  const t = document.createElementNS(NS, "text");
  t.setAttribute("class", "nlab");
  t.textContent = n.name;
  $("labels").appendChild(t);
  labels.set(n.id, t);
}
const labelOrder = model.nodes.filter(n => built.has(n.id))
  .sort((a, b) => ((a.rank || 3) - (b.rank || 3)) || (b.size[0] * b.size[1] - a.size[0] * a.size[1]));

function measureLabels(){
  for (const t of labels.values()) t.classList.remove("off");
  for (const [id, t] of labels) width12.set(id, t.getBBox().width * cam.k);
}
let labelFrame = 0;
function scheduleLabels(){
  if (labelFrame) return;
  labelFrame = requestAnimationFrame(() => { labelFrame = 0; placeLabels(); });
}
/* Rectangles on the stage that a tag must not sit under: the legend, the zoom
   buttons, and on a phone the bottom sheet. */
function overlays(){
  const s = stage.getBoundingClientRect(), out = [];
  for (const id of phone() ? ["legend", "zoomer", "reader"] : ["legend", "zoomer"]){
    const el = $(id);
    if (!el || el.offsetParent === null && getComputedStyle(el).position !== "fixed") continue;
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) continue;
    out.push({ x0: r.left - s.left - 6, y0: r.top - s.top - 6, x1: r.right - s.left + 6, y1: r.bottom - s.top + 6 });
  }
  return out;
}
function focusId(){ return trace.on ? traceHop() : sel; }
function placeLabels(){
  if (mode !== "city") return;
  const k = cam.k, sx = x => cam.tx + k * x, sy = y => cam.ty + k * y, S = size();
  const order = labelOrder.slice();
  const fid = focusId();
  for (const id of [hov, fid]) if (id){ const at = order.findIndex(n => n.id === id); if (at > 0){ order.unshift(order.splice(at, 1)[0]); } }
  const placed = overlays();
  const clash = r => placed.some(p => r.x0 < p.x1 + 2 && r.x1 > p.x0 - 2 && r.y0 < p.y1 + 2 && r.y1 > p.y0 - 2);
  const wx = x => ((x - cam.tx) / k).toFixed(1);
  for (const n of order){
    const t = labels.get(n.id), lead = leads.get(n.id), g = built.get(n.id), geo = g._geo, w = width12.get(n.id) || n.name.length * 6.2;
    const isSel = n.id === fid, forced = isSel || n.id === hov;
    const off = () => { t.classList.add("off"); lead.classList.add("off"); };
    if (!forced && k < .5 && (n.rank || 3) > 2){ off(); continue; }
    const top = sy(geo.bbox.y0), bot = sy(geo.bbox.y1), mid = (top + bot) / 2, ax = sx(geo.cx);
    const L = sx(geo.bbox.x0), R = sx(geo.bbox.x1);
    const cands = [
      { c: "", x: ax, base: top - 5, x0: ax - w / 2, x1: ax + w / 2 },
      { c: "r", x: R + 5, base: mid + 4, x0: R + 5, x1: R + 5 + w },
      { c: "l", x: L - 5, base: mid + 4, x0: L - 5 - w, x1: L - 5 },
    ];
    if (forced || (n.rank || 3) <= 2){
      const far = (c, x, base, tx, ty) => ({ c, x, base, lead: { x: tx, y: ty }, x0: c === "r" ? x : c === "l" ? x - w : x - w / 2, x1: c === "r" ? x + w : c === "l" ? x : x + w / 2 });
      cands.push(
        far("", ax, top - 30, ax, top),
        far("r", R + 24, top - 8, R, top + (bot - top) * .3),
        far("l", L - 24, top - 8, L, top + (bot - top) * .3),
        far("", ax, bot + 24, ax, bot),
        far("r", R + 24, mid + 30, R, mid + 8),
        far("l", L - 24, mid + 30, L, mid + 8));
    }
    for (const c of cands){ c.y0 = c.base - 11; c.y1 = c.base + 3; }
    const inside = c => c.x0 >= 4 && c.x1 <= S.w - 4 && c.y0 >= 4 && c.y1 <= S.h - 4;
    let pick = cands.find(c => inside(c) && !clash(c));
    if (!pick && isSel) pick = cands[0];
    if (!pick){ off(); continue; }
    placed.push(pick);
    t.setAttribute("class", "nlab" + (pick.c ? " " + pick.c : "") + (isSel ? " sel" : "") + (g.classList.contains("dim") ? " dim" : ""));
    t.setAttribute("x", wx(pick.x));
    t.setAttribute("y", ((pick.base - cam.ty) / k).toFixed(1));
    if (pick.lead){
      const lx = pick.c === "r" ? pick.x - 3 : pick.c === "l" ? pick.x + 3 : pick.x, ly = pick.base + (pick.lead.y > pick.base ? -9 : 2);
      lead.setAttribute("d", "M" + wx(lx) + " " + ((ly - cam.ty) / k).toFixed(1) + "L" + wx(pick.lead.x) + " " + ((pick.lead.y - cam.ty) / k).toFixed(1));
      lead.setAttribute("class", "lead" + (isSel ? " sel" : ""));
    } else lead.setAttribute("class", "lead off");
  }
}

/* -- directory --------------------------------------------------------- */

const dirList = $("dirlist"), q = $("q");
let rows = [];
function worst(n){ return City.worst(n); }
function drawDirectory(){
  const term = q.value.trim().toLowerCase();
  let html = "";
  for (const d of model.districts){
    const ns = model.nodes.filter(n => n.group === d.id && (!term ||
      (n.name + " " + n.place + " " + (n.files || []).join(" ")).toLowerCase().includes(term)));
    if (!ns.length) continue;
    html += '<div class="dgroup"><div class="dhead"><i class="dsw" style="background:var(--h-' + d.id + ')"></i><div><div class="dname">' +
      esc(d.name) + '</div><div class="dblurb">' + esc(d.blurb) + "</div></div></div>";
    for (const n of ns){
      const w = worst(n), dot = w === "dark" || w === "warn" ? '<i class="cdot ' + w + '" title="' + (w === "dark" ? "Not running" : "Something to watch") + '"></i>' : "";
      html += '<button class="drow" data-id="' + n.id + '"' + (n.id === sel ? ' aria-current="true"' : "") + "><span><b>" +
        esc(n.name) + "</b><small>" + esc(n.place) + "</small></span>" + dot + "</button>";
    }
    html += "</div>";
  }
  dirList.innerHTML = html || '<div class="none">No building matches.</div>';
  rows = [...dirList.querySelectorAll(".drow")];
}
dirList.addEventListener("click", e => {
  const r = e.target.closest(".drow"); if (!r) return;
  select(r.dataset.id, true);
  closeDrawer();
});
q.addEventListener("input", drawDirectory);

function closeDrawer(){ $("dir").classList.remove("open"); $("menuBtn").setAttribute("aria-expanded", "false"); }
$("menuBtn").onclick = () => {
  const open = $("dir").classList.toggle("open");
  $("menuBtn").setAttribute("aria-expanded", String(open));
};

/* -- reader ------------------------------------------------------------ */

const body = $("body");
let sel = null, selEdge = null, tab = 0;

function chipFor(n){
  const d = groups.get(n.group);
  return '<span class="chip"><i style="background:var(--h-' + n.group + ')"></i>' + esc(d.name) + "</span>";
}
function homeView(){
  const m = model.meta;
  body.innerHTML = '<div class="col rintro"><h1 class="rh" style="margin-top:0">' + esc(m.title) + '</h1><p class="rsub">' + esc(m.subtitle) +
    "</p><p>" + m.intro + "</p><p>" + m.howto + '</p><h2 class="sec">The districts</h2><div class="dlist">' +
    model.districts.map(d => '<div class="di"><i style="background:var(--h-' + d.id + ')"></i><span><b>' + esc(d.name) + "</b><small>" + esc(d.blurb) + "</small></span></div>").join("") +
    '</div><div class="asof">Drawn as built at ' + esc(m.asBuilt) + ", " + esc(m.date) + ".</div></div>";
  $("sheetTtl").textContent = "The town";
  body.scrollTop = 0;
}
function conditionCount(n){ return (n.cond || []).filter(c => c.l === "warn" || c.l === "dark").length; }

/* The connections of one building: two groups of rows, each choosing the other end. */
function connections(n){
  const row = (it, other) => '<button class="crow" data-id="' + other.id + '"><span><b>' + esc(other.name) + "</b><small>" + esc(it.e.label) +
    "</small></span>" + (it.e.samples && it.e.samples.length ? '<i class="smp" title="Has a sample payload">{}</i>' : "") + "</button>";
  const group = (title, list, pick) => list.length ? '<h2 class="sec">' + title + '</h2><div class="crows">' + list.map(it => row(it, byId.get(pick(it)))).join("") + "</div>" : "";
  return group("Sends to", outOf.get(n.id), it => it.e.b) + group("Receives from", into.get(n.id), it => it.e.a);
}
function tabPanel(n){
  if (tab === 0)
    return '<p class="prose">' + esc(n.does) + "</p>" + connections(n) +
      (n.inside && n.inside.length ? '<div class="sechead"><h2 class="sec">Inside</h2><button class="btn gold" data-act="inside">Step inside</button></div><ol class="steps">' +
        n.inside.map(s => "<li><b>" + esc(s.n) + "</b>" + esc(s.d) + "</li>").join("") + "</ol>" : "");
  if (tab === 1)
    return '<p class="prose">' + esc(n.built) + "</p>" +
      ((n.files || []).length ? '<h2 class="sec">Files</h2><div class="files">' + n.files.map(f => '<span class="file">' + esc(f) + "</span>").join("") + "</div>" : "");
  const cs = n.cond || [];
  return cs.length ? cs.map(c => '<div class="cnd"><span class="pill ' + c.l + '">' + COND[c.l] + "</span><p>" + esc(c.t) + "</p></div>").join("")
    : '<p class="prose dim">Nothing recorded against this one.</p>';
}
function nodeView(n){
  const cnt = conditionCount(n), bad = worst(n) === "dark";
  const names = ["What it does", "How it's built", "Condition"];
  body.innerHTML = '<div class="col">' + chipFor(n) + '<h1 class="rh">' + esc(n.name) + '</h1><p class="rplace">' + esc(n.place) +
    '</p><div class="tabs" role="tablist">' +
    names.map((t, k) => '<button class="tab" role="tab" data-t="' + k + '" aria-selected="' + (k === tab) + '">' + t +
      (k === 2 && cnt ? '<span class="n' + (bad ? " dark" : "") + '">' + cnt + "</span>" : "") + "</button>").join("") +
    '</div><div id="panel" role="tabpanel">' + tabPanel(n) + "</div></div>";
  $("sheetTtl").textContent = n.name;
  body.scrollTop = 0;
}
const mono = p => '<pre class="mono">' + esc(p) + "</pre>";
/* What a vehicle carries: the two ends, the label, and the sample payloads. */
function edgeView(it){
  const a = byId.get(it.e.a), b = byId.get(it.e.b), s = it.e.samples || [];
  body.innerHTML = '<div class="col"><h1 class="rh" style="margin-top:0">On the road</h1><p class="rplace">' + esc(it.e.label) + "</p>" +
    '<div class="pair"><button data-id="' + a.id + '"><b>' + esc(a.name) + "</b><small>" + esc(a.place) + '</small></button><span class="arr" aria-hidden="true">&rarr;</span>' +
    '<button data-id="' + b.id + '"><b>' + esc(b.name) + "</b><small>" + esc(b.place) + "</small></button></div>" +
    (s.length ? s.map(x => '<p class="smphead">' + esc(x.t) + "</p>" + mono(x.p)).join("") : '<p class="prose dim" style="margin-top:12px">No sample recorded for this route.</p>') + "</div>";
  $("sheetTtl").textContent = "On the road";
  body.scrollTop = 0;
}
body.addEventListener("click", e => {
  const t = e.target.closest(".tab");
  if (t && sel){
    tab = +t.dataset.t;
    for (const b of body.querySelectorAll(".tab")) b.setAttribute("aria-selected", String(+b.dataset.t === tab));
    $("panel").innerHTML = tabPanel(byId.get(sel));
    return;
  }
  const act = e.target.closest("[data-act]");
  if (act){
    const a = act.dataset.act;
    if (a === "inside" && sel) enterInside(sel);
    else if (a === "next") stepTrace(1);
    else if (a === "back") stepTrace(-1);
    else if (a === "stop") stopTrace();
    return;
  }
  const r = e.target.closest(".crow, .pair button");
  if (r){ select(r.dataset.id); reveal(r.dataset.id); }
});

function setSheet(state){
  const r = $("reader");
  r.classList.toggle("half", state === "half");
  r.classList.toggle("full", state === "full");
  $("sheetBtn").setAttribute("aria-expanded", String(state !== "peek"));
}
$("sheetBtn").onclick = () => {
  const r = $("reader");
  setSheet(r.classList.contains("full") ? "peek" : r.classList.contains("half") ? "full" : "half");
};

function select(id, fly){
  if (id && !byId.has(id)) return;
  if (mode === "inside") leaveInside(true);
  if (trace.on) stopTrace(true);
  selEdge = null;
  const changed = id !== sel;
  sel = id;
  if (id){
    if (changed) tab = 0;
    nodeView(byId.get(id));
    if (phone()) setSheet("half");
    if (fly) goTo(id);
  } else {
    homeView();
    if (phone()) setSheet("peek");
  }
  for (const r of rows){
    if (r.dataset.id === id) r.setAttribute("aria-current", "true"); else r.removeAttribute("aria-current");
  }
  refreshLit();
}
function selectEdge(k){
  if (trace.on) stopTrace(true);
  sel = null; selEdge = k;
  edgeView(items[k]);
  if (phone()) setSheet("half");
  for (const r of rows) r.removeAttribute("aria-current");
  refreshLit();
}

/* -- what is lit: halos, routes, the buildings that step back ----------- */

const haloLayer = $("halo"), lineLayer = $("rlines");
const inPoly = (x, y, h) => {
  let c = false;
  for (let a = 0, b = h.length - 1; a < h.length; b = a++)
    if ((h[a][1] > y) !== (h[b][1] > y) && x < (h[b][0] - h[a][0]) * (y - h[a][1]) / (h[b][1] - h[a][1]) + h[a][0]) c = !c;
  return c;
};
/* How much of a building's outline is covered by buildings drawn after it, and by which. */
function coverage(id){
  const self = built.get(id), S = self._geo, b = S.bbox, N = 24, pts2 = [];
  for (let a = 0; a < N; a++) for (let c = 0; c < N; c++){
    const x = b.x0 + (b.x1 - b.x0) * (a + .5) / N, y = b.y0 + (b.y1 - b.y0) * (c + .5) / N;
    if (inPoly(x, y, S.hull)) pts2.push([x, y]);
  }
  const nearer = [...built.entries()].filter(([oid, g]) => oid !== id && (self.compareDocumentPosition(g) & Node.DOCUMENT_POSITION_FOLLOWING));
  const hits = new Map();
  let covered = 0;
  for (const [x, y] of pts2){
    let any = false;
    for (const [oid, g] of nearer) if (inPoly(x, y, g._geo.hull)){ any = true; hits.set(oid, (hits.get(oid) || 0) + 1); }
    if (any) covered++;
  }
  return { share: pts2.length ? covered / pts2.length : 0, hits, n: pts2.length };
}
/* When the focus is more than half covered by nearer buildings, those go see-through. */
function veilCovers(id){
  for (const g of built.values()) g.classList.remove("veil");
  if (!id || !built.has(id)) return;
  const c = coverage(id);
  if (c.share <= .5) return;
  for (const [oid, n] of c.hits) if (n / c.n > .06) built.get(oid).classList.add("veil");
}
atlas.coverage = id => +coverage(id).share.toFixed(2);

function routeSvg(r, cls, hue, flow){
  if (!r || r.len < 1) return "";
  const style = hue ? ' style="--h:var(--h-' + hue + ')"' : "";
  const deg = (r.ang * 180 / Math.PI).toFixed(1);
  return '<path class="rcase" d="' + r.d + '"/>' +
    '<path class="rline ' + cls + '"' + style + ' d="' + r.d + '"/>' +
    (flow && !reduced() ? '<path class="rflow" d="' + r.d + '"/>' : "") +
    '<g class="rar" data-x="' + r.end.x.toFixed(1) + '" data-y="' + r.end.y.toFixed(1) + '" data-a="' + deg + '"' + style + '>' +
    '<polygon class="rarrow ' + cls + '" points="0,0 -11,-5.5 -11,5.5"/></g>';
}
/* Arrowheads keep a constant size on screen. */
function scaleMarks(){
  for (const g of lineLayer.querySelectorAll(".rar"))
    g.setAttribute("transform", "translate(" + g.dataset.x + " " + g.dataset.y + ") rotate(" + g.dataset.a + ") scale(" + (1 / cam.k).toFixed(4) + ")");
}

function refreshLit(){
  const focus = trace.on ? traceHop() : sel;
  const conn = new Set(), seen = new Set();
  let routes = "", halos = "";
  const hot = new Set();
  if (trace.on){
    for (let k = 0; k <= trace.i; k++) seen.add(model.trace[k].n);
    for (let k = 1; k < trace.i; k++) routes += routeSvg(router.between(model.trace[k - 1].n, model.trace[k].n), "trail", null, false);
    if (trace.i > 0) routes += routeSvg(router.between(model.trace[trace.i - 1].n, model.trace[trace.i].n), "gold", null, true);
  } else if (sel){
    const mine = (outOf.get(sel) || []).concat(into.get(sel) || []);
    const ins = (into.get(sel) || []).slice(), outs = (outOf.get(sel) || []).slice().sort((a, b) => a.e.rate - b.e.rate);
    for (const it of ins){ conn.add(it.e.a); hot.add(it.k); routes += routeSvg(it.r, "in" + (it.e.soft ? " soft" : "") + (it.e.rate === 0 ? " zero" : ""), byId.get(sel).group, it.e.rate > 0); }
    for (const it of outs){ conn.add(it.e.b); hot.add(it.k); routes += routeSvg(it.r, (it.e.soft ? "soft" : "") + (it.e.rate === 0 ? " zero" : ""), byId.get(it.e.b).group, it.e.rate > 0); }
    void mine;
  } else if (selEdge !== null){
    const it = items[selEdge];
    conn.add(it.e.a); conn.add(it.e.b); hot.add(selEdge);
    routes += routeSvg(it.r, "gold" + (it.e.soft ? " soft" : ""), null, it.e.rate > 0);
  }
  for (const [id, g] of built){
    const on = id === focus, near = trace.on ? seen.has(id) : conn.has(id) || (selEdge !== null && conn.has(id));
    const active = trace.on || sel || selEdge !== null;
    g.classList.toggle("sel", on);
    g.classList.toggle("conn", !on && near);
    g.classList.toggle("dim", active && !on && !near);
    const n = byId.get(id);
    if (on) halos += '<polygon class="h-glow" points="' + City.haloPoints(n, .62) + '"/><polygon class="h-sel" points="' + City.haloPoints(n, .26) + '"/>';
    else if (near) halos += '<polygon class="' + (trace.on ? "h-seen" : "h-conn") + '" points="' + City.haloPoints(n, .1) + '"/>';
  }
  for (const t of scenery) t.classList.toggle("dim", trace.on || sel !== null || selEdge !== null);
  haloLayer.innerHTML = halos;
  lineLayer.innerHTML = routes;
  scaleMarks();
  for (const v of fleet){
    v.el.classList.toggle("hot", hot.has(v.item.k));
    v.el.classList.toggle("dim", (sel || selEdge !== null) && !hot.has(v.item.k));
    v.el.classList.toggle("pick", selEdge !== null && v.item.k === selEdge && v === lastPick);
  }
  veilCovers(focus);
  map.classList.toggle("tracing", trace.on);
  cityLayer.classList.toggle("tracing", trace.on);
  scheduleLabels();
}

/* -- traffic ----------------------------------------------------------- */

const fleet = [];            // live vehicles
let lastPick = null, courier = null;
const MAX = 60, SPEED = 60;
const bullInto = id => { const n = byId.get(id); return id === "signals" || (n && (n.kind === "out" || n.kind === "ui")); };
function vclass(e){
  if (e.b === "veto") return "bear";
  if (e.soft) return "soft";
  return bullInto(e.b) ? "bull" : "";
}
for (const it of items) it.cls = vclass(it.e);
for (const it of items) it.cap = Math.max(1, Math.ceil(it.e.rate * 2)), it.alive = 0;

function makeVehicle(item, dist, opts){
  const el = document.createElementNS(NS, "g");
  const o = opts || {};
  el.setAttribute("class", "veh " + (o.cls != null ? o.cls : item.cls));
  el.innerHTML = (o.courier ? '<circle class="chalo" r="15"/>' : "") + '<g class="vb"></g><circle class="vring" r="11"/><circle class="vhit" r="9"/>';
  const v = { el, vb: el.querySelector(".vb"), hit: el.querySelector(".vhit"), item, d: dist, speed: o.speed != null ? o.speed : SPEED,
              scale: o.scale || 1, ax: "", sg: 0, boat: null, courier: !!o.courier };
  el._v = v;
  el._geo = { key: -1 };
  place(v, true);
  v.hit.setAttribute("r", hitRadius());
  fleet.push(v);
  if (!o.courier) item.alive++;
  return v;
}
function hitRadius(){ return Math.max(9, 7 / cam.k).toFixed(1); }
function place(v, first){
  const r = v.item.r, p = router.at(r, v.d);
  const boat = p.z === City.SEA;
  const s = City.P(p.i, p.j, p.z);
  v.el.setAttribute("transform", "translate(" + s.x.toFixed(1) + " " + s.y.toFixed(1) + ")" + (v.scale !== 1 ? " scale(" + v.scale + ")" : ""));
  if (p.ax !== v.ax || p.sg !== v.sg || boat !== v.boat){
    v.ax = p.ax; v.sg = p.sg; v.boat = boat;
    v.vb.innerHTML = City.vehicleMarkup(p.ax, p.sg, boat);
  }
  const key = Math.floor(p.i) + Math.floor(p.j) + 1;
  if (key !== v.el._geo.key){
    v.el._geo.key = key;
    if (first) cityLayer.appendChild(v.el);
    sortIn(v.el);
  }
}
function drop(v){
  v.el.remove();
  const at = fleet.indexOf(v);
  if (at >= 0) fleet.splice(at, 1);
  if (!v.courier) v.item.alive--;
  if (lastPick === v) lastPick = null;
}
function spawn(it, f){
  if (!it.r || it.r.len < 1) return null;
  return makeVehicle(it, f == null ? 0 : it.r.len * f);
}
function seedTraffic(){
  if (reduced()){
    for (const it of items) if (it.r && it.e.rate >= .3) { const v = spawn(it, .5); if (v) v.speed = 0; }
    return;
  }
  for (const it of items)
    if (it.r && it.e.rate > 0 && Math.random() < Math.min(1, it.e.rate * .9) && fleet.length < MAX * .6) spawn(it, Math.random() * .9);
}
let last = 0, rafId = 0;
function frame(now){
  rafId = requestAnimationFrame(frame);
  const dt = Math.min(.05, (now - last) / 1000); last = now;
  if (mode !== "city" || document.hidden) return;
  if (traffic.on){
    for (const it of items)
      if (it.r && it.e.rate > 0 && it.alive < it.cap && fleet.length < MAX && Math.random() < it.e.rate * dt * .3) spawn(it, 0);
  }
  for (const v of fleet.slice()){
    if (v.courier){ advanceCourier(v, dt); continue; }
    if (!traffic.on) continue;
    v.d += v.speed * dt;
    if (v.d >= v.item.r.len){ drop(v); continue; }
    place(v);
  }
}
const traffic = { on: true };
$("trafficBtn").onclick = () => {
  traffic.on = !traffic.on;
  $("trafficBtn").setAttribute("aria-pressed", String(traffic.on));
  if (reduced()) cityLayer.classList.toggle("notraffic", !traffic.on);
};
atlas.vehicles = () => fleet.filter(v => !v.courier).length;
atlas.spawn = (k, f) => { const v = spawn(items[k], f == null ? .5 : f); return v ? v.el : null; };

/* The courier of Follow a print: one bigger gold vehicle that drives a leg once. */
function advanceCourier(v, dt){
  if (v.d >= v.item.r.len) return;
  v.d = Math.min(v.item.r.len, v.d + v.speed * dt);
  place(v);
}
function sendCourier(route){
  if (courier){ drop(courier); courier = null; }
  if (!route || route.len < 1) return;
  const item = { r: route, k: -1, cls: "", alive: 0, e: { rate: 1 } };
  const dur = clamp(route.len / 240, .9, 3.2);
  courier = makeVehicle(item, reduced() ? route.len : 0, { courier: true, scale: 1.4, speed: route.len / dur });
  courier.el.classList.add("courier");
}

/* -- Follow a print ---------------------------------------------------- */

const trace = { on: false, i: 0 };
function traceHop(){ return trace.on ? model.trace[trace.i].n : null; }
function traceView(){
  const h = model.trace[trace.i], n = byId.get(h.n), N = model.trace.length;
  body.innerHTML = '<div class="col"><div class="hopcount"><span>Step ' + (trace.i + 1) + " of " + N + '</span><span class="hopbar" aria-hidden="true">' +
    model.trace.map((_, k) => '<i' + (k <= trace.i ? ' class="on"' : "") + "></i>").join("") + '</span></div>' +
    '<h1 class="rh">' + esc(h.t) + '</h1><p class="hopplace">' + esc(n.place) + ", " + esc(n.name) + "</p>" +
    '<p class="smphead">What is on the wire</p>' + mono(h.p) + '<p class="prose">' + esc(h.note) + "</p>" +
    '<div class="hopnav"><button class="btn" data-act="back"' + (trace.i === 0 ? " disabled" : "") + '>Back</button>' +
    '<button class="btn gold" data-act="next"' + (trace.i === N - 1 ? " disabled" : "") + '>Next</button>' +
    '<button class="btn" data-act="stop">Stop</button></div></div>';
  $("sheetTtl").textContent = "Step " + (trace.i + 1) + " of " + N;
  body.scrollTop = 0;
}
function showHop(){
  traceView();
  refreshLit();
  const h = traceHop();
  goTo(h, Math.max(cam.k, .8));
  sendCourier(trace.i > 0 ? router.between(model.trace[trace.i - 1].n, h) : null);
  if (phone()) setSheet("half");
}
function startTrace(){
  if (mode === "inside") leaveInside(true);
  sel = null; selEdge = null;
  trace.on = true; trace.i = 0;
  for (const r of rows) r.removeAttribute("aria-current");
  $("followBtn").setAttribute("aria-pressed", "true");
  showHop();
}
function stepTrace(d){
  if (!trace.on) return;
  const n = clamp(trace.i + d, 0, model.trace.length - 1);
  if (n === trace.i) return;
  trace.i = n;
  showHop();
}
function stopTrace(quiet){
  if (!trace.on) return;
  trace.on = false;
  if (courier){ drop(courier); courier = null; }
  $("followBtn").setAttribute("aria-pressed", "false");
  if (!quiet){ homeView(); if (phone()) setSheet("peek"); refreshLit(); }
}
$("followBtn").onclick = () => { if (trace.on) stopTrace(); else startTrace(); };
atlas.traceIndex = () => trace.on ? trace.i : -1;

/* -- Step inside ------------------------------------------------------- */

const inside = { id: null, cut: null, k: 1, tx: 0, ty: 0, active: 0, t0: 0, phase: "pause", from: 0, z: 0, raf: 0 };
function fitInside(){
  const S = size(), b = inside.cut.bbox;
  const LW = S.w < 560 ? clamp(S.w * .46, 150, 220) : 260, gap = S.w < 560 ? 18 : 40, edge = S.w < 560 ? 10 : 24;
  const bw = b.x1 - b.x0, bh = b.y1 - b.y0;
  const k = clamp(Math.min((S.w - 2 * edge - LW - gap) / bw, (S.h - 96) / bh), .3, 1.5);
  const total = bw * k + gap + LW, x0 = Math.max(edge, (S.w - total) / 2);
  inside.k = k; inside.tx = x0 - b.x0 * k; inside.ty = (S.h - bh * k) / 2 - b.y0 * k + 20;
  $("insideWorld").setAttribute("transform", "translate(" + inside.tx.toFixed(1) + " " + inside.ty.toFixed(1) + ") scale(" + k.toFixed(4) + ")");
  inside.LW = LW; inside.gap = gap; inside.right = x0 + bw * k;
}
function layoutInside(){
  const S = size(), steps = [...$("isteps").children], N = steps.length, k = inside.k;
  const colx = inside.right + inside.gap;
  const ys = [];
  steps.forEach((el, n) => { el.style.width = inside.LW + "px"; el.style.left = colx + "px"; ys.push(inside.ty + k * inside.cut.floors[n].y); });
  // top to bottom is last step to first; push each label clear of the one above it
  const hs = steps.map(el => el.offsetHeight), tops = new Array(N);
  let edge = 56;
  for (let n = N - 1; n >= 0; n--){ tops[n] = Math.max(ys[n] - hs[n] / 2, edge); edge = tops[n] + hs[n] + 8; }
  const over = edge - 8 - (S.h - (phone() ? 68 : 12));       // the peeking sheet covers the foot of the stage on a phone
  if (over > 0) for (let n = 0; n < N; n++) tops[n] = Math.max(56, tops[n] - over);
  let path = "";
  steps.forEach((el, n) => {
    el.style.top = tops[n].toFixed(1) + "px";
    const f = inside.cut.floors[n], x1 = inside.tx + k * f.x + 4, y1 = ys[n], x2 = colx, y2 = tops[n] + 16;
    path += '<path data-k="' + n + '" class="' + (n === inside.active ? "on" : "") + '" d="M' + x1.toFixed(1) + " " + y1.toFixed(1) + "L" + (x2 - 14).toFixed(1) + " " + y2.toFixed(1) + "L" + x2.toFixed(1) + " " + y2.toFixed(1) + '"/>';
  });
  $("ilead").innerHTML = path;
}
function setActive(n){
  inside.active = n;
  for (const el of $("isteps").children) el.classList.toggle("on", +el.dataset.k === n);
  for (const p of $("ilead").children) p.setAttribute("class", +p.dataset.k === n ? "on" : "");
  for (const s of $("insideWorld").querySelectorAll(".slab")) s.classList.toggle("on", +s.dataset.k === n);
}
function setPacket(z){
  inside.z = z;
  const pk = $("insideWorld").querySelector(".packet");
  if (pk) pk.setAttribute("transform", "translate(" + inside.cut.mid.x.toFixed(1) + " " + (inside.cut.mid.y - z).toFixed(1) + ")");
}
/* The packet climbs from floor to floor and waits on each; clicking a step parks it there. */
function insideFrame(now){
  inside.raf = requestAnimationFrame(insideFrame);
  const fl = inside.cut.floors, N = fl.length, PAUSE = 1100, CLIMB = 700;
  if (inside.phase === "pause"){
    if (now - inside.t0 > PAUSE){ inside.phase = "climb"; inside.t0 = now; inside.from = fl[inside.active].z; }
    return;
  }
  const t = Math.min(1, (now - inside.t0) / CLIMB), e = t * t * (3 - 2 * t);
  const next = (inside.active + 1) % N;
  if (next === 0){ // wrap: the packet drops back to the first floor
    setPacket(inside.from + (fl[0].z - inside.from) * e);
  } else setPacket(inside.from + (fl[next].z - inside.from) * e);
  if (t >= 1){ setActive(next); setPacket(fl[next].z); inside.phase = "pause"; inside.t0 = now; }
}
function enterInside(id){
  const n = byId.get(id);
  if (!n || !n.inside || !n.inside.length || mode === "inside") return;
  if (trace.on) stopTrace(true);
  mode = "inside";
  inside.id = id;
  inside.cut = City.cutaway(n);
  $("insideWorld").innerHTML = '<g class="cut" style="--h:var(--h-' + n.group + ')">' + inside.cut.svg + "</g>";
  $("isteps").innerHTML = n.inside.map((s, k) => '<div class="istep" data-k="' + k + '"><h3><em>' + (k + 1) + "</em>" + esc(s.n) + "</h3><p>" + esc(s.d) + "</p></div>").join("");
  $("insideName").textContent = n.name + " - " + n.place;
  stage.classList.add("inside");
  if (phone()) setSheet("peek");
  for (const s of $("insideWorld").querySelectorAll(".slab")) s.addEventListener("click", () => parkAt(+s.dataset.k));
  for (const el of $("isteps").children) el.addEventListener("click", () => parkAt(+el.dataset.k));
  fitInside();
  inside.active = 0; inside.phase = "pause"; inside.t0 = performance.now();
  setActive(0); setPacket(inside.cut.floors[0].z);
  layoutInside();
  cancelAnimationFrame(inside.raf);
  if (!reduced()) inside.raf = requestAnimationFrame(insideFrame);
  $("insideBack").focus({ preventScroll: true });
}
function parkAt(n){
  setActive(n); setPacket(inside.cut.floors[n].z);
  inside.phase = "pause"; inside.t0 = performance.now();
}
function leaveInside(quiet){
  if (mode !== "inside") return;
  cancelAnimationFrame(inside.raf);
  mode = "city";
  stage.classList.remove("inside");
  $("insideWorld").innerHTML = ""; $("isteps").innerHTML = ""; $("ilead").innerHTML = "";
  if (!quiet){ if (phone() && sel) setSheet("half"); scheduleLabels(); }
}
$("insideBack").onclick = () => leaveInside();
atlas.insideSlabs = () => mode === "inside" ? $("insideWorld").querySelectorAll(".slab").length : 0;
Object.defineProperty(atlas, "mode", { get: () => mode });

/* -- legend, census, theme, keyboard ----------------------------------- */

$("legendBody").innerHTML = '<div class="lgs">' +
  model.districts.map(d => '<div class="lg"><i style="background:var(--h-' + d.id + ')"></i>' + esc(d.name) + "</div>").join("") +
  '</div><div class="lg"><i class="lamp" style="background:var(--warn)"></i>Amber lamp: something to watch</div>' +
  '<div class="lg"><i class="lamp" style="background:var(--bear)"></i>Red lamp, dark windows: not running</div>' +
  '<div class="lg"><i class="plot"></i>Dashed plot: outside this repository</div>';
function foldLegend(fold){
  $("legend").classList.toggle("folded", fold);
  $("legendBtn").setAttribute("aria-expanded", String(!fold));
  scheduleLabels();
}
$("legendBtn").onclick = () => foldLegend(!$("legend").classList.contains("folded"));
if (!phone()) foldLegend(false);

$("census").innerHTML = model.meta.census.map(c =>
  '<div class="cell' + (c.flag ? " flag" : "") + '"><small>' + esc(c.label) + "</small><b>" + esc(c.value) + "</b></div>").join("");

const dark = window.matchMedia("(prefers-color-scheme: dark)");
const effective = () => root.dataset.theme || (dark.matches ? "dark" : "light");
function themeLabel(){ $("themeBtn").textContent = effective() === "dark" ? "Day" : "Night"; }
$("themeBtn").onclick = () => { root.dataset.theme = effective() === "dark" ? "light" : "dark"; themeLabel(); };
if (dark.addEventListener) dark.addEventListener("change", themeLabel);

document.addEventListener("keydown", e => {
  const inField = e.target === q;
  const plain = !e.altKey && !e.ctrlKey && !e.metaKey;
  if (e.key === "Escape"){
    if (mode === "inside") leaveInside();
    else if (trace.on) stopTrace();
    else if (sel || selEdge !== null) select(null);
    else closeDrawer();
    if (inField) q.blur();
    return;
  }
  if (inField || !plain) return;
  if (e.key === "t" || e.key === "T"){
    e.preventDefault();
    if (trace.on){ if (trace.i === model.trace.length - 1) stopTrace(); else stepTrace(1); }
    else startTrace();
  } else if (e.key === "+" || e.key === "="){
    if (sel && mode === "city" && byId.get(sel).inside) { e.preventDefault(); enterInside(sel); }
  } else if (e.key === "-" || e.key === "_"){
    if (mode === "inside"){ e.preventDefault(); leaveInside(); }
  } else if (trace.on && (e.key === "ArrowRight" || e.key === "ArrowDown" || e.key === "ArrowLeft" || e.key === "ArrowUp")){
    e.preventDefault();
    stepTrace(e.key === "ArrowRight" || e.key === "ArrowDown" ? 1 : -1);
  } else if ((e.key === "ArrowDown" || e.key === "ArrowUp") && rows.length && mode === "city"){
    if (e.target.closest && e.target.closest("#panel")) return;
    e.preventDefault();
    const at = rows.findIndex(r => r.dataset.id === sel);
    const next = rows[clamp(at < 0 ? (e.key === "ArrowDown" ? 0 : rows.length - 1) : at + (e.key === "ArrowDown" ? 1 : -1), 0, rows.length - 1)];
    select(next.dataset.id, true);
    next.scrollIntoView({ block: "nearest" });
  }
});

function setBarHeight(){ root.style.setProperty("--barh", $("bar").offsetHeight + "px"); }
window.addEventListener("resize", () => {
  setBarHeight();
  if (mode === "inside"){ fitInside(); layoutInside(); return; }
  if (!touched) fitAll(true); else scheduleLabels();
  for (const v of fleet) v.hit.setAttribute("r", hitRadius());
});

/* -- start ------------------------------------------------------------- */

drawDirectory();
homeView();
themeLabel();
setBarHeight();
fitAll(true);
measureLabels();
placeLabels();
seedTraffic();
if (!reduced()){
  cityLayer.classList.add("rising");
  setTimeout(() => cityLayer.classList.remove("rising"), 1600);
  rafId = requestAnimationFrame(t => { last = t; frame(t); });
}
if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { measureLabels(); placeLabels(); });
if (atlas.modelErrors.length) console.warn("atlas model: " + atlas.modelErrors.join("; "));
if (atlas.unrouted.length) console.warn("atlas unrouted: " + atlas.unrouted.join("; "));

/* A hook for the harness: not part of the page's behaviour. */
atlas.go = (id, k) => { select(id); goTo(id, k, true); };
atlas.sortCity = sortCity;
})();
