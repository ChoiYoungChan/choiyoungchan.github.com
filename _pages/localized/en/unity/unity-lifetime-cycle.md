---
layout: single
lang: en
locale: en-US
title: "Unity MonoBehaviour lifecycle: execution order and practical design"
excerpt: "Understand Awake, Start, Update, FixedUpdate, LateUpdate and cleanup without relying on fragile ordering."
description: "Understand Awake, Start, Update, FixedUpdate, LateUpdate and cleanup without relying on fragile ordering."
permalink: /en/unity/unity-lifetime-cycle/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-06-20
last_modified_at: 2027-01-01
---

## What is the lifecycle?

Unity calls specially named methods on MonoBehaviour at significant points of a GameObject's lifetime. The methods are called by the engine, rather than through your own main loop.

| Function | When it runs | Common responsibilities |
|---|---|---|
| Awake | Once when an active object's component is initialized; initially inactive objects may defer it until activation | Cache references, establish local invariants |
| OnEnable | When the component becomes enabled and active | Subscribe to events |
| Start | Before the first frame update for an enabled script, once | Initialize runtime logic after Awake |
| FixedUpdate | Physics time steps; zero, one or multiple times per rendered frame | Apply physics forces and Rigidbody changes |
| Update | Once per rendered frame when enabled | Read input, run non-physics logic |
| LateUpdate | After the frame's Update calls | Camera follow and dependent visuals |
| OnDisable | When disabled or deactivated | Unsubscribe, suspend work |
| OnDestroy | When an active object's lifetime ends under normal engine destruction | Release remaining managed/native resources as appropriate |

OnTriggerEnter/Stay/Exit and OnCollisionEnter/Stay/Exit are related to physical simulation. Their timing depends on the physics step and body configuration, not a fixed once-per-rendered-frame list.

## Typical execution order

```text
Initialization: Awake -> OnEnable -> Start
Frame: 0 or more FixedUpdate / physics steps -> Update -> LateUpdate
Deactivation: OnDisable
Reactivation: OnEnable (Start does not normally repeat)
Destruction: OnDisable if needed -> OnDestroy
```

This summarizes a single component's flow. Do not assume the relative Awake order of different GameObjects. Scene-loaded initialization and runtime Instantiation also differ. Explicit initialization or dependency injection is better than relying on arbitrary timing.

## Example

```csharp
using UnityEngine;

public class LifecycleExample : MonoBehaviour
{
    Rigidbody body;
    Vector3 direction;

    void Awake() => body = GetComponent<Rigidbody>();
    void OnEnable() => Debug.Log("Enabled");
    void Start() => Debug.Log("Ready");
    void Update() => direction = new Vector3(Input.GetAxisRaw("Horizontal"), 0, 0);
    void FixedUpdate() => body.AddForce(direction * 5f);
    void LateUpdate() { /* follow-up visual updates */ }
    void OnDisable() => Debug.Log("Disabled");
    void OnDestroy() => Debug.Log("Destroyed");
}
```

This example assumes a Rigidbody on the same object and the legacy Input Manager axes. Read input in Update; apply accumulated or cached values in FixedUpdate. A new Input System project should use its configured Input Actions. Cache component references once, rather than performing GetComponent every frame. Use OnEnable/OnDisable symmetrically when subscribing to external events.

## Verification

Put logs in each function, enter Play mode and compare the order, disable and re-enable the object, then destroy it. Change the fixed timestep and frame-rate cap to observe the independent physics and rendering cadences. The historical Unity execution-order reference explains the full event diagram.

[Unity execution order documentation (2019.4)](https://docs.unity3d.com/2019.4/Documentation/Manual/ExecutionOrder.html) · [Korean source](https://docs.unity3d.com/kr/2019.4/Manual/ExecutionOrder.html)

![Unity lifecycle execution order diagram](https://github.com/user-attachments/assets/6980bf03-7ba5-4e70-b27b-e29468ffe4cf)
