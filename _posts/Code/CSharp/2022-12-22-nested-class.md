---
title:  "[C#] C#에서 중첩 클래스(Nested Class)사용법과 설명 완벽 정리 (C# 예시 코드 포함)"
excerpt: InnerClass in C#

categories:
  - C Sharp
tags:
  - [C#, InnerClass, 중첩 클래스]

toc: true
toc_sticky: true
 
date: 2022-12-22
last_modified_at: 2027-01-02
---

## 중첩 클래스의 용도

중첩 타입은 관련된 타입을 가까이 배치하고 API 이름을 정리할 때 유용합니다. 예를 들어 주문의 검증 결과는 다른 의미의 Result와 섞이지 않도록 Order.Result로 표현할 수 있습니다. C#에서 중첩 클래스는 자동으로 바깥 클래스의 인스턴스를 보유하지 않습니다.

![중첩 타입과 바깥 객체의 참조 관계](/assets/images/editorial/csharp-nested-class.svg)

## 예제: 주문의 결과와 검증기

~~~csharp
using System;

public sealed class Order
{
    private readonly int quantity;
    public Order(int quantity) => this.quantity = quantity;

    public sealed class Result
    {
        public bool Valid { get; }
        public Result(bool valid) => Valid = valid;
    }

    private sealed class Validator
    {
        public Result Check(Order order)
            => new Result(order.quantity > 0);
    }

    public Result Validate() => new Validator().Check(this);
}

public static class Program
{
    public static void Main()
    {
        Order.Result valid = new Order(3).Validate();
        Console.WriteLine(valid.Valid); // True
        Console.WriteLine(new Order(0).Validate().Valid); // False
        // new Order.Validator(); // private 접근 오류
    }
}
~~~

중첩 클래스 Validator가 Order의 private 멤버를 참조할 수 있지만 Order 객체를 매개변수로 전달했습니다. public Result는 다른 클래스에서도 그대로 사용할 수 있습니다.

## 접근 수준과 수명

| 형태 | 의미 |
|---|---|
| public | 바깥 타입의 접근 범위 안에서 외부 코드에 공개 |
| private (기본값) | 바깥 타입 내부 구현 |
| internal | 동일 어셈블리 내부에서 접근 |
| protected | 상속 관계를 통한 접근 |

외부 제네릭 타입 안에 중첩된 타입은 바깥의 타입 매개변수도 사용할 수 있습니다. 반면 구조상 관련이 있다는 이유만으로 참조를 저장하면 바깥 객체의 수명이 불필요하게 늘어날 수 있습니다. 상태에 의존하지 않는 작은 결과 타입은 자체 데이터만 보유하도록 설계하세요. 재사용되는 Validator라면 별도 타입으로 분리하는 편이 테스트에 유리합니다.

[C++ 중첩 클래스와 비교](/cpp/nested-class/) · [Microsoft Learn: Nested types](https://learn.microsoft.com/dotnet/csharp/programming-guide/classes-and-structs/nested-types)

[Top](#){: .btn .btn--primary }{: .align-right}
