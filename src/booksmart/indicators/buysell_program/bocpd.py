"""Bayesian Online Change-Point Detection (BOCPD).

Reference: Adams & MacKay (2007) — "Bayesian Online Changepoint Detection"
https://arxiv.org/abs/0710.3742
"""

from __future__ import annotations

import numpy as np
from scipy import stats  


class BOCPD:
    """Bayesian Online Change-Point Detection for regime transitions.

    Maintains a run-length distribution over time using Normal-Gamma conjugate
    priors. Each run length r has its own sufficient statistics, updated via the
    conjugate update rules. The predictive distribution is a Student-t, which has
    heavier tails and assigns appropriate surprise to observations that deviate
    from the run's learned mean.

    When P(r_t = 0) — probability of being at run-length 0 (just changed) —
    exceeds the threshold, a change-point is signalled.

    This detector confirms surprises and turning points. It is not intended to
    accumulate sustained, sub-threshold directional pressure; the buy/sell
    program manager's CUSUM path owns that during-regime signal.

    Algorithm:
    - Hazard function: constant rate H = 1/hazard_rate (geometric prior)
    - Conjugate prior: Normal-Gamma (μ₀=0, κ₀=1, α₀=1, β₀=prior_beta)
    - Predictive: Student-t(2α, μ, β(κ+1)/(ακ)) per run length
    - Run-length posterior: log-space numpy array, truncated at max_run_length
    - Numerical stability: all computations in log-space

    Reference: Adams & MacKay (2007) — "Bayesian Online Changepoint Detection"
    """

    def __init__(
        self,
        hazard_rate: float = 30.0,
        threshold: float = 0.5,
        prior_beta: float = 1.0,
        max_run_length: int = 600,
    ) -> None:
        self.hazard_rate = hazard_rate  # Expected run length (seconds)
        self.threshold = threshold  # P(change-point) to signal
        self._max_run_length = max_run_length
        self._MAX_RUN_LENGTH = max_run_length
        # Normal-Gamma prior parameters (shared initial values per new run):
        #   μ₀=0, κ₀=1, α₀=1, β₀=prior_beta
        # prior_beta sets the prior's expected variance scale.
        # Must match the input scale: ~1.0 for z-scored OFI, ~10000 for raw OFI.
        self._mu0 = 0.0
        self._kappa0 = 1.0
        self._alpha0 = 1.0
        self._beta0 = prior_beta

        self._log_run_probs: np.ndarray = np.array([0.0])  # log P(r_t)
        # Per-run-length sufficient statistics stored as parallel arrays.
        # Index i corresponds to run length i (0 = just started, 1 = 1 obs, etc.)
        self._mu: np.ndarray = np.array([self._mu0])
        self._kappa: np.ndarray = np.array([self._kappa0])
        self._alpha: np.ndarray = np.array([self._alpha0])
        self._beta: np.ndarray = np.array([self._beta0])

    # ── Public API ────────────────────────────────────────────────────────────

    def update(self, observation: float) -> tuple[bool, float]:
        """Feed one observation (OFI value per second).

        Returns:
            (change_detected, change_probability)
            change_probability is P(r_t = 0) — probability we just started a new run.
        """
        x = observation

        # 1. Predictive log-probability under each run length (Student-t)
        log_pred = self._log_student_t_pred(x)

        # 2. Growth probabilities: extend each existing run
        h = 1.0 / self.hazard_rate
        log_growth = self._log_run_probs + log_pred + np.log(1.0 - h)

        # 3. Change-point: new run starts with prior parameters
        log_prior_pred = self._log_student_t_scalar(
            x, self._mu0, self._kappa0, self._alpha0, self._beta0
        )
        log_cp = np.logaddexp.reduce(self._log_run_probs) + np.log(h) + log_prior_pred

        # 4. Concatenate: r=0 (change-point) + r=1..T (growth)
        new_log_probs = np.empty(len(log_growth) + 1)
        new_log_probs[0] = log_cp
        new_log_probs[1:] = log_growth

        # 5. Truncate to bound memory
        if len(new_log_probs) > self._max_run_length:
            new_log_probs = new_log_probs[: self._max_run_length]

        # 6. Normalise in log-space
        log_normaliser = np.logaddexp.reduce(new_log_probs)
        self._log_run_probs = new_log_probs - log_normaliser

        # 7. Normal-Gamma conjugate update for each existing run length
        #    New run at r=0 starts from prior
        new_mu = np.empty(len(self._mu) + 1)
        new_kappa = np.empty(len(self._kappa) + 1)
        new_alpha = np.empty(len(self._alpha) + 1)
        new_beta = np.empty(len(self._beta) + 1)

        # Prepend prior for the new run (r=0)
        new_mu[0] = self._mu0
        new_kappa[0] = self._kappa0
        new_alpha[0] = self._alpha0
        new_beta[0] = self._beta0

        # Update existing runs
        kappa_new = self._kappa + 1.0
        new_mu[1:] = (self._kappa * self._mu + x) / kappa_new
        new_kappa[1:] = kappa_new
        new_alpha[1:] = self._alpha + 0.5
        new_beta[1:] = (
            self._beta
            + (self._kappa * (x - self._mu) ** 2) / (2.0 * kappa_new)
        )

        # Truncate to match run_probs length
        n = len(self._log_run_probs)
        self._mu = new_mu[:n]
        self._kappa = new_kappa[:n]
        self._alpha = new_alpha[:n]
        self._beta = new_beta[:n]

        # 8. P(change-point) = P(r_t = 0)
        change_prob = float(np.exp(self._log_run_probs[0]))
        change_detected = change_prob >= self.threshold

        return change_detected, change_prob

    def get_regime_probability(self) -> float:
        """Return probability that we are in a NEW regime (recent change-point)."""
        if len(self._log_run_probs) == 0:
            return 0.0
        return float(np.exp(self._log_run_probs[0]))

    def reset(self) -> None:
        """Reset state (e.g., after warm-up or reconnect)."""
        self._log_run_probs = np.array([0.0])
        self._mu = np.array([self._mu0])
        self._kappa = np.array([self._kappa0])
        self._alpha = np.array([self._alpha0])
        self._beta = np.array([self._beta0])

    # ── Internal ──────────────────────────────────────────────────────────────

    def _log_student_t_pred(self, x: float) -> np.ndarray:
        """Log predictive Student-t probability for each run length.

        The Normal-Gamma conjugate predictive is a Student-t with:
            df = 2α
            loc = μ
            scale = sqrt(β(κ+1) / (ακ))
        """
        df = 2.0 * self._alpha
        scale = np.sqrt(self._beta * (self._kappa + 1.0) / (self._alpha * self._kappa))
        return stats.t.logpdf(x, df=df, loc=self._mu, scale=scale)

    @staticmethod
    def _log_student_t_scalar(
        x: float, mu: float, kappa: float, alpha: float, beta: float
    ) -> float:
        """Log predictive Student-t for a single (scalar) set of parameters."""
        df = 2.0 * alpha
        scale = float(np.sqrt(beta * (kappa + 1.0) / (alpha * kappa)))
        return float(stats.t.logpdf(x, df=df, loc=mu, scale=scale))
