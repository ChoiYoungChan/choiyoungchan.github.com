---
layout: single
lang: ja
locale: ja-JP
title: "Python検索：所属確認、線形探索、二分探索、ハッシュテーブル"
excerpt: "データ順序、サイズ、重複処理と繰り返し検索コストに応じた手法の選択を学びます。"
description: "データ順序、サイズ、重複処理と繰り返し検索コストに応じた手法の選択を学びます。"
permalink: /ja/python/searching/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-09-07
last_modified_at: 2027-01-01 22:57:00 +0900
---

## データを見つけるコスト

検索はある値や条件に一致する値を探す操作です。入力サイズや整列済みかどうかに応じて選択します。

## 1. 組み込み機能

### inで存在を判定

```python
numbers = [1, 2, 3, 4, 5]
print(3 in numbers)  # 出力: True
print(6 in numbers)  # 出力: False

text = "Hello, World!"
print("World" in text)  # 出力: True
```

### indexで最初の位置を取得

```python
numbers = [1, 2, 3, 4, 5]
print(numbers.index(3))  # 出力: 2

# numbers.index(6)  # ValueError発生
```

存在しない場合はValueErrorです。存在を保証するか例外を処理します。

### str.findで部分文字列を検索

```python
text = "Hello, World!"
print(text.find("World"))  # 出力: 7
print(text.find("Python"))  # 出力: -1
```

見つからない場合は-1を返します。-1を正常なインデックスとして扱わないようにします。

## 2. 線形探索

```python
def sequential_search(arr, target):
    for i in range(len(arr)):
        if arr[i] == target:
            return i
    return -1
```

時間O(n)、領域O(1)です。入力の整列は不要で、不在なら-1です。空入力も確認します。

## 3. 二分探索

```python
def binary_search(arr, target):
    left, right = 0, len(arr) - 1
    while left <= right:
        mid = (left + right) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return -1
```

昇順リストなら反復ごとに範囲を半分にでき、時間はO(log n)です。重複時は一致項目のいずれかを返します。最初の位置を求める場合はbisect_leftを使い、範囲内かつ値が一致することを確認します。

## 4. ハッシュテーブル

```python
my_dict = {"apple": 1, "banana": 2, "cherry": 3}
print("apple" in my_dict)  # 出力: True
print(my_dict.get("banana"))  # 出力: 2
```

dictとsetは通常のハッシュ可能なキーに対して平均O(1)の所属判定を提供しますが、構築コストとメモリが必要です。小さいリストを一回検索するならset構築の方が高コストになることもあります。

## 5. 独自検索

```python
def find_even_numbers(arr):
    even_numbers = []
    for num in arr:
        if num % 2 == 0:
            even_numbers.append(num)
    return even_numbers

numbers = [1, 2, 3, 4, 5, 6]
even_numbers = find_even_numbers(numbers)
print(even_numbers)  # 出力: [2, 4, 6]
```

インデックス一つを返す探索とは異なり、一致するすべての値を取得します。

## 6. 検証

存在、不在、先頭、末尾、重複、空リストをテストします。二分探索には整列と効率のよいランダムアクセスが必要です。一回の照会だけでなくソートやインデックス構築を含む総コストを比較します。

## 参考資料

- [Python bisect](https://docs.python.org/3/library/bisect.html)
