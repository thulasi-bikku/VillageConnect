# VillageConnect: evaluation and reference-implementation package

Companion code for the manuscript *VillageConnect: An AI-Assisted Multimodal Framework for Rural
Grievance Management with Automated Escalation and Public Transparency*.

This package contains pure-Python reference implementations of the algorithmic components described
in the paper, the scripts that regenerate every derived number and figure, and unit tests. It is meant
to be merged into the main application repository (web portal, React Native app, Supabase schema and
Edge Functions) at <https://github.com/thulasi-bikku/VillageConnect>; it does not replace it.

## Contents

| Path | Manuscript reference | Description |
|---|---|---|
| `src/villageconnect/fusion.py` | Eqs. 2-3, Proposition 1 | Agreement score rho, plurality label, decision-level fusion |
| `src/villageconnect/classifier.py` | Section 4.4 | Three-prompt ensemble, label normalisation, keyword fall-back, Anthropic client wrapper |
| `src/villageconnect/prompts.py` | Section 5.2 | The three prompts and decoding parameters |
| `src/villageconnect/escalation.py` | Eq. 4, Proposition 2 | Finite-state escalation engine (7/14/21 days, 6-hour scheduler) |
| `src/villageconnect/index.py` | Eqs. 5, 6, 9-12 | Performance index, shrinkage, weight-robustness diagnostics, alert rule |
| `src/villageconnect/deadline_model.py` | Eqs. 13-15 | Log-normal deadline-design model |
| `src/villageconnect/stats.py` | Eqs. 7-8 | Wilson interval, McNemar test and sample size, bootstrap, calibration of rho |
| `src/villageconnect/cost.py` | Eq. 16 | Operating-cost model |
| `scripts/run_simulations.py` | Section 8 | Seeded simulations; writes `data/simulation_results.json` |
| `scripts/make_figures.py` | Figures 1-12 | Regenerates figures (400 dpi PNG and vector PDF) |
| `scripts/reproduce_tables.py` | Tables 5, 7, 13 | Prints intervals, sample sizes and costs |
| `scripts/evaluate_rho.py` | Section 5.5 | Reliability of rho and coverage/accuracy of the fusion rule from item-level predictions |
| `tests/test_core.py` | | 26 unit tests, including checks against the manuscript's numbers |
| `docs/original_screenshots/` | Figures 4, 5, 7 | Screenshots of the running application |

## Installation

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
pytest -q
```

Python 3.9 or later. The optional `anthropic` package is required only for live classification.

## Reproducing the reported results

```bash
python scripts/reproduce_tables.py      # Wilson intervals, power analysis, cost table
python scripts/run_simulations.py       # index and deadline simulations (fixed seeds)
python scripts/make_figures.py          # all figures in docs/figures
```

Simulation outputs are deterministic. Items marked "Tier F" in the manuscript are produced by these
scripts and are model-based, not field observations.

## Evaluating your own predictions

`scripts/evaluate_rho.py` expects a CSV with the columns `id,true,p1,p2,p3,image_pred`
(`image_pred` may be empty). It reports accuracy by value of rho, the AUROC of rho as an error
detector, and the coverage and accuracy of the fusion rule. Because the fusion rule never changes the
text label (Proposition 1), always report coverage together with accuracy and state how deferred
complaints are scored.

```python
from villageconnect.classifier import PromptEnsembleClassifier, anthropic_completion
clf = PromptEnsembleClassifier(anthropic_completion("claude-sonnet-4-5"))
print(clf.classify("The borewell pump near the school has been broken for a week"))
```

## Data

No citizen data are included. The 500-item text benchmark, the image partitions and the multimodal
subset are described in `data/README.md`; see that file for the expected layout and for the number of
complaints in the multimodal subset that the manuscript calls n_mm.

## Notes on reproducibility

* The model version is fixed (`claude-sonnet-4-5`) because LLM output depends on the model version
  and on the wording of the prompts. A different version requires re-evaluation.
* Deterministic decoding (temperature 0) reduces but does not eliminate variation between calls.
* Prices in `cost.py` are the list prices at the time of the experiments; recompute before budgeting.

## Licence and citation

Code is released under the MIT licence (see `LICENSE`); change it if the main repository uses a
different licence. Please cite the manuscript using `CITATION.cff`.
