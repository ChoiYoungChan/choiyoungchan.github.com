---
layout: single
lang: en
locale: en-US
title: "Observer Pattern in Unity with C# events and lifecycle-safe listeners"
excerpt: "Use delegates/events to decouple a subject from UI or other observers and unsubscribe correctly."
description: "Use delegates/events to decouple a subject from UI or other observers and unsubscribe correctly."
permalink: /en/unity-code/unity-observer-pattern/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-08-27
last_modified_at: 2027-01-01
---

## Observer Pattern

A Subject notifies one or more Observers after its state changes. The subject need not know each concrete observer type, so UI updates, event systems and game-object interactions can evolve independently.

[Observer Pattern concept](https://choiyoungchan.github.io/design%20pattern/observer/)

C# events are a convenient implementation. UnityEvent offers inspector-configurable listeners and is suitable for designer-authored actions. Both can represent observer-style behavior; choose according to lifecycle, code and authoring needs.

## 1. Subject with a delegate and event

The delegate defines a method signature, and the event restricts outside code to subscription and unsubscription. Only the declaring Subject invokes the notification.

```csharp
using System;
using UnityEngine;
public class Subject : MonoBehaviour
{
    public delegate void StateChanged();
    public event StateChanged OnStateChangedEvent;

    public void ChangeState()
    {
        // Update internal state before notifying listeners.
        OnStateChangedEvent?.Invoke();
    }
}
```

## 2. Observer subscription

Use a serialized Subject reference so the dependency is explicit rather than looking for an arbitrary object of that type in the scene.

```csharp
using UnityEngine;
public class Observer : MonoBehaviour
{
    [SerializeField] Subject subject;
    void OnEnable()
    {
        if (subject != null)
            subject.OnStateChangedEvent += HandleStateChanged;
    }
    void OnDisable()
    {
        if (subject != null)
            subject.OnStateChangedEvent -= HandleStateChanged;
    }
    void HandleStateChanged() => Debug.Log("State changed");
}
```

OnEnable subscribes and OnDisable unsubscribes, avoiding callbacks while an observer is disabled. If the subject may be reassigned at runtime, store the exact subscribed publisher and detach it before changing the reference.

## Advantages, pitfalls and test

This gives loose coupling, easy addition/removal of listeners, and reusable event-driven logic. However a long-lived publisher retains subscribed instance methods, which can delay garbage collection. Notification time also grows with listener count. A listener that immediately changes the subject again may recursively fire more events; design stable state transitions or guard reentrancy when needed.

Attach Subject and Observer to appropriate objects, wire the reference in the Inspector and call ChangeState from a button or test script. Verify one callback when enabled, none when disabled, and no duplicate callbacks after re-enabling. Use typed state payloads where listeners need the new state, and avoid notifications for unchanged values.
