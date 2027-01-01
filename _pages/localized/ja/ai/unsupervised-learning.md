---
layout: single
lang: ja
locale: ja-JP
title: "教師なし学習：クラスタリング・次元削減・連関規則"
excerpt: "ラベルなしデータをK-means・DBSCAN・PCAで探索し、Pythonによる評価と可視化を行います。"
description: "ラベルなしデータをK-means・DBSCAN・PCAで探索し、Pythonによる評価と可視化を行います。"
permalink: /ja/ai/unsupervised-learning/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-11-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 教師なし学習とは？

教師あり学習と異なり、正解ラベルを与えずにデータ自体の構造を調べます。クラスタ、低次元表現、イベント間の依存関係を発見できますが、特徴や仮定に依存し、得られたグループが必ず意味を持つわけではありません。

![教師なし学習のイメージ](https://github.com/user-attachments/assets/f8fc93ed-b6fd-4485-b2ac-aec61ffa17d3)

画像出典：[Unsupervised learning](https://www.geeksforgeeks.org/unsupervised-learning/)。

## 三つの代表的な手法

- クラスタリング：似た顧客行動や文書ベクトルを分類。K-meansは重心、DBSCANは密度を使いノイズも識別。
- 次元削減：PCAは高分散の線形方向を保持し、t-SNEは探索的可視化に有用ですが一般的な距離保存変換ではありません。
- 連関規則：商品組み合わせなど共起を求める。Apriori・FP-growthは頻出アイテム集合を探索する。

A→Bの連関ではsupport=P(A∩B)、confidence=P(B|A)、lift=P(B|A)/P(B)です。B自体が頻出なら高いconfidenceだけでは有益な関連を意味しません。

## 処理の流れ

代表的データを集め、欠損値とスケールを処理し、問題に適した手法を選択して学習・解釈します。配布後の未知標本に使うモデルなら変換を訓練データのみから適合させます。

## Pythonによるクラスタ・PCA・可視化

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

変数名を一貫させ、標準化空間の重心を同じ座標系のデータ上に描画しています。PCAにも同じ標準化データを使い、例では2次元から2次元の射影を表示します。高次元なら可視化のため2次元へ減らせます。DBSCANのノイズは-1です。Silhouetteは評価標本数より少なく、二つ以上の非空クラスタがある場合に計算できます。K-meansはコンパクトな群、DBSCANは異なる形の群も捉える場合があります。

## 評価と応用

ラベルがない場合は可視化、Silhouette、クラスタ安定性、再構成誤差、独立データの密度、専門家評価など課題に適した指標を使います。再標本化やパラメータ変更による安定性も比較します。顧客分析、推薦、異常検知、画像圧縮・特徴抽出、トピック探索等に応用できますが、美しい図だけでなく後工程に測定可能な価値があるか確認します。

## 参考資料

- [scikit-learn clustering](https://scikit-learn.org/stable/modules/clustering.html)
- [scikit-learn decomposition](https://scikit-learn.org/stable/modules/decomposition.html)
