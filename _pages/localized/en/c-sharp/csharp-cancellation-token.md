---
layout: single
lang: en
locale: en-US
title: "CancellationToken in C#: cooperative cancellation and async timeouts"
excerpt: "Understand CancellationTokenSource, cooperative cancellation and linked timeout tokens."
description: "Understand CancellationTokenSource, cooperative cancellation and linked timeout tokens."
permalink: /en/c-sharp/csharp-cancellation-token/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01
---

## Cancel an asynchronous operation
When users close a screen or click Cancel during a download, background work may keep running. Forcefully stopping a thread can leave unfinished state. .NET supports cooperative cancellation: code observes and responds to a cancellation request.

## 1. Source versus token
| Member | Responsibility |
| --- | --- |
| CancellationTokenSource | Issues tokens and requests cancellation |
| CancellationToken | Carries and checks the signal |
| Cancel() | Requests cancellation |
| CancelAfter() | Schedules a cancellation |
| ThrowIfCancellationRequested() | Throws when cancellation was requested |

Cancel does not forcibly stop all tasks; pass tokens to cancellable operations and check them at appropriate boundaries.

## 2. Cancel after 650ms
Place this in Program.cs in a .NET console application.
```csharp
using System;
using System.Threading;
using System.Threading.Tasks;

using var cts = new CancellationTokenSource();
cts.CancelAfter(TimeSpan.FromMilliseconds(650));

try
{
    await ProcessAsync(cts.Token);
    Console.WriteLine("Completed");
}
catch (OperationCanceledException) when (cts.IsCancellationRequested)
{
    Console.WriteLine("Cancelled");
}

static async Task ProcessAsync(CancellationToken token)
{
    for (int step = 1; step <= 5; step++)
    {
        token.ThrowIfCancellationRequested();
        await Task.Delay(200, token);
        Console.WriteLine($"{step} step Completed");
    }
}
```
```bash
dotnet new console -n CancelExample
cd CancelExample
# After saving the example in Program.cs
dotnet run
```
Normally one to three steps complete at 200ms intervals before cancellation, though scheduling affects the result. Task.Delay(200, token) notices the request during the wait; omitting the token postpones observation until the next check.

## 3. Add an HTTP request deadline
Reuse the caller's HttpClient and link its user cancellation token to a 5-second deadline.
```csharp
using System;
using System.Net.Http;
using System.Threading;
using System.Threading.Tasks;

static async Task<string> DownloadAsync(
    HttpClient client, string url, CancellationToken userToken)
{
    using var timeout = CancellationTokenSource
        .CreateLinkedTokenSource(userToken);
    timeout.CancelAfter(TimeSpan.FromSeconds(5));

    return await client.GetStringAsync(url, timeout.Token);
}
```
Either signal cancels the linked token. If the UI must distinguish user cancellation from timeout, inspect the original user token separately. Dispose the linked source with using.

## 4. Common mistakes and tests
Pass the token to each async layer. Distinguish cancellation from a failure, and a cancellation request from completed cancellation. A cancelled payment, order or file mutation does not automatically undo already committed side effects; use transactions or compensating actions when needed. Test an already-cancelled token, cancellation during delay, and successful completion before the deadline. Treat a cancellation exception as expected only when the relevant cancellation signal was actually set.

## References

- [Microsoft Learn: Cancellation in managed threads](https://learn.microsoft.com/en-us/dotnet/standard/threading/cancellation-in-managed-threads)
- [Microsoft Learn: Task.Delay](https://learn.microsoft.com/en-us/dotnet/api/system.threading.tasks.task.delay)
