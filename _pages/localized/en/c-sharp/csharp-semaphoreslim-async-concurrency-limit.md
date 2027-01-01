---
layout: single
lang: en
locale: en-US
title: "Limit concurrent asynchronous operations with C# SemaphoreSlim"
excerpt: "Use WaitAsync and finally to bound active requests, handle cancellation, and distinguish concurrency from rate limits."
description: "Use WaitAsync and finally to bound active requests, handle cancellation, and distinguish concurrency from rate limits."
permalink: /en/c-sharp/csharp-semaphoreslim-async-concurrency-limit/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 11:00:18 +0900
last_modified_at: 2027-01-01 11:00:18 +0900
---

## What happens when hundreds of requests start at once?

Task.WhenAll waits for tasks, but it does not limit the connections a server must handle. SemaphoreSlim bounds the number of operations active at one time.

## 1. A concurrency-limiting example

```csharp
using System;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;

using var gate = new SemaphoreSlim(2, 2);
using var cts = new CancellationTokenSource();

async Task<int> WorkAsync(int n, CancellationToken token)
{
    await gate.WaitAsync(token);
    try
    {
        await Task.Delay(100, token);
        return n * n;
    }
    finally { gate.Release(); }
}

var results = await Task.WhenAll(
    Enumerable.Range(1, 4).Select(n => WorkAsync(n, cts.Token)));
Console.WriteLine(string.Join(", ", results));
```

Each operation enters the try block only after WaitAsync succeeds. Cancellation while waiting does not release an unacquired slot. Task.WhenAll waits for all operations; this example runs four tasks with at most two active and returns 1, 4, 9, 16.

## 2. Why finally matters

Return the slot even when the operation throws. Otherwise, subsequent tasks may wait forever. Conversely, placing WaitAsync inside the try and always releasing in finally can return a slot that was never acquired.

## 3. Concurrency isn't a request-per-second limit

Two concurrent requests does not mean two requests per second. If each finishes in 10 ms, many more requests can complete within a second. Use a separate time-based limiter for an API's per-second quota.

Creating every pending Task at once consumes memory. Consider a channel or worker pool for large inputs, and dispose the semaphore only after all calls have finished.

## References

- [Microsoft Learn: SemaphoreSlim.WaitAsync](https://learn.microsoft.com/dotnet/api/system.threading.semaphoreslim.waitasync)
- [C# channels and backpressure (Korean)](/c-sharp/csharp-bounded-channel-backpressure/)
