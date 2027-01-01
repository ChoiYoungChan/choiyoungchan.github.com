---
layout: single
lang: en
locale: en-US
title: "Unity coroutines: IEnumerator, yield instructions and frame-by-frame work"
excerpt: "Understand coroutine execution on Unity's main thread and implement delays, movement and cooperative waits."
description: "Understand coroutine execution on Unity's main thread and implement delays, movement and cooperative waits."
permalink: /en/unity-code/coroutine/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-03-10
last_modified_at: 2027-01-01
---

## What a coroutine is
A coroutine is a function that can suspend and resume its execution later. A normal synchronous method runs to completion when called. In Unity, a coroutine yields control to the engine, then resumes at a later frame or when a condition is satisfied. It is useful for delays, multi-frame animations, tutorials and asynchronous engine operations.

Coroutines do not automatically run on a background thread. Code before and between yields executes on the main thread, so expensive synchronous computation or file I/O can still freeze the frame.

## Execution model
1. StartCoroutine begins an IEnumerator routine.
2. It executes until it encounters a yield return or finishes.
3. The engine resumes it according to the yielded value or condition.
4. The process repeats until completion or explicit stop.

Unity retains the iterator's state between steps. Use a private IEnumerator method rather than returning void.

## Yield instructions
| Instruction | Meaning |
| --- | --- |
| yield return null | Resume on a later frame |
| yield return new WaitForSeconds(s) | Wait a duration in scaled time |
| yield return new WaitForSecondsRealtime(s) | Wait in unscaled time |
| yield return new WaitForFixedUpdate() | Synchronize with the fixed-update loop |
| yield return new WaitUntil(predicate) | Wait until predicate is true |
| yield return new WaitWhile(predicate) | Wait while predicate is true |
| yield return StartCoroutine(other) | Wait for a nested coroutine |
| yield return operation | Wait for a supported asynchronous engine operation |

WaitForSeconds does not promise exact wall-clock timing; frame scheduling and timeScale affect the actual resumption.

## Example 1: delay
~~~csharp
using System.Collections;
using UnityEngine;

public class DelayExample : MonoBehaviour
{
    void Start()
    {
        StartCoroutine(PrintAfterDelay(3f, "Three seconds elapsed"));
    }
    IEnumerator PrintAfterDelay(float seconds, string message)
    {
        yield return new WaitForSeconds(seconds);
        Debug.Log(message);
    }
}
~~~

The message appears on a frame after the requested scaled delay. If the game is paused with timeScale zero, use a realtime wait for an independent menu timer.

## Example 2: movement across frames
~~~csharp
using System.Collections;
using UnityEngine;

public class MoveExample : MonoBehaviour
{
    [SerializeField] Transform target;
    [SerializeField, Min(0.01f)] float speed = 1f;

    void Start()
    {
        if (target != null && speed > 0f)
            StartCoroutine(MoveTowardsTarget());
    }
    IEnumerator MoveTowardsTarget()
    {
        while (target != null)
        {
            Vector3 destination = target.position;
            transform.position = Vector3.MoveTowards(
                transform.position, destination, speed * Time.deltaTime);
            if (transform.position == destination) yield break;
            yield return null;
        }
    }
}
~~~

The target is checked for null and speed must be positive. Time.deltaTime provides units-per-second movement. MoveTowards does not overshoot. A moving target can keep the routine alive; add a timeout or explicit cancellation if that is possible in your gameplay. Separate physics movement from this transform example.

## Example 3: simulated asynchronous wait
~~~csharp
using System.Collections;
using UnityEngine;

public class AsyncSimulation : MonoBehaviour
{
    void Start() { StartCoroutine(SimulateWait()); }

    IEnumerator SimulateWait()
    {
        Debug.Log("Operation started");
        yield return new WaitForSeconds(2f);
        Debug.Log("Operation completed");
    }
}
~~~

This simulates waiting for two seconds, not actual background work. For a network request, yield return request.SendWebRequest() and check the result after completion. For a pure CPU-intensive task, deliberately use a suitable background mechanism or split it into measured small batches and yield between batches.

## Advantages and limitations
Coroutines keep multi-frame sequences readable and allow delays without blocking for the entire wait. They simplify stateful effects and tutorial progression. Iterator objects and repeated yield instructions can allocate; for fixed repeated waits, consider caching the instruction when its semantics are appropriate. Use Profiler rather than guessing.

Nested coroutine trees complicate debugging, ownership and cancellation. Store a Coroutine handle from StartCoroutine and use StopCoroutine(handle) when replacing it. Do not mix inconsistent Start/Stop overloads. Setting a GameObject inactive stops its coroutines; disabling only the MonoBehaviour does not necessarily do so. Choose an explicit OnDisable cleanup when required, and do not expect code after the next yield to run after stopping.

For more complex asynchronous composition/results/cancellation, compare [UniTask](/unity%20code/unitask/). [Unity coroutine reference](https://docs.unity3d.com/Manual/Coroutines.html).
