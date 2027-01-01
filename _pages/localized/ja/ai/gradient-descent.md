---
layout: single
lang: ja
locale: ja-JP
title: "勾配降下法：学習率とBatch・SGD・Mini-batch最適化"
excerpt: "線形回帰の勾配を導出し、バッチサイズと学習率をPythonで比較します。"
description: "線形回帰の勾配を導出し、バッチサイズと学習率をPythonで比較します。"
permalink: /ja/ai/gradient-descent/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-11-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 勾配降下法とは？

微分可能な目的関数を最小化する反復最適化アルゴリズムです。機械学習では予測損失の最小化に使います。霧の中の山道を想像すると、局所的に最も急な上り方向を示す勾配と反対へ進みます。非凸関数で到達した谷が大域最小である保証はありません。

![勾配降下と学習率の図](https://github.com/user-attachments/assets/1e2b3280-8e2a-4789-9588-7165ef9bbad8)

画像出典：[Understanding gradient descent](https://www.linkedin.com/pulse/understanding-gradient-descent-algorithm-its-role-linear-mhango-kjbvf/)。

## 勾配と学習率

勾配は偏微分を並べたベクトルです。更新はw_new=w_old-η∇L(w_old)です。ηが大きすぎると最小点を飛び越え発散し、小さすぎると収束が遅くなります。学習率スケジュールで時間とともに小さくすることもできます。

バイアス用に1の列を加えた線形回帰では

```text
prediction = X_b θ
L(θ) = ||X_b θ-y||²/n
∇L(θ) = (2/n) X_b^T (X_b θ-y)
```

初期重みを設定して勾配計算と逆方向更新を繰り返します。凸二次関数なら収束は曲率に対するステップ幅に依存します。

## Batch、SGD、Mini-batchの違い

| 方法 | 一ステップの標本 | 特徴 |
| --- | --- | --- |
| Batch GD | 全訓練集合 | 安定した全勾配、重い更新 |
| SGD | 1標本 | 軽量だがノイズのある更新 |
| Mini-batch | 少数標本 | ベクトル化と確率性を両立 |

同じデータと初期値で比較する動作可能なスクリプトです。全手法でepoch数を揃えますが更新ステップ数は異なるため、実行時間を公平に比較するには両方記録します。

```python
import numpy as np
import matplotlib.pyplot as plt

rng=np.random.default_rng(42)
X=2*rng.random((100,1))
y=4+3*X+rng.normal(size=(100,1))
Xb=np.c_[np.ones((len(X),1)),X]
initial=np.zeros((2,1))

def train(batch_size,epochs,lr,decay=False):
    theta=initial.copy()
    step=0
    order_rng=np.random.default_rng(9)
    history=[]
    for _ in range(epochs):
        order=order_rng.permutation(len(X))
        for start in range(0,len(X),batch_size):
            ids=order[start:start+batch_size]
            xb,yb=Xb[ids],y[ids]
            grad=2*xb.T@(xb@theta-yb)/len(ids)
            eta=lr/(1+.001*step) if decay else lr
            theta-=eta*grad
            step+=1
        history.append(np.mean((Xb@theta-y)**2))
    return theta,history

for name,batch,lr,decay in [
    ("Batch",100,.1,False),("SGD",1,.03,True),("Mini-batch",20,.05,False)]:
    theta,loss=train(batch,200,lr,decay)
    print(name,theta.ravel(),loss[-1])
    plt.plot(loss,label=name)
plt.yscale("log")
plt.xlabel("Epoch")
plt.ylabel("MSE")
plt.legend()
plt.show()

print("Least-squares solution:",np.linalg.lstsq(Xb,y,rcond=None)[0].ravel())
```

パラメータは生成時の切片4、傾き3に近いノイズ付きデータの最小二乗解に向かいますが完全一致とは限りません。lstsqの値を数値基準にします。Batchの損失は滑らかに変化しやすく、SGDは変動しやすいため学習率減衰で後半の更新を安定化できることがあります。グラフはepochごとの損失を表示します。

## 実践時の注意

学習損失で最適化を診断し、検証損失でハイパーパラメータを選び、独立テストで一般化を確認します。特徴量のスケール差が大きい場合は標準化し、損失の発散を監視します。深層モデルではモーメンタムやAdam等の適応optimizerも有効な場合がありますが、個別の設定と検証が必要です。
