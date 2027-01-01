---
layout: single
lang: ja
locale: ja-JP
title: "Pythonの入力と出力：対話型プログラム・文字列整形・ファイル出力"
excerpt: "入力変換、複数値入力、print整形、ファイル出力、電卓と入力検証を練習します。"
description: "入力変換、複数値入力、print整形、ファイル出力、電卓と入力検証を練習します。"
permalink: /ja/python/input-output/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-09-07
last_modified_at: 2027-01-01 22:53:00 +0900
---

## 対話型Pythonプログラム

入力は利用者のデータを受け取り、出力は処理結果を表示します。入力の型変換、読みやすい出力、小さな対話型プログラムを学びます。

## 1. 入力を受け取る

### input()関数

組み込みのinput()は一行を文字列として読み、末尾の改行を取り除きます。

```python
name = input("名前を入力してください：")
print("こんにちは、" + name + "さん！")
```

### 型変換

数値を受け取る際は戻り値の文字列を変換します。不正な数値ではValueErrorになります。

```python
age = int(input("年齢を入力してください："))
print("来年は" + str(age + 1) + "歳です。")
```

### 複数値の入力

split()は空白区切りで分割します。二つの変数に展開するなら要素がちょうど二つ必要です。

```python
a, b = input("二つの数値を空白区切りで入力してください：").split()
a = int(a)
b = int(b)
print("二数の和：", a + b)
```

## 2. 結果を出力する

### print()関数

値をカンマで区切って渡せます。既定では半角スペースで分離します。

```python
print("Hello, World!")
print("名前：", name, "年齢：", age)
```

### 文字列整形

Python 3.6以降のf-stringは文字列へ値を埋め込めます。

```python
print(f"名前： {name}, 年齢： {age}")
```

format()メソッドも利用できます。

```python
print("名前： {}, 年齢： {}".format(name, age))
```

### ファイルへの出力

```python
with open("output.txt", "w", encoding="utf-8") as f:
    print("Hello, File!", file=f)
```

with文は例外が起きてもファイルを閉じます。"w"は既存ファイルを切り詰めるため、追記には"a"を使います。

## 3. 入出力の活用

### 例外処理を追加した電卓

```python
try:
    num1 = float(input("最初の数値を入力してください："))
    operator = input("演算子を入力してください（+, -, *, /）：").strip()
    num2 = float(input("二番目の数値を入力してください："))
    if operator == "+":
        result = num1 + num2
    elif operator == "-":
        result = num1 - num2
    elif operator == "*":
        result = num1 * num2
    elif operator == "/":
        result = num1 / num2
    else:
        raise ValueError("不正な演算子です")
    print("結果：", result)
except (ValueError, ZeroDivisionError) as exc:
    print("計算エラー：", exc)
```

元の例の無条件の除算を改善し、ゼロ除算と不正数値も説明付きで処理します。10 / 2と10 / 0を試しましょう。

### ユーザー情報の入力・出力

```python
name = input("名前を入力してください：")
age = int(input("年齢を入力してください："))
city = input("居住都市を入力してください：")

print(f"利用者情報： 名前={name}, 年齢={age}, 都市={city}")
```

## 4. まとめ

inputは文字列を返し、printは値を表示します。整形を使って文字列に値を組み込みます。入力境界で検証し、分かりやすいエラーを返し、ファイルの文字コードを明示してください。

## 参考資料

- [Python組み込み関数：inputとprint](https://docs.python.org/3/library/functions.html)
