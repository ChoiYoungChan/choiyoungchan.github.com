---
layout: single
lang: en
locale: en-US
title: "C# tuples: return multiple values with Tuple and ValueTuple"
excerpt: "Compare classic System.Tuple and modern tuple syntax, with a C# collection example."
description: "Compare classic System.Tuple and modern tuple syntax, with a C# collection example."
permalink: /en/c-sharp/tuple/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-04-05
last_modified_at: 2027-01-01
---

## What is a tuple?
A tuple groups several values of possibly different types without creating a separate named type. C# 7 introduced value-tuple syntax, alongside the older System.Tuple class. Multiple return values can also be represented by out parameters (not available on async methods), a dedicated class or struct, or a dynamic anonymous object. Dynamic bypasses static type checks; for meaningful business data a named record or class may still be preferable.

## 1. Store tuples in a list
Traditional `List<Tuple<int,string,string>`> stores Item1, Item2 and Item3 in a reference object. C# value tuples allow meaningful field names and deconstruction. Both versions below generate the four rows from the original example.
```csharp
using System;
using System.Collections.Generic;

var legacy = new List<Tuple<int, string, string>>();
for (int i = 1; i <= 4; i++)
    legacy.Add(Tuple.Create(i, $"result{i}.Title", $"result{i}.Text"));
foreach (var row in legacy)
    Console.WriteLine($"{row.Item1} : {row.Item2} : {row.Item3}");

var modern = new List<(int Id, string Title, string Text)>();
for (int i = 1; i <= 4; i++)
    modern.Add((i, $"result{i}.Title", $"result{i}.Text"));

foreach (var (id, title, text) in modern)
    Console.WriteLine($"{id} : {title} : {text}");
```
![Console output of the tuple list](https://user-images.githubusercontent.com/40765022/161709496-5f458e90-5f68-4c8a-9da5-2787ce7d5aff.png)
The output contains 1 : result1.Title : result1.Text through row 4. The screenshot shows the classic version.

## 2. Return several values
```csharp
static (int Min, int Max) Bounds(int a, int b)
    => (Math.Min(a, b), Math.Max(a, b));

// In the calling method:
var (min, max) = Bounds(8, 3);
Console.WriteLine($"{min}, {max}"); // 3, 8
```
Tuple fields are accessed by name or positional ItemN; deconstruction assigns values to local variables. ValueTuple is a value type, whereas System.Tuple is a reference type. Performance depends on copying, boxing and allocation patterns, so do not assume every tuple is faster.

## 3. Choose the right contract
Use tuples for small local results, out parameters for Try methods, and named public models for durable API contracts or domain validation. Async methods can return `Task<(int, string)>` rather than out parameters. Test both elements and avoid positional mixups, especially where fields share the same type.
