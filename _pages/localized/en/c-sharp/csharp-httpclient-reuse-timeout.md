---
layout: single
lang: en
locale: en-US
title: "HttpClient reuse and timeout design in C#: connection pooling and errors"
excerpt: "Reuse HTTP connections, configure DNS refresh and select per-request deadlines."
description: "Reuse HTTP connections, configure DNS refresh and select per-request deadlines."
permalink: /en/c-sharp/csharp-httpclient-reuse-timeout/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01
---

## Connection management matters
Creating and disposing a HttpClient for every request may waste network resources under sustained traffic. Reusing clients and specifying deadlines are foundational practices for reliable HTTP communication.

## 1. Connection pooling and DNS changes
HttpClient uses pooled connections managed by its handler. Reuse avoids the costs of establishing new connections. However, a long-lived connection can continue using an old IP address after DNS changes. In modern .NET, PooledConnectionLifetime limits reuse of an aged connection, leading subsequent new connections to resolve DNS again. It is not a deadline that aborts an active request.

## 2. Reuse a client and check the response
Run this console example, which sends two GET requests to a public example site.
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
        Console.WriteLine("Timeout or cancellation");
    }
    catch (HttpRequestException ex)
    {
        Console.WriteLine($"HTTP or connection failure: {ex.Message}");
    }
}
```
Create a project with dotnet new console -n HttpExample, replace Program.cs, then run dotnet run. If connectivity and server conditions permit, both requests print HTTP 200 and a body length; the output depends on the live server. Both requests reuse the same client. Disposables are cleaned up when the example exits.

## 3. Distinguish the time limits
| Setting | Scope |
| --- | --- |
| HttpClient.Timeout | Overall client request deadline |
| CancellationToken | Caller-specific cancellation/deadline |
| PooledConnectionLifetime | Limits connection reuse age |

A large download could require 60 seconds while a quick lookup requires three. Pass each operation's token; use CancelAfter for a separate request deadline. Do not mutate general HttpClient settings once requests have begun.

## 4. Production applications
Keep HttpClient for the service lifetime or use ASP.NET Core IHttpClientFactory to manage handlers. Named clients isolate configurations for distinct hosts or credentials. Avoid unconditional retries: transient GET failures differ from potentially duplicate payments or orders. This example prints errors instead of retrying. Separate timeout measurements from protocol errors and failed connections. Include a slow endpoint and a non-2xx test endpoint in integration tests; never assume an HTTP response length proves the application returned correct data.

## References

- [Microsoft Learn: Guidelines for using HttpClient](https://learn.microsoft.com/en-us/dotnet/fundamentals/networking/http/httpclient-guidelines)
- [Microsoft Learn: HttpClient.Timeout](https://learn.microsoft.com/en-us/dotnet/api/system.net.http.httpclient.timeout)
