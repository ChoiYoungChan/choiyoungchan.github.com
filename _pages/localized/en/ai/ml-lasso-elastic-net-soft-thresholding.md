---
layout: single
lang: en
locale: en-US
title: "Lasso and Elastic Net: understand sparse regression through soft thresholding"
excerpt: "Derive sparse L1 solutions for orthogonal features and compare Lasso and Elastic Net with correlated data."
description: "Derive sparse L1 solutions for orthogonal features and compare Lasso and Elastic Net with correlated data."
permalink: /en/ai/ml-lasso-elastic-net-soft-thresholding/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 00:50:57 +0900
last_modified_at: 2027-01-01 22:36:25 +0900
---

## Which coefficients can become exactly zero?

Regression with many features may overfit irrelevant variables or sample noise. Ridge (L2) continuously shrinks coefficients but generally does not set them to zero. Lasso (L1) penalizes absolute coefficient magnitudes and can produce sparse solutions.

## 1. Lasso for an orthogonal design

Consider centered X and y:

```text
min_w  (1/(2n)) ||y - Xw||₂² + λ Σ_j |w_j|
```

For a normalized orthogonal design XᵀX/n=I, each coordinate can be optimized independently. Let z_j=X_jᵀy/n. Ignoring the constant, the per-coordinate objective is (w_j-z_j)²/2+λ|w_j|.

```text
w_j = sign(z_j) · max(|z_j| - λ, 0)
```

This is the soft-thresholding operator. If |z_j|≤λ, the coefficient is zero. For non-orthogonal features, use algorithms such as coordinate descent that update residuals between coordinate steps. For example, z=0.8 and λ=0.3 yields 0.5; z=-0.2 yields zero.

## 2. The Elastic Net objective

Combine L1 with L2:

```text
min_w  (1/(2n)) ||y-Xw||₂²
       + α ρ ||w||₁ + (α(1-ρ)/2)||w||₂²
```

ρ=1 gives Lasso, and 0<ρ<1 combines both penalties. If features are highly correlated, Lasso may choose different variables when the training sample changes. L2 can reduce instability in their coefficients. The regularization parameter trades model fit against complexity.

## 3. Experiment with correlated features

```python
import numpy as np
from sklearn.linear_model import Lasso, ElasticNet
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error

rng = np.random.default_rng(1)
z = rng.normal(size=400)
X = np.column_stack([
    z + rng.normal(0, .03, len(z)),
    z + rng.normal(0, .03, len(z)),
    rng.normal(size=len(z))
])
y = 3*z + rng.normal(0, .5, len(z))

Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=.25, random_state=7)
for reg in [Lasso(alpha=.1), ElasticNet(alpha=.1, l1_ratio=.5)]:
    model = make_pipeline(StandardScaler(), reg)
    model.fit(Xtr, ytr)
    pred = model.predict(Xte)
    print(type(reg).__name__, reg.coef_, mean_squared_error(yte, pred))
```

Results depend on settings. Examine how weights are distributed across correlated predictors as well as test-set error. Standardization prevents the same penalty from arbitrarily favoring features measured in different units. Domain-specific penalties can be appropriate when physical units convey meaning.

## 4. Validation design

Choose α and ρ on validation data or by cross-validation, reserving the held-out test set for final evaluation. Fit preprocessing on training folds only. Repeat bootstrap resampling and record how often each coefficient is nonzero to assess selection stability. For correlated groups, consider selecting or interpreting them together.

A sparse coefficient vector does not prove causality. A correlated feature with zero coefficient is not necessarily meaningless; another variable may represent much of the same information.

## References
- [Tibshirani, Regression Shrinkage and Selection via the Lasso (1996)](https://doi.org/10.1111/j.2517-6161.1996.tb02080.x)
- [Zou and Hastie, Regularization and variable selection via the elastic net (2005)](https://doi.org/10.1111/j.1467-9868.2005.00503.x)
- [scikit-learn ElasticNet](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.ElasticNet.html)
