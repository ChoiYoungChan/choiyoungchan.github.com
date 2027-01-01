---
layout: single
lang: en
locale: en-US
title: "Object pooling in Unity: manual queues and UnityEngine.Pool"
excerpt: "Reuse GameObjects instead of repeatedly instantiating and destroying them, reset object state and avoid double returns."
description: "Reuse GameObjects instead of repeatedly instantiating and destroying them, reset object state and avoid double returns."
permalink: /en/unity-code/unity-object_pool/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-08-13
last_modified_at: 2027-01-01
---

## Why use an object pool?

Frequently creating and destroying GameObjects can incur CPU initialization, unmanaged and managed allocation pressure, and frame-time spikes. Pooling creates reusable objects, lends them to callers, and returns them when no longer required. It does not automatically fix a memory leak, nor is repeated allocation inherently a leak. A pool retains memory, so it must have a sensible capacity.

Use pooling for frequently reused visual effects, scene markers or other short-lived objects. Warm up during loading if this improves representative gameplay.

## 1. Manual queue implementation

The basic sequence is create -> keep inactive -> rent -> reset/activate -> use -> deactivate/return. A prefab determines how to grow the pool when all objects are rented. This example tracks active rentals as well as the available queue.

```csharp
using System.Collections.Generic;
using UnityEngine;

public class MarkerQueuePool : MonoBehaviour
{
    [SerializeField] GameObject prefab;
    [SerializeField] int initialCount = 10;
    readonly Queue<GameObject> available = new Queue<GameObject>();
    readonly HashSet<GameObject> rented = new HashSet<GameObject>();

    void Awake()
    {
        for (int i = 0; i < initialCount; i++)
            available.Enqueue(CreateObject());
    }
    GameObject CreateObject()
    {
        var item = Instantiate(prefab, transform);
        item.SetActive(false);
        return item;
    }
    public GameObject GetObject(Vector3 position)
    {
        var item = available.Count > 0 ? available.Dequeue() : CreateObject();
        rented.Add(item);
        item.transform.SetParent(null);
        item.transform.position = position;
        item.SetActive(true);
        return item;
    }
    public void ReturnObject(GameObject item)
    {
        if (item == null || !rented.Remove(item)) return;
        item.SetActive(false);
        item.transform.SetParent(transform);
        available.Enqueue(item);
    }
}
```

Attach MarkerQueuePool, assign a prefab and set the initial count. GetObject creates a new object only when the queue is empty. ReturnObject detects a duplicate or foreign rental before putting it back. A real pool should also limit retained capacity and clean up active rentals when the owning scene or pool ends.

## 2. Unity's built-in ObjectPool

UnityEngine.Pool provides IObjectPool<T> and ObjectPool<T> in supported versions. Configure callbacks for creation, rent, release and destruction. defaultCapacity reserves internal collection capacity; it does not by itself instantiate that many objects. maxSize limits retained inactive items, not the total number that may be active.

```csharp
using UnityEngine;
using UnityEngine.Pool;

public class MarkerSpawner : MonoBehaviour
{
    [SerializeField] Marker markerPrefab;
    IObjectPool<Marker> pool;

    void Awake()
    {
        pool = new ObjectPool<Marker>(
            CreateMarker, OnGet, OnRelease, OnDestroyItem,
            collectionCheck: true, defaultCapacity: 10, maxSize: 20);
    }
    Marker CreateMarker()
    {
        var item = Instantiate(markerPrefab);
        item.gameObject.SetActive(false);
        item.SetPool(pool);
        return item;
    }
    void OnGet(Marker item)
    {
        item.transform.position = transform.position;
        item.Prepare();
        item.gameObject.SetActive(true);
    }
    void OnRelease(Marker item) => item.gameObject.SetActive(false);
    void OnDestroyItem(Marker item) => Destroy(item.gameObject);
    void Update()
    {
        if (Input.GetKeyDown(KeyCode.Space)) pool.Get();
    }
    void OnDestroy() => pool?.Clear();
}
```

The pooled object's own behavior must know where to return itself. This example uses a visible marker with an explicit lifetime rather than OnBecameInvisible, which can be triggered by different cameras and may release an object at unintended times.

```csharp
using UnityEngine;
using UnityEngine.Pool;

public class Marker : MonoBehaviour
{
    [SerializeField] Vector3 speed = Vector3.up;
    [SerializeField] float lifetime = 2f;
    IObjectPool<Marker> pool;
    float timeLeft;
    bool rented;

    public void SetPool(IObjectPool<Marker> owner) => pool = owner;
    public void Prepare() { timeLeft = lifetime; rented = true; }
    void Update()
    {
        transform.position += speed * Time.deltaTime;
        timeLeft -= Time.deltaTime;
        if (timeLeft <= 0f) Return();
    }
    void Return()
    {
        if (!rented) return;
        rented = false;
        pool?.Release(this);
    }
}
```

This code uses the legacy Input Manager Space key for testing. With a new Input System project, call pool.Get() from the configured input action instead.

## Reset exactly what is reused

Before activating an item, set its position, velocity, animation, timer, effect state and any temporary subscriptions as applicable. When releasing, deactivate it and clear state that must not leak into its next use. Avoid double releasing. Do not let renters call the destroyed pool after the owner shuts down; coordinate ownership and cleanup.

## Verification

Press Space many times, observe object count and returns, then compare Instantiate/Destroy samples, GC allocations and frame-time peaks in Profiler. Test beyond the retained maximum and during scene shutdown. Choose the initial and maximum capacity from workload measurements, not the largest number you can afford to retain.
