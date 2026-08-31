"""SessionProfile — the deployment-selected product + delivery config (WP3).

A ``SessionProfile`` is the OUTERMOST configuration tier: it names the product
(→ :class:`~booksmart.products.base.ProductSpec`), the analysis template file,
the runtime ``mode`` (``live`` / ``observe``), the Telegram delivery map, and the
per-product ``features`` flags. It is loaded from ``config/profiles/<id>.yaml``
selected by the ``BOOKSMART_PROFILE`` env var, which is REQUIRED (Δ4 — there is
no implicit-GC boot path).

v1 enforces exactly ONE instance per process: the shared spine (plan A.5) runs
one BookSmart process per product on top of one bridge / NATS / DB, so a profile
file carries a single instance.

The GC parity profile (``gc.yaml``) lists all 15 delivery threads with today's
real ids and ``mode: live`` (inert while prod is dark), so booting from it is
byte-equivalent to today's env-driven deployment.

Delivery is a WHITELIST (plan decision 13): a category absent from
``delivery.threads`` is suppressed at the bot send choke point. Explicit
``TELEGRAM_*_THREAD_ID`` env vars override ONLY categories already present in the
whitelist (env can never resurrect a suppressed category) — see
:func:`resolve_delivery_threads`.

The GAP-1 loader guard rejects a ``mode: live`` instance whose ``delivery.chat_id``
is unset / empty / ``"0"`` / ``0`` (a live profile must target a real supergroup);
zero-valued THREAD ids stay legal (GC parity has ``hedging_0dte: 0`` and
``signals_staging: 0``).
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

# Repo root — resolved like ``templates.TEMPLATES_DIR`` (this module lives at
# src/booksmart/products/profiles.py → 4 parents = repo root).
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
PROFILES_DIR = PROJECT_ROOT / "config" / "profiles"

PROFILE_ENV_VAR = "BOOKSMART_PROFILE"

# The 16 canonical delivery categories (the GC parity threads, buysell dropped)
# and their ``TELEGRAM_*`` env override name(s). Name order = precedence
# (canonical first, then legacy alias), matching ``config.TelegramConfig``
# ``AliasChoices``.
_CATEGORY_ENV: dict[str, tuple[str, ...]] = {
    "liquidity": ("TELEGRAM_LIQUIDITY_THREAD_ID",),
    "key_levels": ("TELEGRAM_KEY_LEVELS_THREAD_ID",),
    "svi": ("TELEGRAM_SVI_THREAD_ID", "TELEGRAM_VPIN_THREAD_ID"),
    "signals": ("TELEGRAM_SIGNALS_THREAD_ID",),
    "delta": ("TELEGRAM_DELTA_THREAD_ID",),
    "liquidity_marker": (
        "TELEGRAM_LIQUIDITY_MARKER_THREAD_ID",
        "TELEGRAM_STACKPULL_THREAD_ID",
    ),
    "hedging": ("TELEGRAM_HEDGING_THREAD_ID",),
    "hedging_0dte": ("TELEGRAM_HEDGING_0DTE_THREAD_ID",),
    "signals_staging": ("TELEGRAM_SIGNALS_STAGING_THREAD_ID",),
    "large_trades": ("TELEGRAM_LARGE_TRADES_THREAD_ID",),
    "absorption": ("TELEGRAM_ABSORPTION_THREAD_ID",),
    "monitoring": ("TELEGRAM_MONITORING_THREAD_ID",),
    "monitoring_critical": ("TELEGRAM_MONITORING_CRITICAL_THREAD_ID",),
    "uoa": ("TELEGRAM_UOA_THREAD_ID",),
    "briefs": ("TELEGRAM_BRIEFS_THREAD_ID",),
    "news": ("TELEGRAM_NEWS_THREAD_ID",),
}

# Ordered tuple of the 16 delivery category names.
DELIVERY_CATEGORIES: tuple[str, ...] = tuple(_CATEGORY_ENV)

_NEWS_MODES = ("broadcast", "fetch", "off")
_EMISSION_MODES = ("legacy", "shadow", "enforce")
_CONSTRUCTION_MODES = ("legacy", "shadow", "enforce")
# Ordered rank: a construction mode may never be "ahead of" the emission mode
# (Plan 4 §1.3 cross-mode matrix — legacy+shadow/enforce and shadow+enforce are
# invalid configurations). legacy < shadow < enforce.
_MODE_RANK = {"legacy": 0, "shadow": 1, "enforce": 2}
_MODES = ("live", "observe")


class ProfileError(ValueError):
    """A profile file is malformed, ambiguous, or fails the live-delivery guard."""


# ── Schema ────────────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class DeliveryConfig:
    """Telegram delivery map for one instance.

    ``threads`` is the delivery WHITELIST (category name → ``message_thread_id``);
    a category absent from it is suppressed at the bot send choke point.
    ``tag_messages`` / ``monitoring_chat_id`` are parsed for forward-compat with
    the slim deploy-time topology (plan A.6) and consumed there.
    """

    chat_id: str
    threads: dict[str, int]
    tag_messages: bool = False
    monitoring_chat_id: str | None = None


@dataclass(frozen=True)
class FeaturesConfig:
    """Per-product feature flags.

    ``news`` is an enum (``broadcast`` | ``fetch`` | ``off``); ``uoa`` and
    ``cross_context`` are parsed for forward-compat and consumed by WP7b / WP7d.
    """

    options: bool = False
    news: str = "off"
    uoa: bool = False
    cross_context: tuple[str, ...] | None = None
    # Plan 1 emission decision: legacy (off) | shadow (compute+persist, no
    # behavior change) | enforce (code-owned tier + GATED block). Default shadow
    # so a relaunch begins accumulating decision telemetry; the operator flips a
    # profile to enforce at deploy time (no code path ships enforcing).
    emission_decision: str = "shadow"
    # Plan 4 archetype construction: legacy (off, H5–H11/P3–P4 inert) | shadow
    # (rows + counterfactual recorded, non-blocking) | enforce (folded into the
    # ONE emission decision). Default legacy — GC alone is flipped to shadow at
    # deploy time. Cross-mode: construction may never outrank emission_decision;
    # enforce is startup-rejected until the operator checkpoint (Commit 4).
    archetype_construction: str = "legacy"


@dataclass(frozen=True)
class InstanceConfig:
    instance_id: str
    product: str
    template: str
    mode: str
    delivery: DeliveryConfig
    features: FeaturesConfig


@dataclass(frozen=True)
class SessionProfile:
    meta: dict[str, Any]
    instances: tuple[InstanceConfig, ...]

    @property
    def instance(self) -> InstanceConfig:
        """The single instance (v1 enforces exactly one per process)."""
        return self.instances[0]


# ── Parse helpers ─────────────────────────────────────────────────────────────


def _require_mapping(data: Any, ctx: str) -> dict:
    if not isinstance(data, dict):
        raise ProfileError(f"{ctx} must be a mapping, got {type(data).__name__}")
    return data


def _reject_unknown(data: dict, allowed: set[str], ctx: str) -> None:
    unknown = sorted(set(data) - allowed)
    if unknown:
        raise ProfileError(f"unknown key(s) {unknown} in {ctx}; allowed keys are {sorted(allowed)}")


def _parse_features(data: Any) -> FeaturesConfig:
    if data is None:
        return FeaturesConfig()
    data = _require_mapping(data, "features")
    _reject_unknown(
        data,
        {"options", "news", "uoa", "cross_context", "emission_decision", "archetype_construction"},
        "features",
    )

    news = data.get("news", "off")
    if isinstance(news, bool):
        raise ProfileError(
            "features.news must be one of broadcast|fetch|off; got a YAML boolean "
            "(a bare off/on/no/yes parses to a boolean in YAML — quote it, "
            'e.g. news: "off").'
        )
    if news not in _NEWS_MODES:
        raise ProfileError(f"features.news must be one of {list(_NEWS_MODES)}; got {news!r}")

    options = data.get("options", False)
    uoa = data.get("uoa", False)
    for name, val in (("options", options), ("uoa", uoa)):
        if not isinstance(val, bool):
            raise ProfileError(f"features.{name} must be a boolean; got {val!r}")

    cross_context = data.get("cross_context")
    if cross_context is not None:
        if not isinstance(cross_context, list) or not all(
            isinstance(x, str) for x in cross_context
        ):
            raise ProfileError(
                f"features.cross_context must be a list of product ids; got {cross_context!r}"
            )
        cross_context = tuple(cross_context)

    emission_decision = data.get("emission_decision", "shadow")
    if emission_decision not in _EMISSION_MODES:
        raise ProfileError(
            f"features.emission_decision must be one of {list(_EMISSION_MODES)}; "
            f"got {emission_decision!r}"
        )

    archetype_construction = data.get("archetype_construction", "legacy")
    if archetype_construction not in _CONSTRUCTION_MODES:
        raise ProfileError(
            f"features.archetype_construction must be one of {list(_CONSTRUCTION_MODES)}; "
            f"got {archetype_construction!r}"
        )
    # Temporary pre-checkpoint guard (Commits 2/3, §1.3): enforce is never runnable
    # until the operator soak checkpoint approves it (Commit 4 removes this line).
    if archetype_construction == "enforce":
        raise ProfileError(
            "Plan4 enforce unavailable before operator checkpoint "
            "(features.archetype_construction=enforce is rejected until the §3.5 "
            "checkpoint; use legacy or shadow)"
        )
    # Cross-mode matrix (§1.3): construction may never outrank emission_decision.
    if _MODE_RANK[archetype_construction] > _MODE_RANK[emission_decision]:
        raise ProfileError(
            f"invalid features configuration: archetype_construction="
            f"{archetype_construction!r} requires emission_decision to be at least "
            f"{archetype_construction!r} (got emission_decision={emission_decision!r})"
        )

    return FeaturesConfig(
        options=options,
        news=news,
        uoa=uoa,
        cross_context=cross_context,
        emission_decision=emission_decision,
        archetype_construction=archetype_construction,
    )


def _parse_threads(data: Any) -> dict[str, int]:
    if data is None:
        return {}
    data = _require_mapping(data, "delivery.threads")
    unknown = sorted(set(data) - set(DELIVERY_CATEGORIES))
    if unknown:
        raise ProfileError(
            f"unknown delivery thread categor(y/ies) {unknown}; allowed categories are "
            f"{list(DELIVERY_CATEGORIES)}"
        )
    threads: dict[str, int] = {}
    for name, val in data.items():
        # ``bool`` is an ``int`` subclass — reject it explicitly so a stray
        # ``signals: true`` is a hard error rather than a thread id of 1.
        if isinstance(val, bool) or not isinstance(val, int):
            raise ProfileError(
                f"delivery.threads.{name} must be an integer thread id; got {val!r}"
            )
        threads[name] = val
    return threads


def _parse_delivery(data: Any) -> DeliveryConfig:
    if data is None:
        raise ProfileError("instance is missing a 'delivery' block")
    data = _require_mapping(data, "delivery")
    _reject_unknown(
        data, {"chat_id", "threads", "tag_messages", "monitoring_chat_id"}, "delivery"
    )
    chat_id = "" if data.get("chat_id") is None else str(data["chat_id"])
    threads = _parse_threads(data.get("threads"))
    tag_messages = data.get("tag_messages", False)
    if not isinstance(tag_messages, bool):
        raise ProfileError(f"delivery.tag_messages must be a boolean; got {tag_messages!r}")
    mon = data.get("monitoring_chat_id")
    monitoring_chat_id = None if mon is None else str(mon)
    return DeliveryConfig(
        chat_id=chat_id,
        threads=threads,
        tag_messages=tag_messages,
        monitoring_chat_id=monitoring_chat_id,
    )


def _parse_instance(data: Any) -> InstanceConfig:
    data = _require_mapping(data, "instance")
    _reject_unknown(
        data,
        {"instance_id", "product", "template", "mode", "delivery", "features"},
        "instance",
    )
    for req in ("instance_id", "product", "template", "mode"):
        if data.get(req) in (None, ""):
            raise ProfileError(f"instance is missing required key {req!r}")
    mode = data["mode"]
    if mode not in _MODES:
        raise ProfileError(f"instance.mode must be one of {list(_MODES)}; got {mode!r}")

    delivery = _parse_delivery(data.get("delivery"))
    features = _parse_features(data.get("features"))
    instance = InstanceConfig(
        instance_id=str(data["instance_id"]),
        product=str(data["product"]),
        template=str(data["template"]),
        mode=mode,
        delivery=delivery,
        features=features,
    )

    # GAP-1 loader guard: a live instance must target a real chat. ``chat_id`` is
    # normalized to str, so ``""`` covers unset/empty and ``"0"`` covers both the
    # YAML int ``0`` and the string ``"0"``. Zero-valued THREAD ids stay LEGAL
    # (GC parity has hedging_0dte: 0, signals_staging: 0).
    if mode == "live" and delivery.chat_id in ("", "0"):
        raise ProfileError(
            f"instance {instance.instance_id!r} has mode: live but delivery.chat_id is "
            f"{delivery.chat_id!r} (unset/empty/0) — a live profile MUST target a real "
            f"supergroup chat_id. Use mode: observe for a draft/placeholder profile."
        )
    return instance


# ── Loaders ───────────────────────────────────────────────────────────────────


def load_profile(path: str | Path) -> SessionProfile:
    """Parse a profile YAML file into a typed :class:`SessionProfile`.

    Raises :class:`ProfileError` on a malformed file, an unknown key, an invalid
    enum, a non-single instance list (v1), or a failed live-delivery guard (GAP-1).
    """
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ProfileError(
            f"profile {path} must be a top-level mapping, got {type(raw).__name__}"
        )
    _reject_unknown(raw, {"meta", "instances"}, f"profile {path}")

    instances_raw = raw.get("instances")
    if not isinstance(instances_raw, list) or not instances_raw:
        raise ProfileError(f"profile {path} must define a non-empty 'instances' list")
    if len(instances_raw) != 1:
        raise ProfileError(
            f"profile {path} defines {len(instances_raw)} instances; v1 supports exactly "
            f"one instance per process (the shared spine runs one process per product)"
        )

    meta = raw.get("meta") or {}
    if not isinstance(meta, dict):
        raise ProfileError(f"profile {path} 'meta' must be a mapping")

    return SessionProfile(meta=meta, instances=(_parse_instance(instances_raw[0]),))


def resolve_path(p: str | Path) -> Path:
    """Resolve a profile/template path relative to the repo root (if not absolute)."""
    path = Path(p)
    return path if path.is_absolute() else PROJECT_ROOT / path


def load_profile_from_env() -> SessionProfile:
    """Load the profile named by ``BOOKSMART_PROFILE`` (REQUIRED — Δ4).

    Unset/empty raises a loud :class:`ProfileError` naming the env var and the
    profiles directory — there is no implicit-GC boot path.
    """
    raw = os.getenv(PROFILE_ENV_VAR, "").strip()
    if not raw:
        raise ProfileError(
            f"{PROFILE_ENV_VAR} is not set. BookSmart requires an explicit session profile "
            f"(there is no implicit-GC boot path). Set {PROFILE_ENV_VAR} to a profile file, "
            f"e.g. {PROFILE_ENV_VAR}=config/profiles/gc.yaml "
            f"(profiles live in {PROFILES_DIR})."
        )
    return load_profile(resolve_path(raw))


def resolve_delivery_threads(delivery: DeliveryConfig) -> dict[str, int | None]:
    """Resolve every delivery category to a thread id, or ``None`` (suppressed).

    A category present in the whitelist takes the profile id unless an explicit
    ``TELEGRAM_*_THREAD_ID`` env var overrides it (env wins, whitelist-scoped:
    env can never resurrect a category the profile omitted). A category absent
    from the whitelist resolves to ``None`` → suppressed at the send choke point.
    """
    resolved: dict[str, int | None] = {}
    for category in DELIVERY_CATEGORIES:
        if category not in delivery.threads:
            resolved[category] = None
            continue
        value: int = delivery.threads[category]
        for env_name in _CATEGORY_ENV[category]:
            env_val = os.getenv(env_name)
            if env_val is not None and env_val.strip() != "":
                try:
                    value = int(env_val)
                except ValueError:
                    raise ProfileError(
                        f"{env_name}={env_val!r} is not an integer thread id"
                    ) from None
                break
        resolved[category] = value
    return resolved
