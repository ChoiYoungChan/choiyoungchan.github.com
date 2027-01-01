---
layout: single
lang: ja
locale: ja-JP
title: "確率校正とECE：モデルの90%の確信はどの程度正しいのか？"
excerpt: "分類確率の校正、信頼度曲線、ECE、Brier scoreを定義してNumPyで計算します。"
description: "分類確率の校正、信頼度曲線、ECE、Brier scoreを定義してNumPyで計算します。"
permalink: /ja/ai/ml-probability-calibration-ece-brier/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 正解率と予測確率は異なる情報を持つ

陽性確率90%と予測された標本のうち実際に60%しか陽性でなければ、モデルは過信しています。分類正解率が高くても確率が実際のリスクと一致するとは限りません。品質検査、異常検出、リスク優先順位付けでは校正を別に評価する必要があります。

二値分類の理想的な校正条件はP(Y=1|p̂=p)=pです。有限データでは個々のpの条件付き頻度を正確に推定できないため、確率区間内の平均予測値と実際の陽性頻度を比較します。

## 1. Expected Calibration Error（ECE）

```text
ECE = Σ_m (|B_m| / n) × |mean(p̂ in B_m) - mean(y in B_m)|
```

以下は二値陽性確率の区間誤差を求める実装です。多クラス分類のtop-label confidence ECEとは定義が異なることがあります。

```python
import numpy as np

def calibration_stats(y, p, bins=10):
    y = np.asarray(y, dtype=float)
    p = np.asarray(p, dtype=float)
    if y.ndim != 1 or y.shape != p.shape or y.size == 0:
        raise ValueError("matching nonempty 1D arrays required")
    if not np.isin(y, [0, 1]).all() or not np.isfinite(p).all():
        raise ValueError("binary labels and finite probabilities required")
    if np.any((p < 0) | (p > 1)) or bins <= 0:
        raise ValueError("invalid probabilities or bins")

    index = np.minimum((p * bins).astype(int), bins - 1)
    ece = 0.0
    rows = []
    for b in range(bins):
        mask = index == b
        if not mask.any():
            continue
        mean_p, freq = p[mask].mean(), y[mask].mean()
        count = int(mask.sum())
        ece += count / len(y) * abs(mean_p - freq)
        rows.append((count, mean_p, freq))

    brier = np.mean((p - y) ** 2)
    return ece, brier, rows

y = [1, 0, 1, 0]
p = [0.9, 0.9, 0.2, 0.2]
ece, brier, rows = calibration_stats(y, p)
assert np.isclose(ece, 0.35)
assert np.isclose(brier, 0.375)
```

0.9の区間、0.2の区間は共に陽性率0.5です。絶対誤差0.4と0.3の同じ重みでの平均はECE=0.35となります。Brier scoreは(.01+.81+.64+.04)/4=0.375です。

## 2. Brier scoreと信頼度曲線

Brier scoreは平均二乗確率誤差E[(p̂-y)²]で、小さいほど確率予測が正確です。区間集計のECEと異なり個々の誤差に反応します。信頼度曲線では横軸に区間の平均予測確率、縦軸に観測陽性率を置き、対角線に近いほどその区間で校正が良好です。

標本数が少ない区間は推定が不安定です。ECEと合わせて区間数、境界、標本数、信頼区間、Brier scoreも記録します。ECEが同じでも過信と過小評価のパターンが異なる場合があります。

## 3. 校正手法

- Platt scaling：モデルスコアをロジスティック回帰で確率へ変換。
- Isotonic regression：単調増加なノンパラメトリック変換を学習。少数の校正データでは過学習し得る。
- Temperature scaling：softmaxのlogitsを正のスカラーTで除算。

校正器は学習データの予測値ではなく別の校正データや適切な交差検証予測で学習します。最終評価は独立テストデータで行い、運用時の分布変化で校正が劣化しないか監視します。

## 4. モデル比較

同じテストデータ、陽性率でROC-AUC、Accuracy、ECE、Brierを測定します。校正前後の順位指標と確率指標、業務閾値でのPrecision・Recallを合わせて確認します。医療等の高リスク用途では実験結果だけで導入可否を判断しないでください。

## 参考資料
- [scikit-learn: Probability calibration](https://scikit-learn.org/stable/modules/calibration.html)
- [Guo et al., On Calibration of Modern Neural Networks (2017)](https://proceedings.mlr.press/v70/guo17a.html)
