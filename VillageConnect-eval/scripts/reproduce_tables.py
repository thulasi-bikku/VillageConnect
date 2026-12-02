"""Print the derived quantities of the manuscript (Tables 5, 7, 13 and Eq. 8, 13)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from villageconnect import cost, stats as vs  # noqa: E402

print("Wilson intervals (Table: accuracy)")
for name, p, n in [("Claude ensemble", .87, 500), ("BERT", .83, 500), ("TF-IDF+SVM", .71, 500),
                   ("Keyword", .62, 500), ("ResNet-50", .79, 480)]:
    lo, hi = vs.wilson_interval(p, n)
    print(f"  {name:16s} n={n}  {p:.0%}  [{lo*100:.1f}, {hi*100:.1f}]")
print("Interval for 89% by subset size")
for n in (50, 100, 200, 300, 500):
    lo, hi = vs.wilson_interval(.89, n)
    print(f"  n={n:4d}  [{lo*100:.1f}, {hi*100:.1f}]  half-width {(hi-lo)/2*100:.1f} pp")
print("McNemar sample size (80% power, alpha 0.05)")
for d in (0.02, 0.03):
    for psi in (0.05, 0.10, 0.15):
        print(f"  delta={d}  psi={psi}  n={vs.mcnemar_sample_size(d, psi):.0f}")
print("Cost per complaint (USD):", round(cost.cost_per_complaint(), 5))
for v, row in cost.monthly_table().items():
    print(f"  {v:6d} complaints  total USD {row['total']}")
