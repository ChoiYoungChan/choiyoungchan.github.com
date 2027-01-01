---
layout: single
lang: ja
locale: ja-JP
title: "隠れマルコフモデル（HMM）：Forward評価・Viterbi復号・Python学習"
excerpt: "隠れ状態系列と離散観測をモデル化し、CategoricalHMMで評価・復号・学習を行います。"
description: "隠れ状態系列と離散観測をモデル化し、CategoricalHMMで評価・復号・学習を行います。"
permalink: /ja/ai/hidden-markov-model/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-11-12
last_modified_at: 2027-01-01 22:36:25 +0900
---

## 隠れマルコフモデルとは？

HMMは状態を直接観測できない時系列確率モデルです。例えば観測できるアイスクリーム消費量から記録されていない暑い・寒い天気を間接推定します。隠れ状態と観測信号の関係をモデルにします。

![隠れマルコフモデルの状態遷移と放出](https://github.com/user-attachments/assets/c948be52-229f-4b95-bd4b-be80d686dd2f)

画像出典：[Hidden Markov model](https://en.wikipedia.org/wiki/Hidden_Markov_model)。

## マルコフ仮定と構成要素

一次マルコフ仮定では直前状態を条件に、現在の隠れ状態はそれ以前の履歴と独立になります。標準HMMでは現在状態を条件として観測も他変数と独立です。

- 状態：暑い(0)、寒い(1)。
- 観測：消費量が少ない、普通、多い（0,1,2）。
- 遷移行列A：直前状態から次状態への確率。
- 放出行列B：状態から観測値が出る確率。
- 初期分布π。

確率は非負で各行の和を1にします。

## 評価・復号・学習

**評価：** Forward再帰α_t(j)=B_j(o_t)∑_i α_(t-1)(i)A_ijは隠れ経路を合計します。最終αの合計が観測尤度です。長い系列では対数空間やスケーリングを使います。

**復号：** Viterbiは和を最大値に置き換え、backpointerで最も尤もらしい全状態経路を求めます。時刻ごとの事後確率argmaxとは異なります。

**学習：** Baum-Welch（EM）は遷移・放出の期待カウントを求め、パラメータを反復推定します。局所最適に収束する場合があります。

## Pythonによる評価と復号

個々のカテゴリー観測にはhmmlearn.CategoricalHMMを使います。現在のMultinomialHMMはカウントベクトルのモデルであり従来例の整数観測とは異なります。

```python
import numpy as np
from hmmlearn import hmm

model=hmm.CategoricalHMM(n_components=2,n_features=3,init_params="")
model.startprob_=np.array([.6,.4])
model.transmat_=np.array([[.7,.3],[.4,.6]])
model.emissionprob_=np.array([[.1,.4,.5],[.6,.3,.1]])
X=np.array([[0],[1],[2]])
print("likelihood",np.exp(model.score(X)))
logp,path=model.decode(X,algorithm="viterbi")
print("best path",path, "log probability",logp)
X2=np.array([[2],[1],[0]])
combined=np.vstack([X,X2])
print("joint log-likelihood",model.score(combined,lengths=[3,3]))
print("per-sequence log-likelihood",[model.score(a) for a in (X,X2)])
sample,states=model.sample(10,random_state=7)
print("sample",sample.ravel(),"states",states)
```

観測系列尤度と最尤経路の確率は異なります。lengthsを指定した連結系列のscoreは結合対数尤度であり、系列ごとの値ではありません。個別尤度は個別に計算し、独立系列間の不要な遷移を避けるためlengthsを保持します。

## 観測から学習する

```python
sequences=[model.sample(50,random_state=i)[0] for i in range(20)]
data=np.vstack(sequences)
lengths=[len(s) for s in sequences]
learned=hmm.CategoricalHMM(n_components=2,n_features=3,n_iter=100,random_state=42)
learned.fit(data,lengths=lengths)
print(learned.startprob_)
print(learned.transmat_)
print(learned.emissionprob_)
```

数観測だけで複数の遷移・放出分布を推定せず十分な系列を用意します。独立データの尤度、複数初期化を比較し、状態ラベルが入れ替わり得る点にも注意します。

## 応用

音声認識、品詞付け、固有表現抽出、DNA解析、行動認識、市場レジーム分析、天気モデル、製造工程状態監視などに用いられてきました。隠れ状態の推定だけで株価予測や病気の診断ができるわけではなく、モデル仮定と独立性能を検証する必要があります。

## 参考資料
- [hmmlearn tutorial](https://hmmlearn.readthedocs.io/en/stable/tutorial.html)
