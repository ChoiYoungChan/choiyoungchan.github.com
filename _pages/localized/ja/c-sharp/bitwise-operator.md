---
layout: single
lang: ja
locale: ja-JP
title: "C#ビット演算：マスク、Flags、シフト、コンパクトな状態表現"
excerpt: "AND、OR、XOR、NOT、シフトを符号付き整数や権限Flagsに適用します。"
description: "AND、OR、XOR、NOT、シフトを符号付き整数や権限Flagsに適用します。"
permalink: /ja/c-sharp/bitwise-operator/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2025-02-20
last_modified_at: 2027-01-01
---

## 概要
ビット演算は二進表現を直接操作します。固定幅の通信フィールド、フラグ、組み込み開発、コンパクトなメモリ状態に利用できます。複数の真偽値を1バイトに格納できますが、実際のメモリ削減量は表現方法に依存します。

## 1. 演算子
| 演算子 | 意味 |
|---|---|
| & | AND：両方1 |
| OR（縦棒） | どちらか1 |
| ^ | XOR：異なる場合1 |
| ~ | 各ビットの反転 |
| << | 左シフト |
| >> | 右シフト |

## 2. マスク、権限フラグ、コンパクトデータ
```csharp
using System;
int mask = 0b00000100; // third bit, zero-based index 2
int value = 0b00001010;
Console.WriteLine((value & mask) != 0); // False
value |= mask; // 0b00001110
value &= ~mask; // 0b00001010
value ^= mask; // toggle bit -> 0b00001110

Permissions permissions = Permissions.Read | Permissions.Write;
Console.WriteLine((permissions & Permissions.Read) != 0); // True
permissions |= Permissions.Execute;
permissions &= ~Permissions.Write;
Console.WriteLine(permissions); // Read, Execute

int n = 10;
Console.WriteLine(n << 1); // 20
Console.WriteLine(n >> 1); // 5

byte packed = 0;
packed |= 1 << 0;
packed |= 1 << 7;
Console.WriteLine(Convert.ToString(packed, 2)); // 10000001

[Flags]
enum Permissions { None=0, Read=1, Write=2, Execute=4, Delete=8 }
```
元のマスク0b00000100は0b00001010の0始まり添字2を調べます。設定前はFalseです。ORで設定、ANDと反転で解除、XORで切り替えます。各権限は異なる2の冪です。必要なフラグ全てを確認するには(flags & required) == requiredを使用し、単に!=0では一部一致もtrueになる点に注意します。

## 3. シフトと性能
正の整数では範囲内の左1シフトで2倍、右1シフトで2除算の切り下げになります。符号付き右シフトは符号ビットを伝搬し、-3 >> 1は-2、-3 / 2は-1です。符号なしでは動作が異なります。左シフトは上位ビットを捨て、自動的なオーバーフロー検査はありません。厳密な丸めや範囲検査には算術演算を使用します。コンパイラは2の冪の算術を最適化する場合があるため、可読性と実測を優先します。

## 4. 検証
0、最大幅、負の符号付き整数、各フラグ操作を確認します。AND、OR、XORはboolにも短絡なしで使用できます。外部権限データは許容ビットマスクで未知ビットを拒否し、通信・ファイル形式ではバイト順も明示してください。
