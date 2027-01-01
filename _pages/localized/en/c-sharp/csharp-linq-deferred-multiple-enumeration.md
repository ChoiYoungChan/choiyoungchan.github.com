---
layout: single
lang: en
locale: en-US
title: "C# LINQ deferred execution: avoid accidental multiple enumeration"
excerpt: "Understand evaluation timing, materialization and database query repetition."
description: "Understand evaluation timing, materialization and database query repetition."
permalink: /en/c-sharp/csharp-linq-deferred-multiple-enumeration/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 00:02:41 +0900
last_modified_at: 2027-01-01
---

## Declaring a query does not evaluate it
LINQ Where and Select on IEnumerable typically execute lazily: the predicate and transformation run when enumeration occurs.
```csharp
var source = new List<int> { 1, 2, 3 };
var query = source.Where(x => x >= 2);
source.Add(4);

Console.WriteLine(string.Join(", ", query)); // 2, 3, 4
```
The query sees the source at enumeration rather than declaration time. This matters when data is mutable.

## 1. Repeated evaluation
```csharp
int calls = 0;
var filtered = Enumerable.Range(1, 5).Where(x =>
{
    calls++;
    return x % 2 == 0;
});

int count = filtered.Count();
int sum = filtered.Sum();

if (count != 2 || sum != 6 || calls != 10)
    throw new Exception("Unexpected enumeration");
```
Count and Sum each evaluate the predicate. Ten calls result from visiting five elements twice. Side effects such as external requests or logging may repeat too, so avoid side effects in query functions.

## 2. Materialize and reuse
```csharp
var snapshot = Enumerable.Range(1, 5)
    .Where(x => x % 2 == 0)
    .ToList();

int count = snapshot.Count;
int sum = snapshot.Sum();
```
ToList enumerates and stores results. For repeatedly queried small inputs this is reasonable. For millions of elements it can exhaust memory. If multiple aggregates can be computed in one pass, combine them without an auxiliary list. Note a list snapshot is shallow: referenced mutable objects can still change.

## 3. IQueryable versus IEnumerable
Entity Framework and similar `IQueryable<T>` providers can translate expression trees to database execution. CountAsync and ToListAsync may perform separate SQL requests. Inspect generated SQL, request counts, and returned rows; perform supported filters and aggregates on the server.

Calling ToList too early may move otherwise server-side filtering to application memory. Do not materialize everything simply to eliminate multiple enumeration. Check the provider's supported expressions.

## 4. Verification
Modify the source after creating a query and inspect the returned values. Count predicate invocations. In a real database log SQL count, returned rows and runtime; compare streaming and pagination for large data. IEnumerable may denote a repeatable array or a single-use stream. Document that consumption contract to preserve consistency and avoid redundant I/O.

## References

- [Microsoft Learn: Introduction to LINQ queries](https://learn.microsoft.com/en-us/dotnet/csharp/linq/get-started/introduction-to-linq-queries)
- [Microsoft Learn: CA1851 Possible multiple enumerations](https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/quality-rules/ca1851)
