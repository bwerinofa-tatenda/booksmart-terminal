# BookSmart style guide

**The prose standard is the [Google developer documentation style guide](https://developers.google.com/style).**
Operator ruling, 2026-08-18. It is the **base layer under** the writing contract, not a replacement
for it.

- **Google owns the mechanical layer**: word choice, text formatting, headings, lists, punctuation,
  procedures, notices, prescriptive wording, API reference comments.
- **The writing contract owns the doctrinal layer**: the four evidence labels, never refer to
  anything findable only in the code, simplify the sentence and never the claim, one name per thing.
  It lives in `docs/trader-manual/PLAN-v2-restructure.md` section 4 and `docs/risk-manual/PLAN-v2.md`
  section 4, and **it wins any conflict**.

Google's own philosophy page puts it exactly where we need it: house style, not objectively correct,
and explicitly not meant to replace a style guide you already follow.

Where neither this file nor Google covers something, Google's own fallback order applies: Merriam-Webster
for spelling, the Chicago Manual of Style for non-technical style, the Microsoft Writing Style Guide
for technical style.

## Adoption is forward-only

**Nothing already written is a work list.** Same clause the ASD-STE100 retirement carried on
2026-08-09, and for the same reason. The corpus is about 2.4M words; the outstanding set after the
em dash ruling is roughly 1,535 title-cased headings and 362 Latin abbreviations, which does not
justify opening it.

Run the gate on the lines your change added:

```powershell
python scripts/vale_changed.py                # working tree against HEAD
python scripts/vale_changed.py --base HEAD~3  # a range of commits
```

**Do not run bare `vale <changed files>` as the gate.** Vale lints whole files, so the first person
to touch a document written before today gets its whole history back, and forward-only stops meaning
anything. Measured on the adoption commit's own file set: bare Vale returned 196 alerts across 12
files, of which 81 were spaced em dashes and 24 en dashes in prose nobody in the session had
written; `vale_changed.py` returned **3**, all of them on lines the change actually added. Bare
`vale <path>` is still the right tool for reading one document deliberately.

The script prints the suppressed count on every run, deliberately, because a silent pass and a
broken filter look identical from the outside. `tests/test_vale_changed.py` pins the parsing.

Install: `npm i -g @vvago/vale`, then `vale sync` once to fetch the pinned Google package. On this
Windows host the npm package ships the binary at
`%APPDATA%\npm\node_modules\@vvago\vale\bin\vale.exe` and does **not** create a shim, so copy that
`vale.exe` up into `%APPDATA%\npm\` (which is already on PATH). Run it from PowerShell; Git Bash
does not resolve it.

## The scope map: five tiers

The tiers are mechanical, in `.vale.ini` sections. Change that file and this table together.

| Tier | Corpus | What binds |
|---|---|---|
| **A. Full** | `docs/documentation/developer-manual/**`, `docs/documentation/user-guide/**` | Every rule. This is the guide's home turf: developer and user documentation |
| **B. Under the contract** | `docs/trader-manual/chapters/**`, `docs/risk-manual/**` | Word list, text formatting, headings, lists, global audience, the 26-word sentence ceiling, prescriptive wording, timeless documentation. The contract wins any conflict |
| **C. Words and formatting only** | Everything else in `docs/**`, plus `tasks/**`, `AGENTS.md`, `.claude/agents/**` | Word list, Latin abbreviations, sentence-case headings, dashes, Oxford comma. Timeless, first person and "will" are **off**: these are dated records in an internal voice, so those rules are wrong here rather than merely noisy |
| **D. Volume gated, prose on convention** | `src/**/*.py` docstrings and comments | Google's [API reference code comments](https://developers.google.com/style/api-reference-comments) page is the prose convention and is still unlinted; turning Vale itself on source comments waits until tiers A to C are quiet. **What IS enforced as of 2026-08-26 is volume, not wording**: a comment block caps at 3 consecutive lines, a docstring at 15, and a diff's comment share at 50% once it adds more than 10 comment lines. Only a line of code ends a block, so blank lines buy nothing. Gate is `scripts/comment_budget.py` from `scripts/hooks/pre-commit`, scoring added lines only. Rule and calibration in `AGENTS.md`; thresholds in **D429** |
| **E. Not governed** | `skills/**`, `telegram/formatters.py`, `docs/trader-manual/sources/**`, `docs/archive/**`, `{docs,tasks}/*-{codex,phase,fable,opus}*.md` **except** `{docs,tasks}/*brief*.md`, which is governed because a brief is mine whoever it names, `graphify-out/**`, `signal_lab/**` | Prompt text has its own emphatic register and is a live bind mount, so an edit there is a deploy. Sources are third-party. Archives are superseded by definition. **A report an agent returned is evidence held at a pinned revision, and editing one to satisfy a prose rule corrupts the artifact**, because the file's whole value is that it is what the tool returned |

### Tier E and agent reports: the boundary is authorship

⚠️ **Widened 2026-08-27, from `docs/*-codex.md` to `docs/*-{codex,phase,fable}*.md`, and the
widening is the rule finally matching its own stated reason.** What exempted a Codex capture was
never that the reviewer was *external*; the row above says the value of the file is that it is what
the tool returned, and that property belongs to any report an agent wrote. The old glob was narrower
than its own justification in two ways, and both had already bitten: it missed `*-phase.md`, which is
the `opus-phase-reviewer` output convention, and it missed any `-codex` name carrying a suffix, so
`docs/signal-redesign-p7-codex-gate.md` fell through a rule written for exactly it.

**The line is who wrote the file, not what is in it.** A report an agent returned is not governed. A
document I write *about* one is: an adjudication, a consolidation, a plan quoting it. Those stay tier
C and are linted as normal.

**Why an agent report cannot be linted honestly.** Measured on `docs/signal-redesign-p7-phase.md`, 8
alerts, and the split is what settles it. Three are the agent's own sentences, which are not mine to
reword. The other five are `Google.Ellipses` on an ellipsis that is *correct*: elision inside a
quoted blockquote, and the commit-range form `c3ebb0bd ... 324af324`. Satisfying that alert means
editing quoted material, so the gate's only available fix is to falsify the evidence. A rule whose
remedy is worse than the alert does not belong on the file.

⚠️ **Verified two-way rather than reasoned about, because a glob is exactly the thing that reads
correct and matches nothing.** The same bad line written to three names under `docs/`:
`zzprobe-p2-consolidated.md` returned 2 alerts, `zzprobe-p7-phase.md` and `zzprobe-p7-codex-gate.md`
returned 0. So the exclusion catches the two classes it was widened for and still leaves my own
adjudication prose governed. A one-way check would have passed on a glob that silently excluded
everything.

⚠️ **Re-verified 2026-08-27 at the P7 council, because the widening added a `fable` arm that the
first check never exercised.** Those three probes covered `-phase` and `-codex-gate`; the `-fable`
arm was added in the same commit and matched nothing that was ever tested, which is the precise
failure the paragraph above warns about, one arm deeper. The same bad line, written to the three
names the council actually produces:

| probe | alerts | governed? |
|---|---|---|
| `docs/zzprobe-p7-council-fable.md` | 0 | no, exempt |
| `docs/zzprobe-p7-council-codex.md` | 0 | no, exempt |
| `docs/zzprobe-p7-council-consolidated.md` | 5 | yes |

So the `fable` arm does match, both agent legs are exempt, and the adjudication I write about them is
still linted. The five alerts on the third are two `BookSmart.EnDash`, two `Google.EmDash` and one
`Google.Latin`, which is the whole of the bad line being caught rather than a partial match. Probes
deleted after measuring.

⚠️ **Widened again 2026-09-10, to `{docs,tasks}/*-{codex,phase,fable,opus}*.md`, on two holes that
are the same shape as both widenings before them: an arm the glob never named, and a directory the
glob never reached.** Neither was subtle once probed, and the reason both survived two prior
verifications is that every probe so far had been written to `docs/` under a name the glob already
matched.

- **`opus` was missing.** Roughly half the council legs here run on Opus, and every one of them was
  governed while its Codex twin sitting beside it was not: `cob-followups-council-{codex,opus}`,
  `standaside-f1-gate-{fable,opus}`, `deploy-batch-review-2026-09-01-{codex,opus}`,
  `d548-council-opus-2026-09-10`. The exemption's own justification covers a report whoever wrote it,
  so exempting one leg of a two-leg council and linting the other is the rule contradicting itself
  once per council.
- **`tasks/` was unreachable.** Reports land there as well as under `docs/`, and the glob named only
  `docs/`. `tasks/mech-calendar-plan-review-2-opus-2026-09-08.md` is a review an agent returned and
  was linted as though I had written it.

**And one thing that looked like a third hole and is not, recorded so nobody "fixes" it: Vale's `*`
CROSSES a path separator.** `docs/signal-review/2026-09-05/council-codex.md` was already exempt under
the single-star glob. A probe at that path returned 0 alerts *before* this change. No `**` is needed
and adding one would widen nothing.

| probe | alerts before | alerts after | governed after? |
|---|---|---|---|
| `docs/probe-alpha-opus-2026-09-10.md` | 4 | 0 | no, exempt |
| `tasks/probe-beta-codex-2026-09-10.md` | 4 | 0 | no, exempt |
| `docs/signal-review/2026-09-05/probe-gamma-codex.md` | 0 | 0 | no, already exempt |
| `tasks/probe-delta-review-brief-fable.md` | 4 | 4 | yes, a brief is mine |
| `tasks/probe-epsilon-2026-09-10.md` | 4 | 4 | yes, plain tier C |

🔑 **The `brief` arm is a deliberate take-back of the widening, and it is where the authorship rule
INVERTS.** A model token in a filename is the proxy this whole tier runs on, and on a brief the proxy
points at the wrong person: I wrote `tasks/o4-rev3-review-brief-fable.md` *for* a Fable leg to read,
so the token names the reader. Without `[{docs,tasks}/*brief*.md]` re-enabling the styles, this
widening would have silently stopped governing every brief in the repo, which is the exact
filename-over-authorship defect the section exists to correct. A later section wins in Vale, measured,
and that is cheaper than a negation inside the glob.

⚠️ **A 0 from Vale on a real file is ambiguous and nearly fooled this check.** The real
`tasks/o4-rev3-review-brief-fable.md` returned 0 alerts after the change, which reads as "wrongly
exempt" and is actually "clean": the file contains zero en dashes. The discriminator is to write the
SAME content to two names and compare, which is the one-variable form of the probe:
`tasks/probe-eta-review-brief-fable.md` returned **4** and `tasks/probe-theta-review-fable.md`
returned **0**. Same bytes, opposite verdicts, so the arms are doing the work and the real file was
simply clean. Reading the real file's 0 as a verdict on the glob would have recorded a passing check
on an arm that had never been exercised, one level deeper than the 2026-08-27 failure above.

⛔ **Residual gap, named rather than papered over: an agent report whose FILENAME carries no model
token is still governed.** `tasks/mech-calendar-step3-review-2026-09-10.md` is a review a leg
returned and it returns 4 alerts, because the glob has nothing to match on. Widening to `*review*`
would swallow every adjudication and consolidation I write, which is the thing the authorship
boundary exists to keep governed, so the glob is not the place to fix it. **The fix is a naming
convention going forward: an agent report carries the model or agent token in its filename**, the way
`-codex`, `-fable`, `-opus` and `-phase` already do. Existing files are not renamed, because their
names are cited from plans and decision rows and a rename breaks those citations for a lint
exemption, which is a bad trade.

Probes deleted after measuring, verified with a recursive listing rather than by trusting the delete.

⚠️ **Measured 2026-08-21: Vale cannot read five of the nine files in `.claude/agents/`, so tier C's
coverage of that directory is four ninths in practice.** Vale parses a Markdown file's YAML
frontmatter, and an unquoted `description:` value containing a colon followed by a space is invalid
YAML, so the file comes back as `E201:yaml: mapping values are not allowed in this context` instead
of alerts. The five are `manual-harvester`, `manual-triage`, `opus-phase-reviewer`, `opus-planner`
and `opus-reviewer`, which is all three engineering reviewers. The four that pass do so only because
their descriptions happen to carry no colon, not because anything protects them.

**This is recorded rather than fixed, deliberately.** Quoting the five values would satisfy Vale, but
no file in the repo quotes one today, so it would be an untested change to the frontmatter of five
agents that get dispatched, bought for word choice and formatting on internal definition files that
no reader sees as product prose. The gate itself is sound: `scripts/vale_changed.py:73-76` keeps any
output line its alert regex cannot parse, on the reasoning that turning a config error into silence
is the one failure a gate must not have, and the `E201` line carries no column so it falls through to
exactly that branch. **The failure is therefore loud, not silent**, which is the safe direction.

## Deviations from Google

Every row here is a deliberate departure. Each one was measured against this corpus rather than
assumed, on 2026-08-18.

### Rules we overrule on doctrine

| Google says | We say | Why |
|---|---|---|
| Avoid semicolons | **Allowed.** `Google.Semicolons = NO` | Operator ruling 2026-08-09. The semicolon ban is what produced the comma splices, so the semicolon is the direct fix. Our use is Google's own exception 1 anyway, joining related independent clauses |
| Prefer contractions, and rewrite "do not" to "don't" | **Judgement, not substitution.** `Google.Contractions = NO` | Contractions are allowed and encouraged, per the same ruling. But in a rule or a prohibition, "do not" is deliberate emphasis and the auto-rewrite flattens it |
| Use an en dash for nothing; use a hyphen or "to" | **Same, and enforced.** `BookSmart.EnDash` | Google bans the en dash outright and so did the 2026-08-05 ruling, so both agree. The Google Vale package has no rule for it, so ours supplies one, together with the prose double hyphen |

### Rules we scope rather than disable

`Google.Timeless`, `Google.Will`, `Google.We`, `Google.FirstPerson` are **off at tier C** and on at
tiers A and B. Plans, decision logs, `STATUS` blocks and session records are anchored to a date by
design and are written in an internal voice; "avoid *currently*" and "use *you*, not *we*" are rules
for timeless product documentation addressed to a reader, and applying them to a dated record would
damage it.

`Google.Colons`, `Google.HeadingPunctuation` and `Google.WordListCase` are off at tier C and on at
tiers A and B. Measured on `tasks/lessons.md`, all three fire almost entirely on the internal
register rather than on real defects:

- **`HeadingPunctuation`** flagged ordinary sentence-ending periods in the middle of a paragraph,
  at `lessons.md:139` columns 165, 211 and 309, because the paragraph opens with a `**Rule:**`
  bold run-in. That run-in is a construct Google's own text-formatting table endorses.
- **`Colons`** flagged the capital in every `**Label:** Capital` run-in, which is the case Google's
  colons page already exempts for labels, and once told us `'GC' should be in lowercase`.
- **`WordListCase`** asked for "tap" instead of "touch" (`touch /tmp/bridge-health`), "turn off"
  instead of "disable" (`AI_SPECIALIST_ENABLED`), and "preceding" instead of "above" in a linear
  document that is read top to bottom.

Together these were 88 + 27 + 54 of the alerts on that one file. Removing them at tier C took it
from about 280 alerts to 63 without losing a single real finding.

### Rules we turn off everywhere

| Rule | Why |
|---|---|
| `Google.Quotes` | It enforces the American convention of putting commas and periods inside quotation marks. When the quoted thing is an exact string, a log line, an error message or a commit subject, moving the period inside **changes the string**. Technical accuracy beats typographic convention, and Google's own code-in-text page keeps punctuation outside code font for the same reason |
| `Google.Units` | It wants a literal `&nbsp;` between a number and its unit. That is an HTML concern; in Markdown it is unreadable in the source |
| `Google.Spelling` | **We write British English.** See the section below, which is the one deviation here that is a doctrinal call rather than a tooling one |
| `Google.Ordinal` | It wants every ordinal spelled out. Measured on the manual chapters: 14 hits, and the ordinals are `95th`, `99th`, `90th`, `85th`, `75th`. "Ninety-fifth percentile" is worse for a third-language reader scanning a table, and Google's own numbers page allows numerals where a technical convention governs |

### British English and dates

**We write British English, and Google requires American.** This is the one deviation on this page
that changes what a sentence says rather than how a linter behaves, so it is stated in full.

Adoption is forward-only, so a new paragraph has to match the 2.4M words around it. Writing
American in new prose would split the corpus between two Englishes, and the alternative, a sweep,
is exactly what forward-only forbids. So British stays.

Measured, and this is what makes the deviation cheap: `Google.Spelling` is not a spell-checker. It
is an `existence` rule with four hardcoded tokens, `(?:\w+)nised?`, `colour`, `labour` and
`centre`. It never sees *behaviour*, *analyse*, *labelled* or *grey*, so it is already blind to
most of British English, and turning it off costs no typo detection at all. Vale has a real
spelling check (`Vale.Spelling`); we do not run it, and if we ever do it takes a British dictionary.

**Dates stay ISO 8601** (`2026-08-18`), which is the convention in every ruling, filename and
`STATUS` block here. Google asks for `July 31, 2016`. `Google.DateFormat` stays **on** because it
does not fire on ISO at all, and it does catch the form that genuinely hurts a global reader, the
ambiguous `8/14/2026`. Its one false positive here is a version or build number, `10.0.26200`,
which `TokenIgnores` in `.vale.ini` exempts.

### The vocabulary is the tool for a single wrong word

`.vale/styles/config/vocabularies/BookSmart/accept.txt` exempts a term from **every rule**, not just
from spelling. Measured on 2026-08-18: adding `Google` silenced a `Google.Headings` complaint about
the heading "Deviations from Google", and adding `CLI` silenced `Google.WordList` wanting
"command-line tool". **Reach for the vocabulary before you disable a rule**, because disabling costs
every other token that rule carries. It takes plain terms and Vale regex alike, so `[Bb]ackfill`
covers both cases in one line.

**It does not reach a numeric match, and that limit was measured rather than read.** Adding
`10\.0\.\d+` to `accept.txt` left `Google.DateFormat` still flagging the Windows build number
`10.0.26200`. The tool for that case is `TokenIgnores` in `.vale.ini`, which is a plain regex list
applied before the rules run. **`TokenIgnores` splits on commas**, so a braced quantifier such as
`\d{3,}` breaks the regex with `missing closing )`; write `\d\d\d+` instead. So the order to try is
vocabulary, then `TokenIgnores`, then disabling the rule.

**The second entry in that list is the memory wiki link**, `[[a-kebab-case-slug]]`, added
2026-08-25. A slug is a filename, so any rule that reads it as English is wrong by construction, and
the vocabulary cannot help because the offending token differs for every slug. Measured that day on
`tasks/lessons.md`: `[[a-statistic-asserted-only-at-saturation]]` raises `Google.LyHyphens` on
`only-at`, in prose and in the trailing `Related:` line alike. The pattern is `(\[\[[^\]]+\]\])`,
which exempts the whole link and nothing around it.

### An identifier in a heading takes backticks

`Google.Headings` reads some all-caps tokens as a capitalized word and asks for sentence style, and
**which tokens it accepts is not predictable from outside the tool**. Measured on 2026-08-22 across
the 25 question headings of `tasks/signal-redesign-answers-explained-2026-08-22.md`, whose ids share
one shape: `Q-LIQ.1` and `Q-SVI.1` pass, while `Q-ABS.1`, `Q-DLT.1`, `Q-VP.1`, `Q-LGT.1`, `Q-LOAD.1`
and `Q-OPT.1` all fail. A bare `ABS` fails on its own, so the trigger is the token rather than the
`Q-` prefix or the trailing number.

**Two things that look like the fix and are not.** Lowercasing the rest of the heading changes
nothing, because the flagged token is the id. Nor is the alert a signal that the heading is badly
written: the message names the whole heading, which sends you to reword prose that was never the
cause. That misreading cost a session one wrong hypothesis and two probe rounds.

**Wrap the identifier in a code span.** Vale ignores the `code` scope by default, so
`` ### `Q-ABS.1` How to weigh a rejection `` passes where the bare form does not, and the same
applies to a state name or a work-item id sitting in a heading. This is the honest fix rather than a
workaround, since these are identifiers and the markup now says so. Prefer the vocabulary over
backticks when the term is a real word the project owns; reach here when it is an id.

⚠️ **The sentence that used to close this section, "putting the id in brackets at the end of the
heading also passes, and a colon after it does not", is FALSE as a general rule and is removed.
Re-measured 2026-08-26.** `### Refuted on its own control [DE-31, D421]` fails, and so does the
same heading with the ids in parentheses. What made the original observation look like a rule about
brackets is the second mechanism below, which nothing here had noticed.

**There are TWO mechanisms, and only one of them is about the token.** `Google.Headings` extends
Vale's `capitalization` check, which scores a heading as the fraction of its words that conform and
passes it at **0.80 or better**. So a heading tolerates roughly **one non-conforming token per five
words**, and the identical id passes in a long heading and fails in a short one. Bisected that day
on `DE-31`, with everything else lowercase: four words fail (0.75), five words pass (0.80), six pass
(0.83); with two ids, five words fail (0.60), ten pass (0.80), eleven pass (0.82).

**That is what makes the rule feel arbitrary, and it is the half you can predict.** The token half
is real as well and stays unpredictable: at the same seven-word length,
`Q-LIQ.1 Weights for the five marker states` passes while
`Q-DLT.1 Which timeframes to trust for divergence` fails, and in a matched pair
`Aaa bbb ccc LIQ` passes where `Aaa bbb ccc ABS` fails. So some all-caps tokens are counted as
violations and some are not, `ABS` and `DLT` among the first group and `LIQ` and `SVI` among the
second, with no rule for it visible from outside the tool. **Do not reason from one heading that
passed.** Backtick the id and the question does not arise.

### Terms Google would flag and we keep

- **"blast radius"**, which is Google's own worked example of replaceable jargon ("affected area").
  It is a standing heading in `AGENTS.md` and internal vocabulary. Note the shipped `Google.Jargon`
  rule does not actually contain it, so nothing needs disabling.
- **"CLI"**, which `Google.WordList` wants expanded to "command-line tool". Google's own
  abbreviations page lists that class of abbreviation as rarely needing to be spelled out, and
  `gcloud CLI` and `Codex CLI` are established names here.
- **"CVD"**, cumulative volume delta, added 2026-08-24. `Google.Headings` reads it as a capitalized
  word and asks a heading carrying it for sentence style, the same behaviour the previous section
  measured on `Q-ABS.1`. The vocabulary is the right tool rather than backticks, because this is a
  term the project owns and not an identifier: it names a panel in the terminal, a Telegram thread
  and a whole family of indicators. Probed before it was adopted, since the tool's own limits are
  not readable from outside it: the alert stands with the term absent and clears with it present.
- **"STATUS"**, added 2026-08-26. `AGENTS.md` requires every multi-step task to carry a `STATUS`
  block at the top of its spec file, so `## STATUS` is a **standing structural heading** that every
  new progress log reproduces, and `Google.Headings` flags it in each one. That is what makes the
  vocabulary right here rather than backticks: the previous section reserves backticks for an
  identifier naming one thing, and this names the same section in dozens of files. Same control as
  `CVD`: with the term removed the probe raises the alert, and with it present the alert clears.
- **"GC", "ES" and "NQ"**, the three product symbols, added 2026-08-27. `Google.Headings` reads each
  one as a capitalized word, so `## P7.4a progress (GC armed), 2026-08-27` is asked for sentence
  style. These belong in the vocabulary rather than in backticks for the reason `STATUS` does: the
  previous section reserves backticks for an identifier naming one thing, and each of these names a
  product, a container, a profile, a template, and a pair of Telegram threads. They are also the
  terms most likely to sit in a progress heading, which is the shape this repo writes most.
  ⚠️ **All three were probed together and the negative control was run as well.** With the terms
  absent, headings carrying `GC`, `ES` and `NQ` all raise while the same heading carrying `CVD`
  does not, which is what proves the mechanism is the vocabulary and not the surrounding words.
  With the terms present, all three clear and `## A Heading That Is Wrongly Capitalized Everywhere`
  still fails, so the entries exempt the token and leave the rule doing its job. Probing all three
  matters: measuring only `GC` and adding only `GC` would have left the identical gap for the other
  two products for the next session to rediscover.
- **"CONTRACT"**, added 2026-09-13. D564 opens every new plan with a `## CONTRACT` block, so like
  `STATUS` it is a standing structural heading, and `Google.Headings` flags it in each one.
  **Backticks would be worse than the alert here.** `scripts/contract_freeze.py` finds the block by
  its bare heading, so `` ## `CONTRACT` `` passes Vale and freezes nothing, and a plan whose author
  followed the section above would lose its freeze with no error. Same control as `STATUS`: with the
  term absent the probe raises the alert, and with it present the alert clears.
  **The entry is written `(?-i)CONTRACT`, case-sensitive, and a bare `CONTRACT` was too wide.**
  Vale matches a bare entry against a heading in any case and then asks for the entry's own case,
  so the bare form made `Google.Headings` flag sentence-cased headings that use the word, such as
  `## Contract roll handling` and `## The front-month contract`. Measured 2026-09-13: with `(?-i)`, those
  clear, `## CONTRACT` still clears, and `## The Frozen CONTRACT Block Is Here` still raises.
  `STATUS` has the same width, and DE-65 holds that one.

## Em dashes

**Allowed again, conservatively.** Operator ruling 2026-08-18, reversing the absolute ban of
2026-08-05. "Conservatively" needs a definition or it decays, so:

1. **The preference order is unchanged.** Full stop, comma, colon, brackets, semicolon first. Reach
   for the em dash only where it genuinely marks a break in the flow of a sentence and nothing else
   fits. The original second-order reason for the ban still stands: the dash is the most common way
   a long sentence gets smuggled past the short-sentence rule.
2. **Google's mechanical form: no space either side.** `like—this`. `Google.EmDash` polices exactly
   that and nothing else, which is what makes the rule usable rather than something we override.
3. **The en dash stays banned**, and so does the prose double hyphen. `BookSmart.EnDash`.
4. **Two gates stay closed, and neither needs a code change:**
   - `scripts/hooks/commit_msg_check.py:133` keeps rejecting em dashes in commit messages. A
     subject caps at 72 characters, where a dash never earns its place.
   - `scripts/manual_check.py:70` keeps flagging them in the trader and risk manual chapters. That
     is the one register written for a third-language reader under time pressure, and it is exactly
     where the smuggling reason above bites hardest.

   So the relaxation lands everywhere **except** commit messages and manual chapters.

## What Google adds that we did not have

Listed because these are the parts worth actually reading, not just linting:

- A **[word list](https://developers.google.com/style/word-list)**. The contract adjudicates six
  terms; Google's adjudicates hundreds.
- A **[text-formatting table](https://developers.google.com/style/text-formatting)**. We had a bold
  policy and no italic or code-font policy at all.
- **[Prescriptive documentation](https://developers.google.com/style/prescriptive-documentation)**:
  `must` for requirements, "we recommend" for recommendations, `can` for options, `might` for
  possible outcomes, and avoid `should` because it is ambiguous. `AGENTS.md` is the most
  prescriptive document in this repo and mixed all of these freely.
- **[Writing for a global audience](https://developers.google.com/style/translation)**, a fuller
  treatment of exactly our reader than the contract's three bullets.
- **[Accessibility](https://developers.google.com/style/accessibility)**: sentences under 26 words.
  A measurable version of the contract's "short sentences" without STE's rigidity.
- **[Notices](https://developers.google.com/style/notices)**: note, caution, warning, and do not
  stack them.
- **[API reference code comments](https://developers.google.com/style/api-reference-comments)**,
  which is tier D above.

## Why this and not ASD-STE100

STE was retired on 2026-08-09 because the prose it produced read as odd and its punctuation bans
made the grammar shaky. Google differs on all four of the reasons it failed.

| STE failed because | Google |
|---|---|
| Closed vocabulary: about 900 approved words, everything else banned | Open list of roughly 300 adjudicated exceptions; anything not listed is ordinary English |
| Banned semicolons, which produced the comma splices | Bans no punctuation except the en dash |
| No tooling fit, so `ste_check.py` was written here and then deleted | Vale: one Go binary, 36 rules, tuned by its maintainer against a 950-file corpus for false positives |
| A pass/fail specification written for aircraft maintenance | Written for "software developers and other technical practitioners", and says to depart from it when that improves the content |

**This is not a skill, deliberately.** A drafting skill would reproduce the `write-ste` failure of
turning judgement into a checklist, and a skill only loads when it is invoked or description-matched,
so it would miss most writing. Vale runs on the file whoever wrote it, including the other session
sharing this working tree. If a skill is ever wanted, it should be a *review* skill that runs Vale
and interprets the output, sitting beside `trace-to-request`, not a drafting one.
