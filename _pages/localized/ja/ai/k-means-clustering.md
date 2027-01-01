---
layout: single
lang: ja
locale: ja-JP
title: "K-meansクラスタリング：重心割当・Elbow法・Silhouette分析"
excerpt: "重心初期化と更新、空クラスタへの対処、K選択と可視化をPythonで実践します。"
description: "重心初期化と更新、空クラスタへの対処、K選択と可視化をPythonで実践します。"
permalink: /ja/ai/k-means-clustering/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-11-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## K-meansとは？

ラベルなしデータをKクラスタに分け、各点と割り当てられた重心のユークリッド距離の二乗和を最小化する教師なし手法です。

![K-meansのクラスタ重心と割当](https://github.com/user-attachments/assets/531e66d0-e255-486f-b855-ca5c9075ed45)

画像出典：[K-means clustering introduction](https://www.geeksforgeeks.org/k-means-clustering-introduction/)。

```text
minimize  Σ_i ||x_i - μ_(c_i)||²
```

## アルゴリズムと限界

1. K個の重心をランダムまたはk-means++で初期化。
2. 各点を最近傍重心へ割り当てる。
3. クラスタ内の平均値を新しい重心とする。
4. 収束または反復回数上限まで繰り返す。

割当と重心を交互に最適化し、空クラスタがない正確な更新なら目的値は増加しませんが局所解に留まる可能性があります。高速で単純な一方、K選択、初期化依存、外れ値、非凸または細長いクラスタへの適合が課題です。

## NumPyによる手動実装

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

空クラスタでは旧重心を残してゼロ除算を防ぎます。本番アルゴリズムでは空重心の再初期化も検討し、複数の初期値から再実行します。二乗距離でも最近傍の順位は変わらず平方根計算を省けます。

## Elbow法とSilhouetteによるK選択

WCSS（inertia）はKとともに通常減少するので、改善の鈍化点をElbow法で調べます。ただし明確な肘があるとは限りません。Silhouette係数は同一クラスタとの平均距離a、他クラスタとの平均距離の最小値bから(b-a)/max(a,b)を求めます。-1〜1であり大きいほどその距離指標で凝集・分離が良好です。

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

三つのblobからK=1〜10のWCSSをグラフ化し、K≥2でSilhouetteを計算しK=3の重心を表示します。クラスタラベルは任意で生成時ラベルの番号と一致しなくても問題ありません。

## 応用と評価

顧客セグメント、画像色量子化、ベクトル圧縮、重心からの距離による異常検出、TF-IDFや埋め込みの文書グループ化、推薦、遺伝子発現の分類、検索結果の整理に利用できます。医療画像等の重要用途では色クラスタリングだけで臓器を識別できると仮定せずラベル付きデータで検証します。標準化、複数初期化、非凸群にはDBSCANなど別手法も比較し、実課題の品質を判断します。

## 参考資料
- [scikit-learn KMeans](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.KMeans.html)
