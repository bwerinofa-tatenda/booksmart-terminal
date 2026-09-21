# Volume profile specialist upgrade from the practitioner corpus

## STATUS

- **STATUS:** Research phases 1 and 2b RUNNING, approved by the operator 2026-09-21. The
  implementation hold is unchanged: no edit to `skills/`, `config/`, `src/` or `tests/` until the
  operator says go. VIX is deferred with a trigger (D577, section 9).
- **LAST UPDATED:** 2026-09-21, at the phase 3b close.
- **DONE:**
  - Corpus census, body-text check, model routing probes, code map. No repo file changed by them.
  - Rulings recorded in `tasks/operator-rulings.md` (2026-09-21, volume profile specialist).
  - Plan opened, `0411b815`.
  - Capture-model check: Sonnet, GLM and Muse scored against upscaled ground truth, section 4.
    All outputs under `D:\vpx-work\h2h\`.
  - Three-model scoring folded in, `30f71105`.
  - Premise 12 REFUTED. The developing value area is on, not off; premises 12, 12a to 12d and
    section 3 corrected, and `docs/mech-dimension-feasibility.md` section 5 marked stale.
  - Muse parallel throughput measured: 6 legs in 223 s, 12 legs in 239 s, no refusals. Section 7.
  - Ruling of 2026-09-21 on misreadings folded into OPEN item 2 and phase 2b.
  - OPEN items 1 to 4 answered by the operator, 2026-09-21. Section 8.
  - Phase 1 CLOSED: 1,271 of 1,271 bodies in `docs/volumeprofiledocs/text/`, 0 errors, all
    public. The 371 extra posts are weekly plans, recaps and pre-2023 plans; the FAQ is not
    fetchable (section 9).
  - Phase 3a CLOSED: 43,759 sentences to 21,150 templates, `D:\vpx-work\templates.tsv`. Section 10.
  - VIX deferred with a trigger, D577, `dbf4678d`. CONTRACT frozen 2026-09-21.
  - Phase 3b CLOSED: concept register v1, `tasks/vp-concept-register-2026-09-21.md`. 72 concepts
    in 8 families, residual 2,191 sentences (5.0%). Section 11.
  - Contract check 5 met: 65 posts read in full by the main thread (53 stratified, then the 12
    unread posts with the most residual sentences, `D:\vpx-work\sample\picked2.txt`). The second
    read was aimed at where a missed concept is most likely. It found no new concept and nine
    nuances to fold into existing statements in register v2 (section 11).
- **RUNNING (one background job; the harvest is PAUSED, and both resume by rerunning the command):**
  - **Muse throttles above 12 concurrent legs, measured 2026-09-21.** The harvest's 3 legs on top
    of the capture's 12 made 15. The opencode log then shows 26 `Rate limit exceeded` errors from
    09:54Z to 09:58Z, and no capture finished for 8 minutes. A throttled leg does not exit; it
    retries in silence, so `capture_run.py`'s stop-on-refusal never fires. The harvest was stopped
    at 3 of 15 batches (01, 02, 04 valid) to return to 12. Rerun it only while the capture is not
    running, or lower the capture's width first. The total across all Muse jobs stays at 12.
  - Phase 3c harvest, PAUSED: `python D:\vpx-work\harvest_run.py 3` (Muse through opencode, 3 wide, 15
    batches of 150 sentences). Inputs `D:\vpx-work\harvest\in_NN.tsv`. The brief and the
    codebook sit in the same directory. Outputs `D:\vpx-work\harvest\muse\out_NN.tsv`, log `D:\vpx-work\harvest\harvest_log.jsonl`.
    A batch is accepted only when its line numbers equal the input's; a rejected reply is kept as
    `in_NN.raw.txt`. To see how far it got: `ls D:\vpx-work\harvest\muse`. One GLM test batch
    (`D:\vpx-work\harvest\out_01.tsv`, through Cline) is an agreement check and nothing more; the
    operator asked for Muse as the bulk model.
  - Phase 2b block 1: `python D:\vpx-work\capture_run.py 399` (Muse, 12 wide, stride order so the
    first 411 images span all years). Output `docs/volumeprofiledocs/capture/`, log
    `D:\vpx-work\capture_log.jsonl`. Smoke run was 12 of 12. It stops itself on a refusal.
    At the phase 3b close the log read 232 ok and 1 failure (an empty reply, not a refusal; a
    rerun retries it).
- **NEXT:** phase 3c. Harvest `D:\vpx-work\unmatched.tsv` (2,191 sentences) with a cheap model run
  from `D:\vpx-work`: each sentence gets a register id, or NEW, or INSTANCE. The G1 census is
  DONE (`D:\vpx-work\pivot_census.py`, result in the register: the three static profile levels
  supply 10.1% of 734 typed pivots). Still to do: adjudicate the harvest's NEW and NUANCE rows
  into register v2. When capture block 1 exits, report the callout saturation curve. Then finish
  the harvest alone (12 batches, `python D:\vpx-work\harvest_run.py 6`), and only after it exits
  rerun `python D:\vpx-work\capture_run.py 1643` for the rest.
- **DECIDED:** see section 2.
- **OPEN:** none for the operator. Section 8 item 5 is mine, for phase 5.

## CONTRACT

**FROZEN:** 2026-09-21. The operator answered the four open items that day; counts below are measured.

**Deliverables**

1. The whole corpus captured as text, once: 1,271 post bodies (900 daily plans, plus 371 weekly
   plans, recaps, and pre-2023 plans), plus the annotations on 1,643 chart images, in an untracked
   store under `docs/volumeprofiledocs/`.
2. A deduplicated concept register: every distinct concept, rule and heuristic the author uses,
   each stated once, with a count of how often it recurs and the dates of its clearest examples.
3. A product-agnostic doctrine document written from the register, for GC, ES, and NQ.
4. A gap analysis of that doctrine against what BookSmart computes and decides today. By the
   operator's instruction it also evaluates the weaknesses of the whole current approach
   (specialists, briefs, signals, and anything else this work touches) that the work could
   resolve, and it ranks what gets upgraded.
5. An upgrade design with options and tradeoffs, returned to the operator.

**Checks that decide done**

- Every post in the archive has a body file, or a recorded reason why not. Count matches 1,271.
- Every image has a capture record, or a recorded reason why not. Count matches 1,643.
- Every sentence of analysis prose is accounted for: mapped to a register entry, or listed as new,
  or listed as instance narration. The accounting is mechanical, so a miss is visible.
- The new-concept rate per month of corpus is reported, so "we have all of it" is a curve and not
  a claim.
- A 5% random sample of posts is read in full by the main thread and compared with the harvest.

**Anti-goals**

- No edit to `skills/`, `config/`, `src/` or `tests/` before the operator's go-ahead.
- No ES price level is carried into the doctrine as knowledge. Levels are examples.
- No verbatim corpus text in a tracked file beyond short quotations. The content is the author's.
- No practitioner rule is labelled *measured*. It is *convention* until our own tape tests it.
- No repo content, and nothing from `.env*`, goes to a third-party model. Legs on GLM or Muse run
  from `D:\vpx-work`, outside the tree.

## Premises

| # | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| 1 | The corpus is 902 posts and 1,643 PNG images with no text files | measured | `docs/volumeprofiledocs/README.md`; `index.json` record count | 2026-09-20 |
| 2 | Every sampled post is public and its API body holds 645 to 871 words of real text | measured | `python D:\vpx-work\check_body.py`: 4 posts spread over 2023 to 2026, all HTTP 200, `audience: everyone` | 2026-09-21 |
| 3 | The body text contains the image's prose panel word for word, plus material the image lacks (level ladders with reasons, VIX rules, roll practice, the no-chase rule) | observed | Read of `D:\vpx-work\body_2026-09-18.txt` beside `2026-09-18_..._img2.png`; two posts compared, not 902 | 2026-09-21 |
| 4 | All 1,271 archive posts are public, and all were fetched | measured | `D:\vpx-work\fetch_log.jsonl`: 1,271 rows, 0 errors, every `audience` is `everyone`. The README's 902 is wrong; `index.json` holds 900 distinct slugs | 2026-09-21 |
| 5 | Kimi K3 is unavailable on both routes | measured | opencode Zen: `CreditsError: No payment method`. Cline: `Insufficient balance ... $-0.02` | 2026-09-21 |
| 6 | GLM 5.3 Flash through Cline reads images and costs $0 | measured | One image, 70 s, 34,034 input tokens, `D:\vpx-work\probe\cline2.jsonl` | 2026-09-21 |
| 7 | A single vision pass misreads small text. GLM: 5 defects on one image. Sonnet: a direction flip (OTFD read as OTFU), a wrong acronym, 12 wrong table cells | measured | Section 4, each defect checked against a 3x upscaled crop | 2026-09-21 |
| 8 | The same small text is fully legible after a crop and 3x upscale | measured | `D:\vpx-work\h2h\crop_table.png`, `crop_fields.png`: all 48 table cells and the status block read with no doubt | 2026-09-21 |
| 9 | All three models transcribe free-text callouts verbatim | observed | 34 of 34 across Sonnet (3 images), GLM (2) and Muse (1). Small sample | 2026-09-21 |
| 9a | GLM fabricates small numbers without flagging them and cannot finish the context plan layout | measured | Section 4: 29 of 48 table cells wrong with no `[?]`; no output in two attempts on the 434 KB image | 2026-09-21 |
| 9b | Muse reads an image in 114 s at $0 and flags most of what it cannot read | measured | One image, `D:\vpx-work\h2h\out-muse-1.md`. Rate limits under parallel legs are **not measured** | 2026-09-21 |
| 10 | In production the VP dimension never reports a state. `classify_volume_profile` returns a DEFER on every path | measured | `src/booksmart/ai/mech_dimensions.py:953-983` | 2026-09-21 |
| 11 | VP is not a votable dimension in fusion | mechanism | `src/booksmart/ai/specialists/fusion.py:31`, `:311-360`, read in part | 2026-09-21 |
| 12 | ~~The developing value area is off in production, so the prompt's primary source is all `None`~~ **REFUTED 2026-09-21.** The developing value area is ON, on all three products, since 2026-08-21 | measured | `developing_va_enabled: bool = True` at `indicators/volume_profile/config.py:46`; `developing_va_enabled: true` at `config/templates/gc-default.yaml:66`, `es-draft.yaml:83`, `nq-draft.yaml:83`. D339 (F8a) reversed T16/D202 | 2026-09-21 |
| 12a | `classify_volume_profile` still defers on every path, and with the window on the reason is `developing_va_unimplemented` rather than `developing_va_disabled` | mechanism | `ai/mech_dimensions.py:953-983`. D339: "the window is on, the classifier still DEFERs, and only the `failure_class` moves." The rule is F8b, unbuilt | 2026-09-21 |
| 12b | `docs/mech-dimension-feasibility.md:296-337` is stale. It says VP is "NOT COMPUTABLE as configured" on the strength of `developing_va_enabled: bool = False`, which stopped being true a month before that section was read here | observed | Read against `config.py:46` | 2026-09-21 |
| 12c | The developing levels are not inert. Construction registers `developing_poc` / `vah` / `val` as level candidates and `_recipe_stops` reads `required_stop` off every candidate, so the window moves the stop a trader acts on | mechanism | D339 blast-radius note, `indicators/volume_profile/construction.py` | 2026-09-21 |
| 12d | How often the developing levels win candidate selection, and therefore the size of that stop change, is unknown | **not measured** | D339 records it as not measured and it has not been measured since | |
| 13 | Findings in production are mechanical, so `skills/specialists/volume_profile.md` does not drive them | **not measured** | From memory (`provider='mech'` since 09-01) and ruling 2026-09-07. Whether any live path still loads the file is OPEN item 5 | |
| 14 | A three-image Sonnet leg cost 169,084 subagent tokens | measured | Task usage line of the leg | 2026-09-21 |

## 1. What the corpus is

One author, one method (volume profile, market profile, delta), one instrument (ES), one post per
trading day. The first post is dated 2023-01-19 and the last 2026-09-18. Each post has a prose plan and one to three charts:

- **Context plan.** A multi-day TPO and volume profile chart. The prose panel on its left repeats
  the post body. The chart carries the labels that matter: structure callouts (poor structure,
  double distribution trend day, true gap filled), the level ladder, and the daily, weekly and
  monthly auction status.
- **Intraday review.** Price against the planned levels, often with a cumulative delta pane or a
  VIX pane, and short callouts ("Aggressive sellers step in").
- **Footprint.** Bid and ask cells with a delta summary table.

The post body refers to its charts ("see Figure 1"), so the prose explains the pictures.

## 2. DECIDED

- **The prose comes from the post body, not from OCR.** Premises 2 and 3. It is exact, free, and
  it holds more than the images do. This removes vision from the largest part of the job.
- **Vision captures what only the image holds:** chart type, callouts, and what each callout
  points at. It does not bulk-transcribe price scales or tables. Those numbers are instances, not
  doctrine, and they are exactly where both models failed (premise 7).
- **Small text that does matter is cropped and upscaled first** (premise 8). The status block on a
  context plan is the known case. A deterministic crop costs nothing and removes the error.
- **Repetition is removed mechanically before any model reads the text.** Exact paragraph hashes
  drop boilerplate. Number-normalised sentence templates (digits replaced, then hashed) collapse
  "Break and hold above N would target N / N / N" into one template with a count.
- **The doctrine is product-agnostic** (ruling 2026-09-21). Anything tied to an ES-only
  instrument gets a per-product treatment in the gap analysis.
- **Third-party legs run from `D:\vpx-work`.** The corpus is public text; the repo is not.
- **A practitioner rule enters as *convention*.** The gap analysis marks which rules our stored
  tape can test.

## 3. What "the VP specialist" is today

This decides what an upgrade can mean, so it is stated before the pipeline.

- `skills/specialists/volume_profile.md` is a 114-line prompt: map first, trigger second, three
  states (CONTINUATION, REVERSAL, BALANCE) read off the developing value area.
- In production the dimension is mechanical, and its classifier is a stub that always defers
  (premise 10). It reports BALANCE, degraded, with no level, on every cycle.
- **The input is present. The rule is not.** The developing value area was switched on for all
  three products on 2026-08-21 (D339, reversing T16/D202), so `developing_value_area_low`,
  `developing_value_area_high` and `developing_poc` are computed and reach the prompt context and
  signal construction. The classifier defers anyway, because no rule was ever written to read
  them: F8b. So the deferral is a missing 20-line function, not a missing feed, and the corpus is
  the material that function has been waiting for. This corrects an earlier reading of
  `docs/mech-dimension-feasibility.md`, which is stale on this point (premises 12, 12a, 12b).
- VP does not vote (premise 11). Its levels still reach signal construction and the prompt
  context through `VolumeProfileTracker.get_state`: POC, value area, HVN and LVN, prior day,
  naked prior POCs.
- So the corpus's vocabulary is mostly absent from the system, not merely from the prompt: one
  time framing, N-day balance, day types, single prints, poor highs and lows, excess, spike base,
  multi-day VPOCs, weekly pivots and extremes, overnight inventory, gap rules, target ladders.

An upgrade that edits only the prompt would change a file that production findings do not read.
That is OPEN item 1.

## 4. The capture-model check (operator request, 2026-09-21)

Three images, one prompt (`D:\vpx-work\h2h\extract-prompt-v2.md`), two blind legs. Ground truth is
my own reading, with every disputed cell settled on a 3x upscaled crop.

| Item | Truth | Sonnet 5 | GLM 5.3 Flash | Muse Spark 1.3 |
|---|---|---|---|---|
| Context plan: 11 structure callouts | verbatim | 11 of 11 | no output, twice | 11 of 11 |
| Context plan: status block | WEEKLY is **OTFD**, low 7575, monthly ends 7542.75 | wrote **OTFU**, unflagged | no output | OTFD right; 7675 and 7642.75 wrong, unflagged |
| Context plan: target ladder | 7 upside values | all 7 right | no output | 2 wrong, 1 dropped, unflagged |
| Context plan: level names | DAILY **NVPOC** | wrote HVPOC, unflagged | no output | `[illegible]`, honest |
| Context plan: zone and callout placement | POOR STRUCTURE near 7636 to 7668, on the 9-16 session | wrong price band | no output | wrong session |
| Context plan: author's name | Smashelito | "Smashlito" | | right |
| Intraday: 8 level prices | ONH 7689.25, VWAP 7672.32 | 8 of 8 | 6 of 8, unflagged; 7689.85 again, and the VWAP snapped onto the tick grid | not run |
| Intraday: 8 delta values | see image | 8 of 8 | 8 of 8 | not run |
| Intraday: callout | "Aggressive sellers step in" | verbatim | verbatim | not run |
| Footprint: table, 48 cells | see crop | 36 right, 2 wrong unflagged, 10 wrong but flagged `[?]` | 19 right, **29 wrong, none flagged**, one row label invented | not run |
| Footprint: invented levels | none | none | three (5215.00, 5194.50, 5193.50) | not run |
| Wall time per image | | about 3 min in a 3-image leg | 146 to 244 s; the context plan timed out at 240 s | 114 s |
| Cost | | 169K tokens of plan usage for 3 images | $0, daily limit | $0 |

GLM was first given all three images in one brief. It looped for 17 minutes, re-reading the first
image, and wrote nothing, so it was killed and re-run one image per call. Logs:
`D:\vpx-work\h2h\glm.jsonl`, `glm-1.jsonl` to `glm-3.jsonl`, `out-glm-2.md`, `out-glm-3.md`,
`out-muse-1.md`.

**Reading.** All three models get the words right: 34 of 34 callouts verbatim across the runs.
All three misread small digits. What separates them is honesty. Sonnet and Muse mark doubt;
GLM states wrong numbers with full confidence, and the tick-grid hint made it "correct" a true
VWAP of 7672.32 to 7672.25. The defects are a resolution problem, since every disputed character
is plainly legible once cropped and upscaled (premise 8). So the fix is in the pipeline and not in
a bigger model, and the pipeline in section 5 asks no model for small numbers at all.

## 5. Pipeline

| Phase | What | Who | Output |
|---|---|---|---|
| 1 | Fetch 902 post bodies from the public API. One request per second, resumable, idempotent. Keep figure positions as `[FIGURE n: file]` markers | script, no model | `docs/volumeprofiledocs/text/` (untracked) |
| 2a | Layout census: image sizes and aspect clusters, a few samples per cluster viewed in the main thread | script, Fable | chart-type map, crop boxes per layout |
| 2b | Image capture: chart type, callouts, what each points at, visual structure. Status block via crop. Twelve legs wide, in blocks of about 200, stopping on the first refusal | Muse (OPEN 2) | `docs/volumeprofiledocs/capture/` (untracked) |
| 2c | Resolution pass over every `[?]` and `[illegible]` the capture left, under the ruling of 2026-09-21. A number is settled from the post's own body text first, then from a 3x upscaled crop, and only a crop goes to a stronger model | script, then Sonnet on crops | resolved capture, dispute log |
| 3a | Mechanical dedup: paragraph hashes, number-normalised sentence templates with counts | script | template table |
| 3b | Codebook v1 from a stratified sample of about 40 posts, read in full | Fable, main thread | concept register v1 |
| 3c | Harvest, one leg per month: each remaining sentence tagged with a register id, NEW (quoted with its date), or INSTANCE | cheap model | per-month tag files |
| 3d | Adjudicate NEW after each year of corpus, grow the register, plot new concepts per month, audit 5% of posts in full | Fable, main thread | register v2+, saturation curve |
| 4 | Doctrine document, product-agnostic. Each rule carries its count and its example dates | Fable, then the operator reads it | `docs/vp-doctrine-2026-09.md` (tracked) |
| 5 | Gap analysis: doctrine against indicator, mech, construction and prompt layers, with data limits | Fable, code map by a subagent | `docs/vp-gap-analysis-2026-09.md` (tracked) |
| 6 | Upgrade design: options and tradeoffs | Fable, returned to the operator | this file |
| STOP | Go-ahead | operator | |

Every leg's brief carries the two standing clauses: write the report as it goes with a STATUS
block, and name the other legs' report paths while forbidding reading them. Dispatches are logged
in NEXT in the turn they happen.

**Why 3c tags every sentence.** A harvest leg that misses a new idea fails silently. If every
sentence must land in one of three bins, a miss shows up as a sentence in the wrong bin, and the
5% audit can find it.

## 6. Known data limits the gap analysis must carry

From memory and earlier diagnoses, not re-measured here: `public.trades` has permanent RTH holes;
`minute_bars` pools history and live rows and holds one contract; a contract roll contaminates
pooled history, and the author does not back-adjust either; the quarterly expiry froze ES and NQ
on 2026-09-18.

## 7. Risks

- **Silent recall loss in the harvest.** Covered by sentence-level accounting and the 5% audit.
- **Layout drift over 3.7 years.** Crop boxes are per layout cluster, from the census.
- **GLM's daily limit.** It is account-wide and shared with implementation legs of other sessions.
- **Plan usage.** A Sonnet leg re-sends about 30K tokens of project instructions per turn
  (premise 14). Batching 12 to 15 images per leg amortises it; it does not remove it. All 1,643
  images at 12 per leg is about 137 legs. The cost of a leg at that batch size is not measured, so
  phase 2b opens with a one-leg pilot that measures it before any bulk run.
- **Muse under parallel load. Measured 2026-09-21, and it removes this risk for a burst while
  leaving one open.** Six concurrent legs finished in 223 s, six outputs of six. Twelve concurrent
  legs finished in 239 s, twelve of twelve, with no rate-limit, quota, or credit error on any leg
  and no drop in record quality. So the wall clock is set by how many processes this host runs,
  not by the serial 114 s: at twelve wide the amortised cost is about 20 s an image and 1,643
  images is roughly **9 hours**, against 52 hours serial. What is still unmeasured is a
  **sustained daily cap**, which a 12-leg burst cannot see; phase 2b therefore runs in blocks of
  about 200 images and stops on the first refusal rather than assuming none exists.
- **A rule that reads well and tests badly.** Every rule is *convention* until measured.

## 8. Open items

**ANSWERED 2026-09-21, all four.** Item 1: the gap analysis ranks them, and the operator widened
its scope to the weaknesses of the whole current approach (specialists, briefs, signals, anything
touched) that this work could resolve. Items 2, 3, and 4: my recommendations, which the operator
took. The text below is kept as the record of what was asked.

1. **What is being upgraded?** (a) the prompt only, which production findings do not read;
   (b) the mechanical VP classifier, which is a stub today; (c) new computed structure (one time
   framing, balance, day type, single prints, multi-day VPOCs) feeding levels and targets;
   (d) the narrative brief. My recommendation is to let the gap analysis rank them, and to expect
   the answer to be b and c, with the prompt rewritten last from the same doctrine.
2. **Capture model for phase 2b. Narrowed by the ruling of 2026-09-21** (*"misreadings are fine as
   long as we can resolve it using the stronger model once the images are read"*), which sanctions
   a cheap bulk pass with a stronger second reader, so the question is no longer which single
   model is most accurate. **Muse for the bulk pass, and it is now the recommendation rather than
   one of two.** It is free, got every callout verbatim, spelled the author's name right where the
   other two did not, marks what it cannot read, and runs twelve wide with no refusal (section 7).
   Resolution happens after the pass, not during it: every `[?]` and `[illegible]` is a queued
   crop, and a number is taken from the post's own text or from a 3x upscaled crop rather than
   from a second opinion on the same unreadable pixels, because the defect is resolution and a
   stronger model reading the same blur produces a confident wrong answer instead of a flag.
   **GLM stays out for vision under the ruling as well, and this is the one place the ruling does
   not reach:** it states wrong numbers with *no* flag, so its errors are not locatable afterwards
   and a resolution pass has nothing to aim at. It remains available for the text harvest in phase
   3c. Kimi is unavailable (premise 5). Sonnet's role shrinks to the disputed records plus a 5%
   blind audit, which is what makes the plan-usage arithmetic in section 7 stop mattering.
3. **Image coverage.** Full pass over 1,643 images, or stop when the callout vocabulary
   saturates. I recommend the full pass on a free model, with the saturation curve reported at
   25% so you can stop it.
4. **Weekly plans and the FAQ.** The daily posts lean on the Weekly Plan (weekly extremes,
   auction status, balance ranges) and on the author's VIX instructions. Neither is in the folder.
   I recommend fetching them as text under the same personal-study terms. About 190 posts.
5. **Does any live path still load `skills/specialists/volume_profile.md`?** Not a question for
   you; it is mine to measure in phase 5. Listed so premise 13 is not read as settled.

## 9. VIX (operator question, 2026-09-21): deferred with a trigger, D577

The evaluation and its evidence are the D577 row in `docs/work-inventory.md`. In short: the
corpus uses VIX in every post, but as a cross-market confirmation of a level break and never as a
risk measure; BookSmart's order-flow dimensions already fill that role from the traded
instrument's own tape; the author's two daily VIX levels are hand-picked with no stated rule;
and the instrument is not product-agnostic. No feed is built. The concept (confirmation, and
non-cooperation as a fade setup) stays in the doctrine as *convention*, and the gap analysis maps
it onto the existing dimensions. The harvest treats the four VIX boilerplate sentences as one
template with a count, not as 3,600 sentences.

| Premise | Label | Evidence | Date |
|---|---|---|---|
| VIX appears in 398 of the first 398 bodies, as four recurring sentence templates | measured | template count over `docs/volumeprofiledocs/text/`, numbers normalised to N | 2026-09-21 |
| No code path reads VIX today | measured | `rg -i vix src/` returns nothing | 2026-09-21 |
| No post body states how the two daily VIX levels are derived | observed | 407 distinct templates scanned by count; the FAQ is not yet fetched, and is the D577 reopen trigger | 2026-09-21 |
| The two daily VIX levels are support and resistance the author marks on the VIX chart itself | observed | 991 VIX templates in `D:\vpx-work\templates.tsv`; the recaps say "VIX hitting resistance at N" and "VIX opening below its support level at N". None states a derivation | 2026-09-21 |
| The FAQ cannot be fetched | measured | `smashelito.com` is a 2.5 KB landing page with no VIX mention, and `/faq` answers 404. So D577's FAQ trigger is closed; its gap-analysis trigger stands | 2026-09-21 |

## 10. Phase 3a result: the mechanical dedup (2026-09-21)

`python D:\vpx-work\dedup.py`, output `D:\vpx-work\templates.tsv`. 43,759 sentences reduce to
21,150 number-normalised templates. The top 10 templates cover 17.3% of all sentences, the top 50
cover 38.6%, and the top 1,000 cover 53.1%. 19,756 templates occur once (45.1% of sentences), and
those are mostly session narration. So the codebook in phase 3b is written against the top 1,000
templates, which a main-thread read can cover, and the phase 3c harvest is sized at about 20,000
single sentences for the cheap model.

## 11. Phase 3b result: concept register v1 (2026-09-21)

The register is `tasks/vp-concept-register-2026-09-21.md`. The route changed from the one section
10 planned, because reading 1,000 templates costs more main-thread tokens than it needs to and
sees only the repeated half of the corpus. What ran instead, all scripts under `D:\vpx-work`:

1. `terms.py` mined the vocabulary outside the boilerplate: 4,254 terms found in 8 or more posts.
   New terms by first-seen half-year run 1,002, 1,540, 666, 461, 244, 184, 106, 46, 5 from 2022H2
   to 2026H2. The vocabulary has stopped growing.
2. `sample.py` drew a stratified sample of 53 posts (seed 21, 19,204 words with boilerplate
   removed). The main thread read all 53 in full. They count toward contract check 5, which needs
   64.
3. `register_spec.py` holds the 72 concepts, each with a product-agnostic statement and a match
   pattern. `register_count.py` counts them over all 1,271 posts, and `register_render.py` writes
   the tables.

| class | sentences | share |
|---|---|---|
| Boilerplate that states a register concept | 14,725 | 33.7% |
| Boilerplate that states none | 4,861 | 11.1% |
| Other prose that matches at least one concept | 20,447 | 46.7% |
| Other navigation, titles, contract notices | 1,535 | 3.5% |
| Residual | 2,191 | 5.0% |

So the phase 3c harvest input is 2,191 sentences and not the 20,000 that section 10 sized. The
residual share of non-boilerplate prose is flat across the nine half-years (7.2% to 13.6%, with
no upward drift), which agrees with the vocabulary curve.

**What this does not show.** A pattern match says a sentence uses a known concept's vocabulary.
It does not prove the sentence carries nothing else. The harvest, the 11 further full reads, and
the image callouts from phase 2b are the three tests of that, and the register stays v1 until
they are done.

**Second full read, 12 posts, chosen by residual count.** No new concept. Nine nuances, each
to be folded into an existing row in v2:

| row | nuance the statement lacks |
|---|---|
| F10 | Positions are flattened before a major release, because a reaction in thin liquidity can run past every target |
| F2, H2 | Weak longs, not strong sellers, are the likely cause of a liquidation break that stops at an obvious visual reference. The same holds when it fills poor structure only in part while weakness is confirmed |
| F3, H4 | Resting liquidity is not support on its own. The reaction decides, and the pullback after the first bounce is where it shows |
| A2 | When short-term value sits above price, the absence of initiating sellers is enough to bring in responsive buyers |
| C1, C5 | A break against the broader tone fails more often. Inside a balance the first guideline is to fade the extremes |
| D (high volume node) | Directional moves often start from a node where short-term and medium-term value coincide |
| B1, B2 | A month that closes against the run puts the monthly bar back in balance until the range breaks. The author says others count it differently |
| D8 | Several daily closes or daily lows clustered at one price mark a short-term reference (4 posts) |
| H5, G3 | No interest in longs is not a reason to look for shorts |

The early posts also give the chart legend that phase 2b needs: yellow levels are the intraday
targets, and white levels are references outside them.

The main finding for phase 5 is in the register's last section. The method is a procedure: state
each timeframe, rank the references that earlier sessions left, choose one pivot, test acceptance
against rejection, then apply the conditional rules. The static profile levels that our VP
dimension carries today are one input to the second step.
