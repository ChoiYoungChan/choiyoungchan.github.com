---
layout: single
lang: ja
locale: ja-JP
title: "Python map()：一つ以上のイテラブルの遅延変換"
excerpt: "map、自作関数、lambdaでデータの変換・結合・抽出を行い、内包表記と比較します。"
description: "map、自作関数、lambdaでデータの変換・結合・抽出を行い、内包表記と比較します。"
permalink: /ja/python/map/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-09-07
last_modified_at: 2027-01-01 22:57:00 +0900
---

## mapの役割

map(function, iterable, ...)は一つ以上のイテラブルの各要素に関数を適用します。Python 3では遅延評価するイテレータを返します。結果の保存が必要な場合にのみlistやtupleへ変換します。

## 1. 基本例

### 各要素の二乗

```python
numbers = [1, 2, 3, 4, 5]
squared_numbers = list(map(lambda x: x ** 2, numbers))
print(squared_numbers)  # 出力: [1, 4, 9, 16, 25]
```

### 対応する要素を加算

```python
list1 = [1, 2, 3]
list2 = [4, 5, 6]
summed_list = list(map(lambda x, y: x + y, list1, list2))
print(summed_list)  # 出力: [5, 7, 9]
```

複数入力では通常最短のイテラブルで停止します。長さを一致させる必要があれば事前検証するかPython 3.10以降のzip(strict=True)を使います。

### 文字列を整数へ

```python
str_numbers = ["1", "2", "3", "4", "5"]
int_numbers = list(map(int, str_numbers))
print(int_numbers)  # 出力: [1, 2, 3, 4, 5]
```

不正値はmap生成時でなく消費時にValueErrorになります。

## 2. 活用

### 名前付き関数

```python
def multiply_by_two(x):
    return x * 2

numbers = [1, 2, 3, 4, 5]
multiplied_numbers = list(map(multiply_by_two, numbers))
print(multiplied_numbers)  # 出力: [2, 4, 6, 8, 10]
```

### 条件式

```python
numbers = [1, 2, 3, 4, 5]
result = list(map(lambda x: "偶数" if x % 2 == 0 else "奇数", numbers))
print(result)  # 出力: ['奇数', '偶数', '奇数', '偶数', '奇数']
```

### レコードから項目を抽出

```python
data = [{"name": "Alice", "age": 25}, {"name": "Bob", "age": 30}, {"name": "Charlie", "age": 35}]
names = list(map(lambda x: x["name"], data))
print(names)  # 出力: ['Alice', 'Bob', 'Charlie']
```

キー欠落はKeyErrorになるので、欠落値の方針を明示します。

## 3. 内包表記との比較

mapはイテレータを、リスト内包表記はリストを返します。内包表記は式を、mapは関数を受け取ります。zipを使えば内包表記も複数シーケンスを扱えます。

```python
assert [a + b for a, b in zip([1, 2], [3, 4])] == [4, 6]
```

ジェネレータ式はmapと同じく遅延評価です。一方が常に高速と仮定せず、読みやすい記法を選びます。

## 4. 練習

一つのmapを二度消費すると二回目は空リストになります。不正な整数文字列や長さの異なる入力も検証します。複雑な変換は名前付き関数と単体テストで管理しましょう。

## 参考資料

- [Python map](https://docs.python.org/3/library/functions.html#map)
