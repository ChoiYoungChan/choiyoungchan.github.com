---
layout: single
lang: en
locale: en-US
title: "Policy gradients and REINFORCE: score functions, baselines and variance reduction"
excerpt: "Derive the likelihood-ratio policy gradient, prove baseline unbiasedness, and quantify variance reduction in a reproducible contextual example."
description: "Derive the likelihood-ratio policy gradient, prove baseline unbiasedness, and quantify variance reduction in a reproducible contextual example."
permalink: /en/ai/rl-policy-gradient-reinforce-baseline-variance/
author_profile: true
sidebar_main: true
tags:
  - "REINFORCE"
  - "Policy Gradient"
  - "Reinforcement Learning"
  - "Variance Reduction"
  - "Baseline"
  - "Python"
toc: true
toc_sticky: true
toc_label: "On this page"
date: 2027-01-02 15:00:02 +0900
last_modified_at: 2027-01-02 15:00:02 +0900
---
## Learning when the environment cannot be differentiated
Reinforcement-learning environments are typically not differentiable. For example, the measured latency of routing a server request through a cache versus an origin is not a differentiable function supplied to the policy. Policy gradients optimize expected reward by differentiating the sampling distribution of a parameterized stochastic policy.

## 1. Deriving the likelihood-ratio gradient
Let π_θ(a|s) denote the policy, p_θ(τ) the trajectory distribution and R(τ) the discounted episode return. The objective is J(θ)=E_{τ~pθ}[R(τ)]. When environment transitions and rewards do not directly depend on θ, and differentiation can be exchanged with expectation, ∇J=E[R(τ)∇log p_θ(τ)].

The initial-state and transition terms have zero parameter gradient, leaving ∇log p_θ(τ)=Σ_t∇logπ_θ(a_t|s_t). The Monte Carlo REINFORCE estimator multiplies the return by the summed policy scores. Rewards preceding the action at time t do not depend on that action, so reward-to-go can be used. If the episode objective discounts from the beginning and G_t=Σ_{k≥t}γ^(k−t)r_k, its corresponding term includes γ^t. Check the discount convention when implementing another objective.

## 2. An action-independent baseline preserves the expected gradient
At state s, E_{a~π}[b(s)∇logπ(a|s)]=b(s)∇Σ_aπ(a|s)=0 for a baseline b(s) independent of the action. Thus the estimator (G_t−b(s_t))∇logπ retains unbiasedness under the relevant assumptions. Taking b(s)=V^π(s) yields an advantage form that may reduce variance.

The variance-minimizing constant need not be the expected return. For a scalar score g=∂logπ/∂θ, the optimal b*=E[g²R]/E[g²]. Because E[g]=0, minimizing E[g²(R−b)²] and differentiating with respect to b gives this expression. For a vector score, replacing g² by ||g||² minimizes the trace of the covariance.

## 3. Experiment: exact comparison for a Bernoulli policy
Fix a two-action policy with rewards 1 and 3 and π(a=1)=0.25. The logit score is a−p, and the exact gradient is p(1−p)(3−1)=0.375. A zero baseline gives exact variance 1.171875. The mean reward baseline 1.5 gives 0.1875, and the optimal constant 2.5 gives zero. Real stochastic environments and sequential policies generally cannot achieve zero variance. This example isolates the difference in estimator noise despite identical expected gradients.


![Policy gradients and REINFORCE: score functions, baselines and variance reduction](/assets/images/ai-advanced/20270102/rl-policy-gradient-reinforce-baseline-variance.svg)

### Reproducible Python experiment

```python
from random import Random
from statistics import mean, pvariance

p = 0.25
# Bernoulli policy: sigmoid(theta)=p
r0,r1 = 1.0,3.0
rng = Random(2027)
actions = [int(rng.random()<p) for _ in range(50000)]
truth = p*(1-p)*(r1-r0)
value = (1-p)*r0+p*r1
optimal = p*r0+(1-p)*r1

def estimate(b):
    vals = [(a-p)*((r1 if a else r0)-b)
            for a in actions]
    print("baseline",b,"mean",round(mean(vals),4),
          "variance",round(pvariance(vals),4))
    assert abs(mean(vals)-truth)<0.025
    return pvariance(vals)

v0 = estimate(0.0)
v1 = estimate(value)
v2 = estimate(optimal)
assert v2 < v1 < v0
print("analytic gradient",truth)
```

Execution result (Python standard library, fixed RNG seed):

```text
baseline 0.0 mean 0.3855 variance 1.1848
baseline 1.5 mean 0.3792 variance 0.1896
baseline 2.5 mean 0.375 variance 0.0
analytic gradient 0.375
```

## 4. Implementation traps
- A baseline that directly depends on the sampled action or its realized return can introduce bias. Keep the baseline estimator appropriately independent.
- If defining an actor loss as −logπ·advantage, detach the advantage path when appropriate. Otherwise unintended gradients may enter besides the score-function term.
- Avoid evaluating one episode's reward curve alone. Evaluate across seeds using the same policy protocol and report estimator variance and uncertainty.
- Using trajectories from earlier policies to evaluate a new policy requires addressing likelihood ratios and off-policy bias. Do not directly reuse the on-policy REINFORCE expression.

Separating the derivation, unbiasedness and variance reduction provides the foundation for actor-critic methods and advantage estimation.

## Primary reference

- [Williams, Simple statistical gradient-following algorithms for connectionist reinforcement learning (1992)](https://doi.org/10.1007/BF00992696)
