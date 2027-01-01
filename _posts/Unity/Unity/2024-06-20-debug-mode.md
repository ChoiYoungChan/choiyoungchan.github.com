---
title:  "[Unity] 유니티 인스펙터 디버그 모드(Inspector Debug Mode)로 디버깅 하기"
excerpt: Unity Debug Mode

categories:
  - Unity
tags:
  - [Unity, Debug Mode, 디버그 모드, 유니티]

toc: true
toc_sticky: true
 
date: 2024-06-20
last_modified_at: 2027-01-01
---

## Inspector Debug Mode의 용도

유니티에서 Inspector의 Debug 모드는 일반적인 커스텀 Inspector 대신 객체의 직렬화된 속성을 확인하기 위한 기능입니다. 예를 들어 Prefab에 연결된 참조가 사라졌거나 커스텀 Inspector가 일부 값을 숨겨 놓은 경우, Debug 모드에서 실제 저장된 필드를 확인할 수 있습니다. Visual Studio에서 중단점을 설정하는 코드 디버깅과는 목적이 다릅니다.

## 에디터에서 사용하는 방법

1. Hierarchy에서 조사할 GameObject를 선택합니다.
2. Inspector 오른쪽 상단의 점 세 개 메뉴를 엽니다.

![Unity Inspector 상단 메뉴 버튼 위치](https://github.com/user-attachments/assets/d3543601-2c4c-429d-9125-5ce6649e0f99)

3. Debug를 선택하면 일반적인 Inspector 표시 대신 속성 중심 보기가 나타납니다.

![Inspector 메뉴에서 Debug 모드를 선택하는 화면](https://github.com/user-attachments/assets/5ff3a062-ea27-4d06-9d12-c6b0e6a669d0)

4. 확인이 끝나면 메뉴에서 Normal을 선택합니다.

기존 에디터 시연 영상:

<video width="70%" controls="controls"><source src="/assets/images/post/Unity/Unity/DebugMode.mp4" type="video/mp4"></video>

## 실습: 필드와 직렬화 구분하기

```csharp
using UnityEngine;

public class HealthProbe : MonoBehaviour
{
    [SerializeField] private int maxHP = 100;
    [SerializeField, HideInInspector] private int storedHP = 80;
    private int transientHP;

    private void Start()
    {
        transientHP = storedHP;
        Debug.Log($"HP={transientHP}/{maxHP}", this);
    }
}
```

컴포넌트를 붙이고 Normal과 Debug 보기를 비교합니다. `storedHP`는 직렬화되는 숨김 필드이므로 Debug 모드에서 확인할 수 있지만, 일반적인 비직렬화 런타임 변수인 transientHP까지 모두 표시되는 것은 아닙니다. Console에서 context 객체를 클릭하면 로그를 낸 GameObject를 찾는 데도 도움이 됩니다.

## 실무 사례: Prefab 설정 불일치 추적

실제 게임에서는 인스턴스마다 다른 참조·수치가 저장되어 특정 오브젝트만 동작하지 않을 수 있습니다. Normal 모드에서 속성 및 Prefab Override를 확인하고 Debug에서 필요한 직렬화 데이터를 비교한 후, 실행 중 계산값은 중단점이나 로그로 별도 확인합니다. Debug 모드에서 내부 필드를 함부로 변경하면 에디터나 컴포넌트의 전제조건을 깨뜨릴 수 있으므로, 이 기능은 우선 관찰용으로 사용합니다. Play Mode 테스트에서 변경한 값이 중지 후 남는지 여부도 객체 유형에 따라 확인해야 합니다.

참고: [Unity Inspector options](https://docs.unity3d.com/2021.3/Documentation/Manual/InspectorOptions.html).

[Top](#){: .btn .btn--primary }{: .align-right}
