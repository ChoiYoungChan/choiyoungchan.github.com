---
layout: single
lang: en
locale: en-US
title: "AI model development workflow: data collection, storage, preprocessing, analysis and training"
excerpt: "A practical five-stage model-development workflow with reproducible evaluation, dataset versioning and deployment validation."
description: "A practical five-stage model-development workflow with reproducible evaluation, dataset versioning and deployment validation."
permalink: /en/ai/ai-model_dev_sequence/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-04-22
last_modified_at: 2027-01-01 22:36:25 +0900
---

## AI model development is an interconnected process

The stages depend on each other: poor collection limits achievable model quality. A practical workflow starts with a task and evaluation definition, then proceeds through data collection, storage, preprocessing, analysis and model creation.

## 1. Data collection

Identify suitable sources such as databases, APIs, sensors and permitted web data. Validate formats for text, numerical records, images or audio. For supervised learning define labeling rules and confirm label consistency. Collect representative edge cases, class balance and data provenance; volume alone is not sufficient.

## 2. Data storage

Select storage suited to volume, security and access patterns (local files, cloud object store, SQL or NoSQL database). CSV is convenient for small tables, JSON for nested records, and Parquet for analytic columns. Keep original data separate from derived data, versions and transformation metadata.

## 3. Data preprocessing

Inspect missing values, outliers and duplicates. Scale numerical features when needed; extract informative features or reduce dimensionality. Split by independent entities or time before fitting transformations to avoid leakage and keep a true holdout. Do not automatically remove rare high-risk cases as outliers.

## 4. Data analysis

Visualize distributions and histograms, inspect mean, variance and correlations between features and targets. Correlation does not establish causality. Inspect label leakage, group imbalances and deployment distribution shifts. Document which transformations improve a clear baseline.

## 5. Model creation and evaluation

Choose an algorithm matching the task (linear regression for continuous targets, logistic regression for categories, neural networks when justified), select learning rate, epochs and other parameters through validation, train and evaluate. Keep test data untouched until the final check.

```python
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report

X,y=make_classification(n_samples=1200,n_features=8,random_state=42)
Xtr,Xte,ytr,yte=train_test_split(X,y,stratify=y,test_size=.2,random_state=42)
model=make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000))
scores=cross_val_score(model,Xtr,ytr,cv=5,scoring="f1")
print("CV F1",scores.mean(),scores.std())
model.fit(Xtr,ytr)
print(classification_report(yte,model.predict(Xte)))
```

The pipeline fits scaling separately within training folds, reports cross-validation F1 mean and standard deviation, then evaluates the trained model on the held-out data. On a real product also inspect latency, memory, cost and error slices.

## Release and monitor

Version the model, data and preprocessing together, run integration and end-to-end tests, track actual performance and update when data changes. A passing training run is not evidence that a service is ready for deployment. Iterating from observed failures is part of the development cycle, not a separate paperwork step.
