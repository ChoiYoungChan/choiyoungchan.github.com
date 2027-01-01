---
title:  "[Unity] 유니티 파괴하지 않을 게임 오브젝트 만들기"
excerpt: Don't Destroy On Land in Unity

categories:
  - Unity Code
tags:
  - [Don't Destroy, Unity, 안없어지는, 오브젝트, 유니티]

toc: true
toc_sticky: true
 
date: 2022-12-14
last_modified_at: 2027-01-02
---

## 씬이 바뀌어도 유지되는 객체

Unity에서 Single 모드로 다음 씬을 로드하면 기존 씬의 일반 오브젝트는 제거됩니다. 오디오, 세션 설정처럼 여러 씬에서 공유할 객체에는 DontDestroyOnLoad를 사용할 수 있습니다. 루트 GameObject에 적용하면 자식도 함께 유지됩니다. Additive 모드에서는 씬이 추가되므로 언제 언로드하는지도 별도로 고려해야 합니다.

![씬 전환과 단일 세션 매니저](/assets/images/editorial/unity-dont-destroy.svg)

## 중복 생성 방지

~~~csharp
using UnityEngine;

public sealed class SessionManager : MonoBehaviour
{
    public static SessionManager Instance { get; private set; }

    private void Awake()
    {
        if (Instance != null && Instance != this)
        {
            Destroy(gameObject);
            return;
        }
        Instance = this;
        DontDestroyOnLoad(gameObject);
    }

    private void OnDestroy()
    {
        if (Instance == this) Instance = null;
    }
}
~~~

루트 GameObject에 붙여 첫 씬과 다음 씬 양쪽에 같은 Prefab을 배치한 다음 A→B→A를 반복합니다. Hierarchy의 DontDestroyOnLoad 영역에서 매니저가 하나만 유지되는지 확인합니다. 중복으로 생성된 객체에는 추가 초기화가 실행되지 않게 Awake에서 바로 반환합니다.

## 세 가지 구조 선택

- 초기화용 씬: 오디오/세션 등 시작 서비스가 명확하고 순서가 중요한 프로젝트.
- 단일 매니저: 작은 프로젝트의 공통 설정. 여러 동일 객체가 필요한 경우에는 적용하지 않습니다.
- Prefab+서비스 수명 관리: 게임 플레이 중 필요에 따라 객체가 생기는 구조. 구독 해제와 명시적 종료를 함께 구현합니다.

원본의 화면 예시:

![전용 초기화 씬 예시](https://user-images.githubusercontent.com/40765022/207613269-2d76367e-c33b-4dff-8ed5-e11fd5baa187.png)

![Prefab으로 유지 객체를 관리하는 예시](https://user-images.githubusercontent.com/40765022/207613273-d022ee4b-75c5-4688-9598-1e142b6d859f.png)

매니저가 이전 씬의 UI나 카메라를 참조하고 있다면 씬이 바뀌면 그 참조는 파괴됩니다. SceneManager.sceneLoaded로 새 씬 객체를 연결하고 필요할 때 구독을 해제합니다. 에디터에서 Domain Reload가 비활성화된 프로젝트는 정적 상태 초기화 정책도 검사해야 합니다.

[Unity Scripting API: Object.DontDestroyOnLoad](https://docs.unity3d.com/ScriptReference/Object.DontDestroyOnLoad.html)

[Top](#){: .btn .btn--primary }{: .align-right}
