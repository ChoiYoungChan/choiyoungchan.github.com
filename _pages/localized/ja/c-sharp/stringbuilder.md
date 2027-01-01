---
layout: single
lang: ja
locale: ja-JP
title: "C# StringBuilder：繰り返し文字列編集を効率化"
excerpt: "Append、Insert、Remove、Replaceと割り当て量の測定方法を解説します。"
description: "Append、Insert、Remove、Replaceと割り当て量の測定方法を解説します。"
permalink: /ja/c-sharp/stringbuilder/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2024-09-07
last_modified_at: 2027-01-01
---

## 概要
C#のstringは不変です。繰り返し連結すると多くの中間文字列を割り当て・コピーしてGC負荷が増えます。StringBuilderは可変な文字バッファを提供し、必要に応じて拡張します。Appendごとに最終文字列を新規生成する必要がありませんが、割り当てが一切ないわけではありません。

## 1. 編集と容量
| メソッド | 意味 |
|---|---|
| Append / AppendLine | 文字列の追加、改行付き追加 |
| Insert | 指定位置へ挿入 |
| Remove | 指定範囲の削除 |
| Replace | 文字・文字列の置換 |
| ToString | stringへ変換 |
```csharp
using System;
using System.Text;

var sb = new StringBuilder("Hello");
sb.Append(", World!");
Console.WriteLine(sb); // Hello, World!
sb.Insert(5, " C#");
Console.WriteLine(sb); // Hello C#, World!
sb.Remove(5, 3);
Console.WriteLine(sb); // Hello, World!
sb.Replace("World", "C# Programming");
Console.WriteLine(sb);
sb.AppendLine();
sb.AppendLine("This is a new line.");
Console.WriteLine(sb);

var withCapacity = new StringBuilder(100);
Console.WriteLine(withCapacity.Capacity); // 100
var withMaximum = new StringBuilder(10, 50);
Console.WriteLine(withMaximum.MaxCapacity); // 50
```
元の例の編集操作を再現します。最終長が概算できる場合、初期容量で拡張を減らせます。MaxCapacityを外部入力のセキュリティ上限にせず、別途長さを検証してください。

## 2. 繰り返し連結の測定
```csharp
using System;
using System.Diagnostics;
using System.Text;

const int iterations = 10_000;
static string Concatenate(int count)
{
    string text = "";
    for (int i = 0; i < count; i++) text += "a";
    return text;
}
static string Build(int count)
{
    var builder = new StringBuilder(count);
    for (int i = 0; i < count; i++) builder.Append('a');
    return builder.ToString();
}

// Warm-up the code paths and compare equal final strings.
_ = Concatenate(10);
_ = Build(10);
var sw = Stopwatch.StartNew();
long before = GC.GetAllocatedBytesForCurrentThread();
string a = Concatenate(iterations);
long allocationA = GC.GetAllocatedBytesForCurrentThread() - before;
sw.Stop();
Console.WriteLine($"Concatenate: {sw.Elapsed.TotalMilliseconds:F2}ms, {allocationA} B");
sw.Restart();
before = GC.GetAllocatedBytesForCurrentThread();
string b = Build(iterations);
long allocationB = GC.GetAllocatedBytesForCurrentThread() - before;
sw.Stop();
Console.WriteLine($"Builder: {sw.Elapsed.TotalMilliseconds:F2}ms, {allocationB} B");
if (a != b) throw new Exception("Different output");
```
Releaseビルドで繰り返し測定し、厳密な統計にはBenchmarkDotNetを検討します。StringBuilder側もToStringまで測定し出力一致を確認します。1文字ずつ連結するとコピー総量が二次的に増加し得ますが、適切な容量の可変バッファでは最終長にほぼ比例します。短い固定連結はコンパイラの最適化があり、実測で判断します。

## 3. 応用
ログ行、レポート、動的な本文生成に適します。ただしJSONなど構造化形式は専用シリアライザ、HTMLは適切なエスケープを利用します。可変オブジェクトで共有変更はスレッドセーフではありません。空・大規模・Unicode入力、不正な編集位置を検証します。
