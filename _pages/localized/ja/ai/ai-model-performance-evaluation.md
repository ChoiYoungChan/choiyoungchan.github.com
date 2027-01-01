---
layout: single
lang: ja
locale: ja-JP
title: "AIモデルの性能評価：指標・データ分割・検証手順"
excerpt: "混同行列、Precision・Recall・ROC・MSE・交差エントロピーと実践評価の手順を解説します。"
description: "混同行列、Precision・Recall・ROC・MSE・交差エントロピーと実践評価の手順を解説します。"
permalink: /ja/ai/ai-model-performance-evaluation/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-03-25
last_modified_at: 2027-01-01 22:36:25 +0900
---

## AIモデル性能評価とは？

定義されたテスト手順で、予測・分類・生成がどれほど正確かつ効率的かを測ります。モデル比較、誤りの識別、データ・構造・ハイパーパラメータの改善につなげます。

## 代表的な評価指標

| 指標 | 定義 |
| --- | --- |
| Accuracy | (TP+TN)/(TP+TN+FP+FN) |
| Precision | TP/(TP+FP) |
| Recall / TPR | TP/(TP+FN) |
| F1 | PrecisionとRecallの調和平均 |
| ROC曲線 | 閾値を変えたTPRとFPR=FP/(FP+TN)の関係 |
| 混同行列 | 実クラスと予測クラスの組の件数 |
| MSE | 予測誤差の二乗平均 |
| 交差エントロピー | 観測正解ラベルの負の対数確率の平均 |

損失関数は最適化の対象、評価指標は課題性能の集約であり必ず一致するわけではありません。希少陽性ではAccuracyだけよりPrecision-Recall曲線やAverage Precisionが有益です。生成システムではトークン損失だけでなく、課題固有の正解率、根拠一致、作業完了を評価します。

## 実践例

```python
import numpy as np
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, roc_auc_score, average_precision_score, log_loss
)
y=np.array([1,0,1,0,0,1])
p=np.array([.8,.7,.6,.4,.1,.2])
pred=(p>=.5).astype(int)
print(confusion_matrix(y,pred,labels=[0,1]))
print("accuracy",accuracy_score(y,pred))
print("precision",precision_score(y,pred))
print("recall",recall_score(y,pred))
print("F1",f1_score(y,pred))
print("ROC AUC",roc_auc_score(y,p))
print("AP",average_precision_score(y,p))
print("log loss",log_loss(y,p))
```

混同行列は[[2,1],[1,2]]、Accuracy・Precision・Recall・F1は2/3となります。ROC AUCは単一閾値ではなく順位、log lossは確率予測を評価します。最終テスト結果を見て閾値を選ばないでください。

## 評価の流れ

1. 訓練・検証・テストへ分割。関連データが漏洩する場合は時系列・グループ単位で分割し、必要なら層化。
2. 課題に合う損失とoptimizerを選び、訓練データのみで学習。
3. 検証でハイパーパラメータ・構造を選択し過学習と過小適合を監視。
4. 設定を固定後、独立テストで最終評価。

## 実践チェックリスト

データ分布とクラス不均衡を調べます。再標本化は訓練fold内で実施し、テストの陽性率は現実に合わせます。評価指標と標本数、信頼区間またはseed間のばらつきを記録します。意味のある業務閾値で重要グループ別の誤りを分析し、使用予定ハードウェアで遅延や費用も比較します。

高い集計値だけでなく、どこで失敗しなぜ失敗するかを報告します。配布前にモデルを使うシステムの実動作も確認します。

## 関連記事

- [不均衡分類](/ai/ml-class-imbalance-precision-recall/)
- [確率校正](/ai/ml-probability-calibration-ece-brier/)
- [Golden Datasetによる評価](/ai/llm-extraction-golden-dataset-evaluation/)
