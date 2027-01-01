---
layout: single
lang: en
locale: en-US
title: "Null Object Pattern: remove repeated null checks for optional dependencies"
excerpt: "Inject an intentional no-op implementation without concealing real failures, using C# examples."
description: "Inject an intentional no-op implementation without concealing real failures, using C# examples."
permalink: /en/design-pattern/null-object-optional-dependency/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2026-12-31
last_modified_at: 2027-01-01 22:45:00 +0900
---

## Why does an optional feature create null checks everywhere?

Imagine a report service that optionally informs an observer about processing events. Checking whether the observer exists at every call couples core business logic to ancillary configuration. The Null Object pattern supplies an intentional no-op implementation instead.

The dependency must genuinely be optional. A null payment or database service is not an acceptable substitute for a failed required dependency.

## 1. Separate the observer contract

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

        // Actual report generation is separate.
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

Business logic no longer branches on the observer's presence. Choose the implementation in the constructor call or dependency injection composition root. Include System and System.Collections.Generic namespaces (or implicit usings) when compiling the snippets.

## 2. A contract that does not conceal failure

Choose NullReportObserver only when the consumer intentionally disables observation. If actual event delivery is required, switching to a no-op following an outage must not be recorded as success.

| Scenario | Appropriate behavior |
|---|---|
| Debug logging not configured | No-op may be valid |
| Payment fails | Handle error and state |
| Required audit record fails | Explicit handling according to service requirements |
| Order does not exist | Distinguishable result, e.g. Not Found |

The domain contract treats required records and convenience observers differently.

## 3. Difference from test doubles

A Null Object can be used in normal production when a secondary operation is not needed. Stubs and fakes are simplified replacements for tests; a spy observes calls.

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

Verify both that the result is maintained without observation and that a configured observer receives the event. Decide what should happen when the observer itself throws.

## 4. Alternatives

Enable nullable reference types and express optionality in the type system. A single conditional may be clearer than a new class. Null Object is helpful when many places consume an optional interface, and no-op behavior is a legitimate part of the contract.

### Practical verification

Use the same service test for the silent and recording implementations. Check a missing or blank report identifier raises an error in both. If the observer is mandatory, enforce the contract before creation rather than swallowing the exception.

## References

- [Microsoft Learn: NullLogger](https://learn.microsoft.com/en-us/dotnet/api/microsoft.extensions.logging.abstractions.nulllogger)
- [Microsoft Learn: Nullable reference types](https://learn.microsoft.com/en-us/dotnet/csharp/nullable-references)
