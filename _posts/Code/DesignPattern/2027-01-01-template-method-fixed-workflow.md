---
title: "[Design Pattern] Template Method: 공통 처리 순서는 유지하고 세부 구현만 바꾸기"
excerpt: "템플릿 메서드의 고정된 알고리즘 구조와 hook, Strategy와의 차이, 예외 발생 시 검증 방법을 C#으로 설명합니다."
categories:
  - Design Pattern
tags:
  - Design Pattern
  - Template Method
  - C#
  - Inheritance
  - Software Architecture
toc: true
toc_sticky: true
date: 2027-01-01 00:16:01 +0900
last_modified_at: 2027-01-02 03:40:00 +0900
permalink: /design-pattern/template-method-fixed-workflow/
---

## 기능마다 공통 처리 순서를 반복 작성해야 한다면?

CSV와 JSON으로 생성하는 보고서는 출력 형식이 달라도 입력 확인, 콘텐츠 작성, 결과 저장의 순서는 같을 수 있다. 각 구현이 모든 절차를 따로 작성하면 일부 클래스에서 필수 단계가 누락되기 쉽다. 공통 처리 순서를 부모 클래스에 정의하고 세부 단계만 서브 클래스에서 구현하는 것이 Template Method 패턴이다.

## 1. C# 예제

```csharp
using System.Text.Json;

public abstract class ReportExporter
{
    // 일반 메서드이며 virtual이 아니므로 정상적인 override 대상이 아니다.
    public string Export(IReadOnlyList<int> values)
    {
        if (values.Count == 0)
            throw new ArgumentException("No data");

        var result = Render(values);
        if (string.IsNullOrWhiteSpace(result))
            throw new InvalidOperationException("Empty export");

        return result;
    }

    protected abstract string Render(IReadOnlyList<int> values);
}

public sealed class CsvExporter : ReportExporter
{
    protected override string Render(IReadOnlyList<int> values)
        => "value\n" + string.Join("\n", values);
}

public sealed class JsonExporter : ReportExporter
{
    protected override string Render(IReadOnlyList<int> values)
        => JsonSerializer.Serialize(values);
}
```

```csharp
ReportExporter csv = new CsvExporter();
ReportExporter json = new JsonExporter();
var data = new[] { 10, 20 };

if (csv.Export(data) != "value\n10\n20")
    throw new Exception("CSV mismatch");
if (json.Export(data) != "[10,20]")
    throw new Exception("JSON mismatch");
```

부모 클래스는 Export의 공통적인 검증 및 반환 순서를 관리한다. 서브 클래스에서는 Render라는 확장 지점만 담당한다. 실제 CSV가 임의 문자열이나 다중 열을 포함하는 경우 값의 escaping 및 인코딩이 올바른지 검증하고 검증된 CSV 라이브러리를 고려한다.

## 2. Strategy와 차이

Template Method는 상속을 활용해 알고리즘의 구조를 공유하고 일부 단계만 재정의한다. Strategy는 별도 객체 또는 함수로 알고리즘을 넘겨 실행한다. 공통 흐름이 많은 다양한 구현이 있고 생성 후 변경되지 않는다면 Template Method를 고려할 수 있다. 단일 실행 중에 전략을 쉽게 조합·교체해야 한다면 Strategy 또는 함수 조합이 더 적합할 수 있다.

## 3. 상속 구조를 과도하게 만들지 않는다

서브 클래스가 부모 클래스의 필드를 직접 조작하거나 부모 메서드의 호출 순서를 암묵적으로 알아야 한다면 결합도가 높아진다. 필요한 입력은 매개변수로 전달하고 확장 지점의 출력 계약을 문서화한다. 선택적 hook이 많아지거나 단계 순서 자체가 구현마다 달라진다면 명시적인 협력 객체 기반 파이프라인을 검토한다.

## 4. 실제 테스트

- 빈 입력이 모든 구현에서 동일하게 거부되는지.
- 출력이 빈 문자열일 때 공통 검증이 동작하는지.
- 세부 구현의 정상 결과 형식이 계약과 일치하는지.
- 렌더링 중 예외 발생 시 이후 파일 저장이나 상태 갱신이 잘못 진행되지 않는지.

상속을 통한 공통화는 코드 중복을 없애는 수단이다. 검증, 오류 처리, 저장의 실제 업무 순서가 모든 구현에서 동일해야 한다는 전제를 먼저 확인한다.


![고정된 공통 처리 흐름 안에서 구현별 확장 지점을 교체한다.](/assets/images/editorial/designpattern-template-method-fixed-workflow-deep-dive.svg)

*고정된 공통 처리 흐름 안에서 구현별 확장 지점을 교체한다.*

## 5. 잘못된 서브 클래스도 계약을 지키게 하는 테스트

모든 exporter가 빈 입력과 빈 출력에 대해 같은 동작을 보이는지 확인한다. 기존 타입에 다음 실패 구현을 추가하여 부모 클래스의 공통 검증이 실제로 동작하는지 테스트할 수 있다.

~~~csharp
public sealed class BrokenExporter : ReportExporter
{
    protected override string Render(IReadOnlyList<int> values) => "";
}
// 별도 테스트 메서드 내부:
static void CheckFailure<T>(Action action) where T : Exception
{
    try { action(); }
    catch (T) { return; }
    throw new Exception("Expected " + typeof(T).Name);
}
static void TestContract()
{
    ReportExporter broken = new BrokenExporter();
    CheckFailure<InvalidOperationException>(() => broken.Export(new[]{1}));
    CheckFailure<ArgumentException>(() => new CsvExporter().Export(Array.Empty<int>()));
}
~~~

예외가 나면 결과를 저장하지 않는 것이 계약이라면 Export가 성공적으로 반환된 후에만 저장 계층을 호출한다. 입력 목록을 서브 클래스가 변경할 수 있다면 불변 복사본을 넘기거나 읽기 전용 계약을 명시한다. IReadOnlyList 자체는 가리키는 객체의 완전한 불변성을 보장하지 않는다.

상속 없이도 Validate → render delegate → ValidateOutput의 순서를 고정한 함수로 동일한 흐름을 만들 수 있다. 실행 중에 렌더러와 저장기를 조합해야 한다면 delegate/Strategy가 간결하다. 부모 클래스의 public 메서드를 new로 숨기면 호출 대상의 정적 타입에 따라 다른 메서드가 실행될 수 있으므로 공통 계약은 ReportExporter 인터페이스를 통해 호출하도록 한다.

## 참고 자료

- [Microsoft Learn: Abstract and sealed classes](https://learn.microsoft.com/en-us/dotnet/csharp/programming-guide/classes-and-structs/abstract-and-sealed-classes-and-class-members)
- [Microsoft Learn: Polymorphism](https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/object-oriented/polymorphism)