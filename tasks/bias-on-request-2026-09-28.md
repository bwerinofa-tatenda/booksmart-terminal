# Bias on request: design discussion

```
STATUS: BUILDER PROMPT DELIVERED. tasks/bias-on-request/builder-prompt.md holds the instructions
  and the seven backend files plus two test files, embedded verbatim from the tested package.
  Nothing in booksmart-terminal changes.
LAST UPDATED: 2026-09-28T21:32:10Z, session.
DONE: this file and the first ruling (35a191e2); second rulings (40c2c6bb); the builder prompt
  (this commit). Verified: 14 tests pass and ruff is clean under halfhour-chime's config; the fact
  builder ran live against ES, GC and NQ at replayed times and returned the market-closed refusal
  at 21:2xZ (daily break).
NOT VERIFIED: a live model answer. The key the operator pasted (prefix oc_sk_) is not an
  OpenRouter credential: /api/v1/key answers "Missing Authentication header" for it, while an
  invalid sk-or-v1- key gets "User not found". An OpenRouter key is needed.
NEXT: the operator pastes the prompt into their builder app and sets OPENROUTER_API_KEY to an
  OpenRouter key; then one live `Bias ES` during market hours checks the model leg.
DECIDED: see "Ruled so far". Data access is `docker exec` psql, read-only through
  PGOPTIONS=-c default_transaction_read_only=on; the front month is resolved from minute_bars volume
  because public.active_contract is stale; API keys come from the operator's environment, never .env.prod.
  All three models go through OpenRouter (operator, 21:2xZ): typesafe/jev-router,
  deepseek/deepseek-v4.1-flash, meta/muse-spark-1.3-contributor (ids from OpenRouter's public
  /api/v1/models, 2026-09-28). Jev lists no supported parameters, so it gets no temperature,
  reasoning or JSON mode; the validator does not depend on JSON mode.
OPEN: none on the backend.
```

## The idea, in the operator's words

> I want to develop that last idea i presented to be something thats AI assisted, heres how it will
> work(my thoughts you can add or remove from): on request: I want bias as an outcome with these main
> analysis channels: cum delta, book liquidity, volume profile, large prints(over the past hour
> perhaps?) also consider the candlesticks that matter(perhaps the candlestick specialist can help
> here)

"That last idea" is the 30m-bias-plus-order-flow-entry card in
`docs/strategy-library/setup-cards.html`.

## Ruled so far (2026-09-28)

> its not creating an edge its just outputing a bias on request considering the facts its given and
> being used as a decision support tool - entry decisions will be mine. we can remove volume profile
> if its not live(i thought it was and we could use where the volume was traded and how price moved
> from those areas more than the poc and the value areas). answers to your questions: 1. lets chat
> about this later, 2. permission only with reasons, 3. what do you mean weighs the channels? 4. my
> idea is that the input will be: "Bias [PRODUCT]" for example Bias ES, 5. this relates to 1 and we
> will discuss it later

- **Purpose:** decision support. The tool states a bias from the facts it is given; entries are the
  operator's. It makes no edge claim.
- **Output:** a permission (LONG allowed, SHORT allowed, or none) with its reasons.
- **Input:** `Bias <PRODUCT>`, for example `Bias ES`. All three products.
- **Volume profile:** out while it isn't live. What the operator wanted from it is where volume
  traded and how price moved away from those areas, more than the POC and the value area.
- **Deferred to a later chat:** where the request is made (question 1) and whether the tool stays
  apart from the signal pipeline (question 5).

Second answers, same day (full quote in `tasks/operator-rulings.md`):

- **No specialists.** The tool reads the stored tables directly, so it is as fresh as the tape.
- **Volume profile is out for good**; the operator reads it themselves.
- **The model arbitrates**, with written guidance. This overrides my fixed-order recommendation
  (open question 1 below is closed).
- **Output:** permission, reasons, and a confidence level.
- **Where:** a page in `C:\Users\Tatenda Bwerinofa\Projects\halfhour-chime`. The operator's builder
  application designs the page as well as building it (corrected by the operator the same evening:
  "the builder will do the ui design too"), so the builder prompt leaves the look to it.
- **Models:** Jev first, then DeepSeek V4.1 Flash, then Muse 1.3 contributor.
- **My deliverable:** a prompt of instructions for the operator's builder app, not a plan: the
  computations, the algorithms, the model prompt and the guardrails against invention.

## Measured facts the design rests on

| Claim | Label | Evidence | Date |
|---|---|---|---|
| The `volume_profile` specialist is degraded on every row: 27 of 27 ES, 28 of 28 GC, 27 of 27 NQ over three days, `failure_class` `developing_va_unimplemented` ("No mechanical rule is implemented for volume profile yet.") | measured | `staging_specialist_findings`, `generated_at > now() - interval '3 days'`, grouped by instrument and key | 2026-09-28 |
| The specialist panel runs once an hour, on the hour, plus a few extra cycles, so a stored panel can be up to about an hour old when a request arrives | measured | ES `svi` rows over three days: 22:00Z, 23:00Z, then hourly to 20:00Z, extras at 07:06Z, 07:51Z, 08:53Z | 2026-09-28 |
| `candles` runs on all three products with 0 degraded rows in three days | measured | same query | 2026-09-28 |
| No channel's direction beat a coin at 60 minutes in September | measured | `docs/signal-review/2026-09-20/diagnosis.md` | 2026-09-20 |

## Open questions

1. **Arbitration** (the operator's question 3). When the channels disagree, what decides the
   permission: a fixed order written in rules (the 30m candle gives permission, the flow at the level
   can only veto, the model writes the reasons), or the model judging each time which channel
   matters more? My recommendation: the fixed order.
2. **Freshness.** A request needs the channels as of now, not as of the last hourly panel.
3. **The volume replacement.** Volume nodes (where volume traded) and how price left them, if the
   operator wants it built rather than dropped.
