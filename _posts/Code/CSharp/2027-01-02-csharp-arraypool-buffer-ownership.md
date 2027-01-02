---
title: "[C#] ArrayPool로 반복 할당을 줄이는 버퍼 소유권 설계"
excerpt: "ArrayPool의 Rent·Return 계약, 실제 데이터 길이, 예외 안전성 및 재사용 메모리의 오류 사례를 코드로 실습한다."
description: "ArrayPool의 Rent·Return 계약, 실제 데이터 길이, 예외 안전성 및 재사용 메모리의 오류 사례를 코드로 실습한다."
categories:
  - "C Sharp"
tags:
  - "C#"
  - "ArrayPool"
  - "Memory"
  - "Performance"
  - "Ownership"
toc: true
toc_sticky: true
date: 2027-01-02 14:00:00 +0900
last_modified_at: 2027-01-02 14:00:00 +0900
permalink: /c-sharp/csharp-arraypool-buffer-ownership/
---

네트워크 패킷과 파일 처리 루프에서 임시 배열을 계속 생성하면 할당량과 GC 부담이 늘 수 있다. ArrayPool은 빌린 배열을 재사용하는 도구다. 성능 향상이 아니라 버퍼의 소유권 규칙을 먼저 이해해야 한다.

![ArrayPool의 Rent·Return 계약, 실제 데이터 길이, 예외 안전성 및 재사용 메모리의 오류 사례를 코드로 실습한다.](/assets/images/coding/2027-01-02-csharp-arraypool-buffer-ownership-ko.svg)

## 1. 빌린 배열의 길이는 요청 길이와 다르다

Rent(n)은 길이가 최소 n인 배열을 반환한다. 요청보다 크거나 이전 값이 남아 있을 수 있다. input.Length만큼 Span을 잘라 유효 데이터 경계를 정의하고, 배열 전체를 파일이나 네트워크로 내보내지 않는다. Rent가 반환한 배열을 보유하는 동안 호출측만 접근하고 Return 이후 접근하지 않는다.

Return은 빌린 풀에 정확히 한 번 호출한다. try-finally는 처리 중 예외가 발생하더라도 반환을 보장하는 일반적인 패턴이다. 중요한 데이터를 다룰 때 clearArray 옵션을 고려하되, 계약상 풀이 배열을 저장할 때 지우는 방식이므로 완전한 보안 삭제의 대안으로 간주하지 않는다.

## 2. 실행 예제 (.NET 6 이상 콘솔)

dotnet new console을 실행한 프로젝트의 Program.cs를 교체한다. 일부러 4바이트만 읽고, 더 큰 배열이 반환되더라도 검증 합계에는 영향을 주지 않는다.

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

**예상 출력**

```text
10
```

## 3. 비동기 흐름과 메모리 소유권

Rent로 받은 배열을 다른 스레드에 넘긴 다음 원래 메서드의 finally에서 반환하면 상대는 이미 다른 사용자가 새로 빌린 배열을 읽을 위험이 있다. 동기 처리라면 Span으로 범위를 제한하고, 비동기 흐름에서는 await 완료 후 Return하거나 소유권을 전달하는 타입을 명확히 설계한다. Span은 ref struct 특성상 대기 지점을 넘어 오래 보유하는 설계에 적합하지 않다.

풀이 공유된다는 사실이 개별 배열의 동시 접근 안전성을 보장하는 것은 아니다. 각 작업의 버퍼는 따로 소유하거나 필요한 동기화를 제공한다.

## 4. 벤치마크와 적용 판단

- 할당량이 실제 병목인지 프로파일러로 확인한다. new byte[]와 pooled 배열의 워밍업 이후 할당/처리량/지연시간을 비교한다.
- 작은 배열은 풀 관리와 초기화 비용 때문에 일반 할당이 더 단순할 수 있다.
- 예외·취소·조기 반환 경로에서 정확히 한 번 Return되는지 확인한다.
- 빈 입력, 요청보다 큰 Rent 결과, 민감 데이터 지우기 정책을 시험한다.

배열 풀은 메모리 수명 관리 기법이다. 대기 시간이 특별히 중요하지 않은 작업에는 단순한 배열을 유지해도 된다.

## 참고 자료

- [C# / ArrayPool](https://learn.microsoft.com/dotnet/api/system.buffers.arraypool-1)
