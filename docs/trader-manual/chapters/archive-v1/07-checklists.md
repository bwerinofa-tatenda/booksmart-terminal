> # ⚠ SUPERSEDED FIRST DRAFT — DO NOT TRADE FROM THIS FILE
>
> This is the **first draft** of the trader manual, kept only as a record of what was believed
> before it was measured. **Parts of it are wrong in ways that could cost money** — the timing
> advice, the killzone windows and the dead-time verdict were all overturned by later measurement.
>
> **The current manual is `docs/trader-manual/chapters/`.** What changed and why is in
> `chapters/archive-v1/README.md`.

---

# Part 7 — Checklists

This is the manual compressed to what you can actually run during a session. Every item is
answerable in a few seconds from a chart or a named surface — nothing here requires re-reading a
chapter.

Each item carries its section reference so you can go back to the reasoning when an answer
surprises you.

---

## A. Pre-session — done once, before you trade

Ten minutes. Produces a written plan, not a feeling.

| # | Question | Where to look | Reference |
|---|---|---|---|
| A1 | What did **yesterday's daily candle** do — which archetype? | Daily chart | 3.2 |
| A2 | Was it **contested**? If yes, today is a decision day — do not predict it. | Daily chart | 3.2, Card 11 |
| A3 | What is the **displacement** state — balanced, drifting, trending? | Open-to-close over the recent window | 3.1 |
| A4 | What is the **range** state — quiet, elevated, expanded? | High-to-low, same window | 3.1 |
| A5 | Do A3 and A4 **disagree**? Expanded + balanced = churn, no trend trades. Expanded + trending = climax risk, shorter clock. **Read both axes over the *same* window.** | The 2×2 | 3.1 |
| A6 | How was the last **4-hour candle constructed** — one impulse, or continuous? | Drop to 15m | 3.3 |
| A7 | Where are **value, POC, and the prior naked POC**? | Volume profile | 4.1 |
| A8 | Is there a **scheduled release** today, and at what time? | Economic calendar | 2.7, Card 10 |
| A9 | Is today an **expiry, month-end or quarter-end**? | Exchange calendar | 2.7 |
| A10 | Is the product **near a contract roll**? If volume has started migrating to the next month, your levels and your feed may not be on the same contract. | Exchange calendar / volume by contract | 2.7 |
| A11 | **Write today's loss limit down, as a number, before the first trade.** Not a feeling, not "I'll know." | — | 8.5, D8 |
| A12 | **Write the plan**: which two cards are live today, and which level decides between them. | — | Part 6 |

> **If A2 is yes and A12 is hard to write, that is the correct outcome.** Prepared, not predicting.
>
> **⚠ A3–A5 are prompts to look, not gates.** No window and no thresholds are printed anywhere in
> this manual, and the two regime classifiers have never labelled a live bar. Fix your window before
> the session and keep it fixed; otherwise these three items will agree with whatever you already
> intended to do. **Quiet + trending cannot occur** — if you read it, your two axes are on different
> windows (§3.1).
>
> **A11 is the only item on this list that cannot be done later.** A loss limit chosen after the
> losses is not a limit. D8 is unenforceable without it, and D8 is the one stand-aside condition
> that does not depend on reading the market correctly.

---

## B. The gates — both must pass, before anything else

These are the two checks you can make without an opinion, and they are the two a trader who wants
to be in a trade will skip.

### Gate 1 — Timing

| # | Question | Pass condition | Reference |
|---|---|---|---|
| B1 | Is the clock in a window where this product actually trades? | **ES/NQ:** 09:30–11:00 ET. **GC:** 09:00–11:00 ET (+08:30 on release days). | 2.8 |
| B2 | Is it inside the first minute of the cash open? | If yes — **wait.** 3× normal volatility. | 2.4 |
| B3 | Is it 16:00 ET on ES/NQ? | If yes — **that volume is not information.** | Card 9 |
| B4 | Is it overnight on ES/NQ? | If yes — levels are information, not trades. | 2.5 |
| B5 | Does my expected duration run into the **17:00–18:00 ET CME break**? | If yes — do not open it. You cannot manage or exit through a halt, and the reopen can gap past your stop. | 2.7 |
| B6 | **Is the data live?** Is the tick feed connected, and is the last print recent? | A stale chart looks exactly like a quiet market. | 9.5, 8.x |

**Fail Gate 1 and stop reading the other indicators**, because you will find a reason.

> **B6 is not paranoia.** The tick feed's measured uptime on ES/NQ during soak was **68–74%**, with
> 299 reconnects and multi-hour outages, and history backfill fills the chart in afterwards so the
> gap is invisible in hindsight. A flat delta and an untouched level may mean nothing is happening,
> or may mean nothing is arriving. **You cannot tell these apart from the chart** — check the
> connection, not the candles.

### Gate 2 — Geometry

| # | Question | Pass condition | Reference |
|---|---|---|---|
| B7 | Where does the **stop** have to be, given the noise band on my entry timeframe? | Fixed by the market, not by preference | 8.1 |
| B8 | Where is the **first target** — what structure? | A real level: opposite edge, prior HVN, or the POC **in balance only** | 4.1 |
| B9 | Is B8 **at least as far** as B7, **after subtracting spread and slippage from B8 and adding it to B7**? | R ≥ 1 on the numbers you will actually get filled at | 8.4 |
| B10 | If no — **skip.** | Never solve it by moving B7. | 8.1 |

> **Gate 2 is yours alone.** The system does **not** enforce it: R is a *scored penalty*, not a
> hard gate, and **sub-1R signals emit normally** (Part 8 §8.4). If you are waiting for the
> emission gate to filter these out, it never did.
>
> And B8 is `ASSERTED` on every card in Part 6 — **no target in this manual has ever been
> measured** (C-052). Gate 2 is therefore a *reason to skip a trade*, never a reason to take one:
> a pass tells you only that the geometry is not obviously against you.

---

## C. Pre-entry — the trade itself

| # | Question | Reference |
|---|---|---|
| C1 | **Which card is this?** Name it. If you cannot, you do not have a setup. | Part 6 |
| C2 | Do **all** of that card's context preconditions hold? If one fails, this is a different card. | Part 6 |
| C3 | Is there **a level**? Absorption and divergence in open air are noise. | 5.5 |
| C4 | Am I **outside value**, and is it **early or late** in the session? Late excursions are rarer and mean more; late "balanced" reads are partly artefact. | 4.2 |
| C5 | Did price **build** at the new level, or just visit? Acceptance is what built, not what bounced. **⚠ Judgement, not a rule** — "acceptance" has no number and the system has no acceptance test. `VALUE_ACCEPT` does *not* answer this. | 4.3 |
| C6 | How many **independent dimensions** confirm — not how many indicators? There are **five**, and flow is **one** of them. | 1.5, 5.7 |
| C7 | Is 10-minute delta in the **top quartile** in the direction I want to trade — **NQ ≥ 15.9, ES ≥ 33.9, GC ≥ 6.3**? If yes — **do not initiate.** | Card 8 |
| C8 | Have I named the **invalidation**, separately from the stop? | 8.2 |
| C9 | Is my **size** computed from the stop distance, not a fixed lot? | 8.5 |
| C10 | Am I already in a **correlated** position? Long ES + long NQ is one trade. | 8.5 |

### The dimension count — C6 expanded

There are **five** dimensions, not six. Count these, not indicator panels:

- [ ] **Flow** — SVI and cumulative delta → **these two are ONE vote.** They are the same signed
      volume differently transformed. The system's own order-flow leg is **not** a third
      signed-volume series (Part 1 §1.5), so do not add it as one.
- [ ] **Volume profile** — position relative to value
- [ ] **Book liquidity** — resting size, **and absorption**, which is a *reading of* book liquidity
      at a level, not a separate dimension *(≈1.5 votes, not 2, when it coincides with a profile
      level)*
- [ ] **Options / gamma**
- [ ] **Large prints** — clusters, not lone prints

**The first draft listed six**, splitting absorption out from book liquidity. That inflated every
confluence count by one on exactly the setups where absorption is the reason you are interested —
the code's own comment warns that presenting absorption as a separate votable row "would invite the
brain to double-count a dimension the code cannot represent," and the first draft did precisely
that.

**Three independent dimensions is a strong setup**, out of five — which is a higher bar than it was
out of six. Three flow indicators agreeing is one.

---

## D. Stand aside — any one of these is enough

| # | Condition | Reference |
|---|---|---|
| D1 | Range expanded, price balanced, and it has been going on for **hours** — failed auction. | Card 7 |
| D2 | Gate 1 fails. | B1–B6 |
| D3 | Gate 2 fails and the only way to fix it is a tighter stop. | B10 |
| D4 | 10-minute delta is in the **top quartile** (NQ 15.9 / ES 33.9 / GC 6.3) in the direction I want to trade. | Card 8 |
| D5 | Yesterday was contested and today's level has not resolved. | Card 11 |
| D6 | Expiry / rebalance day, and the signature I am reading is a flow signature. | 2.7, 1.3 |
| D7 | I cannot name which card this is. | C1 |
| D8 | **I have hit my daily loss limit.** | 8.5 |

---

## E. In the trade

| # | Question | Action |
|---|---|---|
| E1 | Has the **invalidation** occurred — not the stop, the reason? | **Leave.** You are in a different trade than the one you chose. (8.2) |
| E2 | For a fade: is volume/time now **building** at the excursion level? | That is migration. Leave. (Card 1 invalidation) |
| E3 | For a break: has price **reclaimed** the level? | The break failed. Leave. (Card 4 invalidation) |
| E4 | Has the range **expanded** beyond what my stop was sized for? | Reduce. The stop is now the wrong size. (Card 7) |
| E5 | Delta thrust in my direction, and I am profitable? | Manage, don't add. Tighten to structure or take partial. (Card 8) |
| E6 | Am I past my thesis timeframe with nothing happening? | The premise is stale. Exit on your terms. |
| E7 | Has the tape gone **quiet** — no prints, delta flat, level untouched? | **Check the connection before you interpret it.** A dropped feed and a dead market look identical. (9.5) |
| E8 | Is the **17:00 ET halt** approaching? | Close it, or accept that you are holding through an hour with no market and a gap risk at the reopen. (2.7) |

> **E2 and E3 are judgement calls, not rules.** "Building" and "reclaimed" have no numbers in this
> manual and no detector in the system. Make the call explicitly and note that you made it — do not
> record it afterwards as though a gate fired.

> **E1 is the item that most often goes unused.** Waiting for the stop when the reason has already
> died means letting the stop make the decision — and the stop knows nothing about your thesis.

---

## F. After the session

Short, and the only thing here that compounds.

| # | Question |
|---|---|
| F1 | Which **card** was each trade? If any trade has no card, that is the finding. |
| F2 | Was the stop **outside the noise band** at entry? Record the noise band and the stop distance separately. |
| F3 | Did I exit on **invalidation** or on the **stop**? |
| F4 | For losses: did the **thesis** fail, or did the **geometry** fail? |
| F5 | Any signature I traded that this manual does not have a card for? Write it down — that is how Part 6 grows. |
| F6 | **What did I actually get filled at, versus where I clicked?** Record entry slippage and stop slippage separately, in ticks. |

**F6 exists because nothing else in this manual accounts for it.** Every R in Part 8 is computed on
chart prices. Your realised R is computed on fills, and the gap between them is largest in exactly
the conditions the cards describe — the open at 3× volatility, a macro release, a level breaking.
A setup that is 1.2R on the chart can be below 1R in the account, and only your own record will
tell you by how much.

**F4 is the one that matters most.** The single most important measurement behind this manual is
that 115 of 115 invalidated signals were closed by ordinary oscillation rather than by the thesis
failing — a geometry failure that looked exactly like a signal failure. If you do not separate
these two in your own record, you will conclude that good setups do not work, and you will be
wrong for a reason you could have measured.

---

## G. Before you rely on any surface

Run these when something looks wrong, or after any deployment. Every one is a single command
(Part 9 §9.4).

- [ ] Are the **specialists** on? *(Currently: no.)*
- [ ] Is `VALUE_REJECT` producible? *(Currently: no — read rejection yourself.)*
- [ ] Is the **LLM** in the signal path? ***(Currently: YES.)*** The `mech` switch removed the
      specialist commentary, **not** the model. A model call still sits on the path a signal takes
      to your screen (Part 9 §9.1, C-049). Treat the wording of anything that reaches you as
      generated, not as a field read out of the database.
- [ ] Do signals carry a **stop**? ***(Currently: yes — and that is the hazard, not the comfort.)***
      A signal can arrive carrying a stop **you did not choose**, derived from a short recent
      window, **with no marker on the wire saying it is a placeholder.** Its R prints as 1.000
      exactly, by construction, which is a tell but not a warning. Place your own from the noise
      band (§8.1) and treat the one on the wire as decoration. (Part 8 §8.6, C-050)
- [ ] Are the **regime classifiers** on? *(Regime **transitions** are explicitly switched off — the
      code exists and is disabled. Read the two axes yourself.)*
- [ ] Is the **developing value area** on? *(No — you are seeing session-to-date value.)*
- [ ] Is the **tick feed** connected, and when was the last print? *(Measured soak uptime 68–74%
      on ES/NQ, 299 reconnects. Backfill hides the gap afterwards.)*
- [ ] Is the product still on the **front-month contract** you think it is? *(GC was repointed
      2026-08-03 after four dark days on a stale pin.)*

**None of these announce themselves when they go dark.** That is why the checklist exists.

> **The two flipped answers above were wrong in the first draft, and both were wrong in the
> reassuring direction** — the manual told you the LLM was out of the path and that no stop was
> attached. Neither is true. If you have been relying on either, re-read Part 8 §8.6 and Part 9
> §9.1 before your next session.
