"""Deadline-design model for the escalation engine (manuscript Section 8.3, Eqs. 13-15).

A log-normal resolution-time distribution is fitted to the cumulative shares
produced by the functional simulation of Section 7.4 (68%, 87% and 95% of
complaints resolved by days 7, 14 and 21). The fitted model is then used to
predict the load at each level under alternative deadline sets. The results are
model-based, not observations.
"""
from __future__ import annotations

from typing import Dict, Sequence, Tuple

import numpy as np
from scipy import optimize
from scipy import stats as sst

REPORTED_CUMULATIVE = ((7.0, 0.68), (14.0, 0.87), (21.0, 0.95))


def fit_lognormal(points: Sequence[Tuple[float, float]] = REPORTED_CUMULATIVE):
    t = np.array([p[0] for p in points])
    f = np.array([p[1] for p in points])

    def loss(theta):
        mu, sigma = theta
        return np.sum((sst.lognorm.cdf(t, s=abs(sigma), scale=np.exp(mu)) - f) ** 2)

    res = optimize.minimize(loss, x0=[np.log(4.0), 1.0], method="Nelder-Mead",
                            options={"xatol": 1e-9, "fatol": 1e-12, "maxiter": 5000})
    mu, sigma = res.x[0], abs(res.x[1])
    fitted = sst.lognorm.cdf(t, s=sigma, scale=np.exp(mu))
    return mu, sigma, fitted


def level_load(deadlines: Sequence[float], mu: float, sigma: float) -> Dict[str, float]:
    """Predicted share resolved at each level and expected escalations per case."""
    cdf = lambda t: sst.lognorm.cdf(t, s=sigma, scale=np.exp(mu))
    t1, t2, t3 = deadlines
    shares = [cdf(t1), cdf(t2) - cdf(t1), cdf(t3) - cdf(t2), 1 - cdf(t3)]
    esc = (1 - cdf(t1)) + (1 - cdf(t2)) + (1 - cdf(t3))
    return {"L1": shares[0], "L2": shares[1], "L3": shares[2], "L4": shares[3],
            "escalations_per_complaint": esc}
