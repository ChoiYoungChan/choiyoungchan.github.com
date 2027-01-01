---
layout: single
lang: ja
locale: ja-JP
title: "C# Span<T>とMemory<T>：配列コピーの削減と寿命・非同期境界"
excerpt: "バイナリヘッダをコピーせずに解析し、用途に適したメモリ表現を選びます。"
description: "バイナリヘッダをコピーせずに解析し、用途に適したメモリ表現を選びます。"
permalink: /ja/c-sharp/csharp-span-memory-lifetime/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: 目次
date: 2026-12-31
last_modified_at: 2027-01-01
---

## 配列をコピーせず範囲を参照する
文字列やバイナリメッセージの一部分を毎回コピーすると、割り当てとGCの負担が増えます。`Span<T>`は連続メモリ範囲を参照し、Sliceでコピーなしに部分範囲を表現します。
```csharp
int[] numbers = { 10, 20, 30, 40 };
Span<int> part = numbers.AsSpan(1, 2);
part[0] = 99;
Console.WriteLine(numbers[1]); // 99
```
元データのビューなので代入すると原本も変更されます。`ReadOnlySpan<T>`はそのビュー経由の書き込みを防ぐもので、別の参照からの変更までは防ぎません。

## 1. バイナリヘッダの解析
big-endianの4バイト長と2バイト種別を想定します。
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
例では12と3が得られます。この関数はヘッダのみを検証します。フレーム読み込み側では宣言長が許容範囲内か、実際に十分なバイトが到着しているかを別途確認し、長さのオーバーフローや外部入力からの無制限な割り当てを防ぎます。

## 2. SpanとMemory
| 型 | 主な用途 |
|---|---|
| `Span<T>` | 同期処理中の書き込み可能な一時ビュー |
| `ReadOnlySpan<T>` | 同期処理中の読み取り専用ビュー |
| `Memory<T>` | フィールド保存や非同期処理へ渡す範囲 |
| `ReadOnlyMemory<T>` | その読み取り専用表現 |

Spanはref structで寿命制約があり、awaitによる中断をまたいで保持できません。C#バージョンによって制約の詳細は異なりますが、非同期I/OにはMemory、同期解析にはSpanを使う構造が明確です。
```csharp
static async Task<int> ReadChunkAsync(
    Stream stream, Memory<byte> buffer, CancellationToken token)
{
    int count = await stream.ReadAsync(buffer, token);
    return count;
}
```
Memoryは所有権を保証しません。配列プールに返却したバッファを使い続けると、別の要求のデータが混入します。利用側がすべて終わるまで所有権を明確に維持します。

## 3. stackalloc
```csharp
Span<byte> scratch = stackalloc byte[32];
scratch.Clear();
```
小さく短命な作業用バッファに適します。外部入力の長さをそのまま使ったり、ループ内で大きな領域を繰り返し確保したりしないでください。未初期化値に依存せず、関数より長く保持するなら適切な所有バッファを使います。

## 4. 性能検証
同じ入力で配列コピー方式とSpan解析を10万回以上比較し、BenchmarkDotNetのMemoryDiagnoserで割り当て量と処理時間を測定します。6バイト未満、big-endian値の最大、0バイトpayload、途中で切れたpayloadもテストします。コピーが多い実測上の経路を選び、無条件で置き換えないことが重要です。

## 参考資料

- [Microsoft Learn: Span<T>](https://learn.microsoft.com/en-us/dotnet/api/system.span-1)
- [Microsoft Learn: Memory<T> and Span<T> usage guidelines](https://learn.microsoft.com/en-us/dotnet/standard/memory-and-spans/memory-t-usage-guidelines)
- [Microsoft Learn: BinaryPrimitives](https://learn.microsoft.com/en-us/dotnet/api/system.buffers.binary.binaryprimitives)
