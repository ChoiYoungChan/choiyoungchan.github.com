---
layout: single
lang: en
locale: en-US
title: "How to calculate language-model perplexity correctly: cross entropy and token masking"
excerpt: "Calculate token-level negative log likelihood and perplexity with label shifts, masks and weighted aggregation in PyTorch."
description: "Calculate token-level negative log likelihood and perplexity with label shifts, masks and weighted aggregation in PyTorch."
permalink: /en/ai/llm-perplexity-cross-entropy-token-masking/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 01:33:38 +0900
last_modified_at: 2027-01-01 22:36:25 +0900
---

## Does lower perplexity always mean a better language model?

Perplexity (PPL) measures how probable a language model considers evaluation text. It is a core autoregressive language-modeling metric, but it does not fully represent instruction following, factual accuracy or tool calling.

## 1. Negative log likelihood and perplexity

For T evaluated tokens:

```text
NLL_mean = -(1/T) Σ_t log pθ(x_t | x_<t)
PPL = exp(NLL_mean)
```

Using natural logarithms, PPL is the geometric mean of inverse probabilities. A model that assigns uniform probability among ten tokens assigns 0.1 to each true token, yielding NLL=ln(10), PPL=10. A model assigning probability one to each evaluated token has PPL=1; a near-zero probability on an unexpected token greatly increases NLL.

## 2. Calculation with PyTorch

```python
import math
import torch
import torch.nn.functional as F

def perplexity(logits, labels):
    # logits: B x T x V
    # labels: B x T, ignore_index=-100
    prediction = logits[:, :-1, :]
    target = labels[:, 1:]
    n = int((target != -100).sum())
    if n == 0:
        raise ValueError("no evaluated tokens")

    total = F.cross_entropy(
        prediction.reshape(-1, prediction.shape[-1]),
        target.reshape(-1),
        ignore_index=-100,
        reduction="sum",
    )
    return math.exp(total.item() / n)

# 균일한 vocabulary 10개의 가상 logits
logits = torch.zeros(1, 4, 10)
labels = torch.tensor([[1, 3, 5, -100]])
assert math.isclose(perplexity(logits, labels), 10, rel_tol=1e-6)
```

Position t predicts token t+1; the code shifts labels explicitly. Some APIs shift labels internally, so do not shift twice. Even if padding labels are -100, the actual model must receive the appropriate attention mask. For causal language models, check that a label participates only when its prediction had valid preceding context.

## 3. Aggregating multiple batches

Do not average batch PPL values: batches differ in token count and exponentiation is nonlinear. Sum all negative log likelihoods and counts of evaluated tokens, then perform division and exp once.

For instance, one batch containing 2 tokens at mean NLL=1 and another with 8 tokens at mean NLL=2 yields corpus mean NLL=1.8, PPL≈6.05. The arithmetic average of the batch PPL values is about 5.05; that is the wrong statistic.

Splitting long documents into disjoint chunks may make boundaries harder to predict. A sliding-window evaluation with overlapping context masks previously scored tokens so they are not counted twice. Record context size, stride and masking conventions.

## 4. Tokenizers and comparison limits

Different tokenizers break the same text into different numbers of units. Direct comparison of PPL across different tokenizers can be misleading. Use matching tokenization, corpus and masks where possible, or consider a separate byte-based normalization.

For deployed LLM systems, also evaluate instruction adherence, validated answer correctness, task completion, and error categories.

## References
- [Hugging Face Transformers: Perplexity of fixed-length models](https://huggingface.co/docs/transformers/perplexity)
- [PyTorch CrossEntropyLoss](https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html)
