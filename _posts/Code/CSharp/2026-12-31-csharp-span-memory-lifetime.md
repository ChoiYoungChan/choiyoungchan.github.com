---
title: "[C#] Span<T>와 Memory<T>로 배열 복사 줄이기: 수명과 비동기 경계"
excerpt: ".NET의 Span, ReadOnlySpan, Memory 차이와 헤더 파싱, stackalloc 및 비동기 경계를 실무 예제로 설명합니다."
categories:
  - C Sharp
tags:
  - C#
  - Span
  - Memory
  - Performance
  - NET
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2026-12-31
permalink: /c-sharp/csharp-span-memory-lifetime/
---

## 배열 일부만 읽는데 새로운 배열을 만드는 문제

네트워크 메시지, 바이너리 파일, 문자열을 나눌 때마다 복사하면 데이터량이 늘어날수록 할당과 GC 비용이 커질 수 있다. .NET의 Span<T>는 연속 메모리 범위를 참조한다. Slice를 이용해 데이터 복사 없이 부분 범위를 표현할 수 있다.

```csharp
int[] numbers = { 10, 20, 30, 40 };
Span<int> part = numbers.AsSpan(1, 2);
part[0] = 99;
Console.WriteLine(numbers[1]); // 99
```

원본에 대한 view이기 때문에 값을 바꾸면 원본도 변경된다. 읽기만 해야 한다면 ReadOnlySpan<T>를 사용하는 편이 좋다. ReadOnlySpan 자체가 원본에 대한 다른 참조의 수정까지 막는 것은 아니다.

## 1. 바이너리 헤더 파싱

4바이트 길이 필드와 2바이트 종류 필드가 big-endian으로 들어온다고 가정한다.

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

이 함수는 헤더만 검증한다. 실제 프레임을 읽는 코드는 선언된 payloadLength가 허용 가능한지, 해당 바이트가 충분히 도착했는지 별도로 검증한다.

## 2. Span과 Memory의 차이

| 유형 | 주요 용도 |
| --- | --- |
| Span<T> | 동기 처리 중 쓰기 가능한 임시 view |
| ReadOnlySpan<T> | 동기 처리 중 읽기 전용 view |
| Memory<T> | 필드 저장과 비동기 처리에 전달할 수 있는 메모리 범위 |
| ReadOnlyMemory<T> | 위 범위의 읽기 전용 표현 |

Span은 ref struct이며 수명 제약을 가진다. 비동기 중단 지점(await) 너머까지 스택을 가리키는 Span을 보관하는 방식은 허용되지 않는다. C# 버전에 따라 async 메서드 내 사용 조건이 달라지지만 비동기 호출에 버퍼를 전달할 때는 Memory를 쓰고, 동기 처리 메서드 안에서 Span을 사용하는 설계가 명확하다.

```csharp
static async Task<int> ReadChunkAsync(
    Stream stream, Memory<byte> buffer, CancellationToken token)
{
    int count = await stream.ReadAsync(buffer, token);
    return count;
}
```

Memory<T> 역시 소유권 계약을 대신하지 않는다. 배열 풀에서 빌린 버퍼를 반환한 뒤 Memory를 계속 사용하면 다른 요청의 값이 섞이거나 손상될 수 있다.

## 3. stackalloc의 용도와 한계

```csharp
Span<byte> scratch = stackalloc byte[32];
scratch.Clear();
```

작고 수명이 짧은 임시 버퍼를 사용할 때 적합하다. 외부 입력 길이를 그대로 stackalloc에 넘기거나 반복문에서 큰 크기를 누적 할당하면 스택 부족이 발생할 수 있다. 초기화되지 않은 값에 의존하지 않고, 장시간 보관이 필요하면 적절한 소유 버퍼를 사용한다.

## 4. 성능 검증

동일한 메시지 데이터에서 배열 복사 방식과 Span 파싱 방식으로 10만 개 이상의 반복 작업을 실행하고, BenchmarkDotNet의 MemoryDiagnoser를 통해 할당량과 처리 시간을 비교한다. 프레임 길이가 6보다 작은 경우, big-endian 필드의 최댓값, 0바이트 payload 등 경계 조건도 단위 테스트에 넣는다.

Span 최적화는 실제 복사가 빈번한 위치에서 효과가 있다. 무조건 자료형을 바꾸기보다 프로파일링과 수명 분석으로 이점이 있는 경로를 선택한다.

## 참고 자료

- [Microsoft Learn: Span<T>](https://learn.microsoft.com/en-us/dotnet/api/system.span-1)
- [Microsoft Learn: Memory<T> and Span<T> usage guidelines](https://learn.microsoft.com/en-us/dotnet/standard/memory-and-spans/memory-t-usage-guidelines)
- [Microsoft Learn: BinaryPrimitives](https://learn.microsoft.com/en-us/dotnet/api/system.buffers.binary.binaryprimitives)
