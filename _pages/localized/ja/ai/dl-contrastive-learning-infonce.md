---
layout: single
lang: ja
locale: ja-JP
title: "Contrastive LearningとInfoNCE：正例・負例のペアで埋め込みを学習する"
excerpt: "正規化埋め込み、temperature、バッチ内負例とInfoNCEの交差エントロピー実装をPyTorchで解説します。"
description: "正規化埋め込み、temperature、バッチ内負例とInfoNCEの交差エントロピー実装をPyTorchで解説します。"
permalink: /ja/ai/dl-contrastive-learning-infonce/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 01:25:07 +0900
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 関連する入力が近づく表現を学習する

検索、画像・テキストの対応付け、自己教師あり学習では、入力を意味のある埋め込み空間へ写像します。対照学習（Contrastive Learning）は関連ペアの類似度を高め、関連性の低いペアを区別できる表現を学習します。

同じ画像の適切なデータ拡張二種類を正例ペアとし、バッチ内の他の画像を負例候補にできます。ただし意味が同じ別入力を誤って負例とするfalse negativeには注意が必要です。

## 1. InfoNCEの片方向目的関数

バッチサイズをN、アンカーをu_i、対応する正例をv_iとします。L2正規化済みなら内積はコサイン類似度と一致します。

```text
s_ij = (u_iᵀ v_j) / τ
L_i = -log(exp(s_ii) / Σ_j exp(s_ij))
L = (1/N) Σ_i L_i
```

各行の対角列iが正解となるNクラス分類の交差エントロピーとして解釈できます。温度τは類似度の差をどれほど強調するかを決めます。τが小さいほど分布は鋭くなり、難しい負例への感度が増しますが、ノイズも増幅する場合があります。

## 2. PyTorchによる実装

```python
import torch
import torch.nn.functional as F

def symmetric_infonce(a, b, temperature=0.1):
    if a.ndim != 2 or a.shape != b.shape or a.shape[0] < 2:
        raise ValueError("matching embedding batches, N >= 2 required")
    if temperature <= 0:
        raise ValueError("positive temperature required")

    u = F.normalize(a, dim=-1)
    v = F.normalize(b, dim=-1)
    logits = u @ v.T / temperature
    labels = torch.arange(len(a), device=a.device)
    return 0.5 * (F.cross_entropy(logits, labels)
                + F.cross_entropy(logits.T, labels))

a = torch.eye(4, requires_grad=True)
b = torch.eye(4)
aligned = symmetric_infonce(a, b)
shuffled = symmetric_infonce(a, b.roll(1, 0))
assert aligned < shuffled
aligned.backward()
assert a.grad is not None
```

正方向だけでなく逆方向でも正例対応を学習できるよう、二つの損失を平均しています。単位行列は正しく対応した単位ベクトルを表し、正例行を回転させると対角線上の対応が崩れ、損失が上がります。逆伝播でアンカーへ勾配が到達することも確認します。

実データで両方向の目的関数が適切か確認してください。ゼロベクトルは正しいコサイン方向を定義できないため、埋め込みノルムとencoder出力も検証します。

## 3. バッチサイズと負例候補

類似度行列はN×Nであり、埋め込み次元dに対して計算量はおよそO(N²d)です。Nを増やせば負例も増えますが、計算とメモリの負担も増します。例えばfloat32の4096×4096行列だけで約64 MiBを消費し、勾配や中間活性値の分は含みません。

一つの検索クエリに複数の関連文書がある場合、対角線の一か所だけを正例にすると、他の関連文書を誤った負例として学習することがあります。複数正例の目的関数、グループ単位のサンプリング、事前確認した負例を検討します。

## 4. 評価方法

学習損失だけでなく独立したクエリ・文書テストセットでRecall@k、MRR、nDCGなどを測定します。同じ原画像の拡張データがtrain/testに混在しないようグループで分割してください。temperature、batch size、負例選定、埋め込み次元を個別に変更し、検索精度と索引の保存容量、推論費用を比較します。

## 参考資料
- [van den Oord et al., Representation Learning with Contrastive Predictive Coding (2018)](https://arxiv.org/abs/1807.03748)
- [Chen et al., A Simple Framework for Contrastive Learning of Visual Representations (2020)](https://proceedings.mlr.press/v119/chen20j.html)
- [PyTorch CrossEntropyLoss](https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html)
