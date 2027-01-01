---
layout: single
lang: ja
locale: ja-JP
title: "LoRAの低ランク適応：パラメータ数・学習メモリ削減・重みのマージ"
excerpt: "ΔW=BA、rankとscale、重みの凍結、マージ時の等価性をPyTorch Linearで確認します。"
description: "ΔW=BA、rankとscale、重みの凍結、マージ時の等価性をPyTorch Linearで確認します。"
permalink: /ja/ai/llm-lora-low-rank-adaptation/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 事前学習モデルの全重みを再学習せず適応する

大規模モデルの全パラメータを更新すると各重みの勾配とoptimizer状態に大量のメモリが必要です。LoRA（Low-Rank Adaptation）は選択した線形層の元重みを凍結し、小さな低ランク行列を学習します。

```text
ΔW = (α/r) B A
A ∈ R^(r×in)
B ∈ R^(out×r)
y = W x + ΔW x
```

W∈R^(out×in)に対しadapterが学習するパラメータはr(in+out)個です。in=out=4096、rank=8なら、16,777,216個ではなく65,536個、単一層の元重み数に対して約0.39%です。実モデルでは全適用モジュールとその他の学習可能なパラメータを加算します。

## 1. PyTorchで最小LoRA Linearを実装

```python
import torch
from torch import nn
import torch.nn.functional as F

class LoRALinear(nn.Module):
    def __init__(self, base: nn.Linear, rank: int, alpha: float):
        super().__init__()
        if rank <= 0:
            raise ValueError("rank must be positive")
        self.base = base
        self.base.requires_grad_(False)
        self.scale = alpha / rank
        self.A = nn.Parameter(
            base.weight.new_empty(rank, base.in_features)
        )
        self.B = nn.Parameter(
            base.weight.new_zeros(base.out_features, rank)
        )
        nn.init.normal_(self.A, std=0.02)

    def forward(self, x):
        return self.base(x) + self.scale * F.linear(F.linear(x, self.A), self.B)

    def merged_weight(self):
        return self.base.weight + self.scale * (self.B @ self.A)

torch.manual_seed(42)
base = nn.Linear(16, 8)
model = LoRALinear(base, rank=4, alpha=4.0)
x = torch.randn(3, 16)
assert torch.allclose(model(x), base(x))

model(x).square().mean().backward()
assert base.weight.grad is None
assert model.B.grad is not None
with torch.no_grad():
    model.B.normal_(std=0.01)
    merged = F.linear(x, model.merged_weight(), base.bias)
    assert torch.allclose(model(x), merged, atol=1e-6)
```

Bを0初期化しているため最初の出力は元モデルと一致します。Aへの勾配経路には0のBが掛かるので、最初の逆伝播でAの勾配が0になる場合があります。Bを更新した後はAも学習できます。マージテストではW+(α/r)BAによる出力とadapterを別計算した出力が浮動小数点の許容誤差内で一致することを確認します。

## 2. メモリ削減の意味

凍結パラメータには個別の勾配とoptimizer状態は不要です。しかし元重みは学習順伝播と推論のため保持し、中間活性値、adapterの勾配にもメモリが必要です。学習する重みが0.39%だからGPU使用量も0.39%になるわけではありません。

QLoRAは事前学習重みを量子化表現で保持しLoRAを適用します。量子化精度、カーネル対応、活性値メモリ、数値誤差は別の考慮事項です。同じバッチサイズと系列長でピークメモリを測定します。

## 3. 学習実験設計

rank 4、8、16と対象モジュールの組み合わせを比較し、データと学習予算を固定します。検証性能、ピークメモリ、adapterファイルサイズ、推論速度、学習率、alphaを記録し、対象領域以外に元モデルの重要能力が維持されているかも確認します。

マージ時には元モデルのバージョン、adapter設定、dtypeを合わせます。浮動小数点の丸めによる僅かな差が発生し、量子化モデルでは再量子化方法によって結果も変わります。元モデルとadapterを保持しておくと可逆な配布に役立ちます。

## 参考資料
- [Hu et al., LoRA: Low-Rank Adaptation of Large Language Models (2021)](https://arxiv.org/abs/2106.09685)
- [Dettmers et al., QLoRA (2023)](https://arxiv.org/abs/2305.14314)
- [PyTorch Linear](https://docs.pytorch.org/docs/stable/generated/torch.nn.Linear.html)
