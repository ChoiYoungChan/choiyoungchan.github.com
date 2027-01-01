---
layout: single
lang: en
locale: en-US
title: "Unity UniTask: async/await, web requests and cancellation"
excerpt: "Compare coroutines and UniTask, await results, handle exceptions and cancel operations when Unity objects are destroyed."
description: "Compare coroutines and UniTask, await results, handle exceptions and cancel operations when Unity objects are destroyed."
permalink: /en/unity-code/unitask/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-03-08
last_modified_at: 2027-01-01
---

## What is UniTask?
UniTask is a C# async/await library designed for Unity's player loop. It provides lightweight awaitable types and integration with Unity operations such as frame waits, asynchronous asset loading and UnityWebRequest. It supports returned values, exceptions and cancellation tokens, helping express multi-step asynchronous logic in a sequential style.

## Features and coroutine comparison
Unity coroutines commonly use compiler-generated IEnumerator state objects and yield instructions. These may allocate managed objects or carry state among frames. UniTask uses struct-based awaitables, custom async method builders and pooling in supported paths to reduce allocations. A struct is not necessarily stored on the stack, and not every UniTask operation is allocation-free. Closures, exceptions, asynchronous continuations and other dependencies can allocate. Measure GC Alloc and CPU time using a development build and Profiler.

Coroutines remain useful for simple, infrequent delays and scene effects. UniTask can make frequent or complex async workflows easier to compose and cancel. Both usually resume on Unity's player loop: awaiting is not automatic background execution.

## Setup and delay
Install [UniTask](https://github.com/Cysharp/UniTask) following its package installation instructions for the project Unity version, then add using Cysharp.Threading.Tasks. Prefer async UniTask/UniTask<T> for awaitable methods. Forget() is for intentional fire-and-forget calls from an entry point; it is not required to start every UniTask. When the caller needs the result, await it.

~~~csharp
using System;
using System.Collections;
using System.Threading;
using Cysharp.Threading.Tasks;
using UnityEngine;

// Inside a MonoBehaviour:
IEnumerator MyCoroutine()
{
    yield return new WaitForSeconds(1f);
    Debug.Log("Coroutine: one second");
}

async UniTask MyAsyncMethod(CancellationToken token)
{
    await UniTask.Delay(TimeSpan.FromSeconds(1), cancellationToken: token);
    Debug.Log("UniTask: one second");
}

void Start()
{
    StartCoroutine(MyCoroutine());
    MyAsyncMethod(this.GetCancellationTokenOnDestroy()).Forget();
}
~~~

The coroutine and async method each wait through scaled time by default. If UI must run during gameplay pause, choose the appropriate unscaled-time option. The destruction token ties the async work to the object lifetime.

## Web request and value return
Use UnityWebRequest rather than deprecated WWW APIs. The asynchronous operation normally throws a UnityWebRequestException on failure, so a status check only after await does not cover every error path.

~~~csharp
using System.Threading;
using Cysharp.Threading.Tasks;
using UnityEngine.Networking;

async UniTask<string> DownloadText(CancellationToken token)
{
    using (UnityWebRequest request =
           UnityWebRequest.Get("https://www.example.com"))
    {
        await request.SendWebRequest().ToUniTask(cancellationToken: token);
        return request.downloadHandler.text;
    }
}
~~~

Call with await DownloadText(token) from an async method; catch cancellation separately from request errors (e.g. UnityWebRequestException) and display an appropriate retry or failure state. using disposes the request. Avoid logging confidential response content or retaining very large text unnecessarily.

## Cancellation
CancellationToken represents a cooperative signal, not arbitrary interruption of all work. Pass it into wait, asset or network APIs that support cancellation, and stop using results after cancellation. A CancellationTokenSource must be disposed when no longer needed.

~~~csharp
using System;
using System.Threading;
using Cysharp.Threading.Tasks;
using UnityEngine;

public class CancellableExample : MonoBehaviour
{
    CancellationTokenSource cts;

    void Start()
    {
        cts = CancellationTokenSource.CreateLinkedTokenSource(
            this.GetCancellationTokenOnDestroy());
        RunAsync(cts.Token).Forget();
    }
    async UniTask RunAsync(CancellationToken token)
    {
        try
        {
            await UniTask.Delay(TimeSpan.FromSeconds(5),
                                cancellationToken: token);
            Debug.Log("Task completed");
        }
        catch (OperationCanceledException) when (token.IsCancellationRequested)
        {
            Debug.Log("Task cancelled");
        }
    }
    void Update()
    {
        if (Input.GetKeyDown(KeyCode.Space)) cts?.Cancel();
    }
    void OnDestroy()
    {
        cts?.Cancel();
        cts?.Dispose();
    }
}
~~~

Press Space before five seconds to cancel, or destroy the object. The linked source also receives object destruction cancellation. If disabling rather than destroying should cancel the workflow (such as pooling), create and cancel a separate source in the enable/disable lifecycle, with careful recreation on enable.

## Practical rules
- Use await to propagate results and exceptions; use Forget at intentional fire-and-forget boundaries.
- Keep Unity object access on the main thread, unless the API explicitly supports another context.
- Avoid blocking .Result or Wait() on the main thread; these can stall or deadlock.
- Compare real allocation and frame costs to coroutines; do not replace simple logic solely for a zero-allocation claim.

For the underlying coroutine model see [Unity Coroutine](/unity%20code/coroutine/).
