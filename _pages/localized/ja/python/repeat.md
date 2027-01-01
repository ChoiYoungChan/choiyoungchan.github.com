---
layout: single
lang: ja
locale: ja-JP
title: "Pythonの繰り返し：for、while、itertools.repeat、リスト内包表記"
excerpt: "イテラブルの走査、条件ループ、値の反復、break・continue、内包表記を学びます。"
description: "イテラブルの走査、条件ループ、値の反復、break・continue、内包表記を学びます。"
permalink: /ja/python/repeat/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-09-07
last_modified_at: 2027-01-01 22:55:00 +0900
---

## 繰り返し作業を自動化する

Pythonには複数の繰り返し方法があります。反復可能なデータ、条件、固定値の繰り返しに合わせて選びます。

## 1. for：イテラブルを走査

```python
my_list = [1, 2, 3, 4, 5]

for item in my_list:
    print(item)
```

range()は全要素のリストを生成せず数値範囲を表します。

```python
for i in range(5):
    print(i)  # 0から4まで出力
```

## 2. while：条件が真の間繰り返す

```python
count = 0
while count < 5:
    print(count)
    count += 1
```

条件がいずれ変化するか、明示的な終了経路を用意します。そうしなければループが終わらない可能性があります。

## 3. itertools.repeat

repeat(value, count)は同じ値を指定回数返します。countを省略すると無限イテレータになります。

```python
import itertools

# 5を3回繰り返すイテレータ
repeated_values = itertools.repeat(5, 3)

for value in repeated_values:
    print(value)  # 5を3回出力

# 'hello'を無限に繰り返すイテレータ
infinite_repeater = itertools.repeat('hello')

# breakで繰り返しを制御
count = 0
for value in infinite_repeater:
    print(value)
    count += 1
    if count >= 3:
        break
```

メモリ効率がよい一方、独立したコピーではなく同じオブジェクトへの参照を繰り返します。回数制限なしにlist(repeat(value))を実行してはいけません。

## 4. breakとcontinue

breakは現在のループを終了し、continueは残りの処理を省略して次の反復へ進みます。

```python
for i in range(10):
    if i == 5:
        break  # iが5でループ終了
    print(i)

for i in range(10):
    if i % 2 == 0:
        continue  # 偶数をスキップ
    print(i)  # 奇数のみ出力
```

ネストしたループではbreakは最内側だけ終了します。

## 5. リスト内包表記

```python
squares = [x**2 for x in range(5)]
print(squares)  # [0, 1, 4, 9, 16]
```

条件を加えて値を選びます。

```python
even_squares = [x**2 for x in range(10) if x % 2 == 0]
print(even_squares)  # [0, 4, 16, 36, 64]
```

内包表記はリストを即座に生成し、ジェネレータ式は遅延評価で値を生成します。

## 6. 使い分けと検証

データ走査はfor、変化する条件による終了はwhile、値の遅延反復はrepeatを選びます。空の入力、回数ゼロ、途中終了を確認します。動作を十分理解せず反復中のコレクションを変更しないようにします。

## 参考資料

- [Python制御フロー](https://docs.python.org/3/tutorial/controlflow.html)
- [itertools.repeat](https://docs.python.org/3/library/itertools.html#itertools.repeat)
