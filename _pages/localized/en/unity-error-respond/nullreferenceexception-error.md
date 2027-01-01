---
layout: single
lang: en
locale: en-US
title: "Unity NullReferenceException: causes, debugging, and durable fixes"
excerpt: "Track null references in initialization, scene transitions, callbacks, and Unity components with concrete C# examples."
description: "Track null references in initialization, scene transitions, callbacks, and Unity components with concrete C# examples."
permalink: /en/unity-error-respond/nullreferenceexception-error/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2024-02-17
last_modified_at: 2027-01-01
---

## What NullReferenceException means

The exception occurs when code attempts to access an instance member through a null reference. Common causes include missing initialization, unexpected null return values, stale references after scene changes, and failed component lookup. The first relevant line of the stack trace is a better starting point than adding null checks everywhere.

## Missing initialization

An unassigned local variable actually produces a compile-time error in C#. To reproduce a runtime null reference, initialize it explicitly to null, for example:

```csharp
MyClass myObject = null;
myObject.MyMethod(); // throws NullReferenceException

// Correct for ordinary C# classes:
MyClass initialized = new MyClass();
initialized.MyMethod();
```

Unity MonoBehaviour components are different: obtain them through AddComponent, GetComponent, Instantiate, or a serialized reference instead of constructing them with new.

## Null return values and lookup failures

```csharp
string FindName(int id)
{
    return id == 1 ? "Alice" : null;
}

string name = FindName(123);
if (name != null)
{
    Debug.Log(name.Length);
}
```

The same principle applies to Find and GetComponent, but a required dependency should produce an informative diagnostic rather than silently skip work.

```csharp
[RequireComponent(typeof(Rigidbody))]
public class Movement : MonoBehaviour
{
    private Rigidbody rb;

    void Awake()
    {
        if (!TryGetComponent(out rb))
        {
            Debug.LogError("Missing Rigidbody", this);
            enabled = false;
        }
    }
}
```

## Callbacks, events, and object lifetime

An event publisher can outlive a subscriber. If a scene unloads while the subscriber remains registered, a later callback can operate on destroyed objects or missing dependencies. Subscribe and unsubscribe symmetrically.

```csharp
void OnEnable() => publisher.Changed += Refresh;
void OnDisable() => publisher.Changed -= Refresh;
```

This pattern assumes publisher is valid throughout the subscription lifetime. For a changing publisher, retain the exact subscribed instance and unsubscribe from it. UnityEngine.Object also defines special null behavior for destroyed Unity objects; use Unity's equality checks.

Reflection can introduce another null source: GetMethod/GetField may return null if the member does not exist. Check the returned metadata and confirm the instance before invoking it.

## Where the exception commonly appears

* Scene transitions: references to objects from the old scene become invalid.
* Instantiated objects: data is incomplete when another component tries to use it. Establish initialization order explicitly.
* Singletons: the instance is not available yet or was destroyed; avoid ordering assumptions between different Awake methods.
* Callbacks: a UI event, async continuation, or other script uses a stale dependency.

## Practical debugging checklist

1. Enable stack traces and identify the exact expression at the failing source line.
2. Add a breakpoint and inspect each part of the expression. In a.b.c, both a and b may be null.
3. Verify serialized Inspector references for the actual scene and prefab, including prefab overrides.
4. Decide whether null represents a legitimate optional value or a violated invariant.
5. Add a regression test for missing references, initialization and scene unloading. Use code review and the debugger, not just exception suppression.

Fix the ownership or initialization error first. A required reference that silently does nothing can hide a bug more effectively than an exception.
