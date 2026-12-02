"""Officer performance index and its robustness diagnostics (Eqs. 5, 6 and 9-12)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional, Sequence, Tuple

import numpy as np
from scipy import stats as sst

DEFAULT_WEIGHTS = (0.5, 0.3, 0.2)
T_MAX_DAYS = 21.0


def components(resolved: int, assigned: int, mean_days: float, escalated_share: float,
               t_max: float = T_MAX_DAYS) -> np.ndarray:
    """Component vector x = (r, speed, 1 - eps), each in [0, 1] (Eqs. 5 and 6)."""
    r = resolved / assigned if assigned else 0.0
    speed = 1.0 - min(1.0, mean_days / t_max)
    return np.array([r, speed, 1.0 - escalated_share])


def phi(x: np.ndarray, w: Sequence[float] = DEFAULT_WEIGHTS) -> np.ndarray:
    """Composite index Phi = 100 w'x, Eq. (6). ``x`` may be (3,) or (n, 3)."""
    return 100.0 * np.asarray(x) @ np.asarray(w)


def shrunken_rate(weighted_resolved: float, weighted_total: float,
                  tier_rate: float, kappa: float) -> float:
    """Empirical-Bayes shrinkage of the resolution rate, Eq. (10)."""
    return (weighted_resolved + kappa * tier_rate) / (weighted_total + kappa)


def adjusted_speed(times: Sequence[float], t_max_k: Sequence[float]) -> float:
    """Category-specific timeliness s_o, Eq. (11)."""
    t = np.asarray(times, dtype=float)
    m = np.asarray(t_max_k, dtype=float)
    return float(np.mean(1.0 - np.minimum(1.0, t / m))) if len(t) else 0.0


def dominance_invariant_share(x: np.ndarray) -> float:
    """Share of officer pairs whose order is identical for every non-negative w.

    By Eq. (9) a pair is invariant iff one officer is at least as large as the
    other in all three components (Pareto dominance) and the vectors differ.
    """
    n = len(x)
    inv = 0
    pairs = 0
    for i in range(n):
        for j in range(i + 1, n):
            d = x[i] - x[j]
            pairs += 1
            if (np.all(d >= 0) or np.all(d <= 0)) and np.any(d != 0):
                inv += 1
    return inv / pairs if pairs else float("nan")


def dirichlet_rank_stability(x: np.ndarray, w0: Sequence[float] = DEFAULT_WEIGHTS,
                             concentration: float = 30.0, n_draws: int = 2000,
                             seed: int = 0) -> Dict[str, float]:
    """Kendall tau_b between the default ranking and Dirichlet-perturbed rankings."""
    rng = np.random.default_rng(seed)
    base = phi(x, w0)
    taus = []
    for w in rng.dirichlet(np.asarray(w0) * concentration, size=n_draws):
        taus.append(sst.kendalltau(base, phi(x, w), variant="b").statistic)
    taus = np.asarray(taus)
    return {"mean": float(taus.mean()), "p05": float(np.quantile(taus, 0.05)),
            "min": float(taus.min())}


def supervisory_alert(phi_series: Sequence[float], cases_series: Sequence[int],
                      floor: float = 50.0, min_cases: int = 5,
                      consecutive_days: int = 14) -> bool:
    """Absolute-floor alert rule proposed in Section 8.2.

    Raised when Phi is below ``floor`` on ``consecutive_days`` consecutive days
    while the officer holds at least ``min_cases`` assigned complaints.
    """
    run = 0
    for p, n in zip(phi_series, cases_series):
        run = run + 1 if (p < floor and n >= min_cases) else 0
        if run >= consecutive_days:
            return True
    return False
