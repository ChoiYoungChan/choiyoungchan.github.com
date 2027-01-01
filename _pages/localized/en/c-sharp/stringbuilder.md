---
layout: single
lang: en
locale: en-US
title: "C# StringBuilder: efficient repeated string modification"
excerpt: "Use Append, Insert, Remove, Replace and measure allocation costs fairly."
description: "Use Append, Insert, Remove, Replace and measure allocation costs fairly."
permalink: /en/c-sharp/stringbuilder/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-09-07
last_modified_at: 2027-01-01
---

## Overview
C# strings are immutable. Repeated concatenation can allocate and copy many intermediate strings, increasing GC pressure. StringBuilder provides mutable character storage and grows its internal buffers when needed. It avoids constructing a new final string for every append, but is not allocation-free.

## 1. Editing and capacity
| Method | Meaning |
|---|---|
| Append / AppendLine | Add characters, optionally a newline |
| Insert | Insert at a position |
| Remove | Remove a range |
| Replace | Substitute characters or substrings |
| ToString | Convert the contents into a string |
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
The example reproduces the original transformations. Initial capacity can reduce buffer expansion when the final length is approximately known. MaxCapacity is not a reliable user-input security limit; validate lengths independently.

## 2. Benchmark repeated concatenation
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
Run a Release build, repeat measurements and consider BenchmarkDotNet for robust statistics. Include ToString in the builder timing and verify equal outputs. Repeated one-character concatenation can approach quadratic copied-character volume, while appending into adequately sized mutable storage scales approximately with final length. Small fixed concatenations may already be optimized by the compiler; profiling tells which path matters.

## 3. Practical applications
Use StringBuilder for repeated generation of log lines, reports or dynamic payloads, but use proper JSON serializers or HTML escaping when assembling structured formats. It is mutable and not thread-safe for shared mutation. Test empty, large and Unicode input as well as invalid edit indices.
