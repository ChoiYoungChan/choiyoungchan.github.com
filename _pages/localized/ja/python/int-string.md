---
layout: single
lang: ja
locale: ja-JP
title: "Python intとstr：整数と文字列の基本から実践まで"
excerpt: "整数演算、文字列のインデックス、メソッド、テキスト処理と落とし穴を実行可能な例で学びます。"
description: "整数演算、文字列のインデックス、メソッド、テキスト処理と落とし穴を実行可能な例で学びます。"
permalink: /ja/python/int-string/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2025-01-11
last_modified_at: 2027-01-01 22:53:00 +0900
---

## Pythonの基本的な二つのデータ型

Pythonには多様なデータ型があります。intとstrは最も基礎的な型です。整数は正確な整数値を、文字列はUnicodeテキストを表します。例を通して演算と制限を学びます。

## 1. 整数（int）

intは正、負、ゼロの整数を表します。Pythonの整数は任意精度ですが、実際にはメモリと計算コストの制約があります。

### 1.1 生成と基本演算

```python
# 整数を作成
a = 10
b = -5
c = 0

# 基本演算
print(a + b)  # 出力: 5
print(a - b)  # 出力: 15
print(a * b)  # 出力: -50
print(a / b)  # 出力: -2.0 (除算結果はfloat)
print(a // b) # 出力: -2 (床除算)
print(a % b)  # 出力: 0 (剰余)
print(a ** 2) # 出力: 100 (累乗)
```

整数同士でも/の結果はfloatです。//は0方向の切り捨てではなく負の無限大方向への床除算です。例えば-7 // 3は-3、-7 % 3は2になります。ゼロ除算はZeroDivisionErrorを発生させます。

### 1.2 便利な関数

- abs(x)：絶対値。
- pow(x, y)：xのy乗。
- divmod(x, y)：商と剰余をタプルで返す。

```python
a = -10
print(abs(a))  # 出力: 10

print(pow(2, 3))  # 出力: 8

print(divmod(10, 3))  # 出力: (3, 1)
```

### 1.3 整数の用途

算術計算、ループ回数の制御、シーケンスのインデックスなどに活用します。

```python
# ループの例
for i in range(5):
    print(i)

# インデックスの例
my_list = [10, 20, 30]
print(my_list[0])  # 出力: 10
```

大きな整数ではビット長に応じて計算時間とメモリを消費する点に注意します。

## 2. 文字列（str）

Pythonの文字列型はstrで、Unicodeコードポイントの不変なシーケンスです。単一引用符または二重引用符で生成します。

### 2.1 演算とインデックス

```python
# 文字列を作成
s1 = 'Hello'
s2 = "World"

# 文字列の連結
print(s1 + s2)  # 出力: HelloWorld

# 文字列の繰り返し
print(s1 * 3)  # 出力: HelloHelloHello

# 文字列の長さ
print(len(s1))  # 出力: 5

# 文字列のインデックス
print(s1[0])  # 出力: H
print(s1[-1]) # 出力: o

# スライス
print(s1[1:4]) # 出力: ell
```

負のインデックスは末尾から数えます。スライスは終了インデックスを含みません。範囲外のアクセスはIndexErrorです。len()はコードポイント数を返し、表示上の文字数やUTF-8バイト数とは異なることがあります。

### 2.2 よく使うメソッド

- upper()/lower()：大文字・小文字に変換。
- strip()：両端の空白を削除。
- split(sep)：分割したリストを返す。
- find(sub)：最初の位置、なければ-1を返す。
- replace(old, new)：置換した新しい文字列を返す。

```python
s = "  Hello, World!  "
print(s.upper())  # 出力:   HELLO, WORLD!
print(s.strip())  # 出力: Hello, World!
print(s.split(","))  # 出力: ['  Hello', ' World!  ']
print(s.find("World"))  # 出力: 9
print(s.replace("World", "Python")) # 出力: Hello, Python!
```

置換後も前後の空白は残ります。これらのメソッドは元の文字列を変更しません。

### 2.3 ユーザー入力とファイル操作

```python
# ユーザー入力の例
name = input("名前を入力してください：")
print("こんにちは、" + name + "さん！")

# ファイル入出力の例
with open("test.txt", "w", encoding="utf-8") as f:
    f.write("Hello, World!")

with open("test.txt", "r", encoding="utf-8") as f:
    content = f.read()
    print(content)
```

多数の文字列を連結する場合はリストに集めて"".join(parts)を使います。整形にはf-stringが便利です。交換用のテキストファイルでは文字コードを明示します。

## 3. データに合った型を選ぶ

個数や整数演算が必要ならintを使い、先頭ゼロが意味を持つ郵便番号や識別子は文字列のまま扱います。inputをint()で変換する際は不正値を考慮し、必要に応じてValueErrorを捕捉します。

## 参考資料

- [Python組み込み型](https://docs.python.org/3/library/stdtypes.html)
