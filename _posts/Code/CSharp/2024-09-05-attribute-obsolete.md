---
title:  "[C#] 더 이상 사용하지 않거나 그럴 예정인 코드에 대해서(Attribute:Obsolete)"
excerpt: Obsolete

categories:
  - C Sharp
tags:
  - [C#, Attribute:Obsolete, 사용하지 않는 코드, 사용하지 않을 예정인 코드]

toc: true
toc_sticky: true
 
date: 2024-09-05
last_modified_at: 2027-01-02
---

## ObsoleteAttribute는 무엇을 하는가?

라이브러리를 배포한 뒤 API 이름이나 입력 형식을 개선할 때, 기존 사용자의 프로그램을 즉시 깨뜨리지 않고 이전 API의 사용 중단을 안내해야 합니다. C#의 ObsoleteAttribute는 멤버 또는 타입을 더 이상 사용하지 않는다는 의도를 컴파일러에 전달합니다. 자동으로 기존 메서드를 제거하거나 새 메서드로 대체하지는 않습니다.

![기존 API를 경고 단계에서 오류 단계로 이전하는 흐름](/assets/images/editorial/csharp-obsolete.svg)

## 경고를 표시하는 단계

```csharp
using System;

class Circle
{
    [Obsolete("Use CalculateArea(double radius) instead.", false)]
    public static double CalculateCircleArea(int radius)
        => CalculateArea(radius);

    public static double CalculateArea(double radius)
    {
        if (radius < 0)
            throw new ArgumentOutOfRangeException(nameof(radius));
        return Math.PI * radius * radius;
    }
}
class Program
{
    static void Main()
    {
        Console.WriteLine(Circle.CalculateArea(2.5));
    }
}
```

새 API를 호출하면 원래 정수 단위에 한정되었던 입력을 실수로 전달할 수 있습니다. 예상 결과는 약 19.635입니다. 이전 메서드를 호출하는 코드는 여전히 컴파일할 수 있지만 경고가 발생합니다. 빌드 옵션이 경고를 오류로 처리한다면 컴파일이 실패할 수 있습니다.

## 오류로 전환하는 경우

```csharp
[Obsolete("Use CalculateArea(double radius) instead.", true)]
public static double OldArea(int radius) => Math.PI * radius * radius;
```

위 메서드를 호출하면 컴파일 오류가 발생합니다. 이미 컴파일된 바이너리의 호출까지 자동 차단하는 것은 아니므로 호환성 또는 보안 제어로 간주해서는 안 됩니다.

## 라이브러리 유지보수 사례

| 릴리즈 | 정책 | 의미 |
| --- | --- | --- |
| v1.1 | 새 API 추가, 이전 API 경고 | 기존 클라이언트 유지 |
| v2.0 | 계약에 맞게 오류 또는 제거 | 마이그레이션 필요 |
| 이후 | 변경 기록 유지 | 구버전 고객 지원 |

호출자 테스트, 변경 로그와 대체 메서드 문서를 먼저 준비하고, 공개 API 제거는 버전 정책에 따라 결정합니다. 이전 API에 직접 로직을 복제하기보다 가능하면 새 메서드를 호출하도록 위임하여 동작 차이를 줄입니다.

참고: [Microsoft ObsoleteAttribute](https://learn.microsoft.com/ko-kr/dotnet/api/system.obsoleteattribute).

[Top](#){: .btn .btn--primary }{: .align-right}
