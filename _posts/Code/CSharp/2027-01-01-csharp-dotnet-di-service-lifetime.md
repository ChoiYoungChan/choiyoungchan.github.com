---
title: "[C#] .NET DI 서비스 수명: Singleton·Scoped·Transient를 올바르게 선택하기"
excerpt: "Microsoft.Extensions.DependencyInjection의 수명과 captive dependency, 스코프 경계를 실습 예제로 정리합니다."
categories:
  - C Sharp
tags:
  - C#
  - NET
  - Dependency Injection
  - Service Lifetime
  - ASP.NET Core
toc: true
toc_sticky: true
date: 2027-01-01 01:08:57 +0900
last_modified_at: 2027-01-02
permalink: /c-sharp/csharp-dotnet-di-service-lifetime/
---

## 데이터베이스 연결이 여러 요청에서 공유된다면?

.NET의 의존성 주입(DI) 컨테이너는 등록된 서비스를 구성하고 수명을 관리한다. 등록 방식에 따라 새로운 인스턴스를 언제 만들고 언제 폐기하는지가 다르다. 수명을 잘못 선택하면 사용자별 상태가 요청 사이에 공유되거나 객체가 예상보다 오래 유지될 수 있다.

| 수명 | 일반적인 의미 |
| --- | --- |
| Transient | 서비스 해석 과정에서 요청할 때마다 새 인스턴스 |
| Scoped | 하나의 스코프 안에서 동일 인스턴스 |
| Singleton | 컨테이너 수명 동안 공유 인스턴스 |

ASP.NET Core에서는 보통 하나의 HTTP 요청을 하나의 스코프로 관리한다. 직접 생성한 스코프나 백그라운드 서비스에서는 그 규칙을 별도로 적용한다.

## 1. 수명 실습

.NET 콘솔 프로젝트에 Microsoft.Extensions.DependencyInjection 패키지가 설치되어 있다고 가정한다.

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

이 예제의 객체는 상태가 없지만 실제 서비스에서는 수명이 동시성 및 자원 정리에 직접 영향을 준다.

## 2. Captive dependency

Singleton 안에 Scoped 서비스를 생성자에서 주입하면 더 짧은 수명의 객체가 Singleton에 포획될 수 있다. 요청별 상태가 여러 요청에 공유되거나 폐기 시점이 잘못될 수 있기 때문이다. ValidateScopes를 활성화하면 이러한 잘못된 해석을 탐지하는 데 도움이 된다.

백그라운드 작업에서 Scoped 서비스를 호출할 필요가 있다면 IServiceScopeFactory를 통해 업무 단위별 스코프를 만들고 완료 시 정리한다.

```csharp
using var scope = scopeFactory.CreateScope();
var scoped = scope.ServiceProvider.GetRequiredService<RequestContext>();
// 이 스코프 내부에서 업무 실행
```

비동기 폐기가 필요한 서비스를 포함한다면 CreateAsyncScope와 await using을 검토한다. 스코프 내부 객체를 장기 캐시하거나 범위 밖에서 다시 사용하면 계약 위반을 만들 수 있다.

## 3. 선택 기준

Singleton은 설정 캐시나 thread-safe한 공유 서비스처럼 전체 프로세스에서 안전하게 공유 가능한 상태에 적합하다. Scoped는 요청마다 달라지는 상태나 일반적인 DbContext 수명에 적합하다. Transient는 독립적인 가벼운 서비스에 편리하다. 하지만 Singleton 객체가 Transient를 주입받으면 그 특정 인스턴스도 Singleton만큼 오래 남을 수 있다는 점을 고려한다.

DI 컨테이너가 생성한 IDisposable 객체는 일반적으로 컨테이너 또는 스코프가 폐기를 관리한다. 직접 생성해 등록한 인스턴스의 소유권은 별도 문서를 확인한다.

## 4. 확인 항목

서로 다른 요청에서 상태가 분리되는지, 공급자 종료 후 자원이 정상 정리되는지, Singleton의 동시 호출이 thread-safe한지 테스트한다. 개발 환경의 scope validation이 꺼졌더라도 수명 계약은 그대로 유지되어야 한다.


## 백그라운드 작업마다 스코프를 만들고 정리하기

![백그라운드 작업마다 스코프를 만들고 정리하기](/assets/images/editorial/csharp-csharp-dotnet-di-service-lifetime-deep-dive.svg)

Singleton으로 등록한 작업 실행기가 DB 또는 요청 단위 서비스를 사용할 때 업무마다 Scope를 만드는 방법입니다. 아래는 .NET 6 이상 콘솔 프로젝트에서 Microsoft.Extensions.DependencyInjection 패키지를 사용하는 실습입니다.

~~~csharp
using Microsoft.Extensions.DependencyInjection;
using System;
using System.Threading.Tasks;

var services = new ServiceCollection();
services.AddScoped<Unit>();
services.AddSingleton<JobRunner>();
await using var provider = services.BuildServiceProvider(
    new ServiceProviderOptions { ValidateScopes = true, ValidateOnBuild = true });
var runner = provider.GetRequiredService<JobRunner>();
var first = await runner.Run();
var second = await runner.Run();
if (first == second) throw new Exception("scope reused");
if (Unit.Disposed != 2) throw new Exception("scope not disposed");

sealed class Unit : IAsyncDisposable {
    public Guid Id { get; } = Guid.NewGuid();
    public static int Disposed;
    public ValueTask DisposeAsync() {
        System.Threading.Interlocked.Increment(ref Disposed);
        return ValueTask.CompletedTask;
    }
}
sealed class JobRunner {
    readonly IServiceScopeFactory scopes;
    public JobRunner(IServiceScopeFactory scopes) => this.scopes = scopes;
    public async Task<Guid> Run() {
        await using var scope = scopes.CreateAsyncScope();
        var unit = scope.ServiceProvider.GetRequiredService<Unit>();
        return await Task.FromResult(unit.Id);
    }
}
~~~

두 작업은 서로 다른 Guid를 얻고 두 scope가 폐기됩니다. await using은 작업이 예외로 끝나도 비동기 DisposeAsync를 호출합니다. Singleton은 thread-safe해야 하고 Scoped가 자동으로 thread-safe해지는 것은 아닙니다. 실제 EF Core DbContext를 하나의 scope에 보관하고 동시에 여러 작업에서 쓰는 설계는 피하며 각 동시 업무의 scope를 분리합니다. ValidateOnBuild와 ValidateScopes는 잘못된 수명 조합을 조기에 발견하는 데 유용하지만 서비스 locator나 factory 내부의 모든 실행 경로를 검사하지는 못합니다. 외부에서 생성하여 등록한 객체는 컨테이너가 자동 폐기하지 않는다는 문서 규칙을 확인하세요. 예제는 .NET 런타임이 없는 환경에서 정적으로 검토했습니다.

## 참고 자료

- [Microsoft Learn: Dependency injection in .NET, service lifetimes](https://learn.microsoft.com/en-us/dotnet/core/extensions/dependency-injection#service-lifetimes)
- [Microsoft Learn: Dependency injection guidelines](https://learn.microsoft.com/en-us/dotnet/core/extensions/dependency-injection-guidelines)

[Top](#){: .btn .btn--primary }{: .align-right}
