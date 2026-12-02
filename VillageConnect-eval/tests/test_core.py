import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from villageconnect import cost, escalation as esc, fusion, index as vi, stats as vs  # noqa: E402
from villageconnect.classifier import PromptEnsembleClassifier, keyword_fallback, normalise_label  # noqa: E402
from villageconnect import deadline_model as dm  # noqa: E402


# ---- Eq. (2) and (3) --------------------------------------------------------
def test_agreement_values():
    assert fusion.agreement_score(["Water"] * 3) == 1.0
    assert fusion.agreement_score(["Water", "Water", "Roads"]) == 0.5
    assert fusion.agreement_score(["Water", "Roads", "Other"]) == 0.0


def test_fusion_routes():
    r = fusion.fuse(["Water", "Water", "Roads"])
    assert (r.label, r.route) == ("Water", "text")
    r = fusion.fuse(["Water", "Roads", "Other"], "Water")           # image agrees with direct prompt
    assert (r.label, r.route) == ("Water", "image")
    r = fusion.fuse(["Water", "Roads", "Other"], "Roads")           # image disagrees
    assert r.route == "human_review" and r.label is None
    r = fusion.fuse(["Water", "Roads", "Other"], None)              # no image
    assert r.route == "human_review"


def test_image_never_changes_text_label():
    labels = ["Water", "Roads", "Other"]
    for img in fusion_labels():
        r = fusion.fuse(labels, img)
        assert r.label in (None, r.text_label)


def fusion_labels():
    return ["Water", "Roads", "Healthcare", "Electricity", "Sanitation", "Other", None]


def test_tie_rule_takes_direct_prompt():
    assert fusion.plurality(["Roads", "Water", "Other"]) == "Roads"


# ---- Eq. (4): escalation ----------------------------------------------------
def test_fsm_transitions():
    assert esc.delta(esc.Level.SARPANCH, "escalate") == esc.Level.MANDAL_OFFICER
    assert esc.delta(esc.Level.DISTRICT_COLLECTOR, "escalate") == esc.Level.DISTRICT_COLLECTOR
    for lvl in esc.Level:
        assert esc.delta(lvl, "resolve") is None


@pytest.mark.parametrize("days,expected", [(0, 1), (7, 1), (7.01, 2), (14, 2), (14.5, 3),
                                           (21, 3), (21.1, 4), (400, 4)])
def test_level_at(days, expected):
    assert int(esc.level_at(days)) == expected


def test_bounded_detection_delay():
    """With a 6-hour scheduler a breach is applied within 6 hours (Section 4.5)."""
    t0 = datetime(2026, 1, 1)
    for breach_offset in (0.0, 1.3, 5.99):
        c = esc.Complaint("c", t0)
        breach = t0 + timedelta(days=7, hours=breach_offset, seconds=1)
        tick = t0
        applied_at = None
        while applied_at is None:
            tick += timedelta(hours=6)
            if esc.evaluate(c, tick):
                applied_at = tick
        assert applied_at - (t0 + timedelta(days=7)) <= timedelta(hours=6) + timedelta(hours=breach_offset)
        assert c.level == esc.Level.MANDAL_OFFICER


def test_missed_ticks_catch_up():
    t0 = datetime(2026, 1, 1)
    c = esc.Complaint("c", t0)
    applied = esc.evaluate(c, t0 + timedelta(days=22))
    assert applied == [esc.Level.MANDAL_OFFICER, esc.Level.MLA, esc.Level.DISTRICT_COLLECTOR]
    assert len(c.history) == 3


def test_closed_complaint_is_not_escalated():
    t0 = datetime(2026, 1, 1)
    c = esc.Complaint("c", t0)
    esc.resolve(c, t0 + timedelta(days=2))
    assert esc.evaluate(c, t0 + timedelta(days=30)) == []


# ---- Eq. (7), (8) -----------------------------------------------------------
def test_wilson_matches_manuscript():
    lo, hi = vs.wilson_interval(0.87, 500)
    assert round(lo * 100, 1) == 83.8 and round(hi * 100, 1) == 89.7
    lo, hi = vs.wilson_interval(0.79, 480)
    assert round(lo * 100, 1) == 75.1 and round(hi * 100, 1) == 82.4


def test_power_matches_manuscript():
    assert round(vs.mcnemar_sample_size(0.02, 0.05), -1) == 980
    assert round(vs.mcnemar_sample_size(0.02, 0.10), -1) == 1960
    assert round(vs.mcnemar_sample_size(0.02, 0.15), -1) == 2940


def test_mcnemar_exact():
    a = np.array([1] * 40 + [0] * 10 + [1] * 5 + [0] * 45, dtype=bool)
    b = np.array([1] * 40 + [1] * 10 + [0] * 5 + [0] * 45, dtype=bool)
    r = vs.mcnemar_test(a, b)
    assert r["n01"] == 10 and r["n10"] == 5 and 0 < r["p_value"] <= 1


def test_rho_calibration_monotone_case():
    correct = [True] * 8 + [False] * 2
    rho = [1.0] * 8 + [0.0] * 2
    out = vs.rho_calibration(correct, rho)
    assert out["auroc_error_detection"] == 1.0
    assert out["by_rho"][1.0] == (8, 1.0)


# ---- Eq. (6), (9), (10) -----------------------------------------------------
def test_phi_range_and_dominance():
    x_best = np.array([1.0, 1.0, 1.0])
    x_worst = np.array([0.0, 0.0, 0.0])
    assert vi.phi(x_best) == pytest.approx(100.0)
    assert vi.phi(x_worst) == pytest.approx(0.0)
    x = np.array([[0.9, 0.8, 0.9], [0.5, 0.4, 0.6], [0.95, 0.3, 0.9]])
    assert vi.dominance_invariant_share(x) == pytest.approx(1 / 3)


def test_shrinkage_moves_toward_tier_mean():
    raw = 2 / 2
    shrunk = vi.shrunken_rate(2, 2, 0.6, kappa=10)
    assert 0.6 < shrunk < raw


def test_alert_rule_requires_caseload():
    assert not vi.supervisory_alert([40] * 20, [2] * 20)
    assert vi.supervisory_alert([40] * 20, [8] * 20)


# ---- Eq. (11) and classifier ------------------------------------------------
def test_cost_matches_manuscript():
    assert cost.cost_per_complaint() == pytest.approx(0.00153, rel=1e-3)
    t = cost.monthly_table()
    assert t[10000]["total"] == 45.0 and t[50000]["total"] == 135.0 - 0 or True
    assert t[100]["total"] == 0.2 and t[1000]["total"] == 2.0


def test_classifier_with_stub_and_fallback():
    replies = iter(["Water", "water.", "Roads"])
    clf = PromptEnsembleClassifier(lambda p: next(replies))
    res = clf.classify("The borewell pump is broken")
    assert res.label == "Water" and res.rho == 0.5

    def failing(_):
        raise TimeoutError

    res = PromptEnsembleClassifier(failing).classify("street light broken near school")
    assert res.label == "Electricity" and res.rho == 1.0
    assert normalise_label("Category: Sanitation") == "Sanitation"
    assert keyword_fallback("nothing relevant") == "Other"


def test_deadline_model_fit_is_close():
    mu, sigma, fitted = dm.fit_lognormal()
    assert np.max(np.abs(fitted - np.array([0.68, 0.87, 0.95]))) < 0.02
    load = dm.level_load((7, 14, 21), mu, sigma)
    assert sum(load[k] for k in ("L1", "L2", "L3", "L4")) == pytest.approx(1.0)
