---
layout: single
lang: en
locale: en-US
title: "Decorator Pattern in Unity: compose logging, timing and reusable behavior"
excerpt: "Wrap components through an interface instead of subclassing every combination, using regular C# decorators."
description: "Wrap components through an interface instead of subclassing every combination, using regular C# decorators."
permalink: /en/unity-code/unity-decorator-pattern/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-01-15
last_modified_at: 2027-01-01
---

## Decorator Pattern

A decorator wraps an object that implements the same interface, extending behavior before or after forwarding the call. Unlike creating a subclass for each feature combination, wrapping lets you compose features at runtime.

[Decorator Pattern concept article](https://choiyoungchan.github.io/design%20pattern/decorator/)

Use cases include game effect modifiers, logging/timing of service operations, and compression or other transformations in a data-processing pipeline. UnityEvent is a callback mechanism, not a replacement for decoration; if you need to wrap an operation, a decorator explicitly controls invocation order and result handling.

## Implementation

Define an IComponent interface and a Unity component implementing the core operation. Use ordinary C# classes for decorators, because MonoBehaviour instances must be constructed by Unity and should not be created through a custom constructor accepting another component.

```csharp
using System.Diagnostics;
using UnityEngine;

public interface IComponent { void DoSomething(); }

public sealed class BaseComponent : MonoBehaviour, IComponent
{
    public void DoSomething() => UnityEngine.Debug.Log("Base operation");
}

public class Decorator : IComponent
{
    protected readonly IComponent inner;
    public Decorator(IComponent component)
    {
        inner = component ?? throw new System.ArgumentNullException(nameof(component));
    }
    public virtual void DoSomething()
    {
        inner.DoSomething();
        UnityEngine.Debug.Log("Additional functionality");
    }
}

public sealed class LoggingDecorator : Decorator
{
    public LoggingDecorator(IComponent component) : base(component) { }
    public override void DoSomething()
    {
        UnityEngine.Debug.Log("Logging before");
        try { base.DoSomething(); }
        finally { UnityEngine.Debug.Log("Logging after"); }
    }
}

public sealed class TimingDecorator : Decorator
{
    public TimingDecorator(IComponent component) : base(component) { }
    public override void DoSomething()
    {
        Stopwatch timer = Stopwatch.StartNew();
        try { base.DoSomething(); }
        finally
        {
            timer.Stop();
            UnityEngine.Debug.Log($"Elapsed: {timer.Elapsed.TotalMilliseconds:F3} ms");
        }
    }
}
```

Compose the wrappers at the call site. For example, after assigning a BaseComponent reference:

```csharp
IComponent operation = new TimingDecorator(new LoggingDecorator(baseComponent));
operation.DoSomething();
```

The outer timing decorator measures the inner logging wrapper and base action. The example uses finally to preserve logging and measurement even if the wrapped action throws. For a high-frequency production method, decide whether logging overhead is acceptable.

## Trade-offs

This flexible approach supports new features without changing existing classes and reuses decorators across components sharing the interface. Layers can complicate debugging, change behavior depending on ordering, and add invocation overhead. Use a small set of clear wrappers, avoid duplicate logic in every decorator, and test the call order and exception propagation.

If the behavior must render or expose Inspector properties, keep Unity-specific behavior in components while wiring the C# decoration graph in a MonoBehaviour's Awake or a composition root.
