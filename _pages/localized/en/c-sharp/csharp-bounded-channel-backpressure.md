---
layout: single
lang: en
locale: en-US
title: "C# bounded Channels: asynchronous job queues and backpressure"
excerpt: "Decouple producers and consumers using bounded channels, cancellation and orderly completion."
description: "Decouple producers and consumers using bounded channels, cancellation and orderly completion."
permalink: /en/c-sharp/csharp-bounded-channel-backpressure/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01
---

## When requests arrive faster than workers can process them
A converter receives 20 jobs each second but completes only eight. An unbounded queue grows by approximately 12 jobs each second. More RAM merely delays exhaustion. Backpressure controls admission by making producers wait or rejecting work when capacity is reached. .NET `Channel<T>` provides a thread-safe async queue.

## 1. Implement a bounded channel
This .NET 8 example uses two concurrent consumers and capacity five.
```csharp
using System.Threading.Channels;

var channel = Channel.CreateBounded<int>(
    new BoundedChannelOptions(5)
    {
        FullMode = BoundedChannelFullMode.Wait,
        SingleWriter = true,
        SingleReader = false
    });

using var cts = new CancellationTokenSource();

async Task WorkerAsync(int workerId, CancellationToken token)
{
    await foreach (var job in channel.Reader.ReadAllAsync(token))
    {
        Console.WriteLine($"worker {workerId}: job {job}");
        // Simulate a file conversion or external API call
        await Task.Delay(100, token);
    }
}

var workers = new[]
{
    WorkerAsync(1, cts.Token),
    WorkerAsync(2, cts.Token)
};

try
{
    for (int i = 1; i <= 20; i++)
        await channel.Writer.WriteAsync(i, cts.Token);
}
finally
{
    channel.Writer.TryComplete();
}

await Task.WhenAll(workers);
```
WriteAsync asynchronously waits when the queue is full. TryComplete signals that no more work will arrive; consumers can drain outstanding jobs before normal completion. The queue holds at most five waiting jobs, in addition to the two currently being processed.

## 2. Full-queue policies
| Mode | Action | Suitable use |
| --- | --- | --- |
| Wait | Wait for space | File jobs that cannot be lost |
| DropOldest | Discard oldest queued job | UI state where only the newest matters |
| DropNewest | Discard newest already queued job | Selected real-time events |
| DropWrite | Discard incoming job | Loss-tolerant telemetry |

Do not use drop modes casually for payments or mail. A memory-only queue does not survive process termination; use persistent storage and idempotency keys when restart durability matters.

## 3. Failure and cancellation
Real workers may encounter file or API failures. Record unsuccessful jobs and apply bounded retries, or cancel the entire pipeline if a fatal worker exits. If no consumers remain, a writer blocked in WriteAsync must be able to exit via cancellation. Success order may differ from input order; use one worker or reorder sequence-numbered output when ordering is required.

## 4. Measure actual backpressure
Change capacity from 5 to 100 and measure outstanding items. Slow consumers to 500ms and time producer WriteAsync waits using Stopwatch. Test mid-run cancellation and a deliberate failed job. Queue capacity controls outstanding workload, not throughput; worker count should reflect CPU, remote rate limits and database connection headroom. Report queue length, admission wait, worker failures and completed jobs as separate metrics.

## References

- [Microsoft Learn: System.Threading.Channels](https://learn.microsoft.com/en-us/dotnet/core/extensions/channels)
- [Microsoft Learn: Cancellation in managed threads](https://learn.microsoft.com/en-us/dotnet/standard/threading/cancellation-in-managed-threads)
