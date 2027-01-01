---
title: "[C#] CancellationToken 사용법: async/await 비동기 작업과 타임아웃 취소"
excerpt: "C#의 CancellationToken과 CancellationTokenSource의 차이, 실습 코드와 예외 처리 방법을 정리합니다."
categories:
  - "C Sharp"
tags:
  - "C#"
  - "async await"
  - "CancellationToken"
  - "비동기"
  - "Timeout"
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02 04:40:00 +0900
permalink: /c-sharp/csharp-cancellation-token/
---

## 비동기 작업을 시작한 뒤 중단하려면?

파일을 내려받거나 API에서 데이터를 조회할 때 async와 await를 사용합니다. 그런데 사용자가 취소 버튼을 누르거나 화면을 닫아도 작업이 계속 실행되는 경우가 있습니다. 스레드를 강제로 종료하면 진행 중이던 작업이 불완전한 상태로 남을 수 있습니다.

.NET은 CancellationToken을 전달하고 실행 중인 코드가 취소 요청을 받아들이는 협력적 취소(Cooperative Cancellation)를 지원합니다.

## 1. CancellationToken과 CancellationTokenSource의 차이

| 구성 요소 | 역할 |
| --- | --- |
| CancellationTokenSource | 취소 요청 및 토큰 발급 |
| CancellationToken | 취소 여부 확인 및 신호 전달 |
| Cancel() | 취소 요청 발생 |
| CancelAfter() | 지정한 시간 이후 취소 예약 |
| ThrowIfCancellationRequested() | 취소된 경우 예외 발생 |

Cancel()을 호출한다고 모든 작업이 강제로 중단되지는 않습니다. 실행 코드가 취소를 검사하거나 취소를 지원하는 API에 토큰을 넘겨야 합니다.

## 2. 650ms 후 작업 취소하기

.NET 콘솔 프로젝트의 Program.cs에 다음 코드를 작성합니다.

```csharp
using System;
using System.Threading;
using System.Threading.Tasks;

using var cts = new CancellationTokenSource();
cts.CancelAfter(TimeSpan.FromMilliseconds(650));

try
{
    await ProcessAsync(cts.Token);
    Console.WriteLine("완료");
}
catch (OperationCanceledException) when (cts.IsCancellationRequested)
{
    Console.WriteLine("작업 취소");
}

static async Task ProcessAsync(CancellationToken token)
{
    for (int step = 1; step <= 5; step++)
    {
        token.ThrowIfCancellationRequested();
        await Task.Delay(200, token);
        Console.WriteLine($"{step}단계 완료");
    }
}
```

```bash
dotnet new console -n CancelExample
cd CancelExample
# Program.cs에 예제 코드를 저장한 후
dotnet run
```

일반적으로 200ms 간격으로 1~3단계가 출력되고 작업 취소가 표시됩니다. 실제 단계 수는 스케줄러와 실행 환경에 따라 달라질 수 있습니다.

`Task.Delay(200, token)`은 대기 중에도 취소 신호를 반영합니다. 토큰을 넘기지 않으면 현재 대기가 끝난 뒤 다음 취소 검사 지점까지 기다려야 합니다.

## 3. HTTP 요청에 토큰 전달하기

다음 메서드는 호출자의 취소 신호에 5초 제한을 추가합니다. HttpClient는 호출자가 생성하고 재사용하는 것을 전제로 합니다.

```csharp
using System;
using System.Net.Http;
using System.Threading;
using System.Threading.Tasks;

static async Task<string> DownloadAsync(
    HttpClient client, string url, CancellationToken userToken)
{
    using var timeout = CancellationTokenSource
        .CreateLinkedTokenSource(userToken);
    timeout.CancelAfter(TimeSpan.FromSeconds(5));

    return await client.GetStringAsync(url, timeout.Token);
}
```

연결된 토큰은 사용자 취소 또는 자체 타임아웃 중 하나가 발생하면 취소됩니다. 화면에서 이유를 나누어 표시하려면 원래 사용자 토큰과 시간 제한 상태를 구분해 처리합니다. using으로 토큰 소스를 정리하는 것도 중요합니다.

## 4. 실무에서 자주 하는 실수

- 인자로 받은 토큰을 내부 비동기 호출에 전달하지 않는 경우.
- 취소와 실행 오류를 동일하게 처리하는 경우.
- 취소 요청을 취소 완료로 해석하는 경우. 취소 가능한 지점까지 실행 중일 수 있습니다.
- 취소하면 이미 완료된 주문·결제·파일 변경이 자동으로 복구된다고 가정하는 경우. 필요한 경우 트랜잭션이나 보상 로직을 별도로 설계합니다.

## 핵심 정리

CancellationTokenSource는 취소를 요청하고 CancellationToken은 신호를 전달합니다. 호출 계층 전체에서 취소 가능한 지점을 설계하면 불필요한 작업을 줄이고 사용자의 입력에 더 빠르게 반응할 수 있습니다.

- [Microsoft Learn: Cancellation in managed threads](https://learn.microsoft.com/en-us/dotnet/standard/threading/cancellation-in-managed-threads)
- [Microsoft Learn: Task.Delay](https://learn.microsoft.com/en-us/dotnet/api/system.threading.tasks.task.delay)
- [C# 글 모음](/categories/csharp)

![호출자 취소와 작업 deadline을 구분하고 토큰을 하위 작업에 전달한다.](/assets/images/editorial/csharp-csharp-cancellation-token-deep-dive.svg)

*호출자 취소와 작업 deadline을 구분하고 토큰을 하위 작업에 전달한다.*

## 사용자 취소, 타임아웃과 정상 오류 분리

앞의 linked token 하나만 가지고는 취소 이유를 구별하기 어렵다. 원본 사용자 token과 별도 deadline source를 유지하면 구분 가능하다.

~~~csharp
static async Task<string> ReadAsync(
    HttpClient client, string url, CancellationToken userToken)
{
    using var deadline = new CancellationTokenSource(TimeSpan.FromSeconds(5));
    using var linked = CancellationTokenSource.CreateLinkedTokenSource(
        userToken, deadline.Token);
    try
    {
        return await client.GetStringAsync(url,linked.Token);
    }
    catch (OperationCanceledException) when (userToken.IsCancellationRequested)
    {
        throw;
    }
    catch (OperationCanceledException) when (deadline.IsCancellationRequested)
    {
        throw new TimeoutException("Request budget exceeded");
    }
}
~~~

사용자 취소와 타임아웃이 동시에 관찰되면 위 코드는 사용자 요청을 우선한다. HttpClient.Timeout 자체나 다른 이유로 OperationCanceledException이 발생할 수도 있으므로 일치하지 않는 취소를 잘못된 timeout으로 바꾸지 않는다. 호출자 취소는 재시도하지 않는 것이 일반적이며 일시 네트워크 실패는 남은 deadline 내에서 멱등 요청만 제한적으로 재시도한다.

취소 직후 이미 외부 서비스가 주문을 완료했을 수 있다. 중복 실행 없이 상태를 확인할 수 있게 operation id를 별도 보관한다. 토큰을 생성한 객체는 수명을 소유하고, 하위 호출에는 토큰만 전달한다. Dispose 자체는 취소를 발생시키지 않는다.
