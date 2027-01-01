---
layout: single
lang: en
locale: en-US
title: "Probability calibration and ECE: what does 90% confidence mean?"
excerpt: "Implement binary calibration statistics, expected calibration error, reliability diagrams and Brier score using NumPy."
description: "Implement binary calibration statistics, expected calibration error, reliability diagrams and Brier score using NumPy."
permalink: /en/ai/ml-probability-calibration-ece-brier/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 22:36:25 +0900
---

## Accuracy and predicted probability measure different things

If only 60% of samples assigned positive probability 90% are actually positive, the classifier is overconfident. High classification accuracy does not imply meaningful probability estimates. Calibration matters in inspection, anomaly detection and risk-based prioritization.

For a calibrated binary prediction p̂, ideally P(Y=1|p̂=p)=p. Finite datasets cannot reliably estimate this at every probability, so compare mean probability with observed frequency by bin.

## 1. Expected Calibration Error (ECE)

```text
ECE = Σ_m (|B_m| / n) × |mean(p̂ in B_m) - mean(y in B_m)|
```

This implementation calculates bin errors for binary positive probabilities. Definitions can differ from top-label confidence ECE in multiclass classification.

```python
import numpy as np

def calibration_stats(y, p, bins=10):
    y = np.asarray(y, dtype=float)
    p = np.asarray(p, dtype=float)
    if y.ndim != 1 or y.shape != p.shape or y.size == 0:
        raise ValueError("matching nonempty 1D arrays required")
    if not np.isin(y, [0, 1]).all() or not np.isfinite(p).all():
        raise ValueError("binary labels and finite probabilities required")
    if np.any((p < 0) | (p > 1)) or bins <= 0:
        raise ValueError("invalid probabilities or bins")

    index = np.minimum((p * bins).astype(int), bins - 1)
    ece = 0.0
    rows = []
    for b in range(bins):
        mask = index == b
        if not mask.any():
            continue
        mean_p, freq = p[mask].mean(), y[mask].mean()
        count = int(mask.sum())
        ece += count / len(y) * abs(mean_p - freq)
        rows.append((count, mean_p, freq))

    brier = np.mean((p - y) ** 2)
    return ece, brier, rows

y = [1, 0, 1, 0]
p = [0.9, 0.9, 0.2, 0.2]
ece, brier, rows = calibration_stats(y, p)
assert np.isclose(ece, 0.35)
assert np.isclose(brier, 0.375)
```

The .9 bin and .2 bin each contain 50% positive observations. Their absolute errors are .4 and .3, yielding equally weighted ECE=.35. The Brier score is (.01+.81+.64+.04)/4=.375.

## 2. Brier score and reliability diagrams

The Brier score E[(p̂-y)²] is lower for more accurate probability predictions. Unlike binned ECE, it responds to individual squared probability errors. In reliability diagrams, use bin mean predicted probability on the x-axis and observed positive fraction on the y-axis. Points close to the diagonal indicate good calibration within those bins.

Bin estimates can be noisy when counts are low. Report counts, confidence intervals and Brier alongside ECE. Moreover, ECE depends on binning, so specify the number of bins and boundaries. For example, identical ECEs may conceal different patterns of under- and overconfidence.

## 3. Calibration methods

- Platt scaling fits a logistic regression to model scores.
- Isotonic regression learns a monotonically increasing nonparametric mapping; small calibration samples can overfit.
- Temperature scaling divides softmax logits by a positive scalar T.

Fit the calibrator on separate calibration data or valid cross-validation predictions, not training predictions. Evaluate on another independent test set, and monitor distribution shifts that may degrade calibration.

## 4. A comparison experiment

Compare ROC-AUC, accuracy, ECE and Brier on identical test data and prevalence. Report ranking and calibration metrics before and after calibration and precision/recall at the actual operating threshold. In high-stakes settings such as healthcare, research metrics alone are insufficient to establish deployment suitability.

## References
- [scikit-learn: Probability calibration](https://scikit-learn.org/stable/modules/calibration.html)
- [Guo et al., On Calibration of Modern Neural Networks (2017)](https://proceedings.mlr.press/v70/guo17a.html)
