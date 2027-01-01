---
layout: single
lang: ja
locale: ja-JP
title: "Python if・elif・else：条件分岐でプログラムの流れを制御する"
excerpt: "合否、偶奇、温度、簡易ログインを例に条件分岐を学びます。"
description: "合否、偶奇、温度、簡易ログインを例に条件分岐を学びます。"
permalink: /ja/python/ifelifelse/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-09-07
last_modified_at: 2027-01-01 22:55:00 +0900
---

## 条件に応じて実行するコードを選ぶ

if、elif、elseは条件の真偽に応じて実行するブロックを選択します。

## 1. if：単一の条件

```python
score = 80

if score >= 60:
    print("合格です。")
```

scoreが60以上なら出力し、偽なら何も実行しません。

## 2. else：条件が偽の場合

```python
score = 40

if score >= 60:
    print("合格です。")
else:
    print("不合格です。")
```

60未満なので不合格の分岐を実行します。

## 3. elif：複数条件

```python
score = 75

if score >= 90:
    print("A評価")
elif score >= 80:
    print("B評価")
elif score >= 70:
    print("C評価")
else:
    print("D評価")
```

最初に真になる分岐を実行します。75は80未満で70以上なのでC評価です。閾値を高い順に検査します。

## 4. 活用例

### 偶数・奇数

```python
num = int(input("整数を入力してください："))

if num % 2 == 0:
    print("偶数です。")
else:
    print("奇数です。")
```

### 温度

```python
temperature = float(input("温度を入力してください："))

if temperature >= 30:
    print("暑すぎます！")
elif temperature >= 20:
    print("快適な天気です。")
else:
    print("少し寒いです。")
```

### ログインのデモ

```python
username = input("ユーザー名を入力してください：")
password = input("パスワードを入力してください：")

if username == "admin" and password == "1234":
    print("ログイン成功！")
elif username == "admin":
    print("パスワードが違います。")
else:
    print("未登録のユーザーです。")
```

これは分岐の学習例であり本番認証ではありません。パスワードをハードコードしたり、ユーザーの存在有無を漏らしたりしてはいけません。本番はソルト付きパスワードハッシュと共通の失敗応答を用います。

## 5. 注意点

インデントでブロックを区別します。elifはifまたはelifの後に、任意のelseは最後に一度のみ置きます。条件は真偽性によって評価されるので空文字列はFalseとして扱われます。独立したifは複数実行され得ますが、if/elif/elseは最大一つです。

## 6. 練習

評価の境界59、60、69、70、79、80、89、90を試し、閾値と等しい場合も確認します。無効な入力があり得るならtry/except ValueErrorで数値変換を処理します。

## 参考資料

- [Python制御フロー](https://docs.python.org/3/tutorial/controlflow.html)
