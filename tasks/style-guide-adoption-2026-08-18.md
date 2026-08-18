# Adopt the Google developer documentation style guide

**STATUS:** done
**LAST UPDATED:** 2026-08-18

**DONE** (all in `20efb2e`, except the four files outside the repo):
- Vale 3.17.1 installed via `npm i -g @vvago/vale`. The package creates **no shim** on this host, so
  `vale.exe` was copied from `%APPDATA%\npm\node_modules\@vvago\vale\bin\` up into `%APPDATA%\npm\`,
  which is already on PATH. **Run it from PowerShell; Git Bash does not resolve it.**
- `.vale.ini`, with the five-tier scope map as mechanical sections and the Google package pinned to
  `v0.7.1` by URL rather than by name.
- `.vale/styles/BookSmart/EnDash.yml` (en dash and prose double hyphen; the Google package has no
  rule for either) and `.vale/styles/config/vocabularies/BookSmart/accept.txt`.
- `docs/style-guide.md`, the authority, plus its `!docs/style-guide.md` un-ignore line.
- `AGENTS.md` pointer, replacing the "no em dash ever" sentence.
- `tasks/operator-rulings.md` register entry with the destination table.
- `~/.claude/CLAUDE.md` section 7 and memories `feedback-no-em-dashes`,
  `feedback-technical-writing-standard`, `MEMORY.md` (outside the repo, so not in the commit).

**DONE, second round.** Running the documented gate over the 22 files of the first commit surfaced
three more deviations that reading the guide did not:
- `Google.Spelling = NO` and `Google.Ordinal = NO`, everywhere. British English is a doctrinal call
  and is written up in its own section of `docs/style-guide.md`; the ordinals are percentiles.
- `TokenIgnores = (\d+\.\d+\.\d\d\d+)` for version and build numbers, which `Google.DateFormat`
  reads as a dotted date.

**DONE, third round.** The documented gate was wrong, and running it is what showed that. Vale lints
whole FILES, so `vale $(git diff --name-only)` cannot express a forward-only adoption: on the
adoption commit's own file set it returned 196 alerts, 105 of them spaced em dashes and en dashes in
prose that predates the standard. `scripts/vale_changed.py` filters Vale's output down to the lines
the diff added and returns **3** on the same set. `tests/test_vale_changed.py` pins the parsing, red
first in `10b0569`, and all four guards were mutated and killed: the hunk count, the file-header
pair, the unparseable-line passthrough, and the path-separator fix.

**NEXT:** nothing outstanding. On resume, the gate is `python scripts/vale_changed.py` from
PowerShell. Bare `vale <path>` is for reading one document deliberately, not for the gate.

**MEASURED, so a resume does not redo the tuning:**
- **The vocabulary does NOT reach a numeric match**, which corrects the bullet below. `10\.0\.\d+`
  in `accept.txt` left `Google.DateFormat` flagging `10.0.26200`; `TokenIgnores` fixed it. And
  `TokenIgnores` splits on commas, so `\d{3,}` fails to parse. Try vocabulary, then `TokenIgnores`,
  then disabling.
- **`Google.Spelling` is not a spell-checker.** It is an `existence` rule with four hardcoded
  tokens, `(?:\w+)nised?`, `colour`, `labour`, `centre`, so it is already blind to *behaviour*,
  *analyse* and *labelled*, and disabling it loses no typo detection. That is what made the British
  English decision cheap. Vale's real check is `Vale.Spelling` and we do not run it.
- Four deviations were found by running the linter rather than by reading the guide:
  `Google.Quotes` off everywhere (it moves a period inside a quoted exact string, which changes the
  string), and `Google.Colons`, `Google.HeadingPunctuation`, `Google.WordListCase` off at tier C
  (they fire on the `**Label:** Capital` run-in that the internal register uses everywhere). On
  `tasks/lessons.md` that took the file from about 280 alerts to 63 with no real finding lost.
- **The vocabulary exempts a term from every rule, not just spelling.** Adding `Google` silenced a
  `Google.Headings` false positive and `CLI` silenced `Google.WordList`. Reach for the vocabulary
  before disabling a rule.
- Both files written today pass the gate clean (`exit=0`).

**DECIDED** (operator, 2026-08-18, in conversation; do not re-litigate on resume):
1. Adopt <https://developers.google.com/style> as the **base layer under** the existing writing
   contract, not as a replacement. The contract keeps the doctrinal rules (evidence labels, no code
   references, simplify the sentence never the claim); Google takes the mechanical layer (word
   list, formatting, headings, punctuation, prescriptive wording).
2. **Em dashes are allowed again, conservatively.** This reverses the absolute ban of 2026-08-05.
   The definition of "conservatively" and the two gates that stay closed are in
   `docs/style-guide.md`; the ruling itself is registered in `tasks/operator-rulings.md`.
3. Five-tier scope map (see `docs/style-guide.md` and the `.vale.ini` sections).
4. **Forward-only.** No sweep of anything already written, exactly like the ASD-STE100 retirement
   of 2026-08-09. The gate runs on changed files only.
5. **Not a skill.** Vale plus a checked-in style document plus one pointer line in `AGENTS.md`.
   A drafting skill would reproduce the `write-ste` failure, and a skill only loads when it is
   invoked or description-matched, so it would miss most writing; Vale runs on the file whoever
   wrote it, including the other session sharing this tree.

**OPEN:**
- Tier D (`src/**/*.py` docstrings) is convention-only for now. Turning Vale on source comments
  waits until tiers A to C are quiet.
- The `BookSmart` vocabulary starts small and grows from real `vale` output, not from guesses.

---

## Why Google and not another standard

ASD-STE100 failed here for four reasons, and Google differs on all four.

| STE failed because | Google |
|---|---|
| Closed vocabulary: about 900 approved words, everything else banned, which is what made the prose read as translated | Open list of roughly 300 adjudicated exceptions; anything not listed is ordinary English |
| Banned semicolons, which is what produced the comma splices | Bans no punctuation except the en dash |
| No tooling fit, so `ste_check.py` was written here and then deleted | Vale: one Go binary, 36 rules, tuned by its maintainer against a 950-file corpus for false positives |
| A pass/fail specification written for aircraft maintenance | Written for "software developers and other technical practitioners", and its philosophy page says to depart from it when that improves the content |

Google's own philosophy page puts it exactly where we need it: house style, not objectively
correct, and explicitly not meant to replace a style guide you already follow.

## What it adds that we did not have

- A **word list**. The manual contract adjudicates six terms; Google's adjudicates hundreds.
- A **text-formatting table**. We had a bold policy and no italic or code-font policy at all.
- **API reference code comments**, which govern Python docstrings. Nothing governed those.
- **Prescriptive documentation** (`must` / `we recommend` / `can` / `might`). `AGENTS.md` is the
  most prescriptive document in the repo and mixed must, should, never, and always freely.
- **Global audience**, a fuller treatment of exactly our reader.
- **Accessibility**: sentences under 26 words, a measurable version of the contract's "short
  sentences" without STE's rigidity.
- **Notices**: do not stack them.

## Measured before starting (2026-08-18)

Corpus: `docs/` 503 files and about 1.96M words, `tasks/` 62 files and 366K words, `skills/` 15
files and 91K words.

| Check | Count across `docs`, `tasks`, `skills`, `src`, `frontend/src` |
|---|---|
| Em dashes | 5,666 |
| En dashes | 532 |
| `e.g.` / `i.e.` | 362 |
| currently / latest / soon | 448 |
| "simply" | 114 |
| whitelist / blacklist | 75 |
| Title-cased markdown headings | about 1,535 of 13,251 |

The em dash ruling removes the first two rows from the backlog. What is left does not justify
opening 2.4M words, which is why decision 4 is forward-only.
