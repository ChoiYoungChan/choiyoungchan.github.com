---
layout: single
lang: en
locale: en-US
title: "Unity MonoBehaviour: components, lifecycle and practical movement"
excerpt: "Understand Unity lifecycle callbacks, Inspector fields, caching and frame-rate-independent movement."
description: "Understand Unity lifecycle callbacks, Inspector fields, caching and frame-rate-independent movement."
permalink: /en/unity-code/monobehavior/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-04-15
last_modified_at: 2027-01-01
---

## What MonoBehaviour does
MonoBehaviour is the usual base class for user scripts attached to Unity GameObjects. It connects your behavior to Unity's component system and lifecycle messages, making it convenient to control transforms, input and collisions. Plain C# classes, ScriptableObjects and data-oriented systems can also implement logic; not every class should inherit MonoBehaviour.

## Key characteristics
- Component-based design: attach scripts alongside Collider, Rigidbody, audio and other components rather than creating one enormous inherited class.
- Inspector integration: supported public or serialized private fields can be configured without recompiling.
- Inheritance: extend MonoBehaviour to create your own behavior class, with Unity-specific callbacks.

## Lifecycle messages
| Callback | When useful |
| --- | --- |
| Awake | Initialize references/state when the instance is loaded |
| OnEnable | Each time the behaviour is enabled and active |
| Start | Once, before its first frame update while enabled |
| Update | Once per rendered frame while enabled; input, ordinary logic |
| FixedUpdate | Fixed timestep (may run zero or several times per frame); physics |
| LateUpdate | After regular frame updates; camera following |
| OnDisable | Each time disabled or made inactive; unregister subscriptions |
| OnDestroy | Cleanup before destruction for previously active objects |

These are message methods recognized by Unity, not virtual methods that should all be marked override. Avoid assuming execution order between separate components unless explicitly coordinated. Initializing references in Awake is helpful when another callback needs them before Start.

## Create and attach a script
In Project view create C# Script, name it PlayerController, ensure the class matches the filename, inherit MonoBehaviour, and add it to a GameObject in Hierarchy. The following transform-based example assumes the legacy input axes are present.

~~~csharp
using UnityEngine;

public class PlayerController : MonoBehaviour
{
    [SerializeField, Header("Movement"), Tooltip("Units per second")]
    private float speed = 10f;

    void Update()
    {
        float h = Input.GetAxis("Horizontal");
        float v = Input.GetAxis("Vertical");
        Vector3 move = Vector3.ClampMagnitude(new Vector3(h, 0, v), 1f);
        transform.Translate(move * speed * Time.deltaTime, Space.World);
    }
}
~~~

Time.deltaTime converts units/second into units/frame. Clamping the movement vector avoids diagonal acceleration from two full axis inputs. This example is for direct transform movement; for physics-based movement read input in Update and apply Rigidbody operations in FixedUpdate, choosing an appropriate physics method. New Input System projects use Input Actions rather than the legacy Input.GetAxis API.

## Practical tips
- Cache repeated GetComponent calls in Awake or Start when the component is stable.
- Use SerializeField for editable private data, Header for grouping, and Tooltip for explanations.
- Keep Update focused. Switching heavy nonphysics work to FixedUpdate does not reduce its cost automatically. Avoid high-frequency allocations and measure with Unity Profiler.
- Destroy Unity objects once no longer required, but also release owned Addressables handles, subscriptions and other resources appropriately. Destroying an instance is not general managed-memory disposal.
- Coroutines are useful for spreading work or waiting across frames, but CPU-heavy work still runs on the main thread unless deliberately offloaded.

## Verification
Put the script on a test GameObject. Adjust speed through the Inspector, press movement inputs, compare diagonal and straight movement, and check displacement at different frame rates. Disable and re-enable the component to test lifecycle assumptions.

[Unity MonoBehaviour scripting reference](https://docs.unity3d.com/ScriptReference/MonoBehaviour.html).
