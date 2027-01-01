---
layout: single
lang: en
locale: en-US
title: "Support vector machines (SVM): maximum margin, kernels and Python classification"
excerpt: "Understand linear and nonlinear SVMs, hard/soft margins, support vectors, and compare kernels in a validated experiment."
description: "Understand linear and nonlinear SVMs, hard/soft margins, support vectors, and compare kernels in a validated experiment."
permalink: /en/ai/support-vector-machine/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-11-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## What is a support vector machine?

SVM finds a decision boundary that separates labeled examples while favoring a large margin. The method is useful in many high-dimensional classification tasks, though performance depends on data and configuration.

![SVM margin and support vectors](https://github.com/user-attachments/assets/27e9f52d-0de2-42ac-8e41-bcfb13efc842)

Image source: [Hands-On Cloud SVM tutorial](https://hands-on.cloud/svm-python-tutorial/).

## Types and properties

- Linear SVM: a linear hyperplane in the input space.
- Nonlinear SVM: kernel functions represent similarities in a feature space without explicitly computing every high-dimensional feature.
- Hard margin: requires separability.
- Soft margin: allows errors, controlled by C.

For binary labels y_i∈{-1,1}, a linear soft-margin SVM can be expressed as:

```text
minimize  1/2 ||w||² + C * sum_i ξ_i
subject to y_i(w·x_i+b) >= 1-ξ_i, ξ_i>=0
```

The separating plane is w·x+b=0 and its geometric margin width is 2/||w|| under canonical scaling. Points at/inside the margin can become support vectors and determine the decision function. A larger C penalizes violations more heavily, potentially overfitting. Smaller C allows more violations and stronger regularization.

Kernels include linear, polynomial and RBF, whose γ controls influence radius. SVM can be effective on complex datasets and use diverse kernels, but large kernel matrices are costly, tuning matters, and nonlinear models may be less interpretable.

## Compare kernels in Python

The original tiny four-point split can produce misleading scores and single-class training folds. Use a larger nonlinear synthetic dataset and stratified validation:

```python
from sklearn.datasets import make_moons
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score

X, y = make_moons(n_samples=400, noise=.2, random_state=42)
Xtr, Xte, ytr, yte = train_test_split(X, y, stratify=y,
                                      test_size=.25, random_state=42)
for kernel in ["linear","rbf","poly","sigmoid"]:
    pipe = make_pipeline(StandardScaler(), SVC(kernel=kernel))
    search = GridSearchCV(pipe, {
        "svc__C":[.1,1,10],
        "svc__gamma":["scale",.1,1]
    }, cv=5)
    search.fit(Xtr,ytr)
    print(kernel, search.best_params_, accuracy_score(yte, search.predict(Xte)))
```

Compare test accuracy only after parameter selection via training-fold validation. Nonlinear kernels may outperform linear on this moons-shaped dataset, but no kernel universally works best. SVM is sensitive to feature scales: the pipeline fits StandardScaler only within training.

## Practical cautions

Choose preprocessing and kernel based on data, tune C and gamma, and report class counts and metrics suited to imbalanced classes. For very large data consider linear classifiers or approximate kernels. Inspect decision scores rather than treating uncalibrated scores as probabilities. If probabilities are needed, calibrate on separate data.

## Reference

- [scikit-learn SVM user guide](https://scikit-learn.org/stable/modules/svm.html)
