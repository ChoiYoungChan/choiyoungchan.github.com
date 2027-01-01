---
title: "[C#] IAsyncEnumerable으로 대용량 데이터 스트리밍: 취소와 리소스 정리"
excerpt: "async iterator와 await foreach를 이용해 비동기 페이지 조회를 스트리밍하며 취소와 DisposeAsync의 동작을 설명합니다."
categories:
  - C Sharp
tags:
  - C#
  - IAsyncEnumerable
  - Async
  - Streaming
  - NET
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02 02:45:00 +0900
permalink: /c-sharp/csharp-async-enumerable-streaming/
---

## 모든 페이지가 도착하기 전에는 처리할 수 없을까?

외부 API가 거래 기록을 100건 단위 페이지로 반환한다고 하자. 전체 레코드를 List에 모은 뒤 처리할 수도 있지만 입력이 큰 경우 결과가 늦게 시작되고 메모리 사용량이 증가한다. IAsyncEnumerable<T>는 비동기 소스에서 항목을 하나씩 소비할 수 있는 인터페이스다.

## 1. 비동기 페이지 읽기

다음 코드는 실제 외부 API 대신 예측 가능한 가상 페이지를 반환한다. .NET 8 콘솔 애플리케이션의 예제이다.

```csharp
using System.Runtime.CompilerServices;

static async IAsyncEnumerable<int> ReadPages(
    [EnumeratorCancellation] CancellationToken token = default)
{
    for (int page = 0; page < 3; page++)
    {
        await Task.Delay(50, token);
        var start = page * 4;
        for (int i = 0; i < 4; i++)
        {
            token.ThrowIfCancellationRequested();
            yield return start + i;
        }
    }
}

using var cts = new CancellationTokenSource();
int count = 0, sum = 0;
await foreach (var number in ReadPages(cts.Token))
{
    count++;
    sum += number;
    if (count == 5) break;
}
if (sum != 10) throw new Exception("Unexpected sum");
```

yield return을 만나면 소비자가 현재 항목을 처리한 뒤 다음 항목을 요청할 때 실행이 이어진다. 비동기 iterator에는 await도 사용할 수 있으므로 네트워크 응답이 도착하기까지 스레드를 동기적으로 막을 필요가 없다.

## 2. 취소와 종료

CancellationToken을 메서드에 전달하고 읽기 연산 및 긴 처리 반복에서 확인한다. EnumeratorCancellation 속성은 비동기 열거 시 전달되는 토큰을 iterator 내부에서 올바르게 전달하는 데 사용된다.

await foreach가 break 또는 예외로 종료되면 컴파일러가 열거자의 DisposeAsync를 호출하는 흐름을 생성한다. 파일 또는 연결을 비동기적으로 정리할 필요가 있다면 iterator 내부에서 await using이나 try/finally를 이용해 수명 경계를 명확히 정의한다.

## 3. 메모리와 속도

Task<List<T>>는 보통 목록 전체를 만든 뒤 처리한다. IAsyncEnumerable<T>를 사용하면 구현이 항목을 모아서 저장하지 않는 한 메모리 사용량을 현재 처리 배치 중심으로 제한할 수 있다. 위 예제는 page 하나씩 순차 조회하므로 페이지 응답이 느리면 처리량이 제한될 수도 있다.

실제 프리페치가 필요하면 bounded channel이나 적정 용량 버퍼를 설계한다. 모든 페이지를 무제한으로 병렬 생성하면 스트리밍의 메모리 장점이 사라질 수 있다.

## 4. 운영 검증

- 소비자가 첫 항목을 처리하는 시간과 전체 처리 시간을 나누어 측정한다.
- 페이지를 중간에 건너뛰지 않는지, 동일 항목을 중복 소비하지 않는지 확인한다.
- 취소 직후 질의나 페이지 요청이 종료되고 리소스가 반환되는지 검증한다.
- 페이지 경계에서 오류가 발생할 때 재시도와 checkpoint 정책을 정의한다.

같은 비동기 스트림을 여러 번 열거하면 구현에 따라 원본 API를 다시 호출할 수 있다. 저장 가능한 결과가 필요하다면 명시적으로 캐시하거나 재개용 cursor를 저장하고, 읽기 연산이 안전하게 반복 가능한지 판단한다.



![async 열거 — 다음 페이지 요청 — yield return · 소비 — break → DisposeAsync](/assets/images/editorial/csharp-async-enumerable-streaming-deep-dive.svg)

*async 열거 개념도 (설명용).* 

## 5. 조기 종료 시 리소스가 정리되는지 테스트

비동기 iterator가 열린 파일이나 연결을 소유할 때 첫 데이터만 보고 break하더라도 리소스는 정리되어야 한다. 다음 .NET 8 콘솔 예제는 try/finally로 이를 확인한다.

~~~csharp
using System.Runtime.CompilerServices;
bool released = false;
await foreach (var value in Source().WithCancellation(CancellationToken.None))
{
    if (value == 0) break;
}
if (!released) throw new Exception("iterator not disposed");

async IAsyncEnumerable<int> Source(
    [EnumeratorCancellation] CancellationToken ct = default)
{
    try
    {
        for (int i = 0; i < 3; i++)
        {
            await Task.Delay(10, ct);
            yield return i;
        }
    }
    finally { released = true; }
}
~~~

정상적으로 첫 항목을 읽고 break하면 finally가 실행되어 released가 true가 된다. 취소 예외를 삼키고 성공으로 반환하면 호출자가 실패·취소를 구별할 수 없으므로 명확히 전달한다. 이미 시작한 외부 HTTP 요청의 취소는 서버 측 실제 작업 중단까지 보장하지 않는다.

## 6. 페이지 중간 실패에서 이어가기

100건씩 읽어 외부 저장소에 처리한다면 페이지 3에서 오류가 났을 때 1~2페이지까지 완료된 결과를 무조건 다시 생성하지 않도록 한다. 안정적 레코드 ID, 처리 결과의 멱등성, 마지막 성공 cursor를 기록한다. cursor를 전체 페이지 처리 전에 저장하면 일부 항목이 유실될 수 있다.

| 상황 | 대응 |
| --- | --- |
| 소비자가 break | enumerator DisposeAsync 확인 |
| 사용자 취소 | token을 다음 페이지 요청까지 전달 |
| 일시적인 HTTP 오류 | 제한된 재시도와 cursor 유지 |
| 서버 데이터 변경 | 중복·누락을 고려한 stable cursor |

순차 소비는 메모리 사용량과 흐름 제어를 단순화하지만 처리량이 낮을 수 있다. 처리 속도보다 생산 속도가 빠르면 channel 용량을 제한해 backpressure를 반영하고 무한 큐를 피한다.

## 참고 자료

- [Microsoft Learn: Async streams](https://learn.microsoft.com/en-us/dotnet/csharp/asynchronous-programming/generate-consume-asynchronous-stream)
- [Microsoft Learn: IAsyncEnumerable<T>](https://learn.microsoft.com/en-us/dotnet/api/system.collections.generic.iasyncenumerable-1)
