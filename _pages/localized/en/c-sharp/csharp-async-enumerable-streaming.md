---
layout: single
lang: en
locale: en-US
title: "C# async streams: stream pages with IAsyncEnumerable, cancellation and cleanup"
excerpt: "Read asynchronous pages incrementally, cancel requests and dispose resources safely."
description: "Read asynchronous pages incrementally, cancel requests and dispose resources safely."
permalink: /en/c-sharp/csharp-async-enumerable-streaming/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01
---

## Why wait for every page before processing?
Imagine an external API returning 100 transactions per page. Collecting all records in a List delays the first result and increases memory consumption. `IAsyncEnumerable<T>` lets a consumer request items one by one from an asynchronous source.

## 1. Read asynchronous pages
The following .NET 8 console example simulates a predictable paginated API.
```csharp
using System.Runtime.CompilerServices;

static async IAsyncEnumerable<int> ReadPages(
    [EnumeratorCancellation] CancellationToken token = default)
{
    for (int page = 0; page < 3; page++)
    {
        await Task.Delay(50, token);
        var start = page * 4;
        for (int i = 0; i < 4; i++)
        {
            token.ThrowIfCancellationRequested();
            yield return start + i;
        }
    }
}

using var cts = new CancellationTokenSource();
int count = 0, sum = 0;
await foreach (var number in ReadPages(cts.Token))
{
    count++;
    sum += number;
    if (count == 5) break;
}
if (sum != 10) throw new Exception("Unexpected sum");
```
The iterator yields control at yield return and resumes when the consumer requests the next item. Since the iterator can await network I/O, no thread needs to block while waiting for the reply. Four items come from the first page and the fifth from the second; the sum is 0+1+2+3+4=10.

## 2. Cancellation and disposal
Pass CancellationToken into I/O calls and check it at long processing boundaries. EnumeratorCancellation enables an enumeration-supplied cancellation token to reach the iterator correctly. For an async stream supplied by a caller, use WithCancellation(token) when necessary.

The compiler arranges DisposeAsync when await foreach ends through completion, break or an exception. An iterator owning a file or connection should establish a clear resource lifetime using await using or try/finally; do not leave cleanup to the garbage collector. Breaking out of the loop is not the same thing as canceling detached background work.

## 3. Memory and throughput
`Task<List<T>>` normally builds the entire collection before returning. An incremental iterator can limit retained data to the current batch provided no code accumulates all the results. In this example pages are fetched serially, so slow responses can limit throughput. Introduce a bounded channel or small prefetch buffer only when measurements justify it; unlimited parallel prefetch defeats the memory advantage.

## 4. Production verification
Measure time to first item separately from total duration, check that no records are skipped or duplicated, confirm cancellation releases resources, and define retry and checkpoint behavior at page boundaries. Re-enumeration can repeat API calls; explicitly cache results or save a cursor if repeatability is necessary. Test cancellation before the first result and after a partially processed batch, and verify that retries from the saved cursor are idempotent.

## References

- [Microsoft Learn: Async streams](https://learn.microsoft.com/en-us/dotnet/csharp/asynchronous-programming/generate-consume-asynchronous-stream)
- [Microsoft Learn: IAsyncEnumerable<T>](https://learn.microsoft.com/en-us/dotnet/api/system.collections.generic.iasyncenumerable-1)
