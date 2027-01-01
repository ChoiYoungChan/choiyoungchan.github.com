---
title:  "[C#] 클래스 형변환(is, as) 설명 및 C# 샘플 코드"
excerpt: Class type conversion

categories:
  - C Sharp
tags:
  - [C#, Cpp, is, as, 형변환, 클래스 형변환]

toc: true
toc_sticky: true
 
date: 2024-12-27
last_modified_at: 2027-01-02
---

## 형변환이 필요한 이유

기본 클래스 또는 인터페이스로 객체를 전달할 수 있지만, 실제 객체의 구체적인 기능을 사용해야 하는 경우가 있습니다. is 패턴으로 런타임 타입을 검사하고 변수까지 바인딩하거나 as를 사용하여 변환 실패를 null로 처리합니다. 참조 형변환은 기존 객체의 정체성을 바꾸지 않습니다.

![기본 타입 참조의 런타임 타입과 변환 결과](/assets/images/editorial/csharp-is-as.svg)

## 실행 예제

~~~csharp
#nullable enable
using System;

interface IPrintable { string Print(); }
class Document { }
class Report : Document, IPrintable
{
    public string Print() => "report";
}
class Draft : Document { }

static class Program
{
    static void Main()
    {
        Document doc = new Report();
        if (doc is IPrintable printable)
            Console.WriteLine(printable.Print());

        Report? report = doc as Report;
        Console.WriteLine(ReferenceEquals(doc, report)); // True
        Document draft = new Draft();
        Console.WriteLine((draft as Report) is null); // True
        object boxed = 42;
        Console.WriteLine(boxed is int value && value == 42); // True
        int? maybe = boxed as int?;
        Console.WriteLine(maybe == 42); // True
    }
}
~~~

실제 런타임 객체는 Report 그대로이고, 타입에 맞는 참조를 하나 더 얻습니다. null은 is 타입 패턴을 만족하지 않습니다. as는 참조형과 nullable 값 형식을 대상으로 하며 일반 non-nullable int 등에는 사용할 수 없습니다. as는 사용자 정의 변환 연산자를 호출하지 않습니다.

## 선택 기준

| 표현 | 실패 시 |
|---|---|
| obj is T value | false, 성공할 때 value 바인딩 |
| obj as T (가능한 타입) | null |
| (T)obj | 유효하지 않은 변환이면 예외 |
| 숫자 변환 | 별도의 숫자 변환 규칙 적용 |

다운캐스팅을 반복하기보다는 필요한 동작을 인터페이스로 정의하는 편이 적절합니다. 컴파일러가 이미 타입을 아는 곳에서 is/as 검사를 반복하면 복잡해집니다. 여러 타입이 허용되는 인터페이스 경계에서만 검사를 진행하고 unknown 유형의 처리 방법을 정하세요.

## 기존 비교 그림
![is와 as 연산의 비교 참고 그림](https://github.com/user-attachments/assets/7d7d75ce-9677-41d4-82c1-a0b8d7b74af7)

위 그림에 보충하여 nullable 값 타입의 as 변환도 허용된다는 점, is 패턴이 타입 검사와 바인딩을 동시에 수행한다는 점을 기억하세요.

[Microsoft Learn: 타입 검사와 변환 연산자](https://learn.microsoft.com/dotnet/csharp/language-reference/operators/type-testing-and-cast)

[Top](#){: .btn .btn--primary }{: .align-right}
