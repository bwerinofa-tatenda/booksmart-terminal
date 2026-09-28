"""The votable dimensions, written once.

Two rendered legends carry this ledger and they are never in the same prompt:
``fusion._COLLINEARITY_LEGEND`` ships inside ``<specialist_panel>``, and
``PromptBuilder._dimensions_legend()`` ships on the no-panel path
(``include_dimensions_legend=not specialist_panel``). Because a prompt sees
exactly one of them, a difference between the two is invisible at runtime and
surfaces only as the model counting differently depending on whether the
specialists answered.

They were separate string literals and they drifted twice: first when the code
folded absorption-at-levels into BOOK-LIQUIDITY, then when A4 dropped
volume_profile from the tally. This module exists so the rows cannot drift a
third time. It lives outside ``ai.specialists`` because ``specialists.registry``
imports ``PromptBuilder``, so a constant inside that package could not be
imported by the prompt builder.

The rows are the five dimensions ``fusion.fuse_panel`` actually tallies. Editing
them here changes what the model is told to count, so it must be matched by
``fusion._DIM_OF_KEY`` and by the prose tables in ``skills/{es,gc,nq}/``.
"""

from __future__ import annotations

DIMENSION_ROWS = (
    "1. FLOW (collinear -> ONE vote): delta + svi\n"
    "2. BOOK-LIQUIDITY (incl. absorption-at-levels sub-stream): heatmap + "
    "liquidity_markers + liquidity_targets + absorption_at_levels\n"
    "3. OPTIONS/GAMMA: options + hedging_pressure\n"
    "4. LARGE-PRINTS: large_trades\n"
    "5. CANDLES: candles (the closed 30m candle's lean; the longer timeframes describe, they do not vote)\n"
)

#: How many votes ``dimensions_aligned`` can report. The prompts state this
#: number, and ``validate_directive`` repairs any directive that exceeds it.
DIMENSION_COUNT = 5
