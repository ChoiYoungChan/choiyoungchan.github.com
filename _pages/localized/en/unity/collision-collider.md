---
layout: single
lang: en
locale: en-US
title: "Unity Collision vs Collider: physics, triggers and callbacks"
excerpt: "Choose Unity collider shapes, understand rigidbodies, and handle collision or trigger events."
description: "Choose Unity collider shapes, understand rigidbodies, and handle collision or trigger events."
permalink: /en/unity/collision-collider/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-06-20
last_modified_at: 2027-01-01
---

## Collision and Collider

A collision is an interaction between objects, such as a character bumping into a wall. A Collider component defines the invisible geometry that participates in collision detection. The visual mesh alone is not enough to create a physics contact. Unity's physics engine calculates contacts using the colliders and can simulate motion and invoke event callbacks when the relevant body configuration permits it.

### Choose the right shape

| 3D collider | Typical use |
|---|---|
| Box Collider | Crates, walls, cuboids |
| Sphere Collider | Spherical objects, balls |
| Capsule Collider | Upright characters and cylindrical shapes |
| Mesh Collider | Detailed static geometry or supported convex moving objects |

For 2D games use CircleCollider2D, BoxCollider2D, PolygonCollider2D or EdgeCollider2D. The 2D and 3D physics systems do not interact; pair Collider2D with Rigidbody2D and use the 2D callbacks.

Primitive shapes are inexpensive to test and often good enough. A complex mesh collider provides greater geometric fidelity but costs more CPU time and may have restrictions for dynamic rigidbodies.

### Rigidbody and Is Trigger

A Rigidbody adds simulation properties such as mass, gravity, velocity and kinematic behavior. A collider without a Rigidbody generally acts as static geometry, for example a wall; it can stop a moving body, but two static colliders do not create the same collision messages as dynamic objects. For ordinary 3D collision callbacks at least one participating collider must be attached to an appropriate non-kinematic Rigidbody. For trigger events, at least one participating object needs a Rigidbody under the usual configurations.

Enable Is Trigger to detect overlap without a physical blocking contact. Common uses are pickup zones or door-entry sensors.

### Callback timing

| Collision callback | Trigger callback | Meaning |
|---|---|---|
| OnCollisionEnter | OnTriggerEnter | Contact or overlap starts |
| OnCollisionStay | OnTriggerStay | Contact/overlap persists during physics simulation |
| OnCollisionExit | OnTriggerExit | Contact/overlap ends |

Stay is related to physics steps, not guaranteed once per rendered frame. Avoid expensive work in callbacks that run repeatedly.

## Layer Collision Matrix

Edit > Project Settings > Physics (or Physics 2D) controls which layers interact. For example, configure Player to collide with Enemy and environment layers but exclude irrelevant layers. Narrowing the active pairs reduces unnecessary physical calculations.

## Example

```csharp
using UnityEngine;

public class CollisionHandler : MonoBehaviour
{
    void OnCollisionEnter(Collision collision)
    {
        Debug.Log(gameObject.name + " collided with " + collision.gameObject.name);
        if (collision.gameObject.CompareTag("Player"))
            Debug.Log("Player collided!");
    }

    void OnTriggerEnter(Collider other)
    {
        if (other.CompareTag("Player"))
            Debug.Log("Player entered the trigger!");
    }
}
```

Attach the script to a GameObject with a collider and configure the two test objects' rigidbodies, tags and layers. Test first with Is Trigger disabled, then enabled. For 2D replace Collision and Collider parameter types with Collision2D and Collider2D and use OnCollisionEnter2D/OnTriggerEnter2D.

## Trade-offs and verification

Physical collisions create realistic interactions such as friction and bounce, but complex contacts can be unpredictable and expensive. Triggers expose convenient event-based interactions with no collision response. Shape choice balances performance, accuracy and authoring effort. If an event does not fire, inspect the body configuration, layer matrix, collider enabled state, and whether the two objects use the same physics dimension.
