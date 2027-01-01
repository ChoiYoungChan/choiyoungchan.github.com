---
layout: single
lang: en
locale: en-US
title: "C# Interlocked and lock: prevent race conditions on shared state"
excerpt: "Protect atomic operations, inventory invariants and consistent snapshots in concurrent C#."
description: "Protect atomic operations, inventory invariants and consistent snapshots in concurrent C#."
permalink: /en/c-sharp/csharp-interlocked-lock-race-condition/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01
---

## Why counter++ is unsafe
The expression counter++ reads a value, adds one and writes it back. Two tasks reading the same old value can overwrite one another's increment.
```csharp
int counter = 0;
Parallel.For(0, 100_000, _ => counter++);
Console.WriteLine(counter);
```
The displayed value may be too small, but a correct value on one run does not establish correctness.

## 1. Atomic increments with Interlocked
```csharp
int counter = 0;
Parallel.For(0, 100_000, _ => Interlocked.Increment(ref counter));
if (counter != 100_000)
    throw new Exception("Counter mismatch");
```
Interlocked.Increment atomically updates a shared variable. It is appropriate for counters, flags and some compare-and-swap techniques. It cannot by itself protect an invariant involving multiple fields.

## 2. Protect a compound invariant using lock
Inventory can decrease only while sufficient stock remains, and total sales must increase together. Protect the condition check and both mutations as one critical section.
```csharp
public sealed class Inventory
{
    private readonly object gate = new();
    private int remaining = 100;
    private int sold = 0;

    public bool TrySell(int count)
    {
        if (count <= 0) throw new ArgumentOutOfRangeException(nameof(count));

        lock (gate)
        {
            if (remaining < count) return false;
            remaining -= count;
            sold += count;
            return true;
        }
    }

    public (int Remaining, int Sold) Snapshot()
    {
        lock (gate)
            return (remaining, sold);
    }
}
```
```csharp
var inventory = new Inventory();
Parallel.For(0, 200, _ => inventory.TrySell(1));
var (remaining, sold) = inventory.Snapshot();
if (remaining != 0 || sold != 100)
    throw new Exception("Inventory invariant violated");
```
Reads must employ the same synchronization so both fields describe one consistent point in time. Keep the lock object private to prevent unrelated callers from locking it. The final invariant is remaining + sold = 100 and remaining must never be negative.

## 3. Why volatile is not enough
volatile provides particular ordering and visibility guarantees, not atomicity for read-modify-write.
| Requirement | Example |
| --- | --- |
| Independent counter | Interlocked.Increment |
| Update multiple fields together | lock |
| Limit asynchronous access | SemaphoreSlim.WaitAsync |
| Thread-safe collection operation | ConcurrentDictionary |

Avoid long synchronous critical sections. C# does not permit await inside lock; use suitable async synchronization and always release correctly. Even a concurrent collection does not automatically make a combination of several operations atomic.

## 4. Benchmark and verify
Fix the initial values and operation count; measure single-thread and parallel throughput and latency. Assert the final count and business invariants, repeat tests under varied contention, and remember that a passing stress test is evidence, not proof. Test zero/negative quantities and simultaneous sales above available stock.

## References

- [Microsoft Learn: Interlocked](https://learn.microsoft.com/en-us/dotnet/api/system.threading.interlocked)
- [Microsoft Learn: lock statement](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/statements/lock)
- [Microsoft Learn: volatile](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/keywords/volatile)
