---
layout: single
lang: ja
locale: ja-JP
title: "Python関数：定義、戻り値、引数、コードの再利用"
excerpt: "関数定義、呼び出し、既定・可変引数、lambdaと再利用可能な計算を学びます。"
description: "関数定義、呼び出し、既定・可変引数、lambdaと再利用可能な計算を学びます。"
permalink: /ja/python/functun/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-09-07
last_modified_at: 2027-01-01 22:55:00 +0900
---

## 関数を使う理由

関数は特定の振る舞いをまとめ、入力を受け取り、結果を返せます。重複を減らし、可読性を高め、モジュール化やテストの単位を明確にします。

## 1. 定義と呼び出し

def、名前、括弧、コロン、インデントした本体で定義します。

```python
def greet(name):
    """挨拶を出力する。"""
    print(f"こんにちは、{name}さん！")
```

引数を括弧に入れて呼び出します。

```python
greet("Alice")  # 出力: こんにちは、Aliceさん！
greet("Bob")    # 出力: こんにちは、Bobさん！
```

## 2. パラメータと戻り値

パラメータは定義の括弧内の名前です。returnは結果を呼び出し側へ返し、明示的な戻り値がなければNoneになります。

```python
def add(a, b):
    """二つの数を加算する。"""
    return a + b

result = add(3, 5)
print(result)  # 出力: 8
```

```python
def multiply(a, b):
    """二つの数を乗算する。"""
    return a * b

result = multiply(4, 6)
print(result)  # 出力: 24
```

## 3. デフォルト値

```python
def power(base, exponent=2):
    """baseのexponent乗を計算する。"""
    return base ** exponent

print(power(3))    # 出力: 9 (3の2乗)
print(power(3, 3)) # 出力: 27 (3の3乗)
```

呼び出しごとに別のオブジェクトが必要なら可変なデフォルト値は避けます。

## 4. 可変引数

*argsは追加の位置引数のタプル、**kwargsは追加のキーワード引数の辞書です。

```python
def sum_all(*args):
    """すべての引数の合計を求める。"""
    total = 0
    for num in args:
        total += num
    return total

print(sum_all(1, 2, 3))     # 出力: 6
print(sum_all(1, 2, 3, 4))  # 出力: 10
```

```python
def print_info(**kwargs):
    """キーワード引数を表示する。"""
    for key, value in kwargs.items():
        print(f"{key}: {value}")

print_info(name="John", age=30, city="New York")
```

## 5. Lambda

```python
add = lambda x, y: x + y
print(add(5, 7))  # 出力: 12
```

単一式の関数の例です。名前付きで再利用するなら通常はdefを使います。

## 6. 実用関数

### 電卓

```python
def calculate(a, b, operator):
    """四則演算を行う。"""
    if operator == "+":
        return a + b
    elif operator == "-":
        return a - b
    elif operator == "*":
        return a * b
    elif operator == "/":
        return a / b
    else:
        raise ValueError("不正な演算子")

print(calculate(10, 5, "+"))  # 出力: 15
```

不正な演算子は例外にすると正常時の戻り値が数値で統一されます。ゼロ除算でも例外が発生するので呼び出し側で処理します。

### 文字列の反転

```python
def reverse_string(s):
    """文字列を反転する。"""
    return s[::-1]

print(reverse_string("hello"))  # 出力: olleh
```

ステップ-1のスライスはコードポイントを反転します。複雑なUnicode書記素クラスタの反転とは異なります。

## 7. 練習

電卓のすべての演算子、不正演算子、ゼロ除算をテストします。print()は出力、returnは呼び出し側への値の受け渡しであることを区別し、各関数の責務を明確にします。

## 参考資料

- [Python関数](https://docs.python.org/3/tutorial/controlflow.html#defining-functions)
