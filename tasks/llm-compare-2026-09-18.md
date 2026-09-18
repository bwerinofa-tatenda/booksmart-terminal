# DeepSeek V4.1 Flash vs Sonnet 5, non-thinking, micro and macro pipelines

**STATUS:** DONE
**LAST UPDATED:** 2026-09-18, after both legs were scored and the mech outcomes were read
**DONE:**
- Prompts built for 3 stored attempts, one per product, inside each product container by
  `llmcmp_probe.py build` (scratchpad).
- DeepSeek leg: 6 calls, all `finish_reason=stop`, `reasoning_content` empty. Scored with
  `llmcmp_probe.py score <case> ds`.
- Sonnet leg: 6 calls through `claude -p`, all `thinking_tokens=0`. Scored twice: `snp` is the
  first turn only (what production would receive), `sn` is every turn stitched together.
- Mech outcomes for the three attempts read from `booksmart_data.signal_events`.
- Results below. Committed with this block.
**NEXT:**
- Nothing. The comparison is complete; adoption is the operator's call.
**DECIDED:**
- "3 calls" read as 3 test cases, each run through both pipelines on both models (12 calls).
- Cases: GC attempt 22212 (mech EMITTED LONG MEDIUM), ES 22395 (mech WAIT), NQ 20906
  (mech EMITTED LONG LOW). One per product so each forked skill file is exercised.
- Micro `macro_brief` is the `staging_market_briefs` row in effect at the attempt, which
  carries the `<brief_directive>`; `market_briefs` stores only the narrative.
- Sampling parameters are the pipeline's own (micro 0.25/6144/0.85/0.2, macro
  0.35/8192/0.9/0.3). Sonnet 5 rejects sampling parameters, so it ran at defaults, and
  `ClaudeProvider` drops them in production anyway (`providers.py:268-271`).
- Sonnet ran with `CLAUDE_CODE_MAX_OUTPUT_TOKENS` at the pipeline cap, so a cap overrun shows
  up as `stop_reason=max_tokens` exactly as it would in production.
**OPEN:**
- None.

## Premises

| Claim | Label | Evidence | Date |
|---|---|---|---|
| DeepSeek serves `deepseek-flash` on this key | measured | `llmcmp_probe.py models` returned `['deepseek-flash', 'deepseek-v4-pro']` | 2026-09-18 |
| All 3 attempts carry a full context payload | measured | `signal_attempts.context_payload_size_bytes` 138,477 / 109,760 / 154,672 | 2026-09-18 |
| `market_briefs.content` lacks the directive | measured | psql on id 169283 shows narrative only; `staging_market_briefs` id 3153 carries it | 2026-09-18 |
| Both models ran with thinking off | measured | DeepSeek `reasoning_chars=0` on all 6; Sonnet `output_tokens_details.thinking_tokens=0` on all 6 | 2026-09-18 |
| Sonnet overran the 6,144 micro cap on GC and NQ | measured | session transcripts: first turn `stop_reason=max_tokens`, 6,144 output tokens, then a harness continuation turn | 2026-09-18 |
| Production would parse the truncated text rather than fail | mechanism | `ClaudeProvider.generate` returns `_claude_text(message.content)` and never reads `stop_reason` (`providers.py:296-309`) | 2026-09-18 |
| A stray `</analysis>` reaches the trader as literal text | mechanism | `_ANALYSIS_BLOCK_RE` needs an opening tag (`orchestrator.py:165-167`); the brief body line is `escape_html`'d (`formatters.py:1126`) | 2026-09-18 |
| Both mech LONGs were winners | measured | `signal_events`: 140926NY11 and 180926ASIA3 both reach `target_index` 2, which is T3 because the index is 0-based (`telegram/formatters.py:633`). This row and the verdicts table read T2 until 2026-09-18 | 2026-09-18 |
| Sonnet 5 CLI pricing is $2/M input, $4/M 1h cache write, $10/M output | measured | solved from the three single-turn macro costs; reproduces ES macro to $0.000004 | 2026-09-18 |

## Results

### Verdicts

| Case | Mech | Mech outcome | DeepSeek micro | Sonnet micro | DeepSeek macro | Sonnet macro |
|---|---|---|---|---|---|---|
| GC 22212 | LONG MEDIUM | T3 hit | NO_SIGNAL `GATE_3+GATE_4` | NO_SIGNAL `GATE_4+WAIT_DIVERGENCE` | COILING NEUTRAL WAIT p0.45 | BALANCE NEUTRAL WAIT p0.50 |
| ES 22395 | WAIT | none | NO_SIGNAL `WAIT_CHOP+GATE_3` | NO_SIGNAL `GATE_1+WAIT_CHOP` | BALANCE NEUTRAL WAIT p0.45 | COILING NEUTRAL WAIT p0.50 |
| NQ 20906 | LONG LOW | T3 hit | NO_SIGNAL `GATE_3+WAIT_CHOP` | NO_SIGNAL `GATE_3+WAIT_DIVERGENCE` | BALANCE NEUTRAL WAIT p0.45 | BALANCE NEUTRAL WAIT p0.55 |

The two models agree on every disposition. On the two cases where mech traded, both stood
aside, and both mech trades reached T3. So on this sample neither model adds anything over mech,
and both would have cost two winners. GC had the BOJ decision 49 minutes out, which makes
standing aside a defensible risk call even though the trade won; NQ has no such excuse.

### Mechanics

| Measure | DeepSeek Flash | Sonnet 5 |
|---|---|---|
| Output tokens per call | 1,388 to 3,190 | 4,106 to 7,692 |
| Latency per call | 8.1 to 16.4 s | 41.5 to 94.1 s |
| Micro fits the 6,144 cap | 3 of 3 | 1 of 3 (GC and NQ overran) |
| Directives parse, `quality_issue` None | 3 of 3 | 3 of 3 |
| Stray `</analysis>` after the brief | 3 of 3 | 0 of 3 |
| Visible brief words (target 200 to 300) | 349 to 376 | 370 to 390 |
| Alternatives carrying a concrete price | 2 of 6 | 5 of 6 |
| Cost for all 6 calls, uncached | $0.032 (off-peak $0.15/$0.60) | $1.44 through the CLI, about $0.84 in production |

The production Sonnet figure removes about 4,000 tokens of CLI harness per call and prices
uncached input at $2/M. Sonnet counts the same GC micro prompt at about 49,000 input tokens
where DeepSeek counts 30,943, so part of the gap is the tokenizer rather than the price.

### Defects found

- **Sonnet, micro cap.** The `<analysis>` block alone ran past 6,144 tokens on GC and NQ. In
  production `ClaudeProvider` would return the truncated text as a success. On GC the result
  parses as NO_SIGNAL with no gate recorded; a LONG cut off in the same place would be dropped
  as NO_SIGNAL with nothing logged. Adopting Sonnet needs the micro cap at about 10,000 and a
  `stop_reason == "max_tokens"` check that raises into the retry chain.
- **DeepSeek, stray tag.** All three briefs end with a second `</analysis>` after the five
  sections. It survives `_strip_analysis_block`, passes `brief_output_quality_issue`, and would
  show in the Telegram brief as literal text. Adopting DeepSeek needs the strip to remove an
  unpaired closing tag, or the validator to reject one.
- **DeepSeek, ES brief geometry.** The up alternative reads "accepting above VAH 7657 toward the
  7650.68 call wall", a target below its own trigger.
- **Sonnet, NQ brief labels.** KEY LEVELS says a break of 29145 "activates A (continuation
  down)" when A is the primary, and puts the up trigger at 29160 while the directive activates
  LONG at 29220.
- **Both, GC price anchor.** The only "Spot" in the GC micro prompt is the options spot
  $4402.05, while `current_price_from_context` reads 4412.3. Both models anchored on 4402. This
  is the prompt, not the models.

### Judgement quality

Sonnet's analysis is longer and a little more specific: on ES it named the stale SVI, the
incomplete warm-up and the null `returns_points`; on NQ it named the 4h `reward_check`
DIVERGENT(BUY). DeepSeek also flagged the stale SVI on ES micro, and its reasoning cites the
same data. DeepSeek's three briefs follow the skill's balance exemplar closely, all at p 0.45;
Sonnet's vary. Each model made one reasoning error in a brief. With identical dispositions on
every case, this sample cannot separate the two on judgement.

### Verdict

For these pipelines as they stand, DeepSeek Flash is the better fit: about 25 times cheaper,
5 to 8 times faster on single-turn calls, inside the token budget, and no worse on the calls it
made. Its stray-tag defect is a small fix in the strip. Sonnet's quality edge did not show up in any decision here, and
it does not fit the current micro cap.

The larger finding is that both models stood aside on two winning mech trades. Before either
model goes near the live path, the next test is a set of outcome-labelled attempts, weighted
toward emitted signals that won and lost, so the question becomes whether the LLM filters
losers faster than it filters winners.

### Limits

- n = 3, and two of the three share the same shape (mech LONG, LLM stands aside).
- The prompts carried no UOA, no specialist panel, no `cross_context` and no `previous_daily`,
  identically for both models. A fuller prompt might change the micro calls.
- Sonnet ran through the CLI with a few hundred tokens of harness reminders and default
  sampling; the GC and NQ micro verdicts come from a continuation turn production cannot make.
- DeepSeek ran off-peak; peak pricing is higher.
