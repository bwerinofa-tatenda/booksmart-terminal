# The bias surface — plan

```
STATUS:       PLANNED, not started. Design ratified in conversation 2026-08-28.
LAST UPDATED: 2026-08-28T09:56:21Z, first write.
DONE:         nothing in this plan. Its precondition shipped as a9214d83 (D464,
              per-product conviction thresholds) and 6b0af4a8 (ledger 8.27).
NEXT:         L1 step 1 — the red test in tests/websocket/ asserting a LIVE
              SIGNAL_CREATED frame for an episode-emission payload carries
              status EMISSION and the six bias keys. Nothing is dispatched and
              no agent is running.
DECIDED:      the mark lives in the time gutter, not the price field (§4.1);
              the tether extends on hover to `level_price` (§4.2); the bubble
              gains a meter rather than a second card component (§4.3);
              hover-peek plus click-to-pin, reversing the never-pins call
              (§4.4); the WS path is a second `deliver`, never an event-bus
              publish (§5, hazard H1).
OPEN:         whether ES and NQ get armed at all (operator). Whether L5 ships
              at all, or the intel link is deferred (operator, after L3 is on
              screen). The marker-toggle store is UNMEASURED (§6, M1).
```

**Design authority:** the conversation of 2026-08-28 and the published artifact
(`https://claude.ai/code/artifact/4723dad1-cdd2-417d-b985-c0a72a63fdd4`). The
ledger arithmetic is P4, the delivery path is P7, and the thresholds this surface
displays are **D464**.

**Implementer:** Opus at high effort. This plan is written to be executed without
re-deriving anything below; every claim in §2 was measured on 2026-08-28 and
carries the anchor it came from.

---

## 1. ⛔ The correction this plan opens with

**I told the operator that a bias emission "has no volume and no price". The
no-volume half is right. The no-price half is wrong, and it was wrong in the
published artifact too.**

`EpisodeEmission` (`signals/episode_emission.py`) carries **`level_price`** — the
*confirming episode's* level, taken from `decision.fresh_confirmation`, and its
own docstring is explicit that this is the confirming episode's level rather than
the triggering one's. It reaches the stored payload as `level_price` and it
reaches Telegram inside `reasoning`.

What it does **not** carry is an entry, a stop or targets, and the class says so
in as many words: *"Carries no entry, no stop and no targets ... inventing the
rest would put a trade instruction on a phone that no measurement supports."*

**This improves the design rather than breaking it, and it makes the operator's
own question 1 the better idea.** The hover tether now has a real terminus — the
level the confirming episode resolved at — instead of the bar's close, which was
the best I could offer while believing there was no price. It is also *cheaper*
to implement, because `level_price` is a scalar on the payload and needs no
bar lookup at all: one pass through the existing price scale.

§4.1 re-derives the gutter decision from scratch against this correction rather
than assuming it survives.

---

## 2. Measured ground truth

Everything here was read on 2026-08-28 at `88ba4390`. Anchor on the identifiers;
the line numbers are hints and this repo's drift is documented as non-uniform.

| # | fact | where |
|---|---|---|
| F1 | The stored emission payload carries `episode_emission`, `episode_type`, `confirming_at`, `level_price`, `conviction`, `conviction_threshold`, `bias_reasoning`, and `confidence: "LOW"` hardcoded. **No `status` key, deliberately** — its absence is what keeps an emission out of the LONG/SHORT+ACTIVE rehydration in `load_active_signals`. | `EpisodeEmission.to_signal` |
| F2 | **There is NO live WebSocket path for an emission.** `EpisodeEmissionService` subscribes to `EpisodeArmed`, persists with `save_signal`, then calls one `deliver`, and `main.py` passes `deliver=bot.broadcast_signal` — Telegram. Nothing publishes `SignalGenerated`. The dashboard sees an emission only on a history fetch. | `EpisodeEmissionService.on_armed`; `main.py:3428-3432` |
| F3 | History labels it correctly. `normalize_signal_full` routes status through `_history_signal_status`, which returns `"EMISSION"` for a payload carrying `episode_emission` and falls back to `ACTIVE` otherwise (D460). | `serializers.py:516-526` |
| F4 | **The live branch does not.** `serialize_signal_generated`'s full branch is `signal.get("status") or "ACTIVE"` and never calls `_history_signal_status`. This is **latent, not live**: by F2 no emission reaches it today. It becomes a real defect the moment L1 adds the WS path, so L1 must fix it in the same phase it creates the exposure. | `serializers.py:409` |
| F5 | **Neither normalizer forwards the bias payload.** Both have a passthrough tuple; history's is `("emission_decision", "declared_confidence", "placement_path", "episode_emission")` and live's is the first three only. `conviction`, `conviction_threshold`, `level_price`, `episode_type` and `confirming_at` are forwarded by neither. The payload is stored complete and transmitted empty. | `serializers.py:423`, `:553-560` |
| F6 | A chart signal pin **requires a price**: `SignalPinLive { ts, price, dir }`, commented *"needs a price"*. An emission has no `entry_price`, so once `episode_emission` rows reach the overlay layer they are either dropped or drawn at a junk price unless routed out first. | `overlays/data.ts:118-122` |
| F7 | The marker card is a **pure function over a tagged union**: `markerCardContent(hit, decimals)` switches on `hit.kind` across `largeTrade`, `absorption`, `sweep`, `signal`, `reaction`, `lqm`. Content model is `MarkerCardContent { accent, label, rows, time, note? }`, rendered by an **imperative** `writeMarkerCard(host, content, pos)`. | `markerCardContent.ts`, `MarkerInfoCard.tsx` |
| F8 | **Hover already exists and is already per-frame.** *"The engine owns the hover: it coalesces to one hit-test per frame and suppresses the card for every reason it can see for itself."* `useMarkerInfo` owns only the two it cannot: an armed drawing tool, and `Escape`. | `useMarkerInfo.ts:4-6` |
| F9 | Marker radius is `clamp(22·√(volume / maxSameKindInView), 6, 22)` — 12 to 44 px diameter, **relative to what is in view**. So size is a channel that already carries meaning. | `overlays/format.ts:30`, `relativeRadius` |
| F10 | A cross-surface locate mechanism already exists, in the **list→chart** direction: the tape writes `?t=<epochSeconds>`, `useChartLocate` does `scrollToTs` then `flashAt`, pages history backward at most 5 × 1500 bars, then toasts `outside loaded range`. | `useChartLocate.ts` |
| F11 | **Naming collision.** `features/intel/decision.ts` already exports `EMISSION_FLOOR` (2.5), `EMISSION_TIER_MEDIUM` (4.0), `EMISSION_TIER_HIGH` (6.5). That is the **specialist AI decision** scale and has nothing to do with an episode emission. | `features/intel/decision.ts:20-22` |
| F12 | The list surface is `features/intel/SignalBoard.tsx`, whose card model treats confidence as *"a tier string (\"HIGH\") or a 0..1 number"*. An emission arrives with the tier string `"LOW"` **and** a separate `conviction` float, so a naive row shows LOW beside 0.71. | `SignalBoard.tsx`, `signalCard.ts:27` |
| F13 | The peer session's marker-card work has **landed and the tree is clean** (`26e12ec0 feat(chart): show the marker card on hover`, `cf093da1`). It is no longer in flight, so `markerCardContent.ts` and `MarkerInfoCard.tsx` are editable — but they are three days old, so treat them as recently-changed territory and re-read before editing. | `git log`, `git status` |

**The one-sentence summary of F1 to F5:** the backend computes and stores the
entire bias payload correctly, and then the wire drops all of it and, on the live
path that does not exist yet, would mislabel what is left.

---

## 3. Layers

Five, in dependency order, each shippable on its own. This follows the repo's
"grow in layers" principle: **L1 and L2 alone are a complete, useful surface**,
and everything after them is depth on something that already works.

| layer | what lands | value on its own |
|---|---|---|
| **L1** | the wire carries the bias payload, live and history, labelled EMISSION | closes F4 + F5; the dashboard stops lying about what an emission is |
| **L2** | the BIAS row on `SignalBoard`, default-hidden with a live count | the surface the operator asked for, complete |
| **L3** | the chart mark: routing, the gutter capsule, hit-test, card case | bias becomes visible where context belongs |
| **L4** | hover-extend the tether to `level_price` | answers "at what level did the book lean" |
| **L5** | click-to-pin and the intel link | the "why did this happen" depth |

**Stop after L2 and reassess.** L3 to L5 are worth building, but L2 on screen is
what tells the operator whether the row reads the way the artifact promised, and
that judgement is theirs.

---

## 4. The design decisions, and what each one is answering

### 4.1 The mark lives in the time gutter — re-derived after the §1 correction

The original argument had three legs. The correction kills one of them, so it is
worth stating which two are load-bearing.

1. **Size already means relative volume (F9), and an emission has no volume.** A
   mark that joined that scale would state a magnitude it does not have; one
   larger than 22 px would claim to be the biggest print in view. **STANDS.**
2. ~~It has no price, so placing it at one would be a fabrication.~~ **FALLS.**
   `level_price` exists (§1).
3. **It must not read as actionable.** A mark in the price field, at a level, in
   a family where every neighbour is a tradeable print, is read as a level to
   act on. That is the exact confusion the whole design exists to prevent.
   **STANDS.**

A fourth leg appears once leg 2 falls, and it is specific: **`level_price` is the
confirming episode's level, not the emission's.** Drawing the bias mark there
puts it on top of the very thing that caused it, and duplicates a mark the
reaction/episode layer may already draw at that coordinate. The emission's own
identity is temporal — *the book leaned, at this moment* — and the level is a
property of its cause.

**So: gutter for the mark, `level_price` for the hover tether's terminus.** Two of
three legs survive, plus a new one, and the correction improves L4 rather than
threatening L3.

### 4.2 Geometry

| | volume marker (today) | bias mark (this plan) |
|---|---|---|
| shape | filled circle | rounded capsule, chevron inside |
| size | 12–44 px diameter, scales with F9 | **18 × 13 px, fixed, never scales** |
| lives in | price field, at (time, price) | time gutter, at time only |
| colour | side colour | side colour; **no accent, ever** |
| fill | solid | bottom-filled to conviction, like the row's meter rotated |
| tether | none | 1 px dotted, 18 px, rising into the plot |
| hit target | the circle | **28 × 28 px**, padded past the glyph |

**Fixed size is the tell and it is deliberate.** On a chart where everything else
grows and shrinks as you pan, the one that never moves reads as a different kind
of object within seconds, without ever being the loudest thing on screen. It also
survives the crowded case, where one big print pushes every neighbour to the 6 px
floor.

**No accent.** Gold is this palette's *actionable*. Withholding it is the single
reason a bias mark cannot be misread as a trade, and it binds on both surfaces.

### 4.3 The bubble extends the existing card, it does not become a second one

`MarkerCardContent` (F7) is `{accent, label, rows, time, note?}` — text only. The
bias bubble needs a drawn meter with a gate line, which that model cannot carry.

**Add one optional field rather than a parallel component:**

```ts
meter?: { value: number; gate: number; tone: CardTone; opposing?: number };
```

Optional and additive, so **no existing case changes and no existing test moves**.
`writeMarkerCard` grows one branch that renders the meter when present. One card
component, one hover mechanism, one dismissal path, one z-index.

**What the bubble carries**, and the first item is a correctness fix rather than a
nicety:

1. **The fresh-confirmation limb, named.** The emission predicate has two limbs —
   conviction ≥ threshold **AND** a fresh confirming episode — and the artifact's
   bubble showed only the first. A reader could not tell a 0.71 that fired from a
   0.71 that did not, because the discriminator was not on screen. The payload
   already carries it: `confirming_type`, `confirming_verdict`, `confirming_age_s`.
2. **The opposing side's score.** Long 0.71 means one thing beside short 0.12 and
   another beside short 0.55. ⚠️ **Not currently on the wire** — see M2.
3. The delta (`up from 0.48`), which `changelog` already computes.
4. `level_price`, printed, matching L4's tether terminus.
5. Top 3 contributions, with `+N more` when there are more.

**The split, stated as a principle rather than a spill-over rule:** the bubble
answers *should I care about this right now*; the intel page answers *why did this
happen*.

### 4.4 Hover to peek, click to pin — reversing my own earlier call

I ruled the bubble "hover only, never pins" on 2026-08-27. **The intel link is
what breaks it**: a hover-only bubble cannot contain a link, because reaching it
means leaving the marker, which closes it.

Two alternatives were considered and rejected. Marker-click navigates directly:
too heavy an action on an 18 × 13 px target that is easy to hit by accident. A
safe-corridor tooltip: works, more engineering, buys nothing the pin does not.

**So: hover peeks, click pins, `Escape` or click-away dismisses, and only the
pinned state carries the intel link.** `useMarkerInfo` already owns `Escape`
suppression (F8), so the dismissal path exists.

This is my decision reversed by a new requirement, not the operator's — recorded
here per D298 so the attribution does not drift.

### 4.5 One toggle, two surfaces

Bias visibility is **off by default on both surfaces and driven by one switch**.
Two independent toggles produce the state where a trader sees bias on the chart
and not in the list, and then has to work out which surface is lying.

---

## 5. The steps

Each numbered step is **one red commit then one green commit**, path-scoped, with
the STATUS block updated in the same turn. Red-first is binding here: every step
below changes behaviour.

### L1 — the wire

1. **Red:** a live `SIGNAL_CREATED` frame built from an emission payload asserts
   `status == "EMISSION"` and the presence of `conviction`, `conviction_threshold`,
   `level_price`, `episode_type`, `confirming_at`, `episode_emission`. Assert the
   same six on the history frame. Both fail today (F4, F5).
2. **Green:** rename `_history_signal_status` to `_signal_status` and call it from
   **both** normalizers; extend **both** passthrough tuples with the six keys.
   Keep the omit-when-absent behaviour verbatim — a pre-emission signal's wire
   shape must stay byte-identical, which both existing comments require.
3. **Red:** an armed decision produces a WS broadcast as well as a Telegram send.
4. **Green:** compose the two deliveries in `main.py`. ⚠️ **See hazard H1 — do
   NOT do this by publishing `SignalGenerated`.**

### L2 — the row

5. **Red:** `SignalBoard` renders a row for an `EMISSION` signal with a `BIAS`
   badge, no entry/target/stop cells **and no `—` placeholders in them**, and the
   conviction meter drawn against the gate. Assert the placeholder absence
   explicitly: a `—` reads as data that failed to arrive, and that is the whole
   reason the cells are removed rather than blanked.
6. **Green:** the row. Resolve F12 here — the row shows `conviction` and the gate,
   never the hardcoded `"LOW"` tier.
7. **Red + green:** default-hidden, with a live count on the toggle.

### L3 — the chart mark

8. **Red:** an `episode_emission` row does **not** enter `OverlayLiveData.signals`
   (F6). This is the routing guard, and it is the step most likely to be skipped
   and most expensive to skip: without it the mark silently renders as a normal
   signal pin at a junk price the moment L1 starts forwarding the field.
9. **Green:** a `bias: BiasPinLive[]` array beside `signals`, and the split.
10. **Red + green:** the capsule draw, to §4.2's geometry.
11. **Red + green:** the hit-test at 28 × 28, plus a `bias` case in
    `markerCardContent` and the optional `meter` on `MarkerCardContent` (§4.3).
12. **Red + green:** the clustering collapse. Emissions burst — the session cap is
    3 and two can land inside a minute, which at a wide zoom is a few pixels
    apart. Collapse to one capsule carrying the latest score, with the bubble
    listing both. Follow whatever the volume markers already do rather than
    inventing a second rule.

### L4 — the hover tether

13. **Red:** the tether's top coordinate is the stub length when not hovered and
    `level_price` through the price scale when hovered; a culled bar does not
    extend. Assert the culled case explicitly — the existing ts→bar helper
    already returns a cull sentinel, so this must fail safe rather than draw to
    the top of the plot.
14. **Green:** the conditional plus the terminus dash. ⚠️ **Measure M3 first.**

### L5 — pin and link

15. **Red + green:** click-to-pin, `Escape` and click-away dismissal.
16. **Red + green:** the intel link. Mirror F10's mechanism in reverse — the chart
    writes a param, the intel page reads it and highlights that card. Reuse the
    `?t=` convention's shape rather than inventing a second one; the signal `code`
    is the better key here than a timestamp, since it is unique and already on the
    payload as `id`.

---

## 6. Measure before you build

Three things this plan does **not** assert, each with the command that settles it.
Each is cheap, and each changes a step if it comes back the other way.

- **M1 — where the marker toggles live.** §4.5 assumes bias joins an existing
  per-kind toggle store. `ChartToolbar.tsx` and `useChartToolsStore` are the
  candidates and neither was read. Settle it before step 7, because L2's toggle
  and L3's toggle are supposed to be the same switch.
- **M2 — is the opposing side's score reachable?** §4.3 item 2 wants it, and
  `EpisodeEmission` does **not** carry it: `BiasLedger.score(side, at)` computes
  per side, and only the armed side reaches the payload. Adding it means a field
  on `EpisodeEmission` and a migration-free payload key. **If that costs more
  than a line, drop item 2 to L5 rather than growing L1.**
- **M3 — does a hover change trigger a canvas redraw today?** The info card is
  DOM (F7), so hover may re-render React and never repaint the canvas. F8's
  per-frame hit-test strongly suggests a loop is already running, but that is an
  inference. If no redraw fires on hover-change, step 14 needs one, which is
  still small but is the difference between a conditional in a draw function and
  touching the frame loop.

---

## 7. Hazards

- **H1 — do not deliver by publishing `SignalGenerated`.** It looks like the clean
  reuse (the WS serializer already handles that event) and it risks a **double
  Telegram post**: `EpisodeEmissionService` already sends to Telegram itself, and
  `main.py` carries other `SignalGenerated` subscribers that broadcast. Compose
  two callables into the existing `deliver` instead. Minimal blast radius, no new
  subscriber, no double-send.
- **H2 — the `EMISSION_*` name is taken** (F11). Ours is `BIAS_*`. Two unrelated
  "emission" scales in `features/intel/` is a confusion that will outlive us.
- **H3 — `to_signal` deliberately omits `status`** (F1), and `load_active_signals`
  depends on that absence. L1 must add a *derived* status on the wire and must not
  write one into the stored payload.
- **H4 — `config/` is a live bind mount.** Nothing in this plan edits a template,
  but if a threshold moves, the ordering check from D464 applies again.
- **H5 — three sessions share this tree.** Commit each step path-scoped in the
  turn it is made. Path-scoping protects what is committed and protects nothing
  about uncommitted edits.

---

## 8. Verification

- `PYTHONPATH=src python -m pytest tests -q` and
  `python -m ruff check --no-cache src scripts tests`, output shown. The
  `--no-cache` is load-bearing.
- `cd frontend && npx tsc -b && npx vitest run`. ⚠️ **Never a bare `npm run build`**
  — `frontend/dist` is the live caddy mount on the public TLS edge.
- `python scripts/vale_changed.py` on touched prose.
- **Mutation pass** per `pin-the-defect` on: the status derivation, the passthrough
  tuples, the routing guard at step 8, the tether's cull branch, and the gate
  comparison in the meter. The routing guard is the one to mutate hardest — it is
  a *negative* assertion, and a negative that passes for the wrong reason is the
  classic false green.
- **Phase review** by `opus-phase-reviewer` at the L2 close and again at the L5
  close, report written to a tracked `docs/` file with its `!docs/…` negation
  **before** any fix is applied.

---

## 9. Out of scope

Arming ES or NQ. Any `.env.prod` write. Any template edit. Any change to the
ledger arithmetic, the weights or the thresholds — D464 settled those and this
plan only *displays* them. The Telegram formatter. The `confidence: "LOW"`
hardcode in `to_signal`, which is a backend question and not this surface's.

## 10. Open — the operator's calls

1. **Whether ES and NQ get armed.** Both carry a measured threshold and
   `emission_enabled` is still `False` in both drafts, so every surface in this
   plan holds GC alone until that changes.
2. **Whether L5 ships at all.** The pin reverses a design call to buy the intel
   link; if the link is not wanted, the never-pins rule is the better one and L5
   should be dropped rather than built.
3. **Whether to stop after L2** and look at the row on screen before L3 starts.
   Recommended.
