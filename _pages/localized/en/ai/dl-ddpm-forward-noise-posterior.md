---
layout: single
lang: en
locale: en-US
title: "DDPM diffusion models: derive forward noising, the posterior, and epsilon prediction"
excerpt: "Derive the Gaussian forward process and posterior, understand noise prediction and schedules, and reproduce the equations with a numerical experiment."
description: "Derive the Gaussian forward process and posterior, understand noise prediction and schedules, and reproduce the equations with a numerical experiment."
permalink: /en/ai/dl-ddpm-forward-noise-posterior/
author_profile: true
sidebar_main: true
tags:
  - "DDPM"
  - "Diffusion Models"
  - "Generative AI"
  - "ELBO"
  - "Gaussian"
  - "Deep Learning"
toc: true
toc_sticky: true
toc_label: "On this page"
date: 2027-01-02 15:00:02 +0900
last_modified_at: 2027-01-02 15:00:02 +0900
---
## Problem: how can random noise become a sample?
A denoising diffusion probabilistic model (DDPM) does not generate an image all at once. Its forward process gradually destroys the data with Gaussian noise. A neural network approximates conditional reverse transitions. Before discussing network architecture, distinguish which random variables are observed and which distributions must be estimated.

## 1. Forward process and its closed form
For a variance schedule 0 < β_t < 1, write α_t=1−β_t and ᾱ_t=product of α_s over s≤t. A transition is x_t=√α_t x_(t−1)+√β_t ε_t, with independent standard Gaussian noise. A linear combination of independent normal random variables is normal. Recursively collecting means and variances gives q(x_t|x_0)=N(√ᾱ_t x_0,(1−ᾱ_t)I).

We can therefore sample t directly using x_t=√ᾱ_t x_0+√(1−ᾱ_t)ε, without materializing all previous states. This is why training can draw a random timestep. If ᾱ_t approaches zero sufficiently, x_T becomes nearly standard normal.

## 2. The posterior and the learned reverse transition
Given x_0, Bayes' rule gives q(x_(t−1)|x_t,x_0). Completing the square yields variance β̃_t=β_t(1−ᾱ_(t−1))/(1−ᾱ_t) and mean μ̃_t=[√ᾱ_(t−1)β_t x_0+√α_t(1−ᾱ_(t−1))x_t]/(1−ᾱ_t).

At generation time x_0 is unknown. A network estimates ε_θ(x_t,t), leading to the mean parameterization μ_θ=(x_t−β_t ε_θ/√(1−ᾱ_t))/√α_t. The variational lower bound (ELBO) breaks into conditional KL divergence terms; with fixed reverse variances, mean prediction error corresponds to noise prediction error. The practical simplified objective E||ε−ε_θ(x_t,t)||² changes the weighting of those terms and is not literally the entire ELBO.

## 3. Numerical experiment: do the two noising methods agree?
The synthetic example below compares a three-step Markov chain with the marginal closed form. At t=3, ᾱ=0.504, so the analytic mean is about 1.420 and variance is 0.496. Monte Carlo estimates should approach these values. The last posterior variance is about 0.169. This is not a neural training or image synthesis experiment: it isolates whether the noising equations agree.


![DDPM diffusion models: derive forward noising, the posterior, and epsilon prediction](/assets/images/ai-advanced/20270102/dl-ddpm-forward-noise-posterior.svg)

### Reproducible Python experiment

```python
from random import Random
from math import sqrt
from statistics import mean, pvariance

rng = Random(7)
beta = [0.1, 0.2, 0.3]
alpha = [1-b for b in beta]
abar = [1.0]
for a in alpha:
    abar.append(abar[-1]*a)

x0 = 2.0
T = len(beta)
iterative, direct = [], []
for _ in range(40000):
    x = x0
    for a in alpha:
        x = sqrt(a)*x + sqrt(1-a)*rng.gauss(0,1)
    iterative.append(x)
    direct.append(sqrt(abar[T])*x0 +
                  sqrt(1-abar[T])*rng.gauss(0,1))

expected_mean = sqrt(abar[T])*x0
expected_var = 1-abar[T]
print("analytic", round(expected_mean,3), round(expected_var,3))
for name, xs in [("chain", iterative),("direct",direct)]:
    print(name, round(mean(xs),3), round(pvariance(xs),3))
    assert abs(mean(xs)-expected_mean) < 0.02
    assert abs(pvariance(xs)-expected_var) < 0.02

t = T
var = beta[t-1]*(1-abar[t-1])/(1-abar[t])
print("posterior variance", round(var,3))
```

Execution result (Python standard library, fixed RNG seed):

```text
analytic 1.42 0.496
chain 1.422 0.493
direct 1.425 0.495
posterior variance 0.169
```

## 4. Design choices and failure modes
- If ᾱ_t decreases too quickly, information can disappear early; if too slowly, the final latent retains substantial signal. Inspect the timestep-dependent signal-to-noise ratio SNR_t=ᾱ_t/(1−ᾱ_t).
- Match the timestep indexing, noise schedule and model target (ε, x_0 or v) to the sampler. Combining incompatible parameterizations can damage results despite apparently reasonable code.
- Hundreds or thousands of reverse evaluations are a costly inference loop. When reducing steps, benchmark quality and latency across multiple seeds instead of judging one image.

Connecting theory to an implementation begins by distinguishing q(x_t|x_0), q(x_(t−1)|x_t,x_0) and p_θ(x_(t−1)|x_t).

## Primary reference

- [Ho, Jain & Abbeel, Denoising Diffusion Probabilistic Models (2020)](https://arxiv.org/abs/2006.11239)
