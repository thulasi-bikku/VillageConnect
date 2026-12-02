"""Tier-F simulations reported in Section 8 of the manuscript.

Usage:  python scripts/run_simulations.py  [--out data/simulation_results.json]
All draws use fixed seeds, so the output is exactly reproducible.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy import stats as sst

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from villageconnect import index as vi            # noqa: E402
from villageconnect import deadline_model as dm   # noqa: E402
from villageconnect import stats as vs            # noqa: E402

K_OFFICERS = 40


def correlated_components(rng, k, rho):
    """Beta-marginal components linked by a Gaussian copula."""
    cov = np.full((3, 3), rho) + (1 - rho) * np.eye(3)
    z = rng.multivariate_normal(np.zeros(3), cov, size=k)
    u = sst.norm.cdf(z)
    r = sst.beta.ppf(u[:, 0], 6, 2)
    s = sst.beta.ppf(u[:, 1], 4, 2.5)
    e = sst.beta.ppf(u[:, 2], 7, 2)
    return np.column_stack([r, s, e])


def weight_robustness(seed=11, reps=200):
    out = {}
    for label, rho in (("independent", 0.0), ("correlated", 0.5)):
        inv, tau = [], {c: [] for c in (10, 30, 100)}
        for i in range(reps):
            rng = np.random.default_rng(seed + i)
            x = correlated_components(rng, K_OFFICERS, rho)
            inv.append(vi.dominance_invariant_share(x))
            for c in tau:
                tau[c].append(vi.dirichlet_rank_stability(x, concentration=c, n_draws=300,
                                                          seed=seed + i)["mean"])
        out[label] = {"invariant_pairs_mean": float(np.mean(inv)),
                      "invariant_pairs_sd": float(np.std(inv)),
                      **{f"tau_b_alpha{c}": float(np.mean(v)) for c, v in tau.items()}}
    return out


def shrinkage(seed=5, reps=300, kappas=(0, 5, 10, 20)):
    res = {k: {"rmse": [], "rho": []} for k in kappas}
    for i in range(reps):
        rng = np.random.default_rng(seed + i)
        n = np.clip(rng.lognormal(np.log(15), 0.8, K_OFFICERS).round(), 3, 120).astype(int)
        theta = rng.beta(6, 2, K_OFFICERS)
        a = rng.binomial(n, theta)
        n2 = np.clip(rng.lognormal(np.log(15), 0.8, K_OFFICERS).round(), 3, 120).astype(int)
        b = rng.binomial(n2, theta)
        for k in kappas:
            ra = (a + k * (a.sum() / n.sum())) / (n + k)
            rb = (b + k * (b.sum() / n2.sum())) / (n2 + k)
            res[k]["rmse"].append(float(np.sqrt(np.mean((ra - theta) ** 2))))
            res[k]["rho"].append(float(sst.spearmanr(ra, rb).statistic))
    return {str(k): {"rmse": float(np.mean(v["rmse"])), "split_half_spearman": float(np.mean(v["rho"]))}
            for k, v in res.items()}


def deadlines():
    mu, sigma, fitted = dm.fit_lognormal()
    sets = {"7/14/21 (deployed)": (7, 14, 21), "3/7/14": (3, 7, 14),
            "5/10/15": (5, 10, 15), "7/14/30": (7, 14, 30), "10/20/30": (10, 20, 30)}
    return {"mu": mu, "sigma": sigma, "median_days": float(np.exp(mu)),
            "fitted_cdf": [float(v) for v in fitted],
            "load": {k: dm.level_load(v, mu, sigma) for k, v in sets.items()}}


def power_table():
    return {f"delta={d}": {f"psi={p}": float(vs.mcnemar_sample_size(d, p))
                           for p in (0.05, 0.10, 0.15)}
            for d in (0.01, 0.02, 0.03, 0.05)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/simulation_results.json")
    args = ap.parse_args()
    results = {"weight_robustness": weight_robustness(), "shrinkage": shrinkage(),
               "deadline_model": deadlines(), "power": power_table()}
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(results, indent=2))
    print(json.dumps(results, indent=2))
