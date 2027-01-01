---
layout: single
lang: ja
locale: ja-JP
title: "不均衡データ分類：Accuracyが99%でも異常を検出できない理由"
excerpt: "クラス不均衡、Precision-Recall曲線、Average Precision、重み付き損失と閾値選択を解説します。"
description: "クラス不均衡、Precision-Recall曲線、Average Precision、重み付き損失と閾値選択を解説します。"
permalink: /ja/ai/ml-class-imbalance-precision-recall/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01 22:36:25 +0900
---

## Accuracy 99%が良いモデルとは限らない

正常部品990個、不良部品10個のデータで全て正常と分類すればAccuracyは99%ですが、不良品は一つも検出できません。不均衡分類では全体の正答率だけでなく、どの誤りが生じるかが重要です。

```text
Precision = TP / (TP + FP)
Recall    = TP / (TP + FN)
F1        = 2 × Precision × Recall / (Precision + Recall)
```

偽陽性と偽陰性の業務コストが異なる場合、F1だけで最適なモデルを選べません。

## 1. PR曲線とAverage Precision

閾値を変更すると陽性と判定される範囲が変わり、PrecisionとRecallが変動します。APはRecallの増加分でPrecisionを重み付けして合計する指標であり、台形積分によるPR-AUCと常に同じ値にはなりません。

```python
import numpy as np
from sklearn.metrics import (
    accuracy_score, average_precision_score,
    precision_score, recall_score, confusion_matrix
)

y = np.array([0] * 990 + [1] * 10)
# 全標本が同点：順位情報なし
scores = np.full(len(y), 0.01)
pred = scores >= 0.5

assert np.isclose(accuracy_score(y, pred), 0.99)
assert recall_score(y, pred, zero_division=0) == 0
assert np.isclose(average_precision_score(y, scores), 0.01)
print(confusion_matrix(y, pred))
```

同点スコアの例ではAP=0.01です。ランダム順位の基準APは概ね陽性率に相当します。陽性率が異なるとPrecisionやAPも変わるため同一の評価集団で比較します。

## 2. 重み付き損失とサンプリング

```text
L = -w₁ y log(p) - w₀ (1-y) log(1-p)
```

陽性クラスの重みを大きくすると、その誤りが最適化で重視されます。ただし元の分布に対する確率校正が維持されるとは限りません。Oversamplingやundersamplingも学習分布を変えるので、実運用に近い陽性率で評価し、必要なら別途校正を行います。

## 3. コストに合わせた閾値選択

```python
from sklearn.metrics import confusion_matrix

def threshold_cost(y, scores, threshold, fp_cost, fn_cost):
    pred = scores >= threshold
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    return fp * fp_cost + fn * fn_cost

# 閾値は検証データのみで選択
y_val = np.array([0, 0, 1, 0, 1, 1])
s_val = np.array([.1, .3, .4, .5, .6, .8])
thresholds = np.unique(np.r_[0.0, s_val, 1.0])
best = min(thresholds,
           key=lambda t: threshold_cost(y_val, s_val, t, 1, 5))
print(best)
```

仮想的な例では偽陰性コスト5、偽陽性コスト1を使用します。実際のコストは製品や作業工程から設定してください。コストが線形でpが正しく校正された確率なら、陽性判定の期待コスト(1-p)C_FPと陰性判定のpC_FNを比較し、p ≥ C_FP/(C_FP+C_FN)を得ます。

例の閾値.4では偽陽性が一つで偽陰性は0、.6にすると一つの陽性を見逃してコスト5になります。そのためこの目的関数は低い閾値でのRecallを重視します。

## 4. 検証時の注意

学習、閾値選択、最終テストを分離し、不均衡比率を記録します。Oversamplingは学習splitだけに適用してください。検証側にも複製標本が入ると一般化を過大評価します。比較報告には陽性数、混同行列、AP、PR曲線、業務閾値での誤りを含めます。

品質検査なら、誤警報による再検査の時間と見逃した不良品が顧客に与える損害を区別して見積もることで意思決定に結び付けられます。

## 参考資料
- [scikit-learn: Precision-Recall](https://scikit-learn.org/stable/auto_examples/model_selection/plot_precision_recall.html)
- [scikit-learn: average_precision_score](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html)
- [Davis and Goadrich, The Relationship Between Precision-Recall and ROC Curves (2006)](https://doi.org/10.1145/1143844.1143874)
