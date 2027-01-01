---
layout: single
lang: ja
locale: ja-JP
title: "人工ニューラルネットワーク（ANN）：ニューロン・活性化・順伝播・逆伝播"
excerpt: "ANNの基本構造、NumPyによるXORの学習、Keras二値分類の独立評価を解説します。"
description: "ANNの基本構造、NumPyによるXORの学習、Keras二値分類の独立評価を解説します。"
permalink: /ja/ai/artificial-neural-network/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-11-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 人工ニューラルネットワークとは？

ANNは相互接続されたニューロンを着想とした計算モデルです。入力層、必要に応じた隠れ層、出力層を持ち、各ニューロンは重み付き入力とバイアスを活性化関数で変換します。重みを学習して予測・分類を行います。

![入力・隠れ・出力ニューロンの構造](https://github.com/user-attachments/assets/8a6b2685-7bd6-4ad1-932a-f57c9bb23222)

画像出典：[Artificial Neural Networks and applications](https://www.geeksforgeeks.org/artificial-neural-networks-and-its-applications/)。

## 重み、バイアス、活性化関数

入力層は特徴、隠れ層は表現変換と特徴抽出、出力層は回帰値やクラススコアなど課題に応じた値を扱います。

```text
z = Σ_i w_i x_i + b
h = activation(z)
sigmoid(z) = 1/(1+exp(-z))
ReLU(z) = max(0,z)
tanh(z) ∈ (-1,1)
```

重みは正負の影響を表し、バイアスは活性化の位置をずらし、非線形活性化が複雑なパターンの学習を可能にします。MLP、CNN、RNN、DNNなどの形があり、画像・音声認識、NLP、推薦、検証を伴う医療・金融モデリングで使われます。

## 順伝播・逆伝播でXORを学習

XORのラベルは0,1,1,0です。単一直線境界で分離できないので非線形隠れ層を使います。以下は旧例のbroadcast shape、未定義損失、途中更新された重みでの勾配計算の問題を修正した完全例です。Sigmoid出力と二値交差エントロピーなら出力logitの勾配は(p-y)/Nです。全勾配を求めてから重みを更新します。

```python
import numpy as np
rng=np.random.default_rng(42)
X=np.array([[0.,0.],[0.,1.],[1.,0.],[1.,1.]])
y=np.array([[0.],[1.],[1.],[0.]])
W1=rng.normal(0,1,(2,4))
b1=np.zeros((1,4))
W2=rng.normal(0,1,(4,1))
b2=np.zeros((1,1))
def sigmoid(z):
    return 1/(1+np.exp(-np.clip(z,-40,40)))
def forward():
    h=sigmoid(X@W1+b1)
    p=sigmoid(h@W2+b2)
    return h,p
for step in range(10000):
    h,p=forward()
    loss=-np.mean(y*np.log(p+1e-12)+(1-y)*np.log(1-p+1e-12))
    d2=(p-y)/len(X)
    dW2=h.T@d2
    db2=d2.sum(axis=0,keepdims=True)
    d1=(d2@W2.T)*h*(1-h)
    dW1=X.T@d1
    db1=d1.sum(axis=0,keepdims=True)
    W2-=.5*dW2
    b2-=.5*db2
    W1-=.5*dW1
    b1-=.5*db1
    if step%2000==0:
        print(step,loss)
_,p=forward()
print(np.round(p.ravel(),3), (p.ravel()>=.5).astype(int))
```

この初期値では損失が低下し、XORの0,1,1,0を学習することが期待されます。訓練標本の結果であり一般化テストではありません。実際に表示される予測と損失を確認し、seedによって収束結果が異なる点に注意します。

## Kerasによる二値分類

```python
import numpy as np
from tensorflow import keras
from tensorflow.keras import layers
from sklearn.model_selection import train_test_split

keras.utils.set_random_seed(7)
rng=np.random.default_rng(7)
X=rng.random((1000,2))
y=(X[:,0]+X[:,1]>1).astype(int)
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.2,stratify=y,random_state=42)
model=keras.Sequential([keras.Input(shape=(2,)),
                        layers.Dense(8,activation="relu"),
                        layers.Dense(1,activation="sigmoid")])
model.compile(loss="binary_crossentropy",optimizer="adam",metrics=["accuracy"])
model.fit(Xtr,ytr,epochs=30,batch_size=32,validation_split=.2,verbose=0)
print(model.evaluate(Xte,yte,verbose=0))
```

訓練に利用する1,000標本と同じデータで最終評価せず、独立テストを確保します。Accuracyは閾値での分類性能で、確率校正とは別です。

## 実践時の注意

出力に適した活性化と目的関数を選び、テンソル形状・overflow・勾配符号を確認します。自動微分との比較も有用です。訓練と評価を分離し、重要分野ではAccuracyだけで実運用を判断しないでください。

## 参考資料
- [TensorFlow Keras](https://www.tensorflow.org/guide/keras)
