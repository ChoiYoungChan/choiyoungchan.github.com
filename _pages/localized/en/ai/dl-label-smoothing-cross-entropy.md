---
layout: single
lang: en
locale: en-US
title: "Label smoothing in deep learning: how cross entropy changes"
excerpt: "Derive label smoothing for classification, verify it in PyTorch, and evaluate accuracy and calibration."
description: "Derive label smoothing for classification, verify it in PyTorch, and evaluate accuracy and calibration."
permalink: /en/ai/dl-label-smoothing-cross-entropy/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: "On this page"
date: 2027-01-01 10:11:01 +0900
last_modified_at: 2027-01-01 10:46:41 +0900
---

## Should a classifier always push the correct class toward probability one?

One-hot targets assign probability one to the true class. With finite training data or noisy labels, a classifier can become excessively confident. Label smoothing regularizes training by softening the target distribution.

## 1. Formula and gradient

For C classes, correct class y, and smoothing factor ε, mixing the target with a uniform distribution gives:

```text
q_k = (1-ε) · 1[k=y] + ε/C
L = -Σ q_k log p_k
∂L/∂z_k = p_k - q_k
```

For C=4 and ε=0.1, the correct target has probability 0.925 and the remaining classes each have probability 0.025. Because the target for incorrect classes is nonzero, this objective does not require extreme logit differences.

## 2. Reproducible PyTorch example

```python
import torch
import torch.nn.functional as F

z = torch.tensor([[3., 0., -1., -2.]])
y = torch.tensor([0])
eps = 0.1
q = F.one_hot(y, num_classes=4).float() * (1-eps) + eps/4
manual = -(q * z.log_softmax(dim=-1)).sum(dim=-1).mean()
builtin = F.cross_entropy(z, y, label_smoothing=eps)
assert torch.allclose(manual, builtin)
print(q.tolist())
print(float(builtin))
```

The expected q is approximately [0.925, 0.025, 0.025, 0.025]; both losses should agree. Pass logits into cross_entropy. Applying softmax first changes the intended computation.

## 3. Experimental design

Compare ε=0, 0.05, and 0.1 with the same seeds, data splits, and training steps. Track validation accuracy, NLL, Brier score, and ECE. Reserve the test set for the final comparison. The effects depend on the evaluation distribution and class imbalance; neither accuracy nor calibration is guaranteed to improve.

For knowledge distillation, where the teacher's relationships between classes matter, smoothing may remove useful information. Compare the teacher and student policies separately.

## References

- [PyTorch CrossEntropyLoss](https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html)
- [Probability calibration and ECE (Korean)](/ai/ml-probability-calibration-ece-brier/)

