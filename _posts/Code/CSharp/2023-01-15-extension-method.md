---
title:  "[C#] C#에서 확장 Method(Extension Method)사용법과 설명 완벽 정리 (C# 예시 코드 포함)"
excerpt: Extension Method in C#

categories:
  - C Sharp
tags:
  - [C#, Extension Method, 확장 Method]

toc: true
toc_sticky: true
 
date: 2023-01-15
last_modified_at: 2027-01-02
---

## 확장 메서드의 핵심

기존 타입을 수정하거나 상속하지 않고 인스턴스 메서드처럼 새 함수를 호출할 수 있게 하는 C# 문법입니다. 컴파일러는 호출을 정적 메서드로 바꿉니다. 원래 클래스의 멤버가 실제로 추가되는 것은 아니며 private 필드에도 접근하지 못합니다.

![확장 메서드 호출이 정적 메서드로 변환되는 과정](/assets/images/editorial/csharp-extension-method.svg)

## 문자열의 첫 글자 변환

~~~csharp
using System;

public static class StringExtensions
{
    public static string? UpperFirst(this string? value)
    {
        if (string.IsNullOrEmpty(value)) return value;
        return char.ToUpperInvariant(value[0]) + value.Substring(1);
    }
}

public class Program
{
    public static void Main()
    {
        string? name = "hello";
        Console.WriteLine(name.UpperFirst()); // Hello
        Console.WriteLine(StringExtensions.UpperFirst(name)); // Hello
        Console.WriteLine(((string?)null).UpperFirst() is null); // True
    }
}
~~~

.NET 콘솔 프로젝트에서 Nullable을 활성화한 예시입니다. 두 호출 형태 모두 유효합니다. 첫 인자를 this로 표시하면 확장 호출이 가능할 뿐 정적 호출이 금지되지는 않습니다. null 수신도 실제로는 정적 함수에 null을 전달하는 것이므로 직접 처리할 수 있습니다.

## 선택 우선순위와 범위

- 적용 가능한 일반 인스턴스 멤버가 있으면 확장 메서드보다 우선합니다.
- 확장 메서드의 namespace가 범위 내에 있어야 합니다.
- 동일 이름의 확장 메서드 여러 개가 적용되면 오버로드 선택이 모호해질 수 있습니다.
- char 기반 예제는 UTF-16 코드 단위 하나를 변환하는 단순 예제입니다. 모든 언어의 문자·결합문자 처리나 단어의 제목 대문자 변환을 보장하지 않습니다.

## 실무: 반복되는 상태 판정

~~~csharp
public static class OrderExtensions
{
    public static bool CanShip(this OrderStatus status)
        => status == OrderStatus.Paid;
}
public enum OrderStatus { Draft, Paid, Shipped }
~~~

여러 화면에서 주문 상태를 확인할 때 일관된 읽기 전용 규칙으로 활용할 수 있습니다. 다만 주문을 실제로 변경하는 복잡한 도메인 규칙은 도메인 객체의 메서드나 전용 서비스로 구현하는 편이 책임을 명확하게 합니다.

[Microsoft Learn: Extension members](https://learn.microsoft.com/dotnet/csharp/programming-guide/classes-and-structs/extension-methods)

[Top](#){: .btn .btn--primary }{: .align-right}
