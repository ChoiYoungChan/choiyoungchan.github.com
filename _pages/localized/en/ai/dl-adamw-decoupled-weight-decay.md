---
layout: single
lang: en
locale: en-US
title: "AdamW explained: decoupled weight decay versus L2 regularization"
excerpt: "Compare L2 equivalence for plain SGD, adaptive scaling in Adam and decoupled weight decay in AdamW."
description: "Compare L2 equivalence for plain SGD, adaptive scaling in Adam and decoupled weight decay in AdamW."
permalink: /en/ai/dl-adamw-decoupled-weight-decay/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 22:36:25 +0900
---

## Why are Adam and AdamW separate optimizers?

L2 regularization and weight decay limit weight magnitudes to help address overfitting. They can be equivalent for plain SGD under a consistent definition but are not identical with adaptive optimizers.

## 1. Equivalence in SGD

For J(w)=L(w)+(λ/2)‖w‖² the gradient is ∇L(w)+λw.

```text
w_(t+1) = w_t - η(∇L(w_t)+λw_t)
        = (1-ηλ)w_t - η∇L(w_t)
```

With the same learning rate η and decay λ, plain SGD using this L2 penalty is equivalent to multiplicative weight decay.

## 2. Why Adam differs

Adam estimates first and second gradient moments:

```text
g_t = ∇L(w_t)
m_t = β1 m_(t-1) + (1-β1)g_t
v_t = β2 v_(t-1) + (1-β2)g_t²
update = m̂_t / (√v̂_t + ε)
```

If L2 is added to the gradient, λw_t enters both moments. Since adaptive denominator scales differ across parameters, the effective weight shrinkage is not uniform. AdamW decouples gradient updates and decay:

```text
w_(t+1) = (1-ηλ)w_t - η·update(g_t)
```

The decay term is separate from the adaptive gradient moments. This does not universally guarantee better validation results.

## 3. PyTorch experiment

```python
import torch
from torch import nn

torch.manual_seed(7)
x = torch.randn(64, 10)
y = 0.4 * x[:, :1] + 0.1 * torch.randn(64, 1)
initial = nn.Linear(10, 1).state_dict()

for method in ["L2", "AdamW"]:
    model = nn.Linear(10, 1)
    model.load_state_dict(initial)

    if method == "L2":
        opt = torch.optim.Adam(model.parameters(), lr=1e-2)
    else:
        opt = torch.optim.AdamW(model.parameters(), lr=1e-2,
                               weight_decay=0.1)

    for _ in range(100):
        opt.zero_grad(set_to_none=True)
        loss = nn.functional.mse_loss(model(x), y)
        if method == "L2":
            # For a consistent comparison, include biases in this example.
            loss = loss + 0.05 * sum(p.square().sum()
                                     for p in model.parameters())
        loss.backward()
        opt.step()

    print(method, model.weight.detach().norm().item())
```

The explicit L2 coefficient .05 is λ/2 with λ=.1. Use identical initial states and data to observe the different updates. Extend this experiment with held-out validation data and several seeds; record both prediction error and weight norm. Weight norm by itself is not evidence of better generalization.

## 4. Configuration details

Some architectures exclude biases or normalization parameters from weight decay using separate parameter groups. This is not universally necessary; validate per model and task.

Decay strength per update is ηλ, so learning-rate schedules and total step count affect cumulative shrinkage even with the same weight_decay setting. Gradient clipping can also affect an L2 penalty included in the loss differently from decoupled decay. Confirm the actual order of operations in your optimizer.

## References
- [Loshchilov and Hutter, Decoupled Weight Decay Regularization (ICLR 2019)](https://arxiv.org/abs/1711.05101)
- [Kingma and Ba, Adam: A Method for Stochastic Optimization](https://arxiv.org/abs/1412.6980)
- [PyTorch AdamW](https://docs.pytorch.org/docs/stable/generated/torch.optim.AdamW.html)
