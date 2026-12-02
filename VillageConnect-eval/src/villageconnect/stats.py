"""Statistical utilities used in the evaluation (Eqs. 7 and 8, Section 5.5)."""
from __future__ import annotations

from math import sqrt
from typing import Dict, Sequence, Tuple

import numpy as np
from scipy import stats as sst


def wilson_interval(p_hat: float, n: int, z: float = 1.96) -> Tuple[float, float]:
    """95% Wilson score interval, Eq. (7)."""
    centre = (p_hat + z * z / (2 * n)) / (1 + z * z / n)
    half = z * sqrt(p_hat * (1 - p_hat) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half


def mcnemar_sample_size(delta: float, psi: float, alpha: float = 0.05,
                        power: float = 0.80) -> float:
    """Number of paired items for McNemar's test, Eq. (8) (Connor, 1987)."""
    za = sst.norm.ppf(1 - alpha / 2)
    zb = sst.norm.ppf(power)
    return ((za * sqrt(psi) + zb * sqrt(psi - delta ** 2)) / delta) ** 2


def mcnemar_test(correct_a: Sequence[bool], correct_b: Sequence[bool]) -> Dict[str, float]:
    """Exact two-sided McNemar test on paired item-level correctness."""
    a = np.asarray(correct_a, dtype=bool)
    b = np.asarray(correct_b, dtype=bool)
    n01 = int(np.sum(~a & b))   # A wrong, B right
    n10 = int(np.sum(a & ~b))   # A right, B wrong
    m = n01 + n10
    p = 1.0 if m == 0 else min(1.0, 2 * sst.binom.cdf(min(n01, n10), m, 0.5))
    return {"n01": n01, "n10": n10, "discordant": m, "p_value": p}


def bootstrap_ci(values: Sequence[float], stat=np.mean, n_boot: int = 10000,
                 alpha: float = 0.05, seed: int = 0) -> Tuple[float, float]:
    """Percentile bootstrap interval (Efron and Tibshirani, 1993)."""
    rng = np.random.default_rng(seed)
    v = np.asarray(values)
    idx = rng.integers(0, len(v), size=(n_boot, len(v)))
    reps = np.apply_along_axis(stat, 1, v[idx])
    return float(np.quantile(reps, alpha / 2)), float(np.quantile(reps, 1 - alpha / 2))


def macro_prf(y_true: Sequence[str], y_pred: Sequence[str], labels: Sequence[str]):
    """Per-class and macro-averaged precision, recall and F1."""
    rows = {}
    for c in labels:
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == c and p == c)
        fp = sum(1 for t, p in zip(y_true, y_pred) if t != c and p == c)
        fn = sum(1 for t, p in zip(y_true, y_pred) if t == c and p != c)
        pr = tp / (tp + fp) if tp + fp else 0.0
        rc = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * pr * rc / (pr + rc) if pr + rc else 0.0
        rows[c] = (pr, rc, f1)
    macro = tuple(float(np.mean([r[i] for r in rows.values()])) for i in range(3))
    return rows, macro


def rho_calibration(correct: Sequence[bool], rho: Sequence[float]) -> Dict[str, object]:
    """Reliability of the agreement score as an error detector.

    Returns accuracy and count at each value of rho, the area under the ROC
    curve for detecting errors (higher rho should mean fewer errors), and the
    accuracy-coverage (risk-coverage) curve obtained by accepting complaints in
    decreasing order of rho.
    """
    c = np.asarray(correct, dtype=bool)
    r = np.asarray(rho, dtype=float)
    by_rho = {float(v): (int(np.sum(r == v)), float(c[r == v].mean()))
              for v in np.unique(r)}
    err = (~c).astype(int)
    auc = float("nan")
    if err.min() != err.max():
        # score = 1 - rho: larger means more likely to be wrong
        auc = float(sst.mannwhitneyu(1 - r[err == 1], 1 - r[err == 0],
                                     alternative="two-sided").statistic
                    / (np.sum(err == 1) * np.sum(err == 0)))
    order = np.argsort(-r, kind="stable")
    cum = np.cumsum(c[order]) / np.arange(1, len(c) + 1)
    coverage = np.arange(1, len(c) + 1) / len(c)
    return {"by_rho": by_rho, "auroc_error_detection": auc,
            "coverage": coverage, "selective_accuracy": cum}


def cohen_kappa(a: Sequence[str], b: Sequence[str]) -> float:
    """Cohen's kappa for two annotators."""
    a = np.asarray(a)
    b = np.asarray(b)
    labs = np.unique(np.concatenate([a, b]))
    po = float(np.mean(a == b))
    pe = float(sum(np.mean(a == l) * np.mean(b == l) for l in labs))
    return (po - pe) / (1 - pe) if pe < 1 else 1.0
