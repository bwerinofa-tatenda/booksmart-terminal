# F1: draft replacement prose for the trader_expert flow contract

Written 2026-08-17 to close the Fable council leg's MAJOR-1. **Nothing here is applied.**
The wording of model-facing doctrine is the operator's call, so this exists to make that
call one word instead of a sprint.

`skills/gc/trader_expert.md`, `skills/es/…` and `skills/nq/…` lines 53-69 are
**byte-identical** across all three products (verified by hash), so one decision lands in
three files.

## What is wrong today

`694dda7` changed the panel so a healthy leg reading NEUTRAL abstains rather than vetoes.
The skill still teaches the repealed rule, against the exact panels the code now flips:

- `:62` "That is **neither disagreement** … **nor coherence**" and "renders as
  `agreement="EMERGING" advisory="true" vote="+0"`". Under the live flags that shape now
  renders `agreement="COHERENT" vote="+1"`.
- `:65` "**It is NON-COUNTING** … Do not promote it to a confirmed Flow vote however clean
  the leading leg looks".
- `:66` "**Alone it is a WAIT**".
- `:68` "**Exhaustion is already filtered out for you.** If SVI were ABSORBING the code
  would suppress EMERGING". This one is now simply false on the live path, and it is the
  worst of the four because it tells the model not to perform a check that nothing else
  performs.

The same prompt also carries "the panel is the SOLE votable ledger", so the model is told
to trust a ledger that contradicts its own instructions. Dormant on the mech candidate
path, live on the LLM fallback that `orchestrator.py:3028-3030` makes the designed
behaviour of every failed mech build.

A second thing the rewrite has to absorb: **with both flow flags off, which is production,
EMERGING is now unreachable**. A lone directional leg is COHERENT before the EMERGING
branch can see it. So the section cannot simply be corrected in place; it has to become
conditional on a label the model may never be shown.

## The one decision this needs

The exhaustion sentence forks, and the fork is MINOR-2 from the Fable leg, which the Opus
leg independently raised as its candidate MAJOR. Flags off, `svi LONG state=ABSORBING` +
healthy flat CVD is now COHERENT +1, where before F1 it was INCONCLUSIVE at every flag
setting. The suppression that used to catch it lives inside the EMERGING branch, which the
live flags never execute.

**Option A, fix it in code (my recommendation).** Suppress the COHERENT arm when the lone
directional leg is exhausted, so the guarantee `:68` already makes stays true. Reasons: the
promise was made to the model precisely so it would not have to re-derive the check; the
reversal gate (`mech_directive.py:437`) and R3 (`:533`) already read ABSORBING as reversal
risk, so the system elsewhere agrees this shape is not a continuation; and it moves in the
conservative direction, producing fewer COHERENT panels rather than more. Cost: one arm,
one test, and it is a behaviour change beyond what was ruled on 2026-08-17, which is why it
is yours and not mine.

**Option B, fix it in prose.** Delete the promise and teach the model to check `state`
itself on every COHERENT panel. Cheaper to land, but it adds a step to the model's job on
the fallback path and leaves the mech path relying on R3 alone.

Both options use the same draft below; only the bracketed sentence changes.

## Draft replacement, lines 53-69

### Collapsing the Flow vote (do this first, every time)

Take the aligned direction of {SVI `flow_regime` TRENDING_/DRIFT_ sign, Delta sign on the
session-relevant timeframes}.

- If they all point the same way, Flow vote = that direction (**still ONE vote**).
- If **one leg is directional and the other is NEUTRAL or absent**, Flow vote = the
  directional leg's direction (**still ONE vote**). A leg with a healthy read and nothing
  to say **abstains**; it does not veto. This is the same answer whether the quiet leg is
  absent or present-and-flat, because those are two spellings of the same silence.
- If they **disagree among themselves**, Flow vote = **0 / NEUTRAL**. Internal flow
  disagreement is itself early-divergence information (see WAIT_FLOW_DISAGREE).
- A **degraded** leg is not an abstention. If any present leg is degraded the Flow vote is
  0: no usable read is not the same as nothing to say, and you cannot tell which it was.
- If **every** present leg is flat, Flow vote = 0. Silence from all of them is not a
  direction.
- Flow only votes at all if SVI is past `WARMING_UP` (5 or more buckets in this prompt).
  Otherwise Flow vote = 0 (never a vote, see the data-quality gates).

**One directional leg is a real vote, and it is still exactly one vote.** It counts 1
toward `dimensions_aligned` like any other dimension. It does not count double for being
clean, and it does not become two dimensions because two legs were looked at.

### The EMERGING flow lean (advisory, never a vote)

**You will not normally see this label.** It is rendered only when both flow-emerging flags
are enabled, which is not the default configuration. Under the default, a lone directional
leg is a COHERENT vote as described above. Everything in this section applies **only** when
the panel actually carries `agreement="EMERGING"`; if it does not, ignore the section.

When it is rendered, `<flow_vote agreement="EMERGING" advisory="true" vote="+0"
direction="...">` marks a lone directional leg that the configuration has deliberately
chosen to treat as anticipatory rather than confirmed. Read it as **anticipatory context,
never confirmation**:

- **It is NON-COUNTING.** `vote="+0"`, the FLOW dimension stays **0**, and EMERGING adds
  **nothing** to `dimensions_aligned`. Do not promote it to a confirmed Flow vote however
  clean the leading leg looks.
- **It can support, never carry.** An EMERGING lean may back a **LOW-tier** emission **in
  its own direction** only when an INDEPENDENT confirmed dimension plus a named trigger
  anchor already clear the bar (obey the **## LOW Tier Emission Profile**). It corroborates
  a `<hunt_directive>` armed the same way. **Alone it is a WAIT.**
- **Direction-check it against the macro bias** like any lean. An EMERGING read *against* a
  still-holding bias is not a reversal, it is a WAIT (GATE 1).
- [**OPTION A wording:** **Exhaustion is already filtered out for you**, on this label and
  on a COHERENT vote alike. If SVI is ABSORBING the code suppresses both, so a lean that
  reaches you is *not* exhausted, which is a reason to start hunting the direction rather
  than to fire.]
  [**OPTION B wording:** **Check exhaustion yourself.** The code suppresses this label when
  SVI is ABSORBING, but it does **not** suppress a COHERENT vote on the same shape. On any
  flow vote carried by a single directional leg, read that leg's `state`: ABSORBING is a
  late lean, not an early one, and it is a WAIT rather than a continuation.]
- **Temper an aged cue.** The panel is generated hourly and reused across the 10-minute
  slots. Read its age from the `<specialist_panel generated_at="...">` attribute and the
  `<panel_age minutes="N"/>` line when present. An EMERGING "start hunting" cue older than
  about 20 minutes should be re-confirmed against the live flow legs in `<evidence_only>`
  before you begin hunting. This tempers the ADVISORY cue only; the counting contract is
  unchanged and the panel remains the sole votable ledger.

## Landing notes

- `skills/` is a **live bind mount**. This edit is prose only and introduces no `{{token}}`,
  so it is safe against the currently deployed image, but it reaches every new process the
  instant the edit returns while running processes keep the old text until they restart.
  Land it **with** the code deploy, not before and not after.
- One sentence in `skills/*/market_macro.md:35` and `:96` is ambiguous rather than
  contradictory about a NEUTRAL leg. Fable flagged it as worth carrying in the same pass.
- After the ruling, the Python-side minors are mine and need no decision:
  `fusion.py:104-110` (the class docstring still states the pre-F1 contract) and
  `config.py:349-358` (its comment still describes the render flag working alone, which F1
  made inert).
