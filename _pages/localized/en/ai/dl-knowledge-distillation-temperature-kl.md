---
layout: single
lang: en
locale: en-US
title: "Knowledge distillation: train smaller models with temperature scaling and KL divergence"
excerpt: "Derive temperature-scaled soft targets, the squared-temperature correction and a mixed hard/soft PyTorch loss."
description: "Derive temperature-scaled soft targets, the squared-temperature correction and a mixed hard/soft PyTorch loss."
permalink: /en/ai/dl-knowledge-distillation-temperature-kl/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 00:28:29 +0900
last_modified_at: 2027-01-01 22:36:25 +0900
---

## Why teach a small model from a larger one?

If a large model's latency or memory footprint is burdensome, training a smaller model may help. Knowledge distillation uses the teacher's output distribution as an additional training target for the student.

Unlike one-hot labels, teacher probabilities can reveal relative similarities between classes. However, incorrect predictions and biases may also transfer, so validate the distilled model on its own.

## 1. Soft targets with temperature T

Let z_t and z_s denote the teacher and student logits.

```text
p_t(i|x) = softmax(z_t / T)_i
p_s(i|x) = softmax(z_s / T)_i

L_soft = T² · KL(p_t || p_s)
L = (1-α) · CE(y, z_s) + α · L_soft
```

Larger temperatures smooth the output distribution. The conventional T² factor compensates for the decreasing magnitude of gradients with respect to logits at high temperature. Select temperature and mixing weight α using validation results rather than assuming any universal optimum.

KL divergence is asymmetric. We use teacher probabilities as the reference and the student's log probabilities as the input. If teacher and student match, the KL term is zero.

## 2. A PyTorch implementation

```python
import torch
import torch.nn.functional as F

def distill_loss(student, teacher, labels, temperature=2.0, alpha=0.5):
    if temperature <= 0 or not 0 <= alpha <= 1:
        raise ValueError("invalid hyperparameters")

    T = temperature
    hard = F.cross_entropy(student, labels)
    with torch.no_grad():
        target = F.softmax(teacher / T, dim=-1)
    soft = F.kl_div(
        F.log_softmax(student / T, dim=-1),
        target,
        reduction="batchmean",
    ) * T**2
    return (1-alpha) * hard + alpha * soft

torch.manual_seed(42)
student = torch.randn(4, 3, requires_grad=True)
teacher = torch.randn(4, 3)
labels = torch.tensor([0, 1, 2, 1])
loss = distill_loss(student, teacher, labels)
loss.backward()
assert student.grad is not None
assert torch.isfinite(student.grad).all()
```

Teacher output is typically frozen, so gradients are disabled. Set the real teacher to eval mode to make outputs consistent when it contains dropout or running statistics. The batchmean reduction sums the KL divergence and divides by batch size, corresponding to the mathematical average. For language models or sequences, exclude padding positions and normalize by the number of valid target positions.

## 3. Controlled experiments

| Run | Configuration |
| --- | --- |
| A | Student trained with hard labels only |
| B | Hard labels + soft teacher targets, T=2 |
| C | Hard labels + soft teacher targets, T=4 |

Keep architecture, data split, random seed and training budget fixed. Compare accuracy, generalization, calibration, inference latency and model size. Include the cost of teacher forward passes or storing its logits. Check capabilities the original model performs particularly well, not just aggregate metrics.

A smaller model may serve faster without retaining every important teacher capability. Inspect confusion matrices and slices with rare labels to uncover specific regressions.

## 4. Limits in practice

Different teacher/student class definitions prevent direct logit comparison. LLMs with different tokenizers or vocabularies cannot necessarily compare probabilities at each identical position; sequence-level distillation, alignment or another objective may be required.

Distillation does not guarantee equivalent performance or reuse rights. Check the teacher and data licensing conditions, then test the resulting model in the intended environment.

## References
- [Hinton et al., Distilling the Knowledge in a Neural Network (2015)](https://arxiv.org/abs/1503.02531)
- [PyTorch KLDivLoss](https://docs.pytorch.org/docs/stable/generated/torch.nn.KLDivLoss.html)
- [PyTorch cross_entropy](https://docs.pytorch.org/docs/stable/generated/torch.nn.functional.cross_entropy.html)
