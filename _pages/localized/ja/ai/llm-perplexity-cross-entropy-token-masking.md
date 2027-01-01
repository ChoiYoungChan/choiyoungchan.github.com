---
layout: single
lang: ja
locale: ja-JP
title: "言語モデルのPerplexityを正しく計算する：交差エントロピーとトークンマスキング"
excerpt: "負の対数尤度、label shift、padding除外、集計方法をPyTorchコードで解説します。"
description: "負の対数尤度、label shift、padding除外、集計方法をPyTorchコードで解説します。"
permalink: /ja/ai/llm-perplexity-cross-entropy-token-masking/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 01:33:38 +0900
last_modified_at: 2027-01-01 22:36:25 +0900
---

## Perplexityが低ければ言語モデルは必ず優れているのか？

Perplexity（PPL）は評価テキストを言語モデルがどれほど高い確率で予測するかを表します。自己回帰言語モデルの中心的な指標ですが、指示遵守、事実の正確性、ツール呼び出しなどを一つの数値で測れるわけではありません。

## 1. 負の対数尤度とPPL

評価対象がTトークンなら次のようになります。

```text
NLL_mean = -(1/T) Σ_t log pθ(x_t | x_<t)
PPL = exp(NLL_mean)
```

自然対数を使うPPLは逆確率の幾何平均に相当します。10候補から一様に予測するモデルでは正解確率が0.1、NLL=ln(10)、PPL=10です。全トークンに確率1を割り当てられればPPLは1です。逆に、予想外のトークンに極めて低い確率を割り当てるとNLLが大きくなります。

## 2. PyTorchによる計算

```python
import math
import torch
import torch.nn.functional as F

def perplexity(logits, labels):
    # logits: B x T x V
    # labels: B x T, ignore_index=-100
    prediction = logits[:, :-1, :]
    target = labels[:, 1:]
    n = int((target != -100).sum())
    if n == 0:
        raise ValueError("no evaluated tokens")

    total = F.cross_entropy(
        prediction.reshape(-1, prediction.shape[-1]),
        target.reshape(-1),
        ignore_index=-100,
        reduction="sum",
    )
    return math.exp(total.item() / n)

# 균일한 vocabulary 10개의 가상 logits
logits = torch.zeros(1, 4, 10)
labels = torch.tensor([[1, 3, 5, -100]])
assert math.isclose(perplexity(logits, labels), 10, rel_tol=1e-6)
```

位置tで次のトークンt+1を予測するよう、コードはlabelを明示的にshiftしています。ライブラリ内部でshiftする場合は二重適用しないでください。paddingラベルを-100にしても、モデルに適切なattention maskを入力する必要があります。予測前の文脈が有効な位置だけを評価することも確認します。

## 3. 複数バッチの集計

バッチごとに有効トークン数が異なり、指数関数も非線形なのでPPLの単純平均は不適切です。全バッチのNLL合計と有効トークン数を蓄積し、最後に除算とexpを行います。

例として、平均NLL=1の2トークンと平均NLL=2の8トークンを集計すると平均NLL=1.8、PPLは約6.05です。バッチPPLの算術平均である約5.05とは異なります。

長文を非重複の断片に分割すると、境界で文脈が切れて予測が難しくなります。重複を含むスライディングウィンドウ評価では既に採点したトークンをマスクして二重計上を防ぎます。評価時のcontextサイズ、stride、マスク条件を記録しましょう。

## 4. Tokenizerと比較上の注意

Tokenizerが異なると同じ文書でもトークン数と単位が変化します。異なるtokenizerを使うモデルをPPLだけで公平に比較するのは難しいことがあります。同じトークン化、データ、マスキング条件を使うか、byte単位の正規化など別指標も検討します。

実運用のLLMでは指示遵守、正解に基づくテスト、実際の作業成功率、誤りの種類も評価してください。

## 参考資料
- [Hugging Face Transformers: Perplexity of fixed-length models](https://huggingface.co/docs/transformers/perplexity)
- [PyTorch CrossEntropyLoss](https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html)
