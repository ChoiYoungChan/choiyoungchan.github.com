---
layout: single
lang: en
locale: en-US
title: "PCA explained: covariance eigenvectors and SVD for dimensionality reduction"
excerpt: "Derive variance-maximizing principal components with a Rayleigh quotient and verify reconstruction error using NumPy SVD."
description: "Derive variance-maximizing principal components with a Rayleigh quotient and verify reconstruction error using NumPy SVD."
permalink: /en/ai/ml-pca-svd-covariance/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 22:36:25 +0900
---

## More variables do not necessarily provide more information

When several of a hundred sensors reflect the same physical phenomenon, their measurements may be correlated. Principal Component Analysis (PCA) finds a low-dimensional linear subspace capturing large directions of variance. It is unsupervised, so important predictive directions are not guaranteed to survive. In particular, an anomalous signal may lie in a low-variance direction.

## 1. Derive the maximum-variance direction

For centered matrix X of shape n×d, covariance C=XᵀX/(n-1), and unit vector w, projected z=Xw has variance wᵀCw.

```text
maximize   wᵀ C w
subject to wᵀ w = 1

L(w, λ) = wᵀ C w - λ(wᵀw - 1)
∇L = 2Cw - 2λw = 0
Cw = λw
```

The eigenvector associated with the largest eigenvalue is the first principal component. Impose orthogonality to earlier components to find additional directions. In terms of the Rayleigh quotient wᵀCw/(wᵀw), the maximal value is the largest eigenvalue.

## 2. Compute PCA without forming covariance explicitly

If X=UΣVᵀ, C=VΣ²Vᵀ/(n-1). Columns of V are principal directions and corresponding variances equal squared singular values divided by n-1. SVD can be numerically advantageous over directly constructing a covariance matrix.

```python
import numpy as np

rng = np.random.default_rng(42)
a = rng.normal(size=1000)
b = 2 * a + 0.1 * rng.normal(size=1000)
X = np.column_stack([a, b])

mean = X.mean(axis=0)
centered = X - mean
U, s, Vt = np.linalg.svd(centered, full_matrices=False)

k = 1
W = Vt[:k].T
Z = centered @ W
reconstructed = Z @ W.T + mean
variance = s ** 2 / (len(X) - 1)
ratio = variance[:k].sum() / variance.sum()

sse = ((X - reconstructed) ** 2).sum()
assert np.allclose(sse, (s[k:] ** 2).sum())
print("explained variance ratio:", ratio)
print("reconstruction SSE:", sse)
```

Reconstruction SSE in the original space equals the sum of squared discarded singular values. The assertion verifies this relationship for the centered data under orthogonal PCA reconstruction. In this synthetic example the two sensors are closely correlated, so the first component captures most variance.

## 3. Scaling and data leakage

Sensors measured in different units can have variances determined mainly by unit scale. StandardScaler before PCA is one way to address this. Conversely, when variance in original units is meaningful, scaling changes the interpretation.

Split the data before fitting the centering, scaling and PCA transforms on training data only. Do not refit PCA independently on validation data; that changes the coordinate system. A scikit-learn Pipeline fits preprocessing correctly within each cross-validation fold.

## 4. Choose the number of dimensions

Vary k=1,2,… and measure explained-variance ratio, reconstruction error and downstream task performance. For classification, use validation classification performance. For anomaly detection, fit on normal samples and verify that actual anomalous data have distinguishable reconstruction errors. Do not assume that every anomaly is captured.

Eigenvector signs are arbitrary, and equal eigenvalues can yield different valid bases within the same subspace. Compare projection matrices or reconstructed values rather than insisting on literal equality of the vectors.

## References
- [NumPy linalg.svd 공식 문서](https://numpy.org/doc/stable/reference/generated/numpy.linalg.svd.html)
- [scikit-learn PCA](https://scikit-learn.org/stable/modules/generated/sklearn.decomposition.PCA.html)
- [Pearson, On lines and planes of closest fit (1901)](https://doi.org/10.1080/14786440109462720)
