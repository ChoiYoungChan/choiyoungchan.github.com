---
title: "[C#] Task.WhenAll의 예외 처리: 모든 병렬 작업의 실패 원인을 확인하는 방법"
excerpt: "Task.WhenAll에서 await 예외와 AggregateException, 취소 상태 및 개별 결과를 안전하게 다루는 C# 실습입니다."
categories:
  - C Sharp
tags:
  - C#
  - Async
  - Task
  - Exception
  - NET
toc: true
toc_sticky: true
date: 2027-01-01 00:35:12 +0900
last_modified_at: 2027-01-02 03:15:00 +0900
permalink: /c-sharp/csharp-task-whenall-exceptions/
---

## 여러 작업의 실행이 하나만 실패한 것처럼 보이는 이유

독립적인 API 호출 여러 개를 동시에 수행할 때 Task.WhenAll을 사용하면 모든 작업이 완료된 뒤 결과를 취합할 수 있다. 그러나 병렬 작업 두 개 이상이 실패했는데 await에서 잡힌 예외 하나만 기록하면 나머지 실패 원인을 놓칠 수 있다.

Task.WhenAll은 전달된 작업 전체가 완료되면 완료 상태가 된다. 하나라도 faulted이면 반환 작업도 faulted이고 해당 작업의 예외들을 보관한다.

## 1. 모든 실패 확인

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

await는 한 예외를 전파하지만 combined.Exception을 검사하면 여러 faulted 작업의 예외를 확인할 수 있다. 예외가 어떤 순서로 전파되는지는 업무 계약으로 의존하지 않는 편이 좋다.

## 2. 부분 성공이 의미 있는 배치

업무가 독립적인 경우에는 성공한 작업까지 모두 버리는 대신 개별 작업 상태를 확인하거나, 예상 가능한 실패를 결과 객체로 바꾸는 접근이 적합할 수 있다.

```csharp
using System;
using System.Net.Http;
using System.Threading.Tasks;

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

record JobResult(string Id, bool Success, string? Error);
```

이 예는 예상 가능한 네트워크 예외만 분리한다. 모든 예외를 무조건 성공 상태로 바꾸면 장애가 감춰지고 재시도할 근거도 없어질 수 있다. 취소를 일반 실패와 동일하게 처리할지 여부 역시 호출 계약을 따른다.

## 3. 실패와 취소를 구분한다

모든 작업이 정상 완료하면 결과 배열은 입력 작업 순서와 일치한다. 작업 완료 순서와는 다를 수 있다. faulted 작업이 하나라도 있으면 WhenAll은 faulted가 된다. 실패한 작업이 없고 하나 이상 canceled라면 반환 작업도 canceled이다.

WhenAll은 일부 실패를 감지했다고 나머지 작업을 자동으로 취소하지 않는다. 조기 중단이 필요하면 해당 작업들이 같은 취소 토큰을 관찰하도록 설계하고, 완료 및 정리까지 기다린다.

## 4. 검증 방법

1. 성공 3개 모두 결과를 반환하는지 테스트.
2. 성공 1개 및 실패 2개에서 각 오류가 기록되는지 테스트.
3. 실패 없이 취소된 작업이 포함될 때 취소 상태 확인.
4. 부분 성공의 재실행 시 중복 저장이나 외부 부작용이 없는지 검증.

병렬 실행에서 중요한 것은 성공률과 처리 시간 뿐 아니라 실패한 단위 작업을 식별하고 복구할 수 있는가이다.



![WhenAll 상태 — A: success (8) — B: faulted — C: canceled → 전체 faulted](/assets/images/editorial/csharp-task-whenall-exceptions-deep-dive.svg)

*WhenAll 상태 개념도 (설명용).*

## 5. 작업마다 성공·실패·취소의 식별자를 보존한다

대량의 독립적인 HTTP 요청에서 성공한 작업까지 재시도하면 중복 청구나 중복 레코드를 만들 수 있다. 다음 .NET 8 예제는 네트워크 대신 의도된 세 상태를 만들어 각각 조사한다.

~~~csharp
using System;
using System.Threading;
using System.Threading.Tasks;

var jobs = new (string Id, Task<int> Work)[] {
    ("A", Task.FromResult(8)),
    ("B", Task.FromException<int>(new InvalidOperationException("bad"))),
    ("C", Task.FromCanceled<int>(new CancellationToken(true)))
};
Task<int[]> all = Task.WhenAll(Array.ConvertAll(jobs, j => j.Work));
try { await all; }
catch (Exception) {
    foreach (var j in jobs) {
        if (j.Work.IsCompletedSuccessfully)
            Console.WriteLine($"{j.Id}: {j.Work.Result}");
        else if (j.Work.IsCanceled)
            Console.WriteLine($"{j.Id}: canceled");
        else
            Console.WriteLine($"{j.Id}: {j.Work.Exception}");
    }
}
if (!all.IsFaulted) throw new Exception("fault should win");
~~~

A는 8, B는 bad 실패, C는 취소로 분류되고 전체 작업은 faulted이다. Task.Result는 완료 성공이 확인된 작업에서만 읽는다. 실제 시스템에서는 job ID, 시도 횟수, HTTP 상태와 시간 등을 기록하되 인증 토큰과 고객 개인정보는 로그에 남기지 않는다.

## 6. 병렬 작업의 수를 제한할 때

WhenAll은 작업 수를 제한하지 않는다. 1만 건을 모두 즉시 생성하는 대신 SemaphoreSlim이나 bounded channel을 활용해 서버 동시 요청 한도, 메모리, 재시도 횟수를 조절한다. 요청이 취소됐다고 서버 측 처리가 반드시 취소되지는 않으므로, 외부 부작용은 idempotency key 및 조회로 확인한다. 작업 생성 자체가 throw할 수도 있으므로 배치 조립 단계와 await 단계의 오류를 구분한다.

## 참고 자료

- [Microsoft Learn: Task.WhenAll](https://learn.microsoft.com/en-us/dotnet/api/system.threading.tasks.task.whenall)
- [Microsoft Learn: Exception handling (TPL)](https://learn.microsoft.com/en-us/dotnet/standard/parallel-programming/exception-handling-task-parallel-library)
