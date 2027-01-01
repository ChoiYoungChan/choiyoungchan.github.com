---
layout: single
lang: en
locale: en-US
title: "C# LINQ guide: filtering, projection, set operations and pagination"
excerpt: "Explore common query operators, query syntax and evaluation pitfalls with runnable examples."
description: "Explore common query operators, query syntax and evaluation pitfalls with runnable examples."
permalink: /en/c-sharp/linq/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-02-17
last_modified_at: 2027-01-01
---

## Overview
Language Integrated Query (LINQ) provides consistent C# query syntax for collections, databases and XML. Standard operations filter, transform, sort, group and combine data. The type system provides compile-time checking, and both SQL-like query syntax and chained method syntax are available. They may improve readability, but not every complex query is efficient.

## 1. Query syntax versus methods
Import System.Linq, prepare a data source, and express the query. Both syntax styles can describe the same even-number filter; the compiler translates query syntax into calls to appropriate methods. The example includes all the original operations and corrects the SkipWhile illustration.
```csharp
using System;
using System.Linq;

int[] numbers = { 1,2,3,4,5,6,7,8,9,10 };
var method = numbers.Where(n => n % 2 == 0).OrderBy(n => n);
var query = from n in numbers where n % 2 == 0 orderby n select n;

Console.WriteLine(string.Join(", ", method)); // 2,4,6,8,10
Console.WriteLine(string.Join(", ", query));
Console.WriteLine(string.Join(", ", numbers.Select(n => n*n)));
foreach (var group in numbers.GroupBy(n => n % 2))
    Console.WriteLine($"{group.Key}: {string.Join(",", group)}");

Console.WriteLine(numbers.FirstOrDefault(n => n > 10)); // 0
Console.WriteLine(numbers.Reverse().First()); // 10
Console.WriteLine(string.Join(",", new[]{1,1,2}.Distinct())); // 1,2
Console.WriteLine(string.Join(",", new[]{1,2,3}.Except(new[]{2,3,4}))); // 1
Console.WriteLine(string.Join(",", new[]{1,2,3}.Intersect(new[]{2,3,4}))); // 2,3
Console.WriteLine(string.Join(",", new[]{1,2,3}.Union(new[]{2,3,4}))); // 1,2,3,4
Console.WriteLine(numbers.All(x => x > 0)); // True
Console.WriteLine(numbers.Any(x => x > 3)); // True
Console.WriteLine(numbers.Contains(3)); // True

var items = new[] { new Item(3, "banana"), new Item(5, "cat") };
Console.WriteLine(items.Contains(new Item(3, "banana"))); // True
foreach (var item in items.Select(x => new {x.Name, CodeAdd = x.Code+1}))
    Console.WriteLine(item);

var mix = new[]{10,20}.SelectMany(n => new[]{"cat","dog","donkey"},
    (number, animal) => new {number, animal});
foreach (var row in mix) Console.WriteLine(row);

Console.WriteLine(string.Join(",", numbers.Skip(2).Take(2))); // 3,4
Console.WriteLine(string.Join(",", numbers.SkipWhile(n => n < 3))); // 3..10
Console.WriteLine(string.Join(",", numbers.TakeWhile(n => n < 3))); // 1,2

record Item(int Code, string Name);
```

## 2. Operator guide
| Operator | Purpose |
|---|---|
| from / Where | Source and filtering |
| Select | Projection; anonymous types can shape results |
| OrderBy / GroupBy | Sort / group |
| FirstOrDefault | First match or default value |
| Reverse / Distinct | Reverse / remove duplicates |
| Except / Intersect / Union | Set difference / intersection / union |
| Any / All / Contains | Existence / universal test / membership |
| SelectMany | Flatten projected sequences or create combinations |
| Skip / Take | Skip prefix / take length |
| SkipWhile / TakeWhile | Skip or take only the initial run satisfying a predicate |

Equality-based operators use the default comparer or a supplied custom comparer. The record Item in the example provides value-based equality; for a regular class, supply an appropriate IEqualityComparer. SkipWhile stops skipping after the first false condition even if later values again satisfy it; TakeWhile likewise stops completely.

## 3. Practical cautions
Many LINQ operators execute lazily. ToList or ToArray materializes data immediately but allocates memory. Multiple enumeration may repeat computation or DB requests. IQueryable providers translate supported operations into remote queries; inspect generated SQL rather than assuming in-memory behavior. Check nulls at data boundaries. FirstOrDefault may return a valid ordinary value such as 0, so use an explicit absence contract if needed.

## 4. Verify
Test empty inputs (All on empty returns true), duplicate records, mutable sources and nonmatching filters. Measure query time, memory and remote request count on realistic data.
