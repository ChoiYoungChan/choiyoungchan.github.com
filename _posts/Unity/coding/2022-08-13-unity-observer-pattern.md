---
title:  "[Unity] 유니티에서 사용하는 관찰자 패턴(Observer Pattern)"
excerpt: Observer Pattern in Unity

categories:
  - Unity Code
tags:
  - [Design Pattern, Observer, Unity, 관찰자]

toc: true
toc_sticky: true
 
date: 2022-08-27
last_modified_at: 2027-01-02
---

## 이벤트 중심의 UI 업데이트

옵저버 패턴은 상태 변경을 발행자에게서 구독자로 전달하는 방식입니다. UI가 매 프레임 체력을 polling하지 않고 체력이 바뀔 때만 갱신되면 서로의 책임이 명확합니다. 이벤트 자체의 참조 순환보다 이벤트 재진입과 구독 해제 누락이 흔한 문제입니다.

![체력 발행자와 UI 및 사운드 구독자](/assets/images/editorial/unity-observer.svg)

## 예제: 활성 상태와 구독 수명 맞추기

~~~csharp
using System;
using UnityEngine;

public sealed class HealthModel : MonoBehaviour
{
    public int Health { get; private set; } = 100;
    public event Action<int> Changed;

    public void Damage(int amount)
    {
        int next = Mathf.Max(0, Health - Mathf.Max(0, amount));
        if (next == Health) return;
        Health = next;
        Changed?.Invoke(Health);
    }
}

public sealed class HealthDisplay : MonoBehaviour
{
    [SerializeField] private HealthModel model;

    private void OnEnable()
    {
        if (model == null) return;
        model.Changed += Render;
        Render(model.Health);
    }

    private void OnDisable()
    {
        if (model != null) model.Changed -= Render;
    }

    private void Render(int health)
    {
        Debug.Log($"Health: {health}");
    }
}
~~~

각 MonoBehaviour를 클래스명과 일치하는 파일에 넣고 HealthDisplay의 model을 Inspector에서 연결합니다. 시작 시 Health: 100, Damage(15) 호출 시 Health: 85가 출력됩니다. Display를 비활성화한 동안에는 로그가 나오지 않고 다시 활성화하면 현재 체력을 한 번 표시합니다.

## 실제 프로젝트에서 확인할 것

1. OnEnable과 OnDisable을 반복해도 구독이 중복되지 않는가?
2. 발행자가 먼저 제거되어도 예외가 발생하지 않는가?
3. 여러 관찰자가 등록될 때 한 구독자의 예외가 나머지 호출 흐름에 영향을 주는가?
4. 이벤트 콜백이 발행자의 상태 변경 함수를 다시 호출하지 않는가?

C# event는 코드 중심 구독에, UnityEvent는 Inspector 연결이 필요한 디자이너 중심 이벤트에 적합합니다. 발행자의 수명이 씬보다 길다면 구독자가 씬을 떠날 때 반드시 연결을 끊어야 합니다. Unity의 오브젝트 갱신은 메인 스레드에서 수행하도록 하세요.

[Observer Pattern 개념](/design%20pattern/observer/)

[Top](#){: .btn .btn--primary }{: .align-right}
