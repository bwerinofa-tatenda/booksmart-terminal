// Groups the titles one vitest JSON report has and another lacks by the test file they came from
// (tasks/tower-plan.md, U08's title gate). Run it with the same two reports titles.mjs takes:
//   node tasks/tower-plan/missing-by-file.mjs <before.json> <after.json>
// It prints one line per file, `<count><TAB><path under frontend/>`, sorted by path, and then
// `MISSING-BY-FILE files=<n> missing=<n>`. It exits 0; the brief says which lines to expect.

import { readFileSync } from 'node:fs';

function titles(path) {
  const report = JSON.parse(readFileSync(path, 'utf8'));
  const byTitle = new Map();
  for (const file of report.testResults ?? []) {
    const rel = file.name.replace(/\\/g, '/').replace(/^.*\/frontend\//, '');
    for (const a of file.assertionResults ?? []) {
      byTitle.set(a.fullName ?? [...(a.ancestorTitles ?? []), a.title].join(' '), rel);
    }
  }
  return byTitle;
}

const [beforePath, afterPath] = process.argv.slice(2);
if (!beforePath || !afterPath) {
  console.log('MISSING-BY-FILE usage: missing-by-file.mjs <before.json> <after.json>');
  process.exit(2);
}
const before = titles(beforePath);
const after = titles(afterPath);
const counts = new Map();
for (const [title, file] of before) {
  if (!after.has(title)) counts.set(file, (counts.get(file) ?? 0) + 1);
}
let missing = 0;
for (const [file, n] of [...counts].sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0))) {
  console.log(`${n}\t${file}`);
  missing += n;
}
console.log(`MISSING-BY-FILE files=${counts.size} missing=${missing}`);
