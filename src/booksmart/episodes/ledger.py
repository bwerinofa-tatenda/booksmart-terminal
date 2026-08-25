"""The bias ledger (P4): a per-product long case and short case, each an
evidence score that resolved episodes move and time decays.

This module holds the ledger's configuration; the accumulator itself lands in
the next commit. The split is deliberate rather than incidental: the config is
the half that reaches `config/templates/`, which is a live bind mount, so it
has its own deploy ordering and its own guard test.

Every value here is a stated prior, not a measurement. Locked decision 6 ships
priors as constants and logs them so P5's scorer has something to move away
from; none of them has been fitted, and the log is what will fit them. The two
weights that are not arbitrary are STOP_RUN_RECLAIM and FLOW_ABSORPTION, taken
from the worked example in section 5.3 of the workspace plan, which is also
where the additive-on-a-0..1-scale arithmetic comes from:

    long case 0.62, up from 0.48: sweep-reclaim (+0.10),
    absorption HELD (+0.08), delta divergence still open (-0.04)

0.48 + 0.10 + 0.08 - 0.04 = 0.62 exactly, so the case score is the decayed
additive sum clamped to [0, 1] and needs no squashing curve.
"""

from __future__ import annotations

from dataclasses import dataclass

# Episode type to the field carrying its weight. A mapping rather than a
# `weights: dict` field because template sections are validated key by key
# (`_section` in products/templates.py rejects unknown keys), and a dict field
# would take any key at all - including a typo'd episode type that then scores
# nothing and looks like a pattern that simply never fired.
_WEIGHT_FIELDS = {
    "STOP_RUN_RECLAIM": "weight_stop_run_reclaim",
    "BREAK_ACCEPT": "weight_break_accept",
    "FLOW_ABSORPTION": "weight_flow_absorption",
    "LOADING_AGGRESSIVE": "weight_loading_aggressive",
    "LOADING_PASSIVE": "weight_loading_passive",
    "LEVEL_RESOLUTION": "weight_level_resolution",
}


@dataclass(frozen=True)
class LedgerConfig:
    """Priors for the bias ledger. Template-feedable, all scalars."""

    # An episode's evidence is half spent within the session leg it happened
    # in. Not measured.
    decay_half_life_s: float = 1800.0
    # "A fresh episode confirms" has to be tighter than the half-life or the
    # AND limb admits everything still carrying weight and stops constraining.
    freshness_window_s: float = 900.0
    conviction_threshold: float = 0.60
    # Below this a contribution is dropped on write and a case move is not
    # worth a changelog line.
    epsilon: float = 0.005
    # An INVALIDATED episode is evidence against its own side, but weaker than
    # a PROMOTED one is for it: the pattern armed, which means the conditions
    # were there, and only the follow-through failed.
    invalidated_fraction: float = 0.5

    weight_stop_run_reclaim: float = 0.10
    weight_break_accept: float = 0.10
    weight_flow_absorption: float = 0.08
    weight_loading_aggressive: float = 0.08
    # Passive loading is the weaker read of the two: resting size can be
    # pulled, where lifted size is already spent.
    weight_loading_passive: float = 0.05
    weight_level_resolution: float = 0.08

    def weight_for(self, episode_type: str) -> float:
        """The base weight for a resolved episode of this type.

        Raises rather than returning zero for an unknown type. A seventh
        detector reaching the ledger with no weight is a defect, and a silent
        zero would present it as an episode that simply did not move the case.
        """
        try:
            field = _WEIGHT_FIELDS[episode_type]
        except KeyError:
            raise KeyError(
                f"no ledger weight for episode type {episode_type!r}; known types are "
                f"{sorted(_WEIGHT_FIELDS)} (a new detector adds its weight to LedgerConfig "
                f"and to EpisodesTemplate together)"
            ) from None
        return getattr(self, field)
