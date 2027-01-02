---
layout: single
lang: en
locale: en-US
title: "C# ArrayPool: buffer ownership to reduce repeated allocations"
excerpt: "Practice Rent/Return, valid data slices, exception-safe ownership, and the risks of reused buffers."
description: "Practice Rent/Return, valid data slices, exception-safe ownership, and the risks of reused buffers."
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-02 14:00:00 +0900
last_modified_at: 2027-01-02 14:00:00 +0900
permalink: /en/c-sharp/csharp-arraypool-buffer-ownership/
---

A network or file-processing loop may allocate temporary arrays repeatedly, increasing allocation rates and GC pressure. ArrayPool reuses rented buffers, but explicit ownership is the first design question—not an assumed speedup.

![Practice Rent/Return, valid data slices, exception-safe ownership, and the risks of reused buffers.](/assets/images/coding/2027-01-02-csharp-arraypool-buffer-ownership-en.svg)

## 1. A rented array is not the requested length

Rent(n) returns an array of at least n elements. Its length may be larger and it may contain previous values. Slice a Span to the actual input length; do not send the entire array to a file or network. The borrower owns the array until Return and must not access it afterward.

Return a rented array exactly once to the same pool. A try-finally block covers exceptions. Consider clearArray for sensitive data, but the API clears an array when the pool stores it; it is not a substitute for a complete secure-erasure policy.

## 2. Runnable example (.NET 6+ console)

Create a console project with dotnet new console and replace Program.cs. Only the four input bytes participate in the checksum even if the pool supplies a longer array.

```csharp
using System;
using System.Buffers;

static int SumChunk(ReadOnlySpan<byte> input)
{
    byte[] rented = ArrayPool<byte>.Shared.Rent(input.Length);
    try
    {
        Span<byte> buffer = rented.AsSpan(0, input.Length);
        input.CopyTo(buffer);
        int checksum = 0;
        foreach (byte b in buffer)
            checksum += b;
        return checksum;
    }
    finally
    {
        ArrayPool<byte>.Shared.Return(rented, clearArray: true);
    }
}

Console.WriteLine(SumChunk(new byte[] { 1, 2, 3, 4 }));
```

**Expected output**

```text
10
```

## 3. Asynchronous ownership

If a rented array is handed to another thread and returned in the caller’s finally before that consumer finishes, the consumer can read memory already rented by another operation. For synchronous use, bound the data with Span; for asynchronous use, return only after the relevant await completes or design an explicit ownership transfer. A Span is a ref struct and is not intended to be retained across suspension points.

A thread-safe shared pool does not make simultaneous operations on an individual array safe. Give each operation its own buffer or appropriate synchronization.

## 4. Benchmark before adopting

- Profile whether allocation is the bottleneck, then compare ordinary arrays against warmed-up pooling for bytes allocated, throughput and latency.
- Small arrays may favor simple allocations over pool management and initialization overhead.
- Test exceptions, cancellation and early returns for exactly-once Return.
- Cover empty input, oversized rents, and the policy for clearing confidential data.

Pooling manages memory lifetime. Prefer ordinary arrays when allocation is not material and simpler ownership matters more.

## References

- [C# / ArrayPool](https://learn.microsoft.com/dotnet/api/system.buffers.arraypool-1)
