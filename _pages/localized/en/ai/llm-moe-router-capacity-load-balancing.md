---
layout: single
lang: en
locale: en-US
title: "Mixture of Experts: top-1 routing, expert capacity and the load-balancing loss"
excerpt: "Analyze sparse expert FFNs, routing imbalance, capacity overflow and the Switch Transformer auxiliary loss with a reproducible simulation."
description: "Analyze sparse expert FFNs, routing imbalance, capacity overflow and the Switch Transformer auxiliary loss with a reproducible simulation."
permalink: /en/ai/llm-moe-router-capacity-load-balancing/
author_profile: true
sidebar_main: true
tags:
  - "MoE"
  - "Switch Transformer"
  - "Routing"
  - "Sparse Models"
  - "Language Models"
  - "Deep Learning"
toc: true
toc_sticky: true
toc_label: "On this page"
date: 2027-01-02 15:00:02 +0900
last_modified_at: 2027-01-02 15:00:02 +0900
---
## Can parameter count grow while computation per token stays bounded?
A dense Transformer FFN applies identical weights to every token. A mixture of experts (MoE) provides multiple FFNs but activates only some of them for each token. Activating one out of four experts increases the available parameters while executing one expert FFN per token. This does not remove memory for all experts, the router's overhead or distributed communication.

## 1. Top-1 routing
Given token x∈R^d and N experts, compute routing logits z=W_r x and probabilities p=softmax(z). A Switch-style router selects e=argmax_i p_i and produces p_e E_e(x). General MoE implementations use different top-k and weight-renormalization rules. The discrete argmax is non-differentiable; the selected gate and additional losses provide a learning signal to the router.

If each FFN has δ weights, total expert parameters are Nδ whereas a top-1 token activates δ expert weights. Nevertheless, actual latency depends on the experts needed by a batch, placement and data movement. Report parameters, FLOPs, VRAM and communication time separately.

## 2. Capacity limits and auxiliary loss
For T batch tokens, N experts and capacity factor c, consider the simplified per-expert limit C=ceil(cT/N). More than C assignments to one expert require overflow tokens to be dropped, bypassed or handled separately. Specific policies differ and can change output quality.

The Switch Transformer load-balancing loss takes the form L_aux=αNΣ_i f_iP_i. Here f_i is the fraction of tokens assigned to expert i and P_i is the average router probability for that expert. The distinction between hard counts and continuous probabilities matters. When both are uniform, the unscaled NΣ_i f_iP_i equals one. The loss discourages concentrating all assignments onto one expert.

## 3. Experiment: collapsed and balanced routing
Construct 16 tokens, four experts and capacity factor one. If all logits are [4,0,0,0], everything goes to expert zero, overflowing 12 tokens. In the balanced case each expert receives four tokens and none overflow. The printed balance factor is approximately 3.792 for the collapsed case and one for the balanced case. This simulates dispatch and capacity, not training convergence.


![Mixture of Experts: top-1 routing, expert capacity and the load-balancing loss](/assets/images/ai-advanced/20270102/llm-moe-router-capacity-load-balancing.svg)

### Reproducible Python experiment

```python
from math import exp, ceil

def softmax(xs):
    shifted = [x-max(xs) for x in xs]
    values = [exp(x) for x in shifted]
    return [v/sum(values) for v in values]

def evaluate(logits, factor=1.0):
    T,N = len(logits), len(logits[0])
    cap = ceil(factor*T/N)
    probs = [softmax(x) for x in logits]
    assignments = [max(range(N), key=lambda j: p[j]) for p in probs]
    counts = [assignments.count(j) for j in range(N)]
    fraction = [c/T for c in counts]
    mean_p = [sum(p[j] for p in probs)/T for j in range(N)]
    balance = N*sum(f*p for f,p in zip(fraction,mean_p))
    overflow = sum(max(0,c-cap) for c in counts)
    print("counts",counts,"capacity",cap,
          "overflow",overflow,"balance",round(balance,3))
    return overflow

collapsed = [[4,0,0,0]]*16
balanced = [[4 if i%4 == j else 0 for j in range(4)]
            for i in range(16)]
assert evaluate(collapsed) == 12
assert evaluate(balanced) == 0
```

Execution result (Python standard library, fixed RNG seed):

```text
counts [16, 0, 0, 0] capacity 4 overflow 12 balance 3.792
counts [4, 4, 4, 4] capacity 4 overflow 0 balance 1.0
```

## 4. System and learning bottlenecks
Distributing experts across devices often requires all-to-all communication to deliver tokens to the correct expert device and gather the outputs. A heavily loaded expert becomes a straggler that leaves other devices idle. Inspect p95/p99 latency, variance across expert counts, overflow rate, communication bytes and device memory rather than just average latency.

An overly aggressive balancing weight may also suppress useful specialization. Compare dispatch distributions across languages, domains and lengths without assuming every expert must see identical data. Choose top-k, capacity and the auxiliary weight against both model quality and measured system performance.

## Primary reference

- [Fedus, Zoph & Shazeer, Switch Transformers: Scaling to Trillion Parameter Models with Simple and Efficient Sparsity (2022)](https://jmlr.org/papers/v23/21-0998.html)
