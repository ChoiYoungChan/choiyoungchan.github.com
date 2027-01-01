---
layout: single
lang: ja
locale: ja-JP
title: "K近傍法（KNN）：距離指標、Kの選択とPython実装"
excerpt: "K近傍分類の仕組み、Euclidean・Manhattan・Minkowski距離、標準化と検証を解説します。"
description: "K近傍分類の仕組み、Euclidean・Manhattan・Minkowski距離、標準化と検証を解説します。"
permalink: /ja/ai/k-nearest-neighbors/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-11-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 機械学習のK近傍法

KNNは学習標本の中でK個の最も近い点を探し、それらのラベルから新しいデータを分類します。Kは近傍数であり利用者が選択するハイパーパラメータです。コンパクトな重みを学習するモデルとは異なり、学習標本を保持して推論時に検索します。例えば新しいセンサー測定値を既知の良品・不良品測定値と比較できます。

![K近傍法の距離と分類の図](https://github.com/user-attachments/assets/c42b0cbf-29be-4a31-89ff-11e27d11b7a1)

画像出典：[IBM K近傍法](https://www.ibm.com/think/topics/knn)。

## 長所・短所とKの選択

直感的で実装が容易、分類と回帰に利用できます。一方、多数の標本との距離計算が必要であり大規模データでは推論コストが高く、外れ値、スケール、疎な近傍に敏感です。Kが小さすぎるとノイズに過学習し、大きすぎると局所的パターンを失う可能性があります。訓練データ内の交差検証でKを選び、性能とKのグラフで安定領域を確認します。必ずelbowが存在するわけではありません。

## 距離指標と処理手順

クエリqと学習標本xに対する距離：

```text
Euclidean: sqrt(sum_i (q_i-x_i)^2)
Manhattan: sum_i |q_i-x_i|
Minkowski: (sum_i |q_i-x_i|^p)^(1/p), p >= 1
```

Euclideanは直線距離、Manhattanは各軸の距離和、Minkowskiは両方を一般化した距離（p=2、p=1）です。Euclideanは特徴スケールや外れ値の影響を受けます。高次元では距離が集中し近傍の区別が難しくなることがありますが、必ず指数的に増えるわけではありません。標準化によって数値単位の違いを調整します。Manhattanは一つの極端な座標差の影響が比較的小さい場合があります。

全点との距離を計算し、K最近傍を選択し、最頻ラベルで予測します。同数票なら一貫したルールを使うか距離重み付き投票を検討します。全探索の距離計算はO(nd)、全ソートはO(n log n)なので大規模検索には索引や近似探索も有用です。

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

最近傍三点のインデックスは2、3、1です（5は1と同距離なので安定ソートで1が先）。クラス0が多数となります。Kや同点ルールを変えると結果も変わり得ます。

## scikit-learnによる分類と可視化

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

Pipelineで各訓練foldだけから標準化を学習します。GridSearchCVでKを選び、独立テストを保持します。グラフでは学習点と新規点を確認できますが、結果は合成データの例であり実データ性能を保証しません。

## 応用分野

- 推薦：似た利用者や商品の埋め込みを検索。
- 画像認識：文字、物体、顔等の特徴照合（プライバシーと検証が必要）。
- NLP：テキスト分類やFAQ・文書検索。近傍検索だけで自動要約できるとは限らない。
- 医療研究：類似観測・遺伝子プロファイルの解析。診断には臨床検証が必要。
- 金融：取引異常や信用リスクの独立データ評価。
- その他：パターン認識や局所密度を使った異常検出。

## 参考資料

- [scikit-learn nearest neighbors](https://scikit-learn.org/stable/modules/neighbors.html)
- [IBM K近傍法](https://www.ibm.com/think/topics/knn)
