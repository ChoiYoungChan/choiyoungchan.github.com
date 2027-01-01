---
layout: single
lang: ja
locale: ja-JP
title: "Python Heapとheapq：優先度付きキューの基本"
excerpt: "最小ヒープの生成、追加・削除・参照、ヒープソート、最大ヒープの実装を学びます。"
description: "最小ヒープの生成、追加・削除・参照、ヒープソート、最大ヒープの実装を学びます。"
permalink: /ja/python/heap/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-09-07
last_modified_at: 2027-01-01 22:57:00 +0900
---

## ヒープの性質

二分ヒープはリストで表現しやすい完全二分木です。最小ヒープでは親が子以下、最大ヒープでは親が子以上です。根に最小・最大値がある一方、リスト全体はソートされていません。

## 1. heapqの使い方

### ヒープ作成

```python
import heapq

heap = []
heapq.heapify(heap)
```

heapifyは任意のリストを線形時間でヒープ化します。

### 追加

```python
heapq.heappush(heap, 4)
heapq.heappush(heap, 1)
heapq.heappush(heap, 7)
heapq.heappush(heap, 3)
```

### 最小値の削除

```python
min_value = heapq.heappop(heap)
print(min_value)  # 出力: 1
```

### 最小値の参照

```python
min_value = heap[0]
print(min_value)  # 出力: 3
```

追加・削除はO(log n)、根の参照はO(1)です。空ヒープのpopや添字アクセスはIndexErrorになります。

## 2. ヒープソート

```python
def heap_sort(arr):
    heapq.heapify(arr)
    sorted_arr = []
    while arr:
        sorted_arr.append(heapq.heappop(arr))
    return sorted_arr

arr = [4, 1, 7, 3, 8, 5]
sorted_arr = heap_sort(arr)
print(sorted_arr)  # 出力: [1, 3, 4, 5, 7, 8]
```

この実装はO(n log n)で入力を変更・消費し、新しいリストを返します。元の入力を残すならarr.copy()を渡します。インプレースのヒープソートではありません。

## 3. 最大ヒープ

従来のheapqは主に最小ヒープのAPIを提供します。数値の優先度を負にして最大値を先に取り出せます。

```python
max_heap = []
heapq.heapify(max_heap)

heapq.heappush(max_heap, -4)
heapq.heappush(max_heap, -1)
heapq.heappush(max_heap, -7)

max_value = -heapq.heappop(max_heap)
print(max_value)  # 出力: 7
```

Python 3.14には最大ヒープAPIもあるので利用バージョンに合わせます。同じ優先度を持つタスクでは(priority, sequence_number, task)のタプルを使えば、比較不能なタスク同士の比較を回避できます。

## 4. 練習

任意順で優先度を追加して全部取り出し、sorted()と一致するか検証します。重複値も失われないことを確認します。top-kだけが必要なら全行ソートではなくサイズ制限したヒープを検討します。

## 参考資料

- [Python heapq](https://docs.python.org/3/library/heapq.html)
