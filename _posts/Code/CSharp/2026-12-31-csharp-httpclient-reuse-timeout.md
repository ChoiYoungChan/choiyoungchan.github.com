---
title: "[C#] HttpClient 재사용과 타임아웃 설정: 안정적인 HTTP 요청 작성하기"
excerpt: "매번 HttpClient를 생성하는 문제와 연결 풀, PooledConnectionLifetime, HTTP 타임아웃 및 응답 오류 처리 방식을 .NET 예제로 정리합니다."
categories:
  - C Sharp
tags:
  - C#
  - HttpClient
  - HTTP
  - Timeout
  - NET
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02
permalink: /c-sharp/csharp-httpclient-reuse-timeout/
---

## HTTP 요청이 많아질수록 연결 관리가 중요한 이유

서버의 데이터를 조회하는 C# 프로그램에서 HTTP 요청 하나를 보낼 때마다 `new HttpClient()`를 만들고 폐기하는 코드를 작성하는 경우가 있습니다. 소수의 요청에서는 큰 문제가 드러나지 않을 수 있지만, 서버 애플리케이션이 지속적으로 요청을 보낼 경우 연결을 반복해서 만들고 종료하면서 네트워크 자원을 낭비할 수 있습니다. **HttpClient를 적절히 재사용하고 요청 시간 제한을 명시하는 것이 안정적인 HTTP 통신의 출발점입니다.**

## 1. 연결 풀과 DNS 변경

HttpClient는 요청에 사용하는 연결을 관리합니다. 이미 연결된 서버에 다시 요청할 때 적절한 연결을 재사용하면 매번 새 연결을 만드는 비용을 줄일 수 있습니다. 다만 기존 연결이 계속 살아 있다면 서버의 IP 주소가 변경되어도 새 DNS 결과를 즉시 적용하지 못할 수 있습니다.

현대 .NET에서 `SocketsHttpHandler.PooledConnectionLifetime`을 설정하면 일정 시간이 지난 연결을 새 요청에 재사용하지 않도록 유도할 수 있습니다. 새 연결이 만들어질 때 DNS를 다시 조회하게 됩니다. 이 설정은 실행 중인 요청을 설정 시간에 강제 취소하는 타임아웃이 아닙니다.

## 2. HttpClient 재사용과 상태 확인 실습

.NET 콘솔 애플리케이션에서 아래 코드를 실행합니다. 예제는 두 번 같은 공개 사이트에 GET 요청을 보내고 HTTP 성공 상태를 검사합니다. 실제 서비스에서는 목적지 URL을 원하는 API로 바꿉니다.

```csharp
using System;
using System.Net.Http;
using System.Threading.Tasks;

using var handler = new SocketsHttpHandler
{
    PooledConnectionLifetime = TimeSpan.FromMinutes(2)
};

using var client = new HttpClient(handler, disposeHandler: false)
{
    Timeout = TimeSpan.FromSeconds(10)
};

for (int i = 0; i < 2; i++)
{
    try
    {
        using var response = await client.GetAsync("https://example.com/");
        response.EnsureSuccessStatusCode();
        string html = await response.Content.ReadAsStringAsync();
        Console.WriteLine($"Request {i + 1}: {(int)response.StatusCode}, {html.Length} chars");
    }
    catch (OperationCanceledException)
    {
        Console.WriteLine("시간 초과 또는 요청 취소");
    }
    catch (HttpRequestException ex)
    {
        Console.WriteLine($"HTTP 또는 연결 실패: {ex.Message}");
    }
}
```

실행 방법은 `dotnet new console -n HttpExample`으로 프로젝트를 만든 뒤 `Program.cs`를 교체하고 `dotnet run`을 실행하는 것입니다. 인터넷과 사이트가 정상적인 경우 두 요청 모두 200 상태와 HTML 길이를 출력합니다. HTML 길이나 응답 상태는 서버 상황에 따라 달라질 수 있습니다. 두 요청은 같은 client를 사용합니다. 콘솔 프로그램 종료 시 자원이 정리됩니다.

## 3. Timeout과 CancellationToken의 차이

| 기능 | 적용 범위 |
| --- | --- |
| HttpClient.Timeout | 해당 클라이언트의 요청에 적용되는 시간 제한 |
| CancellationToken | 호출자가 특정 요청을 취소하거나 별도 시간 제한을 적용 |
| PooledConnectionLifetime | 연결을 새 요청에 재사용하는 수명을 제한 |

예를 들어 다운로드는 60초, 짧은 조회는 3초라는 서로 다른 제한이 필요할 수 있습니다. 각 요청에 적절한 취소 토큰을 전달할 수 있으며, 클라이언트의 Timeout과 별도로 `CancellationTokenSource.CancelAfter()`를 사용합니다. 이미 요청을 시작한 HttpClient의 공통 속성을 매번 변경하는 방식은 피합니다.

## 4. 실제 앱에 적용할 때

장시간 실행하는 앱에서는 HttpClient 인스턴스를 앱 또는 서비스의 수명 동안 유지하고 재사용하거나, ASP.NET Core의 `IHttpClientFactory`를 사용해 핸들러 수명을 관리할 수 있습니다. 서로 다른 인증 헤더나 API 호스트를 사용하는 경우 이름별 클라이언트 구성을 적용하면 공유 설정이 섞일 가능성을 줄일 수 있습니다.

시간 초과를 무조건 재시도하는 것도 피해야 합니다. GET처럼 읽기 요청에 대한 일시적인 실패와 주문·결제처럼 중복 실행이 위험한 요청은 다르게 처리해야 합니다. 현재 예제는 재시도 대신 오류를 명시적으로 출력합니다. 연결 수명과 타임아웃은 호출하는 서비스의 특성에 맞게 결정합니다.


## 헤더 이후 본문 스트리밍에도 시간과 크기 제한 적용

![헤더 이후 본문 스트리밍에도 시간과 크기 제한 적용](/assets/images/editorial/csharp-csharp-httpclient-reuse-timeout-deep-dive.svg)

ResponseHeadersRead를 지정하면 응답 헤더를 읽은 뒤 GetAsync가 반환합니다. 기본 HttpClient.Timeout은 이 경우 이후 본문 읽기에 적용되지 않으므로 독립적인 제한이 필요합니다. [Microsoft HttpCompletionOption 문서](https://learn.microsoft.com/en-us/dotnet/api/system.net.http.httpcompletionoption).

~~~csharp
using System.Net.Http;
using System.Threading;
using System.Threading.Tasks;
using System;

static async Task<long> DownloadAsync(HttpClient client, Uri uri, CancellationToken caller) {
    using var deadline = CancellationTokenSource.CreateLinkedTokenSource(caller);
    deadline.CancelAfter(TimeSpan.FromSeconds(5));
    using var response = await client.GetAsync(uri,HttpCompletionOption.ResponseHeadersRead,deadline.Token);
    response.EnsureSuccessStatusCode();
    using var stream = await response.Content.ReadAsStreamAsync(deadline.Token);
    byte[] buffer = new byte[8192];
    long total=0;
    while (true) {
        int n=await stream.ReadAsync(buffer.AsMemory(),deadline.Token);
        if(n==0) break;
        total += n;
        if(total > 1_000_000) throw new InvalidOperationException("response too large");
    }
    return total;
}
~~~

.NET 6 이상에서 재사용 client와 URI, 호출자 취소 토큰을 넘깁니다. 정상 응답은 읽은 바이트 수를 반환하고 1MB 초과는 오류, 전체 5초 경과 시 연결된 토큰이 취소됩니다. 호출자 cancellation이 들어왔는지 구분하려면 catch (OperationCanceledException) when (caller.IsCancellationRequested)로 사용자 취소를 먼저 분류합니다. 테스트 서버에서 헤더는 빨리 반환하지만 본문이 지연되는 경로, 크기 초과, HTTP 503, 정상 200을 준비합니다. 자동 재시도는 전체 deadline 안에서 재시도 횟수·backoff·Retry-After를 관리하고 쓰기 호출에는 멱등성 정책을 적용합니다. 요청별 인증 헤더는 공유 DefaultRequestHeaders를 경쟁적으로 변경하지 말고 HttpRequestMessage에 지정합니다. .NET 런타임이 없어 샘플은 정적 검토했습니다.

### 참고 자료

- [Microsoft Learn: Guidelines for using HttpClient](https://learn.microsoft.com/en-us/dotnet/fundamentals/networking/http/httpclient-guidelines)
- [Microsoft Learn: HttpClient.Timeout](https://learn.microsoft.com/en-us/dotnet/api/system.net.http.httpclient.timeout)
- [CancellationToken 사용법](/c-sharp/csharp-cancellation-token/)

[Top](#){: .btn .btn--primary }{: .align-right}
