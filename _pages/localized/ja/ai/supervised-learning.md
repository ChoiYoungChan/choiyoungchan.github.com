---
layout: single
lang: ja
locale: ja-JP
title: "教師あり学習：分類・回帰・前処理・デプロイ"
excerpt: "前処理Pipelineとホールドアウト検証、分類モデルの保存、線形回帰の実例を解説します。"
description: "前処理Pipelineとホールドアウト検証、分類モデルの保存、線形回帰の実例を解説します。"
permalink: /ja/ai/supervised-learning/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-11-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 教師あり学習とは？

入力と正解ラベル・ターゲットの組を使用して関係を学習し、未知入力への出力を予測する方法です。解答付きの練習問題で本番試験に備えるような仕組みですが、学習例の暗記ではなく一般化が必要です。

![教師あり学習の処理フロー](https://github.com/user-attachments/assets/583d7ce2-06ef-4f35-b580-5e2ba672e0ef)

画像出典：[Supervised and unsupervised learning](https://www.geeksforgeeks.org/supervised-unsupervised-learning/)。

## 分類と回帰

分類は迷惑メールや動物種のような既定のカテゴリーを予測し、回帰は住宅価格や気温などの連続値を予測します。分類にはロジスティック回帰・SVM・決定木、回帰には線形・多項式・Ridge回帰等があります。

## データから配布までの流れ

1. 入力特徴と正解を収集し欠損や誤ラベルを調べる。
2. 前処理の前に訓練・テストを分割し、欠損補完・カテゴリー変換・スケーリングを訓練データから学習。
3. 課題と検証性能に応じたモデル選択。
4. 訓練データで学習。
5. 未知データで分類Accuracy・Precision・Recallや回帰MSE・MAE等を測定。
6. 前処理とモデルを一体化して配布し、運用データの変化を監視。

## 分類とモデル保存の実践

不足しているCSVに依存せず合成データを生成する完全例です。Pipelineで訓練内に前処理を収め、未知カテゴリーにも対応します。

```python
import pandas as pd
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler,OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
import joblib

rng=np.random.default_rng(42)
X=pd.DataFrame({"feature1":rng.normal(size=200),
                "feature2":rng.normal(size=200),
                "feature3":rng.choice(["A","B"],200)})
y=(X.feature1+X.feature2+.5*(X.feature3=="A")>0).astype(int)
X.loc[::13,"feature1"]=np.nan
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.2,stratify=y,random_state=42)
num=make_pipeline(SimpleImputer(strategy="median"),StandardScaler())
cat=make_pipeline(SimpleImputer(strategy="most_frequent"),
                  OneHotEncoder(handle_unknown="ignore"))
pre=ColumnTransformer([("num",num,["feature1","feature2"]),
                       ("cat",cat,["feature3"])])
model=make_pipeline(pre,LogisticRegression(max_iter=1000))
model.fit(Xtr,ytr)
print(classification_report(yte,model.predict(Xte)))
joblib.dump(model,"classifier.joblib")
loaded=joblib.load("classifier.joblib")
print(loaded.predict(pd.DataFrame({"feature1":[1.0],"feature2":[2.0],
                                   "feature3":["C"]})))
```

実CSVならpandas.read_csvからXとyを構成します。Pipeline全体を保存して配布時も同じ前処理を適用します。joblibはPythonオブジェクト読み込みでコード実行が可能なため信頼できるファイルのみロードしてください。

## 回帰と可視化

```python
import numpy as np
from sklearn.linear_model import LinearRegression
import matplotlib.pyplot as plt
x=np.array([[1],[2],[3],[4],[5]])
y=np.array([2,4,5,4,5])
model=LinearRegression().fit(x,y)
q=np.array([[6]])
p=model.predict(q)
print("prediction",p,"slope",model.coef_,"intercept",model.intercept_)
plt.scatter(x,y,label="Training")
plt.plot(x,model.predict(x),label="Fit")
plt.scatter(q,p,marker="x",label="New prediction")
plt.legend()
plt.show()
```

5標本に直線を適合させx=6を予測します。想定される傾きは0.6、切片は2.2、予測値は5.8です。これは学習の説明であり未知データへの信頼性評価ではありません。実運用では独立分割と残差・不確実性の分析を行います。

## 応用分野

画像・音声認識、テキスト分類、翻訳、感情分析、医療研究、リスク分析、予測などです。実用性はデータ品質と独立検証に依存します。

## 参考資料

- [scikit-learn supervised learning](https://scikit-learn.org/stable/supervised_learning.html)
- [scikit-learn common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html)
