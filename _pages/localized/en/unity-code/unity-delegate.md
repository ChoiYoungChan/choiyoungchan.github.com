---
layout: single
lang: en
locale: en-US
title: "Unity delegates: named methods, lambdas, Action, Func and UnityAction"
excerpt: "Compare C# delegate notation and UnityAction with a runnable example, and manage event subscriptions."
description: "Compare C# delegate notation and UnityAction with a runnable example, and manage event subscriptions."
permalink: /en/unity-code/unity-delegate/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-12
last_modified_at: 2027-01-01
---

## Delegate basics

A delegate is a type-safe reference to a method (or invocation list) with a specified parameter and return signature. It lets Unity code pass behavior as a value rather than hardcoding the method to call.

[Related C# delegate article](/c%20sharp/delegate/)

Two common forms in Unity are ordinary .NET delegates and UnityAction from UnityEngine.Events. A named method, anonymous method or lambda may be assigned when its signature is compatible.

## Anonymous methods and lambda expressions

```csharp
delegate void Test();
Test anonymous = delegate () { Debug.Log("Anonymous"); };
Test lambda = () => Debug.Log("Lambda");
```

Lambdas are compact, especially for expressions such as (x, y) => x + y. A captured variable becomes part of the delegate's environment; be deliberate about capturing loop variables and object lifetimes.

## Action, Func and UnityAction

System.Action is a predefined .NET delegate without a return value. Func<T, TResult> describes a delegate with result; the final generic argument is the result type. UnityAction is a Unity delegate used with UnityEvent and other Unity event APIs.

```csharp
using System;
using UnityEngine;
using UnityEngine.Events;

public class TestDelegate : MonoBehaviour
{
    delegate void Test();
    delegate int BinaryOperation(int x, int y);

    void Start()
    {
        Test named = ShowLog;
        named();

        Test anonymous = delegate () { Debug.Log("Anonymous"); };
        anonymous();

        Test lambda = () => Debug.Log("Lambda");
        lambda();

        BinaryOperation add = (x, y) => x + y;
        Debug.Log(add(2, 3));

        Action action = ShowLog;
        action();

        Action another = () => Debug.Log("Action lambda");
        another();

        Func<int, string> format = AddNumber;
        Debug.Log(format(10));

        UnityAction unityAction = ShowLog;
        unityAction();
    }

    void ShowLog() => Debug.Log("Delegate Test Log");
    string AddNumber(int number) => $"Output: {number}";
}
```

Attach this component to a GameObject. The Console displays each callback, the integer sum 5, and the formatted output of 10.

## Listener lifetime

Delegates may hold references to target instances. C# event subscription and UnityEvent AddListener should have matching removal when an observer no longer requires notification. If you need to remove a lambda, retain that exact delegate instance rather than constructing a new, visually identical lambda.

Use optional invocation syntax callback?.Invoke() where no listener is a legitimate condition. For required operations, validate the dependency at initialization so missing callbacks do not silently conceal an error.
