---
layout: single
lang: en
locale: en-US
title: "C# Span<T> and Memory<T>: avoid copies and respect lifetime boundaries"
excerpt: "Parse binary headers without extra copies and choose the correct memory view."
description: "Parse binary headers without extra copies and choose the correct memory view."
permalink: /en/c-sharp/csharp-span-memory-lifetime/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01
---

## Views instead of copied arrays
Copying each substring or binary message section increases allocations and GC pressure. `Span<T>` represents a contiguous memory range and Slice expresses a subrange without copying.
```csharp
int[] numbers = { 10, 20, 30, 40 };
Span<int> part = numbers.AsSpan(1, 2);
part[0] = 99;
Console.WriteLine(numbers[1]); // 99
```
A span is a view: assigning through it changes the original. `ReadOnlySpan<T>` prevents writes through that view, not through other aliases.

## 1. Parse a binary header
Assume a big-endian four-byte length and two-byte type.
```csharp
using System.Buffers.Binary;

public static class HeaderParser
{
    public static bool TryParse(
        ReadOnlySpan<byte> data,
        out uint payloadLength,
        out ushort type)
    {
        payloadLength = 0;
        type = 0;
        if (data.Length < 6) return false;

        payloadLength = BinaryPrimitives.ReadUInt32BigEndian(data[..4]);
        type = BinaryPrimitives.ReadUInt16BigEndian(data.Slice(4, 2));
        return true;
    }
}
```
```csharp
byte[] data = { 0, 0, 0, 12, 0, 3 };
if (HeaderParser.TryParse(data, out var size, out var type))
    Console.WriteLine($"{size}, {type}"); // 12, 3
```
The parser returns 12 and 3 for the example. It validates only the header. A complete frame reader separately checks that the declared length is acceptable and the bytes actually arrived, avoiding overflowing length calculations or allocating directly from untrusted input.

## 2. Span versus Memory
| Type | Best use |
|---|---|
| `Span<T>` | Writable temporary view in synchronous processing |
| `ReadOnlySpan<T>` | Read-only synchronous view |
| `Memory<T>` | Range that can be stored in fields or passed to async operations |
| `ReadOnlyMemory<T>` | Read-only representation of that range |

Span is a ref struct with lifetime constraints; it cannot be retained across an await suspension. Exact restrictions depend on C# version, but passing Memory to asynchronous calls and using Span in synchronous parsing is clear.
```csharp
static async Task<int> ReadChunkAsync(
    Stream stream, Memory<byte> buffer, CancellationToken token)
{
    int count = await stream.ReadAsync(buffer, token);
    return count;
}
```
Memory does not imply ownership. Using memory from an array pool after returning it risks another request's data being mixed or overwritten. Keep ownership explicit until every consumer completes.

## 3. stackalloc
```csharp
Span<byte> scratch = stackalloc byte[32];
scratch.Clear();
```
Use for small, short-lived scratch buffers. Do not allocate arbitrary external input sizes on the stack or repeatedly allocate large scratch spans in a loop. Clear buffers before reading uninitialized values, and use appropriate owned memory when the buffer must outlive the current function.

## 4. Benchmark
Compare array copy and span parsing on identical inputs across at least 100,000 repetitions with BenchmarkDotNet MemoryDiagnoser. Measure allocation bytes as well as time. Test fewer than six header bytes, maximum big-endian values, zero payload and truncated payload. Optimize measured copy-heavy paths rather than blindly replacing every array.

## References

- [Microsoft Learn: Span<T>](https://learn.microsoft.com/en-us/dotnet/api/system.span-1)
- [Microsoft Learn: Memory<T> and Span<T> usage guidelines](https://learn.microsoft.com/en-us/dotnet/standard/memory-and-spans/memory-t-usage-guidelines)
- [Microsoft Learn: BinaryPrimitives](https://learn.microsoft.com/en-us/dotnet/api/system.buffers.binary.binaryprimitives)
