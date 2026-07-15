#!/usr/bin/env node
// check-no-legacy-client.mjs — HARD residual gate for the P11 legacy-client retirement.
//
// Fails (exit 1) if any legacy `client/` reference survives in an operational or code
// file. Replaces the earlier single `rg "client/"` grep with a script that ALSO catches
// `client\` (backslash), `./client`, `.\client`, and `cd client`, case-insensitively.
//
// Scans BOTH tracked (`git ls-files`) and untracked-but-not-ignored
// (`git ls-files --others --exclude-standard`) text files. Prunes `.git`, `node_modules`,
// binaries, and `dist*` build output. Descriptive/historical surfaces are excluded exactly
// like `docs/` (see isExcludedPath): the sprint plan/spec docs, the session bootstraps,
// `AGENTS.md`, and the `tasks/` and `tests/` trees legitimately cite `client/src` paths as
// history. `git show <sha>:client/...` history references are allowed on any line.
//
// IO/parse errors are treated as FAILURES (a file the gate cannot read is not "clean").
// Exit 1 on any hit or failure; exit 0 only when the operational surface is clean.

import { execFileSync } from 'node:child_process';
import { readFileSync, statSync } from 'node:fs';
import path from 'node:path';

const REPO_ROOT = execFileSync('git', ['rev-parse', '--show-toplevel'], {
  encoding: 'utf8',
}).trim();

// The five legacy patterns, case-insensitive:
//   client/   client\   ./client   .\client   cd client
const HIT = /client[/\\]|\.[/\\]client|cd\s+client/i;

// `git show <sha>:client/...` history references are allowed (they point at deleted history).
const GIT_HISTORY_REF = /git\s+show\b[^\n]*:client\//i;

// Directory / build-output prunes: .git, node_modules, dist, dist.next, dist.rollback, …
const PRUNE_DIR = /(^|\/)(\.git|node_modules|dist[^/]*)(\/|$)/;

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

  if (buf.includes(0)) continue; // NUL byte → binary, not a text file

  let text;
  try {
    text = buf.toString('utf8');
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
