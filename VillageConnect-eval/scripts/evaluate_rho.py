"""Reliability analysis of the agreement score rho (manuscript Section 5.5).

Input CSV columns: id, true, p1, p2, p3 [, image_pred]
  true         gold category
  p1, p2, p3   labels returned by the three prompts
  image_pred   optional ResNet-50 label (empty if no photograph)

Outputs accuracy and count at each value of rho, the AUROC for error
detection, the accuracy-coverage curve, and the coverage/accuracy of the
fusion rule with deferred complaints reported separately.

Usage:  python scripts/evaluate_rho.py predictions.csv [--out results/]
"""
import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from villageconnect.fusion import agreement_score, fuse        # noqa: E402
from villageconnect.stats import rho_calibration, wilson_interval  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--out", default="results")
    a = ap.parse_args()
    rows = list(csv.DictReader(open(a.csv, newline="", encoding="utf-8")))
    correct_text, rho, fused = [], [], []
    for r in rows:
        labels = [r["p1"], r["p2"], r["p3"]]
        img = (r.get("image_pred") or "").strip() or None
        res = fuse(labels, img)
        rho.append(agreement_score(labels))
        correct_text.append(res.text_label == r["true"])
        fused.append((res, r["true"]))
    n = len(rows)
    accepted = [(res, t) for res, t in fused if res.label is not None]
    cov = len(accepted) / n
    acc_acc = sum(res.label == t for res, t in accepted) / max(1, len(accepted))
    cal = rho_calibration(correct_text, rho)
    summary = {
        "n": n,
        "text_accuracy_all": sum(correct_text) / n,
        "text_accuracy_wilson95": wilson_interval(sum(correct_text) / n, n),
        "by_rho": {str(k): {"n": v[0], "accuracy": v[1]} for k, v in cal["by_rho"].items()},
        "auroc_error_detection": cal["auroc_error_detection"],
        "fusion_coverage": cov,
        "fusion_accuracy_on_accepted": acc_acc,
        "deferred": n - len(accepted),
        "note": "Report coverage and accuracy together; state how deferred complaints are scored.",
    }
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / "rho_reliability.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
