"""Specialist registry — the canonical 7-key roster + tracked-prompt loader.

Phase 0 scope: the roster (``SPECIALISTS``), the emitted-contract-label resolver
(``specialist_label``), and ``load_specialist_prompt`` (delegates to the existing
``PromptBuilder._load_skill`` so prompts load from the Docker-visible
``skills/specialists/<key>.md``, never from the gitignored ``docs/``).

Absorption is NOT a standalone key — it ships inside the liquidity contract as its
decisive sub-stream, so the roster is 7 keys and every key emits a UNIQUE
``SPECIALIST:`` label.

Phase 2 extends this module with the cross-input specification
(``CROSS_INPUT_SPEC`` / ``CrossInputSpec`` — each spec's §2(b) table ∩ the
allowed cells of ``_cross_indicator_matrix.md``), the per-key OWN-input map
(``OWN_INPUT``), and the matrix machine-check (``assert_matrix_consistency``)
that makes the matrix a code-owned contract.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

from booksmart.ai.prompt_builder import PromptBuilder

# The 7 specialist keys. absorption is merged into liquidity (no standalone key);
# the flow trio (svi / cumulative_delta / buysell_program) collapses to ONE vote
# downstream in fusion, but each is still its own specialist here.
SPECIALISTS: tuple[str, ...] = (
    "svi",
    "cumulative_delta",
    "buysell_program",
    "liquidity",
    "volume_profile",
    "large_trades",
    "options",
)

# The literal ``SPECIALIST:`` contract label each key emits. liquidity's prompt
# (carrying the absorption sub-stream) emits ``SPECIALIST: liquidity``; the label
# equals the key for all 7, so no two keys collide.
_SPECIALIST_LABELS: dict[str, str] = {key: key for key in SPECIALISTS}

# Module-level loader instance (PromptBuilder is stdlib-only + caches internally).
_PROMPTS = PromptBuilder()


def specialist_label(key: str) -> str:
    """The ``SPECIALIST:`` contract label this key emits."""
    if key not in _SPECIALIST_LABELS:
        raise KeyError(f"unknown specialist key: {key!r}")
    return _SPECIALIST_LABELS[key]


@lru_cache(maxsize=None)
def load_specialist_prompt(key: str) -> str:
    """Return the tracked runtime system prompt for ``key``.

    Delegates to the existing ``_load_skill`` mechanism, which reads
    ``skills/specialists/<key>.md`` under ``SKILLS_DIR`` (Docker-copied). Raises
    on an unknown key or an empty/missing file (an empty prompt must never ship).
    """
    if key not in SPECIALISTS:
        raise KeyError(f"unknown specialist key: {key!r}")
    text = _PROMPTS._load_skill(f"specialists/{key}")
    if not text or not text.strip():
        raise FileNotFoundError(
            f"specialist prompt for {key!r} is empty or missing under skills/specialists/"
        )
    return text


# ── Cross-input specification (Phase 2.1) ────────────────────────────────────
# CROSS_INPUT_SPEC is the machine-checked, code-owned transcription of each
# spec's §2(b) cross-indicator table, INTERSECTED with the allowed cells of
# docs/specialists/_cross_indicator_matrix.md. It lists ONLY allowed sources —
# the matrix's ✓ (consumed) and (c) (collinearity-guard) cells. The (g) GAP cells
# (target-only, not active today: Absorption←SVI/DLT/VP, Liquidity←OPT) are
# DELIBERATELY omitted — the specs say degrade to own-fields there.
#
# The assembler (Phase 2) iterates this list, resolves each adapter to a
# CrossInput, and renders it under its ``verb`` (or injects <missing_cross_input>
# when absent). The matrix machine-check (assert_matrix_consistency) asserts the
# spec never admits an excluded collinear sibling.

# Allowed verbs (transcribed/normalised from the spec tables). The spec tables use
# many surface verbs (contextualize/time/locate/normalize → CONTEXTUALIZE;
# corroborate/contradict/disambiguate/validate/verify/confirm → CORROBORATE);
# collinearity-guard inputs use COLLINEARITY-GUARD.
_VERBS = frozenset({"CONTEXTUALIZE", "CORROBORATE", "COLLINEARITY-GUARD"})
_GUARDS = frozenset({None, "COLLINEARITY"})


@dataclass(frozen=True)
class CrossInputSpec:
    """One earned cross-indicator input for a consuming specialist.

    ``adapter`` names the typed adapter (in ``adapters.py``) that resolves this
    input to a ``CrossInput``; ``source`` is the matrix column (the source suite,
    one of the matrix legend codes) the input draws from; ``label`` is the human
    name rendered into the assembled prompt; ``verb`` is the normalised use-verb
    (CONTEXTUALIZE / CORROBORATE / COLLINEARITY-GUARD); ``guard`` is COLLINEARITY
    for a collinear-flow-sibling guard input, else None.
    """

    adapter: str
    source: str  # matrix column code: SVI/DLT/PRG/LIQ/ABS/OPT/LGT/VP/BAR
    label: str
    verb: str
    guard: str | None = None
    # Optional adapter facet selector. The only facet today is SVIRegimeAdapter's
    # "divergence" facet, which exposes ONLY SVI's orthogonal transforms
    # (pressure_price_divergence / ABSORBING / lead_corr_k) and WITHHOLDS the
    # directional flow_regime — used by buysell_program so the collinearity rule is
    # honoured (the directional field is never handed to a flow sibling).
    facet: str | None = None

    def __post_init__(self) -> None:
        if self.verb not in _VERBS:
            raise ValueError(f"bad verb {self.verb!r} for {self.label!r}")
        if self.guard not in _GUARDS:
            raise ValueError(f"bad guard {self.guard!r} for {self.label!r}")
        if self.verb == "COLLINEARITY-GUARD" and self.guard != "COLLINEARITY":
            raise ValueError(
                f"COLLINEARITY-GUARD verb must carry guard=COLLINEARITY ({self.label!r})"
            )


# Per-key cross-input list, transcribed from each spec's §2(b) ∩ the matrix's
# allowed cells. Order follows each spec's own numbering.
CROSS_INPUT_SPEC: dict[str, tuple[CrossInputSpec, ...]] = {
    # SVI (Dim 1) — matrix row: ✓DLT(reward lane) ✓LIQ ✓ABS ✓LGT.
    # Excludes PRG (the trio-collapse guard); excludes VP, OPT.
    "svi": (
        CrossInputSpec("LiquidityLevelAdapter", "LIQ",
                       "key-levels / liquidity location", "CONTEXTUALIZE"),
        CrossInputSpec("AbsorptionAtLevelAdapter", "ABS",
                       "absorption-at-levels HELD/BROKEN", "CORROBORATE"),
        CrossInputSpec("FlowRewardAdapter", "DLT",
                       "cumulative delta — reward lane ONLY", "CORROBORATE"),
        # NARROWED (review): the adapter delivers the latest threshold-cleared large
        # print on the tape (size/side, + follow-through when joined) — NOT an
        # aggregate "one-sidedness" flag, which no large_trades field computes and the
        # adapter never produced. Labelled to what is actually delivered (no aggregate
        # over-promise); the prompt judges one-sidedness from the raw print + its own
        # tape read.
        CrossInputSpec("LargePrintAtLevelAdapter", "LGT",
                       "latest large print on the tape (size/side)", "CONTEXTUALIZE"),
    ),
    # Cumulative Delta (Dim 1) — ✓(c)SVI ✓(c)PRG ✓ABS ✓VP ✓BAR.
    # The SVI and PRG inputs are COLLINEARITY guards (no direction agreement).
    "cumulative_delta": (
        CrossInputSpec("FlowRewardAdapter", "BAR",
                       "bar returns (axis-R substrate)", "CONTEXTUALIZE"),
        CrossInputSpec("AbsorptionAtLevelAdapter", "ABS",
                       "absorption-at-levels level_outcome", "CORROBORATE"),
        CrossInputSpec("VolumeProfileLevelAdapter", "VP",
                       "volume-profile developing POC/VA", "CONTEXTUALIZE"),
        CrossInputSpec("SVIRegimeAdapter", "SVI",
                       "SVI flow_regime", "COLLINEARITY-GUARD", guard="COLLINEARITY"),
        CrossInputSpec("ProgramRegimeAdapter", "PRG",
                       "buy/sell program_regime", "COLLINEARITY-GUARD", guard="COLLINEARITY"),
    ),
    # Buy/Sell Program (Dim 1) — ✓SVI ✓DLT ✓LIQ ✓ABS ✓OPT.
    # SVI is admitted only via its ORTHOGONAL transforms (divergence/lead), never
    # direction — so it is enrichment, NOT a collinearity-guard cell here.
    "buysell_program": (
        CrossInputSpec("FlowRewardAdapter", "DLT",
                       "cumulative delta reward_check", "CORROBORATE"),
        # SVI is admitted ONLY via its orthogonal transforms (divergence/ABSORBING +
        # lead_corr_k durability) — NEVER its directional flow_regime, which is the
        # collinear flow direction the trio-collapse rule withholds from a sibling.
        # facet="divergence" makes SVIRegimeAdapter OMIT flow_regime so the
        # directional field is never rendered into the buysell_program prompt.
        CrossInputSpec("SVIRegimeAdapter", "SVI",
                       "SVI divergence/ABSORBING + lead_corr_k durability", "CORROBORATE",
                       facet="divergence"),
        CrossInputSpec("AbsorptionAtLevelAdapter", "ABS",
                       "absorption-at-levels level_outcome + role", "CORROBORATE"),
        # LiquidityLevelAdapter renders nearest-level + role in ONE block; the two
        # LIQ/LIQ entries resolved the same adapter to the same body — collapsed.
        CrossInputSpec("LiquidityLevelAdapter", "LIQ",
                       "liquidity nearest level + heatmap regime/depth", "CONTEXTUALIZE"),
        CrossInputSpec("HedgingRegimeAdapter", "OPT",
                       "options hedging regime + nearest wall", "CONTEXTUALIZE"),
    ),
    # Liquidity (Dim 2, owns absorption sub-stream) — ✓DLT ✓ABS.
    # SVI deliberately EXCLUDED (trio-collapse guard); VP fused intra-suite (·intra);
    # PRG excluded; OPT is a (g) GAP — all omitted here.
    "liquidity": (
        CrossInputSpec("FlowRewardAdapter", "DLT",
                       "cumulative delta signed-vol + reward_check", "CORROBORATE"),
        CrossInputSpec("AbsorptionAtLevelAdapter", "ABS",
                       "absorption detector flow_absorption HELD/BROKEN", "CORROBORATE"),
    ),
    # Volume Profile (Dim 6) — ✓DLT(flow-quality) ✓LIQ(price last-resort) ✓ABS ✓OPT
    # ✓LGT ✓BAR(price chain). SVI is NOT a second flow leg (lead facet rides in via
    # the single Delta-fronted input #2); PRG excluded.
    "volume_profile": (
        CrossInputSpec("PriceChainAdapter", "BAR",
                       "price chain (Delta→LargeTrades→Liquidity)", "CONTEXTUALIZE"),
        CrossInputSpec("FlowRewardAdapter", "DLT",
                       "cumulative delta flow-quality (reward_check + signed-vol)",
                       "CONTEXTUALIZE"),
        CrossInputSpec("AbsorptionAtLevelAdapter", "ABS",
                       "absorption-at-levels at the VP level", "CORROBORATE"),
        CrossInputSpec("HedgingRegimeAdapter", "OPT",
                       "options hedging regime + walls", "CONTEXTUALIZE"),
        CrossInputSpec("LargePrintAtLevelAdapter", "LGT",
                       "large print at/just beyond a VP level", "CORROBORATE"),
    ),
    # Large Trades (Dim 5) — ✓LIQ ✓ABS ✓SVI ✓DLT(tape baseline).
    # PRG / OPT / VP excluded.
    "large_trades": (
        CrossInputSpec("LiquidityLevelAdapter", "LIQ",
                       "liquidity heatmap key levels/targets", "CONTEXTUALIZE"),
        CrossInputSpec("AbsorptionAtLevelAdapter", "ABS",
                       "absorption-at-levels HELD vs BROKEN", "CORROBORATE"),
        CrossInputSpec("SVIRegimeAdapter", "SVI",
                       "SVI flow_regime + GATE-4b degradation", "CORROBORATE"),
        CrossInputSpec("FlowRewardAdapter", "DLT",
                       "cumulative delta reward_check + signed-vol (tape baseline)",
                       "CONTEXTUALIZE"),
    ),
    # Options (Dim 4) — net consumer: ✓SVI ✓DLT ✓PRG ✓LIQ ✓ABS ✓LGT ✓VP.
    # The flow trio is taken as THREE DISTINCT questions (initiation/early-late/
    # still-leading), never an agreement tally.
    "options": (
        CrossInputSpec("ProgramRegimeAdapter", "PRG",
                       "buy/sell program regime (initiation gate)", "CORROBORATE"),
        CrossInputSpec("FlowRewardAdapter", "DLT",
                       "cumulative delta returns vs delta (early/late)", "CONTEXTUALIZE"),
        CrossInputSpec("SVIRegimeAdapter", "SVI",
                       "SVI flow_regime + lead_corr_k", "CORROBORATE"),
        CrossInputSpec("AbsorptionAtLevelAdapter", "ABS",
                       "absorption-at-levels AT wall strike", "CORROBORATE"),
        CrossInputSpec("WallCoincidenceAdapter", "LIQ",
                       "liquidity sweep/resting confirmation at wall", "CORROBORATE"),
        CrossInputSpec("WallCoincidenceAdapter", "VP",
                       "VP value-node coincidence at wall (confidence-only)",
                       "CONTEXTUALIZE"),
        # NOTE: large_trades carries AGGRESSIVE prints (recent_alerts), not a resting
        # block — the resting-block-at-wall read belongs to the liquidity/heatmap
        # sweep/resting input (WallCoincidenceAdapter, LIQ). This input is the
        # aggressive large print AT the wall + its follow-through, honestly labelled.
        CrossInputSpec("LargePrintAtLevelAdapter", "LGT",
                       "large aggressive print at a wall (+ follow-through)",
                       "CORROBORATE"),
    ),
}


# Each key's OWN-input GATE source — the SINGLE ctx field/adapter whose presence
# decides whether the key calls at all. Missing this ⇒ a deterministic no-call
# DEFER (Phase 2 degrade rule, used by adapters._own_input_present). Each key's
# gate is a static ``ctx`` key.
#
# NOTE: OWN_INPUT is the GATE only — for several keys the FULL owned suite spans
# MORE than this one field (see OWN_PAYLOAD_KEYS). The no-call gating keys off this
# single field; the rendered evolution block + cache digest key off the full set.
OWN_INPUT: dict[str, str] = {
    "svi": "svi",
    "cumulative_delta": "delta",
    "buysell_program": "program",
    "liquidity": "heatmap_key_levels",
    "volume_profile": "volume_profile",
    "large_trades": "large_trades",
    "options": "hedging_pressure",
}


# The FULL set of own-suite ctx keys each specialist owns for rendering and the
# on-change cache digest. OWN_INPUT above stays the single no-call GATE key; this
# map is the ordered render+digest set. The gate key must always be present in the
# payload tuple, enforced by assert_matrix_consistency below.
#
# For consolidated suites the tuple is just (OWN_INPUT[key],). It widens only for
# liquidity and options, whose shipped data spans multiple ctx keys.
#
# IMPORTANT (cache-digest invariant): no key's own-payload may include ANOTHER
# specialist's OWN_INPUT gate field — that would make a sibling's own-state change
# also invalidate this key's cache. The expanded liquidity/options fields below are
# all suite-internal (heatmap_*/cob_blocks/level_reaction/absorption*/options*) and
# none is an OWN_INPUT value, so the per-key digests stay disjoint on those gates.
OWN_PAYLOAD_KEYS: dict[str, tuple[str, ...]] = {
    "svi": ("svi",),
    "cumulative_delta": ("delta",),
    "buysell_program": ("program",),
    "liquidity": (
        "heatmap_key_levels",
        "heatmap_targets",
        "heatmap_targets_ranked",
        "heatmap_dynamics",
        "heatmap_removed_levels",
        "cob_blocks",
        "level_reaction",
        "absorption_sweeps",
        "absorption_at_levels",
    ),
    "volume_profile": ("volume_profile",),
    "large_trades": ("large_trades",),
    "options": ("hedging_pressure", "options", "options_0dte"),
}


# ── Matrix machine-check (Phase 2.3) ─────────────────────────────────────────
# The allowed (✓ / (c)) source columns per consuming row, transcribed from
# docs/specialists/_cross_indicator_matrix.md. (g) GAP cells and · (not consumed)
# cells are NOT listed — CROSS_INPUT_SPEC must draw ONLY from these allowed sets.
# BAR (price/returns substrate) and "via DLT" routings are treated as DLT/BAR
# sources here; a row that admits BAR-via-DLT lists DLT and/or BAR.
_MATRIX_ALLOWED_SOURCES: dict[str, frozenset[str]] = {
    # SVI: ✓DLT(reward) ✓LIQ ✓ABS ✓LGT  (·PRG excluded — trio guard)
    "svi": frozenset({"DLT", "LIQ", "ABS", "LGT"}),
    # Cumulative Delta: ✓(c)SVI ✓(c)PRG ✓ABS ✓VP ✓BAR
    "cumulative_delta": frozenset({"SVI", "PRG", "ABS", "VP", "BAR"}),
    # Buy/Sell Program: ✓SVI ✓DLT ✓LIQ ✓ABS ✓OPT
    "buysell_program": frozenset({"SVI", "DLT", "LIQ", "ABS", "OPT"}),
    # Liquidity: ✓DLT ✓ABS ✓BAR(via DLT)  ((g)OPT, ·SVI/PRG, ·VP-intra excluded)
    "liquidity": frozenset({"DLT", "ABS", "BAR"}),
    # Volume Profile: ✓DLT ✓LIQ ✓ABS ✓OPT ✓LGT ✓BAR  (·SVI second-leg, ·PRG)
    "volume_profile": frozenset({"DLT", "LIQ", "ABS", "OPT", "LGT", "BAR"}),
    # Large Trades: ✓SVI ✓DLT ✓LIQ ✓ABS
    "large_trades": frozenset({"SVI", "DLT", "LIQ", "ABS"}),
    # Options: ✓SVI ✓DLT ✓PRG ✓LIQ ✓ABS ✓LGT ✓VP ✓BAR(via DLT)
    "options": frozenset({"SVI", "DLT", "PRG", "LIQ", "ABS", "LGT", "VP", "BAR"}),
}

# (g) GAP cells — spec-named but NOT active today; CROSS_INPUT_SPEC must NEVER wire
# these. Encoded so a regression that adds one is caught.
_MATRIX_GAP_CELLS: frozenset[tuple[str, str]] = frozenset(
    {
        ("liquidity", "OPT"),  # Liquidity←OPT (g)
        # Absorption row is merged into liquidity; its (g) SVI/DLT/VP cells are
        # not a standalone consumer row here, so nothing to wire.
    }
)


def assert_matrix_consistency() -> None:
    """Machine-check CROSS_INPUT_SPEC against the cross-indicator matrix.

    Raises ``AssertionError`` on any violation. Asserted invariants:
      * every CROSS_INPUT_SPEC source is an ALLOWED (✓/(c)) matrix cell for that
        consumer — never an excluded (·) or GAP ((g)) cell;
      * no consumer wires a declared (g) GAP cell;
      * SVI excludes program (PRG) (the trio-collapse guard);
      * cumulative_delta's SVI and PRG inputs carry guard=COLLINEARITY;
      * no two specs for the SAME key share the same (adapter, source) pair (such
        a pair resolves the same adapter to the same body — redundant tokens);
      * verbs/guards are well-formed (enforced by CrossInputSpec.__post_init__).
    """
    for key, specs in CROSS_INPUT_SPEC.items():
        assert key in SPECIALISTS, f"CROSS_INPUT_SPEC has unknown key {key!r}"
        allowed = _MATRIX_ALLOWED_SOURCES[key]
        seen_pairs: set[tuple[str, str]] = set()
        for spec in specs:
            assert spec.source in allowed, (
                f"{key}: source {spec.source!r} ({spec.label!r}) not an allowed "
                f"matrix cell {sorted(allowed)}"
            )
            assert (key, spec.source) not in _MATRIX_GAP_CELLS, (
                f"{key}: wired a GAP (g) cell {spec.source!r} ({spec.label!r})"
            )
            pair = (spec.adapter, spec.source)
            assert pair not in seen_pairs, (
                f"{key}: duplicate (adapter, source) {pair} — resolves the same "
                f"adapter to the same body (redundant tokens); collapse the specs"
            )
            seen_pairs.add(pair)

    # SVI excludes program (the trio-collapse guard).
    svi_sources = {s.source for s in CROSS_INPUT_SPEC["svi"]}
    assert "PRG" not in svi_sources, "SVI must exclude program (trio guard)"

    # cumulative_delta's SVI/PRG inputs are COLLINEARITY guards.
    for spec in CROSS_INPUT_SPEC["cumulative_delta"]:
        if spec.source in {"SVI", "PRG"}:
            assert spec.guard == "COLLINEARITY", (
                f"cumulative_delta {spec.source} input must carry guard=COLLINEARITY"
            )

    # buysell_program: its SVI input is admitted via the ORTHOGONAL facet only —
    # it must carry facet="divergence" so the directional flow_regime is withheld
    # (the collinearity rule the review flagged was being violated).
    for spec in CROSS_INPUT_SPEC["buysell_program"]:
        if spec.source == "SVI":
            assert spec.facet == "divergence", (
                "buysell_program SVI input must use facet='divergence' (no "
                "directional flow_regime handed to a flow sibling)"
            )

    assert set(OWN_PAYLOAD_KEYS) == set(SPECIALISTS), (
        "OWN_PAYLOAD_KEYS must cover exactly the SPECIALISTS roster"
    )
    for key, payload in OWN_PAYLOAD_KEYS.items():
        assert payload, f"{key}: OWN_PAYLOAD_KEYS is empty"
        assert OWN_INPUT[key] in payload, (
            f"{key}: OWN_INPUT gate key {OWN_INPUT[key]!r} must be in OWN_PAYLOAD_KEYS"
        )
