---
layout: single
lang: en
locale: en-US
title: "Split conformal prediction: finite-sample coverage for regression intervals"
excerpt: "Derive split conformal intervals from exchangeability and corrected residual ranks; measure coverage under distribution shift with a reproducible Python experiment."
description: "Derive split conformal intervals from exchangeability and corrected residual ranks; measure coverage under distribution shift with a reproducible Python experiment."
permalink: /en/ai/ml-split-conformal-prediction-finite-sample-coverage/
author_profile: true
sidebar_main: true
tags:
  - "Conformal Prediction"
  - "Uncertainty Quantification"
  - "Regression"
  - "Exchangeability"
  - "Machine Learning"
  - "Python"
toc: true
toc_sticky: true
toc_label: "On this page"
date: 2027-01-02 15:00:02 +0900
last_modified_at: 2027-01-02 15:00:02 +0900
---
## The problem: predictive accuracy is not predictive uncertainty
Suppose a delivery-time model achieves a mean absolute error of one hour. That statistic does not specify a 90% prediction interval for an individual request. A model with small average error can still perform poorly in particular regimes; a neural network's predicted variance is not automatically a frequentist coverage guarantee. Conformal prediction wraps an existing predictor with a statistical procedure based on error ranks measured on separate calibration data.

## 1. Exchangeability and the rank argument
Fit a regression function f on training observations, then keep it fixed. For each of n calibration observations compute a nonconformity score s_i = |y_i − f(x_i)|. If these n scores and the next observation's score s_(n+1) are exchangeable, the rank of the new score is uniform among 1 to n+1 when there are no ties. Ties can make the construction conservative.

Given a target error rate α, choose k = ceil((n+1)(1−α)) and let q be the kth smallest calibration score. If k > n, use infinity. The prediction set C(x) = [f(x)−q, f(x)+q] satisfies marginal coverage P(Y_new ∈ C(X_new)) ≥ 1−α, conditional on independent training data. This is not a guarantee for each possible x or under arbitrary distribution shift.

For n=19 and α=0.1, k=18. Taking an interpolated empirical 90th percentile instead can invalidate the finite-sample rank argument. Reusing the training observations for calibration can also invalidate the guarantee because their errors were optimized during fitting.

## 2. Experiment: what happens when exchangeability fails?
In the example below the fitted function is fixed; calibration and test samples are generated independently. The original noise has unit standard deviation and the shifted test set adds two units of systematic error. It is synthetic data for understanding the assumption, not a benchmark of a real service.

Empirical coverage under the original distribution should be close to the target, whereas the same interval covers much less of the shifted data. This is not merely a hyperparameter problem that can be solved by choosing another α. In production, log relevant input distributions and timestamps, and recalibrate with recent labels where appropriate.


![Split conformal prediction: finite-sample coverage for regression intervals](/assets/images/ai-advanced/20270102/ml-split-conformal-prediction-finite-sample-coverage.svg)

### Reproducible Python experiment

```python
from math import ceil, inf
from random import Random

rng = Random(42)
def f(x):
    return 2 * x + 1

def sample(n, shift=0):
    result = []
    for _ in range(n):
        x = rng.uniform(-2, 2)
        y = f(x) + rng.gauss(0, 1) + shift
        result.append((x, y))
    return result

def calibrate(cal, alpha=0.1):
    n = len(cal)
    scores = sorted(abs(y-f(x)) for x,y in cal)
    k = ceil((n+1)*(1-alpha))
    return scores[k-1] if k <= n else inf

def coverage(test, q):
    return sum(abs(y-f(x)) <= q for x,y in test)/len(test)

q = calibrate(sample(500))
normal = coverage(sample(10000), q)
shifted = coverage(sample(10000, shift=2), q)
print(f"q={q:.3f}, width={2*q:.3f}")
print(f"same distribution={normal:.3f}, shift={shifted:.3f}")
assert 0.84 < normal < 0.96
assert shifted < normal
```

Execution result (Python standard library, fixed RNG seed):

```text
q=1.684, width=3.367
same distribution=0.907, shift=0.382
```

## 3. Design choices beyond overall coverage
Constant-width intervals may be inefficient for heteroscedastic data. Estimate an input-dependent scale σ(x) using independent training data and normalize scores as s_i = |y_i−f(x_i)| / max(σ(x_i),δ). The resulting interval adapts its width to the estimated noise level. The score transformation must remain consistent at calibration and prediction.

A credible evaluation reports coverage, average interval width, subgroup coverage, calibration sample size and shifts over time. Small subgroups also have statistical uncertainty in their observed coverage. A trivially huge interval can attain high coverage while being useless in practice.

## 4. Limitations and deployment checklist
- Ordinary exchangeability is generally not justified for temporally dependent observations. Do not claim the random-split guarantee unchanged for time series.
- Freeze the calibration and evaluation protocol before seeing the test labels.
- Track training, calibration and evaluation time windows and data sources; reassess width and coverage when the distribution changes.

Conformal prediction does not eliminate uncertainty. It defines a precise probability target under an explicit assumption; the hard part of deployment is deciding whether that assumption remains appropriate.

## Primary reference

- [Angelopoulos & Bates, A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification (2021)](https://arxiv.org/abs/2107.07511)
