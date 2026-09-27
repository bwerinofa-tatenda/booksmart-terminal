// Moves one layer of the Tower kit and rewrites every import specifier that points at a
// moved file (tasks/tower-plan.md, P0). Files are rewritten byte for byte apart from the
// text inside the rewritten specifiers, so line endings and encoding don't change.
//
// Run from the repo root:
//   node tasks/tower-plan/kit-move.mjs L0             apply layer L0 (git mv plus the rewrites)
//   node tasks/tower-plan/kit-move.mjs L0 --dry-run   print what L0 would do, write nothing
//   node tasks/tower-plan/kit-move.mjs verify         resolve every specifier, report problems
//   node tasks/tower-plan/kit-move.mjs docs frontend/DESIGN.md   repoint the paths a document cites
// --repo <path> points it at another checkout; the default is the repo that holds this file.
//
// Every run ends with one line starting KIT-MOVE or VERIFY. No such line means the run died.

import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, join, posix, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const repoAt = args.indexOf('--repo');
const REPO = repoAt >= 0 ? resolve(args[repoAt + 1]) : resolve(HERE, '..', '..');
const FE = join(REPO, 'frontend');
const DRY = args.includes('--dry-run');
const MODE = args.find((a, i) => !a.startsWith('--') && (repoAt < 0 || i !== repoAt + 1));

const ts = createRequire(join(FE, 'package.json'))('typescript');
const manifest = JSON.parse(readFileSync(join(HERE, 'kit-manifest.json'), 'utf8'));

const KIT = 'packages/kit/src';
const KIT_ALIAS = '@booksmart/kit';
const ROOTS = ['src', KIT, 'apps'];
const SKIP_DIRS = new Set(['node_modules', 'dist', 'dist.next', 'dist.rollback']);
const VI_FNS = new Set(['mock', 'doMock', 'unmock', 'doUnmock', 'importActual', 'importMock']);
const EXTS = ['.ts', '.tsx', '.d.ts', '.css', '.json'];

const abs = (rel) => join(FE, ...rel.split('/'));
const isFile = (rel) => existsSync(abs(rel)) && statSync(abs(rel)).isFile();
const inKit = (p) => p.startsWith(`${KIT}/`);
const inApps = (p) => p.startsWith('apps/');
const inTerminal = (p) => p.startsWith('src/');

function die(msg) {
  console.log(`KIT-MOVE FAILED: ${msg}`);
  process.exit(1);
}

function walk(rel, out) {
  if (!existsSync(abs(rel))) return out;
  for (const e of readdirSync(abs(rel), { withFileTypes: true })) {
    const child = `${rel}/${e.name}`;
    if (e.isDirectory()) {
      if (!SKIP_DIRS.has(e.name)) walk(child, out);
    } else if (/\.(ts|tsx)$/.test(e.name)) {
      out.push(child);
    }
  }
  return out;
}

/** Resolves a relative or kit-alias specifier against the tree as it is on disk now. */
function resolveSpec(importer, spec) {
  let base;
  if (spec.startsWith('./') || spec.startsWith('../')) {
    base = posix.normalize(posix.join(posix.dirname(importer), spec));
  } else if (spec.startsWith(`${KIT_ALIAS}/`)) {
    base = `${KIT}/${spec.slice(KIT_ALIAS.length + 1)}`;
  } else {
    return null; // a package, left alone
  }
  if (isFile(base)) return { target: base, drop: '' };
  for (const e of EXTS) if (isFile(base + e)) return { target: base + e, drop: e };
  for (const e of ['/index.ts', '/index.tsx']) if (isFile(base + e)) return { target: base + e, drop: e };
  return { target: null, base };
}

/** Every specifier literal in one file, with its position inside the quotes. */
function specifiers(rel, text) {
  const kind = rel.endsWith('.tsx') ? ts.ScriptKind.TSX : ts.ScriptKind.TS;
  const sf = ts.createSourceFile(rel, text, ts.ScriptTarget.Latest, true, kind);
  const found = [];
  const add = (lit) => {
    const start = lit.getStart(sf) + 1;
    const end = lit.getEnd() - 1;
    if (text.slice(start, end) !== lit.text) die(`${rel}: specifier ${lit.getText(sf)} carries an escape`);
    found.push({ spec: lit.text, start, end });
  };
  const visit = (node) => {
    if ((ts.isImportDeclaration(node) || ts.isExportDeclaration(node)) && node.moduleSpecifier
        && ts.isStringLiteral(node.moduleSpecifier)) {
      add(node.moduleSpecifier);
    } else if (ts.isCallExpression(node)) {
      const [first] = node.arguments;
      const callee = node.expression;
      if (first && ts.isStringLiteralLike(first)) {
        if (callee.kind === ts.SyntaxKind.ImportKeyword) add(first);
        else if (ts.isPropertyAccessExpression(callee) && ts.isIdentifier(callee.expression)
                 && callee.expression.text === 'vi' && VI_FNS.has(callee.name.text)) add(first);
      }
    } else if (ts.isImportTypeNode(node) && ts.isLiteralTypeNode(node.argument)
               && ts.isStringLiteral(node.argument.literal)) {
      add(node.argument.literal);
    } else if (ts.isNewExpression(node) && ts.isIdentifier(node.expression) && node.expression.text === 'URL'
               && node.arguments?.length === 2 && ts.isStringLiteralLike(node.arguments[0])
               && node.arguments[1].getText(sf) === 'import.meta.url') {
      add(node.arguments[0]);
    }
    ts.forEachChild(node, visit);
  };
  visit(sf);
  return found;
}

function readText(rel) {
  const bytes = readFileSync(abs(rel));
  const text = bytes.toString('utf8');
  if (!Buffer.from(text, 'utf8').equals(bytes)) die(`${rel} is not clean UTF-8; not touching it`);
  return text;
}

/** The specifier an importer at `from` should use for `target`, keeping the old form. */
function specFor(from, target, drop) {
  const body = drop ? (drop.startsWith('/index') ? target.slice(0, -drop.length) : target.slice(0, -drop.length)) : target;
  const importerInKit = inKit(from);
  if (inKit(body) && !importerInKit) return `${KIT_ALIAS}/${body.slice(KIT.length + 1)}`;
  if (importerInKit && !inKit(body)) return null; // the kit may not import an app
  let r = posix.relative(posix.dirname(from), body);
  if (!r.startsWith('.')) r = `./${r}`;
  return r;
}

function boundaryProblem(from, target) {
  if (inKit(from) && !inKit(target)) return 'kit imports an app';
  if (inTerminal(from) && inApps(target)) return 'terminal imports Tower';
  if (inApps(from) && inTerminal(target)) return 'Tower imports the terminal';
  return null;
}

function verify() {
  const files = ROOTS.flatMap((r) => walk(r, []));
  let count = 0;
  const problems = [];
  for (const rel of files) {
    for (const s of specifiers(rel, readText(rel))) {
      const r = resolveSpec(rel, s.spec);
      if (!r) continue;
      count += 1;
      if (!r.target) problems.push(`UNRESOLVED ${rel}: '${s.spec}'`);
      else {
        const b = boundaryProblem(rel, r.target);
        if (b) problems.push(`BOUNDARY ${rel}: '${s.spec}' (${b})`);
        if (inTerminal(rel) && inKit(r.target) && !s.spec.startsWith(`${KIT_ALIAS}/`)) {
          problems.push(`BOUNDARY ${rel}: '${s.spec}' (terminal reaches the kit by a relative path)`);
        }
      }
    }
  }
  for (const p of problems) console.log(p);
  const unresolved = problems.filter((p) => p.startsWith('UNRESOLVED')).length;
  console.log(`VERIFY files=${files.length} specifiers=${count} unresolved=${unresolved} boundary=${problems.length - unresolved}`);
  return problems.length === 0;
}

function applyLayer(layer) {
  const order = manifest.layers;
  const idx = order.indexOf(layer);
  if (idx < 0) die(`unknown layer ${layer}; expected one of ${order.join(', ')}`);
  for (const m of manifest.moves) {
    const li = order.indexOf(m.layer);
    if (li < idx && (!isFile(m.to) || isFile(m.from))) die(`${m.layer} is not applied yet (${m.from})`);
    if (li === idx && (!isFile(m.from) || existsSync(abs(m.to)))) die(`${m.from} -> ${m.to}: source missing or target exists`);
    if (li > idx && !isFile(m.from)) die(`${m.from} (layer ${m.layer}) is missing`);
  }
  const moving = new Map(manifest.moves.filter((m) => m.layer === layer).map((m) => [m.from, m.to]));
  const now = (p) => moving.get(p) ?? p;

  const edits = new Map(); // current path -> { text, list }
  let rewritten = 0;
  for (const rel of ROOTS.flatMap((r) => walk(r, []))) {
    const text = readText(rel);
    const list = [];
    for (const s of specifiers(rel, text)) {
      const r = resolveSpec(rel, s.spec);
      if (!r) continue;
      if (!r.target) die(`${rel}: '${s.spec}' doesn't resolve before the move`);
      if (!moving.has(rel) && !moving.has(r.target)) continue;
      const next = specFor(now(rel), now(r.target), r.drop);
      if (next === null) die(`${rel}: '${s.spec}' would make the kit import ${now(r.target)}`);
      if (next !== s.spec) list.push({ ...s, next });
    }
    if (list.length) edits.set(rel, { text, list });
    rewritten += list.length;
  }

  if (DRY) {
    for (const [from, to] of moving) console.log(`MOVE ${from} -> ${to}`);
    for (const [rel, { list }] of edits) for (const e of list) console.log(`EDIT ${rel}: '${e.spec}' -> '${e.next}'`);
    console.log(`KIT-MOVE ${layer} DRY-RUN moved=${moving.size} files-edited=${edits.size} specifiers=${rewritten}`);
    return true;
  }

  for (const [from, to] of moving) {
    mkdirSync(dirname(abs(to)), { recursive: true });
    execFileSync('git', ['mv', '--', from, to], { cwd: FE, stdio: 'pipe' });
  }
  for (const [rel, { text, list }] of edits) {
    let out = text;
    for (const e of [...list].sort((a, b) => b.start - a.start)) out = out.slice(0, e.start) + e.next + out.slice(e.end);
    writeFileSync(abs(now(rel)), Buffer.from(out, 'utf8'));
  }
  if (edits.size) execFileSync('git', ['add', '--', ...[...edits.keys()].map(now)], { cwd: FE, stdio: 'pipe' });
  console.log(`KIT-MOVE ${layer} moved=${moving.size} files-edited=${edits.size} specifiers=${rewritten}`);
  return verify();
}

/** Rewrites every `frontend/<from>` path a document cites to `frontend/<to>`, for every move. */
function docs(docRel) {
  const path = join(REPO, ...docRel.split('/'));
  if (!existsSync(path)) die(`no document at ${docRel}`);
  const bytes = readFileSync(path);
  let text = bytes.toString('utf8');
  if (!Buffer.from(text, 'utf8').equals(bytes)) die(`${docRel} is not clean UTF-8; not touching it`);
  const pending = manifest.moves.filter((m) => !isFile(m.to) || isFile(m.from));
  if (pending.length) die(`${pending.length} moves are not applied yet (first: ${pending[0].from})`);
  let total = 0;
  for (const m of manifest.moves) {
    const re = new RegExp(`frontend/${m.from.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}(?![A-Za-z0-9_./-])`, 'g');
    text = text.replace(re, () => { total += 1; return `frontend/${m.to}`; });
  }
  writeFileSync(path, Buffer.from(text, 'utf8'));
  execFileSync('git', ['add', '--', docRel], { cwd: REPO, stdio: 'pipe' });
  console.log(`KIT-MOVE docs ${docRel} replaced=${total}`);
  return true;
}

if (!MODE) die('name a layer (L0 to L5), verify, or docs <file>');
const ok = MODE === 'verify' ? verify() : MODE === 'docs' ? docs(args[args.indexOf('docs') + 1] ?? '') : applyLayer(MODE);
process.exit(ok ? 0 : 1);
