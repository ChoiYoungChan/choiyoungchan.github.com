---
title:  "[C#] C#에서 봉인 클래스(Sealed Class) 및 봉인 Method(Sealed Method)사용법과 설명 완벽 정리 (C# 예시 코드 포함)"
excerpt: Sealed Class and Sealed Method in C#

categories:
  - C Sharp
tags:
  - [C#, Sealed Class, Sealed Method, 봉인 클래스, 봉인 Method]

toc: true
toc_sticky: true
 
date: 2023-01-10
last_modified_at: 2027-01-02
---

## sealed 클래스와 sealed override의 차이

C#의 sealed는 더 이상 상속하거나 재정의할 수 없다는 의도를 지정합니다. 클래스 전체를 봉인하면 파생 클래스를 만들 수 없지만, 부모 클래스에서 제공받은 가상 메서드를 override하는 것은 가능합니다. 메서드 또는 프로퍼티를 봉인할 때는 override와 함께 사용하여 그 뒤의 파생 클래스에서 다시 override하지 못하도록 합니다.

![클래스 봉인과 특정 메서드 봉인의 차이](/assets/images/editorial/csharp-sealed.svg)

## 클래스 봉인 예제

```csharp
using System;

sealed class Rectangle
{
    private readonly int width, height;

    public Rectangle(int width, int height)
    {
        if (width < 0 || height < 0)
            throw new ArgumentOutOfRangeException();
        this.width = width;
        this.height = height;
    }
    public int GetArea() => checked(width * height);
}
class Program
{
    static void Main()
    {
        Console.WriteLine(new Rectangle(4, 5).GetArea());
        // class Derived : Rectangle 은 허용되지 않습니다.
    }
}
```

결과는 20입니다. checked는 int 곱셈이 표현 범위를 넘는 경우 예외를 발생시킵니다.

## 메서드만 봉인하는 예

```csharp
class BaseProcessor
{
    public virtual string Validate() => "base";
}
class InvoiceProcessor : BaseProcessor
{
    public sealed override string Validate() => "invoice rules";
}
class ExportProcessor : InvoiceProcessor
{
    public string Export() => "exported";
    // public override string Validate() => "changed"; // 컴파일 오류
}
```

ExportProcessor 클래스 자체의 상속은 가능하지만 Validate를 다시 override할 수 없습니다. new를 이용한 이름 숨김과 virtual dispatch는 다른 동작입니다.

## 언제 적절한가?

값 객체나 내부 구현에 상속 확장을 허용할 필요가 없다면 클래스 봉인은 계약을 명확하게 만듭니다. 필수 검증 규칙은 유지하면서 하위 클래스에 별도 기능만 허용한다면 sealed override를 고려할 수 있습니다. 단, 테스트 더블을 만드려면 인터페이스로 의존성을 분리하는 방법이 좋습니다. 컴파일러의 가상 호출 최적화 가능성을 이유로 모든 클래스를 무조건 봉인하지 않고 실제 확장 요구사항을 확인합니다.

[Top](#){: .btn .btn--primary }{: .align-right}
