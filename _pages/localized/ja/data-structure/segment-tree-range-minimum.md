---
layout: single
lang: ja
locale: ja-JP
title: "Segment Treeによる動的区間最小値と点更新"
excerpt: "結合演算と単位元、半開区間を使う反復型セグメント木を実装します。"
description: "結合演算と単位元、半開区間を使う反復型セグメント木を実装します。"
permalink: /ja/data-structure/segment-tree-range-minimum/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-01 00:12:06 +0900
last_modified_at: 2027-01-01
---

## 変更される配列の区間最小値
センサー値の一部を更新しながら特定範囲の最小値を求める場合、毎回走査するとO(n)です。累積和には逆演算がありますが、累積最小値の差で区間最小値は求められません。Segment Treeは区間ごとの集約値を保持し、結合則を満たす演算と単位元を使います。

## 1. 反復型の実装
minの単位元には正の無限大を使用します。葉の数を配列長以上の最小の2の冪に揃えます。
```python
from math import inf

class MinTree:
    def __init__(self, a):
        if not a:
            raise ValueError("nonempty array required")
        self.n = len(a)
        self.size = 1
        while self.size < self.n:
            self.size *= 2
        self.tree = [inf] * (2 * self.size)
        self.tree[self.size:self.size + self.n] = a
        for i in range(self.size - 1, 0, -1):
            self.tree[i] = min(self.tree[2*i], self.tree[2*i+1])

    def update(self, i, value):
        if not 0 <= i < self.n:
            raise IndexError(i)
        p = i + self.size
        self.tree[p] = value
        p //= 2
        while p:
            self.tree[p] = min(self.tree[2*p], self.tree[2*p+1])
            p //= 2

    def query(self, left, right):
        # [left, right), empty range returns the identity
        if not 0 <= left <= right <= self.n:
            raise IndexError((left, right))
        left += self.size
        right += self.size
        answer = inf
        while left < right:
            if left & 1:
                answer = min(answer, self.tree[left])
                left += 1
            if right & 1:
                right -= 1
                answer = min(answer, self.tree[right])
            left //= 2
            right //= 2
        return answer

tree = MinTree([7, 2, 9, 4, 6])
assert tree.query(1, 4) == 2
tree.update(1, 10)
assert tree.query(1, 4) == 4
assert tree.query(2, 2) == inf
```
検索区間は半開区間[left,right)です。境界が完全な親区間に収まらない場合はそのノードを先に集計して、残りを親へ移します。選択したノード同士は重ならず対象区間を完全に覆います。空区間では単位元を返します。

## 2. 計算量
葉数はn以上2n未満（n>0）で、構築と空間はO(n)です。更新は葉から根までO(log n)、検索は各深さで最大2つの境界区間を処理するためO(log n)です。合計なら単位元は0です。行列積のように結合的だが交換的でない演算では、左・右別の集約結果を保持して元の順序を守ります。

## 3. 検証と構造の選択
ランダムな更新後、min(a[l:r])と結果を比較します。空区間は無限大を期待し、最初と最後の要素、2の冪でない長さ、要素1件もテストします。区間全体への加算や代入にはlazy propagation等が必要です。静的最小値ならsparse table、点更新と可逆的な区間和だけなら一般にFenwick Treeの方が小さいメモリで済みます。

## 参考資料

- [MIT OpenCourseWare 6.851: Advanced Data Structures](https://ocw.mit.edu/courses/6-851-advanced-data-structures-spring-2012/)
- [AtCoder Library: Segtree 공식 문서](https://atcoder.github.io/ac-library/production/document_en/segtree.html)
