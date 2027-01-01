---
layout: single
lang: ja
locale: ja-JP
title: "Python関数のパラメータ：複数引数、*args、**kwargs、デフォルト値"
excerpt: "二つ・三つの引数、可変引数、デフォルト値の扱いを学びます。"
description: "二つ・三つの引数、可変引数、デフォルト値の扱いを学びます。"
permalink: /ja/python/twothreeparam/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-09-07
last_modified_at: 2027-01-01 22:55:00 +0900
---

## パラメータによって関数を再利用可能にする

パラメータは関数が受け取る入力の定義で、引数は呼び出し時に実際に渡す値です。

## 1. 二つ・三つのパラメータ

### 二つ

```python
def add(a, b):
    """二つの数を加算する。"""
    return a + b

result = add(5, 3)
print(result)  # 出力: 8
```

### 三つ

```python
def calculate_average(a, b, c):
    """三つの数の平均を求める。"""
    return (a + b + c) / 3

average = calculate_average(10, 20, 30)
print(average)  # 出力: 20.0
```

意味のある名前を指定し、引数の個数と順序を合わせます。

## 2. 可変引数

### *args

*argsは追加の位置引数をタプルとして受け取ります。

```python
def sum_all(*args):
    """すべての引数の合計を求める。"""
    total = 0
    for num in args:
        total += num
    return total

result1 = sum_all(1, 2, 3)
result2 = sum_all(1, 2, 3, 4, 5)
print(result1)  # 出力: 6
print(result2)  # 出力: 15
```

空のタプルも許可され、この関数は引数なしで0を返します。

### **kwargs

**kwargsは追加の名前付き引数を辞書として受け取ります。

```python
def print_info(**kwargs):
    """キーワード引数を表示する。"""
    for key, value in kwargs.items():
        print(f"{key}: {value}")

print_info(name="John", age=30, city="New York")
```

キーは引数名、値は任意のオブジェクトです。インターフェースが固定なら明示的なパラメータや文書化した名前を選びます。

## 3. デフォルト値

```python
def greet(name, message="こんにちは！"):
    """挨拶を出力する。"""
    print(f"{name}さん、{message}")

greet("Alice")  # 出力: Aliceさん、こんにちは！
greet("Bob", "はじめまして！")  # 出力: Bobさん、はじめまして！
```

第二引数を省略した場合のみ既定のmessageが使われます。デフォルト値は関数定義時に評価されるため、可変リストを指定すると呼び出し間で共有されます。

```python
def add_tag(tag, tags=None):
    if tags is None:
        tags = []
    tags.append(tag)
    return tags

assert add_tag("a") == ["a"]
assert add_tag("b") == ["b"]
```

## 4. 順序と型契約

/より前の位置専用、位置またはキーワード、可変位置引数、*より後ろのキーワード専用、可変キーワード引数があります。位置パラメータは必須の後にデフォルト付きが続きます。型ヒントは理解と静的解析を助けますが、実行時の型を強制しません。

## 5. 練習

calculate_averageをキーワードで呼び、sum_all(*[1, 2, 3])やprint_info(**{"name": "Alice"})も試します。必須引数がないとどうなるか確認し、曖昧な設定にはキーワード専用引数を使います。

## 参考資料

- [Python関数定義](https://docs.python.org/3/tutorial/controlflow.html#defining-functions)
