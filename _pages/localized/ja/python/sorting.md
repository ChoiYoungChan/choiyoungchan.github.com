---
layout: single
lang: ja
locale: ja-JP
title: "Pythonソート：組み込み機能と5種類の基本アルゴリズム"
excerpt: "sortedとlist.sort、基本5種のソート、キー・計算量・安定性を比較します。"
description: "sortedとlist.sort、基本5種のソート、キー・計算量・安定性を比較します。"
permalink: /ja/python/sorting/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-09-07
last_modified_at: 2027-01-01 22:57:00 +0900
---

## データの整列

ソートは昇順の数値、降順の得点、辞書順の文字列など基準に沿ってデータを並べます。分析、検索、表示に役立ちます。

## 1. 組み込みソート

sorted()はイテラブルを受け取って新しいリストを返します。

```python
numbers = [3, 1, 4, 1, 5, 9, 2]
sorted_numbers = sorted(numbers)
print(sorted_numbers)  # 出力: [1, 1, 2, 3, 4, 5, 9]
```

list.sort()は元のリストを変更し、Noneを返します。

```python
numbers = [3, 1, 4, 1, 5, 9, 2]
numbers.sort()
print(numbers)  # 出力: [1, 1, 2, 3, 4, 5, 9]
```

reverseは降順を選び、keyは比較基準を取り出します。

```python
numbers = [3, 1, 4, 1, 5, 9, 2]
sorted_numbers = sorted(numbers, reverse=True)
print(sorted_numbers)  # 出力: [9, 5, 4, 3, 2, 1, 1]

words = ["apple", "banana", "cherry", "date"]
sorted_words = sorted(words, key=len)
print(sorted_words)  # 出力: ['date', 'apple', 'banana', 'cherry']
```

どちらも安定ソートで、同じキーのレコードの相対順序を維持します。

## 2. 基本アルゴリズム

### バブルソート

隣接要素を比較して交換します。この単純な版は整列済みでもO(n²)です。真に大きい場合のみ交換するため安定性を保ちます。

```python
def bubble_sort(arr):
    n = len(arr)
    for i in range(n):
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
```

### 選択ソート

未整列範囲の最小値を選び、先頭へ移します。比較O(n²)、交換O(n)で、通常安定ではありません。交換が少ないだけで高速とは限りません。

```python
def selection_sort(arr):
    n = len(arr)
    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            if arr[j] < arr[min_idx]:
                min_idx = j
        arr[i], arr[min_idx] = arr[min_idx], arr[i]
```

### 挿入ソート

各要素を整列済み部分へ挿入します。整列済みなら最良O(n)、最悪O(n²)で、少量データやほぼ整列済みの入力に有効です。

```python
def insertion_sort(arr):
    for i in range(1, len(arr)):
        key = arr[i]
        j = i - 1
        while j >= 0 and key < arr[j]:
            arr[j + 1] = arr[j]
            j -= 1
        arr[i] = key
```

### マージソート

再帰的に分割・結合します。時間O(n log n)、このリスト実装の追加作業メモリO(n)です。同値のとき左側を優先する<=で安定性を保ちます。

```python
def merge_sort(arr):
    if len(arr) > 1:
        mid = len(arr) // 2
        left_half = arr[:mid]
        right_half = arr[mid:]

        merge_sort(left_half)
        merge_sort(right_half)

        i = j = k = 0
        while i < len(left_half) and j < len(right_half):
            if left_half[i] <= right_half[j]:
                arr[k] = left_half[i]
                i += 1
            else:
                arr[k] = right_half[j]
                j += 1
            k += 1

        while i < len(left_half):
            arr[k] = left_half[i]
            i += 1
            k += 1

        while j < len(right_half):
            arr[k] = right_half[j]
            j += 1
            k += 1
```

### クイックソート

ピボットで分割して再帰します。この版は新しいリストを作り同値をまとめます。平均O(n log n)、最悪O(n²)で、再帰上限に達することがあります。

```python
def quick_sort(arr):
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    return quick_sort(left) + middle + quick_sort(right)
```

## 3. 独自基準のソート

```python
students = [("Alice", 80), ("Bob", 90), ("Charlie", 70)]
sorted_students = sorted(students, key=lambda student: student[1], reverse=True)
print(sorted_students)  # 出力: [('Bob', 90), ('Alice', 80), ('Charlie', 70)]
```

## 4. 検証と選択

通常は組み込みソートを優先します。CPythonは既に整列している部分を活用する適応的な安定アルゴリズムを用います。同一入力を用い、破壊的なソート前にコピーし、sorted()と結果が一致することを検証します。重複、空、逆順、同一キーのレコードを試します。

## 参考資料

- [PythonソートHOWTO](https://docs.python.org/3/howto/sorting.html)
