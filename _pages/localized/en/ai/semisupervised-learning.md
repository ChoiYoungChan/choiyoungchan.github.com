---
layout: single
lang: en
locale: en-US
title: "Semi-supervised learning: self-training, co-training and graph label propagation"
excerpt: "Use labeled and unlabeled data, compare self-training and LabelSpreading on held-out examples, and avoid confirmation bias."
description: "Use labeled and unlabeled data, compare self-training and LabelSpreading on held-out examples, and avoid confirmation bias."
permalink: /en/ai/semisupervised-learning/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-11-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## What is semi-supervised learning?

Semi-supervised learning combines a limited set of labeled examples with a larger unlabeled set. Labeling images, documents and specialized data can be costly; using abundant unlabeled observations can help when their distribution and cluster structure align with the task.

![Semi-supervised learning workflow](https://github.com/user-attachments/assets/5a711221-aabb-49f3-ad29-20950b64b703)

Image source: [Semi-supervised learning](https://www.geeksforgeeks.org/ml-semi-supervised-learning/).

## Four approaches

1. Self-training: train on labeled data, predict labels for unlabeled samples, add high-confidence pseudo-labels, repeat. Incorrect labels can reinforce errors (confirmation bias).
2. Co-training: train classifiers on distinct informative views such as color and shape; exchange confident predictions when assumptions support it. Agreement alone does not prove correctness.
3. Graph methods: represent observations as nodes, connect by similarity, propagate labels using LabelSpreading or LabelPropagation. These use graph structure rather than the same iterative pseudo-labeling method.
4. Generative methods: fit probability distributions (for example Gaussian mixtures) and associate latent components with labeled classes. Components do not automatically equal classes.

## Compare on a separate test set

Use synthetic moons data, reveal only 10% of training labels, and compare supervised baseline, self-training and graph label spreading. The original examples evaluated all training observations or misaligned slices; here the test set is excluded from training and pseudo-label selection.

```python
import numpy as np
from sklearn.datasets import make_moons
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.semi_supervised import LabelSpreading
from sklearn.metrics import accuracy_score

X,y=make_moons(n_samples=1000,noise=.15,random_state=42)
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.25,stratify=y,random_state=42)
labeled,unlabeled=train_test_split(np.arange(len(Xtr)),test_size=.9,
                                    stratify=ytr,random_state=7)
base=LogisticRegression().fit(Xtr[labeled],ytr[labeled])
print("Supervised baseline",accuracy_score(yte,base.predict(Xte)))

Xwork=Xtr[labeled].copy()
ywork=ytr[labeled].copy()
remaining=unlabeled.copy()
model=base
for _ in range(5):
    if not len(remaining):
        break
    prob=model.predict_proba(Xtr[remaining])
    confident=prob.max(axis=1)>=.9
    if not confident.any():
        break
    selected=remaining[confident]
    pseudo=model.classes_[prob[confident].argmax(axis=1)]
    Xwork=np.vstack([Xwork,Xtr[selected]])
    ywork=np.r_[ywork,pseudo]
    model=LogisticRegression().fit(Xwork,ywork)
    remaining=remaining[~confident]
print("Self-training",accuracy_score(yte,model.predict(Xte)))

y_partial=np.full(len(ytr),-1)
y_partial[labeled]=ytr[labeled]
spreading=LabelSpreading(kernel="knn",n_neighbors=10,alpha=.2)
spreading.fit(Xtr,y_partial)
print("Label spreading",accuracy_score(yte,spreading.predict(Xte)))
```

Pseudo-label threshold .9 is illustrative; confidence is not necessarily calibrated. The printed results depend on data geometry and the algorithms. Try multiple labeled subsets and seeds, tune confidence threshold separately, report variation and compare with the supervised baseline.

## When is it useful?

Image classification, text and webpage categorization, specialized medical-image research where expert annotation costs are high. Unlabeled out-of-distribution samples can reduce accuracy; screen their relevance. Save final independent labeled data for evaluation, and consider human review of low-confidence or critical cases.

## Reference
- [scikit-learn semi-supervised learning](https://scikit-learn.org/stable/modules/semi_supervised.html)
