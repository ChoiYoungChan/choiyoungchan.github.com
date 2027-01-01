---
layout: single
lang: ja
locale: ja-JP
title: "Python DictionaryとBool：キーと値、真偽値の基礎"
excerpt: "辞書の操作、JSONデータ、bool変換、制御フロー、現行Pythonの辞書順序を学びます。"
description: "辞書の操作、JSONデータ、bool変換、制御フロー、現行Pythonの辞書順序を学びます。"
permalink: /ja/python/dictionary-bool/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-09-07
last_modified_at: 2027-01-01 22:53:00 +0900
---

## Pythonの重要な二つの概念

辞書はキーによってデータを管理し、boolは真・偽の条件を表して処理の流れを制御します。どちらも基本的な要素です。

## 1. Dictionary：キーと値の対応

dictはキーから値への対応を管理します。ハッシュ可能なキーが十分分散していれば平均検索コストは定数です。Python 3.7以降は挿入順序を保証しますが、自動ソートされた集合ではありません。

### 辞書の生成と更新

```python
# 辞書を作成
my_dict = {"name": "John", "age": 30, "city": "New York"}

# 値にアクセス
print(my_dict["name"])  # 出力: John

# 値を更新
my_dict["age"] = 31

# 新しいキーと値の追加
my_dict["job"] = "Engineer"

# 値を削除
del my_dict["city"]

# 辞書全体を出力
print(my_dict)  # 出力: {'name': 'John', 'age': 31, 'job': 'Engineer'}
```

### 便利なメソッド

- keys()、values()、items()は動的なビューを返し、itemsを反復するとキーと値のタプルを取得できます。
- get(key, default)は値を返し、キーがなければ既定値を返します。
- update(other)はキーと値を追加・更新します。

```python
my_dict = {"name": "John", "age": 30}

print(my_dict.keys())  # 出力: dict_keys(['name', 'age'])
print(my_dict.values())  # 出力: dict_values(['John', 30])
print(my_dict.items())  # 出力: dict_items([('name', 'John'), ('age', 30)])

print(my_dict.get("city", "Unknown"))  # 出力: Unknown

my_dict.update({"city": "New York", "job": "Engineer"})
print(my_dict)  # 出力: {'name': 'John', 'age': 30, 'city': 'New York', 'job': 'Engineer'}
```

### 用途

設定ファイル、データレコード、JSONの処理に適しています。

```python
# 設定ファイルの例
config = {"host": "localhost", "port": 8080, "debug": True}

# DBレコード表現の例
user = {"id": 123, "name": "Alice", "email": "alice@example.com"}

# JSONデータ処理の例
import json

json_data = '{"name": "Bob", "age": 25}'
data = json.loads(json_data)
print(data["name"])  # 出力: Bob
```

キーはハッシュ可能かつ一意です。文字列、整数、ハッシュ可能な値のみからなるtupleを使えますがlistを含むtupleは不可です。既存キーを更新しても挿入順序は変わりません。ソート順に並べるならsorted()を明示します。存在しないキーへのd[key]はKeyErrorになります。

## 2. Boolと真偽値判定

boolはTrueまたはFalseを表し、条件文は値の真偽性を評価します。

### 生成と演算

```python
# Bool値を作成
is_true = True
is_false = False

# 比較演算
x = 10
y = 5
print(x > y)  # 出力: True
print(x == y)  # 出力: False

# 論理演算
print(is_true and is_false)  # 出力: False
print(is_true or is_false)  # 出力: True
print(not is_true)  # 出力: False
```

### 真偽値判定

False、None、数値のゼロ、空のコレクションと文字列は偽です。通常の非空値は真です。独自オブジェクトは__bool__や__len__で挙動を定義できます。

```python
print(bool(0))  # 出力: False
print(bool("Hello"))  # 出力: True
print(bool([]))  # 出力: False
print(bool([1, 2, 3]))  # 出力: True
```

### 条件文・ループ・関数への活用

```python
# 条件文の例
age = 20
if age >= 19:
    print("成人です。")
else:
    print("未成年です。")

# ループの例
count = 0
while count < 5:
    print(count)
    count += 1

# 関数の例
def is_even(number):
    return number % 2 == 0

print(is_even(4))  # 出力: True
print(is_even(7))  # 出力: False
```

年齢例の閾値はサンプルで、普遍的な法律ではありません。TrueとFalseは大文字小文字を区別します。==は値の比較、isは同一性を比較します。if condition == Trueよりif conditionを使うと自然です。bool("False")は非空文字列なのでTrueになります。ユーザー文字列は明示的に解釈しましょう。

## 3. 実践テスト

存在しないキーをgetと直接アクセスで取得し、その後キーを値0で追加してください。if data.get("key")では値が存在しない場合と偽として評価される正常値を区別できません。存在確認にはinを使います。

## 参考資料

- [Python組み込み型](https://docs.python.org/3/library/stdtypes.html)
