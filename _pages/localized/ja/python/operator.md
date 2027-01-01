---
layout: single
lang: ja
locale: ja-JP
title: "Python演算子一覧：算術・比較・論理・ビット演算と優先順位"
excerpt: "Pythonの主要な演算子を例で学び、優先順位と同一性に関する注意点を整理します。"
description: "Pythonの主要な演算子を例で学び、優先順位と同一性に関する注意点を整理します。"
permalink: /ja/python/operator/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2025-01-11
last_modified_at: 2027-01-01 22:53:00 +0900
---

## Python演算子の実践ガイド

演算子は値同士の計算や関係を表現します。算術、比較、論理、代入、ビット演算、所属、同一性、優先順位を例で整理します。

## 1. 算術演算子

+は加算、-は減算、*は乗算、/は除算、//は床除算、%は剰余、**は累乗です。

```python
a = 10
b = 3

print(a + b)  # 出力: 13
print(a - b)  # 出力: 7
print(a * b)  # 出力: 30
print(a / b)  # 出力: 3.3333333333333335
print(a // b) # 出力: 3
print(a % b)  # 出力: 1
print(a ** b) # 出力: 1000
```

整数でも/はfloatを返します。//は負の無限大方向へ丸めるので-7 // 3は-3です。

## 2. 比較演算子

==と!=は等価・不等価、>と<は順序、>=と<=は等しい場合を含む比較です。

```python
a = 10
b = 5

print(a == b)  # 出力: False
print(a != b)  # 出力: True
print(a > b)   # 出力: True
print(a < b)   # 出力: False
print(a >= b)  # 出力: True
print(a <= b)  # 出力: False
```

Pythonは1 <= x < 10のような連結比較もサポートします。

## 3. 論理演算子

andは左側が真なら右側を評価し、orは左側が偽なら右側を評価します。notは真偽値を反転します。

```python
a = True
b = False

print(a and b)  # 出力: False
print(a or b)   # 出力: True
print(not a)   # 出力: False
```

notとは異なりandとorは必ずしもboolを返さず、オペランドを返します。[] or [1]は[1]になります。

## 4. 代入

=は名前の束縛、+=、-=、*=、/=、//=、%=、**=は演算と代入を組み合わせます。

```python
a = 10
a += 5  # a = a + 5
print(a)  # 出力: 15

a -= 3  # a = a - 3
print(a)  # 出力: 12

a *= 2  # a = a * 2
print(a)  # 出力: 24

a /= 4  # a = a / 4
print(a)  # 出力: 6.0
```

可変オブジェクトへの累算代入は新しいオブジェクトを作らず既存オブジェクトを変更する場合があります。

## 5. ビット演算子

&はAND、|はOR、^はXOR、~は補数、<<は左シフト、>>は右シフトです。

```python
a = 10  # 2進数： 1010
b = 3   # 2進数： 0011

print(a & b)  # 出力: 2 (2進数： 0010)
print(a | b)  # 出力: 11 (2進数： 1011)
print(a ^ b)  # 出力: 9 (2進数： 1001)
print(~a)   # 出力: -11 (~a == -a - 1)
print(a << 1) # 出力: 20 (2進数： 10100)
print(a >> 1) # 出力: 5 (2進数： 0101)
```

Pythonのビット演算では負の整数を無限長の符号付き2の補数のように扱います。フラグには1 << positionを使ったビットマスクが便利です。

## 6. 所属（membership）演算子

inは値の存在、not inは存在しないことを検査します。

```python
my_list = [1, 2, 3, 4, 5]

print(3 in my_list)     # 出力: True
print(6 not in my_list) # 出力: True
```

辞書ではキーの存在を、文字列では部分文字列の存在を調べます。

## 7. 同一性演算子

isは二つの名前が同じオブジェクトを示すか、is notはその否定を調べます。

```python
a = [1, 2, 3]
b = a
c = [1, 2, 3]

print(a is b)     # 出力: True
print(a is c)     # 出力: False
print(a is not c) # 出力: True
```

a == cはTrueですがa is cはFalseです。Noneの判定にはis None、値の比較には==を使います。

## 8. 優先順位

主な式の優先順位は高い順に次のとおりです。

1. 括弧、関数呼び出し、添字など
2. **（右結合、単項演算子との関係に注意）
3. 単項+、-、~
4. *、/、//、%、@
5. +、-
6. <<、>>
7. &
8. ^
9. |
10. 比較、in/not in、is/is not
11. not
12. and
13. or

=や+=などの代入文はこの式の優先順位に含まれません。条件式、lambda、:=などもあります。複雑な式は括弧で明確にしましょう。

## 9. 練習

-2 ** 2、(-2) ** 2、2 ** -1の値を予測して実行します。等しい二つのリストの等価性と同一性を比較し、x != 0 and 10 / x > 1の短絡評価がゼロ除算を防ぐことを確認します。

## 参考資料

- [Python演算子の優先順位](https://docs.python.org/3/reference/expressions.html#operator-precedence)
