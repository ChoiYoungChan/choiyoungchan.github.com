---
layout: single
lang: ja
locale: ja-JP
title: "AI用語集：機械学習・ニューラルネットワーク・NLP・評価"
excerpt: "モデル学習、データ分割、評価、埋め込み、言語モデルまでの主要AI用語を整理します。"
description: "モデル学習、データ分割、評価、埋め込み、言語モデルまでの主要AI用語を整理します。"
permalink: /ja/ai/ai-term-organization/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-04-20
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 用語集の使い方

AI、機械学習、深層学習は互いに関連する概念で、機械学習はAIの一分野、深層学習は機械学習の一分野です。学習と評価、モデルの予測と実運用での有用性を区別します。

## AI・機械学習の基礎

| 用語 | 意味 |
| --- | --- |
| AI (Artificial Intelligence) | 知覚、言語、推論、意思決定などの課題を行うシステム。 |
| Machine learning (ML) | すべての規則を列挙せずデータからモデルや行動を学習する手法。 |
| Deep learning (DL) | 多層のニューラルネットワーク変換を用いる機械学習。 |
| Model | 観測から予測、表現、行動を得る学習済みまたは定義済みの関数。 |
| Classification | カテゴリーを予測する課題。 |
| Regression | 連続数値を予測する課題。 |
| Clustering | 特徴の類似性などを用いて観測をグループ化する課題。 |
| Reinforcement learning | 環境との相互作用で期待収益を最大化する方策を学ぶ手法。 |
| Supervised learning | 入力と正解の組から学習すること。 |
| Unsupervised learning | 正解ラベルなしで構造を見つけること。 |
| Unsupervised pretraining | 下流課題への適応前にタスクラベルなしで表現を事前学習すること。 |
| Data mining | データ集合から有益なパターンや知識を抽出すること。 |
| Random forest | ランダム化した複数決定木のアンサンブルによる分類・回帰。 |

## モデル最適化

| 用語 | 意味 |
| --- | --- |
| Neural network | 非線形活性化などを含むパラメータ付き変換の合成。 |
| Weights | 変換を制御する学習可能な係数。 |
| Bias | 活性化前の出力をずらす加算パラメータ。統計的バイアスとは異なる。 |
| Error | 予測と正解の差。定義は課題に依存する。 |
| Gradient descent | 目的関数の勾配と逆方向にパラメータを更新して最小値を探索する。 |
| Learning rate | 最適化更新の幅を制御するスカラー。 |
| Backpropagation | 連鎖律で演算を逆方向に辿り勾配を求める方法。重み更新はoptimizerが行う。 |
| Batch | 一緒に処理する標本のグループ。 |
| Mini-batch | 勾配の推定に用いる訓練標本の部分集合。 |
| Epoch | 訓練データ全体を一巡する単位。 |
| Hyperparameter | 通常の重み最適化とは別に設定する値（例：学習率）。 |
| Regularization | モデルの過剰な複雑性を抑え一般化を助ける制約・罰則。 |
| Dropout | 学習時に活性値をランダムにマスクし、通常は推論時に無効化する手法。 |

## 評価とデータ

| 用語 | 意味 |
| --- | --- |
| Training data | モデルパラメータの適合に使うデータ。 |
| Validation data | モデル選択や設定決定に使う最終テストと別のデータ。 |
| Test data | 最終的な一般化評価のために保持したデータ。 |
| Sampling | 母集団やデータ集合から標本を選ぶこと。 |
| Model evaluation | 定義した手順・指標で性能を測ること。 |
| Accuracy | 正しく分類された標本の割合。 |
| Cross-validation | 訓練・検証の分割を反復して一般化を推定し設定を選択する方法。 |
| Generalization | 適合に用いた標本以外での予測性能。 |
| Overfitting | 訓練固有のパターンやノイズに過度に適応し、一般化が低下する現象。 |
| Underfitting | モデルの適合が不十分で訓練・検証誤差が高くなること。 |

## アーキテクチャと言語

| 用語 | 意味 |
| --- | --- |
| CNN (Convolutional Neural Network) | 共有畳み込みカーネルを用いる空間データ等のニューラルネットワーク。 |
| RNN (Recurrent Neural Network) | 系列に沿って再帰状態を更新するニューラルネットワーク。 |
| GAN (Generative Adversarial Network) | 生成器と識別器を敵対的目的で学習してデータ分布を表現するモデル。 |
| NLP (Natural Language Processing) | 人間の言語の計算機による分析・理解・生成。 |
| Tokenization | テキストをモデルの処理単位に分割すること。 |
| Token | 単語、部分語、句読点、byte関連単位などの処理単位。 |
| Normalization | 文字を一貫した形式へ変換する処理。MLでは特徴スケール変換も指す。 |

## テキスト表現と自然言語処理

| 用語 | 意味 |
| --- | --- |
| Corpus | 言語分析や学習に用いるテキスト集合。 |
| Vocabulary | tokenizerや表現モデルが扱うトークン集合。 |
| Embedding | 離散的または複雑な入力を表現する数値ベクトル。 |
| Word embedding | 学習した関係を表現する単語のベクトル。 |
| One-hot encoding | 一つのクラス位置だけ1、他を0とするベクトル。 |
| Bag of words (BoW) | 単語順を無視した頻度・出現表現。 |
| TF-IDF | 単語頻度に逆文書頻度を掛け、一般的な語の重みを下げる表現。 |
| Word2Vec | CBOWやSkip-gramなど周辺文脈から単語ベクトルを学ぶ手法。 |
| GloVe | 全体の単語共起統計からベクトルを学ぶ手法。 |
| Seq2Seq | 翻訳等で入力系列を出力系列へ写像するモデル。 |
| Attention | QueryとKeyの適合度に基づきValueの重み付き和を計算する機構。 |
| Transformer | Attentionと順伝播変換中心の構造。学習時はマスクに従い位置の並列処理ができる。 |
| BERT | 理解課題などに使われる双方向事前学習Transformer encoder。 |
| GPT | 自己回帰的トークン生成を用いるGenerative Pre-trained Transformer。 |
| Sentiment analysis | 文中の感情や極性を推定する課題。 |
| Topic modeling | 文書集合から潜在トピックを見つける手法。 |
| Named entity recognition (NER) | 人物・場所・組織などの文字列範囲を認識し種別を分類する課題。 |
| Part-of-speech tagging | トークンへ品詞を付与する課題。 |
| Dependency parsing | 単語間の統語的依存関係を分析する課題。 |
| Language model | 言語単位または系列の確率をモデル化し予測・生成に使うもの。 |

## 実際のワークフローと用語の関係

データ分割後に訓練データのみで前処理を適合させ、mini-batchと逆伝播で重みを最適化し、検証と交差検証でハイパーパラメータを選び、未使用テストで最終評価します。テキスト処理ではtokenizeし、埋め込みなどの表現を言語モデルで処理して予測を復号します。用語の意味や評価方法は課題によって異なるため、モデル・データの定義を確認してからAccuracy等を比較します。
