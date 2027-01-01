---
layout: single
lang: ja
locale: ja-JP
title: "機械学習の基礎：学習方式・代表モデル・一般化"
excerpt: "学習と推論、教師あり・教師なし・強化学習、代表アルゴリズムと長所・注意点を整理します。"
description: "学習と推論、教師あり・教師なし・強化学習、代表アルゴリズムと長所・注意点を整理します。"
permalink: /ja/ai/machine-learning/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-03-20
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 機械学習の基本

機械学習はすべての予測規則を明示的にプログラムする代わりに、データから関係を学習して未知データを予測する技術です。

## 学習と推論

学習時にアルゴリズムは観測に基づいてパラメータや表現を適合・保持します。推論では学習済みモデルへ新しい入力を渡して予測します。学習データで正しくても未知データでの正確性は保証されないので、一般化を独立に評価します。

## 三つの主要な学習方式

![機械学習の三方式](https://github.com/user-attachments/assets/1ea3f041-b851-4a55-b3a5-6fd01a540950)

元画像出典：ResearchGate。

**教師あり学習：** 入力と正解ラベルの組から学習。迷惑メール・通常メール等の分類、気温や住宅価格のような連続値の回帰に利用します。

![教師あり学習](https://github.com/user-attachments/assets/ff46d475-0bdd-4284-bf56-1c9849de76c0)

元画像出典：edushots。

**教師なし学習：** 正解なしデータから構造を探す。類似した観測のクラスタリング、高次元データを分析・可視化する次元削減などがあります。

![教師なし学習](https://github.com/user-attachments/assets/9ad9d52f-03c2-4861-9783-6af35b41832c)

元画像出典：edushots。

**強化学習：** エージェントが環境との相互作用から期待累積報酬を最大化する行動・方策を学習します。

![環境とエージェントの相互作用](https://github.com/user-attachments/assets/ce9b10ff-4a84-48b0-88ac-f331bb13b734)

元画像出典：ResearchGate。

## 代表的なモデル

| モデル | 用途 |
| --- | --- |
| 線形回帰 | 入力の線形結合で連続出力を近似 |
| ロジスティック回帰 | 二値分類ではロジスティック関数でクラス確率を予測 |
| 決定木 | 階層的な特徴条件で判断 |
| ランダムフォレスト | ランダム化した木のアンサンブル |
| SVM | マージンを最大化しカーネルも使う分類器 |
| K近傍法 | 近傍のラベル付き標本で予測。回帰にも使用可能 |

## 長所と注意点

データに基づく予測、自動化、パターン発見が利点です。一方、代表的データへの依存、過学習、解釈性が課題です。未知データで評価して業務上の誤りコストに合う指標を選びます。例えば希少な不良部品の検出では全体AccuracyだけでなくRecallや偽陽性数を評価します。

## 深層学習との関係

DLはMLの一分野で、多層の学習可能なニューラルネットワーク変換を使います。少量データや構造化特徴では他のML手法も有力です。

![AI・機械学習・深層学習の包含関係](https://github.com/user-attachments/assets/49e29589-a7f9-42a8-99f9-9fb197f9f925)

元画像出典：NVIDIA。

## 次に学ぶ内容

[教師あり学習](/ai/supervised-learning/)、[教師なし学習](/ai/unsupervised-learning/)、[強化学習](/ai/reinforcement-learning/)、[評価手法](/ai/ai-model-performance-evaluation/)で実験へつなげましょう。
