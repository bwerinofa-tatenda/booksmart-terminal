# The narrative brief layer, measured against the mech brief: 2026-09-14 to 2026-09-20

**Question asked by the operator, 2026-09-20:** was the narrated market brief better, more
informative or more actionable than the mech brief?

**Answer: no, on all three, and the last one only just.** It was more readable and it was strictly
less informative. Measurements below; every figure is from the live production database and the
running containers, not from a plan.

⚠️ **Scope correction, 2026-09-22, and it narrows that answer rather than reversing it.** This
document measures the 84 ACCEPTED envelopes. `narrative_validator.validate` runs `regime_mismatch`
and `lean_contradicts_bias` LAST, so an accepted narrative cannot disagree with the mech: the
accepted population is filtered to agreement by construction, which §6 states for the "was it more
right" question and which applies to the headline verdict as well. **So what is measured here is
closer to "prose that agrees with the mech adds little" than to "the narrative layer is worse than
the mech".** The briefs the operator read and found useful were rejected on `numeral` (D586), which
fires ahead of both of those checks, so they were never tested for disagreement at all. The verdict
stands for what it covers and is not evidence about the rejected 76%. Before the swap is judged
again, re-run this evaluation on an unfiltered population. D586 is applied as of 2026-09-22, so a
re-enabled layer would produce one; the flag stays off until the signal itself has a measured edge
(`tasks/operator-rulings.md`, 2026-09-22).

---

## 1. The window and the instrument

`AI_NARRATIVE_ENABLED=true` in all three product containers, created `2026-09-14T16:34:57Z`
(measured, `docker inspect`). First envelope written `2026-09-14T16:36Z`. The evaluation window is
that moment to `2026-09-20T23:04Z`, which is the trading week 09-14 to 09-18 plus the Sunday
reopen. 09-19 carries no rows because it is a Saturday, and the Sunday rows start at 22:00Z, so the
gap is the exchange calendar and not an outage; the pipeline was current at the time of the query,
last directive 4 minutes before it.

Every attempt is recorded in `booksmart_data.staging_mech_directives.narrative_envelope`
(migration 0047, plan step 12). The mech's own prose survives in the same row's `digest_text`,
because the narrative never mutates the directive, only the delivered `content`. So the corpus is
paired and complete: rejections and provider failures are in the denominator, as step 12 required.

## 2. Availability: it produced a brief one time in five

| Outcome | n | share |
|---|---|---|
| rejected by the validator | 231 | 75.2% |
| **accepted and delivered** | **63** | **20.5%** |
| provider failure | 13 | 4.2% |
| total | 307 | |

Rejection reasons: `numeral` 213, `unparseable_reply` 17, `unknown_placeholder:lean` 1.

⚠️ **The sentence that stood here was WRONG, and it was wrong in the direction that blames the model
for a defect in the gate. Corrected 2026-09-22, recorded as D586.** It read: *"213 of 231 rejections
are the model writing a digit, which `narrative_validator.validate` check 2 forbids outright
(`any(ch.isnumeric() for ch in prose)`). The layer's single dominant failure is that the model will
not stop typing numbers, four days in."* The first clause names the right check and the wrong cause,
and nothing in the reason string separates the two, which is why it read as settled.

🔑 **The model is not typing numbers. The gate is counting the digits inside the placeholder NAME.**
Check 2 runs on the raw prose at `narrative_validator.py:35`, before the placeholder loop at `:37`
has looked at anything, so `[[alt2_activation]]` fails on its own `2`. Nine of the bound names
`narrative.py` hands the model carry a digit: `alt1_bias`, `alt1_p`, `alt1_activation`,
`alt2_bias`, `alt2_p`, `alt2_activation`, `trend_1h`, `trend_30m`, `vol_30m`. Those are the tokens
for the alternative scenarios and the trend labels, so a narrative that mentions either fails by
construction however obediently it is written.

**Re-measured over the full week to 2026-09-22, 405 envelopes: 278 of the 279 `numeral` rejections
carry no numeric character at all once the placeholder tokens are removed.** One is a real typed
digit. So 90.3% of every rejection, and 68.6% of every attempt, is this defect and not the model.
The availability figure in the table above is real, but its cause is not the model's discipline.

One asymmetry worth keeping: acceptance is much higher on the directives that actually have a call.

| directive bias | attempts | accepted | rate |
|---|---|---|---|
| LONG or SHORT | 22 | 13 | 59.1% |
| NEUTRAL | 285 | 50 | 17.5% |

So the narrative was most available exactly where it mattered most, which cuts both ways: section 4
is also where its errors are concentrated.

## 3. Informative: the delivered brief lost two thirds of its content

Joining each directive to the `market_briefs` row written within 20 seconds of it:

| what was delivered | n | mean chars | with KEY LEVELS | with ALTERNATIVE HYPOTHESES | with KEY EVIDENCE |
|---|---|---|---|---|---|
| narrative accepted | 63 | 345 | **0** | **0** | **0** |
| mech (narrative rejected) | 231 | 1018 | 231 | 231 | 231 |
| mech (provider failure) | 13 | 995 | 13 | 13 | 13 |

This is not a close call. On every one of the 63 accepted briefs the trader lost the alternative
hypotheses with their probabilities and activation triggers, the per-dimension evidence lines, and
the level ladder. The narrative names a median of 6 placeholder values; the mech digest lists 5 to 7
levels with their roles plus 5 evidence lines plus 2 alternatives plus the calendar block.

The mechanism is in `orchestrator._narrate`: the accepted prose replaces `digest_text` and the
`<brief_directive>` block is appended verbatim, but that block is machine-readable and is stripped
before the text is stored and shown. The sectioned digest is the only human-facing carrier of the
levels and the alternates, and the narrative replaces the whole of it with two to four sentences.

**Worked pair, ES 2026-09-14T17:00Z (`market_briefs` id 169027 vs 169028).** Delivered narrative,
in full: 419 characters, four sentences, three levels. The GC brief one second later, where the
narrative was rejected: 1235 characters carrying five evidence lines, two alternates with
probabilities, six levels with roles, the expiry block and the action window.

## 4. Accurate: it invents targets, and it does so where the call is directional

The validator guarantees the model writes no digit of its own and names only bound placeholders. It
does **not** check that a bound value is used in a true role. That hole is load-bearing, because the
values it hands the model include the call wall, the put wall, VAH, VAL and POC, and nothing stops
the model attaching a causal or target claim to any of them.

Hand-verified against each row's own `digest_text`, 5 of the 63 accepted narratives assert a
directional target or a risk anchor that the mech never gave. All 5 are among the 13 directional
accepts, so the rate on the briefs that carry a call is **5 of 13**.

The clearest one is the second brief the layer ever delivered, ES 2026-09-14T17:00Z:

> "...sellers have taken control **near 7657.38**, so the primary expectation is lower **toward
> 7617.38 and 7624**."

- 7657.38 is the **call wall**. The mech says only that sellers have taken control; it names no
  location. The narrative invented one, and picked the level furthest above the market.
- 7617.38 is the **put wall** and 7624 is **VAH**. Neither is a target in the directive, VAH sits
  *above* the put wall so the pair is listed out of order for a downside case, and the two levels
  that are the obvious downside references, POC 7608 and VAL 7598, are omitted entirely.

Others of the same shape: NQ 09-14T18:01 "a break **toward 29334.04**" (call wall, where the mech
labels 29305 as RESISTANCE); GC 09-17T13:00 "**The trade is therefore short against 4400**", which
is an entry and a stop the mech never issued; GC 09-17T02:00 extrapolates a target from the call
wall ("a push above VAH may extend toward 4400"), and GC 09-18T05:00 sends a long "higher toward"
VAH, which sat nine points below price. *(Corrected 2026-09-23 against the rows, `staging_mech_directives`
ids 2981 and 3064: this read "GC 09-16T02:00 and GC 09-18T05:00 both extrapolate a target from a
wall". There is no accepted GC narrative at 09-16T02:00, and the 09-18 one uses VAH, not a wall, so
four of the five use a wall.)*

Separately, 9 of 63 carry a visible substitution defect, where the placeholder is dropped into the
sentence as a word and the result is garbled rather than wrong: "Cumulative NEUTRAL is neutral",
"NEUTRAL flow is neutral", "WAIT wait", "despite WARMING warming", "MOMENTUM bias and LONG read
long", "with NONE controlling flow", and three rows printing a level twice as if it were a range
("Price sits near 7596.5 and 7596.5") because the call wall and the put wall held the same value.

## 5. Actionable: nothing added, and the one candidate was already in the mech

The narrative's most trader-shaped lines are the event warnings: "hold no position into the print",
"stay flat into the Claimant Count Change release", "stand down into the print". Those look like the
layer's one genuine contribution. They are not.

Measured: of the 8 accepted narratives that name a scheduled event, **7 sit on a row whose mech
digest already names it**. The mech's own ACTION WINDOW section emits, for example:

> `CAUTION: CPI y/y (3) in 59.0 min - expect volatility, stand down into the print.`

and the narrative for that same cycle said "With CPI y/y due in 59 minutes, the directive is to
stand aside". It restated the mech's caution in softer words and dropped the impact score, the
precise countdown and everything else in the brief.

## 6. It cannot disagree, so the shadow record cannot answer "was it more right"

`narrative_validator.validate` rejects on `result.regime != directive.regime` and on
`result.lean not in ("neutral", directive.bias.lower())`. An accepted narrative therefore carries
the mech's regime and never opposes its bias, by construction. Across 63 accepts, 0 differ.

This has a consequence for the experiment's own design. The envelope's pre-declared target is mid
price direction at 30 and 60 minutes against `directive.bias`, which is the **mech's** call. Scoring
it measures the mech, not the narrator. There is no directional accuracy comparison available from
this record, and there could not have been.

## 7. What the layer is actually good at

It reads better. The mech digest is a sectioned machine artifact with `VALUE_ACCEPT:ABOVE@VAH` and
`ABSORPTION_BROKEN@4338.90#resistance` in it; the narrative turns that into English, and on the
stand-aside majority it is a cleaner read than the boilerplate it replaced. GC 09-14T18:01 is the
fair example: "Traders should wait for a value acceptance above the VAH before considering a
directional stance" is better prose than the mech's stand-aside line. It says less, but on a WAIT
day there is less to say.

It also occasionally synthesises across dimensions in a way the mech's one-line-per-dimension
evidence block does not, for instance GC 09-17T02:00's "the edge comes from flow and liquidity
rather than gamma". That is a real observation and the mech has no sentence like it.

## 8. Recommendation, which is the operator's to rule on

The product of this decision is text a human reads, so it comes back rather than being applied.

1. **Turn the narrative off as a replacement for `digest_text`.** At 20.5% availability it is not a
   consistent experience, and on the 20.5% it delivers it removes the levels, the alternates and the
   evidence, and invents a target on 5 of the 13 directional briefs.

   ✅ **TAKEN 2026-09-22, and taken on a different reason than this one, which is worth keeping
   straight. D587.** The operator read the twelve narrative texts recovered from the rejected
   envelopes and ruled: *"this actually seems useful i dont know why its being rejected, but switch
   it off for now"*. So the layer is off, but not because this paragraph's argument was accepted:
   the availability half of it had just been shown to be D586's validator bug rather than a
   property of the layer, and the operator called the output useful. **Read it as a pause with the
   defect unrepaired**, which is why D586 stays open rather than closing as moot, and why turning
   the layer back on without deciding D586 first would return it at the same 20.7% for the same
   wrong reason. ✅ **D586 was then decided and applied, 2026-09-22**, with the flag left off, so a
   re-enable now returns the layer at up to 89.4% rather than 20.7%; the pause itself is unchanged.
   `.env.prod:219` is `false` and the three product containers were recreated to read
   it; the content half of this paragraph, the levels and alternates the swap removes, is untouched
   by the correction and still stands.
2. **If the prose layer is wanted, make it additive rather than substitutive**: narrative paragraph
   first, mech sections kept underneath. That keeps the readability gain at zero informational cost
   and makes the 79.5% rejection path a degradation of one paragraph instead of a swap of the whole
   brief.
3. **Two validator checks would close most of section 4**, and they are cheap: reject any prose that
   places a bound level in a target or causal role the directive did not assign, and reject any
   prose that names `call_wall` or `put_wall` as a target. Neither is a substitute for 2.
4. ⚠️ **INVERTED, corrected 2026-09-22, D586.** This read *"The `numeral` rejection rate is a prompt
   problem, not a validator problem. Worth one pass at the system prompt if the layer survives 1."*
   It is a validator problem and the prompt is innocent: check 2 counts the digits in the placeholder
   name. ✅ **The one-line fix was APPLIED 2026-09-22**, red `5be4eff2`, green `bb43882d`. It was
   held back while the flag was on, because it takes acceptance from 20.7% to at most 89.4% and the
   product of that decision is text a trader reads; recommendation 1 removed that precondition, so
   landing it now changes nothing a trader sees and leaves nothing to re-derive later. It reaches no
   container until the next image build. **Recommendation 2 is still the shape any re-enable has to
   take**: additive, so the fix restores a paragraph rather than swapping the whole brief four times
   as often.

**Not recommended:** scoring the envelope's 30 and 60 minute target as a narrative evaluation. See
section 6; it measures the mech.

---

## Premises

| Claim | Label | Evidence | Date |
|---|---|---|---|
| `AI_NARRATIVE_ENABLED=true` in all three product containers, created 2026-09-14T16:34:57Z | measured | `docker inspect <c> --format '{{range .Config.Env}}...'` filtered to `AI_NARRATIVE`, and `{{.Created}}` | 2026-09-20 |
| 307 attempts: 63 accepted, 231 rejected, 13 provider failures | measured | `select narrative_envelope->>'status', count(*) ... where generated_at >= '2026-09-14'` | 2026-09-20 |
| 213 of 231 rejections are `numeral` | measured | same table, grouped on `narrative_envelope->>'reason'` | 2026-09-20 |
| ⚠️ The `numeral` reason does not mean the model typed a digit | measured | 278 of the week's 279 `numeral` rejections have no `isnumeric()` character once `[[...]]` tokens are stripped; `tasks/p99-move-briefs-2026-09-22/census.py` over all 405 envelopes. D586 | 2026-09-22 |
| Check 2 reads the placeholder name | mechanism | `narrative_validator.py:35` runs on raw `prose`, ahead of the placeholder loop at `:37`; nine bound names in `narrative.py:42-44,76-81` carry a digit | 2026-09-22 |
| At most 362 of 405 would be accepted with the gate fixed | measured, upper bound | replayed the delimiter, numeral, placeholder and regime checks over every stored envelope; `lean` is not stored, so `lean_contradicts_bias` is unreplayable and can only lower this | 2026-09-22 |
| Accepted briefs average 345 chars and carry 0 KEY LEVELS, 0 ALTERNATIVE, 0 KEY EVIDENCE; mech briefs average 1018 and carry all three | measured | join `staging_mech_directives` to `market_briefs` on instrument within 20 s, `like` tests per section | 2026-09-20 |
| Directional directives accept at 59.1%, neutral at 17.5% | measured | same table grouped on `bias` and status | 2026-09-20 |
| The narrative replaces `digest_text` only, and the `<brief_directive>` block is appended then stripped before storage | mechanism | `orchestrator.py` `_narrate`, `content = narrative.substitute(...) + "\n\n" + directive.directive_block`; `market_briefs` id 169027 holds prose and no block | 2026-09-20 |
| An accepted narrative cannot carry a different regime or an opposing lean | mechanism | `narrative_validator.py:40-43` | 2026-09-20 |
| 5 of 63 accepted narratives assert a target or anchor the mech did not give; all 5 are among the 13 directional accepts | observed | hand-verified each narrative against its own row's `digest_text` and level list | 2026-09-20 |
| 9 of 63 carry a visible substitution defect | observed | scripted scan for a repeated value pair and for a bound value echoed as its own word, then read | 2026-09-20 |
| 7 of the 8 accepted narratives naming a scheduled event sit on a row whose mech digest already names it | measured | `digest_text ~ 'FOMC\|CPI\|Claimant\|BOJ\|Press Conference'` on those rows | 2026-09-20 |
| The 09-19 gap is the weekend, not an outage | measured | 09-19 is a Saturday by `to_char(generated_at,'Dy')`; Sunday rows resume 22:00Z; `max(generated_at)` was 4 minutes before `now()` | 2026-09-20 |
