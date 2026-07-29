# SIGNAL LAB — research sprint

**Opened 2026-07-29** on operator instruction, to hold the signal-quality work that has been
accumulating as side-findings of unrelated tasks. `work-inventory.md` remains the single source of
truth for *planned build work*; this document holds **research** — the questions that must be
answered before anyone can say what to build.

The distinction matters because most of what follows is not a defect. It is the system behaving as
configured, in ways nobody chose deliberately, on the path that produces the signals a trader acts
on. A bug register cannot hold that. Each work package below states the **decision a trader makes**
that the finding bears on; anything that cannot be tied to one does not belong here.

**Reading rules.** Every claim is marked `MEASURED` (observed live, with the command), `READ`
(established from source, file:line) or `UNVERIFIED` (reasoned, not checked). Do not promote an
`UNVERIFIED` line by citing it elsewhere. Where a prior record contradicts a measurement here, the
measurement wins and the stale record is named so it can be corrected.

---

## Standing operational fact — established 2026-07-29, applies to every WP below

`MEASURED` **`./config:/app/config` is a bind mount** (`docker-compose.yml:38,72` and the NQ service).
Therefore:

* **Config and template changes go live on a container restart. They do NOT need a deploy.**
* **Code changes do.** The running image is `d48dd96`; HEAD is 27 commits ahead of it.

This single fact resolves an apparent contradiction that would otherwise have cost a re-rooting: the
regime ladder from `cfee48a` is live *right now* despite `cfee48a` being one of the 27 undeployed
commits. Anyone reasoning about "what is running" must split the question in two.

---

## WP1 — The LLM substrate is running on one leg, and nobody would know

**Trader decision it bears on:** whether to trust the bias the specialist panel prints, and whether
an absent signal means "no setup" or "the model never answered".

`MEASURED` 2026-07-29, 14h of container logs across all three products.

| finding | evidence |
|---|---|
| DeepSeek returns HTTP 402 continuously, and has for at least 14h | 941 / 932 / 918 `Insufficient Balance` lines on GC / ES / NQ; **zero** successful DeepSeek completions |
| 100% of LLM output is fallback output | GC: 150 successes, 150 tagged `generated via fallback`. Nothing succeeds on a primary. |
| The **specialist panel** has exactly **one** reachable leg out of six | `load_ai_config()` inside the running GC container returns `specialist: primary=deepseek-v4-flash, fallbacks=[nvidia/nemotron-3-super-120b-a12b:free@openrouter]` — **one** configured fallback. The chain the orchestrator actually walks is `[deepseek/v4-flash ×3, openrouter/nemotron-3-super:free, deepseek/v4-pro, deepseek/chat]`: positions 5–6 come from `PROVIDER_ALT_MODELS["deepseek"]` (`orchestrator.py:449`) and share the dead account. |
| That one leg is measurably failing | 17 / 15 / 17 specialist DEFERs in 14h. 15 of GC's had a measured failure on the free leg — `ResourceExhausted: Worker local total request limit reached (82/32)`, and `[Errno -5] No address associated with hostname` which took out four specialists in the same second. |
| The panel is the **sole** production bias source | `config.py:266-269`, verbatim: the sole bias source for both macro and micro. |
| It is the **thinnest** chain of any role | Same probe, all four roles: **specialist 1** working leg, brief 2, veto 2, micro 3. `.env.example:216` ships **two** for the specialist — production is worse than the shipped example on the role that hurts most. |
| Signal generation burns 5 of 8 attempts on certain failures | 10 / 10 / 9 `Signal generation failed` in 14h. One GC failure: `SlotBudgetExhausted('abandoned after 6/8 attempts: slot LLM budget exhausted (15.0s left of the slot, floor 15s)')` — the dead primaries ate the budget S09 reserved for the working legs. |

**The role-chain probe**, since three separate sessions have now reconstructed this from logs and one
of them got it wrong. It resolves the *running* config, prints model slugs only, and touches no key:

```powershell
docker exec booksmart-booksmart-1 python -c "from booksmart.config import load_ai_config as f; c=f(); [print(f'{r:10s} primary={p:22s} fallbacks={q}') for r,p,q in [('specialist',c.specialist_model,c.specialist_fallback_models),('brief',c.brief_model,c.brief_fallback_models),('veto',c.veto_model,c.veto_fallback_models),('micro',c.micro_model,c.micro_fallback_models)]]"
```

Result 2026-07-29 (GC):

```
specialist primary=deepseek-v4-flash      fallbacks=nemotron-3-super:free@openrouter
brief      primary=deepseek-v4-pro        fallbacks=nemotron-3-ultra:free@openrouter, nemotron-3-super:free@openrouter
veto       primary=qwen3.7-plus           fallbacks=qwen3.7-plus@alibaba, nemotron-3-super:free@openrouter
micro      primary=deepseek-v4-pro        fallbacks=qwen3.7-plus@alibaba, nemotron-3-ultra:free@openrouter, nemotron-3-super:free@openrouter
```

### WP1-a — The misattribution trap (read this before diagnosing anything LLM-shaped)

`READ` `orchestrator.py:765-776` appends configured fallbacks **before** the legacy
`PROVIDER_ALT_MODELS` DeepSeek alternates. A chain that actually died on the **OpenRouter** leg
therefore still logs `Last error: RuntimeError('deepseek API request failed (402)')`.

Every one of the 15 measured GC DEFER lines misattributes its own cause. Any future analysis that
counts `402` in logs and concludes "DeepSeek is the problem" will be counting this artifact. The
real cause in those 15 cases was OpenRouter rate-limiting.

### WP1-b — Spend is structurally unobservable

`READ` `OpenRouterProvider` requests `payload["usage"] = {"include": True}` (`providers.py:496`) and
then reads only token counts, discarding the returned cost. `AIResponse` (`providers.py:161-172`)
has **no cost field**. So "the briefs are free" is inferred from the `:free` substring in a model
slug, never measured — and in the same window the system served 49 signal generations on **paid**
`alibaba/qwen3.7-plus`.

**Open question:** what does a day actually cost? No command in the system can currently answer it.
That is itself the finding.

### WP1-c — Latent exposure if the env overrides were lost

`READ` The committed defaults are materially worse than what is running. `brief_fallback_models = ""`
(`config.py:224`) and `veto_fallback_models = ""` (`config.py:232`) are **empty**; `CROSS_PROVIDER_FALLBACK`
(`orchestrator.py:454-456`) has no `"deepseek"` key at all. On defaults alone the brief chain would
exhaust (dark) and the veto would fail closed. Everything holding this up is env.

### WP1 — corrected records

`MEASURED` **The veto does not touch DeepSeek.** Primary and first fallback are both
`qwen3.7-plus` (the fallback provider-pinned to Alibaba), free nemotron behind them;
`VETO_UNAVAILABLE` occurred **0 times** in 14h across all three products, and ES's `Veto pass` lines
name `alibaba/qwen3.7-plus`.

Two records now read as stale — **work-inventory D44** and the `veto-fails-closed-2026-07-26` memory,
both of which record `AI_VETO_MODEL=deepseek-v4-flash`. Neither was wrong when written: D44's fix
*prepended* qwen to the **fallback** list and deliberately left the primary alone. The **primary has
since been changed too**, to `qwen3.7-plus`. I did not make that change and cannot date it; the
measurement only establishes where it stands now. The practical consequence is what matters: the veto
is the one role with **no DeepSeek leg at all**, so it is the one role a top-up would not improve —
and the records currently imply the opposite.

`MEASURED` **D10 is already satisfied — close it.** It asked for `qwen3.7-plus@alibaba` as **micro's
FIRST fallback with nemotron behind it**; the running config is exactly that. Note this is a
*different* role from the veto correction above, and conflating the two is easy — the same model slug
appears in three of the four chains for three different reasons. D10 is about micro because micro
writes the signal text.

---

## WP2 — NQ never emits signals

**Trader decision:** whether NQ silence is information about the market or information about the
system. Today it is not possible to tell, which makes NQ unusable as a decision input.

**Status: NOT INVESTIGATED — deliberately.** Operator observation 2026-07-29, deferred by explicit
instruction to be done properly alongside other missed opportunities the operator has been
collecting. **Do not start this in isolation.**

Recorded now only so the starting context is not lost. Candidate directions, none checked:

* ES and NQ run `mode=observe`, GC runs `mode=live` (`MEASURED`, WP4). Establish first whether NQ
  *generates* signals and drops them, or never generates. These are different problems and the
  logs distinguish them.
* NQ carries the NATS consumer overflow (`#68` fix 2, held) and its own warm-up gating. A
  warm-up-gated specialist produces no signal to emit — that would be an upstream cause, not a
  signal-path one.
* ES emits (3 `Veto pass` lines in 14h, all `alibaba/qwen3.7-plus`) while NQ shows none. Whatever
  separates ES from NQ is the discriminator, and it is *within* the observe cohort — so `mode`
  alone cannot be the explanation.

---

## WP3 — Regime ladder: the short end, by design, will not discriminate

**Trader decision:** whether a 5m BALANCED/QUIET reading is a statement about the market or the
ladder's floor. If the bottom bucket holds ~97% of observations, the reading carries almost no
information and should not be weighted as if it did.

`MEASURED` 2026-07-29, recomputed from `minute_bars` over 120 days (GC 91,919 / ES 65,665 /
NQ 63,978 bars), replicating the provider semantics exactly.

**The operator's instinct was right, and the fix has already shipped.** Under the ladder live until
2026-07-28T18:56Z, the 5m rung read BALANCED **96.1–96.9%** and QUIET **97.2–97.9%** of the time —
roughly one look in thirty showed anything else. `cfee48a` (#129) re-seeded onto a tapered anchor
schedule and **narrowed** the bottom buckets by ~12pp at 5m on both axes across all three products.
It went live on the container restart at 18:56Z (see the bind-mount note above).

The new ladder was verified live, not assumed: post-restart transitions bracket the **new**
thresholds and exclude the old ones on all 10 monitored rung/axis pairs — e.g. `GC PRICE 15m`
brackets `6.40 … 8.20` around the new `7.5` and excludes the old `10.0`, while every pre-restart
minimum-to-leave sits exactly on the old value.

**The residual research question, which is a design ruling and not a bug.** Even post-fix, 5m remains
BALANCED ~84% and QUIET ~86–88% — five looks in six. That is deliberate: #129 anchors drift/elevated
at p85@5m tapering to p63@24h, and a flat percentile was **measured and rejected** (it tripled
published transitions for no gain in label persistence and made the cross-horizon read tautological).

So the open question is not "are the thresholds wrong" but: **should the short-end anchor of the
taper alone move (p85@5m → ~p70), putting 5m near 70% BALANCED while preserving the monotone taper
that makes "15m drifting while 8h trends" meaningful?** That trades short-end sensitivity against
false transitions. It needs a ruling and a measurement of the resulting transition rate, not a
config edit.

Ruled out with checks, so nobody re-derives them: units/scale mismatch (seeding and live computation
use the identical definition; independent recomputation reproduces the calibrator's own frequencies
to <0.5pp); different window or aggregation; stale seeds (re-seeded from 120d ending 2026-07-28); a
genuinely quiet sample; and a bottom-bucket default — the classifiers return `None`, never
BALANCED/QUIET, on missing input (`price_regime.py:71-75`, `vol_regime.py:61-65`), nulls pass
through uncoerced (`serializers.py:798-800`), and `window_fill_pct` is observability-only, never a
gate (`regime_transitions.py:31`).

**Also found:** `scripts/{gc,es,nq}_regime_cdf.json` are **stale pre-#129 artifacts** recording the
OLD rungs. They read like current calibration and are not. Either regenerate or delete them.

**Also found:** regime labels are **not logged at all** — 0 hits for `BALANCED`/`QUIET`/`price_regime`
across 24h of all three containers. The only observable is the `regime_transitions` table, which
covers just the three detector-monitored rungs (15m/30m/1h). The other six rungs of the ladder are
unobservable after the fact. Any future study of ladder behaviour needs this fixed first.

---

## WP4 — ES/NQ deliver nothing to Telegram, and the switch is all-or-nothing

**Trader decision:** whether the shadow products can be watched at all without opening the terminal.

`MEASURED` 2026-07-29. Full root cause and the three options are on task **#137**; summarised here
because it constrains WP2.

ES and NQ **generate** their briefs successfully and then drop them at the send choke point:
`bot.py:316-317` is `if self.mode == "observe": return False`, the first statement in
`_send_to_topic`. GC is `mode=live`, ES and NQ are `mode=observe` (each container's own startup log,
`main.py:1660`). ES logs **zero** Telegram errors — nothing is attempted over the network.

`READ` The constraint: **`instance.mode` has exactly one consumer in all of `src/`** — `main.py:2814`,
into the bot. It gates nothing else. Emission is gated separately by `features.emission_decision`
(`main.py:2598-2599`). So flipping ES/NQ to `live` switches on **all** their outbound Telegram —
briefs *and* shadow signals — while changing no decision logic. "Briefs but not signals" is not
expressible in config today; it needs per-category suppression, and the thread-id whitelist at
`bot.py:318-320` is the natural seam since a `None` category is already dropped independently of mode.

---

## WP5 — Operator's missed-opportunity set

**Placeholder, opened 2026-07-29.** The operator has been collecting observations of setups the
system did not surface. To be populated and worked together with WP2 rather than piecemeal.

The reason for holding them together: a single missed setup has too many candidate causes to
diagnose alone (warm-up gate, LLM chain exhaustion, veto downgrade, emission mode, threshold floor —
every one of which is live in this document). A *set* of them, cross-referenced against the same
window's logs, discriminates between causes in a way that one instance never can.

---

## Decisions needed from the operator

| # | question | why it cannot be decided without you |
|---|---|---|
| R1 | Top up DeepSeek, or commit to the free substrate and harden it? | A top-up fixes the DEFERs and the slot-budget kills at once. Committing to free instead is legitimate but then the specialist needs a second leg regardless. Cost data does not exist (WP1-b), so this is a judgement about spend, not a calculation. |
| R2 | Add a second non-DeepSeek leg to the specialist chain? | Recommended independently of R1 — it is one env entry, `.env.example` already ships two, Alibaba is configured and working, and without it the same DEFERs recur on the next OpenRouter spike whether or not DeepSeek is funded. |
| R3 | Move the taper's short-end anchor (p85@5m → ~p70)? | Trades 5m sensitivity against false transitions. #129 already measured and rejected the extreme version; this is the middle. |
| R4 | #137 — leave ES/NQ silent, flip to live, or build per-category suppression? | The observe posture was a deliberate relaunch decision; changing it is yours. |
| R5 | Regenerate or delete the stale `*_regime_cdf.json` files? | They currently read as live calibration and are not. |

---

## Decision log — this document

| id | decision | evidence | reversible? |
|---|---|---|---|
| **L1** | Signal-quality research is split out of `work-inventory.md` into this document; the inventory keeps a single pointer line. | Operator instruction 2026-07-29. The inventory is a build queue; these are open questions, and mixing them made both harder to read. | Yes — merge back by inlining. |
| **L2** | WP2 (NQ emits no signals) is recorded but **not investigated**, on explicit operator instruction, to be worked with WP5. | Operator instruction 2026-07-29. Also independently sound: WP5 explains why a set diagnoses better than an instance. | Yes. |
| **L3** | The regime-threshold question is ruled **(a) thresholds genuinely too wide — already fixed and live**, not a bug in the classifier. | 120d recomputation + live bracketing of all 10 monitored rung/axis pairs post-restart; five alternative explanations each individually ruled out with a check. | It is a measurement; it reverses only on contrary evidence. |
| **L4** | D44 and the `veto-fails-closed-2026-07-26` memory are marked **superseded, not wrong** (the veto *primary* has since moved off DeepSeek to `qwen3.7-plus`); **D10 is closed as already-satisfied**. | Role-chain probe above; 0 `VETO_UNAVAILABLE` in 14h; ES `Veto pass` lines name `alibaba/qwen3.7-plus`; micro's first fallback is `qwen3.7-plus@alibaba`, verbatim what D10 asked for. Provenance of the primary change is unknown and is recorded as unknown rather than guessed. | Yes. |
| **L5** | Every chain claim in WP1 is sourced to the **role-chain probe**, not to log inference. | Logs misattribute the failing leg by construction (WP1-a), so a chain reconstructed from a `Last error:` line is unreliable — that is how the veto came to be recorded as DeepSeek-primary in the first place. | It is a method, not a decision. |
