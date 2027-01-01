---
layout: single
lang: ja
locale: ja-JP
title: "Gradient Accumulation：サイズの異なるMicrobatchの損失正規化"
excerpt: "不均等なマイクロバッチで勾配を正しく平均化し、PyTorchでバッチ全体との一致を確認します。"
description: "不均等なマイクロバッチで勾配を正しく平均化し、PyTorchでバッチ全体との一致を確認します。"
permalink: /ja/ai/dl-gradient-accumulation-uneven-microbatches/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 11:32:34 +0900
last_modified_at: 2027-01-01 11:32:34 +0900
---

## メモリ不足でバッチを分割しても同じ学習になるか？

Gradient Accumulationは小さなバッチで勾配を計算・蓄積した後、optimizerを一度更新します。同じパラメータでサンプルごとの損失平均の勾配を計算することが等価性の条件です。

## 1. サイズが異なるバッチの平均

サイズn_iのマイクロバッチの平均損失をL_iとすると、全体の損失はΣ(n_i·L_i)/Σn_iです。2、2、1件のバッチではそれぞれ2/5、2/5、1/5の重みを付けます。3つの平均を等しく平均すると最後のサンプルの重みが過大になります。

## 2. PyTorchで再現する

```python
import torch
import torch.nn.functional as F

torch.manual_seed(7)
model = torch.nn.Linear(3, 2)
x = torch.randn(5, 3)
y = torch.tensor([0, 1, 0, 0, 1])

def grad_full():
    model.zero_grad()
    F.cross_entropy(model(x), y).backward()
    return [p.grad.clone() for p in model.parameters()]

def grad_accum():
    model.zero_grad()
    for xb, yb in zip(x.split(2), y.split(2)):
        loss_sum = F.cross_entropy(model(xb), yb, reduction="sum")
        (loss_sum / len(y)).backward()
    return [p.grad.clone() for p in model.parameters()]

assert all(torch.allclose(a, b, atol=1e-6)
           for a, b in zip(grad_full(), grad_accum()))
```

線形モデルと重みなしのcross entropyを使い、5サンプル全体の勾配と2+2+1の蓄積勾配を比較します。

## 3. 実際の学習での注意点

optimizer.zero_gradは蓄積開始前に一度、optimizer.stepはすべての蓄積後に一度呼び出します。勾配クリッピングも蓄積後に適用します。マスク付き言語モデルの損失では、サンプル数ではなく有効トークン数で正規化する目的かを確認します。

BatchNormの統計量、dropout、乱数演算、浮動小数点の丸めによりすべてのモデルで完全に同じ学習過程が保証されるわけではありません。分散学習ではワーカーごとの有効サンプル数が異なる場合、勾配平均化の規約も考慮します。

## 参考資料

- [PyTorch autograd](https://docs.pytorch.org/docs/stable/autograd.html)
- [PyTorch CrossEntropyLoss](https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html)
