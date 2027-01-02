---
layout: single
lang: ja
locale: ja-JP
title: "DDPM拡散モデル：順方向ノイズ、事後分布、ε予測損失の導出"
excerpt: "DDPMのガウス順過程と事後分布を導出し、ノイズ予測および分散スケジュールを数値実験で確認します。"
description: "DDPMのガウス順過程と事後分布を導出し、ノイズ予測および分散スケジュールを数値実験で確認します。"
permalink: /ja/ai/dl-ddpm-forward-noise-posterior/
author_profile: true
sidebar_main: true
tags:
  - "DDPM"
  - "Diffusion Models"
  - "Generative AI"
  - "ELBO"
  - "Gaussian"
  - "Deep Learning"
toc: true
toc_sticky: true
toc_label: "この記事の内容"
date: 2027-01-02 15:00:02 +0900
last_modified_at: 2027-01-02 15:00:02 +0900
---
## 問題設定：ランダムノイズからサンプルを生成する仕組み
Denoising Diffusion Probabilistic Model（DDPM）は画像を一度に生成するわけではない。順過程はガウスノイズによって元のデータを段階的に破壊し、逆過程の条件付き分布をニューラルネットワークで近似する。ネットワーク構造を検討する前に、どの確率変数が観測され、どの分布を推定するかを区別する必要がある。

## 1. 順過程と閉形式
分散スケジュールを 0 < β_t < 1 とすると、α_t=1−β_t、ᾱ_t=∏_{s≤t}α_s と定義できる。遷移は x_t=√α_t x_(t−1)+√β_t ε_t であり、ε_tは独立標準正規分布から得る。独立な正規変数の線形結合も正規分布なので、平均と分散を再帰的に整理すると q(x_t|x_0)=N(√ᾱ_t x_0,(1−ᾱ_t)I) となる。

そのため x_t=√ᾱ_t x_0+√(1−ᾱ_t)ε という式によって、過去の全状態を生成する必要がなくなる。学習時に時刻 t をランダムに選べる理由である。ᾱ_tが十分に0へ近づくと、x_Tは標準正規分布に近づく。

## 2. 逆過程の事後分布とモデル推定
x_0が既知ならベイズ則を適用して q(x_(t−1)|x_t,x_0) が得られる。平方完成により分散は β̃_t=β_t(1−ᾱ_(t−1))/(1−ᾱ_t)、平均は μ̃_t=[√ᾱ_(t−1)β_t x_0+√α_t(1−ᾱ_(t−1))x_t]/(1−ᾱ_t) となる。

実際の生成ではx_0が未知なので、ネットワークで ε_θ(x_t,t) を推定する。この場合の平均は μ_θ=(x_t−β_t ε_θ/√(1−ᾱ_t))/√α_t と表せる。変分下限（ELBO）は条件付きKLダイバージェンス項に分解され、逆分散が固定なら平均の予測誤差はノイズ予測誤差と対応する。実用的な簡略化損失 E||ε−ε_θ(x_t,t)||² は項の重みを変更した目的関数であり、ELBO全体と同一ではない。

## 3. 数値実験：2種類のノイズ追加法の比較
3段階のマルコフ連鎖から生成したサンプルと周辺分布の閉形式から生成したサンプルを比較する。t=3では ᾱ=0.504 となり、理論上の平均は約1.420、分散は0.496である。モンテカルロ推定値がこれらの値に近づくことを確認する。また事後分散は約0.169となる。ニューラルネットワークの訓練や画像生成の実験ではなく、ノイズ追加式自体の整合性を確認するための実験である。


![DDPM拡散モデル：順方向ノイズ、事後分布、ε予測損失の導出](/assets/images/ai-advanced/20270102/dl-ddpm-forward-noise-posterior.svg)

### 再現可能なPython実験

```python
from random import Random
from math import sqrt
from statistics import mean, pvariance

rng = Random(7)
beta = [0.1, 0.2, 0.3]
alpha = [1-b for b in beta]
abar = [1.0]
for a in alpha:
    abar.append(abar[-1]*a)

x0 = 2.0
T = len(beta)
iterative, direct = [], []
for _ in range(40000):
    x = x0
    for a in alpha:
        x = sqrt(a)*x + sqrt(1-a)*rng.gauss(0,1)
    iterative.append(x)
    direct.append(sqrt(abar[T])*x0 +
                  sqrt(1-abar[T])*rng.gauss(0,1))

expected_mean = sqrt(abar[T])*x0
expected_var = 1-abar[T]
print("analytic", round(expected_mean,3), round(expected_var,3))
for name, xs in [("chain", iterative),("direct",direct)]:
    print(name, round(mean(xs),3), round(pvariance(xs),3))
    assert abs(mean(xs)-expected_mean) < 0.02
    assert abs(pvariance(xs)-expected_var) < 0.02

t = T
var = beta[t-1]*(1-abar[t-1])/(1-abar[t])
print("posterior variance", round(var,3))
```

実行結果（Python標準ライブラリ、固定乱数シード）:

```text
analytic 1.42 0.496
chain 1.422 0.493
direct 1.425 0.495
posterior variance 0.169
```

## 4. 設計判断と失敗モード
- ᾱ_tの減少が速すぎれば途中で情報が失われ、遅すぎれば最終状態にもデータ信号が残る可能性がある。各時刻の信号対雑音比 SNR_t=ᾱ_t/(1−ᾱ_t) を確認する。
- 学習時の時刻インデックス、ノイズスケジュール、予測対象（ε、x_0、v）をサンプラーと整合させる。異なるパラメータ化の混用は結果を大きく損なう。
- 数百から数千回の逆過程計算は推論コストとなる。ステップ数を減らす際は単一の乱数シードではなく、複数シードで品質と遅延を比較する。

q(x_t|x_0)、q(x_(t−1)|x_t,x_0)、p_θ(x_(t−1)|x_t) の違いを理解することが理論と実装を結び付ける出発点である。

## 参考論文

- [Ho, Jain & Abbeel, Denoising Diffusion Probabilistic Models (2020)](https://arxiv.org/abs/2006.11239)
