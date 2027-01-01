---
layout: single
lang: ja
locale: ja-JP
title: "AIモデル開発の流れ：データ収集・保存・前処理・分析・学習"
excerpt: "AIモデル開発の5工程を、データ版管理、再現可能な検証と配布後確認まで整理します。"
description: "AIモデル開発の5工程を、データ版管理、再現可能な検証と配布後確認まで整理します。"
permalink: /ja/ai/ai-model_dev_sequence/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-04-22
last_modified_at: 2027-01-01 22:36:25 +0900
---

## AIモデル開発は連動する工程

各工程の結果は次工程に影響し、収集データが不十分ならモデル性能にも限界が生じます。最初に課題と評価基準を定義し、収集・保存・前処理・分析・モデル作成へ進みます。

## 1. データ収集

データベース、API、センサー、利用が許されたWeb情報など適切なデータ源を把握します。テキスト、数値、画像、音声の形式を検証します。教師あり学習ならラベル付けルールを定め一貫性を確認します。量だけでなく代表性、境界例、クラスバランス、データの出所が重要です。

## 2. データ保存

容量、セキュリティ、アクセス方式に合う保存先（ローカル、クラウドオブジェクト、SQL/NoSQL等）を選びます。CSVは小規模表、JSONは入れ子構造、Parquetは分析列に便利です。原本と加工データ、バージョン、変換メタデータを区別して保存します。

## 3. 前処理

欠損値、外れ値、重複を調べ、必要なスケーリング、特徴抽出、次元削減を行います。変換の適合前に独立した個体や時系列で分割して情報漏洩を防ぎます。少数の重要なケースを自動的に外れ値として除外してはいけません。

## 4. データ分析

分布やヒストグラムを可視化し、平均、分散、特徴とターゲットの相関を調べます。相関は因果を意味しません。ラベル漏洩、グループの不均衡、運用時の分布変化を把握し、どの変換が基準性能を改善したか記録します。

## 5. モデル作成と評価

課題に合うアルゴリズム（連続値なら線形回帰、分類ならロジスティック回帰、必要に応じニューラルネット）を選択し、学習率やepoch等の設定を検証で選んで学習します。テストデータは最終確認用に保持します。

```python
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report

X,y=make_classification(n_samples=1200,n_features=8,random_state=42)
Xtr,Xte,ytr,yte=train_test_split(X,y,stratify=y,test_size=.2,random_state=42)
model=make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000))
scores=cross_val_score(model,Xtr,ytr,cv=5,scoring="f1")
print("CV F1",scores.mean(),scores.std())
model.fit(Xtr,ytr)
print(classification_report(yte,model.predict(Xte)))
```

Pipelineは各訓練fold内でスケーリングを適合し、交差検証F1の平均と標準偏差を出してから、独立データで学習済みモデルを評価します。実際の製品では遅延、メモリ、費用、グループ別誤りも調べます。

## 配布と監視

モデル、データ、前処理を一緒に版管理して統合・E2Eテストを実施し、実運用性能と分布の変化を監視します。学習実行の成功だけで配布可能とは限りません。観測された不具合から反復改善することも開発工程です。
