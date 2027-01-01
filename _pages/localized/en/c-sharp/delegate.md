---
layout: single
lang: en
locale: en-US
title: "C# delegates: typed callbacks, parameters and return values"
excerpt: "Define and invoke C# delegates and understand Action, Func and callback design."
description: "Define and invoke C# delegates and understand Action, Func and callback design."
permalink: /en/c-sharp/delegate/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-08-12
last_modified_at: 2027-01-01
---

## Overview
A delegate is a type-safe reference to a compatible method. It allows functions to be passed as values and is common for callbacks and completion notifications. A delegate declaration specifies parameter types and return type; invocation follows that contract.

## 1. No parameters, parameters and result
The first delegate below accepts no parameters and returns void. The second takes a string. The third returns a string. The MeetFriend function demonstrates calling a supplied method after printing a greeting.
```csharp
using System;

delegate void TextCallback();
delegate void MessageCallback(string text);
delegate string Transform(string text);

class Program
{
    static void ShowText() => Console.WriteLine("Test Delegate");
    static void Reply() => Console.WriteLine("Fine, and you?");
    static void MeetFriend(TextCallback callback)
    {
        Console.WriteLine("Hey, how have you been?");
        callback();
    }

    static void Main()
    {
        TextCallback first = ShowText;
        first();

        MessageCallback print = Console.WriteLine;
        print("Test Delegate");

        Transform echo = text => text;
        Console.WriteLine(echo("Test Delegate"));
        MeetFriend(Reply);
    }
}
```
Expected outputs: Test Delegate appears three times, followed by the greeting and response. Method groups can be assigned directly if their signatures are compatible; lambdas can also create delegate instances.

## 2. Built-in delegate types
```csharp
Action<string> print = Console.WriteLine;
Func<int, int, int> add = (a, b) => a + b;
print(add(2, 3).ToString()); // 5
```
Action represents void-returning methods; Func's last type argument specifies the result. A delegate may combine several methods with +=, which invokes them in registration order. For event notifications prefer event to prevent callers outside the declaring type from invoking or replacing the multicast delegate.

## 3. Practical considerations
A synchronous delegate invocation is not automatically asynchronous. For awaitable work, use `Func<Task>` and await the returned task. Handle nullable callbacks with ?.Invoke where optional. Unsubscribe event handlers when the subscriber's lifetime ends, otherwise the publisher may retain it. For Unity-specific examples see [Unity delegates](https://choiyoungchan.github.io/unity%20code/unity-delegate/).
