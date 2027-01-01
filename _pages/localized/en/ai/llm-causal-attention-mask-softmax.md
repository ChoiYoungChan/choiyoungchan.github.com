---
layout: single
lang: en
locale: en-US
title: "Transformer causal attention masks: prevent future-token leakage and stabilize softmax"
excerpt: "Verify scaled dot-product attention and causal masking with equations, PyTorch tests, and training versus inference complexity."
description: "Verify scaled dot-product attention and causal masking with equations, PyTorch tests, and training versus inference complexity."
permalink: /en/ai/llm-causal-attention-mask-softmax/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 22:36:25 +0900
---

## A language model must not read the future during training

Autoregressive language modeling predicts the next token given preceding tokens. Even if the entire training sequence is processed jointly, the representation at position t cannot access subsequent observed tokens. Such future leakage would inflate performance during evaluation.

```text
p(x₁,…,x_T) = ∏t p(x_t | x₁,…,x_{t-1})
```

In practice, output at t predicts x_(t+1) by shifting labels. A causal mask restricts attention at t to the same or earlier positions.

## 1. Masked attention formula

For one head, Q and K have shape T×d_k, and V has shape T×d_v.

```text
S = Q Kᵀ / √d_k
M_ij = 0      (j ≤ i)
M_ij = -∞     (j > i)
A = softmax(S + M)   # per row
Y = A V
```

Setting future logits to negative infinity forces their softmax weights to zero. Scaling by √d_k compensates for typically larger inner products in high dimensions, preventing overly sharp softmax distributions.

## 2. Verify a PyTorch reference implementation

```python
import math
import torch

def causal_attention(q, k, v):
    t, d = q.shape
    assert k.shape == q.shape and v.shape[0] == t
    scores = q @ k.T / math.sqrt(d)
    future = torch.ones(t, t, dtype=torch.bool, device=q.device).triu(1)
    scores = scores.masked_fill(future, float("-inf"))
    weights = scores.softmax(dim=-1)
    return weights @ v, weights

torch.manual_seed(7)
q, k, v = (torch.randn(5, 8) for _ in range(3))
y, w = causal_attention(q, k, v)

assert torch.allclose(w.triu(1), torch.zeros_like(w))
assert torch.allclose(w.sum(dim=-1), torch.ones(5))

# Changing future keys and values must leave earlier outputs unchanged
k2, v2 = k.clone(), v.clone()
k2[3:] += 100
v2[3:] -= 100
y2, _ = causal_attention(q, k2, v2)
assert torch.allclose(y[:3], y2[:3], atol=1e-6)
```

The test validates the contract of one attention function. For a full model, mutate future input tokens and verify unchanged past logits, using evaluation mode to disable dropout. The expected attention weights form a lower triangular matrix with each row summing to one.

## 3. Numerical stability and entirely masked rows

A naive softmax can overflow when exponentiating large logits. Subtract the row maximum before exponentiating or use the framework's stable built-in softmax. Combining padding and causal masks may leave an entire row masked. The ordinary definition of softmax(-∞,…,-∞) is undefined; check whether the specific implementation allows such rows, returns zeros, or signals an invalid input. Boolean masks differ between APIs: True can mean either allowed or blocked.

## 4. Training and inference cost

Training can compute all positions in parallel. A conventional attention matrix requires O(T²) memory and roughly O(T²d) operations per head. Autoregressive inference generates tokens one at a time and stores past K,V in a KV cache to avoid recomputation. Cache memory grows with context length, layers, heads and head dimensions.

PyTorch scaled_dot_product_attention may use optimized kernels depending on inputs and hardware. Compare its outputs against the reference and check mask semantics explicitly. An implementation that is fast but leaks future tokens is invalid, regardless of held-out loss.

## References
- [Vaswani et al., Attention Is All You Need (2017)](https://arxiv.org/abs/1706.03762)
- [PyTorch scaled_dot_product_attention](https://docs.pytorch.org/docs/stable/generated/torch.nn.functional.scaled_dot_product_attention.html)
- [PyTorch Softmax](https://docs.pytorch.org/docs/stable/generated/torch.nn.Softmax.html)
