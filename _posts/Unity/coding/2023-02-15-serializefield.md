---
title:  "[Unity] 유니티에서 SerializeField의 기본 개념과 사용법"
excerpt: SerializeField in Unity

categories:
  - Unity Code
tags:
  - [SerializeField, 시리얼라이즈필드, Unity, 유니티]

toc: true
toc_sticky: true
 
date: 2023-02-15
last_modified_at: 2027-01-02 03:15:00 +0900
---

## 개요
---
```SerializeField```는 Unity에서 비공개(private) 필드를 인스펙터(Inspector)에 노출하고 싶을 때 사용하는 속성(Attribute)입니다. <br>
Unity의 직렬화 시스템을 통해 필드 값을 유지(persist) 하고, 에디터에서 편집 가능하도록 설정합니다.<br><br>


### 장단점
---
#### 장점
* 캡슐화 유지: private 접근 제어자를 유지하면서도 인스펙터에 노출할 수 있어, 데이터의 무분별한 접근을 막습니다.
* Unity 친화적: Unity의 직렬화 시스템을 통해 장면 저장, Prefab 저장, 빌드 시 데이터 유지가 가능합니다.
* 직관적 편집: 인스펙터를 통해 값을 쉽게 설정하거나 수정할 수 있어, 프로그래머가 아닌 사용자도 데이터를 조작할 수 있습니다.

#### 단점
* 런타임 전용 데이터 관리: 인스펙터에서 보이지만, 실제로 런타임에서만 필요한 데이터는 불필요하게 노출될 수 있습니다.
* 오용 가능성: SerializeField를 너무 남용하면 인스펙터가 복잡해지고, 캡슐화의 목적이 퇴색될 수 있습니다.


<br><br>


### 주의 사항
---
* Unity 직렬화 시스템의 한계
  * 사용자 정의 일반 클래스에는 일반적으로 System.Serializable이 필요합니다. UnityEngine.Object 하위 객체는 Unity의 별도 객체 참조 규칙을 따릅니다.
  * Dictionary, HashSet과 같은 컬렉션 타입은 기본적으로 Unity에서 직렬화되지 않습니다.
  * static, const, readonly 필드는 일반적인 Unity 필드 직렬화 대상이 아닙니다.

* 필드 타입
  * Unity는 직렬화 가능한 타입만 지원합니다.
    (ex. int, float, string, Vector3, GameObject, 사용자 정의 클래스 등)

* 복잡한 데이터 구조
  * Unity는 중첩된 클래스 구조 또는 참조형 데이터에서 순환 참조(Circular Reference)를 제대로 직렬화하지 못할 수 있습니다.

<br><br>

## 사용 예시
---

[사용 예시]

```c#
using UnityEngine;
using System;

[Serializable] // 사용자 정의 클래스도 직렬화 가능하도록 설정
public class Weapon
{
    public string name;
    public int damage;
    public float range;
}

public class SerializeFieldExample : MonoBehaviour
{
    // 1. SerializeField를 사용한 private 필드
    [SerializeField] private int playerHealth = 100;
    [SerializeField] private float speed = 5.0f;
    [SerializeField] private string playerName = "Hero";

    // 2. 직렬화 가능한 사용자 정의 클래스
    [SerializeField] private Weapon equippedWeapon;

    // 3. 배열 직렬화
    [SerializeField] private Weapon[] weaponInventory;

    // 4. List 직렬화
    [SerializeField] private System.Collections.Generic.List<Weapon> weaponList;

    // 5. 직렬화 불가능한 Dictionary 예제
    private System.Collections.Generic.Dictionary<string, int> weaponMap; // 직렬화되지 않음

    private void Start()
    {
        // 직렬화된 데이터를 사용
        Debug.Log($"Player: {playerName}, Health: {playerHealth}");
        if (equippedWeapon != null)
            Debug.Log($"Equipped Weapon: {equippedWeapon.name} (Damage: {equippedWeapon.damage})");
        
        // 런타임에서 weaponMap 초기화
        weaponMap = new System.Collections.Generic.Dictionary<string, int>
        {
            { "Sword", 10 },
            { "Bow", 7 }
        };

        Debug.Log("Weapon Map Initialized at Runtime.");
    }
}

```

## SerializeField를 사용할 때의 팁
---
* 유효성 검사: 값이 잘못 설정되지 않도록 제한을 추가하세요. 예를 들어, Range 속성으로 값 범위를 제한할 수 있습니다:

```c#
[SerializeField, Range(0, 100)]
private int playerHealth;
```

* 구조화된 데이터 관리: 사용자 정의 클래스를 사용하면 복잡한 데이터를 그룹화하고 직렬화하기 쉽습니다.
* 적절한 노출: 정말 필요한 필드만 인스펙터에 노출하고, 지나치게 많은 SerializeField를 피하는게 좋습니다.

<br>

![Unity 직렬화 — private field — Inspector / Prefab — 저장값 → runtime](/assets/images/editorial/unity-serializefield-deep-dive.svg)

*Unity 직렬화 개념도 (설명용).*

## 2. Inspector 값과 코드 초기값은 다르다

씬 또는 Prefab에 이미 저장된 컴포넌트가 있다면 코드에서 초기값을 100에서 200으로 바꿔도 저장된 값이 계속 적용될 수 있다. 수동 Reset 또는 필요한 필드만 변경해야 기존 레벨 설정을 보존할 수 있다.

~~~csharp
using UnityEngine;
using UnityEngine.Serialization;

public class PlayerStats : MonoBehaviour
{
    [FormerlySerializedAs("playerHealth")]
    [SerializeField, Min(1)] private int maxHealth = 100;
    public int MaxHealth => maxHealth;

    private void OnValidate()
    {
        maxHealth = Mathf.Max(1, maxHealth);
    }
}
~~~

예전 필드명이 playerHealth였다면 FormerlySerializedAs를 사용해 이름 변경 후에 기존 저장값을 읽을 수 있도록 한다. 필드 타입까지 바꾸는 경우 이 속성만으로 자동 마이그레이션이 보장되지는 않는다. scene과 prefab 사본에서 이전 값이 보존되는지 확인한 후 전체 프로젝트에 적용한다.

## 3. 저장 대상과 런타임 값의 범위를 구분한다

| 데이터 | 방법 |
| --- | --- |
| 캐릭터 이동 속도 기본값 | SerializeField |
| 현재 HP, 진행 중 효과 | 런타임 필드 |
| 여러 Prefab의 공통 설정 | ScriptableObject 참조 |
| 게임 종료 후 사용자 진행 | 별도 저장 시스템 |

[SerializeField]는 에디터 자산 직렬화 대상이지 자동 게임 세이브가 아니다. Range와 Min은 Inspector 편집을 돕지만 코드에서 직접 설정하거나 외부 값을 로드할 때는 별도의 검증이 필요할 수 있다. 기본 inline 직렬화는 일반 참조 객체의 공유 및 다형성을 직접 보존하지 않으므로 필요한 경우 SerializeReference의 계약을 검토한다. [Unity 2022.3 직렬화 공식 문서](https://docs.unity3d.com/2022.3/Documentation/Manual/script-Serialization.html)

<br><br>

[Top](#){: .btn .btn--primary }{: .align-right}
