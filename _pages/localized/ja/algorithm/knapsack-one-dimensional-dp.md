---
layout: single
lang: ja
locale: ja-JP
title: "0/1 ナップサックの一次元 DP：容量の逆順更新が必要な理由"
excerpt: "漸化式、O(W) のメモリ最適化、順方向更新の反例を確認します。"
description: "漸化式、O(W) のメモリ最適化、順方向更新の反例を確認します。"
permalink: /ja/algorithm/knapsack-one-dimensional-dp/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 01:16:02 +0900
last_modified_at: 2027-01-01
---

## 容量制約の下で価値を最大化する

物品 i の重さを w_i、価値を v_i、最大容量を W とします。各物品は最大一回選択し、総重量 W 以下で価値総和を最大化するのが 0/1 ナップサック問題です。分割可能な場合と異なり、重さが小さい順や価値重量比の高い順の貪欲法は一般には最適性を保証しません。

## 1. 状態定義

dp[i][c] を先頭 i 個の物品から容量 c 以下で得られる最大価値とします。

```text
dp[i][c] = dp[i-1][c]                        (c < w_i)
dp[i][c] = max(dp[i-1][c],
               dp[i-1][c-w_i] + v_i)         (c ≥ w_i)
```

現在の物品を選ばない場合と、選んで前行の部分問題の解を足す場合の大きい方を取ります。空集合を許可するため初期値は 0 です。

## 2. 一次元メモリへの最適化

```python
def knapsack(items, capacity):
    if capacity < 0 or any(w <= 0 for w, _ in items):
        raise ValueError("invalid capacity or item weight")
    dp = [0] * (capacity + 1)
    for weight, value in items:
        for c in range(capacity, weight - 1, -1):
            dp[c] = max(dp[c], dp[c - weight] + value)
    return dp[capacity]

assert knapsack([(2, 3), (3, 4), (4, 5)], 5) == 7
assert knapsack([(2, 3)], 4) == 3
assert knapsack([], 5) == 0
```

容量 c を大きい順に走査すると、dp[c-weight] は現在物品による更新がまだなく、前行の値を表します。そのため同じ物品を複数回選びません。

## 3. 順方向更新の反例

重さ 2、価値 3 の物品一個、容量 4 とします。昇順に更新すると dp[2]=3 の後に dp[4]=dp[2]+3=6 となり、同じ物品を二度選んでしまいます。無制限ナップサックでは正の重さを持つ物品の再利用が可能なので昇順更新が適します。問題の契約によって反復方向を選びます。

## 4. 計算量と限界

時間 O(nW)、最適化した空間 O(W)。W は二進表記のビット長に対して指数的に大きくなり得るため、入力長に対する多項式ではなく疑似多項式時間です。容量が非常に大きく非負整数価値の総和が小さい場合、価値ベース DP を検討できます。選択された物品の復元には二次元表または適切な復元情報が必要です。

## 5. 検証

物品が少ないなら全部分集合を列挙し容量内の最大価値を DP と比較します。容量より重い物品、容量 0、負の価値、複数最適解を含めてテストします。この実装は非正の重さを拒否するため、重さ 0 を許す変形には別の仕様が必要です。

## 参考資料

- [MIT OpenCourseWare 6.006: Dynamic Programming](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/)
- [MIT OpenCourseWare 6.046J: Design and Analysis of Algorithms](https://ocw.mit.edu/courses/6-046j-design-and-analysis-of-algorithms-spring-2015/)
