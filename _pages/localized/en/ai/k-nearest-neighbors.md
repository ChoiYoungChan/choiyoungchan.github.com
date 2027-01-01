---
layout: single
lang: en
locale: en-US
title: "K-nearest neighbors (KNN): distance metrics, K selection and Python examples"
excerpt: "Understand nearest-neighbor classification, Euclidean/Manhattan/Minkowski distance, scaling, and validation."
description: "Understand nearest-neighbor classification, Euclidean/Manhattan/Minkowski distance, scaling, and validation."
permalink: /en/ai/k-nearest-neighbors/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-11-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## K-nearest neighbors in machine learning

KNN predicts a class using the labels of the K nearest training examples. K is the number of neighbors, a hyperparameter chosen by the practitioner. Unlike models that learn a compact parameterization, KNN stores training instances and searches them at prediction time. For example, a new sensor measurement can be compared with measurements of known normal and abnormal parts.

![K-nearest-neighbor distance illustration](https://github.com/user-attachments/assets/c42b0cbf-29be-4a31-89ff-11e27d11b7a1)

Image source: [IBM KNN overview](https://www.ibm.com/think/topics/knn).

## Advantages, limitations and K selection

KNN is intuitive, easy to implement, and works for classification and regression. It can be computationally expensive on large datasets because of distance queries, is sensitive to outliers, scale and sparse neighborhoods, and requires selecting K appropriately. Smaller K can overfit noise; larger K can oversmooth. Select K by cross-validation on training data. A performance-versus-K plot can identify stable regions but does not have a guaranteed elbow.

## Distance metrics and algorithm

For a query q and training point x:

```text
Euclidean: sqrt(sum_i (q_i-x_i)^2)
Manhattan: sum_i |q_i-x_i|
Minkowski: (sum_i |q_i-x_i|^p)^(1/p), p >= 1
```

Euclidean distance is a straight-line distance, Manhattan distance sums coordinate-axis distances, and Minkowski generalizes both (p=2 and p=1). Euclidean distances are affected by feature scale and outliers. In high dimensions, distances may concentrate, making nearest-neighbor distinctions less informative; distances do not necessarily grow exponentially. Standardization prevents large numerical units from dominating. Manhattan can be less sensitive to very large individual coordinate differences.

Procedure: compute distances, select K closest points, then choose the most frequent class. Use a deterministic tie policy or distance-weighted voting when appropriate. A brute-force query costs O(nd) distance computations and sorting costs O(n log n); approximate or indexed search may help at scale.

```python
import numpy as np
from collections import Counter

X = np.array([[1,1],[1.5,1.5],[2,2],[8,8],[9,9],[8.5,8.5]])
y = np.array([0,0,0,1,1,1])
query = np.array([5,5])
k = 3

distances = np.linalg.norm(X-query, axis=1)
neighbors = np.argsort(distances, kind="stable")[:k]
counts = Counter(y[neighbors])
prediction = min(counts, key=lambda label: (-counts[label], label))
print(neighbors, prediction)
```

The three closest indices should be 2, 3, 1 (index 5 is tied with 1 but stable order favors 1), so class 0 wins. Changing K or the tie policy can change the prediction.

## Classification and visualization with scikit-learn

```python
import numpy as np
import matplotlib.pyplot as plt
from sklearn.neighbors import KNeighborsClassifier
from sklearn.datasets import make_blobs
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.metrics import accuracy_score

X, y = make_blobs(n_samples=200, centers=[(1,1),(8,8)],
                  cluster_std=1.3, random_state=42)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=.25,
                                      stratify=y, random_state=42)
pipe = make_pipeline(StandardScaler(), KNeighborsClassifier())
search = GridSearchCV(pipe, {"kneighborsclassifier__n_neighbors":[1,3,5,9]},
                      cv=5, scoring="accuracy")
search.fit(Xtr,ytr)
pred = search.predict(Xte)
print(search.best_params_, accuracy_score(yte,pred))

query = np.array([[5,5]])
label = search.predict(query)[0]
plt.scatter(Xtr[:,0], Xtr[:,1], c=ytr, label="Training")
plt.scatter(Xte[:,0], Xte[:,1], facecolors="none", edgecolors="gray")
plt.scatter(query[:,0],query[:,1], marker="x", s=180, c="red",
            label=f"Query: class {label}")
plt.legend()
plt.title("KNN classification")
plt.show()
```

The pipeline standardizes using each training fold only. Grid search chooses K using training cross-validation, and the final test remains separate. The plot distinguishes training and query points; results are illustrative, not a guarantee for real datasets.

## Applications

- Recommendation: identify similar user or product embeddings for ranking.
- Image recognition: compare image features for character, object or face matching, subject to proper privacy and validation.
- NLP: classify text embeddings or retrieve relevant FAQ/document passages; nearest-neighbor retrieval alone is not automatic summarization.
- Medical research: compare similar observations or gene profiles; actual diagnosis requires clinical validation.
- Finance: flag unusual transactions or model credit risks on independent data.
- Other: pattern recognition and anomaly detection using local neighborhood density.

## References

- [scikit-learn nearest neighbors](https://scikit-learn.org/stable/modules/neighbors.html)
- [IBM KNN](https://www.ibm.com/think/topics/knn)
