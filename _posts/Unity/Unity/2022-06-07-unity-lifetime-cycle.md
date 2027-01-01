---
title: "[Unity] 유니티의 생명주기에 관하여"
excerpt: MonoBehaviour lifecycle, Awake, OnEnable, Start, Update and FixedUpdate

categories:
  - Unity
tags:
  - [Unity, life time, 생명주기, 유니티]

toc: true
toc_sticky: true
 
date: 2024-06-20
last_modified_at: 2027-01-02
---

## MonoBehaviour의 생명주기는 언제 어떤 코드를 실행할지 정하는 규약

Unity는 게임 오브젝트에 부착된 MonoBehaviour의 메시지 함수를 특정 조건에서 호출합니다. 각 오브젝트 안에서는 초기화·활성화·업데이트·비활성화 순서를 따르지만, 서로 다른 오브젝트의 모든 함수가 항상 특정 전체 순서로 호출되는 것은 아닙니다.

![활성화·프레임·물리 업데이트·비활성화의 개념도](/assets/images/editorial/unity-lifecycle-execution.svg)

## 주요 함수와 사용 시점

| 함수 | 설명 |
|---|---|
| Awake | 초기화 시 한 번, 비활성 GameObject는 활성화 때까지 호출되지 않을 수 있음 |
| OnEnable | 컴포넌트와 GameObject가 활성 상태가 될 때 |
| Start | 활성화된 컴포넌트의 첫 Update 전에 한 번 |
| Update | 활성 상태에서 프레임별 처리 |
| FixedUpdate | 고정 시간 간격 물리 관련 처리, 렌더 프레임당 0회 이상 |
| LateUpdate | Update 이후 카메라 등의 후처리 |
| OnDisable | 비활성화 시 구독 등 정리 |
| OnDestroy | 활성화된 적이 있는 객체가 파괴될 때 호출 |

OnTriggerEnter/Stay/Exit 및 OnCollisionEnter/Stay/Exit는 물리 엔진과 콜라이더 설정에 따라 발생하는 이벤트이지 Update 순서 다음에 항상 실행되는 단계가 아닙니다. Rigidbody·Collider 및 2D/3D의 이벤트 함수 차이도 확인해야 합니다.

## 예제: 이벤트 구독과 수명

~~~csharp
using System;
using UnityEngine;

public sealed class ScorePublisher : MonoBehaviour {
    public event Action<int> Changed;
    public void SetScore(int n) => Changed?.Invoke(n);
}

public sealed class ScoreListener : MonoBehaviour {
    [SerializeField] private ScorePublisher source;

    private void Awake() => Debug.Log("Awake");
    private void OnEnable() {
        if (source != null) source.Changed += Render;
        Debug.Log("OnEnable");
    }
    private void Start() => Debug.Log("Start");
    private void OnDisable() {
        if (source != null) source.Changed -= Render;
        Debug.Log("OnDisable");
    }
    private void OnDestroy() => Debug.Log("OnDestroy");
    private void Render(int n) => Debug.Log(n);
}
~~~

두 클래스를 각각 파일명과 일치하게 만들고 ScoreListener의 source에 발행자를 연결합니다. 활성화 후 비활성화→재활성화할 때 Awake, Start는 이미 초기화된 객체에서 다시 실행되지 않고 OnEnable/OnDisable이 호출됩니다. 오브젝트 비활성 중의 이벤트에는 응답하지 않고, 재활성화 후에는 한 번만 응답하는지 테스트합니다.

## 프레임과 물리의 관계

입력 이벤트를 Update에서 읽고 Rigidbody의 물리 상태를 변경하는 작업은 필요에 따라 FixedUpdate에서 처리합니다. 이동량은 시간 단위와 Time.deltaTime/Time.fixedDeltaTime의 역할을 고려합니다. 카메라가 이동한 캐릭터를 추적할 때 LateUpdate를 활용할 수 있습니다. 객체 간 실행 순서에 묵시적으로 의존하지 말고 초기화 인터페이스나 명시적인 데이터 흐름을 사용하세요.

## 공식 생명주기 자료

[Unity 실행 순서 공식 문서](https://docs.unity3d.com/kr/2019.4/Manual/ExecutionOrder.html)

![이전 Unity 실행 순서 화면](https://github.com/user-attachments/assets/6980bf03-7ba5-4e70-b27b-e29468ffe4cf)

원본 그림은 당시 문서의 흐름을 참고하기 위한 것입니다. 플레이 모드에서 Domain Reload 설정이나 엔진 버전에 따라 달라지는 세부 수명 규칙은 해당 버전의 문서를 확인합니다.

[Top](#){: .btn .btn--primary }{: .align-right}
