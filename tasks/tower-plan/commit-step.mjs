// Commits what is staged, with the message a Tower brief gives for one step (tasks/tower-plan.md,
// W62). Run from the repo root:
//
//   node tasks/tower-plan/commit-step.mjs <brief.md> <step>
//
// The brief carries the message under a heading `#### <step> COMMIT`, in a ```message block.
// The repo's hooks run as usual; never add --no-verify. The last line is always
// `COMMIT <step> ok sha=<sha> files=<n>` or `COMMIT FAILED ...`.

import { execFileSync, spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const REPO = resolve(dirname(fileURLToPath(import.meta.url)), '..', '..');
const [briefArg, step] = process.argv.slice(2);

function fail(msg) {
  console.log(`COMMIT FAILED ${step ?? '?'}: ${msg}`);
  process.exit(1);
}

if (!briefArg || !step) fail('usage: commit-step.mjs <brief.md> <step>');
const lines = readFileSync(resolve(REPO, briefArg), 'utf8').replace(/\r\n/g, '\n').split('\n');
const at = lines.findIndex((l) => l.trim() === `#### ${step} COMMIT`);
if (at < 0) fail(`no "#### ${step} COMMIT" heading in ${briefArg}`);
const open = lines.findIndex((l, i) => i > at && /^`{3,}message\s*$/.test(l));
if (open < 0) fail(`no message block after "#### ${step} COMMIT"`);
const fence = /^(`{3,})/.exec(lines[open])[1];
const close = lines.findIndex((l, i) => i > open && l === fence);
if (close < 0) fail('the message block never closes');
const message = `${lines.slice(open + 1, close).join('\n')}\n`;

const staged = execFileSync('git', ['diff', '--cached', '--name-status'], { cwd: REPO, encoding: 'utf8' })
  .split('\n').filter(Boolean);
if (staged.length === 0) fail('nothing is staged');
for (const s of staged) console.log(`STAGED ${s}`);

const dir = mkdtempSync(join(tmpdir(), 'tower-commit-'));
const file = join(dir, 'message.txt');
writeFileSync(file, message, 'utf8');
const r = spawnSync('git', ['commit', '-F', file], { cwd: REPO, stdio: 'inherit' });
rmSync(dir, { recursive: true, force: true });
if (r.status !== 0) fail(`git commit exited ${r.status}; read the hook output above, fix nothing, report it`);
const sha = execFileSync('git', ['rev-parse', '--short', 'HEAD'], { cwd: REPO, encoding: 'utf8' }).trim();
console.log(`COMMIT ${step} ok sha=${sha} files=${staged.length}`);
