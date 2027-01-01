---
title:  "[Unity] 유니티에서 사용하는 여러가지 Singleton Pattern 방법"
excerpt: Unity에서 사용하는 Singleton Pattern

categories:
  - Unity Code
tags:
  - [Design Pattern, Singleton, Unity, 싱글톤]

toc: true
toc_sticky: true
 
date: 2022-01-15
last_modified_at: 2027-01-02
---

## 싱글톤은 언제 필요한가

한 프로그램 또는 특정 수명 범위에서 하나의 공통 서비스를 유지하고 싶을 때 싱글톤을 고려합니다. Unity에서는 순수 C# 객체와 GameObject에 부착하는 MonoBehaviour의 생성·수명 규칙이 서로 다릅니다. MonoBehaviour를 new로 만들 수 없으며 AddComponent를 중복 호출하거나 가짜 인스턴스를 만들어서는 안 됩니다.

![일반 C# 객체와 Unity 씬 수명 싱글톤 비교](/assets/images/editorial/unity-singleton-lifecycle.svg)

## 1. 순수 C#의 단일 객체

~~~csharp
public sealed class GameConfig
{
    public static GameConfig Instance { get; } = new GameConfig();
    private GameConfig() {}
    public int InitialHp { get; } = 100;
}
~~~

생성자를 private으로 제한합니다. 정적 초기화는 런타임이 동기화하지만 이후 공유 mutable 상태 변경은 별개입니다. 테스트마다 객체 상태를 초기화하기 어렵다면 의존성 주입이나 별도의 구성 객체를 활용할 수 있습니다.

## 2. Unity MonoBehaviour에 적용

~~~csharp
using UnityEngine;
public sealed class SessionRoot : MonoBehaviour
{
    public static SessionRoot Instance { get; private set; }

    private void Awake()
    {
        if (Instance != null && Instance != this)
        {
            Destroy(gameObject);
            return;
        }
        Instance=this;
        DontDestroyOnLoad(gameObject);
    }
    private void OnDestroy()
    {
        if (Instance == this) Instance=null;
    }
}
~~~

SessionRoot.cs 파일을 만들고 전용 루트 GameObject에 컴포넌트를 부착합니다. 다음 씬으로 이동했다가 돌아와도 Hierarchy에서 하나만 남는지 확인합니다. 전용 루트가 아니라 다른 필요한 컴포넌트를 포함한 GameObject를 Destroy하면 함께 제거되므로 구성에 주의합니다. 초기화 순서가 필요한 경우 Bootstrap 씬 등으로 관리합니다.

## 3. 제네릭 기본 클래스로 공통 구현

~~~csharp
using UnityEngine;

public abstract class SceneSingleton<T> : MonoBehaviour
    where T : SceneSingleton<T>
{
    public static T Instance { get; private set; }
    protected virtual void Awake()
    {
        if (Instance != null && Instance != this)
        {
            Destroy(gameObject);
            return;
        }
        Instance = (T)this;
    }
    protected virtual void OnDestroy()
    {
        if (Instance == this) Instance=null;
    }
}
~~~

서브클래스는 SceneSingleton<자기타입>을 상속하고 Awake/OnDestroy를 재정의할 때 base 호출을 보존해야 합니다. 이 예시는 씬에 따라 제거되는 객체용으로 DontDestroyOnLoad를 자동 적용하지 않습니다. Unity Editor에서 플레이 모드 전환, 씬 교체, 중복 Prefab 생성 등을 직접 시험합니다.

## 4. 일반 제네릭 객체

~~~csharp
public static class ServiceHolder<T> where T : class, new()
{
    public static T Instance { get; } = new T();
}
~~~

T별로 정적 값이 만들어지지만 public 기본 생성자를 요구하므로 외부에서 다른 T 인스턴스를 생성하는 것까지 막지 못합니다. 엄밀한 싱글톤 보장보다 공유 객체 보관소에 가깝습니다.

전역 객체의 수명이 길어질수록 참조 누락과 씬 전환 오류를 점검합니다. Unity의 Enter Play Mode 설정에서 Domain Reload를 끄면 정적 필드 초기화 문제도 테스트해야 합니다. 작업 스레드에서 Unity 객체를 생성하거나 접근하지 마세요.

[싱글톤 일반 개념](/design%20pattern/singleton/) · [DontDestroyOnLoad 사용법](/unity%20code/dont-destroy/)

[Top](#){: .btn .btn--primary }{: .align-right}
