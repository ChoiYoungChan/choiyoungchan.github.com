---
layout: single
lang: en
locale: en-US
title: "Exploding gradients and gradient clipping: control backpropagation norms"
excerpt: "Analyze gradient growth with the chain rule and Jacobian norms and practice global norm clipping in PyTorch."
description: "Analyze gradient growth with the chain rule and Jacobian norms and practice global norm clipping in PyTorch."
permalink: /en/ai/dl-gradient-clipping-exploding-gradients/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 22:36:25 +0900
---

## Why does loss suddenly spike or become NaN?

Deep or long-sequence models can train smoothly before one mini-batch causes a loss spike. Invalid data and numerical instability can contribute, as can excessively large parameter updates caused by large gradients. Gradient clipping bounds gradient magnitude; it does not automatically solve architectural defects or invalid inputs.

## 1. Gradient size in backpropagation

Let h_t=F_t(h_(t-1)) and J_t=∂F_t/∂h_(t-1). The gradient with respect to initial activation is

```text
∇h0 L = J1ᵀ J2ᵀ ... JTᵀ ∇hT L

||∇h0 L||₂ ≤ (∏t ||Jt||₂) · ||∇hT L||₂
```

Here the operator norm is the spectral norm. When the product can become large, some gradient directions can grow quickly; products with norms below one can lead to vanishing gradients. The inequality is an upper bound, not a guarantee, because singular-vector alignment and nonlinear activations affect actual magnitudes.

## 2. Global norm clipping

Concatenate parameter gradients into vector g and choose threshold c>0.

```text
g' = g · min(1, c / ||g||₂)  (||g||₂ > 0)
g' = 0                       (g = 0)
```

Only when ||g|| exceeds c does ideal clipping apply a common scale, preserving direction while reducing the L2 norm to c. In plain SGD the update norm is bounded by ηc. For momentum or adaptive optimizers like Adam, the ultimate parameter change need not satisfy the same bound.

## 3. PyTorch training example

```python
import torch
from torch import nn

torch.manual_seed(42)
model = nn.Sequential(nn.Linear(8, 64), nn.Tanh(), nn.Linear(64, 1))
opt = torch.optim.AdamW(model.parameters(), lr=1e-3)

for step in range(20):
    x = torch.randn(32, 8)
    target = 3 * x[:, :1] + 0.1 * torch.randn(32, 1)
    opt.zero_grad(set_to_none=True)
    loss = nn.functional.mse_loss(model(x), target)
    loss.backward()

    before = nn.utils.clip_grad_norm_(
        model.parameters(), max_norm=1.0, error_if_nonfinite=True
    )
    opt.step()
    print(step, float(loss.detach()), float(before))
```

The returned before value is the total norm before clipping. Log it to assess threshold choice. When using AMP with GradScaler, unscale gradients before clipping. With gradient accumulation, clip once after accumulating, immediately before the optimizer step.

## 4. Controlled experiments

| Experiment | Change |
| --- | --- |
| A | No clipping |
| B | max_norm=1.0 |
| C | max_norm=5.0 |

Keep initial weights, batch order, optimizer and learning rate fixed. Compare training and validation loss, gradient-norm distribution, clipping ratio and nonfinite counts. If every step clips, reconsider threshold, data scale and learning rate. If NaNs occur, investigate inputs, normalization, log/exp operations and precision.

Clipping does not solve vanishing gradients or guarantee low generalization error. Diagnose the actual failure rather than masking all training issues with one threshold.

## References
- [Pascanu et al., On the difficulty of training Recurrent Neural Networks (ICML 2013)](https://proceedings.mlr.press/v28/pascanu13.html)
- [PyTorch: clip_grad_norm_](https://docs.pytorch.org/docs/stable/generated/torch.nn.utils.clip_grad_norm_.html)
- [PyTorch: Automatic Mixed Precision examples](https://docs.pytorch.org/docs/stable/notes/amp_examples.html)
