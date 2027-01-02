---
layout: single
lang: ja
locale: ja-JP
title: "Sparse Table：冪等演算による静的区間最小値のO(1)クエリ"
excerpt: "2の累乗区間の前処理、重複ブロックを使う冪等演算、Segment Treeとの違いを実装で確認する。"
description: "2の累乗区間の前処理、重複ブロックを使う冪等演算、Segment Treeとの違いを実装で確認する。"
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2027-01-02 14:00:00 +0900
last_modified_at: 2027-01-02 14:00:00 +0900
permalink: /ja/data-structure/sparse-table-idempotent-range-query/
---

変更されないセンサーログの一部について最小値を一日に数千回取得する場合、毎回区間を走査すると長い区間で時間がかかる。静的な入力と、最小値・最大値・GCDのように同じ要素の重複が結果を変えない演算にはSparse Tableが適している。

![2の累乗区間の前処理、重複ブロックを使う冪等演算、Segment Treeとの違いを実装で確認する。](/assets/images/coding/2027-01-02-sparse-table-idempotent-range-query-ja.svg)

## 1. 前処理の漸化式

T[k][i]はiから始まる長さ2^kの区間の最小値を表す。T[0][i]=A[i]、k≥1ではT[k][i]=min(T[k-1][i], T[k-1][i+2^(k-1)])である。前の行の隣接する二区間を結合して現在の行を作る。各行に存在する開始位置はn-2^k+1個である。

クエリ[l,r]の長さm=r-l+1、k=floor(log₂ m)、p=2^kとする。区間[l,l+p-1]と[r-p+1,r]は全体を覆い、重複してもよい。min(x,x)=xという冪等性により、min(T[k][l], T[k][r-p+1])が正確な答えとなる。和はx+x≠xなので、同じ方法では重複区間が二重計上される。

## 2. Pythonでの実装と全区間テスト

両端を含む[left,right]を用い、浮動小数点の誤差を避けるため整数のbit_lengthで対数を求める。6要素の配列で可能な21区間全てを通常のminと比較する。

```python
class SparseMin:
    def __init__(self, values):
        if not values:
            raise ValueError("empty input")
        self.n = len(values)
        self.table = [list(values)]
        k = 1
        while 1 << k <= self.n:
            half = 1 << (k - 1)
            prev = self.table[-1]
            self.table.append([
                min(prev[i], prev[i + half])
                for i in range(self.n - (1 << k) + 1)
            ])
            k += 1

    def query(self, left, right):
        # Inclusive endpoints
        if not 0 <= left <= right < self.n:
            raise IndexError("invalid range")
        k = (right - left + 1).bit_length() - 1
        size = 1 << k
        row = self.table[k]
        return min(row[left], row[right - size + 1])

a = [7, 3, 8, -2, 4, 6]
rmq = SparseMin(a)
for l in range(len(a)):
    for r in range(l, len(a)):
        assert rmq.query(l, r) == min(a[l:r + 1])
print(rmq.query(1, 4), rmq.query(0, 0))
```

**期待される出力**

```text
-2 7
```

## 3. データ構造の比較

| 方法 | 構築 | クエリ | 点更新 |
|---|---|---|---|
| 線形走査 | O(1) | O(m) | O(1) |
| Sparse Table | O(n log n) | O(1) | 通常は再構築 |
| Segment Tree | O(n) | O(log n) | O(log n) |

Sparse Tableの空間はO(n log n)で、前処理費用を多数のクエリに分散する。点更新が多い場合や和のような結合的だが冪等ではない演算にはSegment Treeが適している。Pythonのリスト要素参照の費用を含め、実際のメモリ消費を測定する。

## 4. 実務でのテストと応用

- 要素一つ、2の累乗長、全区間、重複値、負値、不正な添字を確認する。
- ランダムな配列で1,000件のクエリを線形実装と比較する。
- 頻繁にデータが更新される場合は再構築費用を評価する。
- 不変のセンサーログでは、前処理後の最小・最大値の繰り返し取得を高速化できる。

冪等性が重複ブロックを許容する本質である。区間和のような演算にはPrefix SumやSegment Treeを選ぶ方が適切である。

## 参考資料

- [Data Structure / Sparse Table](https://cp-algorithms.com/data_structures/sparse-table.html)
