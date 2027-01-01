---
layout: single
lang: ja
locale: ja-JP
title: "Fenwick Tree：累積和の更新と検索を対数時間で処理"
excerpt: "lowbitの不変条件、点更新、区間和、ランダムテストでBinary Indexed Treeを実装します。"
description: "lowbitの不変条件、点更新、区間和、ランダムテストでBinary Indexed Treeを実装します。"
permalink: /ja/data-structure/fenwick-tree-prefix-sum/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01
---

## 通常の累積和だけでは不十分な理由
累積和配列は区間和をO(1)で計算できますが、一つの要素を変更すると後続の累積和を更新するため最悪O(n)かかります。在庫、取引量、イベント集計のように頻繁に値が変わる場合、Fenwick TreeはO(n)の空間で点更新と累積和をO(log n)で処理できます。

## 1. lowbitと保存区間
1始まりのインデックスiに対し、lowbit(i)=i & -iは最下位の1ビットの値です。tree[i]には(i-lowbit(i), i]の和を保持します。i=12（二進数1100）ならlowbit=4で、tree[12]は9～12を担当します。prefix(13)は13、9～12、1～8を加算するため重複しません。

## 2. Python実装
```python
class Fenwick:
    def __init__(self, values):
        self.n = len(values)
        self.tree = [0] * (self.n + 1)
        for i, value in enumerate(values, 1):
            self.add(i, value)

    def add(self, i, delta):
        if not 1 <= i <= self.n:
            raise IndexError(i)
        while i <= self.n:
            self.tree[i] += delta
            i += i & -i

    def prefix(self, i):
        if not 0 <= i <= self.n:
            raise IndexError(i)
        result = 0
        while i:
            result += self.tree[i]
            i -= i & -i
        return result

    def range_sum(self, left, right):
        if not 1 <= left <= right <= self.n:
            raise IndexError((left, right))
        return self.prefix(right) - self.prefix(left - 1)

values = [5, 3, 7, 1, 4]
bit = Fenwick(values)
assert bit.range_sum(2, 4) == 11

bit.add(3, -2)
assert bit.range_sum(2, 4) == 9
assert bit.prefix(5) == 18
```
0を更新するとlowbit(0)=0となり無限ループになるので境界検査が必要です。加算でなく代入する場合は元値を保持し、新しい値との差分をaddに渡します。

## 3. 計算量と限界
コンストラクタはn回addを呼ぶためO(n log n)です。各ノードに値を入れ、i+lowbit(i)の親が存在すれば累積値を伝える方法でO(n)構築も可能です。検索では1ビットを消し、更新では上位区間へ移動し、いずれもO(log n)です。インデックスがずれる挿入・削除は直接対応しません。
| 要件 | 構造 |
|---|---|
| 静的区間和 | 累積和 |
| 点更新＋区間和 | Fenwick Tree |
| 区間最小値・一般集計 | Segment Tree |
| 順序変更・挿入が頻繁 | 適切な平衡木 |

区間和は累積和の差で得られますが、minには同様の逆演算がありません。

## 4. ランダム検証
```python
import random

rng = random.Random(42)
a = [0] * 32
bit = Fenwick(a)
for _ in range(1000):
    i = rng.randrange(len(a))
    delta = rng.randrange(-10, 11)
    a[i] += delta
    bit.add(i + 1, delta)
    left = rng.randrange(len(a))
    right = rng.randrange(left, len(a))
    assert bit.range_sum(left + 1, right + 1) == sum(a[left:right + 1])
```
単純実装との比較でインデックス境界、負の更新量の誤りを見つけられます。最初・最後・prefix(0)・1要素区間もテストし、性能測定では参照計算を除いて同じ操作列を比較します。

## 参考資料

- [Fenwick, A New Data Structure for Cumulative Frequency Tables (1994)](https://doi.org/10.1002/spe.4380240306)
