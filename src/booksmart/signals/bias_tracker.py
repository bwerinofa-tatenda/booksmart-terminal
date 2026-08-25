"""Structural-bias tracker — parses the canonical brief's ``<brief_directive>``
block (Contract 1) and evaluates whether the standing structural bias still
holds against the live microstructure context (Contracts 2 + 5).

This is the producer behind the micro skill's ``<bias_status>`` input
(``skills/trader_expert.md`` GATE 1). The brief layer emits a machine-readable
directive; this module turns it into structured objects and decides, snapshot
by snapshot, whether the primary hypothesis still HOLDS, has FLIPPED to one of
its alternatives, or has been invalidated without a clean new direction
(INVALIDATED_AMBIGUOUS).

Trigger grammar (Contract 2): each trigger is a single token of the form
``TYPE[:VALUE][@PRICE][#ROLE]``. The evaluators are deliberately conservative —
an unknown or unparseable trigger evaluates to NOT fired, so a malformed token
can never fabricate a flip.
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

def _active_product_tick_size() -> float:
    """Tick size of the configured active product (GC → 0.10), spec-derived.

    Resolves the root the same way the runtime does (``RITHMIC_ROOT_SYMBOL``,
    default GC — encapsulated in :class:`ActiveInstrumentProvider`) so no
    literal product symbol lives here. Uses a throwaway provider to avoid
    touching the global singleton at import.
    """
    from ..core.active_instrument import ActiveInstrumentProvider
    from ..products import get_product_by_root

    root = ActiveInstrumentProvider.from_env().root_symbol
    return get_product_by_root(root).tick_size


# Tick + price tolerance, spec-derived from the active product (GC → 0.10),
# matching prompt_builder._current_price_from_context.
_TICK_SIZE = _active_product_tick_size()
_PRICE_TOLERANCE = 5 * _TICK_SIZE  # 5 ticks = $0.50


def price_tolerance_ticks() -> int:
    """The configured price tolerance expressed in ticks (GC → 5).

    The runtime source of truth for the LOW-tier stop-cap quantum (§3 registry):
    ``configure_bias_tracker`` rebinds ``_PRICE_TOLERANCE`` from the template's
    ``price_tolerance_ticks`` × tick size, so this reconstructs that integer for
    any product. Used by the orchestrator veto text (persona site parameterization).
    """
    return round(_PRICE_TOLERANCE / _TICK_SIZE)

# Level-reaction confirmation recency window for BIAS-FLIP evaluation. Widened to
# cover one full signal cadence (AI_SIGNAL_INTERVAL_SECONDS=600) + margin so a
# momentary terminal confirmed just after slot N is still fresh at slot N+1 —
# at 300s it lapsed before the next 600s cycle and the flip could never confirm.
# signals.trigger keeps its own 300s constant (telemetry string only).
_LEVEL_REACTION_RECENT_SECONDS = 660.0

# SQUEEZE-archetype watch time-to-live: an armed watch expires this many
# minutes after it was (re-)armed unless it is disarmed sooner (Phase D).
SQUEEZE_WATCH_TTL_MINUTES = 180

# Trigger TYPE -> the terminal scenario string that activates it.
_LEVEL_REACTION_SCENARIOS = {
    "S1_REVERSAL": "S1_CONFIRMED",
    "S3_TRAP": "S3_CONFIRMED",
    "S2_BREAK": "S2_CONFIRMED",
    "VALUE_REJECT": "VALUE_REJECT_CONFIRMED",
}

# Trigger TYPEs that are MOMENTARY terminals: already multi-step-confirmed inside
# LevelReactionMonitor and visible only for the recency window above. They fire
# the bias flip on their false→true EDGE (streak requirement 1) — the 3-cycle
# streak is for LATCHING conditions (e.g. PRICE_CLOSE) and is unreachable for a
# terminal whose recency lapses between 600s cycles.
_MOMENTARY_TYPES = frozenset(_LEVEL_REACTION_SCENARIOS)

# Role a VALUE_REJECT:{ABOVE|BELOW} token expects the value edge to have carried
# (VAH rejects as resistance; VAL as support). The @VAH/@VAL alias is documentary
# only — matched on role, never on a numeric price.
_VALUE_REJECT_ROLE = {"ABOVE": "resistance", "BELOW": "support"}


# ---------------------------------------------------------------------------
# Dataclasses (the public API names other agents import)
# ---------------------------------------------------------------------------


@dataclass(slots=True)
class Trigger:
    """A single parsed Contract-2 trigger token ``TYPE[:VALUE][@PRICE][#ROLE]``.

    ``op`` / ``threshold`` carry the comparison for ``SVI_PERSISTENCE:LT0.10``
    style tokens (``op`` in {"LT", "GT"}); they are ``None`` for every other
    type.
    """

    type: str
    value: str | None = None
    price: float | None = None
    role: str | None = None
    op: str | None = None
    threshold: float | None = None


@dataclass(slots=True)
class Alt:
    """An ALTERNATIVE hypothesis: a directional ``bias`` with probability ``p``
    and the ``activation`` trigger that would promote (flip to) it."""

    bias: str
    p: float
    activation: Trigger | None = None


@dataclass(slots=True)
class ParsedBrief:
    """The parsed ``<brief_directive>`` block.

    ``malformed`` is True when the block is present but could not be parsed into
    the required shape; ``raw`` is the verbatim directive text (or the input
    when no block was found, for diagnostics).
    """

    regime: str | None
    bias: str | None
    conviction: str | None
    primary_p: float | None
    dimensions_aligned: int | None
    invalidation: Trigger | None
    alternatives: list[Alt] = field(default_factory=list)
    malformed: bool = False
    raw: str = ""
    squeeze_watch: str = "NONE"


@dataclass(slots=True)
class BiasStatus:
    """Outcome of evaluating a parsed brief against the live context.

    ``status`` is one of {"HOLDS", "FLIPPED", "INVALIDATED_AMBIGUOUS"}.
    ``new_bias`` is the promoted bias on a FLIP (else None). ``fired_trigger``
    is the token string of whatever fired (or "malformed_brief" / "none").

    ``squeeze_watch`` (``LONG``/``SHORT``/``NONE``) and
    ``squeeze_watch_armed_minutes`` (int, 0 when NONE) expose the standing
    SQUEEZE-archetype watch (Phase D), independent of the per-directive
    confirmation state above.
    """

    status: str
    new_bias: str | None = None
    fired_trigger: str | None = None
    squeeze_watch: str = "NONE"
    squeeze_watch_armed_minutes: int = 0


@dataclass(frozen=True, slots=True)
class DirectionalWatch:
    """Read-only projection of the standing SQUEEZE-archetype watch as a generic
    armed-direction primitive.

    Both P1 (ARMED_SETUP) and P2 (HuntDirective) consume this instead of reaching
    into the tracker's private ``_squeeze_watch_*`` fields. It is produced by
    :meth:`BiasStatusTracker.current_directional_watch` ONLY while a watch is
    armed and within TTL — an unarmed or expired watch yields ``None`` — so a
    non-``None`` value *is* the "armed" signal.

    ``direction`` is ``LONG``/``SHORT``; ``source_trigger`` is the verbatim
    directive text that armed the watch (``ParsedBrief.raw``); ``armed_at`` is the
    UTC arm timestamp; ``ttl`` is the watch time-to-live in minutes
    (``SQUEEZE_WATCH_TTL_MINUTES``).

    ``episode_at`` is the UTC first-arm/flip timestamp of the current arm EPISODE
    (stable across same-direction re-states; the P1 dedup key).
    """

    direction: str
    source_trigger: str
    armed_at: datetime
    episode_at: datetime
    ttl: int


# ---------------------------------------------------------------------------
# Trigger parsing
# ---------------------------------------------------------------------------

# TYPE[:VALUE][@PRICE][#ROLE] — TYPE is letters/digits/underscores (digits allow
# the S1/S2/S3 level-reaction scenario tokens), VALUE is the run up to an @/#
# delimiter, PRICE is a number (or VAH/VAL token for VALUE_ACCEPT), ROLE is the
# trailing #token.
_TRIGGER_RE = re.compile(
    r"^\s*"
    r"(?P<type>[A-Z][A-Z0-9_]*)"
    r"(?::(?P<value>[^@#\s]+))?"
    r"(?:@(?P<price>[^#\s]+))?"
    r"(?:#(?P<role>[A-Za-z_]+))?"
    r"\s*$"
)


def parse_trigger(token: str | None) -> Trigger | None:
    """Parse ONE Contract-2 trigger token into a :class:`Trigger`.

    Returns ``None`` when the token is empty / not a recognisable trigger shape.
    Unknown TYPEs still parse structurally (so they round-trip), but the
    evaluators treat any TYPE they do not understand as NOT fired.
    """
    if not token:
        return None
    raw = token.strip()
    # Tolerate surrounding brackets the skill uses in prose, e.g. "[SVI_REGIME:NEUTRAL]".
    if raw.startswith("[") and raw.endswith("]"):
        raw = raw[1:-1].strip()
    if not raw:
        return None

    match = _TRIGGER_RE.match(raw)
    if match is None:
        return None

    ttype = match.group("type")
    value = match.group("value")
    price_raw = match.group("price")
    role = match.group("role")

    op: str | None = None
    threshold: float | None = None
    # SVI_PERSISTENCE:LT0.10 / GT0.30 — split the comparator out of VALUE.
    if ttype == "SVI_PERSISTENCE" and value:
        m = re.match(r"^(LT|GT)\s*([0-9]*\.?[0-9]+)$", value, flags=re.IGNORECASE)
        if m is not None:
            op = m.group(1).upper()
            try:
                threshold = float(m.group(2))
            except ValueError:
                threshold = None
            value = None

    price: float | None = None
    price_token = price_raw
    if price_raw is not None:
        # VALUE_ACCEPT may use the VAH/VAL alias instead of a number — keep the
        # alias in ``value`` so the evaluator can resolve it from the profile.
        try:
            price = float(price_raw)
            price_token = None
        except ValueError:
            price = None  # e.g. "VAH" / "VAL"

    # Stash a non-numeric @token (VAH/VAL) into value for VALUE_ACCEPT.
    if price is None and price_token is not None and value is None:
        value = price_token.upper()

    return Trigger(
        type=ttype,
        value=value,
        price=price,
        role=role.lower() if role else None,
        op=op,
        threshold=threshold,
    )


# ---------------------------------------------------------------------------
# Directive parsing (Contract 1)
# ---------------------------------------------------------------------------

_DIRECTIVE_BLOCK_RE = re.compile(
    r"<brief_directive>(?P<body>.*?)</brief_directive>",
    flags=re.DOTALL | re.IGNORECASE,
)
# The conviction vocabulary — the §1.4 tier table in skills/*/market_macro.md, the
# same four tokens ai/mech_directive.py emits and signals/repository._CONVICTION_TIER
# orders. Used to WARN on drift, never to reject: see parse_brief_directive.
CONVICTION_VOCABULARY = frozenset({"STRONG", "MODERATE", "WEAK", "WAIT"})
_ALT_LINE_RE = re.compile(
    r"bias:\s*(?P<bias>LONG|SHORT|NEUTRAL)\s*;\s*"
    r"p:\s*(?P<p>[0-9]*\.?[0-9]+)\s*;\s*"
    r"activation:\s*(?P<activation>\S+)",
    flags=re.IGNORECASE,
)


def _scalar(body: str, key: str) -> str | None:
    m = re.search(rf"^\s*{key}\s*:\s*(?P<v>.+?)\s*$", body, flags=re.MULTILINE | re.IGNORECASE)
    return m.group("v").strip() if m else None


def parse_brief_directive(brief_text: str | None) -> ParsedBrief | None:
    """Parse the ``<brief_directive>`` block out of a canonical brief.

    Returns ``None`` when no ``<brief_directive>`` block is present at all.
    When a block IS present but cannot be parsed into the required shape, a
    ``ParsedBrief`` is returned with ``malformed=True`` (the consumers treat
    that exactly like a missing directive: bias unproven → WAIT).
    """
    if not brief_text:
        return None

    block = _DIRECTIVE_BLOCK_RE.search(brief_text)
    if block is None:
        return None

    body = block.group("body")
    parsed = ParsedBrief(
        regime=None,
        bias=None,
        conviction=None,
        primary_p=None,
        dimensions_aligned=None,
        invalidation=None,
        alternatives=[],
        malformed=False,
        raw=block.group(0),
    )

    try:
        regime = _scalar(body, "regime")
        bias = _scalar(body, "bias")
        conviction = _scalar(body, "conviction")
        primary_p_raw = _scalar(body, "primary_p")
        dims_raw = _scalar(body, "dimensions_aligned")
        invalidation_raw = _scalar(body, "invalidation")
        squeeze_watch_raw = _scalar(body, "squeeze_watch")

        # The required scalar fields must all be present for a well-formed block.
        if regime is None or bias is None or conviction is None or primary_p_raw is None:
            parsed.malformed = True
            return parsed

        parsed.regime = regime.upper()
        parsed.bias = bias.upper()
        parsed.conviction = conviction.upper()
        if parsed.bias not in {"LONG", "SHORT", "NEUTRAL"}:
            parsed.malformed = True
            return parsed
        # Conviction is WARNED on, not rejected (S44). ``bias`` above marks the brief
        # malformed because an unknown bias has no safe reading; conviction does — every
        # consumer already falls back (emission's conv_mult default, the WAIT default in
        # prompt_builder), so marking malformed here would flip a merely-mislabelled
        # brief to INVALIDATED_AMBIGUOUS and change live bias tracking, a far bigger
        # behaviour change than the drift warrants. The fallbacks are exactly the
        # problem, though: they are SILENT, which is how S42 (conv_mult keyed
        # HIGH/MEDIUM/LOW against this STRONG/MODERATE/WEAK/WAIT vocabulary) survived
        # the emission module's entire life with no log, no metric and no failing test.
        # A log line, not a metric: this parser is a pure module-level function with no
        # MetricsRegistry in reach (the registry is constructed in main.py and injected
        # into MonitoringService), and threading one in for a token check would cost
        # more than it buys.
        if parsed.conviction not in CONVICTION_VOCABULARY:
            logger.warning(
                "brief_directive conviction %r is outside the STRONG/MODERATE/WEAK/WAIT "
                "vocabulary — passed through verbatim, so every conviction-keyed lookup "
                "downstream silently takes its default",
                parsed.conviction,
            )
        parsed.primary_p = float(primary_p_raw)
        if dims_raw is not None:
            try:
                parsed.dimensions_aligned = int(dims_raw)
            except ValueError:
                parsed.dimensions_aligned = None
        parsed.invalidation = parse_trigger(invalidation_raw)

        # Optional SQUEEZE-archetype watch directive (Phase D): LONG/SHORT arm
        # the watch, NONE/empty/absent/anything else → NONE. Never affects the
        # malformed determination — an old brief without the field parses as
        # before.
        if squeeze_watch_raw is not None:
            sw = squeeze_watch_raw.strip().upper()
            if sw in ("LONG", "SHORT", "NONE"):
                parsed.squeeze_watch = sw

        # Alternatives live after the ``alternatives:`` key, one per "- bias: ..." line.
        alt_section = body
        alt_idx = re.search(r"alternatives\s*:", body, flags=re.IGNORECASE)
        if alt_idx is not None:
            alt_section = body[alt_idx.end():]
        for m in _ALT_LINE_RE.finditer(alt_section):
            try:
                p_val = float(m.group("p"))
            except ValueError:
                continue
            parsed.alternatives.append(
                Alt(
                    bias=m.group("bias").upper(),
                    p=p_val,
                    activation=parse_trigger(m.group("activation")),
                )
            )
    except (ValueError, AttributeError):
        # Any structural surprise → treat the present-but-broken block as malformed.
        parsed.malformed = True
        return parsed

    return parsed


# ---------------------------------------------------------------------------
# Context helpers
# ---------------------------------------------------------------------------


def current_price_from_context(ctx: dict) -> float | None:
    """Best available current price for the live context (canonical helper).

    Preference chain:
    1. ``ctx["delta"]["last_price"]`` — the most recent traded price, used when
       it is a positive float.
    2. ``ctx["large_trades"]["last_seen_trade_price"]`` — fallback traded price
       (positive float).
    3. ``_current_price_from_context`` — the key-level reconstruction, used only
       when neither traded price is available.

    Non-positive / missing values fall through to the next source. This is the
    single canonical implementation; ``prompt_builder`` delegates to it.
    """
    delta = ctx.get("delta") or {}
    last_price = _as_float(delta.get("last_price"))
    if last_price is not None and last_price > 0:
        return last_price

    lt = ctx.get("large_trades") or {}
    trade_price = _as_float(lt.get("last_seen_trade_price"))
    if trade_price is not None and trade_price > 0:
        return trade_price

    return _current_price_from_context(ctx)


def _current_price_from_context(ctx: dict) -> float | None:
    """Reconstruct current price from the nearest heatmap key level.

    Internal fallback for :func:`current_price_from_context` (and the historical
    behaviour: tick 0.10, nearest level by ``distance_ticks``, ``price_zone -/+
    dist*tick`` depending on ``above_price``). Returns None when no usable key
    level exists.
    """
    levels = ctx.get("heatmap_key_levels") or []
    nearest = None
    for lv in levels:
        if not isinstance(lv, dict):
            continue
        dist = lv.get("distance_ticks")
        if not isinstance(dist, (int, float)):
            continue
        if nearest is None or dist < nearest.get("distance_ticks", float("inf")):
            nearest = lv
    if nearest is None:
        return None
    price_zone = nearest.get("price_zone")
    dist_ticks = nearest.get("distance_ticks")
    if price_zone is None or not isinstance(dist_ticks, (int, float)):
        return None
    offset = dist_ticks * _TICK_SIZE
    return price_zone - offset if nearest.get("above_price") else price_zone + offset


def _near(a: float | None, b: float | None, tol: float = _PRICE_TOLERANCE) -> bool:
    if a is None or b is None:
        return False
    return abs(a - b) <= tol


def _as_float(value) -> float | None:
    if isinstance(value, (int, float)):
        return float(value)
    return None


# ---------------------------------------------------------------------------
# Trigger evaluation (Contract 2)
# ---------------------------------------------------------------------------


def evaluate_trigger(trigger: Trigger | None, ctx: dict) -> bool:
    """Evaluate a single parsed trigger against the context.

    Conservative by construction: any unknown TYPE, missing data, or
    unparseable token returns ``False`` (NOT fired) — never a fabricated flip.
    """
    if trigger is None or not ctx:
        return False

    ttype = trigger.type

    try:
        if ttype == "SVI_REGIME":
            svi = ctx.get("svi") or {}
            return bool(trigger.value) and svi.get("flow_regime") == trigger.value

        if ttype == "SVI_PERSISTENCE":
            if trigger.op is None or trigger.threshold is None:
                return False
            svi = ctx.get("svi") or {}
            lag1 = _as_float(svi.get("persistence_lag1"))
            if lag1 is None:
                return False
            return lag1 < trigger.threshold if trigger.op == "LT" else lag1 > trigger.threshold

        if ttype == "SVI_DIVERGENCE":
            svi = ctx.get("svi") or {}
            return bool(svi.get("pressure_price_divergence"))

        if ttype == "DELTA_FLIP":
            return _eval_delta_flip(trigger, ctx)

        if ttype in ("ABSORPTION_BROKEN", "ABSORPTION_HELD"):
            return _eval_absorption(trigger, ctx, outcome="BROKEN" if ttype.endswith("BROKEN") else "HELD")

        if ttype == "SWEEP":
            return _eval_sweep(trigger, ctx)

        if ttype == "VALUE_ACCEPT":
            return _eval_value_accept(trigger, ctx)

        if ttype == "PRICE_CLOSE":
            return _eval_price_close(trigger, ctx)

        if ttype in ("STACKING", "PULLING"):
            return _eval_dynamics(trigger, ctx, kind=ttype)

        if ttype == "LARGE_TRADE":
            return _eval_large_trade(trigger, ctx)

        if ttype in _LEVEL_REACTION_SCENARIOS:
            return _eval_level_reaction(trigger, ctx, scenario=_LEVEL_REACTION_SCENARIOS[ttype])
    except Exception:  # pragma: no cover — defensive: never let an evaluator raise
        logger.debug("Trigger evaluation raised for %s; treating as NOT fired", ttype, exc_info=True)
        return False

    # Unknown TYPE — conservative NOT fired.
    return False


def _eval_delta_flip(trigger: Trigger, ctx: dict) -> bool:
    want = (trigger.value or "").upper()
    if want not in ("LONG", "SHORT"):
        return False
    delta = ctx.get("delta") or {}
    tfs = delta.get("timeframes") or {}
    deltas = [
        _as_float(tf.get("delta"))
        for tf in tfs.values()
        if isinstance(tf, dict) and _as_float(tf.get("delta")) is not None
    ]
    if not deltas:
        return False
    if want == "LONG":
        agreeing = sum(1 for d in deltas if d > 0)
    else:
        agreeing = sum(1 for d in deltas if d < 0)
    return agreeing > len(deltas) / 2


def _eval_absorption(trigger: Trigger, ctx: dict, *, outcome: str) -> bool:
    if trigger.price is None:
        return False
    events = ctx.get("absorption_at_levels") or []
    for ev in events:
        if not isinstance(ev, dict):
            continue
        # Match against the BOOK verdict (level_outcome) — the level's baseline
        # HELD/BROKEN state since the burst — not the event-level outcome (always
        # HELD by construction). Decision D3.
        if str(ev.get("level_outcome", "")).upper() != outcome:
            continue
        # The @price is the absorbed level; prefer the level zone, fall back to
        # the raw absorption price.
        level_price = _as_float(ev.get("level_price_zone"))
        if level_price is None:
            level_price = _as_float(ev.get("price_level"))
        if not _near(level_price, trigger.price):
            continue
        if trigger.role is not None:
            level_role = str(ev.get("level_role", "")).lower()
            if level_role != trigger.role:
                continue
        return True
    return False


def _eval_sweep(trigger: Trigger, ctx: dict) -> bool:
    if trigger.price is None or not trigger.value:
        return False
    method = trigger.value.upper()
    sweeps = ctx.get("absorption_sweeps") or []
    for sw in sweeps:
        if not isinstance(sw, dict):
            continue
        if str(sw.get("detection_method", "")).upper() != method:
            continue
        # A sweep is one-sided flow overwhelming a level. Mixed two-way flow at
        # a busy level is churn, whatever the detector labelled it, so it does
        # not fire. A missing field is unproven, not proven.
        if sw.get("one_sided") is not True:
            continue
        if _near(_as_float(sw.get("price_level")), trigger.price):
            return True
    return False


def _eval_value_accept(trigger: Trigger, ctx: dict) -> bool:
    direction = (trigger.value or "").upper()
    # When the @token is VAH/VAL the alias landed in trigger.value, so the
    # ABOVE/BELOW direction is unknown; that token is malformed → NOT fired.
    # A well-formed token is VALUE_ACCEPT:ABOVE@VAH where ABOVE is the value.
    if direction not in ("ABOVE", "BELOW"):
        return False
    # Mutual exclusion (P4): a fresh VALUE_REJECT_CONFIRMED at the SAME value edge
    # wins — the edge just rejected, so it cannot simultaneously read as accepted.
    if _fresh_value_reject_at_edge(ctx, direction):
        return False
    vp = ctx.get("volume_profile") or {}
    price = current_price_from_context(ctx)
    if price is None:
        return False
    if direction == "ABOVE":
        edge = _as_float(vp.get("value_area_high"))
        return edge is not None and price > edge
    edge = _as_float(vp.get("value_area_low"))
    return edge is not None and price < edge


def _fresh_value_reject_at_edge(ctx: dict, direction: str) -> bool:
    """True when a fresh ``VALUE_REJECT_CONFIRMED`` sits at the ``direction`` edge.

    ``ABOVE`` ⇒ the VAH (resistance) edge; ``BELOW`` ⇒ the VAL (support) edge.
    Recency + role mirror the VALUE_REJECT match in ``_eval_level_reaction`` so an
    accept and a reject cannot both read true at the same edge in one snapshot.
    """
    reaction = ctx.get("level_reaction") or {}
    confirmation = reaction.get("last_confirmation")
    if not isinstance(confirmation, dict):
        return False
    if str(confirmation.get("scenario", "")) != "VALUE_REJECT_CONFIRMED":
        return False
    age = _confirmation_age_seconds(confirmation.get("timestamp"))
    if age is None or age > _LEVEL_REACTION_RECENT_SECONDS:
        return False
    want_role = _VALUE_REJECT_ROLE.get(direction)
    return want_role is not None and str(confirmation.get("role", "")).lower() == want_role


def _eval_price_close(trigger: Trigger, ctx: dict) -> bool:
    direction = (trigger.value or "").upper()
    if direction not in ("ABOVE", "BELOW") or trigger.price is None:
        return False
    price = current_price_from_context(ctx)
    if price is None:
        return False
    return price > trigger.price if direction == "ABOVE" else price < trigger.price


# The one pulling state that means what a ``PULLING@`` token is documented to
# mean. F16 splits the pulling bucket three ways and the other two do not cancel
# a lean: ``ABSORPTION`` says the level was FILLED, which normally confirms the
# lean rather than killing it, and ``INTEREST_FADING`` is far from price, where
# doctrine 6 says depth cannot be delete-checked at all.
_PULL_MEANS_CANCELLED = "PULL_UNFILLED"


def _eval_dynamics(trigger: Trigger, ctx: dict, *, kind: str) -> bool:
    """Match a ``STACKING@`` / ``PULLING@`` token against the marker buckets.

    ``PULLING`` additionally requires the F16 ``marker_state``, because the
    bucket alone conflates a cancellation with its opposite. A marker carrying
    no state does not match: this function is reached through
    ``evaluate_trigger``, whose rule is that missing data returns False rather
    than a fabricated flip, and there is exactly one producer of this bucket
    (``context_engine.py:155``, from ``LiquidityMarker.get_summary``) which
    always sets the field.

    ``STACKING`` is deliberately NOT narrowed. Its two states, ``DEFENDED_LEVEL``
    and ``MAGNET_TARGET``, are the same directional fact at two distances rather
    than opposites, so a far build at a price is still a build at that price.
    """
    if trigger.price is None:
        return False
    dynamics = ctx.get("heatmap_dynamics") or {}
    bucket = dynamics.get("active_stacking" if kind == "STACKING" else "active_pulling") or []
    for ev in bucket:
        if not isinstance(ev, dict):
            continue
        if not ev.get("at_key_level"):
            continue
        if kind == "PULLING" and ev.get("marker_state") != _PULL_MEANS_CANCELLED:
            continue
        if _near(_as_float(ev.get("price")), trigger.price):
            return True
    return False


def _eval_large_trade(trigger: Trigger, ctx: dict) -> bool:
    want = (trigger.value or "").upper()
    if want not in ("BUY", "SELL"):
        return False
    lt = ctx.get("large_trades") or {}
    recent = lt.get("recent_alerts") or []
    for alert in recent:
        if isinstance(alert, dict) and str(alert.get("side", "")).upper() == want:
            return True
    return False


def _eval_level_reaction(trigger: Trigger, ctx: dict, *, scenario: str) -> bool:
    """Fire when the monitor's last confirmation matches ``scenario``.

    Reads ``level_reaction.last_confirmation`` (Phase-C contract). The
    confirmation must carry the expected terminal scenario, be recent
    (<= _LEVEL_REACTION_RECENT_SECONDS, 660s), and — when the token carries an ``@price`` — match the
    confirmation's price within the shared 5-tick tolerance (mirrors
    ``ABSORPTION_BROKEN@price``).
    """
    reaction = ctx.get("level_reaction") or {}
    confirmation = reaction.get("last_confirmation")
    if not isinstance(confirmation, dict):
        return False
    if str(confirmation.get("scenario", "")) != scenario:
        return False

    age = _confirmation_age_seconds(confirmation.get("timestamp"))
    if age is None or age > _LEVEL_REACTION_RECENT_SECONDS:
        return False

    # VALUE_REJECT carries a role-from-direction (ABOVE->resistance,
    # BELOW->support) and a documentary @VAH/@VAL alias (non-numeric): match on
    # the confirmation's role, never on a numeric price (Decision 6 / P4).
    if trigger.type == "VALUE_REJECT":
        want_role = _VALUE_REJECT_ROLE.get((trigger.value or "").upper())
        if want_role is None:
            return False
        return str(confirmation.get("role", "")).lower() == want_role

    if trigger.price is not None:
        if not _near(_as_float(confirmation.get("price")), trigger.price):
            return False
    return True


def _confirmation_age_seconds(ts_raw) -> float | None:
    """Age in seconds of an ISO ``timestamp`` (None when missing/unparseable)."""
    if ts_raw is None:
        return None
    try:
        if isinstance(ts_raw, str):
            ts = datetime.fromisoformat(ts_raw)
            if ts.tzinfo is None:
                ts = ts.replace(tzinfo=timezone.utc)
        elif isinstance(ts_raw, datetime):
            ts = ts_raw if ts_raw.tzinfo is not None else ts_raw.replace(tzinfo=timezone.utc)
        else:
            return None
        return (datetime.now(timezone.utc) - ts).total_seconds()
    except (ValueError, TypeError):
        return None


# ---------------------------------------------------------------------------
# Bias status evaluation (Contract 5)
# ---------------------------------------------------------------------------

_NON_DIRECTIONAL = {"NEUTRAL", "", None}


def evaluate_bias_status(parsed: ParsedBrief | None, ctx: dict) -> BiasStatus:
    """Decide whether the standing structural bias still holds.

    Logic (Contract 5):
    - parsed None or malformed → INVALIDATED_AMBIGUOUS(None, "malformed_brief").
    - Evaluate the primary invalidation trigger and each alternative's
      activation trigger against ``ctx``.
    - No invalidation fired and no alt activated → HOLDS.
    - An alternative with a non-NEUTRAL bias activated → FLIPPED(new_bias=that
      bias); pick the activated alt with the highest ``p``.
    - Invalidation fired but no directional alt activated (or only a NEUTRAL
      alt) → INVALIDATED_AMBIGUOUS.
    """
    if parsed is None or parsed.malformed:
        return BiasStatus("INVALIDATED_AMBIGUOUS", None, "malformed_brief")

    invalidation_fired = evaluate_trigger(parsed.invalidation, ctx)

    # Collect every alternative whose activation trigger fired.
    activated: list[tuple[Alt, Trigger]] = []
    for alt in parsed.alternatives:
        if alt.activation is not None and evaluate_trigger(alt.activation, ctx):
            activated.append((alt, alt.activation))

    return _derive_status(invalidation_fired, activated, parsed.invalidation)


def _derive_status(
    invalidation_fired: bool,
    activated: list[tuple[Alt, Trigger]],
    invalidation: Trigger | None,
) -> BiasStatus:
    """Contract-5 promotion logic shared by the stateless evaluator and the
    stateful :class:`BiasStatusTracker` (which feeds it confirmed-fired tokens
    instead of instantaneous truths)."""
    directional = [
        (alt, trig) for alt, trig in activated if alt.bias not in _NON_DIRECTIONAL
    ]

    if directional:
        # Promote the highest-probability activated directional alternative.
        best_alt, best_trig = max(directional, key=lambda pair: pair[0].p)
        return BiasStatus("FLIPPED", best_alt.bias, _trigger_token(best_trig))

    if invalidation_fired:
        # Invalidation fired but nothing clean to flip to (or only a NEUTRAL
        # alt activated) → unresolved.
        return BiasStatus("INVALIDATED_AMBIGUOUS", None, _trigger_token(invalidation))

    return BiasStatus("HOLDS", None, None)


def _trigger_token(trigger: Trigger | None) -> str | None:
    """Reconstruct the canonical ``TYPE[:VALUE][@PRICE][#ROLE]`` token string."""
    if trigger is None:
        return None
    out = trigger.type
    if trigger.op is not None and trigger.threshold is not None:
        # SVI_PERSISTENCE:LT0.10 — render threshold without trailing zeros noise.
        thr = ("%g" % trigger.threshold)
        out += f":{trigger.op}{thr}"
    elif trigger.value is not None:
        out += f":{trigger.value}"
    if trigger.price is not None:
        thr = ("%g" % trigger.price)
        out += f"@{thr}"
    if trigger.role is not None:
        out += f"#{trigger.role}"
    return out


# ---------------------------------------------------------------------------
# Stateful bias tracking (edge-triggered confirmation)
# ---------------------------------------------------------------------------


@dataclass(slots=True)
class _TokenState:
    """Per-trigger confirmation ledger for :class:`BiasStatusTracker`.

    ``prev`` is the token's truth at the previous evaluation, ``streak`` the
    consecutive true evaluations since the last false→true edge, and ``fired``
    whether the token has confirmed-fired and is still consumed (it re-arms
    when the token next evaluates false).

    ``momentary`` marks a level-reaction terminal token (fires on-edge, streak
    requirement 1).
    """

    prev: bool
    streak: int = 0
    fired: bool = False
    momentary: bool = False


class BiasStatusTracker:
    """Edge-triggered, N-cycle-confirmed wrapper over the Contract-5 evaluators.

    The stateless :func:`evaluate_bias_status` re-declares FLIPPED on every
    cycle a level-based trigger stays true (e.g. ``PRICE_CLOSE:BELOW@4480``
    latches while price sits below the level), which churns the canonical-brief
    re-anchor loop in ranging markets. This tracker adds temporal semantics,
    keyed to the active directive:

    - **Prime-then-edge**: the first evaluation of a new directive baselines
      every token's instantaneous truth; a condition already true at directive
      birth never fires (the macro just saw that world — its directive already
      reflects it).
    - **Edge + confirmation**: a token fires only after a false→true
      transition that persists ``confirmation_cycles`` consecutive
      evaluations.
    - **Consumed until re-armed**: once fired, a token stays consumed while it
      remains true and re-arms when it evaluates false. While the same
      directive stays active the derived status keeps returning the confirmed
      non-HOLDS value — deliberately, so the main loop's debounced refresh
      retries until a generation succeeds.
    - **Reset on every successful generation**: the orchestrator calls
      :meth:`reset` after caching a new canonical, so the next evaluation
      re-primes and the born-true baseline ends the episode even when the
      regenerated directive text is byte-identical. A changed
      ``ParsedBrief.raw`` also re-primes as a backup path.

    Parse failures (``parsed`` None or malformed) return INVALIDATED_AMBIGUOUS
    immediately WITHOUT touching state — they are read errors, not market
    noise, and must not wipe in-flight confirmation streaks.
    """

    def __init__(self, confirmation_cycles: int = 3) -> None:
        self._confirmation_cycles = max(1, confirmation_cycles)
        self._primed_raw: str | None = None
        self._token_state: dict[str, _TokenState] = {}
        # SQUEEZE-archetype watch (Phase D) — lives OUTSIDE the per-directive
        # confirmation state above so reset-on-generation never clears it.
        self._squeeze_watch_dir: str | None = None  # "LONG"/"SHORT"/None
        self._squeeze_watch_armed_at: datetime | None = None
        self._squeeze_watch_source: str | None = None
        # Arm-EPISODE marker (P1 dedup): set on FIRST arm or a direction FLIP only —
        # NEVER refreshed by a same-direction re-state (armed_at stays the TTL clock).
        self._squeeze_watch_episode_at: datetime | None = None

    def reset(self) -> None:
        """Drop all per-directive confirmation state so the next evaluation
        re-primes.

        Called after every successful canonical-brief generation: a fresh map
        must start a fresh episode even when the regenerated directive text is
        byte-identical to the previous one (the ``raw`` identity check alone
        cannot distinguish "same directive, still stale" from "re-affirmed
        directive, new world").

        The SQUEEZE watch is deliberately NOT cleared here — it lives outside
        the per-directive confirmation state and an armed watch must survive a
        brief regeneration (Phase D).
        """
        self._primed_raw = None
        self._token_state = {}

    def evaluate(
        self,
        parsed: ParsedBrief | None,
        ctx: dict,
        now: datetime | None = None,
    ) -> BiasStatus:
        """Stateful Contract-5 evaluation of ``parsed`` against ``ctx``.

        ``now`` (UTC) drives the SQUEEZE watch TTL and is injectable for tests;
        it defaults to the wall clock.
        """
        now = now or datetime.now(timezone.utc)
        if parsed is None or parsed.malformed:
            # Read error, not market noise — never touch state, and do not
            # expose the watch (mirrors the existing malformed contract).
            return BiasStatus("INVALIDATED_AMBIGUOUS", None, "malformed_brief")

        if parsed.raw != self._primed_raw:
            self._prime(parsed, ctx)
            # A new directive is the only place the watch arms / re-arms / carries.
            self._ingest_squeeze_directive(parsed, now)
            return self._with_squeeze_exposure(BiasStatus("HOLDS", None, None), now)

        for token, trigger in self._tracked_triggers(parsed):
            fired_now = evaluate_trigger(trigger, ctx)
            state = self._token_state.get(token)
            if state is None:  # defensive — the token set is fixed per directive
                self._token_state[token] = _TokenState(
                    prev=fired_now, momentary=trigger.type in _MOMENTARY_TYPES
                )
                continue
            self._advance(token, state, fired_now)

        invalidation_fired = False
        if parsed.invalidation is not None:
            inv_token = _trigger_token(parsed.invalidation)
            inv_state = self._token_state.get(inv_token) if inv_token else None
            invalidation_fired = inv_state.fired if inv_state is not None else False

        activated: list[tuple[Alt, Trigger]] = []
        for alt in parsed.alternatives:
            if alt.activation is None:
                continue
            token = _trigger_token(alt.activation)
            state = self._token_state.get(token) if token else None
            if state is not None and state.fired:
                activated.append((alt, alt.activation))

        status = _derive_status(invalidation_fired, activated, parsed.invalidation)
        # A CONFIRMED flip OPPOSING the armed direction disarms the watch.
        self._disarm_on_opposing_flip(status)
        return self._with_squeeze_exposure(status, now)

    # ── Internals ────────────────────────────────────────────────────────────

    @staticmethod
    def _tracked_triggers(parsed: ParsedBrief) -> list[tuple[str, Trigger]]:
        """Unique (token, trigger) pairs: the invalidation + alt activations.

        Duplicate tokens (e.g. two alternatives sharing an activation) collapse
        to one entry so a single cycle advances each condition exactly once.
        """
        pairs: list[tuple[str, Trigger]] = []
        seen: set[str] = set()
        triggers = [parsed.invalidation] + [alt.activation for alt in parsed.alternatives]
        for trigger in triggers:
            if trigger is None:
                continue
            token = _trigger_token(trigger)
            if token is None or token in seen:
                continue
            seen.add(token)
            pairs.append((token, trigger))
        return pairs

    def _prime(self, parsed: ParsedBrief, ctx: dict) -> None:
        """Reset state for a new directive, baselining each token's truth."""
        self._primed_raw = parsed.raw
        self._token_state = {
            token: _TokenState(
                prev=evaluate_trigger(trigger, ctx),
                momentary=trigger.type in _MOMENTARY_TYPES,
            )
            for token, trigger in self._tracked_triggers(parsed)
        }
        logger.debug(
            "BiasStatusTracker: primed on new directive (%d tokens, confirm=%d)",
            len(self._token_state),
            self._confirmation_cycles,
        )

    def _advance(self, token: str, state: _TokenState, fired_now: bool) -> None:
        """Apply one cycle's edge / streak / re-arm transition to ``state``."""
        if not fired_now:
            state.prev = False
            state.streak = 0
            state.fired = False  # re-arm
            return
        if not state.prev:
            state.streak = 1  # false→true edge starts the count
        elif state.streak > 0 and not state.fired:
            state.streak += 1  # continuing an edge-started run
        # else: born-true latch (prev=True, streak=0) — true since directive
        # birth with no edge, so it never accumulates toward a fire.
        state.prev = True
        required = 1 if state.momentary else self._confirmation_cycles
        if not state.fired and state.streak >= required:
            state.fired = True
            logger.info(
                "BiasStatusTracker: fired %s after %d cycles", token, state.streak
            )
        elif not state.fired and state.streak > 0:
            logger.debug(
                "BiasStatusTracker: %s streak=%d/%d",
                token,
                state.streak,
                required,
            )

    # ── SQUEEZE watch (Phase D) ───────────────────────────────────────────────

    def _ingest_squeeze_directive(self, parsed: ParsedBrief, now: datetime) -> None:
        """Apply a new directive's ``squeeze_watch`` to the standing watch.

        Only called on the new-directive (prime) path:
        - ``LONG``/``SHORT`` arms or re-arms (refreshing ``armed_at``); flipping
          direction re-arms with the new direction (the opposite re-arm rule).
          ``episode_at`` moves ONLY on first-arm/flip, so a persistent watch
          re-stated across hourly briefs stays ONE episode.
        - ``NONE`` while armed carries the watch forward — keep it armed and do
          NOT refresh ``armed_at``. Explicit NONE never disarms by itself.
        """
        want = parsed.squeeze_watch
        if want in ("LONG", "SHORT"):
            prev_dir = self._squeeze_watch_dir
            if prev_dir is not None and prev_dir != want:
                reason = "flipped_direction"  # opposite re-arm disarms the old
            else:
                reason = "armed"  # first arm, or same-direction refresh re-arm
            if prev_dir is None or prev_dir != want:
                self._squeeze_watch_episode_at = now
            self._squeeze_watch_dir = want
            self._squeeze_watch_armed_at = now
            self._squeeze_watch_source = parsed.raw
            logger.info("SQUEEZE watch %s %s", reason, want)
        elif self._squeeze_watch_dir is not None:
            # Explicit NONE with an armed watch — carry forward, no refresh.
            logger.info("SQUEEZE watch carried %s", self._squeeze_watch_dir)

    def _disarm_on_opposing_flip(self, status: BiasStatus) -> None:
        """Disarm when a CONFIRMED flip's direction OPPOSES the armed watch."""
        if self._squeeze_watch_dir is None:
            return
        if status.status != "FLIPPED" or status.new_bias not in ("LONG", "SHORT"):
            return
        if status.new_bias != self._squeeze_watch_dir:
            logger.info(
                "SQUEEZE watch opposed_flip — disarm %s (flip %s)",
                self._squeeze_watch_dir,
                status.new_bias,
            )
            self._clear_squeeze_watch()

    def _with_squeeze_exposure(self, status: BiasStatus, now: datetime) -> BiasStatus:
        """Apply TTL expiry, then stamp the watch exposure onto ``status``.

        TTL is checked every evaluation cycle: an armed watch older than
        ``SQUEEZE_WATCH_TTL_MINUTES`` disarms here.
        """
        if self._squeeze_watch_dir is not None and self._squeeze_watch_armed_at is not None:
            age_minutes = (now - self._squeeze_watch_armed_at).total_seconds() / 60.0
            if age_minutes > SQUEEZE_WATCH_TTL_MINUTES:
                logger.info("SQUEEZE watch ttl_expired — disarm %s", self._squeeze_watch_dir)
                self._clear_squeeze_watch()

        if self._squeeze_watch_dir is None or self._squeeze_watch_armed_at is None:
            return status
        armed_minutes = int((now - self._squeeze_watch_armed_at).total_seconds() // 60)
        status.squeeze_watch = self._squeeze_watch_dir
        status.squeeze_watch_armed_minutes = max(0, armed_minutes)
        return status

    def _clear_squeeze_watch(self) -> None:
        self._squeeze_watch_dir = None
        self._squeeze_watch_armed_at = None
        self._squeeze_watch_source = None
        self._squeeze_watch_episode_at = None

    # ── DirectionalWatch projection (read-only; P1/P2 consumers) ──────────────

    def current_directional_watch(
        self, now: datetime | None = None
    ) -> DirectionalWatch | None:
        """Project the standing SQUEEZE watch as a generic :class:`DirectionalWatch`.

        Returns ``None`` when no watch is armed or the armed watch has aged past
        ``SQUEEZE_WATCH_TTL_MINUTES``, mirroring the TTL math in
        ``orchestrator._current_squeeze_watch`` exactly (strict greater-than, so a
        watch sitting at exactly the TTL is still live). ``now`` (UTC) is
        injectable for tests and defaults to the wall clock.

        Read-only: this never mutates watch state — the TTL disarm itself still
        happens inside :meth:`evaluate` (``_with_squeeze_exposure``) on the next
        cycle. It exists so P1/P2 read one primitive instead of the private
        ``_squeeze_watch_*`` fields (whose names stay frozen for that reason).
        """
        now = now or datetime.now(timezone.utc)
        direction = self._squeeze_watch_dir
        armed_at = self._squeeze_watch_armed_at
        if direction is None or armed_at is None:
            return None
        age_minutes = (now - armed_at).total_seconds() / 60.0
        if age_minutes > SQUEEZE_WATCH_TTL_MINUTES:
            return None
        return DirectionalWatch(
            direction=direction,
            source_trigger=self._squeeze_watch_source or "",
            armed_at=armed_at,
            episode_at=self._squeeze_watch_episode_at or armed_at,
            ttl=SQUEEZE_WATCH_TTL_MINUTES,
        )
