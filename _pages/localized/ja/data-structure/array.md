---
layout: single
lang: ja
locale: ja-JP
title: "配列：連続メモリ、定数時間の添字アクセスと固定長"
excerpt: "C#の実例から配列と動的リスト、メモリ・計算量の違いを理解します。"
description: "C#の実例から配列と動的リスト、メモリ・計算量の違いを理解します。"
permalink: /ja/data-structure/array/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-09-23
last_modified_at: 2027-01-01
---

## 配列とは
配列は同一型の要素を順序付きの固定長領域に格納します。番号付き座席のように添字で参照できます。C#の一般的な1次元配列は要素スロットが連続しています。値型は直接格納、参照型は別のオブジェクトへの参照を格納します。位置を計算できるため前方要素数に依存しないランダムアクセスが可能です。

## 1. 長所と制約
| 操作 | 計算量 |
|---|---|
| 添字で読み書き | O(1) |
| 未整列値を探索 | O(n) |
| 整列済みを二分探索 | O(log n) |
| 中間挿入・削除の移動 | O(n) |
| 保存空間 | O(n) |

連続配置で単純かつキャッシュ効率が良い一方、固定長のため初期サイズを決め、過剰確保を避けます。順序を詰める中間削除は移動が必要ですが、スロットの置換自体は定数時間です。

## 2. C#の例
```csharp
using System;
using System.Collections.Generic;

int[] myArray = new int[5];
for (int i = 0; i < myArray.Length; i++)
    myArray[i] = (i + 1) * 10;

Console.WriteLine($"myArray[2]: {myArray[2]}"); // 30
Console.WriteLine($"Length: {myArray.Length}"); // 5
for (int i = 0; i < myArray.Length; i++)
    Console.WriteLine($"myArray[{i}]: {myArray[i]}");
foreach (int value in myArray) Console.WriteLine(value);

var myList = new List<int>(3) {10, 20, 30};
Console.WriteLine(myList[1]); // 20
Console.WriteLine(myList.Count); // 3
myList.Add(40);
Console.WriteLine(myList.Count); // 4
```
5スロットに10から50を格納し、添字2は30を返します。foreachはC# 9以前から利用可能です。`List<int>`は伸長可能な内部配列で、CountとCapacityを分けて管理します。末尾追加は償却O(1)ですが拡張時にO(n)のコピーが発生します。

## 3. 用途とメモリ管理
学生・商品一覧、画像画素、行列、ゲームの位置・速度などに利用します。固定数値グリッドには配列、変動する件数にはリスト、キー検索にはマップが適します。添字境界を確認し、過剰な確保を避けます。C#の管理配列は到達不能になるとGC対象になり、手動確保したC++配列とは所有権管理が異なります。

## 4. 検証
空配列、最初・最後の添字、範囲外、初期容量を超えるList追加を確認します。実データ量で逐次アクセスとランダムアクセスを比較します。
