---
layout: single
lang: ja
locale: ja-JP
title: "Policy GradientとREINFORCE：Score Function、Baseline、分散削減"
excerpt: "尤度比によるPolicy Gradientを導出し、Baselineの不偏性と分散削減を再現可能な例で確認します。"
description: "尤度比によるPolicy Gradientを導出し、Baselineの不偏性と分散削減を再現可能な例で確認します。"
permalink: /ja/ai/rl-policy-gradient-reinforce-baseline-variance/
author_profile: true
sidebar_main: true
tags:
  - "REINFORCE"
  - "Policy Gradient"
  - "Reinforcement Learning"
  - "Variance Reduction"
  - "Baseline"
  - "Python"
toc: true
toc_sticky: true
toc_label: "この記事の内容"
date: 2027-01-02 15:00:02 +0900
last_modified_at: 2027-01-02 15:00:02 +0900
---
## 環境を微分できないとき、政策はどう学習するのか
強化学習の環境は一般に微分可能ではない。例えばサーバーリクエストをキャッシュとオリジンのどちらへ送るかによって遅延が観測されるが、遅延が政策に関して微分可能な関数として与えられているわけではない。Policy Gradientは確率的な政策のサンプリング分布を微分して期待報酬を最適化する。

## 1. 尤度比による勾配の導出
政策をπ_θ(a|s)、軌跡分布をp_θ(τ)、割引収益をR(τ) とすると J(θ)=E_{τ~pθ}[R(τ)] である。環境の遷移・報酬がθに直接依存せず、微分と期待値の交換が正当なら ∇J=E[R(τ)∇log p_θ(τ)] を得る。

初期状態と環境遷移の勾配は0なので ∇log p_θ(τ)=Σ_t∇logπ_θ(a_t|s_t) となる。REINFORCEのモンテカルロ推定量はlog-policy勾配の和に収益を掛ける。時刻tの行動はそれ以前の報酬を変えないため、reward-to-goを利用できる。エピソード開始時点から割引く目的関数に対し G_t=Σ_{k≥t}γ^(k−t)r_k と定義する場合、対応する項にはγ^tが必要となる。目的関数の割引方法を確認して実装する。

## 2. 行動と独立なBaselineは期待勾配を変えない
状態sにおいて行動に依存しないb(s)なら E_{a~π}[b(s)∇logπ(a|s)]=b(s)∇Σ_aπ(a|s)=0 である。したがって適切な仮定のもとで (G_t−b(s_t))∇logπ の不偏性は保たれる。b(s)=V^π(s)を選べばAdvantageの形となり、分散を抑えることができる。

ただし分散を最小にする定数Baselineは必ずしも期待収益と等しくない。スカラーのscore g=∂logπ/∂θを仮定すると最適値は b*=E[g²R]/E[g²] となる。E[g]=0なので E[g²(R−b)²] をbについて微分して得られる。ベクトルの場合は g² を ||g||² に置き換えることで共分散行列のtraceを最小化する。

## 3. 実験：ベルヌーイ政策の厳密な分散比較
2つの行動の報酬を1と3、π(a=1)=0.25とする。logit θに関するscoreはa−pで、真の勾配は p(1−p)(3−1)=0.375 である。Baseline 0の厳密な分散は1.171875、平均報酬1.5を用いると0.1875、最適定数2.5を用いると0となる。現実の確率環境や逐次政策で一般に分散0が達成できるという意味ではない。同じ期待勾配でもBaselineにより推定雑音が大きく異なることを確認するモデルである。


![Policy GradientとREINFORCE：Score Function、Baseline、分散削減](/assets/images/ai-advanced/20270102/rl-policy-gradient-reinforce-baseline-variance.svg)

### 再現可能なPython実験

```python
from random import Random
from statistics import mean, pvariance

p = 0.25
# Bernoulli policy: sigmoid(theta)=p
r0,r1 = 1.0,3.0
rng = Random(2027)
actions = [int(rng.random()<p) for _ in range(50000)]
truth = p*(1-p)*(r1-r0)
value = (1-p)*r0+p*r1
optimal = p*r0+(1-p)*r1

def estimate(b):
    vals = [(a-p)*((r1 if a else r0)-b)
            for a in actions]
    print("baseline",b,"mean",round(mean(vals),4),
          "variance",round(pvariance(vals),4))
    assert abs(mean(vals)-truth)<0.025
    return pvariance(vals)

v0 = estimate(0.0)
v1 = estimate(value)
v2 = estimate(optimal)
assert v2 < v1 < v0
print("analytic gradient",truth)
```

実行結果（Python標準ライブラリ、固定乱数シード）:

```text
baseline 0.0 mean 0.3855 variance 1.1848
baseline 1.5 mean 0.3792 variance 0.1896
baseline 2.5 mean 0.375 variance 0.0
analytic gradient 0.375
```

## 4. 学習実装で注意すべきこと
- サンプルした行動や実現収益に直接依存するBaselineはバイアスを生むことがある。推定器の独立性を確認する。
- actor損失を −logπ·advantage とするとき、必要に応じAdvantage経路を切り離す。score-function以外の意図しない勾配が混ざることを防ぐ。
- 単一エピソードの報酬曲線だけで判断せず、同一評価手順で複数の乱数シードを比較し、推定分散と不確実性を記録する。
- 過去の政策データを新政策の評価に利用するなら尤度比やoff-policyバイアスを考慮する。on-policy REINFORCEの式を無条件に再利用しない。

政策勾配の導出、不偏性、分散削減を区別することでactor-criticやAdvantage推定などの発展手法を理解しやすくなる。

## 参考論文

- [Williams, Simple statistical gradient-following algorithms for connectionist reinforcement learning (1992)](https://doi.org/10.1007/BF00992696)
