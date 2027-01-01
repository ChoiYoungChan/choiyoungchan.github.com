---
layout: single
lang: en
locale: en-US
title: "Unity DontDestroyOnLoad: keep objects across scenes without duplicates"
excerpt: "Persist root GameObjects across scene loads, prevent repeated instances and manage service lifetimes."
description: "Persist root GameObjects across scene loads, prevent repeated instances and manage service lifetimes."
permalink: /en/unity-code/dont-destroy/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-14
last_modified_at: 2027-01-01
---

## Why objects disappear between scenes

Unity normally destroys objects belonging to an unloaded scene when a new scene replaces it. Some services, such as global audio or user-session state, must persist across scene transitions. DontDestroyOnLoad preserves the target root object and its hierarchy when loading a new scene.

```csharp
using UnityEngine;

public class PersistentObject : MonoBehaviour
{
    private void Awake()
    {
        DontDestroyOnLoad(gameObject);
    }
}
```

Attach this to a root GameObject. The method is DontDestroyOnLoad, not DontDestroyOnLand, and it does not make the object indestructible: code can still destroy it explicitly.

## Three ways to prevent duplication

### 1. Reject a duplicate instance

Returning to a scene containing the manager creates another instance unless you prevent it. Use a stable owner and reject duplicates before the new component starts work.

```csharp
using UnityEngine;

public sealed class PersistentManager : MonoBehaviour
{
    public static PersistentManager Instance { get; private set; }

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

Compared with repeatedly searching the scene for all matching components, the instance reference makes the intended owner explicit. Do not assume the manager has initialized before unrelated Awake methods; establish startup order where necessary.

### 2. Use a bootstrap scene

Create a small initial scene that contains persistent services once, then load the gameplay scenes afterward without repeatedly creating the service scene.

![Example of a dedicated initialization scene](https://user-images.githubusercontent.com/40765022/207613269-2d76367e-c33b-4dff-8ed5-e11fd5baa187.png)

This separates infrastructure from content. For development, ensure that launching a gameplay scene directly either has the required setup or reports a missing dependency.

### 3. Manage several services as prefabs or a persistent root

When multiple independently persistent objects are needed, creating and retaining them through a lifecycle owner or prefab composition can be easier than scattering them across scenes.

![Example of a persistent prefab/lifecycle arrangement](https://user-images.githubusercontent.com/40765022/207613273-d022ee4b-75c5-4688-9598-1e142b6d859f.png)

Release objects explicitly when their lifetime ends, such as logout or returning to a different session. Avoid keeping references to scene objects that have already been unloaded.

## Test

Transition from scene A to B, back to A, and to B again. Confirm only the intended persistent objects remain, their subscriptions do not multiply, and no references to destroyed scene objects remain. Check Play Mode resets and runtime-created managers as well as scene-authored ones.
