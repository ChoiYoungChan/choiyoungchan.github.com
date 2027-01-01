---
layout: single
lang: en
locale: en-US
title: "C# const versus readonly in Unity: compile-time and construction-time values"
excerpt: "Learn assignment rules, reference mutability, versioning implications and Unity Inspector limitations."
description: "Learn assignment rules, reference mutability, versioning implications and Unity Inspector limitations."
permalink: /en/unity-code/unity-const-readonly/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2023-02-15
last_modified_at: 2027-01-01
---

## Common purpose, different guarantees

Both const and readonly restrict reassignment in C#, but the timing and supported forms differ.

| Feature | const | readonly field |
|---|---|---|
| Value | Compile-time constant expression | May depend on runtime constructor input |
| Assignment | Must be provided in declaration | Declaration or matching constructor |
| Field scope | Implicitly static (do not add static) | Instance or static readonly |
| Types | Supported constant types such as numeric, char, bool, enum, string and null reference constants | Fields of supported runtime types |
| Unity serialization | Not serialized | Not serialized |

## const: compile-time constant

A constant expression can be substituted into the consuming assembly during compilation. If a public constant in a shared DLL changes, consumers may need recompilation to see the updated value. Const does not mean that a stack slot is necessarily allocated; storage depends on compilation and runtime representation.

## readonly: initialized once for subsequent use

A readonly field can be assigned in a field initializer or during construction of its containing type (static constructor for static readonly). It cannot be reassigned from Start or Update. A readonly reference cannot point to a different object after initialization, but the referenced object's mutable state can still change.

```csharp
using System.Collections.Generic;
using UnityEngine;

public class MotionConfig
{
    public const float PI = 3.14159f;
    public readonly float Speed;

    public MotionConfig(float speed)
    {
        Speed = speed;   // Constructor assignment is allowed.
    }
}

public class Example : MonoBehaviour
{
    [SerializeField] private float configuredSpeed = 5f;
    private readonly List<int> values = new List<int>();
    private MotionConfig config;

    void Awake()
    {
        config = new MotionConfig(configuredSpeed);
        values.Add(10);  // Readonly reference, mutable List contents.
        Debug.Log(config.Speed);
        // config.Speed = 10f;  // Compile-time error.
        // values = new List<int>();  // Compile-time error.
    }
}
```

In this example a regular C# MotionConfig receives a runtime value in its constructor and exposes a readonly Speed. Unity's MonoBehaviour uses Awake to create that config from an Inspector-editable field. Do not attempt to assign a readonly field directly in Awake/Start, and do not add custom constructor initialization involving Unity engine objects.

## Choose purposefully

Use const for stable compile-time literals, readonly for values determined during construction, and a private SerializeField for design-time configuration that the Unity Inspector must edit. For a truly immutable collection, choose an immutable representation or expose a read-only view rather than merely marking the collection reference readonly.
