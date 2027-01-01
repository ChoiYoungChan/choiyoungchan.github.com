---
layout: single
lang: ja
locale: ja-JP
title: "LassoとElastic Net：Soft Thresholdingで理解する疎な回帰"
excerpt: "L1・L2正則化、直交設計でのLasso解、相関する特徴の問題を実験で分析します。"
description: "L1・L2正則化、直交設計でのLasso解、相関する特徴の問題を実験で分析します。"
permalink: /ja/ai/ml-lasso-elastic-net-soft-thresholding/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 00:50:57 +0900
last_modified_at: 2027-01-01 22:36:25 +0900
---

## どの変数の係数を厳密に0にできるのか？

特徴数が多い回帰モデルは、不要な変数や標本ノイズに過学習する可能性があります。Ridge（L2）は係数を連続的に縮小しますが、一般には厳密な0にしません。Lasso（L1）は係数の絶対値に罰則を課し、疎な解を得られる場合があります。

## 1. 直交設計におけるLassoの解

平均を除いたX、yに関して考えます。

```text
min_w  (1/(2n)) ||y - Xw||₂² + λ Σ_j |w_j|
```

直交正規化条件XᵀX/n=Iなら座標ごとに独立して最適化できます。z_j=X_jᵀy/nと置くと、定数項を除く座標の目的関数は(w_j-z_j)²/2+λ|w_j|となります。

```text
w_j = sign(z_j) · max(|z_j| - λ, 0)
```

これがsoft thresholding演算です。|z_j|≤λでは係数が厳密に0になります。非直交特徴では残差を順次更新する座標降下法などで最適化します。例としてz=0.8、λ=0.3なら係数は0.5、z=-0.2なら0です。

## 2. Elastic Netの目的関数

L1とL2を組み合わせます。

```text
min_w  (1/(2n)) ||y-Xw||₂²
       + α ρ ||w||₁ + (α(1-ρ)/2)||w||₂²
```

ρ=1はLasso、0<ρ<1は混合です。特徴が強く相関するとLassoは学習標本の変化で選択変数を入れ替える場合があります。L2はそれらの係数の不安定性を抑えることが期待されます。正則化の強度はモデルの適合度と複雑性の間の調整です。

## 3. 相関データによる実験

```python
import numpy as np
from sklearn.linear_model import Lasso, ElasticNet
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error

rng = np.random.default_rng(1)
z = rng.normal(size=400)
X = np.column_stack([
    z + rng.normal(0, .03, len(z)),
    z + rng.normal(0, .03, len(z)),
    rng.normal(size=len(z))
])
y = 3*z + rng.normal(0, .5, len(z))

Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=.25, random_state=7)
for reg in [Lasso(alpha=.1), ElasticNet(alpha=.1, l1_ratio=.5)]:
    model = make_pipeline(StandardScaler(), reg)
    model.fit(Xtr, ytr)
    pred = model.predict(Xte)
    print(type(reg).__name__, reg.coef_, mean_squared_error(yte, pred))
```

設定によって結果は変わります。相関する二つの特徴にどのように係数が配分されるかとテスト誤差を比較します。標準化により測定単位の違いが恣意的に罰則へ影響することを防げます。ただし物理単位に意味がある場合には、専門知識に基づいた罰則も検討します。

## 4. 検証設計

αとρは検証データまたは交差検証で選び、テストセットは最終評価用に残します。前処理の学習も各訓練foldに限定します。ブートストラップで繰り返し再標本化し、各係数が非ゼロになる頻度を記録すると選択安定性の評価に役立ちます。相関特徴はグループで解釈する方法もあります。

疎な係数は因果関係の証明ではありません。相関する別変数が情報を代表するため、係数がゼロでもその特徴に意味がないとは限りません。

## 参考資料
- [Tibshirani, Regression Shrinkage and Selection via the Lasso (1996)](https://doi.org/10.1111/j.2517-6161.1996.tb02080.x)
- [Zou and Hastie, Regularization and variable selection via the elastic net (2005)](https://doi.org/10.1111/j.1467-9868.2005.00503.x)
- [scikit-learn ElasticNet](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.ElasticNet.html)
