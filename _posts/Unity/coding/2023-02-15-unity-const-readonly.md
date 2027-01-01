---
title:  "[Unity] 유니티에서 const와 readonly의 차이점과 특징"
excerpt: difference between const and readonly in Unity

categories:
  - Unity Code
tags:
  - [const, readonly, Unity, 유니티]

toc: true
toc_sticky: true
 
date: 2023-02-15
last_modified_at: 2027-01-02
---

## const와 readonly는 어떤 상황에서 사용하는가?

C#에서 const와 readonly는 값을 함부로 바꾸지 못하게 만드는 수단이지만, 값이 확정되는 시점과 사용 가능한 타입이 다릅니다. 둘 다 무조건 Stack 혹은 Heap에 저장된다고 분류하는 것은 정확하지 않습니다. 저장 방식은 값 타입, 참조 타입, 객체의 위치와 런타임 구현에 영향을 받습니다.

![컴파일 시 결정되는 const와 객체 생성 시 결정되는 readonly](/assets/images/editorial/const-readonly.svg)

| 특징 | const | readonly 필드 |
| --- | --- | --- |
| 값 결정 | 컴파일 시 상수식 | 선언 또는 해당 생성자 |
| 인스턴스별 값 | 불가(멤버 상수는 암시적 static) | 가능 |
| 타입 | 상수식으로 표현할 수 있는 타입 | 일반 필드 타입 |
| 참조 대상 수정 | 상수 자체는 불변 | 참조 재할당 제한, 객체 자체는 가변 가능 |

## 실행 예시

```csharp
using System;

class GameRules
{
    public const int MaxLevel = 100;
    public readonly float Speed;
    public static readonly DateTime StartedAt = DateTime.UtcNow;

    public GameRules(float speed)
    {
        Speed = speed;
    }
}
class Program
{
    static void Main()
    {
        var easy = new GameRules(3.0f);
        var hard = new GameRules(6.0f);
        Console.WriteLine($"{GameRules.MaxLevel}, {easy.Speed}, {hard.Speed}");
        // easy.Speed = 10; // 컴파일 오류
    }
}
```

출력은 최대 레벨 100과 서로 다른 속도 3, 6입니다. readonly 필드는 생성자 내부에서 여러 번 할당할 수 있습니다. 그러나 일반 메서드인 Start에서 변경할 수는 없습니다.

## Unity에서의 활용

MonoBehaviour는 엔진이 생성·관리하는 컴포넌트이므로 Inspector 설정값은 일반적으로 `[SerializeField] private float speed = 5f;`처럼 직렬화 가능한 필드로 선언합니다. 런타임 상태는 별도 필드로 관리하고 외부에는 읽기 전용 프로퍼티를 제공할 수 있습니다. const와 readonly는 일반적으로 Unity의 필드 직렬화 대상이 아닙니다.

공개 라이브러리에서 const는 사용하는 어셈블리에 값이 포함될 수 있으므로 값 변경 시 호출자의 재컴파일이 필요할 수 있습니다. 런타임에 갱신될 수 있는 공개 구성값은 static readonly 또는 프로퍼티를 검토합니다. readonly List<T>의 Add가 가능하다는 점도 기억해야 합니다. 참조와 내용의 불변성은 별개의 설계 문제입니다.

[Top](#){: .btn .btn--primary }{: .align-right}
