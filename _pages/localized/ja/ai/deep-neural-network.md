---
layout: single
lang: ja
locale: ja-JP
title: "深層ニューラルネットワーク（DNN）：層構造・逆伝播・TensorFlow分類"
excerpt: "DNNの構造、非線形層、学習と検証を修正したMNIST・合成データ例で学びます。"
description: "DNNの構造、非線形層、学習と検証を修正したMNIST・合成データ例で学びます。"
permalink: /ja/ai/deep-neural-network/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2025-01-13
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 深層ニューラルネットワークとは？

DNNは複数の学習可能な変換層を持つ人工ニューラルネットワークです。画像、テキスト、音声、表形式データの非線形表現を学習できます。脳は着想源の一つですが生物の認知を再現している証拠ではありません。

![深層ニューラルネットの入力層・隠れ層・出力層](https://github.com/user-attachments/assets/9f4845ec-2fcb-4608-a898-9b4885e7d261)

画像出典：[Deep Neural Network example](https://www.researchgate.net/figure/Deep-Neural-Network-DNN-example_fig2_341037496)。

## 特徴とアーキテクチャ

有用な特徴を抽出しend-to-endで学習できます。全結合ネットワークは連続する層を密に接続し、CNNは畳み込みフィルタやpoolingで画像特徴を抽出し、RNNは系列の状態を更新します。近年のAttentionモデルはトークン間の相互関係も扱います。

複雑な非線形モデル化、特徴学習、多分野への応用が利点ですが、計算量、データ要求、過学習、ハイパーパラメータ調整が課題です。

## 学習処理の流れ

1. 入力層にデータを渡す。
2. 重み付き変換z=W h+bを行う。
3. ReLUなどの活性化h'=max(0,z)で非線形性を導入。
4. 隠れ層で新しい特徴を形成。
5. 課題に適した出力層から予測。
6. 損失関数で正解との違いを測る。
7. 逆伝播で重み勾配を計算しoptimizerで更新。
8. バッチ学習と検証を反復。

非線形活性化がなければ線形層の積み重ねも一つの線形変換になります。

## TensorFlow/KerasでMNISTを学習

TensorFlowをインストールして実行します。

```python
import tensorflow as tf

tf.keras.utils.set_random_seed(42)
(xtr,ytr),(xte,yte) = tf.keras.datasets.mnist.load_data()
xtr,xte = xtr.astype("float32")/255, xte.astype("float32")/255
model = tf.keras.Sequential([
    tf.keras.Input(shape=(28,28)),
    tf.keras.layers.Flatten(),
    tf.keras.layers.Dense(128,activation="relu"),
    tf.keras.layers.Dense(64,activation="relu"),
    tf.keras.layers.Dense(10,activation="softmax")
])
model.compile(optimizer="adam", loss="sparse_categorical_crossentropy",
              metrics=["accuracy"])
model.fit(xtr,ytr,epochs=5,batch_size=64,validation_split=.1,
          callbacks=[tf.keras.callbacks.EarlyStopping(
              monitor="val_loss",patience=2,restore_best_weights=True)])
print(model.evaluate(xte,yte))
```

28×28画像を明示的に784特徴へFlattenします。以前の例の784次元Denseと画像入力shapeの不整合を修正しています。Sparse categorical cross-entropyは整数クラスIDを受け取るためone-hot変換は不要です。独立テストセットは最終評価に残します。

## 二値分類例：りんご・桃の合成測定データ

同一分布のランダム画素ではラベルと関連する学習信号がないため、クラスによって異なる合成特徴を生成します。

```python
import numpy as np
import tensorflow as tf
from sklearn.model_selection import train_test_split

tf.keras.utils.set_random_seed(7)
rng = np.random.default_rng(7)
apple = rng.normal([.8,.2], [.12,.12], size=(100,2))
peach = rng.normal([.3,.7], [.12,.12], size=(100,2))
X = np.vstack([apple, peach]).astype("float32")
y = np.r_[np.zeros(100),np.ones(100)].astype("float32")
Xtr,Xte,ytr,yte = train_test_split(X,y,test_size=.2,stratify=y,random_state=42)
model = tf.keras.Sequential([
    tf.keras.Input(shape=(2,)),
    tf.keras.layers.Dense(16,activation="relu"),
    tf.keras.layers.Dense(8,activation="relu"),
    tf.keras.layers.Dense(1,activation="sigmoid")
])
model.compile(optimizer="adam",loss="binary_crossentropy",metrics=["accuracy"])
model.fit(Xtr,ytr,epochs=30, validation_split=.2,verbose=0)
print(model.evaluate(Xte,yte,verbose=0))
for p in model.predict(np.array([[.8,.2],[.3,.7]]), verbose=0).ravel():
    print("桃" if p>=.5 else "りんご", float(p))
```

入力の二次元は架空の測定値であり、実際の果物の写真や物性値ではありません。Sigmoid出力を確率として、例では0.5を閾値にしています。実際の画像分類ではラベル付き画像と独立分割、画像向けアーキテクチャを用います。

## 前処理、検証と調整

欠損値・外れ値・スケールを適切に処理し、検証誤差を監視します。Dropout、Regularization、Early Stoppingなどは必要に応じて用います。学習率、バッチサイズ、隠れ層数や幅を同じ予算で比較します。最終テストデータでパラメータ選択しないでください。深いほど優れると仮定せず実際のハードウェアで精度と容量を測定します。

## 参考資料

- [TensorFlow Keras classification tutorial](https://www.tensorflow.org/tutorials/keras/classification)
