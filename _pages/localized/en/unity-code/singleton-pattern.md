---
layout: single
lang: en
locale: en-US
title: "Four singleton implementations in Unity: C#, MonoBehaviour and generics"
excerpt: "Compare four single-instance patterns and avoid duplicate GameObjects, unsafe construction and lifecycle problems."
description: "Compare four single-instance patterns and avoid duplicate GameObjects, unsafe construction and lifecycle problems."
permalink: /en/unity-code/singleton-pattern/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-01-15
last_modified_at: 2027-01-01
---

## Singleton in Unity

A singleton supplies one shared instance for a defined scope. Unity projects frequently use the pattern for services such as settings, audio or game state. Four variations are shown here; their initialization and lifecycle rules are different.

[Singleton design-pattern article](https://choiyoungchan.github.io/design%20pattern/singleton/)

### 1. Ordinary C# singleton

```csharp
public sealed class SettingsService
{
    public static SettingsService Instance { get; } = new SettingsService();
    private SettingsService() { }
    public void ResetSettings() { /* reset state */ }
}
```

A private constructor prevents outside callers from constructing additional ordinary instances. Static initialization creates one instance for that loaded type. This is suitable for logic that does not need a GameObject, engine callbacks or Inspector fields.

### 2. MonoBehaviour singleton

Do not construct a MonoBehaviour with new. Attach it to a GameObject in the scene or instantiate an appropriate prefab. The following pattern rejects duplicated manager objects, persists the first root GameObject across scenes, and clears the reference if that object is destroyed.

```csharp
using UnityEngine;
public sealed class GameManager : MonoBehaviour
{
    public static GameManager Instance { get; private set; }
    void Awake()
    {
        if (Instance != null && Instance != this)
        {
            Destroy(gameObject);
            return;
        }
        Instance = this;
        DontDestroyOnLoad(gameObject);
    }
    void OnDestroy()
    {
        if (Instance == this) Instance = null;
    }
}
```

Place one GameManager on a root GameObject. If the service should be scoped to the current scene, omit DontDestroyOnLoad. Ensure manager initialization has occurred before other components access Instance.

### 3. Generic MonoBehaviour singleton

```csharp
using UnityEngine;
public abstract class ComponentSingleton<T> : MonoBehaviour
    where T : ComponentSingleton<T>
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
        if (Instance == this) Instance = null;
    }
}
public sealed class AudioManager : ComponentSingleton<AudioManager> { }
```

The generic base class centralizes duplicate handling while each concrete component has its own static Instance. Attach the concrete type to one GameObject and use AudioManager.Instance. Derived overrides of Awake and OnDestroy must call the base methods. This scene-supplied version is preferable to silently creating a new component during any arbitrary property access; automatic creation can introduce incorrect scene state and duplicate components.

### 4. Generic non-MonoBehaviour holder

```csharp
public static class Singleton<T> where T : class, new()
{
    public static T Instance { get; } = new T();
}
```

The new() constraint provides a public parameterless constructor and avoids runtime Activator failures. This creates one managed instance per closed generic type but cannot prevent someone from calling that public constructor directly. Use the first pattern or controlled factories when strict uniqueness is required.

## Limitations and tests

A singleton can easily become a global dependency with too many responsibilities, making the open/closed principle and testing harder. Destruction order during scene changes, domain reload settings, and threading need explicit consideration. Unity engine object access must generally remain on the main thread.

Test duplicate managers, scene change, shutdown and repeated Play sessions. For a service used only by one feature, explicit dependency injection through a reference is often easier to test than a global singleton.
