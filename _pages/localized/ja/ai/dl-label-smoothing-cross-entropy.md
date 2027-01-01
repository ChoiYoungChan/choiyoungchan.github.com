---
layout: single
lang: ja
locale: ja-JP
title: "深層学習のLabel Smoothing：過信を抑えるCross Entropy"
excerpt: "分類モデルのラベル平滑化の数式、PyTorchでの検証と精度・キャリブレーション評価を解説します。"
description: "分類モデルのラベル平滑化の数式、PyTorchでの検証と精度・キャリブレーション評価を解説します。"
permalink: /ja/ai/dl-label-smoothing-cross-entropy/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: "目次"
date: 2027-01-01 10:11:01 +0900
last_modified_at: 2027-01-01 10:46:41 +0900
---

## 正解クラスの確率は常に1に近づけるべきか？

分類モデルのone-hot教師ラベルは正解クラスに確率1を与えます。学習データが有限だったりラベルにノイズが含まれていたりすると、モデルは過度に確信する場合があります。Label Smoothingは教師分布を滑らかにする正則化手法です。

## 1. 数式と勾配

クラス数C、正解y、平滑化係数εとすると、均等分布を混合する定義は次の通りです。

```text
q_k = (1-ε) · 1[k=y] + ε/C
L = -Σ q_k log p_k
∂L/∂z_k = p_k - q_k
```

C=4、ε=0.1の場合、正解の確率は0.925、残りの3クラスはそれぞれ0.025です。不正解クラスにも0以外の目標確率を与えるため、極端なlogitの差を要求しません。

## 2. PyTorchで再現する

```python
import torch
import torch.nn.functional as F

z = torch.tensor([[3., 0., -1., -2.]])
y = torch.tensor([0])
eps = 0.1
q = F.one_hot(y, num_classes=4).float() * (1-eps) + eps/4
manual = -(q * z.log_softmax(dim=-1)).sum(dim=-1).mean()
builtin = F.cross_entropy(z, y, label_smoothing=eps)
assert torch.allclose(manual, builtin)
print(q.tolist())
print(float(builtin))
```

期待されるqはおよそ[0.925, 0.025, 0.025, 0.025]で、2つの損失が一致します。cross_entropyにはlogitsを渡してください。先にsoftmaxを適用した確率を渡すと意図した計算になりません。

## 3. 実験の設計

同じシード群、データ分割、学習ステップでε=0、0.05、0.1を比較します。検証データのaccuracy、NLL、Brier score、ECEを記録し、テストデータは最終比較にのみ使用します。効果は評価分布やクラス不均衡に依存し、精度やキャリブレーションが必ず改善するわけではありません。

知識蒸留では教師モデルが持つクラス間の関係が重要なため、平滑化による情報損失も考慮し、教師・生徒モデルの方針を個別に比較します。

## 参考資料

- [PyTorch CrossEntropyLoss](https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html)
- [確率キャリブレーションとECE（韓国語）](/ai/ml-probability-calibration-ece-brier/)

