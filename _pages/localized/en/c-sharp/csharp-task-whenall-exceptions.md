---
layout: single
lang: en
locale: en-US
title: "C# Task.WhenAll exceptions: inspect every parallel failure"
excerpt: "Inspect AggregateException, distinguish cancellation and retain useful partial results."
description: "Inspect AggregateException, distinguish cancellation and retain useful partial results."
permalink: /en/c-sharp/csharp-task-whenall-exceptions/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 00:35:12 +0900
last_modified_at: 2027-01-01
---

## Why parallel failures may appear to be one error
Task.WhenAll waits until all supplied tasks complete. If one or more fault, the returned task is faulted and stores their exceptions; logging only the exception propagated by await can lose the other causes.

## 1. Inspect all failures
```csharp
using System;
using System.Threading.Tasks;

static async Task<int> FailAsync(string message)
{
    await Task.Delay(10);
    throw new InvalidOperationException(message);
}

var tasks = new[]
{
    FailAsync("item A failed"),
    FailAsync("item B failed"),
    Task.FromResult(7)
};

var combined = Task.WhenAll(tasks);

try
{
    int[] results = await combined;
    Console.WriteLine(string.Join(", ", results));
}
catch (Exception ex)
{
    Console.WriteLine($"await exception: {ex.Message}");
    if (combined.Exception is AggregateException all)
    {
        foreach (var error in all.Flatten().InnerExceptions)
            Console.WriteLine(error.Message);
    }
}
```
Await propagates one exception, but combined.Exception exposes the aggregate of failed tasks. Do not depend on which exception is propagated first.

## 2. Preserve meaningful partial successes
If the work items are independent, inspect each task status or map expected errors to explicit job outcomes instead of discarding successful results.
```csharp
record JobResult(string Id, bool Success, string? Error);

static async Task<JobResult> TryJob(string id, Func<Task> job)
{
    try
    {
        await job();
        return new JobResult(id, true, null);
    }
    catch (HttpRequestException ex)
    {
        return new JobResult(id, false, ex.Message);
    }
}
```
This handles only expected HTTP failures. Converting every exception to success conceals faults and prevents useful retries. Keep cancellation distinct unless the caller contract explicitly requires otherwise. Correlate errors with job IDs and avoid leaking sensitive request contents into logs.

## 3. Distinguish success, failure and cancellation
When every task succeeds, results are ordered by input task order, not completion time. Any faulted task makes WhenAll faulted; with no faults and at least one cancelled task it is cancelled.

WhenAll does not automatically cancel sibling tasks after one fails. For early interruption, use a shared cancellation token, request cancellation intentionally and still wait for all tasks to finish their cleanup.

## 4. Test the real outcomes
Test three successful tasks, two faults plus one success, and cancellation with no faults. Verify all failures are recorded, partial successes are recoverable and re-execution does not double-charge or duplicate storage. Trace total duration as well as success rate and distinguish the unit that failed.

## References

- [Microsoft Learn: Task.WhenAll](https://learn.microsoft.com/en-us/dotnet/api/system.threading.tasks.task.whenall)
- [Microsoft Learn: Exception handling (TPL)](https://learn.microsoft.com/en-us/dotnet/standard/parallel-programming/exception-handling-task-parallel-library)
