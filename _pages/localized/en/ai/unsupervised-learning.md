---
layout: single
lang: en
locale: en-US
title: "Unsupervised learning: clustering, dimensionality reduction and association rules"
excerpt: "Explore unlabeled data with K-means, DBSCAN, PCA and evaluation metrics in a coherent Python workflow."
description: "Explore unlabeled data with K-means, DBSCAN, PCA and evaluation metrics in a coherent Python workflow."
permalink: /en/ai/unsupervised-learning/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-11-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## What is unsupervised learning?

Unlike supervised learning, unsupervised learning discovers data structure without target labels. It can reveal clusters, lower-dimensional representations or dependencies between events. These patterns depend on chosen features and assumptions; discovered groups are not automatically meaningful.

![Unsupervised learning illustration](https://github.com/user-attachments/assets/f8fc93ed-b6fd-4485-b2ac-aec61ffa17d3)

Image source: [Unsupervised learning](https://www.geeksforgeeks.org/unsupervised-learning/).

## Three main types

- Clustering: group related customer behaviors or document vectors. K-means groups around centroids; DBSCAN uses density and can identify noise.
- Dimensionality reduction: PCA preserves high-variance linear directions; t-SNE is useful for exploratory visualizations but not a generic distance-preserving transform.
- Association rules: discover frequent co-occurrences such as product combinations; Apriori and FP-growth find frequent itemsets.

For an association A→B, support=P(A∩B), confidence=P(B|A), lift=P(B|A)/P(B). High confidence alone does not imply a useful connection if B is common independently.

## Workflow

Collect representative data, handle missing values and scaling, choose a method matched to the problem, fit the model and interpret the results. If models are used on later unseen samples, fit transformations on training data only.

## Python clustering, PCA and visualization

```python
import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import make_blobs
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans,DBSCAN
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score

X,_=make_blobs(n_samples=300,centers=3,cluster_std=.6,random_state=42)
Xs=StandardScaler().fit_transform(X)
km=KMeans(n_clusters=3,n_init=10,random_state=42).fit(Xs)
db=DBSCAN(eps=.25,min_samples=5).fit(Xs)
Z=PCA(n_components=2).fit_transform(Xs)
fig,axes=plt.subplots(1,3,figsize=(12,4))
axes[0].scatter(*Xs.T,c=km.labels_,s=15)
axes[0].scatter(*km.cluster_centers_.T,c="red",marker="x",s=150)
axes[0].set_title("K-means (scaled)")
axes[1].scatter(*Xs.T,c=db.labels_,s=15)
axes[1].set_title("DBSCAN (-1 = noise)")
axes[2].scatter(*Z.T,c=km.labels_,s=15)
axes[2].set_title("PCA projection")
plt.tight_layout()
plt.show()
print("K-means silhouette",silhouette_score(Xs,km.labels_))
nonnoise=db.labels_!=-1
if 1<len(np.unique(db.labels_[nonnoise]))<nonnoise.sum():
    print("DBSCAN silhouette",silhouette_score(Xs[nonnoise],db.labels_[nonnoise]))
```

This corrected example uses consistent variable names and plots standardized cluster centers in the same coordinates as data. PCA takes the same standardized inputs. It projects two dimensions to two for illustration; on higher-dimensional data one may reduce to two. DBSCAN labels noise -1, and silhouette is only defined when at least two nonempty clusters and fewer clusters than samples are evaluated. K-means can produce compact clusters; DBSCAN may recover differently shaped groups.

## Evaluation and applications

Without labels, use visualization, silhouette, cluster stability, reconstruction error, held-out density and expert assessment appropriate to the use case. Compare clusters across resampled data and parameter choices. Applications include customer segmentation, recommendation, anomaly detection, feature extraction/compression and topic discovery. Real usefulness requires a measurable downstream benefit, not just an attractive plot.

## References

- [scikit-learn clustering](https://scikit-learn.org/stable/modules/clustering.html)
- [scikit-learn decomposition](https://scikit-learn.org/stable/modules/decomposition.html)
