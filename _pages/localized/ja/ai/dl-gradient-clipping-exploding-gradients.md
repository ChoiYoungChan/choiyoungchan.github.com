---
layout: single
lang: ja
locale: ja-JP
title: "勾配爆発とGradient Clipping：逆伝播のノルムを制御する原理"
excerpt: "連鎖律とヤコビアンの作用素ノルムから勾配爆発を分析し、PyTorchでglobal norm clippingを実践します。"
description: "連鎖律とヤコビアンの作用素ノルムから勾配爆発を分析し、PyTorchでglobal norm clippingを実践します。"
permalink: /ja/ai/dl-gradient-clipping-exploding-gradients/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 損失が突然急増したりNaNになる理由

深いモデルや長い系列を学習すると、損失が順調に下がった後に一つのバッチで急増することがあります。不正データや数値不安定性に加え、巨大な勾配による過度なパラメータ更新が原因になることがあります。Gradient clippingは勾配の大きさを制限しますが、構造や入力の不具合を自動で解決しません。

## 1. 逆伝播の勾配の大きさ

h_t=F_t(h_(t-1))、ヤコビアンJ_t=∂F_t/∂h_(t-1)とします。最初の活性値に対する勾配は

```text
∇h0 L = J1ᵀ J2ᵀ ... JTᵀ ∇hT L

||∇h0 L||₂ ≤ (∏t ||Jt||₂) · ||∇hT L||₂
```

行列ノルムはスペクトルノルムです。積が大きくなり得る場合に一部方向の勾配が急増し、ノルムが1を下回る積では勾配消失が起きる可能性があります。この不等式は上限であって保証ではなく、特異ベクトルの向きや非線形活性化が実際の値へ影響します。

## 2. Global norm clipping

全パラメータ勾配をベクトルgに連結して閾値c>0を設定します。

```text
g' = g · min(1, c / ||g||₂)  (||g||₂ > 0)
g' = 0                       (g = 0)
```

||g||がcを超える時だけ同じ比率で縮小し、方向を維持しつつL2ノルムをc以下にします。基本SGDでは更新ノルムがηc以下ですが、モーメンタムやAdamの適応スケールでは最終パラメータ変化を同じ上限で制限できるとは限りません。

## 3. PyTorchの学習例

```python
import torch
from torch import nn

torch.manual_seed(42)
model = nn.Sequential(nn.Linear(8, 64), nn.Tanh(), nn.Linear(64, 1))
opt = torch.optim.AdamW(model.parameters(), lr=1e-3)

for step in range(20):
    x = torch.randn(32, 8)
    target = 3 * x[:, :1] + 0.1 * torch.randn(32, 1)
    opt.zero_grad(set_to_none=True)
    loss = nn.functional.mse_loss(model(x), target)
    loss.backward()

    before = nn.utils.clip_grad_norm_(
        model.parameters(), max_norm=1.0, error_if_nonfinite=True
    )
    opt.step()
    print(step, float(loss.detach()), float(before))
```

戻り値beforeはclipping前の総勾配ノルムです。記録することで閾値の適切さを判断できます。AMPとGradScalerでは勾配をunscaleしてからclipします。勾配蓄積なら通常は蓄積後、optimizer step直前に一度実行します。

## 4. 比較実験の設計

| 実験 | 変更点 |
| --- | --- |
| A | clippingなし |
| B | max_norm=1.0 |
| C | max_norm=5.0 |

初期重み、バッチ順、optimizer、学習率を固定します。学習・検証損失、勾配ノルムの分布、clipping頻度、非有限値発生回数を比較します。全ステップでclippingが発生するなら閾値、データスケール、学習率の再検討が必要です。NaNの場合には入力、正規化、log/exp演算、精度設定も調べます。

Clippingは勾配消失を解決せず一般化誤差の改善を保証しません。診断を行わず一つの閾値で全ての問題を覆い隠してはいけません。

## 参考資料
- [Pascanu et al., On the difficulty of training Recurrent Neural Networks (ICML 2013)](https://proceedings.mlr.press/v28/pascanu13.html)
- [PyTorch: clip_grad_norm_](https://docs.pytorch.org/docs/stable/generated/torch.nn.utils.clip_grad_norm_.html)
- [PyTorch: Automatic Mixed Precision examples](https://docs.pytorch.org/docs/stable/notes/amp_examples.html)
