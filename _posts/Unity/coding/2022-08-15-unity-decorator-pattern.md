---
title:  "[Unity] 유니티에서 사용하는 장식자 패턴(Decorator Pattern)"
excerpt: Decorator Pattern in Unity

categories:
  - Unity Code
tags:
  - [Design Pattern, Decorator, 장식자 패턴, 데코레이터]

toc: true
toc_sticky: true
 
date: 2022-01-15
last_modified_at: 2027-01-02
---

## 장식자 패턴을 선택할 때

아이템의 기본 공격에 일시적인 피해 증가, 속성 변경, 효과 기록 등이 조합될 때 조합별 서브클래스를 만들면 경우의 수가 크게 늘어납니다. Decorator는 같은 인터페이스를 구현하며 다른 객체를 감싸 동작을 확장합니다. Unity에서는 일반 C# 객체로 장식자를 만들고 MonoBehaviour가 그 객체를 조립하는 방식이 적합합니다. MonoBehaviour를 new 하거나 의존성 전달 생성자로 직접 만들지 않습니다.

![기본 공격을 감싸는 두 장식자의 실행 순서](/assets/images/editorial/unity-decorator-composition.svg)

## 예제: 공격 값 조합

~~~csharp
using UnityEngine;

public interface IDamage
{
    int Calculate();
}

public sealed class BasicDamage : IDamage
{
    public int Calculate() => 10;
}

public sealed class AddDamage : IDamage
{
    private readonly IDamage inner;
    private readonly int bonus;
    public AddDamage(IDamage inner, int bonus)
    {
        this.inner = inner;
        this.bonus = bonus;
    }
    public int Calculate() => inner.Calculate() + bonus;
}

public sealed class MultiplyDamage : IDamage
{
    private readonly IDamage inner;
    private readonly int factor;
    public MultiplyDamage(IDamage inner, int factor)
    {
        this.inner = inner;
        this.factor = factor;
    }
    public int Calculate() => inner.Calculate() * factor;
}

// DamageDemo.cs
public sealed class DamageDemo : MonoBehaviour
{
    private void Start()
    {
        IDamage damage = new MultiplyDamage(
            new AddDamage(new BasicDamage(), 5), 2);
        Debug.Log(damage.Calculate()); // 30
        IDamage reversed = new AddDamage(
            new MultiplyDamage(new BasicDamage(), 2), 5);
        Debug.Log(reversed.Calculate()); // 25
    }
}
~~~

빈 GameObject에 DamageDemo를 붙이고 Play 모드의 콘솔에서 30과 25를 확인합니다. 이 예시의 장식자는 일반 클래스이므로 MonoBehaviour의 생성 규칙과 충돌하지 않습니다. 작성 환경에서는 Unity Editor 실행을 확인하지 않았으므로 실제 프로젝트의 Play 모드에서 검증합니다.

## 순서와 수명 정책

장식 순서는 연산 결과를 바꿀 수 있으므로 고정 규칙을 정합니다. 예를 들어 기본 피해에 덧셈 효과를 먼저 적용하고 곱셈 효과를 나중에 적용할지 결정합니다. 버프 종료 시 체인에서 해당 효과를 제거해야 하는 시스템이라면 현재 장식자 연결을 재구성하거나 효과 목록으로부터 체인을 다시 빌드합니다.

| 패턴 | 차이 |
|---|---|
| Decorator | 같은 인터페이스를 유지하며 기능을 감쌈 |
| Strategy | 알고리즘을 교체 |
| Observer / UnityEvent | 사건을 여러 구독자에게 알림 |
| Component | Unity 오브젝트에 행동 모듈을 부착 |

복잡한 조합이 없는 기능에는 독립 Component가 더 단순할 수 있습니다. Unity의 Update에서 매 프레임 장식자 객체를 만들면 GC 할당이 발생하므로 상태 변화 시에만 재구성합니다.

[Decorator Pattern의 일반 구조](/design%20pattern/decorator/)

[Top](#){: .btn .btn--primary }{: .align-right}
