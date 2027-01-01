---
layout: single
lang: en
locale: en-US
title: "Gradient accumulation: normalize loss for uneven microbatches"
excerpt: "Derive the correct sample-weighted mean gradient and verify equivalence to a full batch in PyTorch."
description: "Derive the correct sample-weighted mean gradient and verify equivalence to a full batch in PyTorch."
permalink: /en/ai/dl-gradient-accumulation-uneven-microbatches/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 11:32:34 +0900
last_modified_at: 2027-01-01 11:32:34 +0900
---

## Does splitting a batch due to memory limits produce the same learning?

Gradient accumulation adds gradients over small batches, then performs one optimizer update. Equivalence requires computing the gradient of the mean per-sample loss at the same parameter values.

## 1. Averaging unequal batches

For microbatch i of size n_i with mean loss L_i, the overall loss is Σ(n_i·L_i)/Σn_i. For sizes 2, 2, and 1, weight them by 2/5, 2/5, and 1/5. Averaging the three means equally overweights the last sample.

## 2. Reproduce in PyTorch

```python
import torch
import torch.nn.functional as F

torch.manual_seed(7)
model = torch.nn.Linear(3, 2)
x = torch.randn(5, 3)
y = torch.tensor([0, 1, 0, 0, 1])

def grad_full():
    model.zero_grad()
    F.cross_entropy(model(x), y).backward()
    return [p.grad.clone() for p in model.parameters()]

def grad_accum():
    model.zero_grad()
    for xb, yb in zip(x.split(2), y.split(2)):
        loss_sum = F.cross_entropy(model(xb), yb, reduction="sum")
        (loss_sum / len(y)).backward()
    return [p.grad.clone() for p in model.parameters()]

assert all(torch.allclose(a, b, atol=1e-6)
           for a, b in zip(grad_full(), grad_accum()))
```

Using a linear model and unweighted cross entropy, compare the gradient over five samples with accumulated gradients over 2+2+1 samples.

## 3. Real training considerations

Call optimizer.zero_grad once at the beginning of the accumulation window and optimizer.step once at its end. Apply gradient clipping to the fully accumulated gradient. For masked language-model objectives, check whether the denominator must be the number of valid tokens rather than samples.

BatchNorm statistics, dropout, random operations, and floating-point rounding can prevent identical learning trajectories. In distributed training, account for the gradient averaging convention if workers have different numbers of valid samples.

## References

- [PyTorch autograd](https://docs.pytorch.org/docs/stable/autograd.html)
- [PyTorch CrossEntropyLoss](https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html)
