---
layout: single
lang: ja
locale: ja-JP
title: "Pythonリスト内包表記：変換・フィルタ・平坦化を簡潔に記述する"
excerpt: "リスト・辞書・集合内包表記、条件式、ジェネレータと性能のトレードオフを学びます。"
description: "リスト・辞書・集合内包表記、条件式、ジェネレータと性能のトレードオフを学びます。"
permalink: /ja/python/list-comprehension/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2025-02-06
last_modified_at: 2027-01-01 22:57:00 +0900
---

## 内包表記でコレクションを作成する

リスト内包表記は反復と任意のフィルタを一つの式にまとめます。明示的なappendループより読みやすく、実行コストが減る場合があります。

## 1. 文法

```text
[expression for item in iterable if condition]
```

expressionは出力要素を作り、iterableは入力を提供し、任意のconditionで入力を絞ります。

## 2. 基本例

### 二乗

```python
numbers = [1, 2, 3, 4, 5]
squared_numbers = [x ** 2 for x in numbers]
print(squared_numbers)  # 出力: [1, 4, 9, 16, 25]
```

### 偶数だけ抽出

```python
numbers = [1, 2, 3, 4, 5, 6]
even_numbers = [x for x in numbers if x % 2 == 0]
print(even_numbers)  # 出力: [2, 4, 6]
```

### 大文字へ変換

```python
words = ["apple", "banana", "cherry"]
upper_words = [word.upper() for word in words]
print(upper_words)  # 出力: ['APPLE', 'BANANA', 'CHERRY']
```

### ネストしたリストの平坦化

```python
matrix = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
flattened_matrix = [num for row in matrix for num in row]
print(flattened_matrix)  # 出力: [1, 2, 3, 4, 5, 6, 7, 8, 9]
```

for節の順序は通常のネストループと同じです。

## 3. さまざまな形式

### フィルタではなく条件による出力の選択

```python
numbers = [1, 2, 3, 4, 5]
result = ["偶数" if x % 2 == 0 else "奇数" for x in numbers]
print(result)  # 出力: ['奇数', '偶数', '奇数', '偶数', '奇数']
```

forの前のif/else式は出力値を選び、forの後のifは要素をフィルタします。

### 辞書内包表記

```python
numbers = [1, 2, 3, 4, 5]
squared_dict = {x: x ** 2 for x in numbers}
print(squared_dict)  # 出力: {1: 1, 2: 4, 3: 9, 4: 16, 5: 25}
```

### 集合内包表記

```python
numbers = [1, 2, 2, 3, 3, 3]
unique_numbers = {x for x in numbers}
print(unique_numbers)  # 出力: {1, 2, 3}
```

集合の表示順序は契約ではありません。

### ジェネレータ式

```python
numbers = [1, 2, 3, 4, 5]
squared_generator = (x ** 2 for x in numbers)
print(squared_generator)  # 出力: <generator object <genexpr> at 0x...>

for num in squared_generator:
    print(num)  # 出力: 1, 4, 9, 16, 25
```

ジェネレータのアドレスは実行ごとに異なり、消費して初めて値が得られます。

## 4. 性能とメモリ

```python
# 明示的なループ
result = []
for x in range(1000000):
    result.append(x ** 2)

# 別の実装
result = [x ** 2 for x in range(1000000)]
```

内包表記が速い場合もありますが、特定の負荷を測定します。変化しない計算は式の外に移動します。Generatorは全出力の保持を避け、一度消費したものを再利用できません。

## 5. 可読性

副作用のある複雑なネスト内包表記は避け、複数の判断があれば通常のループにします。同一入出力で測定し、合計だけが必要ならsum(x ** 2 for x in values)でリスト生成を省きます。

## 参考資料

- [Pythonリスト内包表記](https://docs.python.org/3/tutorial/datastructures.html#list-comprehensions)
