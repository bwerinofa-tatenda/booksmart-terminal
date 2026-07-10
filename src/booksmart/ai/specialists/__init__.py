"""Specialist runtime package (flag-gated; ships dark behind ``AI_SPECIALIST_*``).

Builds the per-indicator specialist layer end to end (Phases 0-7):
  * ``contract.py`` — the shared output-contract parser + typed ``Finding`` model
    and per-key ``STATE_ENUMS`` (ONE parser, shared with the eval harness);
  * ``registry.py`` — the 8-key roster, prompt loader, and the machine-checked
    cross-input matrix (``assert_matrix_consistency``);
  * ``adapters.py`` — typed cross-input adapters + the assembler;
  * ``runtime.py`` — the bounded per-specialist call, empty/degenerate DEFER guard,
    and the concurrency-capped session panel;
  * ``fusion.py`` — the code-owned votable ledger (flow duo, two legs, collapsed to
    ONE vote, shared-level weight, directive validation).
``adapters`` is imported lazily by its callers (not eagerly here) so importing this
package stays light. Nothing here wires into the prod signal path.
"""

from booksmart.ai.specialists.contract import (
    CONTRACT_REGEXES,
    DEFER_STATE,
    STATE_ENUMS,
    Finding,
    parse_finding,
    parse_specialist,
)
from booksmart.ai.specialists.fusion import (
    DimVote,
    DirectiveValidation,
    FlowVote,
    FusionPanel,
    fuse_flow_vote,
    fuse_panel,
    fuse_shared_level,
    render_panel_block,
    validate_directive,
)
from booksmart.ai.specialists.history import (
    HistoryQueryContext,
    SpecialistHistoryProvider,
)
from booksmart.ai.specialists.registry import (
    CROSS_INPUT_SPEC,
    OWN_INPUT,
    OWN_PAYLOAD_KEYS,
    SPECIALISTS,
    CrossInputSpec,
    assert_matrix_consistency,
    load_specialist_prompt,
    specialist_label,
)
from booksmart.ai.specialists.runtime import SpecialistPanel, SpecialistRuntime

__all__ = [
    "CONTRACT_REGEXES",
    "CROSS_INPUT_SPEC",
    "DEFER_STATE",
    "OWN_INPUT",
    "OWN_PAYLOAD_KEYS",
    "STATE_ENUMS",
    "SPECIALISTS",
    "CrossInputSpec",
    "DimVote",
    "DirectiveValidation",
    "Finding",
    "FlowVote",
    "FusionPanel",
    "HistoryQueryContext",
    "SpecialistHistoryProvider",
    "SpecialistPanel",
    "SpecialistRuntime",
    "assert_matrix_consistency",
    "fuse_flow_vote",
    "fuse_panel",
    "fuse_shared_level",
    "load_specialist_prompt",
    "parse_finding",
    "parse_specialist",
    "render_panel_block",
    "specialist_label",
    "validate_directive",
]
