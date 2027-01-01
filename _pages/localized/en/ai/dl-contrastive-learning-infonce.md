---
layout: single
lang: en
locale: en-US
title: "Contrastive learning and InfoNCE: learn embeddings with positive and negative pairs"
excerpt: "Derive the InfoNCE objective and implement symmetric contrastive learning with normalized embeddings, temperature and in-batch negatives in PyTorch."
description: "Derive the InfoNCE objective and implement symmetric contrastive learning with normalized embeddings, temperature and in-batch negatives in PyTorch."
permalink: /en/ai/dl-contrastive-learning-infonce/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 01:25:07 +0900
last_modified_at: 2027-01-01 22:36:25 +0900
---

## Learning representations that bring related inputs together

Search, image-text matching and self-supervised learning map inputs to meaningful embedding spaces. Contrastive learning increases similarity between related inputs and learns to distinguish unrelated pairs.

Two valid augmentations of the same image can form a positive pair; other images in the batch can provide negative candidates. However, different inputs with the same underlying meaning may become false negatives. This distinction is central to dataset design.

## 1. The one-direction InfoNCE objective

Let N be the batch size. The anchor u_i and its positive v_i are L2-normalized, so their dot product equals cosine similarity.

```text
s_ij = (u_iᵀ v_j) / τ
L_i = -log(exp(s_ii) / Σ_j exp(s_ij))
L = (1/N) Σ_i L_i
```

Each row is an N-class cross-entropy problem whose correct class is its diagonal column i. The temperature τ controls how strongly the loss emphasizes differences in similarity. Lower τ sharpens the probability distribution and amplifies sensitivity to difficult negatives. Very low temperatures can also magnify noise.

## 2. Implementation in PyTorch

```python
import torch
import torch.nn.functional as F

def symmetric_infonce(a, b, temperature=0.1):
    if a.ndim != 2 or a.shape != b.shape or a.shape[0] < 2:
        raise ValueError("matching embedding batches, N >= 2 required")
    if temperature <= 0:
        raise ValueError("positive temperature required")

    u = F.normalize(a, dim=-1)
    v = F.normalize(b, dim=-1)
    logits = u @ v.T / temperature
    labels = torch.arange(len(a), device=a.device)
    return 0.5 * (F.cross_entropy(logits, labels)
                + F.cross_entropy(logits.T, labels))

a = torch.eye(4, requires_grad=True)
b = torch.eye(4)
aligned = symmetric_infonce(a, b)
shuffled = symmetric_infonce(a, b.roll(1, 0))
assert aligned < shuffled
aligned.backward()
assert a.grad is not None
```

We average the forward and backward losses so both directions learn the same alignment. The identity matrix produces perfectly aligned unit vectors; rotating the positive rows shifts the true matches away from the diagonal, increasing the loss. Backpropagation through the aligned loss verifies that the gradient reaches the anchor embeddings.

Check whether both directions are appropriate for your data. Zero vectors do not define a valid cosine direction even though normalization libraries avoid division by zero, so inspect vector norms and encoder outputs.

## 3. Batch size and negative candidates

The similarity matrix has N×N entries and computation costs roughly O(N²d) for embedding dimension d. Increasing N adds negatives but also increases computation and memory. A float32 matrix of 4096×4096 alone occupies approximately 64 MiB, before gradients and intermediate activations.

When a search query has multiple relevant documents, treating only one diagonal position as positive can teach the model that other relevant documents are negatives. Consider multi-positive objectives, group-wise sampling or verified negative construction instead.

## 4. Evaluation

Measure Recall@k, MRR or nDCG on independent query/document test data, not only training loss. Group augmented siblings into the same train/test split to prevent leakage. Change temperature, batch size, negative sampling and embedding dimension individually. Evaluate index storage and inference costs along with retrieval accuracy.

## References
- [van den Oord et al., Representation Learning with Contrastive Predictive Coding (2018)](https://arxiv.org/abs/1807.03748)
- [Chen et al., A Simple Framework for Contrastive Learning of Visual Representations (2020)](https://proceedings.mlr.press/v119/chen20j.html)
- [PyTorch CrossEntropyLoss](https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html)
