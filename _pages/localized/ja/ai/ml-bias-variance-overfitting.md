---
layout: single
lang: ja
locale: ja-JP
title: "過学習とBias-Variance分解：回帰モデルの一般化誤差"
excerpt: "二乗誤差のバイアス・分散・不可約誤差を導出し、多項式回帰とRidge正則化を反復実験します。"
description: "二乗誤差のバイアス・分散・不可約誤差を導出し、多項式回帰とRidge正則化を反復実験します。"
permalink: /ja/ai/ml-bias-variance-overfitting/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 学習誤差がほぼ0でもテスト性能が低い理由

表現力の高いモデルは、学習データの信号だけでなく偶然のノイズまで学習する可能性があります。例えば20標本に高次多項式を適合させると学習RMSEが小さくても新しい標本で誤差が増えることがあります。過学習を定量的に理解するには、学習アルゴリズムが出力するモデル自体を学習データに依存する確率変数として扱います。

## 1. 期待二乗誤差の分解

観測値y=f(x)+ε、E[ε|x]=0、Var(ε|x)=σ²と仮定します。独立した学習データDから得る予測器をf̂_D(x)、その期待値をm(x)=E_D[f̂_D(x)]とすると、新しい入力xの期待二乗誤差は次の通りです。

```text
E_D,ε[(y - f̂_D(x))²]
 = E[(f(x) - m(x) + m(x) - f̂_D(x) + ε)²]
 = (f(x) - m(x))²
   + E_D[(f̂_D(x) - m(x))²]
   + σ²
 = bias² + variance + irreducible noise
```

mの定義からE_D[m-f̂_D]=0、新しいεはDと独立で平均0なので交差項が消えます。この形は異なる損失関数や学習データと独立でない評価にそのまま適用できません。

## 2. 反復標本による推定

実験では真の回帰関数fが既知なので、バイアスと分散を近似できます。[-1,1]から学習入力を生成し、固定グリッドで各モデルの予測を比較します。

```python
import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.linear_model import Ridge

rng = np.random.default_rng(42)
grid = np.linspace(-1, 1, 200).reshape(-1, 1)
truth = np.sin(3 * grid[:, 0])
sigma = 0.15

# 全モデルで同じ学習標本集合を使用
datasets = []
for _ in range(100):
    x = rng.uniform(-1, 1, size=(20, 1))
    y = np.sin(3 * x[:, 0]) + rng.normal(0, sigma, size=20)
    datasets.append((x, y))

for degree, alpha in [(2, 1e-3), (12, 1e-8), (12, 1.0)]:
    predictions = []
    train_mse = []
    for x, y in datasets:
        model = make_pipeline(
            PolynomialFeatures(degree, include_bias=False),
            StandardScaler(),
            Ridge(alpha=alpha)
        )
        model.fit(x, y)
        predictions.append(model.predict(grid))
        train_mse.append(np.mean((model.predict(x) - y)**2))

    p = np.asarray(predictions)
    bias2 = np.mean((p.mean(axis=0) - truth)**2)
    variance = np.mean(p.var(axis=0))
    expected_mse = bias2 + variance + sigma**2
    print(degree, alpha, np.mean(train_mse), bias2, variance, expected_mse)
```

数値は実装環境で異なります。2次モデルの近似バイアス、弱く正則化した高次多項式の標本依存性、Ridgeによるその緩和を観察します。モデル複雑度の増加が必ず分散だけを増やすという法則ではありません。

## 3. Ridgeが扱う問題

Ridgeは残差平方和にλ‖w‖²の罰則を追加します。Xの特異値が小さい方向ではノイズに敏感なことがあり、大きな係数を抑えると不安定性を低減できます。ただしバイアスが増える場合もあるためλは検証データで選択します。Pipelineで特徴変換とスケーリングを各学習集合内で適合させると前処理の情報漏洩を防げます。

## 4. 実データでの検証

真のf(x)は未知であるため、上のようにbias²を直接測ることはできません。独立テスト、反復交差検証、信頼区間で一般化性能を推定します。時系列をランダムに混ぜたり同一患者の記録を訓練とテストの両方に入れると性能が過大評価されます。

- グループデータ：GroupKFold等でグループ単位に分割。
- 時系列：過去で学習し未来で評価。
- ハイパーパラメータ選択：nested CVまたは独立した最終テスト。
- 少数標本：平均だけでなく分割間のばらつきも記録。

複数モデルの予測、真の曲線、平均予測を一緒に描画すると高分散を視覚的に確認できます。

## 参考資料
- [scikit-learn: Bias-variance decomposition 예제](https://scikit-learn.org/stable/auto_examples/ensemble/plot_bias_variance.html)
- [scikit-learn: Ridge 회귀](https://scikit-learn.org/stable/modules/linear_model.html#ridge-regression-and-classification)
- [scikit-learn: 데이터 누출 등 common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html)
