"""Package PC's exact edits, as (path, find, replace, count), grouped by commit.

Run from the worktree root: ``python tasks/candlestick-legs/pc/edits.py NAME``.
Every find is count-checked before any file is written; a mismatch raises and
writes nothing. The dry runs that verified these are logged in
tasks/candlestick-specialist-plan.md.
"""

CANDLES_ROW = (
    "    \"5. CANDLES: candles (the closed 30m candle's lean; the longer timeframes "
    "describe, they do not vote)\\n\"\n"
)

PC2 = [
    # dimension_ledger.py
    ("src/booksmart/ai/dimension_ledger.py",
     "The rows are the four dimensions ``fusion.fuse_panel`` actually tallies.",
     "The rows are the five dimensions ``fusion.fuse_panel`` actually tallies.", 1),
    ("src/booksmart/ai/dimension_ledger.py",
     '    "4. LARGE-PRINTS: large_trades\\n"\n)\n',
     '    "4. LARGE-PRINTS: large_trades\\n"\n' + CANDLES_ROW + ")\n", 1),
    ("src/booksmart/ai/dimension_ledger.py",
     "DIMENSION_COUNT = 4\n", "DIMENSION_COUNT = 5\n", 1),
    # fusion.py
    ("src/booksmart/ai/specialists/fusion.py",
     "collapses the 6 specialist findings into one",
     "collapses the 7 specialist findings into one", 1),
    ("src/booksmart/ai/specialists/fusion.py",
     "whose maximum is 4.", "whose maximum is 5.", 1),
    ("src/booksmart/ai/specialists/fusion.py",
     '    "large_trades": "LARGE-PRINTS",\n}\n',
     '    "large_trades": "LARGE-PRINTS",\n    "candles": "CANDLES",\n}\n', 1),
    ("src/booksmart/ai/specialists/fusion.py",
     "rendered VERBATIM into the panel. FOUR dimensions: the",
     "rendered VERBATIM into the panel. FIVE dimensions: the", 1),
    ("src/booksmart/ai/specialists/fusion.py",
     "the maximum is ``len(_DIM_OF_KEY) + 1`` = 4.",
     "the maximum is ``len(_DIM_OF_KEY) + 1`` = 5.", 1),
    # prompt_builder.py
    ("src/booksmart/ai/prompt_builder.py",
     "# Restate the four-dimension ledger when (and only when) a panel is present",
     "# Restate the five-dimension ledger when (and only when) a panel is present", 2),
    ("src/booksmart/ai/prompt_builder.py",
     '"There are FOUR votable dimensions: FLOW (already collapsed to ONE "',
     '"There are FIVE votable dimensions: FLOW (already collapsed to ONE "', 1),
    ("src/booksmart/ai/prompt_builder.py",
     '        "is ALREADY folded into the BOOK-LIQUIDITY vote), OPTIONS/GAMMA, and "\n'
     '        "LARGE-PRINTS. Volume Profile is NOT votable: read its value area as "\n'
     '        "context for those four rows, never as a vote of its own, and never let a "\n',
     '        "is ALREADY folded into the BOOK-LIQUIDITY vote), OPTIONS/GAMMA, "\n'
     '        "LARGE-PRINTS, and CANDLES. Volume Profile is NOT votable: read its value area as "\n'
     '        "context for those five rows, never as a vote of its own, and never let a "\n', 1),
    ("src/booksmart/ai/prompt_builder.py",
     "Append the four-dimension override", "Append the five-dimension override", 1),
    ("src/booksmart/ai/prompt_builder.py",
     "a peer of the four rows the", "a peer of the five rows the", 1),
]

for p in ("es", "gc", "nq"):
    PC2 += [
        (f"skills/{p}/market_macro.md",
         '1. **FOUR-DIMENSION COLLAPSE (do this first).** Map the data onto the four '
         'independent dimensions (see "Four Independent Dimensions" below)',
         '1. **FIVE-DIMENSION COLLAPSE (do this first).** Map the data onto the five '
         'independent dimensions (see "Five Independent Dimensions" below)', 1),
        (f"skills/{p}/market_macro.md",
         "## Four Independent Dimensions (CRB 0.1", "## Five Independent Dimensions (CRB 0.1", 1),
        (f"skills/{p}/market_macro.md",
         "the four dimensions and their collinearity rules are the source of truth either way.",
         "the five dimensions and their collinearity rules are the source of truth either way.", 1),
        (f"skills/{p}/market_macro.md",
         "4. **LARGE-PRINTS**: large_trades. The single print is independent size evidence; "
         "the follow-through re-derives from signed flow.\n",
         "4. **LARGE-PRINTS**: large_trades. The single print is independent size evidence; "
         "the follow-through re-derives from signed flow.\n"
         "5. **CANDLES**: candles. The closed 30m candle's lean. It describes how price moved, "
         "never pressure; pressure is FLOW's.\n", 1),
        (f"skills/{p}/market_macro.md",
         "is the MAP the four dimensions are read against, not a fifth dimension.",
         "is the MAP the five dimensions are read against, not a sixth dimension.", 1),
        (f"skills/{p}/market_macro.md",
         "≥3 of the 4 independent dims agree", "≥3 of the 5 independent dims agree", 1),
        (f"skills/{p}/market_macro.md",
         "dimensions_aligned: <int 0-4, independent", "dimensions_aligned: <int 0-5, independent", 1),
        (f"skills/{p}/market_macro.md",
         "mean the four INDEPENDENT DIMENSIONS above", "mean the five INDEPENDENT DIMENSIONS above", 1),
        (f"skills/{p}/trader_expert.md",
         "## The Four-Dimension Model (read before everything else)",
         "## The Five-Dimension Model (read before everything else)", 1),
        (f"skills/{p}/trader_expert.md",
         "Votes are counted over the four dimensions here, never over the framework headers.",
         "Votes are counted over the five dimensions here, never over the framework headers.", 1),
        (f"skills/{p}/trader_expert.md",
         "Confluence is scored over these four independent dimensions only:",
         "Confluence is scored over these five independent dimensions only:", 1),
        (f"skills/{p}/trader_expert.md",
         "| 4 | **LARGE-PRINTS** | large_trades (print **with** follow-through) | +1 / −1 / 0 |\n",
         "| 4 | **LARGE-PRINTS** | large_trades (print **with** follow-through) | +1 / −1 / 0 |\n"
         "| 5 | **CANDLES** | candles (closed 30m candle lean) | +1 / −1 / 0 |\n", 1),
        (f"skills/{p}/trader_expert.md",
         "We therefore have at most four dimensions, so N can never exceed 4.",
         "We therefore have at most five dimensions, so N can never exceed 5.", 1),
        (f"skills/{p}/trader_expert.md",
         "**N ≥ 3** of the 4 independent dimensions agree",
         "**N ≥ 3** of the 5 independent dimensions agree", 1),
        (f"skills/{p}/trader_expert.md",
         "  score the four INDEPENDENT\n", "  score the five INDEPENDENT\n", 1),
        (f"skills/{p}/trader_expert.md",
         "as defined in the Four-Dimension Model.", "as defined in the Five-Dimension Model.", 1),
        (f"skills/{p}/trader_expert.md",
         "(any one of the four dimensions)", "(any one of the five dimensions)", 1),
        (f"skills/{p}/trader_expert.md",
         "Four-Dimension Model before counting confluence:",
         "Five-Dimension Model before counting confluence:", 1),
        (f"skills/{p}/options_flow.md",
         "built from **four independent dimensions** (CRB 0.1)",
         "built from **five independent dimensions** (CRB 0.1)", 1),
    ]

_READS_EVERY_MARKET = (
    "BookSmart reads every market through FOUR dimensions: FLOW, BOOK-LIQUIDITY (which OWNS the\n"
    "absorption-at-level sub-stream — absorption is NOT a separate dimension), OPTIONS/GAMMA and\n"
    "LARGE-PRINTS. Volume Profile is the map those four are read against, never a fifth vote."
)
_READS_EVERY_MARKET_5 = (
    "BookSmart reads every market through FIVE dimensions: FLOW, BOOK-LIQUIDITY (which OWNS the\n"
    "absorption-at-level sub-stream — absorption is NOT a separate dimension), OPTIONS/GAMMA,\n"
    "LARGE-PRINTS and CANDLES. Volume Profile is the map those five are read against, never a "
    "sixth vote."
)

PC2 += [
    ("skills/specialists/cumulative_delta.md", _READS_EVERY_MARKET, _READS_EVERY_MARKET_5, 1),
    ("skills/specialists/cumulative_delta.md",
     "The brain fuses the four dimensions;", "The brain fuses the five dimensions;", 1),
    ("skills/specialists/large_trades.md", _READS_EVERY_MARKET, _READS_EVERY_MARKET_5, 1),
    ("skills/specialists/liquidity.md",
     "BookSmart fuses **four independent dimensions** into a Continuation / Reversal /\n"
     "Balance (CRB) read: FLOW (SVI + Cumulative Delta = ONE vote),\n"
     "**BOOK-LIQUIDITY (you)**, OPTIONS/GAMMA and LARGE-PRINTS. Volume Profile is the\n"
     "map those four are read against, never a vote of its own.",
     "BookSmart fuses **five independent dimensions** into a Continuation / Reversal /\n"
     "Balance (CRB) read: FLOW (SVI + Cumulative Delta = ONE vote),\n"
     "**BOOK-LIQUIDITY (you)**, OPTIONS/GAMMA, LARGE-PRINTS and CANDLES. Volume Profile is\n"
     "the map those five are read against, never a vote of its own.", 1),
    ("skills/specialists/options.md",
     "The four dimensions are FLOW\n"
     "(SVI + Cumulative Delta counted as ONE collinear vote),\n"
     "BOOK-LIQUIDITY (which OWNS the absorption-at-level sub-stream — absorption is NOT\n"
     "a separate dimension), you (OPTIONS/GAMMA) and LARGE-PRINTS. Volume Profile is\n"
     "the map those four are read against, never a fifth vote.",
     "The five dimensions are FLOW\n"
     "(SVI + Cumulative Delta counted as ONE collinear vote),\n"
     "BOOK-LIQUIDITY (which OWNS the absorption-at-level sub-stream — absorption is NOT\n"
     "a separate dimension), you (OPTIONS/GAMMA), LARGE-PRINTS and CANDLES. Volume Profile\n"
     "is the map those five are read against, never a sixth vote.", 1),
    ("skills/specialists/volume_profile.md",
     "The four dimensions are FLOW (SVI + Cumulative Delta\n"
     "counted as ONE collinear vote), BOOK-LIQUIDITY (which OWNS the absorption-at-level\n"
     "sub-stream — absorption is NOT a separate dimension), OPTIONS/GAMMA and\n"
     "LARGE-PRINTS. Your value structure does not vote at all.",
     "The five dimensions are FLOW (SVI + Cumulative Delta\n"
     "counted as ONE collinear vote), BOOK-LIQUIDITY (which OWNS the absorption-at-level\n"
     "sub-stream — absorption is NOT a separate dimension), OPTIONS/GAMMA,\n"
     "LARGE-PRINTS and CANDLES. Your value structure does not vote at all.", 1),
]

PC4 = [
    ("src/booksmart/signals/emission.py",
     '    construction: "ConstructionAssessment | None" = None\n\n\n',
     '    construction: "ConstructionAssessment | None" = None\n'
     "    # The latest closed 15m candle's state for H12; None when the reader is silent.\n"
     "    candles_15m_state: str | None = None\n\n\n", 1),
    ("src/booksmart/signals/emission.py",
     '    "construction_mode",\n)\n',
     '    "construction_mode",\n    "candles_15m_state",\n)\n', 1),
    ("src/booksmart/signals/emission.py",
     '_GATE_ORDER = ("H1", "H2", "H3", "H4", "B1")\n',
     '_GATE_ORDER = ("H1", "H2", "H3", "H4", "H12", "B1")\n', 1),
    ("src/booksmart/signals/emission.py",
     '"H8", "H9", "H10", "H11", "B1")\n',
     '"H8", "H9", "H10", "H11", "H12", "B1")\n', 1),
    ("src/booksmart/signals/emission.py",
     '_CONSTRUCTION_GATES = ("H5", "H6", "H7", "H8", "H9", "H10", "H11")\n',
     '_CONSTRUCTION_GATES = ("H5", "H6", "H7", "H8", "H9", "H10", "H11")\n'
     "# H12: the closed 15m state that denies each side (operator ruling 2026-09-22).\n"
     '_H12_OPPOSING = {"LONG": "SELLERS_IN_CONTROL", "SHORT": "BUYERS_IN_CONTROL"}\n', 1),
    ("src/booksmart/signals/emission.py",
     "    # B1 CORROBORATED_OPPOSITION — always evaluated (panel None => cannot fire)\n",
     "    # H12 CANDLE_OPPOSES — always evaluated (needs no plan; a None state cannot fire)\n"
     "    opposing_state = _H12_OPPOSING.get(sig)\n"
     "    if opposing_state is not None and inputs.candles_15m_state == opposing_state:\n"
     '        gates["H12"] = "FAIL"\n'
     '        reasons["H12"] = "H12_CANDLE_OPPOSES"\n'
     "    else:\n"
     '        gates["H12"] = "PASS"\n\n'
     "    # B1 CORROBORATED_OPPOSITION — always evaluated (panel None => cannot fire)\n", 1),
    ("src/booksmart/ai/orchestrator.py",
     "    return int((time.perf_counter() - start_perf) * 1000)\n\n\n",
     "    return int((time.perf_counter() - start_perf) * 1000)\n\n\n"
     "def _candles_15m_state(ctx: dict | None, now: datetime) -> str | None:\n"
     '    """The latest closed 15m candle\'s state; None when absent or as stale as the vote."""\n'
     "    from .mech_dimensions import _CANDLES_STALE_SECONDS\n\n"
     '    payload = ctx.get("candles") if isinstance(ctx, dict) else None\n'
     "    if not isinstance(payload, dict):\n"
     "        return None\n"
     '    as_of = payload.get("as_of_epoch")\n'
     "    if not isinstance(as_of, (int, float)) or now.timestamp() - as_of > _CANDLES_STALE_SECONDS:\n"
     "        return None\n"
     '    cell = (payload.get("timeframes") or {}).get("15m")\n'
     '    state = cell.get("state") if isinstance(cell, dict) else None\n'
     "    return state if isinstance(state, str) else None\n\n\n", 1),
    ("src/booksmart/ai/orchestrator.py",
     "                construction_mode=construction_mode,\n"
     "                construction=construction_assessment,\n"
     "            )\n",
     "                construction_mode=construction_mode,\n"
     "                construction=construction_assessment,\n"
     "                candles_15m_state=_candles_15m_state(ctx, datetime.now(timezone.utc)),\n"
     "            )\n", 1),
]


# name: (old sha, old chars, new sha, new chars), from PC dry run 2 at 370306df.
GOLDEN = {
    "BRIEF_SYS": (
        "d316f7046063ebb3837a6f286a76e989d1a929ca15fbab6dabcbcda27fdd03c2", 66850,
        "88aaa42b14638a2f5c94a803ec09eb1ee7b05a52c1b4e9bd414fa6f2e1337cdb", 66971,
    ),
    "BRIEF_USR": (
        "0b127c42873350f613e8cfb265b4b155960f23439ea246068bb977c29c09f053", 8194,
        "344b0f92fc7591f00ee92699cd50ec669e19f4f23f6ca52d5828d22b4ddd50f7", 8295,
    ),
    "SIGNAL_SYS": (
        "d7e50b2645d08dc6fc3d0c7c8735061fab860cacba236a6eff13313a566aaf48", 89126,
        "7247ce3217fbcf07c6f14732c9ef54d1de9d8fab733b92c12e5852d7aa3aeb1f", 89195,
    ),
    "SIGNAL_USR": (
        "a9a8a21a4be89fca2e53c46a036f5244cfdd1a55ddab98b8dc3c77af46cc54b2", 9806,
        "82ef76889a13931ef6b86b2f5d54045d7bb004b401232cbbc11d2581cda721bb", 9907,
    ),
    "cumulative_delta": (
        "e6890fad08297100e1c2eb0fc199e2cd6a9226d5fea9f9df7639c65d855b8255", 8646,
        "4c0dc9b542f2deac27a0da195885d039dad24e9c565f41a8781e841358a94169", 8655,
    ),
    "large_trades": (
        "b311ad36be607c3241b92ffba08f6fbef201400fe223126bbd70c61c55d40a7a", 12675,
        "bcc54a47c6c5d85fa244394f025d533d1f8c0b7d9149914b3397caddfbed58ce", 12684,
    ),
    "liquidity": (
        "50ec4907ab9ddda83de3ee6ed7ff3be391d2e3cbbaa3618834e8cf8a51666f57", 37515,
        "3db57d9d3fc277184a9e95d052d52ec64df2d6efcd26b4a9922a2855e5752992", 37524,
    ),
    "options": (
        "4338e60f4760e38c65b4c65fae2eec62519126fc927b9de357c9bf86b44ce3f7", 11022,
        "39f9a386edee517d88cad25c07713f2f5fe0a61643a8c52cde92fa475e804671", 11031,
    ),
    "volume_profile": (
        "d81588223278edcffc87ab2a697a8ab473ebf345b94d301e1ba2463d50290883", 7349,
        "9d577ecdedd988e7ba51795462034b5c3f4fc6f9cf3c6f524a6b71e062b3d034", 7358,
    ),
}

_GOLDEN_CONST = {
    "BRIEF_SYS": "_GOLDEN_BRIEF_SYS",
    "BRIEF_USR": "_GOLDEN_BRIEF_USR",
    "SIGNAL_SYS": "_GOLDEN_SIGNAL_SYS",
    "SIGNAL_USR": "_GOLDEN_SIGNAL_USR",
}

TE = [
    ("tests/ai/test_skill_dimension_ledger.py",
     "def test_the_code_legend_is_the_four_dimensions_the_tally_counts():",
     "def test_the_code_legend_is_the_five_dimensions_the_tally_counts():", 1),
    ("tests/ai/test_skill_dimension_ledger.py",
     '        "LARGE-PRINTS",\n    ]\n',
     '        "LARGE-PRINTS",\n        "CANDLES",\n    ]\n', 1),
    ("tests/ai/test_fusion_alignment.py",
     '    assert set(weights) == {"liquidity", "options", "large_trades"}\n'
     "    assert sum(weights.values()) == 3.0  # plus the separate flow vote = 4.0\n",
     '    assert set(weights) == {"liquidity", "options", "large_trades", "candles"}\n'
     "    assert sum(weights.values()) == 4.0  # plus the separate flow vote = 5.0\n", 1),
    ("tests/ai/test_fusion_alignment.py",
     "def test_legend_is_four_dimensions_absorption_and_volume_profile_folded_out():\n"
     "    # The fused ledger has FOUR votable dimensions.",
     "def test_legend_is_five_dimensions_absorption_and_volume_profile_folded_out():\n"
     "    # The fused ledger has FIVE votable dimensions.", 1),
    ("tests/ai/test_fusion_alignment.py",
     "    # Exactly the 4 numbered dimensions (1..4), not 5.\n"
     "    for n in (1, 2, 3, 4):\n"
     '        assert f"{n}. " in block\n'
     '    assert "5. " not in block\n',
     "    # Exactly the 5 numbered dimensions (1..5), not 6.\n"
     "    for n in (1, 2, 3, 4, 5):\n"
     '        assert f"{n}. " in block\n'
     '    assert "6. " not in block\n', 1),
    ("tests/test_prompt_builder_render_fields.py",
     "two dimension tables. Both legends now render the SAME four rows from",
     "two dimension tables. Both legends now render the SAME five rows from", 1),
    ("tests/test_prompt_builder_render_fields.py",
     "# --- Finding 4: the system-prompt four-dimension override addendum ----------",
     "# --- Finding 4: the system-prompt five-dimension override addendum ----------", 1),
    ("tests/test_prompt_builder_render_fields.py",
     "# restate the code-owned ledger: FOUR dimensions, absorption folded into",
     "# restate the code-owned ledger: FIVE dimensions, absorption folded into", 1),
    ("tests/test_prompt_builder_render_fields.py",
     '_ADDENDUM_FOUR = "There are FOUR votable dimensions"',
     '_ADDENDUM_FIVE = "There are FIVE votable dimensions"', 1),
    ("tests/test_prompt_builder_render_fields.py",
     "    assert _ADDENDUM_FOUR in s_panel\n", "    assert _ADDENDUM_FIVE in s_panel\n", 2),
]
for _name, (_oh, _on, _nh, _nn) in GOLDEN.items():
    if _name in _GOLDEN_CONST:
        _c = _GOLDEN_CONST[_name]
        TE.append(("tests/ai/test_prod_orchestrator_unchanged.py",
                   f'{_c} = Golden(\n    "{_oh}", {_on}\n)\n',
                   f'{_c} = Golden(\n    "{_nh}", {_nn}\n)\n', 1))
    else:
        TE.append(("tests/ai/test_wp4_prompt_byte_identity.py",
                   f'    "{_name}": Golden(\n        "{_oh}", {_on}\n    ),\n',
                   f'    "{_name}": Golden(\n        "{_nh}", {_nn}\n    ),\n', 1))

_PROV_BRIEF = """\
Re-pinned 2026-09-27 (row 17 of `tasks/priority-order-2026-09-25.md`, steps PC1
and PC2 of `tasks/candlestick-specialist-plan.md`: the candles specialist
becomes the fifth votable dimension). All four move, each by exactly the text
inserted.

- BRIEF_SYS, 66,850 to 66,971 characters (+121). `market_macro.md` gains the
  line `5. **CANDLES**: candles. ...` in its dimension list, the same in the gc,
  es and nq forks. The file's other edits swap a count or an ordinal for one of
  the same length (four to five, fifth to sixth), which moves no count, and so
  does the one edit to `options_flow.md` in each fork.
- SIGNAL_SYS, 89,126 to 89,195 (+69). `trader_expert.md` gains the table row
  `| 5 | **CANDLES** | ...`, the same in all three forks, with the same
  same-length swaps around it.
- BRIEF_USR, 8,194 to 8,295, and SIGNAL_USR, 9,806 to 9,907 (+101 each).
  `DIMENSION_ROWS` gains its fifth row, and each of the two user prompts
  renders the legend once.
- The five-dimension addendum in `prompt_builder.py` changes too (+9). It
  renders only with a panel, and each hash above moved by exactly the other
  text, so it reaches none of these four renders;
  `tests/test_prompt_builder_render_fields.py` pins it instead.
- The ordering has a window. The skill text reaches the live `skills/` mount
  at the branch's merge, and `DIMENSION_ROWS` and the fifth vote reach
  production only at the deploy after it. `_load_skill` caches the text in its
  builder, so a product process that starts between the two reads five
  dimensions in its system prompt against a four-row legend. The edits add no
  `{{token}}`, so nothing raises; the cost is a misleading prompt until the
  deploy, and step S3 runs the merge and the deploy back to back.
"""

_PROV_SPECIALIST = """\
Re-pinned 2026-09-27 (row 17 of `tasks/priority-order-2026-09-25.md`, steps PC1
and PC2 of `tasks/candlestick-specialist-plan.md`: the candles specialist
becomes the fifth votable dimension). Five move and svi holds.

- cumulative_delta 8,646 to 8,655, large_trades 12,675 to 12,684, liquidity
  37,515 to 37,524, options 11,022 to 11,031 and volume_profile 7,349 to 7,358,
  +9 each. The sentence in each file that names the dimensions gains CANDLES:
  "OPTIONS/GAMMA and LARGE-PRINTS" becomes "OPTIONS/GAMMA, LARGE-PRINTS and
  CANDLES", which is the nine characters. The words around it swap a count or
  an ordinal for one of the same length.
- svi holds at 42ae9163 15,185, which is the check: `svi.md` isn't among the
  edited files.
- No `{{token}}` is added. The window between the merge and the deploy is the
  one the brief and signal entry of the same date describes; here it is
  `load_specialist_prompt`'s `@lru_cache` that holds the old text per process.
"""

PROV = [
    ("docs/prompt-hash-provenance.md",
     "\n---\n\n## Specialist hashes\n",
     "\n" + _PROV_BRIEF + "\n---\n\n## Specialist hashes\n", 1),
    ("docs/prompt-hash-provenance.md",
     "no regime read is available.\n\n<!-- vale on -->\n",
     "no regime read is available.\n\n<!-- vale on -->\n\n" + _PROV_SPECIALIST, 1),
]

GROUPS = {"TE": TE, "PROV": PROV, "PC2": PC2, "PC4": PC4}

# Copy-ins: sidecar file -> tree path. GATE_TEST also appends the wiring arms.
# The .txt suffix keeps the pre-commit ruff off them here; they are linted where they land.
COPIES = {
    "VOTE_TEST": {"test_candles_vote.py.txt": "tests/ai/test_candles_vote.py"},
    "GATE_TEST": {
        "test_emission_candles_gate.py.txt": "tests/signals/test_emission_candles_gate.py",
    },
    "REPLAY_TEST": {"test_candle_replay.py.txt": "tests/test_candle_replay.py"},
    "REPLAY": {"candle_replay.py.txt": "scripts/candle_replay.py"},
}
WIRING = "tests/signals/test_emission_wiring.py"


def apply(tree, edits):
    """Apply edits under ``tree``; return {path: saved_bytes}. Raises on a count mismatch."""
    from pathlib import Path

    saved = {}
    bodies = {}
    for rel, find, repl, count in edits:
        f = Path(tree) / rel
        if rel not in saved:
            saved[rel] = f.read_bytes()
            bodies[rel] = saved[rel].decode("utf-8").replace("\r\n", "\n")
        got = bodies[rel].count(find)
        if got != count:
            raise SystemExit(f"COUNT {rel}: expected {count}, found {got}: {find[:70]!r}")
        bodies[rel] = bodies[rel].replace(find, repl)
    for rel, body in bodies.items():
        if b"\r\n" in saved[rel]:
            body = body.replace("\n", "\r\n")
        (Path(tree) / rel).write_bytes(body.encode("utf-8"))
    return saved


def copy_in(tree, name):
    """Write COPIES[name] into ``tree``; return {path: saved_bytes or None if new}."""
    from pathlib import Path

    here = Path(__file__).parent
    saved = {}
    for src, rel in COPIES[name].items():
        f = Path(tree) / rel
        saved[rel] = f.read_bytes() if f.exists() else None
        f.write_bytes((here / src).read_bytes())
    if name == "GATE_TEST":
        f = Path(tree) / WIRING
        saved[WIRING] = f.read_bytes()
        body = saved[WIRING].decode("utf-8").replace("\r\n", "\n")
        if "_candles_ctx" in body:
            raise SystemExit(f"{WIRING} already carries the wiring arms")
        body = body.rstrip("\n") + "\n" + (here / "wiring_append.py.txt").read_text(encoding="utf-8")
        if b"\r\n" in saved[WIRING]:
            body = body.replace("\n", "\r\n")
        f.write_bytes(body.encode("utf-8"))
    return saved


if __name__ == "__main__":
    import sys

    names = sys.argv[1:]
    known = list(GROUPS) + list(COPIES)
    if not names or any(n not in known for n in names):
        raise SystemExit(f"usage: python {sys.argv[0]} NAME [NAME ...]; names: {known}")
    for n in names:
        if n in GROUPS:
            done = apply(".", GROUPS[n])
            print(f"{n}: {len(GROUPS[n])} edits applied to {len(done)} files")
        else:
            done = copy_in(".", n)
            print(f"{n}: wrote {sorted(done)}")
