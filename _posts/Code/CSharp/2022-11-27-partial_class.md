---
title:  "[C#] C#에서 부분 클래스(Partial Class)사용법과 설명 완벽 정리 (C# 예시 코드 포함)"
excerpt: C# 에서 사용하는 Partial Class

categories:
  - C Sharp
tags:
  - [C#, Partial Class, 클래스를 나눠서, 부분 클래스]

toc: true
toc_sticky: true
 
date: 2022-11-27
last_modified_at: 2027-01-01
---

## 부분 클래스(Partial Class)란?

C#의 partial 클래스는 하나의 타입 선언을 여러 파일에 분산하는 기능으로, 컴파일러는 각각의 선언을 같은 타입으로 합칩니다. 코드 자동 생성기나 WinForms 디자이너에서 생성 파일과 개발자가 직접 수정하는 파일을 분리할 때 흔히 사용합니다.

![두 파일의 partial 선언이 하나의 Car 타입으로 합쳐지는 구조](/assets/images/editorial/csharp-partial-class.svg)

모든 선언은 동일한 namespace 및 타입 이름을 사용하며 같은 컴파일 단위에 있어야 합니다. 부분 클래스의 일반 메서드는 void만 반환해야 하는 것이 아닙니다. int, string 등 일반 클래스의 반환 타입을 그대로 사용할 수 있습니다. partial method의 제한은 별개의 문법 규칙입니다.

## 실행 예제: 세 파일 구성

Car.Data.cs

```csharp
namespace Demo
{
    public partial class Car
    {
        public string Name { get; set; } = "";
        public int Year { get; set; }
    }
}
```

Car.Display.cs

```csharp
namespace Demo
{
    public partial class Car
    {
        public string Describe()
        {
            return $"Name: {Name}, Year: {Year}";
        }
    }
}
```

Program.cs

```csharp
using System;
using Demo;

class Program
{
    static void Main()
    {
        Car car = new Car { Name = "Volvo XC90", Year = 2022 };
        Console.WriteLine(car.Describe());
    }
}
```

세 파일을 동일한 C# 콘솔 프로젝트에 넣습니다. 예상 출력은 Name: Volvo XC90, Year: 2022입니다. Describe가 string을 반환하는 점과 Year가 int라는 점에 주의합니다.

## 언제 사용할 것인가?

| 사례 | 적합성 |
| --- | --- |
| 생성된 UI 코드와 직접 작성한 로직 분리 | 적합 |
| 소스 생성기의 추가 구현 | 적합 |
| 하나의 클래스가 지나치게 많은 책임을 가짐 | 기능별 객체로 분리하는 편이 적합할 수 있음 |

부분 클래스의 필드는 다른 부분에서도 같은 클래스의 멤버로 접근할 수 있지만, 지나치게 많은 파일을 넘나들게 하면 변경의 영향 범위를 파악하기 어려워집니다. 같은 서명을 가진 메서드를 여러 부분에 중복 정의하면 컴파일 오류가 발생합니다. 클래스 상속 체계나 모듈 설계를 개선하는 기능과는 구분해서 사용하십시오.

[Top](#){: .btn .btn--primary }{: .align-right}
