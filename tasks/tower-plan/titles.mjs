// Compares two vitest JSON reports by the set of full test titles (tasks/tower-plan.md, TD13).
// The orchestrating session makes each report from frontend/ with
//   node node_modules/vitest/vitest.mjs run --reporter=json --outputFile=<absolute path>
// and then runs
//   node tasks/tower-plan/titles.mjs <before.json> <after.json>
// It passes (exit 0) only when both sets are identical, no title repeats, and every test passed.
// The last line always starts with TITLES.

import { readFileSync } from 'node:fs';

function load(path) {
  const report = JSON.parse(readFileSync(path, 'utf8'));
  const names = [];
  let failed = 0;
  for (const file of report.testResults ?? []) {
    for (const a of file.assertionResults ?? []) {
      names.push(a.fullName ?? [...(a.ancestorTitles ?? []), a.title].join(' '));
      if (a.status !== 'passed') failed += 1;
    }
  }
  return { names, set: new Set(names), failed };
}

const [beforePath, afterPath] = process.argv.slice(2);
if (!beforePath || !afterPath) {
  console.log('TITLES usage: titles.mjs <before.json> <after.json>');
  process.exit(2);
}
const before = load(beforePath);
const after = load(afterPath);
const missing = [...before.set].filter((t) => !after.set.has(t)).sort();
const added = [...after.set].filter((t) => !before.set.has(t)).sort();
for (const t of missing) console.log(`MISSING ${t}`);
for (const t of added) console.log(`ADDED ${t}`);
const dupBefore = before.names.length - before.set.size;
const dupAfter = after.names.length - after.set.size;
const ok = missing.length === 0 && added.length === 0 && dupBefore === 0 && dupAfter === 0
  && before.failed === 0 && after.failed === 0;
console.log(`TITLES before=${before.names.length} after=${after.names.length} missing=${missing.length} `
  + `added=${added.length} duplicates-before=${dupBefore} duplicates-after=${dupAfter} `
  + `not-passed-before=${before.failed} not-passed-after=${after.failed} ${ok ? 'IDENTICAL' : 'DIFFERENT'}`);
process.exit(ok ? 0 : 1);
