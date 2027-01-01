---
layout: single
lang: ja
locale: ja-JP
title: "ナイーブベイズ分類器：ベイズ定理・Gaussian・Multinomial・Bernoulli"
excerpt: "条件付き独立の分類式、三つの分類器、Laplace smoothingをscikit-learnの例で学びます。"
description: "条件付き独立の分類式、三つの分類器、Laplace smoothingをscikit-learnの例で学びます。"
permalink: /ja/ai/naive-bayes-classifier/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-11-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## ナイーブベイズ分類器とは？

ベイズ定理に基づく確率的分類器で、文書分類、迷惑メール、感情分析などに使われます。「ナイーブ」とは特徴が無条件に独立という意味ではなく、クラスを条件として特徴が独立であると仮定する意味です。

![ナイーブベイズ分類の図](https://github.com/user-attachments/assets/8c69a417-4267-4c2a-a5c5-2b790f31c0e6)

画像出典：[Understanding Naive Bayes](https://www.linkedin.com/pulse/understanding-naive-bayes-machine-learning-fundamental-aritra-pain/)。

## ベイズ定理と分類

```text
P(c|x) = P(x|c)P(c)/P(x)
P(x|c) = product_i P(x_i|c)  (conditional independence)
argmax_c P(c|x) = argmax_c [log P(c) + sum_i log P(x_i|c)]
```

P(c|x)は事後確率、P(x|c)は尤度、P(c)は事前確率、P(x)は周辺尤度です。分母は全クラスで共通なので分子または対数スコアでクラスを比較します。対数計算で確率の積によるアンダーフローを避けられます。

## Gaussian Naive Bayes

連続特徴がクラス条件付き正規分布を取ると仮定し、平均と分散を推定します。合成連続データの分類と決定領域を確認します。

```python
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB
from sklearn.metrics import accuracy_score

rng=np.random.default_rng(0)
X=np.vstack([rng.normal(0,1,(100,2)),rng.normal(5,1,(100,2))])
y=np.repeat([0,1],100)
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.3,stratify=y,random_state=42)
model=GaussianNB().fit(Xtr,ytr)
print(accuracy_score(yte,model.predict(Xte)))
xx,yy=np.meshgrid(np.linspace(X[:,0].min()-1,X[:,0].max()+1,150),
                  np.linspace(X[:,1].min()-1,X[:,1].max()+1,150))
zz=model.predict(np.c_[xx.ravel(),yy.ravel()]).reshape(xx.shape)
plt.contourf(xx,yy,zz,alpha=.3)
plt.scatter(Xte[:,0],Xte[:,1],c=yte,edgecolor="k")
plt.title("Gaussian NB decision regions")
plt.show()
```

## MultinomialとBernoulli

MultinomialNBは非負カウント（単語頻度など）、BernoulliNBは出現の有無を表す二値特徴で分類します。日本語例は学習前から単語を空白分割しています。実データなら形態素解析等を検討します。評価データの語彙を事前学習しないよう分割し、訓練fold内でベクトル化器を学習します。

```python
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB, BernoulliNB
from sklearn.pipeline import make_pipeline

texts=["無料 賞品 当選","無料 報酬 受取","限定 賞品 提供",
       "会議 予定 本日","プロジェクト 会議 議事録","プロジェクト 報告 確認"]
labels=[1,1,1,0,0,0]
queries=["無料 賞品 提供","プロジェクト 会議"]
for binary,cls in [(False,MultinomialNB),(True,BernoulliNB)]:
    pipe=make_pipeline(CountVectorizer(binary=binary,tokenizer=str.split,token_pattern=None),cls(alpha=1))
    pipe.fit(texts,labels)
    print(cls.__name__,pipe.predict(queries))
```

想定クラスは迷惑メール1、通常文書0です。学習動作の説明であって性能ベンチマークではありません。

## 長所と限界

訓練と推論が高速で高次元の疎特徴にも適し、少数データで働く場合があります。一方「熱い」と「コーヒー」のように相関する特徴を重複した根拠として数えることがあります。Gaussianの分布仮定も誤る場合があり、出力確率の校正も保証されません。

未観測のクラス・特徴組に対して平滑化しないカウントモデルは確率0を与え、積全体が0になります。Laplace smoothingは語彙数Vとして(count+α)/(total+αV)、通常α=1です。学習語彙全体に存在しない単語は通常CountVectorizerによって無視され、動的追加されません。

## 参考資料
- [scikit-learn naive Bayes](https://scikit-learn.org/stable/modules/naive_bayes.html)
