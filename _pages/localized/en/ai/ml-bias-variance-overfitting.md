---
layout: single
lang: en
locale: en-US
title: "Overfitting and bias–variance decomposition in regression"
excerpt: "Derive the decomposition of squared prediction error and compare polynomial regression with Ridge regularization."
description: "Derive the decomposition of squared prediction error and compare polynomial regression with Ridge regularization."
permalink: /en/ai/ml-bias-variance-overfitting/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 22:36:25 +0900
---

## Why can near-zero training error produce poor test performance?

A sufficiently expressive model can learn noise as well as the actual signal in a training dataset. For example, a high-degree polynomial fitted to twenty points may have low training RMSE but large error on fresh samples. To quantify overfitting, treat the model trained by a learning algorithm as a random variable depending on the training dataset.

## 1. Derive expected squared prediction error

Suppose y=f(x)+ε, with E[ε|x]=0 and Var(ε|x)=σ². Denote the predictor trained on independent dataset D by f̂_D(x), and its expected value by m(x)=E_D[f̂_D(x)]. At a fixed new point x,

```text
E_D,ε[(y - f̂_D(x))²]
 = E[(f(x) - m(x) + m(x) - f̂_D(x) + ε)²]
 = (f(x) - m(x))²
   + E_D[(f̂_D(x) - m(x))²]
   + σ²
 = bias² + variance + irreducible noise
```

The cross terms vanish because E_D[m-f̂_D]=0 by construction and fresh ε is independent of D with mean zero. The formula cannot be directly transferred to arbitrary losses or to evaluation data that is not independent of training.

## 2. Estimate the decomposition by repeated sampling

Here we know the true regression function f, making it possible to approximate bias and variance. Draw inputs from [-1,1] and compare predictions on a fixed grid.

```python
import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.linear_model import Ridge

rng = np.random.default_rng(42)
grid = np.linspace(-1, 1, 200).reshape(-1, 1)
truth = np.sin(3 * grid[:, 0])
sigma = 0.15

# Reuse the same training samples across models
datasets = []
for _ in range(100):
    x = rng.uniform(-1, 1, size=(20, 1))
    y = np.sin(3 * x[:, 0]) + rng.normal(0, sigma, size=20)
    datasets.append((x, y))

for degree, alpha in [(2, 1e-3), (12, 1e-8), (12, 1.0)]:
    predictions = []
    train_mse = []
    for x, y in datasets:
        model = make_pipeline(
            PolynomialFeatures(degree, include_bias=False),
            StandardScaler(),
            Ridge(alpha=alpha)
        )
        model.fit(x, y)
        predictions.append(model.predict(grid))
        train_mse.append(np.mean((model.predict(x) - y)**2))

    p = np.asarray(predictions)
    bias2 = np.mean((p.mean(axis=0) - truth)**2)
    variance = np.mean(p.var(axis=0))
    expected_mse = bias2 + variance + sigma**2
    print(degree, alpha, np.mean(train_mse), bias2, variance, expected_mse)
```

Numerical outcomes vary by environment. Observe the approximation bias of the quadratic model, the sensitivity of the weakly regularized high-degree polynomial to training samples, and how Ridge can suppress this sensitivity. Increased model complexity does not invariably increase variance alone.

## 3. What Ridge solves

Ridge adds a λ‖w‖² penalty to the residual sum of squares. Directions with small singular values of X may be sensitive to noise; suppressing large coefficients can reduce instability, sometimes at the expense of increased bias. Select λ using validation data. The pipeline fits feature preprocessing and scaling within each training set to avoid leakage.

## 4. Validation on real data

Real f(x) is unknown, so you cannot measure bias² directly as above. Estimate generalization with independent test data, repeated cross-validation and confidence intervals. Randomly shuffling time series or including data from the same patient on both sides can inflate reported performance.

- Grouped data: use group-based splits such as GroupKFold.
- Time series: train on earlier data and evaluate on the future.
- Repeated hyperparameter tuning: use nested CV or an independent final test.
- Small datasets: report variation across splits as well as average score.

For additional insight, plot the predictions of several trained models against the true curve and the mean prediction. This makes high-variance estimates visible rather than relying on a single aggregate error.

## References
- [scikit-learn: Bias-variance decomposition 예제](https://scikit-learn.org/stable/auto_examples/ensemble/plot_bias_variance.html)
- [scikit-learn: Ridge 회귀](https://scikit-learn.org/stable/modules/linear_model.html#ridge-regression-and-classification)
- [scikit-learn: 데이터 누출 등 common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html)
