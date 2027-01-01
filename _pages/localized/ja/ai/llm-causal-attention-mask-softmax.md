---
layout: single
lang: ja
locale: ja-JP
title: "TransformerのCausal Attention Mask：未来トークンの漏洩防止と安定したSoftmax"
excerpt: "Scaled dot-product attentionと因果マスクを数式・PyTorch実装で確認し、学習と推論の違いを解説します。"
description: "Scaled dot-product attentionと因果マスクを数式・PyTorch実装で確認し、学習と推論の違いを解説します。"
permalink: /ja/ai/llm-causal-attention-mask-softmax/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 学習中に未来トークンを読んではいけない

自己回帰言語モデルは過去トークンから次のトークンを予測します。学習系列を一括入力しても、位置tの表現はtより後の観測トークンを参照できてはいけません。未来情報の漏洩は評価性能を過大に見せます。

```text
p(x₁,…,x_T) = ∏t p(x_t | x₁,…,x_{t-1})
```

実装ではlabelをずらし位置tの出力からx_(t+1)を予測します。Causal maskは位置tで自身と過去の位置だけを参照可能にします。

## 1. マスク付きattentionの数式

1 headではQ、KがT×d_k、VがT×d_vの行列です。

```text
S = Q Kᵀ / √d_k
M_ij = 0      (j ≤ i)
M_ij = -∞     (j > i)
A = softmax(S + M)   # 行ごと
Y = A V
```

未来位置のlogitを負の無限大にするとsoftmaxの重みは0です。√d_kで除算することで高次元の内積が大きくなりすぎる問題を緩和します。

## 2. PyTorchの参照実装を検証する

```python
import math
import torch

def causal_attention(q, k, v):
    t, d = q.shape
    assert k.shape == q.shape and v.shape[0] == t
    scores = q @ k.T / math.sqrt(d)
    future = torch.ones(t, t, dtype=torch.bool, device=q.device).triu(1)
    scores = scores.masked_fill(future, float("-inf"))
    weights = scores.softmax(dim=-1)
    return weights @ v, weights

torch.manual_seed(7)
q, k, v = (torch.randn(5, 8) for _ in range(3))
y, w = causal_attention(q, k, v)

assert torch.allclose(w.triu(1), torch.zeros_like(w))
assert torch.allclose(w.sum(dim=-1), torch.ones(5))

# 未来位置のkey/valueを変更しても過去出力は変わらない
k2, v2 = k.clone(), v.clone()
k2[3:] += 100
v2[3:] -= 100
y2, _ = causal_attention(q, k2, v2)
assert torch.allclose(y[:3], y2[:3], atol=1e-6)
```

このテストはattention関数一つの契約を確認しています。モデル全体でも未来トークンを変更し、過去位置のlogitsが変わらないことを検証してください。dropoutがあるなら評価モードで比較します。期待される重み行列は下三角形で、各行の和は1となります。

## 3. 数値安定性と全要素をマスクした行

単純なexpによるsoftmaxではoverflowの危険があります。行の最大値を引いてから指数計算するか、フレームワークの安定化softmaxを使います。Padding maskとcausal maskを組み合わせると全要素が隠れた行が発生することがあります。通常の数学的定義ではsoftmax(-∞,…,-∞)は定義できません。ゼロを返すかエラーとするかなど実装の契約を確認してください。boolマスクのTrueが許可か遮断かはAPIによって異なります。

## 4. 学習と推論の計算量

学習では全位置のQKᵀを並列計算できます。通常のattention行列の空間計算量はO(T²)、headごとの演算量は概ねO(T²d)です。自己回帰推論は1トークンずつ生成するため、過去のK,VをKV cacheに保存して再計算を避けます。キャッシュ容量は文脈長、レイヤー数、head数、head次元に応じて増加します。

PyTorch scaled_dot_product_attentionは入力と環境に応じて最適化カーネルを使うことがあります。参照実装と出力を比較し、マスクの意味を検証してください。最速でも未来トークンが漏洩する実装は不正です。

## 参考資料
- [Vaswani et al., Attention Is All You Need (2017)](https://arxiv.org/abs/1706.03762)
- [PyTorch scaled_dot_product_attention](https://docs.pytorch.org/docs/stable/generated/torch.nn.functional.scaled_dot_product_attention.html)
- [PyTorch Softmax](https://docs.pytorch.org/docs/stable/generated/torch.nn.Softmax.html)
