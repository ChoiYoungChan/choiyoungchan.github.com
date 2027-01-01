---
layout: single
lang: en
locale: en-US
title: "Arrays: contiguous storage, constant-time indexing and fixed capacity"
excerpt: "Understand arrays, dynamic lists and memory trade-offs with a C# example."
description: "Understand arrays, dynamic lists and memory trade-offs with a C# example."
permalink: /en/data-structure/array/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-09-23
last_modified_at: 2027-01-01
---

## What is an array?
An array stores elements of one type in an ordered fixed-length region, like numbered seats. In C# ordinary single-dimensional arrays use contiguous element slots: value types are stored directly, while reference-type slots point to objects elsewhere. The address relationship enables direct random access by index, independent of the number of preceding elements.

## 1. Strengths and limits
| Operation | Typical complexity |
|---|---|
| Read/write by index | O(1) |
| Scan unsorted values | O(n) |
| Binary search on sorted data | O(log n) |
| Shift elements for middle insertion/deletion | O(n) |
| Storage | O(n) |

Contiguous layout is simple and often cache-friendly, but fixed capacity requires sizing upfront. Excess allocation wastes space. A middle deletion may require moving entries if dense ordering is needed; replacing a slot itself is constant-time.

## 2. C# example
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
The five slots contain 10 through 50; index 2 returns 30. foreach has existed since early C#, not only C# 9. `List<int>` uses a growable underlying array and tracks Count separately from Capacity. Appending is amortized O(1), with occasional O(n) copying when growing.

## 3. Uses and memory management
Arrays store student/product records, image pixels, matrices, game positions and velocities. For fixed numeric grids they are natural; use lists for changing counts, maps for key lookup. Validate all indices and avoid excessive allocations. Managed C# arrays are garbage collected once unreachable, unlike manually allocated C++ arrays which require ownership-aware cleanup.

## 4. Verify
Check empty arrays, first and last index, out-of-bounds operations and growing a list past initial capacity. Compare sequential and random access in realistic workloads.
