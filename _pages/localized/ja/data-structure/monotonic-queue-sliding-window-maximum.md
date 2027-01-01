---
layout: single
lang: ja
locale: ja-JP
title: "単調キュー：スライディングウィンドウの最大値をO(n)で求める"
excerpt: "値を単調減少に保つ添字dequeと失効処理、償却計算量を実践します。"
description: "値を単調減少に保つ添字dequeと失効処理、償却計算量を実践します。"
permalink: /ja/data-structure/monotonic-queue-sliding-window-maximum/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 01:18:50 +0900
last_modified_at: 2027-01-01
---

## 区間最大値を毎回計算しない
長さkの窓を配列上でずらしながら最大値を求める場合、毎回maxを実行するとO(nk)です。添字が昇順で対応値が単調減少となるdequeを維持するとO(n)で計算できます。

## 1. Python実装
```python
from collections import deque

def sliding_max(a, k):
    if not 1 <= k <= len(a):
        raise ValueError("invalid window size")
    candidates = deque()
    result = []

    for i, value in enumerate(a):
        while candidates and candidates[0] <= i - k:
            candidates.popleft()

        while candidates and a[candidates[-1]] <= value:
            candidates.pop()

        candidates.append(i)

        if i >= k - 1:
            result.append(a[candidates[0]])

    return result

assert sliding_max([1, 3, -1, -3, 5, 3, 6, 7], 3) == [3,3,5,5,6,7]
assert sliding_max([2, 2, 2], 2) == [2,2]
assert sliding_max([4, 1, 0], 1) == [4,1,0]
```

## 2. 小さな候補を削除できる理由
後から入った値vが以前のu以上なら、両方が同じ窓にある間uが最大になる必要はありません。uはvより先に失効するため、永久に削除しても将来の最大値を失いません。重複値でも添字で失効を識別でき、本実装は同値なら新しい方を残します。

[1, 3, -1, -3, 5]を長さ3で追跡します。3の到着で1を削除し、-1までの最大は3です。-3の時点でも3が窓内に残ります。5が到着すると残り候補を支配するので最大値列は3,3,5になります。

## 3. 償却計算量
各添字は1回挿入され、前後いずれかから最大1回削除されます。一度に多数popしても総削除回数はn以下です。全時間O(n)、補助deque空間O(k)、出力長n-k+1です。

## 4. ランダム検証と応用
```python
import random
rng = random.Random(42)
for _ in range(1000):
    a = [rng.randrange(-20, 21) for _ in range(rng.randrange(1, 50))]
    k = rng.randrange(1, len(a) + 1)
    expected = [max(a[i:i+k]) for i in range(len(a)-k+1)]
    assert sliding_max(a, k) == expected
```
比較方向を反転すれば最小値も求められます。最近k件のセンサー値に利用できますが、時間幅指定では添字ではなくtimestampで失効させ、到着順が逆転するデータも考慮してください。中央値や任意分位点には順序統計を保持する別の構造が必要です。

## 参考資料

- [Python collections.deque](https://docs.python.org/3/library/collections.html#collections.deque)
- [Lemire, Streaming Maximum-Minimum Filter Using No More than Three Comparisons per Element (2006)](https://arxiv.org/abs/cs/0610046)
