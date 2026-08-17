# F1: draft replacement prose for the trader_expert flow contract

Written 2026-08-17 to close the Fable council leg's MAJOR-1. **Ruled and final, and still
not applied.** Every wording question is answered; what holds it back is the landing rule at
the bottom, not a decision. `skills/` is a live bind mount, so this text reaches every new
process the instant it is written to the tree, and it describes behaviour the deployed image
does not yet have. It lands WITH the deploy.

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

## The fork is closed, and the surviving wording is neither of the two options

**Superseded 2026-08-17.** This section used to offer Option A (fix exhaustion in code) and
Option B (teach the model to check it), and the operator ruled the code fix. Two things then
changed what the prose has to say, so both option wordings below the fold are dead and the
bracketed fork is resolved to a third sentence.

**First, the premise of the fork was wrong.** The Opus council leg refuted it as R1 with a
control nobody had run: read the sibling-ABSENT rows. Under the OLD code at the live flag
setting an exhausted lone lean was ALREADY a counted `COHERENT +1`, because the exhaustion
guard at `fusion.py:288` sits inside `if emerging_enabled:` and that flag is False in all
three containers. The guard has never executed in production. So F1 did not change exhaustion
doctrine, and `:68`'s promise was already false before F1 rather than falsified by it.

**Second, the rule that was actually implemented is narrower than "suppress exhaustion".**
The ruled fix is B1's counter-state rule, and it has exactly two clauses: a counter-state leg
(`cumulative_delta` DIVERGENT, `svi` ABSORBING) does not ABSTAIN, and it does not CARRY a
lone vote. It deliberately does NOT touch an ABSORBING leg that is itself directional and
AGREES with a directional sibling, because two legs pointing the same way is a genuine
coherent read that the exhaustion label describes rather than contradicts, and it counted
before F1 as well as after.

So the accurate sentence is neither "exhaustion is filtered out for you" (false: a two-leg
agreement carrying an ABSORBING leg still counts) nor "check exhaustion yourself on every
COHERENT panel" (overshoots: on the mech path the model cannot see an ABSORBING leg carry a
direction at all, since `_SVI_BIAS` forces it to NEUTRAL). It is the split one.

**RULED 2026-08-17: the split statement ships, worded as the exhaustion bullet below.** The
two alternatives put to the operator were a shorter instruction-first rewrite, and cutting the
bullet on the grounds that the collapse section already carries the rule at lines 78-82. Both
were declined. The reason the split form wins is that it names the two shapes separately, so
the trader acts on either without inferring the other from silence, and the second half is the
half that would otherwise be inferred wrongly: a two-leg agreement carrying an ABSORBING leg
still counts, and nothing else in the prompt says so.

**Gate 2, A5-1: the ruled bullet has MOVED, and the wording is untouched.** It was drafted
inside the EMERGING section, whose own opening tells the model to ignore that section unless
the panel carries `agreement="EMERGING"` - which, under production flags, it never does. So
the ruled sentence would have shipped where nothing reads it. It now sits in the collapse
section, which every panel is read against, with a pointer left behind. Placement only: not
one word of the ruled text changed, and it is the change that makes the ruling take effect.

## Draft replacement, lines 53-69

### Collapsing the Flow vote (do this first, every time)

Take the aligned direction of {SVI `flow_regime` TRENDING_/DRIFT_ sign, Delta sign on the
session-relevant timeframes}.

- If they all point the same way, Flow vote = that direction (**still ONE vote**).
- If **one leg is directional and the other is QUIET or absent**, Flow vote = the
  directional leg's direction (**still ONE vote**). A leg with a healthy read and nothing
  to say **abstains**; it does not veto. For the Delta leg, absent and present-and-flat are
  two spellings of the same silence and give the same answer. **SVI is not symmetric that
  way**: if SVI is missing or still warming there is no Flow vote at all, whatever Delta
  says, because Flow only votes once SVI is past `WARMING_UP`.
- **But quiet is a STATE, not a NEUTRAL bias.** Two readings publish `CURRENT_BIAS=NEUTRAL`
  while contradicting the other leg outright, and they are **not** abstentions: Delta
  `DIVERGENT` (the trend is not being paid) and SVI `ABSORBING` (the push is being sat on).
  Either of those beside a directional sibling ⇒ Flow vote = **0 / NEUTRAL**. SVI `CHOPPY`
  and `NEUTRAL`, and Delta `BALANCED`, **are** genuine silence and do abstain.
- **Exhaustion is filtered out of any vote that rests on ONE leg.** If the only leg carrying
  direction is ABSORBING, the code gives you no lean and no vote, so a single-leg read that
  reaches you is not exhausted. It is **not** filtered when two legs agree: there the vote
  stands and `quality` carries `EXHAUSTION(svi_absorbing)`, which says the move is late, not
  that it is wrong. Weigh a late move as a reason to want a tighter trigger, not as a veto.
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
- **Exhaustion** is covered by the collapse section above and applies to every panel, not
  only to an EMERGING one.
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
