---
title: "[C#] SemaphoreSlim으로 비동기 작업의 동시 실행 수 제한하기"
excerpt: "WaitAsync와 finally를 활용한 동시 요청 수 제한, 취소 처리와 속도 제한의 차이를 설명합니다."
categories:
  - "C Sharp"
tags:
  - "C#"
  - "SemaphoreSlim"
  - "async"
  - "Concurrency"
toc: true
toc_sticky: true
date: 2027-01-01 11:00:18 +0900
last_modified_at: 2027-01-02
permalink: /c-sharp/csharp-semaphoreslim-async-concurrency-limit/
---

## 수백 개의 요청을 한 번에 실행하면?

여러 API 요청을 Task.WhenAll로 기다리더라도 서버가 감당할 수 있는 연결 수는 제한적이다. 동시에 실행되는 작업 수를 제어하는 SemaphoreSlim은 처리량과 자원 사용 사이의 균형을 맞춘다.

## 1. 동시 실행 제한 예제

```csharp
using System;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;

using var gate = new SemaphoreSlim(2, 2);
using var cts = new CancellationTokenSource();

async Task<int> WorkAsync(int n, CancellationToken token)
{
    await gate.WaitAsync(token);
    try
    {
        await Task.Delay(100, token);
        return n * n;
    }
    finally { gate.Release(); }
}

var results = await Task.WhenAll(
    Enumerable.Range(1, 4).Select(n => WorkAsync(n, cts.Token)));
Console.WriteLine(string.Join(", ", results));
```

각 작업은 WaitAsync가 성공한 뒤에만 try 블록으로 진입한다. 대기 중 취소되면 획득하지 않은 슬롯을 Release하지 않는다. Task.WhenAll은 모든 작업이 끝날 때까지 기다리며, 이 예제는 4개 작업을 최대 2개씩 실행해 1, 4, 9, 16을 반환한다.

## 2. 왜 finally가 필요한가?

작업 중 예외가 발생해도 슬롯을 반환해야 한다. 반환하지 않으면 뒤의 작업이 영원히 기다릴 수 있다. 하지만 WaitAsync 자체를 try 안에서 실행하고 무조건 finally에서 Release하면 획득하지 않은 슬롯까지 반환할 위험이 있다.

## 3. 동시 실행 수와 초당 요청 수는 다르다

최대 2개 동시 요청은 초당 2개 요청을 의미하지 않는다. 각 요청이 10ms에 끝나면 훨씬 많은 요청이 1초 안에 완료될 수 있다. API의 초당 할당량을 지켜야 한다면 시간 기반 제한기를 별도로 사용한다.

대량 입력에서 모든 Task를 한꺼번에 생성하는 방식은 대기 Task 메모리를 소비하므로 채널이나 작업자 풀을 고려한다. 또한 호출 전체가 완전히 종료된 뒤 semaphore를 Dispose한다.

## 참고 자료

- [Microsoft Learn: SemaphoreSlim.WaitAsync](https://learn.microsoft.com/dotnet/api/system.threading.semaphoreslim.waitasync)
- [C# Channel과 Backpressure](/c-sharp/csharp-bounded-channel-backpressure/)

## 4. 실제 동시 실행 수를 계측하는 방법

![동시 작업 슬롯 두 개와 대기 중인 요청](/assets/images/editorial/semaphore-two-slots.svg)

기존 WorkAsync 본문에서 WaitAsync가 성공한 뒤 다음처럼 활성 작업 수를 기록할 수 있습니다.

```csharp
int active = 0;
int peak = 0;
object sync = new object();

async Task<int> MeasuredAsync(int n, CancellationToken token)
{
    await gate.WaitAsync(token);
    try
    {
        lock (sync) { active++; peak = Math.Max(peak, active); }
        await Task.Delay(100, token);
        return n * n;
    }
    finally
    {
        lock (sync) { active--; }
        gate.Release();
    }
}
```

위 메서드는 기존 예제의 gate를 참조하므로 해당 프로그램에서 WorkAsync 대신 호출합니다. Task.WhenAll로 4개를 모두 기다린 뒤 peak를 출력하면 최대 2 이하라는 제한을 검증할 수 있습니다. 작업이 충분히 겹치는 환경에서는 2가 관찰됩니다.

예를 들어 평균 응답 시간이 200ms이고 동시에 5개를 처리할 수 있다면 이상적인 안정 상태의 처리량은 약 25건/초입니다. 지연 분포, 서버 한도, 연결 재사용 등에 따라 실제 처리량은 달라집니다. 외부 서비스가 초당 10건을 허용한다면 동시성만 5로 제한해서는 부족합니다. 요청 속도 제한을 별도로 적용하고 재시도는 지터·최대 횟수를 정해 폭주를 피합니다.

[Top](#){: .btn .btn--primary }{: .align-right}
