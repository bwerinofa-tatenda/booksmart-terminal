# Atlas content refresh: research brief (shared by all five legs)

The BookSmart Atlas (`viz/booksmart-atlas.html`) is an interactive map of the running system. Its
content was written on 2026-08-19 against commit `2f46876` and corrected once on 2026-08-21. The
tree is now at `777361c0` (2026-10-02). The map is being redrawn, and its content has to be true
of the tree as it stands today. Your leg checks one district of the map.

## What to read first

- `viz/booksmart-atlas.html`, the inline `<script type="application/json" id="model">` block
  (about lines 452 to 868). Each node has `does` (plain description), `built` (files, classes,
  mechanics), `files`, optional `inside` (ordered steps) and `cond` (what is wrong, dark or
  noteworthy, each with a level: `warn`, `dark`, `ok`, `note`). Edges and an 11-hop `trace` follow.
  Read only your district's nodes plus the edges that touch them.
- `AGENTS.md` at the repo root. It is current (trimmed 2026-09-24) and overrides the atlas wherever
  the two disagree. Read the sections that concern your district.

## What to do, per node in your district

1. Check every factual claim in `does`, `built`, `files` and `cond` against the tree as it is now.
   Open the file. A claim is confirmed only by a `file:line` you read or a command you ran, never by
   another document saying so. For a `cond` claim about live state or history (a flag value in a
   container, a measured rate), you can't measure the container: check `AGENTS.md`,
   `docs/work-inventory.md` (grep for the identifier; the file is huge, never read it whole) and
   `tasks/operator-rulings.md` for a later record that closes or changes it, and say which.
2. Classify each claim: **holds**, **changed** (give the corrected fact and its evidence), **gone**
   (the thing no longer exists), or **can't tell from the tree** (say what would settle it).
3. Check each edge touching your nodes: does that call, subscription or write still exist?
4. Find what is **missing**: components in your district that exist in the tree today and have no
   node. For each, give a two-sentence plain description, the files, how it connects to existing
   nodes (which edges), and anything a `cond` entry should say. Only things that run; no plans.
5. For any node with `inside` steps, check the steps are still the real order. For up to three more
   nodes in your district where a short ordered walk through the inside would teach a reader
   something, propose 3 to 6 `inside` steps, each a short name and one sentence.

## Rules

- Read files with `Read`, search with `Grep` and `Glob`. Don't `cat`, `head`, `tail` or `sed` files
  into view. The shell is for `git`, counting, and listing.
- NEVER open `.env.prod` or `.env.staging`, and never run `docker compose config`.
- Read-only: change nothing in the tree except your own report file. No docker commands that
  change state. Don't run the test suite.
- Lead any shell check with a command whose output can't be empty (`git rev-parse --short HEAD`
  must print `777361c0`).
- Don't trust `docs/documentation/` (it describes things that don't exist) or a line number quoted
  in any document. Anchor on identifiers.
- Plain language in descriptions: the atlas reader is a trader-operator, not only an engineer.
  No em dashes spaced with blanks, no en dashes.

## Report

Write your report to the path your prompt names, creating it at your first step with a `STATUS`
line at the top and updating it as you go, so a cut-off leg leaves usable work. Shape:

```
# <district> research (against 777361c0)
STATUS: in progress | complete

## Node: <id> (<name>)
| claim | verdict | corrected fact | evidence (file:line or command) |
...
Edges: ...
Proposed text changes: does / built / files / cond, written out in full where they change.

## Missing components
## Proposed inside steps
## Anything else a redraw should know
```

Return to the caller only a short summary: how many claims held, changed and went, the missing
components by name, and anything you could not settle.
