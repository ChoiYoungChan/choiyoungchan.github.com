---
layout: single
lang: en
locale: en-US
title: ".NET dependency injection lifetimes: transient, scoped and singleton"
excerpt: "Understand scope boundaries, captive dependencies and disposal with working C# examples."
description: "Understand scope boundaries, captive dependencies and disposal with working C# examples."
permalink: /en/c-sharp/csharp-dotnet-di-service-lifetime/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2027-01-01 01:08:57 +0900
last_modified_at: 2027-01-01
---

## What if database contexts are shared across requests?
The .NET DI container constructs objects and manages their lifetimes. A wrong lifetime may share per-user state or retain objects too long.
| Lifetime | Meaning |
|---|---|
| Transient | New instance each time it is resolved |
| Scoped | Same instance within a single scope |
| Singleton | One shared instance per container |

ASP.NET Core usually creates one scope per HTTP request. Background services and manually created scopes require an explicit unit-of-work boundary.

## 1. Test the lifetimes
Create a .NET console project and add Microsoft.Extensions.DependencyInjection.
```csharp
using Microsoft.Extensions.DependencyInjection;

var services = new ServiceCollection();
services.AddScoped<RequestContext>();
services.AddSingleton<AppState>();
services.AddTransient<Formatter>();

using var provider = services.BuildServiceProvider(
    new ServiceProviderOptions { ValidateScopes = true });

using var s1 = provider.CreateScope();
using var s2 = provider.CreateScope();

var a = s1.ServiceProvider.GetRequiredService<RequestContext>();
var b = s1.ServiceProvider.GetRequiredService<RequestContext>();
var c = s2.ServiceProvider.GetRequiredService<RequestContext>();

if (!ReferenceEquals(a, b) || ReferenceEquals(a, c))
    throw new Exception("Scoped lifetime violated");

if (!ReferenceEquals(
        s1.ServiceProvider.GetRequiredService<AppState>(),
        s2.ServiceProvider.GetRequiredService<AppState>()))
    throw new Exception("Singleton lifetime violated");

if (ReferenceEquals(
        s1.ServiceProvider.GetRequiredService<Formatter>(),
        s1.ServiceProvider.GetRequiredService<Formatter>()))
    throw new Exception("Transient lifetime violated");

sealed class RequestContext { }
sealed class AppState { }
sealed class Formatter { }
```
The stateless types are used only to demonstrate reference identity. In actual services, lifetimes directly affect concurrency and resource cleanup.

## 2. Captive dependencies
Injecting a scoped service into a singleton may capture request-specific state beyond its intended lifetime. ValidateScopes detects inappropriate resolutions. In a BackgroundService, obtain a fresh scope from IServiceScopeFactory for each work unit.
```csharp
using var scope = scopeFactory.CreateScope();
var scoped = scope.ServiceProvider.GetRequiredService<RequestContext>();
// Execute the operation inside this scope
```
If services require async disposal, use CreateAsyncScope and await using. Never store scoped objects in a long-lived cache or use them outside their scope. Enable ValidateOnBuild as well as ValidateScopes in development tests to catch wiring defects earlier.

## 3. Choosing correctly
Singleton is appropriate for shared thread-safe configuration or caches. Scoped is useful for per-request context and the typical DbContext lifetime. Transient works for lightweight independent services. A transient captured by a singleton can itself live as long as that singleton, so shorter registration lifetime is not an ownership guarantee.

The provider generally disposes IDisposable instances it creates at provider or scope disposal. For externally created instances registered with AddSingleton, the external owner retains disposal responsibility.

## 4. Check the contract
Test isolation between requests, cleanup after disposal, thread safety for singleton calls and failure when resolving scoped services directly from the root provider. Scope validation settings do not change the underlying lifetime contract.

## References

- [Microsoft Learn: Dependency injection in .NET, service lifetimes](https://learn.microsoft.com/en-us/dotnet/core/extensions/dependency-injection#service-lifetimes)
- [Microsoft Learn: Dependency injection guidelines](https://learn.microsoft.com/en-us/dotnet/core/extensions/dependency-injection-guidelines)
