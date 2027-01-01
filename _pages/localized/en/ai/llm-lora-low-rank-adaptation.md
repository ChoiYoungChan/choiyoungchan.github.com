---
layout: single
lang: en
locale: en-US
title: "LoRA low-rank adaptation: parameter counts, memory and weight merging"
excerpt: "Explain ΔW=BA, rank and scaling, frozen weights and merge equivalence using a PyTorch Linear example."
description: "Explain ΔW=BA, rank and scaling, frozen weights and merge equivalence using a PyTorch Linear example."
permalink: /en/ai/llm-lora-low-rank-adaptation/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 22:36:25 +0900
---

## Adapt a pretrained model without training every weight

Updating all parameters of a large model requires gradients and optimizer states for those weights. Low-Rank Adaptation (LoRA) freezes base weights in selected linear layers and trains small low-rank matrices instead.

```text
ΔW = (α/r) B A
A ∈ R^(r×in)
B ∈ R^(out×r)
y = W x + ΔW x
```

For a weight W∈R^(out×in), the adapter trains r(in+out) parameters. At in=out=4096 and rank=8, this is 65,536 rather than 16,777,216, or roughly 0.39% of the base weight count. Across an actual model, add the parameters of every adapted module and any other trainable weights.

## 1. Minimal LoRA Linear in PyTorch

```python
import torch
from torch import nn
import torch.nn.functional as F

class LoRALinear(nn.Module):
    def __init__(self, base: nn.Linear, rank: int, alpha: float):
        super().__init__()
        if rank <= 0:
            raise ValueError("rank must be positive")
        self.base = base
        self.base.requires_grad_(False)
        self.scale = alpha / rank
        self.A = nn.Parameter(
            base.weight.new_empty(rank, base.in_features)
        )
        self.B = nn.Parameter(
            base.weight.new_zeros(base.out_features, rank)
        )
        nn.init.normal_(self.A, std=0.02)

    def forward(self, x):
        return self.base(x) + self.scale * F.linear(F.linear(x, self.A), self.B)

    def merged_weight(self):
        return self.base.weight + self.scale * (self.B @ self.A)

torch.manual_seed(42)
base = nn.Linear(16, 8)
model = LoRALinear(base, rank=4, alpha=4.0)
x = torch.randn(3, 16)
assert torch.allclose(model(x), base(x))

model(x).square().mean().backward()
assert base.weight.grad is None
assert model.B.grad is not None
with torch.no_grad():
    model.B.normal_(std=0.01)
    merged = F.linear(x, model.merged_weight(), base.bias)
    assert torch.allclose(model(x), merged, atol=1e-6)
```

B starts at zero so initial outputs match the base model. The first gradient of A can be zero because B is multiplied along its path; after B updates, A can learn. The merge test verifies that W+(α/r)BA yields the same outputs as the unmerged adapter within floating-point tolerance.

## 2. What memory savings mean

Frozen parameters do not require their own gradient or optimizer state. Nevertheless, base weights still need memory for training and inference, as do activations and adapter gradients. Training 0.39% of the parameters is not equivalent to using 0.39% of GPU memory.

QLoRA stores pretrained weights in a quantized representation while applying LoRA. Quantization precision, kernel support, activation memory and numerical errors are separate considerations. Measuring peak memory with consistent batch sizes and sequence lengths is essential.

## 3. Design training experiments

Compare ranks 4,8,16 with target-module combinations, holding dataset and training budget constant. Record validation performance, peak memory, adapter file size, inference latency, learning rate and alpha. Verify retention of important baseline capabilities beyond the target domain.

When merging, verify base-model version, adapter configuration and dtype. Small discrepancies can result from finite-precision rounding; quantized systems can also produce different outputs depending on re-quantization. Keep the unmodified base and original adapter if reversible deployment is required.

## References
- [Hu et al., LoRA: Low-Rank Adaptation of Large Language Models (2021)](https://arxiv.org/abs/2106.09685)
- [Dettmers et al., QLoRA (2023)](https://arxiv.org/abs/2305.14314)
- [PyTorch Linear](https://docs.pytorch.org/docs/stable/generated/torch.nn.Linear.html)
