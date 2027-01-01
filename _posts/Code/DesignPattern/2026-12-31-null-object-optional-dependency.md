---
title: "[Design Pattern] Null Object Pattern: 선택적 의존성의 null 분기 줄이기"
excerpt: "의도적으로 동작하지 않는 구현을 주입해 null 검사를 줄이고 실제 오류를 숨기지 않는 설계를 C# 예제로 설명합니다."
categories:
  - Design Pattern
tags:
  - Design Pattern
  - Null Object
  - C#
  - Dependency Injection
  - Testing
toc: true
toc_sticky: true
date: 2026-12-31
last_modified_at: 2027-01-02 04:40:00 +0900
permalink: /design-pattern/null-object-optional-dependency/
---

## 선택적인 기능 때문에 모든 코드에 null 검사가 생긴다면?

보고서 생성 서비스가 선택적으로 처리 이벤트를 관찰자에게 알린다고 하자. 관찰자가 설정되지 않았을 때 매번 if (observer != null)을 추가하면 핵심 업무 로직이 부수 기능의 존재 여부와 결합된다. 의도적으로 아무 일도 하지 않는 구현을 기본으로 제공하는 방법이 Null Object 패턴이다.

중요한 전제는 그 기능이 실제로 선택적이라는 것이다. 필수 데이터베이스나 결제 서비스에 Null Object를 적용해 장애를 숨기는 것은 잘못된 사용이다.

## 1. 이벤트 관찰자를 인터페이스로 분리

```csharp
public interface IReportObserver
{
    void OnCreated(string reportId);
}

public sealed class NullReportObserver : IReportObserver
{
    public void OnCreated(string reportId) { }
}

public sealed class ConsoleReportObserver : IReportObserver
{
    public void OnCreated(string reportId)
        => Console.WriteLine($"created {reportId}");
}

public sealed class ReportService
{
    private readonly IReportObserver observer;

    public ReportService(IReportObserver observer)
        => this.observer = observer ?? throw new ArgumentNullException(nameof(observer));

    public string Create(string id)
    {
        if (string.IsNullOrWhiteSpace(id))
            throw new ArgumentException("report ID required", nameof(id));

        // 실제 보고서 생성 작업은 별도
        observer.OnCreated(id);
        return id;
    }
}
```

```csharp
var silent = new ReportService(new NullReportObserver());
silent.Create("R-001");

var visible = new ReportService(new ConsoleReportObserver());
visible.Create("R-002");
```

업무 코드에서는 관찰자가 존재하는지 분기하지 않는다. 어떤 구현을 사용할지 선택하는 책임은 생성 시점이나 DI composition root에 둔다.

## 2. 실패를 숨기지 않는 계약

NullReportObserver는 사용자가 관찰 기능을 사용하지 않는 것으로 결정했을 때만 선택한다. 실제 이벤트 전달이 필요한 서비스가 장애가 났다면 갑자기 Null Object로 교체해 성공으로 기록해서는 안 된다.

| 상황 | 적절한 동작 |
| --- | --- |
| 선택적 디버깅 로그 미설정 | No-op 가능 |
| 결제 실패 | 오류 및 상태 처리 |
| 필수 보안 감사 기록 실패 | 서비스 요구사항에 맞는 명시적 오류 처리 |
| 존재하지 않는 주문 | Not Found 등 구분 가능한 결과 |

필수 기록과 편의를 위한 관찰자는 도메인 계약에서 서로 다르게 다룬다.

## 3. 테스트 대역과의 차이

Null Object는 부수 동작이 필요 없는 정상 운영에서도 사용할 수 있다. Stub이나 Fake는 테스트 목적의 간단한 대역이고, Spy는 호출 내용을 관찰하기 위한 대역이다.

```csharp
public sealed class RecordingObserver : IReportObserver
{
    public List<string> Seen { get; } = new();
    public void OnCreated(string reportId) => Seen.Add(reportId);
}

// 테스트 메서드 내부
var spy = new RecordingObserver();
var service = new ReportService(spy);
service.Create("R-003");
if (spy.Seen.Count != 1 || spy.Seen[0] != "R-003")
    throw new Exception("observer contract violated");
```

선택 기능이 없을 때 정상 결과가 유지되는지와 실제 관찰자가 등록됐을 때 이벤트가 전달되는지를 각각 검증한다. 필요한 경우 관찰자 자체의 예외를 어떻게 처리할지 명시적으로 결정한다.

## 4. 관련 선택지

Nullable reference types를 활성화하고 선택적 참조 여부를 타입으로 표현하는 방법도 있다. 단순한 한 곳의 분기라면 null 검사가 더 명확할 수 있다. Null Object는 여러 위치에서 반복적으로 같은 선택적 인터페이스를 소비하고, 무동작이 정상적인 계약인 경우에 고려한다.


![선택적 관찰자 계약을 생성 시점에 명시한다.](/assets/images/editorial/designpattern-null-object-optional-dependency-deep-dive.svg)

*선택적 관찰자 계약을 생성 시점에 명시한다.*

## 5. 실제 관찰자 실패와 무동작을 구분하는 테스트

Null Object가 선택된 경우에는 아무 일도 하지 않는 것이 정상이다. 하지만 실제 관찰자의 오류를 catch해서 무동작 객체로 바꿔 성공을 반환하면 호출자가 장애를 알 수 없다. 다음은 위 ReportService의 예외 전파를 확인한다.

~~~csharp
public sealed class FailingObserver : IReportObserver
{
    public void OnCreated(string reportId)
        => throw new InvalidOperationException("observer failed");
}
~~~

테스트 메서드 내부:

~~~csharp
var service = new ReportService(new FailingObserver());
bool failed = false;
try { service.Create("R-004"); }
catch (InvalidOperationException) { failed = true; }
if (!failed) throw new Exception("failure was hidden");
~~~

위 예제는 생성 처리와 관찰자의 부작용이 한 호출에 들어간 경우이다. 보고서가 이미 저장됐는데 이벤트 통지가 실패했다면 단순 예외 재시도로 보고서를 중복 생성할 수 있다. 실제 필수 통지는 outbox와 idempotency key를 이용해 재시도 가능한 구조로 분리하고, 선택적 telemetry는 사용자 작업의 성공 여부와 별도로 오류를 기록한다.

상태 없는 NullReportObserver는 singleton으로 재사용할 수 있다. 내부 카운터나 mutable collection이 있는 구현은 단순 singleton으로 공유할 때 동시성 문제를 검토해야 한다. null을 객체로 대체하는 것과 오류 자체를 무시하는 것은 같은 설계가 아니다.

## 참고 자료

- [Microsoft Learn: NullLogger](https://learn.microsoft.com/en-us/dotnet/api/microsoft.extensions.logging.abstractions.nulllogger)
- [Microsoft Learn: Nullable reference types](https://learn.microsoft.com/en-us/dotnet/csharp/nullable-references)