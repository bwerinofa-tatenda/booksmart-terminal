#!/usr/bin/env node
// check-no-legacy-client.mjs — HARD residual gate for the P11 legacy-client retirement.
//
// Fails (exit 1) if any legacy `client/` reference survives in an operational or code
// file. Replaces the earlier single `rg "client/"` grep with a script that ALSO catches
// `client\` (backslash), `./client`, `.\client`, `cd client`, `pushd client`, and
// `--prefix client`, case-insensitively.
//
// Scans BOTH tracked (`git ls-files`) and untracked-but-not-ignored
// (`git ls-files --others --exclude-standard`) text files. Prunes `.git`, `node_modules`,
// binaries, and the exact `dist` / `dist.next` / `dist.rollback` build-output dirs.
// UTF-16 text (e.g. PowerShell 5.1 `Out-File`) is BOM-detected and decoded so those
// files are scanned rather than skipped as binary. Descriptive/historical surfaces are
// excluded exactly like `docs/` (see isExcludedPath): the sprint plan/spec docs, the
// session bootstraps, `AGENTS.md`, and the `tasks/` and `tests/` trees legitimately cite
// `client/src` paths as history. `git show <sha>:client/...` history refs are allowed.
//
// IO/parse errors are treated as FAILURES (a file the gate cannot read is not "clean").
// Exit 1 on any hit or failure; exit 0 only when the operational surface is clean.

import { execFileSync } from 'node:child_process';
import { readFileSync, statSync } from 'node:fs';
import path from 'node:path';

const REPO_ROOT = execFileSync('git', ['rev-parse', '--show-toplevel'], {
  encoding: 'utf8',
}).trim();

// The legacy patterns, case-insensitive:
//   client/   client\   ./client   .\client   cd client   pushd client   --prefix client
const HIT = /client[/\\]|\.[/\\]client|cd\s+client|pushd\s+client|--prefix\s+client/i;

// `git show <sha>:client/...` history references are allowed (they point at deleted history).
const GIT_HISTORY_REF = /git\s+show\b[^\n]*:client\//i;

// Directory / build-output prunes: .git, node_modules, and the EXACT build-output dirs
// dist, dist.next, dist.rollback (not any segment merely starting with "dist", which
// would silently skip e.g. scripts/distribute.ps1 or a district/ dir).
const PRUNE_DIR = /(^|\/)(\.git|node_modules|dist|dist\.next|dist\.rollback)(\/|$)/;

// Known-binary extensions (also caught by the NUL-byte content check below).
const BINARY_EXT = new Set([
  '.png', '.jpg', '.jpeg', '.gif', '.ico', '.webp', '.svg',
  '.woff', '.woff2', '.ttf', '.otf', '.eot',
  '.pdf', '.zip', '.gz', '.tgz', '.mp4', '.webm', '.mp3',
  '.wasm', '.node', '.map', '.lock',
]);

// Descriptive/historical files excluded from the gate (the "excluded like docs/" set).
function isExcludedPath(rel) {
  const p = rel.replace(/\\/g, '/');
  if (p.startsWith('docs/')) return true;          // spec/plan/frontend-spec — cite client/src as history
  if (p.startsWith('tasks/')) return true;          // sprint bookkeeping / historical de-gold notes
  if (p.startsWith('tests/')) return true;          // backend pytest tree — historical contract comments
  if (p === 'AGENTS.md') return true;               // dormant-surface prose
  if (p.endsWith('-session-bootstrap.md')) return true; // per-session bootstraps (git-history fallbacks)
  if (p === 'frontend/scripts/check-no-legacy-client.mjs') return true; // this gate embeds the patterns
  // The architecture atlas describes the repo, and one of its description blocks says the
  // client/ tree is retired and that a gate fails on any surviving reference — which trips the
  // gate. Same class as AGENTS.md and as this file, so it is excluded the same way: by EXACT
  // path, not by directory, so viz/verify.mjs beside it stays scanned.
  if (p === 'viz/booksmart-atlas.html') return true;
  return false;
}

function listFiles(args) {
  const out = execFileSync('git', args, {
    cwd: REPO_ROOT,
    encoding: 'utf8',
    maxBuffer: 64 * 1024 * 1024,
  });
  return out.split('\n').filter(Boolean);
}

const files = new Set([
  ...listFiles(['ls-files']),
  ...listFiles(['ls-files', '--others', '--exclude-standard']),
]);

const hits = [];
const failures = [];

for (const rel of files) {
  if (PRUNE_DIR.test(rel.replace(/\\/g, '/'))) continue;
  if (BINARY_EXT.has(path.extname(rel).toLowerCase())) continue;
  if (isExcludedPath(rel)) continue;

  const abs = path.join(REPO_ROOT, rel);

  let buf;
  try {
    buf = readFileSync(abs);
  } catch (err) {
    // A gitlink/submodule or a directory entry may appear — skip those; anything else is a real IO failure.
    try {
      if (statSync(abs).isDirectory()) continue;
    } catch {
      /* fall through to failure */
    }
    failures.push(`${rel}: unreadable (${err.code || err.message})`);
    continue;
  }

  // UTF-16 text (PowerShell 5.1 `Out-File` default) is full of NUL bytes and would be
  // skipped as "binary" by the NUL check. Detect a UTF-16 BOM first and decode with the
  // matching encoding so those files ARE scanned; apply the NUL→binary skip only to
  // files with no BOM (genuinely binary).
  let text;
  try {
    if (buf.length >= 2 && buf[0] === 0xff && buf[1] === 0xfe) {
      text = buf.toString('utf16le'); // UTF-16 LE BOM
    } else if (buf.length >= 2 && buf[0] === 0xfe && buf[1] === 0xff) {
      text = Buffer.from(buf).swap16().toString('utf16le'); // UTF-16 BE → byte-swap → LE
    } else if (buf.includes(0)) {
      continue; // NUL byte, no UTF-16 BOM → genuinely binary, not a text file
    } else {
      text = buf.toString('utf8');
    }
  } catch (err) {
    failures.push(`${rel}: decode error (${err.message})`);
    continue;
  }

  const lines = text.split(/\r?\n/);
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    if (!HIT.test(line)) continue;
    if (GIT_HISTORY_REF.test(line)) continue; // allowed git-history reference
    hits.push(`${rel}:${i + 1}: ${line.trim()}`);
  }
}

if (hits.length === 0 && failures.length === 0) {
  console.log('check-no-legacy-client: CLEAN — no residual client/ references.');
  process.exit(0);
}

if (hits.length > 0) {
  console.error(`check-no-legacy-client: FAIL — ${hits.length} residual client/ reference(s):`);
  for (const h of hits) console.error(`  ${h}`);
}
if (failures.length > 0) {
  console.error(`check-no-legacy-client: FAIL — ${failures.length} unreadable/parse failure(s):`);
  for (const f of failures) console.error(`  ${f}`);
}
process.exit(1);
