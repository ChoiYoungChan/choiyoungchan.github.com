---
layout: single
lang: ja
locale: ja-JP
title: "パラメトリック探索：二分探索で実行可能な最小容量を求める"
excerpt: "単調な判定関数、二分探索の境界、O(n log S) の計算量を配送例で学びます。"
description: "単調な判定関数、二分探索の境界、O(n log S) の計算量を配送例で学びます。"
permalink: /ja/algorithm/parametric-search-minimum-capacity/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01
---

## 整列していないデータに二分探索を使えるか

順序を変えられない商品を D 日以内に輸送し、日ごとに一度積み込むとします。分割も不可とし、必要な最小日次容量を求めます。

探索対象は商品配列ではなく容量です。容量 C で実行できる計画はそれ以上の容量でも実行できます。実行可能性が false から true に単調に変わる判定関数が重要です。

## 1. O(n) の実行可能性判定

各日に積める最大数の連続商品を積み、これ以上積めなければ翌日に移ります。正の重さと順序保持の条件により、この貪欲法は必要日数を最小化します。

```python
def minimum_capacity(weights: list[int], days: int) -> int:
    if not weights or days < 1 or any(w <= 0 for w in weights):
        raise ValueError("positive weights and days required")

    def feasible(capacity: int) -> bool:
        if max_weight > capacity:
            return False
        used_days, load = 1, 0
        for weight in weights:
            if load + weight > capacity:
                used_days += 1
                load = 0
            load += weight
            if used_days > days:
                return False
        return True

    max_weight = max(weights)
    low, high = max_weight, sum(weights)
    while low < high:
        mid = low + (high - low) // 2
        if feasible(mid):
            high = mid
        else:
            low = mid + 1
    return low

assert minimum_capacity([1, 2, 3, 4, 5], 3) == 6
assert minimum_capacity([2, 8, 4], 1) == 14
assert minimum_capacity([2, 8, 4], 3) == 8
```

[1, 2, 3, 4, 5] は容量 6 で [1, 2, 3]、[4]、[5] に分けられます。容量 5 では最低四日必要です。

## 2. 二分探索の不変条件

最小実行可能容量は必ず [low, high] に含まれます。最大の商品重量未満は不可能であり、総重量なら一日で輸送できます。mid が可能なら high=mid、不可なら low=mid+1。区間は縮小し両端が一致すると終了します。

一回の判定は O(n) で、初期区間の大きさを S とすれば最悪時間 O(n log S)、追加空間 O(1) です。

## 3. 貪欲法が正しい理由

積める最大の接頭部分を輸送する選択は後続の荷物を最小化します。その日に同じ接頭部分をさらに多く運ぶ計画は容量制約を満たせません。この議論を日ごとに繰り返せば最小日数になります。並べ替え可能、日ごとに容量が異なるなどの条件なら同じ判定が正しいとは限りません。容量依存の非単調な制約があれば二分探索の前提も失われます。

## 4. 検証

小さな配列では最大重量から総重量まで全整数容量を調べ、最初に可能となった容量を二分探索結果と比較します。商品一個、同一重量、商品数以上の日数、不正入力を含めます。固定長整数の言語では総和や中点計算のオーバーフローに注意してください。

## 参考資料

- [MIT OpenCourseWare 6.006: Introduction to Algorithms](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/)
- [Python bisect：二分探索の境界](https://docs.python.org/3/library/bisect.html)
