# Source staleness audit

**Date:** 2026-08-11
**Scope:** every document under `sources/`, plus the claims-register rows that depend on them.
**Why now:** the operator corrected one premise the sources rest on and answered a question two of
them were waiting for. This pass finds everything downstream of both, and everything else in the
source set that has since been overturned by our own measurement or by a later ruling.

**This audit changes no chapter.** It records what is stale, adds dated correction notes to the
source documents so a later reader cannot walk into the same trap, and applies two register updates
that are pure record-keeping. Where judgement is needed, it is named and left.

---

## 1. The volume-profile premise is stale, and it corrupts a ranking, not just a note

`04-context-weekly.md:385` opens its volume section with:

> *"Note: You mentioned not using volume profile, so this section covers how volume concepts
> interact with your weekly pattern for context only, not as a trading requirement."*

The operator's ruling of 2026-08-11: that was true when the page was written and is not true now.
Volume profile is applied throughout, including in the code.

The sentence appears in exactly three places, all copies of one source: `04-context-weekly.md:385`,
`cpc-consolidated.md:567`, and the quotation of it in `cpc-assessment.md:68`. Nothing else in the
source set repeats the premise.

**What actually breaks is not the note.** Two structures inherit it, and both would do damage if a
chapter transcribed them:

- **`04-context-weekly.md:485-494`, "Practical Application (Without Trading Volume Profile)".** The
  whole subsection is framed as a workaround for a trader who does not chart a profile. The
  underlying observations survive; the framing does not.
- **`04-context-weekly.md:511-519`, the priority hierarchy.** Volume confirmation is ranked **last
  of seven**, glossed as *"confirms, doesn't dictate"*, and step 5 of the decision framework reads
  *"Check volume (if available)"*. That ranking is a direct consequence of the wrong premise. A
  chapter 4 that copied the hierarchy would publish a ranking the operator has overturned.

**What survives.** The content of the volume section is not disqualified by its framing. In
particular, `:471` carries the only definition of the value area anywhere in the Notion set
(*"Price region where 70% of volume occurred"*) and `:469-483` carries the weekly value-migration
material. Phase 3 wants both. The premise governed how highly the section was ranked, not whether
its statements are true.

**What does not change.** The premise being wrong does not rehabilitate the document. The note is
still a model addressing the operator, so `cpc-assessment.md` §3's inference that the page is
model-authored stands, and so do the three measured verdicts on its numbers: C-014 not supported,
C-015 confounded with no verdict, C-016 killed. The operator said this himself: the correction makes
the document's numbers claims to test rather than facts to transcribe.

## 2. C-017's note asks for an answer that has now been given

The row said: *"Confirm with the operator which parts are his before classifying further:
provenance here is genuinely mixed."*

Answered 2026-08-11. The weekly pattern is mostly the operator's own, with research supplying the
words for what he was already seeing and could not yet express. It applies to all three products,
not only gold. **Applied:** provenance moved to `OPERATOR (transcribed by a model)` and the note
rewritten. The class stays `ASSERTED`, because provenance is not evidence; the pattern is still
untested and the row still carries its `MED` cost to test it.

## 3. C-019 is still waiting on the operator, and phase 4 needs it

The liquidity-grab against failed-auction distinction (`04-context-weekly.md:130-140`) is
model-authored, and its register note says it *"needs operator confirmation that the distinction
matches his own reading."* That confirmation has not been given.

This is not staleness; it is an open question that the week chapter will run into, because one of
the two readings is a fade and the other is a stand-down. Carry it to the operator with phase 4
rather than classifying it silently.

## 4. The source is written for gold, and the standing rule is all three products

`04-context-weekly.md` reasons about gold throughout: the rebalancing worked example is a gold
allocation, and `:187-199` is a "Gold-Specific Considerations" section on central-bank buying and
Asian-session execution. The operator's standing rule is that where the manual refers to an asset it
refers to all three.

The mechanisms do not transplant. Central-bank gold buying has no ES or NQ analogue; index
rebalancing, which is the dominant month-end and quarter-end flow on the index products, is barely
mentioned. **Phase 4 must supply the ES and NQ mechanism rather than generalise gold's.** Recorded
here so that the gap is visible before the chapter is written and not after.

## 5. `docs-sweep.md` still lists a killed result under "Measured results"

`docs-sweep.md:71-73` reports, as one of two measured findings in the whole corpus:

> fading a value-area excursion beats going with it on all three products (GC +15.0, ES +8.2,
> NQ +3.4)

Every part of that has since been overturned by our own work. C-021 demoted it on 2026-08-04 (the
two arms are the same firings scored from opposite sides, so the effect against a coin flip is
+7.5 / +3.9 / +1.7, and two of the three intervals cover 50%). C-087 then measured the fade against
a matched random entry on the same day and found +5.4 points with an interval of minus 3.8 to +14.5.
C-088 showed the one surviving cell moves by 18 points when the value area is drawn four different
ways.

The sweep is a navigation map that a later session will read to find material. Leaving a killed
number in its highest-value category is the exact trap the register exists to prevent.
**Applied:** a dated correction note under that bullet. The bullet itself is left as written,
because the sweep is a record of what was found on 2026-08-04.

## 6. `cpc-assessment.md` §2 carries platform state and an instruction the platform ruling voids

Two statements, both dated 2026-08-04: that `VALUE_REJECT` is unproducible in all three containers
because its enable flag is unset, and that the specialists are dark under the mechanical switch-off.
The section then instructs: *"Both must be stated wherever the manual describes those surfaces."*

**The instruction is void.** Under the platform ruling, the risk and trader manuals point at the
platform and never describe it; that detail belongs to the BookSmart user manual. No chapter may
carry either statement, so no chapter depends on whether they still hold.

Neither was re-measured for this audit, deliberately: a probe whose result cannot change any manual
text is not worth the blast radius. Both should be treated as undated platform facts by anyone
reading the assessment, not as current state. **Applied:** a dated note saying so.

## 7. C-037's outstanding probe is closed, and the answer is unchanged

The row carried an explicit unfinished verification: the container-env override check had been run
with `2>/dev/null` while the Docker engine was returning 500s, so an empty result could not be told
apart from a swallowed error, and the register asked for a re-run.

Re-run 2026-08-11 against the three product containers, redacted, with stderr shown and a positive
control on the pipeline itself:

| Container | Env vars visible | Control keys seen | `DEVELOPING` / `VALUE_AREA` / `VOLUME_PROFILE` matches |
|---|---|---|---|
| `booksmart-booksmart-1` | 96 | `LOG_FORMAT`, `PATH` | none |
| `booksmart-booksmart-es-1` | 95 | `LOG_FORMAT`, `PATH` | none |
| `booksmart-booksmart-nq-1` | 95 | `LOG_FORMAT`, `PATH` | none |

The override variable is `VOLUME_PROFILE_DEVELOPING_VA_ENABLED`
(`tests/test_config_env_aliases.py:102`), which the match pattern covers twice over, so the empty
result is a real absence rather than a wrong key. All five templates still carry
`developing_va_enabled: false`. **Applied:** C-037 moves from partially verified to verified, and
the outstanding re-run is struck from the row.

This does not put the fact into a chapter. It is platform state, and section 6 above applies to it
in the same way. What belongs to the trader is the consequence, which is arithmetic rather than
configuration: a session-to-date value area widens as the session ages, so "outside value" is a
stricter test at 15:00 than at 10:00. Phase 3 teaches that; it does not teach the flag.

## 8. Two of `cpc-assessment.md` §6's four actions are complete

Recorded so the section is not read as an open list.

| Action | State |
|---|---|
| 1. CPC modernization is an interview, not an edit | **Partly done.** C-017 answered 2026-08-11; C-019 still open. The remaining Positioning and Confirmation one-liners are still one-liners |
| 2. Weekly Context needs a measurement pass, and it is cheap | **Done 2026-08-04.** C-014 not supported, C-015 confounded, C-016 killed |
| 3. The timing study has two rival hypotheses to test | **Done.** The killzone boxes are removed from the manual and neither timing system entered as fact |
| 4. Positioning and Confirmation must be sourced from the specialist docs plus the interview | **Standing.** Still the right instruction |

## 9. Checked and found clean

- **The zip the operator handed over on 2026-08-11** is the same Weekly Context page we already
  hold. Extracted and diffed against `sources/cpc/04-context-weekly.md`: 519 lines each, identical
  apart from a byte-order mark. No new source material arrived, and phase 4's seed is the file in
  the repo.
- **The stale premise is confined to one sentence in one source.** A search of the whole `sources/`
  tree for a model addressing the operator about his own practice returns only the three copies in
  section 1.
- **`framework-mining.md` and `cpc-vs-formalized-frameworks.md`** carry no statement resting on the
  corrected premise.
- **`03-context-sr-analysis.md`** is unchanged in status: third-party retail material from
  forexbee.co, recorded as a source and driving no chapter (C-020).

---

## What phase 3 inherits, and it is more than expected

Not staleness, but it came out of this pass and it changes how phase 3 should be planned.

The value and volume-profile material the v2 rewrite deleted is **already registered**. C-042 holds
the auction spine, C-043 holds excursion against migration as a definition, and C-037 holds the
widening artefact. All three cite `chapters/archive-v1/` as their source, which is where the
teaching went when v2 kept the findings and dropped the explanation.

So phase 3 is mostly a restoration against existing rows rather than a run of new claims. What looks
genuinely unregistered is the plain vocabulary: the point of control, the value area high and low,
and high and low volume nodes as definitions in their own right. Those need rows. The claims they
support already have them.
