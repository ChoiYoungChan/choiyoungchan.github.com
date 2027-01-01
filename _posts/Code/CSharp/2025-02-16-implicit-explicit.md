---
title:  "[C#] implicit(암시적 변환) 과 explicit(명시적 변환) 핵심 정리 + C# 샘플 코드"
excerpt: implicit and explicit

categories:
  - C Sharp
tags:
  - [C#, implicit, explicit, 암시적 변환, 명시적 변환]

toc: true
toc_sticky: true
 
date: 2025-02-16
last_modified_at: 2027-01-02 04:40:00 +0900
---

## implicit(암시적 변환) 과 explicit(명시적 변환)
---
C#에서 implicit(암시적 변환) 과 explicit(명시적 변환) 은 사용자 정의 타입 변환을 구현할 때 사용됩니다.
이 개념을 정확히 이해하면 사용자 정의 클래스를 보다 안전하고 직관적으로 변환할 수 있습니다.
<br><br>

![Image](https://github.com/user-attachments/assets/6f2016f7-63ee-4a3a-956d-a7b89c95b757)
<br><br>

✔ 예제: 기본형 변환
```c#
int x = 10;
double y = x;  // 암시적 변환 (int → double)

double a = 9.7;
int b = (int)a;  // 명시적 변환 (double → int, 소수점 손실 발생)
```
위 코드에서 int → double 변환은 데이터 손실이 없으므로 자동(implicit) 변환되지만,
double → int 변환은 소수점이 손실될 수 있어 명시적(explicit) 변환이 필요합니다. 
<br><br>

### 사용자 정의 타입에서 implicit 변환
---
암시적 변환(implicit) 은 데이터 손실 없이 안전한 경우 사용됩니다.
이 경우, 명시적 캐스트 없이 자연스럽게 변환할 수 있습니다.<br><br>

✔ 교육용 예제: 고정 가상 환율의 Dollar → Euro 변환
```c#
using System;

class Dollar
{
    public double Amount { get; }

    public Dollar(double amount)
    {
        Amount = amount;
    }

    // 암시적 변환: Dollar → Euro (1 Dollar = 0.9 Euro)
    public static implicit operator Euro(Dollar d)
    {
        return new Euro(d.Amount * 0.9);
    }
}

class Euro
{
    public double Amount { get; }

    public Euro(double amount)
    {
        Amount = amount;
    }

    public override string ToString()
    {
        return $"{Amount} EUR";
    }
}

class Program
{
    static void Main()
    {
        Dollar usd = new Dollar(10);  
        Euro eur = usd;  // 암시적 변환 (캐스트 연산자 필요 없음)
        
        Console.WriteLine(eur);  // "9 EUR"
    }
}
```
✔ 이 코드는 문법 교육을 위한 고정 가상 환율 예제입니다. 실제 환율과 반올림이 있는 금액은 암시적 변환에 적합하지 않습니다.<br>
✔ usd 객체를 Euro로 변환할 때 명시적인 (Euro)usd 캐스트 없이 자동 변환 됩니다.
<br><br>

### 사용자 정의 타입에서 explicit 변환
---
명시적 변환(explicit) 은 데이터 손실이 발생할 가능성이 있거나 의미적 차이가 있는 경우 사용됩니다.
이 경우, 캐스트 연산자가 반드시 필요 합니다.<br><br>

✔ 예제: Kilometer → Meter 변환 (단위 차이 있음)
```c#
using System;

class Kilometer
{
    public double Value { get; }

    public Kilometer(double km)
    {
        Value = km;
    }

    // 명시적 변환: Kilometer → Meter (1 km = 1000 m)
    public static explicit operator Meter(Kilometer km)
    {
        return new Meter(km.Value * 1000);
    }
}

class Meter
{
    public double Value { get; }

    public Meter(double m)
    {
        Value = m;
    }

    public override string ToString()
    {
        return $"{Value} m";
    }
}

class Program
{
    static void Main()
    {
        Kilometer km = new Kilometer(3);  
        // Meter m = km;  // ❌ 오류 발생 (암시적 변환 불가능)
        Meter m = (Meter)km;  // ✅ 명시적 캐스트 필요

        Console.WriteLine(m);  // "3000 m"
    }
}
```
✔ Kilometer → Meter는 이 예제에서 개발자가 explicit을 선언한 것입니다. 값이 커진다는 사실만으로 C#이 explicit을 강제하지는 않습니다.<br>
✔ (Meter)km 와 같이 명시적으로 캐스트 연산자를 사용해야 변환 가능 합니다.
<br><br>

### implicit vs explicit 비교
---
![Image](https://github.com/user-attachments/assets/1e95557b-f356-4a58-af64-23b7af7189e3)
<br><br>

### 주의할 점
---
✅ 암시적 변환이 너무 남발되면 원치 않는 변환이 발생할 수 있음<br>
✅ 명시적 변환을 무조건 강요하면 코드가 복잡해질 수 있음<br>
✅ 변환 연산자를 오버로딩할 때 implicit과 explicit을 적절히 사용해야 유지보수성이 좋아짐
<br><br>

## 정리
---
1️⃣ 암시적 변환(implicit)
* 안전한 변환일 때 사용
* 의미가 동일하고 예외나 손실 우려가 없는 변환에 적합

2️⃣ 명시적 변환(explicit)
* 데이터 손실 가능성이 있는 경우 사용
* double → int, Kilometer → Meter 같은 변환에 적합

3️⃣ implicit과 explicit을 적절히 사용하면 코드의 가독성과 안전성이 높아짐
<br><br>

![암시적 변환도 표현 정밀도 손실이 발생할 수 있다.](/assets/images/editorial/csharp-implicit-explicit-deep-dive.svg)

*암시적 변환도 표현 정밀도 손실이 발생할 수 있다.*

## 정밀도·범위와 checked 예제

암시적 기본형 변환이 항상 정밀도를 보존하지는 않는다. IEEE 754 float는 큰 정수에서 모든 정수를 표현할 수 없다.

~~~csharp
int n = 16_777_217;
float f = n; // implicit
Console.WriteLine((int)f); // 16777216
int x = 300;
try
{
    byte b = checked((byte)x);
    throw new Exception("expected overflow");
}
catch (OverflowException)
{
    Console.WriteLine("out of range");
}
Console.WriteLine(unchecked((byte)x)); // 44
~~~

사용자 정의 implicit은 호출자가 별도 조치 없이 변환되므로 값의 의미가 바뀌거나 비용이 큰 작업에 사용하지 않는다. 통화는 decimal과 환율 시점, rounding mode를 명확히 하는 ConvertTo(rate) 메서드가 적합하다. nullable reference 및 잘못된 타입의 변환도 별개의 문제이며 as는 사용자 정의 변환 연산자를 호출하지 않는다.

- [C# built-in numeric conversions](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/numeric-conversions)
- [C# user-defined conversion operators](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/operators/user-defined-conversion-operators)


[Top](#){: .btn .btn--primary }{: .align-right}
