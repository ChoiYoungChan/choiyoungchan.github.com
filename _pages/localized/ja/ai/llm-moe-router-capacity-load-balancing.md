---
layout: single
lang: ja
locale: ja-JP
title: "Mixture of Experts：Top-1ルーティング、Expert容量、負荷分散損失"
excerpt: "疎なExpert FFNとルーティングの偏り、容量超過、Switch Transformerの補助損失を再現実験で解析します。"
description: "疎なExpert FFNとルーティングの偏り、容量超過、Switch Transformerの補助損失を再現実験で解析します。"
permalink: /ja/ai/llm-moe-router-capacity-load-balancing/
author_profile: true
sidebar_main: true
tags:
  - "MoE"
  - "Switch Transformer"
  - "Routing"
  - "Sparse Models"
  - "Language Models"
  - "Deep Learning"
toc: true
toc_sticky: true
toc_label: "この記事の内容"
date: 2027-01-02 15:00:02 +0900
last_modified_at: 2027-01-02 15:00:02 +0900
---
## 問題設定：パラメータ数を増やしながらトークンごとの計算を抑えられるか
密なTransformerのFFNは全トークンに同じ重みを使用する。MoE（Mixture of Experts）は複数のFFNを用意し、トークンごとに一部のExpertだけを活性化する。4個中1個だけを選べばExpertの総パラメータ数は増えてもトークンあたりの実行FFNは1個である。ただし全Expertの重み保存、Routerの計算、分散通信のコストが消えるわけではない。

## 1. Top-1ルーティング
トークン表現 x∈R^d とN個のExpertに対してRouter logits z=W_r x、確率 p=softmax(z) を求める。Switch方式では e=argmax_i p_i を選び、p_e E_e(x) を出力とする。一般的なMoEではTop-kの選択や重みの再正規化の方法はさまざまである。argmax自体は微分できないため、選択されたゲートと追加損失を通してRouterの学習信号を得る。

各FFNの重みがδ個なら全ExpertのパラメータはNδ個、Top-1でトークンごとに活性化するExpert重みはδ個である。しかし遅延はバッチ内で必要となるExpert、デバイス配置、データ移動に依存する。パラメータ数、FLOPs、VRAM、通信時間を区別して評価する必要がある。

## 2. 容量制限と補助損失
バッチのトークン数T、Expert数N、capacity factor cについて、簡単なExpert容量 C=ceil(cT/N) を考える。1個のExpertにCを超える割り当てが発生すれば超過トークンを破棄、迂回、追加処理する必要がある。実装方式により出力品質が変化する。

Switch Transformerの補助損失は L_aux=αNΣ_i f_iP_i という形をとる。f_iはExpert iへ割り当てられたトークン比率、P_iはルーター確率のバッチ平均である。離散的な割り当て頻度と連続確率を区別するのが重要だ。両者が均一なら係数を除いた NΣ_i f_iP_i は1となる。特定Expertへの集中を緩和する仕組みである。

## 3. 実験：集中ルーティングと均等ルーティング
16トークン、4Expert、capacity factor 1の条件を生成する。全logitsが[4,0,0,0]の場合、先頭Expertに全トークンが集中し、容量4を超える12個が超過する。均等ケースでは各Expertに4個割り当てられ、超過は発生しない。balanceの出力も集中ケース約3.792、均等ケース1となる。学習の収束を保証する実験ではなく、割り当てと容量の教育用シミュレーションである。


![Mixture of Experts：Top-1ルーティング、Expert容量、負荷分散損失](/assets/images/ai-advanced/20270102/llm-moe-router-capacity-load-balancing.svg)

### 再現可能なPython実験

```python
from math import exp, ceil

def softmax(xs):
    shifted = [x-max(xs) for x in xs]
    values = [exp(x) for x in shifted]
    return [v/sum(values) for v in values]

def evaluate(logits, factor=1.0):
    T,N = len(logits), len(logits[0])
    cap = ceil(factor*T/N)
    probs = [softmax(x) for x in logits]
    assignments = [max(range(N), key=lambda j: p[j]) for p in probs]
    counts = [assignments.count(j) for j in range(N)]
    fraction = [c/T for c in counts]
    mean_p = [sum(p[j] for p in probs)/T for j in range(N)]
    balance = N*sum(f*p for f,p in zip(fraction,mean_p))
    overflow = sum(max(0,c-cap) for c in counts)
    print("counts",counts,"capacity",cap,
          "overflow",overflow,"balance",round(balance,3))
    return overflow

collapsed = [[4,0,0,0]]*16
balanced = [[4 if i%4 == j else 0 for j in range(4)]
            for i in range(16)]
assert evaluate(collapsed) == 12
assert evaluate(balanced) == 0
```

実行結果（Python標準ライブラリ、固定乱数シード）:

```text
counts [16, 0, 0, 0] capacity 4 overflow 12 balance 3.792
counts [4, 4, 4, 4] capacity 4 overflow 0 balance 1.0
```

## 4. システムと学習のボトルネック
複数デバイスにExpertを配置すると、担当Expertのデバイスへの配送と出力の回収にall-to-all通信が必要な場合が多い。負荷が集中したExpertがstragglerとなり、他デバイスが待機する。平均遅延だけでなくp95/p99、Expert別トークン数の分散、容量超過率、通信バイト数、デバイスメモリを記録する。

過剰な均等化の重みは意味のある専門化を弱める可能性がある。言語や領域、長さ別の分布を点検する一方、全Expertが同じデータを担当すべきだと仮定しない。予測品質とシステム性能の両方を測定してTop-k、容量係数、補助損失の重みを決定する。

## 参考論文

- [Fedus, Zoph & Shazeer, Switch Transformers: Scaling to Trillion Parameter Models with Simple and Efficient Sparsity (2022)](https://jmlr.org/papers/v23/21-0998.html)
