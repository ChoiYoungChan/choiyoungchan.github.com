---
layout: single
lang: ja
locale: ja-JP
title: "Pythonデータ型の基本：数値・文字列・コレクション・型変換"
excerpt: "数値、文字列、bool、None、コレクションと型変換を実行可能な例で理解します。"
description: "数値、文字列、bool、None、コレクションと型変換を実行可能な例で理解します。"
permalink: /ja/python/datatype/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-09-07
last_modified_at: 2027-01-01 22:53:00 +0900
---

## 問題に合ったデータ型の選択

Pythonの型は利用できる演算を決めます。ここでは代表的な型を分類し、短い例を実行して用途を理解します。

## 1. 基本データ型

### 数値型

intは整数、floatは3.14などの二進浮動小数点数、complexは1 + 2jなどの複素数を表します。

```python
a = 10
b = 3.14
c = 1 + 2j

print(type(a))  # 出力: <class 'int'>
print(type(b))  # 出力: <class 'float'>
print(type(c))  # 出力: <class 'complex'>
```

金額にはfloatが十進小数をすべて正確に表現できると仮定せず、Decimalや最小通貨単位の整数を検討します。

### 文字列

strは不変なUnicode文字列を表します。

```python
s = "Hello, Python!"
print(type(s))  # 出力: <class 'str'>
```

### 真偽値

boolはTrueまたはFalseを表します。

```python
is_true = True
is_false = False

print(type(is_true))  # 出力: <class 'bool'>
```

### NoneType

Noneは値がないことを表し、数値ゼロや空文字列とは異なります。

```python
x = None
print(type(x))  # 出力: <class 'NoneType'>
```

## 2. コレクション型

### List

listは順序があり可変なシーケンスです。

```python
my_list = [1, 2, 3, "hello"]
print(type(my_list))  # 出力: <class 'list'>
```

### Tuple

tupleは要素参照の変更ができない順序付きシーケンスです。

```python
my_tuple = (1, 2, 3, "hello")
print(type(my_tuple))  # 出力: <class 'tuple'>
```

内部に可変オブジェクトへの参照を含むことはできます。

### Dictionary

dictはハッシュ可能なキーと値を対応させ、現行Pythonでは挿入順序を保持します。

```python
my_dict = {"name": "John", "age": 30}
print(type(my_dict))  # 出力: <class 'dict'>
```

### Set

setはハッシュ可能で重複しない要素の集合であり、位置順序を定義しません。

```python
my_set = {1, 2, 3, "hello"}
print(type(my_set))  # 出力: <class 'set'>
```

空集合はset()で生成します。{}は空辞書です。

## 3. 型変換

int()、float()、str()、list()、tuple()、dict()、set()は入力が正しければ対応型を生成します。

```python
a = "10"
b = int(a)
print(type(b))  # 出力: <class 'int'>

c = 3.14
d = str(c)
print(type(d))  # 出力: <class 'str'>
```

変換は常に無損失ではありません。int(3.9)は3、set([1,1])は重複を失い、int("3.14")はValueErrorになります。dict()にはマッピングやキーと値のペアを反復できる値が必要です。サブタイプを含む判定にはisinstanceを利用し、入力境界で想定される失敗を扱います。

## 4. まとめと確認

変更可能な順序付きデータはlist、固定構造はtuple、キー付きレコードはdict、一意性はsetを使います。各入力をtype()で調べ、期待される変換をassertで確認しましょう。欠落値と正常な偽値の区別にはis Noneを用います。

## 参考資料

- [Python組み込み型](https://docs.python.org/3/library/stdtypes.html)
