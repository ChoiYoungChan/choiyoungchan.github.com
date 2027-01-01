---
layout: single
lang: ja
locale: ja-JP
title: "Python ListとTuple：順序付きデータと可変性を理解する"
excerpt: "リスト・タプルの操作例、構造の不変性、ハッシュ可能性と使い分けを学びます。"
description: "リスト・タプルの操作例、構造の不変性、ハッシュ可能性と使い分けを学びます。"
permalink: /ja/python/list-tuple/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-09-07
last_modified_at: 2027-01-01 22:53:00 +0900
---

## Pythonの順序付きコレクション

listもtupleも要素の順序を維持し、異なる型を含められます。変更すべき集合にはlist、参照の並びを固定したい場合にはtupleを使います。

## 1. List：可変なシーケンス

### 生成と基本操作

```python
# リストを作成
my_list = [1, 2, 3, "hello", True]

# インデックスアクセス
print(my_list[0])  # 出力: 1
print(my_list[-1]) # 出力: True

# 要素の変更
my_list[1] = 10
print(my_list) # 出力: [1, 10, 3, "hello", True]

# 要素の追加
my_list.append(5)
print(my_list) # 出力: [1, 10, 3, "hello", True, 5]

# 要素の削除
del my_list[3]
print(my_list) # 出力: [1, 10, 3, True, 5]
```

### 便利なメソッド

- append(x)：末尾に追加。insert(i,x)：位置を指定して挿入。
- remove(x)：最初に一致した値を削除。
- pop(i)：要素を削除して返す（既定は末尾）。
- index(x)：最初に一致したインデックス。
- count(x)：等しい要素の個数。
- sort()とreverse()：元のリストを変更。

```python
my_list = [3, 1, 4, 1, 5, 9, 2]

my_list.sort()
print(my_list) # 出力: [1, 1, 2, 3, 4, 5, 9]

my_list.reverse()
print(my_list) # 出力: [9, 5, 4, 3, 2, 1, 1]
```

sort()はNoneを返します。新しいリストならsorted(values)を使います。

### Listの代表的な用途

順序付きデータの保存・管理、forでの走査、関数への引数や変換結果の返却です。

```python
# ループの例
my_list = [1, 2, 3, 4, 5]
for item in my_list:
    print(item)

# 関数の例
def get_even_numbers(numbers):
    even_numbers = []
    for number in numbers:
        if number % 2 == 0:
            even_numbers.append(number)
    return even_numbers

my_list = [1, 2, 3, 4, 5, 6]
even_numbers = get_even_numbers(my_list)
print(even_numbers) # 出力: [2, 4, 6]
```

リスト内包表記でも簡潔に記述できます：[n for n in numbers if n % 2 == 0]。

## 2. Tuple：固定長の順序付きシーケンス

### 生成とアクセス

```python
# タプルを作成
my_tuple = (1, 2, 3, "hello", True)

# インデックスアクセス
print(my_tuple[0])  # 出力: 1
print(my_tuple[-1]) # 出力: True

# タプルの要素の変更・追加・削除はできません。
# my_tuple[1] = 10 (エラーになる)
```

単一要素のtupleには(1,)のようにカンマが必要で、(1)は整数です。参照の入れ替えはできませんが、参照先の可変オブジェクトは変更可能な場合があります。

### メソッド

index(x)とcount(x)は便利な参照用メソッドです。

```python
my_tuple = (1, 2, 3, 1, 5)

print(my_tuple.index(3))  # 出力: 2
print(my_tuple.count(1))  # 出力: 2
```

### Tupleの用途

固定構造のデータ、関数の複数戻り値、全要素がハッシュ可能な場合の辞書キーに利用できます。

```python
# 関数の例
def get_coordinates():
    return (37.5665, 126.9780) # ソウルの座標

coordinates = get_coordinates()
print(coordinates) # 出力: (37.5665, 126.9780)
```

listを含むtupleはハッシュ可能ではなく辞書キーにできません。

## 3. 比較

| 特徴 | list | tuple |
|---|---|---|
| 可変性 | 可変 | 参照を固定 |
| 記法 | [] | (,) |
| 追加・削除・代入 | 可能 | 不可 |
| メモリ | CPythonでは比較的大きい | 比較的小さい傾向 |
| 速度 | 操作によって異なる | 操作によって異なる |

tupleが常に高速とは限りません。対象の操作とデータサイズで測定してください。

## 4. まとめと確認

動的に増減する結果の収集にはlist、固定構造にはtupleを使いましょう。b = aは同一リストへの参照、b = a.copy()は浅いコピーであることを試し、ネストしたデータの深いコピーとの差を確認します。

## 参考資料

- [Pythonシーケンス型](https://docs.python.org/3/library/stdtypes.html#sequence-types-list-tuple-range)
