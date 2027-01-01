---
layout: single
lang: en
locale: en-US
title: "Imbalanced classification: why 99% accuracy can miss every defect"
excerpt: "Analyze precision–recall curves, average precision, class weighting, and thresholds for imbalanced datasets."
description: "Analyze precision–recall curves, average precision, class weighting, and thresholds for imbalanced datasets."
permalink: /en/ai/ml-class-imbalance-precision-recall/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 22:36:25 +0900
---

## High accuracy does not guarantee useful classification

With 990 good parts and ten defective parts, a model classifying everything as normal has accuracy of 99%, yet detects none of the failures. Examine which kinds of errors occur rather than only overall correctness.

```text
Precision = TP / (TP + FP)
Recall    = TP / (TP + FN)
F1        = 2 × Precision × Recall / (Precision + Recall)
```

When false positives and false negatives have different operational costs, F1 alone cannot identify the best model.

## 1. Precision-recall curves and average precision (AP)

Changing the decision threshold changes how many outputs are positive, moving precision and recall. AP weights precision by the successive increments of recall and does not always equal trapezoidal PR-AUC.

```python
import numpy as np
from sklearn.metrics import (
    accuracy_score, average_precision_score,
    precision_score, recall_score, confusion_matrix
)

y = np.array([0] * 990 + [1] * 10)
# Identical scores contain no ranking information
scores = np.full(len(y), 0.01)
pred = scores >= 0.5

assert np.isclose(accuracy_score(y, pred), 0.99)
assert recall_score(y, pred, zero_division=0) == 0
assert np.isclose(average_precision_score(y, scores), 0.01)
print(confusion_matrix(y, pred))
```

The tied-score example yields AP=0.01. Random rankings have a baseline around the positive prevalence; precision and AP change with prevalence, so compare systems on a shared evaluation population.

## 2. Class-weighted loss and sampling

```text
L = -w₁ y log(p) - w₀ (1-y) log(1-p)
```

Increasing the positive class weight makes its errors more important during optimization. It does not automatically maintain probability calibration under the original distribution. Oversampling and undersampling also change the training distribution. Evaluate under representative production prevalence and calibrate separately when necessary.

## 3. Select thresholds based on costs

```python
from sklearn.metrics import confusion_matrix

def threshold_cost(y, scores, threshold, fp_cost, fn_cost):
    pred = scores >= threshold
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    return fp * fp_cost + fn * fn_cost

# Select thresholds using validation data only
y_val = np.array([0, 0, 1, 0, 1, 1])
s_val = np.array([.1, .3, .4, .5, .6, .8])
thresholds = np.unique(np.r_[0.0, s_val, 1.0])
best = min(thresholds,
           key=lambda t: threshold_cost(y_val, s_val, t, 1, 5))
print(best)
```

The fictitious example uses false-negative cost 5 and false-positive cost 1; actual costs depend on the product and process. If costs are linear and p is a correctly calibrated probability, predict positive when p ≥ C_FP/(C_FP+C_FN). This comes from comparing expected costs: positive prediction costs (1-p)C_FP, negative prediction costs p C_FN.

With the sample data, threshold .4 costs one false positive and no false negatives. At .6, one true positive is missed, costing five. The objective therefore favors recall at a lower threshold.

## 4. Verification

Separate training, threshold selection, and final test data. Record real prevalence, and oversample only within training splits. Duplicate samples in validation distort generalization estimates. Include positive count, confusion matrix, AP, PR curve, and errors at the operational threshold in reports.

A relevant operational example is defect inspection: if each false alarm requires manual reinspection, estimate its time cost separately from the customer cost of an escaped defect. This transforms a statistical comparison into a decision with measurable consequences.

## References
- [scikit-learn: Precision-Recall](https://scikit-learn.org/stable/auto_examples/model_selection/plot_precision_recall.html)
- [scikit-learn: average_precision_score](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html)
- [Davis and Goadrich, The Relationship Between Precision-Recall and ROC Curves (2006)](https://doi.org/10.1145/1143844.1143874)
