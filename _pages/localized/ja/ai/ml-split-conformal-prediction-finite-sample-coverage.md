---
layout: single
lang: ja
locale: ja-JP
title: "Split Conformal Prediction：有限標本で回帰の予測区間を保証する仕組み"
excerpt: "交換可能性、非適合度スコアの順位、補正分位点から予測区間を導き、分布シフト時の限界をPythonで検証します。"
description: "交換可能性、非適合度スコアの順位、補正分位点から予測区間を導き、分布シフト時の限界をPythonで検証します。"
permalink: /ja/ai/ml-split-conformal-prediction-finite-sample-coverage/
author_profile: true
sidebar_main: true
tags:
  - "Conformal Prediction"
  - "Uncertainty Quantification"
  - "Regression"
  - "Exchangeability"
  - "Machine Learning"
  - "Python"
toc: true
toc_sticky: true
toc_label: "この記事の内容"
date: 2027-01-02 15:00:02 +0900
last_modified_at: 2027-01-02 15:00:02 +0900
---
## 問題設定：予測精度と予測の不確実性は別の概念
配送時間モデルの平均絶対誤差が1時間でも、個々の配送について90%予測区間が得られるわけではない。平均誤差が小さくても特定の状況で大きな誤差が生じる。ニューラルネットワークが分散を出力しても、そのまま頻度論的な被覆率を保証することはできない。Conformal Predictionは、独立したキャリブレーションデータ上の誤差順位を使用して既存予測器を拡張する統計的手法である。

## 1. 交換可能性と順位の議論
学習データから回帰関数 f を求め、固定する。n個のキャリブレーション標本について非適合度スコア s_i = |y_i−f(x_i)| を計算する。これらのスコアと新標本のスコア s_(n+1) が交換可能であれば、同順位がない場合、新標本の順位は1からn+1まで一様となる。同順位がある場合、区間は保守的になり得る。

目標誤り率をαとすると、k = ceil((n+1)(1−α))番目のキャリブレーションスコアを q とする。k > n なら q = ∞ とし、予測集合 C(x) = [f(x)−q, f(x)+q] を構成する。独立な学習データのもとで、周辺的な被覆率 P(Y_new ∈ C(X_new)) ≥ 1−α が保証される。ただし全ての x に対する条件付き被覆率や任意の分布シフトは保証されない。

n=19、α=0.1の場合、k=18となる。単純な補間分位点を用いると、有限標本の順位に基づく保証が崩れる可能性がある。学習点をキャリブレーションに再利用することも避けるべきである。学習時にその誤差がすでに最適化されているからだ。

## 2. 実験：交換可能性の仮定が崩れた場合
以下の例では f を固定し、キャリブレーションとテスト標本を独立に生成する。通常データは標準偏差1の正規雑音を持つが、シフトしたテストデータには2の系統誤差を加える。実サービスの性能評価ではなく、統計的仮定を確認するための合成実験である。

元の分布での経験的被覆率は目標に近づく一方、シフト後は同じ q を用いても被覆率が低下する。αの変更だけで解消できる調整の問題ではない。運用時には入力分布と時刻情報を記録し、利用可能な最新ラベルで再キャリブレーションを行う。


![Split Conformal Prediction：有限標本で回帰の予測区間を保証する仕組み](/assets/images/ai-advanced/20270102/ml-split-conformal-prediction-finite-sample-coverage.svg)

### 再現可能なPython実験

```python
from math import ceil, inf
from random import Random

rng = Random(42)
def f(x):
    return 2 * x + 1

def sample(n, shift=0):
    result = []
    for _ in range(n):
        x = rng.uniform(-2, 2)
        y = f(x) + rng.gauss(0, 1) + shift
        result.append((x, y))
    return result

def calibrate(cal, alpha=0.1):
    n = len(cal)
    scores = sorted(abs(y-f(x)) for x,y in cal)
    k = ceil((n+1)*(1-alpha))
    return scores[k-1] if k <= n else inf

def coverage(test, q):
    return sum(abs(y-f(x)) <= q for x,y in test)/len(test)

q = calibrate(sample(500))
normal = coverage(sample(10000), q)
shifted = coverage(sample(10000, shift=2), q)
print(f"q={q:.3f}, width={2*q:.3f}")
print(f"same distribution={normal:.3f}, shift={shifted:.3f}")
assert 0.84 < normal < 0.96
assert shifted < normal
```

実行結果（Python標準ライブラリ、固定乱数シード）:

```text
q=1.684, width=3.367
same distribution=0.907, shift=0.382
```

## 3. 全体被覆率以外に評価すべき設計
等幅区間は不均一分散のデータで非効率になる場合がある。独立学習データで入力依存のスケール σ(x) を推定し、s_i = |y_i−f(x_i)| / max(σ(x_i),δ) と正規化すると区間幅を変化させられる。ボーダーとなるスコア変換をキャリブレーション時と予測時で統一することが必要である。

評価では被覆率、平均区間幅、グループ別被覆率、キャリブレーション標本数、時間的な分布の変化を報告する。小規模グループでは被覆率推定にも不確実性がある。過度に広い区間は高い被覆率を得ても実用性を失う。

## 4. 運用上の限界と確認項目
- 時系列では観測間に依存性が存在するため、通常のランダム分割による保証をそのまま主張しない。
- テストラベルを見る前にキャリブレーションと評価プロトコルを固定する。
- 学習、キャリブレーション、評価データの出所と期間を記録し、分布変化後に被覆率と区間幅を再評価する。

Conformal Predictionは不確実性を消すのではなく、明示された仮定のもとで確率的な性能目標を与える。実際の運用環境が仮定を満たすか検討することが重要である。

## 参考論文

- [Angelopoulos & Bates, A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification (2021)](https://arxiv.org/abs/2107.07511)
