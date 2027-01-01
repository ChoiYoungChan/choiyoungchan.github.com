---
layout: single
lang: ja
locale: ja-JP
title: "半教師あり学習：自己学習・Co-Training・グラフラベル伝播"
excerpt: "ラベル付き・なしデータを活用し、自己学習とLabelSpreadingを独立テストで比較します。"
description: "ラベル付き・なしデータを活用し、自己学習とLabelSpreadingを独立テストで比較します。"
permalink: /ja/ai/semisupervised-learning/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-11-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 半教師あり学習とは？

少数のラベル付き標本と大量のラベルなし標本を組み合わせます。画像、文書、専門データのアノテーションは高コストであり、ラベルなしデータの分布とクラスタ構造が課題に合えば活用できます。

![半教師あり学習の処理フロー](https://github.com/user-attachments/assets/5a711221-aabb-49f3-ad29-20950b64b703)

画像出典：[Semi-supervised learning](https://www.geeksforgeeks.org/ml-semi-supervised-learning/)。

## 四つのアプローチ

1. 自己学習：ラベル付きデータでモデルを学習し、ラベルなし標本を予測し、高信頼の擬似ラベルを追加して反復。誤ラベルが誤りを強化するconfirmation biasに注意します。
2. Co-Training：色と形など異なる有用なviewで分類器を学習し、仮定が妥当なら信頼できる予測を交換します。一致しただけで正解とは限りません。
3. グラフ手法：観測をノード、類似度を辺としLabelSpreadingやLabelPropagationでラベルを伝えます。擬似ラベルの反復追加とは異なりグラフ構造を活用します。
4. 生成モデル：Gaussian Mixture等の確率分布を学習し、潜在成分とラベル付きクラスを関連付けます。成分は必ずクラスを表すわけではありません。

## 独立テストで比較

合成月形データで訓練ラベルの10%だけを公開し、教師あり基準、自己学習、グラフ伝播を比較します。旧例は訓練標本全体の評価やインデックスのずれがあったため、ここではテストデータを学習と擬似ラベル選択から完全に除外します。

```python
import numpy as np
from sklearn.datasets import make_moons
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.semi_supervised import LabelSpreading
from sklearn.metrics import accuracy_score

X,y=make_moons(n_samples=1000,noise=.15,random_state=42)
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.25,stratify=y,random_state=42)
labeled,unlabeled=train_test_split(np.arange(len(Xtr)),test_size=.9,
                                    stratify=ytr,random_state=7)
base=LogisticRegression().fit(Xtr[labeled],ytr[labeled])
print("Supervised baseline",accuracy_score(yte,base.predict(Xte)))

Xwork=Xtr[labeled].copy()
ywork=ytr[labeled].copy()
remaining=unlabeled.copy()
model=base
for _ in range(5):
    if not len(remaining):
        break
    prob=model.predict_proba(Xtr[remaining])
    confident=prob.max(axis=1)>=.9
    if not confident.any():
        break
    selected=remaining[confident]
    pseudo=model.classes_[prob[confident].argmax(axis=1)]
    Xwork=np.vstack([Xwork,Xtr[selected]])
    ywork=np.r_[ywork,pseudo]
    model=LogisticRegression().fit(Xwork,ywork)
    remaining=remaining[~confident]
print("Self-training",accuracy_score(yte,model.predict(Xte)))

y_partial=np.full(len(ytr),-1)
y_partial[labeled]=ytr[labeled]
spreading=LabelSpreading(kernel="knn",n_neighbors=10,alpha=.2)
spreading.fit(Xtr,y_partial)
print("Label spreading",accuracy_score(yte,spreading.predict(Xte)))
```

擬似ラベル閾値0.9は例示です。予測確率が校正されているとは限りません。出力はデータ形状とアルゴリズムに依存します。別のラベル付き部分集合やseedで反復し、閾値は検証用データで調整、教師あり基準に対する性能変動を報告します。

## いつ有用か

画像分類、テキスト・Web文書、専門家によるラベル付けが高価な医療画像研究などです。分布外のラベルなし標本は性能を悪化させる可能性もあるので関連性を確認します。独立したラベル付き最終評価を維持し、低信頼や重要ケースでは人の確認も検討します。

## 参考資料
- [scikit-learn semi-supervised learning](https://scikit-learn.org/stable/modules/semi_supervised.html)
