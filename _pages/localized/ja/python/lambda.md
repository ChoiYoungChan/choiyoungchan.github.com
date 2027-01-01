---
layout: single
lang: ja
locale: ja-JP
title: "Python lambda関数：map・filter・sortedと簡潔な式"
excerpt: "匿名の単一式関数で計算、変換、条件、ソートキーを指定します。"
description: "匿名の単一式関数で計算、変換、条件、ソートキーを指定します。"
permalink: /ja/python/lambda/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-09-07
last_modified_at: 2027-01-01 22:55:00 +0900
---

## lambdaとは

lambdaは単一の式から匿名関数を生成します。短い処理を他の関数に渡すときに便利です。

## 1. 文法

```text
lambda parameters: expression
```

式の値が戻り値になります。括弧内で複数行に記述できても本体は単一の式でなければなりません。

## 2. 例

### 加算

```python
add = lambda x, y: x + y
print(add(3, 5))  # 出力: 8
```

### 二乗

```python
square = lambda x: x ** 2
print(square(4))  # 出力: 16
```

### 文字列の結合

```python
combine = lambda s1, s2: s1 + " " + s2
print(combine("Hello", "World"))  # 出力: Hello World
```

名前へlambdaを代入するのは文法の説明に便利ですが、再利用する名前付き関数には通常defが適します。

## 3. 高階関数で利用

### map()

mapは各要素へ関数を遅延適用します。

```python
numbers = [1, 2, 3, 4, 5]
squared_numbers = list(map(lambda x: x ** 2, numbers))
print(squared_numbers)  # 出力: [1, 4, 9, 16, 25]
```

### filter()

filterは述語が真になる要素だけを残すイテレータを返します。

```python
numbers = [1, 2, 3, 4, 5, 6]
even_numbers = list(filter(lambda x: x % 2 == 0, numbers))
print(even_numbers)  # 出力: [2, 4, 6]
```

### sorted()

key関数は比較キーを取り出し、sortedは新しいリストを作ります。

```python
students = [("Alice", 80), ("Bob", 90), ("Charlie", 70)]
sorted_students = sorted(students, key=lambda student: student[1])
print(sorted_students)  # 出力: [('Charlie', 70), ('Alice', 80), ('Bob', 90)]
```

単純な例は内包表記でも同様に明快に書けます。

## 4. 重要な注意：遅延束縛

```python
funcs = [lambda i=i: i for i in range(3)]
assert [f() for f in funcs] == [0, 1, 2]
```

iをデフォルト引数として取り込むとその時点の値を保持します。指定しないとクロージャがいずれもループの最後の束縛を参照する場合があります。

## 5. まとめ

複雑な処理や名前付きのロジックにはdef、読みやすい短いコールバックにはlambdaを使います。複数のキーが等しいソートでPythonの安定性も検証しましょう。

## 参考資料

- [Python lambda式](https://docs.python.org/3/reference/expressions.html#lambdas)
