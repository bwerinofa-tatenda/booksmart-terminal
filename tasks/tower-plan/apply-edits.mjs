// Applies one step of a Tower brief (tasks/tower-plan.md, W60). Run from the repo root:
//
//   node tasks/tower-plan/apply-edits.mjs <brief.md> <step>            apply and stage the step
//   node tasks/tower-plan/apply-edits.mjs <brief.md> <step> --check    validate only, write nothing
//
// A brief names each operation in a heading, then gives its text in fenced blocks:
//
//   #### A.1 EDIT `frontend/src/x.ts`      followed by a ```find block and a ```replace block
//   #### A.2 CREATE `frontend/src/y.ts`    followed by a ```file block
//   #### A.3 MOVE `from/path` -> `to/path`
//   #### A.4 COPY `from/path` -> `to/path`
//   #### A.5 DELETE `some/path`
//
// Paths are relative to the repo root. Every find must occur exactly once in the file as it
// stands at that point in the step. Nothing is written unless every operation checks out.
// The last line is always `APPLY <step> ...` or `APPLY FAILED ...`.

import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const REPO = resolve(dirname(fileURLToPath(import.meta.url)), '..', '..');
const [briefArg, step, flag] = process.argv.slice(2);
const CHECK = flag === '--check';

function fail(msg) {
  console.log(`APPLY FAILED ${step ?? '?'}: ${msg}`);
  process.exit(1);
}

if (!briefArg || !step || (flag && !CHECK)) fail('usage: apply-edits.mjs <brief.md> <step> [--check]');
const briefPath = resolve(REPO, briefArg);
if (!existsSync(briefPath)) fail(`no brief at ${briefArg}`);

/** Operations of one step, in order, parsed from the brief. */
function parse(text) {
  const lines = text.replace(/\r\n/g, '\n').split('\n');
  const ops = [];
  const head = /^#### ([A-Za-z0-9]+)\.(\d+) (EDIT|CREATE|MOVE|COPY|DELETE) `([^`]+)`(?: -> `([^`]+)`)?\s*$/;
  let op = null;
  for (let i = 0; i < lines.length; i += 1) {
    const h = head.exec(lines[i]);
    if (h) {
      op = h[1] === step ? { id: `${h[1]}.${h[2]}`, kind: h[3], path: h[4], to: h[5], blocks: {} } : null;
      if (op) ops.push(op);
      continue;
    }
    if (/^#{1,4} /.test(lines[i])) { op = null; continue; }
    const fence = /^(`{3,})(find|replace|file)\s*$/.exec(lines[i]);
    if (fence && op) {
      const body = [];
      let j = i + 1;
      while (j < lines.length && lines[j] !== fence[1]) { body.push(lines[j]); j += 1; }
      if (j >= lines.length) fail(`${op.id}: the ${fence[2]} block never closes`);
      if (op.blocks[fence[2]] !== undefined) fail(`${op.id}: two ${fence[2]} blocks`);
      op.blocks[fence[2]] = body.join('\n');
      i = j;
    }
  }
  return ops;
}

const ops = parse(readFileSync(briefPath, 'utf8'));
if (ops.length === 0) fail(`step ${step} has no operations in ${briefArg}`);

const abs = (p) => join(REPO, ...p.split('/'));
const state = new Map(); // repo path -> { text, dirty } or null once gone
const read = (p) => {
  if (state.has(p)) return state.get(p);
  if (!existsSync(abs(p)) || !statSync(abs(p)).isFile()) return null;
  const bytes = readFileSync(abs(p));
  const text = bytes.toString('utf8');
  if (!Buffer.from(text, 'utf8').equals(bytes)) fail(`${p} is not clean UTF-8`);
  const entry = { text, dirty: false };
  state.set(p, entry);
  return entry;
};
const eolOf = (text) => ((text.match(/\r\n/g) ?? []).length * 2 > (text.match(/\n/g) ?? []).length ? '\r\n' : '\n');
const count = (hay, needle) => { let n = 0; let at = hay.indexOf(needle); while (at >= 0) { n += 1; at = hay.indexOf(needle, at + 1); } return n; };

const plan = []; // disk actions, in order
for (const op of ops) {
  if (op.kind === 'EDIT') {
    const { find, replace } = op.blocks;
    if (find === undefined || replace === undefined) fail(`${op.id}: an EDIT needs a find block and a replace block`);
    const entry = read(op.path);
    if (!entry) fail(`${op.id}: ${op.path} doesn't exist`);
    const eol = eolOf(entry.text);
    const f = find.replace(/\n/g, eol);
    const n = count(entry.text, f);
    if (n !== 1) fail(`${op.id}: the find text occurs ${n} times in ${op.path}, expected exactly 1`);
    entry.text = entry.text.replace(f, () => replace.replace(/\n/g, eol));
    entry.dirty = true;
  } else if (op.kind === 'CREATE') {
    if (op.blocks.file === undefined) fail(`${op.id}: a CREATE needs a file block`);
    if (read(op.path)) fail(`${op.id}: ${op.path} already exists`);
    state.set(op.path, { text: `${op.blocks.file}\n`, dirty: true });
  } else if (op.kind === 'MOVE' || op.kind === 'COPY') {
    if (!op.to) fail(`${op.id}: a ${op.kind} needs a target`);
    const src = read(op.path);
    if (!src) fail(`${op.id}: ${op.path} doesn't exist`);
    if (read(op.to)) fail(`${op.id}: ${op.to} already exists`);
    state.set(op.to, { text: src.text, dirty: op.kind === 'COPY' || src.dirty });
    if (op.kind === 'MOVE') { state.set(op.path, null); plan.push(['mv', op.path, op.to]); }
  } else if (op.kind === 'DELETE') {
    if (!read(op.path)) fail(`${op.id}: ${op.path} doesn't exist`);
    state.set(op.path, null);
    plan.push(['rm', op.path]);
  }
}

const written = [...state].filter(([, e]) => e && e.dirty).map(([p]) => p);
if (CHECK) {
  console.log(`APPLY ${step} CHECK ok ops=${ops.length} files-written=${written.length} (nothing written)`);
  process.exit(0);
}

const git = (args) => execFileSync('git', args, { cwd: REPO, stdio: 'pipe' });
for (const [kind, a, b] of plan) {
  if (kind === 'mv') { mkdirSync(dirname(abs(b)), { recursive: true }); git(['mv', '--', a, b]); }
  else git(['rm', '-q', '--', a]);
}
for (const p of written) {
  mkdirSync(dirname(abs(p)), { recursive: true });
  writeFileSync(abs(p), Buffer.from(state.get(p).text, 'utf8'));
}
if (written.length) git(['add', '--', ...written]);
for (const op of ops) console.log(`OP ${op.id} ${op.kind} ${op.path}${op.to ? ` -> ${op.to}` : ''}`);
console.log(`APPLY ${step} ok ops=${ops.length} files-written=${written.length} moved=${plan.filter((x) => x[0] === 'mv').length} deleted=${plan.filter((x) => x[0] === 'rm').length}`);
