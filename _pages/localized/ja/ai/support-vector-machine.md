---
layout: single
lang: ja
locale: ja-JP
title: "サポートベクトルマシン（SVM）：最大マージン、カーネルとPython分類"
excerpt: "線形・非線形SVM、ハード/ソフトマージン、支持ベクトル、カーネルを比較します。"
description: "線形・非線形SVM、ハード/ソフトマージン、支持ベクトル、カーネルを比較します。"
permalink: /ja/ai/support-vector-machine/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-11-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## サポートベクトルマシンとは？

SVMはラベル付きデータを分ける境界面を求め、マージンを広くすることを目指します。高次元分類で有用な場合がありますが、性能はデータと設定に依存します。

![SVMのマージンと支持ベクトル](https://github.com/user-attachments/assets/27e9f52d-0de2-42ac-8e41-bcfb13efc842)

画像出典：[Hands-On Cloud SVM tutorial](https://hands-on.cloud/svm-python-tutorial/)。

## 種類と特徴

- 線形SVM：入力空間の線形超平面で分類。
- 非線形SVM：高次元特徴を明示計算せずカーネルで特徴空間の類似度を表現。
- ハードマージン：完全分離が必要。
- ソフトマージン：Cで誤りの許容度を調整。

二値ラベルy_i∈{-1,1}に対する線形ソフトマージンSVMは次のように書けます。

```text
minimize  1/2 ||w||² + C * sum_i ξ_i
subject to y_i(w·x_i+b) >= 1-ξ_i, ξ_i>=0
```

境界面はw·x+b=0、標準的なスケールでマージン幅は2/||w||です。境界マージン上または内側の点が支持ベクトルとなり決定関数を構成します。Cが大きいと制約違反を強く罰して過学習する可能性があり、小さいCでは違反を許して強く正則化します。

線形、多項式、RBFなど様々なカーネルがあり、RBFのγは影響範囲を制御します。複雑なデータにも対応可能ですが、大規模なカーネル行列の計算費用、パラメータ選択、非線形モデルの解釈性が課題です。

## Pythonでカーネル比較

元の4点だけを分割する例では評価が不安定で学習側が一クラスになる問題も起こり得ます。少し大きな非線形合成データと層化分割を使います。

```python
from sklearn.datasets import make_moons
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score

X, y = make_moons(n_samples=400, noise=.2, random_state=42)
Xtr, Xte, ytr, yte = train_test_split(X, y, stratify=y,
                                      test_size=.25, random_state=42)
for kernel in ["linear","rbf","poly","sigmoid"]:
    pipe = make_pipeline(StandardScaler(), SVC(kernel=kernel))
    search = GridSearchCV(pipe, {
        "svc__C":[.1,1,10],
        "svc__gamma":["scale",.1,1]
    }, cv=5)
    search.fit(Xtr,ytr)
    print(kernel, search.best_params_, accuracy_score(yte, search.predict(Xte)))
```

訓練fold内でパラメータを選択し、選択後にテストAccuracyを計測します。この月形データでは非線形カーネルの優位が期待されますが万能なカーネルは存在しません。SVMはスケールに敏感なのでPipelineで訓練データのみからStandardScalerを学習します。

## 実践時の注意

前処理、カーネル、C、gammaをデータに応じて選び、クラス数と不均衡に適した指標を報告します。大規模データには線形分類器や近似カーネルも検討します。決定スコアをそのまま確率と解釈せず、確率が必要なら別データで校正します。

## 参考資料

- [scikit-learn SVM user guide](https://scikit-learn.org/stable/modules/svm.html)
