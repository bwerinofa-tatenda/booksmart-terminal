// The one way a Tower brief runs a check (tasks/tower-plan.md, W46). Run from the repo root:
//
//   node tasks/tower-plan/check.mjs vitest <file ...>   paths relative to frontend/
//   node tasks/tower-plan/check.mjs eslint <file ...>   paths relative to frontend/
//   node tasks/tower-plan/check.mjs pytest <file ...>   paths relative to the repo root
//   node tasks/tower-plan/check.mjs ruff <file ...>     paths relative to the repo root
//   node tasks/tower-plan/check.mjs grep <regex> <path ...>    case-sensitive git grep
//   node tasks/tower-plan/check.mjs grepi <regex> <path ...>   case-insensitive git grep
//   node tasks/tower-plan/check.mjs clean               tracked changes, staged or not
//
// The last line is always `CHECK <kind> exit=<n> ms=<t>`, or `CHECK <kind> TIMEOUT`. A run
// with no CHECK line died before it finished: stop and report, don't read it as a pass.
// The child is killed at 25,000 ms, inside Cline's 30,000 ms cap.

import { execFileSync, spawn } from 'node:child_process';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const REPO = resolve(dirname(fileURLToPath(import.meta.url)), '..', '..');
const FE = join(REPO, 'frontend');
const LIMIT_MS = 25_000;
const [kind, ...rest] = process.argv.slice(2);

const KINDS = {
  vitest: () => [process.execPath, [join('node_modules', 'vitest', 'vitest.mjs'), 'run', ...rest], FE, {}],
  eslint: () => [process.execPath, [join('node_modules', 'eslint', 'bin', 'eslint.js'), ...rest], FE, {}],
  pytest: () => ['python', ['-m', 'pytest', ...rest, '-q'], REPO, { PYTHONPATH: 'src' }],
  ruff: () => ['python', ['-m', 'ruff', 'check', '--no-cache', ...rest], REPO, {}],
  grep: () => ['git', ['grep', '-n', '-I', '-E', rest[0], '--', ...rest.slice(1)], REPO, {}],
  grepi: () => ['git', ['grep', '-n', '-I', '-i', '-E', rest[0], '--', ...rest.slice(1)], REPO, {}],
  clean: () => ['git', ['status', '--porcelain', '--untracked-files=no'], REPO, {}],
};

if (!KINDS[kind] || (rest.length === 0) !== (kind === 'clean')) {
  console.log(`CHECK usage: check.mjs <${Object.keys(KINDS).join('|')}> <args>`);
  console.log('CHECK usage exit=2 ms=0');
  process.exit(2);
}

const [cmd, cmdArgs, cwd, env] = KINDS[kind]();
const isGrep = kind === 'grep' || kind === 'grepi';
const counts = isGrep || kind === 'clean';
const started = Date.now();
const child = spawn(cmd, cmdArgs, {
  cwd,
  env: { ...process.env, ...env, FORCE_COLOR: '0' },
  stdio: counts ? ['ignore', 'pipe', 'inherit'] : 'inherit',
});
let matches = 0;
if (counts) {
  child.stdout.setEncoding('utf8');
  let pending = '';
  child.stdout.on('data', (chunk) => {
    pending += chunk;
    const lines = pending.split('\n');
    pending = lines.pop();
    for (const line of lines) if (line) { matches += 1; console.log(line); }
  });
  child.stdout.on('end', () => { if (pending) { matches += 1; console.log(pending); } });
}

let timedOut = false;
const timer = setTimeout(() => {
  timedOut = true;
  if (process.platform === 'win32') {
    try { execFileSync('taskkill', ['/pid', String(child.pid), '/T', '/F'], { stdio: 'ignore' }); } catch { /* already gone */ }
  } else {
    child.kill('SIGKILL');
  }
}, LIMIT_MS);

child.on('close', (code) => {
  clearTimeout(timer);
  const ms = Date.now() - started;
  if (timedOut) {
    console.log(`CHECK ${kind} TIMEOUT after ${LIMIT_MS} ms: STOP and report this command; don't retry it`);
    process.exit(124);
  }
  if (isGrep) console.log(`CHECK ${kind} exit=${code} matches=${matches} ms=${ms}`);
  else if (kind === 'clean') console.log(`CHECK clean exit=${code} lines=${matches} ms=${ms}`);
  else console.log(`CHECK ${kind} exit=${code} ms=${ms}`);
  process.exit(isGrep ? 0 : code ?? 1);
});
child.on('error', (err) => {
  clearTimeout(timer);
  console.log(`CHECK ${kind} could not start ${cmd}: ${err.message}`);
  console.log(`CHECK ${kind} exit=127 ms=${Date.now() - started}`);
  process.exit(127);
});
