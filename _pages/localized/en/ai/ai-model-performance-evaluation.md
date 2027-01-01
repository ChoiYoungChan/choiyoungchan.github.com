---
layout: single
lang: en
locale: en-US
title: "AI model performance evaluation: metrics, data splits and validation workflow"
excerpt: "Understand confusion matrices, precision, recall, ROC, MSE and cross entropy and evaluate a reproducible classification example."
description: "Understand confusion matrices, precision, recall, ROC, MSE and cross entropy and evaluate a reproducible classification example."
permalink: /en/ai/ai-model-performance-evaluation/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-03-25
last_modified_at: 2027-01-01 22:36:25 +0900
---

## What is AI model performance evaluation?

Evaluation measures how accurately and efficiently a model predicts, classifies or generates under a defined test protocol. It enables comparing models, identifying errors and guiding changes to architecture, data or hyperparameters.

## Common performance metrics

| Metric | Definition |
| --- | --- |
| Accuracy | (TP+TN)/(TP+TN+FP+FN) |
| Precision | TP/(TP+FP) |
| Recall / TPR | TP/(TP+FN) |
| F1 | Harmonic mean of precision and recall |
| ROC curve | TPR plotted against FPR=FP/(FP+TN) at varying thresholds |
| Confusion matrix | Counts of actual and predicted class pairs |
| MSE | Mean squared prediction error |
| Cross entropy | Negative log probability of observed labels averaged over examples |

A loss function is the optimization objective while a metric summarizes task performance; they are not necessarily identical. For rare positives, precision-recall curves and average precision can be more informative than accuracy alone. For generative systems measure task-specific correctness, evidence agreement and completion, not only token loss.

## Worked example

```python
import numpy as np
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, roc_auc_score, average_precision_score, log_loss
)
y=np.array([1,0,1,0,0,1])
p=np.array([.8,.7,.6,.4,.1,.2])
pred=(p>=.5).astype(int)
print(confusion_matrix(y,pred,labels=[0,1]))
print("accuracy",accuracy_score(y,pred))
print("precision",precision_score(y,pred))
print("recall",recall_score(y,pred))
print("F1",f1_score(y,pred))
print("ROC AUC",roc_auc_score(y,p))
print("AP",average_precision_score(y,p))
print("log loss",log_loss(y,p))
```

The confusion matrix should be [[2,1],[1,2]], yielding accuracy, precision, recall and F1 of 2/3. ROC AUC compares ranking rather than one threshold; log loss evaluates probability predictions. Do not pick a threshold after inspecting the final test results.

## Evaluation workflow

1. Split into training, validation and test. Respect time order or groups when random splits would leak related data; use stratification when appropriate.
2. Choose an objective and optimizer for the task, fit on training data only.
3. Evaluate validation results to select hyperparameters and model architecture. Monitor overfit and underfit.
4. Use independent final test only after configuration is fixed.

## Practical checklist

Inspect the data distribution and class imbalance. Resampling belongs inside training folds; preserve realistic test prevalence. Record metrics with sample counts, confidence intervals or variability across seeds. Use meaningful thresholds and evaluate errors around important groups, and compare latency and cost on the intended hardware.

A good report shows what fails and why, not merely a high aggregate number. Confirm actual behavior in the system that uses the model before releasing it.

## Related guides

- [Imbalanced classification](/ai/ml-class-imbalance-precision-recall/)
- [Probability calibration](/ai/ml-probability-calibration-ece-brier/)
- [Golden dataset evaluation](/ai/llm-extraction-golden-dataset-evaluation/)
