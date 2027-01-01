---
layout: single
lang: en
locale: en-US
title: "C# interfaces: define contracts and write interchangeable implementations"
excerpt: "Understand interface contracts, polymorphism and multiple-interface implementations with IMessage."
description: "Understand interface contracts, polymorphism and multiple-interface implementations with IMessage."
permalink: /en/c-sharp/interface/
author_profile: true
sidebar_main: true
toc: true
toc_sticky: true
toc_label: On this page
date: 2022-12-10
last_modified_at: 2027-01-01
---

## What is an interface?
An interface defines a contract of members, such as methods, properties and events. A class or struct implements it. The caller can depend on the contract rather than a concrete implementation. Interfaces cannot be instantiated directly, and unlike class inheritance a single class can implement several interfaces. Modern C# permits some default implementations as well, so interfaces are not limited to abstract method prototypes.

## 1. Why use interfaces?
Expose only necessary capabilities, allow multiple views of the same object, isolate dependencies, clarify service expectations and substitute test doubles. An interface is not a confidentiality boundary; a caller that knows the concrete type may cast to it. Abstract classes remain useful for shared instance state and protected behavior.

## 2. IMessage example
The conventional I prefix distinguishes an interface. The two concrete message types implement both methods. The caller uses IMessage, allowing either implementation without changing the call.
```csharp
using System;

interface IMessage
{
    void DisplayMessage();
    void SetMessage(string text);
}

class MessageBox : IMessage
{
    private string message = "";
    public void DisplayMessage() => Console.WriteLine(message);
    public void SetMessage(string text) => message = text;
}

class TextMessage : IMessage
{
    private string message = "";
    public void DisplayMessage() => Console.WriteLine(message);
    public void SetMessage(string text) => message = text;
}

class Program
{
    static void Main()
    {
        IMessage messageBox = new MessageBox();
        IMessage textMessage = new TextMessage();
        messageBox.SetMessage("I Love Dog");
        textMessage.SetMessage("More than Cat");
        foreach (var item in new[] { messageBox, textMessage })
            item.DisplayMessage();
    }
}
```
Expected output: I Love Dog, then More than Cat.

## 3. Polymorphism and verification
Introduce another IMessage implementation that writes to a log or stores messages for testing, then run the same caller. Keep the interface narrowly focused: avoid a single interface declaring unrelated operations. If a class implements two interfaces with conflicting members, explicit interface implementation may distinguish them. In C++, similar designs are possible with [pure virtual functions](https://choiyoungchan.github.io/cpp/interface/).
