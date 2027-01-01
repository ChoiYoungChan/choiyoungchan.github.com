---
layout: single
lang: ja
locale: ja-JP
title: "スタック：LIFO、push、pop、C#の実践例"
excerpt: "スタックの操作、アンダーフロー、Undo/Redo、探索への応用を学びます。"
description: "スタックの操作、アンダーフロー、Undo/Redo、探索への応用を学びます。"
permalink: /ja/data-structure/stack/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-09-23
last_modified_at: 2027-01-01
---

## スタックとは
スタックは積み重ねた皿のようにLIFO（後入先出）で動きます。pushは最上部への追加、popは最上部の削除、peekは削除せず参照します。中間の任意位置アクセスは抽象型としての操作に含まれません。

## 1. 特性とトレードオフ
固定配列や連結実装ならpush・popはO(1)、伸長可能な配列はリサイズがあるため償却O(1)です。配列方式は連続領域、連結方式はノード割り当てです。固定容量満杯でpushするとオーバーフロー、空でpopするとアンダーフローになり、動的方式は利用可能メモリ内で成長します。

## 2. C#の例
```csharp
using System;
using System.Collections.Generic;

var stack = new Stack<int>();
stack.Push(10); stack.Push(20); stack.Push(30);
Console.WriteLine(stack.Peek()); // 30
Console.WriteLine(stack.Pop()); // 30
foreach (int value in stack) Console.WriteLine(value); // 20,10
Console.WriteLine(stack.Count); // 2
stack.Clear();
Console.WriteLine(stack.TryPop(out _)); // False

static bool Balanced(string input)
{
    var opened = new Stack<char>();
    foreach (char ch in input)
    {
        if (ch is '(' or '[' or '{') opened.Push(ch);
        else if (ch is ')' or ']' or '}')
        {
            if (!opened.TryPop(out char start)) return false;
            if ((start, ch) is not (('(', ')') or ('[', ']') or ('{', '}')))
                return false;
        }
    }
    return opened.Count == 0;
}
Console.WriteLine(Balanced("([{}])")); // True
Console.WriteLine(Balanced("([)]")); // False
```
.NETはSystem.Collections.Genericの`Stack<T>`を標準提供しています。元の10,20,30ではpeek、popが30、列挙は20,10です。空のPeek・Popは例外、TryPeek・TryPopは成功フラグを返します。Clearは参照を解除し、内部バッファ容量はGC回収やトリムまで保持される場合があります。

2番目の例は括弧の対応をスタックで検証します。時間O(n)、最悪補助空間O(n)で、不一致と閉じ忘れを拒否します。

## 3. 用途
呼び出しスタックは関数や再帰の実行状態を管理します。抽象スタックもブラウザ履歴、Undo/Redo（通常2スタック）、深さ優先探索、シミュレーションの履歴復元に利用できます。プロセスのコールスタック枯渇はコンテナ満杯とは別です。空、1要素、繰り返しpush/pop、括弧不一致、深い入れ子を検証し、Undo履歴には件数・メモリ上限を設けます。
