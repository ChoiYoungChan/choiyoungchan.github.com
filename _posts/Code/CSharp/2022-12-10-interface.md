---
title:  "[C#] C#에서 인터페이스(Interface)사용법과 설명 완벽 정리 (C# 예시 코드 포함)"
excerpt: C# 에서 사용하는 Interface란

categories:
  - C Sharp
tags:
  - [C#, Interface, 인터페이스]

toc: true
toc_sticky: true
 
date: 2022-12-10
last_modified_at: 2027-01-02
---

## 인터페이스는 구현보다 호출 계약에 집중합니다

C# 인터페이스는 여러 클래스가 공통으로 제공하는 동작의 계약을 정의합니다. 구현 객체가 어떤 데이터를 저장하는지 호출자가 몰라도 필요한 동작을 호출할 수 있습니다. 클래스는 기본 클래스를 하나만 상속하지만 여러 인터페이스를 구현할 수 있습니다. 인터페이스 인스턴스를 직접 new 할 수는 없습니다.

![서비스가 구현 클래스 대신 인터페이스에 의존하는 구조](/assets/images/editorial/csharp-interface-di.svg)

## 실무 예제: 알림 전달 수단 교체

~~~csharp
using System;
using System.Collections.Generic;

public interface IMessageSender
{
    void Send(string text);
}

public sealed class ConsoleSender : IMessageSender
{
    public void Send(string text) => Console.WriteLine(text);
}

public sealed class FakeSender : IMessageSender
{
    public List<string> Sent { get; } = new List<string>();
    public void Send(string text) => Sent.Add(text);
}

public sealed class OrderService
{
    private readonly IMessageSender sender;
    public OrderService(IMessageSender sender) => this.sender = sender;
    public void Complete(int orderId) => sender.Send($"Order {orderId} complete");
}

static class Program
{
    static void Main()
    {
        var fake = new FakeSender();
        new OrderService(fake).Complete(101);
        if (fake.Sent.Count != 1 || fake.Sent[0] != "Order 101 complete")
            throw new Exception("test failed");
        new OrderService(new ConsoleSender()).Complete(202);
    }
}
~~~

예상 출력은 Order 202 complete 한 줄입니다. 테스트용 FakeSender를 사용하면 이메일 같은 외부 시스템을 호출하지 않고 서비스의 동작을 확인할 수 있습니다. 이 구조는 인터페이스와 생성자 의존성 주입의 조합입니다.

## 추상 클래스와 인터페이스

| 구분 | 인터페이스 | 추상 클래스 |
|---|---|---|
| 주된 역할 | 동작 계약 | 공통 상태·구현과 추상 동작 |
| 다중 적용 | 여러 구현 가능 | 기본 클래스 하나 |
| 생성자·인스턴스 필드 | 일반적인 클래스 인스턴스 상태 없음 | 가질 수 있음 |

C# 8 이상에서는 default interface implementation도 가능하며 최신 언어의 static abstract 등 기능은 사용하는 버전을 확인합니다. 인터페이스가 항상 구현을 전혀 포함하지 않는다고 단정할 수는 없습니다.

인터페이스에 여러 무관한 메서드를 추가하면 구현 타입에 불필요한 책임이 생깁니다. 작은 역할 단위로 계약을 나누고, 구현이 하나뿐이며 외부 교체나 테스트의 필요가 없는 경우는 과도한 추상화를 피합니다.

[C++의 순수 가상 함수 예제](/cpp/interface/) · [Microsoft Learn: Interface](https://learn.microsoft.com/dotnet/csharp/language-reference/keywords/interface)

[Top](#){: .btn .btn--primary }{: .align-right}
