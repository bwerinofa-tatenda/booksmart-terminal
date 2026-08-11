#!/usr/bin/env bash
# Rebuild the graphify knowledge graph when source has moved ahead of it.
#
# Wired to the Stop hook in .claude/settings.local.json so it fires when a turn
# ends, rather than when someone remembers. Two guards keep it cheap. It exits
# immediately unless a watched source file is newer than graph.json, and a lock
# directory stops the sessions that share this one working tree from writing the
# 42 MB graph.json at the same time. Together those also debounce it: while a
# rebuild is in flight every later turn skips, and once it finishes nothing is
# newer than the graph, so the next turn skips too.
#
# Only the AST path runs here. It is free and needs no API key. Document and
# image re-extraction (`/graphify --update`) costs API budget and is deliberately
# not automated.

set -u

cd "$(dirname "$0")/.." || exit 0

GRAPH="graphify-out/graph.json"
LOCK="graphify-out/.update.lock"
LOG="graphify-out/.update.log"

[ -f "$GRAPH" ] || exit 0
command -v graphify >/dev/null 2>&1 || exit 0

roots=()
for d in src services scripts alembic tests config client frontend; do
  [ -d "$d" ] && roots+=("$d")
done
[ ${#roots[@]} -gt 0 ] || exit 0

# -quit stops at the first hit, so this is a cheap "is anything newer" test and
# not a full walk. Markdown is excluded on purpose: the AST path does not carry
# document bodies, so a docs edit would rebuild for nothing.
changed=$(find "${roots[@]}" \
  \( -name node_modules -o -name .venv -o -name __pycache__ \
     -o -name bin -o -name obj \) -prune -o \
  -type f \( -name '*.py' -o -name '*.cs' -o -name '*.ts' -o -name '*.tsx' \
     -o -name '*.js' -o -name '*.mjs' -o -name '*.jsx' \
     -o -name '*.yaml' -o -name '*.yml' \) \
  -newer "$GRAPH" -print -quit)
[ -n "$changed" ] || exit 0

# Measured 2026-08-11: a rebuild takes 3m32s even for a single changed file,
# because the AST extraction is cached but the 38k-node assembly and community
# detection are not. So hold a floor: at most one rebuild per 30 minutes.
# graph.json's own mtime is the clock, which makes the floor self-maintaining.
[ -n "$(find "$GRAPH" -mmin +30)" ] || exit 0

# Clear a lock orphaned by a killed run.
if [ -d "$LOCK" ] && [ -z "$(find "$LOCK" -maxdepth 0 -mmin -30)" ]; then
  rmdir "$LOCK" 2>/dev/null || true
fi

mkdir "$LOCK" 2>/dev/null || exit 0   # another session is rebuilding; skip
trap 'rmdir "$LOCK" 2>/dev/null || true' EXIT

graphify update . >"$LOG" 2>&1
