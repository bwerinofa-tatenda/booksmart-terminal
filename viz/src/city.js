/* The city: projection, ground and the building kit.
 *
 * Geometry only. Nothing here listens for an event or holds page state; app.js
 * owns that. Every shape is class-styled (atlas.css), so a theme change never
 * touches this file. World units are pixels at camera scale 1.
 *
 *   P(i,j,z) = ( (i-j)*HW , (i+j)*HH - z )
 *
 * A footprint at:[i,j] size:[w,d] is seen from its corner (i+w, j+d). The left
 * face is the wall along j+d and the right face the wall along i+w.
 */
"use strict";
var City = (function(){

const NS = "http://www.w3.org/2000/svg";
const HW = 32, HH = 20;
const FLOOR = 14;               // one storey, px
const SLAB = 9;                 // land slab thickness; the sea surface is at z = -SLAB
const SEA = -SLAB;
const DECK = 3;                 // bridge deck top: 12 px above the sea
const SQ2 = Math.SQRT2;
const LU = Math.hypot(HW, HH);  // screen length of one tile along a face

const f1 = n => Math.round(n * 10) / 10;
const f3 = n => Math.round(n * 1000) / 1000;
const P = (i, j, z) => ({ x: (i - j) * HW, y: (i + j) * HH - (z || 0) });
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

function hash(s){
  let h = 2166136261;
  for (let k = 0; k < s.length; k++){ h ^= s.charCodeAt(k); h = Math.imul(h, 16777619); }
  return h >>> 0;
}
function rng(seed){
  let a = seed >>> 0;
  return function(){
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const COND_ORDER = { dark: 0, warn: 1, note: 2, ok: 3 };
function worst(node){
  let w = null;
  for (const c of node.cond || []) if (w === null || COND_ORDER[c.l] < COND_ORDER[w]) w = c.l;
  return w;
}

/* -- model ------------------------------------------------------------- */

const TYPES = ["block","tower","profile","candles","terrace","cluster","rotunda","silos",
               "lighthouse","lattice","watchtower","gate","vault","bridge"];
const STYLES = ["office","glass","civic","warehouse","plain"];
const ROOFS = ["flat","gable-i","gable-j","sawtooth","hip","vault","dome"];
const PROPS = ["mast","dish","clock","flags","chimney","tank","vane","telescope","crane","sign","lamp"];
const KINDS = ["ext","svc","proc","ind","store","ui","out"];

function roadCells(model){
  const cells = new Map();
  for (const r of model.roads || []){
    const [a, b, c, d] = r.cells;
    for (let i = a; i <= c; i++) for (let j = b; j <= d; j++) cells.set(i + "," + j, r.kind);
  }
  return cells;
}
const inRect = (r, i, j) => i >= r[0] && i <= r[2] && j >= r[1] && j <= r[3];
const onLand = (model, i, j) => model.land.some(r => inRect(r, i, j));

/* The road tile a building opens onto: its own `door`, else the nearest road
   tile by 4-neighbour distance from the footprint, ties to the lower i+j. */
function resolveDoor(node, cells){
  if (node.door) return node.door.slice();
  const [i0, j0] = node.at, [w, d] = node.size;
  let best = null;
  for (const key of cells.keys()){
    const [ci, cj] = key.split(",").map(Number);
    const dx = Math.max(i0 - ci, 0, ci - (i0 + w - 1));
    const dy = Math.max(j0 - cj, 0, cj - (j0 + d - 1));
    const dist = dx + dy, sum = ci + cj;
    if (!best || dist < best.dist || (dist === best.dist && sum < best.sum)) best = { dist, sum, door: [ci, cj] };
  }
  return best ? best.door : null;
}

function validate(model){
  const err = [];
  for (const k of ["meta","grid","land","districts","roads","parks","nodes","edges","trace"])
    if (model[k] == null) err.push("model has no " + k);
  if (err.length) return err;
  const ids = new Set(), cells = roadCells(model), occ = new Map();
  const groups = new Set(model.districts.map(d => d.id));
  for (const n of model.nodes){
    if (ids.has(n.id)) err.push("duplicate node id " + n.id);
    ids.add(n.id);
    if (!groups.has(n.group)) err.push(n.id + ": unknown district " + n.group);
    if (!KINDS.includes(n.kind)) err.push(n.id + ": unknown kind " + n.kind);
    if (!n.form || !TYPES.includes(n.form.type)){ err.push(n.id + ": unknown form " + (n.form && n.form.type)); continue; }
    const f = n.form;
    if (f.style && !STYLES.includes(f.style)) err.push(n.id + ": unknown style " + f.style);
    if (f.roof && !ROOFS.includes(f.roof)) err.push(n.id + ": unknown roof " + f.roof);
    for (const p of f.props || []) if (!PROPS.includes(String(p).split(":")[0])) err.push(n.id + ": unknown prop " + p);
    const [i0, j0] = n.at, [w, d] = n.size;
    const bridge = f.type === "bridge", gate = f.type === "gate";
    for (let i = i0; i < i0 + w; i++) for (let j = j0; j < j0 + d; j++){
      if (i < 0 || j < 0 || i >= model.grid.cols || j >= model.grid.rows) err.push(n.id + ": outside the grid at " + i + "," + j);
      if (!bridge && !onLand(model, i, j)) err.push(n.id + ": stands in the sea at " + i + "," + j);
      if (!bridge && !gate && cells.has(i + "," + j)) err.push(n.id + ": stands on a road at " + i + "," + j);
      const key = i + "," + j;
      if (occ.has(key) && !(gate || bridge)) err.push(n.id + ": overlaps " + occ.get(key) + " at " + key);
      occ.set(key, n.id);
    }
    const door = resolveDoor(n, cells);
    if (!door || !cells.has(door.join(","))) err.push(n.id + ": door is not on a road tile");
  }
  for (const e of model.edges) if (!ids.has(e.a) || !ids.has(e.b)) err.push("edge " + e.a + " to " + e.b + ": unknown node");
  for (const t of model.trace) if (!ids.has(t.n)) err.push("trace hop " + t.n + ": unknown node");
  return err;
}

function prepare(model){
  const cells = roadCells(model);
  const doors = new Map();
  for (const n of model.nodes) doors.set(n.id, resolveDoor(n, cells));
  const surface = new Set();
  for (const [k, kind] of cells) if (kind !== "lane") surface.add(k);
  return { model, cells, surface, doors };
}

/* -- the building context ----------------------------------------------- */

class Ctx {
  constructor(node, world){
    this.node = node; this.world = world;
    this.s = []; this.pts = []; this.n = 0;
    this.dead = worst(node) === "dark";
    this.lampAt = null;
  }
  T(i, j, z){ const p = P(i, j, z); this.pts.push(p); return f1(p.x) + "," + f1(p.y); }
  xy(x, y){ this.pts.push({ x, y }); return f1(x) + "," + f1(y); }
  poly(cls, a, extra){
    this.s.push('<polygon class="' + cls + '" points="' + a.map(q => this.T(q[0], q[1], q[2])).join(" ") + '"' + (extra || "") + "/>");
  }
  polyXY(cls, a){
    this.s.push('<polygon class="' + cls + '" points="' + a.map(q => this.xy(q[0], q[1])).join(" ") + '"/>');
  }
  raw(str){ this.s.push(str); }
  // a window's class; the pattern is a seeded hash of the node id and the window's index
  win(){
    const lit = !this.dead && hash(this.node.id + ":" + (this.n++)) % 100 < 65;
    return lit ? "win lit" : "win";
  }
  floorCls(){
    const lit = !this.dead && hash(this.node.id + ":" + (this.n++)) % 100 < 65;
    return lit ? "flr lit" : "flr";
  }
}

function prism(c, i, j, w, d, z0, z1, o){
  o = o || {};
  c.poly(o.l || "fl o", [[i, j + d, z0], [i + w, j + d, z0], [i + w, j + d, z1], [i, j + d, z1]]);
  c.poly(o.r || "fr o", [[i + w, j + d, z0], [i + w, j, z0], [i + w, j, z1], [i + w, j + d, z1]]);
  if (o.top !== false) c.poly(o.t || "rt o", [[i, j, z1], [i + w, j, z1], [i + w, j + d, z1], [i, j + d, z1]]);
}

/* A group in face space. u runs along the wall in tiles, v is px up from z0. */
function faceL(c, i, j, d, z0, inner){
  const p = P(i, j + d, z0);
  c.raw('<g class="fs" transform="matrix(' + HW + ',' + HH + ',0,-1,' + f1(p.x) + ',' + f1(p.y) + ')">' + inner + "</g>");
}
function faceR(c, i, j, w, z0, inner){
  const p = P(i + w, j, z0);
  c.raw('<g class="fs" transform="matrix(' + (-HW) + ',' + HH + ',0,-1,' + f1(p.x) + ',' + f1(p.y) + ')">' + inner + "</g>");
}
const rect = (cls, u, v, w, h) =>
  '<rect class="' + cls + '" x="' + f3(u) + '" y="' + f3(v) + '" width="' + f3(w) + '" height="' + f3(h) + '"/>';
const seg = (cls, d) => '<path class="' + cls + '" d="' + d + '"/>';

/* Windows, doors and glazing for one wall. side is "L" or "R"; L the wall's
   length in tiles; H its height in px. */
function dress(c, side, L, H, style){
  let s = "";
  const win = (u, v, w, h) => { s += rect(c.win(), u, v, w, h); };
  const door = (u, w, h) => { s += rect("door", u, 0, w, h); };
  switch (style){
  case "office":
    for (let v = 6; v + 7 <= H - 3; v += FLOOR)
      for (let u = .11; u + .28 <= L - .05 + 1e-9; u += .5) win(u, v, .28, 7);
    break;
  case "glass": {
    s += rect("glz-" + side, 0, 0, L, H);
    for (let u = .33; u < L - 1e-6; u += .33) s += seg("ln", "M" + f3(u) + " 0V" + H);
    for (let v = FLOOR; v < H - 1e-6; v += FLOOR) s += seg("ln", "M0 " + v + "H" + L);
    for (let v = 0; v + FLOOR <= H + 1e-6; v += FLOOR) s += rect(c.floorCls(), .02, v + 1.5, L - .04, FLOOR - 3);
    break; }
  case "civic": {
    const dw = .5, du = L / 2 - dw / 2;
    for (let u = .12; u + .16 <= L - .08 + 1e-9; u += .4){
      if (side === "L" && u + .16 > du - .04 && u < du + dw + .04) continue;
      if (H - 11 >= 6) win(u, 6, .16, H - 11);
    }
    if (side === "L") door(du, dw, Math.min(20, H - 8));
    break; }
  case "warehouse":
    if (side === "L") door((L - .6) / 2, .6, 16);
    if (H >= 26) for (let u = .08; u + .4 <= L - .08 + 1e-9; u += .5) win(u, H - 9, .4, 4);
    break;
  default: { // plain
    const rows = [Math.min(10, Math.max(6, H - 14))];
    for (let v = 38; v + 7 < H - 6; v += 28) rows.push(v);
    if (side === "L"){
      if (L >= 1.6){ door(L / 2 - .15, .3, Math.min(14, H - 6)); for (const v of rows){ win(L * .18, v, .28, 7); win(L * .82 - .28, v, .28, 7); } }
      else { door(L * .52, .28, Math.min(14, H - 6)); for (const v of rows) win(L * .12, v, .28, 7); }
    } else {
      if (L >= 1.6) for (const v of rows){ win(L * .25, v, .28, 7); win(L * .62, v, .28, 7); }
      else for (const v of rows) win(L * .35, v, .28, 7);
    }
  }}
  return s;
}

/* One walled box with its windows; the roof is the caller's. */
function walls(c, i, j, w, d, z0, z1, style, topCls){
  prism(c, i, j, w, d, z0, z1, { top: topCls !== null, t: topCls || "rt o" });
  if (!style) return;
  const H = z1 - z0;
  faceL(c, i, j, d, z0, dress(c, "L", w, H, style));
  faceR(c, i, j, w, z0, dress(c, "R", d, H, style));
}

/* -- roofs -------------------------------------------------------------- */

function roofRise(o, u, v){
  const rh = o.rh;
  switch (o.kind){
  case "gable-i": return rh * (1 - Math.abs(2 * v - 1));
  case "gable-j": return rh * (1 - Math.abs(2 * u - 1));
  case "hip": return rh * Math.max(0, 1 - Math.max(Math.abs(2 * u - 1), Math.abs(2 * v - 1)));
  case "vault": return rh * Math.sin(Math.PI * v);
  case "sawtooth": { const t = u * o.teeth; return rh * (t - Math.floor(t)); }
  default: return 0;
  }
}
function anchor(o, u, v){
  return { i: o.i + u * o.w, j: o.j + v * o.d, z: o.h + roofRise(o, u, v) };
}

/* A dome of radius R tiles on the roof at height z. With `drum` it stands on a short
   cylindrical wall of that many px, ringed with small windows, so it reads as a
   building's crown and not a disc laid on a roof. */
function dome(c, node, ci, cj, z, R, hdScale, drum){
  const p = P(ci, cj, z);
  const rx = R * HW * SQ2, ry = R * HH * SQ2, hd = rx * (hdScale || .85);
  const by = p.y - (drum || 0);
  c.pts.push({ x: p.x - rx, y: by - hd }, { x: p.x + rx, y: p.y + ry });
  c.raw('<ellipse class="dglow" cx="' + f1(p.x) + '" cy="' + f1(by - hd * .25) + '" rx="' + f1(rx * 1.55) + '" ry="' + f1(hd * 1.1) + '"/>');
  if (drum){
    cylinder(c, p.x, p.y, rx, ry, p.y, by);
    let s = "";
    for (let k = 0; k < 7; k++){
      const a = Math.PI * (.1 + .8 * k / 6), x = p.x + rx * Math.cos(a), off = ry * Math.sin(a);
      s += '<path class="' + (c.win().indexOf("lit") >= 0 ? "dw lit" : "dw") + '" d="M' + f1(x) + " " + f1(by + off + 3.5) + "V" + f1(p.y + off - 3.5) + '"/>';
    }
    c.raw(s);
    c.raw('<path class="ln cornice" d="M' + f1(p.x - rx) + " " + f1(by + 2) + "A" + f1(rx) + " " + f1(ry) + " 0 0 0 " + f1(p.x + rx) + " " + f1(by + 2) + '"/>');
  }
  c.raw('<path class="dome dome-' + node.group + ' o" d="M' + f1(p.x - rx) + " " + f1(by) +
        "A" + f1(rx) + " " + f1(hd) + " 0 0 1 " + f1(p.x + rx) + " " + f1(by) +
        "A" + f1(rx) + " " + f1(ry) + " 0 0 1 " + f1(p.x - rx) + " " + f1(by) + 'Z"/>');
  c.raw('<ellipse class="dspec" cx="' + f1(p.x - rx * .36) + '" cy="' + f1(by - hd * .55) + '" rx="' + f1(rx * .26) + '" ry="' + f1(hd * .15) +
        '" transform="rotate(-24 ' + f1(p.x - rx * .36) + " " + f1(by - hd * .55) + ')"/>');
  return { x: p.x, y: by, rx, ry, hd };
}

function roof(c, node, o){
  const { i, j, w, d, h, rh } = o;
  switch (o.kind){
  case "gable-i": {
    const jm = j + d / 2;
    c.poly("rt2 o", [[i, j, h], [i + w, j, h], [i + w, jm, h + rh], [i, jm, h + rh]]);
    c.poly("rt o", [[i, j + d, h], [i + w, j + d, h], [i + w, jm, h + rh], [i, jm, h + rh]]);
    c.poly("fr o", [[i + w, j, h], [i + w, j + d, h], [i + w, jm, h + rh]]);
    break; }
  case "gable-j": {
    const im = i + w / 2;
    c.poly("rt o", [[i, j, h], [i, j + d, h], [im, j + d, h + rh], [im, j, h + rh]]);
    c.poly("rt2 o", [[i + w, j, h], [i + w, j + d, h], [im, j + d, h + rh], [im, j, h + rh]]);
    c.poly("fl o", [[i, j + d, h], [i + w, j + d, h], [im, j + d, h + rh]]);
    break; }
  case "hip": {
    const a = [i + w / 2, j + d / 2, h + rh];
    c.poly("rt2 o", [[i, j, h], [i + w, j, h], a]);
    c.poly("rt o", [[i, j, h], [i, j + d, h], a]);
    c.poly("rt o", [[i, j + d, h], [i + w, j + d, h], a]);
    c.poly("rt2 o", [[i + w, j + d, h], [i + w, j, h], a]);
    break; }
  case "sawtooth": {
    const sw = w / o.teeth;
    for (let t = 0; t < o.teeth; t++){
      const i0 = i + t * sw, i1 = i0 + sw;
      c.poly("rt o", [[i0, j, h], [i0, j + d, h], [i1, j + d, h + rh], [i1, j, h + rh]]);
      c.poly(c.win() + " o", [[i1, j, h], [i1, j + d, h], [i1, j + d, h + rh], [i1, j, h + rh]]);
      c.poly("fl o", [[i0, j + d, h], [i1, j + d, h], [i1, j + d, h + rh]]);
    }
    break; }
  case "vault": {
    const N = 5, zs = [], js = [];
    for (let k = 0; k <= N; k++){ js.push(j + d * k / N); zs.push(h + rh * Math.sin(Math.PI * k / N)); }
    for (let k = 0; k < N; k++)
      c.poly((k < 2 ? "rt2" : "rt") + " o", [[i, js[k], zs[k]], [i + w, js[k], zs[k]], [i + w, js[k + 1], zs[k + 1]], [i, js[k + 1], zs[k + 1]]]);
    const cap = [[i + w, j + d, h], [i + w, j, h]];
    for (let k = 0; k <= N; k++) cap.push([i + w, js[k], zs[k]]);
    c.poly("fr o", cap);
    break; }
  case "dome":
    c.poly("rt o", [[i, j, h], [i + w, j, h], [i + w, j + d, h], [i, j + d, h]]);
    break;
  default: // flat: top face and a parapet
    c.poly("rt o", [[i, j, h], [i + w, j, h], [i + w, j + d, h], [i, j + d, h]]);
    c.poly("parapet", [[i + .08, j + .08, h], [i + w - .08, j + .08, h], [i + w - .08, j + d - .08, h], [i + .08, j + d - .08, h]]);
  }
}

/* -- props -------------------------------------------------------------- */

function lampSpec(c, x, y, cls){
  c.raw('<path class="ln-s" d="M' + f1(x) + " " + f1(y) + "v-8\"/><circle class=\"" + cls + '" cx="' + f1(x) + '" cy="' + f1(y - 9.5) + '" r="2.6"/>');
  c.pts.push({ x: x - 3, y: y - 12.5 });
}

function prop(c, node, spec, o){
  const [kind, arg] = String(spec).split(":");
  const { i, j, w, d, h } = o;
  switch (kind){
  case "mast": {
    const a = anchor(o, .3, .3), p = P(a.i, a.j, a.z);
    c.raw('<path class="ln-s" d="M' + f1(p.x) + " " + f1(p.y) + "v-26M" + f1(p.x - 5) + " " + f1(p.y - 18) + "h10M" + f1(p.x - 3) + " " + f1(p.y - 24) + 'h6"/>' +
          '<circle class="lamp-w" cx="' + f1(p.x) + '" cy="' + f1(p.y - 27) + '" r="2"/>');
    c.pts.push({ x: p.x, y: p.y - 29 });
    break; }
  case "dish": {
    const a = anchor(o, .66, .38), p = P(a.i, a.j, a.z), cx = p.x, cy = p.y - 11;
    c.raw('<path class="ln-s" d="M' + f1(p.x) + " " + f1(p.y) + 'v-8"/><ellipse class="dish" cx="' + f1(cx) + '" cy="' + f1(cy) +
          '" rx="7" ry="4" transform="rotate(-38 ' + f1(cx) + " " + f1(cy) + ')"/>');
    c.pts.push({ x: cx - 8, y: cy - 8 });
    break; }
  case "clock": {
    const H = h, u = w / 2, v = Math.max(8, H - 11);
    faceL(c, i, j, d, 0,
      '<ellipse class="clk" cx="' + f3(u) + '" cy="' + v + '" rx="' + f3(7 / LU) + '" ry="7"/>' +
      seg("ln-s", "M" + f3(u) + " " + v + "v5M" + f3(u) + " " + v + "h" + f3(3.5 / LU)));
    break; }
  case "flags": {
    const n = Math.max(1, parseInt(arg, 10) || 1);
    for (let k = 0; k < n; k++){
      const a = anchor(o, .9, (k + 1) / (n + 1)), p = P(a.i, a.j, a.z);
      c.raw('<path class="ln-s" d="M' + f1(p.x) + " " + f1(p.y) + 'v-21"/><polygon class="pen" points="' +
            f1(p.x) + "," + f1(p.y - 21) + " " + f1(p.x + 10) + "," + f1(p.y - 17.5) + " " + f1(p.x) + "," + f1(p.y - 14) + '"/>');
      c.pts.push({ x: p.x + 10, y: p.y - 22 });
    }
    break; }
  case "chimney": {
    const a = anchor(o, .2, .2);
    prism(c, a.i, a.j, .2, .2, a.z, a.z + 14);
    const t = P(a.i + .1, a.j + .1, a.z + 14);
    c.raw('<circle class="smoke" cx="' + f1(t.x + 2) + '" cy="' + f1(t.y - 8) + '" r="3"/>' +
          '<circle class="smoke" cx="' + f1(t.x + 6) + '" cy="' + f1(t.y - 16) + '" r="4"/>' +
          '<circle class="smoke" cx="' + f1(t.x + 11) + '" cy="' + f1(t.y - 26) + '" r="5"/>');
    c.pts.push({ x: t.x + 11, y: t.y - 31 });
    break; }
  case "tank": {
    const a = anchor(o, .5, .5), p = P(a.i, a.j, a.z), y0 = p.y - 6;
    c.raw('<path class="ln-s" d="M' + f1(p.x - 5) + " " + f1(p.y) + "v-6M" + f1(p.x + 5) + " " + f1(p.y) + "v-6M" + f1(p.x) + " " + f1(p.y + 2) + 'v-8"/>' +
          '<path class="tank o" d="M' + f1(p.x - 7) + " " + f1(y0) + "v-10a7 3.5 0 0 1 14 0v10a7 3.5 0 0 1 -14 0Z\"/>" +
          '<ellipse class="rt o" cx="' + f1(p.x) + '" cy="' + f1(y0 - 10) + '" rx="7" ry="3.5"/>');
    c.pts.push({ x: p.x - 7, y: y0 - 14 }, { x: p.x + 7, y: p.y });
    break; }
  case "vane": {
    const a = anchor(o, .5, .5), p = P(a.i, a.j, a.z), ty = p.y - 14, ux = .849, uy = .531;
    c.raw('<path class="ln-s" d="M' + f1(p.x) + " " + f1(p.y) + 'v-14"/>' +
          '<path class="ln-s" d="M' + f1(p.x - ux * 9) + " " + f1(ty - uy * 9) + "L" + f1(p.x + ux * 9) + " " + f1(ty + uy * 9) + '"/>' +
          '<polygon class="vane" points="' + f1(p.x + ux * 10) + "," + f1(ty + uy * 10) + " " + f1(p.x + ux * 4 + 2.5) + "," + f1(ty + uy * 4 - 3) + " " + f1(p.x + ux * 4 - 2.5) + "," + f1(ty + uy * 4 + 3) + '"/>');
    c.pts.push({ x: p.x, y: ty - 6 });
    break; }
  case "telescope":
    if (c.domeInfo){
      const e = c.domeInfo;
      c.raw('<polygon class="slit" points="' + f1(e.x - 2.2) + "," + f1(e.y - e.hd + 3) + " " + f1(e.x + 2.2) + "," + f1(e.y - e.hd + 3) + " " +
            f1(e.x + 3.4) + "," + f1(e.y + e.ry - 3) + " " + f1(e.x - 3.4) + "," + f1(e.y + e.ry - 3) + '"/>');
    }
    break;
  case "crane": {
    const pi = i + w + .15, pj = j + d * .5, zt = h + 24;
    const b = P(pi, pj, 0), t = P(pi, pj, zt), e = P(pi - w - .45, pj, zt), k2 = P(pi + .35, pj, zt);
    c.raw('<path class="post" d="M' + f1(b.x) + " " + f1(b.y) + "L" + f1(t.x) + " " + f1(t.y) + '"/>' +
          '<path class="ln-s" d="M' + f1(k2.x) + " " + f1(k2.y) + "L" + f1(e.x) + " " + f1(e.y) + "M" + f1(e.x) + " " + f1(e.y) + "v11\"/>" +
          '<circle class="ln-s nf" cx="' + f1(e.x) + '" cy="' + f1(e.y + 13) + '" r="1.8"/>');
    c.pts.push(b, t, e, { x: e.x, y: e.y + 15 });
    break; }
  case "sign": {
    const a = anchor(o, .5, .78), p = P(a.i, a.j, a.z), txt = String(arg || "").slice(0, 4);
    const bw = Math.max(18, txt.length * 7.5 + 6);
    c.raw('<g transform="matrix(1,.625,0,1,' + f1(p.x - bw / 2) + "," + f1(p.y - bw / 2 * .625) + ')">' +
          '<path class="ln-s" d="M3 0v-9M' + f1(bw - 3) + " " + f1(bw * .625 - 0) + 'v0"/>' +
          '<path class="ln-s" d="M3 0v-10M' + f1(bw - 3) + " 0v-10\"/>" +
          '<rect class="board o" x="0" y="-22" width="' + f1(bw) + '" height="13" rx="1"/>' +
          '<text class="signtxt" x="' + f1(bw / 2) + '" y="-12" text-anchor="middle">' + esc(txt) + "</text></g>");
    c.pts.push({ x: p.x - bw / 2, y: p.y - 24 }, { x: p.x + bw / 2, y: p.y - 12 });
    break; }
  }
}

/* -- the kit: bodies ---------------------------------------------------- */

function roofOpts(n, f, i, j, w, d, h){
  const kind = f.roof || "flat";
  const rh = f.rh != null ? f.rh : (kind === "hip" && w * d <= 1 ? 22 : 12);
  return { kind, i, j, w, d, h, rh, teeth: f.teeth || 3 };
}

function kBlock(c, n){
  const [i, j] = n.at, [w, d] = n.size, h = n.h, f = n.form;
  const o = roofOpts(n, f, i, j, w, d, h);
  walls(c, i, j, w, d, 0, h, f.style || "plain", null);
  roof(c, n, o);
  if (o.kind === "dome"){
    c.domeInfo = dome(c, n, i + w / 2, j + d / 2, h, .3 * Math.min(w, d), .85, 13);
  }
  for (const p of f.props || []) prop(c, n, p, o);
  const a = anchor(o, .86, .86);
  c.lampAt = P(a.i, a.j, o.kind === "dome" ? h : a.z);
}

function kTower(c, n){
  const [i, j] = n.at, [w, d] = n.size, h = n.h, f = n.form, st = f.style || "glass";
  const secs = [[0, 0, .3 * h], [.15, .3 * h, .85 * h], [.3, .85 * h, h]];
  let top = null;
  for (const [ins, z0, z1] of secs){
    walls(c, i + ins, j + ins, w - 2 * ins, d - 2 * ins, z0, z1, st);
    top = [i + ins, j + ins, w - 2 * ins, d - 2 * ins, z1];
  }
  const a = P(i + w / 2 + .1, j + d / 2 + .1, h);
  c.lampAt = a;
  void top;
}

function kProfile(c, n){
  const [i, j] = n.at, [w, d] = n.size, h = n.h;
  const frac = [.55, .8, 1, .7, .4], sh = h / frac.length;
  frac.forEach((fr, k) => {
    const wi = w * fr, i0 = i + (w - wi) / 2, z0 = k * sh, z1 = z0 + sh;
    const gold = k === 2;
    prism(c, i0, j + .06, wi, d - .12, z0, z1, { l: gold ? "fl gold-l o" : "fl o", t: gold ? "rt gold o" : "rt o" });
  });
  c.lampAt = P(i + w * .5, j + d * .5, h);
}

function kCandles(c, n){
  const [i, j] = n.at, [w, d] = n.size, h = n.h;
  const hs = [.6, 1, .75, .9], sp = w / 4;
  hs.forEach((fr, k) => {
    const ci = i + sp * k + (sp - .45) / 2, cj = j + (d - .45) / 2, top = h * fr, low = 6;
    const bull = k % 2 === 0, mx = ci + .225, my = cj + .225;
    const w0 = P(mx, my, 0), w1 = P(mx, my, low), w2 = P(mx, my, top - 8), w3 = P(mx, my, top);
    c.raw('<path class="ln-s" d="M' + f1(w0.x) + " " + f1(w0.y) + "L" + f1(w1.x) + " " + f1(w1.y) + '"/>');
    prism(c, ci, cj, .45, .45, low, top - 8, { l: (bull ? "cb-bull-l" : "cb-bear-l") + " o", r: (bull ? "cb-bull-r" : "cb-bear-r") + " o", t: (bull ? "cb-bull-t" : "cb-bear-t") + " o" });
    c.raw('<path class="ln-s" d="M' + f1(w2.x) + " " + f1(w2.y) + "L" + f1(w3.x) + " " + f1(w3.y) + '"/>');
    c.pts.push(w3);
  });
  c.lampAt = P(i + w * .5, j + d * .5, h);
}

function kTerrace(c, n){
  const [i, j] = n.at, [w, d] = n.size, h = n.h, cnt = n.form.n || 4, hw = w / cnt;
  for (let k = 0; k < cnt; k++){
    const hh = k % 2 === 0 ? h : h - 10, i0 = i + k * hw;
    prism(c, i0, j, hw, d, 0, hh, { top: false });
    const dw = Math.min(.22, hw * .4);
    faceL(c, i0, j, d, 0, rect("door", hw / 2 - dw / 2, 0, dw, 12) + rect(c.win(), hw / 2 - .1, Math.max(16, hh - 16), .2, 7));
    faceR(c, i0, j, hw, 0, rect(c.win(), d * .3, Math.max(12, hh / 2), .2, 7) + rect(c.win(), d * .62, Math.max(12, hh / 2), .2, 7));
    const o = { kind: "gable-j", i: i0, j, w: hw, d, h: hh, rh: 9 };
    roof(c, n, o);
  }
  c.lampAt = P(i + w - hw / 2, j + d * .9, h - 10 + 4);
}

function kCluster(c, n){
  const [i, j] = n.at, [w, d] = n.size, h = n.h;
  const slots = [[0, 0, .7], [1, 0, 1], [0, 1, .5], [1, 1, .85], [.5, .5, .62]];
  slots.sort((a, b) => (a[0] + a[1]) - (b[0] + b[1]));
  for (const [fi, fj, fh] of slots){
    const bi = i + (w - .6) * fi, bj = j + (d - .6) * fj, bh = h * fh;
    walls(c, bi, bj, .6, .6, 0, bh, "office");
  }
  c.lampAt = P(i + w * .5, j + d * .5, h * .62 + 4);
}

/* A vertical cylinder as two shaded halves under one outline. */
function cylinder(c, cx, cy, rx, ry, yb, yt){
  const L = f1(cx - rx), R = f1(cx + rx);
  c.pts.push({ x: cx - rx, y: yt - ry }, { x: cx + rx, y: yb + ry });
  c.raw('<path class="fl" d="M' + L + " " + f1(yt) + "V" + f1(yb) + "A" + f1(rx) + " " + f1(ry) + " 0 0 0 " + f1(cx) + " " + f1(yb + ry) + "V" + f1(yt + ry) + "A" + f1(rx) + " " + f1(ry) + " 0 0 1 " + L + " " + f1(yt) + 'Z"/>');
  c.raw('<path class="fr" d="M' + f1(cx) + " " + f1(yt + ry) + "V" + f1(yb + ry) + "A" + f1(rx) + " " + f1(ry) + " 0 0 0 " + R + " " + f1(yb) + "V" + f1(yt) + "A" + f1(rx) + " " + f1(ry) + " 0 0 1 " + f1(cx) + " " + f1(yt + ry) + 'Z"/>');
  c.raw('<path class="o nf" d="M' + L + " " + f1(yt) + "V" + f1(yb) + "A" + f1(rx) + " " + f1(ry) + " 0 0 0 " + R + " " + f1(yb) + "V" + f1(yt) + "A" + f1(rx) + " " + f1(ry) + " 0 0 1 " + L + " " + f1(yt) + 'Z"/>');
}

function kRotunda(c, n){
  const [i, j] = n.at, [w, d] = n.size, h = n.h;
  const R = .45 * w, p0 = P(i + w / 2, j + d / 2, 0), rx = R * HW * SQ2, ry = R * HH * SQ2;
  const yb = p0.y, yt = p0.y - h;
  cylinder(c, p0.x, p0.y, rx, ry, yb, yt);
  let s = "";
  for (let k = 1; k < 10; k++){
    const a = Math.PI * k / 10, x = p0.x + rx * Math.cos(a), off = ry * Math.sin(a);
    s += "M" + f1(x) + " " + f1(yt + off + 2) + "V" + f1(yb + off - 1);
  }
  s += "M" + f1(p0.x - rx) + " " + f1(yt + 6) + "A" + f1(rx) + " " + f1(ry) + " 0 0 0 " + f1(p0.x + rx) + " " + f1(yt + 6);
  c.raw('<path class="ln" d="' + s + '"/>');
  c.raw('<ellipse class="rt o" cx="' + f1(p0.x) + '" cy="' + f1(yt) + '" rx="' + f1(rx) + '" ry="' + f1(ry) + '"/>');
  const e = dome(c, n, i + w / 2, j + d / 2, h, R * .86, .78);
  c.lampAt = { x: e.x, y: e.y - e.hd - 10 };
  c.lampAt.y += 8;
}

function kSilos(c, n){
  const [i, j] = n.at, [w, d] = n.size, h = n.h, cnt = n.form.n || 3;
  const R = Math.min(d * .42, (w / cnt) * .46);
  for (let k = 0; k < cnt; k++){
    const p0 = P(i + (k + .5) * w / cnt, j + d / 2, 0), rx = R * HW * SQ2, ry = R * HH * SQ2;
    const yb = p0.y, yt = p0.y - h;
    cylinder(c, p0.x, p0.y, rx, ry, yb, yt);
    c.raw('<path class="ln" d="M' + f1(p0.x - rx) + " " + f1(yt + 7) + "A" + f1(rx) + " " + f1(ry) + " 0 0 0 " + f1(p0.x + rx) + " " + f1(yt + 7) +
          "M" + f1(p0.x - rx) + " " + f1(yb - 9) + "A" + f1(rx) + " " + f1(ry) + " 0 0 0 " + f1(p0.x + rx) + " " + f1(yb - 9) + '"/>');
    const ap = yt - 12;
    c.pts.push({ x: p0.x, y: ap });
    c.raw('<path class="rt o" d="M' + f1(p0.x - rx) + " " + f1(yt) + "L" + f1(p0.x) + " " + f1(ap) + "L" + f1(p0.x) + " " + f1(yt + ry) + "A" + f1(rx) + " " + f1(ry) + " 0 0 1 " + f1(p0.x - rx) + " " + f1(yt) + 'Z"/>');
    c.raw('<path class="rt2 o" d="M' + f1(p0.x + rx) + " " + f1(yt) + "L" + f1(p0.x) + " " + f1(ap) + "L" + f1(p0.x) + " " + f1(yt + ry) + "A" + f1(rx) + " " + f1(ry) + " 0 0 0 " + f1(p0.x + rx) + " " + f1(yt) + 'Z"/>');
    if (k === cnt - 1) c.lampAt = { x: p0.x, y: ap + 6 };
  }
}

function kLighthouse(c, n){
  const [i, j] = n.at, [w, d] = n.size, h = n.h;
  const b = P(i + w / 2, j + d / 2, 0), bx = b.x, by = b.y;
  c.polyXY("rock o", [[bx - 27, by + 4], [bx - 12, by - 9], [bx + 11, by - 10], [bx + 29, by - 1], [bx + 4, by + 12]]);
  const y0 = by - 4, ht = h - 18, y1 = y0 - ht, bw = 8, tw = 4.5;
  const hwAt = y => tw + (bw - tw) * (y - y1) / (y0 - y1);
  c.polyXY("fl", [[bx - bw, y0], [bx, y0], [bx, y1], [bx - tw, y1]]);
  c.polyXY("fr", [[bx, y0], [bx + bw, y0], [bx + tw, y1], [bx, y1]]);
  for (const t of [.3, .62]){
    const ya = y0 - ht * t, yb = y0 - ht * (t + .12);
    c.polyXY("band-l", [[bx - hwAt(ya), ya], [bx, ya], [bx, yb], [bx - hwAt(yb), yb]]);
    c.polyXY("band-r", [[bx, ya], [bx + hwAt(ya), ya], [bx + hwAt(yb), yb], [bx, yb]]);
  }
  c.raw('<path class="o nf" d="M' + f1(bx - bw) + " " + f1(y0) + "L" + f1(bx - tw) + " " + f1(y1) + "H" + f1(bx + tw) + "L" + f1(bx + bw) + " " + f1(y0) + 'Z"/>');
  c.raw('<rect class="rt o" x="' + f1(bx - 7) + '" y="' + f1(y1 - 3) + '" width="14" height="3"/>');
  c.raw('<rect class="lampr o" x="' + f1(bx - 4.5) + '" y="' + f1(y1 - 11) + '" width="9" height="8"/>');
  c.raw('<polygon class="rt o" points="' + f1(bx - 6) + "," + f1(y1 - 11) + " " + f1(bx) + "," + f1(y1 - 18) + " " + f1(bx + 6) + "," + f1(y1 - 11) + '"/>');
  c.pts.push({ x: bx - 7, y: y1 - 18 }, { x: bx + 7, y: y0 });
  c.lampAt = { x: bx, y: y1 - 17 };
  c.beam = { x: bx, y: y1 - 7 };
}

function kLattice(c, n){
  const [i, j] = n.at, [w, d] = n.size, h = n.h;
  const b = P(i + w / 2, j + d / 2, 0), bx = b.x, by = b.y + 6, ax = bx, ay = by - h;
  const hw0 = 30;
  const half = y => hw0 * (y - ay) / (by - ay);
  const lv = [by, by - h * .26, by - h * .52, by - h * .76, ay];
  let s = "M" + f1(bx - hw0) + " " + f1(by) + "L" + f1(ax) + " " + f1(ay) + "L" + f1(bx + hw0) + " " + f1(by);
  for (let k = 0; k < lv.length - 1; k++){
    const ya = lv[k], yb = lv[k + 1], ha = half(ya), hb = half(yb);
    s += "M" + f1(bx - ha) + " " + f1(ya) + "H" + f1(bx + ha) + "M" + f1(bx - ha) + " " + f1(ya) + "L" + f1(bx + hb) + " " + f1(yb) +
         "M" + f1(bx + ha) + " " + f1(ya) + "L" + f1(bx - hb) + " " + f1(yb);
  }
  c.raw('<path class="lat" d="' + s + '"/>');
  c.raw('<circle class="lamp-w" cx="' + f1(ax) + '" cy="' + f1(ay - 2) + '" r="3"/>');
  c.pts.push({ x: bx - hw0, y: by }, { x: bx + hw0, y: by }, { x: ax, y: ay - 5 });
  prism(c, i + w - .75, j + d - .75, .55, .55, 0, 11, {});
  c.lampAt = { x: ax, y: ay - 6 };
}

function kWatchtower(c, n){
  const [i, j] = n.at, [w, d] = n.size, h = n.h;
  const ci = i + w / 2, cj = j + d / 2, zs = h * .75;
  prism(c, ci - .25, cj - .25, .5, .5, 0, zs, {});
  const cab = Math.max(10, h * .25 - 7);
  walls(c, ci - .4, cj - .4, .8, .8, zs, zs + cab, null);
  faceL(c, ci - .4, cj - .4, .8, zs, rect(c.win(), .06, 3, .68, cab - 6));
  faceR(c, ci - .4, cj - .4, .8, zs, rect(c.win(), .06, 3, .68, cab - 6));
  roof(c, n, { kind: "hip", i: ci - .5, j: cj - .5, w: 1, d: 1, h: zs + cab, rh: 7 });
  const top = P(ci, cj, zs + cab + 7);
  c.raw('<circle class="lampr o" cx="' + f1(top.x) + '" cy="' + f1(top.y - 3) + '" r="2.8"/>');
  c.pts.push({ x: top.x, y: top.y - 7 });
  c.lampAt = P(ci - .38, cj + .38, zs + cab);
}

function kGate(c, n){
  const [i, j] = n.at, h = n.h, cells = c.world.surface;
  const alongI = cells.has((i - 1) + "," + j) && cells.has((i + 1) + "," + j);
  const t = .2;
  if (alongI){ // road runs along i, the gate spans it in j
    prism(c, i + .2, j + .04, .6, t, 0, h, {});
    c.poly("stripe-a o", [[i + .2, j + .24, 14], [i + .8, j + .24, 14], [i + .8, j + .24, 18], [i + .2, j + .24, 18]]);
    barrier(c, [i + .5, j + .24, 0], [i + .5, j + .64, 0]);
    prism(c, i + .2, j + .76, .6, t, 0, h, {});
    beam(c, [i + .2, j + .04], [i + .8, j + .96], h, "j");
  } else {
    prism(c, i + .04, j + .2, t, .6, 0, h, {});
    barrier(c, [i + .24, j + .5, 0], [i + .64, j + .5, 0]);
    prism(c, i + .76, j + .2, t, .6, 0, h, {});
    beam(c, [i + .04, j + .2], [i + .96, j + .8], h, "i");
  }
  c.lampAt = P(i + .5, j + .5, h + 10);
}
/* the striped arm hangs from the first post and reaches half way across */
function barrier(c, a, b){
  const N = 6;
  for (let k = 0; k < N; k++){
    const t0 = k / N, t1 = (k + 1) / N;
    const p0 = [a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0], p1 = [a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1];
    c.poly(k % 2 ? "stripe-b" : "stripe-a", [[p0[0], p0[1], 11], [p1[0], p1[1], 11], [p1[0], p1[1], 16], [p0[0], p0[1], 16]]);
  }
}
function beam(c, a, b, h, axis){
  const z0 = h - 9, z1 = h;
  if (axis === "j") {
    const i0 = a[0], i1 = b[0], jj = [a[1], b[1]];
    c.poly("fl o", [[i0, jj[1], z0], [i1, jj[1], z0], [i1, jj[1], z1], [i0, jj[1], z1]]);
    c.poly("rt o", [[i0, jj[0], z1], [i1, jj[0], z1], [i1, jj[1], z1], [i0, jj[1], z1]]);
    c.poly("fr o", [[i1, jj[1], z0], [i1, jj[0], z0], [i1, jj[0], z1], [i1, jj[1], z1]]);
  } else {
    const j0 = a[1], j1 = b[1], ii = [a[0], b[0]];
    c.poly("fl o", [[ii[0], j1, z0], [ii[1], j1, z0], [ii[1], j1, z1], [ii[0], j1, z1]]);
    c.poly("rt o", [[ii[0], j0, z1], [ii[1], j0, z1], [ii[1], j1, z1], [ii[0], j1, z1]]);
    c.poly("fr o", [[ii[1], j1, z0], [ii[1], j0, z0], [ii[1], j0, z1], [ii[1], j1, z1]]);
  }
}

function kVault(c, n){
  const [i, j] = n.at, [w, d] = n.size, h = n.h;
  prism(c, i, j, w, d, 0, h, {});
  const uc = Math.min(w, 4) / 2 - .25 + (w > 4 ? 0 : 0);
  const R = Math.min(11, h * .36), rx = R / LU, v = h / 2 + 1;
  const cu = w / 2;
  let s = '<ellipse class="vdoor-o o" cx="' + f3(cu) + '" cy="' + f3(v) + '" rx="' + f3(rx) + '" ry="' + f1(R) + '"/>' +
          '<ellipse class="vdoor-i o" cx="' + f3(cu) + '" cy="' + f3(v) + '" rx="' + f3(rx * .62) + '" ry="' + f1(R * .62) + '"/>';
  let d2 = "";
  for (let k = 0; k < 3; k++){
    const a = Math.PI * k / 3;
    d2 += "M" + f3(cu - rx * .62 * Math.cos(a)) + " " + f1(v - R * .62 * Math.sin(a)) + "L" + f3(cu + rx * .62 * Math.cos(a)) + " " + f1(v + R * .62 * Math.sin(a));
  }
  s += seg("ln-s", d2) + '<ellipse class="vdoor-h o" cx="' + f3(cu) + '" cy="' + f3(v) + '" rx="' + f3(rx * .16) + '" ry="' + f1(R * .16) + '"/>';
  void uc;
  faceL(c, i, j, d, 0, s);
  let hatch = "";
  for (let t = .25; t < w; t += .25){
    const a = P(i + t, j + .06, h), b = P(i + t, j + d - .06, h);
    hatch += "M" + f1(a.x) + " " + f1(a.y) + "L" + f1(b.x) + " " + f1(b.y);
  }
  c.poly("rt o", [[i, j, h], [i + w, j, h], [i + w, j + d, h], [i, j + d, h]]);
  c.raw('<path class="ln" d="' + hatch + '"/>');
  c.lampAt = P(i + w * .9, j + d * .15, h);
}

function kBridge(c, n){
  const [i, j] = n.at, [w, d] = n.size;
  const i0 = i, i1 = i + w, j0 = j, j1 = j + d, zB = DECK - 5, TW = 46;
  const t0 = i0 + 1.3, t1 = i1 - 1.3, zt = DECK + TW;
  const inset = .1;
  const plane = jj => {
    // cable: side span up, sagging main span, side span down
    const pts = [[i0, DECK + 5], [t0, zt]];
    for (let k = 1; k < 12; k++){
      const t = k / 12, u = t0 + (t1 - t0) * t;
      pts.push([u, zt - (zt - (DECK + 13)) * (1 - Math.pow(2 * t - 1, 2))]);
    }
    pts.push([t1, zt], [i1, DECK + 5]);
    const cz = u => {
      if (u <= t0) return DECK + 5 + (zt - DECK - 5) * (u - i0) / (t0 - i0);
      if (u >= t1) return zt - (zt - DECK - 5) * (u - t1) / (i1 - t1);
      const t = (u - t0) / (t1 - t0);
      return zt - (zt - (DECK + 13)) * (1 - Math.pow(2 * t - 1, 2));
    };
    let hang = "";
    for (let u = i0 + .5; u < i1 - .01; u += .5){
      const a = P(u, jj, DECK), b = P(u, jj, cz(u));
      hang += "M" + f1(a.x) + " " + f1(a.y) + "L" + f1(b.x) + " " + f1(b.y);
    }
    const cab = pts.map(q => c.T(q[0], jj, q[1])).join("L");
    const post = u => { const a = P(u, jj, DECK - 2), b = P(u, jj, zt); c.pts.push(b); return "M" + f1(a.x) + " " + f1(a.y) + "L" + f1(b.x) + " " + f1(b.y); };
    c.raw('<path class="hang" d="' + hang + '"/><path class="post" d="' + post(t0) + post(t1) + '"/><path class="cab" d="M' + cab + '"/>');
  };
  plane(j0 + inset);
  for (const u of [t0, t1])
    prism(c, u - .15, j0 + .15, .3, d - .3, SEA, zB, { l: "pier-l o", r: "pier-r o", top: false });
  c.poly("deck-l o", [[i0, j1, DECK], [i1, j1, DECK], [i1, j1, zB], [i0, j1, zB]]);
  c.poly("deck-r o", [[i1, j1, DECK], [i1, j0, DECK], [i1, j0, zB], [i1, j1, zB]]);
  c.poly("deck o", [[i0, j0, DECK], [i1, j0, DECK], [i1, j1, DECK], [i0, j1, DECK]]);
  const ka = P(i0, j0 + .08, DECK), kb = P(i1, j0 + .08, DECK), kc = P(i0, j1 - .08, DECK), kd = P(i1, j1 - .08, DECK);
  c.raw('<path class="kerb" d="M' + f1(ka.x) + " " + f1(ka.y) + "L" + f1(kb.x) + " " + f1(kb.y) + "M" + f1(kc.x) + " " + f1(kc.y) + "L" + f1(kd.x) + " " + f1(kd.y) + '"/>');
  const cross = (u, jj0, jj1, z) => { const a = P(u, jj0, z), b = P(u, jj1, z); return "M" + f1(a.x) + " " + f1(a.y) + "L" + f1(b.x) + " " + f1(b.y); };
  plane(j1 - inset);
  c.raw('<path class="post" d="' + cross(t0, j0 + inset, j1 - inset, zt - 3) + cross(t1, j0 + inset, j1 - inset, zt - 3) +
        cross(t0, j0 + inset, j1 - inset, zt - 24) + cross(t1, j0 + inset, j1 - inset, zt - 24) + '"/>');
  c.lampAt = P(t1, j1 - inset, zt);
}

const KIT = {
  block: kBlock, tower: kTower, profile: kProfile, candles: kCandles, terrace: kTerrace,
  cluster: kCluster, rotunda: kRotunda, silos: kSilos, lighthouse: kLighthouse,
  lattice: kLattice, watchtower: kWatchtower, gate: kGate, vault: kVault, bridge: kBridge,
};

function hull(pts){
  const p = pts.map(q => [q.x, q.y]).sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const cross = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lo = [], up = [];
  for (const q of p){ while (lo.length >= 2 && cross(lo[lo.length - 2], lo[lo.length - 1], q) <= 0) lo.pop(); lo.push(q); }
  for (let k = p.length - 1; k >= 0; k--){ const q = p[k]; while (up.length >= 2 && cross(up[up.length - 2], up[up.length - 1], q) <= 0) up.pop(); up.push(q); }
  up.pop(); lo.pop();
  return lo.concat(up);
}

function lamp(c, cls){
  if (!c.lampAt) return;
  lampSpec(c, c.lampAt.x, c.lampAt.y, cls);
}

/* One node to one <g class="node">. The element carries its geometry in _geo. */
function building(node, world){
  const c = new Ctx(node, world);
  const w = worst(node), [i, j] = node.at, [sw, sd] = node.size;
  KIT[node.form.type](c, node);
  if (w === "warn") lamp(c, "lamp-w");
  else if (w === "dark") lamp(c, "lamp-b");

  const xs = c.pts.map(p => p.x), ys = c.pts.map(p => p.y);
  const bbox = { x0: Math.min(...xs), y0: Math.min(...ys), x1: Math.max(...xs), y1: Math.max(...ys) };
  const pad = .15;
  const hit = c.pts.slice();
  for (const [a, b] of [[i - pad, j - pad], [i + sw + pad, j - pad], [i + sw + pad, j + sd + pad], [i - pad, j + sd + pad]]) hit.push(P(a, b, 0));
  const hl = hull(hit);

  const g = document.createElementNS(NS, "g");
  const cls = ["node"];
  if (node.kind === "ext") cls.push("ext");
  if (w === "dark") cls.push("dead");
  g.setAttribute("class", cls.join(" "));
  g.setAttribute("data-id", node.id);
  g.setAttribute("tabindex", "-1");
  g.setAttribute("role", "button");
  g.setAttribute("aria-label", node.name + ", " + node.place);
  g.setAttribute("style", "--h:var(--h-" + node.group + ")");
  g.innerHTML = '<polygon class="hit" points="' + hl.map(p => f1(p[0]) + "," + f1(p[1])).join(" ") + '"/>' + c.s.join("");
  const cx = P(i + sw / 2, j + sd / 2, 0).x;
  g._geo = { key: i + sw + j + sd, bbox, cx, top: bbox.y0, bottom: bbox.y1, beam: c.beam || null, area: sw * sd, hull: hl };
  return g;
}

/* -- the ground --------------------------------------------------------- */

const pathOf = pts => "M" + pts.map(p => f1(p.x) + " " + f1(p.y)).join("L") + "Z";
const rectPts = (i0, j0, i1, j1, z) => [P(i0, j0, z), P(i1, j0, z), P(i1, j1, z), P(i0, j1, z)];

function defs(model){
  let s = '<pattern id="ripple" width="160" height="80" patternUnits="userSpaceOnUse"><g class="rip">';
  const r = rng(7);
  for (let k = 0; k < 11; k++){
    const x = Math.floor(r() * 150), y = Math.floor(r() * 74), l = 10 + Math.floor(r() * 16);
    s += '<path d="M' + x + " " + y + "l" + f1(l * .848) + " " + f1(l * .531) + '"/>';
  }
  s += "</g></pattern>";
  s += '<radialGradient id="spec"><stop offset="0" class="sp-a"/><stop offset="1" class="sp-b"/></radialGradient>' +
       '<radialGradient id="dglow"><stop offset="0" class="gl-a"/><stop offset="1" class="gl-b"/></radialGradient>' +
       '<radialGradient id="vglow"><stop offset="0" class="gl-a"/><stop offset="1" class="gl-b"/></radialGradient>';
  for (const d of model.districts)
    s += '<radialGradient id="dome-' + d.id + '" cx=".36" cy=".28" r=".85" style="--h:var(--h-' + d.id + ')">' +
         '<stop offset="0" class="ds-a"/><stop offset="1" class="ds-b"/></radialGradient>';
  return s;
}

function ground(world){
  const m = world.model;
  const out = {};

  out.water = '<rect class="water-tex" x="-3200" y="-1600" width="8400" height="5200" fill="url(#ripple)"/>';

  // sea lanes: a dashed route over the water, no surface
  let lanes = "";
  for (const r of m.roads) if (r.kind === "lane"){
    const [a, b, c2, d] = r.cells;
    const p0 = P(a, b + .5, SEA), p1 = P(c2 + 1, d + .5, SEA);
    lanes += '<path class="lane" d="M' + f1(p0.x) + " " + f1(p0.y) + "L" + f1(p1.x) + " " + f1(p1.y) + '"/>';
  }
  out.lanes = lanes;

  // land: a shallow ring, then slabs in depth order
  let shallow = "", slabs = "", clip = "";
  const rects = m.land.slice().sort((a, b) => (a[2] + a[3]) - (b[2] + b[3]));
  for (const [i0, j0, i1, j1] of rects){
    const I1 = i1 + 1, J1 = j1 + 1;
    shallow += '<path class="shallow" d="' + pathOf(rectPts(i0 - .35, j0 - .35, I1 + .35, J1 + .35, SEA)) + '"/>';
    slabs += '<polygon class="slab-l" points="' + [P(i0, J1, 0), P(I1, J1, 0), P(I1, J1, SEA), P(i0, J1, SEA)].map(p => f1(p.x) + "," + f1(p.y)).join(" ") + '"/>' +
             '<polygon class="slab-r" points="' + [P(I1, J1, 0), P(I1, j0, 0), P(I1, j0, SEA), P(I1, J1, SEA)].map(p => f1(p.x) + "," + f1(p.y)).join(" ") + '"/>' +
             '<polygon class="slab-top" points="' + rectPts(i0, j0, I1, J1, 0).map(p => f1(p.x) + "," + f1(p.y)).join(" ") + '"/>';
    clip += '<polygon points="' + rectPts(i0, j0, I1, J1, 0).map(p => f1(p.x) + "," + f1(p.y)).join(" ") + '"/>';
  }
  out.land = shallow + slabs;
  out.clip = clip;

  // plates: one path per district, so shared edges leave no seam
  out.plates = m.districts.map(d =>
    '<path class="plate" style="--h:var(--h-' + d.id + ')" d="' +
    d.plate.map(r => pathOf(rectPts(r[0], r[1], r[2] + 1, r[3] + 1, 0))).join("") + '"/>').join("");

  out.parks = '<path class="park" d="' + m.parks.map(r => pathOf(rectPts(r[0], r[1], r[2] + 1, r[3] + 1, 0))).join("") + '"/>';

  // roads: the surface is one path; kerbs are the tile edges that border no road
  const runs = m.roads.filter(r => r.kind === "street" || r.kind === "avenue");
  let surf = "";
  for (const r of runs) surf += pathOf(rectPts(r.cells[0], r.cells[1], r.cells[2] + 1, r.cells[3] + 1, 0));
  const isRoad = (i, j) => world.surface.has(i + "," + j);
  const tiles = [];
  for (const r of runs) for (let i = r.cells[0]; i <= r.cells[2]; i++) for (let j = r.cells[1]; j <= r.cells[3]; j++) tiles.push([i, j]);
  const ins = .07, hs = new Map(), vs = new Map();
  const add = (map, line, a) => { if (!map.has(line)) map.set(line, []); map.get(line).push(a); };
  for (const [i, j] of tiles){
    if (!isRoad(i, j - 1)) add(hs, f3(j + ins), [i, i + 1]);
    if (!isRoad(i, j + 1)) add(hs, f3(j + 1 - ins), [i, i + 1]);
    if (!isRoad(i - 1, j)) add(vs, f3(i + ins), [j, j + 1]);
    if (!isRoad(i + 1, j)) add(vs, f3(i + 1 - ins), [j, j + 1]);
  }
  const merge = ivs => {
    ivs.sort((a, b) => a[0] - b[0]);
    const o = [];
    for (const v of ivs){ const l = o[o.length - 1]; if (l && v[0] <= l[1] + 1e-6) l[1] = Math.max(l[1], v[1]); else o.push(v.slice()); }
    return o;
  };
  let kerb = "";
  for (const [line, ivs] of hs) for (const [a, b] of merge(ivs)){ const p = P(a, +line), q = P(b, +line); kerb += "M" + f1(p.x) + " " + f1(p.y) + "L" + f1(q.x) + " " + f1(q.y); }
  for (const [line, ivs] of vs) for (const [a, b] of merge(ivs)){ const p = P(+line, a), q = P(+line, b); kerb += "M" + f1(p.x) + " " + f1(p.y) + "L" + f1(q.x) + " " + f1(q.y); }
  let cl = "";
  for (const r of runs) if (r.kind === "avenue"){
    const j = r.cells[1] + .5;
    let start = null;
    const flush = end => { if (start !== null && end > start + .3){ const p = P(start, j), q = P(end, j); cl += "M" + f1(p.x) + " " + f1(p.y) + "L" + f1(q.x) + " " + f1(q.y); } start = null; };
    for (let i = r.cells[0]; i <= r.cells[2]; i++){
      const junction = isRoad(i, r.cells[1] - 1) || isRoad(i, r.cells[1] + 1);
      if (junction) flush(i); else if (start === null) start = i;
    }
    flush(r.cells[2] + 1);
  }
  out.roads = '<path class="road" d="' + surf + '"/><path class="kerb" d="' + kerb + '"/><path class="cline" d="' + cl + '"/>';

  // district names painted on the ground, running along +i
  out.lettering = m.districts.map(d => {
    const p = P(d.label.i, d.label.j, 0);
    return '<text class="gtext" style="--h:var(--h-' + d.id + ')" font-size="' + d.label.size + '" transform="matrix(' +
      HW / 32 + "," + HH / 32 + "," + (-HW / 32) + "," + HH / 32 + "," + f1(p.x) + "," + f1(p.y) + ')">' + esc(d.name.toUpperCase()) + "</text>";
  }).join("");

  // dashed plots for what stands outside this repository
  out.plots = m.nodes.filter(n => n.kind === "ext").map(n => {
    const [i, j] = n.at, [w, d] = n.size, e = .22;
    return '<polygon class="plot" points="' + rectPts(i - e, j - e, i + w + e, j + d + e, 0).map(p => f1(p.x) + "," + f1(p.y)).join(" ") + '"/>';
  }).join("");

  // one shadow polygon each, the footprint carried along +i; one path so overlaps do not stack
  let sh = "";
  for (const n of m.nodes){
    if (n.form.type === "bridge") continue;
    const [i, j] = n.at, [w, d] = n.size, ext = .35 * n.h / HW;
    sh += pathOf(rectPts(i, j, i + w + ext, j + d, 0));
  }
  out.shadows = '<path class="shade" clip-path="url(#landclip)" d="' + sh + '"/>';
  return out;
}

/* The beam a lighthouse throws at night: a wedge toward the town. */
function beamWedge(geo){
  if (!geo || !geo.beam) return "";
  const { x, y } = geo.beam, len = 520, ux = .86, uy = .51, nx = -uy, ny = ux, wd = 120;
  const ex = x + ux * len, ey = y + uy * len;
  return '<linearGradient id="beamg" gradientUnits="userSpaceOnUse" x1="' + f1(x) + '" y1="' + f1(y) + '" x2="' + f1(ex) + '" y2="' + f1(ey) + '"><stop offset="0" class="bs-a"/><stop offset="1" class="bs-b"/></linearGradient>' +
    '<polygon class="beam" points="' + [[x, y], [ex + nx * wd, ey + ny * wd], [ex - nx * wd, ey - ny * wd]].map(p => f1(p[0]) + "," + f1(p[1])).join(" ") + '"/>';
}

/* Trees: about one per park tile, jittered by a hash of the tile. */
function trees(model){
  const out = [];
  for (const [i0, j0, i1, j1] of model.parks){
    for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++){
      const r = rng(i * 31 + j * 17 + 5), roll = r();
      const count = roll < .1 ? 0 : roll > .9 ? 2 : 1;
      for (let k = 0; k < count; k++){
        const ti = i + .2 + .6 * r(), tj = j + .2 + .6 * r(), rad = 5 + 2 * r();
        const p = P(ti, tj, 0), cy = p.y - 8 - rad * .35;
        const el = document.createElementNS(NS, "g");
        el.setAttribute("class", "tree");
        el.innerHTML = '<ellipse class="tshade" cx="' + f1(p.x + 3) + '" cy="' + f1(p.y) + '" rx="' + f1(rad * .9) + '" ry="' + f1(rad * .42) + '"/>' +
          '<path class="trunk" d="M' + f1(p.x) + " " + f1(p.y) + 'v-8"/>' +
          '<circle class="crown" cx="' + f1(p.x) + '" cy="' + f1(cy) + '" r="' + f1(rad) + '"/>' +
          '<path class="crown-hl" d="M' + f1(p.x - rad * .72) + " " + f1(cy + rad * .1) + "A" + f1(rad * .75) + " " + f1(rad * .75) + " 0 0 1 " + f1(p.x - rad * .15) + " " + f1(cy - rad * .72) + '"/>';
        el._geo = { key: ti + tj, bbox: { x0: p.x - rad, y0: cy - rad, x1: p.x + rad, y1: p.y } };
        out.push(el);
      }
    }
  }
  return out;
}

/* The drawn bounds of the town: the land slabs, the buildings, and both together. */
function bounds(model, built){
  const box = () => ({ x0: 1e9, y0: 1e9, x1: -1e9, y1: -1e9 });
  const land = box(), bld = box(), all = box();
  const eat = (b, p) => { b.x0 = Math.min(b.x0, p.x); b.x1 = Math.max(b.x1, p.x); b.y0 = Math.min(b.y0, p.y); b.y1 = Math.max(b.y1, p.y); };
  for (const [i0, j0, i1, j1] of model.land)
    for (const p of rectPts(i0, j0, i1 + 1, j1 + 1, 0).concat(rectPts(i0, j0, i1 + 1, j1 + 1, SEA))) eat(land, p);
  for (const g of built){ eat(bld, { x: g.bbox.x0, y: g.bbox.y0 }); eat(bld, { x: g.bbox.x1, y: g.bbox.y1 }); }
  for (const b of [land, bld]){ eat(all, { x: b.x0, y: b.y0 }); eat(all, { x: b.x1, y: b.y1 }); }
  return { land, bld, all };
}

/* -- routes ------------------------------------------------------------- */

const zOfKind = kind => kind === "lane" ? SEA : kind === "bridge" ? DECK : 0;
const scr = (i, j, z) => ({ x: (i - j) * HW, y: (i + j) * HH - z });

/* Breadth-first shortest paths over the road cells, door to door. A route is a
   polyline of {i,j,z} through tile centres, with a half-tile stub at each end that
   reaches toward the building so a route starts and ends at its wall. */
function router(world){
  const { cells, doors, model } = world;
  const byId = new Map(model.nodes.map(n => [n.id, n]));
  const memo = new Map();

  function cellPath(a, b){
    const k0 = a.join(","), k1 = b.join(",");
    if (!cells.has(k0) || !cells.has(k1)) return null;
    const prev = new Map([[k0, null]]), q = [k0];
    for (let h = 0; h < q.length && !prev.has(k1); h++){
      const [i, j] = q[h].split(",").map(Number);
      for (const [di, dj] of [[1, 0], [0, 1], [-1, 0], [0, -1]]){
        const n = (i + di) + "," + (j + dj);
        if (cells.has(n) && !prev.has(n)){ prev.set(n, q[h]); q.push(n); }
      }
    }
    if (!prev.has(k1)) return null;
    const out = [];
    for (let k = k1; k !== null; k = prev.get(k)) out.push(k.split(",").map(Number));
    return out.reverse();
  }

  function stub(node, door){
    const [i0, j0] = node.at, [w, d] = node.size;
    const ci = door[0] + .5, cj = door[1] + .5;
    const di = Math.min(Math.max(ci, i0), i0 + w) - ci, dj = Math.min(Math.max(cj, j0), j0 + d) - cj;
    if (!di && !dj) return null;
    return Math.abs(di) >= Math.abs(dj) ? { i: ci + Math.sign(di) * .5, j: cj } : { i: ci, j: cj + Math.sign(dj) * .5 };
  }

  function build(aId, bId){
    const a = byId.get(aId), b = byId.get(bId);
    const path = cellPath(doors.get(aId), doors.get(bId));
    if (!path) return null;
    const pts = [];
    const push = (i, j, z) => pts.push({ i, j, z });
    const sa = stub(a, doors.get(aId));
    if (sa) push(sa.i, sa.j, zOfKind(cells.get(path[0].join(","))));
    path.forEach((c, k) => {
      const z = zOfKind(cells.get(c.join(",")));
      if (k > 0){
        const pc = path[k - 1], pz = zOfKind(cells.get(pc.join(",")));
        if (pz !== z){ const mi = (pc[0] + c[0]) / 2 + .5, mj = (pc[1] + c[1]) / 2 + .5; push(mi, mj, pz); push(mi, mj, z); }
      }
      push(c[0] + .5, c[1] + .5, z);
    });
    const sb = stub(b, doors.get(bId));
    if (sb) push(sb.i, sb.j, zOfKind(cells.get(path[path.length - 1].join(","))));

    const cum = [0], xy = pts.map(p => scr(p.i, p.j, p.z));
    for (let k = 1; k < pts.length; k++) cum.push(cum[k - 1] + Math.hypot(xy[k].x - xy[k - 1].x, xy[k].y - xy[k - 1].y));
    let ang = 0;
    for (let k = pts.length - 1; k > 0; k--){
      const dx = xy[k].x - xy[k - 1].x, dy = xy[k].y - xy[k - 1].y;
      if (Math.hypot(dx, dy) > 1 && (pts[k].i !== pts[k - 1].i || pts[k].j !== pts[k - 1].j)){ ang = Math.atan2(dy, dx); break; }
    }
    const last = xy[xy.length - 1];
    return { a: aId, b: bId, pts, xy, cum, len: cum[cum.length - 1], ang, end: last,
             d: "M" + xy.map(p => f1(p.x) + " " + f1(p.y)).join("L") };
  }

  function between(aId, bId){
    const key = doors.get(aId).join(",") + ">" + doors.get(bId).join(",") + "|" + aId + ">" + bId;
    if (!memo.has(key)) memo.set(key, build(aId, bId));
    return memo.get(key);
  }

  /* The place a traveller is after `dist` px along the route, and which way it faces. */
  function at(route, dist){
    const { pts, cum } = route;
    const t = Math.min(Math.max(dist, 0), route.len);
    let lo = 0, hi = cum.length - 1;
    while (hi - lo > 1){ const m = (lo + hi) >> 1; if (cum[m] <= t) lo = m; else hi = m; }
    const span = cum[hi] - cum[lo] || 1, f = Math.min(1, (t - cum[lo]) / span);
    const p = pts[lo], q = pts[hi];
    // the heading comes from the nearest segment that moves along the ground
    let ax = "i", sg = 1;
    const heading = k => {
      const di = pts[k].i - pts[k - 1].i, dj = pts[k].j - pts[k - 1].j;
      if (!di && !dj) return false;
      ax = Math.abs(di) >= Math.abs(dj) ? "i" : "j"; sg = Math.sign(ax === "i" ? di : dj);
      return true;
    };
    let found = false;
    for (let k = Math.max(hi, 1); k < pts.length && !found; k++) found = heading(k);
    for (let k = Math.max(hi, 1) - 1; k >= 1 && !found; k--) found = heading(k);
    return { i: p.i + (q.i - p.i) * f, j: p.j + (q.j - p.j) * f, z: f < .5 ? p.z : q.z, ax, sg };
  }

  return { between, at, edge: e => between(e.a, e.b) };
}

/* -- vehicles ----------------------------------------------------------- */

const vcache = new Map();
const off = (di, dj, dz) => ({ x: (di - dj) * HW, y: (di + dj) * HH - dz });
const pl = (cls, a) => '<polygon class="' + cls + '" points="' + a.map(q => { const p = off(q[0], q[1], q[2] || 0); return f1(p.x) + "," + f1(p.y); }).join(" ") + '"/>';

/* A tile-space box centred on the origin: i0..i1 by j0..j1, z0..z1. */
function vbox(i0, i1, j0, j1, z0, z1, cab){
  return pl("vl" + (cab ? " vcab" : ""), [[i0, j1, z0], [i1, j1, z0], [i1, j1, z1], [i0, j1, z1]]) +
         pl("vr" + (cab ? " vcab" : ""), [[i1, j1, z0], [i1, j0, z0], [i1, j0, z1], [i1, j1, z1]]) +
         pl("vt" + (cab ? " vcab" : ""), [[i0, j0, z1], [i1, j0, z1], [i1, j1, z1], [i0, j1, z1]]);
}

/* The inside of a vehicle element: a small van on the ground, or a boat on the water. */
function vehicleMarkup(axis, sign, boat){
  const key = axis + sign + (boat ? "b" : "v");
  if (vcache.has(key)) return vcache.get(key);
  const L = .38, W = .2, cab = .1, hz = 5;
  const at = (a, c) => axis === "i" ? [a, c] : [c, a];     // (along, across) to (i, j)
  let s = "";
  const f = off(...at(sign * (L / 2 + .24), 0), 0);
  s += '<ellipse class="vglow" cx="' + f1(f.x) + '" cy="' + f1(f.y) + '" rx="15" ry="9"/>';
  if (boat){
    const hull = [[.3, 0], [.14, .1], [-.2, .1], [-.2, -.1], [.14, -.1]].map(q => at(sign * q[0], q[1]));
    const deck = [[.22, 0], [.1, .055], [-.14, .055], [-.14, -.055], [.1, -.055]].map(q => at(sign * q[0], q[1]));
    s += pl("bhull", hull) + pl("bdeck", deck);
    const w1 = at(-sign * .26, .07), w2 = at(-sign * .26, -.07), w3 = at(-sign * .4, .07), w4 = at(-sign * .4, -.07);
    const a = off(w1[0], w1[1], 0), b = off(w3[0], w3[1], 0), c2 = off(w2[0], w2[1], 0), d2 = off(w4[0], w4[1], 0);
    s += '<path class="wake" d="M' + f1(a.x) + " " + f1(a.y) + "L" + f1(b.x) + " " + f1(b.y) + "M" + f1(c2.x) + " " + f1(c2.y) + "L" + f1(d2.x) + " " + f1(d2.y) + '"/>';
  } else {
    s += '<ellipse class="vsh" cx="2" cy="1.5" rx="8" ry="3.2"/>';
    const bodyA = sign > 0 ? [-L / 2, L / 2 - cab] : [-L / 2 + cab, L / 2];
    const cabA = sign > 0 ? [L / 2 - cab, L / 2] : [-L / 2, -L / 2 + cab];
    const body = () => { const p = at(bodyA[0], -W / 2), q = at(bodyA[1], W / 2); return vbox(Math.min(p[0], q[0]), Math.max(p[0], q[0]), Math.min(p[1], q[1]), Math.max(p[1], q[1]), 0, hz, false); };
    const cb = () => { const p = at(cabA[0], -W / 2), q = at(cabA[1], W / 2); return vbox(Math.min(p[0], q[0]), Math.max(p[0], q[0]), Math.min(p[1], q[1]), Math.max(p[1], q[1]), 0, 3.4, true); };
    s += sign > 0 ? body() + cb() : cb() + body();
  }
  vcache.set(key, s);
  return s;
}

/* The ground ring under a building: its footprint grown by e tiles. */
function haloPoints(node, e){
  const [i, j] = node.at, [w, d] = node.size, z = node.form.type === "bridge" ? DECK : 0;
  return [[i - e, j - e], [i + w + e, j - e], [i + w + e, j + d + e], [i - e, j + d + e]]
    .map(q => { const p = P(q[0], q[1], z); return f1(p.x) + "," + f1(p.y); }).join(" ");
}

/* -- step inside: an exploded cutaway ----------------------------------- */

/* One floor slab per step, stacked with air between, the roof lifted off above.
   Local tile coordinates: the footprint corner is (0,0). */
function cutaway(node){
  const [w, d] = node.size, steps = node.inside || [], N = steps.length;
  const T = 10, AIR = 44, STEP = T + AIR, LID = 6;
  const c = new Ctx(node, null);
  const top = N * STEP + LID;
  let s = "";
  const mid = P(w / 2, d / 2, 0);
  const guide = (i, j) => { const a = P(i, j, 0), b = P(i, j, N * STEP); return "M" + f1(a.x) + " " + f1(a.y) + "L" + f1(b.x) + " " + f1(b.y); };
  s += '<path class="guide" d="' + guide(0, d) + guide(w, d) + guide(w, 0) + '"/>';
  const lift = { x: mid.x, y0: mid.y + 16, y1: mid.y - top - 22 };
  s += '<path class="lift" d="M' + f1(lift.x) + " " + f1(lift.y0) + "V" + f1(lift.y1) + '"/>';
  const floors = [];
  for (let k = 0; k < N; k++){
    const z0 = k * STEP;
    c.s = [];
    prism(c, 0, 0, w, d, z0, z0 + T, { l: "fl o", r: "fr o", t: "rt o" });
    const q = P(w / 2, d / 2, z0 + T);
    c.raw('<polygon class="slot" points="' + [[.12, .12], [w - .12, .12], [w - .12, d - .12], [.12, d - .12]].map(v => { const p = P(v[0], v[1], z0 + T); return f1(p.x) + "," + f1(p.y); }).join(" ") + '"/>');
    c.raw('<circle class="pin" cx="' + f1(q.x) + '" cy="' + f1(q.y) + '" r="2.6"/>');
    s += '<g class="slab" data-k="' + k + '">' + c.s.join("") + "</g>";
    const r = P(w, 0, z0 + T / 2);
    floors.push({ x: r.x, y: r.y, z: z0 + T + 5 });
  }
  c.s = [];
  prism(c, -.06, -.06, w + .12, d + .12, N * STEP, N * STEP + LID, { l: "fl o", r: "fr o", t: "rt o" });
  c.raw('<polygon class="parapet" points="' + [[.1, .1], [w - .1, .1], [w - .1, d - .1], [.1, d - .1]].map(v => { const p = P(v[0], v[1], N * STEP + LID); return f1(p.x) + "," + f1(p.y); }).join(" ") + '"/>');
  s += '<g class="lid">' + c.s.join("") + "</g>";
  s += '<g class="packet"><circle class="pk-glow" r="11"/><circle class="pk" r="4.2"/></g>';
  // the drawn extent, for the camera
  const xs = [P(0, d, 0).x, P(w, 0, 0).x], ys = [P(0, 0, top).y, P(w, d, 0).y];
  return { svg: s, floors, lift, mid, bbox: { x0: Math.min(...xs) - 6, x1: Math.max(...xs) + 6, y0: Math.min(...ys, lift.y1) - 8, y1: Math.max(...ys) + 8 } };
}

return { HW, HH, SEA, DECK, P, hash, rng, esc, worst, validate, prepare, defs, ground, beamWedge, building, trees, bounds, hull,
         router, vehicleMarkup, haloPoints, cutaway };
})();
