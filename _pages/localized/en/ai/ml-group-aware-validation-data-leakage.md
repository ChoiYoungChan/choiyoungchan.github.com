---
layout: single
lang: en
locale: en-US
title: "When 100% accuracy is misleading: group-aware validation against data leakage"
excerpt: "Reproduce leakage from repeated entities and design group-aware validation and independent tests."
description: "Reproduce leakage from repeated entities and design group-aware validation and independent tests."
permalink: /en/ai/ml-group-aware-validation-data-leakage/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 14:32:31 +0900
last_modified_at: 2027-01-01 14:32:31 +0900
---

## A high-scoring model that fails on a new customer

Imagine collecting vibration data from each machine once per second. With a million rows randomly split into 80% training and 20% validation, the same machines are likely to appear on both sides. The classifier may memorize machine-specific signals rather than general defect features and still score highly.

This is related to overfitting, but regularization or dropout alone will not fix it. First establish whether validation represents deployment.

## 1. Why row independence breaks

Write the j-th observation from group g as x(g,j). Observations from the same patient, user, machine, production lot or source document may be correlated through a shared latent factor z(g).

~~~text
x(g,j) = f(z(g), observation-level variation) + noise(g,j)
~~~

If generalization to unseen groups is the goal, the validation groups must not overlap the training groups. Otherwise the validation risk may approximate conditional risk for known groups. Treating every row as independent can also underestimate standard errors.

Group leakage differs from including the answer as a feature. Even after removing machine serial numbers, image backgrounds or instrument calibration signatures may serve as proxies for identity.

## 2. Minimal reproduction: the 120-row trap

There are twelve groups with ten observations each, and a fixed binary label per group. The lookup classifier memorizes the majority label for known groups and returns the global training majority for unseen groups. It is a deliberately non-generalizing control model.

~~~python
from collections import Counter

rows = [(g, g % 2) for g in range(12) for _ in range(10)]

def fit_lookup(train):
    votes = {}
    for group, label in train:
        votes.setdefault(group, Counter())[label] += 1
    known = {g: c.most_common(1)[0][0] for g, c in votes.items()}
    fallback = Counter(y for _, y in train).most_common(1)[0][0]
    return lambda g: known.get(g, fallback)

def evaluate(train, test):
    predict = fit_lookup(train)
    overlap = {g for g, _ in train} & {g for g, _ in test}
    accuracy = sum(predict(g) == y for g, y in test) / len(test)
    return len(overlap), accuracy

# Every group contributes eight train rows and two test rows.
row_train = [r for i, r in enumerate(rows) if i % 10 < 8]
row_test = [r for i, r in enumerate(rows) if i % 10 >= 8]

# Four completely unseen groups, with balanced binary labels.
group_train = [r for r in rows if r[0] < 8]
group_test = [r for r in rows if r[0] >= 8]

assert evaluate(row_train, row_test) == (12, 1.0)
assert evaluate(group_train, group_test) == (0, 0.5)
for name, train, test in [
    ("row", row_train, row_test),
    ("group", group_train, group_test),
]:
    overlap, accuracy = evaluate(train, test)
    print(f"{name}: overlap={overlap}, accuracy={accuracy:.2f}")
~~~

Output: row: overlap=12, accuracy=1.00 and group: overlap=0, accuracy=0.50. The row split uses eight training and two test rows per group; the group split holds out all rows of four groups. Test-row counts differ, but the relevant issue is whether the task evaluates previously seen entities. The 0.50 result on a balanced synthetic sample is not a universal real-world score.

## 3. Use GroupKFold with a Pipeline

For real data, GroupKFold can prevent a group from appearing in training and validation simultaneously. Five folds require at least five groups; inspect class distribution in each fold.

The example assumes NumPy arrays X, y and groups for binary classification. X contains features available at prediction time; group IDs are passed separately.

~~~python
from sklearn.model_selection import GroupKFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

# X: available-at-prediction features; y: labels; groups: entity IDs
pipe = make_pipeline(StandardScaler(), LogisticRegression(max_iter=500))
cv = GroupKFold(n_splits=5)
for train, test in cv.split(X, y, groups):
    assert not (set(groups[train]) & set(groups[test]))
scores = cross_val_score(pipe, X, y, groups=groups, cv=cv,
                         scoring="balanced_accuracy")
~~~

Put scaling inside a Pipeline instead of fitting it on all data before splitting. Scaling statistics and model parameters must be learned from each fold's training data only. Apply the same principle to label-based feature selection, imputation, target encoding and augmentation. If a fold contains only one class, metrics or training may be unstable; consider stratification subject to group constraints or redesign the split.

## 4. Match evaluation to deployment

| Deployment | Validation design |
| --- | --- |
| Predict the next observation of known machines | Chronological split, past information only |
| Generalize to new machines | Hold out machine IDs |
| Apply to a new hospital or factory | Hold out sites |
| New customers at future dates | Combine group and time restrictions |

Group splitting alone does not prevent training on future data to predict the past. It may be necessary to hold out both new groups and later periods. Keep chunks of one source document or images from the same patient in the same group.

## 5. Checklist for trustworthy performance

- Examine samples per group, class distribution and duplicated sources before splitting.
- Assert that training, validation and final test group intersections are empty.
- Choose hyperparameters on internal validation, then evaluate once on independent test data. A repeatedly consulted test set is no longer independent.
- Inspect balanced accuracy, per-class recall and group-level performance as well as accuracy. Compare group-macro averages when large groups dominate row-weighted metrics.
- Quantify uncertainty without treating correlated observations as independent, for example with suitable group-level resampling.

If changing the split lowers the score, the model did not suddenly deteriorate. The earlier number may have answered a different question. Splitting by the actual deployment unit is the starting point for reliable improvement.

## References

- [scikit-learn: Cross-validation for grouped data](https://scikit-learn.org/stable/modules/cross_validation.html#cross-validation-iterators-for-grouped-data)
- [GroupKFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html)
- [Common pitfalls: data leakage](https://scikit-learn.org/stable/common_pitfalls.html)

