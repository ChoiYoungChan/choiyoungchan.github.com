---
layout: single
lang: ja
locale: ja-JP
title: "AdamWのDecoupled Weight DecayとL2正則化の違い"
excerpt: "SGDのL2等価性、Adamの適応スケーリング、AdamWの分離された重み減衰を比較します。"
description: "SGDのL2等価性、Adamの適応スケーリング、AdamWの分離された重み減衰を比較します。"
permalink: /ja/ai/dl-adamw-decoupled-weight-decay/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01 22:36:25 +0900
---

## AdamとAdamWが別の最適化手法である理由

過学習を抑えるため重みの大きさを制御するL2正則化とweight decayがあります。定義を合わせた基本SGDでは同じ更新になりますが、適応型optimizerでは異なります。

## 1. SGDでの等価性

目的関数J(w)=L(w)+(λ/2)‖w‖²なら勾配は∇L(w)+λwです。

```text
w_(t+1) = w_t - η(∇L(w_t)+λw_t)
        = (1-ηλ)w_t - η∇L(w_t)
```

学習率η、減衰係数λが同じ定義なら、基本SGDのL2 penaltyと乗法的weight decayは同じ式になります。

## 2. Adamでは異なる理由

Adamは勾配の一次・二次モーメント推定を使います。

```text
g_t = ∇L(w_t)
m_t = β1 m_(t-1) + (1-β1)g_t
v_t = β2 v_(t-1) + (1-β2)g_t²
update = m̂_t / (√v̂_t + ε)
```

L2 penaltyを勾配に加えるとλw_tも二つのモーメントへ含まれます。パラメータごとに適応スケールの分母が異なるため、重みが同じ比率で減少するとは限りません。AdamWは勾配ステップと重み減衰を分離します。

```text
w_(t+1) = (1-ηλ)w_t - η·update(g_t)
```

こうすると正則化項は適応モーメントへ直接混ざりません。どのデータでも検証性能が優れることを保証するものではありません。

## 3. PyTorchの比較実験

```python
import torch
from torch import nn

torch.manual_seed(7)
x = torch.randn(64, 10)
y = 0.4 * x[:, :1] + 0.1 * torch.randn(64, 1)
initial = nn.Linear(10, 1).state_dict()

for method in ["L2", "AdamW"]:
    model = nn.Linear(10, 1)
    model.load_state_dict(initial)

    if method == "L2":
        opt = torch.optim.Adam(model.parameters(), lr=1e-2)
    else:
        opt = torch.optim.AdamW(model.parameters(), lr=1e-2,
                               weight_decay=0.1)

    for _ in range(100):
        opt.zero_grad(set_to_none=True)
        loss = nn.functional.mse_loss(model(x), y)
        if method == "L2":
            # 公平な比較のため、この例ではbiasも含める。
            loss = loss + 0.05 * sum(p.square().sum()
                                     for p in model.parameters())
        loss.backward()
        opt.step()

    print(method, model.weight.detach().norm().item())
```

明示的なL2係数0.05はλ/2でλ=0.1に相当します。同じ初期重みとデータを使い更新の差を観察します。実際の比較では検証データと複数seedを用い、予測誤差と重みノルムを記録します。ノルムが小さいことだけで一般化を判断できません。

## 4. 学習設定の注意点

biasや正規化パラメータを別のparameter groupにして減衰しないモデルもあります。しかし全モデルの共通規則ではないためデータとモデルごとに検証します。

毎回の減衰量はηλなので学習率スケジュールと総ステップ数によって、同じweight_decayでも累積減衰が変わります。Gradient clippingでも、目的関数に含まれるL2項と分離したdecayでは作用が異なることがあります。optimizer内部の実際の処理順を確認してください。

## 参考資料
- [Loshchilov and Hutter, Decoupled Weight Decay Regularization (ICLR 2019)](https://arxiv.org/abs/1711.05101)
- [Kingma and Ba, Adam: A Method for Stochastic Optimization](https://arxiv.org/abs/1412.6980)
- [PyTorch AdamW](https://docs.pytorch.org/docs/stable/generated/torch.optim.AdamW.html)
