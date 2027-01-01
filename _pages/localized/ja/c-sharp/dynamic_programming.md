---
layout: single
lang: ja
locale: ja-JP
title: "C#の動的計画法：メモ化、表埋め、フィボナッチ数列"
excerpt: "重複部分問題を見極め、トップダウン・ボトムアップDPを正しく実装します。"
description: "重複部分問題を見極め、トップダウン・ボトムアップDPを正しく実装します。"
permalink: /ja/c-sharp/dynamic_programming/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2023-09-05
last_modified_at: 2027-01-01
---

## 動的計画法とは
DPは問題を状態に分割し、部分問題を解いてその結果を再利用します。単純な再帰は同じ部分問題を指数的に繰り返す場合があります。重複状態をメモ化・表埋めすることで重複計算を削減できます。

最適化問題における最適部分構造とは、適切な部分問題の最適解から全体の最適解を構成できることです。問題サイズにかかわらず解が同じという意味ではありません。制約と依存関係を保存できる十分な状態を定義します。

## 1. DPと分割統治
分割統治はマージソートのように独立した部分問題に分けて解を合成する場合が多く、DPは部分問題が重複する場合に有効です。状態を見つけ、漸化式を導き、初期状態を定義し、メモ化または表埋めを選び、依存順序で実装します。

## 2. 3方式のフィボナッチ数列
F(0)=0、F(1)=1、F(n)=F(n-1)+F(n-2)です。単純再帰は呼び出しが重複し、トップダウンはnごとの結果をキャッシュ、ボトムアップは小さい状態から配列を埋めます。
```csharp
using System;
using System.Collections.Generic;

static long Naive(int n) => n <= 1 ? n : Naive(n - 1) + Naive(n - 2);

// Restrict to the range safely representable with long.
static long TopDown(int n)
{
    if (n < 0 || n > 92) throw new ArgumentOutOfRangeException(nameof(n));
    var memo = new Dictionary<int, long> { [0] = 0, [1] = 1 };
    long Solve(int i)
    {
        if (memo.TryGetValue(i, out long result)) return result;
        return memo[i] = checked(Solve(i - 1) + Solve(i - 2));
    }
    return Solve(n);
}

static long BottomUp(int n)
{
    if (n < 0 || n > 92) throw new ArgumentOutOfRangeException(nameof(n));
    if (n <= 1) return n;
    var dp = new long[n + 1];
    dp[1] = 1;
    for (int i = 2; i <= n; i++)
        dp[i] = checked(dp[i - 1] + dp[i - 2]);
    return dp[n];
}

Console.WriteLine(Naive(10)); // 55
Console.WriteLine(TopDown(10)); // 55
Console.WriteLine(BottomUp(10)); // 55
```
n=10ではすべて55を返します。単純再帰は指数時間、DP2方式はO(n)時間、O(n)補助状態です（トップダウンは呼び出しスタックも必要）。フィボナッチは直前2値だけで更新できるので、反復で補助空間O(1)にもできます。

## 3. 検証
n=0、1、2、10、64ビット整数上限内のn=92を確認します。小さいランダムnでDP方式を比較し、大きいnで単純再帰を実行しないようにします。複雑なDPでは不可能状態を明示し、未計算の値を参照しない更新順序を設計します。
