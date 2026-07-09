"""Typed cross-input adapters + the prompt assembler (Phase 2.2).

Cross-inputs are predicates/joins, not static ``ctx`` paths, so each adapter
returns a uniform ``CrossInput{available, data, as_of, missing_reason}``. The
assembler iterates a key's ``CROSS_INPUT_SPEC``, resolves each adapter, and
renders the present inputs under their verb; an absent input becomes a
``<missing_cross_input name=... reason=... />`` marker (the shipped prompt already
instructs "degrade to own-fields-only and flag the missing cross-read"). A missing
OWN input short-circuits to a **no-call DEFER** (no LLM call at all).
"""

from __future__ import annotations

from dataclasses import dataclass

from booksmart.ai.prompt_builder import PromptBuilder
from booksmart.ai.specialists.registry import (
    CROSS_INPUT_SPEC,
    OWN_INPUT,
    SPECIALISTS,
    CrossInputSpec,
)

# Shared stateless renderer for the deterministic reward_check line.
_RENDER = PromptBuilder()


@dataclass(frozen=True)
class CrossInput:
    """A resolved (or absent) cross-indicator input for the assembler.

    ``available`` is True only when ``data`` is a non-empty rendered string.
    ``as_of`` is the source freshness epoch (seconds) when known. ``missing_reason``
    explains an ``available=False`` resolution (rendered into the
    ``<missing_cross_input>`` marker).
    """

    available: bool
    data: str | None = None
    as_of: float | None = None
    missing_reason: str | None = None

    @classmethod
    def present(cls, data: str, *, as_of: float | None = None) -> "CrossInput":
        return cls(available=True, data=data, as_of=as_of)

    @classmethod
    def absent(cls, reason: str) -> "CrossInput":
        return cls(available=False, missing_reason=reason)


# ── Typed adapters ───────────────────────────────────────────────────────────
# Each is a callable ``(ctx, ...) -> CrossInput``. Adapters read only their slice
# of ``ctx`` and never raise — an absent/empty slice resolves to
# ``CrossInput.absent``.


def _nonempty(value) -> bool:
    return value is not None and value != [] and value != {}


def _level_price(level: dict):
    """The price of a key-level dict, real-schema first (``price_zone``).

    The liquidity clusterer emits ``price_zone`` (verified clustering.py / the
    prod prompt render); ``price`` is tolerated for older fixtures.
    """
    for field_name in ("price_zone", "price"):
        if field_name in level and level[field_name] is not None:
            return level[field_name]
    return None


def _abs_level_price(row: dict):
    """The tested-level price of an absorption-at-levels row, real-schema first.

    ``get_absorption_at_levels`` emits ``level_price_zone`` (the matched key
    level) and ``price_level`` (the absorption print price). Prefer the matched
    level; fall back to the print price, then legacy ``price``/``level_price``.
    """
    for field_name in ("level_price_zone", "price_level", "level_price", "price"):
        if field_name in row and row[field_name] is not None:
            return row[field_name]
    return None


def _hedging_walls(hp: dict) -> list[float]:
    """The nearest dealer walls from a hedging-pressure state, real-schema first.

    ``_compute_hedging_pressure`` emits ``call_wall_strike`` / ``put_wall_strike``
    (verified options/engine.py) — NOT ``walls`` / ``nearest_wall``. A 0.0 strike
    is the engine's "no wall" sentinel and is dropped. Legacy ``walls`` (list of
    ``{price}``) / ``nearest_wall`` are tolerated for older fixtures.
    """
    walls: list[float] = []
    for key in ("call_wall_strike", "put_wall_strike"):
        v = hp.get(key)
        if isinstance(v, (int, float)) and v > 0:
            walls.append(float(v))
    if walls:
        return walls
    legacy = hp.get("walls")
    if isinstance(legacy, list):
        walls = [
            x.get("price") for x in legacy
            if isinstance(x, dict) and x.get("price") is not None
        ]
    elif hp.get("nearest_wall") is not None:
        walls = [hp.get("nearest_wall")]
    return walls


# Level-join grid — $2.0 / 20-tick co-location window (GC tick = 0.10). A row is
# "at" a consumer's target level when their prices are within this grid.
_LEVEL_GRID = 2.0


def _vp_levels(ctx: dict) -> list[float]:
    """The volume-profile value-node prices as target levels for an at-level join.

    Prefers the DEVELOPING POC + value-area bounds, but FALLS BACK to the SESSION
    POC / VA and the high-volume nodes when the developing levels are absent —
    developing levels are normally DISABLED in prod, so a developing-only extraction
    would leave the VP consumer with no target and silently drop every join (the
    review's finding). Every available VP value node is a legitimate "at the VP
    level" target.
    """
    vp = ctx.get("volume_profile")
    if not isinstance(vp, dict):
        return []
    out: list[float] = []
    # Developing levels first (when enabled).
    for field_name in ("developing_poc", "developing_value_area_low",
                       "developing_value_area_high"):
        v = vp.get(field_name)
        if isinstance(v, (int, float)):
            out.append(float(v))
    # Session POC / VA fallbacks (the prod-default value nodes).
    for field_name in ("poc", "value_area_low", "value_area_high"):
        v = vp.get(field_name)
        if isinstance(v, (int, float)):
            out.append(float(v))
    # High-volume nodes (each a real value shelf).
    hvns = vp.get("high_volume_nodes")
    if isinstance(hvns, list):
        for node in hvns:
            if isinstance(node, dict):
                p = node.get("price")
                if isinstance(p, (int, float)):
                    out.append(float(p))
            elif isinstance(node, (int, float)):
                out.append(float(node))
    return out


def _liquidity_levels(ctx: dict) -> list[float]:
    """The nearest heatmap key-level prices as target prices."""
    levels = ctx.get("heatmap_key_levels")
    if not isinstance(levels, list):
        return []
    out: list[float] = []
    for lvl in levels:
        if isinstance(lvl, dict):
            p = _level_price(lvl)
            if isinstance(p, (int, float)):
                out.append(float(p))
    return out


def _consumer_target_levels(consumer: str | None, ctx: dict) -> list[float] | None:
    """The CONSUMING specialist's OWN target prices for an at-level join.

    EVERY level-bound consumer — one whose registry label claims a co-located read —
    gets an explicit target set so a row at an UNRELATED level can never corroborate
    it (the review's false-confluence finding). The generic any-row fallback is kept
    ONLY for a non-level-bound caller (``consumer=None``):
      * options        → the dealer call/put walls ("AT wall strike" / "block on a
        wall side");
      * volume_profile → the VP value nodes (developing POC/VA, with session POC/VA/
        HVN fallbacks — "at the VP level" / "at/just beyond a VP level");
      * liquidity      → its OWN heatmap key levels ("flow_absorption HELD/BROKEN" at
        a level the liquidity suite itself defends) — uses ``_liquidity_levels``;
      * large_trades   → the nearest structural levels (heatmap key levels + VP value
        nodes) the large-print read is supposed to be located against.
    ``None`` ⇒ no consumer filter (generic call). An empty list ⇒ the consumer has a
    target set but NO level available right now ⇒ the adapter returns absent (it
    cannot prove co-location — never invent confluence from an arbitrary row).
    """
    if consumer == "options":
        hp = ctx.get("hedging_pressure")
        return _hedging_walls(hp) if isinstance(hp, dict) else []
    if consumer == "volume_profile":
        return _vp_levels(ctx)
    if consumer == "liquidity":
        return _liquidity_levels(ctx)
    if consumer == "large_trades":
        return _liquidity_levels(ctx) + _vp_levels(ctx)
    return None


def _within_grid(price, targets: list[float]) -> bool:
    """True when ``price`` is within the $2.0 grid of ANY target level."""
    if not isinstance(price, (int, float)):
        return False
    return any(abs(float(price) - t) <= _LEVEL_GRID for t in targets)


def FlowRewardAdapter(ctx: dict, **_) -> CrossInput:
    """CVD reward lane — the per-TF axis-R reward_check verdict + the raw inputs.

    Carries the EXACT raw fields the registry labels claim, with provenance, so the
    cross-read is real evidence rather than a label asserting data it never supplied
    (the review's finding). Specifically:
      * ``reward_check`` — the deterministic per-TF axis-R verdict from the SAME
        ``_format_reward_check`` the prod prompt renders (REWARDED / UNREWARDED(side)
        / DIVERGENT(side): the divergence + reward + early/late read, side encoded);
      * ``cvd`` — the session signed volume (``session_cvd``: the signed-vol
        the liquidity/options labels claim);
      * ``returns_vs_delta`` — the per-TF returns-points vs signed-delta pair (the raw
        substrate of the "returns vs delta (early/late)" claim).
    NEVER a flow-direction agreement signal.
    """
    delta = ctx.get("delta")
    if not isinstance(delta, dict):
        return CrossInput.absent("no delta state in context")
    tfs = delta.get("timeframes")
    if not isinstance(tfs, dict) or not tfs:
        return CrossInput.absent("delta state has no timeframes")
    line = _RENDER._format_reward_check(tfs)
    if not line:
        return CrossInput.absent("no timeframe yielded a reward_check verdict")
    # The verdict already encodes the aggressor side (BUY/SELL); strip the leading
    # "- reward_check: " label for a compact cross-read.
    verdict = line.split(":", 1)[1].strip() if ":" in line else line
    bits = [f"reward_check {verdict}"]
    # Signed-vol (the real raw field the signed-vol labels claim), when present.
    cvd = _cvd(delta)
    if cvd is not None:
        bits.append(f"cvd={cvd}")
    # The raw returns-vs-delta pair per TF (the early/late substrate). Compact, only
    # the TFs that carry both fields so the model sees the real numbers, not a label.
    rd: list[str] = []
    for name, tf in tfs.items():
        if not isinstance(tf, dict):
            continue
        d = tf.get("delta")
        r = tf.get("returns_points")
        if d is not None and r is not None:
            rd.append(f"{name}:Δ{d}/r{r}")
    if rd:
        bits.append("returns_vs_delta " + " ".join(rd))
    return CrossInput.present("; ".join(bits))


def _cvd(delta: dict):
    """The session CVD from a delta state, real-schema first.

    The DeltaTracker's ``get_state`` emits ``session_cvd`` (the 4-session-scoped
    cumulative volume delta — verified in tracker.py). ``cvd`` is tolerated as a
    fallback for older fixtures/tests.
    """
    for field_name in ("session_cvd", "cvd"):
        if field_name in delta and delta[field_name] is not None:
            return delta[field_name]
    return None


def AbsorptionAtLevelAdapter(ctx: dict, *, consumer: str | None = None, **_) -> CrossInput:
    """Signed-volume / absorption HELD/BROKEN at the CONSUMER'S tested level.

    Sourced from the merged liquidity suite's level+time join
    (``ctx['absorption_at_levels']``), but JOINED to the consuming specialist's OWN
    target level (the VP node / dealer wall / nearest key level) within the $2.0
    grid — registry labels say "at the VP level" / "AT wall strike" / "HELD/BROKE at
    active level". Returning an arbitrary absorption row anywhere manufactured false
    confluence (the review's finding). ``consumer=None`` keeps the generic any-row
    behaviour for a non-level-bound caller.
    """
    rows = ctx.get("absorption_at_levels")
    if not _nonempty(rows):
        return CrossInput.absent("no absorption-at-levels join available")
    targets = _consumer_target_levels(consumer, ctx)
    if targets is not None and not targets:
        return CrossInput.absent(
            f"no {consumer} target level to join absorption against"
        )
    parts: list[str] = []
    saw_outcome = False
    for row in rows[:6] if isinstance(rows, list) else []:
        if not isinstance(row, dict):
            continue
        price = _abs_level_price(row)
        # The real join emits ``level_outcome`` (HELD/BROKEN/UNKNOWN); ``outcome``
        # is the raw absorption verdict; ``flow_absorption`` is the legacy fixture.
        outcome = row.get("level_outcome") or row.get("flow_absorption") or row.get("outcome")
        if outcome is None:
            continue
        saw_outcome = True
        # Level join: keep ONLY rows at the consumer's own target level.
        if targets is not None and not _within_grid(price, targets):
            continue
        defender = row.get("defender_type") or row.get("level_role") or row.get("role")
        tag = f"{outcome}@{price}" if price is not None else str(outcome)
        if defender:
            tag += f"/{defender}"
        parts.append(tag)
        if len(parts) >= 3:
            break
    if not parts:
        if targets is not None and saw_outcome:
            return CrossInput.absent(
                f"no absorption row at the {consumer} target level (<=${_LEVEL_GRID})"
            )
        return CrossInput.absent("absorption-at-levels rows carry no outcome")
    return CrossInput.present("absorption " + "; ".join(parts))


def _followthrough_for(alert: dict, lt: dict) -> dict | None:
    """The follow-through alert ORIGINATING from ``alert`` (join by trade id).

    ``recent_followthroughs`` carry ``originating_trade_id`` (verified
    large_trades/tracker._followthrough_to_dict); a print's follow-through is the
    one whose origin matches the print's ``trade_id``. Returns the most-recent match
    or None (no confirmed follow-through for this print).
    """
    trade_id = alert.get("trade_id")
    if not trade_id:
        return None
    fts = lt.get("recent_followthroughs")
    if not isinstance(fts, list):
        return None
    match = None
    for ft in fts:
        if isinstance(ft, dict) and ft.get("originating_trade_id") == trade_id:
            match = ft  # keep scanning → the last (most recent) match wins
    return match


def _side_matches_direction(side, direction: str | None) -> bool:
    """True when a print ``side`` agrees with a proposed LONG/SHORT ``direction``.

    BUY corroborates LONG, SELL corroborates SHORT. ``direction=None`` (no proposed
    direction) is permissive — the side is not validated. An unknown side never
    matches a stated direction.
    """
    if not direction:
        return True
    s = str(side).upper()
    if direction.upper() == "LONG":
        return s == "BUY"
    if direction.upper() == "SHORT":
        return s == "SELL"
    return True


def LargePrintAtLevelAdapter(
    ctx: dict, *, consumer: str | None = None, direction: str | None = None, **_
) -> CrossInput:
    """A LARGE (threshold-cleared) print at the CONSUMER'S target level, with its
    follow-through and (optionally) a direction check.

    The actual large prints are ``large_trades['recent_alerts']`` — each already
    cleared ``threshold_contracts`` and carries ``price`` / ``side`` / ``trade_volume``
    / ``trade_id`` (verified large_trades/tracker._alert_to_dict). For a LEVEL-BOUND
    consumer the print is JOINED to that consumer's own target level within the $2.0
    grid (the previous "latest print ANYWHERE" + a sub-threshold fallback manufactured
    false confluence — the review's finding), and:
      * the print's FOLLOW-THROUGH is joined by ``trade_id`` == ``originating_trade_id``
        (``recent_followthroughs``) and rendered — an aggressive print that was NOT
        followed through is weak corroboration, and the model must see that;
      * when a ``direction`` is supplied, the print SIDE must match (BUY⇒LONG, SELL⇒
        SHORT) — a SELL print never corroborates a LONG read at the level.
    A consumer with a target set but no side-matching print at the level ⇒ absent.

    ``consumer=None`` (a non-level-bound caller) keeps the legacy behaviour incl. the
    sub-threshold tape fallback; a level-bound consumer NEVER uses that fallback (a
    sub-threshold ordinary trade is not a confirmed large print at a level).

    DIRECTION IS MODEL-DEFERRED. The assembler (``_resolve``) does NOT supply
    ``direction`` — at assembly time no LONG/SHORT read exists yet (the specialist
    itself decides direction). So on the live path the side-filter is inert and the
    print's side is rendered raw for the model to judge. ``direction`` remains a
    DIRECTLY-CALLABLE capability (exercised by ``test_large_print_side_must_match_…``)
    for any caller that already holds a proposed direction; it is NOT a label promise.
    """
    lt = ctx.get("large_trades")
    if not isinstance(lt, dict):
        return CrossInput.absent("no large-trades state in context")

    targets = _consumer_target_levels(consumer, ctx)
    level_bound = targets is not None
    if level_bound and not targets:
        return CrossInput.absent(f"no {consumer} target level to join a print against")

    alerts = lt.get("recent_alerts")
    if isinstance(alerts, list) and alerts:
        # Scan most-recent-first for a threshold-cleared print AT the target level
        # whose side matches any proposed direction.
        saw_alert = False
        saw_off_direction = False
        for alert in reversed(alerts):
            if not isinstance(alert, dict):
                continue
            saw_alert = True
            price = alert.get("price")
            if level_bound and not _within_grid(price, targets):
                continue
            side = alert.get("side")
            if not _side_matches_direction(side, direction):
                saw_off_direction = True
                continue
            bits: list[str] = []
            vol = alert.get("trade_volume")
            if vol is not None:
                bits.append(f"size={vol}")
            if side:
                bits.append(f"side={side}")
            if price is not None:
                bits.append(f"@{price}")
            meta = alert.get("meta_order_volume")
            if meta:
                bits.append(f"meta_vol={meta}")
            # Join the print's follow-through (did this print get followed through?).
            ft = _followthrough_for(alert, lt)
            if ft is not None:
                stage = ft.get("stage")
                net = ft.get("net_volume")
                ft_bits = "followthrough"
                if stage is not None:
                    ft_bits += f"={stage}"
                if net is not None:
                    ft_bits += f"/net={net}"
                bits.append(ft_bits)
            elif alert.get("trade_id"):
                bits.append("followthrough=none")
            if bits:
                return CrossInput.present("large_print " + " ".join(bits))
        if level_bound and saw_off_direction:
            return CrossInput.absent(
                f"large print(s) at the {consumer} level oppose the {direction} read"
            )
        if level_bound and saw_alert:
            return CrossInput.absent(
                f"no large print at the {consumer} target level (<=${_LEVEL_GRID})"
            )

    if level_bound:
        # No threshold-cleared print at the consumer's level — never fall back to a
        # sub-threshold ordinary trade (that is the false-confluence path).
        return CrossInput.absent(f"no confirmed large print at the {consumer} level")

    # Generic caller fallback: no threshold-cleared alert. Surface the last ordinary
    # trade ONLY as a tape baseline, explicitly flagged sub-threshold so the prompt
    # does not treat it as a confirmed large print.
    price = lt.get("last_seen_trade_price")
    vol = lt.get("last_seen_trade_volume")
    side = lt.get("last_seen_trade_side")
    if price is None and vol is None:
        return CrossInput.absent("large-trades state has no large print")
    bits = ["(sub-threshold tape)"]
    if vol is not None:
        bits.append(f"size={vol}")
    if side:
        bits.append(f"side={side}")
    if price is not None:
        bits.append(f"@{price}")
    return CrossInput.present("last_trade " + " ".join(bits))


# Round-number artifact grid for GC: whole-dollar ($1) and $5/$10 magnet levels.
# Tick-rule signing + clustering degrade at these prices (the prompt's round-number
# artifact-guard), so a level/cluster sitting on one is flagged.
_ROUND_NUMBER_STEP = 5.0
_ROUND_NUMBER_TOL = 0.5


def _round_number_proximity(price) -> bool:
    """True when ``price`` sits within ``_ROUND_NUMBER_TOL`` of a $5/$10 magnet."""
    if not isinstance(price, (int, float)):
        return False
    nearest = round(float(price) / _ROUND_NUMBER_STEP) * _ROUND_NUMBER_STEP
    return abs(float(price) - nearest) <= _ROUND_NUMBER_TOL


def _hvn_nearby(price, ctx: dict) -> bool:
    """True when ``price`` is within the $2.0 grid of a VP value node (POC/VA/HVN)."""
    return _within_grid(price, _vp_levels(ctx))


def _level_depth(lvl: dict):
    """A compact depth/strength read for a key level (resting size first)."""
    for field_name in ("resting_volume", "avg_volume", "max_volume", "score"):
        v = lvl.get(field_name)
        if isinstance(v, (int, float)):
            return field_name, v
    return None, None


def LiquidityLevelAdapter(ctx: dict, **_) -> CrossInput:
    """Nearest key level(s) + role + heatmap regime/depth + artifact guards.

    Carries the raw fields the registry labels actually claim, with provenance, so the
    cross-read is evidence rather than a label asserting data it never supplied (the
    review's finding): the nearest levels (price + role), the BOOK-SKEW heatmap regime
    (``heatmap_regime['regime']``), a per-level DEPTH read (resting/avg volume or
    score), and the artifact-guard flags a consuming prompt reasons about —
    ``round_number`` (tick-rule signing degrades at $5/$10 magnets) and ``hvn_nearby``
    (a splitting cluster coinciding with a VP value node is partly a value artifact).
    """
    levels = ctx.get("heatmap_key_levels")
    if not _nonempty(levels):
        return CrossInput.absent("no heatmap key levels in context")
    bits: list[str] = []
    # Book-skew regime (the "heatmap regime" the labels promise).
    regime_block = ctx.get("heatmap_regime")
    if isinstance(regime_block, dict):
        regime = regime_block.get("regime")
        if regime is not None:
            bits.append(f"regime={regime}")
    parts: list[str] = []
    for lvl in levels[:3] if isinstance(levels, list) else []:
        if isinstance(lvl, dict):
            price = _level_price(lvl)
            if price is None:
                continue
            role = lvl.get("role")
            tag = f"{price}/{role}" if role else str(price)
            depth_field, depth_val = _level_depth(lvl)
            if depth_field is not None:
                tag += f"[{depth_field}={depth_val}]"
            guards: list[str] = []
            if _round_number_proximity(price):
                guards.append("round_number")
            if _hvn_nearby(price, ctx):
                guards.append("hvn_nearby")
            if guards:
                tag += "{" + ",".join(guards) + "}"
            parts.append(tag)
    if not parts:
        return CrossInput.absent("heatmap key levels carry no price")
    bits.append("levels " + ", ".join(parts))
    return CrossInput.present(" ".join(bits))


def VolumeProfileLevelAdapter(ctx: dict, **_) -> CrossInput:
    """Developing POC / value-area from the volume profile (thin wrapper)."""
    vp = ctx.get("volume_profile")
    if not isinstance(vp, dict):
        return CrossInput.absent("no volume-profile state in context")
    poc = vp.get("developing_poc")
    val = vp.get("developing_value_area_low")
    vah = vp.get("developing_value_area_high")
    if poc is None and val is None and vah is None:
        return CrossInput.absent("volume-profile has no developing POC/VA")
    return CrossInput.present(f"developing POC={poc} VA=[{val}, {vah}]")


def SVIRegimeAdapter(ctx: dict, *, facet: str | None = None, **_) -> CrossInput:
    """SVI orthogonal transforms (regime / divergence / lead) — facet-aware.

    Default facet renders the full SVI regime line (regime + divergence + lead).
    ``facet="divergence"`` is the COLLINEARITY-shielded view: it WITHHOLDS the
    directional ``flow_regime`` (TRENDING/DRIFT LONG/SHORT) and exposes only the
    non-directional transforms — an ``ABSORBING`` exhaustion flag,
    ``pressure_price_divergence`` and ``lead_corr_k`` durability. buysell_program
    uses this facet so the directional flow field is never handed to a flow sibling.
    """
    svi = ctx.get("svi")
    if not isinstance(svi, dict):
        return CrossInput.absent("no SVI state in context")
    regime = svi.get("flow_regime")
    divergence = svi.get("pressure_price_divergence")
    lead = svi.get("lead_corr_k")

    if facet == "divergence":
        # Orthogonal-only: NO directional flow_regime. Surface ABSORBING (a
        # non-directional exhaustion state) and the divergence/lead transforms.
        bits: list[str] = []
        if regime == "ABSORBING":
            bits.append("ABSORBING")
        if divergence is not None:
            bits.append(f"divergence={divergence}")
        if lead is not None:
            bits.append(f"lead_corr_k={lead}")
        if not bits:
            return CrossInput.absent("SVI has no orthogonal facet (divergence/lead/ABSORBING)")
        return CrossInput.present("SVI " + " ".join(bits))

    if regime is None:
        return CrossInput.absent("SVI state has no flow_regime")
    bits = [f"flow_regime={regime}"]
    if divergence is not None:
        bits.append(f"divergence={divergence}")
    if lead is not None:
        bits.append(f"lead_corr_k={lead}")
    return CrossInput.present("SVI " + " ".join(bits))


def ProgramRegimeAdapter(ctx: dict, **_) -> CrossInput:
    """Buy/sell program regime level (thin wrapper)."""
    program = ctx.get("program")
    if not isinstance(program, dict):
        return CrossInput.absent("no program state in context")
    regime = program.get("regime")
    if regime is None:
        return CrossInput.absent("program state has no regime")
    return CrossInput.present(f"program_regime={regime}")


def HedgingRegimeAdapter(ctx: dict, **_) -> CrossInput:
    """Options hedging-pressure regime + call/put walls (thin wrapper).

    Reads the real ``call_wall_strike`` / ``put_wall_strike`` the hedging engine
    emits (verified options/engine.py), not a non-existent ``walls`` key.
    """
    hp = ctx.get("hedging_pressure")
    if not isinstance(hp, dict):
        return CrossInput.absent("no hedging_pressure in context")
    regime = hp.get("regime")
    if regime is None:
        return CrossInput.absent("hedging_pressure has no regime")
    bits = [f"regime={regime}"]
    call_w = hp.get("call_wall_strike")
    put_w = hp.get("put_wall_strike")
    if isinstance(call_w, (int, float)) and call_w > 0:
        bits.append(f"call_wall={call_w}")
    if isinstance(put_w, (int, float)) and put_w > 0:
        bits.append(f"put_wall={put_w}")
    if "call_wall=" not in " ".join(bits) and "put_wall=" not in " ".join(bits):
        legacy = hp.get("walls") or hp.get("nearest_wall")
        if legacy:
            bits.append(f"wall={legacy}")
    return CrossInput.present("hedging " + " ".join(bits))


def PriceChainAdapter(ctx: dict, **_) -> CrossInput:
    """Current price via the canonical Delta→LargeTrades→Liquidity chain."""
    delta = ctx.get("delta")
    if isinstance(delta, dict) and delta.get("last_price") is not None:
        return CrossInput.present(f"price={delta['last_price']} (delta)")
    lt = ctx.get("large_trades")
    if isinstance(lt, dict) and lt.get("last_seen_trade_price") is not None:
        return CrossInput.present(f"price={lt['last_seen_trade_price']} (large_trades)")
    levels = ctx.get("heatmap_key_levels")
    if isinstance(levels, list) and levels:
        first = levels[0]
        if isinstance(first, dict):
            price = _level_price(first)
            if price is not None:
                return CrossInput.present(f"price~{price} (heatmap reconstruction)")
    return CrossInput.absent("no price available on the Delta→LargeTrades→Liquidity chain")


# Registry of adapter-name → callable. The assembler resolves CROSS_INPUT_SPEC
# entries through this table.
ADAPTERS = {
    "FlowRewardAdapter": FlowRewardAdapter,
    "AbsorptionAtLevelAdapter": AbsorptionAtLevelAdapter,
    "LargePrintAtLevelAdapter": LargePrintAtLevelAdapter,
    "LiquidityLevelAdapter": LiquidityLevelAdapter,
    "VolumeProfileLevelAdapter": VolumeProfileLevelAdapter,
    "SVIRegimeAdapter": SVIRegimeAdapter,
    "ProgramRegimeAdapter": ProgramRegimeAdapter,
    "HedgingRegimeAdapter": HedgingRegimeAdapter,
    "PriceChainAdapter": PriceChainAdapter,
    "WallCoincidenceAdapter": None,  # set below (needs forward ref to itself)
}


def _resting_block_evidence(lvl: dict) -> str:
    """Genuine RESTING-block evidence for a coinciding liquidity level.

    The options label is "sweep/resting confirmation at wall" — the confirmation
    must come from a RESTING book field, NOT an aggressive market print (the review's
    finding). The liquidity clusterer emits these on every key level
    (``clustering._build_resting_level``): ``resting_volume`` (the level's resting
    size), ``block_flag`` (True when the largest resting block clears the block-size
    config), and ``largest_resting_level`` (that block's size). We render whichever
    are present so the wall coincidence carries real resting-depth evidence; an empty
    string when the level carries none (then the caller renders the bare coincidence).
    """
    bits: list[str] = []
    resting = lvl.get("resting_volume")
    if isinstance(resting, (int, float)):
        bits.append(f"resting_volume={resting}")
    block_flag = lvl.get("block_flag")
    if block_flag is not None:
        bits.append(f"block_flag={str(bool(block_flag)).lower()}")
    largest = lvl.get("largest_resting_level")
    if isinstance(largest, (int, float)) and largest:
        bits.append(f"largest_resting={largest}")
    return " ".join(bits)


def WallCoincidenceAdapter(ctx: dict, *, source: str | None = None, **_) -> CrossInput:
    """Does a wall coincide with a level from ONE source (LIQ or VP)?

    Level join over the ``$2.0``/20-tick grid between the options hedging walls and
    the key-level candidates of the requested ``source`` ONLY. The options consumer
    wires this adapter TWICE — once for LIQ, once for VP — so it MUST filter to the
    requested source; combining both would make a liquidity-only level appear in the
    VP block too, inflating apparent confluence (the double-report the review
    flagged). ``source=None`` (no caller filter) falls back to both, preserving the
    generic behaviour for any non-options caller.

    For the LIQ source the coinciding level carries its genuine RESTING-block
    evidence (``resting_volume`` / ``block_flag`` / largest resting size) so the
    "sweep/resting confirmation at wall" label is real resting-depth data, not a bare
    price coincidence (the review's options-block over-promise). VP value nodes have
    no resting-book concept, so the VP source stays a bare coincidence.
    """
    hp = ctx.get("hedging_pressure")
    walls = _hedging_walls(hp) if isinstance(hp, dict) else []
    if not walls:
        return CrossInput.absent("no options walls to test coincidence against")

    # Keep the SOURCE level dict alongside its price so the LIQ branch can render the
    # coinciding level's resting-block fields (price-only would discard them).
    candidates: list[tuple[float, dict | None]] = []
    if source in (None, "LIQ"):
        levels = ctx.get("heatmap_key_levels")
        if isinstance(levels, list):
            for lvl in levels:
                if isinstance(lvl, dict):
                    p = _level_price(lvl)
                    if p is not None:
                        candidates.append((p, lvl))
    if source in (None, "VP"):
        # Use the full VP value-node set (developing POC/VA when enabled, ELSE the
        # session POC/VA + high-volume nodes). Reading developing-only here left the
        # VP-at-wall read DEAD in prod (``developing_va_enabled`` defaults False ⇒ the
        # developing fields are None), so a session POC sitting on a dealer wall was
        # silently invisible (the review's finding) — an over-promise: the label claims
        # a VP-node-at-wall read it never delivered. ``_vp_levels`` supplies the real
        # prod value nodes.
        for vp_price in _vp_levels(ctx):
            candidates.append((vp_price, None))
    if not candidates:
        kind = {"LIQ": "liquidity", "VP": "VP"}.get(source, "liquidity/VP")
        return CrossInput.absent(f"no {kind} levels to test against walls")

    grid = 2.0  # $2.0 / 20-tick co-location grid
    src_label = {"LIQ": "liquidity", "VP": "VP"}.get(source, "level")
    for wall in walls:
        for cand, lvl in candidates:
            try:
                if abs(float(wall) - float(cand)) <= grid:
                    body = f"wall {wall} coincides with {src_label} {cand} (<=${grid})"
                    # DELIVER the resting-block evidence for a liquidity level (the
                    # label promises "resting confirmation"); never an aggressive print.
                    if lvl is not None:
                        resting = _resting_block_evidence(lvl)
                        if resting:
                            body += f"; {resting}"
                    return CrossInput.present(body)
            except (TypeError, ValueError):
                continue
    return CrossInput.absent("no wall/level coincidence within the $2.0 grid")


ADAPTERS["WallCoincidenceAdapter"] = WallCoincidenceAdapter


def _resolve(spec: CrossInputSpec, ctx: dict, *, key: str, instrument) -> CrossInput:
    fn = ADAPTERS.get(spec.adapter)
    if fn is None:
        return CrossInput.absent(f"no adapter registered: {spec.adapter}")
    # Thread the spec's facet + source + the CONSUMING key so facet-aware adapters
    # (SVIRegimeAdapter's divergence-only view), source-aware adapters
    # (WallCoincidenceAdapter's LIQ-vs-VP filter), and consumer-LEVEL-aware adapters
    # (AbsorptionAtLevelAdapter / LargePrintAtLevelAdapter join to the consuming
    # specialist's OWN target level) resolve the correct block. Adapters that do not
    # use these absorb them via **_.
    #
    # NOTE: ``direction`` is deliberately NOT threaded — at assembly time no LONG/SHORT
    # read exists (the specialist decides direction), so LargePrintAtLevelAdapter's
    # side-filter is MODEL-DEFERRED on the live path (it renders the print side raw for
    # the model). The parameter stays a directly-callable capability for callers that
    # already hold a direction; the registry labels promise no directional filtering.
    return fn(
        ctx,
        consumer=key,
        instrument=instrument,
        facet=spec.facet,
        source=spec.source,
    )


def _own_input_present(key: str, ctx: dict) -> bool:
    """True when the key's OWN evolution input is available (a non-empty ctx slice)."""
    return _nonempty(ctx.get(OWN_INPUT[key]))


@dataclass(frozen=True)
class AssembledPrompt:
    """The assembler's result for one specialist.

    ``no_call`` True ⇒ the OWN input is missing → a deterministic DEFER with NO
    LLM call (``defer_reason`` explains it, ``user`` is empty). Otherwise ``user``
    is the rendered cross-input block and ``missing`` lists the absent cross-input
    labels (already rendered as ``<missing_cross_input>`` markers inside ``user``).
    """

    no_call: bool
    user: str
    missing: tuple[str, ...]
    defer_reason: str | None = None


def assemble_cross_inputs(
    key: str,
    ctx: dict,
    *,
    instrument: str | None = None,
) -> AssembledPrompt:
    """Assemble the cross-input block for ``key`` (or signal a no-call DEFER).

    Missing OWN input ⇒ ``no_call=True`` (no LLM call). Otherwise renders each
    present cross-input under its verb and injects a ``<missing_cross_input>``
    marker for each absent one (the prompt instructs degrade-to-own-fields).
    """
    if key not in SPECIALISTS:
        raise KeyError(f"unknown specialist key: {key!r}")
    instr = instrument or ctx.get("instrument")

    if not _own_input_present(key, ctx):
        return AssembledPrompt(
            no_call=True,
            user="",
            missing=(),
            defer_reason=f"missing own input ({OWN_INPUT[key]})",
        )

    lines: list[str] = ["<cross_inputs>"]
    missing: list[str] = []
    for spec in CROSS_INPUT_SPEC.get(key, ()):  # ordered per the spec
        ci = _resolve(spec, ctx, key=key, instrument=instr)
        if ci.available:
            guard_attr = f' guard="{spec.guard}"' if spec.guard else ""
            as_of_attr = f' as_of="{ci.as_of}"' if ci.as_of is not None else ""
            lines.append(
                f'  <{spec.verb} name="{spec.label}" source="{spec.source}"'
                f"{guard_attr}{as_of_attr}>{ci.data}</{spec.verb}>"
            )
        else:
            missing.append(spec.label)
            lines.append(
                f'  <missing_cross_input name="{spec.label}" source="{spec.source}" '
                f'reason="{ci.missing_reason}" />'
            )
    lines.append("</cross_inputs>")
    return AssembledPrompt(no_call=False, user="\n".join(lines), missing=tuple(missing))
