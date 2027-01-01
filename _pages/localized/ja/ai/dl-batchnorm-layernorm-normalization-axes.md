---
layout: single
lang: ja
locale: ja-JP
title: "BatchNormとLayerNormの違い：正規化軸・学習時と推論時の動作"
excerpt: "Batch NormalizationとLayer Normalizationの統計軸、train/evalの違いをPyTorchで検証します。"
description: "Batch NormalizationとLayer Normalizationの統計軸、train/evalの違いをPyTorchで検証します。"
permalink: /ja/ai/dl-batchnorm-layernorm-normalization-axes/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 00:18:52 +0900
last_modified_at: 2027-01-01 22:36:25 +0900
---

## どの軸を基準に正規化するのか？

ニューラルネットワークの中間活性値を正規化すると、最適化がしやすくなる場合があります。Batch NormalizationとLayer Normalizationはいずれも平均・分散を利用しますが、統計値を求める軸と学習・推論の挙動が異なります。

入力行列Xの形状を(N,D)、Nをバッチサイズ、Dを特徴数とします。

```text
BatchNorm: μ_d = (1/N) Σ_n X_nd
           σ²_d = (1/N) Σ_n (X_nd - μ_d)²

LayerNorm: μ_n = (1/D) Σ_d X_nd
           σ²_n = (1/D) Σ_d (X_nd - μ_n)²

normalize: y = γ · (x - μ) / √(σ² + ε) + β
```

BatchNormは特徴ごとにバッチ全体の統計を計算し、LayerNormは各サンプル内の指定された末尾次元を正規化します。CNNのBatchNorm2dはチャネル単位でN,H,W軸を集計します。バッチサイズが変わるモデルではこの差が重要です。

## 1. PyTorchによる実験

```python
import torch
from torch import nn

x = torch.tensor([[1., 2., 3.],
                  [10., 20., 30.],
                  [3., 6., 9.]])

bn = nn.BatchNorm1d(3, affine=False)
ln = nn.LayerNorm(3, elementwise_affine=False)
bn.train()

y_bn = bn(x)
y_ln = ln(x)

assert torch.allclose(y_bn.mean(dim=0), torch.zeros(3), atol=1e-6)
assert torch.allclose(y_ln.mean(dim=1), torch.zeros(3), atol=1e-6)
print(y_bn)
print(y_ln)
```

affineを無効にすると学習可能なγ、βによる変換前の正規化結果を観察できます。εの影響で分散は厳密には1よりわずかに小さい場合があります。全値が同一であれば正規化出力は0になり、ゼロ除算も回避されます。

## 2. バッチ構成の影響

```python
x2 = x.clone()
x2[1] += 1000

assert not torch.allclose(bn(x)[0], bn(x2)[0])
assert torch.allclose(ln(x)[0], ln(x2)[0])
```

学習時のBatchNormでは同じサンプルでも同時に入力する他のサンプルによって出力が変化します。一方、このLayerNormでは各サンプル内で独立して統計を求めます。通常のBatchNormは学習中に移動統計を更新し、eval時には保存された統計を使います。track_running_stats=Falseなどでは挙動が変わります。LayerNormは一般にtrain/evalで同じ軸の統計を求めます。

| 手法 | 統計を集計する軸 | 特徴 |
| --- | --- | --- |
| BatchNorm1d (N,D) | 特徴ごとのN | 学習時に他のサンプルの影響を受ける |
| BatchNorm2d (N,C,H,W) | チャネルごとのN,H,W | 空間位置でも統計を共有 |
| LayerNorm (N,D) | サンプルごとのD | 他のサンプルと独立 |

## 3. TransformerでLayerNormが使いやすい理由

LLMの隠れ状態が(batch, sequence, hidden)なら、nn.LayerNorm(hidden)はトークンごとの特徴次元を正規化し、他のトークンやサンプルの統計を直接混ぜません。バッチサイズ1や可変長系列でも使いやすい特性です。

RMSNormは平均を引かずに二乗平均平方根でスケーリングしますが、事前学習済みモデルのLayerNormを置き換えても同等の機能が保証されるわけではありません。残差接続と正規化の順序も重要です。

## 4. 評価設計

バッチサイズ2、16、128で学習損失の分布および検証損失を比較します。BatchNormでは端数バッチと分散学習の統計収集方式に注意し、推論時のmodel.eval()呼び出しも確認します。例えば学習時のBatchNorm1dで各チャネルに一つしか値がない(1,D)入力は扱えませんが、LayerNormはそのサンプルのD特徴を正規化できます。

正規化レイヤーを変更する際は初期化、学習率、残差接続の位置を固定し、一度に一つの設定だけを変えます。検証精度に加えて処理速度やメモリも記録すると、最適化効果を別のコストと切り分けられます。

## 参考資料
- [Ioffe and Szegedy, Batch Normalization (2015)](https://proceedings.mlr.press/v37/ioffe15.html)
- [Ba et al., Layer Normalization (2016)](https://arxiv.org/abs/1607.06450)
- [PyTorch BatchNorm1d](https://docs.pytorch.org/docs/stable/generated/torch.nn.BatchNorm1d.html)
- [PyTorch LayerNorm](https://docs.pytorch.org/docs/stable/generated/torch.nn.LayerNorm.html)
