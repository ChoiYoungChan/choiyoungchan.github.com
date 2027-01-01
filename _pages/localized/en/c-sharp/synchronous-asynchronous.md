---
layout: single
lang: en
locale: en-US
title: "C# synchronous vs asynchronous execution with async and await"
excerpt: "Understand asynchronous I/O, Task completion, blocking and correct console application lifetime."
description: "Understand asynchronous I/O, Task completion, blocking and correct console application lifetime."
permalink: /en/c-sharp/synchronous-asynchronous/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-28
last_modified_at: 2027-01-01
---

## Synchronous and asynchronous execution
Synchronous execution waits for the current operation before moving to the next. Asynchronous execution allows the caller to do other work before waiting for a result. Asynchrony is not synonymous with parallelism: async I/O can release the thread while waiting without running two CPU tasks simultaneously. Large files, videos, SDK initialization, network operations and ordered dependent workflows benefit from explicit asynchronous contracts.

## 1. async and await
async permits await in a compatible method; await observes completion of an awaitable operation and may suspend before resuming. Return Task for work with no result and `Task<T>` for typed results. Avoid async void except event handlers, since callers cannot await its completion or normally observe exceptions through a Task.

## 2. Runnable console example
```csharp
using System;
using System.Threading;
using System.Threading.Tasks;

Console.WriteLine("Start asynchronous example");
Task pending = WorkAsync();
Console.WriteLine("Main can continue");
await pending; // keep program alive until completion
Console.WriteLine("All async work completed");

Console.WriteLine("Start synchronous example");
Thread.Sleep(1000);
Console.WriteLine("Main resumed after blocking");

static async Task WorkAsync()
{
    await Task.Delay(1000);
    Console.WriteLine("End WorkAsync");
}

static async Task<int> GetValueAsync()
{
    await Task.Delay(1000);
    return 1;
}
```
The asynchronous portion prints Main can continue before End WorkAsync; awaiting pending prevents the console program from exiting prematurely. The synchronous Sleep blocks the current thread. A call to Task.Delay(1000) without await does not block at all: it returns a timer-backed task. Do not confuse starting a delay with waiting for it.

## 3. Reliable use
Await a task if subsequent work depends on it. For independent operations consider Task.WhenAll, and propagate cancellation tokens for long-running work. Do not wrap I/O in Task.Run solely to make it asynchronous if native async APIs exist. In UI applications do not block on .Result or .Wait(), since synchronization-context interactions can cause deadlocks. C++ equivalents include [promise and future](https://choiyoungchan.github.io/cpp/synchronous-asynchronous/).

## 4. Verification
Check output ordering, intentionally throw from WorkAsync and verify the caller receives the exception. Measure elapsed time and UI responsiveness separately.
