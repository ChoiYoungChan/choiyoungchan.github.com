---
layout: single
lang: en
locale: en-US
title: "Dynamic programming in C#: memoization, tabulation and Fibonacci"
excerpt: "Recognize repeated subproblems and implement top-down and bottom-up DP correctly."
description: "Recognize repeated subproblems and implement top-down and bottom-up DP correctly."
permalink: /en/c-sharp/dynamic_programming/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-09-05
last_modified_at: 2027-01-01
---

## What is dynamic programming?
DP breaks a problem into states, solves subproblems and reuses their results. Plain recursion may repeat the same subproblem exponentially. Memoization and tabulation eliminate redundant work where states overlap.

For optimization problems, optimal substructure means that an optimal solution can be constructed using suitable optimal subsolutions. It does not mean every instance has the same answer irrespective of problem size. Define sufficient state to preserve constraints and dependencies.

## 1. DP versus divide and conquer
Divide and conquer commonly splits into independent subproblems and combines results, as with merge sort. DP is particularly useful when subproblems overlap. First identify states, then derive a recurrence, initialize base cases, choose memoization or tabulation, and implement in dependency order.

## 2. Fibonacci in three ways
F(0)=0, F(1)=1, F(n)=F(n-1)+F(n-2). Naive recursion repeats calls, top-down caches each n, and bottom-up fills an array in increasing order.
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
All three produce 55 for n=10. The naive version takes exponential time; both DP versions run in O(n) time with O(n) additional state (top-down also uses the call stack). Only two previous Fibonacci values are necessary, so an iterative rolling solution can reduce auxiliary memory to O(1).

## 3. Verification
Test n=0,1,2,10 and the 64-bit upper boundary n=92. Compare the two DP methods for random small n; avoid timing the slow recursive function on large n. For more complex DP problems identify impossible states explicitly and ensure the update order does not use values not yet computed.
