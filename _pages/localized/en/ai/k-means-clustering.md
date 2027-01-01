---
layout: single
lang: en
locale: en-US
title: "K-means clustering: centroid assignment, elbow and silhouette analysis"
excerpt: "Implement centroid initialization and updates, handle empty clusters, and evaluate K with Python and scikit-learn."
description: "Implement centroid initialization and updates, handle empty clusters, and evaluate K with Python and scikit-learn."
permalink: /en/ai/k-means-clustering/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-11-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## What is K-means?

K-means groups unlabeled data into K clusters, minimizing total squared Euclidean distance from each point to its assigned centroid.

![K-means cluster centers and assignments](https://github.com/user-attachments/assets/531e66d0-e255-486f-b855-ca5c9075ed45)

Image source: [K-means clustering introduction](https://www.geeksforgeeks.org/k-means-clustering-introduction/).

```text
minimize  Σ_i ||x_i - μ_(c_i)||²
```

## Algorithm and practical limits

1. Initialize K centroids, randomly or with k-means++.
2. Assign each point to its nearest centroid.
3. Recompute centroids as the mean of assigned points.
4. Repeat until convergence or iteration limit.

K-means alternately optimizes assignments and centroids; the objective cannot increase under exact nonempty updates, but convergence is only to a local solution. Advantages are speed and simplicity. Limitations include choosing K, initialization sensitivity, outliers, and poor fit for elongated or nonconvex groups.

## Manual NumPy example

```python
import numpy as np
from sklearn.datasets import make_blobs

X,_=make_blobs(n_samples=300,centers=3,cluster_std=.6,random_state=42)
rng=np.random.default_rng(4)
k=3
centers=X[rng.choice(len(X),size=k,replace=False)].copy()
for iteration in range(100):
    d2=((X[:,None,:]-centers[None,:,:])**2).sum(axis=2)
    labels=d2.argmin(axis=1)
    new=np.array([X[labels==i].mean(axis=0) if np.any(labels==i)
                  else centers[i] for i in range(k)])
    if np.allclose(new,centers):
        centers=new
        break
    centers=new
labels=((X[:,None,:]-centers[None,:,:])**2).sum(axis=2).argmin(axis=1)
print(centers, np.sum((X-centers[labels])**2))
```

Empty clusters are handled without dividing by zero by retaining the old centroid. Production algorithms may instead reinitialize empty centers; repeated starts help. Squared distances preserve nearest order and avoid unnecessary square roots.

## Choose K via elbow and silhouette

WCSS (inertia) generally decreases as K increases, so an elbow can indicate diminishing returns but is not guaranteed. The silhouette coefficient of a sample is (b-a)/max(a,b), where a is the average within-cluster distance and b the smallest average distance to another cluster. Scores range from -1 to 1; higher means tighter separated clusters under that metric.

```python
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

ks=range(1,11)
models=[KMeans(n_clusters=k,init="k-means++",n_init=10,
              random_state=42).fit(X) for k in ks]
plt.plot(list(ks),[m.inertia_ for m in models],marker="o")
plt.xlabel("Number of clusters")
plt.ylabel("WCSS")
plt.show()
for k,m in zip(ks,models):
    if k>1:
        print(k,silhouette_score(X,m.labels_))
model=models[2]
plt.scatter(X[:,0],X[:,1],c=model.labels_)
plt.scatter(model.cluster_centers_[:,0],model.cluster_centers_[:,1],
            marker="x",s=200,c="red")
plt.title("K-means")
plt.show()
```

The example generates three blobs, plots WCSS for K=1..10, computes silhouette when K≥2 and visualizes the K=3 result. Cluster labels are arbitrary; they need not match generated labels numerically.

## Applications and evaluation

Customer segmentation, image color quantization, vector compression, anomaly detection using distance to centers, document clustering with TF-IDF/embeddings, recommendation, gene-expression grouping and search result organization. For medical imaging or other consequential domains, validate segmentation with appropriate labeled data rather than assuming color clustering identifies anatomy. Compare standardized features, multiple initializations and alternative methods such as DBSCAN for nonconvex clusters; inspect cluster quality in the real task as well as generic metrics.

## Reference
- [scikit-learn KMeans](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.KMeans.html)
