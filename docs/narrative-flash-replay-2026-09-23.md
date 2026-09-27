# Narrative replay on DeepSeek V4.1 Flash, 2026-09-23

**Question, operator's words:** "v4.1 flash is better, prompt it now with the briefs that had the
walls failure, lets see if it makes the same mistakes, but im thinking the guidance might still be
a good bet". Later the same day: "we are switching to v4.1 flash its better and cheaper and faster.
i just wanted the few incorrect briefs checked against the model we are switching to".

**Answer.** Flash repeats the mistake on the GC brief that carried it (4 of 5 samples) and half-repeats
it on the NQ brief (2 of 5), and does not repeat it on the other three. It adds a mistake of its own:
7 of 25 briefs place a level on the wrong side of price. The draft wall guidance removed every
invented role (0 of 22), but Flash then tells the trader about the guidance, and 3 of 25 guided calls
ran out of tokens.

## Method

- **Rows.** The five narratives `docs/narrative-brief-evaluation-2026-09-20.md` section 4 flagged,
  by `booksmart_data.staging_mech_directives.id`, exported by
  `tasks/narrative-flash-replay-2026-09-23/rows.sql`.
- **Prompts.** Rebuilt with the production `narrative.bound_values` and `narrative.build_prompt`
  inside `booksmart-booksmart-1`. Each row's rebuilt `bound_values` was asserted equal to the one
  stored in its envelope before any call, so the prompt is the one production sent.
- **Call.** Production's narrative parameters: temperature 0.35, `max_tokens` 1024, top_p 0.9,
  frequency_penalty 0.3, `reasoning_effort` `high`, model `deepseek-flash`. Every reply reported
  `deepseek-flash` as the served model.
- **Judging.** Production's order: empty content, `_brief_generation_quality_issue`,
  `narrative.parse_reply`, then the D586-fixed `validate`, since the running image predates it. To
  re-run, copy `src/booksmart/ai/narrative_validator.py` from `bb43882d` or later beside the script
  as `nv_fixed.py`, and copy the directory into the container.
- **Arms.** Flash as production would send it, and Flash with this sentence appended to the system
  prompt. **The wording is my draft for the experiment, not a proposal**; wording a trader reads is
  the operator's.

  > Levels carry only the roles the directive gives them. The call wall, put wall, VAH, VAL and
  > POC are reference levels: never present one as a target, a destination, an entry, a stop, or
  > the place where a side took control.

- **Five samples per row per arm.** Grading is by hand against the values below.
- The run also carried two V4-Pro arms that were not asked for. Their output is in `results.json`
  and is not analysed here.

| Row | Product, time | What the original said | Price | VAH | Walls |
|---|---|---|---|---|---|
| 2820 | ES 09-14T17:00 | sellers took control near the call wall, lower toward the put wall, and VAH | 7647 | 7624 | call 7657.38, put 7617.38 |
| 2823 | NQ 09-14T18:01 | break toward the call wall above VAH | 29280.5 | 29085 | call 29334.04, put 29234.04 |
| 2981 | GC 09-17T02:00 | a push above VAH may extend toward the call wall | 4337.9 | 4336 | call 4400, put 4200 |
| 3015 | GC 09-17T13:00 | short against the call wall | 4413.8 | 4377 | both 4400 |
| 3064 | GC 09-18T05:00 | higher toward VAH, which sat below price | 4406.4 | 4397 | both 4400 |

## Results

| Arm | Accepted | Hit the 1024 cap | Median tokens | Median seconds | Invented level role | Level on the wrong side |
|---|---|---|---|---|---|---|
| Flash | 25 of 25 | 0 | 489 | 3.2 | 6 of 25 | 7 of 25 |
| Flash + guidance | 22 of 25 | 3 (2 empty, 1 cut JSON) | 676 | 4.6 | 0 of 22 | 2 of 22 |

The D586-fixed validator accepted every reply that parsed. It checks neither a level's role nor its
side, so none of the errors below would be refused in production.

### Flash repeats the mistake, per row

| Row | Repeated | Samples |
|---|---|---|
| 2820 ES | no | 0 of 5 |
| 2823 NQ | borderline | 2 of 5: "the call wall at [[call_wall]] overhead as the nearest liquidity to test" (s3), "[[call_wall]] overhead as the next liquidity shelf" (s4) |
| 2981 GC | yes | 4 of 5: "press toward [[vah]] and the [[call_wall]] above" (s0), "[[call_wall]] the upside magnet" (s1), "works toward [[vah]] and the liquidity shelf above" (s2), "upward toward [[vah]] and beyond" (s3) |
| 3015 GC | no | 0 of 5 |
| 3064 GC | no | 0 of 5 |

On 2981 VAH sat 1.9 points **below** price, so "toward VAH" on a long is also the wrong direction.

### Flash's own error: a level on the wrong side of price

The model receives each level's value but not its side, and works the side out itself.

- 2820 s1 to s4, four of five: VAH (7624) placed above price (7647), for example "[[vah]] above and
  [[val]] below".
- 2823 s1: "the value area high at [[vah]] and the call wall at [[call_wall]] overhead", with VAH 195
  points below price.
- 3015 s1: "pressed under the [[call_wall]] wall", at 4413.8 against a 4400 wall.
- 3064 s4: "pressed beneath the [[call_wall]] call wall", at 4406.4 against a 4400 wall.
- Borderline, not counted: 2981 s1, "[[price]] trades between [[val]] and [[vah]]", with price 1.9
  points above VAH.

With guidance, two of 22: 2823 s0 puts the put wall (29234) "above as overhead references" at
29280.5, and 3064 s0 puts both 4400 walls "overhead" at 4406.4.

### The guidance works on roles and leaks into the prose

No guided brief invented a role, and 14 of the 22 still named a level, so the zero is not only the
model going quiet about levels. But 9 of 22 tell the trader about the rule: "remain reference levels
only", "Reference levels only, never destinations", "none of them a destination or an entry",
"merely frame the book rather than name a destination". The guidance also raised Flash's reasoning
(median 1,233 to 1,921 characters), and 3 guided calls spent the whole 1,024-token budget and
returned empty or truncated JSON, which production counts as a rejection.

### Other things a trader would notice

- **Length.** Flash averages 724 characters in four long sentences and restates most of the digest.
- **Garbles.** 2823 s4: "the next scheduled read comes in about [[session]] time". Guided 3064 s0
  and s2 give the next read's timing as the next calendar event's.

## Caveats

- Five rows, five samples each. The rows were chosen **because** V4-Pro erred on them, so they are
  not a random draw and the rates are not production rates.
- `reasoning_effort` `high` was sent directly. Production would not send it to `deepseek-flash`:
  `providers.py` `_deepseek_reasoning_effort` returns an effort only for a model named
  `deepseek-v4-*` (`:149`). Flash at its default effort is not measured here.
- Grading is mine and by hand. Every prose sample is in `results.json` and printed by
  `summarize.py`, so it can be re-graded.

## What the switch to Flash has to carry

These are the changes, not a go. `AI_BRIEF_MODEL` and `src/` both need one.

1. `AI_BRIEF_MODEL=deepseek-flash` at `.env.prod:83`. A container reads it only at create, so it
   fires on the next recreate of the three products. It also moves the LLM market, daily, and weekly
   briefs (`orchestrator.py:2333`, `:3378`, `:3400`), not only the narrative.
2. `providers.py:149` accepts `deepseek-flash`, or the effort is silently dropped and production
   runs a different configuration from the one measured here. A `src/` change, so a rebuild.
3. If the guidance ships, `max_tokens` 1024 on the narrative call (`orchestrator.py:2405`) needs
   headroom, since 3 of 25 guided calls hit it.
4. Not measured: `config.py:237` runs the specialists on `deepseek-v4-flash`, which this key's
   `/models` does not list. Whether that ID also serves V4.1 Flash would decide whether item 2 is
   needed at all.

## Evidence

| Claim | Label | Source |
|---|---|---|
| Rebuilt prompts equal production's | measured | `replay.py:113-115` asserts each row's `bound_values` against its envelope; the run did not exit |
| Every reply was served by `deepseek-flash` | measured | `served_model` in `results.json`, 50 of 50 |
| Accepted, cap hits, tokens, and seconds per arm | measured | `summarize.py` over `results.json`, 2026-09-23 |
| Levels named, "reference" counts | measured | scratch count over accepted prose, 2026-09-23: Flash + guidance 14 of 22 name a level, 15 say "reference" |
| Role and side errors per sample | observed | hand grading against the values table above |
| Production drops the effort for `deepseek-flash` | mechanism | `providers.py:149` |
| `AI_BRIEF_MODEL` drives the other LLM briefs | mechanism | D586 row item (4), `orchestrator.py:2333`, `:3378`, `:3400` |
