---
layout: single
lang: en
locale: en-US
title: "BatchNorm vs LayerNorm: normalization axes, training and inference"
excerpt: "Compare the statistical axes and train/eval behavior of Batch Normalization and Layer Normalization using PyTorch tensors."
description: "Compare the statistical axes and train/eval behavior of Batch Normalization and Layer Normalization using PyTorch tensors."
permalink: /en/ai/dl-batchnorm-layernorm-normalization-axes/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 00:18:52 +0900
last_modified_at: 2027-01-01 22:36:25 +0900
---

## Which axes define the normalization?

Normalizing intermediate activations can help optimize neural networks. Both Batch Normalization and Layer Normalization use means and variances, yet compute the statistics over different axes and behave differently during training and inference.

Let an input matrix X have shape (N,D), with N samples and D features:

```text
BatchNorm: μ_d = (1/N) Σ_n X_nd
           σ²_d = (1/N) Σ_n (X_nd - μ_d)²

LayerNorm: μ_n = (1/D) Σ_d X_nd
           σ²_n = (1/D) Σ_d (X_nd - μ_n)²

normalize: y = γ · (x - μ) / √(σ² + ε) + β
```

BatchNorm computes per-feature statistics across the batch. LayerNorm computes statistics over specified final dimensions within each sample. In CNNs, BatchNorm2d computes channel-wise statistics over N,H,W. This distinction matters whenever a model sees batches of unequal sizes.

## 1. A PyTorch experiment

```python
import torch
from torch import nn

x = torch.tensor([[1., 2., 3.],
                  [10., 20., 30.],
                  [3., 6., 9.]])

bn = nn.BatchNorm1d(3, affine=False)
ln = nn.LayerNorm(3, elementwise_affine=False)
bn.train()

y_bn = bn(x)
y_ln = ln(x)

assert torch.allclose(y_bn.mean(dim=0), torch.zeros(3), atol=1e-6)
assert torch.allclose(y_ln.mean(dim=1), torch.zeros(3), atol=1e-6)
print(y_bn)
print(y_ln)
```

Disable affine parameters to observe normalization before the learned γ and β transform it. The variance can be slightly below one due to ε. Constant features or samples are particularly affected: if all inputs are equal, the normalized output is zero rather than causing division by zero.

## 2. Sensitivity to batch composition

```python
x2 = x.clone()
x2[1] += 1000

assert not torch.allclose(bn(x)[0], bn(x2)[0])
assert torch.allclose(ln(x)[0], ln(x2)[0])
```

In training mode BatchNorm may produce a different output for an unchanged sample if its batch neighbors change. LayerNorm in the example computes each sample's statistics independently. With typical settings, BatchNorm updates running statistics during training and uses them in eval mode; track_running_stats=False changes this behavior. LayerNorm usually computes statistics over the same axes in both modes.

An intuitive comparison:

| Method | Statistics over | Main implication |
| --- | --- | --- |
| BatchNorm1d (N,D) | N per feature | Outputs depend on training batch composition |
| BatchNorm2d (N,C,H,W) | N,H,W per channel | Shares channel statistics across spatial positions |
| LayerNorm (N,D) | D per sample | Independent of other samples |

## 3. Why LayerNorm is useful in Transformers

When an LLM hidden state has shape (batch, sequence, hidden), nn.LayerNorm(hidden) normalizes the hidden features for each token. Statistics do not directly incorporate other tokens or samples. This is convenient for batch size one and variable-length sequences.

RMSNorm is related but scales by the root mean square without subtracting the mean. Replacing LayerNorm in a pretrained model with RMSNorm does not guarantee equivalent functionality. The location of normalization relative to residual blocks matters too.

## 4. Experimental design

Compare training loss distributions and validation loss with batch sizes 2, 16 and 128. For BatchNorm, consider incomplete final batches and how statistics are collected across distributed devices. Check that model.eval() is called during inference. For example, BatchNorm1d training on a (1,D) tensor with a single sample per channel is not supported; LayerNorm can still normalize D features of that sample.

When changing a normalization layer, keep initialization, learning rate and residual positions fixed. Record throughput and memory alongside validation metrics so an optimization benefit is not confused with an unrelated resource tradeoff.

## References
- [Ioffe and Szegedy, Batch Normalization (2015)](https://proceedings.mlr.press/v37/ioffe15.html)
- [Ba et al., Layer Normalization (2016)](https://arxiv.org/abs/1607.06450)
- [PyTorch BatchNorm1d](https://docs.pytorch.org/docs/stable/generated/torch.nn.BatchNorm1d.html)
- [PyTorch LayerNorm](https://docs.pytorch.org/docs/stable/generated/torch.nn.LayerNorm.html)
