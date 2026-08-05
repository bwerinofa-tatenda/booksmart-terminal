# Build sheet — Enable regime axes + wire sibling regime into cross-context

> **⛔ SUPERSEDED-IN-PART (2026-07-14, signal-redesign planning session) — DO NOT EXECUTE AS-WRITTEN.**
> This sheet predates the mechanization pivot (the 4-plan signal redesign: `tasks/emission-gates-score-build-sheet.md`, `tasks/regime-transitions-build-sheet.md`, `tasks/mech-directive-build-sheet.md`, `tasks/archetype-construction-build-sheet.md`) and both of its commits are overtaken:
>
> - **COMMIT A (enable the regime axes)** — the goal survives, the sheet doesn't own it anymore. The enable sequence (`AI_PRICE_REGIME_ENABLED=true AI_VOL_REGIME_ENABLED=true` **with the `BARS_LOOKBACK_HOURS ≥ 25` co-requisite**) is now a step INSIDE Plan 2's operator rollout (regime-transitions sheet, Commit D.4: prompt exposure first, soak one session, then the transition detector) so the first regime-aware session is observed by the new shadow/decision telemetry. Do not flip the flags from this sheet standalone.
> - **COMMIT B (sibling regime via read-time classification from the sibling's `minute_bars`)** — DO NOT BUILD. It creates a SECOND regime-computation path parallel to the detector's streak-confirmed state (two classifiers that can disagree = two sources of regime truth), and one of its two consumers (the sibling's BRIEF prompt) is retired by Plan 3 (the brief brain is replaced by the mechanical directive synthesizer). Cross-context regime awareness gets RE-PLANNED after ES/NQ regime calibration (their CDF + onset-study replication, per docs/regime-onset-study-guide.md) on the mechanical design: sibling's confirmed labels read from Plan 2's `regime_transitions` table (or the sibling's ladder accessor), consumed as (a) a `SynthInputs` field in the sibling's mechanical directive and (b) optionally a cross-market slot in the surviving micro-trader prompt. Sharing an UNCALIBRATED sibling label is sharing noise — sequencing is deliberate.
>
> The **§0 audit facts below remain valid evidence** (verified 2026-07-12) and are the record of the two findings that motivated this sheet: (Q1) the regime ladder was built/tested but dark, and (Q2) cross-context is regime-blind. Keep this file for that record; execute nothing from it.

**Status:** SUPERSEDED-IN-PART (was: PLAN COMPLETE, implementation NOT started).
**Planner:** Opus 4.8 xhigh (finishing the interrupted Fable-max run, reusing its file coverage).
**Intended implementer:** Opus 4.8 high — execute literally, byte-exact, STOP-ON-GAP.
**Scope:** two independent commits. **A** = enable the price/vol regime axes so they surface in AI prompts. **B** = make the ES↔NQ cross-context block carry the *sibling's* classified price/vol regime, computed at read time from the sibling's `minute_bars` (no migration, no new writer).

---

## 0. Established facts (verified 2026-07-12 against the tree — re-read the cites before editing)

- **Test env:** every pytest MUST be `PYTHONPATH=src python -m pytest … --continue-on-collection-errors` (bare pytest imports the wrong sibling repo). Baseline is NOT green — `tasks/baseline-tests.txt` (135 lines) is the accepted failure set. Gate = ZERO net-new vs it. pytest prints ANSI colour into pipes here, so the gate MUST `sed 's/\x1b\[[0-9;]*m//g'` before `grep -E '^(FAILED|ERROR) '`.
- **Enable flags** default False: `config.py:298` `price_regime_enabled` (env `AI_PRICE_REGIME_ENABLED`), `config.py:304` `vol_regime_enabled` (env `AI_VOL_REGIME_ENABLED`). Prompt render is already wired (`ai/prompt_builder.py:1104-1136`) — nothing to change there.
- **`.env.prod` is git-IGNORED** (`git check-ignore .env.prod` → match; `git ls-files` shows only `.env.example` tracked). ⇒ editing `.env.prod` is a **local runtime change, not a commit**. Commit A's *committed* content = `.env.example` + `tasks/OPERATOR-TODO.md` only.
- **Bars co-req:** `feeds/bars/config.py:16` `lookback_hours: int = 16` (env `BARS_LOOKBACK_HOURS`, prefix `BARS_`). The 24h vol rung needs `BarSeries.maxlen ≥ 1440` ⇒ `BARS_LOOKBACK_HOURS=25` (config.py:296,303 comments). Bars must be enabled or both providers are None ⇒ every axis null.
- **Sibling ladder trap:** `products/templates.py:371-400` `configure_price_regime`/`configure_vol_regime` OVERWRITE the module dicts `PRICE_REGIME_THRESHOLDS`/`VOL_REGIME_THRESHOLDS` **in place** from the *active* product's template. Inside the ES process those dicts therefore hold the **ES** ladder. `classify_price_regime`/`classify_vol_regime` (`indicators/delta/price_regime.py:57`, `vol_regime.py:55`) read the module dicts and take **no** ladder arg. ⇒ classifying the SIBLING (NQ) MUST use NQ's own ladder, resolved from NQ's template — **never** the module dicts.
- **Template ladders live on the template object:** `AnalysisTemplate.price_regime` / `.vol_regime` are `dict[str, dict[str,float]] | None` (`templates.py:227-228`) — `{window: {"drift","trend"}}` and `{window: {"elevated","expanded"}}`. `load_template(path)` returns them and is **side-effect-free** (the `configure_*` mutators are separate). GC has `gc-default.yaml`; **ES/NQ have ONLY `es-draft.yaml`/`nq-draft.yaml`** (no `-default`), both carrying `price_regime:`/`vol_regime:` blocks. So the sibling template resolves by suffix draft→default.
- **cross_context internals** (`ai/cross_context.py`):
  - `render_cross_context_block(*, active_spec, sibling_spec, staleness_minutes, now, session_factory)` (`:254`) already receives the full `sibling_spec`.
  - `_read_sibling(session_factory, sibling_root, now)` (`:137`) selects `timestamp, open, close, volume` of the liquid front-month over `_RVOL_LOOKBACK_DAYS=30` days; returns ascending `bars=[(ts,open,close,volume),…]` + `headline`. **`MinuteBarModel` has `high`/`low`** (`feeds/bars/repository.py:55-56`).
  - `_DATA_PRESENT_TEMPLATE` (`:51-65`) is **VERBATIM from `docs/prompt-pack.md` §10** and guarded byte-identical by `tests/ai/test_cross_context.py:13`. ⇒ any template edit MUST update the pack §10 identically.
  - `CrossContextBinding` (frozen dataclass, `:311-333`) is built in `main.py:1229-1256` (has `active_spec`, `sibling_spec`, `staleness_minutes`); passed to the orchestrator at `main.py:2163`. GC has no `features.cross_context` ⇒ binding None ⇒ GC brief byte-identical.
- **Regime math to mirror** (read-time, from a flat bar list):
  - `BarSeries` uses **end-of-interval epoch markers** (`feeds/bars/series.py:1-8`); a bar labelled 12:35 covers 12:34–12:35.
  - `coverage(W)` = `#{e : floor-W < e ≤ floor} / (W//60)`, `floor = now-(now%60)` (`series.py:62-76`).
  - `anchor = bar_at_or_after(floor - W + 60)` = earliest bar with `e ≥ floor-W+60` (`series.py:55-60`, `returns.py:53`).
  - gates: `coverage ≥ 0.25`; span `latest.epoch - anchor.epoch + 60 ≥ 0.75·W` (`returns.py:28-29,56`, `range_provider.py:27-33,50`).
  - `returns_points = latest.close - anchor.open`; `range_points = max(high) - min(low)` over `bars_between(anchor.epoch, latest.epoch)` inclusive (`range_provider.py:52-62`). Invariant `range ≥ |displacement|` holds because the range spans exactly the displacement endpoints.
- **Parity gates that must not change status:** `tests/test_config_golden_snapshot.py` (scrubs env in a tmp cwd, snapshots the *module* GC ladders — untouched by both commits), `tests/ai/test_prod_orchestrator_unchanged.py`, `tests/ai/test_wp4_prompt_byte_identity.py`.
- **Hard deferrals (never do):** relaunch/launch any trading process, alembic migrations, `services/rithmic-bridge/*`, `mode:` flips, Telegram tokens. Commit style: clean, human-authored, NO `Co-Authored-By`, NO AI-attribution footer.

---

## COMMIT A — Enable the price/vol regime axes

**Message:** `Enable price/vol regime axes in AI prompts (env flags + bars lookback)`

### A.1 — `.env.prod` (LOCAL, not committed — it is git-ignored)
Read `.env.prod` first. APPEND ONLY (never rewrite existing lines). Append this block at end of file:
```
# ── Price/Vol regime axes (delta suite) — surface both regime ladders in prompts ──
# Both ship dark (config.py:298,304). Enabling adds the price-regime (displacement)
# and vol-regime (range) stack lines to signal + brief prompts for every product
# whose bars feed is live. Takes effect at next process launch (operator relaunch).
AI_PRICE_REGIME_ENABLED=true
AI_VOL_REGIME_ENABLED=true
# 24h vol rung needs >=25h minute-bar retention (BarSeries.maxlen >= 1440).
BARS_LOOKBACK_HOURS=25
```
Then verify bars are enabled: `grep -nE 'BARS_ENABLED|BARS_LOOKBACK' .env.prod`. If `BARS_ENABLED` is absent AND `feeds/bars/config.py` does not default `enabled` true, also append `BARS_ENABLED=true` (read `feeds/bars/config.py` to confirm the default first; STOP-ON-GAP if unclear).
**Do NOT relaunch anything.** After appending, re-read `.env.prod` to confirm the three lines are present and no prior line changed.

### A.2 — `.env.example` (committed — documentation)
Locate the bars section (`BARS_LOOKBACK_HOURS=16`, ~line 300) and the AI section. Two edits:
1. Change `BARS_LOOKBACK_HOURS=16` → `BARS_LOOKBACK_HOURS=25` and extend its comment to note the regime co-req: `# Series retention / DB seed window (sizes the in-memory ring). >=25 required when AI_VOL_REGIME_ENABLED (24h rung needs maxlen>=1440).`
2. In the AI flag region (near the other `AI_*_ENABLED=false` documented flags), add:
```
# Price-regime (displacement) + vol-regime (range) stack lines in signal/brief prompts.
# Both ship dark; enabling requires BARS_ENABLED=true and BARS_LOOKBACK_HOURS>=25.
AI_PRICE_REGIME_ENABLED=false
AI_VOL_REGIME_ENABLED=false
```
(Ship the example DARK — it documents the switch; `.env.prod` is where they go live.)

### A.3 — `tasks/OPERATOR-TODO.md` (committed)
Read the file, match its existing section/entry format, add an entry (new sub-item under the current active section or a new dated line) stating:
> **Regime axes enabled (2026-07-12):** `AI_PRICE_REGIME_ENABLED` / `AI_VOL_REGIME_ENABLED` = true and `BARS_LOOKBACK_HOURS=25` set in `.env.prod` (local, git-ignored). **Takes effect at next process launch — relaunch is operator-only.** After relaunch, GC/ES/NQ prompts gain the price-regime + vol-regime stack lines (`prompt_builder.py:1104-1136`). Verify by inspecting the next generated brief/signal prompt for `- Price regime` / `- Vol regime` lines.

### A.4 — Commit A gate
- No code changed ⇒ no targeted pytest set. Run the golden/parity trio to prove untouched:
  `PYTHONPATH=src python -m pytest tests/test_config_golden_snapshot.py tests/ai/test_prod_orchestrator_unchanged.py tests/ai/test_wp4_prompt_byte_identity.py -q --continue-on-collection-errors` → all pass (they scrub env / snapshot module dicts, so `.env.prod` cannot affect them).
- Full-suite zero net-new (command in §Gate). `git add .env.example tasks/OPERATOR-TODO.md` (NOT `.env.prod`), commit.
- **STOP-IF:** `git status --porcelain` shows `.env.prod` staged (it must not be — it is ignored; if it appears, do not force-add).

---

## COMMIT B — Cross-context sibling regime

**Message:** `Cross-context: carry the sibling's price/vol regime axes`

All edits in `src/booksmart/ai/cross_context.py`, `src/booksmart/products/templates.py`, `src/booksmart/main.py`, `docs/prompt-pack.md`, `tests/ai/test_cross_context.py` (+ new unit tests). NO migration, NO prompt_builder change, NO module-dict mutation.

### B.1 — `_read_sibling`: add high/low to the bar rows
In `cross_context.py` `_read_sibling` (`:137-191`):
- Extend the `select(...)` (currently `MinuteBarModel.timestamp, .open, .close, .volume`) to also select `MinuteBarModel.high, MinuteBarModel.low`.
- In the row loop, coerce `fh, fl = _as_float(h), _as_float(l)` and **append high/low AT THE END** of the tuple so existing positional indices are preserved:
  `bars.append((uts, fo, fc, iv, fh, fl))` — shape `(ts, open, close, volume, high, low)`.
  Skip the row if `fh is None or fl is None` (same as the existing None-skip).
- **Rationale (locked):** `_session_metrics` (`:214-251`) indexes `b[0]=ts, b[1]=open, b[2]=close, b[3]=volume`. Appending high/low keeps those valid ⇒ `_session_metrics` needs NO change. The new regime helper uses `b[4]=high, b[5]=low`.
- Update the `_read_sibling` docstring's "`(ts, open, close, volume)`" to the new 6-tuple.

### B.2 — Classifiers (self-contained, mirror the module logic against an explicit ladder)
Add to `cross_context.py` (near the other small helpers, after `_as_int`):
```python
# Regime classification against an EXPLICIT ladder — the sibling's own, loaded
# from its template (B.3). Mirrors indicators/delta/price_regime.py:61-66 and
# vol_regime.py:58-62 exactly; kept local so the shared classifiers (which read
# the process-local HOST ladder via the module dicts) are never touched.
def _classify_price(returns_points: float | None, ladder: dict | None) -> str | None:
    if ladder is None or returns_points is None:
        return None
    magnitude = abs(returns_points)
    if magnitude < ladder["drift"]:
        return "BALANCED"
    direction = "UP" if returns_points > 0 else "DOWN"
    if magnitude < ladder["trend"]:
        return f"DRIFT_{direction}"
    return f"TRENDING_{direction}"


def _classify_vol(range_points: float | None, ladder: dict | None) -> str | None:
    if ladder is None or range_points is None:
        return None
    if range_points < ladder["elevated"]:
        return "QUIET"
    if range_points < ladder["expanded"]:
        return "ELEVATED"
    return "EXPANDED"
```

### B.3 — Read-time regime helper
Add to `cross_context.py` (after `_session_metrics`). Reproduces the runtime gates against the flat bar list, `now` pinned to the latest bar epoch (DB bars are up to `staleness_minutes` old, so the live 180s staleness gate is inapplicable — the outer `staleness_minutes` gate already bounds freshness):
```python
# Rung windows (seconds) for the cross-context regime read — the tracker's 9
# rungs (tracker.py TIMEFRAMES + RETURNS_ONLY_TIMEFRAMES).
_REGIME_RUNGS = {
    "5m": 300, "10m": 600, "15m": 900, "30m": 1800, "1h": 3600,
    "4h": 14400, "8h": 28800, "12h": 43200, "24h": 86400,
}
_REGIME_MIN_COVERAGE = 0.25   # BarReturnsProvider/BarRangeProvider default
_REGIME_SPAN_FLOOR = 0.75     # BarReturnsProvider/BarRangeProvider default


def _sibling_regime(bars, price_ladder: dict | None, vol_ladder: dict | None) -> dict:
    """Per-rung {rung: {"price_regime", "vol_regime"}} for the sibling.

    ``bars`` is the ascending 6-tuple list from ``_read_sibling`` (B.1),
    ``(ts, open, close, volume, high, low)``. Classification uses the SIBLING's
    own ladders (price_ladder/vol_ladder, from its template — B.3 wiring), NEVER
    the process-local module dicts. A rung failing a gate, or with no ladder, is
    omitted. Window math reproduces series.py/returns.py/range_provider.py with
    ``now`` = the latest bar's epoch.
    """
    if not bars:
        return {}
    by_epoch = {int(b[0].timestamp()): b for b in bars}
    sorted_ep = sorted(by_epoch)
    latest_epoch = sorted_ep[-1]
    floor = latest_epoch - (latest_epoch % 60)   # minute-aligned end labels
    latest = by_epoch[latest_epoch]

    out: dict[str, dict] = {}
    for rung, w in _REGIME_RUNGS.items():
        slots = w // 60
        present = sum(1 for e in sorted_ep if floor - w < e <= floor)
        if slots <= 0 or present / slots < _REGIME_MIN_COVERAGE:
            continue
        anchor_candidates = [e for e in sorted_ep if e >= floor - w + 60]
        if not anchor_candidates:
            continue
        anchor_epoch = min(anchor_candidates)
        if latest_epoch - anchor_epoch + 60 < _REGIME_SPAN_FLOOR * w:
            continue
        anchor = by_epoch[anchor_epoch]
        returns_points = latest[2] - anchor[1]          # latest.close - anchor.open
        span = [by_epoch[e] for e in sorted_ep if anchor_epoch <= e <= latest_epoch]
        range_points = round(max(b[4] for b in span) - min(b[5] for b in span), 4)
        pr = _classify_price(returns_points, price_ladder.get(rung) if price_ladder else None)
        vr = _classify_vol(range_points, vol_ladder.get(rung) if vol_ladder else None)
        if pr is None and vr is None:
            continue
        out[rung] = {"price_regime": pr, "vol_regime": vr}
    return out


def _render_regime_lines(regime: dict) -> str:
    """Compact non-None stack lines in the prompt_builder idiom, or ''."""
    order = list(_REGIME_RUNGS)
    price = [f"{r}={regime[r]['price_regime']}" for r in order
             if regime.get(r, {}).get("price_regime") is not None]
    vol = [f"{r}={regime[r]['vol_regime']}" for r in order
           if regime.get(r, {}).get("vol_regime") is not None]
    lines = ""
    if price:
        lines += "- Price regime (displacement): " + " | ".join(price) + "\n"
    if vol:
        lines += "- Vol regime (range): " + " | ".join(vol) + "\n"
    return lines
```

### B.4 — Sibling ladder resolution (templates.py + binding + main.py)
**templates.py** — add after `load_product_template` (`:359-365`):
```python
def load_sibling_template(spec) -> AnalysisTemplate | None:
    """Load a sibling product's template to read its regime ladders for the
    cross-context block. Tries '{id}-draft.yaml' then '{id}-default.yaml' under
    TEMPLATES_DIR (ES/NQ run drafts; GC — the only default-based product — has no
    sibling). Returns None if neither exists ⇒ cross-context regime lines are
    omitted. Side-effect-free: does NOT call configure_* (never mutates the
    module ladder dicts)."""
    pid = spec.product_id.lower()
    for suffix in ("-draft", "-default"):
        path = TEMPLATES_DIR / f"{pid}{suffix}.yaml"
        if path.exists():
            return load_template(path)
    return None
```
*(If a future third cross-context product uses neither `-draft` nor `-default`, this returns None and its regime lines silently vanish — acceptable degrade; flagged for that future change.)*

**cross_context.py `CrossContextBinding`** (`:311-333`) — add two frozen fields after `staleness_minutes`:
```python
    sibling_price_ladder: dict | None = None
    sibling_vol_ladder: dict | None = None
```
and thread them through `render()`:
```python
    async def render(self, now: datetime | None = None) -> str | None:
        return await render_cross_context_block(
            active_spec=self.active_spec,
            sibling_spec=self.sibling_spec,
            staleness_minutes=self.staleness_minutes,
            sibling_price_ladder=self.sibling_price_ladder,
            sibling_vol_ladder=self.sibling_vol_ladder,
            now=now,
            session_factory=self.session_factory,
        )
```

**main.py** (`:1229-1256`) — after `sibling_spec = get_product(sibling_id)` resolves (and inside the same success branch that builds the binding), load the sibling template and pass the ladders:
```python
    from .products.templates import load_sibling_template   # add to the existing import group
    _sib_tmpl = load_sibling_template(sibling_spec)
    cross_context_binding = CrossContextBinding(
        active_spec=active_spec,            # (keep whatever the current call passes)
        sibling_spec=sibling_spec,
        staleness_minutes=…,               # keep the existing staleness arg
        sibling_price_ladder=_sib_tmpl.price_regime if _sib_tmpl else None,
        sibling_vol_ladder=_sib_tmpl.vol_regime if _sib_tmpl else None,
    )
```
Read the exact current `CrossContextBinding(...)` call (main.py ~1253) and add only the two new kwargs — do not disturb the existing ones. STOP-ON-GAP if the call shape differs from the cite.

### B.5 — Render: template + prompt-pack §10 (LOCKSTEP)
**`_DATA_PRESENT_TEMPLATE`** (`cross_context.py:51-65`) — insert `{SIBLING_REGIME_BLOCK}` immediately after the headline line and before the `"\n"` that precedes `Doctrine`, and add one doctrine sentence. New template (only the two changed regions shown; keep everything else byte-identical):
```python
    "- Latest {SIBLING_ROOT} brief headline: \"{SIBLING_BRIEF_HEADLINE}\"\n"
    "{SIBLING_REGIME_BLOCK}"
    "\n"
    "Doctrine: {ROOT} and {SIBLING_ROOT} track the same US equity complex "
    …(unchanged doctrine text)…
    "levels — structure does not translate across contracts. Their regime axes "
    "(when shown) are {SIBLING_ROOT}'s own-ladder classification of its "
    "displacement and range; a regime split — one EXPANDED/TRENDING while the "
    "other QUIET/BALANCED — is itself divergence, weigh it as such."
```
**`render_cross_context_block`** — add params `sibling_price_ladder: dict | None = None, sibling_vol_ladder: dict | None = None` to the signature; in the data-present branch (`:293-308`), before the `.format(...)`, compute:
```python
    regime = _sibling_regime(bars, sibling_price_ladder, sibling_vol_ladder)
    regime_block = _render_regime_lines(regime)
```
and add `SIBLING_REGIME_BLOCK=regime_block,` to the `.format(...)` kwargs. The unavailable branch and the `None` returns are unchanged (no regime there).

**`docs/prompt-pack.md` §10** — update the §10 data-present block **identically** (the `{SIBLING_REGIME_BLOCK}` placeholder line + the appended doctrine sentence). Read the current §10, match its exact prose, apply the same two insertions. The template↔pack guard test (`test_cross_context.py`) will fail if these two diverge by even one byte.

### B.6 — Tests
1. **New unit tests** `tests/ai/test_cross_context_regime.py` (pure, deterministic — no DB):
   - `_classify_price` / `_classify_vol` boundary tests (BALANCED/DRIFT_UP/DRIFT_DOWN/TRENDING_UP/TRENDING_DOWN at drift/trend edges; QUIET/ELEVATED/EXPANDED at elevated/expanded edges; `None` ladder → `None`; `None` value → `None`).
   - **Sibling-ladder-not-host proof:** feed the SAME `returns_points`/`range_points` through an ES ladder vs an NQ ladder (use the real blocks from `es-draft.yaml`/`nq-draft.yaml`, or two synthetic ladders that differ) and assert the labels differ where the ladders differ — proves classification uses the passed ladder, not a module dict.
   - `_sibling_regime` window math: build a synthetic 6-tuple bar list (minute-aligned epochs) that yields a known short-rung label; assert the rung's labels; assert a rung with `coverage < 0.25` or span `< 0.75W` is OMITTED; assert a rung with `None` ladder yields that axis `None`.
   - `_render_regime_lines`: all-None regime → `""`; price-only → one line; both → two lines in rung order.
2. **Extend `tests/ai/test_cross_context.py`:**
   - Its `cc_db` fixture seeds bars — if the seeded series is too short to produce any rung, the data-present block's `{SIBLING_REGIME_BLOCK}` is `""` and existing asserts still pass. Confirm by running; if the fixture DOES produce regime lines, update the affected asserts. Either way, **update `test_data_present_block_renders`**'s doctrine assertion to include the appended sentence (or assert on the stable prefix only).
   - Add `test_data_present_block_includes_regime`: a fixture/variant seeding a bar series dense enough (≥ a few short-rung minutes with high/low) + a binding carrying explicit `sibling_price_ladder`/`sibling_vol_ladder`, asserting a `- Price regime (displacement):` and/or `- Vol regime (range):` line appears with the expected label.
   - `test_brief_prompt_default_is_byte_identical` (GC) must still pass unchanged (GC binding is None).
3. **The template↔pack guard** (existing) must pass — proves B.5 kept template and `prompt-pack.md §10` byte-identical.

### B.7 — Commit B gate
- Targeted: `PYTHONPATH=src python -m pytest tests/ai/test_cross_context.py tests/ai/test_cross_context_regime.py -q --continue-on-collection-errors` → fully green.
- Parity trio (golden + prod-orchestrator + wp4 prompt hash) → unchanged status.
- Full-suite ZERO net-new (§Gate).
- **STOP-IFs:** the parity trio changes status; any `configure_price_regime`/`configure_vol_regime` or module-dict edit appears in the diff (there must be none); a migration/bridge/`mode:` change appears; the template and `prompt-pack.md §10` diverge (guard test).

---

## Gate (both commits)

```bash
PYTHONPATH=src python -m pytest tests -q --tb=no --continue-on-collection-errors 2>&1 \
  | sed 's/\x1b\[[0-9;]*m//g' | grep -E '^(FAILED|ERROR) ' | awk '{print $1,$2}' | sort -u > /tmp/after.txt
comm -13 <(sort -u tasks/baseline-tests.txt) /tmp/after.txt   # MUST print nothing (net-new)
```
Commit only when: targeted green + parity trio unchanged + net-new empty. Exact commit messages above; clean style, no AI attribution.

## Deferrals honored
No process relaunch (flags take effect at next operator launch), no alembic (regime computed at read time from existing `minute_bars`), no `services/rithmic-bridge` change, no `mode:` flip, no Telegram tokens. GC untouched: no `features.cross_context`, module ladders and golden snapshot unchanged.

## Post-plan note
Both commits are offline-gated (Saturday/market-closed safe). Live effect of Commit A requires the operator relaunch (OPERATOR-TODO). Commit B takes effect for ES/NQ briefs as soon as it ships (read-time; no relaunch needed for the code path, though the sibling must have recent `minute_bars` for lines to render).
