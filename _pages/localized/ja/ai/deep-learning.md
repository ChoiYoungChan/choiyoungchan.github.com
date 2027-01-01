---
layout: single
lang: ja
locale: ja-JP
title: "深層学習の基礎：順伝播・逆伝播・最適化・アーキテクチャ"
excerpt: "深層ネットの学習、勾配降下の方式、ANN・CNN・RNN・Transformer・GANを整理します。"
description: "深層ネットの学習、勾配降下の方式、ANN・CNN・RNN・Transformer・GANを整理します。"
permalink: /ja/ai/deep-learning/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-03-21
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 深層学習の基本

DLは複数の学習可能なニューラルネットワーク変換を用いる機械学習の一分野です。各層が表現を段階的に形成し、予測を生成します。画像、系列など複雑なパターンを表現できますが、人間の脳そのものを再現しているわけではありません。

## 順伝播と逆伝播

順伝播は各層の活性値h_l=φ(W_l h_(l-1)+b_l)を計算します。出力と正解を損失関数で比較し、逆伝播で連鎖律により勾配を求めます。重みとバイアスの更新は逆伝播そのものではなくoptimizerが行います。

![ニューラルネットの伝播イメージ](https://github.com/user-attachments/assets/09d0b465-6745-451d-8d8b-a3617830af75)

![ニューラルネットの演算と勾配](https://github.com/user-attachments/assets/7a9234fc-c73a-4702-84c0-43ba3e78c87f)

元画像出典：GeeksforGeeks。

## 最適化手法

勾配降下法は損失勾配と反対方向へ更新します。SGDはランダムな一標本や小バッチで勾配を近似し、Mini-batch GDは訓練データを部分集合に分けてベクトル化と確率的更新を両立します。MomentumやAdam等の手法も広く用いられます。

![Mini-batch勾配降下法](https://github.com/user-attachments/assets/e86a40d7-d8fd-49a8-a839-3943e491f13b)

元画像出典：alwaysai。

## モデルアーキテクチャ

- MLP/ANN：全結合層と非線形活性化。
- CNN：畳み込みフィルタで局所空間特徴を抽出。
- RNN：系列の再帰状態。LSTM、GRUはゲートを持つ。
- Transformer：Attentionに基づく相互作用を利用し、BERT・GPT等の言語モデルだけでなく他分野にも応用。
- GAN：生成器と識別器の敵対的学習でデータに近い出力を生成。

## 小さな実行例

```python
import torch
from torch import nn

torch.manual_seed(42)
X=torch.tensor([[0.,0.],[0.,1.],[1.,0.],[1.,1.]])
y=torch.tensor([[0.],[1.],[1.],[0.]])
model=nn.Sequential(nn.Linear(2,16),nn.ReLU(),nn.Linear(16,1))
loss_fn=nn.BCEWithLogitsLoss()
opt=torch.optim.Adam(model.parameters(),lr=.03)
for step in range(1000):
    opt.zero_grad()
    logits=model(X)
    loss=loss_fn(logits,y)
    loss.backward()
    opt.step()
print("loss",float(loss.detach()))
with torch.no_grad():
    p=torch.sigmoid(model(X))
print("predictions",(p>=.5).int().ravel().tolist())
```

非線形XORを学習し、例の初期値では訓練集合に対する予測[0,1,1,0]が期待されます。これはテストAccuracyではありません。BCEWithLogitsLossはsigmoidと二値交差エントロピーを数値的に安定して計算します。実データでは検証と最終テスト分割を追加します。

## 長所と限界

複雑な表現を学習して手動特徴設計を減らし、画像・言語・音声などへ応用できます。一方、大規模モデルではデータと計算費用が増え、解釈が困難で過学習することがあります。事前学習や小規模構造で資源を抑えられる場合もありますが、実際の課題に依存します。代表的な未知データで評価し単純な基準モデルと比較しましょう。
